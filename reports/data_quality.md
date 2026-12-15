# GameLens data quality audit

Run ID: `8afe5b8e4d71026abeec1c7fbfa04b7981855e97708431e262631352da440ea5:1.2`

The raw CSV is immutable. All counts below were calculated from this preparation run.

## Source

Dataset: https://huggingface.co/datasets/zjgeritz/steam-games-dataset

File: `steam_games_full.csv` (389,154,219 bytes)

SHA-256: `8afe5b8e4d71026abeec1c7fbfa04b7981855e97708431e262631352da440ea5`

## Record reconciliation

| Measure | Count |
| --- | ---: |
| Raw records inspected | 122,611 |
| invalid_records_removed | 2 |
| duplicate_records_removed | 0 |
| retained_with_missing_metascore | 118,353 |
| excluded_only_from_score_analysis | 118,353 |
| unique_games | 122609 |
| sqlite_game_count | 122609 |
| games_with_metascore | 4256 |
| games_without_metascore | 118353 |
| metascore_coverage_percent | 3.471197057312269 |
| missing_release_year | 0 |
| missing_primary_genre | 8412 |
| normalized_genre_rows | 329315 |

Raw records = invalid removed + duplicate removed + final stored unique AppID records.

Missing optional values are retained. Exclusions from score analysis do not remove games from search.

Standard deviation in analysis uses the sample definition (ddof=1); fewer than two scored games returns null.

## Canonical PC catalog (Steam source)

Stored counts above include every retained source AppID. Catalog counts below exclude verified aliases while preserving their source rows and all genres.

```json
{
  "unique_games": 122498,
  "games_with_metascore": 4193,
  "games_without_metascore": 118305,
  "verified_aliases_excluded": 111,
  "metascore_coverage_percent": 3.422913027151463
}
```

## Verified identity resolution

