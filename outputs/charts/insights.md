# GameLens — Visual Insights

PC games from the cleaned Steam source dataset.

## Selection

```json
{
  "platform": "PC",
  "source": "Cleaned Steam canonical catalog",
  "genre": null,
  "since_year": null,
  "as_of_date": "2026-12-09"
}
```

## Top rated games

- Showing 13 of 4,193 eligible scored games (requested Top 13).
- The first displayed game is Disco Elysium - The Final Cut, with Metascore 97.
- Displayed scores range from 94 to 97; ties use normalized title and AppID.

## Genre comparison

- Comparison uses a fixed set of game-related labels and at least 30 scored games per group.
- A multi-genre game contributes once to every assigned genre; groups overlap and are not independent samples.
- Among 10 eligible groups, RPG has the highest mean (74.85), based on 944 scored games; its median is 76.00.

## Release-year record counts

- Release-year counts include 122,498 games, whether or not they have a critic score.
- Unknown release years excluded: 0; years after the reference year excluded: 0.
- The largest recorded count on the historical line is 24,970, in 2025.
- Separate observations with unverified coverage (2026: 84). These counts cannot establish a market decline.
- The input file was retrieved on 2026-12-09. The upstream coverage date is unverified.
- The counts describe records in the Steam snapshot. Source coverage may vary across all release years.

## Metascore distribution

- Valid critic Metascores cover 4,193 of 122,498 selected catalog games (3.42%).
- The most populated 10-point range(s): 71-80, with 1,739 games each (41.47% of scored games each).
- Mean is 73.81; median is 75.00. Median exceeds mean by 1.19 points.
- Missing scores and zero sentinels are excluded; the scored subset is not a representative sample of the complete catalog.

## All genre groups

Genres omitted from the comparison are retained here with a reason. Group samples overlap.

| Genre | Catalog games | Scored n | Mean | Median | Chart exclusion |
| --- | ---: | ---: | ---: | ---: | --- |
| RPG | 20965 | 944 | 74.85 | 76.00 | included |
| Massively Multiplayer | 2526 | 75 | 74.72 | 76.00 | included |
| Casual | 50196 | 582 | 73.99 | 75.00 | included |
| Adventure | 45106 | 1976 | 73.96 | 76.00 | included |
| Strategy | 22381 | 1035 | 73.89 | 75.00 | included |
| Action | 46154 | 2094 | 73.57 | 76.00 | included |
| Indie | 80612 | 2363 | 73.32 | 75.00 | included |
| Sports | 4871 | 113 | 73.24 | 75.00 | included |
| Simulation | 24093 | 645 | 72.67 | 74.00 | included |
| Racing | 4077 | 123 | 71.15 | 73.00 | included |
| Sexual Content | 88 | 2 | 74.00 | 74.00 | not_in_game_genre_comparison_set |
| Free To Play | 12162 | 94 | 73.89 | 75.00 | not_in_game_genre_comparison_set |
| Early Access | 11091 | 4 | 69.00 | 64.00 | not_in_game_genre_comparison_set |
| Nudity | 94 | 3 | 67.33 | 73.00 | not_in_game_genre_comparison_set |
| Violent | 413 | 6 | 65.67 | 66.00 | not_in_game_genre_comparison_set |
| Gore | 256 | 1 | 58.00 | 58.00 | not_in_game_genre_comparison_set |
| 360 Video | 1 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Accounting | 30 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Animation & Modeling | 477 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Audio Production | 225 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Design & Illustration | 580 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Documentary | 1 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Education | 461 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Episodic | 1 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Game Development | 320 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Movie | 2 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Photo Editing | 180 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Short | 1 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Software Training | 219 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Tutorial | 1 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Utilities | 1077 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Video Production | 338 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Web Publishing | 112 | 0 | N/A | N/A | not_in_game_genre_comparison_set |

## Limitations

- Descriptive comparisons do not establish causation or statistical significance.
- Small groups below the disclosed threshold remain in the data report but are not compared in the genre chart.
- Source coverage and critic coverage are incomplete. Canonical aliases are excluded consistently.
