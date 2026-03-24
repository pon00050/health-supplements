"""
Extractor for I-0040 — 건강기능식품 기능성 원료인정현황.

Provides approval records for 개별인정형 ingredients: who applied,
when approved, company details, functionality description, and
daily intake as a single text field (DAY_INTK_CN).

Writes JSON files to 01_Data/raw/ingredient_approvals/.

Usage:
    python extract_ingredient_approvals.py [--force] [--sleep SECONDS]
"""
import json
import argparse
import time
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from _helpers import fetch_page, get_total_count, calculate_pages, get_api_key

SERVICE_ID = "I-0040"
DEFAULT_RAW_DIR = Path(__file__).parent.parent / "01_Data" / "raw" / "ingredient_approvals"


def parse_ingredient_approval_rows(rows: list[dict]) -> pd.DataFrame:
    """Parse raw API row dicts into a typed DataFrame."""
    df = pd.DataFrame(rows)
    if "HF_FNCLTY_MTRAL_RCOGN_NO" in df.columns:
        df["HF_FNCLTY_MTRAL_RCOGN_NO"] = df["HF_FNCLTY_MTRAL_RCOGN_NO"].astype(str)
    return df


def extract_ingredient_approvals(
    raw_dir: Path = DEFAULT_RAW_DIR,
    force: bool = False,
    sleep: float = 0.5,
) -> None:
    """Fetch all ingredient approval pages and write JSON files to raw_dir.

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
    extract_ingredient_approvals(force=args.force, sleep=args.sleep)
