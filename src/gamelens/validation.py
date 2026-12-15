"""Final semantic checks, performed before database publication."""

from __future__ import annotations

import pandas as pd

from .cleaning import COLUMNS, MAX_YEAR, MIN_YEAR, STEAM_CATEGORIES, release_years
from .errors import DataQualityError


def _invalid_integers(values: pd.Series, low: int, high: int, *, nullable: bool) -> pd.Series:
    """Enforce exact Python integers, excluding bool and integral floats."""
    types = values.map(type)
    integers = types.eq(int)
    valid = integers & values.where(integers, low).between(low, high)
    if nullable:
        valid |= types.eq(type(None))
    return ~valid


def validate_cleaned(frame: pd.DataFrame) -> dict:
    if set(COLUMNS) - set(frame.columns):
        raise DataQualityError("Cleaned data is missing required fields.")
    if frame.empty:
        raise DataQualityError("No valid game records remain; existing database was preserved.")
    if frame["appid"].duplicated().any():
        raise DataQualityError("Duplicate AppIDs survived cleaning.")
    if _invalid_integers(frame["appid"], 1, 2**63 - 1, nullable=False).any():
        raise DataQualityError("Invalid final AppID.")

    names = frame["name"].astype("string[python]")
    invalid = (~frame["name"].map(type).eq(str) | names.eq("") |
               names.ne(names.str.strip()) | release_years(names).notna())
    if invalid.any():
        raise DataQualityError(f"Invalid final title for AppID {frame.loc[invalid, 'appid'].iloc[0]}.")
    search = names.str.normalize("NFKC").str.casefold()
    if not frame["search_name"].eq(search).fillna(False).all():
        raise DataQualityError("Normalized title is inconsistent.")

    genres = frame["genres"]
    if not genres.map(type).eq(tuple).all():
        raise DataQualityError("Invalid normalized genres.")
    labels = genres[genres.str.len().gt(0)].explode()
    if not labels.map(type).eq(str).all() or labels.eq("").any():
        raise DataQualityError("Invalid normalized genres.")
    primary = genres.str[0].astype("string[python]")
    if not primary.astype(object).where(primary.notna(), None).equals(frame["primary_genre"].astype(object)):
        raise DataQualityError("Primary genre does not match the first source genre.")
    keys = primary.str.normalize("NFKC").str.casefold()
    if not keys.astype(object).where(keys.notna(), None).equals(frame["genre_key"].astype(object)):
        raise DataQualityError("Normalized genre is inconsistent.")
    if labels.astype("string[python]").str.normalize("NFKC").str.casefold().isin(STEAM_CATEGORIES).any():
        raise DataQualityError("Steam categories leaked into genres.")

    for field, low, high in [("release_year", MIN_YEAR, MAX_YEAR), ("metascore", 1, 100),
                             ("positive", 0, 2**63 - 1), ("negative", 0, 2**63 - 1)]:
        invalid = _invalid_integers(frame[field], low, high, nullable=True)
        if invalid.any():
            raise DataQualityError(f"Invalid final {field} for AppID {frame.loc[invalid, 'appid'].iloc[0]}.")
    return {"status": "passed", "records_validated": len(frame),
            "checks": ["unique_valid_appids", "title_semantics", "search_key_alignment", "genre_origin",
                       "primary_genre_derivation", "release_year_range", "critic_score_range", "review_counts"]}
