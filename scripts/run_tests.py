"""Run all unit and optionally real-data tests, retaining exact test evidence."""

import argparse
import io
import json
import os
import platform
import sys
import unittest
from pathlib import Path
from time import perf_counter

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--real", action="store_true", help="Also compare every real CSV record with the prepared database.")
    args = parser.parse_args()
    os.environ["GAMELENS_REAL_DATA"] = "1" if args.real else "0"
    suite = unittest.defaultTestLoader.discover(str(PROJECT / "tests"))
    output = io.StringIO()
    started = perf_counter()
    result = unittest.TextTestRunner(stream=output, verbosity=2).run(suite)
    elapsed = perf_counter() - started
    sys.stdout.write(output.getvalue())
    reports = PROJECT / "reports/development"
    reports.mkdir(parents=True, exist_ok=True)
    (reports / "test_results.log").write_text(output.getvalue(), encoding="utf-8")
    evidence = {"tests_run": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
                "skipped": len(result.skipped), "successful": result.wasSuccessful(), "real_dataset_enabled": args.real,
                "seconds": elapsed, "python": platform.python_version(), "pandas": pd.__version__}
    (reports / "test_results.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    sys.exit(0 if result.wasSuccessful() else 1)
