"""Brief recovery guidance for ordinary argparse input errors."""

import argparse
import sys

from .cli_output import encodable_text


class GuidedArgumentParser(argparse.ArgumentParser):
    """Keep argparse parsing and exit codes, replacing verbose error usage dumps."""

    def __init__(self, *args, genre_help: str = "--list-genres", **kwargs):
        super().__init__(*args, **kwargs)
        self.genre_help = genre_help

    def _print_message(self, message, file=None):
        if message:
            stream = sys.stderr if file is None else file
            stream.write(encodable_text(message, stream))

    def error(self, message: str) -> None:
        missing_values = {
            "--genre": f"--genre requires a genre name. Example: --genre RPG. For choices, use {self.genre_help}.",
            "--n": "--n requires a positive whole number. Example: --n 10.",
            "--limit": "--limit requires a positive whole number. Example: --limit 1.",
            "--since-year": "--since-year requires a year in YYYY format (1900-2100). Example: --since-year 2015.",
            "--database": "--database requires the path to a prepared database.",
        }
        name, separator, detail = message.removeprefix("argument ").partition(": ")
        if separator and detail == "expected one argument":
            message = missing_values.get(name.split("/")[-1], message)
        elif name.split("/")[-1] == "--genre" and detail.endswith("See --list-genres for choices."):
            message = message.removesuffix("See --list-genres for choices.") + f"For choices, use {self.genre_help}."
        if message in {"the following arguments are required: query", "A game title is required."}:
            command = self.prog if self.prog.startswith("python ") else "python scripts/search_games.py"
            message = f'A game title is required. Example: {command} "Elden Ring" --limit 1.'
        elif message.startswith("unrecognized arguments:"):
            message = "Unknown argument(s):" + message.removeprefix("unrecognized arguments:")
        self.exit(2, f"Error: {message}\nUse {self.prog} --help for options.\n")
