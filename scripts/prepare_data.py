"""Prepare validated offline SQLite data and calculated audit reports."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.pipeline import prepare_data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PROJECT / "data/raw/steam_games_full.csv")
    parser.add_argument("--database", type=Path, default=PROJECT / "data/processed/gamelens.sqlite3")
    parser.add_argument("--reports", type=Path, default=PROJECT / "reports")
    parser.add_argument("--chunk-size", type=int, default=10000)
    args = parser.parse_args()
    try:
        report = prepare_data(args.source, args.database, args.reports, args.chunk_size)
    except Exception as exc:
        # A failure report is separate from the last successful audit/database.
        failure = {"status": "failed", "error_type": type(exc).__name__, "error": str(exc),
                   "source_file": args.source.name,
                   "note": "No analytical success is claimed. Inspect the error. If report export failed after database "
                           "publication, the validated database still contains its authoritative audit."}
        try:
            args.reports.mkdir(parents=True, exist_ok=True)
            (args.reports / "preparation_failure.json").write_text(json.dumps(failure, indent=2) + "\n", encoding="utf-8")
        except OSError:
            pass
        parser.exit(1, f"Preparation failed: {exc}\n")
    print(json.dumps({"status": "passed", "raw_records": report["raw"]["record_count"],
                      "final": report["final"], "catalog": report["catalog"], "database": str(args.database),
                      "reports": str(args.reports)}, indent=2))


if __name__ == "__main__":
    main()
