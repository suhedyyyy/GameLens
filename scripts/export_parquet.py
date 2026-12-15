"""Clean the raw CSV and export canonical records to a separate Parquet file."""

import argparse
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.cli_output import print_text
from gamelens.parquet_catalog import export_parquet


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PROJECT / "data/raw/steam_games_full.csv")
    parser.add_argument("--output", type=Path, default=PROJECT / "data/processed/gamelens.parquet")
    args = parser.parse_args()
    try:
        catalog = export_parquet(args.source, args.output)
    except (ImportError, OSError, ValueError) as exc:
        parser.exit(1, f"Parquet export failed: {exc}\n")
    print_text(f"Exported {catalog['unique_games']:,} canonical records to {args.output}.")


if __name__ == "__main__":
    main()
