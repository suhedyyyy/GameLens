"""Strict CSV preflight followed by bounded, explicitly mapped pandas ingestion."""

from __future__ import annotations

import csv
import hashlib
import random
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import pandas as pd

from .errors import IngestionError
from .schema import resolve_schema


@dataclass
class SourceInspection:
    path: Path
    header: list[str]
    effective_header: list[str]
    mapping: dict[str, str]
    repairs: list[dict]
    record_count: int
    missing_counts: dict[str, int]
    samples: list[dict]
    sha256: str
    size_bytes: int
    mtime_ns: int


def sha256_file(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def inspect_csv(path: Path) -> SourceInspection:
    """Check every logical CSV record, including quoted multiline/long fields.

    Malformed quoting, NUL bytes, and incorrect row widths abort the run
    before pandas can lose source field values.
    """
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Source CSV not found: {path}. Run scripts/download_data.py first.")
    before = path.stat()
    csv.field_size_limit(64 * 1024 * 1024)
    missing: Counter = Counter()
    first: list[dict] = []
    last: deque = deque(maxlen=3)
    reservoir: list[dict] = []
    rng = random.Random(0)
    count = 0
    try:
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source, delimiter=",", strict=True)
            header = next(reader, [])
            if any("\x00" in column for column in header):
                raise IngestionError(f"CSV header, ending at physical line {reader.line_num}: contains a NUL byte.")
            effective, mapping, repairs = resolve_schema(header)
            for count, row in enumerate(reader, 1):
                if len(row) != len(effective):
                    raise IngestionError(
                        f"CSV record {count}, ending at physical line {reader.line_num}: "
                        f"expected {len(effective)} fields, found {len(row)}. "
                        "Possible unquoted comma, unexpected delimiter, or column shift; no rows were skipped."
                    )
                for column, value in zip(effective, row):
                    if "\x00" in value:
                        raise IngestionError(
                            f"CSV record {count}, ending at physical line {reader.line_num}: "
                            f"column {column!r} contains a NUL byte. Preparation stopped; no rows were skipped."
                        )
                    if not value.strip():
                        missing[column] += 1
                sample = {"source_record": count, "raw": {k: row[effective.index(v)] for k, v in mapping.items()}}
                if count <= 3:
                    first.append(sample)
                last.append(sample)
                if len(reservoir) < 12:
                    reservoir.append(sample)
                else:
                    index = rng.randrange(count)
                    if index < 12:
                        reservoir[index] = sample
    except (csv.Error, UnicodeError) as exc:
        raise IngestionError(f"Invalid UTF-8 or CSV near logical record {count + 1}: {exc}") from exc
    if not count:
        raise IngestionError("Source CSV has no data records; existing database was preserved.")
    digest = sha256_file(path)
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise IngestionError("Source changed during inspection; retry with immutable input.")
    samples = sorted({s["source_record"]: s for s in first + reservoir + list(last)}.values(),
                     key=lambda s: s["source_record"])
    return SourceInspection(path, header, effective, mapping, repairs, count,
                            {c: missing[c] for c in effective}, samples, digest,
                            after.st_size, after.st_mtime_ns)


def read_chunks(inspection: SourceInspection, chunk_size: int = 10000) -> Iterator[pd.DataFrame]:
    """Read only analytical fields, all as literal strings (including 'NA')."""
    if isinstance(chunk_size, bool) or not isinstance(chunk_size, int) or chunk_size <= 0:
        raise ValueError("chunk_size must be a positive integer.")
    reverse = {v: k for k, v in inspection.mapping.items()}
    try:
        with inspection.path.open(encoding="utf-8-sig", newline="") as source:
            # Consume exactly one logical header, even if a header contains a newline.
            next(csv.reader(source, strict=True))
            reader = pd.read_csv(source, header=None, names=inspection.effective_header,
                                 usecols=list(reverse), dtype="string", keep_default_na=False,
                                 na_filter=False, index_col=False, chunksize=chunk_size,
                                 on_bad_lines="error", skip_blank_lines=False)
            with reader:
                for chunk in reader:
                    yield chunk.rename(columns=reverse)
    except (pd.errors.ParserError, UnicodeError) as exc:
        raise IngestionError(f"pandas could not safely parse the validated CSV: {exc}") from exc
