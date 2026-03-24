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

from transform import transform_dataset, generate_run_summary, enrich_ingredient_approvals, dedup_approvals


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


# ── enrich_ingredient_approvals ───────────────────────────────────────────────

def test_enrich_adds_parsed_intake_columns():
    """enrich_ingredient_approvals adds intk_low, intk_high, intk_unit, intk_component."""
    df = pd.DataFrame([
        {"DAY_INTK_CN": "은행잎 추출물로서 120 mg/일", "HF_FNCLTY_MTRAL_RCOGN_NO": "2006-1"},
        {"DAY_INTK_CN": "홍경천추출물로서 200~600 mg", "HF_FNCLTY_MTRAL_RCOGN_NO": "2005-23"},
        {"DAY_INTK_CN": ".", "HF_FNCLTY_MTRAL_RCOGN_NO": "2004-1"},
    ])
    result = enrich_ingredient_approvals(df)
    assert {"intk_low", "intk_high", "intk_unit", "intk_component"}.issubset(result.columns)
    assert result.loc[0, "intk_high"] == 120.0
    assert result.loc[0, "intk_unit"] == "mg"
    assert result.loc[0, "intk_component"] == "은행잎 추출물"
    assert result.loc[1, "intk_low"] == 200.0
    assert result.loc[1, "intk_high"] == 600.0
    import math
    assert math.isnan(result.loc[2, "intk_high"])


def test_dedup_keeps_latest_approval():
    """dedup_approvals keeps the record with the latest PRMS_DT per recognition number."""
    df = pd.DataFrame([
        {"HF_FNCLTY_MTRAL_RCOGN_NO": "2007-20", "PRMS_DT": "20071101", "DAY_INTK_CN": "old"},
        {"HF_FNCLTY_MTRAL_RCOGN_NO": "2007-20", "PRMS_DT": "20120515", "DAY_INTK_CN": "new"},
        {"HF_FNCLTY_MTRAL_RCOGN_NO": "2005-3",  "PRMS_DT": "20050211", "DAY_INTK_CN": "only"},
    ])
    result = dedup_approvals(df)
    assert len(result) == 2
    row_2007 = result[result["HF_FNCLTY_MTRAL_RCOGN_NO"] == "2007-20"].iloc[0]
    assert row_2007["DAY_INTK_CN"] == "new"


def test_generate_run_summary_contains_timestamp(tmp_data_dir):
    summary_path = tmp_data_dir / "processed" / "run_summary.json"
    generate_run_summary({"ingredients": 5}, summary_path)

    import json
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    assert "fetched_at" in summary
    assert len(summary["fetched_at"]) > 0
