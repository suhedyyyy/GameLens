"""Reproducible preparation orchestration without visualization dependencies."""

from __future__ import annotations

import tempfile
from pathlib import Path

import pandas as pd

from .cleaning import clean_chunks
from .database import build_database
from .errors import DataQualityError
from .ingestion import inspect_csv, read_chunks, sha256_file
from .identity import resolve_aliases
from .quality_report import create_report, export_report
from .validation import validate_cleaned


def clean_source(source_path: Path, chunk_size: int = 10000) -> tuple[pd.DataFrame, dict]:
    """Return validated source AppIDs and their audit before any output is written."""
    inspection = inspect_csv(source_path)
    raw_dtypes = {}

    def profiled_chunks():
        for chunk in read_chunks(inspection, chunk_size):
            raw_dtypes.update({col: str(dtype) for col, dtype in chunk.dtypes.items()})
            yield chunk

    frame, metrics, rejected = clean_chunks(profiled_chunks())
    validation = validate_cleaned(frame)
    if metrics["raw_records"] != inspection.record_count:
        raise DataQualityError("pandas row count differs from strict preflight; possible parser disagreement.")
    if inspection.record_count != (len(frame) + metrics.get("invalid_records_removed", 0) +
                                    metrics.get("duplicate_records_removed", 0)):
        raise DataQualityError("Raw and cleaned record counts do not reconcile.")
    if sha256_file(inspection.path) != inspection.sha256:
        raise DataQualityError("Source changed while cleaning; no database was published.")
    aliases = resolve_aliases(frame)
    report = create_report(inspection, frame, metrics, rejected, validation, raw_dtypes, aliases)
    return frame, report


def prepare_data(source_path: Path, database_path: Path, report_directory: Path,
                 chunk_size: int = 10000) -> dict:
    source_path, database_path, report_directory = map(Path, (source_path, database_path, report_directory))
    outputs = [database_path, report_directory / "data_quality.json", report_directory / "data_quality.md"]
    if source_path.resolve() in [p.resolve() for p in outputs]:
        raise ValueError("Output paths must not overwrite the immutable raw source.")
    if database_path.resolve() in [p.resolve() for p in outputs[1:]]:
        raise ValueError("Database and report paths must be distinct.")
    frame, report = clean_source(source_path, chunk_size)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="gamelens-", dir=database_path.parent) as directory:
        staged = Path(directory) / "validated.sqlite3"
        build_database(staged, frame, report)
        staged.replace(database_path)
    # SQLite and multiple report files cannot share a filesystem transaction. On an
    # export error, the embedded audit can be re-exported without reprocessing data.
    export_report(report, report_directory)
    return report
