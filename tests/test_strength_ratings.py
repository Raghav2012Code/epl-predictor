"""Chronological attack/defence strength ratings (issue #68).

Ratings must be fitted on strictly earlier matches only, cold-start clubs
must fall back to documented priors, and fold snapshots must be deterministic
and inspectable. These ratings are a diagnostic, not a model feature.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from src.models import build_rolling_folds
from src.strength import (
    COLD_START_ATTACK,
    COLD_START_DEFENCE,
    STRENGTH_FEATURE_COLUMNS,
    build_strength_diagnostics,
    build_strength_features,
    fit_strength_ratings,
    strength_features_from_ratings,
)

CUTOFF = "2024-03-01"


def _match(day, home: str, away: str, home_goals: int, away_goals: int) -> dict:
    return {
        "date": pd.Timestamp(day),
        "home_team": home,
        "away_team": away,
        "home_goals": home_goals,
        "away_goals": away_goals,
    }


def _round_robin(rounds: int = 6, start: str = "2024-01-01") -> pd.DataFrame:
    """Four clubs, weekly matches, deterministic rotating results."""
    clubs = ["Alpha", "Bravo", "Charlie", "Delta"]
    rows = []
    for i in range(rounds):
        for leg in range(2):
            rows.append(
                _match(
                    pd.Timestamp(start) + pd.Timedelta(days=7 * i),
                    clubs[(i + leg) % 4],
                    clubs[(i + leg + 1) % 4],
                    (i + leg) % 3,
                    (i + leg + 1) % 2,
                )
            )
    return pd.DataFrame(rows)


def test_ratings_ignore_matches_on_or_after_the_cutoff() -> None:
    frame = _round_robin()
    baseline = fit_strength_ratings(frame, CUTOFF)

    # Plant future results, including one exactly on the cutoff: neither may
    # enter the fit, and no new club may join the rated universe.
    planted = pd.concat(
        [
            frame,
            pd.DataFrame(
                [
                    _match(CUTOFF, "Alpha", "Bravo", 9, 0),
                    _match("2024-04-01", "Charlie", "Delta", 0, 9),
                ]
            ),
        ],
        ignore_index=True,
    )
    after = fit_strength_ratings(planted, CUTOFF)

    pd.testing.assert_frame_equal(baseline, after)
    assert set(after.index) == set(baseline.index)

    # The test has teeth: changing a strictly earlier result does move ratings.
    changed = frame.copy()
    changed.loc[changed.index[-1], "home_goals"] = 9
    assert not fit_strength_ratings(changed, CUTOFF).equals(baseline)


def test_cold_start_clubs_fall_back_to_documented_priors() -> None:
    ratings = fit_strength_ratings(_round_robin(), CUTOFF, clubs=["Promoted United"])
    row = ratings.loc["Promoted United"]
    assert bool(row["cold_start"]) is True
    assert int(row["matches"]) == 0
    assert row["attack"] == pytest.approx(COLD_START_ATTACK)
    assert row["defence"] == pytest.approx(COLD_START_DEFENCE)
    assert COLD_START_ATTACK > 0.0 and COLD_START_DEFENCE > 0.0

    # A club whose only match is after the cutoff is cold-start too: the
    # future row is not read, so it cannot influence its own prior.
    late = pd.concat(
        [_round_robin(), pd.DataFrame([_match("2024-04-01", "Late FC", "Alpha", 6, 0)])],
        ignore_index=True,
    )
    late_ratings = fit_strength_ratings(late, CUTOFF, clubs=["Late FC"])
    assert "Late FC" not in fit_strength_ratings(late, CUTOFF).index
    assert late_ratings.loc["Late FC", "attack"] == pytest.approx(COLD_START_ATTACK)
    assert late_ratings.loc["Late FC", "defence"] == pytest.approx(COLD_START_DEFENCE)

    # No prior matches at all: the league-mean fallback still yields priors.
    empty_prior = fit_strength_ratings(
        pd.DataFrame([_match("2024-04-01", "Late FC", "Alpha", 6, 0)]), CUTOFF, clubs=["Late FC"]
    )
    assert empty_prior.loc["Late FC", "attack"] == pytest.approx(COLD_START_ATTACK)
    assert empty_prior.loc["Late FC", "defence"] == pytest.approx(COLD_START_DEFENCE)


def test_fold_snapshots_are_deterministic_and_inspectable() -> None:
    folds = build_rolling_folds(_round_robin(rounds=12), n_folds=3, validation_from="2024-02-01")
    first = build_strength_diagnostics(folds)
    second = build_strength_diagnostics(folds)

    assert first == second
    assert len(first) == len(folds) == 3
    for snapshot, (train_df, val_df) in zip(first, folds):
        assert snapshot["cutoff"] == str(pd.to_datetime(val_df["date"]).min().date())
        # Strictly earlier history only: the snapshot cutoff is past every
        # training row the ratings were fitted on.
        assert pd.to_datetime(train_df["date"]).max() < pd.Timestamp(snapshot["cutoff"])
        assert set(snapshot["clubs"]) == set(val_df["home_team"]) | set(val_df["away_team"])
        for entry in snapshot["clubs"].values():
            assert set(entry) == {"attack", "defence", "matches", "cold_start"}
            assert np.isfinite(entry["attack"]) and np.isfinite(entry["defence"])
            assert entry["attack"] > 0.0 and entry["defence"] > 0.0
            assert entry["matches"] >= 0


def test_ratings_shrink_toward_the_league_mean() -> None:
    frame = pd.concat(
        [_round_robin(), pd.DataFrame([_match("2024-02-01", "Epsilon", "Alpha", 8, 0)])],
        ignore_index=True,
    )
    # Heavy shrinkage pulls a one-match club back to the league mean of 1.0.
    heavy = fit_strength_ratings(frame, CUTOFF, clubs=["Epsilon"], shrinkage_matches=1000.0)
    assert heavy.loc["Epsilon", "attack"] == pytest.approx(1.0, abs=0.05)
    assert heavy.loc["Epsilon", "defence"] == pytest.approx(1.0, abs=0.05)

    # Default shrinkage leaves the signal but keeps it well below the raw ratio.
    default = fit_strength_ratings(frame, CUTOFF, clubs=["Epsilon"])
    assert 1.0 < default.loc["Epsilon", "attack"] < heavy.loc["Epsilon", "attack"] + 5.0


def test_ratings_order_clubs_by_opponent_adjusted_performance() -> None:
    day = pd.Timestamp("2024-01-01")
    rows = []
    for i in range(8):
        rows.extend(
            [
                _match(day + pd.Timedelta(days=7 * i), "Strong", "Weak", 3, 0),
                _match(day + pd.Timedelta(days=7 * i), "Weak", "Strong", 0, 3),
                _match(day + pd.Timedelta(days=7 * i), "Middling", "Ordinary", 1, 1),
            ]
        )
    ratings = fit_strength_ratings(pd.DataFrame(rows), CUTOFF)

    assert ratings.loc["Strong", "attack"] > ratings.loc["Middling", "attack"] > ratings.loc["Weak", "attack"]
    assert ratings.loc["Strong", "defence"] < ratings.loc["Middling", "defence"] < ratings.loc["Weak", "defence"]


def _feature_frame(rounds: int = 12) -> pd.DataFrame:
    """Chronological round-robin with the match_id the feature block needs."""
    return _round_robin(rounds=rounds).assign(match_id=lambda frame: frame.index)


def test_strength_features_match_between_training_and_serving() -> None:
    frame = _feature_frame()
    block = build_strength_features(frame)

    # Training path: the block's row for one match, fitted at that match's own
    # matchday. Serving path: the same fit, called the way build_fixture_features
    # calls it, from the history it would have had.
    match_id = int(frame.index[-1])
    match = frame.loc[match_id]
    cutoff = pd.Timestamp(match["date"])
    trained = block.loc[block["match_id"] == match_id].iloc[0]
    ratings = fit_strength_ratings(frame[frame["date"] < cutoff], cutoff)
    served = strength_features_from_ratings(ratings, match["home_team"], match["away_team"])

    for column in STRENGTH_FEATURE_COLUMNS:
        assert trained[column] == pytest.approx(served[column])


def test_strength_features_are_point_in_time() -> None:
    frame = _feature_frame()
    baseline = build_strength_features(frame)

    pivot = 20
    changed = frame.copy()
    changed.loc[pivot, "home_goals"] = 9
    after = build_strength_features(changed)

    # No row on or before the changed match may see it.
    assert baseline.iloc[: pivot + 1].to_dict("records") == after.iloc[: pivot + 1].to_dict("records")
    # Later rows must, or the assertion above proves nothing.
    assert baseline.iloc[pivot + 1 :].to_dict("records") != after.iloc[pivot + 1 :].to_dict("records")


def test_strength_features_use_documented_priors_for_cold_starts() -> None:
    frame = _feature_frame()
    ratings = fit_strength_ratings(frame, "2024-02-15")
    alpha_attack = float(ratings.loc["Alpha", "attack"])
    alpha_defence = float(ratings.loc["Alpha", "defence"])

    features = strength_features_from_ratings(ratings, "Promoted United", "Alpha")

    assert features["diff_strength_attack"] == pytest.approx(COLD_START_ATTACK - alpha_attack)
    assert features["diff_strength_defence"] == pytest.approx(alpha_defence - COLD_START_DEFENCE)
    assert features["strength_xg_for"] == pytest.approx(COLD_START_ATTACK * alpha_defence)
    assert features["strength_xg_against"] == pytest.approx(alpha_attack * COLD_START_DEFENCE)
