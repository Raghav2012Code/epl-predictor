"""Unit tests for the Elo-Poisson member and the stacked ensemble."""

import numpy as np
import pandas as pd
import pytest

from src.feature_engineering import get_feature_column_names
from src.models import (
    EloPoissonModel,
    MatchPredictorModel,
    StackedEnsembleModel,
    blend_market_probabilities,
    fit_goal_calibration,
    fit_venue_goal_calibration,
    favor_outcome_from_proba,
    resolve_draw_rule,
    select_calibration_method,
    train_stacked_ensemble,
)


def test_market_blend_maps_bookmaker_home_draw_away_to_model_order():
    model = np.array([[0.30, 0.20, 0.50]])
    market_hda = np.array([[0.60, 0.25, 0.15]])

    blended = blend_market_probabilities(model, market_hda, np.array([0.0]), np.array([0.5]))

    np.testing.assert_allclose(blended, [[0.225, 0.225, 0.55]])


def test_goal_calibration_is_bounded_and_uses_observed_to_predicted_ratio():
    home, away = fit_goal_calibration(
        np.array([1.0, 2.0]), np.array([1.0, 1.0]),
        np.array([2.0, 2.0]), np.array([0.5, 1.0]),
    )

    assert home == 1.25
    assert away == 0.8


def _frames(n_train=120, n_val=40, seed=5):
    rng = np.random.RandomState(seed)
    cols = get_feature_column_names()
    n_feat = len(cols)
    elos = rng.uniform(1600, 1900, size=(n_train + n_val, 2))

    def _mk(n, start):
        X = pd.DataFrame(rng.randn(n, n_feat), columns=cols)
        X["home_elo"] = elos[start:start + n, 0]
        X["away_elo"] = elos[start:start + n, 1]
        X["elo_diff"] = (X["home_elo"] + 65.0) - X["away_elo"]
        X["odds_missing"] = 0.0
        # Goals carry a real Elo signal so slope fitting is meaningful.
        strength = (X["home_elo"].values - X["away_elo"].values) / 400.0
        hg = rng.poisson(np.maximum(0.3, 1.4 + strength))
        ag = rng.poisson(np.maximum(0.3, 1.1 - strength))
        res = np.where(hg > ag, 2, np.where(hg < ag, 0, 1))
        df = X.copy()
        df["target_outcome"] = res
        df["target_home_goals"] = hg
        df["target_away_goals"] = ag
        return df

    return _mk(n_train, 0), _mk(n_val, n_train), cols


def test_elo_member_uses_train_means_only():
    train, val, cols = _frames()
    model = EloPoissonModel().fit(
        train[cols], train["target_outcome"],
        train["target_home_goals"], train["target_away_goals"],
    )
    assert model.mu_h == pytest.approx(float(train["target_home_goals"].mean()))
    assert model.mu_a == pytest.approx(float(train["target_away_goals"].mean()))
    assert 0.0 <= model.beta <= 2.0
    # A big home Elo edge must raise home expectancy above the mean.
    strong = train[cols].iloc[:5].copy()
    strong["home_elo"] = 1950.0
    strong["away_elo"] = 1600.0
    hg, ag = model.predict_expected_goals(strong)
    assert bool((hg > model.mu_h).all())
    assert bool((ag < model.mu_a).all())


def test_elo_member_probas_and_scoreline_contract():
    train, val, cols = _frames()
    model = EloPoissonModel().fit(
        train[cols], train["target_outcome"],
        train["target_home_goals"], train["target_away_goals"],
    )
    assert model.calibrate_temperature(val[cols], val["target_outcome"]) >= 1.0
    probas = model.predict_outcome_proba(val[cols])
    assert probas.shape == (len(val), 3)
    assert np.allclose(probas.sum(axis=1), 1.0)
    # Issue #76: resolve the share-based rule for this population, then assert
    # the scoreline agrees with the outcome the same rule produces.
    draw_rule = resolve_draw_rule(probas, val["odds_missing"].to_numpy(dtype=float))
    for i, (h, a) in enumerate(model.predict_scoreline(val[cols], draw_rule=draw_rule)):
        fav = favor_outcome_from_proba(probas[i], rule=draw_rule)
        assert (h > a) if fav == 2 else ((h == a) if fav == 1 else (h < a))


