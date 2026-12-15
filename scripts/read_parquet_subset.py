"""Select a recent, scored subset directly from the optional Parquet file."""

import argparse
import sys
from pathlib import Path

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.cli import release_year
from gamelens.cli_output import encodable_text


def read_subset(source: Path, since_year: int, min_score: int) -> pd.DataFrame:
    if not 1900 <= since_year <= 2100 or not 1 <= min_score <= 100:
        raise ValueError("Use a year from 1900 to 2100 and a Metascore from 1 to 100.")
    return pd.read_parquet(
        source, engine="pyarrow",
        columns=["appid", "name", "release_year", "metascore", "search_name"],
        filters=[("release_year", ">=", since_year), ("metascore", ">=", min_score)],
    ).sort_values(["metascore", "search_name", "appid"], ascending=[False, True, True])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PROJECT / "data/processed/gamelens.parquet")
    parser.add_argument("--since-year", type=release_year, default=2020)
    parser.add_argument("--min-score", type=int, default=90)
    args = parser.parse_args()
    try:
        matches = read_subset(args.source, args.since_year, args.min_score)
    except (ImportError, OSError, ValueError) as exc:
        parser.exit(1, f"Parquet read failed: {exc}\n")
    count = len(matches)
    unit = "record" if count == 1 else "records"
    print(f"Matched {count:,} {unit} from {args.since_year} with Metascore {args.min_score} or higher.")
    if count:
        preview = matches.head(10).drop(columns="search_name")
        names = preview["name"].astype(object)
        present = names.notna()
        names.loc[present] = names.loc[present].map(lambda title: encodable_text(title, sys.stdout))
        preview["name"] = names
        print(preview.to_string(index=False))


if __name__ == "__main__":
    main()
