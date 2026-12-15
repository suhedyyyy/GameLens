"""Calculated audit artifacts suitable for both students and future dashboards."""

from __future__ import annotations

import json
import platform
from pathlib import Path

import pandas as pd

from .ingestion import SourceInspection
from .pipeline_steps import STEP_GUIDE, audit_examples
from .schema import SOURCE_PAGE

POLICY_VERSION = "1.2"


def create_report(source: SourceInspection, frame: pd.DataFrame, metrics: dict,
                  rejected: list[dict], validation: dict, raw_dtypes: dict,
                  identity: dict | None = None) -> dict:
    identity = identity or {"aliases": [], "unresolved_candidates": []}
    aliases = identity["aliases"]
    catalog = frame[~frame["appid"].isin([entry["alias_appid"] for entry in aliases])]
    catalog_scored = int(catalog["metascore"].notna().sum())
    catalog_counts = {"unique_games": len(catalog), "games_with_metascore": catalog_scored,
                      "games_without_metascore": len(catalog) - catalog_scored,
                      "verified_aliases_excluded": len(aliases),
                      "metascore_coverage_percent": catalog_scored / len(catalog) * 100 if len(catalog) else None}
    total = len(frame)
    scored = int(frame["metascore"].notna().sum())
    final = {"unique_games": total, "sqlite_game_count": total,
             "games_with_metascore": scored, "games_without_metascore": total - scored,
             "metascore_coverage_percent": scored / total * 100 if total else None,
             "missing_release_year": int(frame["release_year"].isna().sum()),
             "missing_primary_genre": int(frame["primary_genre"].isna().sum()),
             "normalized_genre_rows": int(frame["genres"].str.len().sum())}
    provenance_path = source.path.with_suffix(".source.json")
    provenance = json.loads(provenance_path.read_text(encoding="utf-8")) if provenance_path.exists() else None
    if provenance and provenance.get("sha256") != source.sha256:
        raise ValueError("Source provenance SHA-256 does not match the input file.")
    rates = {c: count / source.record_count for c, count in source.missing_counts.items()}
    warnings = [f"High raw blank rate in {c}: {rate:.2%}" for c, rate in rates.items() if rate > .25]
    if final["metascore_coverage_percent"] < 10:
        warnings.append("Metascore coverage is below 10%; rankings describe the scored subset, not the full catalog.")
    if provenance is None:
        warnings.append("No download provenance sidecar was supplied; source revision and retrieval time are unverified.")
    positions = [sample["source_record"] for sample in source.samples]
    preview = frame.loc[frame["source_record"].isin(positions)]
    by_position = preview.set_index("source_record", drop=False).to_dict("index")
    rejected_by_position = {r["source_record"]: r for r in rejected}
    samples = []
    for sample in source.samples:
        cleaned = by_position.get(sample["source_record"])
        samples.append({**sample, "cleaned": cleaned,
                        "rejection": rejected_by_position.get(sample["source_record"])})
    get = lambda key: metrics.get(key, 0)
    steps = [
        {"step": 1, "name": "Raw inspection", "description": "Inspect every record width, raw blanks, source columns and lossless string dtypes.",
         "result": {"records_inspected": source.record_count, "header_repairs": source.repairs}},
        {"step": 2, "name": "Source schema validation", "description": "Map verified named fields, never infer an index or use Categories as Genres.",
         "result": {"status": "passed", "mapping": source.mapping}},
        {"step": 3, "name": "Title normalization", "description": "Trim outer whitespace; reject blank, control-character and date-only titles.",
         "result": {"trimmed": get("names_trimmed"), "missing": get("missing_titles"),
                    "invalid": get("invalid_titles"), "date_like": get("date_like_titles")}},
        {"step": 4, "name": "Duplicate resolution", "description": "Keep the first valid source occurrence of each valid AppID; never deduplicate by title.",
         "result": {"verified_aliases_retained_but_excluded_from_catalog": len(aliases),
                    "identifier_groups": get("duplicate_identifier_groups"),
                    "raw_excess_records": get("duplicate_identifier_excess_records"), "removed": get("duplicate_records_removed")}},
        {"step": 5, "name": "Release date processing", "description": "Parse English month dates or ISO full dates; retain unknown/invalid dates as null (1900-2100).",
         "result": {"missing": get("missing_release_dates"), "invalid": get("invalid_release_dates")}},
        {"step": 6, "name": "Genre processing", "description": "Preserve ordered full genres; first valid listed genre is derived primary genre, not an official designation.",
         "result": {"raw_missing": get("missing_genres"), "final_missing": final["missing_primary_genre"]}},
        {"step": 7, "name": "Metascore validation", "description": "Use only the critic field: integer 1-100; documented zero marker, missing and invalid values become null.",
         "result": {"raw_valid": get("valid_raw_metascores"), "raw_blank_or_null_marker": get("missing_metascores"),
                    "raw_zero_marker": get("zero_metascore_markers"), "raw_invalid": get("invalid_metascores"),
                    "final_valid": scored}},
        {"step": 8, "name": "Final validation", "description": "Validate every surviving game and enforce the raw-to-final count equation.",
         "result": validation},
        {"step": 9, "name": "SQLite persistence", "description": "Build a separate constrained database; check all core fields, counts, integrity and foreign keys before atomic publication.",
         "result": {"status": "passed", "game_count": total, "integrity_check": "ok", "foreign_key_violations": 0}},
    ]
    return {"report_version": 1, "policy_version": POLICY_VERSION, "run_id": source.sha256 + ":" + POLICY_VERSION,
            "source": {"file_name": source.path.name, "size_bytes": source.size_bytes,
                       "sha256": source.sha256, "dataset_page": SOURCE_PAGE, "provenance": provenance},
            "environment": {"python": platform.python_version(), "pandas": pd.__version__},
            "raw": {"record_count": source.record_count, "records_inspected": source.record_count,
                    "column_names": source.header, "effective_column_names": source.effective_header,
                    "csv_field_types": {column: "str" for column in source.effective_header},
                    "pandas_dtypes": raw_dtypes, "dtype_policy": "Selected columns read as strings without automatic NA or index inference.",
                    "missing_value_counts": source.missing_counts, "blank_rates": rates,
                    "malformed_records": 0, "semantic_counts": metrics},
            "dispositions": {"invalid_records_removed": get("invalid_records_removed"),
                             "duplicate_records_removed": get("duplicate_records_removed"),
                             "retained_with_missing_metascore": total - scored,
                             "excluded_only_from_score_analysis": total - scored},
            "final": final, "catalog": catalog_counts,
            "identity_resolution": identity,
            "scope": {"platform": "PC", "source": "Steam dataset", "console_catalog_included": False},
            "steps": steps, "rejected_records": rejected,
            "representative_records": samples, "warnings": warnings}


