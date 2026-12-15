"""Source-backed chart data prepared independently of matplotlib rendering."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime

import pandas as pd

from .analysis import analyze_games
from .cleaning import normalized_key
from .database import open_readonly, read_audit
from .errors import DataQualityError
from .models import RankingResult
from .repository import GameRepository, positive_integer

# A fixed, disclosed comparison set excludes software/media and release-model
# labels. The source labels and all computed groups remain in the companion data.
COMPARISON_GENRES = ("Action", "Adventure", "Casual", "Indie", "Massively Multiplayer",
                     "Racing", "RPG", "Simulation", "Sports", "Strategy")


@dataclass
class ChartData:
    ranking: RankingResult
    catalog: pd.DataFrame
    genre_statistics: pd.DataFrame
    yearly_counts: pd.DataFrame
    histogram: pd.DataFrame
    summary: dict
    quality: dict
    as_of: date
    min_genre_sample: int
    source_retrieved: date | None


def prepare_chart_data(repository: GameRepository, n: int = 10, genre: str | None = None,
                       since_year: int | None = None, min_genre_sample: int = 30,
                       as_of: date | None = None) -> ChartData:
    """Reuse canonical search/ranking filters; do not read or clean the raw CSV."""
    positive_integer(min_genre_sample, "min_genre_sample")
    as_of = date.today() if as_of is None else as_of
    if type(as_of) is not date:
        raise ValueError("as_of must be a date.")
    ranking = repository.top_games(n, genre, since_year)
    frame = repository.analytical_frame(ranking.genre, since_year)
    summary = analyze_games(frame)
    connection = open_readonly(repository.database_path)
    try:
        assignments = pd.read_sql_query(
            "SELECT gg.appid, gg.genre FROM game_genres AS gg "
            "JOIN catalog_games AS game ON game.appid=gg.appid ORDER BY gg.appid,gg.position",
            connection, dtype_backend="numpy_nullable")
    finally:
        connection.close()
    assignments = assignments[assignments.appid.isin(frame.appid)].copy()
    assignments["genre_key"] = assignments.genre.astype("string[python]").str.normalize("NFKC").str.casefold()
    assignments = assignments.drop_duplicates(["appid", "genre_key"])
    joined = assignments.merge(frame[["appid", "metascore"]], on="appid", validate="many_to_one")
    groups = joined.groupby("genre_key", sort=True).agg(
        genre=("genre", "min"), catalog_games=("appid", "size"),
        scored_games=("metascore", "count"), mean=("metascore", "mean"),
        median=("metascore", "median")).reset_index()
    comparison_keys = {normalized_key(g) for g in COMPARISON_GENRES}
    groups["in_comparison_set"] = groups.genre_key.isin(comparison_keys)
    groups["eligible"] = groups.in_comparison_set & (groups.scored_games >= min_genre_sample)
    groups["exclusion_reason"] = None
    groups.loc[~groups.in_comparison_set, "exclusion_reason"] = "not_in_game_genre_comparison_set"
    groups.loc[groups.in_comparison_set & ~groups.eligible, "exclusion_reason"] = "below_minimum_scored_sample"
    groups = groups.sort_values(["eligible", "mean", "genre_key"], ascending=[False, False, True],
                                na_position="last").reset_index(drop=True)

    try:
        provenance = read_audit(repository.database_path).get("source", {}).get("provenance") or {}
        source_retrieved = datetime.fromisoformat(provenance.get("retrieved_at_utc", "")).date()
    except (DataQualityError, TypeError, ValueError):
        source_retrieved = None
    # A saved snapshot cannot gain coverage as the reference calendar advances.
    # Retrieval establishes the latest possible acquisition year, not source coverage.
    separate_from = min(as_of.year, source_retrieved.year) if source_retrieved else as_of.year
    years = frame.release_year.dropna()
    future = int((years > as_of.year).sum())
    valid_years = years[years <= as_of.year]
    counts = valid_years.value_counts().sort_index()
    if not counts.empty:
        counts = counts.reindex(range(int(counts.index.min()), int(counts.index.max()) + 1), fill_value=0)
    yearly = pd.DataFrame({"release_year": counts.index.to_numpy(dtype=int),
                           "game_count": counts.to_numpy(dtype=int)})
    yearly["separate_observation"] = yearly.release_year >= separate_from
    scores = frame.metascore.dropna()
    bins = ((scores - 1) // 10).value_counts().reindex(range(10), fill_value=0)
    histogram = pd.DataFrame({"lower": range(1, 101, 10), "upper": range(10, 101, 10),
                              "count": bins.to_numpy(dtype=int)})
    quality = {"missing_release_year": int(frame.release_year.isna().sum()),
               "future_release_year_excluded": future,
               "year_chart_games": int(yearly.game_count.sum()),
               "current_year_records": int(yearly.loc[yearly.release_year == as_of.year, "game_count"].sum()),
               "missing_primary_genre": int(frame.primary_genre.isna().sum()),
               "score_coverage_percent": len(scores) / len(frame) * 100 if len(frame) else None}
    return ChartData(ranking, frame, groups, yearly, histogram, summary, quality, as_of, min_genre_sample, source_retrieved)
