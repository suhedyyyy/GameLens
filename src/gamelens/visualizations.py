"""Reusable, headless matplotlib Figures with a consistent dark analytics style."""

from __future__ import annotations

import textwrap
from math import ceil

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, StrMethodFormatter

from .visualization_data import ChartData

BACKGROUND = "#0B1220"
PANEL = "#111D30"
TEXT = "#EAF0FA"
MUTED = "#9CACBF"
GRID = "#2A3950"
TEAL = "#38D6BD"
BLUE = "#649BE8"
AMBER = "#F4C46A"
PURPLE = "#AA98F4"
FIGURE_WIDTH = 14


def _selection(data: ChartData) -> str:
    return f"Genre: {data.ranking.genre or 'all assigned genres'}  |  Released since: {data.ranking.since_year or 'any year'}"


def _figure(data: ChartData, title: str, subtitle: str, height: float = 8.0) -> tuple[Figure, object]:
    fig = Figure(figsize=(FIGURE_WIDTH, height), facecolor=BACKGROUND)
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    ax.set_gid("plot")
    ax.set_facecolor(PANEL)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(colors=MUTED, labelsize=10, length=0, pad=9)
    ax.xaxis.label.set_color(TEXT)
    ax.yaxis.label.set_color(TEXT)
    ax.set_axisbelow(True)
    fig.text(.04, 1 - .24 / height, title, color=TEXT, fontsize=21, weight="bold", va="top", fontfamily="DejaVu Sans")
    fig.text(.04, 1 - .69 / height, subtitle, color=MUTED, fontsize=10.5, va="top", fontfamily="DejaVu Sans")
    total = data.summary["total_unique_games"]
    scored = data.summary["games_with_metascore"]
    coverage = data.quality["score_coverage_percent"]
    coverage_text = f"{coverage:.2f}%" if coverage is not None else "N/A"
    footer = (f"PC games  |  Source: cleaned Steam snapshot  |  Selected catalog: {total:,} games  |  "
              f"Critic scores: {scored:,} ({coverage_text})\n"
              "Descriptive source records; incomplete critic coverage. These results do not establish causation.")
    fig.text(.04, .17 / height, footer, color=MUTED, fontsize=8.5, va="bottom", linespacing=1.5)
    return fig, ax


def _finish(fig: Figure) -> Figure:
    height = fig.get_figheight()
    fig.tight_layout(rect=(.015, .87 / height, .985, 1 - 1.12 / height), pad=1.0)
    return fig


def _empty(ax, message: str) -> None:
    ax.set_xticks([])
    ax.set_yticks([])
    ax.text(.5, .5, message, transform=ax.transAxes, color=TEXT, fontsize=14,
            ha="center", va="center", linespacing=1.7)


def _ranking_layout(data: ChartData) -> tuple[list[str], list[float], float]:
    labels = [textwrap.fill(g.name, width=55, break_long_words=True, break_on_hyphens=False)
              for g in data.ranking.games]
    units = [max(1.0, .75 * (label.count("\n") + 1)) for label in labels]
    height = max(6.5, 2.3 + sum(units) * .40)
    return labels, units, height


def ranking_png_pixels(data: ChartData, dpi: int) -> int:
    _, _, height = _ranking_layout(data)
    return ceil(FIGURE_WIDTH * dpi) * ceil(height * dpi)


