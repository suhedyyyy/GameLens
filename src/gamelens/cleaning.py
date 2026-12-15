"""Small deterministic cleaning steps with explicit missing/invalid outcomes."""

from __future__ import annotations

import ast
import json
import re
import unicodedata
from collections import Counter
from datetime import date
from typing import Iterable

import pandas as pd

from .errors import DataQualityError

MIN_YEAR, MAX_YEAR = 1900, 2100
ISO_DATE = r"(\d{4})-(\d{2})-(\d{2})"
ENGLISH_DATE = r"([A-Za-z]+)\s+(\d{1,2}),\s*(\d{4})"
MONTHS = {name.casefold(): number for number, name in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
MONTHS.update({name.casefold(): number for number, name in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August", "September",
     "October", "November", "December"], 1)})
MISSING = {"", "na", "n/a", "null", "none", "nan"}
UNKNOWN_DATES = MISSING | {"tba", "coming soon", "to be announced", "unknown"}
STEAM_CATEGORIES = {s.casefold() for s in [
    "Single-player", "Multi-player", "PvP", "Online PvP", "LAN PvP", "Shared/Split Screen PvP",
    "Co-op", "Online Co-op", "LAN Co-op", "Shared/Split Screen Co-op", "Shared/Split Screen",
    "Steam Achievements", "Steam Trading Cards", "Full controller support",
    "Partial Controller Support", "Steam Cloud", "Steam Workshop", "Steam Leaderboards",
    "Family Sharing", "In-App Purchases", "VR Only", "VR Supported", "Tracked Controller Support",
    "Includes level editor", "Remote Play Together", "Remote Play on Phone", "Remote Play on Tablet",
]}
COLUMNS = ["source_record", "appid", "name", "search_name", "primary_genre", "genre_key", "genres",
           "source_release_date", "header_image", "metacritic_url",
           "release_year", "metascore", "positive", "negative"]


def normalized_key(value: str) -> str:
    """Normalize only the search key; preserve original display spelling."""
    return unicodedata.normalize("NFKC", value).casefold()


def normalize_name(value: str) -> str:
    return value.strip()


def parse_integer(value: str, minimum: int = 0, maximum: int = 2**63 - 1) -> int | None:
    text = value.strip()
    if not re.fullmatch(r"[+]?\d+(?:\.0+)?", text, flags=re.ASCII):
        return None
    digits = text.split(".")[0].lstrip("+").lstrip("0") or "0"
    if len(digits) > len(str(maximum)):
        return None
    number = int(digits)
    return number if minimum <= number <= maximum else None


def parse_release_year(value: str) -> int | None:
    """Accept verified English month dates and unambiguous ISO dates, independent of locale."""
    text = value.strip()
    iso = re.fullmatch(ISO_DATE, text)
    english = re.fullmatch(ENGLISH_DATE, text)
    try:
        if iso:
            year, month, day = map(int, iso.groups())
        elif english and english[1].casefold() in MONTHS:
            year, month, day = int(english[3]), MONTHS[english[1].casefold()], int(english[2])
        else:
            return None
        parsed = date(year, month, day)
        return parsed.year if MIN_YEAR <= parsed.year <= MAX_YEAR else None
    except ValueError:
        return None


def parse_genres(value: str) -> tuple[str, ...]:
    """Parse the observed comma-separated genres or an explicit serialized list."""
    text = value.strip()
    if not text or text.casefold() in MISSING:
        return ()
    if text.startswith("["):
        try:
            items = json.loads(text)
        except json.JSONDecodeError:
            try:
                items = ast.literal_eval(text)
            except (ValueError, SyntaxError) as exc:
                raise DataQualityError(f"Malformed serialized genre list: {text[:120]!r}") from exc
        if not isinstance(items, list) or any(not isinstance(x, str) for x in items):
            raise DataQualityError("Genres must be a list of strings.")
    else:
        items = text.split(",")
    result = []
    seen = set()
    for item in items:
        genre = " ".join(item.split())
        key = normalized_key(genre)
        if not genre or key in seen:
            continue
        if key in STEAM_CATEGORIES:
            raise DataQualityError(f"Steam category found inside the source Genres field: {genre!r}")
        seen.add(key)
        result.append(genre)
    return tuple(result)