def test_calibration_upgrade_compares_methods_and_persists_winner():
    train, val, cols = _frames()
    model = MatchPredictorModel("rf").fit(
        train[cols], train["target_outcome"], train["target_home_goals"], train["target_away_goals"]
    )

    result = model.calibrate_outcome(val[cols], val["target_outcome"])

    assert result["winner"] in {"temperature", "vector", "sigmoid", "isotonic"}
    assert set(result["scores"]) == {"temperature", "vector", "sigmoid", "isotonic"}
    assert model.calibration_method == result["winner"]
    assert np.allclose(model.predict_outcome_proba(val[cols]).sum(axis=1), 1.0)


def test_all_three_calibration_candidates_are_actually_evaluated():
    """Guards against a candidate silently dying and narrowing the choice.

    CalibratedClassifierCV(cv="prefit") was removed in scikit-learn 1.9 and
    raises InvalidParameterError, which subclasses ValueError. The former
    broad `except` turned that into an `inf` score, so sigmoid and isotonic
    were unreachable and "compares three strategies" was never true. Asserting
    only that the winner is one of three names passes even when two are dead.
    Vector scaling joined the candidate set afterwards; it is checked here too.
    """
    train, val, cols = _frames()
    model = MatchPredictorModel("rf").fit(
        train[cols], train["target_outcome"], train["target_home_goals"], train["target_away_goals"]
    )

    scores = model.calibrate_outcome(val[cols], val["target_outcome"])["scores"]

    for method in ("vector", "sigmoid", "isotonic"):
        assert np.isfinite(scores[method]), f"{method} calibration was not evaluated"
        assert scores[method] > 0.0


def test_market_blend_calibration_does_not_compound_a_previous_weight():
    """The blend grid must search a clean base, not a re-blended one.

    predict_outcome_proba applies the market blend unconditionally, so
    grid-searching over its own output compounded the weight as
    1-(1-w_old)(1-w_new) and could exceed market_blend_max_weight.
    """
    train, val, cols = _frames()
    model = MatchPredictorModel("rf").fit(
        train[cols], train["target_outcome"], train["target_home_goals"], train["target_away_goals"]
    )

    model.market_blend_weight = 0.30
    weight, _ = model.calibrate_market_blend(val[cols], val["target_outcome"])

    assert 0.0 <= weight <= 0.50
    assert model.market_blend_weight == weight


def test_stacked_goal_corrections_are_applied_not_just_recorded():
    """The stacked override must apply the corrections calibrate_goals fits.

    calibrate_goals fits from this method's own output and persists the result
    to the checkpoint, models/metrics.json and /model-info. Because the
    override shadowed the base implementation, the corrections were computed,
    reported, and never used.
    """
    train, val, cols = _frames()
    stacked = train_stacked_ensemble(train, val, cols, n_oof_splits=3)

    before_home, before_away = stacked.predict_expected_goals(val[cols])
    stacked.calibrate_goals(
        val[cols].iloc[:20], val["target_home_goals"].iloc[:20], val["target_away_goals"].iloc[:20]
    )
    after_home, after_away = stacked.predict_expected_goals(val[cols])

    assert not np.allclose(before_home, after_home) or not np.allclose(before_away, after_away), (
        "calibrate_goals had no effect on the stacked ensemble"
    )


