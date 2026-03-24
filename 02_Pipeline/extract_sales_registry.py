"""
Extractor for I1290 — 건강기능식품판매업

Health functional food sales operator registry (123,018 records).
Includes 맞춤형판매업 operators — target customers for compliance tool.
Output: 01_Data/raw/sales_registry/page_NNN.json
"""
import json
import argparse
import time
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from _helpers import fetch_page, get_total_count, calculate_pages, get_api_key

SERVICE_ID = "I1290"
DEFAULT_RAW_DIR = Path(__file__).parent.parent / "01_Data" / "raw" / "sales_registry"


def parse_sales_registry_rows(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    if "LCNS_NO" in df.columns:
        df["LCNS_NO"] = df["LCNS_NO"].astype(str)
    return df


def extract_sales_registry(
    raw_dir: Path = DEFAULT_RAW_DIR,
    force: bool = False,
    sleep: float = 0.5,
) -> None:
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)

    api_key = get_api_key()
    total = get_total_count(SERVICE_ID, api_key=api_key)
    pages = calculate_pages(total)

    for i, (start, end) in enumerate(pages, start=1):
        out_file = raw_dir / f"page_{i:03d}.json"
        if out_file.exists() and not force:
            continue

        rows = fetch_page(SERVICE_ID, start, end, api_key=api_key)
        payload = {
            SERVICE_ID: {
                "total_count": str(total),
                "row": rows,
                "RESULT": {"CODE": "INFO-000", "MSG": ""},
            }
        }
        out_file.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")

        if i < len(pages):
            time.sleep(sleep)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extract I1290 sales registry")
    parser.add_argument("--force", action="store_true", help="Overwrite existing pages")
    parser.add_argument("--sleep", type=float, default=0.5, help="Seconds between requests")
    args = parser.parse_args()
    extract_sales_registry(force=args.force, sleep=args.sleep)
