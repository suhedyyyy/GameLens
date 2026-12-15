"""Controlled synthetic fixtures used only for automated testing."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.analysis import analyze_database, analyze_games
from gamelens.cleaning import clean_chunks, normalize_name, normalized_key, parse_genres, parse_integer, parse_release_year
from gamelens.database import open_readonly, read_audit
from gamelens.errors import DataQualityError, IngestionError
from gamelens.ingestion import inspect_csv, read_chunks
from gamelens.pipeline import prepare_data
from gamelens.quality_report import export_report
from gamelens.repository import GameRepository
from gamelens.schema import BAD_HEADER, resolve_schema
from gamelens.validation import validate_cleaned

HEADER = ["AppID", "Name", "Release date", "Genres", "Categories", "Metacritic score", "Positive", "Negative"]
ROWS = [
    ["10", "  Alpha,世界  ", "Feb 24, 2022", "Action,RPG", "Single-player,Steam Achievements", "94", "100", "1"],
    ["20", "Straße Quest", "Jan 1, 2015", "RPG,Adventure", "Single-player", "88", "20", "2"],
    ["30", "Unscored Story", "", "", "Single-player", "0", "0", "0"],
    ["40", "100%_Real", "2020-02-30", "Strategy", "Multi-player", "80", "50", "3"],
]


def write_csv(path: Path, rows=None, header=None) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.writer(target)
        writer.writerow(HEADER if header is None else header)
        writer.writerows(ROWS if rows is None else rows)


class CleaningTests(unittest.TestCase):
    def test_integer_columns_keep_exact_values_and_distinct_audit_reasons(self):
        values = [" +00094.00 ", "+0.0", "", "1.5", "９", str(2**53 + 1),
                  str(2**63 - 1), str(2**63), "0" * 5000 + "100", "9" * 5000]
        raw = pd.DataFrame({"appid": range(1, len(values) + 1), "name": "Test",
                            "genres": "", "release_date": "", "metascore": values, "positive": values})
        frame, metrics, rejected = clean_chunks([raw.astype("string")])
        self.assertEqual(frame.positive.tolist(), [parse_integer(v) for v in values])
        self.assertEqual(frame.metascore.tolist(), [parse_integer(v, 1, 100) for v in values])
        self.assertEqual(metrics["zero_metascore_markers"], 1)
        self.assertEqual(metrics["missing_metascores"], 1)
        self.assertEqual(metrics["invalid_metascores"], 6)
        self.assertEqual(metrics["missing_negative_counts"], len(values))
        self.assertFalse(rejected)
        validate_cleaned(frame)

    def test_rejections_follow_source_order_even_with_repeated_chunk_indices(self):
        raw = pd.DataFrame({"appid": ["3", "03", "+3.00", "bad", "4", "5"],
                            "name": ["", " First ", "Duplicate", "Feb 29, 2020", "Bad\x99", "Last"],
                            "genres": "RPG", "release_date": "", "metascore": "90"}, index=[0] * 6)
        frame, metrics, rejected = clean_chunks([raw.iloc[:2], raw.iloc[2:3], raw.iloc[3:]])
        self.assertEqual(frame.source_record.tolist(), [2, 6])
        self.assertEqual(frame.name.tolist(), ["First", "Last"])
        self.assertEqual([r["source_record"] for r in rejected], [1, 3, 4, 5])
        self.assertEqual(rejected[1]["raw_appid"], "+3.00")
        self.assertEqual(rejected[2]["reasons"], ["invalid_appid", "date_like_title_possible_column_shift"])
        self.assertEqual(metrics["duplicate_identifier_excess_records"], 2)
        self.assertEqual(metrics["duplicate_records_removed"], 1)

    def test_distinct_calendar_and_genre_lookups_preserve_order_and_unicode(self):
        dates = ["Feb 29, 2020", "Feb 29, 2019", "2020-02-29", "TBA", "Feb 29, 2020"]
        genres = ["[\"ＲＰＧ\", \"rpg\", \"Action\"]", "Adventure, RPG", "", "N/A", "Adventure, RPG"]
        raw = pd.DataFrame({"appid": ["1", "2", "3", "4", "5"], "name": "  Straße™  ",
                            "genres": genres, "release_date": dates, "metascore": "0"})
        frame, metrics, _ = clean_chunks([raw])
        self.assertEqual(frame.release_year.tolist(), [2020, None, 2020, None, 2020])
        self.assertEqual(frame.genres.tolist(), [parse_genres(g) for g in genres])
        self.assertEqual(frame.genre_key.tolist(), ["rpg", "adventure", None, None, "adventure"])
        self.assertEqual(frame.search_name.tolist(), ["strassetm"] * 5)
        self.assertEqual((metrics["missing_release_dates"], metrics["invalid_release_dates"]), (1, 1))
        validate_cleaned(frame)

    def test_validation_rejects_coercible_values_and_inconsistent_genres(self):
        raw = pd.DataFrame({"appid": ["1", "2"], "name": "Game", "genres": "RPG,Action",
                            "release_date": "", "metascore": "1"})
        frame, _, _ = clean_chunks([raw])
        for field, value in [("appid", True), ("appid", 2**63), ("release_year", 2020.0),
                             ("metascore", True), ("positive", -1), ("negative", "0"),
                             ("genres", ("RPG", "Single-player")), ("genres", ("RPG", "")),
                             ("primary_genre", "Action"), ("genre_key", "action"), ("search_name", "bad")]:
            with self.subTest(field=field, value=value), self.assertRaises(DataQualityError):
                changed = frame.copy()
                changed.at[1, field] = value
                validate_cleaned(changed)

    def test_empty_chunks_preserve_the_empty_cleaning_contract(self):
        frame, counts, rejected = clean_chunks([pd.DataFrame()])
        self.assertTrue(frame.empty)
        self.assertEqual(sum(counts.values()), 0)
        self.assertFalse(rejected)
        with self.assertRaisesRegex(DataQualityError, "No valid game records"):
            validate_cleaned(frame)

    def test_grouped_statistics_preserve_null_groups_quartiles_and_json_types(self):
        frame = pd.DataFrame({"appid": range(6), "primary_genre": ["RPG"] * 4 + [None, "Other"],
                              "metascore": pd.array([50, 70, None, 95, None, 100], dtype="Int64"),
                              "release_year": pd.array([2020, 2020, None, 2021, None, 2022], dtype="Int64")})
        summary = analyze_games(frame)
        groups = {g["primary_genre"]: g for g in summary["by_primary_genre"]}
        self.assertEqual(groups[None]["observations"], 0)
        self.assertIsNone(groups[None]["mean"])
        self.assertIsNone(groups["Other"]["sample_std"])
        self.assertEqual((groups["RPG"]["q25"], groups["RPG"]["q75"]), (60, 82.5))
        self.assertEqual(groups["RPG"]["games_without_metascore"], 1)
        self.assertEqual(summary["by_release_year"][-1],
                         {"release_year": None, "game_count": 2, "scored_games": 0})
        self.assertIs(type(summary["by_release_year"][0]["release_year"]), int)
        json.dumps(summary, allow_nan=False)

    def test_oversized_integer_is_invalid_without_conversion_exception(self):
        self.assertIsNone(parse_integer("9" * 5000))
        self.assertEqual(parse_integer("0" * 5000 + "94"), 94)
        self.assertIsNone(parse_integer(str(2**63)))

    def test_name_normalization_preserves_unicode_and_punctuation(self):
        self.assertEqual(normalize_name("  Écho: 世界™!  "), "Écho: 世界™!")

    def test_valid_and_missing_dates(self):
        for value, expected in [("Feb 24, 2022", 2022), ("2020-02-29", 2020),
                                ("January 1, 2001", 2001), ("", None), ("TBA", None),
                                ("2020-02-30", None), ("Feb 29, 2021", None),
                                ("02/03/2020", None), ("2020", None), ("Jan 1, 2200", None)]:
            with self.subTest(value=value):
                self.assertEqual(parse_release_year(value), expected)

    def test_integer_parsing_and_limits(self):
        for value, expected in [("94.0", 94), ("0", 0), ("", None), ("1.5", None),
                                ("-1", None), ("NaN", None), (str(2**63), None)]:
            with self.subTest(value=value):
                self.assertEqual(parse_integer(value), expected)

    def test_genres_derive_first_valid_without_changing_order(self):
        self.assertEqual(parse_genres(" , RPG , Adventure, RPG "), ("RPG", "Adventure"))

    def test_genre_serialized_lists(self):
        self.assertEqual(parse_genres('["RPG", "Action"]'), ("RPG", "Action"))
        self.assertEqual(parse_genres("['RPG', 'Strategy']"), ("RPG", "Strategy"))
        self.assertEqual(parse_genres("[]"), ())

    def test_category_contamination_fails_closed(self):
        for value in ["Single-player", "RPG,Steam Achievements", "Full controller support"]:
            with self.subTest(value=value), self.assertRaises(DataQualityError):
                parse_genres(value)

    def test_malformed_genre_serialization(self):
        for value in ['["RPG"', "[42]", "[{}]"]:
            with self.subTest(value=value), self.assertRaises(DataQualityError):
                parse_genres(value)

    def test_missing_and_invalid_metascores_remain_searchable_records(self):
        rows = []
        for i, score in enumerate(["", "0", "-1", "101", "abc", "90.5", "NA", "100", "1"], 1):
            rows.append({"appid": str(i), "name": f"Fixture {i}", "release_date": "", "genres": "RPG",
                         "categories": "Single-player", "metascore": score})
        frame, metrics, rejected = clean_chunks([pd.DataFrame(rows)])
        self.assertEqual(len(frame), 9)
        self.assertEqual(frame.metascore.tolist(), [None] * 7 + [100, 1])
        self.assertEqual(metrics["invalid_metascores"], 4)
        self.assertEqual(metrics["zero_metascore_markers"], 1)
        self.assertEqual(metrics["missing_metascores"], 2)
        self.assertEqual(rejected, [])


class IngestionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "fixture.csv"

    def tearDown(self):
        self.temp.cleanup()

    def test_correct_mapping_quoted_comma_unicode_and_literal_na_title(self):
        rows = [*ROWS, ["50", "NA", "Jan 1, 2020", "RPG", "Single-player", "90", "1", "0"]]
        write_csv(self.path, rows)
        source = inspect_csv(self.path)
        frame = pd.concat(read_chunks(source, 2), ignore_index=True)
        self.assertEqual(frame.iloc[0]["name"], "  Alpha,世界  ")
        self.assertEqual(frame.iloc[0]["genres"], "Action,RPG")
        self.assertEqual(frame.iloc[0]["metascore"], "94")
        self.assertEqual(frame.iloc[-1]["name"], "NA")
        self.assertEqual(source.record_count, 5)

    def test_nul_fields_are_rejected_before_pandas_without_replacing_database(self):
        database = self.path.with_name("existing.sqlite3")
        reports = self.path.parent / "reports"
        write_csv(self.path)
        prepare_data(self.path, database, reports)
        previous = database.read_bytes()
        for field, value in (("Name", "Blocked\x00suffix"), ("Metacritic score", "95\x00invalid")):
            with self.subTest(field=field):
                first, broken = list(ROWS[0]), list(ROWS[1])
                first[1] = "Valid multiline\ntitle"
                broken[HEADER.index(field)] = value
                write_csv(self.path, [first, broken])
                raw_bytes = self.path.read_bytes()
                with (patch("gamelens.ingestion.pd.read_csv") as pandas_reader,
                      self.assertRaisesRegex(IngestionError, rf"record 2, ending at physical line 4: column '{field}'.*NUL")):
                    prepare_data(self.path, database, reports)
                pandas_reader.assert_not_called()
                self.assertEqual(self.path.read_bytes(), raw_bytes)
                self.assertEqual(database.read_bytes(), previous)

    def test_nul_in_header_is_rejected_with_its_location(self):
        header = list(HEADER)
        header[1] = "Name\x00suffix"
        write_csv(self.path, header=header)
        with self.assertRaisesRegex(IngestionError, "header, ending at physical line 1: contains a NUL"):
            inspect_csv(self.path)

    def test_exact_upstream_column_shift_regression(self):
        effective, _, _ = resolve_schema(BAD_HEADER)
        values = dict(zip(HEADER, ROWS[0]))
        values.update({"Discount": "65", "DLC count": "0"})
        write_csv(self.path, [[values.get(c, "") for c in effective]], BAD_HEADER)
        source = inspect_csv(self.path)
        row = next(read_chunks(source)).iloc[0]
        self.assertEqual(row["appid"], "10")
        self.assertEqual(row["name"], "  Alpha,世界  ")
        self.assertEqual(row["release_date"], "Feb 24, 2022")
        self.assertEqual(row["metascore"], "94")
        self.assertEqual(row["genres"], "Action,RPG")
        self.assertEqual(row["positive"], "100")
        self.assertEqual(len(source.header), 39)
        self.assertEqual(len(source.effective_header), 40)
        self.assertEqual(len(source.repairs), 1)

    def test_known_bad_header_without_40_fields_is_rejected(self):
        write_csv(self.path, [["x"] * 39], BAD_HEADER)
        with self.assertRaisesRegex(IngestionError, "expected 40 fields, found 39"):
            inspect_csv(self.path)

    def test_short_long_and_blank_records_rejected(self):
        for row in [ROWS[0][:-1], ROWS[0] + ["extra"], []]:
            with self.subTest(width=len(row)):
                write_csv(self.path, [row])
                with self.assertRaises(IngestionError):
                    inspect_csv(self.path)

    def test_implicit_index_hazard_rejected(self):
        write_csv(self.path, [["unexpected-index", *ROWS[0]]])
        with self.assertRaisesRegex(IngestionError, "column shift"):
            inspect_csv(self.path)

    def test_semicolon_delimiter_rejected(self):
        self.path.write_text(";".join(HEADER) + "\n" + ";".join(ROWS[0]), encoding="utf-8")
        with self.assertRaisesRegex(IngestionError, "Required source column"):
            inspect_csv(self.path)

    def test_malformed_quoting_rejected(self):
        self.path.write_text(",".join(HEADER) + '\n10,"unclosed', encoding="utf-8")
        with self.assertRaisesRegex(IngestionError, "CSV"):
            inspect_csv(self.path)

    def test_duplicate_and_ambiguous_headers_rejected(self):
        for header in [HEADER + ["Name"], HEADER + ["name"], HEADER[1:], [""] + HEADER]:
            with self.subTest(header=header), self.assertRaises(IngestionError):
                resolve_schema(header)

    def test_canonical_export_schema_aliases(self):
        header = ["appID", "name", "release_date", "genres", "categories", "metacritic_score"]
        write_csv(self.path, [ROWS[0][:6]], header)
        source = inspect_csv(self.path)
        self.assertEqual(source.mapping["appid"], "appID")
        self.assertEqual(source.mapping["metascore"], "metacritic_score")

    def test_long_quoted_multiline_unused_field(self):
        write_csv(self.path, [ROWS[0] + ["a\n,b" * 60000]], HEADER + ["About the game"])
        source = inspect_csv(self.path)
        self.assertEqual(source.record_count, 1)
        self.assertNotIn("About the game", next(read_chunks(source)).columns)

    def test_missing_source_and_empty_csv(self):
        with self.assertRaises(FileNotFoundError):
            inspect_csv(self.path)
        for text in ["", ",".join(HEADER) + "\n"]:
            self.path.write_text(text, encoding="utf-8")
            with self.assertRaises(IngestionError):
                inspect_csv(self.path)

    def test_invalid_chunk_sizes(self):
        write_csv(self.path)
        source = inspect_csv(self.path)
        for value in [0, -1, True, 1.5]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                list(read_chunks(source, value))


class PreparedTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.raw = self.directory / "fixture.csv"
        self.db = self.directory / "games.sqlite3"
        self.reports = self.directory / "reports"
        write_csv(self.raw)
        self.audit = prepare_data(self.raw, self.db, self.reports, chunk_size=2)
        self.repository = GameRepository(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_genres_and_categories_are_distinct(self):
        game = self.repository.search_games("Alpha")[0]
        self.assertEqual(game.primary_genre, "Action")
        self.assertEqual(game.genres, ("Action", "RPG"))
        self.assertNotIn("Single-player", self.repository.list_genres())

    def test_case_insensitive_partial_unicode_search(self):
        self.assertEqual(self.repository.search_games("STRASSE")[0].appid, 20)
        self.assertEqual(self.repository.search_games("世界")[0].name, "Alpha,世界")
        self.assertEqual(self.repository.search_games("aLpHa")[0].appid, 10)

    def test_empty_and_nonexistent_searches(self):
        for query in ["", "   ", "not-in-this-fixture"]:
            self.assertEqual(self.repository.search_games(query), [])

    def test_nul_search_is_rejected_instead_of_matching_the_entire_catalog(self):
        for query in ["\x00not-a-game", "Alpha\x00suffix", "\x00"]:
            with self.subTest(query=query), self.assertRaisesRegex(ValueError, "NUL"):
                self.repository.search_games(query)

    def test_oversized_numeric_fields_are_audited_without_aborting_preparation(self):
        rows = [list(row) for row in ROWS]
        rows[0][5] = "9" * 5000
        rows[0][6] = "9" * 5000
        rows.append(["9" * 5000, "Invalid ID fixture", "", "", "", "0", "0", "0"])
        write_csv(self.raw, rows)
        audit = prepare_data(self.raw, self.db, self.reports)
        self.assertEqual(audit["dispositions"]["invalid_records_removed"], 1)
        self.assertEqual(audit["raw"]["semantic_counts"]["invalid_metascores"], 1)
        self.assertEqual(audit["raw"]["semantic_counts"]["invalid_positive_counts"], 1)
        game = self.repository.search_games("Alpha")[0]
        self.assertIsNone(game.metascore)
        self.assertIsNone(game.positive)
        self.assertEqual(audit["final"]["sqlite_game_count"], 4)

    def test_nullable_review_counts_preserve_large_sqlite_integer_precision(self):
        rows = [list(row) for row in ROWS]
        rows[0][6:8] = [str(2**53 + 1), str(2**63 - 1)]
        rows[1][6:8] = ["", ""]
        write_csv(self.raw, rows)
        prepare_data(self.raw, self.db, self.reports)
        frame = self.repository.analytical_frame()
        row = frame.loc[frame.appid == 10].iloc[0]
        self.assertEqual(int(row.positive), 2**53 + 1)
        self.assertEqual(int(row.negative), 2**63 - 1)
        self.assertTrue(pd.isna(frame.loc[frame.appid == 20, "positive"].iloc[0]))
        self.assertEqual(self.repository.search_games("Alpha")[0].positive, int(row.positive))

    def test_search_literal_wildcards_and_sql_injection(self):
        self.assertEqual([g.appid for g in self.repository.search_games("%_")], [40])
        self.assertEqual(self.repository.search_games("' OR 1=1 --"), [])
        self.assertEqual(len(self.repository.analytical_frame()), 4)

    def test_unscored_game_remains_searchable(self):
        self.assertIsNone(self.repository.search_games("Unscored")[0].metascore)
        self.assertNotIn(30, [g.appid for g in self.repository.top_games(100).games])

    def test_top_n_fewer_results_reports_accurate_counts(self):
        result = self.repository.top_games(50)
        self.assertEqual((result.requested_n, result.result_count, result.eligible_count), (50, 3, 3))

    def test_top_n_complete_genre_list_and_year(self):
        self.assertEqual([g.appid for g in self.repository.top_games(5, genre="rpg").games], [10, 20])
        self.assertEqual([g.appid for g in self.repository.top_games(5, since_year=2020).games], [10])
        self.assertEqual([g.appid for g in self.repository.top_games(5, "RPG", 2020).games], [10])
        self.assertEqual(self.repository.search_games("Alpha")[0].primary_genre, "Action")

    def test_invalid_n_and_search_limits(self):
        for value in [0, -1, 1.5, "5", True, None, 2**63]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.repository.top_games(value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.repository.search_games("Alpha", value)

    def test_full_genre_matching_is_exact_case_insensitive_and_unique(self):
        rows = [*ROWS,
                ["50", "Unrelated genre fixture", "Jan 1, 2022", "RPG Tools", "Single-player", "100", "0", "0"],
                ["60", "Secondary lowercase genre", "Jan 1, 2021", "Adventure,rpg,RPG", "Single-player", "90", "0", "0"]]
        write_csv(self.raw, rows)
        prepare_data(self.raw, self.db, self.reports)
        result = self.repository.top_games(50, genre=" rPg ")
        self.assertEqual([g.appid for g in result.games], [10, 60, 20])
        self.assertEqual((result.result_count, result.eligible_count, result.genre), (3, 3, "RPG"))
        self.assertEqual(len({g.appid for g in result.games}), 3)
        self.assertNotIn(50, [g.appid for g in result.games])
        self.assertEqual([g.appid for g in self.repository.top_games(5, genre="RPG Tools").games], [50])
        self.assertEqual(analyze_database(self.repository, genre="RPG")["games_with_metascore"], 3)
        with self.assertRaises(ValueError):
            self.repository.top_games(5, genre="RP")

    def test_invalid_filter_inputs(self):
        for value in ["Unknown", "", "  ", 3, "' OR 1=1"]:
            with self.subTest(genre=value), self.assertRaises(ValueError):
                self.repository.top_games(5, value)
        for value in [0, -1, 1899, 2101, 2015.5, "2015", True]:
            with self.subTest(year=value), self.assertRaises(ValueError):
                self.repository.top_games(5, since_year=value)
        with self.assertRaises(ValueError):
            self.repository.search_games(None)

    def test_pandas_statistics_and_observation_counts(self):
        stats = analyze_database(self.repository)
        self.assertEqual(stats["total_unique_games"], 4)
        self.assertEqual(stats["games_with_metascore"], 3)
        self.assertEqual(stats["games_without_metascore"], 1)
        self.assertAlmostEqual(stats["metascore"]["mean"], (94 + 88 + 80) / 3)
        self.assertEqual(stats["metascore"]["median"], 88)
        self.assertAlmostEqual(stats["metascore"]["sample_std"], math.sqrt(148 / 3))
        self.assertEqual(sum(g["game_count"] for g in stats["by_primary_genre"]), 4)
        self.assertEqual(sum(g["game_count"] for g in stats["by_release_year"]), 4)
        self.assertEqual(next(g for g in stats["by_primary_genre"] if g["primary_genre"] is None)["observations"], 0)
        self.assertEqual(next(g for g in stats["by_release_year"] if g["release_year"] is None)["game_count"], 2)

    def test_empty_small_and_unscored_statistical_samples(self):
        empty = analyze_database(self.repository, since_year=2100)
        self.assertEqual(empty["total_unique_games"], 0)
        self.assertIsNone(empty["metascore"]["mean"])
        self.assertIsNone(empty["metascore"]["sample_std"])
        small = analyze_database(self.repository, "Strategy")
        self.assertEqual(small["metascore"]["observations"], 1)
        self.assertIsNone(small["metascore"]["sample_std"])
        frame = self.repository.analytical_frame().query("appid == 30")
        self.assertIsNone(analyze_games(frame)["metascore"]["median"])
        json.dumps(empty, allow_nan=False)

    def test_analysis_rejects_unclean_input(self):
        frame = self.repository.analytical_frame()
        with self.assertRaises(ValueError):
            analyze_games(pd.concat([frame, frame]))
        frame.loc[0, "metascore"] = 101
        with self.assertRaises(ValueError):
            analyze_games(frame)

    def test_sqlite_integrity_constraints_and_indexes(self):
        connection = sqlite3.connect(self.db)
        try:
            self.assertEqual(connection.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(connection.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertGreaterEqual(len(connection.execute("PRAGMA index_list(games)").fetchall()), 4)
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("UPDATE games SET metascore=101 WHERE appid=10")
            connection.rollback()
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute("UPDATE games SET appid=20 WHERE appid=10")
        finally:
            connection.close()

    def test_database_service_is_readonly(self):
        connection = open_readonly(self.db)
        try:
            with self.assertRaises(sqlite3.OperationalError):
                connection.execute("DELETE FROM games")
        finally:
            connection.close()

    def test_sqlite_rejects_fractional_score_year_and_review_count(self):
        connection = sqlite3.connect(self.db)
        try:
            for field, value in [("metascore", 88.5), ("release_year", 2020.5), ("positive", 1.5)]:
                with self.subTest(field=field), self.assertRaises(sqlite3.IntegrityError):
                    connection.execute(f"UPDATE games SET {field}=? WHERE appid=10", (value,))
                connection.rollback()
        finally:
            connection.close()

    def test_duplicate_resolution_first_valid_record_across_chunks(self):
        rows = [["50", "", "", "", "", "0", "0", "0"], *ROWS,
                ["10", "Later duplicate", "", "Strategy", "", "100", "0", "0"],
                ["50", "First valid title", "", "RPG", "", "80", "0", "0"]]
        write_csv(self.raw, rows)
        audit = prepare_data(self.raw, self.db, self.reports, 1)
        self.assertEqual(self.repository.search_games("Alpha")[0].appid, 10)
        self.assertEqual(self.repository.search_games("Later duplicate"), [])
        self.assertEqual(self.repository.search_games("First valid")[0].appid, 50)
        self.assertEqual(audit["raw"]["semantic_counts"]["duplicate_identifier_groups"], 2)
        self.assertEqual(audit["dispositions"]["invalid_records_removed"], 1)
        self.assertEqual(audit["dispositions"]["duplicate_records_removed"], 1)
        self.assertEqual(audit["final"]["unique_games"], 5)

    def test_invalid_titles_identifiers_and_dates_audited(self):
        rows = [*ROWS, ["bad", "Bad ID", "", "", "", "0", "0", "0"],
                ["51", "Feb 24, 2022", "Jan 1, 2000", "RPG", "", "70", "0", "0"],
                ["52", "Hidden\u0099", "", "", "", "0", "0", "0"]]
        write_csv(self.raw, rows)
        audit = prepare_data(self.raw, self.db, self.reports)
        self.assertEqual(audit["dispositions"]["invalid_records_removed"], 3)
        self.assertEqual(len(audit["rejected_records"]), 3)
        self.assertEqual(audit["raw"]["semantic_counts"]["invalid_release_dates"], 1)
        self.assertIsNone(self.repository.search_games("100%")[0].release_year)

    def test_report_accuracy_and_embedded_audit_agreement(self):
        audit = json.loads((self.reports / "data_quality.json").read_text(encoding="utf-8"))
        self.assertEqual(audit, read_audit(self.db))
        self.assertEqual(audit["raw"]["record_count"], 4)
        self.assertEqual(audit["raw"]["records_inspected"], 4)
        self.assertEqual(audit["raw"]["missing_value_counts"]["Name"], 0)
        self.assertEqual(audit["final"]["games_with_metascore"], 3)
        self.assertEqual(audit["final"]["sqlite_game_count"], 4)
        self.assertEqual(audit["dispositions"]["retained_with_missing_metascore"], 1)
        self.assertEqual(len(audit["steps"]), 9)
        self.assertIn("Genre processing", (self.reports / "data_quality.md").read_text(encoding="utf-8"))

    def test_repeatable_preparation_preserves_source_and_results(self):
        original = self.raw.read_bytes()
        games = self.repository.top_games(100)
        audit = prepare_data(self.raw, self.db, self.reports, chunk_size=1)
        self.assertEqual(self.raw.read_bytes(), original)
        self.assertEqual(self.repository.top_games(100), games)
        self.assertEqual(audit, self.audit)

    def test_malformed_input_preserves_valid_database_and_report(self):
        previous = self.db.read_bytes()
        previous_report = (self.reports / "data_quality.json").read_bytes()
        write_csv(self.raw, [ROWS[0] + ["extra"]])
        with self.assertRaises(IngestionError):
            prepare_data(self.raw, self.db, self.reports)
        self.assertEqual(self.db.read_bytes(), previous)
        self.assertEqual((self.reports / "data_quality.json").read_bytes(), previous_report)

    def test_semantic_genre_corruption_preserves_database(self):
        previous = self.db.read_bytes()
        bad = list(ROWS[0]); bad[3] = "Single-player"
        write_csv(self.raw, [bad])
        with self.assertRaises(DataQualityError):
            prepare_data(self.raw, self.db, self.reports)
        self.assertEqual(self.db.read_bytes(), previous)

    def test_all_invalid_input_cannot_replace_database(self):
        previous = self.db.read_bytes()
        write_csv(self.raw, [["0", "", "", "", "", "0", "0", "0"]])
        with self.assertRaises(DataQualityError):
            prepare_data(self.raw, self.db, self.reports)
        self.assertEqual(self.db.read_bytes(), previous)

    def test_changed_input_detected_before_publication(self):
        previous = self.db.read_bytes()
        with patch("gamelens.pipeline.sha256_file", return_value="changed"), self.assertRaises(DataQualityError):
            prepare_data(self.raw, self.db, self.reports)
        self.assertEqual(self.db.read_bytes(), previous)

    def test_storage_failure_cannot_replace_database(self):
        previous = self.db.read_bytes()
        with patch("gamelens.pipeline.build_database", side_effect=sqlite3.OperationalError("test storage failure")):
            with self.assertRaises(sqlite3.OperationalError):
                prepare_data(self.raw, self.db, self.reports)
        self.assertEqual(self.db.read_bytes(), previous)

    def test_output_cannot_overwrite_raw_source(self):
        previous = self.raw.read_bytes()
        with self.assertRaises(ValueError):
            prepare_data(self.raw, self.raw, self.reports)
        self.assertEqual(self.raw.read_bytes(), previous)

    def test_export_embedded_audit(self):
        recovered = self.directory / "recovered"
        export_report(read_audit(self.db), recovered)
        self.assertEqual(json.loads((recovered / "data_quality.json").read_text(encoding="utf-8")), read_audit(self.db))

    def test_missing_database_does_not_create_empty_file(self):
        missing = self.directory / "missing.sqlite3"
        with self.assertRaises(FileNotFoundError):
            GameRepository(missing).top_games(5)
        self.assertFalse(missing.exists())


class DynamicRankingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp.name)
        self.raw = self.directory / "ranking_fixture.csv"
        self.db = self.directory / "games.sqlite3"
        rows = [[str(i), f"Game {i:03}", f"Jan 1, {2010 + i % 16}",
                 "RPG" if i % 2 == 0 else "Strategy", "Single-player", str(100 - i // 2), "0", "0"]
                for i in range(1, 81)]
        # Same normalized title and score: AppID breaks the final tie.
        rows += [["101", "Game 001", "Jan 1, 2020", "RPG", "Single-player", "100", "0", "0"]]
        write_csv(self.raw, rows)
        prepare_data(self.raw, self.db, self.directory / "reports", 7)
        self.repository = GameRepository(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_top_5_without_genre(self):
        result = self.repository.top_games(5)
        self.assertEqual(result.result_count, 5)
        self.assertEqual(result.eligible_count, 81)
        self.assertGreater(len({g.primary_genre for g in result.games}), 1)

    def test_top_50_without_genre(self):
        self.assertEqual(self.repository.top_games(50).result_count, 50)

    def test_dynamic_sizes_include_100_and_other_values(self):
        for n in [1, 7, 10, 50, 100]:
            with self.subTest(n=n):
                self.assertEqual(self.repository.top_games(n).result_count, min(n, 81))

    def test_deterministic_score_title_appid_ties(self):
        result = self.repository.top_games(5)
        self.assertEqual([g.appid for g in result.games[:2]], [1, 101])
        self.assertEqual(result, self.repository.top_games(5))

    def test_exact_search_precedes_prefix_then_substring(self):
        self.assertEqual([g.appid for g in self.repository.search_games("Game 001")], [1, 101])
        self.assertEqual(len(self.repository.search_games("Game", limit=3)), 3)

    def test_genre_year_and_filtered_statistics(self):
        result = self.repository.top_games(50, "RPG", 2015)
        self.assertTrue(all("RPG" in g.genres and g.release_year >= 2015 for g in result.games))
        stats = analyze_database(self.repository, "RPG", 2015)
        self.assertEqual(stats["games_with_metascore"], result.eligible_count)


if __name__ == "__main__":
    unittest.main()