def test_stacked_calibration_score_is_measured_not_a_sentinel():
    """Member-only models must report a real score, not a fabricated 0.0.

    StackedEnsembleModel.classifier is None, so calibrate_outcome takes the
    no-classifier branch. That branch used to store a literal 0.0, which reads
    as a perfect calibration score once persisted and served.
    """
    train, val, cols = _frames()
    stacked = train_stacked_ensemble(train, val, cols, n_oof_splits=3)

    result = stacked.calibrate_outcome(val[cols], val["target_outcome"])

    assert result["scores"]["temperature"] != 0.0
    assert result["scores"]["temperature"] > 0.0


def test_calibration_method_round_trips_in_checkpoint(tmp_path):
    train, val, cols = _frames()
    model = MatchPredictorModel("rf").fit(
        train[cols], train["target_outcome"], train["target_home_goals"], train["target_away_goals"]
    )
    model.calibrate_outcome(val[cols], val["target_outcome"])
    path = tmp_path / "model.joblib"
    model.save(str(path))

    loaded = MatchPredictorModel.load(str(path))
    assert loaded.calibration_method == model.calibration_method
    # The parameters behind the method must survive too, or a reloaded model
    # silently serves an uncalibrated map under a calibrated method name.
    assert loaded.calibration_params == model.calibration_params
    assert np.allclose(
        loaded.predict_outcome_proba(val[cols]),
        model.predict_outcome_proba(val[cols]),
    )


def test_vector_scaling_fits_and_identity_weights_are_a_no_op():
    from src.models import apply_vector_scaling, fit_vector_scaling

    rng = np.random.RandomState(3)
    logits = rng.randn(400, 3) * 3.0
    probas = np.exp(logits - logits.max(axis=1, keepdims=True))
    probas = probas / probas.sum(axis=1, keepdims=True)
    y = rng.randint(0, 3, size=400)

    def _nll(p):
        return float(-np.mean(np.log(np.clip(p[np.arange(len(y)), y], 1e-15, 1.0))))

    weights, intercept = fit_vector_scaling(probas, y)
    assert np.asarray(weights).shape == (3, 3)
    assert len(intercept) == 3
    scaled = apply_vector_scaling(probas, weights, intercept)
    assert np.allclose(scaled.sum(axis=1), 1.0)
    assert _nll(scaled) < _nll(probas)
    np.testing.assert_allclose(
        apply_vector_scaling(probas, np.eye(3), [0.0, 0.0, 0.0]), probas
    )


def test_calibration_params_describe_the_chosen_method():
    train, val, cols = _frames()
    model = MatchPredictorModel("rf").fit(
        train[cols], train["target_outcome"], train["target_home_goals"], train["target_away_goals"]
    )

    winner = model.calibrate_outcome(val[cols], val["target_outcome"])["winner"]

    params = model.calibration_params
    if winner == "temperature":
        assert params == {"temperature": model.calibration_temperature}
    elif winner == "vector":
        assert np.asarray(params["weights"]).shape == (3, 3)
        assert len(params["intercept"]) == 3
    else:
        assert params["method"] == winner
    assert model.calibration_selection_metric == "rps"
    assert set(model.calibration_scores_nll) == {"temperature", "vector", "sigmoid", "isotonic"}
    # The curve is the evidence for the temperature grid, identity included.
    curve = model.calibration_temperature_curve
    assert any(abs(point["temperature"] - 1.0) < 1e-9 for point in curve)
    assert all(point["nll"] > 0.0 and point["rps"] > 0.0 for point in curve)


def test_a_vector_winner_is_applied_to_predictions():
    train, val, cols = _frames()
    model = MatchPredictorModel("rf").fit(
        train[cols], train["target_outcome"], train["target_home_goals"], train["target_away_goals"]
    )
    raw = model.predict_outcome_proba(val[cols], apply_temperature=False)

    # A 0.5 weight is a temperature-2 style flattening: a real map, so the
    # served probabilities must move off the uncalibrated base.
    model.calibration_method = "vector"
    model.calibration_params = {"weights": [0.5, 0.5, 0.5], "intercept": [0.0, 0.0, 0.0]}
    applied = model.predict_outcome_proba(val[cols])

    assert not np.allclose(applied, raw)
    assert np.allclose(applied.sum(axis=1), 1.0)


