"""Generate charts locally and point users to the saved files."""

from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from datetime import date
from pathlib import Path
from typing import Sequence

from .cli import genre_name, positive_count, release_year
from .cli_output import print_text
from .cli_parser import GuidedArgumentParser
from .repository import GameRepository


def calendar_date(value: str) -> date:
    message = "use a calendar date in YYYY-MM-DD format."
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(message) from exc
    if parsed.isoformat() != value:
        raise argparse.ArgumentTypeError(message)
    return parsed


def open_output_folder(folder: Path) -> bool:
    """Open one folder in Windows Explorer, with a manual fallback."""
    startfile = getattr(os, "startfile", None)
    if startfile is None:
        return False
    try:
        startfile(str(folder))
    except OSError:
        return False
    return True


def charts_main(default_database: Path, default_output: Path, argv: Sequence[str] | None = None,
                *, prog: str | None = None) -> None:
    genre_help = "python main.py top --list-genres" if prog else "python scripts/top_games.py --list-genres"
    parser = GuidedArgumentParser(prog=prog, description="Generate four charts and their insights from the local catalog.",
                                  genre_help=genre_help, epilog=f"List genres: {genre_help}")
    parser.add_argument("-n", "--n", type=positive_count, default=10, help="Top N games (default: 10).")
    parser.add_argument("-g", "--genre", type=genre_name, help="Match any assigned genre.")
    parser.add_argument("-y", "--since-year", type=release_year, help="Include this release year and later.")
    parser.add_argument("--min-genre-sample", type=positive_count, default=30,
                        help="Minimum scored games per comparison group (default: 30).")
    parser.add_argument("--as-of", type=calendar_date, default=date.today(),
                        help="Reference date for the release-year chart (YYYY-MM-DD).")
    parser.add_argument("--database", type=Path, default=default_database, help="Use a different prepared SQLite database.")
    parser.add_argument("--output-dir", type=Path, default=default_output, help="Save to a different folder.")
    parser.add_argument("--open", action="store_true", help="Open the output folder in Windows Explorer.")
    args = parser.parse_args(argv)
    try:
        from .chart_export import CHART_BUILDERS, export_charts
        from .visualization_data import prepare_chart_data

        folder = args.output_dir.resolve()
        repository = GameRepository(args.database)
        data = prepare_chart_data(repository, args.n, args.genre, args.since_year,
                                  args.min_genre_sample, args.as_of)
        insights = export_charts(data, folder, repository)
    except ModuleNotFoundError as exc:
        if exc.name != "matplotlib":
            raise
        parser.exit(1, "Chart generation requires Matplotlib. See README.md for setup.\n")
    except ValueError as exc:
        message = str(exc)
        if message.startswith("Unrecognized genre:"):
            parser.error(f"{message.removesuffix(' Use list_genres().')} List genres: {genre_help}.")
        parser.exit(1, f"Chart generation failed: {message}\n")
    except (OSError, sqlite3.Error) as exc:
        parser.exit(1, f"Chart generation failed: {exc}\n")

    print(f"Generated {len(CHART_BUILDERS)} charts.")
    print_text(f"Filters: {data.ranking.genre or 'All genres'} | "
          f"Released since: {data.ranking.since_year or 'Any year'} | Top {data.ranking.requested_n}")
    print(f"Selected games: {insights['catalog']['games']:,} | With Metascore: {insights['catalog']['scored_games']:,}")
    print_text(f"Output folder: {folder}")
    print("Chart files:")
    for name in CHART_BUILDERS:
        print(f"  {name}")
    print("Insights: insights.md, insights.json")

    if args.open and open_output_folder(folder):
        print("Opened the output folder in Windows Explorer.")
    else:
        if args.open:
            print("Could not open the folder automatically.", file=sys.stderr)
        print("To view the charts, paste the output folder path into your file manager.")