def _integers(text: pd.Series) -> pd.Series:
    """Parse stripped ASCII integers without rounding IDs or overflowing SQLite."""
    digits = text.str.extract(r"^\+?([0-9]+)(?:\.0+)?\Z", expand=False).str.lstrip("0").replace("", "0")
    limit = str(2**63 - 1)
    length = digits.str.len()
    fits = (length.lt(len(limit)) | (length.eq(len(limit)) & digits.le(limit))).fillna(False)
    # Avoid a float intermediate even when a column mixes invalid values and large integers.
    return pd.to_numeric(digits.where(fits, "0")).astype("Int64").where(fits)


def release_years(text: pd.Series) -> pd.Series:
    """Apply the strict calendar parser once per distinct date candidate."""
    candidates = text.str.fullmatch(f"{ISO_DATE}|{ENGLISH_DATE}")
    dates = text[candidates].drop_duplicates()
    lookup = dates.map(parse_release_year).astype("Int64")
    lookup.index = dates
    return text.map(lookup).astype("Int64")


def _genre_lists(text: pd.Series) -> pd.Series:
    """Parse each distinct ordered list once, including serialized lists."""
    unique = text.drop_duplicates()
    lookup = unique.map(parse_genres)
    lookup.index = unique
    return text.map(lookup)


