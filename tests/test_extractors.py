"""
Tests for extractor scripts (02_Pipeline/extract_*.py)

Defines schema contracts and behavioural contracts.
All tests use fixtures and mocks — no real network calls.
"""
import json
import pytest
import pandas as pd
from pathlib import Path
from unittest.mock import patch

import sys
sys.path.insert(0, str(Path(__file__).parent.parent / "02_Pipeline"))

from extract_ingredients import parse_ingredient_rows, extract_ingredients
from extract_products import parse_product_rows, extract_products
from extract_licenses import parse_license_rows, extract_licenses


# ── Ingredient extractor (I2710) ──────────────────────────────────────────────

REQUIRED_INGREDIENT_COLS = {
    "PRDCT_NM", "DAY_INTK_LOWLIMIT", "DAY_INTK_HIGHLIMIT", "INTK_UNIT", "PRIMARY_FNCLTY",
}

def test_ingredient_schema_has_required_columns(sample_ingredient_response):
    rows = sample_ingredient_response["I2710"]["row"]
    df = parse_ingredient_rows(rows)
    assert REQUIRED_INGREDIENT_COLS.issubset(set(df.columns))


def test_ingredient_intake_limits_are_numeric(sample_ingredient_response):
    rows = sample_ingredient_response["I2710"]["row"]
    df = parse_ingredient_rows(rows)
    assert pd.api.types.is_float_dtype(df["DAY_INTK_LOWLIMIT"])
    assert pd.api.types.is_float_dtype(df["DAY_INTK_HIGHLIMIT"])


def test_ingredient_unit_not_empty(sample_ingredient_response):
    rows = sample_ingredient_response["I2710"]["row"]
    df = parse_ingredient_rows(rows)
    assert df["INTK_UNIT"].notna().all()
    assert (df["INTK_UNIT"] != "").all()


def test_ingredient_high_limit_gte_low_limit(sample_ingredient_response):
    rows = sample_ingredient_response["I2710"]["row"]
    df = parse_ingredient_rows(rows)
    assert (df["DAY_INTK_HIGHLIMIT"] >= df["DAY_INTK_LOWLIMIT"]).all()


def test_ingredient_idempotent_skip(tmp_data_dir, sample_ingredient_response):
    """If output file already exists and force=False, extractor skips without fetching."""
    output_file = tmp_data_dir / "raw" / "ingredients" / "page_001.json"
    output_file.write_text(json.dumps(sample_ingredient_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_ingredients.fetch_page") as mock_fetch, \
         patch("extract_ingredients.get_total_count", return_value=3):
        extract_ingredients(raw_dir=tmp_data_dir / "raw" / "ingredients", force=False)
        mock_fetch.assert_not_called()


# ── Product extractor (I0030) ─────────────────────────────────────────────────

REQUIRED_PRODUCT_COLS = {
    "PRDLST_NM", "BSSH_NM", "LCNS_NO", "PRIMARY_FNCLTY",
    "RAWMTRL_NM", "INDIV_RAWMTRL_NM", "PRMS_DT",
}

def test_product_schema_has_required_columns(sample_product_response):
    rows = sample_product_response["I0030"]["row"]
    df = parse_product_rows(rows)
    assert REQUIRED_PRODUCT_COLS.issubset(set(df.columns))


def test_product_pagination_calculates_45_pages():
    """44,642 records at 1,000 per page = 45 pages."""
    from _helpers import calculate_pages
    pages = calculate_pages(total_count=44642, page_size=1000)
    assert len(pages) == 45


def test_product_idempotent_skip(tmp_data_dir, sample_product_response):
    """If page file exists and force=False, skip without fetching."""
    output_file = tmp_data_dir / "raw" / "products" / "page_001.json"
    output_file.write_text(json.dumps(sample_product_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_products.fetch_page") as mock_fetch, \
         patch("extract_products.get_total_count", return_value=1000):
        extract_products(raw_dir=tmp_data_dir / "raw" / "products", force=False, sample=1)
        mock_fetch.assert_not_called()


def test_product_prdlst_nm_not_empty(sample_product_response):
    rows = sample_product_response["I0030"]["row"]
    df = parse_product_rows(rows)
    assert df["PRDLST_NM"].notna().all()


# ── License extractor (I0060) ─────────────────────────────────────────────────

REQUIRED_LICENSE_COLS = {"BSSH_NM", "LCNS_NO", "PRMS_DT", "ADDR", "INDUTY_NM"}

def test_license_schema_has_required_columns(sample_license_response):
    rows = sample_license_response["I0060"]["row"]
    df = parse_license_rows(rows)
    assert REQUIRED_LICENSE_COLS.issubset(set(df.columns))


def test_license_number_is_string(sample_license_response):
    rows = sample_license_response["I0060"]["row"]
    df = parse_license_rows(rows)
    assert df["LCNS_NO"].dtype == object  # string type in pandas


def test_license_business_name_not_empty(sample_license_response):
    rows = sample_license_response["I0060"]["row"]
    df = parse_license_rows(rows)
    assert df["BSSH_NM"].notna().all()


def test_license_idempotent_skip(tmp_data_dir, sample_license_response):
    """If output file exists and force=False, skip without fetching."""
    output_file = tmp_data_dir / "raw" / "licenses" / "page_001.json"
    output_file.write_text(json.dumps(sample_license_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_licenses.fetch_page") as mock_fetch, \
         patch("extract_licenses.get_total_count", return_value=1000):
        extract_licenses(raw_dir=tmp_data_dir / "raw" / "licenses", force=False)
        mock_fetch.assert_not_called()
