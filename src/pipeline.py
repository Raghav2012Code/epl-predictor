"""Main orchestration pipeline for data loading, training, benchmarking, and forecasting.

Provides end-to-end execution and exports predictions for the 2026/2027 Premier League season.
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from tabulate import tabulate

from src.data_loader import (
    load_2026_2027_fixtures,
    load_historical_stats,
    load_multi_competition_history,
)
from src.evaluate import (
    plot_confusion_matrices,
    plot_feature_importance,
    plot_goal_error_distribution,
    plot_metrics_comparison,
    plot_reliability_curves,
    plot_rps_comparison,
)
from src.feature_engineering import (
    build_engineered_dataset,
    build_feature_context,
    build_fixture_features,
    get_feature_column_names,
)
from src.models import (
    MatchPredictorModel,
    favor_outcome_from_proba,
    resolve_draw_rule,
    split_calibration_evaluation,
    train_and_benchmark_models,
)
from src.tuning import (
    JOINT_DRAW_SHARE_MAX,
    JOINT_DRAW_SHARE_MIN,
    draw_share_admissible,
)
from src.logging_config import get_logger

logger = get_logger(__name__)


def assert_served_draw_share(predictions: pd.DataFrame) -> float:
    """Refuses to publish a forecast slate outside the draw doctrine.

    Returns the served draw share. Issue #76: the band used to be enforced only
    on the validation slice, so a slate calling 13.4% draws shipped while every
    gate stayed green. This is the same band, applied to the population users
    actually see.
    """
    if predictions is None or len(predictions) == 0:
        return 0.0
    share = float((predictions["predicted_outcome"] == "Draw").mean())
    if not draw_share_admissible(share):
        raise AssertionError(
            f"Served forecast draw share {share:.1%} is outside the "
            f"{JOINT_DRAW_SHARE_MIN:.0%}-{JOINT_DRAW_SHARE_MAX:.0%} doctrine "
            f"(n={len(predictions)}). Refusing to publish a draw-collapsed slate; "
            "re-check the draw rule's share parameters."
        )
    return share

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "models")
DEFAULT_MODEL_PATH = os.path.join(MODELS_DIR, "production_model.joblib")
RECEIPT_PATH = os.path.join(MODELS_DIR, "evaluation_receipt.json")


def _round_probabilities(probabilities: List[float]) -> List[float]:
    """Round percentages to one decimal place while preserving a 100% total."""
    values = np.asarray(probabilities, dtype=float)
    if not np.all(np.isfinite(values)):
        # A non-finite leg would floor to INT_MIN and overflow the remainder
        # into a ~9.2e17 "percentage"; fall back to an even split instead.
        return [round(100.0 / 3.0, 1)] * 3
    raw = values * 1000.0
    units = np.floor(raw + 1e-9).astype(int)
    remaining = int(1000 - units.sum())
    remainders = raw - units
    order = np.argsort(-remainders, kind="stable")
    for idx in order[:max(0, remaining)]:
        units[int(idx)] += 1
    if remaining < 0:
        for idx in np.argsort(remainders, kind="stable")[:abs(remaining)]:
            units[int(idx)] -= 1
    return [round(int(value) / 10.0, 1) for value in units]


def expand_top_scorelines_column(pred_df: pd.DataFrame) -> pd.DataFrame:
    """Expands the forecast ``top_scorelines`` object column into flat CSV-ready columns.

    Each fixture gains ``top1_score``/``top1_prob`` .. ``top3_score``/``top3_prob``;
    the headline pick is first. The object column is dropped (CSVs hold scalars).
    """
    flat = pred_df.copy()
    tops = list(flat.pop("top_scorelines"))
    for n in (1, 2, 3):
        flat[f"top{n}_score"] = [row[n - 1]["score"] for row in tops]
        flat[f"top{n}_prob"] = [row[n - 1]["prob"] for row in tops]
    return flat


def format_top_scorelines_cell(row: Any) -> str:
    """Renders one fixture's top-3 block for the Markdown table (ASCII-safe)."""
    try:
        cells = ", ".join(
            f"{row[f'top{n}_score']} ({float(row[f'top{n}_prob']):.1f}%)" for n in (1, 2, 3)
        )
    except (KeyError, TypeError, ValueError):
        return "-"
    return cells


# Calibration constants that a full-data refit invalidates or resets. These are
# fitted on rows held out from the benchmark fit, then carried across the refit.
_CALIBRATION_ATTRIBUTES = (
    "calibration_temperature",
    "calibration_method",
    "calibration_scores",
    "home_goal_correction",
    "away_goal_correction",
    "scoreline_theta",
    "scoreline_dispersion",
    "market_blend_weight",
    "no_market_blend_weight",
)

# Prefit calibration mappings wrap a reference to the classifier that fit()
# mutates in place, so they cannot survive a refit. Selecting one requires a
# held-out slice, which no longer exists once every row is training data.
_PREFIT_METHODS = {"sigmoid", "isotonic"}