```json
{
  "aliases": [
    {
      "alias_appid": 100,
      "canonical_appid": 80,
      "name": "Counter-Strike: Condition Zero",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/80/header.jpg?t=1745368574",
      "canonical_url": "https://store.steampowered.com/app/80/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 91251,
      "canonical_source_record": 89451
    },
    {
      "alias_appid": 659,
      "canonical_appid": 620,
      "name": "Portal 2",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/620/header.jpg?t=1745363004",
      "canonical_url": "https://store.steampowered.com/app/620/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 38310,
      "canonical_source_record": 111650,
      "official_redirect_verification": {
        "alias_appid": 659,
        "canonical_appid": 620,
        "evidence_kind": "reviewed_official_redirect",
        "evidence_url": "https://store.steampowered.com/app/659/",
        "canonical_url": "https://store.steampowered.com/app/620/",
        "verified_on": "2026-12-09",
        "reason": "The official Steam store redirects app 659 to app 620. Source title, release year, genres and critic score agree."
      }
    },
    {
      "alias_appid": 2130,
      "canonical_appid": 2100,
      "name": "Dark Messiah of Might & Magic",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2100/header.jpg?t=1765228880",
      "canonical_url": "https://store.steampowered.com/app/2100/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 37490,
      "canonical_source_record": 79894
    },
    {
      "alias_appid": 2525,
      "canonical_appid": 2520,
      "name": "Gumboy - Crazy Adventures™",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2520/22321ba326f675a29445c51daf27afbc3fe2ba20/header.jpg?t=1743179737",
      "canonical_url": "https://store.steampowered.com/app/2520/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 89915,
      "canonical_source_record": 84090
    },
    {
      "alias_appid": 2545,
      "canonical_appid": 2540,
      "name": "RIP - Trilogy™",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2540/header.jpg?t=1501868093",
      "canonical_url": "https://store.steampowered.com/app/2540/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 8140,
      "canonical_source_record": 108026
    },
    {
      "alias_appid": 2550,
      "canonical_appid": 2540,
      "name": "RIP - Trilogy™",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2540/header.jpg?t=1501868093",
      "canonical_url": "https://store.steampowered.com/app/2540/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 91456,
      "canonical_source_record": 108026
    },
    {
      "alias_appid": 4240,
      "canonical_appid": 4230,
      "name": "RACE - The WTCC Game",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4230/header.jpg?t=1478078220",
      "canonical_url": "https://store.steampowered.com/app/4230/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 79470,
      "canonical_source_record": 78930
    },
    {
      "alias_appid": 4932,
      "canonical_appid": 4920,
      "name": "Natural Selection 2",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4920/header.jpg?t=1747384807",
      "canonical_url": "https://store.steampowered.com/app/4920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 27702,
      "canonical_source_record": 108827
    },
    {
      "alias_appid": 6129,
      "canonical_appid": 6120,
      "name": "Shank",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/6120/header.jpg?t=1720817954",
      "canonical_url": "https://store.steampowered.com/app/6120/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 79825,
      "canonical_source_record": 73705
    },
    {
      "alias_appid": 8640,
      "canonical_appid": 8780,
      "name": "RACE On",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/8780/header.jpg?t=1457551366",
      "canonical_url": "https://store.steampowered.com/app/8780/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 105949,
      "canonical_source_record": 109293
    },
    {
      "alias_appid": 9219,
      "canonical_appid": 9200,
      "name": "RAGE",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/9200/header.jpg?t=1706806214",
      "canonical_url": "https://store.steampowered.com/app/9200/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 80982,
      "canonical_source_record": 14098
    },
    {
      "alias_appid": 10190,
      "canonical_appid": 10180,
      "name": "Call of Duty®: Modern Warfare® 2 (2009)",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/10180/header.jpg?t=1748044299",
      "canonical_url": "https://store.steampowered.com/app/10180/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 65136,
      "canonical_source_record": 101949
    },
    {
      "alias_appid": 12370,
      "canonical_appid": 1620,
      "name": "Jagged Alliance 2 Gold",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1620/header.jpg?t=1764098252",
      "canonical_url": "https://store.steampowered.com/app/1620/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 34475,
      "canonical_source_record": 27105
    },
    {
      "alias_appid": 12380,
      "canonical_appid": 1620,
      "name": "Jagged Alliance 2 Gold",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1620/header.jpg?t=1764098252",
      "canonical_url": "https://store.steampowered.com/app/1620/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 989,
      "canonical_source_record": 27105
    },
    {
      "alias_appid": 15280,
      "canonical_appid": 15320,
      "name": "IL-2 Sturmovik: 1946",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/15320/d2b2eabc7b9612dad560e60d009f7f0dd7c44fc1/header.jpg?t=1759141919",
      "canonical_url": "https://store.steampowered.com/app/15320/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 33027,
      "canonical_source_record": 24653
    },
    {
      "alias_appid": 17340,
      "canonical_appid": 17330,
      "name": "Crysis Warhead®",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/17330/header.jpg?t=1734377275",
      "canonical_url": "https://store.steampowered.com/app/17330/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 80700,
      "canonical_source_record": 14262
    },
    {
      "alias_appid": 18049,
      "canonical_appid": 18040,
      "name": "DeathSpank",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/18040/header.jpg?t=1615215099",
      "canonical_url": "https://store.steampowered.com/app/18040/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 103707,
      "canonical_source_record": 69852
    },
    {
      "alias_appid": 18450,
      "canonical_appid": 18430,
      "name": "Crazy Machines 1.5",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/18430/header.jpg?t=1447351615",
      "canonical_url": "https://store.steampowered.com/app/18430/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 46996,
      "canonical_source_record": 110050
    },
    {
      "alias_appid": 18460,
      "canonical_appid": 18430,
      "name": "Crazy Machines 1.5",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/18430/header.jpg?t=1447351615",
      "canonical_url": "https://store.steampowered.com/app/18430/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 3584,
      "canonical_source_record": 110050
    },
    {
      "alias_appid": 21110,
      "canonical_appid": 21090,
      "name": "F.E.A.R.",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/21090/header.jpg?t=1763566807",
      "canonical_url": "https://store.steampowered.com/app/21090/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 114363,
      "canonical_source_record": 64348
    },
    {
      "alias_appid": 21120,
      "canonical_appid": 21090,
      "name": "F.E.A.R.",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/21090/header.jpg?t=1763566807",
      "canonical_url": "https://store.steampowered.com/app/21090/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 36652,
      "canonical_source_record": 64348
    },
    {
      "alias_appid": 22360,
      "canonical_appid": 22350,
      "name": "BRINK",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/22350/header.jpg?t=1573221255",
      "canonical_url": "https://store.steampowered.com/app/22350/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 73811,
      "canonical_source_record": 73218
    },
    {
      "alias_appid": 22362,
      "canonical_appid": 22350,
      "name": "BRINK",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/22350/header.jpg?t=1573221255",
      "canonical_url": "https://store.steampowered.com/app/22350/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 118705,
      "canonical_source_record": 73218
    },
    {
      "alias_appid": 24043,
      "canonical_appid": 24010,
      "name": "Train Simulator Classic",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/24010/1323454fa36647dd6ee09f1f05c1e6e0d1d09d92/header.jpg?t=1765462008",
      "canonical_url": "https://store.steampowered.com/app/24010/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 91933,
      "canonical_source_record": 83991
    },
    {
      "alias_appid": 24049,
      "canonical_appid": 24010,
      "name": "Train Simulator Classic",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/24010/1323454fa36647dd6ee09f1f05c1e6e0d1d09d92/header.jpg?t=1765462008",
      "canonical_url": "https://store.steampowered.com/app/24010/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 33746,
      "canonical_source_record": 83991
    },
    {
      "alias_appid": 24058,
      "canonical_appid": 24010,
      "name": "Train Simulator Classic",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/24010/1323454fa36647dd6ee09f1f05c1e6e0d1d09d92/header.jpg?t=1765462008",
      "canonical_url": "https://store.steampowered.com/app/24010/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 64185,
      "canonical_source_record": 83991
    },
    {
      "alias_appid": 24085,
      "canonical_appid": 24010,
      "name": "Train Simulator Classic",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/24010/1323454fa36647dd6ee09f1f05c1e6e0d1d09d92/header.jpg?t=1765462008",
      "canonical_url": "https://store.steampowered.com/app/24010/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 115041,
      "canonical_source_record": 83991
    },
    {
      "alias_appid": 25860,
      "canonical_appid": 42890,
      "name": "Sword of the Stars: Complete Collection",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/42890/header.jpg?t=1710238345",
      "canonical_url": "https://store.steampowered.com/app/42890/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 20554,
      "canonical_source_record": 6518
    },
    {
      "alias_appid": 31109,
      "canonical_appid": 31100,
      "name": "Wallace & Gromit’s Grand Adventures",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/31100/header.jpg?t=1744374797",
      "canonical_url": "https://store.steampowered.com/app/31100/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 18813,
      "canonical_source_record": 87553
    },
    {
      "alias_appid": 31160,
      "canonical_appid": 31100,
      "name": "Wallace & Gromit’s Grand Adventures",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/31100/header.jpg?t=1744374797",
      "canonical_url": "https://store.steampowered.com/app/31100/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 39977,
      "canonical_source_record": 87553
    },
    {
      "alias_appid": 33229,
      "canonical_appid": 33220,
      "evidence_kind": "reviewed_steam_config",
      "evidence_url": "https://steamdb.info/sub/4260/apps/",
      "canonical_url": "https://store.steampowered.com/app/33220/",
      "verified_on": "2026-12-13",
      "expected_title": "Tom Clancy's Splinter Cell Conviction™",
      "alias_date": "Apr 29, 2010",
      "canonical_date": "Apr 27, 2010",
      "reason": "SteamDB lists 33229 as Config and 33220 as Game in the same package. Their source dates differ by two days. Count only the game.",
      "name": "Tom Clancy's Splinter Cell Conviction™",
      "alias_source_record": 111777,
      "canonical_source_record": 111510
    },
    {
      "alias_appid": 33530,
      "canonical_appid": 33520,
      "name": "Tropico Reloaded",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/33520/header.jpg?t=1755702270",
      "canonical_url": "https://store.steampowered.com/app/33520/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 122226,
      "canonical_source_record": 96972
    },
    {
      "alias_appid": 34019,
      "canonical_appid": 34010,
      "name": "Alpha Protocol™",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/34010/header.jpg?t=1719503483",
      "canonical_url": "https://store.steampowered.com/app/34010/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 108997,
      "canonical_source_record": 78036
    },
    {
      "alias_appid": 34330,
      "canonical_appid": 201270,
      "name": "Total War: SHOGUN 2",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/201270/header.jpg?t=1763649183",
      "canonical_url": "https://store.steampowered.com/app/201270/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 104513,
      "canonical_source_record": 72348
    },
    {
      "alias_appid": 34440,
      "canonical_appid": 3900,
      "name": "Sid Meier's Civilization® IV",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3900/header.jpg?t=1724341287",
      "canonical_url": "https://store.steampowered.com/app/3900/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 27596,
      "canonical_source_record": 87371
    },
    {
      "alias_appid": 34450,
      "canonical_appid": 3990,
      "name": "Civilization IV®: Warlords",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3990/header.jpg?t=1573064463",
      "canonical_url": "https://store.steampowered.com/app/3990/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 51897,
      "canonical_source_record": 79413
    },
    {
      "alias_appid": 34460,
      "canonical_appid": 8800,
      "name": "Civilization IV: Beyond the Sword",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/8800/header.jpg?t=1573063843",
      "canonical_url": "https://store.steampowered.com/app/8800/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 14107,
      "canonical_source_record": 3574
    },
    {
      "alias_appid": 34470,
      "canonical_appid": 16810,
      "name": "Sid Meier's Civilization IV: Colonization",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/16810/header.jpg?t=1573064277",
      "canonical_url": "https://store.steampowered.com/app/16810/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 99291,
      "canonical_source_record": 75431
    },
    {
      "alias_appid": 35010,
      "canonical_appid": 35140,
      "name": "Batman: Arkham Asylum Game of the Year Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/35140/header.jpg?t=1745966724",
      "canonical_url": "https://store.steampowered.com/app/35140/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 39443,
      "canonical_source_record": 25869
    },
    {
      "alias_appid": 35725,
      "canonical_appid": 35720,
      "name": "Trine 2: Complete Story",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/35720/header.jpg?t=1725007729",
      "canonical_url": "https://store.steampowered.com/app/35720/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 6871,
      "canonical_source_record": 107070
    },
    {
      "alias_appid": 37420,
      "canonical_appid": 37400,
      "name": "Time Gentlemen, Please! and Ben There, Dan That! Special Edition  Double Pack",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/37400/header.jpg?t=1447352433",
      "canonical_url": "https://store.steampowered.com/app/37400/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 116064,
      "canonical_source_record": 62330
    },
    {
      "alias_appid": 37970,
      "canonical_appid": 37960,
      "name": "Jewel Quest Pack",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/37960/header.jpg?t=1696534378",
      "canonical_url": "https://store.steampowered.com/app/37960/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 78531,
      "canonical_source_record": 115652
    },
    {
      "alias_appid": 37980,
      "canonical_appid": 37960,
      "name": "Jewel Quest Pack",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/37960/header.jpg?t=1696534378",
      "canonical_url": "https://store.steampowered.com/app/37960/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 76128,
      "canonical_source_record": 115652
    },
    {
      "alias_appid": 37990,
      "canonical_appid": 37960,
      "name": "Jewel Quest Pack",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/37960/header.jpg?t=1696534378",
      "canonical_url": "https://store.steampowered.com/app/37960/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 3229,
      "canonical_source_record": 115652
    },
    {
      "alias_appid": 38010,
      "canonical_appid": 38000,
      "name": "Mahjong Quest Collection",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/38000/header.jpg?t=1696534230",
      "canonical_url": "https://store.steampowered.com/app/38000/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 82876,
      "canonical_source_record": 78683
    },
    {
      "alias_appid": 38020,
      "canonical_appid": 38000,
      "name": "Mahjong Quest Collection",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/38000/header.jpg?t=1696534230",
      "canonical_url": "https://store.steampowered.com/app/38000/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 75773,
      "canonical_source_record": 78683
    },
    {
      "alias_appid": 39360,
      "canonical_appid": 39391,
      "name": "Freeze Tag Fun Pack #1",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/39391/header.jpg?t=1447352529",
      "canonical_url": "https://store.steampowered.com/app/39391/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 88959,
      "canonical_source_record": 31875
    },
    {
      "alias_appid": 42680,
      "canonical_appid": 115300,
      "name": "Call of Duty®: Modern Warfare® 3 (2011)",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/115300/header.jpg?t=1692032509",
      "canonical_url": "https://store.steampowered.com/app/115300/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 74543,
      "canonical_source_record": 31649
    },
    {
      "alias_appid": 42710,
      "canonical_appid": 42700,
      "name": "Call of Duty®: Black Ops",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/42700/header.jpg?t=1748040520",
      "canonical_url": "https://store.steampowered.com/app/42700/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 80548,
      "canonical_source_record": 51856
    },
    {
      "alias_appid": 47830,
      "canonical_appid": 47790,
      "name": "Medal of Honor™",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/47790/header.jpg?t=1738958945",
      "canonical_url": "https://store.steampowered.com/app/47790/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 100227,
      "canonical_source_record": 93054
    },
    {
      "alias_appid": 48173,
      "canonical_appid": 33230,
      "name": "Assassin's Creed 2",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/33230/header.jpg?t=1682004272",
      "canonical_url": "https://store.steampowered.com/app/33230/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 83438,
      "canonical_source_record": 63288
    },
    {
      "alias_appid": 50100,
      "canonical_appid": 8930,
      "name": "Sid Meier's Civilization® V",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/8930/header.jpg?t=1724341158",
      "canonical_url": "https://store.steampowered.com/app/8930/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 105918,
      "canonical_source_record": 10715
    },
    {
      "alias_appid": 50640,
      "canonical_appid": 50620,
      "name": "Darksiders™",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/50620/header.jpg?t=1732172873",
      "canonical_url": "https://store.steampowered.com/app/50620/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 81633,
      "canonical_source_record": 22025
    },
    {
      "alias_appid": 52003,
      "canonical_appid": 400,
      "name": "Portal",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/400/header.jpg?t=1745368554",
      "canonical_url": "https://store.steampowered.com/app/400/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 101981,
      "canonical_source_record": 104924
    },
    {
      "alias_appid": 63209,
      "canonical_appid": 63200,
      "name": "Monday Night Combat",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/63200/header.jpg?t=1447353796",
      "canonical_url": "https://store.steampowered.com/app/63200/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 11920,
      "canonical_source_record": 70593
    },
    {
      "alias_appid": 73230,
      "canonical_appid": 25990,
      "name": "Majesty Gold HD",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/25990/header.jpg?t=1713279683",
      "canonical_url": "https://store.steampowered.com/app/25990/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 112639,
      "canonical_source_record": 73589
    },
    {
      "alias_appid": 99830,
      "canonical_appid": 108800,
      "name": "Crysis 2 - Maximum Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/108800/header.jpg?t=1614961356",
      "canonical_url": "https://store.steampowered.com/app/108800/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 57722,
      "canonical_source_record": 35327
    },
    {
      "alias_appid": 202990,
      "canonical_appid": 202970,
      "name": "Call of Duty®: Black Ops II",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/202970/header.jpg?t=1748037715",
      "canonical_url": "https://store.steampowered.com/app/202970/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 66773,
      "canonical_source_record": 71266
    },
    {
      "alias_appid": 209170,
      "canonical_appid": 209160,
      "name": "Call of Duty®: Ghosts",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/209160/header.jpg?t=1748043672",
      "canonical_url": "https://store.steampowered.com/app/209160/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 72841,
      "canonical_source_record": 59060
    },
    {
      "alias_appid": 209660,
      "canonical_appid": 209650,
      "name": "Call of Duty®: Advanced Warfare - Gold Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/209650/header.jpg?t=1646762527",
      "canonical_url": "https://store.steampowered.com/app/209650/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 39582,
      "canonical_source_record": 70094
    },
    {
      "alias_appid": 213176,
      "canonical_appid": 212500,
      "name": "The Lord of the Rings Online™",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/212500/f88dcfdcd0ad3926d90491b31e1b5bcd8eb9a0f3/header_alt_assets_5.jpg?t=1764807180",
      "canonical_url": "https://store.steampowered.com/app/212500/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 21501,
      "canonical_source_record": 95743
    },
    {
      "alias_appid": 223870,
      "canonical_appid": 223810,
      "name": "Ys I & II Chronicles+",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/223810/header.jpg?t=1740512356",
      "canonical_url": "https://store.steampowered.com/app/223810/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 47098,
      "canonical_source_record": 116922
    },
    {
      "alias_appid": 234040,
      "canonical_appid": 214420,
      "name": "Gear Up",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/214420/header.jpg?t=1482258250",
      "canonical_url": "https://store.steampowered.com/app/214420/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 13447,
      "canonical_source_record": 70399
    },
    {
      "alias_appid": 300600,
      "canonical_appid": 214420,
      "name": "Gear Up",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/214420/header.jpg?t=1482258250",
      "canonical_url": "https://store.steampowered.com/app/214420/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 38053,
      "canonical_source_record": 70399
    },
    {
      "alias_appid": 307860,
      "canonical_appid": 242840,
      "name": "In Verbis Virtus",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/242840/header.jpg?t=1667037061",
      "canonical_url": "https://store.steampowered.com/app/242840/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 56930,
      "canonical_source_record": 63472
    },
    {
      "alias_appid": 323950,
      "canonical_appid": 266330,
      "name": "Ethan: Meteor Hunter",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/266330/header.jpg?t=1447359586",
      "canonical_url": "https://store.steampowered.com/app/266330/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 5500,
      "canonical_source_record": 70201
    },
    {
      "alias_appid": 349890,
      "canonical_appid": 320120,
      "name": "Meadowland",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/320120/header.jpg?t=1674791624",
      "canonical_url": "https://store.steampowered.com/app/320120/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 10867,
      "canonical_source_record": 74059
    },
    {
      "alias_appid": 366842,
      "canonical_appid": 311210,
      "name": "Call of Duty®: Black Ops III",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/311210/header.jpg?t=1748022663",
      "canonical_url": "https://store.steampowered.com/app/311210/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 100548,
      "canonical_source_record": 72952
    },
    {
      "alias_appid": 371040,
      "canonical_appid": 241910,
      "name": "Goodbye Deponia",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/241910/header.jpg?t=1734630505",
      "canonical_url": "https://store.steampowered.com/app/241910/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 80506,
      "canonical_source_record": 23602
    },
    {
      "alias_appid": 388520,
      "canonical_appid": 311210,
      "name": "Call of Duty®: Black Ops III",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/311210/header.jpg?t=1748022663",
      "canonical_url": "https://store.steampowered.com/app/311210/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 1550,
      "canonical_source_record": 72952
    },
    {
      "alias_appid": 404730,
      "canonical_appid": 240760,
      "name": "Wasteland 2: Director's Cut",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/240760/header.jpg?t=1686191412",
      "canonical_url": "https://store.steampowered.com/app/240760/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 1226,
      "canonical_source_record": 18850
    },
    {
      "alias_appid": 413730,
      "canonical_appid": 329790,
      "name": "Krosmaster Arena",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/329790/header.jpg?t=1546453699",
      "canonical_url": "https://store.steampowered.com/app/329790/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 100009,
      "canonical_source_record": 69297
    },
    {
      "alias_appid": 476620,
      "canonical_appid": 476600,
      "name": "Call of Duty®: WWII",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/476600/header.jpg?t=1751302904",
      "canonical_url": "https://store.steampowered.com/app/476600/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 66472,
      "canonical_source_record": 20581
    },
    {
      "alias_appid": 488821,
      "canonical_appid": 359550,
      "name": "Tom Clancy's Rainbow Six® Siege X",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/359550/04ce6157b86ce2f2b5436437c21fdf5b4c348270/header_alt_assets_17.jpg?t=1766176190",
      "canonical_url": "https://store.steampowered.com/app/359550/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 9188,
      "canonical_source_record": 40970
    },
    {
      "alias_appid": 488822,
      "canonical_appid": 359550,
      "name": "Tom Clancy's Rainbow Six® Siege X",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/359550/04ce6157b86ce2f2b5436437c21fdf5b4c348270/header_alt_assets_17.jpg?t=1766176190",
      "canonical_url": "https://store.steampowered.com/app/359550/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 10472,
      "canonical_source_record": 40970
    },
    {
      "alias_appid": 488823,
      "canonical_appid": 359550,
      "name": "Tom Clancy's Rainbow Six® Siege X",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/359550/04ce6157b86ce2f2b5436437c21fdf5b4c348270/header_alt_assets_17.jpg?t=1766176190",
      "canonical_url": "https://store.steampowered.com/app/359550/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 38816,
      "canonical_source_record": 40970
    },
    {
      "alias_appid": 488824,
      "canonical_appid": 359550,
      "name": "Tom Clancy's Rainbow Six® Siege X",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/359550/04ce6157b86ce2f2b5436437c21fdf5b4c348270/header_alt_assets_17.jpg?t=1766176190",
      "canonical_url": "https://store.steampowered.com/app/359550/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 78474,
      "canonical_source_record": 40970
    },
    {
      "alias_appid": 562040,
      "canonical_appid": 244450,
      "name": "Men of War: Assault Squad 2",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/244450/04f4d7d098911ac8a0831b2c10ba09fe14711833/header.jpg?t=1764074681",
      "canonical_url": "https://store.steampowered.com/app/244450/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 118740,
      "canonical_source_record": 112298
    },
    {
      "alias_appid": 652930,
      "canonical_appid": 652150,
      "name": "Oats Studios - Volume 1 Assets",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/652150/header.jpg?t=1500057853",
      "canonical_url": "https://store.steampowered.com/app/652150/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 109614,
      "canonical_source_record": 115055
    },
    {
      "alias_appid": 849160,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 60433,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849161,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 47652,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849162,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 61713,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849163,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 3622,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849164,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 101348,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849165,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 1180,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849166,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 43882,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849167,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 85577,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849168,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 73858,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849176,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 32516,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849177,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 56777,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849178,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 68,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849179,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 101948,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849186,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 78546,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 849200,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 30141,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 890030,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 27397,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 890031,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 116851,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 890032,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 119433,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 905320,
      "canonical_appid": 750920,
      "name": "Shadow of the Tomb Raider: Definitive Edition",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/750920/header.jpg?t=1765239925",
      "canonical_url": "https://store.steampowered.com/app/750920/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 115275,
      "canonical_source_record": 1609
    },
    {
      "alias_appid": 1449560,
      "canonical_appid": 412020,
      "name": "Metro Exodus",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/412020/header.jpg?t=1750772804",
      "canonical_url": "https://store.steampowered.com/app/412020/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 109902,
      "canonical_source_record": 28327
    },
    {
      "alias_appid": 1962391,
      "canonical_appid": 1811260,
      "name": "EA SPORTS™ FIFA 23",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1811260/header.jpg?t=1750187458",
      "canonical_url": "https://store.steampowered.com/app/1811260/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 78733,
      "canonical_source_record": 118905
    },
    {
      "alias_appid": 1962660,
      "canonical_appid": 3595230,
      "name": "Call of Duty®: Modern Warfare® II",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3595230/ce4d5e53b36cb9d3c4309d1df72bf8663bbbc7ef/header.jpg?t=1764711899",
      "canonical_url": "https://store.steampowered.com/app/3595230/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 2396,
      "canonical_source_record": 6468
    },
    {
      "alias_appid": 2380511,
      "canonical_appid": 2195250,
      "name": "EA SPORTS FC™ 24",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2195250/header.jpg?t=1752167366",
      "canonical_url": "https://store.steampowered.com/app/2195250/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 107039,
      "canonical_source_record": 69250
    },
    {
      "alias_appid": 2380512,
      "canonical_appid": 2195250,
      "name": "EA SPORTS FC™ 24",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2195250/header.jpg?t=1752167366",
      "canonical_url": "https://store.steampowered.com/app/2195250/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 106304,
      "canonical_source_record": 69250
    },
    {
      "alias_appid": 2380513,
      "canonical_appid": 2195250,
      "name": "EA SPORTS FC™ 24",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2195250/header.jpg?t=1752167366",
      "canonical_url": "https://store.steampowered.com/app/2195250/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 106598,
      "canonical_source_record": 69250
    },
    {
      "alias_appid": 2519060,
      "canonical_appid": 3595270,
      "name": "Call of Duty®: Modern Warfare® III",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3595270/7d0f21912a075c33bbb5ea558100e187ceb234ac/header.jpg?t=1764711750",
      "canonical_url": "https://store.steampowered.com/app/3595270/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 7908,
      "canonical_source_record": 90766
    },
    {
      "alias_appid": 2898330,
      "canonical_appid": 2669320,
      "name": "EA SPORTS FC™ 25",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2669320/ec3fb7747fd8080ef53d7686e0d98c5abe1f51f1/header.jpg?t=1752681627",
      "canonical_url": "https://store.steampowered.com/app/2669320/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 92889,
      "canonical_source_record": 91415
    },
    {
      "alias_appid": 2898350,
      "canonical_appid": 2669320,
      "name": "EA SPORTS FC™ 25",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2669320/ec3fb7747fd8080ef53d7686e0d98c5abe1f51f1/header.jpg?t=1752681627",
      "canonical_url": "https://store.steampowered.com/app/2669320/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 6768,
      "canonical_source_record": 91415
    },
    {
      "alias_appid": 2898360,
      "canonical_appid": 2669320,
      "name": "EA SPORTS FC™ 25",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2669320/ec3fb7747fd8080ef53d7686e0d98c5abe1f51f1/header.jpg?t=1752681627",
      "canonical_url": "https://store.steampowered.com/app/2669320/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 20985,
      "canonical_source_record": 91415
    },
    {
      "alias_appid": 3484390,
      "canonical_appid": 3405690,
      "name": "EA SPORTS FC™ 26",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3405690/2d96aa1b06e453cd62dae9029d412f19e61932c3/header.jpg?t=1765797265",
      "canonical_url": "https://store.steampowered.com/app/3405690/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 109657,
      "canonical_source_record": 101551
    },
    {
      "alias_appid": 3484440,
      "canonical_appid": 3405690,
      "name": "EA SPORTS FC™ 26",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3405690/2d96aa1b06e453cd62dae9029d412f19e61932c3/header.jpg?t=1765797265",
      "canonical_url": "https://store.steampowered.com/app/3405690/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 38308,
      "canonical_source_record": 101551
    },
    {
      "alias_appid": 3484530,
      "canonical_appid": 3405690,
      "name": "EA SPORTS FC™ 26",
      "evidence_kind": "matching_source_identity_metadata",
      "evidence_url": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3405690/2d96aa1b06e453cd62dae9029d412f19e61932c3/header.jpg?t=1765797265",
      "canonical_url": "https://store.steampowered.com/app/3405690/",
      "reason": "Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.",
      "alias_source_record": 28173,
      "canonical_source_record": 101551
    }
  ],
  "unresolved_candidates": [],
  "policy": "Preserve every source AppID. Group matching source identities, reviewed official redirects and verified game configuration entries. Never merge by title alone or sum review counts. Canonical records supply the full genre list."
}
```