def plot_top_games(data: ChartData) -> Figure:
    games = data.ranking.games
    labels, units, height = _ranking_layout(data)
    fig, ax = _figure(data, f"Top {data.ranking.requested_n} PC games by Metascore",
                      f"{_selection(data)}  |  Showing {len(games)} of {data.ranking.eligible_count:,} eligible games", height)
    if not games:
        _empty(ax, "No eligible scored games match these filters.")
        return _finish(fig)
    positions = []
    cursor = 0.0
    for unit in units:
        positions.append(cursor + unit / 2)
        cursor += unit
    ax.barh(positions, [g.metascore for g in games], height=.58,
            color=[TEAL if i == 0 else BLUE for i in range(len(games))], zorder=3)
    ax.set_yticks(positions, labels, color=TEXT, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlim(0, 105)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.set_xlabel("Metascore (critic score, 1–100)", fontsize=11, labelpad=12)
    ax.grid(axis="x", color=GRID, linewidth=.7)
    for y, game in zip(positions, games):
        ax.text(game.metascore + .8, y, str(game.metascore), color=TEXT, va="center", fontsize=10, weight="bold")
    return _finish(fig)


def plot_genre_comparison(data: ChartData) -> Figure:
    groups = data.genre_statistics.loc[data.genre_statistics.eligible]
    fig, ax = _figure(data, "Critic scores across game genres",
                      f"{_selection(data)}  |  Full genre membership; groups overlap  |  Minimum scored n = {data.min_genre_sample}",
                      max(7.5, 2.6 + len(groups) * .57))
    if groups.empty:
        _empty(ax, f"No game-genre groups meet the minimum sample requirement.\nRequired scored games per group: {data.min_genre_sample}")
        return _finish(fig)
    y = list(range(len(groups)))
    means = groups["mean"].astype(float).tolist()
    medians = groups["median"].astype(float).tolist()
    for position, mean, median in zip(y, means, medians):
        ax.plot([mean, median], [position, position], color=GRID, linewidth=5, solid_capstyle="round")
        ax.annotate(f"{mean:.2f}", (mean, position), xytext=(-5, -16), textcoords="offset points",
                    ha="right", color=TEAL, fontsize=9)
        ax.annotate(f"{median:.2f}", (median, position), xytext=(5, 9), textcoords="offset points",
                    ha="left", color=AMBER, fontsize=9)
    ax.scatter(means, y, color=TEAL, s=65, label="Mean", zorder=4)
    ax.scatter(medians, y, color=AMBER, s=65, marker="D", label="Median", zorder=4)
    labels = [f"{row.genre}   (n={int(row.scored_games):,})" for row in groups.itertuples()]
    ax.set_yticks(y, labels, color=TEXT)
    ax.set_ylim(len(groups) - .45, -.55)
    ax.set_xlim(max(0, min(means + medians) - 6), min(100, max(means + medians) + 6))
    ax.set_xlabel("Metascore — detail view of group means and medians", fontsize=11, labelpad=12)
    ax.grid(axis="x", color=GRID, linewidth=.7)
    legend = ax.legend(loc="lower right", facecolor=BACKGROUND, edgecolor=GRID, labelcolor=TEXT, fontsize=10)
    legend.set_zorder(5)
    return _finish(fig)


def plot_release_years(data: ChartData) -> Figure:
    years = data.yearly_counts
    fig, ax = _figure(data, "PC game records by release year",
                      f"{_selection(data)}  |  Includes games without Metascore  |  Reference date: {data.as_of.isoformat()}")
    if years.empty:
        _empty(ax, "No valid, non-future release years match these filters.")
        return _finish(fig)
    historical = years.loc[~years.separate_observation]
    separate = years.loc[years.separate_observation]
    if not historical.empty:
        ax.plot(historical.release_year, historical.game_count, color=TEAL, linewidth=2.5,
                marker="o", markersize=3.5, label="Historical source records")
        ax.fill_between(historical.release_year.astype(float), historical.game_count.astype(float),
                        color=TEAL, alpha=.10)
        peak = historical.loc[historical.game_count.idxmax()]
        ax.annotate(f"{int(peak.release_year)}: {int(peak.game_count):,}",
                    (peak.release_year, peak.game_count), xytext=(-15, -32), textcoords="offset points",
                    ha="right", color=TEXT, fontsize=10,
                    bbox={"boxstyle": "round,pad=.4", "facecolor": BACKGROUND, "edgecolor": GRID})
    if not separate.empty:
        ax.scatter(separate.release_year, separate.game_count, color=AMBER, s=65, marker="D",
                   label="Separate observations · coverage unverified", clip_on=False, zorder=4)
        if len(separate) == 1:
            point = separate.iloc[0]
            ax.annotate(f"{int(point.release_year)}: {int(point.game_count):,}",
                        (point.release_year, point.game_count), xytext=(-10, 10),
                        textcoords="offset points", ha="right", color=AMBER, fontsize=10)
    ax.set_ylim(bottom=0)
    ax.margins(x=.025, y=.12)
    ax.set_xlim(int(years.release_year.min()) - .6, int(years.release_year.max()) + .6)
    ax.xaxis.set_major_locator(MaxNLocator(nbins=9, integer=True))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Source release year", fontsize=11, labelpad=12)
    ax.set_ylabel("Games recorded in this Steam snapshot", fontsize=11, labelpad=14)
    ax.grid(axis="y", color=GRID, linewidth=.7)
    ax.legend(loc="upper left", facecolor=BACKGROUND, edgecolor=GRID, labelcolor=TEXT, fontsize=10)
    return _finish(fig)


def plot_metascore_distribution(data: ChartData) -> Figure:
    scores = data.catalog.metascore.dropna().astype(float)
    stats = data.summary["metascore"]
    fig, ax = _figure(data, "Metascore distribution",
                      f"{_selection(data)}  |  Valid critic scores only  |  n = {len(scores):,}")
    if scores.empty:
        _empty(ax, "No valid Metascores match these filters.\nMissing scores are not converted to zero.")
        return _finish(fig)
    counts, edges, patches = ax.hist(scores, bins=[.5 + 10 * i for i in range(11)],
                                    color=BLUE, edgecolor=PANEL, linewidth=2, rwidth=.93)
    maximum = max(counts)
    for count, lower, upper, patch in zip(counts, edges[:-1], edges[1:], patches):
        if count == maximum:
            patch.set_facecolor(TEAL)
        if count:
            ax.text((lower + upper) / 2, count + maximum * .025, f"{int(count):,}",
                    ha="center", color=TEXT, fontsize=10, zorder=5,
                    bbox={"facecolor": PANEL, "edgecolor": "none", "pad": 2})
    ax.axvline(stats["mean"], color=AMBER, linestyle="--", linewidth=2,
               label=f"Mean: {stats['mean']:.2f}")
    ax.axvline(stats["median"], color=PURPLE, linestyle=":", linewidth=2.5,
               label=f"Median: {stats['median']:.2f}")
    ax.set_xlim(0, 101)
    ax.set_ylim(0, maximum * 1.16)
    ax.set_xticks(range(0, 101, 10))
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_xlabel("Metascore (10-point bins: 1–10, 11–20, …, 91–100)", fontsize=11, labelpad=12)
    ax.set_ylabel("Scored games", fontsize=11, labelpad=14)
    ax.grid(axis="y", color=GRID, linewidth=.7)
    ax.legend(loc="upper left", facecolor=BACKGROUND, edgecolor=GRID, labelcolor=TEXT, fontsize=10)
    return _finish(fig)
