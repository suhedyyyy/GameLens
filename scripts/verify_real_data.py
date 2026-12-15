"""Run explicit full-source integration checks, offline after data preparation."""

import argparse
import json
import os
import sys
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=PROJECT / "data/raw/steam_games_full.csv")
    parser.add_argument("--database", type=Path, default=PROJECT / "data/processed/gamelens.sqlite3")
    parser.add_argument("--reports", type=Path, help="Directory containing the data-quality report. Defaults to reports/.")
    args = parser.parse_args()
    os.environ.update({"GAMELENS_REAL_DATA": "1", "GAMELENS_SOURCE": str(args.source),
                       "GAMELENS_DATABASE": str(args.database),
                       "GAMELENS_REPORTS": str(args.reports or PROJECT / "reports")})
    suite = unittest.defaultTestLoader.discover(str(PROJECT / "tests"), pattern="test_real_dataset.py")
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    evidence = {"tests_run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
                "skipped": len(result.skipped), "successful": result.wasSuccessful(),
                "scope": "Every real logical CSV record was read independently and all surviving core fields compared with SQLite."}
    evidence_dir = args.reports or PROJECT / "reports/development"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    (evidence_dir / "integration_tests.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    sys.exit(0 if result.wasSuccessful() else 1)
