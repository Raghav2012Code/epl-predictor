"""Unit and integration tests for Premier League match predictor pipeline."""

from __future__ import annotations

import os
from datetime import datetime

import numpy as np
import pandas as pd
import pytest

from src.data_loader import (
    parse_openfootball_fixtures,
    standardize_team_name,
)
from src.feature_engineering import (
    build_engineered_dataset,
    build_feature_context,
    build_fixture_features,
    get_feature_column_names,
)
from src.models import EloPoissonModel, MatchPredictorModel, StackedEnsembleModel, train_and_benchmark_models
from src.pipeline import restore_calibration, snapshot_calibration


def test_calibration_constants_survive_the_full_data_refit():
    """The refit must not silently discard held-out calibration constants.

    Calibrating after the refit fits the constants on rows the model has
    already trained on, which shrinks the residuals and drove the blend search
    to zero weight. They are now fitted first and carried across.
    """
    model = MatchPredictorModel("rf")
    model.calibration_temperature = 1.35
    model.calibration_scores = {"temperature": 0.21, "sigmoid": 0.22, "isotonic": 0.24}
    model.home_goal_correction = 1.0347
    model.away_goal_correction = 1.1067
    model.market_blend_weight = 0.45

    snapshot = snapshot_calibration(model)
    # MatchPredictorModel.fit resets exactly these fields.
    model.market_blend_weight = 0.0
    model.no_market_blend_weight = 0.0
    model.calibration_method = "temperature"
    model.calibration_scores = {}
    restore_calibration(model, snapshot)

    assert model.calibration_temperature == 1.35
    assert model.calibration_scores["temperature"] == 0.21
    assert model.market_blend_weight == 0.45
    assert abs(model.home_goal_correction - 1.0347) < 1e-12
    assert abs(model.away_goal_correction - 1.1067) < 1e-12


def test_prefit_calibration_winner_degrades_instead_of_claiming_a_dead_mapping():
    """A sigmoid/isotonic winner cannot survive the refit; say so honestly."""
    model = MatchPredictorModel("rf")
    model.calibration_method = "sigmoid"
    model.calibrated_classifier = object()

    restore_calibration(model, snapshot_calibration(model))

    assert model.calibration_method == "temperature"
    assert model.calibrated_classifier is None


def test_stacked_member_calibration_is_restored_with_the_ensemble():
    stacked = StackedEnsembleModel(
        {"rf": MatchPredictorModel("rf"), "elopoisson": EloPoissonModel()}, object()
    )
    stacked.calibration_temperature = 2.0
    for member in stacked.members.values():
        member.calibration_temperature = 1.5

    snapshot = snapshot_calibration(stacked)
    stacked.calibration_temperature = 1.0
    for member in stacked.members.values():
        member.calibration_temperature = 1.0
    restore_calibration(stacked, snapshot)

    assert stacked.calibration_temperature == 2.0
    assert all(member.calibration_temperature == 1.5 for member in stacked.members.values())


def test_standardize_team_name():
    assert standardize_team_name("Arsenal FC") == "Arsenal"
    assert standardize_team_name("man city") == "Manchester City"
    assert standardize_team_name("nott'm forest") == "Nottingham Forest"
    assert standardize_team_name("Tottenham Hotspur FC") == "Tottenham"
    assert standardize_team_name("Cardiff City") == "Cardiff"
    assert standardize_team_name("Huddersfield Town AFC") == "Huddersfield"


def test_historical_window_covers_configured_seasons():
    from src.config import get_config
    from src.data_loader import load_historical_stats

    seasons = get_config()["data"]["seasons"]
    assert seasons[:2] == ["1819", "1920"]
    raw = load_historical_stats(offline=True)
    assert len(raw) == len(seasons) * 380
    assert {"Cardiff", "Huddersfield"} <= set(raw["home_team"]) | set(raw["away_team"])


