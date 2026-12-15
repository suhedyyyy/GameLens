"""Launch the local dashboard with the current Python environment."""

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

from .cli_parser import GuidedArgumentParser


def port_number(value: str) -> int:
    try:
        port = int(value)
    except ValueError:
        port = 0
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("use a port from 1 to 65535.")
    return port


def dashboard_main(project: Path, argv: list[str], *, prog: str) -> None:
    parser = GuidedArgumentParser(prog=prog, description="Open the local GameLens dashboard.")
    parser.add_argument("--port", type=port_number, default=8501, help="Local port (default: 8501).")
    parser.add_argument("--no-browser", action="store_true", help="Start the server without opening a browser.")
    args = parser.parse_args(argv)
    if importlib.util.find_spec("streamlit") is None or importlib.util.find_spec("altair") is None:
        parser.exit(1, "Dashboard dependencies are missing. Run python -m pip install -r requirements.txt.\n")

    command = [sys.executable, "-m", "streamlit", "run", str(project / "dashboard.py"),
               "--server.address=127.0.0.1", f"--server.port={args.port}",
               f"--server.headless={str(args.no_browser).lower()}",
               "--server.fileWatcherType=none",
               "--browser.gatherUsageStats=false"]
    try:
        result = subprocess.run(command, cwd=project, check=False)
    except KeyboardInterrupt:
        return
    except OSError as exc:
        parser.exit(1, f"Could not start the dashboard: {exc}\n")
    if result.returncode:
        raise SystemExit(result.returncode)
