"""Explain why an empty ranking contains no results."""


def empty_ranking_message(matching_games: int) -> str:
    if not matching_games:
        return "No games match these filters."
    games = f"{matching_games:,} {'game' if matching_games == 1 else 'games'}"
    return (f"The selection contains {games} with no valid Metascores. "
            "Try an earlier release year or clear a filter.")