def test_reliability_curves_render(tmp_path):
    from src.evaluate import plot_reliability_curves

    path = plot_reliability_curves(
        np.array([0, 1, 2, 0, 1, 2]),
        {"RF": np.full((6, 3), 1 / 3)},
        output_path=str(tmp_path / "reliability.png"),
    )
    assert path.endswith("reliability.png")


def test_rps_panel_renders(tmp_path):
    from src.evaluate import plot_rps_comparison

    path = plot_rps_comparison(
        {"RF": 0.21, "Stacked": 0.22},
        output_path=str(tmp_path / "rps.png"),
    )
    assert path.endswith("rps.png")


def test_stacked_meta_shapes_and_determinism():
    train, val, cols = _frames()
    first = train_stacked_ensemble(train, val, cols)
    second = train_stacked_ensemble(train, val, cols)
    p1 = first.predict_outcome_proba(val[cols])
    p2 = second.predict_outcome_proba(val[cols])
    assert p1.shape == (len(val), 3)
    assert np.allclose(p1.sum(axis=1), 1.0)
    assert np.allclose(p1, p2)  # fixed seeds everywhere
    assert first.meta.coef_.shape[1] == 12  # 4 members x 3 classes
    hg, ag = first.predict_expected_goals(val[cols])
    assert hg.shape == ag.shape == (len(val),)
    assert len(first.predict_scoreline(val[cols])) == len(val)


def test_stacked_save_load_dispatch_and_refit(tmp_path):
    train, val, cols = _frames()
    stacked = train_stacked_ensemble(train, val, cols)
    path = str(tmp_path / "stacked.joblib")
    stacked.save(path)
    loaded = MatchPredictorModel.load(path)
    assert isinstance(loaded, StackedEnsembleModel)
    assert loaded.model_type == "stacked"
    assert np.allclose(
        loaded.predict_outcome_proba(val[cols]),
        stacked.predict_outcome_proba(val[cols]),
    )
    # Refit keeps meta weights frozen while members re-learn.
    before = loaded.meta.coef_.copy()
    refit = loaded.fit(val[cols], val["target_outcome"],
                       val["target_home_goals"], val["target_away_goals"])
    assert np.array_equal(refit.meta.coef_, before)
    assert refit.is_fitted

    # The calibration choice and its parameters must survive a stacked
    # checkpoint too: member-only models pick from the output-space maps.
    refit.calibrate_outcome(val[cols], val["target_outcome"])
    second_path = str(tmp_path / "stacked_calibrated.joblib")
    refit.save(second_path)
    reloaded = MatchPredictorModel.load(second_path)
    assert isinstance(reloaded, StackedEnsembleModel)
    assert reloaded.calibration_method == refit.calibration_method
    assert reloaded.calibration_params == refit.calibration_params
    assert np.allclose(
        reloaded.predict_outcome_proba(val[cols]),
        refit.predict_outcome_proba(val[cols]),
    )


def test_probas_stay_three_columns_on_degenerate_slices():
    # Members train on realistic 3-class data, but the calibration slice
    # carries only two classes: the meta-learner then emits 2 columns and
    # every consumer still requires (N, 3) in [Away, Draw, Home] order.
    rng = np.random.RandomState(0)
    cols = get_feature_column_names()
    n_feat = len(cols)

    def _mk(n, labels):
        X = pd.DataFrame(rng.randn(n, n_feat), columns=cols)
        X["home_elo"] = 1800.0
        X["away_elo"] = 1700.0
        X["elo_diff"] = 165.0
        X["odds_missing"] = 0.0
        df = X.copy()
        df["target_outcome"] = np.array(labels)
        df["target_home_goals"] = rng.poisson(1.4, size=n)
        df["target_away_goals"] = rng.poisson(1.1, size=n)
        return df

    train = _mk(30, [0, 1, 2] * 10)
    val = _mk(12, [0, 2] * 6)
    stacked = train_stacked_ensemble(train, val, cols)
    probas = stacked.predict_outcome_proba(val[cols])
    assert probas.shape == (12, 3)
    assert np.allclose(probas.sum(axis=1), 1.0)
    assert len(stacked.predict_scoreline(val[cols])) == 12
    single = MatchPredictorModel("rf").apply_params({"n_estimators": 10})
    single.fit(train[cols], train["target_outcome"],
               train["target_home_goals"], train["target_away_goals"])
    solo = single.predict_outcome_proba(val[cols])
    assert solo.shape == (12, 3)


