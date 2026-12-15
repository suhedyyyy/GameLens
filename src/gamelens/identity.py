"""Evidence-backed Steam app aliases; never infer identity from a title alone."""

from __future__ import annotations

import pandas as pd
import re
from urllib.parse import urlparse

from .errors import DataQualityError
from .cleaning import normalized_key, parse_integer

# Reviewed mappings retain both source rows. Only the game enters the catalog.
VERIFIED_ALIASES = ({
    "alias_appid": 659, "canonical_appid": 620,
    "evidence_kind": "reviewed_official_redirect",
    "evidence_url": "https://store.steampowered.com/app/659/",
    "canonical_url": "https://store.steampowered.com/app/620/",
    "verified_on": "2026-12-09",
    "reason": "The official Steam store redirects app 659 to app 620. Source title, release year, genres and critic score agree.",
}, {
    "alias_appid": 33229, "canonical_appid": 33220,
    "evidence_kind": "reviewed_steam_config",
    "evidence_url": "https://steamdb.info/sub/4260/apps/",
    "canonical_url": "https://store.steampowered.com/app/33220/",
    "verified_on": "2026-12-13",
    "expected_title": "Tom Clancy's Splinter Cell Conviction™",
    "alias_date": "Apr 29, 2010", "canonical_date": "Apr 27, 2010",
    "reason": "SteamDB lists 33229 as Config and 33220 as Game in the same package. Their source dates differ by two days. Count only the game.",
})


def image_appid(url: str) -> int | None:
    """Read source URL metadata only; no image is downloaded."""
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
    except ValueError:
        return None
    match = re.search(r"/steam/apps/(\d+)/", parsed.path)
    if host.endswith(".steamstatic.com") and match:
        return parse_integer(match[1], minimum=1)
    return None


def resolve_aliases(frame: pd.DataFrame) -> dict:
    """Resolve source-linked identities and separately reviewed mappings.

    Conflicting source candidates are retained for review. Conflicting reviewed
    mappings stop preparation. If only one record exists, retain it. Review counts
    remain separate source measurements and are not summed.
    """
    records = {r["appid"]: r for r in frame.to_dict("records")}
    resolved = []
    unresolved = []
    fields = ("search_name", "source_release_date", "release_year", "metascore", "genres", "metacritic_url")
    for appid, alias in records.items():
        target = image_appid(alias["header_image"])
        canonical = records.get(target)
        if target is None or target == appid or canonical is None:
            continue
        if (image_appid(canonical["header_image"]) != target or
                alias["header_image"] != canonical["header_image"] or
                any(alias[field] != canonical[field] for field in fields)):
            unresolved.append({"alias_appid": appid, "candidate_canonical_appid": target,
                               "reason": "Source image identity and core metadata do not fully agree; both apps remain in the catalog."})
            continue
        resolved.append({"alias_appid": appid, "canonical_appid": target,
                         "name": canonical["name"], "evidence_kind": "matching_source_identity_metadata",
                         "evidence_url": alias["header_image"], "canonical_url": f"https://store.steampowered.com/app/{target}/",
                         "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
                         "alias_source_record": alias["source_record"],
                         "canonical_source_record": canonical["source_record"]})
    resolved_ids = {a["alias_appid"] for a in resolved}
    for evidence in VERIFIED_ALIASES:
        alias = records.get(evidence["alias_appid"])
        canonical = records.get(evidence["canonical_appid"])
        if alias is None or canonical is None:
            continue
        checked_fields = fields
        if evidence["evidence_kind"] == "reviewed_steam_config":
            # Only this verified pair may use its two distinct source dates.
            if (canonical["search_name"] != normalized_key(evidence["expected_title"]) or
                    alias["source_release_date"] != evidence["alias_date"] or
                    canonical["source_release_date"] != evidence["canonical_date"]):
                raise DataQualityError(f"Steam configuration {alias['appid']} no longer matches the reviewed title and dates.")
            checked_fields = tuple(field for field in fields if field != "source_release_date")
        if any(alias[field] != canonical[field] for field in checked_fields):
            raise DataQualityError(f"Verified alias {alias['appid']} conflicts with canonical app {canonical['appid']}; review source identity before publication.")
        existing = next((a for a in resolved if a["alias_appid"] == alias["appid"]), None)
        if canonical["appid"] in resolved_ids or (existing is not None and existing["canonical_appid"] != canonical["appid"]):
            kind = "redirect" if evidence["evidence_kind"] == "reviewed_official_redirect" else "configuration"
            raise DataQualityError(f"Source identity mapping conflicts with reviewed {kind} {alias['appid']} -> {canonical['appid']}; review source identity before publication.")
        if alias["appid"] in resolved_ids:
            entry = next(a for a in resolved if a["alias_appid"] == alias["appid"])
            entry["official_redirect_verification"] = dict(evidence)
            continue
        resolved.append({**evidence, "name": canonical["name"],
                         "alias_source_record": alias["source_record"],
                         "canonical_source_record": canonical["source_record"]})
    return {"aliases": sorted(resolved, key=lambda a: a["alias_appid"]),
            "unresolved_candidates": unresolved,
            "policy": "Preserve every source AppID. Group matching source identities, reviewed official redirects and verified game configuration entries. Never merge by title alone or sum review counts. Canonical records supply the full genre list."}
