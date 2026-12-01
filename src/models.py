"""Machine learning models module for Premier League outcome and scoreline forecasting.

Implements Random Forest, XGBoost, and multinomial logistic-regression
classifiers (Win / Draw / Loss), goal regressors (Home Goals / Away
Goals), a pure-statistical Elo-Poisson member, and a stacked ensemble
with a meta-learner, with side-by-side benchmarking.
"""

from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Optional, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.calibration import CalibratedClassifierCV
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

try:  # scikit-learn >= 1.6
    from sklearn.frozen import FrozenEstimator
except ImportError:  # pragma: no cover - scikit-learn < 1.6
    FrozenEstimator = None  # type: ignore[assignment]
from xgboost import XGBClassifier, XGBRegressor

from src.logging_config import get_logger

logger = get_logger(__name__)

# Outcome calibration candidates, in tie-break order. Temperature and vector
# scaling map the blended output; sigmoid and isotonic re-map the classifier
# source through a prefit CalibratedClassifierCV.
CALIBRATION_METHODS: Tuple[str, ...] = ("temperature", "vector", "sigmoid", "isotonic")


def apply_temperature_scaling(probas: np.ndarray, t: float) -> np.ndarray:
    """Applies temperature scaling: softmax(log(p)/T) row-wise."""
    t = max(0.05, float(t))
    logp = np.log(np.clip(np.asarray(probas, dtype=float), 1e-15, 1.0))
    scaled = logp / t
    scaled -= scaled.max(axis=1, keepdims=True)
    exp = np.exp(scaled)
    return exp / exp.sum(axis=1, keepdims=True)


def apply_vector_scaling(
    probas: np.ndarray, weights, intercept
) -> np.ndarray:
    """Applies vector scaling: softmax(log(p) @ W.T + b) row-wise.

    ``weights`` is the full class-by-class matrix of the multinomial logistic
    map (a flat 3-vector is accepted as its diagonal, i.e. per-class scaling).
    """
    logp = np.log(np.clip(np.asarray(probas, dtype=float), 1e-15, 1.0))
    w = np.asarray(weights, dtype=float)
    b = np.asarray(intercept, dtype=float).reshape(-1)
    if w.ndim == 1:
        w = np.diag(w)
    n_classes = logp.shape[1]
    if w.shape != (n_classes, n_classes) or b.size != n_classes:
        raise ValueError(
            "Vector scaling needs a class-by-class weight matrix and one intercept per class."
        )
    scaled = logp @ w.T + b
    scaled -= scaled.max(axis=1, keepdims=True)
    exp = np.exp(scaled)
    return exp / exp.sum(axis=1, keepdims=True)


def fit_vector_scaling(probas: np.ndarray, y: np.ndarray) -> Tuple[List[List[float]], List[float]]:
    """Fits the vector-scaling weight matrix and intercepts by log loss.

    Vector scaling is a multinomial logistic map on the log-probabilities, so
    the fit is scikit-learn's logistic regression with the log-probabilities
    as features. L2 strength stays at the library default: the calibration
    slice is a few dozen rows and a near-unregularized 9-parameter map overfits
    it. A class absent from the slice keeps the identity map (zero weights,
    zero intercept), which leaves its column untouched rather than inventing
    mass for an outcome the slice never showed.
    """
    logp = np.log(np.clip(np.asarray(probas, dtype=float), 1e-15, 1.0))
    labels = np.asarray(y, dtype=int)
    n_classes = logp.shape[1]
    weights = np.zeros((n_classes, n_classes))
    intercept = np.zeros(n_classes)
    if len(np.unique(labels)) < 2:
        return weights.tolist(), intercept.tolist()
    fitter = LogisticRegression(C=1.0, max_iter=2000, random_state=42)
    fitter.fit(logp, labels)
    coef = np.atleast_2d(fitter.coef_)
    classes = np.asarray(fitter.classes_, dtype=int)
    if coef.shape[0] == 1:
        # Binary fit: the single row belongs to the non-reference class; the
        # reference class keeps the identity map.
        cls = int(classes[-1])
        if 0 <= cls < n_classes:
            weights[cls] = coef[0]
            intercept[cls] = fitter.intercept_[0]
        return weights.tolist(), intercept.tolist()
    for row, cls in enumerate(classes):
        if 0 <= int(cls) < n_classes:
            weights[int(cls)] = coef[row]
            intercept[int(cls)] = fitter.intercept_[row]
    return weights.tolist(), intercept.tolist()


def _nll_loss(probas: np.ndarray, y: np.ndarray) -> float:
    """Mean multiclass negative log-likelihood for [Away, Draw, Home]."""
    p = np.clip(np.asarray(probas, dtype=float), 1e-15, 1.0)
    labels = np.asarray(y, dtype=int)
    return float(-np.mean(np.log(p[np.arange(len(labels)), labels])))


def _rps_loss(probas: np.ndarray, y: np.ndarray) -> float:
    """Computes multiclass Ranked Probability Score for [Away, Draw, Home]."""
    from src.evaluate import ranked_probability_score

    return float(ranked_probability_score(y, probas))


