"""Stable workspace paths, independent of the caller's working directory."""
import os
from pathlib import Path

ROOT = Path(os.environ.get("STOCK_ANALYSIS_HOME", Path(__file__).resolve().parents[2])).resolve()
REPORTS_DIR = ROOT / "reports" / "play_the_dip"
LOCAL_DIR = ROOT / "local"
DATA_DIR = ROOT / "data"
