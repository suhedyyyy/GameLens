"""Search titles and display only the matching game records."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.cli import search_main

if __name__ == "__main__":
    search_main(PROJECT / "data/processed/gamelens.sqlite3")
