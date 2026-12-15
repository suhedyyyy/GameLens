"""Prepare the real source twice and compare logical data, audits and raw bytes."""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from time import perf_counter

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from gamelens.ingestion import sha256_file
from gamelens.pipeline import prepare_data


def database_digest(path: Path) -> str:
    digest = hashlib.sha256()
    connection = sqlite3.connect(path)
    try:
        for table, order in [("games", "appid"), ("game_genres", "appid,position"),
                             ("game_aliases", "alias_appid"), ("metadata", "key")]:
            for row in connection.execute(f"SELECT * FROM {table} ORDER BY {order}"):
                digest.update(json.dumps(row, ensure_ascii=False).encode("utf-8") + b"\n")
    finally:
        connection.close()
    return digest.hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PROJECT / "data/raw/steam_games_full.csv")
    parser.add_argument("--database", type=Path, default=PROJECT / "data/processed/gamelens.sqlite3")
    parser.add_argument("--reports", type=Path, help="Directory for quality and repeatability reports. Defaults to reports/.")
    args = parser.parse_args()
    quality_dir = args.reports or PROJECT / "reports"
    evidence_dir = args.reports or PROJECT / "reports/development"
    before = sha256_file(args.source)
    started = perf_counter()
    first = prepare_data(args.source, args.database, quality_dir, chunk_size=10000)
    first_digest = database_digest(args.database)
    first_seconds = perf_counter() - started
    started = perf_counter()
    second = prepare_data(args.source, args.database, quality_dir, chunk_size=777)
    second_digest = database_digest(args.database)
    second_seconds = perf_counter() - started
    evidence = {"successful": first == second and first_digest == second_digest and before == sha256_file(args.source),
                "audits_identical": first == second, "database_logical_contents_identical": first_digest == second_digest,
                "raw_input_unchanged": before == sha256_file(args.source), "source_sha256": before,
                "database_content_sha256": second_digest, "first_chunk_size": 10000, "second_chunk_size": 777,
                "first_run_seconds": first_seconds, "second_run_seconds": second_seconds,
                "raw_records": second["raw"]["record_count"], "final_games": second["final"]["unique_games"],
                "canonical_catalog_games": second["catalog"]["unique_games"]}
    evidence_dir.mkdir(parents=True, exist_ok=True)
    (evidence_dir / "repeatability.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(evidence, indent=2))
    sys.exit(0 if evidence["successful"] else 1)
