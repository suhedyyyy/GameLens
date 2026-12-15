"""Exercise the actual terminal scripts against isolated synthetic test data."""

from contextlib import redirect_stderr
import io
import os
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_core import PROJECT, write_csv
from gamelens.pipeline import prepare_data
from gamelens.cli import display_width, game_table
from gamelens.charts_cli import open_output_folder
from gamelens.cli_parser import GuidedArgumentParser
from gamelens.repository import GameRepository


class TerminalQueryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.directory = Path(cls.temp.name)
        cls.database = cls.directory / "test.sqlite3"
        raw = cls.directory / "synthetic.csv"
        write_csv(raw)
        prepare_data(raw, cls.database, cls.directory / "reports")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def run_script(self, name, *args):
        return self.run_entry(PROJECT / "scripts" / name, *args)

    def run_entry(self, entry, *args, encoding="utf-8", database=None):
        return subprocess.run([sys.executable, str(entry), *args,
                               "--database", str(database or self.database)], cwd=self.directory,
                              capture_output=True, text=True, encoding=encoding, timeout=30,
                              env={**os.environ, "PYTHONIOENCODING": encoding})

    def test_main_guide_runs_without_site_packages_or_a_database(self):
        result = subprocess.run([sys.executable, "-S", str(PROJECT / "main.py")],
                                cwd=self.directory, capture_output=True, text=True, encoding="utf-8", timeout=10,
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Phase", result.stdout)
        for command in ("charts", "top -n 10", "search", "--limit 1"):
            self.assertIn(f"{command}", result.stdout)

    def test_main_search_and_rankings_match_existing_scripts(self):
        for command, script, options, legacy_options in (
            ("search", "search_games.py", ["Alpha", "--limit", "1"], ["Alpha", "--limit", "1"]),
            ("top", "top_games.py", ["-n", "2", "-g", "RPG", "-y", "2015"],
             ["--n", "2", "--genre", "RPG", "--since-year", "2015"]),
        ):
            with self.subTest(command=command):
                current = self.run_entry(PROJECT / "main.py", command, *options)
                legacy = self.run_script(script, *legacy_options)
                self.assertEqual(current.returncode, 0, current.stderr)
                self.assertEqual(legacy.returncode, 0, legacy.stderr)
                self.assertEqual(current.stdout, legacy.stdout)

    def test_redirected_search_and_ranking_output_preserves_supported_characters(self):
        for entry, args in (
            (PROJECT / "main.py", ("search", "世界", "--limit", "1")),
            (PROJECT / "scripts" / "search_games.py", ("世界", "--limit", "1")),
            (PROJECT / "main.py", ("top", "-n", "3")),
            (PROJECT / "scripts" / "top_games.py", ("--n", "3")),
        ):
            for encoding, title in (("utf-8", "Alpha,世界"), ("ascii", r"Alpha,\u4e16\u754c")):
                with self.subTest(entry=entry.name, args=args, encoding=encoding):
                    result = self.run_entry(entry, *args, encoding=encoding)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(title, result.stdout)
                    lines = result.stdout.splitlines()
                    header = next(line for line in lines if line.startswith("Game Name"))
                    row = next(line for line in lines if line.startswith(title))
                    self.assertEqual(display_width(header.split("|")[0]), display_width(row.split("|")[0]))

    def test_guides_support_redirected_ascii(self):
        for entry, args in ((PROJECT / "main.py", ()), (PROJECT / "scripts" / "help.py", ("--help",))):
            with self.subTest(entry=entry.name):
                result = subprocess.run([sys.executable, "-S", str(entry), *args], cwd=self.directory,
                                        capture_output=True, text=True, encoding="ascii", timeout=10,
                                        env={**os.environ, "PYTHONIOENCODING": "ascii"})
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(r"GameLens \u2014 Command Guide", result.stdout)

    def test_audit_and_smoke_exports_handle_unicode_output_paths(self):
        report_dir = self.directory / "denetim-ş"
        audit = self.run_entry(PROJECT / "scripts/export_audit.py", "--reports", str(report_dir), encoding="ascii")
        self.assertEqual(audit.returncode, 0, audit.stderr)
        self.assertIn(r"denetim-\u015f", audit.stdout)
        self.assertTrue((report_dir / "data_quality.md").is_file())

        evidence = self.directory / "kanıt.json"
        smoke = self.run_entry(PROJECT / "scripts/smoke_test.py", "--output", str(evidence), encoding="ascii")
        self.assertEqual(smoke.returncode, 0, smoke.stderr)
        self.assertIn(r"kan\u0131t.json", smoke.stdout)
        self.assertEqual(json.loads(evidence.read_text(encoding="utf-8"))["sqlite_integrity"], "ok")

    def test_audit_export_reports_missing_database_without_traceback(self):
        report_dir = self.directory / "missing-audit"
        result = self.run_entry(PROJECT / "scripts/export_audit.py", "--reports", str(report_dir),
                                database=self.directory / "missing.sqlite3")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Prepared SQLite database not found", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(report_dir.exists())

    def test_smoke_export_cannot_overwrite_its_input_database(self):
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / "copy.sqlite3"
            original = self.database.read_bytes()
            copy.write_bytes(original)
            result = self.run_entry(PROJECT / "scripts/smoke_test.py", "--output", str(copy), database=copy)
            self.assertEqual(result.returncode, 1)
            self.assertIn("Choose an output path distinct from the input database", result.stderr)
            self.assertEqual(copy.read_bytes(), original)

    def test_argparse_errors_preserve_exit_code_on_strict_ascii_stderr(self):
        buffer = io.BytesIO()
        with io.TextIOWrapper(buffer, encoding="ascii", errors="strict") as stream:
            with redirect_stderr(stream), self.assertRaises(SystemExit) as caught:
                GuidedArgumentParser(prog="gamelens").parse_args(["--Café"])
            stream.flush()
            message = buffer.getvalue().decode("ascii")
            self.assertEqual(stream.errors, "strict")
        self.assertEqual(caught.exception.code, 2)
        self.assertIn(r"--Caf\xe9", message)
        self.assertIn("--help", message)
        self.assertNotIn("Traceback", message)

    def test_main_short_options_produce_filtered_chart_files_and_insights(self):
        folder = self.directory / "chart results"
        current = self.run_entry(PROJECT / "main.py", "charts", "-n", "30", "-g", "RPG", "-y", "2020",
                                 "--as-of", "2026-12-09", "--output-dir", folder.name)
        self.assertEqual(current.returncode, 0, current.stderr)
        self.assertIn(f"Output folder: {folder.resolve()}", current.stdout)
        self.assertIn("Generated 4 charts.", current.stdout)
        self.assertIn("RPG | Released since: 2020 | Top 30", current.stdout)
        pngs = {p.name for p in folder.glob("*.png")}
        self.assertEqual(pngs, {"top_rated_games.png", "genre_comparison.png",
                                "release_year_trends.png", "metascore_distribution.png"})
        for name in pngs:
            self.assertIn(name, current.stdout)
            self.assertEqual((folder / name).read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        insights = json.loads((folder / "insights.json").read_text(encoding="utf-8"))
        ranked = insights["top_games"]["games"]
        self.assertEqual([(g["appid"], g["primary_genre"], g["metascore"]) for g in ranked], [(10, "Action", 94)])
        self.assertEqual(insights["distribution"]["statistics"]["observations"], 1)
        self.assertEqual(insights["release_years"]["counts"][0]["release_year"], 2022)
        self.assertTrue((folder / "insights.md").is_file())

    def test_main_incomplete_short_genre_option_gives_recovery_command(self):
        result = self.run_entry(PROJECT / "main.py", "charts", "-g")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--genre requires a genre name", result.stderr)
        self.assertIn("python main.py charts --help", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_open_requests_only_the_output_directory_and_handles_failure(self):
        with patch("gamelens.charts_cli.os.startfile", create=True) as startfile:
            self.assertTrue(open_output_folder(self.directory))
            startfile.assert_called_once_with(str(self.directory))
            startfile.side_effect = OSError
            self.assertFalse(open_output_folder(self.directory))
        with patch("gamelens.charts_cli.os.startfile", None, create=True):
            self.assertFalse(open_output_folder(self.directory))

    def test_search_outputs_only_matches_without_statistics(self):
        result = self.run_script("search_games.py", "Alpha")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Alpha,世界", result.stdout)
        self.assertIn("94", result.stdout)
        self.assertNotIn("Straße Quest", result.stdout)
        self.assertNotIn("game_count", result.stdout)
        self.assertNotIn('"release_year"', result.stdout)

    def test_search_displays_missing_values_as_na(self):
        result = self.run_script("search_games.py", "Unscored")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Unscored Story", result.stdout)
        self.assertIn("N/A", result.stdout)
        self.assertNotIn("None", result.stdout)

    def test_search_reports_no_matches(self):
        result = self.run_script("search_games.py", "not-in-this-fixture")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No matching games found.", result.stdout)
        self.assertIn("PC games", result.stdout)

    def test_top_n_matches_secondary_genre_and_displays_selected_genre(self):
        result = self.run_script("top_games.py", "--n", "10", "--genre", "RPG")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Straße Quest", result.stdout)
        self.assertIn("Alpha,世界", result.stdout)
        self.assertIn("Showing 2 of 2 eligible scored games.", result.stdout)
        header = next(line for line in result.stdout.splitlines() if line.startswith("Game Name"))
        self.assertEqual([cell.strip() for cell in header.split("|")], ["Game Name", "Genre", "Release Year", "Metascore"])
        for line in result.stdout.splitlines():
            if "Alpha,世界" in line or "Straße Quest" in line:
                self.assertEqual(line.split("|")[1].strip(), "RPG")
        self.assertIn("Top 10 PC Games by Metascore", result.stdout)
        self.assertIn("Source: Steam dataset", result.stdout)
        self.assertNotIn("game_count", result.stdout)

    def test_top_n_without_genre_does_not_apply_a_year_filter(self):
        result = self.run_script("top_games.py", "--n", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Alpha,世界", result.stdout)
        self.assertIn("Straße Quest", result.stdout)
        self.assertNotIn("100%_Real", result.stdout)
        self.assertIn("Showing 2 of 3 eligible scored games.", result.stdout)
        header = next(line for line in result.stdout.splitlines() if line.startswith("Game Name"))
        self.assertEqual([cell.strip() for cell in header.split("|")], ["Game Name", "Primary Genre", "Release Year", "Metascore"])
        alpha = next(line for line in result.stdout.splitlines() if "Alpha,世界" in line)
        self.assertEqual(alpha.split("|")[1].strip(), "Action")
        self.assertNotIn("All Genres", result.stdout)

    def test_top_n_empty_year_filter_is_reported(self):
        result = self.run_script("top_games.py", "--genre", "RPG", "--since-year", "2030")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("No games match these filters.", result.stdout)
        self.assertIn("Showing 0 of 0", result.stdout)

    def test_top_n_unscored_catalog_matches_are_counted(self):
        raw = self.directory / "unscored.csv"
        database = self.directory / "unscored.sqlite3"
        write_csv(raw, [["90", "Unscored RPG", "Jan 1, 2026", "RPG", "Single-player", "0", "0", "0"]])
        prepare_data(raw, database, self.directory / "unscored-audit")
        for entry, args in ((PROJECT / "main.py", ("top", "-g", "RPG", "-y", "2026")),
                            (PROJECT / "scripts/top_games.py", ("-g", "RPG", "-y", "2026"))):
            result = self.run_entry(entry, *args, database=database)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("contains 1 game with no valid Metascores", result.stdout)
            self.assertIn("Try an earlier release year or clear a filter.", result.stdout)
            self.assertIn("Showing 0 of 0", result.stdout)

    def test_invalid_user_inputs_produce_friendly_error_and_nonzero_exit(self):
        for arguments in [("--n", "0"), ("--n", "2.5"), ("--genre", "Unknown"),
                          ("--since-year", "1800")]:
            with self.subTest(arguments=arguments):
                result = self.run_script("top_games.py", *arguments)
                self.assertNotEqual(result.returncode, 0)
                self.assertTrue(result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertEqual(result.stdout, "")

    def test_invalid_search_limits_return_errors_without_traceback(self):
        for limit in ["0", "-1", "1.5", "9223372036854775808"]:
            with self.subTest(limit=limit):
                result = self.run_script("search_games.py", "Alpha", "--limit", limit)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertTrue(result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_genre_guide_uses_actual_database_choices_without_ranking(self):
        result = self.run_script("top_games.py", "--list-genres")
        self.assertEqual(result.returncode, 0, result.stderr)
        for genre in ["Action", "Adventure", "RPG", "Strategy"]:
            self.assertIn(f"  - {genre}", result.stdout)
        self.assertNotIn("Single-player", result.stdout)
        self.assertNotIn("Straße Quest", result.stdout)
        self.assertIn("Omit --genre to include all genres", result.stdout)
        self.assertIn("complete genre list", result.stdout)

    def test_invalid_genre_points_to_choices_without_dumping_the_list(self):
        result = self.run_script("top_games.py", "--genre", "not-a-real-genre")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        for text in ["Unknown genre", "--list-genres", "--help"]:
            self.assertIn(text, result.stderr)
        self.assertLessEqual(len(result.stderr.splitlines()), 3)
        self.assertNotIn("Available genres:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_help_explains_genre_discovery(self):
        result = self.run_script("top_games.py", "--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--list-genres", result.stdout)
        self.assertIn("case-insensitive", result.stdout)
        self.assertIn("Quote multiword genres", result.stdout)

    def test_search_help_documents_single_game_and_related_commands(self):
        result = self.run_script("search_games.py", "--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('scripts/search_games.py "Elden Ring" --limit 1', result.stdout)
        self.assertIn("not exact-only matching", result.stdout)
        self.assertIn("python scripts/help.py", result.stdout)
        self.assertNotIn("Phase", result.stdout)
        self.assertLessEqual(len(result.stdout.splitlines()), 24)

    def test_ranking_help_also_explains_how_to_view_one_game(self):
        result = self.run_script("top_games.py", "--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('scripts/search_games.py "Elden Ring" --limit 1', result.stdout)
        self.assertIn("--n N", result.stdout)
        self.assertIn("--since-year 2015", result.stdout)
        self.assertNotIn("Phase", result.stdout)
        self.assertLessEqual(len(result.stdout.splitlines()), 26)

    def test_single_game_search_limits_multiple_possible_matches(self):
        result = self.run_script("search_games.py", "e", "--limit", "1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Showing 1 match (limit 1)", result.stdout)
        table_rows = [line for line in result.stdout.splitlines() if " | " in line and not line.startswith(("Scope:", "Search:"))]
        self.assertEqual(len(table_rows), 2)  # Header and one game.

    def test_multiple_search_results_use_plural(self):
        result = self.run_entry(PROJECT / "main.py", "search", "e", "--limit", "2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Showing 2 matches (limit 2)", result.stdout)

    def test_blank_search_prompts_for_a_title(self):
        for query in ("", "   ", "\t"):
            with self.subTest(query=query):
                result = self.run_entry(PROJECT / "main.py", "search", query)
                self.assertEqual(result.returncode, 2)
                self.assertIn('A game title is required. Example: python main.py search "Elden Ring"', result.stderr)
                self.assertEqual(result.stdout, "")

    def test_year_requires_four_ascii_digits(self):
        for command, year in (("top", "2_015"), ("charts", "+2015"), ("top", "02015"),
                              ("charts", " 2015"), ("top", "２０１５")):
            with self.subTest(command=command, year=year):
                result = self.run_entry(PROJECT / "main.py", command, "-y", year)
                self.assertEqual(result.returncode, 2)
                self.assertIn("YYYY", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_overview_guide_runs_without_site_packages_or_database(self):
        result = subprocess.run([sys.executable, "-S", str(PROJECT / "scripts/help.py")],
                                cwd=self.directory, capture_output=True, text=True, encoding="utf-8", timeout=10,
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        self.assertEqual(result.returncode, 0, result.stderr)
        for command in ["--limit 1", "--n N", "--genre", "--list-genres", "--since-year YYYY", "scripts/run_tests.py [--real]"]:
            self.assertIn(command, result.stdout)
        self.assertTrue(result.stdout.startswith("GameLens — Command Guide"))
        self.assertLessEqual(len(result.stdout.splitlines()), 18)
        for unwanted in ["Phase", "SETUP", "pip install", "python -m venv"]:
            self.assertNotIn(unwanted, result.stdout)

    def test_context_sensitive_input_errors_are_short_and_actionable(self):
        cases = [
            ("top_games.py", ["--genre"], ["genre name", "--genre RPG", "--list-genres"]),
            ("top_games.py", ["--genre", ""], ["genre name", "RPG", "--list-genres"]),
            ("top_games.py", ["--n"], ["positive whole number", "--n 10"]),
            ("top_games.py", ["--n", "zero"], ["positive whole number", "10"]),
            ("top_games.py", ["--n", "0"], ["positive whole number", "10"]),
            ("top_games.py", ["--since-year"], ["YYYY", "2015"]),
            ("top_games.py", ["--since-year", "yesterday"], ["YYYY", "1900", "2100"]),
            ("top_games.py", ["--since-year", "1800"], ["YYYY", "1900", "2100"]),
            ("search_games.py", [], ["game title is required", 'search_games.py "Elden Ring"']),
            ("search_games.py", ["Alpha", "--limit"], ["positive whole number", "--limit 1"]),
            ("top_games.py", ["--unknown"], ["Unknown argument", "--unknown"]),
            ("search_games.py", ["Alpha", "--unknown"], ["Unknown argument", "--unknown"]),
        ]
        for script, args, expected in cases:
            with self.subTest(script=script, args=args):
                result = self.run_script(script, *args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                for text in [*expected, "--help"]:
                    self.assertIn(text, result.stderr)
                self.assertLessEqual(len(result.stderr.splitlines()), 3)
                self.assertNotIn("Traceback", result.stderr)

    def test_overview_rejects_unknown_options_with_help_guidance(self):
        result = subprocess.run([sys.executable, str(PROJECT / "scripts/help.py"), "--unknown"],
                                cwd=self.directory, capture_output=True, text=True, encoding="utf-8", timeout=10,
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")
        self.assertIn("Unknown argument", result.stderr)
        self.assertIn("--help", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_genre_input_accepts_lowercase_and_outer_whitespace(self):
        result = self.run_script("top_games.py", "--genre", " rpg ")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Genre filter: RPG", result.stdout)
        self.assertIn("Straße Quest", result.stdout)

    def test_filtering_and_display_preserve_database_bytes_and_primary_genres(self):
        before = self.database.read_bytes()
        repository = GameRepository(self.database)
        games = repository.top_games(10, genre="RPG").games
        table = game_table(games, matched_genre="RPG")
        self.assertIn("Alpha,世界", table)
        self.assertEqual(repository.search_games("Alpha")[0].primary_genre, "Action")
        self.assertEqual(repository.search_games("Alpha")[0].genres, ("Action", "RPG"))
        self.assertEqual(self.database.read_bytes(), before)

    def test_table_refuses_to_label_an_unmatched_game_as_rpg(self):
        game = GameRepository(self.database).search_games("100%")[0]
        with self.assertRaises(ValueError):
            game_table([game], matched_genre="RPG")

    def test_unicode_table_columns_align_in_both_display_modes(self):
        games = GameRepository(self.database).top_games(10, genre="RPG").games
        for selected in [None, "RPG"]:
            with self.subTest(selected=selected):
                lines = [line for line in game_table(games, selected).splitlines() if " | " in line]
                starts = [[display_width(part) for part in line.split(" | ")] for line in lines]
                self.assertTrue(all(widths == starts[0] for widths in starts))


if __name__ == "__main__":
    unittest.main()
