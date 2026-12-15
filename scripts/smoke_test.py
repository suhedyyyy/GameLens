"""Demonstrate required operations with actual prepared records, never fabricated output."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.analysis import analyze_database
from gamelens.cli import release_year
from gamelens.cli_output import print_text
from gamelens.database import open_readonly, read_audit
from gamelens.repository import GameRepository


def demonstrate(database: Path, query: str, genre: str | None, since_year: int) -> dict:
    repository = GameRepository(database)
    genres = repository.list_genres()
    selected_genre = genre if genre is not None else ("RPG" if "RPG" in genres else (genres[0] if genres else None))
    connection = open_readonly(database)
    try:
        counts = dict(connection.execute("SELECT count(*) AS total_games, count(metascore) AS scored_games FROM games").fetchone())
        catalog_counts = dict(connection.execute("SELECT count(*) AS total_games, count(metascore) AS scored_games FROM catalog_games").fetchone())
        integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
    finally:
        connection.close()
    audit = read_audit(database)
    return {"scope": audit["scope"], "database_counts": counts, "catalog_counts": catalog_counts,
            "identity_resolution": audit["identity_resolution"], "sqlite_integrity": integrity,
            "audit_run_id": audit["run_id"], "search_query": query,
            "search_results": [asdict(g) for g in repository.search_games(query)],
            "top_5_all_genres": asdict(repository.top_games(5)),
            "top_50_all_genres": asdict(repository.top_games(50)),
            "top_10_genre": asdict(repository.top_games(10, selected_genre)),
            "top_10_genre_since_year": asdict(repository.top_games(10, selected_genre, since_year)),
            "statistics": analyze_database(repository),
            "filtered_statistics": analyze_database(repository, selected_genre, since_year)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=PROJECT / "data/processed/gamelens.sqlite3")
    parser.add_argument("--query", default="Elden Ring")
    parser.add_argument("--genre")
    parser.add_argument("--since-year", type=release_year, default=2015)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if (args.output and args.output.is_file() and args.database.is_file()
                and args.output.samefile(args.database)):
            raise ValueError("Choose an output path distinct from the input database.")
        content = json.dumps(demonstrate(args.database, args.query, args.genre, args.since_year), ensure_ascii=True, indent=2, allow_nan=False)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(content + "\n", encoding="utf-8")
            print_text(f"Operation evidence written to {args.output}")
        else:
            print(content)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Smoke test failed: {exc}\n")


if __name__ == "__main__":
    main()
