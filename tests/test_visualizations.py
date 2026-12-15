"""Controlled chart fixtures plus opt-in checks on the real canonical catalog."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path
from unittest.mock import patch

from PIL import Image
from matplotlib.figure import Figure

from test_core import PROJECT, ROWS, write_csv
from gamelens.chart_export import export_charts
from gamelens.charts_cli import calendar_date
from gamelens.dashboard_charts import release_chart
from gamelens.insights import build_insights
from gamelens.pipeline import prepare_data
from gamelens.repository import GameRepository
from gamelens.visualization_data import prepare_chart_data
from gamelens.visualizations import (plot_top_games, plot_genre_comparison,
                                     plot_release_years, plot_metascore_distribution)

BUILDERS = [plot_top_games, plot_genre_comparison, plot_release_years, plot_metascore_distribution]
AS_OF = date(2026, 12, 9)


class VisualizationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.raw = self.directory / "synthetic.csv"
        self.database = self.directory / "games.sqlite3"
        self.repository = GameRepository(self.database)
        rows = [list(row) for row in ROWS]
        rows[0][1] = "A long synthetic game title that should wrap across lines without losing meaningful words or punctuation"
        rows[2][2] = "Jan 1, 2020"  # The unscored game must contribute to year counts.
        write_csv(self.raw, rows)
        prepare_data(self.raw, self.database, self.directory / "reports")

    def tearDown(self):
        self.temp.cleanup()

    def data(self, **kwargs):
        return prepare_chart_data(self.repository, as_of=AS_OF, **kwargs)

    def test_selection_preserves_rank_order_secondary_genres_and_missing_score_rules(self):
        data = self.data(n=50, genre="rpg")
        self.assertEqual([g.appid for g in data.ranking.games], [10, 20])
        self.assertEqual([g.metascore for g in data.ranking.games], [94, 88])
        self.assertEqual(data.ranking.games[0].primary_genre, "Action")
        self.assertTrue(all("RPG" in g.genres for g in data.ranking.games))
        self.assertEqual(len(set(g.appid for g in data.ranking.games)), 2)
        self.assertNotIn(30, [g.appid for g in self.data().ranking.games])

    def test_multi_genre_counts_mean_median_and_disclosed_low_sample_policy(self):
        data = self.data(min_genre_sample=2)
        rpg = data.genre_statistics.loc[data.genre_statistics.genre == "RPG"].iloc[0]
        self.assertEqual((int(rpg.scored_games), float(rpg["mean"]), float(rpg["median"])), (2, 91, 91))
        self.assertTrue(rpg.eligible)
        action = data.genre_statistics.loc[data.genre_statistics.genre == "Action"].iloc[0]
        self.assertEqual(int(action.scored_games), 1)
        self.assertFalse(action.eligible)
        self.assertEqual(action.exclusion_reason, "below_minimum_scored_sample")
        insights = build_insights(data)
        self.assertEqual(insights["genre_comparison"]["leader"]["genre"], "RPG")
        self.assertIn("groups overlap", " ".join(insights["genre_comparison"]["statements"]))

    def test_year_counts_include_unscored_games_and_explain_unknown_years(self):
        data = self.data()
        counts = dict(zip(data.yearly_counts.release_year, data.yearly_counts.game_count))
        self.assertEqual(counts[2020], 1)
        self.assertEqual(sum(counts.values()), 3)
        self.assertEqual(data.quality["missing_release_year"], 1)
        self.assertEqual(data.quality["year_chart_games"], 3)

    def test_years_after_the_reference_year_are_excluded_and_reference_year_is_separate(self):
        rows = [*ROWS,
                ["50", "Current year fixture", "Jan 1, 2026", "RPG", "Single-player", "0", "0", "0"],
                ["60", "Future year fixture", "Jan 1, 2027", "RPG", "Single-player", "90", "0", "0"]]
        write_csv(self.raw, rows)
        prepare_data(self.raw, self.database, self.directory / "reports")
        data = self.data()
        self.assertEqual(data.quality["future_release_year_excluded"], 1)
        self.assertNotIn(2027, data.yearly_counts.release_year.tolist())
        self.assertTrue(data.yearly_counts.loc[data.yearly_counts.release_year == 2026, "separate_observation"].iloc[0])
        self.assertNotIn(2026, build_insights(data)["release_years"]["peak_historical_year"]["years"])

    def test_retrieval_year_stays_separate_after_calendar_rollover(self):
        rows = [*ROWS, ["50", "Trailing fixture", "Jan 1, 2026", "RPG", "Single-player", "0", "0", "0"]]
        write_csv(self.raw, rows)
        self.raw.with_suffix(".source.json").write_text(json.dumps({
            "sha256": hashlib.sha256(self.raw.read_bytes()).hexdigest(),
            "retrieved_at_utc": "2026-12-09T11:28:10+00:00",
        }), encoding="utf-8")
        prepare_data(self.raw, self.database, self.directory / "reports")
        data = prepare_chart_data(self.repository, genre="RPG", since_year=2022, as_of=date(2027, 1, 1))
        insights = build_insights(data)["release_years"]
        self.assertEqual(insights["source_retrieved_date"], "2026-12-09")
        self.assertEqual(insights["counts"][-1], {"release_year": 2026, "game_count": 1, "separate_observation": True})
        self.assertIn("upstream coverage date is unverified", " ".join(insights["statements"]))
        self.assertNotIn(2026, insights["peak_historical_year"]["years"])
        figure = plot_release_years(data)
        axis = figure.axes[0]
        self.assertEqual([list(line.get_xdata()) for line in axis.lines], [[2022, 2023, 2024, 2025]])
        scatter = next(item for item in axis.collections if "coverage unverified" in item.get_label())
        self.assertEqual(scatter.get_offsets().tolist(), [[2026, 1]])
        self.assertFalse(scatter.get_clip_on())
        figure.clear()

        spec = release_chart(insights).to_dict()
        line, dots, separate = spec["layer"]
        self.assertEqual(line["mark"]["type"], "line")
        self.assertEqual(line["transform"], dots["transform"])
        self.assertIn("!datum.separate_observation", line["transform"][0]["filter"])
        self.assertEqual(separate["mark"]["shape"], "diamond")
        self.assertEqual(separate["transform"][0]["filter"], "datum.separate_observation")

    def test_histogram_insights_coverage_and_observation_counts_are_calculated(self):
        data = self.data()
        insights = build_insights(data)
        self.assertEqual(int(data.histogram["count"].sum()), 3)
        self.assertEqual(insights["distribution"]["statistics"]["observations"], 3)
        self.assertAlmostEqual(insights["distribution"]["statistics"]["mean"], (94 + 88 + 80) / 3)
        self.assertEqual(insights["distribution"]["statistics"]["median"], 88)
        self.assertEqual(insights["catalog"]["score_coverage_percent"], 75)
        self.assertEqual(insights["distribution"]["modal_bin"]["games_per_range"], 1)
        self.assertEqual(len(insights["distribution"]["modal_bin"]["ranges"]), 3)
        json.dumps(insights, allow_nan=False)

    def test_empty_selection_has_no_fabricated_statistics_or_genre_winner(self):
        data = self.data(since_year=2100)
        insights = build_insights(data)
        self.assertEqual(insights["catalog"]["games"], 0)
        self.assertIsNone(insights["catalog"]["score_coverage_percent"])
        self.assertIsNone(insights["distribution"]["statistics"]["mean"])
        self.assertIsNone(insights["distribution"]["modal_bin"])
        self.assertIsNone(insights["genre_comparison"]["leader"])
        self.assertIsNone(insights["release_years"]["peak_historical_year"])
        for builder in BUILDERS:
            figure = builder(data)
            self.assertIsInstance(figure, Figure)
            figure.canvas.draw()
            figure.clear()

    def test_single_score_has_null_sample_std_and_no_default_genre_leader(self):
        data = self.data(genre="Strategy")
        insights = build_insights(data)
        self.assertEqual(insights["distribution"]["statistics"]["observations"], 1)
        self.assertIsNone(insights["distribution"]["statistics"]["sample_std"])
        self.assertIsNone(insights["genre_comparison"]["leader"])

    def test_single_release_year_uses_a_local_integer_year_axis(self):
        data = self.data(genre="RPG", since_year=2020)
        figure = plot_release_years(data)
        low, high = figure.axes[0].get_xlim()
        self.assertGreater(low, 2020)
        self.assertLess(high, 2024)
        figure.canvas.draw()
        figure.clear()

    def test_figures_render_headlessly_and_export_real_png_and_insight_files(self):
        data = self.data(min_genre_sample=1)
        before = self.database.read_bytes()
        output = self.directory / "charts"
        insights = export_charts(data, output, self.repository, dpi=100)
        files = list(output.glob("*.png"))
        self.assertEqual(len(files), 4)
        for path in files:
            with Image.open(path) as im:
                self.assertEqual(im.format, "PNG")
                self.assertGreaterEqual(im.width, 1000)
                self.assertGreaterEqual(im.height, 500)
                im.verify()
        self.assertEqual(json.loads((output / "insights.json").read_text(encoding="utf-8"))["catalog"], insights["catalog"])
        self.assertIn("All genre groups", (output / "insights.md").read_text(encoding="utf-8"))
        self.assertEqual(self.database.read_bytes(), before)

    def test_chart_export_rejects_blocked_destination_before_rendering(self):
        output = self.directory / "blocked"
        output.mkdir()
        (output / "metascore_distribution.png").mkdir()
        existing = output / "insights.json"
        existing.write_text('{"selection": "previous"}', encoding="utf-8")
        with (patch("gamelens.chart_export.build_insights") as build,
              self.assertRaisesRegex(OSError, "destination must be a regular file")):
            export_charts(self.data(), output, self.repository)
        build.assert_not_called()
        self.assertEqual(existing.read_text(encoding="utf-8"), '{"selection": "previous"}')
        self.assertEqual({p.name for p in output.iterdir()}, {"insights.json", "metascore_distribution.png"})

    def test_chart_export_restores_the_previous_set_on_mid_publish_failure(self):
        output = self.directory / "rollback"
        export_charts(self.data(), output, self.repository, dpi=72)
        before = {path.name: path.read_bytes() for path in output.iterdir()}
        unrelated = output / "other-selection"
        unrelated.mkdir()
        marker = unrelated / "keep.txt"
        marker.write_text("another export", encoding="utf-8")
        original_replace = Path.replace

        def fail_publish(source, target):
            if source.parent.name.startswith("charts-") and source.name == "metascore_distribution.png":
                self.assertNotEqual((output / "top_rated_games.png").read_bytes(), before["top_rated_games.png"])
                raise PermissionError("simulated locked destination")
            return original_replace(source, target)

        with (patch.object(Path, "replace", fail_publish),
              self.assertRaisesRegex(PermissionError, "simulated locked destination")):
            export_charts(self.data(genre="RPG"), output, self.repository, dpi=72)
        after = {path.name: path.read_bytes() for path in output.iterdir() if path.is_file()}
        self.assertEqual(after, before)
        self.assertEqual({path.name for path in output.iterdir()}, {*before, unrelated.name})
        self.assertEqual(marker.read_text(encoding="utf-8"), "another export")

    def test_chart_export_rejects_oversized_ranking_without_rendering(self):
        output = self.directory / "oversized"
        data = self.data()
        games = data.ranking.games * 250
        data.ranking = replace(data.ranking, games=games, requested_n=len(games),
                               result_count=len(games), eligible_count=len(games))
        with (patch("gamelens.chart_export.build_insights") as build,
              self.assertRaisesRegex(ValueError, "50,000,000-pixel limit.*smaller --n")):
            export_charts(data, output, self.repository)
        build.assert_not_called()
        self.assertFalse(output.exists())

    def test_long_titles_are_wrapped_without_truncation(self):
        data = self.data()
        figure = plot_top_games(data)
        figure.canvas.draw()
        labels = figure.axes[0].get_yticklabels()
        displayed = labels[0].get_text().replace("\n", " ")
        self.assertEqual(displayed, data.ranking.games[0].name)
        renderer = figure.canvas.get_renderer()
        boxes = [label.get_window_extent(renderer) for label in labels]
        self.assertTrue(all(box.x0 >= 0 for box in boxes))
        self.assertTrue(all(not a.overlaps(b) for a, b in zip(boxes, boxes[1:])))
        figure.clear()

    def test_invalid_parameters_are_rejected(self):
        for kwargs in [{"n": 0}, {"genre": "not-a-genre"}, {"since_year": 1800},
                       {"min_genre_sample": 0}, {"as_of": "2026-12-09"}, {"as_of": 0}]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                prepare_chart_data(self.repository, **kwargs)

    def test_generation_cli_invalid_inputs_and_missing_database_have_no_traceback(self):
        for args in [["--n", "0"], ["--since-year", "bad"], ["--as-of", "bad"],
                     ["--as-of", "20261209"], ["--as-of", "2026-W50-3"], ["--as-of", "2026-02-29"],
                     ["--database", str(self.directory / "missing.sqlite3")]]:
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, str(PROJECT / "scripts/generate_charts.py"), *args],
                                        capture_output=True, text=True, timeout=30)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("Traceback", result.stderr)
                self.assertTrue(result.stderr)
                if args[0] == "--as-of":
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("YYYY-MM-DD", result.stderr)
        self.assertEqual(calendar_date("2024-02-29"), date(2024, 2, 29))

    def test_core_analysis_remains_independent_of_matplotlib(self):
        code = "import sys; sys.path.insert(0, 'src'); import gamelens.analysis; assert 'matplotlib' not in sys.modules"
        result = subprocess.run([sys.executable, "-c", code], cwd=PROJECT, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)


@unittest.skipUnless(os.environ.get("GAMELENS_REAL_DATA") == "1", "Enable full-source checks with --real.")
class RealVisualizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repository = GameRepository(PROJECT / "data/processed/gamelens.sqlite3")
        cls.data = prepare_chart_data(cls.repository, n=50, as_of=AS_OF)

    def test_real_chart_data_and_insights_match_independent_sql_counts(self):
        data = self.data
        insights = build_insights(data)
        connection = sqlite3.connect(self.repository.database_path)
        try:
            total, scored = connection.execute("SELECT count(*),count(metascore) FROM catalog_games").fetchone()
            self.assertEqual((insights["catalog"]["games"], insights["catalog"]["scored_games"]), (total, scored))
            self.assertEqual(data.histogram["count"].sum(), scored)
            counted_years = connection.execute("SELECT count(*) FROM catalog_games WHERE release_year<=?", (AS_OF.year,)).fetchone()[0]
            self.assertEqual(data.yearly_counts.game_count.sum(), counted_years)
            for genre in data.genre_statistics.itertuples():
                count, mean = connection.execute("SELECT count(*),avg(metascore) FROM catalog_games g "
                                                "WHERE metascore IS NOT NULL AND EXISTS "
                                                "(SELECT 1 FROM game_genres gg WHERE gg.appid=g.appid AND gg.genre=?)", (genre.genre,)).fetchone()
                self.assertEqual(genre.scored_games, count)
                if count:
                    self.assertAlmostEqual(genre.mean, mean)
        finally:
            connection.close()

    def test_real_top_50_preserves_unique_order_and_has_no_overlapping_title_labels(self):
        data = self.data
        self.assertEqual(data.ranking, self.repository.top_games(50))
        self.assertEqual(data.ranking.result_count, 50)
        self.assertEqual(len({g.appid for g in data.ranking.games}), 50)
        figure = plot_top_games(data)
        figure.canvas.draw()
        boxes = [label.get_window_extent(figure.canvas.get_renderer()) for label in figure.axes[0].get_yticklabels()]
        self.assertTrue(all(box.x0 >= 0 for box in boxes))
        self.assertTrue(all(not a.overlaps(b) for a, b in zip(boxes, boxes[1:])))
        figure.clear()

    def test_real_rpg_filter_includes_bg3_and_preserves_source_primary_genre(self):
        data = prepare_chart_data(self.repository, n=10, genre="RPG", since_year=2015, as_of=AS_OF)
        bg3 = next(g for g in data.ranking.games if g.appid == 1086940)
        self.assertEqual(bg3.primary_genre, "Adventure")
        self.assertIn("RPG", bg3.genres)
        self.assertEqual(bg3.metascore, 96)
        self.assertEqual(data.summary["games_with_metascore"], data.ranking.eligible_count)


if __name__ == "__main__":
    unittest.main()
