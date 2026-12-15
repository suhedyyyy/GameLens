"""Display the command guide without requiring pandas or a database."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.help_text import COMMAND_GUIDE
from gamelens.cli_output import print_text
from gamelens.cli_parser import GuidedArgumentParser

if __name__ == "__main__":
    import argparse
    parser = GuidedArgumentParser(description=COMMAND_GUIDE, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.parse_args()
    print_text(COMMAND_GUIDE)
