# GameLens — Visual Insights

PC games from the cleaned Steam source dataset.

## Selection

```json
{
  "platform": "PC",
  "source": "Cleaned Steam canonical catalog",
  "genre": "RPG",
  "since_year": null,
  "as_of_date": "2026-12-09"
}
```

## Top rated games

- Showing 17 of 944 eligible scored games (requested Top 17).
- The first displayed game is Disco Elysium - The Final Cut, with Metascore 97.
- Displayed scores range from 92 to 97; ties use normalized title and AppID.

## Genre comparison

- Comparison uses a fixed set of game-related labels and at least 30 scored games per group.
- A multi-genre game contributes once to every assigned genre; groups overlap and are not independent samples.
- Among 8 eligible groups, Massively Multiplayer has the highest mean (75.04), based on 49 scored games; its median is 76.00.

## Release-year record counts

- Release-year counts include 20,965 games, whether or not they have a critic score.
- Unknown release years excluded: 0; years after the reference year excluded: 0.
- The largest recorded count on the historical line is 4,228, in 2025.
- Separate observations with unverified coverage (2026: 8). These counts cannot establish a market decline.
- The input file was retrieved on 2026-12-09. The upstream coverage date is unverified.
- The counts describe records in the Steam snapshot. Source coverage may vary across all release years.

## Metascore distribution

- Valid critic Metascores cover 944 of 20,965 selected catalog games (4.50%).
- The most populated 10-point range(s): 71-80, with 404 games each (42.80% of scored games each).
- Mean is 74.85; median is 76.00. Median exceeds mean by 1.15 points.
- Missing scores and zero sentinels are excluded; the scored subset is not a representative sample of the complete catalog.

## All genre groups

Genres omitted from the comparison are retained here with a reason. Group samples overlap.

| Genre | Catalog games | Scored n | Mean | Median | Chart exclusion |
| --- | ---: | ---: | ---: | ---: | --- |
| Massively Multiplayer | 1100 | 49 | 75.04 | 76.00 | included |
| Adventure | 11911 | 467 | 75.01 | 76.00 | included |
| Strategy | 5642 | 267 | 74.85 | 76.00 | included |
| RPG | 20965 | 944 | 74.85 | 76.00 | included |
| Simulation | 4599 | 122 | 74.45 | 75.00 | included |
| Indie | 15103 | 528 | 74.00 | 75.00 | included |
| Action | 8361 | 468 | 73.89 | 75.00 | included |
| Casual | 6980 | 71 | 73.76 | 76.00 | included |
| Sports | 576 | 2 | 78.00 | 78.00 | below_minimum_scored_sample |
| Free To Play | 2406 | 39 | 74.59 | 75.00 | not_in_game_genre_comparison_set |
| Early Access | 2753 | 3 | 72.67 | 69.00 | not_in_game_genre_comparison_set |
| Violent | 78 | 3 | 71.00 | 74.00 | not_in_game_genre_comparison_set |
| Racing | 398 | 3 | 63.33 | 65.00 | below_minimum_scored_sample |
| Nudity | 23 | 1 | 54.00 | 54.00 | not_in_game_genre_comparison_set |
| Accounting | 2 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Animation & Modeling | 8 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Audio Production | 1 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Design & Illustration | 21 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Education | 8 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Game Development | 22 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Gore | 54 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Photo Editing | 3 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Sexual Content | 20 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Software Training | 3 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Utilities | 19 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Video Production | 2 | 0 | N/A | N/A | not_in_game_genre_comparison_set |
| Web Publishing | 7 | 0 | N/A | N/A | not_in_game_genre_comparison_set |

## Limitations

- Descriptive comparisons do not establish causation or statistical significance.
- Small groups below the disclosed threshold remain in the data report but are not compared in the genre chart.
- Source coverage and critic coverage are incomplete. Canonical aliases are excluded consistently.
