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
from extract_manufacturers import parse_manufacturer_rows, extract_manufacturers
from extract_individual_ingredients import parse_indiv_ingredient_rows, extract_individual_ingredients
from extract_ingredient_approvals import parse_ingredient_approval_rows, extract_ingredient_approvals
from extract_raw_materials import parse_raw_material_rows, extract_raw_materials
from extract_sales_registry import parse_sales_registry_rows, extract_sales_registry
from extract_sanctions import parse_sanction_rows, extract_sanctions
from extract_recalls import parse_recall_rows, extract_recalls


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


# ── Manufacturer extractor (I-0020) ───────────────────────────────────────────

REQUIRED_MANUFACTURER_COLS = {"LCNS_NO", "BSSH_NM", "PRSDNT_NM", "INDUTY_NM", "PRMS_DT", "LOCP_ADDR"}

def test_manufacturer_schema_has_required_columns(sample_manufacturer_response):
    rows = sample_manufacturer_response["I-0020"]["row"]
    df = parse_manufacturer_rows(rows)
    assert REQUIRED_MANUFACTURER_COLS.issubset(set(df.columns))


def test_manufacturer_license_number_is_string(sample_manufacturer_response):
    rows = sample_manufacturer_response["I-0020"]["row"]
    df = parse_manufacturer_rows(rows)
    assert df["LCNS_NO"].dtype == object


def test_manufacturer_business_name_not_empty(sample_manufacturer_response):
    rows = sample_manufacturer_response["I-0020"]["row"]
    df = parse_manufacturer_rows(rows)
    assert df["BSSH_NM"].notna().all()


def test_manufacturer_idempotent_skip(tmp_data_dir, sample_manufacturer_response):
    """If output file exists and force=False, skip without fetching."""
    output_file = tmp_data_dir / "raw" / "manufacturers" / "page_001.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(sample_manufacturer_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_manufacturers.fetch_page") as mock_fetch, \
         patch("extract_manufacturers.get_total_count", return_value=1000):
        extract_manufacturers(raw_dir=tmp_data_dir / "raw" / "manufacturers", force=False)
        mock_fetch.assert_not_called()


# ── Individual ingredient extractor (I-0050) ──────────────────────────────────

REQUIRED_INDIV_INGREDIENT_COLS = {
    "HF_FNCLTY_MTRAL_RCOGN_NO", "DAY_INTK_LOWLIMIT", "DAY_INTK_HIGHLIMIT",
    "WT_UNIT", "RAWMTRL_NM", "PRIMARY_FNCLTY",
}

def test_indiv_ingredient_schema_has_required_columns(sample_indiv_ingredient_response):
    rows = sample_indiv_ingredient_response["I-0050"]["row"]
    df = parse_indiv_ingredient_rows(rows)
    assert REQUIRED_INDIV_INGREDIENT_COLS.issubset(set(df.columns))


def test_indiv_ingredient_intake_limits_are_numeric(sample_indiv_ingredient_response):
    rows = sample_indiv_ingredient_response["I-0050"]["row"]
    df = parse_indiv_ingredient_rows(rows)
    assert pd.api.types.is_float_dtype(df["DAY_INTK_LOWLIMIT"])
    assert pd.api.types.is_float_dtype(df["DAY_INTK_HIGHLIMIT"])


def test_indiv_ingredient_unit_not_empty(sample_indiv_ingredient_response):
    rows = sample_indiv_ingredient_response["I-0050"]["row"]
    df = parse_indiv_ingredient_rows(rows)
    assert df["WT_UNIT"].notna().all()
    assert (df["WT_UNIT"] != "").all()


def test_indiv_ingredient_idempotent_skip(tmp_data_dir, sample_indiv_ingredient_response):
    output_file = tmp_data_dir / "raw" / "individual_ingredients" / "page_001.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(sample_indiv_ingredient_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_individual_ingredients.fetch_page") as mock_fetch, \
         patch("extract_individual_ingredients.get_total_count", return_value=472):
        extract_individual_ingredients(raw_dir=tmp_data_dir / "raw" / "individual_ingredients", force=False)
        mock_fetch.assert_not_called()


# ── Ingredient approval extractor (I-0040) ────────────────────────────────────

REQUIRED_APPROVAL_COLS = {
    "HF_FNCLTY_MTRAL_RCOGN_NO", "PRMS_DT", "BSSH_NM", "APLC_RAWMTRL_NM",
    "FNCLTY_CN", "DAY_INTK_CN",
}

def test_ingredient_approval_schema_has_required_columns(sample_ingredient_approval_response):
    rows = sample_ingredient_approval_response["I-0040"]["row"]
    df = parse_ingredient_approval_rows(rows)
    assert REQUIRED_APPROVAL_COLS.issubset(set(df.columns))


def test_ingredient_approval_recognition_number_not_empty(sample_ingredient_approval_response):
    rows = sample_ingredient_approval_response["I-0040"]["row"]
    df = parse_ingredient_approval_rows(rows)
    assert df["HF_FNCLTY_MTRAL_RCOGN_NO"].notna().all()


def test_ingredient_approval_idempotent_skip(tmp_data_dir, sample_ingredient_approval_response):
    output_file = tmp_data_dir / "raw" / "ingredient_approvals" / "page_001.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(sample_ingredient_approval_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_ingredient_approvals.fetch_page") as mock_fetch, \
         patch("extract_ingredient_approvals.get_total_count", return_value=472):
        extract_ingredient_approvals(raw_dir=tmp_data_dir / "raw" / "ingredient_approvals", force=False)
        mock_fetch.assert_not_called()


