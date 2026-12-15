"""Show a readable Top N table, with optional full-list genre and release year."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.cli import top_main

if __name__ == "__main__":
    top_main(PROJECT / "data/processed/gamelens.sqlite3")
