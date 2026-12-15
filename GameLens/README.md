# GameLens — Steam Catalog Analytics

**COE203 Advanced Programming with Python · Project 4**

GameLens explores critic scores for PC games in a Steam catalog snapshot. The [cleaning pipeline](src/gamelens/pipeline.py) validates the CSV, prepares the data with pandas and stores the results in SQLite. The Streamlit dashboard and command line use the same catalog for title searches, rankings and statistics.

## Project highlights

| What to check | Where to find it |
| --- | --- |
| **Data cleaning** | See how [122,611 source records became 122,498 catalog entries](#data-cleaning-summary). |
| **Bonus · Pipeline web page** | Open **Data Quality** to inspect [raw examples and nine preparation steps](docs/screenshots/quality-evidence.png), compare the [SQLite preview](docs/screenshots/quality-sqlite.png) and return to **Catalog Overview**. |
| **Bonus · Selective Parquet read** | [Run the separate reader](#selective-parquet-reads) to retrieve five columns for 48 games. |
| **Verification** | [All 163 tests passed](#testing-and-validation), including 19 real-data integration tests. |

![GameLens Catalog Overview in Microsoft Edge](docs/screenshots/overview.png)

## Quick start

Open PowerShell in the extracted `GameLens` folder containing `main.py`. Run these commands to launch the dashboard.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py dashboard
```

Use Python **3.11 or later**. The final package was verified on Windows. See the [verification record](docs/verification.md) for tested versions and platform scope. If the browser does not open automatically, open the [local dashboard](http://127.0.0.1:8501). Press **Ctrl+C** in PowerShell to stop the server. The ZIP includes the prepared database and raw CSV, so the quick start requires no data preparation.

The examples below use `python`. Activate the Windows environment with `.\.venv\Scripts\Activate.ps1` or substitute `.\.venv\Scripts\python.exe` in each command. `requirements.txt` allows compatible dependency versions. `requirements-tested.txt` records the Windows test versions of the direct dependencies and NumPy. Its NumPy pin needs Python 3.12 or later.

## Dashboard demonstration

1. Start in **Overview**. Check score coverage, hover over the histogram, and scroll over the release-year chart to zoom.
2. Open **Game Search** and enter `Elden Ring`. Compare the result cards, try **Game details**, and browse the page control for a broader query such as `Simulator`.
3. Open **Rankings**, set **Genre** to RPG and **Released since** to 2015, and choose **Chart** or **Table**. Enter a larger **Number of games** to page through the results. **Reset filters** returns to the full catalog.
4. Open **Data Quality** and expand **Source schema validation** to see the repaired header. Open **Duplicate resolution** and **Metascore validation** for the pandas code and measured results. Download the cleaning report or audit JSON, then use **Open Catalog Overview** below the SQLite preview to explore the results.

[Game Search](docs/screenshots/search.png) · [Rankings](docs/screenshots/rankings-rpg.png) · [Data Quality](docs/screenshots/quality.png) · [Dashboard guide](docs/dashboard.md)

## Command line

| Task | Command |
| --- | --- |
| Open the command guide | `python main.py` |
| Open the dashboard | `python main.py dashboard` |
| Search for a title | `python main.py search "Baldur's Gate 3"` |
| Return a single best match | `python main.py search "Elden Ring" --limit 1` |
| List genres | `python main.py top --list-genres` |
| Rank the top 10 | `python main.py top -n 10` |
| Rank RPGs released in or after 2015 | `python main.py top -n 10 -g RPG -y 2015` |
| Export four charts and their insights | `python main.py charts` |
| Export a separate RPG set | `python main.py charts -n 30 -g RPG -y 2015 --output-dir outputs/charts/rpg_since_2015` |
| Inspect all chart options | `python main.py charts --help` |

Search accepts literal full or partial titles and ranks exact matches first. The genre filter checks every assigned genre. Without a filter, rankings display the derived primary genre. With a genre filter, they display the matched genre. Metascore ties use normalized title and then AppID.

PNG exports include rankings, genre comparison, release-year records, and a Metascore histogram, plus `insights.json` and `insights.md`. The ZIP includes a [catalog-wide example](outputs/charts/insights.md) and an [RPG example](outputs/charts/rpg/insights.md). A ranking PNG above 50,000,000 pixels is rejected with guidance. Terminal and dashboard rankings remain available for larger selections. See [chart methods and export behavior](docs/visualizations.md).

## Data cleaning summary

The project uses [zjgeritz/steam-games-dataset](https://huggingface.co/datasets/zjgeritz/steam-games-dataset), a copy of the Fronkon Games dataset collected from Steam and Steam Spy. See the [pinned revision](https://huggingface.co/datasets/zjgeritz/steam-games-dataset/commit/d1abdb05996c4e152b58eca127ff01b3c00d68e5) and the source card’s declared [CC BY 4.0 license](https://creativecommons.org/licenses/by/4.0/). The retrieval timestamp and SHA-256 are in [the source record](data/raw/steam_games_full.source.json).

The [cleaning report](reports/data_quality.md) documents each step with source examples and counts. The original CSV stays unchanged.

[Cleaning](src/gamelens/cleaning.py) uses pandas string operations and column masks to normalize titles and validate numbers. After removing invalid rows, `duplicated(keep="first")` selects repeated AppIDs across all chunks. [Validation](src/gamelens/validation.py) checks ranges and uses `explode()` to inspect every assigned genre. [Analysis](src/gamelens/analysis.py) uses `groupby().agg()` for primary genres and release years. See [pandas and validation](docs/data_methodology.md#pandas-and-validation) for the remaining record-specific checks.

| Source issue | How GameLens handles it | Result |
| --- | --- | --- |
| The header has 39 labels for 40 fields. | Split `DiscountDLC count` into `Discount` and `DLC count` in memory before pandas reads the columns. | The title, genre and critic score fields align with their headers. |
| One title is blank and another contains a control character. | Reject the two records and record their source positions in the audit. | **122,609** validated AppIDs remain in SQLite. |
| Multiple AppIDs can represent one game. | Keep the source rows and record the evidence in `game_aliases`. For example, Splinter Cell Conviction has a game ID (`33220`) and a configuration ID (`33229`). | The `catalog_games` view excludes **111 verified aliases**, leaving **122,498** entries. |
| A game can have several genres. | Normalize the ordered list and match filters against every assigned label. | Baldur's Gate 3 appears in RPG rankings while retaining Adventure as its primary genre. |
| The CSV uses zero for 118,355 missing critic scores. | Store missing scores as null. Keep unscored titles searchable and use scores from 1 to 100 in rankings and score statistics. | **4,193** catalog entries have a valid Metascore. The other **118,305** remain searchable. |

### Reading the results

In the ZIP’s unfiltered [Metascore histogram](outputs/charts/metascore_distribution.png), **1,739 games (41.47% of scored entries)** fall in the 71–80 range. The median is **75**. Only **3.42%** of the catalog has a critic score, so these figures describe the scored subset. Use `--output-dir` for filtered exports to keep the original examples.

Genre comparisons show sample sizes because groups overlap. The release-year chart counts all catalog entries, including unscored games, and marks years with unverified coverage separately.

## Selective Parquet reads

The ZIP includes `data/processed/gamelens.parquet`. The quick start installs PyArrow through `requirements.txt`. If you use a separate environment for Parquet, run `python -m pip install ".[parquet]"` from the project root first.

Run the [standalone reader](scripts/read_parquet_subset.py) to find games released in 2020 or later with a Metascore of at least 90.

```powershell
python scripts/read_parquet_subset.py --since-year 2020 --min-score 90
```

The supplied file returns **48 matches**. The reader displays the first 10 and uses `search_name` to break score ties without displaying that column.

The following example shows how pandas passes the five requested columns and both filters to PyArrow at read time.

```python
import pandas as pd

games = pd.read_parquet(
    "data/processed/gamelens.parquet",
    engine="pyarrow",
    columns=["appid", "name", "release_year", "metascore", "search_name"],
    filters=[("release_year", ">=", 2020), ("metascore", ">=", 90)],
)
```

The [exporter](scripts/export_parquet.py) reuses the same pandas cleaning pipeline as SQLite and sorts the 122,498 records by year and AppID. For this query, PyArrow can skip 3 of 15 row groups and read only 5 of 10 columns. The **389.15 MB CSV** contains the full source dataset. The **6.58 MB Parquet file** reflects the smaller analytical schema, record selection and Snappy compression.

To reproduce the export in a separate file, run the following command. The dashboard and CLI continue to use SQLite.

```powershell
python scripts/export_parquet.py --output data/processed/gamelens_rebuilt.parquet
```

See [Parquet setup and schema](docs/data_methodology.md#optional-parquet-output) for types, missing values and exact file sizes.

## Project contents

| Location | Contents |
| --- | --- |
| `main.py`, `dashboard.py` | Unified CLI and Streamlit entry point |
| `src/gamelens/` | Ingestion, validation, SQLite queries, analysis, charts, dashboard, and local assets |
| `data/raw/`, `data/processed/` | Source CSV with provenance, prepared SQLite catalog, and optional Parquet copy |
| `scripts/`, `tests/` | Preparation and verification commands, automated tests, and legacy CLI entry points |
| `outputs/charts/` | Example PNGs and insights |
| `reports/` | Data-quality audit and final regression evidence |
| `docs/` | Technical guides, verified screenshots, and verification record |

## Testing and validation

The Windows test run recorded **163 passed, 0 failures, 0 errors and 0 skipped**. The suite checks cleaned records against an independent CSV reader, verifies SQLite integrity and foreign keys, and compares all ten Parquet fields with SQLite. The selective reader returned the same 48 records in the same order as the equivalent SQL query.

Run the full suite, including the real-data checks, to regenerate the [test summary](reports/development/test_results.json) and [test log](reports/development/test_results.log).

```powershell
python scripts/run_tests.py --real
```

## Supporting documentation

- [Source inspection](docs/source_inspection.md) and [cleaning report](reports/data_quality.md) cover the original field mapping, rejected records and identity decisions.
- [Data methods](docs/data_methodology.md) and [rebuild instructions](docs/data_methodology.md#prepare-or-inspect-a-copy) explain how to reproduce the SQLite catalog in a separate location.
- [Dashboard guide](docs/dashboard.md) and [visualization methods](docs/visualizations.md) explain the controls, chart choices and interpretation limits.
- [Verification record](docs/verification.md) lists the tested environment, file hashes, browser checks and platform limitations.

## Offline use

Search, rankings, statistics, audit and both visualization interfaces use the prepared local database after dependencies are installed. Online Steam artwork is optional and can be disabled with **Steam artwork**. When an image is unavailable, a local placeholder appears.

For a Windows machine with the same Python and architecture, build a wheelhouse while online, then copy it with the ZIP. Create a virtual environment on the destination before the second command.

```powershell
python -m pip download -r requirements.txt --dest wheelhouse
.\.venv\Scripts\python.exe -m pip install --no-index --find-links wheelhouse -r requirements.txt
```
