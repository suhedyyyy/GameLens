# GameLens Data and Service Methods

## Source, schema and validation

The immutable [Steam CSV source](https://huggingface.co/datasets/zjgeritz/steam-games-dataset/commit/d1abdb05996c4e152b58eca127ff01b3c00d68e5) is attributed to Fronkon Games through the pinned dataset copy. The source card declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [provenance sidecar](../data/raw/steam_games_full.source.json) records the retrieval timestamp, size, revision and SHA-256. [Source inspection](source_inspection.md) records the measured CSV count, the upstream Parquet count discrepancy and the evidence for the header repair.

1. Inspect every logical row with a strict UTF-8 CSV reader. Validate named columns, widths, blank counts and a deterministic sample. Quoted commas and multiline values are supported. Fields above 64 MiB are refused. The exact upstream `DiscountDLC count` header is split in memory to match 40-field records. A malformed header, malformed quoting, unexpected width or NUL byte stops preparation before pandas can discard field content. NUL errors identify the CSV record, physical line and column when present.
2. Read the mapped analytical fields into pandas as strings in bounded chunks. Required fields are AppID, name, release date, Genres, Categories and critic Metascore. Verified upstream aliases are accepted. Optional fields include Steam review counts and identity evidence.
3. Trim titles while preserving Unicode and punctuation. Empty, date-only and control-character titles are rejected and attributed to their logical source row. Invalid IDs are rejected. For duplicate AppIDs, keep the first valid row in source order, including across chunks. At least 100 records are required before the semantic-shift thresholds apply. The thresholds are more than 10% date-only titles or more than 5% invalid IDs.
4. Parse full dates using English month names or unambiguous ISO dates. Unknown or invalid values remain null. Keep the ordered, normalized complete Genres list and derive `primary_genre` from its first valid label. Source Categories are separate metadata.
5. Use only the integral critic Metascore from 1 to 100. Convert the source zero marker, missing values and invalid scores to null. Steam review counts remain separate.
6. Reconcile raw records, invalid removals, duplicate removals and retained source IDs. Rehash the source before publication. Validate every retained record and verify the SQLite round trip, counts, foreign keys and integrity before replacing the database. Preparation failure retains the original CSV.

## SQLite and game identity

The `games` table holds retained AppIDs, names and normalized search keys, years, scores, genres, Steam review counts and source positions. `game_genres` stores ordered labels. `game_aliases` stores source-supported identity evidence. `metadata` holds the schema version and authoritative cleaning audit. The `catalog_games` view excludes aliases from searches, rankings and summaries while preserving the source rows in SQLite.

General alias resolution requires two matching Steam-hosted image URLs that identify a canonical AppID, along with matching normalized title, release date, release year, ordered genres, critic score and critic URL. A separately verified Steam redirect covers Portal 2 AppID 659 to AppID 620. Titles alone do not establish identity. Steam review counts are preserved per source AppID. See the [cleaning audit](../reports/data_quality.md) for reconciliation and alias evidence.

For Tom Clancy's Splinter Cell Conviction™, [SteamDB package 4260](https://steamdb.info/sub/4260/apps/) identifies AppID 33220 as the game and 33229 as its configuration. The original records have different dates (April 27 and April 29, 2010) and images, so automatic image matching leaves both in the catalog. A reviewed rule checks this specific pair, the title, both dates, year, ordered genres, Metascore and critic URL. Both source rows keep their score of 83. Only 33220 contributes to search, rankings, statistics and Parquet. A missing counterpart leaves the available record intact. Conflicting metadata stops preparation for review.

## Query and analysis behavior

Search normalizes its keys with Unicode NFKC and case folding. The title remains unchanged for display. The order is exact match, prefix match, then remaining substring matches, with normalized title and AppID as tie breakers. LIKE wildcard characters in the input are treated literally. Queries use parameters and read-only SQLite connections.

Rankings accept a positive SQLite-compatible Top N. They exclude missing critic scores and order by descending Metascore, normalized title and AppID. The optional inclusive release-year filter combines with exact normalized membership in any assigned genre. Baldur's Gate 3 retains the primary genre Adventure and qualifies for RPG through its full source genre list.

pandas summaries calculate coverage, counts, mean, median, quartiles and sample standard deviation. Fewer than two observations leave sample standard deviation null. Primary-genre summaries retain the derived primary classification. Chart comparison groups use complete assigned genre membership. See [visualization methods](visualizations.md).

## Pandas and validation

Pandas reads selected CSV columns in chunks of 10,000 rows by default. [Cleaning](../src/gamelens/cleaning.py) trims titles with `str.strip()` and creates separate search keys with `str.normalize("NFKC").str.casefold()`. Integer columns pass a format and length check before `pd.to_numeric()` converts them to nullable integers. This avoids rounding large IDs and review counts. `where()` and `between()` retain scores from 1 through 100. Separate masks count blanks, zero markers and invalid scores.

After concatenation in source order, `value_counts()` counts repeated IDs including rows with invalid titles. Removing invalid records before `duplicated(keep="first")` ensures that an invalid first occurrence cannot displace a later valid one. [Validation](../src/gamelens/validation.py) checks column types, bounds and normalized keys. It uses `explode()` on nonempty genre lists to check every label against the Steam category exclusions.

[Analysis](../src/gamelens/analysis.py) uses `groupby().agg()` for primary genres and years. Group size counts all entries while score count excludes nulls. Grouped quantiles provide the quartiles. A pandas `dropna().std(ddof=1)` reduction preserves the same sample calculation and precision as the overall summary. Vectorized integer binning and `value_counts()` produce the ten Metascore intervals.

The strict CSV reader tracks logical records and physical line numbers for malformed input. Within each chunk, pandas maps distinct date candidates and genre strings through the calendar and ordered-list parsers. These handle leap days, serialized lists and repeated labels. Python also assembles ordered rejection reasons, checks Steam identity evidence and writes related SQLite rows. The [step-by-step audit](../reports/data_quality.md) shows actual examples, counts and code excerpts.

## Prepare or inspect a copy

The delivered catalog is ready to use. Run inspection or build into distinct paths when reproducing preparation:

```powershell
python scripts/inspect_data.py
python scripts/prepare_data.py --database data/processed/gamelens_rebuilt.sqlite3 --reports reports/rebuilt
```

For a checkout without the raw CSV, `python scripts/download_data.py --dry-run` displays the pinned source size and hash. `python scripts/download_data.py` downloads approximately 389 MB to the default raw path and checks the hash and size before publishing. The downloader preserves existing raw input.

The exported Markdown and JSON audits originate from the database’s embedded record. If the report export is interrupted after database publication, `python scripts/export_audit.py` can recover the matching reports from the prepared default database. `reports/preparation_failure.json` records a separate failed preparation attempt when available.

## Optional Parquet output

The normal CLI and dashboard use SQLite. The optional export runs the same CSV inspection, pandas cleaning and identity resolution and saves the canonical analytical records. It includes 122,498 games and 4,193 valid Metascores. Alias source rows and their evidence remain in SQLite. Both requirements files explicitly include PyArrow. For a separate package installation, use `python -m pip install ".[parquet]"`.

```powershell
python scripts/export_parquet.py
python scripts/read_parquet_subset.py --since-year 2020 --min-score 90
```

The default destination is `data/processed/gamelens.parquet`. Use `--output` on the exporter and `--source` on the reader to verify a separate copy. The schema retains these ten fields.

| Fields | Parquet type and meaning |
| --- | --- |
| `appid`, `source_record` | Required int64 Steam identity and one-based logical source record |
| `name`, `search_name` | Required strings for display title and normalized ordering |
| `primary_genre` | Nullable string for the first normalized assigned genre |
| `genres` | Required list of strings in source order. An empty list represents a game with no labeled genre. |
| `release_year`, `metascore` | Nullable int64 values. Missing or invalid source values remain null. |
| `positive`, `negative` | Nullable int64 Steam review counts |

| Delivered file | Size |
| --- | ---: |
| Raw CSV | 389,154,219 bytes |
| SQLite catalog | 51,232,768 bytes |
| Parquet analytical copy | 6,579,146 bytes |

The three files serve different roles. The CSV contains the full upstream schema. SQLite also includes stored aliases, lookup indexes and the embedded audit. Parquet stores the ten analytical columns using Snappy compression in year-sorted row groups.

The separate reader calls `pd.read_parquet(engine="pyarrow", columns=..., filters=...)`. It projects AppID, name, release year, Metascore and the normalized title used for tie-breaking. The 2020 and 90 thresholds match 48 records and skip older row groups. The script sorts only the returned rows and prints up to ten. Tests compare the full Parquet copy and the selected results with the SQLite canonical view.

## Python API

For direct imports, install the library into an activated environment with `python -m pip install -e .`.

```python
from pathlib import Path

from gamelens.analysis import analyze_database
from gamelens.repository import GameRepository

repository = GameRepository(Path("data/processed/gamelens.sqlite3"))
games = repository.search_games("Baldur's Gate 3", limit=1)
ranking = repository.top_games(10, genre="RPG", since_year=2015)
summary = analyze_database(repository, genre="RPG", since_year=2015)
```