## Cleaning steps

### 1. Raw inspection

A malformed CSV boundary or header can shift fields. Dates can then be mistaken for titles.

Inspect logical records with csv.reader in strict mode, including multiline fields. Reject wrong widths, malformed quoting and NUL bytes before pandas can discard field content.

```python
source = inspect_csv(source_path)
```

Source examples

```text
Original header fields: 39. Validated row width: 40.
```

Recorded result

```json
{
  "records_inspected": 122611,
  "header_repairs": [
    {
      "code": "split_verified_discount_dlc_header",
      "original": "DiscountDLC count",
      "replacement": [
        "Discount",
        "DLC count"
      ],
      "explanation": "The pinned upstream CSV has 39 header fields and 40 data fields. The separate discount and dlc_count values were verified against games.json. All record widths must match the repaired header; raw bytes are unchanged."
    }
  ]
}
```

### 2. Source schema validation

A merged source header can shift later values. Steam Categories and Genres describe different attributes.

Recognize the exact observed header and split its merged label in memory. pd.read_csv selects mapped columns and keeps strings and blanks for field-specific cleaning.

```python
effective, mapping, repairs = resolve_schema(header)
chunks = read_chunks(source, chunk_size=10_000)
```

Source examples

```text
DiscountDLC count → Discount | DLC count
```