def markdown_report(report: dict) -> str:
    lines = ["# GameLens data quality audit", "", f"Run ID: `{report['run_id']}`", "",
             "The raw CSV is immutable. All counts below were calculated from this preparation run.", "",
             "## Source", "", f"Dataset: {report['source']['dataset_page']}", "",
             f"File: `{report['source']['file_name']}` ({report['source']['size_bytes']:,} bytes)", "",
             f"SHA-256: `{report['source']['sha256']}`", "", "## Record reconciliation", "",
             "| Measure | Count |", "| --- | ---: |",
             f"| Raw records inspected | {report['raw']['record_count']:,} |"]
    for key, value in report["dispositions"].items():
        lines.append(f"| {key} | {value:,} |")
    for key, value in report["final"].items():
        lines.append(f"| {key} | {value} |")
    lines += ["", "Raw records = invalid removed + duplicate removed + final stored unique AppID records.", "",
              "Missing optional values are retained. Exclusions from score analysis do not remove games from search.", "",
              "Standard deviation in analysis uses the sample definition (ddof=1); fewer than two scored games returns null.", "",
              "## Canonical PC catalog (Steam source)", "",
              "Stored counts above include every retained source AppID. Catalog counts below exclude verified aliases while preserving their source rows and all genres.", "",
              "```json", json.dumps(report.get("catalog", report["final"]), indent=2), "```", "",
              "## Verified identity resolution", "", "```json",
              json.dumps(report.get("identity_resolution", {}), indent=2, ensure_ascii=False), "```", "",
              "## Cleaning steps", ""]
    examples = audit_examples(report)
    for step in report["steps"]:
        number = step["step"]
        problem, method, snippet = STEP_GUIDE[number]
        lines += [f"### {number}. {step['name']}", "", problem, "", method, "",
                  "```python", snippet, "```", ""]
        if examples.get(number):
            lines += ["Source examples", "", "```text", *examples[number], "```", ""]
        lines += ["Recorded result", "", "```json", json.dumps(step["result"], indent=2, ensure_ascii=False), "```", ""]
    lines += ["## Raw column profile", "", "| Column | Blank values | Blank rate |", "| --- | ---: | ---: |"]
    for col, count in report["raw"]["missing_value_counts"].items():
        lines.append(f"| {col} | {count:,} | {report['raw']['blank_rates'][col]:.2%} |")
    lines += ["", "## Rejected records", "", "```json",
              json.dumps(report["rejected_records"][:50], indent=2, ensure_ascii=False), "```", "",
              "The JSON report contains the complete rejection list; this document displays at most 50 records.", "",
              "## Representative source-to-cleaned records", "", "```json",
              json.dumps(report["representative_records"], indent=2, ensure_ascii=False), "```", "",
              "Samples include the beginning, end and a deterministic reservoir across the file. Every record is structurally and semantically inspected.", "",
              "## Warnings", ""]
    lines += [f"- {warning}" for warning in report["warnings"]] or ["None."]
    return "\n".join(lines) + "\n"


def export_report(report: dict, directory: Path) -> None:
    """Export atomic individual files; the embedded SQLite audit is authoritative."""
    directory.mkdir(parents=True, exist_ok=True)
    for name, content in [("data_quality.json", json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n"),
                          ("data_quality.md", markdown_report(report))]:
        target = directory / name
        temporary = directory / (name + ".tmp")
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(target)