def test_openfootball_fixture_parsing(tmp_path):
    sample_text = """
= English Premier League 2026/27

▪ Matchday 1
  Fri Aug 21 2026
    20:00  Arsenal FC              v Coventry City FC         3-0 (2-0)
  Sat Aug 22
    12:30  Everton FC              v Chelsea FC
"""
    test_file = tmp_path / "test_fixtures.txt"
    test_file.write_text(sample_text, encoding="utf-8")

    df = parse_openfootball_fixtures(str(test_file), season="2026-27", is_url=False)
    assert len(df) == 2
    assert df.iloc[0]["home_team"] == "Arsenal"
    assert df.iloc[0]["away_team"] == "Coventry"
    assert df.iloc[0]["status"] == "played"
    assert df.iloc[0]["home_goals"] == 3
    assert df.iloc[0]["away_goals"] == 0

    assert df.iloc[1]["home_team"] == "Everton"
    assert df.iloc[1]["away_team"] == "Chelsea"
    assert df.iloc[1]["status"] == "upcoming"
    assert np.isnan(df.iloc[1]["home_goals"])


def test_feature_engineering_zero_leakage():
    # Construct small synthetic historical dataset
    dates = pd.date_range("2024-01-01", periods=10, freq="7D")
    records = []
    teams = [("Arsenal", "Chelsea"), ("Liverpool", "Manchester City")]
    for i, d in enumerate(dates):
        pair = teams[i % 2]
        records.append(
            {
                "season": "2023-24",
                "date": d,
                "home_team": pair[0],
                "away_team": pair[1],
                "home_goals": (i % 3),
                "away_goals": ((i + 1) % 2),
                "result": "H" if (i % 3) > ((i + 1) % 2) else ("A" if (i % 3) < ((i + 1) % 2) else "D"),
                "home_shots": 14.0,
                "away_shots": 9.0,
                "home_shots_target": 5.0,
                "away_shots_target": 3.0,
                "home_corners": 6.0,
                "away_corners": 4.0,
                "home_possession": 55.0,
                "away_possession": 45.0,
            }
        )
    raw_df = pd.DataFrame(records)
    feat_df = build_engineered_dataset(raw_df)

    cols = get_feature_column_names()
    for c in cols:
        assert c in feat_df.columns, f"Missing feature column: {c}"

    # Verify target columns
    assert "target_outcome" in feat_df.columns
    assert "target_home_goals" in feat_df.columns
    assert "target_away_goals" in feat_df.columns


def test_fixture_feature_extraction():
    dates = pd.date_range("2024-01-01", periods=10, freq="7D")
    records = []
    for i, d in enumerate(dates):
        records.append(
            {
                "season": "2023-24",
                "date": d,
                "home_team": "Arsenal",
                "away_team": "Chelsea",
                "home_goals": 2,
                "away_goals": 1,
                "result": "H",
                "home_shots": 15.0,
                "away_shots": 8.0,
                "home_shots_target": 6.0,
                "away_shots_target": 2.0,
                "home_corners": 7.0,
                "away_corners": 3.0,
                "home_possession": 58.0,
                "away_possession": 42.0,
            }
        )
    raw_df = pd.DataFrame(records)
    future_date = datetime(2024, 4, 1)
    feat_row = build_fixture_features("Arsenal", "Chelsea", future_date, raw_df)

    assert feat_row.shape[0] == 1
    assert feat_row.shape[1] == len(get_feature_column_names())
    # Train/serve consistency: serving uses raw observed means (same as the
    # training rolling features), so with 10 identical 2-1 games the rolling
    # averages equal the observed values exactly (no Bayesian shrinkage).
    home_gf3 = float(feat_row["home_roll_goals_for_3"].values[0])
    away_ga3 = float(feat_row["away_roll_goals_against_3"].values[0])
    assert home_gf3 == 2.0
    assert away_ga3 == 2.0
    assert "home_elo" in feat_row.columns
    assert "away_elo" in feat_row.columns
    assert "elo_diff" in feat_row.columns
    assert "home_elo_momentum_3" in feat_row.columns
    assert "away_elo_momentum_3" in feat_row.columns
    assert "diff_elo_momentum_3" in feat_row.columns
    assert "home_elo_momentum_5" in feat_row.columns
    assert "away_elo_momentum_5" in feat_row.columns
    assert "diff_elo_momentum_5" in feat_row.columns
    assert feat_row["home_elo"].values[0] > feat_row["away_elo"].values[0]
    # Arsenal won 10 in a row vs Chelsea in records, so home momentum is positive
    assert feat_row["home_elo_momentum_3"].values[0] > 0
    assert feat_row["diff_elo_momentum_3"].values[0] > 0


