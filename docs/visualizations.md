# GameLens — Visualizations and Insights

The visualization layer reads the existing canonical SQLite catalog and reuses the ranking, full-list genre filters and pandas statistics. It never downloads data, re-cleans the raw CSV, changes stored genres or modifies the database. Figures render locally without an interactive display.

## Generate the output

Run from the project directory with the environment active as described in the [README](../README.md):

```powershell
python main.py charts
```

The command writes four PNGs and two companion reports to `outputs/charts/`. All six files are staged and destinations are checked before publication. The export restores previous outputs on a publication failure. Other files and subfolders in the destination are retained. Use a separate output directory to keep multiple selections. The terminal prints the filters, absolute folder and filenames. Use `--open` to open the folder in Windows Explorer.

```powershell
python main.py charts --n 50
python main.py charts -n 30 -g RPG -y 2015 --output-dir outputs/charts/rpg_since_2015
python main.py charts --as-of 2026-12-09
python main.py charts --help
```

Optional `--min-genre-sample` sets the scored sample threshold (default 30). `--as-of` accepts a valid date in `YYYY-MM-DD` format and uses its calendar year for release records. The local date is the default. `--database` selects a prepared local database.

Genre and since-year filters select the cohort for **all four charts and their insights**. Top N changes only the ranking chart; it does not restrict the sample used for the other three charts. Source-backed aliases are excluded consistently through the existing canonical catalog.

## Outputs and interpretation

| File | Meaning |
| --- | --- |
| `top_rated_games.png` | Highest critic scores in the selected cohort, using the existing descending Metascore and deterministic tie order |
| `genre_comparison.png` | Mean and median critic scores for eligible game-related genre groups, with scored n on each label |
| `release_year_trends.png` | Number of source catalog records by release year, including games without critic scores |
| `metascore_distribution.png` | Histogram of valid critic scores in ten-point ranges, with mean and median markers |
| `insights.json` | Reusable facts, sample sizes, complete genre statistics, histogram/year counts, English insights and source provenance |
| `insights.md` | Readable explanations, all genre groups and chart exclusion reasons |

Top-ranking titles wrap in full. Figure height grows with title wrapping and result count. The PNG exporter rejects a ranking image above **50,000,000 pixels** at the selected DPI before rendering. Reduce `--n` for the export, or use `python main.py top` or Dashboard Rankings for the full selection. The safeguard does not limit terminal rankings or dashboard pagination.

If the operating system blocks a restore, the error identifies the recovery folder containing previous files. A forced process stop can leave `.gamelens-export.lock` and staging or recovery files. With the exporter stopped, use a new `--output-dir` to produce a complete set, or recover the previous files before reusing the affected folder.

### Genre comparison policy

The fixed comparison set is Action, Adventure, Casual, Indie, Massively Multiplayer, Racing, RPG, Simulation, Sports and Strategy. These are actual source genre labels. Software/media labels and release-model labels such as Early Access and Free To Play remain in the database and in the JSON/Markdown group statistics; they are excluded from this particular game-genre comparison, with an explicit reason. This presentation policy never reclassifies games or discards their source information.

Each unique game contributes once to **every assigned genre**. Group counts therefore overlap and must not be added together to obtain catalog size. The chart does not use `primary_genre` as a membership filter. Only nonmissing critic scores contribute to means and medians. Groups with fewer than 30 scored games are omitted from the chart by default; their actual sample size and statistics remain in the reports. This threshold is a practical presentation rule, not a guarantee of representativeness or statistical significance.

The comparison is a point-and-connector chart, with a labeled detail-view score axis and explicit mean/median values. It is not a zero-based bar-length comparison. Small mean differences do not show that a genre causes better game quality. Game genres overlap, critic coverage is sparse, and the source is not a random sample.

### Years and missing scores

Release-year counts require a known cleaned year, but **do not require Metascore**. Missing years and years later than the selected as-of year are counted separately in the report and excluded from the line chart. Missing calendar years between observed years show zero source records, not an assertion that no games were released worldwide. The reference calendar year is shown separately when it has records. When a verified input retrieval date is available, observations in its calendar year or later also stay separate, even when the reference date advances. The separate observations retain their recorded counts and are excluded from peak comparisons on the historical line. Retrieval establishes when the input was obtained. The upstream coverage date is unverified, and source coverage may vary across all release years.

The score histogram uses only integer critic scores 1–100. Its ranges are 1–10, 11–20, through 91–100. Zero sentinels and missing scores are never plotted as ratings. Insight calculations include observation count, mean, median, sample standard deviation, modal range and critic coverage. Empty samples produce null statistics and clearly labeled empty figures. A single score has null sample standard deviation. A genre winner is not claimed when no group meets the threshold.

## Reusable modules

- `visualization_data.py`: prepares chart tables from repository selections and the stored genre associations, reusing core pandas summaries.
- `insights.py`: returns JSON-safe facts and English statements without importing matplotlib.
- `visualizations.py`: four plotting functions returning independent matplotlib `Figure` objects using an Agg canvas. They do not open windows or save files themselves.
- `chart_export.py`: stages four PNGs at 180 DPI and the matching insight reports, then publishes the completed files. DPI can be configured through the Python function.
- `main.py charts` and `scripts/generate_charts.py`: both use the same command adapter in `charts_cli.py`.

Example for another local Python consumer:

```python
from pathlib import Path
from gamelens.repository import GameRepository
from gamelens.visualization_data import prepare_chart_data
from gamelens.insights import build_insights
from gamelens.visualizations import plot_top_games

repository = GameRepository(Path("data/processed/gamelens.sqlite3"))
data = prepare_chart_data(repository, n=10, genre="RPG", since_year=2015)
figure = plot_top_games(data)
insights = build_insights(data)
```

The core analysis and repository modules remain independent of Matplotlib and Streamlit. The [local dashboard](dashboard.md) draws its interactive charts from the same prepared datasets and insights.

## Verification

`tests/test_visualizations.py` uses clearly synthetic fixtures for membership, ordering, multi-genre observation counts, missing critic scores, valid/unknown/future years, current-year markers, threshold exclusions, histogram bins, calculated insights, empty and single-observation samples, headless PNG export, long-title wrapping and CLI errors. It also confirms that importing core analysis does not import matplotlib.

The opt-in real-catalog tests compare chart counts and genre means with independent SQL, check the actual RPG/Baldur's Gate 3 selection, and render Top 50 while testing title bounding boxes for clipping and overlap. The complete existing test suite is run with:

```powershell
.venv\Scripts\python.exe scripts/run_tests.py --real
```

See the [verification record](verification.md) and [test results](../reports/development/test_results.json). The exporter uses the prepared local database.
