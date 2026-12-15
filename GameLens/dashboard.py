"""Streamlit entry point for the local GameLens dashboard."""

import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT / "src"))

from gamelens.dashboard_app import default_database, render_dashboard

render_dashboard(default_database(PROJECT))