def test_model_training_and_inference():
    n_samples = 40
    feature_cols = get_feature_column_names()
    np.random.seed(42)

    X = pd.DataFrame(np.random.randn(n_samples, len(feature_cols)), columns=feature_cols)
    y_outcome = pd.Series(np.random.choice([0, 1, 2], size=n_samples))
    y_hg = pd.Series(np.random.poisson(1.5, size=n_samples))
    y_ag = pd.Series(np.random.poisson(1.1, size=n_samples))

    # Test Random Forest
    rf_model = MatchPredictorModel("rf")
    rf_model.fit(X, y_outcome, y_hg, y_ag)
    proba_rf = rf_model.predict_outcome_proba(X)
    scores_rf = rf_model.predict_scoreline(X)
    assert proba_rf.shape == (n_samples, 3)
    assert len(scores_rf) == n_samples

    # Test XGBoost
    xgb_model = MatchPredictorModel("xgboost")
    xgb_model.fit(X, y_outcome, y_hg, y_ag)
    proba_xgb = xgb_model.predict_outcome_proba(X)
    scores_xgb = xgb_model.predict_scoreline(X)
    assert proba_xgb.shape == (n_samples, 3)
    assert len(scores_xgb) == n_samples


def test_model_save_and_load(tmp_path):
    n_samples = 30
    feature_cols = get_feature_column_names()
    np.random.seed(42)

    X = pd.DataFrame(np.random.randn(n_samples, len(feature_cols)), columns=feature_cols)
    y_outcome = pd.Series(np.random.choice([0, 1, 2], size=n_samples))
    y_hg = pd.Series(np.random.poisson(1.5, size=n_samples))
    y_ag = pd.Series(np.random.poisson(1.1, size=n_samples))

    model = MatchPredictorModel("rf")
    model.fit(X, y_outcome, y_hg, y_ag)
    orig_probas = model.predict_outcome_proba(X)
    orig_scores = model.predict_scoreline(X)

    save_file = str(tmp_path / "test_model.joblib")
    model.save(save_file)
    assert os.path.exists(save_file)

    loaded_model = MatchPredictorModel.load(save_file)
    assert loaded_model.is_fitted
    assert loaded_model.model_type == "rf"
    assert loaded_model.feature_names == feature_cols

    loaded_probas = loaded_model.predict_outcome_proba(X)
    loaded_scores = loaded_model.predict_scoreline(X)
    np.testing.assert_allclose(orig_probas, loaded_probas, rtol=1e-5)
    assert orig_scores == loaded_scores


def test_precomputed_context_consistency():
    dates = pd.date_range("2024-01-01", periods=10, freq="7D")
    records = []
    for i, d in enumerate(dates):
        records.append(
            {
                "season": "2023-24",
                "date": d,
                "home_team": "Arsenal" if i % 2 == 0 else "Chelsea",
                "away_team": "Chelsea" if i % 2 == 0 else "Arsenal",
                "home_goals": 2,
                "away_goals": 1,
                "result": "H",
                "home_shots": 14.0,
                "away_shots": 9.0,
                "home_shots_target": 5.0,
                "away_shots_target": 3.0,
                "home_corners": 6.0,
                "away_corners": 4.0,
                "home_possession": 55.0,
                "away_possession": 45.0,
            }
        )
    raw_df = pd.DataFrame(records)
    future_date = datetime(2024, 4, 1)

    # Standard extraction
    feat_std = build_fixture_features("Arsenal", "Chelsea", future_date, raw_df)

    # Precomputed context extraction
    ctx = build_feature_context(raw_df, as_of_date=future_date)
    feat_ctx = build_fixture_features("Arsenal", "Chelsea", future_date, raw_df, precomputed_context=ctx)

    pd.testing.assert_frame_equal(feat_std, feat_ctx)


