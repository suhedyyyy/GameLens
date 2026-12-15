"""Synthetic identity fixtures exercise grouping without erasing source records."""

import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from test_core import HEADER, write_csv
from gamelens.analysis import analyze_database
from gamelens.pipeline import prepare_data
from gamelens.repository import GameRepository
from gamelens.errors import DataQualityError
from gamelens.identity import image_appid


class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.raw = self.directory / "synthetic.csv"
        self.database = self.directory / "games.sqlite3"
        self.repository = GameRepository(self.database)

    def tearDown(self):
        self.temp.cleanup()

    def rows(self):
        image = "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1000/header.jpg"
        critic = "https://www.metacritic.com/game/pc/synthetic-example"
        return [["1000", "Synthetic Example", "Jan 1, 2020", "Action,Adventure", "Single-player", "95", "5", "1", image, critic],
                ["1001", "Synthetic Example", "Jan 1, 2020", "Action,Adventure", "Single-player", "95", "9", "2", image, critic]]

    def prepare(self, rows):
        write_csv(self.raw, rows, HEADER + ["Header image", "Metacritic url"])
        return prepare_data(self.raw, self.database, self.directory / "reports")

    def test_matching_source_identity_is_counted_once_and_full_genres_survive(self):
        report = self.prepare(self.rows())
        games = self.repository.search_games("Synthetic Example")
        self.assertEqual([g.appid for g in games], [1000])
        self.assertEqual(games[0].genres, ("Action", "Adventure"))
        self.assertEqual(games[0].positive, 5)
        result = self.repository.top_games(10)
        self.assertEqual((result.result_count, result.eligible_count), (1, 1))
        self.assertEqual(self.repository.top_games(10, genre="Adventure").result_count, 1)
        self.assertEqual(report["final"]["sqlite_game_count"], 2)
        self.assertEqual(report["catalog"]["unique_games"], 1)
        self.assertEqual(report["catalog"]["verified_aliases_excluded"], 1)
        self.assertEqual(analyze_database(self.repository)["metascore"]["observations"], 1)
        connection = sqlite3.connect(self.database)
        try:
            self.assertEqual(connection.execute("SELECT count(*) FROM games").fetchone()[0], 2)
            self.assertEqual(connection.execute("SELECT count(*) FROM game_genres").fetchone()[0], 4)
            evidence = json.loads(connection.execute("SELECT evidence_json FROM game_aliases").fetchone()[0])
            self.assertEqual((evidence["alias_appid"], evidence["canonical_appid"]), (1001, 1000))
        finally:
            connection.close()

    def test_identical_titles_with_independent_app_identity_remain_distinct(self):
        rows = self.rows()
        rows[1][8] = rows[1][8].replace("/1000/", "/1001/")
        report = self.prepare(rows)
        self.assertEqual(self.repository.top_games(10).eligible_count, 2)
        self.assertEqual(len(self.repository.search_games("Synthetic Example")), 2)
        self.assertEqual(report["identity_resolution"]["aliases"], [])

    def test_partial_or_conflicting_metadata_is_not_merged(self):
        for field, replacement in [(1, "Different game"), (2, "Feb 1, 2020"),
                                   (3, "RPG"), (5, "94"), (9, "https://www.metacritic.com/game/pc/another")]:
            with self.subTest(field=field):
                rows = self.rows(); rows[1][field] = replacement
                report = self.prepare(rows)
                self.assertEqual(report["catalog"]["unique_games"], 2)
                self.assertEqual(report["identity_resolution"]["aliases"], [])
                self.assertEqual(len(report["identity_resolution"]["unresolved_candidates"]), 1)

    def test_missing_canonical_app_does_not_remove_the_only_record(self):
        report = self.prepare(self.rows()[1:])
        self.assertEqual(report["catalog"]["unique_games"], 1)
        self.assertEqual(self.repository.search_games("Synthetic")[0].appid, 1001)

    def test_unscored_alias_is_searchable_but_not_ranked(self):
        rows = self.rows()
        for row in rows:
            row[5] = "0"
        report = self.prepare(rows)
        self.assertIsNone(self.repository.search_games("Synthetic")[0].metascore)
        self.assertEqual(self.repository.top_games(5).result_count, 0)
        self.assertEqual(report["catalog"]["games_without_metascore"], 1)

    def test_external_image_host_is_not_steam_identity_evidence(self):
        rows = self.rows()
        for row in rows:
            row[8] = row[8].replace("shared.akamai.steamstatic.com", "example.com")
        report = self.prepare(rows)
        self.assertEqual(report["catalog"]["unique_games"], 2)

    def test_malformed_optional_image_urls_do_not_reject_valid_games(self):
        rows = self.rows()
        rows[0][8] = "http://["
        rows[1][8] = "https://shared.akamai.steamstatic.com/steam/apps/" + "9" * 5000 + "/header.jpg"
        report = self.prepare(rows)
        self.assertEqual(report["catalog"]["unique_games"], 2)
        self.assertEqual(report["identity_resolution"]["aliases"], [])
        self.assertEqual(len(self.repository.search_games("Synthetic")), 2)
        self.assertIsNone(image_appid(rows[0][8]))
        self.assertIsNone(image_appid(rows[1][8]))

    def test_source_identity_cannot_override_a_reviewed_redirect(self):
        self.prepare(self.rows())
        before = self.database.read_bytes()
        image = "https://shared.akamai.steamstatic.com/steam/apps/700/header.jpg"
        rows = [[str(appid), "Conflicting identity fixture", "Jan 1, 2020", "Action,Adventure", "Single-player", "95", "1", "0", image, ""]
                for appid in [620, 659, 700]]
        with self.assertRaisesRegex(DataQualityError, "reviewed redirect"):
            self.prepare(rows)
        self.assertEqual(self.database.read_bytes(), before)

    def test_reviewed_redirect_cannot_target_an_excluded_alias(self):
        self.prepare(self.rows())
        before = self.database.read_bytes()
        image = "https://shared.akamai.steamstatic.com/steam/apps/700/header.jpg"
        rows = [[str(appid), "Conflicting identity fixture", "Jan 1, 2020", "Action,Adventure", "Single-player", "95", "1", "0", image, ""]
                for appid in [620, 659, 700]]
        rows[1][8] = image.replace("/700/", "/620/")
        with self.assertRaisesRegex(DataQualityError, "reviewed redirect"):
            self.prepare(rows)
        self.assertEqual(self.database.read_bytes(), before)

    def test_config_requires_both_ids_and_the_reviewed_dates_and_metadata(self):
        rows = [[appid, "Tom Clancy's Splinter Cell Conviction™", date, "Action", "Single-player",
                 "83", "5", "1", "", "https://www.metacritic.com/game/pc/synthetic-example"]
                for appid, date in [("33220", "Apr 27, 2010"), ("33229", "Apr 29, 2010")]]
        self.prepare(rows[1:])
        self.assertEqual(self.repository.top_games(1).games[0].appid, 33229)
        report = self.prepare(rows)
        evidence, = report["identity_resolution"]["aliases"]
        self.assertEqual(evidence["evidence_kind"], "reviewed_steam_config")
        self.assertEqual(self.repository.top_games(1).games[0].appid, 33220)
        before = self.database.read_bytes()
        for index, field, value in [(0, 2, "Apr 28, 2010"), (1, 2, "Apr 27, 2010"),
                                    (1, 1, "Another title"), (1, 3, "RPG"), (1, 5, "81"), (1, 9, "")]:
            with self.subTest(index=index, field=field):
                changed = [row.copy() for row in rows]
                changed[index][field] = value
                with self.assertRaises(DataQualityError):
                    self.prepare(changed)
                self.assertEqual(self.database.read_bytes(), before)

    def test_repeated_preparation_keeps_alias_counts_and_source_bytes(self):
        first = self.prepare(self.rows())
        raw = self.raw.read_bytes()
        second = prepare_data(self.raw, self.database, self.directory / "reports", chunk_size=1)
        self.assertEqual(first, second)
        self.assertEqual(raw, self.raw.read_bytes())
        self.assertEqual(self.repository.top_games(10).eligible_count, 1)


if __name__ == "__main__":
    unittest.main()
