"""
Path constants for the health-supplements project.

All paths are overridable via environment variables so tests can
redirect to tmp directories without touching the real data.
"""
import os
from pathlib import Path

# Allow HS_PROJECT_ROOT to override in CI or when running from a non-standard location
PROJECT_ROOT = Path(os.environ.get("HS_PROJECT_ROOT", Path(__file__).parent.parent))

RAW_DIR = PROJECT_ROOT / "01_Data" / "raw"

# HS_DATA_DIR overrides the processed data directory (used in tests via monkeypatch)
PROCESSED_DIR = Path(os.environ.get("HS_DATA_DIR", PROJECT_ROOT / "01_Data" / "processed"))
