"""
Extractor for I0060 — 업소 인허가 (manufacturer licenses, ~1,600 records).

Fetches all pages (2 max at 1,000/page) and writes JSON files to
01_Data/raw/licenses/.

Usage:
    python extract_licenses.py [--force] [--sleep SECONDS]
"""
import json
import argparse
import time
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from _helpers import fetch_page, get_total_count, calculate_pages, get_api_key

SERVICE_ID = "I0060"
DEFAULT_RAW_DIR = Path(__file__).parent.parent / "01_Data" / "raw" / "licenses"


def parse_license_rows(rows: list[dict]) -> pd.DataFrame:
    """Parse raw API row dicts into a typed DataFrame."""
    df = pd.DataFrame(rows)
    if "LCNS_NO" in df.columns:
        df["LCNS_NO"] = df["LCNS_NO"].astype(str)
    return df


def extract_licenses(
    raw_dir: Path = DEFAULT_RAW_DIR,
    force: bool = False,
    sleep: float = 0.5,
) -> None:
    """Fetch all license pages and write JSON files to raw_dir.

    Args:
        raw_dir: Destination directory for page JSON files.
        force:   If False, skip pages whose output file already exists.
        sleep:   Seconds to sleep between API requests.
    """
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)

    api_key = get_api_key()
    total = get_total_count(SERVICE_ID, api_key=api_key)
    pages = calculate_pages(total, page_size=1000)

    for i, (start, end) in enumerate(pages, start=1):
        out_file = raw_dir / f"page_{i:03d}.json"
        if out_file.exists() and not force:
            continue
        rows = fetch_page(SERVICE_ID, start, end, api_key=api_key)
        payload = {SERVICE_ID: {"total_count": str(total), "row": rows,
                                "RESULT": {"CODE": "INFO-000", "MSG": ""}}}
        out_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        if i < len(pages):
            time.sleep(sleep)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--sleep", type=float, default=0.5)
    args = parser.parse_args()
    extract_licenses(force=args.force, sleep=args.sleep)
