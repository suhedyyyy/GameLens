# Inspection of the pinned real source

Inspection date: 2026-12-09. Input was downloaded from the official [dataset repository](https://huggingface.co/datasets/zjgeritz/steam-games-dataset) at revision `d1abdb05996c4e152b58eca127ff01b3c00d68e5`. The immutable CSV is 389,154,219 bytes; verified SHA-256 is `8afe5b8e4d71026abeec1c7fbfa04b7981855e97708431e262631352da440ea5`.

## Header and source validation

The entire input was traversed with a strict CSV reader. It has 122,611 logical records, all with exactly 40 fields. Its header has 39 fields because `DiscountDLC count` merges the separate `Discount` and `DLC count` names. The preceding fields are AppID, Name, Release date, Estimated owners, Peak CCU, Required age and Price. The two separate values precede About the game. The production repair matches the whole inspected header, inserts only those two names in memory, and insists that all records match its 40-field result.

An independent bounded read of upstream `games.json` confirmed separate `discount` and `dlc_count` properties. For AppID 496350, discount is 65, DLC count is 0, title is `Supipara - Chapter 1 Spring Has Come!`, release date is `Jul 29, 2016`, genre is Adventure, and positive/negative review counts are 252/3. These match the repaired CSV mapping. The [dataset rows endpoint](https://datasets-server.huggingface.co/rows?dataset=zjgeritz%2Fsteam-games-dataset&config=default&split=train&offset=0&length=3) independently confirmed the first three records' core fields. These requests did not download a second full dataset.

The file contains quoted commas, long descriptions and zero NUL bytes. Preparation rejects NUL-containing fields before pandas parses the input. Genres and Categories are independent comma-separated fields. Genres do not contain a supplied primary classification. Dates use English month names. The source documentation explicitly defines critic score zero as no score; actual raw scores partition into 4,256 valid scores and 118,355 zero markers.

The dataset card's Parquet train split reports 124,146 examples. This CSV has 122,611; the upstream reason for that difference is unknown. This project's counts are measured from this specific CSV, not copied from the card.

## Representative records inspected across the source

| Logical record | AppID | Name | Source release date | Source Genres | Source critic score |
| ---: | ---: | --- | --- | --- | ---: |
| 1 | 2539430 | Black Dragon Mage Playtest | Aug 1, 2023 | missing | 0 |
| 2 | 496350 | Supipara - Chapter 1 Spring Has Come! | Jul 29, 2016 | Adventure | 0 |
| 25,000 | 1114630 | Dr. Tacocat | Apr 16, 2020 | Casual,Indie,Sports | 0 |
| 50,000 | 1327140 | Visciple29er | Jun 21, 2020 | Utilities | 0 |
| 62,073 | 2775870 | Stalked in Solitude | Mar 3, 2025 | Action,Adventure,Indie,Simulation | 0 |
| 75,000 | 3514820 | Crypt Keeper | Jul 15, 2025 | Action,Indie,Strategy | 0 |
| 100,000 | 592600 | PRO EVOLUTION SOCCER 2018 LITE | Nov 15, 2017 | Sports | 0 |
| 114,886 | 1245620 | ELDEN RING | Feb 24, 2022 | Action,RPG | 94 |

The automatically generated quality report additionally includes deterministic reservoir samples plus the first and final three records. Production validation inspects all rows, and the integration reader independently compares all retained core fields; sampling alone is not treated as proof of correct conversion.

## Dispositions and source limitations

- Logical record 44,433, AppID 396420: empty title, rejected.
- Logical record 110,203, AppID 250720: `Starlight Inception™` followed by U+0099, rejected under the control-character title rule. The original value remains in the JSON audit for review.
- Duplicate valid AppIDs: none.
- Missing raw Genres: 8,413; 8,412 retained games still lack genres after the invalid title rows are removed.
- Missing/invalid release dates: none in this specific CSV.
- Retained unique source AppIDs: 122,609; stored valid critic-score records: 4,256. After source identity resolution, the canonical PC catalog has 122,498 games and 4,193 scores. The 111 grouped source aliases remain stored; see the identity-resolution audit for every mapping.

The catalog contains software labels such as Utilities as well as game genres. They are preserved from Genres without inventing classifications or claiming the upstream catalog consists exclusively of games. The dataset is a historical source snapshot and is not refreshed automatically.
