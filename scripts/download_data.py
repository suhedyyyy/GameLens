"""Download the immutable official CSV without overwriting existing input."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

PROJECT = Path(__file__).resolve().parents[1]
DATASET = "zjgeritz/steam-games-dataset"
REVISION = "d1abdb05996c4e152b58eca127ff01b3c00d68e5"
SOURCE_PAGE = f"https://huggingface.co/datasets/{DATASET}"


def download(destination: Path, revision: str = REVISION, dry_run: bool = False) -> dict:
    """Verify upstream size/hash and publish a fully downloaded file atomically."""
    if destination.exists() and not dry_run:
        raise FileExistsError(f"Raw input already exists; it will not be overwritten: {destination}")
    if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
        raise ValueError("Use a full immutable 40-character revision hash.")
    api = f"https://huggingface.co/api/datasets/{DATASET}/revision/{revision}?blobs=true"
    with urlopen(api, timeout=60) as response:
        metadata = json.load(response)
    entry = next(item for item in metadata["siblings"] if item["rfilename"] == "games.csv")
    expected_size = entry.get("size")
    expected_hash = entry.get("lfs", {}).get("sha256")
    if not expected_size or not expected_hash:
        raise ValueError("Upstream did not supply the CSV size and SHA-256; download refused.")
    url = f"{SOURCE_PAGE}/resolve/{revision}/games.csv?download=true"
    result = {"dataset": DATASET, "source_page": SOURCE_PAGE, "revision": revision,
              "url": url, "expected_bytes": expected_size, "sha256": expected_hash,
              "license_as_declared": "CC-BY-4.0"}
    if dry_run:
        return result
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_suffix(destination.suffix + ".part")
    if partial.exists():
        raise FileExistsError(f"An incomplete download already exists. Inspect it before retrying: {partial}")
    digest = hashlib.sha256()
    downloaded = 0
    # Exclusive creation also prevents concurrent downloads to the same path.
    try:
        with urlopen(Request(url, headers={"User-Agent": "GameLens/0.1"}), timeout=120) as response:
            with partial.open("xb") as output:
                while block := response.read(1024 * 1024):
                    output.write(block)
                    digest.update(block)
                    downloaded += len(block)
                output.flush()
                os.fsync(output.fileno())
        if downloaded != expected_size or digest.hexdigest() != expected_hash:
            raise ValueError("Downloaded CSV size or SHA-256 does not match the pinned source.")
        if destination.exists():
            raise FileExistsError(f"Destination appeared during download: {destination}")
        partial.rename(destination)
    except Exception:
        # Keep the partial file for diagnosis; never interpret it as the source CSV.
        raise
    result["retrieved_at_utc"] = datetime.now(timezone.utc).isoformat()
    result["downloaded_bytes"] = downloaded
    destination.with_suffix(".source.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=PROJECT / "data/raw/steam_games_full.csv")
    parser.add_argument("--revision", default=REVISION)
    parser.add_argument("--dry-run", action="store_true", help="Inspect size/hash without downloading the CSV.")
    args = parser.parse_args()
    try:
        print(json.dumps(download(args.destination, args.revision, args.dry_run), indent=2))
    except (OSError, ValueError, KeyError, StopIteration) as exc:
        parser.exit(1, f"Download failed: {exc}\n")


if __name__ == "__main__":
    main()
