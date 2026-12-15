# GameLens Dashboard

The dashboard reads the same prepared local SQLite catalog as the command-line tools. It supports title search, filters, rankings, interactive charts and review of the source audit.

## Open the dashboard

Install `requirements.txt` in the project's Python environment. From the GameLens directory run:

```powershell
python main.py dashboard
```

Open [the local dashboard](http://127.0.0.1:8501) if a browser tab does not appear. The terminal stays open while the server runs. Press **Ctrl+C** in that terminal to stop it. Use `python main.py dashboard --port 8502` if port 8501 is occupied, or use `--no-browser` to open the link manually.

The app binds to the local machine. The prepared SQLite database is sufficient for normal use after dependency installation. The raw CSV is needed to rebuild the database or run the full source checks.

## Find your way around

| Page | What to try |
| --- | --- |
| Overview · Catalog Overview | Check critic-score coverage. Hover over histogram bins, release-year points and genre markers. Scroll or drag on the release-year chart to zoom or pan. Double-click that chart to reset the view. |
| Game Search | Enter a full or partial title such as `Baldur's Gate 3`. Search cards show release year, primary genre, assigned genres and Metascore. Browse up to 50 matches in pages of eight and expand Game details to see the Steam AppID. |
| Rankings · Top Rated PC Games | Enter a positive number and switch between Chart and Table. Both views use the same critic Metascore order and tie rules as `main.py top`. Page through the entire returned ranking in groups of 12. |
| Data Quality | Inspect source fields from the embedded audit, expand the nine steps and check the pandas examples against the recorded results. Download the cleaning report or audit JSON on this page. Use Open Catalog Overview below the SQLite preview to see the analytics. |

**Genre** matches any assigned source label. **Released since** includes the given year and later. These controls apply to Overview, Game Search and Rankings. Data Quality describes the complete input and catalog. For a demo, select RPG and 2015, find Baldur's Gate 3, then compare the resulting ranking and distribution. Use **Reset filters** to return to the full catalog.

The charts use the existing data and insight layer. The distribution uses valid critic scores, and release-year counts include games with missing scores. Trailing observations with unverified coverage are displayed as separate diamonds. In the genre comparison, estimates use at least 30 critic scores per displayed group and groups can overlap. See the [chart methods](visualizations.md) for details. The [Catalog Overview](screenshots/overview.png), [Game Search](screenshots/search.png), [Top Rated PC Games](screenshots/rankings-rpg.png) and [Data Quality](screenshots/quality.png) screenshots were captured in Microsoft Edge with the prepared catalog. See the [source preview and cleaning evidence](screenshots/quality-evidence.png) and the [cleaned SQLite preview](screenshots/quality-sqlite.png).

Use `python main.py charts` to create the Matplotlib PNGs and their insights. They are saved in `outputs/charts/` by default. The browser charts support interaction while the dashboard is running.

## Presentation outline

Use about seven minutes of a ten-minute presentation for data preparation. Start in **Data Quality**. Show the 39-field header beside a 40-field record, then explain the two rejected titles and the AppID policy. Expand the date and genre steps, compare the source zero Metascore with its SQLite null, and show the Portal 2 alias evidence. Compare the raw and canonical counts and demonstrate the [selective Parquet read](data_methodology.md#optional-parquet-output).

Use the final three minutes for visualization and insights. Open **Catalog Overview** from Data Quality and explain critic-score coverage, the most populated score band and the release-year trend. In **Rankings**, use RPG to show how a game qualifies through any of its assigned genres.

## Steam artwork and offline use

Search cards and ranking table thumbnails request genuine Steam header images by AppID. The browser requests artwork only for the current results page and reuses its normal image cache. A local placeholder is visible while artwork loads and when it is unavailable. Turn off **Steam artwork** in the sidebar to skip the requests. The catalog, search, rankings, charts and audit are available offline once the prepared SQLite database and Python dependencies are in place.

## Verify the delivery

From the project directory run `python scripts/run_tests.py --real`. The dashboard tests exercise navigation, shared filters, search cards, artwork fallback, ranking views, audit downloads and empty selections. Integration tests compare real SQLite results with the source CSV. The [verification notes](verification.md) describe the tested flows.