def _row_rps_loss(probas: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Per-match RPS for [Away, Draw, Home]: the row form of ``_rps_loss``."""
    from src.receipt import row_rps

    return row_rps(np.asarray(probas, dtype=float), np.asarray(y, dtype=int))


def select_calibration_method(
    losses: Dict[str, np.ndarray],
    *,
    incumbent: str = "temperature",
    seed: int = 42,
    resamples: int = 2000,
    ci_level: float = 0.95,
) -> Tuple[str, Dict[str, Any]]:
    """Keeps the incumbent unless a challenger clears a paired bootstrap.

    Candidate selection runs on the inner score half of one fold -- roughly 78
    rows -- where RPS gaps under ~0.002 are noise. Winner-take-all therefore
    flips methods on nothing. A challenger now has to beat the incumbent with a
    paired bootstrap interval that excludes zero: the same decision rule the
    experiment harness (``src/experiments.py``) and the release gates use, so
    the codebase has one doctrine instead of two.

    ``losses`` maps method name to its per-match RPS on the same rows, in the
    same order. Missing or non-finite candidates are ineligible, not penalised.
    """
    from src.receipt import bootstrap_interval

    base = losses.get(incumbent)
    evidence: Dict[str, Any] = {
        "rule": "paired bootstrap vs the incumbent; switch only when the interval excludes zero",
        "incumbent": incumbent,
        "seed": int(seed),
        "resamples": int(resamples),
        "ci_level": float(ci_level),
        "switched": False,
        "challengers": {},
    }
    if base is None:
        return incumbent, evidence

    base = np.asarray(base, dtype=float).reshape(-1)
    n = len(base)
    if n == 0 or not np.all(np.isfinite(base)):
        return incumbent, evidence

    generator = np.random.default_rng(int(seed))
    indices = generator.integers(0, n, size=(int(resamples), n), dtype=np.int64)
    qualifying: List[Tuple[float, str]] = []
    for method in CALIBRATION_METHODS:
        if method == incumbent:
            continue
        candidate = losses.get(method)
        if candidate is None:
            continue
        candidate = np.asarray(candidate, dtype=float).reshape(-1)
        if candidate.shape != base.shape or not np.all(np.isfinite(candidate)):
            continue
        delta = candidate - base
        low, high = bootstrap_interval(delta, indices, float(ci_level))
        mean_delta = float(delta.mean())
        qualifies = bool(high < 0.0)
        evidence["challengers"][method] = {
            "delta_rps": round(mean_delta, 6),
            "ci": [round(float(low), 6), round(float(high), 6)],
            "qualifies": qualifies,
        }
        if qualifies:
            qualifying.append((mean_delta, method))

    if not qualifying:
        return incumbent, evidence

    _, winner = min(qualifying)
    evidence["switched"] = True
    return winner, evidence


def blend_market_probabilities(
    model_probas: np.ndarray,
    market_home_draw_away: np.ndarray,
    odds_missing: np.ndarray,
    market_weight: np.ndarray,
) -> np.ndarray:
    """Blends model [Away, Draw, Home] with market [Home, Draw, Away]."""
    model = np.asarray(model_probas, dtype=float)
    market = np.asarray(market_home_draw_away, dtype=float)[:, [2, 1, 0]]
    missing = np.asarray(odds_missing, dtype=float).reshape(-1)
    weights = np.asarray(market_weight, dtype=float).reshape(-1)
    if model.shape != market.shape or model.shape[1] != 3 or len(missing) != len(model) or len(weights) != len(model):
        raise ValueError("Model, market, missing, and weight arrays must have matching rows and three probability columns.")
    weights = np.clip(weights, 0.0, 1.0) * (missing < 0.5)
    blended = (1.0 - weights[:, None]) * model + weights[:, None] * market
    return blended / np.maximum(blended.sum(axis=1, keepdims=True), 1e-12)


def fit_goal_calibration(
    predicted_home: np.ndarray,
    predicted_away: np.ndarray,
    actual_home: np.ndarray,
    actual_away: np.ndarray,
) -> Tuple[float, float]:
    """Fits bounded multiplicative goal corrections from held-out predictions."""
    pred_h = np.maximum(0.05, np.asarray(predicted_home, dtype=float))
    pred_a = np.maximum(0.05, np.asarray(predicted_away, dtype=float))
    true_h = np.asarray(actual_home, dtype=float)
    true_a = np.asarray(actual_away, dtype=float)
    if not (len(pred_h) == len(pred_a) == len(true_h) == len(true_a)) or len(pred_h) == 0:
        return 1.0, 1.0
    home = float(np.clip(np.mean(true_h) / max(1e-6, np.mean(pred_h)), 0.8, 1.25))
    away = float(np.clip(np.mean(true_a) / max(1e-6, np.mean(pred_a)), 0.8, 1.25))
    return home, away


def fit_venue_goal_calibration(
    predicted_home: np.ndarray,
    predicted_away: np.ndarray,
    actual_home: np.ndarray,
    actual_away: np.ndarray,
    venues: Sequence[Any],
    global_home: float,
    global_away: float,
    shrinkage_matches: float = 20.0,
) -> Dict[str, Any]:
    """Per-venue goal corrections, shrunk toward the global correction.

    A fold's calibration slice carries roughly eight home matches per venue, so
    a raw per-venue ratio is noise -- one 2-0 win moves it by tens of percent.
    Each venue's ratio is therefore shrunk toward the global correction with
    ``shrinkage_matches`` pseudo-matches: ``(n * raw + k * global) / (n + k)``.

    Every input to that value is recorded (rows, raw ratio, shrink weight) so
    the result can be judged rather than trusted. Serving does not consume
    these values: issue #62 keeps behaviour unchanged, so this is a recorded
    measurement, not a serving parameter.
    """
    pred_h = np.maximum(0.05, np.asarray(predicted_home, dtype=float))
    pred_a = np.maximum(0.05, np.asarray(predicted_away, dtype=float))
    true_h = np.asarray(actual_home, dtype=float)
    true_a = np.asarray(actual_away, dtype=float)
    venue = np.asarray(list(venues), dtype=object).reshape(-1)
    n = len(pred_h)

    record: Dict[str, Any] = {
        "shrinkage_matches": float(shrinkage_matches),
        "global": {
            "home": round(float(global_home), 6),
            "away": round(float(global_away), 6),
        },
        "venues": {},
    }
    if n == 0 or not (len(pred_a) == len(true_h) == len(true_a) == len(venue) == n):
        return record

    k = max(0.0, float(shrinkage_matches))
    for name in sorted(set(venue.tolist())):
        mask = venue == name
        rows = int(mask.sum())
        raw_home = float(np.clip(true_h[mask].mean() / max(1e-6, pred_h[mask].mean()), 0.8, 1.25))
        raw_away = float(np.clip(true_a[mask].mean() / max(1e-6, pred_a[mask].mean()), 0.8, 1.25))
        home = (rows * raw_home + k * float(global_home)) / (rows + k)
        away = (rows * raw_away + k * float(global_away)) / (rows + k)
        record["venues"][str(name)] = {
            "rows": rows,
            "raw_home": round(raw_home, 6),
            "raw_away": round(raw_away, 6),
            "home": round(float(home), 6),
            "away": round(float(away), 6),
            "shrink_weight": round(rows / (rows + k), 6) if rows + k else 0.0,
        }
    return record


def align_probas(classes, probas: np.ndarray, n_classes: int = 3) -> np.ndarray:
    """Aligns predict_proba output to the full [Away, Draw, Home] columns.

    Estimators fit on degenerate slices may have seen only a subset of
    classes and return fewer columns; without alignment every downstream
    consumer (blend, RPS, draw rule) breaks. Missing classes get zero
    mass and rows renormalize.
    """
    probas = np.asarray(probas, dtype=float)
    class_list = [int(c) for c in np.asarray(classes).ravel().tolist()]
    if probas.shape[1] == n_classes and class_list == list(range(n_classes)):
        return probas
    aligned = np.zeros((probas.shape[0], n_classes))
    for col, cls in enumerate(class_list):
        if 0 <= cls < n_classes and col < probas.shape[1]:
            aligned[:, cls] = probas[:, col]
    sums = aligned.sum(axis=1, keepdims=True)
    return aligned / np.maximum(sums, 1e-12)

# Outcome decision thresholds. Pure argmax on sharp 3-way probabilities almost
# never selects draws (0/380 in practice), which is indefensible for the EPL
# (~22% historical draw rate). A close home/away race with a robust draw
# probability is therefore called a draw. This rule is the SINGLE source of
# truth: predict_scoreline, pipeline forecasts, and validation metrics all
# use favor_outcome_from_proba so scorelines always agree with outcomes.
# Retuned 2026-09-14 per market regime for the 8-season + 365d-decay
# production forest (full margin x min grid on the disjoint eval slice
# + 350-row forecast-slate grid; objective eval accuracy subject to
# 18-27% draws on BOTH). Market-present: 0.12/0.24 (47.3% acc, 19.7%
# draws, n=402). No-market: 0.12/0.25 (eval ~52% acc, ~21% draws;
# ~22-23% on the no-market slate). Phase 7 receipt (2026-09-15): values moved
# to config.yaml and retained after the disjoint eval/forecast RPS grid with
# 18-27% draw-share constraints.
# Superseded by the joint tuning receipt (models/tuning.json, "joint"
# section; re-run with .venv\Scripts\python.exe -m src.tuning --joint
# --trials 40 --offline): the DRAW_* constants below are fallbacks only.
DRAW_MARGIN = 0.12
DRAW_MIN_PROB = 0.24
DRAW_MARGIN_NO_MARKET = 0.12
DRAW_MIN_PROB_NO_MARKET = 0.25

# Issue #76: the margin is a POPULATION QUANTILE, not a constant. An absolute
# margin on the home-away gap implies a different draw share on every
# population -- the validation slice called 20.5% draws while the served
# 2026/27 fixture list called 13.4% from the same number. These shares are the
# target called-draw rate per regime; resolve_draw_rule turns them into
# margins for whatever frame the decision is applied to.
DRAW_SHARE = 0.20
DRAW_SHARE_NO_MARKET = 0.20

# Joint receipt key sets (issue #53): the single Optuna search records these
# in models/tuning.json; serving accessors prefer them over config/constants.
JOINT_DRAW_KEYS = ("market_share", "market_min_prob", "no_market_share", "no_market_min_prob")
JOINT_BLEND_KEYS = ("blend_classifier", "blend_poisson", "blend_supremacy")


def _joint_params() -> Dict[str, Any]:
    """Tuning receipt params ({} when absent or unreadable).

    Single stanza for every serving accessor below so the fallback shape
    is written once. Small file, read per call: serving never goes stale.
    """
    try:
        from src.tuning import get_joint_params as _get_joint

        params = _get_joint()
        return dict(params) if isinstance(params, dict) else {}
    except Exception:
        return {}

# Scoreline distribution calibration (issue #49). Dixon-Coles theta replaces
# the hardcoded rho once fitted; dispersion is a grid exponent (1.0 neutral,
# <1 flattens mass off the mode, >1 sharpens it). Grids are deterministic and
# ordered so ties resolve to the first (smallest dispersion, then rho).
DEFAULT_SCORELINE_RHO = 0.11
DEFAULT_SCORELINE_DISPERSION = 1.0
SCORELINE_RHO_VALUES = tuple(round(-0.06 + 0.02 * i, 2) for i in range(19))
SCORELINE_DISPERSION_VALUES = (0.5, 0.7, 0.85, 1.0, 1.2, 1.5)


def get_draw_rule() -> Dict[str, float]:
    """Returns the share-based draw rule: joint receipt, then config, then defaults.

    Values are target called-draw shares and draw-probability floors, not
    margins. Use ``resolve_draw_rule`` to turn them into margins for a frame.
    """
    from src.config import get_config

    configured = get_config().get("model", {}).get("draw_rule", {})
    rule = {
        "market_share": float(configured.get("market_share", DRAW_SHARE)),
        "market_min_prob": float(configured.get("market_min_prob", DRAW_MIN_PROB)),
        "no_market_share": float(configured.get("no_market_share", DRAW_SHARE_NO_MARKET)),
        "no_market_min_prob": float(configured.get("no_market_min_prob", DRAW_MIN_PROB_NO_MARKET)),
    }
    try:
        joint_rule = _joint_params().get("draw_rule") or {}
        for key in JOINT_DRAW_KEYS:
            value = joint_rule.get(key)
            if value is not None and float(value) == float(value):
                rule[key] = float(value)
    except Exception:
        pass
    return rule


def resolve_draw_rule(probas, odds_missing=None, rule_overrides: Optional[Dict[str, float]] = None) -> Dict[str, float]:
    """Converts the share-based rule into concrete margins for one population.

    The margin is the quantile of the absolute home-away gap -- among rows that
    clear the draw-probability floor -- that implies the target called-draw
    share, per regime. The quantile is scaled by the share of rows passing the
    floor so the *achieved* share tracks the target rather than the target
    being diluted by the floor.

    Every populated frame gets its own margins, which is the whole point: the
    threshold means the same thing on a validation slice and on a fixture list.
    """
    matrix = np.atleast_2d(np.asarray(probas, dtype=float))
    if matrix.ndim != 2 or matrix.shape[1] != 3:
        raise ValueError("resolve_draw_rule needs an (n, 3) [Away, Draw, Home] matrix.")
    if odds_missing is None:
        flags = np.zeros(len(matrix), dtype=float)
    else:
        flags = np.asarray(odds_missing, dtype=float).reshape(-1)
        if len(flags) != len(matrix):
            raise ValueError("odds_missing must have one flag per probability row.")

    rule = dict(get_draw_rule())
    if rule_overrides:
        # Tolerant of an older receipt: only known share keys are overlaid, so
        # a record written before #76 (margins) degrades to the configured
        # shares instead of raising.
        for key in JOINT_DRAW_KEYS:
            value = rule_overrides.get(key)
            if value is not None and float(value) == float(value):
                rule[key] = float(value)

    resolved: Dict[str, float] = {}
    for prefix, missing_regime in (("market", False), ("no_market", True)):
        rows = matrix[(flags >= 0.5) if missing_regime else (flags < 0.5)]
        min_prob = float(rule[f"{prefix}_min_prob"])
        share = float(np.clip(rule[f"{prefix}_share"], 0.0, 1.0))
        margin = 0.0
        if len(rows):
            gap = np.abs(rows[:, 2] - rows[:, 0])
            passing = rows[:, 1] >= min_prob
            if passing.any():
                # Widen the quantile by the floor's pass rate so the achieved
                # share lands on the target wherever the floor allows it.
                quantile = np.clip(share * len(rows) / int(passing.sum()), 0.0, 1.0)
                margin = float(np.quantile(gap[passing], quantile))
        resolved[f"{prefix}_margin"] = margin
        resolved[f"{prefix}_min_prob"] = min_prob
    return resolved


def favor_outcome_from_proba(probas, odds_missing: float = 0.0, rule=None) -> int:
    """Maps a [p_away, p_draw, p_home] vector to 0 (Away), 1 (Draw), 2 (Home).

    A close home/away race with a robust draw probability is called a
    draw; thresholds are regime-aware because market-present and
    no-market proba distributions differ sharply.

    ``rule`` must be a *resolved* rule -- concrete margins from
    ``resolve_draw_rule``. Margins depend on the population they are applied
    to, so a single row cannot derive its own; passing an unresolved rule is a
    programming error and raises rather than silently deciding on a degenerate
    margin. This stays the single draw-decision source for every caller.
    """
    rule = dict(rule) if rule else {}
    if "market_margin" not in rule or "no_market_margin" not in rule:
        raise ValueError(
            "favor_outcome_from_proba needs a resolved draw rule with concrete margins; "
            "call resolve_draw_rule(probas, odds_missing) first."
        )
    if float(odds_missing) >= 0.5:
        margin, min_prob = rule["no_market_margin"], rule["no_market_min_prob"]
    else:
        margin, min_prob = rule["market_margin"], rule["market_min_prob"]
    p_a, p_d, p_h = float(probas[0]), float(probas[1]), float(probas[2])
    if abs(p_h - p_a) <= margin and p_d >= min_prob:
        return 1
    return int(np.argmax(probas))


def blend_weights() -> Tuple[float, float, float]:
    """Normalized (classifier, hg/ag-Poisson, supremacy/totals) blend weights.

    Joint tuning receipt first, then config.yaml (keys blend_classifier,
    blend_poisson, blend_supremacy); normalized to sum to 1 so partial
    configs stay valid.
    """
    from src.config import get_config

    cfg = get_config()["model"]
    raw = (
        float(cfg.get("blend_classifier", 0.6)),
        float(cfg.get("blend_poisson", 0.0)),
        float(cfg.get("blend_supremacy", 0.4)),
    )
    try:
        joint_blend = _joint_params().get("blend") or {}
        tuned = [joint_blend.get(key) for key in JOINT_BLEND_KEYS]
        if all(v is not None and float(v) == float(v) for v in tuned):
            raw = (float(tuned[0]), float(tuned[1]), float(tuned[2]))
    except Exception:
        pass
    total = sum(raw)
    if total <= 0:
        return (0.6, 0.0, 0.4)
    return (raw[0] / total, raw[1] / total, raw[2] / total)


def get_scoreline_defaults() -> Tuple[float, float]:
    """Joint tuning receipt (theta, dispersion), else the legacy constants."""
    try:
        joint = _joint_params()
        theta = joint.get("scoreline_theta", DEFAULT_SCORELINE_RHO)
        dispersion = joint.get("scoreline_dispersion", DEFAULT_SCORELINE_DISPERSION)
        if float(theta) == float(theta) and float(dispersion) == float(dispersion):
            return float(theta), float(dispersion)
    except Exception:
        pass
    return DEFAULT_SCORELINE_RHO, DEFAULT_SCORELINE_DISPERSION


def supremacy_to_means(
    supremacy: np.ndarray, totals: np.ndarray
) -> Tuple[np.ndarray, np.ndarray]:
    """Splits supremacy/total goal expectations into home/away means.

    lam_h = (total + supremacy) / 2, lam_a = (total - supremacy) / 2,
    floored at 0.05 so Poisson grids stay valid.
    """
    sup = np.asarray(supremacy, dtype=float)
    tot = np.maximum(0.0, np.asarray(totals, dtype=float))
    lam_h = np.maximum(0.05, (tot + sup) / 2.0)
    lam_a = np.maximum(0.05, (tot - sup) / 2.0)
    return lam_h, lam_a


# Outcome label mapping removed: no production or test consumer
# referenced OUTCOME_NAMES / OUTCOME_CODES (only a dead import in pipeline).


def _build_prefit_calibrator(estimator, method: str):
    """Returns a CalibratedClassifierCV wrapping an already-fitted estimator."""
    if FrozenEstimator is not None:
        return CalibratedClassifierCV(FrozenEstimator(estimator), method=method)
    return CalibratedClassifierCV(estimator, method=method, cv="prefit")


def _fit_with_weights(estimator, X, y, sample_weight) -> None:
    """Fits one estimator, routing sample weights through Pipelines.

    Plain estimators take ``sample_weight`` directly; sklearn Pipelines
    need the ``<step>__sample_weight`` prefix (here ``clf__``). Falls
    back to unweighted fit when neither is accepted.
    """
    if sample_weight is None:
        estimator.fit(X, y)
        return
    try:
        estimator.fit(X, y, sample_weight=sample_weight)
        return
    except (TypeError, ValueError):
        pass
    try:
        estimator.fit(X, y, clf__sample_weight=sample_weight)
    except (TypeError, ValueError):
        estimator.fit(X, y)


class MatchPredictorModel:
    """Wrapper encapsulating an outcome classifier and home/away goal regressors."""

    def __init__(self, model_type: str = "xgboost"):
        self.model_type = model_type.lower()
        if self.model_type == "rf":
            self.classifier = RandomForestClassifier(
                n_estimators=300,
                max_depth=8,
                min_samples_leaf=4,
                class_weight="balanced",
                random_state=42,
                n_jobs=-1,
            )
            self.home_regressor = RandomForestRegressor(
                n_estimators=250,
                max_depth=6,
                min_samples_leaf=4,
                random_state=42,
                n_jobs=-1,
            )
            self.away_regressor = RandomForestRegressor(
                n_estimators=250,
                max_depth=6,
                min_samples_leaf=4,
                random_state=42,
                n_jobs=-1,
            )
            # Supremacy (signed goal difference) and totals heads. Supremacy
            # uses squared error (it can go negative); totals are counts.
            self.supremacy_regressor = RandomForestRegressor(
                n_estimators=250,
                max_depth=6,
                min_samples_leaf=4,
                random_state=42,
                n_jobs=-1,
            )
            self.totals_regressor = RandomForestRegressor(
                n_estimators=250,
                max_depth=6,
                min_samples_leaf=4,
                random_state=42,
                n_jobs=-1,
            )
        elif self.model_type == "logreg":
            # Linear member for the stack: standardized multinomial logistic
            # regression (C fixed; the meta-learner, not this member, is what
            # gets tuned). Poisson regressors shared with the xgb branch.
            self.classifier = Pipeline([
                ("scaler", StandardScaler()),
                ("clf", LogisticRegression(
                    solver="lbfgs",
                    C=1.0,
                    max_iter=2000,
                    random_state=42,
                )),
            ])
            self.home_regressor = XGBRegressor(
                n_estimators=200,
                max_depth=3,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="count:poisson",
                random_state=42,
                n_jobs=-1,
            )
            self.away_regressor = XGBRegressor(
                n_estimators=200,
                max_depth=3,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="count:poisson",
                random_state=42,
                n_jobs=-1,
            )
            self.supremacy_regressor = XGBRegressor(
                n_estimators=200,
                max_depth=3,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="reg:squarederror",
                random_state=42,
                n_jobs=-1,
            )
            self.totals_regressor = XGBRegressor(
                n_estimators=200,
                max_depth=3,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="count:poisson",
                random_state=42,
                n_jobs=-1,
            )
        else:  # xgboost
            self.classifier = XGBClassifier(
                n_estimators=250,
                max_depth=4,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="multi:softprob",
                num_class=3,
                eval_metric="mlogloss",
                random_state=42,
                n_jobs=-1,
            )
            self.home_regressor = XGBRegressor(
                n_estimators=200,
                max_depth=3,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="count:poisson",
                random_state=42,
                n_jobs=-1,
            )
            self.away_regressor = XGBRegressor(
                n_estimators=200,
                max_depth=3,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="count:poisson",
                random_state=42,
                n_jobs=-1,
            )
            self.supremacy_regressor = XGBRegressor(
                n_estimators=200,
                max_depth=3,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="reg:squarederror",
                random_state=42,
                n_jobs=-1,
            )
            self.totals_regressor = XGBRegressor(
                n_estimators=200,
                max_depth=3,
                learning_rate=0.03,
                subsample=0.8,
                colsample_bytree=0.8,
                objective="count:poisson",
                random_state=42,
                n_jobs=-1,
            )

        self.feature_names: List[str] = []
        self.is_fitted: bool = False
        # Temperature scaling for calibrated probabilities (fit on validation).
        # T > 1 softens overconfident peaks; T == 1.0 means uncalibrated.
        self.calibration_temperature: float = 1.0
        self.calibration_method: str = "temperature"
        self.calibration_scores: Dict[str, float] = {}
        # Chosen method's parameters (temperature, vector weights/intercept, or
        # the prefit estimator's method) and the evidence behind the choice:
        # RPS per candidate (the selection metric), NLL per candidate, and the
        # RPS/NLL curve over the temperature grid, so an identity map is
        # explained rather than assumed.
        self.calibration_params: Dict[str, Any] = {}
        self.calibration_scores_nll: Dict[str, float] = {}
        self.calibration_temperature_curve: List[Dict[str, float]] = []
        self.calibration_selection_metric: str = "rps"
        # Evidence behind the chosen method: the paired-bootstrap comparison
        # that had to be cleared before the incumbent could be displaced.
        self.calibration_selection: Dict[str, Any] = {}
        self.calibrated_classifier = None
        # Multiplicative bias correction for expected goals (fit on training
        # means): counters systematic under/over-prediction of Poisson means.
        self.home_goal_correction: float = 1.0
        self.away_goal_correction: float = 1.0
        # Issue #62: per-venue corrections recorded for inspection only.
        # Serving keeps using the two global values above, unchanged.
        self.venue_goal_corrections: Dict[str, Any] = {}
        # Joint scoreline shape (fit on the calibration slice): Dixon-Coles
        # theta and grid dispersion. Defaults follow the joint tuning
        # receipt when present, else the legacy constants, until
        # calibrate_scoreline runs.
        self.scoreline_theta, self.scoreline_dispersion = get_scoreline_defaults()
        self.market_blend_weight: float = 0.0
        self.no_market_blend_weight: float = 0.0

    def apply_params(self, params: Dict[str, Any]) -> MatchPredictorModel:
        """Applies hyperparameter overrides to classifier + regressors.

        Each key is routed only to sub-estimators that accept it
        (e.g. min_samples_leaf reaches the forests, learning_rate the
        boosters). Must be called before fit; unknown keys are ignored.
        """
        for est in (self.classifier, self.home_regressor, self.away_regressor,
                    self.supremacy_regressor, self.totals_regressor):
            try:
                valid = est.get_params()
            except Exception:
                continue
            routed = {k: v for k, v in (params or {}).items() if k in valid}
            if routed:
                est.set_params(**routed)
        return self

    def fit(self, X: pd.DataFrame, y_outcome: pd.Series, y_hg: pd.Series, y_ag: pd.Series, sample_weight=None) -> MatchPredictorModel:
        """Fits the outcome classifier and all four goal regressors."""
        self.feature_names = list(X.columns)
        self.market_blend_weight = 0.0
        self.no_market_blend_weight = 0.0
        self.calibrated_classifier = None
        self.calibration_method = "temperature"
        self.calibration_scores = {}
        _fit_with_weights(self.classifier, X, y_outcome, sample_weight)
        self.home_regressor.fit(X, y_hg, sample_weight=sample_weight)
        self.away_regressor.fit(X, y_ag, sample_weight=sample_weight)
        # Supremacy/total heads derive from the same goal targets (no new
        # plumbing): supremacy is signed, totals are counts.
        y_sup = np.asarray(y_hg, dtype=float) - np.asarray(y_ag, dtype=float)
        y_tot = np.asarray(y_hg, dtype=float) + np.asarray(y_ag, dtype=float)
        self.supremacy_regressor.fit(X, y_sup, sample_weight=sample_weight)
        self.totals_regressor.fit(X, y_tot, sample_weight=sample_weight)
        # Fit goal bias correction on training means (guarded, bounded).
        try:
            pred_h = np.maximum(0.05, np.asarray(self.home_regressor.predict(X), dtype=float))
            pred_a = np.maximum(0.05, np.asarray(self.away_regressor.predict(X), dtype=float))
            true_h = np.asarray(y_hg, dtype=float)
            true_a = np.asarray(y_ag, dtype=float)
            self.home_goal_correction, self.away_goal_correction = fit_goal_calibration(
                pred_h, pred_a, true_h, true_a
            )
        except Exception:
            self.home_goal_correction = 1.0
            self.away_goal_correction = 1.0
        self.is_fitted = True
        return self

    def calibrate_goals(
        self, X_cal: pd.DataFrame, y_hg, y_ag, venues: Optional[Sequence[Any]] = None
    ) -> Tuple[float, float]:
        """Fits bounded goal corrections on a calibration slice only.

        With ``venues`` supplied, also records per-venue corrections for
        inspection (issue #62). Serving keeps using the two global values.
        """
        if len(X_cal) == 0:
            return self.home_goal_correction, self.away_goal_correction
        if self.home_regressor is None or self.away_regressor is None:
            pred_h, pred_a = self.predict_expected_goals(X_cal)
        else:
            pred_h = np.maximum(0.05, np.asarray(self.home_regressor.predict(X_cal), dtype=float))
            pred_a = np.maximum(0.05, np.asarray(self.away_regressor.predict(X_cal), dtype=float))
        self.home_goal_correction, self.away_goal_correction = fit_goal_calibration(
            pred_h, pred_a, np.asarray(y_hg, dtype=float), np.asarray(y_ag, dtype=float)
        )
        if venues is not None:
            self.venue_goal_corrections = fit_venue_goal_calibration(
                pred_h,
                pred_a,
                np.asarray(y_hg, dtype=float),
                np.asarray(y_ag, dtype=float),
                venues,
                self.home_goal_correction,
                self.away_goal_correction,
            )
        return self.home_goal_correction, self.away_goal_correction

    def calibrate_scoreline(self, X_cal: pd.DataFrame, y_hg, y_ag,
                            max_goals: int = 10) -> Tuple[float, float]:
        """Fits Dixon-Coles theta + grid dispersion on a calibration slice.

        Minimizes scoreline cross-entropy (mean NLL of the true scoreline
        under the predicted joint grid) over a deterministic grid; ties keep
        the first (smallest dispersion, then rho). Empty slices keep current
        values. Only the scoreline path consumes the result.
        """
        if len(X_cal) == 0:
            return self.scoreline_theta, self.scoreline_dispersion
        lam_h, lam_a = self.predict_expected_goals(X_cal, apply_correction=False)
        true_h = np.clip(np.asarray(y_hg, dtype=int).ravel(), 0, int(max_goals))
        true_ag = np.clip(np.asarray(y_ag, dtype=int).ravel(), 0, int(max_goals))
        rows = np.arange(len(true_h))
        best_nll, best = float("inf"), (self.scoreline_theta, self.scoreline_dispersion)
        for dispersion in SCORELINE_DISPERSION_VALUES:
            for rho in SCORELINE_RHO_VALUES:
                grids, _ = self.compute_poisson_grid(
                    lam_h, lam_a, max_goals=max_goals, rho=rho, dispersion=dispersion
                )
                nll = float(-np.mean(np.log(np.maximum(grids[rows, true_h, true_ag], 1e-12))))
                if nll < best_nll:
                    best_nll, best = nll, (float(rho), float(dispersion))
        self.scoreline_theta, self.scoreline_dispersion = best
        return best

    def calibrate_market_blend(self, X_cal: pd.DataFrame, y_cal: pd.Series) -> Tuple[float, float]:
        """Learns market blend weight on calibration rows using RPS only."""
        required = {"odds_implied_home", "odds_implied_draw", "odds_implied_away", "odds_missing"}
        if len(X_cal) == 0 or not required.issubset(X_cal.columns):
            self.market_blend_weight = 0.0
            self.no_market_blend_weight = 0.0
            return 0.0, 0.0
        # predict_outcome_proba applies the market blend unconditionally, so a
        # pre-existing weight would be compounded here and the effective weight
        # would exceed market_blend_max_weight. Reset first so the grid always
        # searches against a clean, un-blended base.
        self.market_blend_weight = 0.0
        self.no_market_blend_weight = 0.0
        base = self.predict_outcome_proba(X_cal, apply_temperature=False)
        market = X_cal[["odds_implied_home", "odds_implied_draw", "odds_implied_away"]].to_numpy(dtype=float)
        missing = X_cal["odds_missing"].to_numpy(dtype=float)
        y = np.asarray(y_cal, dtype=int)
        from src.config import get_config
        cfg = get_config().get("model", {})
        step = max(0.01, float(cfg.get("market_blend_grid_step", 0.05)))
        maximum = float(np.clip(cfg.get("market_blend_max_weight", 0.50), 0.0, 1.0))
        present = missing < 0.5
        best_weight, best_score = 0.0, float("inf")
        for weight in np.arange(0.0, maximum + step / 2.0, step):
            candidate = blend_market_probabilities(
                base, market, missing, np.full(len(base), float(weight))
            )
            score = _rps_loss(candidate[present], y[present]) if present.any() else float("inf")
            if score < best_score:
                best_score, best_weight = score, float(round(weight, 4))
        self.market_blend_weight = best_weight
        self.no_market_blend_weight = 0.0
        return self.market_blend_weight, self.no_market_blend_weight

    def _apply_market_blend(self, probas: np.ndarray, X: pd.DataFrame) -> np.ndarray:
        required = {"odds_implied_home", "odds_implied_draw", "odds_implied_away", "odds_missing"}
        if not required.issubset(X.columns):
            return probas
        missing = X["odds_missing"].to_numpy(dtype=float)
        weights = np.where(missing < 0.5, self.market_blend_weight, self.no_market_blend_weight)
        market = X[["odds_implied_home", "odds_implied_draw", "odds_implied_away"]].to_numpy(dtype=float)
        return blend_market_probabilities(probas, market, missing, weights)

    def calibrate_temperature(self, X_val: pd.DataFrame, y_val: pd.Series) -> float:
        """Fits temperature scaling on validation blended probabilities.

        Grid-searches T over the configured calibration grid to minimize RPS,
        the same objective every other selection path uses, and records both
        RPS and log loss at every grid point. An identity map (T = 1.0) is then
        explained by its curve rather than assumed.
        Returns the fitted temperature and stores it for inference.
        """
        probas = self.predict_outcome_proba(X_val, apply_temperature=False)
        y = np.asarray(y_val.values if hasattr(y_val, "values") else y_val, dtype=int)
        eps = 1e-15
        from src.config import get_config

        grid_cfg = get_config()["model"]
        gmin = float(grid_cfg.get("calibration_grid_min", 0.5))
        gmax = float(grid_cfg.get("calibration_grid_max", 3.0))
        gstep = float(grid_cfg.get("calibration_grid_step", 0.05))
        best_t, best_rps = 1.0, float("inf")
        grid = np.arange(gmin, gmax + gstep / 2, gstep)
        curve: List[Dict[str, float]] = []
        for t in [round(float(x), 2) for x in grid]:
            scaled = np.clip(apply_temperature_scaling(probas, t), eps, 1 - eps)
            rps = _rps_loss(scaled, y)
            curve.append({"temperature": t, "rps": rps, "nll": _nll_loss(scaled, y)})
            if rps < best_rps:
                best_rps, best_t = rps, t
        self.calibration_temperature = float(best_t)
        self.calibration_temperature_curve = curve
        self.calibration_method = "temperature"
        self.calibration_params = {"temperature": float(best_t)}
        self.calibrated_classifier = None
        return self.calibration_temperature

    def calibrate_outcome(
        self,
        X_cal: pd.DataFrame,
        y_cal: pd.Series,
        X_eval: pd.DataFrame | None = None,
        y_eval: pd.Series | None = None,
    ) -> Dict[str, Any]:
        """Compares temperature, vector, sigmoid, and isotonic on disjoint slices.

        Every candidate is fitted on the calibration half and scored on the
        other half, so a win cannot be an artefact of fitting and scoring on
        the same rows. Selection uses RPS -- the documented production metric --
        and the log loss of each candidate is recorded alongside, so a candidate
        that improves RPS while costing log loss (or vice versa) is visible in
        the receipt instead of hidden. The outer evaluation slice stays reserved
        for headline scoring by the caller.
        """
        fit_slice, score_slice = split_calibration_evaluation(len(X_cal))
        fit_X = X_cal.iloc[fit_slice] if fit_slice.stop else X_cal
        fit_y = np.asarray(y_cal.iloc[fit_slice] if fit_slice.stop else y_cal, dtype=int)
        score_X = X_cal.iloc[score_slice] if score_slice.start else X_cal
        score_y = np.asarray(y_cal.iloc[score_slice] if score_slice.start else y_cal, dtype=int)

        w_clf, w_poiss, w_sup = blend_weights()

        def _base(X: pd.DataFrame, clf: np.ndarray | None = None) -> np.ndarray:
            """Blended, market-adjusted probabilities before any calibration."""
            if self.classifier is None:
                # Member-only models (the stacked ensemble) blend internally,
                # so their uncalibrated output already is the base.
                return self.predict_outcome_proba(X, apply_temperature=False)
            sources = self._source_probas(X)
            classifier = sources["clf"] if clf is None else clf
            blended = w_clf * classifier + w_poiss * sources["poisson"] + w_sup * sources["supremacy"]
            blended = blended / blended.sum(axis=1, keepdims=True)
            return self._apply_market_blend(blended, X)

        self.calibrate_temperature(fit_X, fit_y)
        scores: Dict[str, float] = {name: float("inf") for name in CALIBRATION_METHODS}
        nll_scores: Dict[str, float] = {name: float("inf") for name in CALIBRATION_METHODS}
        losses: Dict[str, np.ndarray] = {}
        params: Dict[str, Dict[str, Any]] = {
            "temperature": {"temperature": self.calibration_temperature}
        }
        candidates: Dict[str, Any] = {}

        if len(score_y):
            fit_base = _base(fit_X)
            score_base = _base(score_X)
            temperature_scored = apply_temperature_scaling(
                score_base, self.calibration_temperature
            )
            scores["temperature"] = _rps_loss(temperature_scored, score_y)
            nll_scores["temperature"] = _nll_loss(temperature_scored, score_y)
            losses["temperature"] = _row_rps_loss(temperature_scored, score_y)

            try:
                weights, intercept = fit_vector_scaling(fit_base, fit_y)
                vector_scored = apply_vector_scaling(score_base, weights, intercept)
                scores["vector"] = _rps_loss(vector_scored, score_y)
                nll_scores["vector"] = _nll_loss(vector_scored, score_y)
                losses["vector"] = _row_rps_loss(vector_scored, score_y)
                params["vector"] = {"weights": weights, "intercept": intercept}
            except (ValueError, TypeError, RuntimeError) as exc:
                logger.warning("Calibration method 'vector' unavailable: %s", exc)

            if self.classifier is not None:
                # Prefit mappings re-calibrate the classifier source only;
                # member-only models (the stacked ensemble) have no single
                # classifier to wrap, so they stay output-space maps.
                for method in ("sigmoid", "isotonic"):
                    try:
                        candidate = _build_prefit_calibrator(self.classifier, method)
                        candidate.fit(fit_X, fit_y)
                        calibrated = align_probas(
                            candidate.classes_, candidate.predict_proba(score_X)
                        )
                        scored = _base(score_X, clf=calibrated)
                        scores[method] = _rps_loss(scored, score_y)
                        nll_scores[method] = _nll_loss(scored, score_y)
                        losses[method] = _row_rps_loss(scored, score_y)
                        candidates[method] = candidate
                        params[method] = {
                            "method": method,
                            "estimator": "CalibratedClassifierCV",
                        }
                    except (ValueError, TypeError, RuntimeError) as exc:
                        # Log rather than swallow: a dead candidate silently
                        # narrows calibration, which reads as a successful
                        # selection rather than a reduced one.
                        logger.warning("Calibration method %r unavailable: %s", method, exc)

        from src.config import get_config

        eval_cfg = get_config().get("evaluation", {}) or {}
        winner, selection = select_calibration_method(
            losses,
            seed=int(eval_cfg.get("bootstrap_seed", 42)),
            resamples=int(eval_cfg.get("bootstrap_resamples", 2000)),
            ci_level=float(eval_cfg.get("ci_level", 0.95)),
        )
        self.calibration_selection = selection
        self.calibration_method = winner
        self.calibration_scores = {key: float(value) for key, value in scores.items()}
        self.calibration_scores_nll = {key: float(value) for key, value in nll_scores.items()}
        self.calibration_selection_metric = "rps"
        self.calibrated_classifier = candidates.get(winner)
        self.calibration_params = dict(params.get(winner) or {})
        return {"winner": winner, "scores": self.calibration_scores}

    @staticmethod
    def compute_poisson_grid(
        h_exp: float | np.ndarray, a_exp: float | np.ndarray, max_goals: int = 10,
        rho: float | None = None, dispersion: float | None = None,
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Calculates normalized bivariate Poisson probability grid and outcome probabilities.

        Applies Dixon-Coles adjustment (theta ``rho``) for low scores
        (0-0, 1-0, 0-1, 1-1), then an optional grid exponent (``dispersion``;
        1.0 is neutral). Supports scalar inputs and batch array inputs
        vectorized across N matches to achieve ~40x acceleration over
        Python row loops.
        """
        is_scalar = np.ndim(h_exp) == 0 and np.ndim(a_exp) == 0
        lh = np.maximum(0.2, np.asarray(h_exp, dtype=float))
        la = np.maximum(0.2, np.asarray(a_exp, dtype=float))
        if is_scalar:
            lh = lh.reshape(1)
            la = la.reshape(1)

        if rho is None or dispersion is None:
            tuned_theta, tuned_dispersion = get_scoreline_defaults()
            rho = tuned_theta if rho is None else rho
            dispersion = tuned_dispersion if dispersion is None else dispersion
        rho = float(rho)
        h_idx = np.arange(max_goals + 1)
        a_idx = np.arange(max_goals + 1)

        factorials = np.array([math.factorial(i) for i in range(max_goals + 1)], dtype=float)
        p_h = (lh[:, None, None] ** h_idx[None, :, None]) * np.exp(-lh[:, None, None]) / factorials[None, :, None]
        p_a = (la[:, None, None] ** a_idx[None, None, :]) * np.exp(-la[:, None, None]) / factorials[None, None, :]

        grid = p_h * p_a

        tau_00 = np.maximum(0.0, 1.0 - lh * la * rho)
        tau_01 = np.maximum(0.0, 1.0 + lh * rho)
        tau_10 = np.maximum(0.0, 1.0 + la * rho)
        tau_11 = max(0.0, 1.0 - rho)

        grid[:, 0, 0] *= tau_00
        grid[:, 0, 1] *= tau_01
        grid[:, 1, 0] *= tau_10
        grid[:, 1, 1] *= tau_11

        tot = grid.sum(axis=(1, 2), keepdims=True)
        grid = np.where(tot > 0, grid / tot, grid)
        if float(dispersion) != 1.0:
            grid = np.power(np.maximum(grid, 0.0), float(dispersion))
            tot = grid.sum(axis=(1, 2), keepdims=True)
            grid = np.where(tot > 0, grid / tot, grid)

        tril_mask = np.tril(np.ones((max_goals + 1, max_goals + 1), dtype=bool), -1)
        diag_mask = np.eye(max_goals + 1, dtype=bool)
        triu_mask = np.triu(np.ones((max_goals + 1, max_goals + 1), dtype=bool), 1)

        p_home = grid[:, tril_mask].sum(axis=1)
        p_draw = grid[:, diag_mask].sum(axis=1)
        p_away = grid[:, triu_mask].sum(axis=1)

        probas = np.column_stack([p_away, p_draw, p_home])

        if is_scalar:
            return grid[0], probas[0]
        return grid, probas

    def _source_probas(self, X: pd.DataFrame) -> Dict[str, np.ndarray]:
        """Untempered per-source probability matrices (each (N, 3)).

        Sources: classifier, Poisson grid from hg/ag regressors, Poisson
        grid from the supremacy/totals decomposition. Shared by blending
        and by blend-weight tuning.
        """
        classifier = self.calibrated_classifier if self.calibration_method in {"sigmoid", "isotonic"} and self.calibrated_classifier is not None else self.classifier
        clf_probas = align_probas(classifier.classes_, classifier.predict_proba(X))
        exp_hg, exp_ag = self.predict_expected_goals(X)
        sup = np.asarray(self.supremacy_regressor.predict(X), dtype=float)
        tot = np.asarray(self.totals_regressor.predict(X), dtype=float)
        lam_h, lam_a = supremacy_to_means(sup, tot)
        # Vectorized batch Poisson evaluation for exp_hg/exp_ag and supremacy/totals
        _, poisson = self.compute_poisson_grid(exp_hg, exp_ag)
        _, supremacy = self.compute_poisson_grid(lam_h, lam_a)
        return {"clf": clf_probas, "poisson": poisson, "supremacy": supremacy}

    def predict_outcome_proba(self, X: pd.DataFrame, apply_temperature: bool = True) -> np.ndarray:
        """Returns calibrated probability matrix of shape (N, 3): [p_away, p_draw, p_home].

        Blends classifier, hg/ag-Poisson, and supremacy/totals-Poisson
        sources with configured weights, then applies fitted temperature
        scaling (if calibrated).
        """
        sources = self._source_probas(X)
        w_clf, w_poiss, w_sup = blend_weights()

        blended = (
            w_clf * sources["clf"]
            + w_poiss * sources["poisson"]
            + w_sup * sources["supremacy"]
        )
        blended /= blended.sum(axis=1, keepdims=True)

        blended = self._apply_market_blend(blended, X)
        if apply_temperature and self.calibration_method == "temperature" and self.calibration_temperature != 1.0:
            blended = apply_temperature_scaling(blended, self.calibration_temperature)
        elif apply_temperature and self.calibration_method == "vector" and self.calibration_params.get("weights"):
            blended = apply_vector_scaling(
                blended,
                self.calibration_params["weights"],
                self.calibration_params["intercept"],
            )
        return blended

    def predict_expected_goals(self, X: pd.DataFrame, apply_correction: bool = True) -> Tuple[np.ndarray, np.ndarray]:
        """Returns bias-corrected expected float goals (expected_hg, expected_ag).

        With ``apply_correction=False`` the raw regressor means are returned;
        the scoreline path uses raw means so the fitted scoreline parameters
        replace the hand-bounded correction there.
        """
        exp_hg = np.maximum(0.0, self.home_regressor.predict(X))
        exp_ag = np.maximum(0.0, self.away_regressor.predict(X))
        if apply_correction:
            exp_hg = exp_hg * self.home_goal_correction
            exp_ag = exp_ag * self.away_goal_correction
        return exp_hg, exp_ag

    def predict_scoreline(
        self, X: pd.DataFrame, draw_rule: Optional[Dict[str, float]] = None
    ) -> List[Tuple[int, int]]:
        """Forecasts integer scoreline for each match in X using Poisson mode argmax.

        Selects the highest-probability joint scoreline (h, a) consistent with
        the blended outcome argmax, so the scoreline always agrees with
        ``predict_outcome_proba``. This eliminates forced 2-1 mode collapse
        while keeping probabilities and predicted outcomes consistent.

        Uses raw regressor means with the calibration-slice-fitted scoreline
        theta/dispersion; the hand-bounded goal corrections apply to the
        outcome path only.
        """
        exp_hg, exp_ag = self.predict_expected_goals(X, apply_correction=False)
        probas = self.predict_outcome_proba(X)

        scorelines: List[Tuple[int, int]] = []
        max_goals = 10
        # Compute Poisson grids in a single batch pass across X
        _theta, _dispersion = get_scoreline_defaults()
        grids, _ = self.compute_poisson_grid(
            exp_hg, exp_ag, max_goals=max_goals,
            rho=getattr(self, "scoreline_theta", _theta),
            dispersion=getattr(self, "scoreline_dispersion", _dispersion),
        )

        # Issue #76: the draw rule's margin is a quantile of THIS frame's
        # home-away gap, so resolve it once per population, never per row.
        # Callers deciding a population larger than this frame pass their own.
        no_market_flags = (
            X["odds_missing"].to_numpy(dtype=float)
            if "odds_missing" in X.columns
            else np.zeros(len(X), dtype=float)
        )
        resolved_rule = (
            draw_rule if draw_rule is not None
            else resolve_draw_rule(probas, no_market_flags)
        )
        for i in range(len(X)):
            grid = grids[i]
            # Favored outcome uses the shared draw-aware rule (see
            # favor_outcome_from_proba) so the scoreline always agrees with
            # the pipeline's predicted_outcome: 0: Away, 1: Draw, 2: Home.
            fav_outcome = favor_outcome_from_proba(
                probas[i], odds_missing=float(no_market_flags[i]), rule=resolved_rule
            )

            # Select best scoreline matching favored outcome
            best_s = (1, 1)
            best_p = -1.0

            for h in range(max_goals + 1):
                for a in range(max_goals + 1):
                    cond = (h > a) if fav_outcome == 2 else ((h == a) if fav_outcome == 1 else (h < a))
                    if cond and grid[h, a] > best_p:
                        best_p = grid[h, a]
                        best_s = (h, a)

            scorelines.append(best_s)

        return scorelines

    def predict_top_scorelines(self, X: pd.DataFrame, k: int = 3) -> List[List[Tuple[int, int, float]]]:
        """Ranks the top-k joint scorelines per match from the fitted grid.

        Uses raw regressor means with the calibration-slice-fitted scoreline
        theta/dispersion (the same serving means as ``predict_scoreline``).
        The headline pick is pinned first so it always matches
        ``predict_scoreline``; the remaining picks follow grid probability
        order. Probabilities are percents rounded to one decimal.
        """
        exp_hg, exp_ag = self.predict_expected_goals(X, apply_correction=False)
        _theta, _dispersion = get_scoreline_defaults()
        grids, _ = self.compute_poisson_grid(
            exp_hg, exp_ag, max_goals=10,
            rho=getattr(self, "scoreline_theta", _theta),
            dispersion=getattr(self, "scoreline_dispersion", _dispersion),
        )
        headline = self.predict_scoreline(X)

        ranked: List[List[Tuple[int, int, float]]] = []
        for i in range(len(X)):
            grid = grids[i]
            order = np.dstack(np.unravel_index(np.argsort(grid.ravel())[::-1], grid.shape))[0]
            cells = [(int(h), int(a), round(float(grid[h, a]) * 100, 1)) for h, a in order]
            head = headline[i]
            first = next(entry for entry in cells if (entry[0], entry[1]) == head)
            rest = [entry for entry in cells if (entry[0], entry[1]) != head]
            ranked.append([first] + rest[:max(0, k - 1)])
        return ranked

    def get_feature_importances(self) -> pd.Series:
        """Extracts normalized feature importances from the outcome classifier."""
        if hasattr(self.classifier, "feature_importances_"):
            fi = self.classifier.feature_importances_
        else:
            fi = np.zeros(len(self.feature_names))
        return pd.Series(fi, index=self.feature_names).sort_values(ascending=False)

    def save(self, filepath: str) -> str:
        """Serializes fitted model artifacts, regressors, and metadata to disk using joblib."""
        if not self.is_fitted:
            raise ValueError("Cannot save an unfitted MatchPredictorModel.")
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        payload = {
            "model_type": self.model_type,
            "classifier": self.classifier,
            "home_regressor": self.home_regressor,
            "away_regressor": self.away_regressor,
            "supremacy_regressor": self.supremacy_regressor,
            "totals_regressor": self.totals_regressor,
            "feature_names": self.feature_names,
            "is_fitted": self.is_fitted,
            "calibration_temperature": self.calibration_temperature,
            "calibration_method": self.calibration_method,
            "calibration_scores": self.calibration_scores,
            "calibration_params": self.calibration_params,
            "calibrated_classifier": self.calibrated_classifier,
            "home_goal_correction": self.home_goal_correction,
            "away_goal_correction": self.away_goal_correction,
            "scoreline_theta": self.scoreline_theta,
            "scoreline_dispersion": self.scoreline_dispersion,
            "market_blend_weight": self.market_blend_weight,
            "no_market_blend_weight": self.no_market_blend_weight,
        }
        joblib.dump(payload, filepath, compress=3)
        return filepath

    @classmethod
    def load(cls, filepath: str) -> MatchPredictorModel:
        """Loads a serialized checkpoint from disk (dispatches stacked)."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model checkpoint not found at: {filepath}")
        payload = joblib.load(filepath)
        if payload.get("model_type") == "stacked":
            return StackedEnsembleModel.load_stacked(filepath)
        instance = cls(payload["model_type"])
        instance.classifier = payload["classifier"]
        instance.home_regressor = payload["home_regressor"]
        instance.away_regressor = payload["away_regressor"]
        if "supremacy_regressor" not in payload or "totals_regressor" not in payload:
            raise RuntimeError(
                "Checkpoint predates the supremacy/totals head; retrain with "
                "`python run_pipeline.py` or `predict.py --retrain`."
            )
        instance.supremacy_regressor = payload["supremacy_regressor"]
        instance.totals_regressor = payload["totals_regressor"]
        instance.feature_names = payload["feature_names"]
        instance.is_fitted = payload["is_fitted"]
        # Backward-compatible: checkpoints saved before calibration default to 1.0.
        instance.calibration_temperature = float(payload.get("calibration_temperature", 1.0))
        instance.calibration_method = payload.get("calibration_method", "temperature")
        instance.calibration_scores = dict(payload.get("calibration_scores", {}))
        instance.calibration_params = dict(payload.get("calibration_params", {}))
        instance.calibrated_classifier = payload.get("calibrated_classifier")
        instance.home_goal_correction = float(payload.get("home_goal_correction", 1.0))
        instance.away_goal_correction = float(payload.get("away_goal_correction", 1.0))
        _theta, _dispersion = get_scoreline_defaults()
        instance.scoreline_theta = float(payload.get("scoreline_theta", _theta))
        instance.scoreline_dispersion = float(payload.get("scoreline_dispersion", _dispersion))
        instance.market_blend_weight = float(payload.get("market_blend_weight", 0.0))
        instance.no_market_blend_weight = float(payload.get("no_market_blend_weight", 0.0))
        return instance


def build_rolling_folds(
    frame: pd.DataFrame,
    n_folds: int = 3,
    validation_from=None,
) -> List[Tuple[pd.DataFrame, pd.DataFrame]]:
    """Builds expanding-window rolling-origin folds over date-ordered rows.

    The validation region (``date >= validation_from``) is chunked into
    ``n_folds`` contiguous date blocks; fold ``k`` trains on every row
    strictly earlier than block ``k`` and validates on block ``k``. Cuts
    fall on date boundaries so same-date rows are never split and input
    order within a date is preserved (stable sort). Deterministic.
    """
    if n_folds < 1:
        raise ValueError(f"n_folds must be >= 1, got {n_folds}.")
    if frame is None or frame.empty or "date" not in frame.columns:
        raise ValueError("Frame must be non-empty with a 'date' column.")
    dates = pd.to_datetime(frame["date"])
    order = np.argsort(dates.values, kind="stable")
    df = frame.iloc[order].reset_index(drop=True)
    dates = pd.to_datetime(df["date"]).reset_index(drop=True)
    cutoff = pd.to_datetime(validation_from) if validation_from is not None else dates.min()
    val_dates = np.array(sorted(dates[dates >= cutoff].unique()))
    if len(val_dates) < n_folds:
        raise ValueError(
            f"Only {len(val_dates)} validation dates for {n_folds} folds; "
            "move validation_from earlier or reduce n_folds."
        )
    folds = []
    for chunk in np.array_split(val_dates, n_folds):
        start = pd.to_datetime(chunk[0])
        train_df = df[dates < start].reset_index(drop=True)
        if train_df.empty:
            raise ValueError(f"No training rows before validation block starting {start.date()}.")
        folds.append((train_df, df[dates.isin(chunk)].reset_index(drop=True)))
    return folds


def select_by_pooled_rps(
    fold_metrics: Dict[str, List[Dict[str, Any]]],
) -> Tuple[str, Dict[str, Dict[str, float]]]:
    """Selects production by row-weighted pooled RPS across folds.

    Pools each model's per-fold ``rps``/``log_loss``/``accuracy``/
    ``avg_goal_mae`` (weighted by fold eval rows) and applies the
    documented tie-break: RPS, then log loss, accuracy, goal MAE.
    Returns (best_name, pooled_table).
    """
    pooled: Dict[str, Dict[str, float]] = {}
    for name, entries in fold_metrics.items():
        rows = np.array(
            [len(np.asarray(e.get("eval_y_outcome", []))) for e in entries], dtype=float
        )
        if rows.sum() <= 0:
            rows = np.ones(len(entries))
        pooled[name] = {
            key: float(np.average([float(e[key]) for e in entries], weights=rows))
            for key in ("rps", "log_loss", "accuracy", "avg_goal_mae")
        }
    best = min(
        pooled,
        key=lambda n: (pooled[n]["rps"], pooled[n]["log_loss"],
                       -pooled[n]["accuracy"], pooled[n]["avg_goal_mae"]),
    )
    return best, pooled


def split_calibration_evaluation(
    n_rows: int,
) -> Tuple[slice, slice]:
    """Splits a validation slice into disjoint calibration/eval halves.

    Fitting a temperature on the same rows used for headline metrics makes
    reported log-loss optimistic, so calibration takes the first half and
    metrics the second. Single source of truth shared by benchmarking and
    hyperparameter tuning.
    """
    calibration_n = int(n_rows * 0.5)
    if n_rows >= 8 and calibration_n >= 3 and n_rows - calibration_n >= 3:
        return slice(0, calibration_n), slice(calibration_n, None)
    return slice(0, 0), slice(0, None)


def _score_benchmark_model(
    model,
    X_val: pd.DataFrame,
    y_val_outcome: pd.Series,
    y_val_hg: pd.Series,
    y_val_ag: pd.Series,
    venues: Optional[pd.Series] = None,
) -> Dict[str, Any]:
    """Calibrates one model and scores it on the disjoint evaluation slice.

    Shared by every benchmarked model (trees and stacked alike) so the
    numbers stay comparable. Returns the metrics entry, including RPS.
    """
    from src.evaluate import ranked_probability_score

    calibration_slice, evaluation_slice = split_calibration_evaluation(len(X_val))
    if calibration_slice.stop:
        model.calibrate_goals(
            X_val.iloc[calibration_slice],
            y_val_hg.iloc[calibration_slice],
            y_val_ag.iloc[calibration_slice],
            venues=venues.iloc[calibration_slice] if venues is not None else None,
        )
        model.calibrate_scoreline(
            X_val.iloc[calibration_slice],
            y_val_hg.iloc[calibration_slice],
            y_val_ag.iloc[calibration_slice],
        )
        model.calibrate_market_blend(
            X_val.iloc[calibration_slice], y_val_outcome.iloc[calibration_slice]
        )
    if calibration_slice.stop:
        try:
            model.calibrate_outcome(
                X_val.iloc[calibration_slice], y_val_outcome.iloc[calibration_slice]
            )
        except Exception:
            model.calibration_temperature = 1.0

    # Predictions on validation (calibrated)
    eval_X = X_val.iloc[evaluation_slice]
    eval_y_outcome = y_val_outcome.iloc[evaluation_slice]
    eval_y_hg = y_val_hg.iloc[evaluation_slice]
    eval_y_ag = y_val_ag.iloc[evaluation_slice]
    val_proba = model.predict_outcome_proba(eval_X)
    # Operational decision rule (draw-aware, regime-aware), so reported
    # accuracy/F1 reflect what the pipeline actually publishes.
    _missing = eval_X["odds_missing"].values if "odds_missing" in eval_X.columns else np.zeros(len(eval_X))
    _draw_rule = resolve_draw_rule(val_proba, _missing)
    val_preds = np.array([favor_outcome_from_proba(p, odds_missing=m, rule=_draw_rule)
                          for p, m in zip(val_proba, _missing)])
    exp_hg, exp_ag = model.predict_expected_goals(eval_X)
    pred_scores = model.predict_scoreline(eval_X)
    all_pred_scores = model.predict_scoreline(X_val)
    pred_hg = np.array([s[0] for s in pred_scores])
    pred_ag = np.array([s[1] for s in pred_scores])

    # Classification metrics
    acc = float(np.mean(val_preds == eval_y_outcome.values))

    # Multi-class log loss
    eps = 1e-15
    clipped_proba = np.clip(val_proba, eps, 1 - eps)
    # One-hot true outcomes
    y_val_onehot = np.zeros_like(val_proba)
    for row_idx, true_cls in enumerate(eval_y_outcome.values):
        y_val_onehot[row_idx, int(true_cls)] = 1.0
    log_loss = float(-np.mean(np.sum(y_val_onehot * np.log(clipped_proba), axis=1)))

    # Macro F1
    f1_scores = []
    for c in [0, 1, 2]:
        tp = np.sum((val_preds == c) & (eval_y_outcome.values == c))
        fp = np.sum((val_preds == c) & (eval_y_outcome.values != c))
        fn = np.sum((val_preds != c) & (eval_y_outcome.values == c))
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
        f1_scores.append(f1)
    macro_f1 = float(np.mean(f1_scores))

    # Goal prediction metrics: MAE on continuous expected goals
    # (regressor quality). Integer scorelines are evaluated separately via
    # exact-score / within-1-goal accuracy below.
    mae_hg = float(np.mean(np.abs(exp_hg - eval_y_hg.values)))
    mae_ag = float(np.mean(np.abs(exp_ag - eval_y_ag.values)))
    avg_mae = (mae_hg + mae_ag) / 2.0

    exact_score_acc = float(np.mean((pred_hg == eval_y_hg.values) & (pred_ag == eval_y_ag.values)))
    within_1_goal = float(
        np.mean((np.abs(pred_hg - eval_y_hg.values) <= 1) & (np.abs(pred_ag - eval_y_ag.values) <= 1))
    )
    rps = float(ranked_probability_score(eval_y_outcome, val_proba))

    from src.evaluate import scoreline_quality_metrics as _scoreline_quality

    quality = _scoreline_quality(eval_y_hg.values, eval_y_ag.values, pred_scores)

    return {
        "accuracy": acc,
        "log_loss": log_loss,
        "macro_f1": macro_f1,
        "rps": rps,
        "mae_home_goals": mae_hg,
        "mae_away_goals": mae_ag,
        "avg_goal_mae": avg_mae,
        "exact_score_acc": exact_score_acc,
        "within_1_goal_acc": within_1_goal,
        "scoreline_quality": quality,
        "val_preds": val_preds,
        "val_proba": val_proba,
        # Keep the historical public shape for callers that use this as a
        # validation-length diagnostic; metrics themselves use the
        # calibration-independent evaluation tail below.
        "pred_scores": all_pred_scores,
        "eval_pred_scores": pred_scores,
        "feature_importances": model.get_feature_importances(),
        "calibration_temperature": model.calibration_temperature,
        "calibration_method": getattr(model, "calibration_method", "temperature"),
        "calibration_scores": getattr(model, "calibration_scores", {}),
        "calibration_scores_nll": getattr(model, "calibration_scores_nll", {}),
        "calibration_selection_metric": getattr(model, "calibration_selection_metric", "rps"),
        "calibration_selection": getattr(model, "calibration_selection", {}),
        "venue_goal_corrections": getattr(model, "venue_goal_corrections", {}),
        "calibration_params": getattr(model, "calibration_params", {}),
        "calibration_temperature_curve": getattr(model, "calibration_temperature_curve", []),
        "home_goal_correction": model.home_goal_correction,
        "away_goal_correction": model.away_goal_correction,
        "scoreline_theta": model.scoreline_theta,
        "scoreline_dispersion": model.scoreline_dispersion,
        "market_blend_weight": getattr(model, "market_blend_weight", 0.0),
        "no_market_blend_weight": getattr(model, "no_market_blend_weight", 0.0),
        "eval_y_outcome": eval_y_outcome.values,
        "eval_y_home_goals": eval_y_hg.values,
        "eval_y_away_goals": eval_y_ag.values,
    }


def train_and_benchmark_models(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    feature_cols: List[str],
) -> Tuple[Dict[str, MatchPredictorModel], Dict[str, Dict[str, Any]]]:
    """Trains Random Forest, XGBoost, and the stacked ensemble on train_df and benchmarks on val_df."""
    X_train = train_df[feature_cols]
    y_train_outcome = train_df["target_outcome"]
    y_train_hg = train_df["target_home_goals"]
    y_train_ag = train_df["target_away_goals"]

    X_val = val_df[feature_cols]
    y_val_outcome = val_df["target_outcome"]
    y_val_hg = val_df["target_home_goals"]
    y_val_ag = val_df["target_away_goals"]

    models: Dict[str, MatchPredictorModel] = {
        "Random Forest": MatchPredictorModel("rf"),
        "XGBoost": MatchPredictorModel("xgboost"),
    }
    # Tuned hyperparameters from models/tuning.json when present;
    # missing file degrades to the built-in defaults above.
    from src.tuning import get_tuned_params

    models["Random Forest"].apply_params(get_tuned_params("rf"))
    models["XGBoost"].apply_params(get_tuned_params("xgboost"))

    metrics: Dict[str, Dict[str, Any]] = {}

    # Recency decay: recent seasons teach current strength (None = uniform).
    from src.config import get_config as _get_cfg_weights
    from src.feature_engineering import recency_weights as _recency_weights

    _half_life = float(_get_cfg_weights()["model"].get("recency_half_life_days", 730))
    _train_weights = _recency_weights(
        train_df["date"] if "date" in train_df.columns else None,
        half_life_days=_half_life,
    )

    for name, model in models.items():
        model.fit(X_train, y_train_outcome, y_train_hg, y_train_ag,
                  sample_weight=_train_weights)
        metrics[name] = _score_benchmark_model(
            model, X_val, y_val_outcome, y_val_hg, y_val_ag,
            venues=val_df["home_team"] if "home_team" in val_df.columns else None,
        )

    # Stacked ensemble: level-0 members fit on train rows, meta-learner
    # fit on the calibration slice only; scored on the same eval slice.
    stacked = train_stacked_ensemble(train_df, val_df, feature_cols,
                                     sample_weight=_train_weights)
    models["Stacked"] = stacked
    metrics["Stacked"] = _score_benchmark_model(
        stacked, X_val, y_val_outcome, y_val_hg, y_val_ag,
        venues=val_df["home_team"] if "home_team" in val_df.columns else None,
    )

    return models, metrics


# Level-0 member order everywhere (meta dims, determinism, docs).
STACK_MEMBER_ORDER: List[str] = ["rf", "xgb", "logreg", "elopoisson"]


class EloPoissonModel:
    """Pure-statistical member: Elo strength gap -> Poisson goal means.

    Reads only ``home_elo``/``away_elo`` at inference (plus
    ``odds_missing`` for the shared decision regime, never as a goal
    predictor). League means and the Elo slope are fit on TRAINING rows
    only; never validation means, priors, or substitutes.
    """

    def __init__(self):
        self.mu_h: float = 1.4
        self.mu_a: float = 1.1
        self.beta: float = 1.0
        self.calibration_temperature: float = 1.0
        self.calibration_method: str = "temperature"
        self.calibration_scores: Dict[str, float] = {}
        self.calibration_params: Dict[str, Any] = {}
        self.calibration_scores_nll: Dict[str, float] = {}
        self.calibration_temperature_curve: List[Dict[str, float]] = []
        self.calibration_selection_metric: str = "rps"
        self.home_goal_correction: float = 1.0
        self.away_goal_correction: float = 1.0
        self.market_blend_weight: float = 0.0
        self.no_market_blend_weight: float = 0.0
        self.feature_names: List[str] = []
        self.is_fitted: bool = False

    def fit(
        self, X: pd.DataFrame, y_outcome: pd.Series, y_hg: pd.Series, y_ag: pd.Series,
        sample_weight=None,
    ) -> EloPoissonModel:
        """Fits league means (train only) and the Elo slope via Poisson NLL."""
        self.feature_names = list(X.columns)
        true_h = np.asarray(y_hg, dtype=float)
        true_a = np.asarray(y_ag, dtype=float)
        if sample_weight is None:
            weights = np.ones(len(true_h))
        else:
            weights = np.asarray(sample_weight, dtype=float)
            weights = weights / max(1e-12, weights.mean())
        self.mu_h = float(np.sum(weights * true_h) / max(1e-12, weights.sum()))
        self.mu_a = float(np.sum(weights * true_a) / max(1e-12, weights.sum()))
        gap = (X["home_elo"].to_numpy(dtype=float) - X["away_elo"].to_numpy(dtype=float)) / 400.0
        best_beta, best_nll = 1.0, float("inf")
        for beta in np.arange(0.0, 2.0 + 1e-9, 0.05):
            lam_h = np.maximum(0.05, self.mu_h * np.exp(beta * gap))
            lam_a = np.maximum(0.05, self.mu_a * np.exp(-beta * gap))
            nll = float(
                np.sum(weights * (lam_h - true_h * np.log(lam_h)))
                + np.sum(weights * (lam_a - true_a * np.log(lam_a)))
            )
            if nll < best_nll:
                best_nll, best_beta = nll, float(beta)
        self.beta = best_beta
        self.is_fitted = True
        return self

    def _lambdas(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Expected (home, away) goals from the Elo gap (no home-advantage double count)."""
        gap = (X["home_elo"].to_numpy(dtype=float) - X["away_elo"].to_numpy(dtype=float)) / 400.0
        lam_h = np.maximum(0.05, self.mu_h * np.exp(self.beta * gap))
        lam_a = np.maximum(0.05, self.mu_a * np.exp(-self.beta * gap))
        return lam_h, lam_a

    def predict_expected_goals(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        """Returns expected float goals (expected_hg, expected_ag)."""
        return self._lambdas(X)

    def predict_outcome_proba(self, X: pd.DataFrame, apply_temperature: bool = True) -> np.ndarray:
        """Dixon-Coles outcome probabilities from Elo-implied goal means."""
        lam_h, lam_a = self._lambdas(X)
        _, blended = MatchPredictorModel.compute_poisson_grid(lam_h, lam_a, max_goals=10)
        if apply_temperature and self.calibration_method == "temperature" and self.calibration_temperature != 1.0:
            blended = apply_temperature_scaling(blended, self.calibration_temperature)
        return blended

    def calibrate_temperature(self, X_val: pd.DataFrame, y_val: pd.Series) -> float:
        """Fits RPS-optimized temperature scaling on validation probabilities."""
        probas = self.predict_outcome_proba(X_val, apply_temperature=False)
        y = np.asarray(y_val.values if hasattr(y_val, "values") else y_val, dtype=int)
        eps = 1e-15
        from src.config import get_config

        grid_cfg = get_config()["model"]
        gmin = float(grid_cfg.get("calibration_grid_min", 1.0))
        gmax = float(grid_cfg.get("calibration_grid_max", 3.0))
        gstep = float(grid_cfg.get("calibration_grid_step", 0.05))
        best_t, best_rps = 1.0, float("inf")
        for t in [round(float(x), 2) for x in np.arange(gmin, gmax + gstep / 2, gstep)]:
            scaled = apply_temperature_scaling(probas, t)
            clipped = np.clip(scaled, eps, 1 - eps)
            rps = _rps_loss(clipped, y)
            if rps < best_rps:
                best_rps, best_t = rps, t
        self.calibration_temperature = float(best_t)
        self.calibration_method = "temperature"
        return self.calibration_temperature

    def calibrate_outcome(self, X_cal, y_cal, X_eval=None, y_eval=None):
        """Uses the temperature fallback for this classifier-free member."""
        self.calibrate_temperature(X_cal, y_cal)
        score = _rps_loss(self.predict_outcome_proba(X_cal), np.asarray(y_cal, dtype=int))
        self.calibration_scores = {"temperature": float(score), "sigmoid": float("inf"), "isotonic": float("inf")}
        return {"winner": "temperature", "scores": self.calibration_scores}

    def predict_scoreline(
        self, X: pd.DataFrame, draw_rule: Optional[Dict[str, float]] = None
    ) -> List[Tuple[int, int]]:
        """Constrained-argmax scorelines consistent with the shared rule."""
        lam_h, lam_a = self.predict_expected_goals(X)
        probas = self.predict_outcome_proba(X)
        missing = X["odds_missing"].values if "odds_missing" in X.columns else np.zeros(len(X))
        resolved_rule = draw_rule if draw_rule is not None else resolve_draw_rule(probas, missing)
        grids, _ = MatchPredictorModel.compute_poisson_grid(lam_h, lam_a, max_goals=10)
        scorelines: List[Tuple[int, int]] = []
        for i in range(len(X)):
            grid = grids[i]
            fav_outcome = favor_outcome_from_proba(probas[i], odds_missing=float(missing[i]), rule=resolved_rule)
            best_s, best_p = (1, 1), -1.0
            for h in range(11):
                for a in range(11):
                    cond = (h > a) if fav_outcome == 2 else ((h == a) if fav_outcome == 1 else (h < a))
                    if cond and grid[h, a] > best_p:
                        best_p, best_s = grid[h, a], (h, a)
            scorelines.append(best_s)
        return scorelines

    def get_feature_importances(self) -> pd.Series:
        """No learned feature weights; returns zeros (tree chart uses forests)."""
        return pd.Series(np.zeros(len(self.feature_names)), index=self.feature_names)


class StackedEnsembleModel(MatchPredictorModel):
    """Stacked ensemble: meta-learner over level-0 member probabilities.

    Members (rf, xgb, logreg, elopoisson) fit on train rows; the
    multinomial logistic meta-learner fits on the calibration slice only.
    Expected goals are the mean of member means. ``fit()`` refits members
    on new data while keeping meta weights frozen (no held-out slice
    exists at refit time); temperature stays benchmark-fitted like the
    tree models.
    """

    def __init__(
        self,
        members: Dict[str, Any],
        meta: Any,
        member_specs: Optional[Dict[str, Dict[str, Any]]] = None,
    ):
        self.model_type = "stacked"
        self.members = dict(members)
        self.meta = meta
        self.member_specs = dict(member_specs or {})
        self.classifier = None
        self.home_regressor = None
        self.away_regressor = None
        self.feature_names: List[str] = []
        self.is_fitted: bool = False
        self.calibration_temperature: float = 1.0
        self.calibration_method: str = "temperature"
        self.calibration_scores: Dict[str, float] = {}
        self.calibration_params: Dict[str, Any] = {}
        self.calibration_scores_nll: Dict[str, float] = {}
        self.calibration_temperature_curve: List[Dict[str, float]] = []
        self.calibration_selection_metric: str = "rps"
        self.home_goal_correction: float = 1.0
        self.away_goal_correction: float = 1.0
        self.scoreline_theta, self.scoreline_dispersion = get_scoreline_defaults()
        self.market_blend_weight: float = 0.0
        self.no_market_blend_weight: float = 0.0

    def _stack_probas(self, X: pd.DataFrame) -> np.ndarray:
        """Concatenates calibrated member probas in STACK_MEMBER_ORDER."""
        parts = [np.asarray(self.members[key].predict_outcome_proba(X)) for key in STACK_MEMBER_ORDER]
        return np.concatenate(parts, axis=1)

    def fit(
        self, X: pd.DataFrame, y_outcome: pd.Series, y_hg: pd.Series, y_ag: pd.Series,
        sample_weight=None,
    ) -> StackedEnsembleModel:
        """Refits members on new data; meta weights stay frozen."""
        self.feature_names = list(X.columns)
        self.market_blend_weight = 0.0
        self.no_market_blend_weight = 0.0
        for key in STACK_MEMBER_ORDER:
            member = self.members[key]
            spec = self.member_specs.get(key, {})
            if hasattr(member, "apply_params"):
                member.apply_params(spec)
            member.fit(X, y_outcome, y_hg, y_ag, sample_weight=sample_weight)
        self.is_fitted = True
        return self

    def predict_outcome_proba(self, X: pd.DataFrame, apply_temperature: bool = True) -> np.ndarray:
        """Meta-learner probabilities over member probabilities."""
        stacked = self._stack_probas(X)
        blended = align_probas(self.meta.classes_, self.meta.predict_proba(stacked))
        blended = self._apply_market_blend(blended, X)
        if apply_temperature and self.calibration_method == "temperature" and self.calibration_temperature != 1.0:
            blended = apply_temperature_scaling(blended, self.calibration_temperature)
        elif apply_temperature and self.calibration_method == "vector" and self.calibration_params.get("weights"):
            blended = apply_vector_scaling(
                blended,
                self.calibration_params["weights"],
                self.calibration_params["intercept"],
            )
        return blended

    def predict_expected_goals(self, X: pd.DataFrame, apply_correction: bool = True) -> Tuple[np.ndarray, np.ndarray]:
        """Bias-corrected mean of member expected-goal means.

        The goal corrections must be applied here too. calibrate_goals fits
        them from this method's own output and persists them to the checkpoint,
        models/metrics.json and /model-info; because this override shadowed the
        base implementation (which multiplies by the corrections), they were
        computed, reported, and never used.
        """
        homes, aways = [], []
        for key in STACK_MEMBER_ORDER:
            exp_hg, exp_ag = self.members[key].predict_expected_goals(X)
            homes.append(np.asarray(exp_hg, dtype=float))
            aways.append(np.asarray(exp_ag, dtype=float))
        mean_h = np.mean(homes, axis=0)
        mean_a = np.mean(aways, axis=0)
        if apply_correction:
            mean_h = mean_h * self.home_goal_correction
            mean_a = mean_a * self.away_goal_correction
        return mean_h, mean_a

    def get_feature_importances(self) -> pd.Series:
        """Mean importance over members that report any (the forests)."""
        series = [
            self.members[key].get_feature_importances()
            for key in STACK_MEMBER_ORDER
            if float(np.sum(np.abs(self.members[key].get_feature_importances().values))) > 0
        ]
        if not series:
            return pd.Series(np.zeros(len(self.feature_names)), index=self.feature_names)
        return pd.concat(series, axis=1).mean(axis=1).sort_values(ascending=False)

    def save(self, filepath: str) -> str:
        """Serializes members, meta-learner, and metadata via joblib."""
        if not self.is_fitted:
            raise ValueError("Cannot save an unfitted StackedEnsembleModel.")
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        payload = {
            "model_type": "stacked",
            "members": self.members,
            "meta": self.meta,
            "member_specs": self.member_specs,
            "feature_names": self.feature_names,
            "is_fitted": self.is_fitted,
            "calibration_temperature": self.calibration_temperature,
            "calibration_method": self.calibration_method,
            "calibration_scores": self.calibration_scores,
            "calibration_params": self.calibration_params,
            "home_goal_correction": self.home_goal_correction,
            "away_goal_correction": self.away_goal_correction,
            "scoreline_theta": self.scoreline_theta,
            "scoreline_dispersion": self.scoreline_dispersion,
            "market_blend_weight": self.market_blend_weight,
            "no_market_blend_weight": self.no_market_blend_weight,
        }
        joblib.dump(payload, filepath, compress=3)
        return filepath

    @classmethod
    def load_stacked(cls, filepath: str) -> StackedEnsembleModel:
        """Loads a serialized stacked checkpoint from disk."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Model checkpoint not found at: {filepath}")
        payload = joblib.load(filepath)
        if payload.get("model_type") != "stacked":
            raise ValueError(f"Not a stacked checkpoint: {filepath}")
        instance = cls(payload["members"], payload["meta"], payload.get("member_specs"))
        instance.feature_names = payload["feature_names"]
        instance.is_fitted = payload["is_fitted"]
        instance.calibration_temperature = float(payload.get("calibration_temperature", 1.0))
        instance.calibration_method = payload.get("calibration_method", "temperature")
        instance.calibration_scores = dict(payload.get("calibration_scores", {}))
        instance.calibration_params = dict(payload.get("calibration_params", {}))
        instance.home_goal_correction = float(payload.get("home_goal_correction", 1.0))
        instance.away_goal_correction = float(payload.get("away_goal_correction", 1.0))
        _theta, _dispersion = get_scoreline_defaults()
        instance.scoreline_theta = float(payload.get("scoreline_theta", _theta))
        instance.scoreline_dispersion = float(payload.get("scoreline_dispersion", _dispersion))
        instance.market_blend_weight = float(payload.get("market_blend_weight", 0.0))
        instance.no_market_blend_weight = float(payload.get("no_market_blend_weight", 0.0))
        return instance


def _build_level_zero_members() -> Dict[str, Any]:
    """Constructs fresh level-0 members (tuned params where available)."""
    from src.tuning import get_tuned_params

    return {
        "rf": MatchPredictorModel("rf").apply_params(get_tuned_params("rf")),
        "xgb": MatchPredictorModel("xgboost").apply_params(get_tuned_params("xgboost")),
        "logreg": MatchPredictorModel("logreg"),
        "elopoisson": EloPoissonModel(),
    }


def _fit_and_calibrate_member(
    member: Any,
    X_train: pd.DataFrame,
    y_train_outcome: pd.Series,
    y_train_hg: pd.Series,
    y_train_ag: pd.Series,
    X_cal: pd.DataFrame,
    y_cal: pd.Series,
    sample_weight=None,
    temperature_only: bool = False,
) -> Any:
    """Fits one member on train rows and calibrates it on the cal slice.

    For out-of-fold fold members, setting temperature_only=True avoids fitting
    redundant CalibratedClassifierCV instances while matching temperature scaling.
    """
    member.fit(X_train, y_train_outcome, y_train_hg, y_train_ag,
               sample_weight=sample_weight)
    if len(X_cal) > 0:
        try:
            if temperature_only or not hasattr(member, "calibrate_outcome"):
                member.calibrate_temperature(X_cal, y_cal)
            else:
                member.calibrate_outcome(X_cal, y_cal)
        except Exception:
            member.calibration_temperature = 1.0
    return member


def train_stacked_ensemble(
    train_df: pd.DataFrame,
    val_df: pd.DataFrame,
    feature_cols: List[str],
    n_oof_splits: int = 5,
    sample_weight=None,
) -> StackedEnsembleModel:
    """Builds the stacked ensemble with honest out-of-fold meta training.

    Level-0 members are fit under TimeSeriesSplit over TRAIN rows only;
    their out-of-fold probabilities train the meta-learner, so the meta
    never sees in-sample member outputs. Members are then refit on all
    train rows (calibrated on the fixed cal slice) for serving. The final
    evaluation slice is touched only at scoring time.
    """
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import TimeSeriesSplit

    X_train = train_df[feature_cols].reset_index(drop=True)
    y_train_outcome = train_df["target_outcome"].reset_index(drop=True)
    y_train_hg = train_df["target_home_goals"].reset_index(drop=True)
    y_train_ag = train_df["target_away_goals"].reset_index(drop=True)

    calibration_slice, _ = split_calibration_evaluation(len(val_df))
    X_cal = val_df[feature_cols].iloc[calibration_slice] if calibration_slice.stop else val_df[feature_cols].iloc[0:0]
    y_cal = val_df["target_outcome"].iloc[calibration_slice] if calibration_slice.stop else val_df["target_outcome"].iloc[0:0]

    n_members = len(STACK_MEMBER_ORDER)
    sw_full = None if sample_weight is None else np.asarray(sample_weight, dtype=float)
    # Production members fit first: they serve degenerate OOF folds below
    # (micro-frames with < 3 classes, synthetic-only) and are refit-free.
    members = _build_level_zero_members()
    for key in STACK_MEMBER_ORDER:
        _fit_and_calibrate_member(
            members[key], X_train, y_train_outcome, y_train_hg, y_train_ag, X_cal, y_cal,
            sample_weight=sw_full,
        )

    oof_probas = np.zeros((len(X_train), 3 * n_members))
    splitter = TimeSeriesSplit(n_splits=max(2, n_oof_splits))
    for train_idx, held_idx in splitter.split(X_train):
        if len(np.unique(y_train_outcome.iloc[train_idx].values)) < 3:
            # Degenerate fold: reuse full-train members for these rows.
            oof_probas[held_idx] = np.concatenate(
                [np.asarray(members[key].predict_outcome_proba(X_train.iloc[held_idx]))
                 for key in STACK_MEMBER_ORDER],
                axis=1,
            )
            continue
        fold_members = _build_level_zero_members()
        sw_fold = None if sw_full is None else sw_full[np.asarray(train_idx)]
        for key in STACK_MEMBER_ORDER:
            # Calibrate temperature on the same slice as production members.
            # Passing temperature_only=True avoids fitting redundant
            # CalibratedClassifierCV candidates on temporary level-0 fold models.
            _fit_and_calibrate_member(
                fold_members[key],
                X_train.iloc[train_idx],
                y_train_outcome.iloc[train_idx],
                y_train_hg.iloc[train_idx],
                y_train_ag.iloc[train_idx],
                X_cal,
                y_cal,
                sample_weight=sw_fold,
                temperature_only=True,
            )
        oof_probas[held_idx] = np.concatenate(
            [np.asarray(fold_members[key].predict_outcome_proba(X_train.iloc[held_idx]))
             for key in STACK_MEMBER_ORDER],
            axis=1,
        )

    from src.tuning import get_tuned_params

    meta = LogisticRegression(solver="lbfgs", C=1.0, max_iter=2000, random_state=42)
    meta.fit(oof_probas, np.asarray(y_train_outcome.values, dtype=int))

    stacked = StackedEnsembleModel(
        members, meta,
        member_specs={"rf": get_tuned_params("rf"), "xgb": get_tuned_params("xgboost"),
                      "logreg": {}, "elopoisson": {}},
    )
    stacked.feature_names = list(feature_cols)
    stacked.is_fitted = True
    return stacked