def snapshot_calibration(model: Any) -> Dict[str, Any]:
    """Captures the calibration constants needed after a full-data refit."""
    state: Dict[str, Any] = {
        name: getattr(model, name, None)
        for name in _CALIBRATION_ATTRIBUTES
    }
    state["calibrated_classifier"] = getattr(model, "calibrated_classifier", None)
    members = getattr(model, "members", None)
    if isinstance(members, dict):
        state["members"] = {key: snapshot_calibration(m) for key, m in members.items()}
    return state


def restore_calibration(model: Any, state: Dict[str, Any]) -> None:
    """Reapplies calibration constants captured before the refit."""
    for name in _CALIBRATION_ATTRIBUTES:
        value = state.get(name)
        if value is not None:
            setattr(model, name, value)

    if state.get("calibration_method") in _PREFIT_METHODS:
        logger.warning(
            "Calibration method %r cannot survive the full-data refit; falling back "
            "to the temperature fitted on held-out rows.",
            state["calibration_method"],
        )
        model.calibration_method = "temperature"
        model.calibrated_classifier = None
    else:
        model.calibrated_classifier = None

    members = getattr(model, "members", None)
    member_state = state.get("members")
    if isinstance(members, dict) and isinstance(member_state, dict):
        for key, member in members.items():
            if key in member_state:
                restore_calibration(member, member_state[key])


