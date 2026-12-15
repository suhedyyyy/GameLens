"""Reusable, calculated English insights for chart exports and future consumers."""

from __future__ import annotations

import json

from .visualization_data import ChartData, COMPARISON_GENRES


def build_insights(data: ChartData) -> dict:
    """Return JSON-safe facts and English observations, including sample sizes."""
    total = data.summary["total_unique_games"]
    scored = data.summary["games_with_metascore"]
    coverage = data.quality["score_coverage_percent"]
    coverage_text = (f"Valid critic Metascores cover {scored:,} of {total:,} selected catalog games ({coverage:.2f}%)."
                     if total else "No games match the selected filters; score coverage is unavailable.")
    top = data.ranking
    top_statements = [f"Showing {top.result_count} of {top.eligible_count:,} eligible scored games (requested Top {top.requested_n})."]
    if top.games:
        top_statements.append(f"The first displayed game is {top.games[0].name}, with Metascore {top.games[0].metascore}.")
        top_statements.append(f"Displayed scores range from {min(g.metascore for g in top.games)} to {max(g.metascore for g in top.games)}; ties use normalized title and AppID.")
    else:
        top_statements.append("No eligible critic scores are available; no ranking is fabricated.")
    eligible = data.genre_statistics.loc[data.genre_statistics.eligible]
    leader = None
    genre_statements = [f"Comparison uses a fixed set of game-related labels and at least {data.min_genre_sample} scored games per group.",
                        "A multi-genre game contributes once to every assigned genre; groups overlap and are not independent samples."]
    if not eligible.empty:
        best = eligible.iloc[0]
        leader = {"genre": str(best.genre), "mean": float(best["mean"]),
                  "median": float(best["median"]), "observations": int(best.scored_games)}
        genre_statements.append(f"Among {len(eligible)} eligible groups, {leader['genre']} has the highest mean ({leader['mean']:.2f}), based on {leader['observations']:,} scored games; its median is {leader['median']:.2f}.")
    else:
        genre_statements.append("No comparison groups meet the minimum sample requirement; no winning genre is claimed.")

    historical = data.yearly_counts.loc[~data.yearly_counts.separate_observation]
    separate = data.yearly_counts.loc[data.yearly_counts.separate_observation]
    peak = None
    yearly_statements = [f"Release-year counts include {data.quality['year_chart_games']:,} games, whether or not they have a critic score.",
                         f"Unknown release years excluded: {data.quality['missing_release_year']:,}; years after the reference year excluded: {data.quality['future_release_year_excluded']:,}."]
    if not historical.empty:
        peak_count = int(historical.game_count.max())
        peak = {"years": historical.loc[historical.game_count == peak_count, "release_year"].astype(int).tolist(),
                "games": peak_count}
        yearly_statements.append(f"The largest recorded count on the historical line is {peak_count:,}, in {', '.join(map(str, peak['years']))}.")
    else:
        yearly_statements.append("No observations are available for a historical line.")
    if not separate.empty:
        observations = ", ".join(f"{row.release_year}: {row.game_count:,}" for row in separate.itertuples())
        yearly_statements.append(f"Separate observations with unverified coverage ({observations}). These counts cannot establish a market decline.")
    if data.source_retrieved:
        yearly_statements.append(f"The input file was retrieved on {data.source_retrieved.isoformat()}. The upstream coverage date is unverified.")
    yearly_statements.append("The counts describe records in the Steam snapshot. Source coverage may vary across all release years.")

    distribution_statements = [coverage_text]
    mode = None
    stats = data.summary["metascore"]
    if scored:
        largest_bin = int(data.histogram["count"].max())
        bins = data.histogram.loc[data.histogram["count"] == largest_bin]
        mode = {"ranges": [{"lower": int(r.lower), "upper": int(r.upper)} for r in bins.itertuples()],
                "games_per_range": largest_bin, "percent_per_range": largest_bin / scored * 100}
        ranges = ", ".join(f"{r.lower}-{r.upper}" for r in bins.itertuples())
        distribution_statements.append(f"The most populated 10-point range(s): {ranges}, with {largest_bin:,} games each ({mode['percent_per_range']:.2f}% of scored games each).")
        difference = stats["median"] - stats["mean"]
        relation = (f"Median exceeds mean by {difference:.2f} points." if difference > 0 else
                    f"Mean exceeds median by {-difference:.2f} points." if difference < 0 else "Mean and median are equal.")
        distribution_statements.append(f"Mean is {stats['mean']:.2f}; median is {stats['median']:.2f}. {relation}")
    else:
        distribution_statements.append("No valid Metascores are available; mean, median and modal range are unavailable.")
    distribution_statements.append("Missing scores and zero sentinels are excluded; the scored subset is not a representative sample of the complete catalog.")
    groups = json.loads(data.genre_statistics.to_json(orient="records", double_precision=12))
    return {"scope": {"platform": "PC", "source": "Cleaned Steam canonical catalog",
                      "genre": top.genre, "since_year": top.since_year, "as_of_date": data.as_of.isoformat()},
            "catalog": {"games": total, "scored_games": scored, "unscored_games": total - scored,
                        "score_coverage_percent": coverage},
            "top_games": {"requested_n": top.requested_n, "shown": top.result_count,
                          "eligible": top.eligible_count, "statements": top_statements,
                          "games": [{"appid": g.appid, "name": g.name, "metascore": g.metascore,
                                     "primary_genre": g.primary_genre, "full_genres": list(g.genres),
                                     "release_year": g.release_year} for g in top.games]},
            "genre_comparison": {"comparison_labels": list(COMPARISON_GENRES),
                                 "minimum_scored_sample": data.min_genre_sample,
                                 "leader": leader, "groups": groups, "statements": genre_statements},
            "release_years": {"quality": data.quality, "peak_historical_year": peak,
                              "source_retrieved_date": data.source_retrieved.isoformat() if data.source_retrieved else None,
                              "counts": json.loads(data.yearly_counts.to_json(orient="records")),
                              "statements": yearly_statements},
            "distribution": {"statistics": stats, "modal_bin": mode,
                             "bins": data.histogram.to_dict("records"), "statements": distribution_statements},
            "limitations": ["Descriptive comparisons do not establish causation or statistical significance.",
                            "Small groups below the disclosed threshold remain in the data report but are not compared in the genre chart.",
                            "Source coverage and critic coverage are incomplete. Canonical aliases are excluded consistently."]}


