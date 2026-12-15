"""Inspect actual source structure without creating or changing a database."""

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from gamelens.ingestion import inspect_csv

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PROJECT / "data/raw/steam_games_full.csv")
    args = parser.parse_args()
    try:
        print(json.dumps(asdict(inspect_csv(args.source)), default=str, ensure_ascii=True, indent=2))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Inspection failed: {exc}\n")
