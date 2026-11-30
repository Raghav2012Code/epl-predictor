"""Chronological opponent-adjusted attack and defence strength ratings (issue #68).

Ratings are multiplicative factors against the league mean: ``1.0`` is an
average side. ``attack > 1`` means a club scores more than average;
``defence > 1`` means it concedes more than average (lower is better).

Fitting rules, all of which keep the diagnostic leak-free:

- Only matches with ``date < cutoff`` are read. Anything on or after the
  cutoff is invisible, so a fixture's ratings cannot see its own result.
- Match contributions decay by age with ``0.5 ** (age_days / half_life)``
  (reuses ``feature_engineering.recency_weights``), anchored at the cutoff.
- Attack and defence are fitted jointly by a fixed number of deterministic
  multiplicative updates, so each rating is adjusted for the opponents it
  was earned against. Both are renormalised to a recency-weighted mean of
  1.0, which fixes the attack/defence scale degeneracy.
- Ratings shrink toward the league mean with ``shrinkage_matches`` pseudo-
  matches: ``(w * rating + k * 1.0) / (w + k)``. A club with no prior match
  gets the documented cold-start prior instead of a zero or a noise value.

These ratings are a diagnostic surface only. They are NOT registered model
features and are not wired into training or serving; issue #69 does that.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from src.feature_engineering import recency_weights

# Fixed, documented priors. Constants rather than dataset statistics, so a
# cold-start club can never be described using future results.
LEAGUE_MEAN_GOALS: float = 1.35  # goals per team per match (matches LEAGUE_DEFAULTS)
COLD_START_ATTACK: float = 0.90  # promoted sides score ~10% below league average
COLD_START_DEFENCE: float = 1.10  # ... and concede ~10% more
SHRINKAGE_MATCHES: float = 4.0  # pseudo-matches pulling a rating to the league mean
RECENCY_HALF_LIFE_DAYS: float = 365.0
N_ITERATIONS: int = 8

_REQUIRED_COLUMNS = ("date", "home_team", "away_team", "home_goals", "away_goals")


def _safe_ratio(numerator: np.ndarray, denominator: np.ndarray) -> np.ndarray:
    """Elementwise numerator/denominator, neutral (1.0) where the divisor is 0."""
    denominator = np.asarray(denominator, dtype=float)
    return np.divide(
        np.asarray(numerator, dtype=float),
        denominator,
        out=np.ones(denominator.shape, dtype=float),
        where=denominator > 0,
    )


def fit_strength_ratings(
    matches: pd.DataFrame,
    cutoff_date: Any,
    clubs: Optional[Iterable[str]] = None,
    *,
    half_life_days: float = RECENCY_HALF_LIFE_DAYS,
    shrinkage_matches: float = SHRINKAGE_MATCHES,
    n_iterations: int = N_ITERATIONS,
) -> pd.DataFrame:
    """Fits attack/defence ratings on matches strictly earlier than ``cutoff_date``.

    ``clubs`` is the universe to rate (typically the clubs in an upcoming
    fixture block); clubs with no prior match are reported as cold starts.
    Defaults to the clubs seen in the prior matches. Returns one row per club,
    sorted by name, with columns ``attack``, ``defence``, ``matches``,
    ``weight`` (recency-weighted match count) and ``cold_start``.
    """
    missing = [name for name in _REQUIRED_COLUMNS if name not in matches.columns]
    if missing:
        raise ValueError(f"Strength ratings need columns {missing} in the match frame.")

    cutoff = pd.Timestamp(cutoff_date)
    prior = matches.loc[pd.to_datetime(matches["date"]) < cutoff]
    prior = prior.loc[np.isfinite(prior["home_goals"]) & np.isfinite(prior["away_goals"])]
    prior = prior.reset_index(drop=True)

    home = prior["home_team"].astype(str).to_numpy()
    away = prior["away_team"].astype(str).to_numpy()
    home_goals = prior["home_goals"].to_numpy(dtype=float)
    away_goals = prior["away_goals"].to_numpy(dtype=float)

    weights = recency_weights(prior["date"], half_life_days=half_life_days, ref=cutoff)
    if weights is None:
        weights = np.ones(len(prior), dtype=float)

    total_weight = float(weights.sum())
    league_mean = (
        float(np.dot(weights, home_goals + away_goals) / (2.0 * total_weight))
        if total_weight > 0
        else LEAGUE_MEAN_GOALS
    )
    if not np.isfinite(league_mean) or league_mean <= 0:
        league_mean = LEAGUE_MEAN_GOALS

    names = sorted(set(home) | set(away) | set(clubs or ()))
    index = {name: position for position, name in enumerate(names)}
    n = len(names)
    home_idx = np.array([index[team] for team in home], dtype=int)
    away_idx = np.array([index[team] for team in away], dtype=int)

    club_weight = (
        np.bincount(home_idx, weights=weights, minlength=n)
        + np.bincount(away_idx, weights=weights, minlength=n)
    )
    club_matches = (
        np.bincount(home_idx, minlength=n) + np.bincount(away_idx, minlength=n)
    ).astype(int)
    has_history = club_weight > 0

    attack = np.ones(n, dtype=float)
    defence = np.ones(n, dtype=float)
    for _ in range(int(n_iterations)):
        expected_home = league_mean * attack[home_idx] * defence[away_idx]
        expected_away = league_mean * attack[away_idx] * defence[home_idx]
        scored = (
            np.bincount(home_idx, weights=weights * home_goals, minlength=n)
            + np.bincount(away_idx, weights=weights * away_goals, minlength=n)
        )
        scored_expected = (
            np.bincount(home_idx, weights=weights * expected_home, minlength=n)
            + np.bincount(away_idx, weights=weights * expected_away, minlength=n)
        )
        conceded = (
            np.bincount(home_idx, weights=weights * away_goals, minlength=n)
            + np.bincount(away_idx, weights=weights * home_goals, minlength=n)
        )
        conceded_expected = (
            np.bincount(home_idx, weights=weights * expected_away, minlength=n)
            + np.bincount(away_idx, weights=weights * expected_home, minlength=n)
        )
        attack = attack * _safe_ratio(scored, scored_expected)
        defence = defence * _safe_ratio(conceded, conceded_expected)

    if has_history.any():
        attack = attack / float(np.average(attack[has_history], weights=club_weight[has_history]))
        defence = defence / float(np.average(defence[has_history], weights=club_weight[has_history]))

    shrink = float(shrinkage_matches)
    attack = np.where(
        has_history, (club_weight * attack + shrink) / (club_weight + shrink), COLD_START_ATTACK
    )
    defence = np.where(
        has_history, (club_weight * defence + shrink) / (club_weight + shrink), COLD_START_DEFENCE
    )

    return pd.DataFrame(
        {
            "attack": attack,
            "defence": defence,
            "matches": club_matches,
            "weight": club_weight,
            "cold_start": ~has_history,
        },
        index=pd.Index(names, name="club"),
    )


def build_strength_diagnostics(
    folds: Sequence[Tuple[pd.DataFrame, pd.DataFrame]],
    **fit_kwargs: Any,
) -> List[Dict[str, Any]]:
    """Fits ratings per rolling fold and returns inspectable JSON-ready snapshots.

    Each fold's ratings come from its training rows (already strictly earlier
    than the validation block) and cover the clubs appearing in that block.
    Deterministic: same folds in, same snapshots out.
    """
    snapshots: List[Dict[str, Any]] = []
    for fold_no, (train_df, val_df) in enumerate(folds, start=1):
        cutoff = pd.to_datetime(val_df["date"]).min()
        clubs = sorted(set(val_df["home_team"]) | set(val_df["away_team"]))
        ratings = fit_strength_ratings(train_df, cutoff, clubs=clubs, **fit_kwargs)
        snapshots.append(
            {
                "fold": fold_no,
                "cutoff": str(cutoff.date()),
                "n_train_matches": int(len(train_df)),
                "clubs": {
                    club: {
                        "attack": round(float(row["attack"]), 4),
                        "defence": round(float(row["defence"]), 4),
                        "matches": int(row["matches"]),
                        "cold_start": bool(row["cold_start"]),
                    }
                    for club, row in ratings.iterrows()
                },
            }
        )
    return snapshots


# Registered feature block (issue #69). Names are exported so the registry in
# src/feature_engineering.py and the contract test share one source of truth.
STRENGTH_FEATURE_COLUMNS: Tuple[str, ...] = (
    "diff_strength_attack",
    "diff_strength_defence",
    "strength_xg_for",
    "strength_xg_against",
)


def strength_features_from_ratings(
    ratings: pd.DataFrame,
    home_team: str,
    away_team: str,
) -> Dict[str, float]:
    """The four registered strength features for one fixture.

    Dimensionless on purpose: the ratings are multiplicative factors against
    the league mean, so ``attack_home * defence_away`` is an expected-goal
    *index* (1.0 = league average), not a goal count. That keeps the training
    and serving paths identical without threading the fitted league mean
    through both.
    """
    def _rating(club: str, column: str, prior: float) -> float:
        if club in ratings.index:
            return float(ratings.loc[club, column])
        return float(prior)

    home_attack = _rating(home_team, "attack", COLD_START_ATTACK)
    home_defence = _rating(home_team, "defence", COLD_START_DEFENCE)
    away_attack = _rating(away_team, "attack", COLD_START_ATTACK)
    away_defence = _rating(away_team, "defence", COLD_START_DEFENCE)
    return {
        # Positive always favours the home side: a stronger attack, and a
        # lower (better) defensive multiplier.
        "diff_strength_attack": home_attack - away_attack,
        "diff_strength_defence": away_defence - home_defence,
        "strength_xg_for": home_attack * away_defence,
        "strength_xg_against": away_attack * home_defence,
    }


def build_strength_features(matches: pd.DataFrame, **fit_kwargs: Any) -> pd.DataFrame:
    """Point-in-time strength features for every match, keyed by ``match_id``.

    Fits once per matchday rather than per row: a date's ratings come from
    strictly earlier matches only, so a row never sees its own result or any
    later one, and the cost stays linear in matchdays rather than in matches.
    """
    missing = [name for name in _REQUIRED_COLUMNS if name not in matches.columns]
    if missing:
        raise ValueError(f"Strength features need columns {missing} in the match frame.")
    if "match_id" not in matches.columns:
        raise ValueError("Strength features need a match_id column to align rows.")

    dates = pd.to_datetime(matches["date"])
    match_ids = matches["match_id"].to_numpy()
    home = matches["home_team"].astype(str).to_numpy()
    away = matches["away_team"].astype(str).to_numpy()

    records: List[Dict[str, Any]] = []
    for day in sorted(pd.Series(dates).dropna().unique()):
        cutoff = pd.Timestamp(day)
        ratings = fit_strength_ratings(matches, cutoff, **fit_kwargs)
        for position in np.flatnonzero((dates == cutoff).to_numpy()):
            record: Dict[str, Any] = {"match_id": match_ids[position]}
            record.update(
                strength_features_from_ratings(ratings, home[position], away[position])
            )
            records.append(record)
    return pd.DataFrame(records)


def strength_features_enabled() -> bool:
    """Whether the issue #69 strength block is part of the registered features.

    Default off. The block was measured against the incumbent receipt through
    the experiment harness and rejected on RPS (Random Forest +0.0005,
    Stacked +0.0000, XGBoost +0.0003; every interval includes zero), so it
    ships behind a flag rather than in the production feature set.
    """
    from src.config import get_config

    return bool(get_config().get("model", {}).get("use_strength_features", False))