Recorded result

```json
{
  "status": "passed",
  "mapping": {
    "appid": "AppID",
    "name": "Name",
    "release_date": "Release date",
    "genres": "Genres",
    "categories": "Categories",
    "metascore": "Metacritic score",
    "positive": "Positive",
    "negative": "Negative",
    "header_image": "Header image",
    "metacritic_url": "Metacritic url"
  }
}
```

### 3. Title normalization

Blank and control-character titles compromise search and display. Date-only titles can indicate a column shift.

Use str.strip to trim outer whitespace and reject invalid titles before accepting an AppID. Preserve display spelling. Unicode NFKC and case folding supply a separate search key.

```python
name = raw['name'].str.strip()
search_name = name.str.normalize('NFKC').str.casefold()
```

Source examples

```text
Record 44433 | '' → rejected (missing_title)
Record 110203 | 'Starlight Inception™\x99' → rejected (control_character_in_title)
```

Recorded result

```json
{
  "trimmed": 0,
  "missing": 1,
  "invalid": 1,
  "date_like": 0
}
```

### 4. Duplicate resolution

Repeated IDs and source aliases can double-count games. Matching titles alone do not establish identity.

Keep the first valid row per AppID across chunks. Resolve aliases using matching source metadata, reviewed redirects or verified configuration records. Preserve source AppIDs and their evidence in SQLite.

