"""
Tests for src/rules.py

Validates the combination-rule engine against I2710 (고시형) and
ingredient_approvals (개별인정형) intake limits.
"""
import pytest
import math
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rules import (
    Status,
    ValidationResult,
    normalize_to_mg,
    units_compatible,
    lookup_ingredient,
    validate_ingredient,
    validate_combination,
    _reset_cache,
)


@pytest.fixture(autouse=True)
def rules_data(tmp_path, monkeypatch):
    """Write test parquets and redirect PROCESSED_DIR."""
    # I2710 — 고시형 ingredients (5 rows)
    ingredients = pa.table({
        "PRDCT_NM": ["비타민 C", "비오틴", "아라비아검(아카시아검)", "프로바이오틱스", "베타카로틴"],
        "DAY_INTK_LOWLIMIT": [70.0, 0.009, 19.99, 1e8, 0.42],
        "DAY_INTK_HIGHLIMIT": [2000.0, 0.9, 20.01, 1e10, 7.0],
        "INTK_UNIT": ["mg", "mg", "g", "CFU", "mg"],
        "PRIMARY_FNCLTY": ["항산화", "대사", "배변활동", "장건강", "시각"],
        "SKLL_IX_IRDNT_RAWMTRL": ["", "", "아라비아검 추출", "", ""],
    })
    pq.write_table(ingredients, tmp_path / "ingredients.parquet")

    # ingredient_approvals — 개별인정형 (4 rows)
    approvals = pa.table({
        "HF_FNCLTY_MTRAL_RCOGN_NO": ["2025-64", "2006-1", "9999-1", "2005-23"],
        "APLC_RAWMTRL_NM": ["마르멜로추출물", "은행잎추출물", "테스트원료", "홍경천추출물"],
        "intk_low": [300.0, float("nan"), float("nan"), 200.0],
        "intk_high": [900.0, 120.0, float("nan"), 600.0],
        "intk_unit": ["mg", "mg", None, "mg"],
        "intk_component": [None, "은행잎 추출물", None, "홍경천추출물"],
        "FNCLTY_CN": ["관절건강", "혈행", "테스트", "스트레스"],
        "PRMS_DT": ["20250301", "20060213", "20240101", "20051213"],
    })
    pq.write_table(approvals, tmp_path / "ingredient_approvals.parquet")

    import src._paths as paths
    monkeypatch.setattr(paths, "PROCESSED_DIR", tmp_path)
    _reset_cache()
    yield
    _reset_cache()


# ── Group 1: Unit conversion helpers ──────────────────────────────────────────

def test_normalize_mg_to_mg():
    assert normalize_to_mg(500, "mg") == 500.0


def test_normalize_g_to_mg():
    assert normalize_to_mg(1.5, "g") == 1500.0


def test_normalize_ug_to_mg():
    assert normalize_to_mg(1000, "μg") == 1.0


def test_normalize_non_mass_returns_none():
    assert normalize_to_mg(1e9, "CFU") is None


def test_units_compatible_mass():
    assert units_compatible("mg", "g") is True
    assert units_compatible("μg", "mg") is True


def test_units_compatible_different_families():
    assert units_compatible("mg", "CFU") is False
    assert units_compatible("IU", "g") is False


def test_units_compatible_same_nonmass():
    assert units_compatible("CFU", "CFU") is True
    assert units_compatible("IU", "IU") is True


# ── Group 2: Lookup ────────────────────────────────────────────────────────────

def test_lookup_i2710_exact_match():
    ref, source = lookup_ingredient("비타민 C")
    assert source == "I2710"
    assert ref["high"] == 2000.0
    assert ref["unit"] == "mg"


def test_lookup_approval_by_aplc_name():
    ref, source = lookup_ingredient("마르멜로추출물")
    assert source == "I-0040"
    assert ref["high"] == 900.0


def test_lookup_approval_by_component():
    ref, source = lookup_ingredient("은행잎 추출물")
    assert source == "I-0040"
    assert ref["high"] == 120.0


def test_lookup_not_found():
    ref, source = lookup_ingredient("존재하지않는원료")
    assert ref is None
    assert source is None


# ── Group 3: PASS ─────────────────────────────────────────────────────────────

def test_validate_pass_within_range():
    r = validate_ingredient("비타민 C", 500, "mg")
    assert r.status == Status.PASS


def test_validate_pass_at_upper_boundary():
    r = validate_ingredient("비타민 C", 2000, "mg")
    assert r.status == Status.PASS


def test_validate_pass_at_lower_boundary():
    r = validate_ingredient("비타민 C", 70, "mg")
    assert r.status == Status.PASS


# ── Group 4: EXCEEDS_UPPER ────────────────────────────────────────────────────

def test_validate_exceeds_upper():
    r = validate_ingredient("비타민 C", 2500, "mg")
    assert r.status == Status.EXCEEDS_UPPER
    assert r.reference_high == 2000.0


def test_validate_exceeds_upper_approval():
    r = validate_ingredient("마르멜로추출물", 1000, "mg")
    assert r.status == Status.EXCEEDS_UPPER


# ── Group 5: BELOW_LOWER ──────────────────────────────────────────────────────

def test_validate_below_lower():
    r = validate_ingredient("비타민 C", 30, "mg")
    assert r.status == Status.BELOW_LOWER


# ── Group 6: Unit handling ────────────────────────────────────────────────────

def test_validate_unit_conversion_g_to_mg():
    # 1.5g = 1500mg, within 70–2000mg range
    r = validate_ingredient("비타민 C", 1.5, "g")
    assert r.status == Status.PASS


def test_validate_unit_mismatch():
    r = validate_ingredient("비타민 C", 500, "CFU")
    assert r.status == Status.UNIT_MISMATCH


def test_validate_cfu_exact_unit():
    r = validate_ingredient("프로바이오틱스", 1e9, "CFU")
    assert r.status == Status.PASS


# ── Group 7: Edge cases ───────────────────────────────────────────────────────

def test_validate_unknown_ingredient():
    r = validate_ingredient("존재하지않는원료", 500, "mg")
    assert r.status == Status.UNKNOWN
    assert r.source is None


def test_validate_no_limit():
    # 테스트원료 has NaN for both intk_low and intk_high
    r = validate_ingredient("테스트원료", 500, "mg")
    assert r.status == Status.NO_LIMIT


def test_validate_approval_no_low_limit():
    # 은행잎추출물: low=NaN, high=120mg. 50mg < 120 → PASS
    r = validate_ingredient("은행잎추출물", 50, "mg")
    assert r.status == Status.PASS


def test_validate_result_includes_reference_data():
    r = validate_ingredient("비타민 C", 500, "mg")
    assert r.reference_low == 70.0
    assert r.reference_high == 2000.0
    assert r.reference_unit == "mg"
    assert r.source == "I2710"
    assert r.matched_name == "비타민 C"


# ── Group 8: validate_combination integration ─────────────────────────────────

def test_validate_combination_multiple():
    results = validate_combination([
        ("비타민 C", 500, "mg"),
        ("마르멜로추출물", 1000, "mg"),
        ("존재하지않는원료", 100, "mg"),
    ])
    assert len(results) == 3
    assert results[0].status == Status.PASS
    assert results[1].status == Status.EXCEEDS_UPPER
    assert results[2].status == Status.UNKNOWN


def test_validate_combination_empty():
    results = validate_combination([])
    assert results == []