def test_export_benchmark_includes_stacked():
    from types import SimpleNamespace

    from export_web_data import build_benchmark

    def _entry(**kw):
        base = {
            "accuracy": 0.45, "macro_f1": 0.4, "log_loss": 1.03,
            "rps": 0.2068,
            "mae_home_goals": 0.95, "mae_away_goals": 0.86,
            "avg_goal_mae": 0.9, "within_1_goal_acc": 0.58,
            "exact_score_acc": 0.09,
            "feature_importances": pd.Series([0.5, 0.5], index=["a", "b"]),
        }
        base.update(kw)
        return base

    fake = SimpleNamespace(
        metrics={"Random Forest": _entry(), "XGBoost": _entry(), "Stacked": _entry()},
        best_model_name="Stacked",
    )
    payload = build_benchmark(fake)
    assert payload["productionModel"] == "Stacked"
    assert [m["name"] for m in payload["models"]] == ["Random Forest", "XGBoost", "Stacked"]
    assert [m["isProduction"] for m in payload["models"]] == [False, False, True]
    assert all(m["rps"] == 0.2068 for m in payload["models"])


def test_evaluation_helpers_match_plot_inputs(tmp_path):
    from types import SimpleNamespace

    from export_web_data import build_evaluation
    from src.evaluate import confusion_counts, goal_error_counts, plot_goal_error_distribution

    y = np.array([0, 1, 2, 2, 2, 0])
    preds = np.array([0, 2, 2, 2, 1, 0])
    cm = confusion_counts(y, preds)
    assert cm.sum() == len(y) and cm[2, 2] == 2 and cm[1, 2] == 1

    goals = goal_error_counts([1, 0, 3], [2, 1, 0], [(1, 1), (5, 1), (1, 0)])
    assert goals["home_residuals"].sum() == 2  # the +5 residual falls outside -4..4
    assert goals["actual_goals"].sum() == 6
    plot_goal_error_distribution(np.array([1, 0, 3]), np.array([2, 1, 0]), [(1, 1), (5, 1), (1, 0)],
                                 output_path=str(tmp_path / "goals.png"))

    proba = np.full((6, 3), 1 / 3)
    metrics = {"Stacked": {"eval_y_outcome": y, "val_preds": preds, "val_proba": proba,
                           "eval_y_home_goals": np.array([1, 0, 3]), "eval_y_away_goals": np.array([2, 1, 0]),
                           "eval_pred_scores": [(1, 1), (0, 1), (1, 0)]}}
    payload = build_evaluation(SimpleNamespace(metrics=metrics, best_model_name="Stacked"))
    assert payload["matches"] == 6
    assert payload["confusion"]["Stacked"] == cm.tolist()
    assert len(payload["reliability"]["Stacked"]) == 3
    assert payload["goalError"]["residuals"] == list(range(-4, 5))
    assert payload["goalError"]["goals"] == list(range(0, 6))


def _selection_losses(seed: int = 7, n: int = 78, shift: float = 0.0, noise: float = 0.02):
    """Per-match RPS for an incumbent and one challenger, as selection sees it."""
    generator = np.random.default_rng(seed)
    incumbent = generator.uniform(0.15, 0.35, n)
    challenger = incumbent + shift + generator.normal(0.0, noise, n)
    return {"temperature": incumbent, "vector": challenger}


