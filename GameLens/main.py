"""Run GameLens from one command-line entry point."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.cli_output import print_text
from gamelens.cli_parser import GuidedArgumentParser
from gamelens.help_text import MAIN_GUIDE


def main() -> None:
    args = sys.argv[1:]
    if not args or args in (["--help"], ["-h"]):
        print_text(MAIN_GUIDE)
        return

    command, *options = args
    database = PROJECT / "data/processed/gamelens.sqlite3"
    prog = f"python main.py {command}"
    if command == "dashboard":
        from gamelens.dashboard_cli import dashboard_main

        dashboard_main(PROJECT, options, prog=prog)
    elif command == "charts":
        from gamelens.charts_cli import charts_main

        charts_main(database, PROJECT / "outputs/charts", options, prog=prog)
    elif command == "top":
        from gamelens.cli import top_main

        top_main(database, options, prog=prog)
    elif command == "search":
        from gamelens.cli import search_main

        search_main(database, options, prog=prog)
    else:
        parser = GuidedArgumentParser(prog="python main.py")
        parser.error(f"Unknown command: {command!r}. Choose dashboard, charts, top, or search.")


if __name__ == "__main__":
    main()
