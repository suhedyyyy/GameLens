"""Safe Unicode-aware search, filters and dynamic critic rankings."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

from .cleaning import MAX_YEAR, MIN_YEAR, normalized_key
from .database import open_readonly
from .models import Game, RankingResult


def positive_integer(value: int, field: str) -> int:
    if type(value) is not int or not 1 <= value <= 2**63 - 1:
        raise ValueError(f"{field} must be a positive integer supported by SQLite.")
    return value


def validate_year(value: int | None) -> None:
    if value is not None and (type(value) is not int or not MIN_YEAR <= value <= MAX_YEAR):
        raise ValueError(f"since_year must be an integer from {MIN_YEAR} to {MAX_YEAR}.")


def as_game(row: sqlite3.Row) -> Game:
    return Game(row["appid"], row["name"], row["primary_genre"], row["release_year"], row["metascore"],
                tuple(json.loads(row["genres_json"])), row["positive"], row["negative"])


class GameRepository:
    """A lightweight path-based service; every connection is closed explicitly."""

    def __init__(self, database_path: Path):
        self.database_path = Path(database_path)

    @staticmethod
    def _genre_options(connection: sqlite3.Connection) -> dict[str, list[str]]:
        rows = connection.execute("SELECT DISTINCT gg.genre FROM game_genres AS gg "
                                  "JOIN catalog_games AS game ON game.appid=gg.appid").fetchall()
        options: dict[str, list[str]] = {}
        for label in sorted(row[0] for row in rows):
            options.setdefault(normalized_key(label), []).append(label)
        return options

    def list_genres(self) -> list[str]:
        """List labels from complete source genre lists, including secondary genres."""
        connection = open_readonly(self.database_path)
        try:
            options = self._genre_options(connection)
            return [options[key][0] for key in sorted(options)]
        finally:
            connection.close()

    def _filters(self, connection: sqlite3.Connection, genre: str | None,
                 since_year: int | None) -> tuple[list[str], list, str | None]:
        validate_year(since_year)
        clauses = []
        params = []
        canonical = None
        if genre is not None:
            if not isinstance(genre, str) or not genre.strip():
                raise ValueError("genre must be a recognized nonempty genre or None.")
            variants = self._genre_options(connection).get(normalized_key(genre.strip()))
            if not variants:
                raise ValueError(f"Unrecognized genre: {genre!r}. Use list_genres().")
            canonical = variants[0]
            placeholders = ",".join("?" for _ in variants)
            # EXISTS matches whole labels without multiplying game rows by genres.
            clauses.append("EXISTS (SELECT 1 FROM game_genres AS matched "
                           "WHERE matched.appid=catalog_games.appid "
                           f"AND matched.genre IN ({placeholders}))")
            params.extend(variants)
        if since_year is not None:
            clauses.append("release_year>=?")
            params.append(since_year)
        return clauses, params, canonical

    def search_games(self, query: str, limit: int = 20, *, genre: str | None = None,
                     since_year: int | None = None) -> list[Game]:
        positive_integer(limit, "limit")
        if not isinstance(query, str):
            raise ValueError("query must be a string.")
        if "\x00" in query:
            raise ValueError("query must not contain NUL characters.")
        key = normalized_key(query.strip())
        if not key:
            return []
        # Treat %, _ and backslash as literal title characters, not wildcard input.
        escaped = key.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        connection = open_readonly(self.database_path)
        try:
            clauses, params, _ = self._filters(connection, genre, since_year)
            condition = " AND " + " AND ".join(clauses) if clauses else ""
            rows = connection.execute(
                f"SELECT * FROM catalog_games WHERE search_name LIKE ? ESCAPE '\\'{condition} "
                "ORDER BY CASE WHEN search_name=? THEN 0 WHEN search_name LIKE ? ESCAPE '\\' "
                "THEN 1 ELSE 2 END, search_name, appid LIMIT ?",
                (f"%{escaped}%", *params, key, f"{escaped}%", limit)).fetchall()
            return [as_game(row) for row in rows]
        finally:
            connection.close()

    def top_games(self, n: int, genre: str | None = None,
                  since_year: int | None = None) -> RankingResult:
        positive_integer(n, "n")
        connection = open_readonly(self.database_path)
        try:
            clauses, params, canonical = self._filters(connection, genre, since_year)
            where = " AND ".join(["metascore IS NOT NULL", *clauses])
            count = connection.execute(f"SELECT count(*) FROM catalog_games WHERE {where}", params).fetchone()[0]
            rows = connection.execute(f"SELECT * FROM catalog_games WHERE {where} "
                                      "ORDER BY metascore DESC, search_name, appid LIMIT ?", [*params, n]).fetchall()
            games = tuple(as_game(row) for row in rows)
            return RankingResult(games, n, len(games), count, canonical, since_year)
        finally:
            connection.close()

    def count_games(self, genre: str | None = None, since_year: int | None = None) -> int:
        """Count matching canonical games, including games without critic scores."""
        connection = open_readonly(self.database_path)
        try:
            clauses, params, _ = self._filters(connection, genre, since_year)
            where = " WHERE " + " AND ".join(clauses) if clauses else ""
            return connection.execute(f"SELECT count(*) FROM catalog_games{where}", params).fetchone()[0]
        finally:
            connection.close()

    def analytical_frame(self, genre: str | None = None, since_year: int | None = None) -> pd.DataFrame:
        connection = open_readonly(self.database_path)
        try:
            clauses, params, _ = self._filters(connection, genre, since_year)
            where = " WHERE " + " AND ".join(clauses) if clauses else ""
            frame = pd.read_sql_query("SELECT appid,name,primary_genre,release_year,metascore,positive,negative "
                                      f"FROM catalog_games{where} ORDER BY appid", connection, params=params,
                                      dtype_backend="numpy_nullable")
            for col in ("appid", "release_year", "metascore", "positive", "negative"):
                frame[col] = pd.array(frame[col], dtype="Int64")
            return frame
        finally:
            connection.close()