class PremierLeaguePredictionPipeline:
    """End-to-end management pipeline for training, evaluation, and inference."""

    def __init__(self):
        self.raw_historical: Optional[pd.DataFrame] = None
        self.multi_competition_history: Optional[pd.DataFrame] = None
        self.engineered_df: Optional[pd.DataFrame] = None
        self.fixtures_2026_2027: Optional[pd.DataFrame] = None
        self.odds_df: Optional[pd.DataFrame] = None
        self.feature_cols: List[str] = get_feature_column_names()
        self.models: Dict[str, MatchPredictorModel] = {}
        self.metrics: Dict[str, Dict[str, Any]] = {}
        self.best_model_name: str = "XGBoost"
        self.best_model: Optional[MatchPredictorModel] = None
        self.validation_receipt: Optional[Dict[str, Any]] = None
        self.strength_diagnostics: Optional[List[Dict[str, Any]]] = None

    def load_data(
        self, force_download: bool = False, offline: bool | None = None
    ) -> PremierLeaguePredictionPipeline:
        """Loads historical match data and upcoming fixtures without running full dataset engineering."""
        if offline is None:
            offline = os.environ.get("EPL_OFFLINE", "").lower() in ("1", "true", "yes")
        if self.raw_historical is None:
            self.raw_historical = load_historical_stats(force_download=force_download, offline=offline)
        if self.multi_competition_history is None:
            try:
                self.multi_competition_history = load_multi_competition_history(
                    force_download=force_download, offline=offline
                )
            except Exception as exc:
                logger.warning("Could not load multi-competition history: %s", exc)
                self.multi_competition_history = self.raw_historical
        if self.fixtures_2026_2027 is None:
            self.fixtures_2026_2027 = load_2026_2027_fixtures(offline=offline)
        return self

    def prepare_data(
        self, force_download: bool = False, offline: bool | None = None
    ) -> PremierLeaguePredictionPipeline:
        """Loads historical stats and 2026/27 fixtures and performs feature engineering."""
        logger.info("[1/5] Loading historical match data and 2026/2027 fixtures...")
        self.load_data(force_download=force_download, offline=offline)

        league_seasons = (
            self.raw_historical["season"].nunique() if "season" in self.raw_historical.columns else None
        )
        logger.info(
            f"      - Loaded {len(self.raw_historical)} historical matches"
            + (f" across {league_seasons} seasons." if league_seasons is not None else ".")
        )
        if self.multi_competition_history is not None:
            cup_rows = len(self.multi_competition_history)
            extra = max(0, cup_rows - len(self.raw_historical))
            logger.info(
                f"      - Multi-competition context loaded: {cup_rows} matches "
                f"({extra} from non-league competitions)."
            )
        logger.info(f"      - Loaded {len(self.fixtures_2026_2027)} matches for 2026/2027 Premier League.")

        logger.info("[2/5] Engineering rolling form, venue splits, and head-to-head metrics...")
        from src.odds_loader import load_odds_frame
        from src.validation import assert_odds_coverage, assert_odds_frame_clean

        logger.info("      - Loading pre-kickoff bookmaker odds...")
        self.odds_df = load_odds_frame(force_download=force_download, offline=offline)
        assert_odds_frame_clean(self.odds_df)
        coverage = assert_odds_coverage(self.raw_historical, self.odds_df)
        logger.info(f"      - Odds coverage on historical rows: {coverage:.3f}.")
        from src.config import get_config as _get_cfg

        mask_rate = float(_get_cfg()["model"].get("odds_mask_rate", 0.15))
        self.engineered_df = build_engineered_dataset(
            self.raw_historical, odds_df=self.odds_df, odds_mask_rate=mask_rate
        )
        logger.info(f"      - Engineered dataset shape: {self.engineered_df.shape} ({len(self.feature_cols)} features).")
        return self

    def train_and_evaluate(
        self,
        split_date_str: Optional[str] = None,
        receipt_dir: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Performs time-series cross-validation split, fits RF & XGBoost, and generates plots.

        With ``receipt_dir`` set the run is measurement-only: the receipt is
        written there, the incumbent serving artifacts, forecast exports,
        visual diagnostics and the full-data refit are all left untouched.
        """
        from src.config import get_split_date

        if split_date_str is None:
            split_date_str = get_split_date()
        if self.engineered_df is None:
            self.prepare_data()

        logger.info(f"[3/5] Benchmarking Random Forest vs XGBoost with time-series split (cutoff: {split_date_str})...")
        split_date = pd.to_datetime(split_date_str)

        from src.models import build_rolling_folds, select_by_pooled_rps
        from src.strength import build_strength_diagnostics

        # Rolling-origin validation: the validation region (date >= cutoff)
        # is chunked into date-contiguous folds; each fold trains strictly
        # on earlier matches (expanding window) and calibrates/scores via
        # train_and_benchmark_models, so calibration/evaluation stays
        # disjoint inside every fold.
        folds = build_rolling_folds(self.engineered_df, n_folds=3, validation_from=split_date)
        # Per-fold strength ratings are a diagnostic surface for now; issue #69
        # wires them into the feature set. They are not model input here.
        self.strength_diagnostics = build_strength_diagnostics(folds)
        logger.info(
            f"      - Strength rating snapshots (diagnostic, not features): {len(self.strength_diagnostics)} folds."
        )
        per_fold_models: List[Dict[str, MatchPredictorModel]] = []
        per_fold_metrics: List[Dict[str, Any]] = []
        for fold_no, (train_df, val_df) in enumerate(folds, start=1):
            logger.info(f"      - Fold {fold_no}/{len(folds)}: training {len(train_df)} | validation {len(val_df)}")
            fold_models, fold_metrics = train_and_benchmark_models(train_df, val_df, self.feature_cols)
            per_fold_models.append(fold_models)
            per_fold_metrics.append(fold_metrics)

        # Production selection by pooled RPS across folds with the
        # documented tie-break (RPS, then log loss, accuracy, goal MAE).
        fold_names = list(per_fold_metrics[0])
        self.best_model_name, pooled = select_by_pooled_rps(
            {name: [pm[name] for pm in per_fold_metrics] for name in fold_names}
        )
        # Headline metrics/plots use the most recent fold (most training
        # data, most recent validation slice); entries keep every key.
        self.models, self.metrics = per_fold_models[-1], per_fold_metrics[-1]
        self.best_model = self.models[self.best_model_name]
        _, val_df = folds[-1]
        self.validation_receipt = {
            "n_folds": len(folds),
            "fold_train_rows": [len(train_df) for train_df, _ in folds],
            "fold_val_rows": [len(val_df) for _, val_df in folds],
            "fold_val_starts": [
                str(pd.to_datetime(val_df["date"]).min().date()) for _, val_df in folds
            ],
            "pooled_metrics": {
                name: {key: round(float(vals[key]), 4) for key in vals}
                for name, vals in pooled.items()
            },
        }

        # One generated receipt per training run: the measurement surface every
        # later experiment is judged against. No timestamps in compared fields;
        # a failed write fails the run rather than leaving the surface missing.
        self.write_evaluation_receipt(
            folds,
            per_fold_metrics,
            split_date=split_date_str,
            path=os.path.join(receipt_dir, "evaluation_receipt.json") if receipt_dir else None,
        )

        for _name, _m in self.metrics.items():
            logger.info(
                f"      - {_name:13s} Accuracy: {_m['accuracy']:.3f} | "
                f"RPS: {_m['rps']:.4f} | LogLoss: {_m['log_loss']:.3f} | "
                f"Goal MAE: {_m['avg_goal_mae']:.3f}"
            )
        logger.info(f"      -> Best Performing Model Selected: {self.best_model_name} (lowest pooled RPS over {len(folds)} folds)")

        if receipt_dir is not None:
            logger.info(
                "      - Measurement-only run: skipping diagnostic plots, the serving refit, "
                "and all serving artifacts."
            )
            return self.metrics

        # Generate Matplotlib visualizations
        logger.info("[4/5] Generating Matplotlib diagnostic visualization suite...")
        # The benchmark metrics use the held-out tail after the calibration
        # slice.  Reuse those exact labels for diagnostic plots.
        y_val_outcome = self.metrics[self.best_model_name]["eval_y_outcome"]
        y_val_hg = self.metrics[self.best_model_name]["eval_y_home_goals"]
        y_val_ag = self.metrics[self.best_model_name]["eval_y_away_goals"]

        plot_feature_importance(
            self.metrics["Random Forest"]["feature_importances"],
            self.metrics["XGBoost"]["feature_importances"],
            stacked_importances=self.metrics["Stacked"]["feature_importances"],
        )
        plot_confusion_matrices(
            y_val_outcome,
            self.metrics["Random Forest"]["val_preds"],
            self.metrics["XGBoost"]["val_preds"],
            stacked_preds=self.metrics["Stacked"]["val_preds"],
        )
        plot_metrics_comparison(self.metrics)
        plot_reliability_curves(
            y_val_outcome,
            {name: vals["val_proba"] for name, vals in self.metrics.items()},
        )
        plot_rps_comparison(self.metrics)
        plot_goal_error_distribution(
            y_val_hg,
            y_val_ag,
            self.metrics[self.best_model_name]["eval_pred_scores"],
        )
        logger.info("      - Diagnostic charts saved to 'visuals/' directory.")

        # Calibrate while the model still excludes val_df, then refit on
        # everything and carry the constants across. Calibrating after the
        # refit fits them on rows the model has already trained on, which
        # shrinks the residuals artificially: the blend search then concludes no
        # market blending is needed and the goal corrections understate the
        # residual bias they exist to remove.
        calibration_slice, _ = split_calibration_evaluation(len(val_df))
        calibration_snapshot: Dict[str, Any] = {}
        if calibration_slice.stop:
            cal_X = val_df[self.feature_cols].iloc[calibration_slice]
            cal_outcome = val_df["target_outcome"].iloc[calibration_slice]
            self.best_model.calibrate_goals(
                cal_X,
                val_df["target_home_goals"].iloc[calibration_slice],
                val_df["target_away_goals"].iloc[calibration_slice],
            )
            self.best_model.calibrate_market_blend(cal_X, cal_outcome)
            self.best_model.calibrate_outcome(cal_X, cal_outcome)
            calibration_snapshot = snapshot_calibration(self.best_model)

        # Re-train best model on 100% of historical data for maximum forecasting accuracy
        logger.info("      - Refitting best model on full historical dataset for upcoming forecasts...")
        from src.config import get_config as _get_cfg_refit
        from src.feature_engineering import recency_weights as _recency_weights_refit

        _refit_weights = _recency_weights_refit(
            self.engineered_df["date"],
            half_life_days=float(_get_cfg_refit()["model"].get("recency_half_life_days", 730)),
        )
        self.best_model.fit(
            self.engineered_df[self.feature_cols],
            self.engineered_df["target_outcome"],
            self.engineered_df["target_home_goals"],
            self.engineered_df["target_away_goals"],
            sample_weight=_refit_weights,
        )
        if calibration_snapshot:
            restore_calibration(self.best_model, calibration_snapshot)
        self.save_model(DEFAULT_MODEL_PATH)

        return self.metrics

    def write_evaluation_receipt(
        self,
        folds: List[Tuple[pd.DataFrame, pd.DataFrame]],
        per_fold_metrics: List[Dict[str, Any]],
        split_date: str,
        path: Optional[str] = None,
    ) -> str:
        """Writes the versioned evaluation receipt for the benchmarked folds."""
        from src.config import get_config as _get_cfg_receipt
        from src.receipt import build_receipt, data_fingerprint, write_receipt

        cfg = _get_cfg_receipt().get("evaluation", {}) or {}
        receipt = build_receipt(
            folds,
            per_fold_metrics,
            split_date=split_date,
            fingerprint=data_fingerprint(self.engineered_df),
            seed=int(cfg.get("bootstrap_seed", 42)),
            resamples=int(cfg.get("bootstrap_resamples", 2000)),
            ci_level=float(cfg.get("ci_level", 0.95)),
            lopsided_gap_threshold=float(cfg.get("lopsided_gap_threshold", 0.20)),
        )
        destination = write_receipt(path or RECEIPT_PATH, receipt)
        logger.info(f"      - Evaluation receipt saved to: {destination}")
        return destination

    def save_model(self, filepath: Optional[str] = None) -> str:
        """Saves the current fitted production model checkpoint to disk."""
        if self.best_model is None:
            raise ValueError("No fitted production model available to save.")
        import json as _json

        path = filepath or DEFAULT_MODEL_PATH
        self.best_model.save(path)
        logger.info(f"      - Model checkpoint saved to: {path}")
        # Versioned metrics sidecar (committed): proves which benchmark the
        # checkpoint corresponds to without committing the large .joblib.
        try:
            sidecar = os.path.join(os.path.dirname(path), "metrics.json")

            def _sidecar_entry(vals: Dict[str, Any]) -> Dict[str, Any]:
                entry = {
                    k: (round(float(v), 4) if isinstance(v, (int, float)) else v)
                    for k, v in vals.items()
                    if k in ("accuracy", "log_loss", "macro_f1", "rps",
                             "mae_home_goals",
                             "mae_away_goals", "avg_goal_mae", "exact_score_acc",
                             "within_1_goal_acc", "calibration_temperature",
                             "calibration_method",
                             "home_goal_correction", "away_goal_correction")
                }
                quality = vals.get("scoreline_quality")
                if isinstance(quality, dict):
                    entry["scoreline_quality"] = {
                        "kl_divergence": round(float(quality.get("kl_divergence", 0.0)), 4),
                        # Variety is transcribed as a 1-decimal % on every surface; keep 6
                        # decimals so the sidecar value transcribes to the same tenth as the
                        # raw fraction (4 decimals double-rounds e.g. 16.9492% via 0.1695 to 17.0%).
                        "argmax_variety": round(float(quality.get("argmax_variety", 0.0)), 6),
                        "n_matches": int(quality.get("n_matches", 0)),
                    }
                for param in ("scoreline_theta", "scoreline_dispersion"):
                    if param in vals:
                        entry[param] = round(float(vals[param]), 4)
                return entry

            models_sidecar = {
                name: _sidecar_entry(vals)
                for name, vals in (self.metrics or {}).items()
            }
            production_quality = (models_sidecar.get(self.best_model_name, {}).get("scoreline_quality")
                                  or {"kl_divergence": 0.0, "argmax_variety": 0.0, "n_matches": 0})
            payload = {
                "production_model": self.best_model_name,
                "calibration_temperature": getattr(self.best_model, "calibration_temperature", 1.0),
                "calibration_method": getattr(self.best_model, "calibration_method", "temperature"),
                "home_goal_correction": getattr(self.best_model, "home_goal_correction", 1.0),
                "away_goal_correction": getattr(self.best_model, "away_goal_correction", 1.0),
                "market_blend_weight": getattr(self.best_model, "market_blend_weight", 0.0),
                "no_market_blend_weight": getattr(self.best_model, "no_market_blend_weight", 0.0),
                "feature_count": len(self.feature_cols),
                "scoreline_quality": production_quality,
                "models": models_sidecar,
                "validation": self.validation_receipt,
                # Issue #76: the draw rule resolved for the served forecast
                # population. Single-match prediction reuses it so the CLI and
                # API agree with the dashboard about what counts as a draw.
                "resolved_draw_rule": dict(getattr(self, "resolved_draw_rule", {}) or {}),
                "served_draw_share": getattr(self, "served_draw_share", None),
            }
            os.makedirs(os.path.dirname(os.path.abspath(sidecar)), exist_ok=True)
            with open(sidecar, "w", encoding="utf-8") as f:
                _json.dump(payload, f, indent=2)
            logger.info(f"      - Metrics sidecar saved to: {sidecar}")
        except Exception as exc:
            logger.warning(f"Could not write metrics sidecar: {exc}")
        return path

    def load_model(self, filepath: Optional[str] = None) -> MatchPredictorModel:
        """Loads a production model checkpoint from disk."""
        path = filepath or DEFAULT_MODEL_PATH
        self.best_model = MatchPredictorModel.load(path)
        model_type = getattr(self.best_model, "model_type", "xgboost")
        self.best_model_name = {"rf": "Random Forest", "xgboost": "XGBoost"}.get(
            model_type, "Stacked"
        )
        from src.validation import assert_model_compatible
        assert_model_compatible(self.best_model, strict=True)
        self.feature_cols = self.best_model.feature_names
        return self.best_model

    def _record_served_draw_rule(self) -> None:
        """Persists the resolved draw rule and served share into the metrics sidecar.

        The sidecar is written during training, before the forecast exists, so
        the forecast records these two fields itself (issue #76). Single-match
        prediction reads them so the CLI and API agree with the dashboard.
        """
        import json as _json_record

        sidecar = os.path.join(MODELS_DIR, "metrics.json")
        try:
            with open(sidecar, "r", encoding="utf-8") as handle:
                payload = _json_record.load(handle) or {}
        except (OSError, ValueError):
            return
        payload["resolved_draw_rule"] = dict(getattr(self, "resolved_draw_rule", {}) or {})
        payload["served_draw_share"] = getattr(self, "served_draw_share", None)
        try:
            with open(sidecar, "w", encoding="utf-8") as handle:
                _json_record.dump(payload, handle, indent=2)
        except OSError as exc:
            logger.warning(f"Could not record the served draw rule: {exc}")

    def _served_draw_rule(self) -> Dict[str, float]:
        """Resolved draw rule recorded by the last season forecast.

        A margin is a property of the population it is applied to, so a single
        fixture cannot derive its own. The season forecast records the rule it
        served; single-match prediction reuses it, so the CLI and API agree
        with the dashboard about what counts as a draw. Falls back to the
        documented legacy margins when no forecast has been published.
        """
        import json as _json_rule

        from src.models import (
            DRAW_MARGIN,
            DRAW_MARGIN_NO_MARKET,
            DRAW_MIN_PROB,
            DRAW_MIN_PROB_NO_MARKET,
        )

        try:
            with open(os.path.join(MODELS_DIR, "metrics.json"), "r", encoding="utf-8") as handle:
                recorded = (_json_rule.load(handle) or {}).get("resolved_draw_rule") or {}
            if {"market_margin", "no_market_margin"} <= set(recorded):
                return {key: float(value) for key, value in recorded.items()}
        except (OSError, ValueError, TypeError):
            pass
        return {
            "market_margin": DRAW_MARGIN,
            "market_min_prob": DRAW_MIN_PROB,
            "no_market_margin": DRAW_MARGIN_NO_MARKET,
            "no_market_min_prob": DRAW_MIN_PROB_NO_MARKET,
        }

    def resolve_serving_odds(
        self, home_team: str, away_team: str, match_date: datetime
    ) -> Optional[Dict[str, float]]:
        """Resolves market features for one upcoming fixture.

        Uses the cached historical pre-kickoff row when available, otherwise
        returns None (neutral-filled downstream and flagged via odds_missing).
        Rows with non-finite legs are skipped as if missing.
        """
        from src.odds_loader import lookup_odds

        if self.odds_df is None:
            return None
        row = lookup_odds(self.odds_df, home_team, away_team, match_date)
        if not row:
            return None
        try:
            legs = (row.get("odds_implied_home"), row.get("odds_implied_draw"),
                    row.get("odds_implied_away"))
            return row if all(float(v) == float(v) for v in legs) else None
        except (TypeError, ValueError):
            return None

    def forecast_2026_2027_season(self) -> pd.DataFrame:
        """Forecasts all 380 fixtures for the 2026/2027 season and exports results."""
        if self.best_model is None:
            self.train_and_evaluate()

        logger.info("[5/5] Generating match outcome probabilities and scoreline forecasts for 2026/2027...")
        if self.raw_historical is None or self.raw_historical.empty:
            raise ValueError("Historical data is empty; call prepare_data() before forecasting.")
        if self.fixtures_2026_2027 is None or self.fixtures_2026_2027.empty:
            raise ValueError("2026/2027 fixtures are empty; call prepare_data() before forecasting.")
        fixtures = self.fixtures_2026_2027.copy().sort_values(by=["date", "gameweek"]).reset_index(drop=True)
        rolling_history = self.raw_historical.copy().sort_values(by="date").reset_index(drop=True)
        # Historical means for unobserved in-play stats of played 2026/27
        # matches (shots/corners/possession are not in openfootball feeds).
        hist_means = {
            c: float(rolling_history[c].mean())
            for c in ["home_shots", "away_shots", "home_shots_target", "away_shots_target",
                      "home_corners", "away_corners", "home_possession", "away_possession"]
            if c in rolling_history.columns
        }
        feature_context = build_feature_context(rolling_history)
        context_history_len = len(rolling_history)
        if self.odds_df is None:
            try:
                from src.odds_loader import load_odds_frame

                self.odds_df = load_odds_frame(offline=True)
            except FileNotFoundError:
                logger.warning("Historical odds cache missing; serving rows will be odds-neutral.")
                self.odds_df = None
        predictions: List[Dict[str, Any]] = []
        pending: List[Dict[str, Any]] = []

        for _, fix in fixtures.iterrows():
            m_date = fix["date"]
            ht = fix["home_team"]
            at = fix["away_team"]
            gw = fix["gameweek"]
            raw_time = fix.get("time", "")
            m_time = raw_time.strip() if isinstance(raw_time, str) and raw_time.strip() else "TBC"

            # Feature vector using precomputed context for sub-millisecond extraction
            X_match = build_fixture_features(
                ht, at, m_date, rolling_history,
                precomputed_context=feature_context,
                odds_row=self.resolve_serving_odds(ht, at, m_date),
                odds_df=self.odds_df,
            )

            probas = self.best_model.predict_outcome_proba(X_match)[0]  # [p_away, p_draw, p_home]
            p_away = float(probas[0])
            p_draw = float(probas[1])
            p_home = float(probas[2])

            top_scorelines = [
                {"score": f"{h} - {a}", "prob": prob}
                for h, a, prob in self.best_model.predict_top_scorelines(X_match, k=3)[0]
            ]

            # Issue #76: the draw rule's margin is a quantile of the whole
            # served fixture population, which is only known once every
            # fixture has been prepared. Keep the row and defer its outcome and
            # scoreline to the resolution pass after this loop.
            pending.append({
                "index": len(predictions),
                "X": X_match,
                "probas": probas,
                "odds_missing": float(X_match["odds_missing"].iloc[0]),
            })
            pred_hg = pred_ag = 0
            fav_outcome = "Home Win"

            rounded_probs = _round_probabilities([p_home, p_draw, p_away])
            pred_item = {
                "gameweek": gw,
                "date": m_date.strftime("%Y-%m-%d") if isinstance(m_date, datetime) or hasattr(m_date, "strftime") else str(m_date),
                "time": m_time,
                "home_team": ht,
                "away_team": at,
                "home_win_prob": rounded_probs[0],
                "draw_prob": rounded_probs[1],
                "away_win_prob": rounded_probs[2],
                "predicted_outcome": fav_outcome,
                "predicted_score": f"{pred_hg} - {pred_ag}",
                "pred_home_goals": pred_hg,
                "pred_away_goals": pred_ag,
                "top_scorelines": top_scorelines,
            }

            # Check if match was already played in 2026/27 (early weeks)
            if fix.get("status") == "played" and pd.notna(fix.get("home_goals")):
                act_hg = int(fix["home_goals"])
                act_ag = int(fix["away_goals"])
                act_res = "H" if act_hg > act_ag else ("A" if act_hg < act_ag else "D")
                pred_item["actual_score"] = f"{act_hg} - {act_ag}"
                pred_item["status"] = "Played"

                # Append to rolling history and refresh context so subsequent gameweeks reflect real results.
                # Shots/corners/possession are unobserved in openfootball feeds,
                # so use historical means (not hardcoded constants) to avoid
                # diluting form signals with league-average placeholders.
                new_row = {
                    "season": "2026-27",
                    "date": m_date,
                    "home_team": ht,
                    "away_team": at,
                    "home_goals": act_hg,
                    "away_goals": act_ag,
                    "result": act_res,
                    "home_shots": hist_means.get("home_shots", 12.0),
                    "away_shots": hist_means.get("away_shots", 10.0),
                    "home_shots_target": hist_means.get("home_shots_target", 4.0),
                    "away_shots_target": hist_means.get("away_shots_target", 3.0),
                    "home_corners": hist_means.get("home_corners", 5.0),
                    "away_corners": hist_means.get("away_corners", 4.0),
                    "home_possession": hist_means.get("home_possession", 50.0),
                    "away_possession": hist_means.get("away_possession", 50.0),
                }
                rolling_history = pd.concat([rolling_history, pd.DataFrame([new_row])], ignore_index=True)
                # Rebuild only when history actually grew; upcoming fixtures
                # reuse the cached Elo/team state via build_fixture_features.
                if len(rolling_history) != context_history_len:
                    feature_context = build_feature_context(rolling_history)
                    context_history_len = len(rolling_history)
            else:

                pred_item["actual_score"] = "-"
                pred_item["status"] = "Upcoming"

            predictions.append(pred_item)

        # Issue #76: resolve the share-based draw rule once for the whole
        # served population, then decide every outcome and its scoreline with
        # that one rule. This is the population the forecast artifact shows.
        if pending:
            proba_matrix = np.vstack([item["probas"] for item in pending])
            missing_flags = np.array([item["odds_missing"] for item in pending], dtype=float)
            draw_rule = resolve_draw_rule(proba_matrix, missing_flags)
            for item in pending:
                fav_idx = favor_outcome_from_proba(
                    item["probas"], odds_missing=item["odds_missing"], rule=draw_rule
                )
                pred_scores = self.best_model.predict_scoreline(item["X"], draw_rule=draw_rule)[0]
                pred_item = predictions[item["index"]]
                pred_item["predicted_outcome"] = (
                    "Away Win" if fav_idx == 0 else ("Draw" if fav_idx == 1 else "Home Win")
                )
                pred_item["predicted_score"] = f"{pred_scores[0]} - {pred_scores[1]}"
                pred_item["pred_home_goals"] = pred_scores[0]
                pred_item["pred_away_goals"] = pred_scores[1]
            self.resolved_draw_rule = draw_rule
        else:
            draw_rule = resolve_draw_rule(np.zeros((0, 3)), np.zeros(0))
            self.resolved_draw_rule = draw_rule

        pred_df = pd.DataFrame(predictions)

        # Issue #76 gate: the served forecast set must honour the draw doctrine.
        # The band was previously enforced only on the validation slice, which
        # is how a 13.4% served share shipped while every gate stayed green.
        self.served_draw_share = assert_served_draw_share(pred_df)
        self._record_served_draw_rule()

        # Export CSV (flat top-3 columns; the object column holds dicts)
        os.makedirs(DATA_DIR, exist_ok=True)
        csv_path = os.path.join(DATA_DIR, "predictions_2026_2027.csv")
        csv_df = expand_top_scorelines_column(pred_df)
        csv_df.to_csv(csv_path, index=False)
        logger.info(f"      - Exported CSV to: {csv_path}")

        # Export Markdown (same flat frame, so CSV and MD can never drift)
        md_path = os.path.join(DATA_DIR, "predictions_2026_2027.md")
        self._export_markdown_report(csv_df, md_path)
        logger.info(f"      - Exported Markdown summary to: {md_path}")

        return pred_df

    def _export_markdown_report(self, df: pd.DataFrame, output_path: str):
        """Creates a formatted markdown document summarizing the predictions."""
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("# Premier League 2026/2027 Season Match Predictions\n\n")
            f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Primary Prediction Engine: **{self.best_model_name}**\n\n")

            f.write("## Model Performance Benchmark Summary\n\n")
            bench_data = []
            for m_name, m_vals in self.metrics.items():
                quality = m_vals.get("scoreline_quality") or {}
                bench_data.append([
                    m_name,
                    f"{m_vals['accuracy']*100:.1f}%",
                    f"{m_vals['macro_f1']:.3f}",
                    f"{m_vals['log_loss']:.3f}",
                    f"{m_vals['avg_goal_mae']:.2f}",
                    f"{m_vals['within_1_goal_acc']*100:.1f}%",
                    f"{float(quality.get('kl_divergence', 0.0)):.4f}",
                    f"{float(quality.get('argmax_variety', 0.0))*100:.1f}%",
                ])
            headers = ["Model", "Accuracy", "Macro F1", "Log Loss", "Goal MAE", "Within 1 Goal Acc",
                       "Scoreline KL", "Variety"]
            f.write(tabulate(bench_data, headers=headers, tablefmt="github"))
            f.write("\n\n")
            f.write("Scoreline quality is measured on the held-out evaluation tail: KL divergence "
                    "(natural log, 6x6 grid capped at 5 goals, lower is better) between empirical and "
                    "predicted scoreline distributions, plus argmax-variety (share of argmax picks outside "
                    "the four most frequent predicted scorelines, higher means more varied). ")
            prod_quality = (self.metrics.get(self.best_model_name, {}).get("scoreline_quality") or {})
            f.write(f"Production ({self.best_model_name}): KL "
                    f"{float(prod_quality.get('kl_divergence', 0.0)):.4f}, variety "
                    f"{float(prod_quality.get('argmax_variety', 0.0))*100:.1f}% "
                    f"over {int(prod_quality.get('n_matches', 0))} matches.\n")
            f.write("\n---\n\n")

            f.write("## Season Fixtures and Forecasts\n\n")
            for gw, gw_matches in df.groupby("gameweek"):
                f.write(f"### Gameweek {gw}\n\n")
                tbl_rows = []
                for _, r in gw_matches.iterrows():
                    tbl_rows.append([
                        r["date"],
                        r["home_team"],
                        r["predicted_score"],
                        r["away_team"],
                        format_top_scorelines_cell(r),
                        f"{r['home_win_prob']}%",
                        f"{r['draw_prob']}%",
                        f"{r['away_win_prob']}%",
                        r["predicted_outcome"],
                        r["status"],
                    ])
                gw_headers = ["Date", "Home", "Most likely", "Away", "Top 3", "Home %", "Draw %", "Away %", "Fav Outcome", "Status"]
                f.write(tabulate(tbl_rows, headers=gw_headers, tablefmt="github"))
                f.write("\n\n")

    def predict_custom_match(self, home_team: str, away_team: str, match_date: Optional[datetime] = None) -> Dict[str, Any]:
        """Instant prediction for an arbitrary matchup between two clubs."""
        if self.best_model is None:
            self.train_and_evaluate()
        if self.raw_historical is None or self.raw_historical.empty:
            # Fast-load path (load_model only) may skip history; load it now.
            self.load_data()
        if self.odds_df is None:
            try:
                from src.odds_loader import load_odds_frame

                self.odds_df = load_odds_frame(offline=True)
            except FileNotFoundError:
                self.odds_df = None
        from src.validation import assert_model_compatible, canonical_team

        assert_model_compatible(self.best_model, strict=True)
        ht_std = canonical_team(home_team)
        at_std = canonical_team(away_team)
        if ht_std == at_std:
            raise ValueError("Home and away clubs must differ.")
        m_date = match_date or datetime.now()

        market = self.resolve_serving_odds(ht_std, at_std, m_date)
        X_match = build_fixture_features(
            ht_std, at_std, m_date, self.raw_historical,
            odds_row=market, odds_df=self.odds_df,
        )
        probas = self.best_model.predict_outcome_proba(X_match)[0]
        draw_rule = self._served_draw_rule()
        pred_scores = self.best_model.predict_scoreline(X_match, draw_rule=draw_rule)[0]
        exp_hg, exp_ag = self.best_model.predict_expected_goals(X_match)

        p_away, p_draw, p_home = probas[0], probas[1], probas[2]
        fav_idx = favor_outcome_from_proba(
            probas, odds_missing=float(X_match["odds_missing"].iloc[0]), rule=draw_rule
        )
        fav_outcome = "Away Win" if fav_idx == 0 else ("Draw" if fav_idx == 1 else "Home Win")

        rounded_probs = _round_probabilities([float(p_home), float(p_draw), float(p_away)])
        return {
            "home_team": ht_std,
            "away_team": at_std,
            "match_date": m_date.strftime("%Y-%m-%d"),
            "predicted_score": f"{pred_scores[0]} - {pred_scores[1]}",
            "pred_home_goals": pred_scores[0],
            "pred_away_goals": pred_scores[1],
            "expected_home_goals": round(float(exp_hg[0]), 2),
            "expected_away_goals": round(float(exp_ag[0]), 2),
            "home_win_prob": rounded_probs[0],
            "draw_prob": rounded_probs[1],
            "away_win_prob": rounded_probs[2],
            "predicted_outcome": fav_outcome,
            "model_used": self.best_model_name,
            "market_home_prob": round(100 * market["odds_implied_home"], 1) if market else None,
            "market_draw_prob": round(100 * market["odds_implied_draw"], 1) if market else None,
            "market_away_prob": round(100 * market["odds_implied_away"], 1) if market else None,
            "market_missing": market is None,
        }
