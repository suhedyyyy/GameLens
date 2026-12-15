# GameLens Verification

## Final regression suite

Windows verification used Python 3.15.0, pandas 3.1.2 and PyArrow 26.0.1. The complete suite ran with the delivered CSV, SQLite catalog and Parquet file.

```powershell
python scripts/run_tests.py --real
```

**163 passed, 0 failures, 0 errors, 0 skipped.** This includes 19 real-data integration tests covering the source, charts and Parquet. The [test result JSON](../reports/development/test_results.json) and [full log](../reports/development/test_results.log) record the run. Tests compare retained AppIDs, titles, genres, dates, review counts and Metascores with the raw CSV and check SQLite integrity and foreign keys independently.

Six regression tests cover exact integer conversion and missing markers, source order across chunks, calendar and genre lookups, strict field validation, empty input and grouped statistics with missing values. All 66 tests in `test_core.py` also passed on Python 3.12.14 with pandas 3.0.1.

Regression tests cover blank searches, singular and plural match counts, four-digit year input, and a conflicting or missing configuration record. The ingestion regression checks NUL in both a title and critic score, reports its logical record, physical line and column, and preserves the pre-existing database. PNG tests cover an obstructed destination, rollback of a simulated mid-publication failure, and rejection of a ranking image above 50,000,000 pixels. Chart CLI tests check date format and invalid calendar days. Existing tests cover the trailing-year marker, score coverage, chart data, legacy commands, Unicode, dashboard filtering and pagination. The NUL fixture was also rejected on Python 3.11.9 with pandas 2.2.0.

## Delivered data baselines

| Measure | Verified value |
| --- | ---: |
| Raw CSV records | 122,611 |
| Validated source AppIDs | 122,609 |
| Aliases retained in the database and excluded from catalog queries | 111 |
| Canonical catalog records | 122,498 |
| Valid canonical Metascores | 4,193 |
| Critic-score coverage | 3.42% |
| Median Metascore | 75 |
| RPG scored records and mean | 944, 74.85 |
| RPG scored records released from 2015 | 693 |
| Catalog records dated 2025 and 2026 | 24,970 and 84 |

The unfiltered Top 5 order is Disco Elysium - The Final Cut, Baldur's Gate 3, BioShock™, Grand Theft Auto V Legacy and Half-Life. The full-list RPG filter includes Baldur's Gate 3 while preserving its Adventure primary genre. Portal 2 uses canonical AppID 620. The distinct Portal 2 - The Final Hours title remains searchable.

Tom Clancy's Splinter Cell Conviction™ appears once in search, unfiltered rankings and Action rankings. Both AppIDs retain their original Metascore of 83. Configuration AppID 33229 stays outside the catalog view while game AppID 33220 contributes to the statistics. The catalog mean Metascore is 73.81 and the median is 75.

## Comparison with the previous release

The original and updated cleaners processed the same 122,611 records. All 14 fields of the 122,609 retained rows, all 21 cleaning counters and both rejection records matched exactly. The complete analysis results matched for the full catalog, all RPGs, RPGs since 2015, Action since 2000, Adventure since 2024, each of the two hidden menu labels and the empty selection since 2100.

A separate comparison used 45 synthetic inputs with 2,026 rows in total. It varied chunk sizes, repeated indices, invalid IDs, numeric boundaries, Unicode titles, date formats and genre lists. The retained records, audit counters, rejection evidence and statistical summaries matched the previous implementation. These comparisons are separate from the 163 automated tests.

The Top 500 and full 4,193-game rankings matched the previous command output. Regenerating both chart examples with the original reference date (2026-12-09), Top 13 overall and Top 17 for RPG, reproduced all eight PNGs and the four JSON and Markdown insights files byte for byte.

The pinned CSV has 39 header fields and 40 fields per data row. Its documented repair is performed in memory. The delivered CSV contains zero NUL bytes. The [source inspection](source_inspection.md) and [data-quality audit](../reports/data_quality.md) retain the header-repair evidence and original rejection findings. Separate rebuilds from the unchanged CSV reproduced the SQLite database, audit JSON and Parquet file byte for byte. The dashboard and Markdown report share the same updated code examples.

Source SHA-256 `8afe5b8e4d71026abeec1c7fbfa04b7981855e97708431e262631352da440ea5`

SQLite SHA-256 `21d58536efe82d2902c216719f4e88f3aec0dd7a7bed12a4ee1888339db73f2e`

Parquet SHA-256 `c93de4c056db6ea365e8975604223a5af13a1a29a51f889dee50da52fafbed50`

## Parquet and command verification

The exporter produced a 6,579,146-byte Parquet file from the original CSV using the shared preparation. A batch-by-batch integration check compared all ten fields of every one of the 122,498 canonical records with SQLite, including AppIDs, names, missing values, ordered genres and source positions. The separate reader returned 48 matching records in the same order as the equivalent SQL query. Its test confirmed that pandas received both the projection and the predicates. PyArrow row-group statistics eliminated 3 of 15 groups for the documented query.

Command tests cover non-ASCII game titles and output paths on redirected streams. The Parquet reader preserves the title under UTF-8 and escapes unsupported characters under ASCII. The regression suite checks mixed and all-null external name columns under both encodings. The Parquet, audit and smoke exporters complete successfully when an output path contains such characters. The audit exporter reports a missing database with a short error. The smoke exporter rejects an output path that refers to its input database.

The real SQLite CLI returned Baldur's Gate 3 as the best exact search result and in the RPG ranking from 2015. The genre guide listed 31 labels. SQLite still contains Nudity on 94 canonical games and Sexual Content on 88 canonical games. Both labels remain hidden in the menus.

## Usage and platform scope

Windows is the tested platform for the delivery. Microsoft Edge rendered all four pages. The browser run checked interactive Overview charts, a single Splinter Cell Conviction result in search and on page 63 of the Top 750, matching ranking table and chart values, pagination to rank 137, real cleaning examples and navigation from the SQLite preview to Overview. It also checked both Overview and Data Quality at 430 pixels. External HTTPS requests were blocked for this local browser run. Live Steam image downloads were not retested. See the screenshots in the [dashboard guide](dashboard.md). The delivered package includes the prepared database for immediate use after dependency installation. The Matplotlib exporter runs headlessly and the dashboard uses a local server. Steam artwork is optional and the dashboard includes a local fallback.

The README walkthrough was checked in Edge, including Game details, the second page of Simulator search results, the 693 scored RPGs released since 2015 and the updated code examples in Data Quality. The Markdown and JSON generated from the embedded audit matched the supplied reports.

The Python minimum is 3.11. A fresh Windows environment installed `requirements.txt` from local wheels and passed `python -m pip check`. The CLI examples, PNG exports and selective Parquet query ran in that environment. `requirements-tested.txt` records the direct dependency versions and NumPy used for the Windows test run. Its NumPy version requires Python 3.12 or later. The full suite was executed on Python 3.15.0. Linux, macOS and every allowed dependency combination were outside this verification.

The critic-scored subset is limited to 4,193 of 122,498 catalog records. Release years describe source records. The 2026 observations stay visually separate because source coverage for that cohort is unverified.
