"""Generate four PC game charts and source-backed English insights offline."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.charts_cli import charts_main

if __name__ == "__main__":
    charts_main(PROJECT / "data/processed/gamelens.sqlite3", PROJECT / "outputs/charts")
