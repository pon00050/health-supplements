"""
Extractor for I-0050 — 건강기능식품 개별인정형 정보.

Provides daily intake limits (low/high) for 개별인정형 ingredients —
the individually approved track, parallel in structure to I2710 (고시형).

Writes JSON files to 01_Data/raw/individual_ingredients/.

Usage:
    python extract_individual_ingredients.py [--force] [--sleep SECONDS]
"""
import json
import argparse
import time
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from _helpers import fetch_page, get_total_count, calculate_pages, get_api_key

SERVICE_ID = "I-0050"
DEFAULT_RAW_DIR = Path(__file__).parent.parent / "01_Data" / "raw" / "individual_ingredients"


def parse_indiv_ingredient_rows(rows: list[dict]) -> pd.DataFrame:
    """Parse raw API row dicts into a typed DataFrame."""
    df = pd.DataFrame(rows)
    for col in ("DAY_INTK_LOWLIMIT", "DAY_INTK_HIGHLIMIT"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype(float)
    return df


def extract_individual_ingredients(
    raw_dir: Path = DEFAULT_RAW_DIR,
    force: bool = False,
    sleep: float = 0.5,
) -> None:
    """Fetch all 개별인정형 ingredient pages and write JSON files to raw_dir.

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
    extract_individual_ingredients(force=args.force, sleep=args.sleep)
