"""Explicit source schemas and the narrowly verified upstream header repair."""

from .errors import IngestionError

SOURCE_PAGE = "https://huggingface.co/datasets/zjgeritz/steam-games-dataset"
SOURCE_REVISION = "d1abdb05996c4e152b58eca127ff01b3c00d68e5"
BAD_HEADER = [
    "AppID", "Name", "Release date", "Estimated owners", "Peak CCU", "Required age",
    "Price", "DiscountDLC count", "About the game", "Supported languages",
    "Full audio languages", "Reviews", "Header image", "Website", "Support url",
    "Support email", "Windows", "Mac", "Linux", "Metacritic score", "Metacritic url",
    "User score", "Positive", "Negative", "Score rank", "Achievements", "Recommendations",
    "Notes", "Average playtime forever", "Average playtime two weeks", "Median playtime forever",
    "Median playtime two weeks", "Developers", "Publishers", "Categories", "Genres", "Tags",
    "Screenshots", "Movies",
]
ALIASES = {
    "appid": ("AppID", "appID"), "name": ("Name", "name"),
    "release_date": ("Release date", "release_date"), "genres": ("Genres", "genres"),
    "categories": ("Categories", "categories"),
    "metascore": ("Metacritic score", "metacritic_score"),
    "positive": ("Positive", "positive"), "negative": ("Negative", "negative"),
    "header_image": ("Header image", "header_image"),
    "metacritic_url": ("Metacritic url", "metacritic_url"),
}
OPTIONAL_FIELDS = {"positive", "negative", "header_image", "metacritic_url"}


def resolve_schema(header: list[str]) -> tuple[list[str], dict[str, str], list[dict]]:
    """Repair only the exact inspected 39-column upstream header, in memory."""
    repairs = []
    effective = list(header)
    if header == BAD_HEADER:
        effective[7:8] = ["Discount", "DLC count"]
        repairs.append({"code": "split_verified_discount_dlc_header",
                        "original": "DiscountDLC count", "replacement": ["Discount", "DLC count"],
                        "explanation": "The pinned upstream CSV has 39 header fields and 40 data fields. "
                        "The separate discount and dlc_count values were verified against games.json. "
                        "All record widths must match the repaired header; raw bytes are unchanged."})
    if not effective or any(not c.strip() for c in effective) or len(set(effective)) != len(effective):
        raise IngestionError("CSV header contains empty or duplicate column names.")
    mapping = {}
    for target, candidates in ALIASES.items():
        found = [c for c in candidates if c in effective]
        if len(found) > 1:
            raise IngestionError(f"Ambiguous source columns for {target}: {found}")
        if not found and target not in OPTIONAL_FIELDS:
            raise IngestionError(f"Required source column missing for {target}; expected one of {candidates}.")
        if found:
            mapping[target] = found[0]
    return effective, mapping, repairs