def test_calibration_selection_keeps_the_incumbent_on_noise():
    # ~78 rows: a challenger that is only noise-level better must not displace
    # the incumbent, which is exactly the XGBoost/isotonic failure mode.
    winner, evidence = select_calibration_method(_selection_losses(shift=-0.0005, noise=0.02))

    assert winner == "temperature"
    assert evidence["switched"] is False
    assert evidence["challengers"]["vector"]["qualifies"] is False


def test_calibration_selection_switches_on_a_real_improvement():
    winner, evidence = select_calibration_method(_selection_losses(shift=-0.03, noise=0.005))

    assert winner == "vector"
    assert evidence["switched"] is True
    assert evidence["challengers"]["vector"]["ci"][1] < 0.0


def test_calibration_selection_never_promotes_a_worse_candidate():
    winner, evidence = select_calibration_method(_selection_losses(shift=0.03, noise=0.005))

    assert winner == "temperature"
    assert evidence["challengers"]["vector"]["qualifies"] is False


def test_calibration_selection_is_deterministic_and_skips_dead_candidates():
    losses = _selection_losses(shift=-0.03, noise=0.005)
    losses["isotonic"] = np.full(78, np.inf)
    losses["sigmoid"] = np.array([0.1, 0.2])  # wrong length: ineligible

    first = select_calibration_method(losses)
    second = select_calibration_method(losses)

    assert first == second
    assert "isotonic" not in first[1]["challengers"]
    assert "sigmoid" not in first[1]["challengers"]


def test_venue_goal_corrections_shrink_toward_the_global_correction():
    # Calibration slices carry ~8 rows per venue, so a thin venue's wild raw
    # ratio must be pulled back toward the global correction, while a thick
    # venue keeps almost all of its own signal.
    predicted_home = np.ones(48)
    predicted_away = np.ones(48)
    actual_home = np.ones(48)
    actual_away = np.ones(48)
    actual_home[:8] = 2.0  # thin venue: raw ratio clips at the 1.25 bound
    venues = ["Thin"] * 8 + ["Thick"] * 40

    record = fit_venue_goal_calibration(
        predicted_home, predicted_away, actual_home, actual_away, venues,
        global_home=1.05, global_away=1.0, shrinkage_matches=20.0,
    )

    thin = record["venues"]["Thin"]
    thick = record["venues"]["Thick"]
    assert thin["raw_home"] == pytest.approx(1.25)
    assert 1.05 < thin["home"] < 1.25
    assert thin["shrink_weight"] == pytest.approx(round(8 / 28, 6))
    assert thick["raw_home"] == pytest.approx(1.0)
    assert thick["home"] == pytest.approx(1.0167, abs=1e-3)
    assert thick["shrink_weight"] > thin["shrink_weight"]


def test_venue_goal_corrections_record_their_derivation_and_degrade_safely():
    empty = fit_venue_goal_calibration([], [], [], [], [], 1.0, 1.0)
    assert empty["venues"] == {}
    assert empty["global"] == {"home": 1.0, "away": 1.0}

    mismatched = fit_venue_goal_calibration([1.0], [1.0], [1.0], [1.0], ["A", "B"], 1.0, 1.0)
    assert mismatched["venues"] == {}

    record = fit_venue_goal_calibration(
        np.ones(4), np.ones(4), np.full(4, 1.2), np.ones(4), ["A"] * 4, 1.0, 1.0
    )
    entry = record["venues"]["A"]
    assert record["shrinkage_matches"] == 20.0
    assert entry["rows"] == 4
    assert entry["raw_home"] == pytest.approx(1.2)
    assert entry["home"] == pytest.approx((4 * 1.2 + 20 * 1.0) / 24)
    assert entry["shrink_weight"] == pytest.approx(round(4 / 24, 6))
