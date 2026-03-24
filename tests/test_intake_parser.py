"""
Tests for 02_Pipeline/parse_intake.py

All test inputs are derived from actual DAY_INTK_CN values in ingredient_approvals.parquet.
"""
import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "02_Pipeline"))
from parse_intake import parse_intake_text


# ---------------------------------------------------------------------------
# Range with ？ separator (fullwidth question mark — most common in data)
# ---------------------------------------------------------------------------

def test_range_fullwidth_question():
    r = parse_intake_text('"식물스타놀 에스테르" 로서 2.5？3.4 g/일')
    assert r == {"low": 2.5, "high": 3.4, "unit": "g", "component": "식물스타놀 에스테르"}


# ---------------------------------------------------------------------------
# Range with ~ separator
# ---------------------------------------------------------------------------

def test_range_tilde():
    r = parse_intake_text('히알우론산나트륨으로서 120~240mg')
    assert r == {"low": 120.0, "high": 240.0, "unit": "mg", "component": "히알우론산나트륨"}


def test_range_tilde_with_spaces():
    r = parse_intake_text('홍경천추출물로서 200~600 mg')
    assert r == {"low": 200.0, "high": 600.0, "unit": "mg", "component": "홍경천추출물"}


# ---------------------------------------------------------------------------
# Range with ～ fullwidth tilde
# ---------------------------------------------------------------------------

def test_range_fullwidth_tilde():
    r = parse_intake_text('감마리놀렌산으로서 210 ～ 300 mg/일')
    assert r == {"low": 210.0, "high": 300.0, "unit": "mg", "component": "감마리놀렌산"}


# ---------------------------------------------------------------------------
# Range with ∼ tilde operator (no component)
# ---------------------------------------------------------------------------

def test_range_tilde_operator():
    r = parse_intake_text('160 ∼ 300 mg/일')
    assert r == {"low": 160.0, "high": 300.0, "unit": "mg", "component": None}


# ---------------------------------------------------------------------------
# Range with hyphen (no component)
# ---------------------------------------------------------------------------

def test_range_hyphen():
    r = parse_intake_text('300-500 mg/일')
    assert r == {"low": 300.0, "high": 500.0, "unit": "mg", "component": None}


# ---------------------------------------------------------------------------
# Range with comma inside number
# ---------------------------------------------------------------------------

def test_range_comma_number():
    r = parse_intake_text('총 (-)-HCA로서 750~2,800 mg/day')
    assert r == {"low": 750.0, "high": 2800.0, "unit": "mg", "component": "총 (-)-HCA"}


# ---------------------------------------------------------------------------
# Single value with component
# ---------------------------------------------------------------------------

def test_single_with_component():
    r = parse_intake_text('은행잎 추출물로서 120 mg/일')
    assert r == {"low": None, "high": 120.0, "unit": "mg", "component": "은행잎 추출물"}


# ---------------------------------------------------------------------------
# Single value without component
# ---------------------------------------------------------------------------

def test_single_no_component():
    r = parse_intake_text('500mg')
    assert r == {"low": None, "high": 500.0, "unit": "mg", "component": None}


def test_single_with_daily_suffix():
    r = parse_intake_text('1g/일')
    assert r == {"low": None, "high": 1.0, "unit": "g", "component": None}


# ---------------------------------------------------------------------------
# g unit
# ---------------------------------------------------------------------------

def test_g_unit_range():
    r = parse_intake_text('MSM로서 1.5~2.0g')
    assert r == {"low": 1.5, "high": 2.0, "unit": "g", "component": "MSM"}


def test_g_unit_single():
    r = parse_intake_text('로즈힙분말로서 5g/일')
    assert r == {"low": None, "high": 5.0, "unit": "g", "component": "로즈힙분말"}


# ---------------------------------------------------------------------------
# CFU unit — plain large number
# ---------------------------------------------------------------------------

def test_cfu_large_number():
    r = parse_intake_text('1,200,000,000 CFU / day')
    assert r is not None
    assert abs(r["high"] - 1.2e9) < 1
    assert r["unit"] == "CFU"
    assert r["low"] is None
    assert r["component"] is None


# ---------------------------------------------------------------------------
# Scientific notation ×10^N
# ---------------------------------------------------------------------------

def test_scientific_times_caret():
    r = parse_intake_text('2×10^9 CFU/일')
    assert r is not None
    assert r["high"] == pytest.approx(2e9)
    assert r["unit"] == "CFU"


def test_scientific_times_caret_single():
    r = parse_intake_text('1×10^10 CFU/일')
    assert r is not None
    assert r["high"] == pytest.approx(1e10)
    assert r["unit"] == "CFU"


# ---------------------------------------------------------------------------
# Korean numeral 억 (= 10^8)
# ---------------------------------------------------------------------------