def insights_markdown(insights: dict) -> str:
    lines = ["# GameLens — Visual Insights", "", "PC games from the cleaned Steam source dataset.", "",
             "## Selection", "", "```json", json.dumps(insights["scope"], indent=2), "```", ""]
    titles = [("top_games", "Top rated games"), ("genre_comparison", "Genre comparison"),
              ("release_years", "Release-year record counts"), ("distribution", "Metascore distribution")]
    for key, title in titles:
        lines += [f"## {title}", ""] + [f"- {s}" for s in insights[key]["statements"]] + [""]
    lines += ["## All genre groups", "", "Genres omitted from the comparison are retained here with a reason. Group samples overlap.", "",
              "| Genre | Catalog games | Scored n | Mean | Median | Chart exclusion |", "| --- | ---: | ---: | ---: | ---: | --- |"]
    for row in insights["genre_comparison"]["groups"]:
        mean = f"{row['mean']:.2f}" if row["mean"] is not None else "N/A"
        median = f"{row['median']:.2f}" if row["median"] is not None else "N/A"
        lines.append(f"| {row['genre']} | {row['catalog_games']} | {row['scored_games']} | {mean} | {median} | {row['exclusion_reason'] or 'included'} |")
    lines += ["", "## Limitations", ""] + [f"- {s}" for s in insights["limitations"]]
    return "\n".join(lines) + "\n"