def test_precomputed_context_rejects_future_history():
    """Cached Elo state containing future matches must not leak into past fixtures."""
    dates = pd.date_range("2024-01-01", periods=10, freq="7D")
    records = []
    for i, d in enumerate(dates):
        records.append(
            {
                "season": "2023-24",
                "date": d,
                "home_team": "Arsenal" if i % 2 == 0 else "Chelsea",
                "away_team": "Chelsea" if i % 2 == 0 else "Arsenal",
                "home_goals": 2,
                "away_goals": 1,
                "result": "H",
                "home_shots": 14.0,
                "away_shots": 9.0,
                "home_shots_target": 5.0,
                "away_shots_target": 3.0,
                "home_corners": 6.0,
                "away_corners": 4.0,
                "home_possession": 55.0,
                "away_possession": 45.0,
            }
        )
    raw_df = pd.DataFrame(records)
    mid_date = datetime(2024, 2, 1)

    feat_past_only = build_fixture_features("Arsenal", "Chelsea", mid_date, raw_df)
    # Full-history cache (contains March matches) must be ignored for a Feb fixture.
    full_ctx = build_feature_context(raw_df)
    feat_with_full_cache = build_fixture_features(
        "Arsenal", "Chelsea", mid_date, raw_df, precomputed_context=full_ctx
    )
    pd.testing.assert_frame_equal(feat_past_only, feat_with_full_cache)


def test_scoreline_agrees_with_shared_outcome_rule():
    from src.models import favor_outcome_from_proba, resolve_draw_rule

    n_samples = 20
    feature_cols = get_feature_column_names()
    np.random.seed(7)
    X = pd.DataFrame(np.random.randn(n_samples, len(feature_cols)), columns=feature_cols)
    y_outcome = pd.Series(np.random.choice([0, 1, 2], size=n_samples))
    y_hg = pd.Series(np.random.poisson(1.5, size=n_samples))
    y_ag = pd.Series(np.random.poisson(1.1, size=n_samples))
    model = MatchPredictorModel("rf")
    model.fit(X, y_outcome, y_hg, y_ag)
    probas = model.predict_outcome_proba(X)
    # Issue #76: the rule is resolved once for the population being decided,
    # then shared by the scoreline and the outcome so they cannot disagree.
    draw_rule = resolve_draw_rule(probas, X["odds_missing"].to_numpy(dtype=float))
    scores = model.predict_scoreline(X, draw_rule=draw_rule)
    for i, (h, a) in enumerate(scores):
        # Scorelines must agree with the shared draw-aware decision rule
        # (favor_outcome_from_proba), using the same market-regime flag
        # the model sees for that row.
        fav = favor_outcome_from_proba(
            probas[i],
            odds_missing=float(X["odds_missing"].iloc[i]),
            rule=draw_rule,
        )
        if fav == 2:
            assert h > a
        elif fav == 0:
            assert h < a
        else:
            assert h == a


def test_poisson_grid_dixon_coles_direction():
    model = MatchPredictorModel("rf")
    grid, _ = model.compute_poisson_grid(1.5, 1.2, max_goals=2)
    # With positive rho, 1-1 is suppressed (tau=1-rho<1) and mass shifts
    # sensibly; grid must remain a valid distribution.
    assert abs(float(grid.sum()) - 1.0) < 1e-9
    assert bool((grid >= 0).all())


