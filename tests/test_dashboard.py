"""Exercise dashboard navigation, filtering, charts and recovery."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from test_core import PROJECT, ROWS, write_csv
from gamelens.dashboard_components import (artwork, game_card, placeholder_uri, ranking_table,
                                           score_badge, steam_artwork_url)
from gamelens.models import Game
from gamelens.pipeline import prepare_data


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        folder = Path(cls.temp.name)
        raw = folder / "dashboard-fixture.csv"
        cls.database = folder / "catalog.sqlite3"
        rows = [list(row) for row in ROWS]
        rows[2][2:4] = ["Jan 1, 2026", "Casual"]
        rows.append(["50", "Alpha", "Jan 1, 2024", "Strategy", "Single-player", "100", "3", "0"])
        write_csv(raw, rows)
        prepare_data(raw, cls.database, folder / "reports")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        env = patch.dict(os.environ, {"GAMELENS_DASHBOARD_DATABASE": str(self.database)})
        env.start()
        self.addCleanup(env.stop)

    def app(self):
        app = AppTest.from_file(str(PROJECT / "dashboard.py"), default_timeout=30).run()
        self.assertFalse(app.exception)
        return app

    def metrics(self, app):
        return {metric.label: metric.value for metric in app.metric}

    def html_of(self, app, class_name):
        return next(item.proto.body for item in app.get("html") if f'class="{class_name}"' in item.proto.body)

    def test_overview_filters_change_catalog_and_score_metrics(self):
        app = self.app()
        self.assertEqual(self.metrics(app)["Catalog entries"], "5")
        self.assertEqual(self.metrics(app)["With Metascore"], "4")
        app.selectbox(key="genre").set_value("RPG")
        app.number_input(key="since_year").set_value(2020).run()
        self.assertFalse(app.exception)
        self.assertFalse(app.error)
        self.assertEqual(self.metrics(app)["Catalog entries"], "1")
        self.assertEqual(self.metrics(app)["Median score"], "94")

    def test_search_and_rankings_share_filters_and_match_secondary_genres(self):
        app = self.app()
        app.selectbox(key="genre").set_value("RPG")
        app.number_input(key="since_year").set_value(2020)
        app.radio(key="page").set_value("Game search").run()
        app.text_input(key="game_query").set_value("Alpha").run()
        self.assertFalse(app.exception)
        card = self.html_of(app, "gl-game-card")
        self.assertIn("Alpha,世界", card)
        self.assertIn("Steam AppID: 10", card)
        self.assertNotIn("Steam AppID: 50", card)
        app.radio(key="page").set_value("Rankings").run()
        app.number_input(key="top_n").set_value(1).run()
        self.assertFalse(app.exception)
        table = self.html_of(app, "gl-table gl-ranking-table")
        self.assertIn("Alpha,世界", table)
        self.assertIn('<th scope="col">Genre</th>', table)
        self.assertIn("<td>RPG</td>", table)
        self.assertNotIn("AppID", table)

    def test_quality_uses_full_catalog_and_keeps_the_applied_filter(self):
        app = self.app()
        app.selectbox(key="genre").set_value("RPG").run()
        app.radio(key="page").set_value("Data quality").run()
        self.assertFalse(app.exception)
        self.assertEqual(self.metrics(app)["Raw records"], "5")
        self.assertEqual(self.metrics(app)["Catalog entries"], "5")
        self.assertEqual(self.metrics(app)["Validated records"], "5")
        self.assertEqual(self.metrics(app)["Scored subset"], "4")
        self.assertEqual(self.html_of(app, "gl-pipeline").count('class="gl-stage"'), 4)
        self.assertIn("Categories as Genres", self.html_of(app, "gl-table gl-audit-table"))
        self.assertTrue(app.get("download_button"))
        self.assertEqual(sum(exp.label[0].isdigit() for exp in app.expander), 9)
        raw, cleaned = (table.value for table in app.dataframe)
        self.assertEqual(raw.loc[raw.AppID == "30", "Source score"].iloc[0], "0")
        self.assertTrue(cleaned.loc[cleaned.AppID == 30, "Metascore"].isna().all())
        self.assertEqual(cleaned.loc[cleaned.AppID == 30, "Source row"].iloc[0], 3)
        next(button for button in app.button if button.label == "Open Catalog Overview").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(app.selectbox(key="genre").value, "RPG")
        self.assertEqual(self.metrics(app)["Catalog entries"], "2")

    def test_reset_filters_and_steam_artwork_opt_out(self):
        app = self.app()
        app.selectbox(key="genre").set_value("RPG")
        app.number_input(key="since_year").set_value(2020).run()
        app.button(key="reset_filters").click().run()
        self.assertFalse(app.exception)
        self.assertIsNone(app.selectbox(key="genre").value)
        self.assertIsNone(app.number_input(key="since_year").value)
        app.radio(key="page").set_value("Game search").run()
        app.text_input(key="game_query").set_value("Unscored Story").run()
        self.assertIn("/30/header.jpg", self.html_of(app, "gl-game-card"))
        app.toggle(key="steam_artwork").set_value(False).run()
        card = self.html_of(app, "gl-game-card")
        self.assertIn("Unscored Story", card)
        self.assertIn('class="gl-art"', card)
        self.assertNotIn("steamstatic.com", card)
        self.assertIn("gl-score-missing", card)

    def test_rankings_switch_views_and_paginate_large_requests(self):
        with patch("gamelens.dashboard_app.RANKING_PAGE_SIZE", 2):
            app = self.app()
            app.radio(key="page").set_value("Rankings").run()
            app.number_input(key="top_n").set_value(137).run()
            self.assertFalse(app.exception)
            self.assertTrue(any("Showing 4 of 4" in caption.value for caption in app.caption))
            table = self.html_of(app, "gl-table gl-ranking-table")
            self.assertIn('<th scope="col">Primary Genre</th>', table)
            self.assertIn("Alpha,世界", table)
            self.assertFalse(app.get("vega_lite_chart") or app.get("arrow_vega_lite_chart"))
            app.number_input(key="ranking_page").set_value(2).run()
            table = self.html_of(app, "gl-table gl-ranking-table")
            self.assertIn('class="gl-rank">3</td>', table)
            self.assertIn("Straße Quest", table)
            app.segmented_control(key="ranking_view").set_value("Chart").run()
            self.assertFalse(app.exception)
            self.assertTrue(app.get("vega_lite_chart") or app.get("arrow_vega_lite_chart"))
            self.assertFalse(any('<table class="gl-table gl-ranking-table">' in item.proto.body
                                 for item in app.get("html")))

    def test_rankings_distinguish_no_catalog_matches_from_no_scores(self):
        app = self.app()
        app.radio(key="page").set_value("Rankings").run()
        app.selectbox(key="genre").set_value("Casual").run()
        self.assertIn("contains 1 game with no valid Metascores", app.info[0].value)
        self.assertIn("earlier release year", app.info[0].value)
        app.number_input(key="since_year").set_value(2100).run()
        self.assertEqual(app.info[0].value, "No games match these filters.")

    def test_empty_filters_and_missing_database_have_clear_messages(self):
        app = self.app()
        app.number_input(key="since_year").set_value(2100).run()
        self.assertFalse(app.exception)
        self.assertIn("No games match", app.info[0].value)
        with patch.dict(os.environ, {"GAMELENS_DASHBOARD_DATABASE": str(self.database.with_name("missing.sqlite3"))}):
            missing = self.app()
        self.assertIn("could not be read", missing.error[0].value)


class DashboardPresentationTests(unittest.TestCase):
    def test_image_urls_use_only_valid_appids_and_offer_local_fallback(self):
        self.assertEqual(steam_artwork_url(1245620),
                         "https://cdn.cloudflare.steamstatic.com/steam/apps/1245620/header.jpg")
        for invalid in (0, -1, True, 2**32, "https://example.com/photo.jpg"):
            with self.subTest(invalid=invalid):
                self.assertIsNone(steam_artwork_url(invalid))
                self.assertNotIn("url(", artwork(invalid, True))
        self.assertEqual(artwork(1245620, False), artwork(0, True))
        self.assertTrue(placeholder_uri().startswith("data:image/png;base64,iVBOR"))
        css = (PROJECT / "src/gamelens/assets/dashboard.css").read_text(encoding="utf-8")
        self.assertIn("background-image: var(--game-cover, none), var(--gl-placeholder)", css)

    def test_score_colors_keep_text_and_missing_scores(self):
        for score, label, color in ((100, "100", "high"), (75, "75", "high"), (74, "74", "medium"),
                                    (50, "50", "medium"), (49, "49", "low"), (1, "1", "low"),
                                    (None, "N/A", "missing")):
            with self.subTest(score=score):
                badge = score_badge(score)
                self.assertIn(f"gl-score-{color}", badge)
                self.assertIn(f"<strong>{label}</strong>", badge)

    def test_cards_and_ranking_escape_source_text(self):
        game = Game(14, '<img src="https://example.com">', "Action & co.", 2022, 96,
                    ("Action & co.", "RPG"), None, None)
        card = game_card(game, False)
        self.assertIn("&lt;img", card)
        self.assertIn("Action &amp; co.", card)
        self.assertNotIn("<img", card)
        ranked = ranking_table([game], "RPG", 12, False)
        self.assertIn('class="gl-rank">13</td>', ranked)
        self.assertIn("<td>RPG</td>", ranked)
        self.assertNotIn("Action &amp; co.", ranked)
        self.assertNotIn("<img", ranked)


if __name__ == "__main__":
    unittest.main()
