"""
Extractor for I0490 — 회수.판매중지 정보

Product recall and sales suspension records (335 records).
Joinable to I0030 on PRDLST_REPORT_NO and to I-0020 on LCNS_NO.
Output: 01_Data/raw/recalls/page_NNN.json
"""
import json
import argparse
import time
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from _helpers import fetch_page, get_total_count, calculate_pages, get_api_key

SERVICE_ID = "I0490"
DEFAULT_RAW_DIR = Path(__file__).parent.parent / "01_Data" / "raw" / "recalls"


def parse_recall_rows(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(rows)


def extract_recalls(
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
    parser = argparse.ArgumentParser(description="Extract I0490 recalls")
    parser.add_argument("--force", action="store_true", help="Overwrite existing pages")
    parser.add_argument("--sleep", type=float, default=0.5, help="Seconds between requests")
    args = parser.parse_args()
    extract_recalls(force=args.force, sleep=args.sleep)
