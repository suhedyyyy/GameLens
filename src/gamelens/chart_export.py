"""Save reusable chart Figures and structured insight reports locally."""

from __future__ import annotations

import json
import shutil
import tempfile
from pathlib import Path

import matplotlib

from .database import read_audit
from .insights import build_insights, insights_markdown
from .repository import GameRepository
from .visualization_data import ChartData
from .visualizations import (plot_genre_comparison, plot_metascore_distribution,
                             plot_release_years, plot_top_games, ranking_png_pixels)

CHART_BUILDERS = {"top_rated_games.png": plot_top_games, "genre_comparison.png": plot_genre_comparison,
                  "release_year_trends.png": plot_release_years,
                  "metascore_distribution.png": plot_metascore_distribution}
EXPORT_FILENAMES = (*CHART_BUILDERS, "insights.json", "insights.md")
MAX_RANKING_PIXELS = 50_000_000


def _validate_destinations(output_directory: Path) -> None:
    for name in EXPORT_FILENAMES:
        path = output_directory / name
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise OSError(f"Chart export destination must be a regular file or absent: {path}")


def _replace_exports(staging: Path, output_directory: Path) -> None:
    # Keep copies on the same filesystem, so restoring a file is an atomic rename.
    previous = Path(tempfile.mkdtemp(prefix=".gamelens-previous-", dir=output_directory))
    published: list[str] = []
    keep_previous = False
    try:
        for name in EXPORT_FILENAMES:
            target = output_directory / name
            if target.exists():
                shutil.copyfile(target, previous / name)
        for name in EXPORT_FILENAMES:
            (staging / name).replace(output_directory / name)
            published.append(name)
    except BaseException as exc:
        failed_restores = []
        for name in reversed(published):
            backup = previous / name
            target = output_directory / name
            try:
                if backup.exists():
                    backup.replace(target)
                else:
                    target.unlink(missing_ok=True)
            except OSError:
                failed_restores.append(name)
        if failed_restores:
            keep_previous = True
            raise OSError(
                f"Chart export failed and could not restore {', '.join(failed_restores)}. "
                f"Previous files are retained in {previous}."
            ) from exc
        raise
    finally:
        if not keep_previous:
            for backup in previous.iterdir():
                backup.unlink()
            previous.rmdir()


def _publish_exports(staging: Path, output_directory: Path) -> None:
    lock = output_directory / ".gamelens-export.lock"
    try:
        lock.touch(exist_ok=False)
    except FileExistsError as exc:
        raise OSError(f"Chart publication is already locked in {output_directory}. "
                      "Wait for the other export to finish and retry.") from exc
    try:
        _validate_destinations(output_directory)
        _replace_exports(staging, output_directory)
    finally:
        lock.unlink()


def export_charts(data: ChartData, output_directory: Path, repository: GameRepository,
                  dpi: int = 180) -> dict:
    if type(dpi) is not int or not 72 <= dpi <= 600:
        raise ValueError("dpi must be an integer between 72 and 600.")
    pixels = ranking_png_pixels(data, dpi)
    if pixels > MAX_RANKING_PIXELS:
        raise ValueError(
            f"The ranking PNG would use {pixels:,} pixels, above the {MAX_RANKING_PIXELS:,}-pixel limit. "
            "Use a smaller --n for charts, or use python main.py top or the dashboard for the full ranking."
        )
    output_directory = Path(output_directory)
    _validate_destinations(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)
    insights = build_insights(data)
    audit = read_audit(repository.database_path)
    insights["provenance"] = {"data_audit_run_id": audit["run_id"], "source": audit["source"],
                              "matplotlib": matplotlib.__version__, "png_dpi": dpi}
    with tempfile.TemporaryDirectory(prefix="charts-", dir=output_directory) as directory:
        staging = Path(directory)
        for name, builder in CHART_BUILDERS.items():
            figure = builder(data)
            try:
                figure.savefig(staging / name, dpi=dpi, facecolor=figure.get_facecolor())
            finally:
                figure.clear()
        (staging / "insights.json").write_text(json.dumps(insights, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        (staging / "insights.md").write_text(insights_markdown(insights), encoding="utf-8")
        _publish_exports(staging, output_directory)
    return insights