def clean_chunks(chunks: Iterable[pd.DataFrame]) -> tuple[pd.DataFrame, dict, list[dict]]:
    """Keep the first valid occurrence of each AppID, preserving source order."""
    metrics: Counter = Counter(dict.fromkeys([
        "names_trimmed", "invalid_identifiers", "missing_titles", "date_like_titles", "invalid_titles",
        "missing_metascores", "zero_metascore_markers", "invalid_metascores", "valid_raw_metascores",
        "missing_release_dates", "invalid_release_dates", "missing_genres",
        "missing_positive_counts", "invalid_positive_counts", "missing_negative_counts", "invalid_negative_counts",
        "invalid_records_removed", "duplicate_records_removed",
    ], 0))
    parts = []
    rejected = []
    source_record = 0
    for chunk in chunks:
        if chunk.empty:
            continue
        # Use Python Unicode semantics for whitespace, regex and NFKC on all pandas versions.
        raw = chunk.reset_index(drop=True).astype("string[python]")
        raw.index = pd.RangeIndex(source_record + 1, source_record + len(raw) + 1)
        source_record += len(raw)
        for field in ("positive", "negative", "header_image", "metacritic_url"):
            if field not in raw:
                raw[field] = pd.Series("", index=raw.index, dtype="string[python]")

        appid = _integers(raw["appid"].str.strip())
        appid = appid.where(appid.gt(0))
        name = raw["name"].str.strip()
        missing_title = name.eq("")
        date_title = release_years(name).notna()
        control_title = ~date_title & name.str.contains(r"[\x00-\x1f\x7f-\x9f]")
        invalid = appid.isna() | missing_title | date_title | control_title
        metrics["names_trimmed"] += int(name.ne(raw["name"]).sum())
        metrics["invalid_identifiers"] += int(appid.isna().sum())
        metrics["missing_titles"] += int(missing_title.sum())
        metrics["date_like_titles"] += int(date_title.sum())
        metrics["invalid_titles"] += int(control_title.sum())

        date_text = raw["release_date"].str.strip()
        year = release_years(date_text)
        unknown_date = date_text.str.casefold().isin(UNKNOWN_DATES)
        metrics["missing_release_dates"] += int(unknown_date.sum())
        metrics["invalid_release_dates"] += int((year.isna() & ~unknown_date).sum())

        genres = _genre_lists(raw["genres"])
        primary = genres.str[0].astype("string[python]")
        metrics["missing_genres"] += int(primary.isna().sum())

        score_text = raw["metascore"].str.strip()
        score = _integers(score_text)
        metascore = score.where(score.between(1, 100))
        missing_score = score_text.str.casefold().isin(MISSING)
        zero = score.eq(0).fillna(False)
        metrics["missing_metascores"] += int(missing_score.sum())
        metrics["zero_metascore_markers"] += int(zero.sum())
        metrics["invalid_metascores"] += int((metascore.isna() & ~missing_score & ~zero).sum())
        metrics["valid_raw_metascores"] += int(metascore.notna().sum())

        part = pd.DataFrame({
            "source_record": raw.index, "appid": appid, "name": name,
            "search_name": name.str.normalize("NFKC").str.casefold(),
            "primary_genre": primary, "genre_key": primary.str.normalize("NFKC").str.casefold(),
            "genres": genres, "source_release_date": date_text,
            "header_image": raw["header_image"].str.strip(),
            "metacritic_url": raw["metacritic_url"].str.strip(),
            "release_year": year, "metascore": metascore,
            "raw_appid": raw["appid"], "raw_name": raw["name"], "invalid": invalid,
        })
        for field in ("positive", "negative"):
            text = raw[field].str.strip()
            part[field] = _integers(text)
            missing = text.str.casefold().isin(MISSING)
            metrics[f"missing_{field}_counts"] += int(missing.sum())
            metrics[f"invalid_{field}_counts"] += int((part[field].isna() & ~missing).sum())
        parts.append(part)

        # Only rejected rows need variable-length, ordered evidence for the audit.
        for position in raw.index[invalid]:
            reasons = []
            if pd.isna(appid.at[position]):
                reasons.append("invalid_appid")
            if missing_title.at[position]:
                reasons.append("missing_title")
            elif date_title.at[position]:
                reasons.append("date_like_title_possible_column_shift")
            elif control_title.at[position]:
                reasons.append("control_character_in_title")
            rejected.append({"source_record": int(position), "raw_appid": raw.at[position, "appid"],
                             "raw_name": raw.at[position, "name"], "disposition": "invalid_record_removed",
                             "reasons": reasons})

    metrics["raw_records"] = source_record
    if source_record >= 100 and (metrics["date_like_titles"] / source_record > .1 or
                                 metrics["invalid_identifiers"] / source_record > .05):
        raise DataQualityError("Excessive date-like titles or invalid AppIDs indicate a possible semantic column shift.")
    if not parts:
        metrics.update(duplicate_identifier_groups=0, duplicate_identifier_excess_records=0)
        return pd.DataFrame(columns=COLUMNS, dtype=object), dict(metrics), rejected

    frame = pd.concat(parts)
    frequencies = frame["appid"].value_counts()
    metrics["duplicate_identifier_groups"] = int(frequencies.gt(1).sum())
    metrics["duplicate_identifier_excess_records"] = int(frequencies.sum() - len(frequencies))
    metrics["invalid_records_removed"] = int(frame["invalid"].sum())
    valid = frame.loc[~frame["invalid"]]
    duplicates = valid["appid"].duplicated(keep="first")
    metrics["duplicate_records_removed"] = int(duplicates.sum())
    for row in valid.loc[duplicates, ["source_record", "raw_appid", "raw_name"]].itertuples(index=False):
        rejected.append({"source_record": row.source_record, "raw_appid": row.raw_appid,
                         "raw_name": row.raw_name, "disposition": "duplicate_record_removed",
                         "reasons": ["duplicate_appid_first_valid_occurrence_kept"]})
    rejected.sort(key=lambda row: row["source_record"])
    cleaned = valid.loc[~duplicates, COLUMNS].reset_index(drop=True)
    # Match the database boundary: exact Python integers and None for absent values.
    return cleaned.astype(object).where(cleaned.notna(), None), dict(metrics), rejected
