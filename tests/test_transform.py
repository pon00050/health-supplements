"""
Tests for 02_Pipeline/transform.py

Defines contracts for the raw JSON → consolidated parquet stage.
"""
import json
import pytest
import pandas as pd
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "02_Pipeline"))

from transform import transform_dataset, generate_run_summary


# ── transform_dataset ─────────────────────────────────────────────────────────

def test_transform_concatenates_pages(raw_ingredient_pages, tmp_data_dir):
    """3 rows × 2 pages = 6 rows in output parquet."""
    output_path = tmp_data_dir / "processed" / "ingredients.parquet"
    transform_dataset(
        raw_dir=raw_ingredient_pages,
        service_key="I2710",
        output_path=output_path,
    )
    df = pd.read_parquet(output_path)
    assert len(df) == 6


def test_transform_writes_parquet(raw_ingredient_pages, tmp_data_dir):
    output_path = tmp_data_dir / "processed" / "ingredients.parquet"
    transform_dataset(
        raw_dir=raw_ingredient_pages,
        service_key="I2710",
        output_path=output_path,
    )
    assert output_path.exists()
    assert output_path.stat().st_size > 0


def test_transform_intake_limits_are_float(raw_ingredient_pages, tmp_data_dir):
    output_path = tmp_data_dir / "processed" / "ingredients.parquet"
    transform_dataset(
        raw_dir=raw_ingredient_pages,
        service_key="I2710",
        output_path=output_path,
    )
    df = pd.read_parquet(output_path)
    assert pd.api.types.is_float_dtype(df["DAY_INTK_LOWLIMIT"])
    assert pd.api.types.is_float_dtype(df["DAY_INTK_HIGHLIMIT"])


def test_transform_handles_empty_raw_dir(tmp_data_dir):
    empty_dir = tmp_data_dir / "raw" / "empty"
    empty_dir.mkdir(parents=True)
    output_path = tmp_data_dir / "processed" / "empty.parquet"
    with pytest.raises(ValueError, match="No raw JSON files"):
        transform_dataset(
            raw_dir=empty_dir,
            service_key="I2710",
            output_path=output_path,
        )


# ── generate_run_summary ──────────────────────────────────────────────────────

def test_generate_run_summary_contains_record_counts(tmp_data_dir):
    summary_path = tmp_data_dir / "processed" / "run_summary.json"
    stats = {"ingredients": 5, "products": 100, "licenses": 50}
    generate_run_summary(stats, summary_path)

    import json
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert summary["record_counts"]["ingredients"] == 5
    assert summary["record_counts"]["products"] == 100


def test_generate_run_summary_contains_timestamp(tmp_data_dir):
    summary_path = tmp_data_dir / "processed" / "run_summary.json"
    generate_run_summary({"ingredients": 5}, summary_path)

    import json
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert "fetched_at" in summary
    assert len(summary["fetched_at"]) > 0
