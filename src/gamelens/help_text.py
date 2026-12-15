"""Compact English help shared by the command-line entry points."""

MAIN_GUIDE = '''GameLens — Command Guide

  python main.py dashboard                      Open the local browser dashboard.
  python main.py charts                         Generate charts and insights.
  python main.py top -n 10                      Rank games by critic score.
  python main.py search "Baldur's Gate 3"        Search by game title.

Charts and rankings: -n N, -g GENRE, -y YEAR
Open the charts folder: python main.py charts --open
List genres: python main.py top --list-genres
Single search result: add --limit 1.
Command details: python main.py <command> --help'''

SEARCH_EXAMPLES = '''Single result: python scripts/search_games.py "Elden Ring" --limit 1
Exact titles rank first; --limit 1 is not exact-only matching.
More commands: python scripts/help.py'''

RANKING_EXAMPLES = '''Filter example: --n 10 --genre RPG --since-year 2015
Quote multiword genres: --genre "Early Access".
Search a game: python scripts/search_games.py "Elden Ring" --limit 1'''

COMMAND_GUIDE = '''GameLens — Command Guide
PC games from the Steam dataset.

Search a game
  python scripts/search_games.py "Elden Ring" --limit 1
  --limit N           Maximum matches (default: 20); use 1 for a single result.

Top N rankings
  python scripts/top_games.py [options]
  --n N               Number of games (default: 10).
  --genre "GENRE"     Match any assigned genre; omit for all games.
  --since-year YYYY   Include this release year and later.
  --list-genres       Show available genre labels.

Charts: python scripts/generate_charts.py [--n N] [--genre GENRE]
Checks: python scripts/run_tests.py [--real]
Add --help to a command for details. See README.md for setup and data preparation.'''