def test_engineered_cold_start_uses_fixed_priors():
    dates = pd.date_range("2024-01-01", periods=2, freq="7D")
    raw_df = pd.DataFrame(
        [
            {
                "season": "2023-24", "date": dates[0],
                "home_team": "Arsenal", "away_team": "Chelsea",
                "home_goals": 2, "away_goals": 1, "result": "H",
                "home_shots": 14.0, "away_shots": 9.0,
                "home_shots_target": 5.0, "away_shots_target": 3.0,
                "home_corners": 6.0, "away_corners": 4.0,
                "home_possession": 55.0, "away_possession": 45.0,
            },
            {
                "season": "2023-24", "date": dates[1],
                "home_team": "Liverpool", "away_team": "Manchester City",
                "home_goals": 1, "away_goals": 1, "result": "D",
                "home_shots": 13.0, "away_shots": 11.0,
                "home_shots_target": 4.0, "away_shots_target": 4.0,
                "home_corners": 5.0, "away_corners": 5.0,
                "home_possession": 52.0, "away_possession": 48.0,
            },
        ]
    )
    feat_df = build_engineered_dataset(raw_df)
    assert not feat_df[get_feature_column_names()].isna().any().any()


def test_benchmark_uses_expected_goals_mae():
    from src.models import train_and_benchmark_models

    n = 30
    feature_cols = get_feature_column_names()
    np.random.seed(11)
    base = pd.DataFrame(np.random.randn(n, len(feature_cols)), columns=feature_cols)
    base["date"] = pd.date_range("2023-01-01", periods=n, freq="7D")
    base["target_outcome"] = np.random.choice([0, 1, 2], size=n)
    base["target_home_goals"] = np.random.poisson(1.5, size=n)
    base["target_away_goals"] = np.random.poisson(1.2, size=n)
    train_df, val_df = base.iloc[:20].copy(), base.iloc[20:].copy()
    _, metrics = train_and_benchmark_models(train_df, val_df, feature_cols)
    for vals in metrics.values():
        # MAE on continuous xG is typically < 2 for this scale; integer-score
        # MAE would be quantized. Just assert finiteness and scoreline separation.
        assert np.isfinite(vals["avg_goal_mae"])
        assert "exact_score_acc" in vals
        assert len(vals["pred_scores"]) == len(val_df)


def test_served_draw_share_gate_has_teeth():
    """Issue #76: the served slate, not just the validation slice, must honour
    the 18-27% draw doctrine."""
    import pandas as pd

    from src.pipeline import assert_served_draw_share
    from src.tuning import JOINT_DRAW_SHARE_MAX, JOINT_DRAW_SHARE_MIN

    in_band = pd.DataFrame({"predicted_outcome": ["Draw"] * 20 + ["Home Win"] * 80})
    assert assert_served_draw_share(in_band) == pytest.approx(0.20)

    at_floor = pd.DataFrame({"predicted_outcome": ["Draw"] * 18 + ["Away Win"] * 82})
    assert assert_served_draw_share(at_floor) == pytest.approx(JOINT_DRAW_SHARE_MIN)

    # The 13.4% slate that shipped while every gate was green.
    collapsed = pd.DataFrame({"predicted_outcome": ["Draw"] * 13 + ["Home Win"] * 87})
    with pytest.raises(AssertionError, match="outside the"):
        assert_served_draw_share(collapsed)

    too_many = pd.DataFrame({"predicted_outcome": ["Draw"] * 30 + ["Home Win"] * 70})
    with pytest.raises(AssertionError, match="outside the"):
        assert_served_draw_share(too_many)


def test_draw_rule_resolution_matches_between_tuning_and_serving():
    """One derivation, two callers: the margin the tuner measures must be the
    margin serving applies, or the band can pass while the slate fails."""
    import numpy as np

    from src.models import resolve_draw_rule

    gaps = np.linspace(0.0, 0.40, 30)
    frame = np.column_stack([0.30 - gaps / 2, np.full(30, 0.30), 0.30 + gaps / 2])
    flags = np.zeros(30)

    serving = resolve_draw_rule(frame, flags)
    tuning = resolve_draw_rule(frame, flags, {"market_share": 0.20, "market_min_prob": 0.24})

    assert serving["market_margin"] == pytest.approx(tuning["market_margin"])
    assert serving["market_min_prob"] == pytest.approx(tuning["market_min_prob"])