```python
valid = frame.loc[~frame['invalid']]
duplicates = valid['appid'].duplicated(keep='first')
```

Source examples

```text
'Portal 2' | source AppID 659 → canonical AppID 620. Both source rows reference the same Steam app image identity and match title, full release date, full genres, critic score and critic URL.
```

Recorded result

```json
{
  "verified_aliases_retained_but_excluded_from_catalog": 111,
  "identifier_groups": 0,
  "raw_excess_records": 0,
  "removed": 0
}
```

### 5. Release date processing

A malformed date or guessed year can put records into the wrong release-year group.

Use str.fullmatch for English month and ISO formats. Check each distinct candidate per chunk with datetime.date and map the years back to the rows. Missing or invalid dates stay null.

```python
date_text = raw['release_date'].str.strip()
year = release_years(date_text)
```

Source examples

```text
Record 1 | 'Aug 1, 2023' → 2023
```

Recorded result

```json
{
  "missing": 0,
  "invalid": 0
}
```

### 6. Genre processing

A record can have several genres or no genre. Using only one label loses valid filter matches.

Parse the source list, normalize whitespace and remove repeated normalized labels without changing their order. Derive the primary genre from the first valid label.

```python
genres = _genre_lists(raw['genres'])
primary = genres.str[0].astype('string[python]')
```

