"""Local Streamlit presentation for the prepared GameLens catalog."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import date
from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

from .dashboard_charts import distribution_chart, genre_chart, ranking_chart, release_chart
from .dashboard_components import (ASSETS, cleaning_steps_table, game_card, insight_note,
                                   placeholder_uri, quality_pipeline, ranking_table)
from .database import read_audit
from .genre_presentation import visible_genre_options
from .insights import build_insights, insights_markdown
from .pipeline_web import render_pipeline_evidence
from .quality_report import markdown_report
from .ranking_feedback import empty_ranking_message
from .repository import GameRepository
from .visualization_data import prepare_chart_data

SEARCH_LIMIT = 50
SEARCH_PAGE_SIZE = 8
RANKING_PAGE_SIZE = 12


@st.cache_data(max_entries=4, show_spinner=False)
def catalog_context(database: Path, revision: tuple[int, int]) -> tuple[list[str], dict]:
    return GameRepository(database).list_genres(), read_audit(database)


@st.cache_data(max_entries=12, show_spinner=False)
def selection_insights(database: Path, revision: tuple[int, int], genre: str | None,
                       year: int | None, as_of: date) -> dict:
    # Top N is independent of the descriptive statistics. Cache compact results.
    data = prepare_chart_data(GameRepository(database), n=1, genre=genre, since_year=year, as_of=as_of)
    return build_insights(data)


def metric_cards(items: tuple[tuple[str, str], ...]) -> None:
    with st.container(key="headline_metrics"):
        for column, (label, value) in zip(st.columns(len(items)), items):
            column.metric(label, value, border=True)


def distribution_note(data: dict) -> str:
    modal = data["modal_bin"]
    ranges = ", ".join(f"{row['lower']}–{row['upper']}" for row in modal["ranges"])
    count = f"{modal['games_per_range']:,} games, {modal['percent_per_range']:.2f}% of scored games"
    if len(modal["ranges"]) == 1:
        return f"{ranges} is the most common range ({count})."
    return f"The most common ranges are {ranges}, each with {count}."


def release_note(data: dict) -> str:
    peak = data["peak_historical_year"]
    notes = []
    if peak:
        years = ", ".join(str(year) for year in peak["years"])
        notes.append(f"The historical line peaks at {peak['games']:,} catalog records in {years}.")
    separate = [f"{row['release_year']}: {row['game_count']:,}" for row in data["counts"]
                if row["separate_observation"]]
    if separate:
        notes.append(f"Separate diamonds show records with unverified coverage ({', '.join(separate)}).")
    return " ".join(notes)


def render_overview(database: Path, revision: tuple[int, int], genre: str | None, year: int | None) -> None:
    st.title("Catalog Overview")
    st.caption("PC games in the Steam dataset · Critic Metascore")
    with st.spinner("Calculating catalog insights…"):
        data = selection_insights(database, revision, genre, year, date.today())
    catalog = data["catalog"]
    stats = data["distribution"]["statistics"]
    coverage = catalog["score_coverage_percent"]
    metric_cards((
        ("Catalog entries", f"{catalog['games']:,}"),
        ("With Metascore", f"{catalog['scored_games']:,}"),
        ("Score coverage", "N/A" if coverage is None else f"{coverage:.2f}%"),
        ("Median score", "N/A" if stats["median"] is None else f"{stats['median']:g}"),
    ))
    if not catalog["games"]:
        st.info("No games match these filters. Choose another genre or release year.")
        return

    with st.container(key="overview_charts"):
        left, right = st.columns(2)
        with left.container(border=True, key="distribution_card"):
            st.subheader("Metascore distribution", anchor=False)
            if stats["observations"]:
                st.altair_chart(distribution_chart(data["distribution"]), key="distribution")
                st.html(insight_note(distribution_note(data["distribution"])))
            else:
                st.info("No critic scores are recorded for this selection.")
        with right.container(border=True, key="release_card"):
            st.subheader("Release-year trends", anchor=False,
                         help="Includes unscored games. Scroll to zoom or drag to pan.")
            if data["release_years"]["counts"]:
                st.altair_chart(release_chart(data["release_years"]), key="release_years")
                st.html(insight_note(release_note(data["release_years"])))
            else:
                st.info("No release years are available to plot.")

    genre_data = data["genre_comparison"]
    groups = [row for row in genre_data["groups"] if row["eligible"]]
    with st.container(key="overview_genres"):
        comparison, summary = st.columns([2.15, 1])
        with comparison.container(border=True, key="genre_card"):
            st.subheader("Critic scores across genres", anchor=False)
            if groups:
                st.altair_chart(genre_chart(groups), key="genre_comparison")
            else:
                st.info(f"No comparison genre reaches {genre_data['minimum_scored_sample']} scored games.")
            st.caption("A game can contribute to multiple assigned genres. Sample sizes are shown beside each label.")
        with summary.container(border=True, key="insights_card"):
            st.subheader("Key insights", anchor=False)
            notes = []
            if stats["observations"]:
                notes.append(f"The mean score is {stats['mean']:.2f} across {stats['observations']:,} scored games.")
            if genre_data["leader"]:
                leader = genre_data["leader"]
                notes.append(f"{leader['genre']} leads the compared genres at {leader['mean']:.2f} "
                             f"(n = {leader['observations']:,}).")
            notes.append(f"{catalog['unscored_games']:,} games without scores remain in the catalog.")
            st.html('<ul class="gl-key-insights">' + "".join(f'<li>{escape(note)}</li>' for note in notes) + "</ul>")

    with st.expander("All genre groups and sample sizes"):
        rows = [{"Genre": row["genre"], "Scored games": row["scored_games"], "Mean": row["mean"],
                 "Median": row["median"], "In chart": "Yes" if row["eligible"] else "No"}
                for row in genre_data["groups"]]
        if rows:
            st.dataframe(pd.DataFrame(rows), hide_index=True)
        else:
            st.caption("No genre labels are recorded for these games.")
    with st.expander("Read full insights"):
        for section, label in (("distribution", "Metascore"), ("release_years", "Release years"),
                               ("genre_comparison", "Genres")):
            st.markdown(f"**{label}**")
            for statement in data[section]["statements"]:
                st.write(statement)
    st.download_button("Download insights", insights_markdown(data), "gamelens-insights.md",
                       mime="text/markdown", on_click="ignore")


def page_offset(total: int, size: int, key: str) -> int:
    pages = (total + size - 1) // size
    if pages <= 1:
        return 0
    if st.session_state.get(key, 1) > pages:
        st.session_state[key] = 1
    page = st.number_input(f"Page (of {pages:,})", min_value=1, max_value=pages, step=1, key=key)
    return (page - 1) * size


def reset_result_pages() -> None:
    st.session_state.search_page = 1
    st.session_state.ranking_page = 1


def reset_catalog_filters() -> None:
    st.session_state.genre = None
    st.session_state.since_year = None
    reset_result_pages()


def render_search(repository: GameRepository, genre: str | None, year: int | None, artwork: bool) -> None:
    st.title("Game Search")
    st.caption("Search by full or partial title. Games with missing Metascores remain searchable.")
    query = st.text_input("Game title", placeholder="Try Baldur's Gate 3 or Elden Ring", max_chars=180,
                          key="game_query", on_change=reset_result_pages).strip()
    if not query:
        return
    matches = repository.search_games(query, limit=SEARCH_LIMIT + 1, genre=genre, since_year=year)
    if not matches:
        st.info("No matching titles. Try a shorter title or adjust the catalog filters.")
        return
    results = matches[:SEARCH_LIMIT]
    count = len(results)
    summary = (f"Showing the first {SEARCH_LIMIT} matches" if len(matches) > SEARCH_LIMIT
               else f"{count} {'match' if count == 1 else 'matches'}")
    st.html(f'<div class="gl-match-count">{summary} for <strong>“{escape(query)}”</strong></div>')
    offset = page_offset(count, SEARCH_PAGE_SIZE, "search_page")
    cards = "".join(game_card(game, artwork) for game in results[offset:offset + SEARCH_PAGE_SIZE])
    st.html(f'<div class="gl-search-list">{cards}</div>')


def render_rankings(repository: GameRepository, genre: str | None, year: int | None, artwork: bool) -> None:
    st.title("Top Rated PC Games")
    st.caption("Games ordered by critic Metascore. The genre filter matches any assigned genre.")
    options, display = st.columns([1, 1], vertical_alignment="bottom")
    n = options.number_input("Number of games", min_value=1, value=10, step=1, key="top_n",
                             on_change=reset_result_pages)
    with display.container(horizontal=True, horizontal_alignment="right", key="ranking_view_controls"):
        view = st.segmented_control("Ranking view", ["Chart", "Table"], default="Table",
                                    label_visibility="collapsed", key="ranking_view")
    result = repository.top_games(n, genre=genre, since_year=year)
    if not result.games:
        st.info(empty_ranking_message(repository.count_games(result.genre, result.since_year)))
        return
    selection = f" (Genre: {result.genre})" if result.genre else ""
    st.caption(f"Showing {result.result_count:,} of {result.eligible_count:,} eligible scored games{selection}")
    offset = page_offset(result.result_count, RANKING_PAGE_SIZE, "ranking_page")
    games = result.games[offset:offset + RANKING_PAGE_SIZE]
    if view == "Chart":
        with st.container(border=True, key="ranking_chart_card"):
            points = [{"appid": game.appid, "name": game.name, "metascore": game.metascore,
                       "release_year": game.release_year, "full_genres": game.genres} for game in games]
            st.altair_chart(ranking_chart(points, offset=offset), key="rankings")
    else:
        st.html(ranking_table(games, result.genre, offset, artwork))


def render_quality(audit: dict, database: Path) -> None:
    st.title("Data Quality")
    st.caption("Source and cleaning audit for the full catalog")
    raw_count = audit["raw"]["record_count"]
    validated = audit["final"]["unique_games"]
    catalog = audit["catalog"]
    canonical = catalog["unique_games"]
    scored = catalog["games_with_metascore"]
    metric_cards((
        ("Raw records", f"{raw_count:,}"), ("Validated records", f"{validated:,}"),
        ("Catalog entries", f"{canonical:,}"), ("Scored subset", f"{scored:,}"),
    ))
    st.subheader("Catalog preparation pipeline", anchor=False)
    st.html(quality_pipeline((
        ("Raw dataset", raw_count, "Steam CSV source"),
        ("Validation & cleaning", validated, "Validated Steam AppIDs"),
        ("Canonical catalog", canonical, "Entries after alias resolution"),
        ("Scored subset", scored, "Games with valid Metascores"),
    )))
    st.caption(f"Metascore analysis uses {scored:,} scored games. The catalog also includes "
               f"{catalog['games_without_metascore']:,} games without scores.")
    st.subheader("How the catalog was prepared", anchor=False)
    st.html(cleaning_steps_table(audit["steps"]))
    render_pipeline_evidence(audit, database)
    with st.expander("Duplicates, aliases and missing information"):
        st.write(f"Duplicate source records removed: {audit['dispositions']['duplicate_records_removed']:,}")
        st.write(f"Verified aliases kept in SQLite and excluded from analytics: {catalog['verified_aliases_excluded']:,}")
        st.write(f"Catalog entries without a Metascore: {catalog['games_without_metascore']:,}")
        st.write(f"Validated records with missing release year: {audit['final']['missing_release_year']:,}")
        st.write(f"Validated records with missing primary genre: {audit['final']['missing_primary_genre']:,}")
        st.caption("The full audit includes alias evidence, reconciliation counts and the result of every cleaning step.")

    source = audit["source"]
    provenance = source.get("provenance") or {}
    st.subheader("Source snapshot", anchor=False)
    retrieved = (provenance.get("retrieved_at_utc") or "Unknown").split("T")[0]
    st.text(f"File: {source['file_name']}\nRetrieved: {retrieved}\n"
            f"Declared license: {provenance.get('license_as_declared', 'See the dataset card')}")
    st.link_button("View source dataset", source["dataset_page"])
    with st.expander("Snapshot identifiers"):
        st.text(f"Revision: {provenance.get('revision', 'Unavailable')}\nSHA-256: {source['sha256']}")

    report, machine = st.columns(2)
    report.download_button("Download cleaning report", markdown_report(audit), "data_quality.md",
                           mime="text/markdown", on_click="ignore")
    machine.download_button("Download audit JSON", json.dumps(audit, indent=2, ensure_ascii=False) + "\n",
                            "data_quality.json", mime="application/json", on_click="ignore")


def render_dashboard(database: Path) -> None:
    st.set_page_config(page_title="GameLens", layout="wide")
    st.html(ASSETS / "dashboard.css")
    st.html(f'<style>.gl-art {{ --gl-placeholder: url("{placeholder_uri()}"); }}</style>')
    with st.sidebar:
        st.header("GameLens", anchor=False)
        page = st.radio("Navigation", ["Overview", "Game search", "Rankings", "Data quality"],
                        format_func=str.title, label_visibility="collapsed", key="page")

    try:
        file = database.stat()
        revision = (file.st_mtime_ns, file.st_size)
        genres, audit = catalog_context(database, revision)
    except (OSError, ValueError, sqlite3.Error):
        st.title("GameLens")
        st.error("The prepared GameLens database could not be read.")
        st.code("python scripts/prepare_data.py", language="shell")
        st.stop()

    repository = GameRepository(database)
    with st.sidebar:
        st.divider()
        with st.container(key="catalog_filters"):
            st.subheader("Catalog filters", anchor=False)
            on_quality_page = page == "Data quality"
            genre = st.selectbox("Genre", [None, *visible_genre_options(genres)],
                                 format_func=lambda value: value or "All genres",
                                 key="genre", placeholder="All genres", disabled=on_quality_page,
                                 on_change=reset_result_pages,
                                 help="Matches any of the genres assigned to a game.")
            year = st.number_input("Released since", min_value=1900, max_value=2100, value=None,
                                   placeholder="Any year", step=1, key="since_year",
                                   disabled=on_quality_page, on_change=reset_result_pages,
                                   help="Includes the selected year and later. Leave blank for all years.")
            st.button("Reset filters", key="reset_filters", type="tertiary", on_click=reset_catalog_filters,
                      disabled=on_quality_page or (genre is None and year is None))
        artwork = st.toggle("Steam artwork", value=True, key="steam_artwork",
                            help="Load artwork from Steam for visible search and ranking results. "
                                 "Disable this to use local placeholders.")

    try:
        if page == "Data quality":
            render_quality(audit, database)
        elif page == "Overview":
            render_overview(database, revision, genre, year)
        elif page == "Game search":
            render_search(repository, genre, year, artwork)
        else:
            render_rankings(repository, genre, year, artwork)
    except (OSError, ValueError, sqlite3.Error) as exc:
        st.error(f"Could not load this selection. {exc}")


def default_database(project: Path) -> Path:
    override = os.environ.get("GAMELENS_DASHBOARD_DATABASE")
    return Path(override).resolve() if override else project / "data/processed/gamelens.sqlite3"
