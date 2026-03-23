"""
Transform: raw JSON pages → consolidated parquet files.

Reads all page_*.json files from a raw directory, concatenates them
into a single DataFrame, applies type normalization, and writes parquet.
Also writes a run_summary.json with record counts and timestamp.

Usage:
    python transform.py
"""
import json
import argparse
from datetime import datetime, timezone
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd

SERVICE_KEY_MAP = {
    "I2710": "I2710",
    "I0030": "I0030",
    "I0060": "I0060",
}

FLOAT_COLS = {
    "I2710": ["DAY_INTK_LOWLIMIT", "DAY_INTK_HIGHLIMIT"],
}


def transform_dataset(
    raw_dir: Path,
    service_key: str,
    output_path: Path,
) -> pd.DataFrame:
    """Read all JSON pages from raw_dir, consolidate, and write parquet.

    Args:
        raw_dir:      Directory containing page_*.json files.
        service_key:  API service ID key inside each JSON (e.g. 'I2710').
        output_path:  Destination parquet file path.

    Returns:
        The consolidated DataFrame.

    Raises:
        ValueError: If no JSON files are found in raw_dir.
    """
    raw_dir = Path(raw_dir)
    json_files = sorted(raw_dir.glob("page_*.json"))
    if not json_files:
        raise ValueError(f"No raw JSON files found in {raw_dir}")

    frames = []
    for json_file in json_files:
        data = json.loads(json_file.read_text(encoding="utf-8"))
        rows = data.get(service_key, {}).get("row", [])
        if rows:
            frames.append(pd.DataFrame(rows))

    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    # Numeric normalization
    for col in FLOAT_COLS.get(service_key, []):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    return df


def generate_run_summary(stats: dict[str, int], output_path: Path) -> None:
    """Write a JSON summary with record counts and a UTC timestamp.

    Args:
        stats:       Dict mapping dataset name → record count.
        output_path: Destination path for run_summary.json.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "record_counts": stats,
    }
    output_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from src._paths import RAW_DIR, PROCESSED_DIR

    datasets = [
        ("ingredients", "I2710"),
        ("products", "I0030"),
        ("licenses", "I0060"),
    ]

    stats = {}
    for name, service_key in datasets:
        raw_dir = RAW_DIR / name
        output_path = PROCESSED_DIR / f"{name}.parquet"
        try:
            df = transform_dataset(raw_dir=raw_dir, service_key=service_key, output_path=output_path)
            stats[name] = len(df)
            print(f"  {name}: {len(df):,} records → {output_path}")
        except ValueError as e:
            print(f"  {name}: skipped — {e}")
            stats[name] = 0

    summary_path = PROCESSED_DIR / "run_summary.json"
    generate_run_summary(stats, summary_path)
    print(f"\nRun summary written to {summary_path}")
