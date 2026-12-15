"""Structured records independent of console or future UI formatting."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Game:
    appid: int
    name: str
    primary_genre: str | None
    release_year: int | None
    metascore: int | None
    genres: tuple[str, ...]
    positive: int | None
    negative: int | None


@dataclass(frozen=True, slots=True)
class RankingResult:
    games: tuple[Game, ...]
    requested_n: int
    result_count: int
    eligible_count: int
    genre: str | None
    since_year: int | None
