"""pandas descriptive statistics with explicit observation counts and nulls."""

from __future__ import annotations

import pandas as pd

from .repository import GameRepository


def score_summary(scores: pd.Series) -> dict:
    values = pd.to_numeric(scores, errors="raise").dropna().astype(float)
    n = len(values)
    return {"observations": n, "mean": float(values.mean()) if n else None,
            "median": float(values.median()) if n else None,
            "sample_std": float(values.std(ddof=1)) if n >= 2 else None,
            "minimum": float(values.min()) if n else None, "maximum": float(values.max()) if n else None,
            "q25": float(values.quantile(.25)) if n else None,
            "q75": float(values.quantile(.75)) if n else None}


def analyze_games(frame: pd.DataFrame) -> dict:
    """Summarize unique cleaned games; include missing genre/year groups as null."""
    required = {"appid", "primary_genre", "release_year", "metascore"}
    if required - set(frame.columns):
        raise ValueError(f"Analysis frame is missing columns: {sorted(required - set(frame.columns))}")
    if frame["appid"].isna().any() or frame["appid"].duplicated().any():
        raise ValueError("Analysis requires nonmissing unique AppIDs.")
    values = pd.to_numeric(frame["metascore"], errors="raise")
    valid = values.dropna()
    if ((valid < 1) | (valid > 100) | (valid % 1 != 0)).any():
        raise ValueError("Analysis requires cleaned integer Metascores from 1 to 100 or null.")
    groups = values.astype(float).groupby(frame["primary_genre"], dropna=False, sort=True)
    genres = groups.agg(
        game_count="size", observations="count", mean="mean", median="median",
        # Use the same sample reduction as score_summary for identical floating-point results.
        sample_std=lambda scores: scores.dropna().std(ddof=1), minimum="min", maximum="max",
    )
    genres.insert(1, "games_without_metascore", genres["game_count"] - genres["observations"])
    genres["q25"] = groups.quantile(.25)
    genres["q75"] = groups.quantile(.75)
    genres = genres.reset_index()
    years = frame.groupby("release_year", dropna=False, sort=True)["metascore"].agg(
        game_count="size", scored_games="count"
    ).reset_index()
    years["release_year"] = years["release_year"].astype("Int64")
    genre_rows = genres.astype(object).where(genres.notna(), None).to_dict("records")
    year_rows = years.astype(object).where(years.notna(), None).to_dict("records")
    return {"total_unique_games": len(frame), "games_with_metascore": len(valid),
            "games_without_metascore": len(frame) - len(valid), "metascore": score_summary(values),
            "by_primary_genre": genre_rows, "by_release_year": year_rows,
            "score_observation_policy": "Only nonmissing critic Metascores; sample standard deviation uses ddof=1."}


def analyze_database(repository: GameRepository, genre: str | None = None,
                     since_year: int | None = None) -> dict:
    result = analyze_games(repository.analytical_frame(genre, since_year))
    result["filters"] = {"genre": genre, "since_year": since_year}
    return result
