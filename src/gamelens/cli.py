"""Small human-readable terminal adapters for the independent query services."""

from __future__ import annotations

import argparse
import sqlite3
import sys
import unicodedata
from pathlib import Path
from typing import Sequence, TextIO

from .models import Game
from .repository import GameRepository, positive_integer, validate_year
from .cleaning import normalized_key
from .genre_presentation import visible_genre_options
from .cli_output import encodable_text, print_text
from .cli_parser import GuidedArgumentParser
from .help_text import RANKING_EXAMPLES, SEARCH_EXAMPLES
from .ranking_feedback import empty_ranking_message

SCOPE_MESSAGE = "Scope: PC games | Source: Steam dataset | Console-exclusive games are not covered."


def positive_count(value: str) -> int:
    try:
        return positive_integer(int(value), "count")
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use a positive whole number, for example 10.") from exc


def release_year(value: str) -> int:
    try:
        if len(value) != 4 or not value.isascii() or not value.isdecimal():
            raise ValueError
        year = int(value)
        validate_year(year)
        return year
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use a year in YYYY format from 1900 to 2100, for example 2015.") from exc


def genre_name(value: str) -> str:
    if not value.strip():
        raise argparse.ArgumentTypeError("provide a genre name, for example RPG. See --list-genres for choices.")
    return value


def display_width(value: str) -> int:
    return sum(0 if unicodedata.combining(char) else
               2 if unicodedata.east_asian_width(char) in {"W", "F"} else 1 for char in value)


def game_table(games: Sequence[Game], matched_genre: str | None = None,
               *, stream: TextIO | None = None) -> str:
    """Display a real matched genre or the original primary genre, without mutation."""
    rows = [["Game Name", "Genre" if matched_genre is not None else "Primary Genre", "Release Year", "Metascore"]]
    for game in games:
        if matched_genre is not None and normalized_key(matched_genre) not in {normalized_key(g) for g in game.genres}:
            raise ValueError(f"Cannot display unmatched genre {matched_genre!r} for AppID {game.appid}.")
        rows.append([game.name, matched_genre if matched_genre is not None else game.primary_genre or "N/A",
                     str(game.release_year) if game.release_year is not None else "N/A",
                     str(game.metascore) if game.metascore is not None else "N/A"])
    if stream is not None:
        rows = [[encodable_text(value, stream) for value in row] for row in rows]
    widths = [max(display_width(row[column]) for row in rows) for column in range(len(rows[0]))]
    lines = [" | ".join(value + " " * (width - display_width(value)) for value, width in zip(row, widths)) for row in rows]
    lines.insert(1, "-+-".join("-" * width for width in widths))
    return "\n".join(lines)


def search_main(default_database: Path, argv: Sequence[str] | None = None, *, prog: str | None = None) -> None:
    examples = (f'Single result: {prog} "Elden Ring" --limit 1' if prog else SEARCH_EXAMPLES)
    parser = GuidedArgumentParser(prog=prog, description="Search game titles and show only matching games.",
                                     epilog=examples,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("query", help="Full or partial game title.")
    parser.add_argument("--limit", type=positive_count, default=20, help="Maximum matches (default: 20); use 1 for one result.")
    parser.add_argument("--database", type=Path, default=default_database, help="Path to a prepared local SQLite database.")
    args = parser.parse_args(argv)
    if not args.query.strip():
        parser.error("A game title is required.")
    try:
        games = GameRepository(args.database).search_games(args.query, args.limit)
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"Search failed: {exc}\n")
    if not games:
        print(SCOPE_MESSAGE)
        print("No matching games found.")
        return
    print(SCOPE_MESSAGE)
    unit = "match" if len(games) == 1 else "matches"
    print_text(f"Search: {args.query} | Showing {len(games)} {unit} (limit {args.limit})")
    print_text(game_table(games, stream=sys.stdout))


def top_main(default_database: Path, argv: Sequence[str] | None = None, *, prog: str | None = None) -> None:
    parser = GuidedArgumentParser(
        prog=prog,
        description="Rank PC games by critic Metascore with optional genre/year filters.",
        epilog=(f"Example: {prog} -n 10 -g RPG -y 2015" if prog else RANKING_EXAMPLES),
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-n", "--n", type=positive_count, default=10, help="Positive number of games (default: 10).")
    parser.add_argument("-g", "--genre", type=genre_name, help="Genre (case-insensitive). Match any assigned label; see --list-genres.")
    parser.add_argument("--list-genres", action="store_true", help="Show labels from complete genre lists and exit.")
    parser.add_argument("-y", "--since-year", type=release_year, help="Inclusive release year, YYYY (1900-2100).")
    parser.add_argument("--database", type=Path, default=default_database, help="Path to a prepared local SQLite database.")
    args = parser.parse_args(argv)
    try:
        repository = GameRepository(args.database)
        genres = repository.list_genres() if args.list_genres or args.genre is not None else []
        if args.list_genres:
            options = visible_genre_options(genres)
            print(SCOPE_MESSAGE)
            print(f"Available genres ({len(options)}):")
            for genre in options:
                print_text(f"  - {genre}")
            if not options:
                print("No known genres in this catalog.")
            print('Use --genre "Genre name" (case-insensitive); quote names containing spaces.')
            print("Omit --genre to include all genres and display original primary genres.")
            print("Filtering matches each game's complete genre list and displays the selected matched genre.")
            return
        if args.genre is not None and normalized_key(args.genre.strip()) not in {normalized_key(g) for g in genres}:
            parser.error(f"Unknown genre: {args.genre!r}. Use --list-genres to choose a label, or omit --genre for all games.")
        result = repository.top_games(args.n, args.genre, args.since_year)
        matching_games = repository.count_games(result.genre, result.since_year) if not result.games else None
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"Ranking failed: {exc}\n")
    print(SCOPE_MESSAGE)
    print_text(f"Top {args.n} PC Games by Metascore | Genre filter: {result.genre or 'none'} "
          f"| Released since: {args.since_year if args.since_year is not None else 'any year'}")
    if result.games:
        print_text(game_table(result.games, matched_genre=result.genre, stream=sys.stdout))
    else:
        print(empty_ranking_message(matching_games))
    print(f"Showing {result.result_count} of {result.eligible_count} eligible scored games.")