# ── Raw materials extractor (C003) ────────────────────────────────────────────

REQUIRED_RAW_MATERIAL_COLS = {"PRDLST_REPORT_NO", "PRDLST_NM", "LCNS_NO", "RAWMTRL_NM", "PRIMARY_FNCLTY", "BSSH_NM"}


def test_raw_material_schema_has_required_columns(sample_raw_material_response):
    rows = sample_raw_material_response["C003"]["row"]
    df = parse_raw_material_rows(rows)
    assert REQUIRED_RAW_MATERIAL_COLS.issubset(set(df.columns))


def test_raw_material_report_no_not_empty(sample_raw_material_response):
    rows = sample_raw_material_response["C003"]["row"]
    df = parse_raw_material_rows(rows)
    assert df["PRDLST_REPORT_NO"].notna().all()
    assert (df["PRDLST_REPORT_NO"] != "").all()


def test_raw_material_idempotent_skip(tmp_data_dir, sample_raw_material_response):
    output_file = tmp_data_dir / "raw" / "raw_materials" / "page_001.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(sample_raw_material_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_raw_materials.fetch_page") as mock_fetch, \
         patch("extract_raw_materials.get_total_count", return_value=3):
        extract_raw_materials(raw_dir=tmp_data_dir / "raw" / "raw_materials", force=False)
        mock_fetch.assert_not_called()


# ── Sales registry extractor (I1290) ──────────────────────────────────────────

REQUIRED_SALES_REGISTRY_COLS = {"LCNS_NO", "BSSH_NM", "INDUTY_NM", "PRMS_DT", "LOCP_ADDR"}


def test_sales_registry_schema_has_required_columns(sample_sales_registry_response):
    rows = sample_sales_registry_response["I1290"]["row"]
    df = parse_sales_registry_rows(rows)
    assert REQUIRED_SALES_REGISTRY_COLS.issubset(set(df.columns))


def test_sales_registry_license_not_empty(sample_sales_registry_response):
    rows = sample_sales_registry_response["I1290"]["row"]
    df = parse_sales_registry_rows(rows)
    assert df["LCNS_NO"].notna().all()
    assert (df["LCNS_NO"] != "").all()


def test_sales_registry_idempotent_skip(tmp_data_dir, sample_sales_registry_response):
    output_file = tmp_data_dir / "raw" / "sales_registry" / "page_001.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(sample_sales_registry_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_sales_registry.fetch_page") as mock_fetch, \
         patch("extract_sales_registry.get_total_count", return_value=2):
        extract_sales_registry(raw_dir=tmp_data_dir / "raw" / "sales_registry", force=False)
        mock_fetch.assert_not_called()


# ── Sanctions extractor (I0470) ───────────────────────────────────────────────

REQUIRED_SANCTION_COLS = {"LCNS_NO", "DSPS_TYPECD_NM", "VILTCN", "DSPSCN", "DSPS_DCSNDT"}


def test_sanction_schema_has_required_columns(sample_sanction_response):
    rows = sample_sanction_response["I0470"]["row"]
    df = parse_sanction_rows(rows)
    assert REQUIRED_SANCTION_COLS.issubset(set(df.columns))


def test_sanction_date_not_empty(sample_sanction_response):
    rows = sample_sanction_response["I0470"]["row"]
    df = parse_sanction_rows(rows)
    assert df["DSPS_DCSNDT"].notna().all()
    assert (df["DSPS_DCSNDT"] != "").all()


def test_sanction_idempotent_skip(tmp_data_dir, sample_sanction_response):
    output_file = tmp_data_dir / "raw" / "sanctions" / "page_001.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(sample_sanction_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_sanctions.fetch_page") as mock_fetch, \
         patch("extract_sanctions.get_total_count", return_value=2):
        extract_sanctions(raw_dir=tmp_data_dir / "raw" / "sanctions", force=False)
        mock_fetch.assert_not_called()


# ── Recalls extractor (I0490) ─────────────────────────────────────────────────

REQUIRED_RECALL_COLS = {"PRDTNM", "RTRVLPRVNS", "BSSHNM", "LCNS_NO", "RTRVL_GRDCD_NM"}


def test_recall_schema_has_required_columns(sample_recall_response):
    rows = sample_recall_response["I0490"]["row"]
    df = parse_recall_rows(rows)
    assert REQUIRED_RECALL_COLS.issubset(set(df.columns))


def test_recall_product_name_not_empty(sample_recall_response):
    rows = sample_recall_response["I0490"]["row"]
    df = parse_recall_rows(rows)
    assert df["PRDTNM"].notna().all()
    assert (df["PRDTNM"] != "").all()


def test_recall_idempotent_skip(tmp_data_dir, sample_recall_response):
    output_file = tmp_data_dir / "raw" / "recalls" / "page_001.json"
    output_file.parent.mkdir(parents=True, exist_ok=True)
    output_file.write_text(json.dumps(sample_recall_response, ensure_ascii=False), encoding="utf-8")

    with patch("extract_recalls.fetch_page") as mock_fetch, \
         patch("extract_recalls.get_total_count", return_value=335):
        extract_recalls(raw_dir=tmp_data_dir / "raw" / "recalls", force=False)
        mock_fetch.assert_not_called()