def test_korean_eok_100():
    r = parse_intake_text('100억 CFU/일')
    assert r is not None
    assert r["high"] == pytest.approx(1e10)
    assert r["unit"] == "CFU"


def test_korean_eok_with_component():
    r = parse_intake_text('Bacillus coagulans Unique IS-2  생균으로써 20억 CFU이상')
    assert r is not None
    assert r["high"] == pytest.approx(2e9)
    assert r["unit"] == "CFU"
    assert r["component"] is not None
    assert "Bacillus coagulans" in r["component"]


def test_korean_eok_small():
    r = parse_intake_text('Latilactobacillus curvatus LB-P9 로서 50억 CFU/day')
    assert r is not None
    assert r["high"] == pytest.approx(5e9)
    assert r["unit"] == "CFU"


# ---------------------------------------------------------------------------
# IU unit
# ---------------------------------------------------------------------------

def test_iu_unit():
    r = parse_intake_text('500~1,00 IU/일 (SOD 활성으로서)')
    # "1,00" is malformed — parser must not crash; unit must be IU
    assert r is not None
    assert r["unit"] == "IU"


# ---------------------------------------------------------------------------
# mL / ml unit
# ---------------------------------------------------------------------------

def test_ml_unit():
    r = parse_intake_text('석류농축액으로서 40 ml/일')
    assert r == {"low": None, "high": 40.0, "unit": "ml", "component": "석류농축액"}


# ---------------------------------------------------------------------------
# μg unit
# ---------------------------------------------------------------------------

def test_microgram_unit():
    r = parse_intake_text('비오틴으로서 30 μg/일')
    assert r == {"low": None, "high": 30.0, "unit": "μg", "component": "비오틴"}


# ---------------------------------------------------------------------------
# Component qualifier variants: 로서 / 으로서 / 으로써 / 로써
# ---------------------------------------------------------------------------

def test_component_qualifier_eurosseo():
    r = parse_intake_text('Silymarin으로서 130mg')
    assert r is not None
    assert r["component"] == "Silymarin"


def test_component_qualifier_rosseo():
    r = parse_intake_text('쏘팔메토 열매추출물로서 320mg')
    assert r is not None
    assert r["component"] == "쏘팔메토 열매추출물"


def test_component_qualifier_eurosseo_sseo():
    r = parse_intake_text('코엔자임Q10으로써 90~100 mg/일')
    assert r is not None
    assert r["component"] == "코엔자임Q10"


def test_component_qualifier_rosseo_sseo():
    r = parse_intake_text('해국추출물로써 700mg/일')
    assert r is not None
    assert r["component"] == "해국추출물"


# ---------------------------------------------------------------------------
# /day suffix (English) treated same as /일
# ---------------------------------------------------------------------------

def test_day_suffix_english():
    r = parse_intake_text('홍경천추출물로서 200~600mg/day')
    assert r == {"low": 200.0, "high": 600.0, "unit": "mg", "component": "홍경천추출물"}


# ---------------------------------------------------------------------------
# Parenthesized value
# ---------------------------------------------------------------------------

def test_parenthesized():
    r = parse_intake_text('(Astaxanthin 으로서 6 mg/day)')
    assert r is not None
    assert r["high"] == 6.0
    assert r["unit"] == "mg"
    assert r["component"] is not None
    assert "Astaxanthin" in r["component"]


# ---------------------------------------------------------------------------
# 1E+10 / 1E+10 scientific format
# ---------------------------------------------------------------------------

def test_scientific_e_notation():
    r = parse_intake_text('1E+10 CFUs/day')
    assert r is not None
    assert r["high"] == pytest.approx(1e10)
    assert r["unit"] == "CFU"


# ---------------------------------------------------------------------------
# None cases — dot, empty, dash, text-only, truncated, standard reference
# ---------------------------------------------------------------------------

def test_dot_returns_none():
    assert parse_intake_text('.') is None


def test_empty_returns_none():
    assert parse_intake_text('') is None


def test_dash_returns_none():
    assert parse_intake_text('-') is None


def test_text_only_no_digit_returns_none():
    assert parse_intake_text('포스파티딜세린으로서') is None
    assert parse_intake_text('Silymarin') is None
    assert parse_intake_text('policosanol') is None


def test_truncated_cla_returns_none():
    text = '공액리놀레산(cis-9, trans-11 CLA, trans-10, cis-12 CLA, cis-9, cis-11 CLA, trans-9, trans-11 CLA 이성체의 합계량) 으로'
    assert parse_intake_text(text) is None


def test_standard_reference_returns_none():
    assert parse_intake_text('건강기능식품공전 II.4.8 프락토올리고당') is None
