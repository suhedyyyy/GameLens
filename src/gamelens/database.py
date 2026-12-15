"""Constrained SQLite storage, validated before atomic publication."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

from .errors import DataQualityError

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE games (
    appid INTEGER PRIMARY KEY CHECK(appid > 0),
    name TEXT NOT NULL CHECK(length(trim(name)) > 0),
    search_name TEXT NOT NULL,
    primary_genre TEXT,
    genre_key TEXT,
    release_year INTEGER CHECK(release_year IS NULL OR (typeof(release_year)='integer' AND release_year BETWEEN 1900 AND 2100)),
    metascore INTEGER CHECK(metascore IS NULL OR (typeof(metascore)='integer' AND metascore BETWEEN 1 AND 100)),
    genres_json TEXT NOT NULL,
    positive INTEGER CHECK(positive IS NULL OR (typeof(positive)='integer' AND positive >= 0)),
    negative INTEGER CHECK(negative IS NULL OR (typeof(negative)='integer' AND negative >= 0)),
    source_record INTEGER NOT NULL UNIQUE CHECK(source_record > 0)
);
CREATE TABLE game_genres (
    appid INTEGER NOT NULL REFERENCES games(appid) ON DELETE CASCADE,
    position INTEGER NOT NULL CHECK(position >= 0),
    genre TEXT NOT NULL,
    PRIMARY KEY(appid, position), UNIQUE(appid, genre)
);
CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE game_aliases (
    alias_appid INTEGER PRIMARY KEY REFERENCES games(appid),
    canonical_appid INTEGER NOT NULL REFERENCES games(appid),
    evidence_url TEXT NOT NULL,
    evidence_json TEXT NOT NULL,
    CHECK(alias_appid != canonical_appid)
);
CREATE VIEW catalog_games AS SELECT * FROM games
WHERE NOT EXISTS (SELECT 1 FROM game_aliases WHERE alias_appid=games.appid);
CREATE INDEX idx_games_search ON games(search_name, appid);
CREATE INDEX idx_games_genre_score ON games(genre_key, metascore DESC, search_name, appid);
CREATE INDEX idx_games_year ON games(release_year);
CREATE INDEX idx_games_score ON games(metascore DESC, search_name, appid);
"""
INSERT_GAME = """INSERT INTO games
(appid,name,search_name,primary_genre,genre_key,release_year,metascore,genres_json,positive,negative,source_record)
VALUES (?,?,?,?,?,?,?,?,?,?,?)"""


def open_readonly(path: Path) -> sqlite3.Connection:
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Prepared SQLite database not found: {path}. Run scripts/prepare_data.py first.")
    connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    return connection


def build_database(path: Path, frame: pd.DataFrame, report: dict) -> None:
    """Build at a new staging path; callers publish only after this succeeds."""
    if path.exists():
        raise FileExistsError(f"Staging database already exists: {path}")
    connection = sqlite3.connect(path)
    try:
        connection.executescript(SCHEMA)
        with connection:
            for row in frame.to_dict("records"):
                connection.execute(INSERT_GAME, (
                    row["appid"], row["name"], row["search_name"], row["primary_genre"], row["genre_key"],
                    row["release_year"], row["metascore"], json.dumps(row["genres"], ensure_ascii=False),
                    row["positive"], row["negative"], row["source_record"]))
                connection.executemany("INSERT INTO game_genres(appid,position,genre) VALUES (?,?,?)",
                                       ((row["appid"], i, g) for i, g in enumerate(row["genres"])))
            connection.executemany("INSERT INTO game_aliases VALUES (?,?,?,?)",
                                   [(a["alias_appid"], a["canonical_appid"], a["evidence_url"], json.dumps(a, ensure_ascii=False))
                                    for a in report["identity_resolution"]["aliases"]])
            connection.execute("INSERT INTO metadata(key,value) VALUES (?,?)",
                               ("data_quality", json.dumps(report, ensure_ascii=False, allow_nan=False)))
            connection.execute("INSERT INTO metadata(key,value) VALUES (?,?)", ("schema_version", "2"))
        count, scored = connection.execute("SELECT count(*),count(metascore) FROM games").fetchone()
        genre_count = connection.execute("SELECT count(*) FROM game_genres").fetchone()[0]
        if (count != len(frame) or scored != report["final"]["games_with_metascore"] or
                genre_count != int(frame["genres"].str.len().sum())):
            raise DataQualityError("SQLite counts do not agree with the validated records.")
        if connection.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise DataQualityError("SQLite integrity_check failed.")
        if connection.execute("PRAGMA foreign_key_check").fetchall():
            raise DataQualityError("SQLite foreign_key_check failed.")
        catalog_count, catalog_scored = connection.execute("SELECT count(*),count(metascore) FROM catalog_games").fetchone()
        if (catalog_count, catalog_scored) != (report["catalog"]["unique_games"], report["catalog"]["games_with_metascore"]):
            raise DataQualityError("Canonical catalog counts disagree with the alias audit.")
        # Verify every core field after SQLite conversion, not only row counts.
        stored = connection.execute("SELECT appid,name,primary_genre,release_year,metascore,genres_json "
                                    "FROM games ORDER BY source_record").fetchall()
        expected = [(r.appid, r.name, r.primary_genre, r.release_year, r.metascore,
                     json.dumps(r.genres, ensure_ascii=False)) for r in frame.itertuples()]
        if stored != expected:
            raise DataQualityError("SQLite round-trip changed game field alignment.")
    finally:
        connection.close()


def read_audit(path: Path) -> dict:
    connection = open_readonly(path)
    try:
        row = connection.execute("SELECT value FROM metadata WHERE key=?", ("data_quality",)).fetchone()
        if row is None:
            raise DataQualityError("Database does not contain its preparation audit.")
        return json.loads(row[0])
    finally:
        connection.close()
