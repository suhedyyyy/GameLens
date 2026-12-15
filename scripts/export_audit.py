"""Recover human-readable reports from the authoritative embedded SQLite audit."""

import argparse
import sqlite3
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))
from gamelens.cli_output import print_text
from gamelens.database import read_audit
from gamelens.quality_report import export_report

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=PROJECT / "data/processed/gamelens.sqlite3")
    parser.add_argument("--reports", type=Path, default=PROJECT / "reports")
    args = parser.parse_args()
    try:
        export_report(read_audit(args.database), args.reports)
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"Audit export failed: {exc}\n")
    print_text(f"Audit exported to {args.reports}")
