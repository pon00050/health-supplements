"""
Extractor for I0030 — 품목제조신고 (product registry, 44,642 records).

Fetches all pages and writes one JSON file per page to
01_Data/raw/products/.

Usage:
    python extract_products.py [--force] [--sample N] [--sleep SECONDS]
"""
import json
import argparse
import time
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from _helpers import fetch_page, get_total_count, calculate_pages, get_api_key

SERVICE_ID = "I0030"
DEFAULT_RAW_DIR = Path(__file__).parent.parent / "01_Data" / "raw" / "products"


def parse_product_rows(rows: list[dict]) -> pd.DataFrame:
    """Parse raw API row dicts into a typed DataFrame."""
    df = pd.DataFrame(rows)
    return df


def extract_products(
    raw_dir: Path = DEFAULT_RAW_DIR,
    force: bool = False,
    sample: int | None = None,
    sleep: float = 0.5,
) -> None:
    """Fetch product pages and write JSON files to raw_dir.

    Args:
        raw_dir: Destination directory for page JSON files.
        force:   If False, skip pages whose output file already exists.
        sample:  Limit to this many pages (for dev/testing).
        sleep:   Seconds to sleep between API requests.
    """
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)

    api_key = get_api_key()
    total = get_total_count(SERVICE_ID, api_key=api_key)
    pages = calculate_pages(total, page_size=1000)

    if sample is not None:
        pages = pages[:sample]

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
    parser.add_argument("--sample", type=int, default=None)
    parser.add_argument("--sleep", type=float, default=0.5)
    args = parser.parse_args()
    extract_products(force=args.force, sample=args.sample, sleep=args.sleep)