Source examples

```text
Record 16191 | 'Action,Adventure,Indie' → ['Action', 'Adventure', 'Indie']. Primary: Action.
Record 1 | blank → empty genre list.
```

Recorded result

```json
{
  "raw_missing": 8413,
  "final_missing": 8412
}
```

### 7. Metascore validation

A source critic score of zero is a missing-value marker. Treating it as a real score would distort averages and distributions.

Accept integral critic Metascores from 1 to 100. Keep unscored records searchable. Steam review counts remain separate.

```python
score = _integers(raw['metascore'].str.strip())
metascore = score.where(score.between(1, 100))
```

Source examples

```text
Record 1 | '0' → null
```

Recorded result

```json
{
  "raw_valid": 4256,
  "raw_blank_or_null_marker": 0,
  "raw_zero_marker": 118355,
  "raw_invalid": 0,
  "final_valid": 4256
}
```

### 8. Final validation

A parsed row can violate a cross-field rule. Unexplained record losses would make the cleaned count unreliable.

Validate IDs, title and genre keys, dates and score bounds. Reconcile raw and retained counts and check the source SHA-256 before publication.

```python
validation = validate_cleaned(frame)
source_hash = sha256_file(source_path)
```

Source examples

```text
122,611 raw rows − 2 invalid rows − 0 duplicate rows = 122,609 validated AppIDs.
```

Recorded result

```json
{
  "status": "passed",
  "records_validated": 122609,
  "checks": [
    "unique_valid_appids",
    "title_semantics",
    "search_key_alignment",
    "genre_origin",
    "primary_genre_derivation",
    "release_year_range",
    "critic_score_range",
    "review_counts"
  ]
}
```

### 9. SQLite persistence

A partly written database could make the dashboard disagree with the cleaning report.

Write a staged SQLite file, compare stored fields with the validated records, and check integrity and foreign keys before publication. Search and analytics read the canonical view.

```python
build_database(staged, frame, report)
staged.replace(database_path)
```

Source examples

```text
122,609 stored AppIDs → 122,498 entries in catalog_games.
```

Recorded result

```json
{
  "status": "passed",
  "game_count": 122609,
  "integrity_check": "ok",
  "foreign_key_violations": 0
}
```

## Raw column profile

| Column | Blank values | Blank rate |
| --- | ---: | ---: |
| AppID | 0 | 0.00% |
| Name | 1 | 0.00% |
| Release date | 0 | 0.00% |
| Estimated owners | 0 | 0.00% |
| Peak CCU | 0 | 0.00% |
| Required age | 0 | 0.00% |
| Price | 0 | 0.00% |
| Discount | 0 | 0.00% |
| DLC count | 0 | 0.00% |
| About the game | 8,449 | 6.89% |
| Supported languages | 0 | 0.00% |
| Full audio languages | 0 | 0.00% |
| Reviews | 110,541 | 90.16% |
| Header image | 81 | 0.07% |
| Website | 72,935 | 59.48% |
| Support url | 68,404 | 55.79% |
| Support email | 22,243 | 18.14% |
| Windows | 0 | 0.00% |
| Mac | 0 | 0.00% |
| Linux | 0 | 0.00% |
| Metacritic score | 0 | 0.00% |
| Metacritic url | 118,355 | 96.53% |
| User score | 0 | 0.00% |
| Positive | 0 | 0.00% |
| Negative | 0 | 0.00% |
| Score rank | 122,571 | 99.97% |
| Achievements | 0 | 0.00% |
| Recommendations | 0 | 0.00% |
| Notes | 100,152 | 81.68% |
| Average playtime forever | 0 | 0.00% |
| Average playtime two weeks | 0 | 0.00% |
| Median playtime forever | 0 | 0.00% |
| Median playtime two weeks | 0 | 0.00% |
| Developers | 8,431 | 6.88% |
| Publishers | 8,833 | 7.20% |
| Categories | 8,953 | 7.30% |
| Genres | 8,413 | 6.86% |
| Tags | 39,265 | 32.02% |
| Screenshots | 6,018 | 4.91% |
| Movies | 122,611 | 100.00% |

## Rejected records

```json
[
  {
    "source_record": 44433,
    "raw_appid": "396420",
    "raw_name": "",
    "disposition": "invalid_record_removed",
    "reasons": [
      "missing_title"
    ]
  },
  {
    "source_record": 110203,
    "raw_appid": "250720",
    "raw_name": "Starlight Inception™",
    "disposition": "invalid_record_removed",
    "reasons": [
      "control_character_in_title"
    ]
  }
]
```

The JSON report contains the complete rejection list; this document displays at most 50 records.

## Representative source-to-cleaned records

