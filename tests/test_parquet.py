"""Verify optional Parquet export, projection, predicates and catalog parity."""

import json
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from itertools import zip_longest
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import pandas as pd
import pyarrow as pa
import pyarrow.dataset as ds
import pyarrow.parquet as pq

from test_core import PROJECT, write_csv
from gamelens.parquet_catalog import export_parquet
from gamelens.pipeline import prepare_data
sys.path.insert(0, str(PROJECT))
from scripts.read_parquet_subset import read_subset


class ParquetTests(unittest.TestCase):
    def test_export_and_reader_handle_unicode_on_redirected_streams(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            raw = root / "source.csv"
            output = root / "çıktı.parquet"
            write_csv(raw)
            export = subprocess.run(
                [sys.executable, str(PROJECT / "scripts/export_parquet.py"),
                 "--source", str(raw), "--output", str(output)],
                cwd=root, capture_output=True, encoding="ascii", timeout=30,
                env={**os.environ, "PYTHONIOENCODING": "ascii"},
            )
            self.assertEqual(export.returncode, 0, export.stderr)
            self.assertIn(r"\xe7\u0131kt\u0131.parquet", export.stdout)
            for encoding, expected in (("utf-8", "Alpha,世界"), ("ascii", r"Alpha,\u4e16\u754c")):
                with self.subTest(encoding=encoding):
                    read = subprocess.run(
                        [sys.executable, str(PROJECT / "scripts/read_parquet_subset.py"),
                         "--source", str(output)],
                        cwd=root, capture_output=True, encoding=encoding, timeout=30,
                        env={**os.environ, "PYTHONIOENCODING": encoding},
                    )
                    self.assertEqual(read.returncode, 0, read.stderr)
                    self.assertIn("Matched 1 record from 2020", read.stdout)
                    self.assertIn(expected, read.stdout)

    def test_reader_preserves_null_names_on_redirected_streams(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "external.parquet"
            for names in ([None, "Écho 世界"], [None, None]):
                pq.write_table(pa.table({"appid": [1, 2], "name": pa.array(names, type=pa.string()),
                                         "release_year": [2023, 2023], "metascore": [95, 94],
                                         "search_name": ["", (names[1] or "").casefold()]}), path)
                selected = read_subset(path, 2020, 90).drop(columns="search_name")
                for encoding, title in (("utf-8", "Écho 世界"), ("ascii", r"\xc9cho \u4e16\u754c")):
                    with self.subTest(names=names, encoding=encoding):
                        result = subprocess.run(
                            [sys.executable, str(PROJECT / "scripts/read_parquet_subset.py"), "--source", str(path)],
                            cwd=directory, capture_output=True, encoding=encoding, timeout=30,
                            env={**os.environ, "PYTHONIOENCODING": encoding},
                        )
                        self.assertEqual(result.returncode, 0, result.stderr)
                        expected = selected.replace({"name": {"Écho 世界": title}})
                        self.assertEqual(result.stdout.splitlines(), [
                            "Matched 2 records from 2020 with Metascore 90 or higher.",
                            *expected.to_string(index=False).splitlines(),
                        ])

    def test_export_retains_types_lists_nulls_and_unique_appids(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            raw = root / "source.csv"
            output = root / "catalog.parquet"
            write_csv(raw)
            before = raw.read_bytes()
            audit = export_parquet(raw, output)
            self.assertEqual(raw.read_bytes(), before)
            table = pq.read_table(output)
            self.assertEqual(audit["unique_games"], table.num_rows)
            self.assertEqual(table.schema.field("appid").type, pa.int64())
            self.assertEqual(table.schema.field("genres").type, pa.list_(pa.string()))
            games = {record["appid"]: record for record in table.to_pylist()}
            self.assertEqual(games[10]["genres"], ["Action", "RPG"])
            self.assertEqual(games[10]["source_record"], 1)
            self.assertIsNone(games[30]["metascore"])
            self.assertIsNone(games[40]["release_year"])
            self.assertEqual(games[30]["genres"], [])

    def test_selective_reader_passes_projection_and_predicates_to_pandas(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            raw = root / "source.csv"
            output = root / "catalog.parquet"
            database = root / "catalog.sqlite3"
            write_csv(raw)
            prepare_data(raw, database, root / "reports")
            export_parquet(raw, output)
            with patch("scripts.read_parquet_subset.pd.read_parquet", wraps=pd.read_parquet) as reader:
                result = read_subset(output, 2020, 90)
            args = reader.call_args.kwargs
            self.assertEqual(args["columns"], ["appid", "name", "release_year", "metascore", "search_name"])
            self.assertEqual(args["filters"], [("release_year", ">=", 2020), ("metascore", ">=", 90)])
            self.assertEqual(reader.call_count, 1)
            with closing(sqlite3.connect(database)) as conn:
                expected = conn.execute(
                    "SELECT appid,name,release_year,metascore,search_name FROM catalog_games "
                    "WHERE release_year>=? AND metascore>=? ORDER BY metascore DESC,search_name,appid", (2020, 90)
                ).fetchall()
            self.assertEqual(list(result.itertuples(index=False, name=None)), expected)


@unittest.skipUnless(os.environ.get("GAMELENS_REAL_DATA") == "1", "Requires the delivered Parquet and SQLite files.")
class RealParquetTests(unittest.TestCase):
    def test_all_delivered_rows_match_sqlite_and_selective_reader_prunes_groups(self):
        root = PROJECT / "data/processed"
        path = root / "gamelens.parquet"
        parquet = pq.ParquetFile(path)
        columns = parquet.schema_arrow.names
        self.assertEqual(parquet.metadata.num_rows, 122_498)
        self.assertEqual(parquet.schema_arrow.field("metascore").type, pa.int64())
        self.assertEqual(parquet.schema_arrow.field("genres").type, pa.list_(pa.string()))
        self.assertEqual(columns, ["appid", "name", "search_name", "primary_genre", "genres", "release_year",
                                   "metascore", "positive", "negative", "source_record"])
        rows = (row for batch in parquet.iter_batches(batch_size=8192) for row in batch.to_pylist())
        with closing(sqlite3.connect((root / "gamelens.sqlite3").as_uri() + "?mode=ro", uri=True)) as conn:
            cursor = conn.execute(
                "SELECT appid,name,search_name,primary_genre,genres_json,release_year,metascore,"
                "positive,negative,source_record FROM catalog_games "
                "ORDER BY release_year IS NULL,release_year,appid"
            )
            for actual, expected in zip_longest(rows, cursor):
                self.assertIsNotNone(actual)
                self.assertIsNotNone(expected)
                self.assertEqual(actual["genres"], json.loads(expected[4]))
                self.assertEqual(tuple(actual[name] for name in columns if name != "genres"),
                                 (*expected[:4], *expected[5:]))
            expected = conn.execute(
                "SELECT appid,name,release_year,metascore,search_name FROM catalog_games "
                "WHERE release_year>=? AND metascore>=? ORDER BY metascore DESC,search_name,appid", (2020, 90)
            ).fetchall()
        selected = read_subset(path, 2020, 90)
        self.assertEqual(list(selected.itertuples(index=False, name=None)), expected)
        self.assertEqual(len(selected), 48)
        fragment = next(ds.dataset(path).get_fragments())
        matching_groups = fragment.split_by_row_group(
            (ds.field("release_year") >= 2020) & (ds.field("metascore") >= 90)
        )
        self.assertLess(len(matching_groups), parquet.metadata.num_row_groups)
