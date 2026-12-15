"""Presentation helpers for the local dashboard."""

from __future__ import annotations

from base64 import b64encode
from functools import lru_cache
from html import escape
from pathlib import Path
from typing import Sequence

from .models import Game

ASSETS = Path(__file__).with_name("assets")


@lru_cache(maxsize=1)
def placeholder_uri() -> str:
    image = b64encode((ASSETS / "artwork-placeholder.png").read_bytes()).decode("ascii")
    return f"data:image/png;base64,{image}"


def steam_artwork_url(appid: int) -> str | None:
    if type(appid) is not int or not 0 < appid < 2**32:
        return None
    return f"https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/header.jpg"


def artwork(appid: int, enabled: bool) -> str:
    url = steam_artwork_url(appid) if enabled else None
    source = f' style="--game-cover: url({url})"' if url else ""
    return f'<span class="gl-art"{source} aria-hidden="true"></span>'


def score_badge(score: int | None, *, compact: bool = False) -> str:
    tone, label = "missing", "N/A"
    if score is not None:
        label = str(score)
        tone = "high" if score >= 75 else "medium" if score >= 50 else "low"
    caption = "" if compact else '<span class="gl-score-label">Metascore</span>'
    size = " gl-score-compact" if compact else ""
    # Short numeric text and the column/card label communicate the value without color.
    return f'<span class="gl-score gl-score-{tone}{size}"><strong>{label}</strong>{caption}</span>'


def game_card(game: Game, artwork_enabled: bool) -> str:
    tags = "".join(f'<span class="gl-tag">{escape(genre)}</span>' for genre in game.genres) or "N/A"
    year = game.release_year if game.release_year is not None else "N/A"
    name = escape(game.name)
    primary_genre = escape(game.primary_genre or "N/A")
    positive = f"{game.positive:,}" if game.positive is not None else "N/A"
    negative = f"{game.negative:,}" if game.negative is not None else "N/A"
    return (
        f'<article class="gl-game-card">{artwork(game.appid, artwork_enabled)}'
        f'<div class="gl-game-body"><h2>{name}</h2>'
        f'<div class="gl-game-meta"><span>Year: <b>{year}</b></span>'
        f'<span>Primary genre: <b>{primary_genre}</b></span></div>'
        f'<div class="gl-game-tags"><span>Genres</span>{tags}</div>'
        f'<details class="gl-details"><summary>Game details</summary>'
        f'<p>Steam AppID: {game.appid} · Steam reviews: {positive} positive, {negative} negative</p>'
        f'</details></div>{score_badge(game.metascore)}</article>'
    )


def ranking_table(games: Sequence[Game], matched_genre: str | None, offset: int, artwork_enabled: bool) -> str:
    genre_header = "Genre" if matched_genre is not None else "Primary Genre"
    rows = []
    for rank, game in enumerate(games, offset + 1):
        name = escape(game.name)
        genre = escape(matched_genre if matched_genre is not None else game.primary_genre or "N/A")
        year = game.release_year if game.release_year is not None else "N/A"
        rows.append(
            f'<tr><td class="gl-rank">{rank}</td><th scope="row"><div class="gl-ranked-game">'
            f'{artwork(game.appid, artwork_enabled)}<span>{name}</span></div></th>'
            f'<td>{genre}</td><td>{year}</td><td>{score_badge(game.metascore, compact=True)}</td></tr>'
        )
    return (
        '<div class="gl-table-wrap" role="region" aria-label="Game rankings" tabindex="0">'
        '<table class="gl-table gl-ranking-table"><thead><tr>'
        '<th scope="col">Rank</th><th scope="col">Game</th>'
        f'<th scope="col">{genre_header}</th><th scope="col">Year</th><th scope="col">Metascore</th>'
        f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
    )


def quality_pipeline(stages: Sequence[tuple[str, int, str]]) -> str:
    cards = "".join(
        f'<div class="gl-stage"><span class="gl-stage-label">{escape(label)}</span>'
        f'<strong>{count:,}</strong><small>{escape(note)}</small></div>'
        for label, count, note in stages
    )
    return f'<div class="gl-pipeline">{cards}</div>'


def cleaning_steps_table(steps: Sequence[dict]) -> str:
    rows = "".join(
        f'<tr><td>{step["step"]}</td><th scope="row">{escape(step["name"])}</th>'
        f'<td>{escape(step["description"])}</td></tr>' for step in steps
    )
    return (
        '<div class="gl-table-wrap"><table class="gl-table gl-audit-table"><thead><tr>'
        '<th scope="col">Step</th><th scope="col">Operation</th><th scope="col">Description</th>'
        f'</tr></thead><tbody>{rows}</tbody></table></div>'
    )


def insight_note(text: str) -> str:
    return f'<div class="gl-insight"><strong>Insight</strong><span>{escape(text)}</span></div>'