```json
[
  {
    "source_record": 1,
    "raw": {
      "appid": "2539430",
      "name": "Black Dragon Mage Playtest",
      "release_date": "Aug 1, 2023",
      "genres": "",
      "categories": "",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2539430/header.jpg?t=1699268702",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 1,
      "appid": 2539430,
      "name": "Black Dragon Mage Playtest",
      "search_name": "black dragon mage playtest",
      "primary_genre": null,
      "genre_key": null,
      "genres": [],
      "source_release_date": "Aug 1, 2023",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2539430/header.jpg?t=1699268702",
      "metacritic_url": "",
      "release_year": 2023,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 2,
    "raw": {
      "appid": "496350",
      "name": "Supipara - Chapter 1 Spring Has Come!",
      "release_date": "Jul 29, 2016",
      "genres": "Adventure",
      "categories": "Single-player,Steam Trading Cards,Steam Cloud,Family Sharing",
      "metascore": "0",
      "positive": "252",
      "negative": "3",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/496350/header.jpg?t=1725519097",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 2,
      "appid": 496350,
      "name": "Supipara - Chapter 1 Spring Has Come!",
      "search_name": "supipara - chapter 1 spring has come!",
      "primary_genre": "Adventure",
      "genre_key": "adventure",
      "genres": [
        "Adventure"
      ],
      "source_release_date": "Jul 29, 2016",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/496350/header.jpg?t=1725519097",
      "metacritic_url": "",
      "release_year": 2016,
      "metascore": null,
      "positive": 252,
      "negative": 3
    },
    "rejection": null
  },
  {
    "source_record": 3,
    "raw": {
      "appid": "1034400",
      "name": "Mystery Solitaire The Black Raven",
      "release_date": "May 6, 2019",
      "genres": "Casual",
      "categories": "Single-player,Family Sharing",
      "metascore": "0",
      "positive": "21",
      "negative": "3",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1034400/header.jpg?t=1687434115",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 3,
      "appid": 1034400,
      "name": "Mystery Solitaire The Black Raven",
      "search_name": "mystery solitaire the black raven",
      "primary_genre": "Casual",
      "genre_key": "casual",
      "genres": [
        "Casual"
      ],
      "source_release_date": "May 6, 2019",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1034400/header.jpg?t=1687434115",
      "metacritic_url": "",
      "release_year": 2019,
      "metascore": null,
      "positive": 21,
      "negative": 3
    },
    "rejection": null
  },
  {
    "source_record": 747,
    "raw": {
      "appid": "1444760",
      "name": "EXOTIUM - Episode 2",
      "release_date": "Jan 8, 2021",
      "genres": "Indie",
      "categories": "Single-player,Family Sharing",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1444760/header.jpg?t=1610113284",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 747,
      "appid": 1444760,
      "name": "EXOTIUM - Episode 2",
      "search_name": "exotium - episode 2",
      "primary_genre": "Indie",
      "genre_key": "indie",
      "genres": [
        "Indie"
      ],
      "source_release_date": "Jan 8, 2021",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1444760/header.jpg?t=1610113284",
      "metacritic_url": "",
      "release_year": 2021,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 1743,
    "raw": {
      "appid": "3528040",
      "name": "Monster Prom 4: Monster Con Playtest",
      "release_date": "Feb 16, 2025",
      "genres": "",
      "categories": "",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3528040/header.jpg?t=1739695007",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 1743,
      "appid": 3528040,
      "name": "Monster Prom 4: Monster Con Playtest",
      "search_name": "monster prom 4: monster con playtest",
      "primary_genre": null,
      "genre_key": null,
      "genres": [],
      "source_release_date": "Feb 16, 2025",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3528040/header.jpg?t=1739695007",
      "metacritic_url": "",
      "release_year": 2025,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 9362,
    "raw": {
      "appid": "613550",
      "name": "Brain-training Game – Cerevrum",
      "release_date": "Mar 28, 2017",
      "genres": "Education",
      "categories": "Tracked Controller Support,VR Only",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/613550/header.jpg?t=1491582817",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 9362,
      "appid": 613550,
      "name": "Brain-training Game – Cerevrum",
      "search_name": "brain-training game – cerevrum",
      "primary_genre": "Education",
      "genre_key": "education",
      "genres": [
        "Education"
      ],
      "source_release_date": "Mar 28, 2017",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/613550/header.jpg?t=1491582817",
      "metacritic_url": "",
      "release_year": 2017,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 16191,
    "raw": {
      "appid": "516550",
      "name": "Relativity",
      "release_date": "Aug 24, 2016",
      "genres": "Action,Adventure,Indie",
      "categories": "Single-player,Tracked Controller Support,VR Only,Family Sharing",
      "metascore": "0",
      "positive": "13",
      "negative": "1",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/516550/header.jpg?t=1485714039",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 16191,
      "appid": 516550,
      "name": "Relativity",
      "search_name": "relativity",
      "primary_genre": "Action",
      "genre_key": "action",
      "genres": [
        "Action",
        "Adventure",
        "Indie"
      ],
      "source_release_date": "Aug 24, 2016",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/516550/header.jpg?t=1485714039",
      "metacritic_url": "",
      "release_year": 2016,
      "metascore": null,
      "positive": 13,
      "negative": 1
    },
    "rejection": null
  },
  {
    "source_record": 18460,
    "raw": {
      "appid": "3326650",
      "name": "Clione's Bomb-Bomb Sweeper",
      "release_date": "Dec 3, 2024",
      "genres": "Casual,Early Access",
      "categories": "Single-player,Full controller support,Family Sharing",
      "metascore": "0",
      "positive": "9",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3326650/header.jpg?t=1733280706",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 18460,
      "appid": 3326650,
      "name": "Clione's Bomb-Bomb Sweeper",
      "search_name": "clione's bomb-bomb sweeper",
      "primary_genre": "Casual",
      "genre_key": "casual",
      "genres": [
        "Casual",
        "Early Access"
      ],
      "source_release_date": "Dec 3, 2024",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3326650/header.jpg?t=1733280706",
      "metacritic_url": "",
      "release_year": 2024,
      "metascore": null,
      "positive": 9,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 19611,
    "raw": {
      "appid": "1261280",
      "name": "No Exit : Torments of Hell",
      "release_date": "Mar 29, 2020",
      "genres": "Action,Adventure,Casual,Indie,Racing,RPG,Simulation,Strategy",
      "categories": "Single-player,Captions available,Stats,Family Sharing",
      "metascore": "0",
      "positive": "3",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1261280/header.jpg?t=1703011350",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 19611,
      "appid": 1261280,
      "name": "No Exit : Torments of Hell",
      "search_name": "no exit : torments of hell",
      "primary_genre": "Action",
      "genre_key": "action",
      "genres": [
        "Action",
        "Adventure",
        "Casual",
        "Indie",
        "Racing",
        "RPG",
        "Simulation",
        "Strategy"
      ],
      "source_release_date": "Mar 29, 2020",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1261280/header.jpg?t=1703011350",
      "metacritic_url": "",
      "release_year": 2020,
      "metascore": null,
      "positive": 3,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 27998,
    "raw": {
      "appid": "1904540",
      "name": "Football Manager 2023",
      "release_date": "Nov 8, 2022",
      "genres": "Simulation,Sports",
      "categories": "Single-player,Multi-player,Steam Achievements,Steam Cloud,Family Sharing",
      "metascore": "0",
      "positive": "17645",
      "negative": "2012",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1904540/header.jpg?t=1700157303",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 27998,
      "appid": 1904540,
      "name": "Football Manager 2023",
      "search_name": "football manager 2023",
      "primary_genre": "Simulation",
      "genre_key": "simulation",
      "genres": [
        "Simulation",
        "Sports"
      ],
      "source_release_date": "Nov 8, 2022",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1904540/header.jpg?t=1700157303",
      "metacritic_url": "",
      "release_year": 2022,
      "metascore": null,
      "positive": 17645,
      "negative": 2012
    },
    "rejection": null
  },
  {
    "source_record": 41300,
    "raw": {
      "appid": "555160",
      "name": "Pavlov",
      "release_date": "Dec 4, 2024",
      "genres": "Action,Indie",
      "categories": "Multi-player,PvP,Online PvP,Co-op,Online Co-op,Tracked Controller Support,VR Only",
      "metascore": "0",
      "positive": "35512",
      "negative": "4160",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/555160/header.jpg?t=1740613949",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 41300,
      "appid": 555160,
      "name": "Pavlov",
      "search_name": "pavlov",
      "primary_genre": "Action",
      "genre_key": "action",
      "genres": [
        "Action",
        "Indie"
      ],
      "source_release_date": "Dec 4, 2024",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/555160/header.jpg?t=1740613949",
      "metacritic_url": "",
      "release_year": 2024,
      "metascore": null,
      "positive": 35512,
      "negative": 4160
    },
    "rejection": null
  },
  {
    "source_record": 62378,
    "raw": {
      "appid": "3445570",
      "name": "The Last Shot: Arcades",
      "release_date": "Jun 26, 2025",
      "genres": "Casual,Indie",
      "categories": "Single-player,Steam Achievements,Full controller support,Camera Comfort,Playable without Timed Input,Stereo Sound,Family Sharing",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3445570/dfe8b45925e02ba92863153653d3856264f3ce7a/header.jpg?t=1765808836",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 62378,
      "appid": 3445570,
      "name": "The Last Shot: Arcades",
      "search_name": "the last shot: arcades",
      "primary_genre": "Casual",
      "genre_key": "casual",
      "genres": [
        "Casual",
        "Indie"
      ],
      "source_release_date": "Jun 26, 2025",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3445570/dfe8b45925e02ba92863153653d3856264f3ce7a/header.jpg?t=1765808836",
      "metacritic_url": "",
      "release_year": 2025,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 103705,
    "raw": {
      "appid": "2143490",
      "name": "霸王骰 Playtest",
      "release_date": "Sep 28, 2022",
      "genres": "",
      "categories": "",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2143490/header.jpg?t=1664387692",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 103705,
      "appid": 2143490,
      "name": "霸王骰 Playtest",
      "search_name": "霸王骰 playtest",
      "primary_genre": null,
      "genre_key": null,
      "genres": [],
      "source_release_date": "Sep 28, 2022",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2143490/header.jpg?t=1664387692",
      "metacritic_url": "",
      "release_year": 2022,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 103805,
    "raw": {
      "appid": "2839940",
      "name": "The Tomb of Corruption",
      "release_date": "Jul 11, 2024",
      "genres": "Action,RPG",
      "categories": "Single-player,Steam Achievements,Steam Cloud,Family Sharing",
      "metascore": "0",
      "positive": "5",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2839940/header.jpg?t=1728422631",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 103805,
      "appid": 2839940,
      "name": "The Tomb of Corruption",
      "search_name": "the tomb of corruption",
      "primary_genre": "Action",
      "genre_key": "action",
      "genres": [
        "Action",
        "RPG"
      ],
      "source_release_date": "Jul 11, 2024",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2839940/header.jpg?t=1728422631",
      "metacritic_url": "",
      "release_year": 2024,
      "metascore": null,
      "positive": 5,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 104086,
    "raw": {
      "appid": "1012370",
      "name": "Afterlife",
      "release_date": "Aug 21, 2019",
      "genres": "Indie",
      "categories": "Single-player,Tracked Controller Support,VR Only,Family Sharing",
      "metascore": "0",
      "positive": "4",
      "negative": "5",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1012370/header.jpg?t=1667227635",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 104086,
      "appid": 1012370,
      "name": "Afterlife",
      "search_name": "afterlife",
      "primary_genre": "Indie",
      "genre_key": "indie",
      "genres": [
        "Indie"
      ],
      "source_release_date": "Aug 21, 2019",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1012370/header.jpg?t=1667227635",
      "metacritic_url": "",
      "release_year": 2019,
      "metascore": null,
      "positive": 4,
      "negative": 5
    },
    "rejection": null
  },
  {
    "source_record": 122609,
    "raw": {
      "appid": "3522550",
      "name": "Adira Nusantara",
      "release_date": "Jan 3, 2026",
      "genres": "Action,Adventure,Casual,Early Access",
      "categories": "Single-player,Custom Volume Controls,Narrated Game Menus,Family Sharing",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3522550/b025bba3cc5198b50852cd7793701bcd30709126/header.jpg?t=1767501773",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 122609,
      "appid": 3522550,
      "name": "Adira Nusantara",
      "search_name": "adira nusantara",
      "primary_genre": "Action",
      "genre_key": "action",
      "genres": [
        "Action",
        "Adventure",
        "Casual",
        "Early Access"
      ],
      "source_release_date": "Jan 3, 2026",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3522550/b025bba3cc5198b50852cd7793701bcd30709126/header.jpg?t=1767501773",
      "metacritic_url": "",
      "release_year": 2026,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 122610,
    "raw": {
      "appid": "3680350",
      "name": "A Lenda de Niterói",
      "release_date": "Jan 4, 2026",
      "genres": "Action,Adventure,Casual,Indie",
      "categories": "Single-player,Full controller support,Family Sharing",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3680350/6f4979207395c3723bba7427e8d164d38941c1b8/header.jpg?t=1767572599",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 122610,
      "appid": 3680350,
      "name": "A Lenda de Niterói",
      "search_name": "a lenda de niterói",
      "primary_genre": "Action",
      "genre_key": "action",
      "genres": [
        "Action",
        "Adventure",
        "Casual",
        "Indie"
      ],
      "source_release_date": "Jan 4, 2026",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/3680350/6f4979207395c3723bba7427e8d164d38941c1b8/header.jpg?t=1767572599",
      "metacritic_url": "",
      "release_year": 2026,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  },
  {
    "source_record": 122611,
    "raw": {
      "appid": "4141790",
      "name": "[BEAT:KEEPER]",
      "release_date": "Jan 5, 2026",
      "genres": "Action,Indie,Free To Play",
      "categories": "Single-player,Partial Controller Support",
      "metascore": "0",
      "positive": "0",
      "negative": "0",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4141790/0985570af219a785e956fc72a5ebda137776ad33/header.jpg?t=1767660012",
      "metacritic_url": ""
    },
    "cleaned": {
      "source_record": 122611,
      "appid": 4141790,
      "name": "[BEAT:KEEPER]",
      "search_name": "[beat:keeper]",
      "primary_genre": "Action",
      "genre_key": "action",
      "genres": [
        "Action",
        "Indie",
        "Free To Play"
      ],
      "source_release_date": "Jan 5, 2026",
      "header_image": "https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/4141790/0985570af219a785e956fc72a5ebda137776ad33/header.jpg?t=1767660012",
      "metacritic_url": "",
      "release_year": 2026,
      "metascore": null,
      "positive": 0,
      "negative": 0
    },
    "rejection": null
  }
]
```

Samples include the beginning, end and a deterministic reservoir across the file. Every record is structurally and semantically inspected.

## Warnings

- High raw blank rate in Reviews: 90.16%
- High raw blank rate in Website: 59.48%
- High raw blank rate in Support url: 55.79%
- High raw blank rate in Metacritic url: 96.53%
- High raw blank rate in Score rank: 99.97%
- High raw blank rate in Notes: 81.68%
- High raw blank rate in Tags: 32.02%
- High raw blank rate in Movies: 100.00%
- Metascore coverage is below 10%; rankings describe the scored subset, not the full catalog.
