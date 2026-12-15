"""Genre choices presented by the dashboard and terminal."""

from collections.abc import Iterable

from .cleaning import normalized_key

_HIDDEN_OPTION_KEYS = {"nudity", "sexual content"}


def visible_genre_options(genres: Iterable[str]) -> list[str]:
    return [genre for genre in genres if normalized_key(genre) not in _HIDDEN_OPTION_KEYS]
