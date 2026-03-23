"""
Tests for 02_Pipeline/_helpers.py

These tests define the contract for the shared API utilities.
All tests use mocks — no real network calls.
"""
import pytest
from unittest.mock import patch, MagicMock
import requests

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "02_Pipeline"))

from _helpers import (
    build_api_url,
    get_api_key,
    extract_rows,
    get_total_count,
    calculate_pages,
    fetch_page,
)


# ── build_api_url ─────────────────────────────────────────────────────────────

def test_build_api_url_correct_structure():
    url = build_api_url("I2710", 1, 100, api_key="testkey")
    assert url == "http://openapi.foodsafetykorea.go.kr/api/testkey/I2710/json/1/100"


def test_build_api_url_default_key_is_sample(monkeypatch):
    monkeypatch.delenv("FOOD_SAFETY_API_KEY", raising=False)
    url = build_api_url("I0030", 1, 1000)
    assert "/sample/" in url


def test_build_api_url_uses_env_key(monkeypatch):
    monkeypatch.setenv("FOOD_SAFETY_API_KEY", "myrealapik3y")
    url = build_api_url("I0060", 1, 500)
    assert "/myrealapik3y/" in url


def test_build_api_url_encodes_pagination():
    url = build_api_url("I0030", 1001, 2000, api_key="k")
    assert url.endswith("/json/1001/2000")


# ── get_api_key ───────────────────────────────────────────────────────────────

def test_get_api_key_returns_sample_when_unset(monkeypatch):
    monkeypatch.delenv("FOOD_SAFETY_API_KEY", raising=False)
    assert get_api_key() == "sample"


def test_get_api_key_returns_env_value(monkeypatch):
    monkeypatch.setenv("FOOD_SAFETY_API_KEY", "realkey123")
    assert get_api_key() == "realkey123"


# ── extract_rows ──────────────────────────────────────────────────────────────

def test_extract_rows_returns_row_list(sample_ingredient_response):
    rows = extract_rows(sample_ingredient_response, "I2710")
    assert isinstance(rows, list)
    assert len(rows) == 3
    assert rows[0]["PRDCT_NM"] == "아라비아검(아카시아검)"


def test_extract_rows_returns_empty_list_when_no_rows(sample_empty_response):
    rows = extract_rows(sample_empty_response, "I2710")
    assert rows == []


def test_extract_rows_raises_on_error_code(sample_error_response):
    with pytest.raises(ValueError, match="ERROR-310"):
        extract_rows(sample_error_response, "I0050")


def test_extract_rows_korean_text_is_readable(sample_ingredient_response):
    rows = extract_rows(sample_ingredient_response, "I2710")
    # Korean characters must be decoded strings, not escaped sequences
    assert "아라비아" in rows[0]["PRDCT_NM"]
    assert "배변활동" in rows[0]["PRIMARY_FNCLTY"]


# ── get_total_count ───────────────────────────────────────────────────────────

def test_get_total_count_returns_int(sample_ingredient_response):
    with patch("_helpers.fetch_raw") as mock_fetch:
        mock_fetch.return_value = sample_ingredient_response
        count = get_total_count("I2710")
    assert count == 5
    assert isinstance(count, int)


def test_get_total_count_raises_on_error(sample_error_response):
    with patch("_helpers.fetch_raw") as mock_fetch:
        mock_fetch.return_value = sample_error_response
        with pytest.raises(ValueError):
            get_total_count("I0050")


# ── calculate_pages ───────────────────────────────────────────────────────────

def test_calculate_pages_exact_multiple():
    pages = calculate_pages(total_count=3000, page_size=1000)
    assert pages == [(1, 1000), (1001, 2000), (2001, 3000)]


def test_calculate_pages_with_remainder():
    pages = calculate_pages(total_count=44642, page_size=1000)
    assert len(pages) == 45
    assert pages[0] == (1, 1000)
    assert pages[-1] == (44001, 44642)


def test_calculate_pages_smaller_than_page_size():
    pages = calculate_pages(total_count=5, page_size=1000)
    assert pages == [(1, 5)]


def test_calculate_pages_empty():
    pages = calculate_pages(total_count=0, page_size=1000)
    assert pages == []


# ── fetch_page ────────────────────────────────────────────────────────────────

def test_fetch_page_returns_list_of_dicts(sample_ingredient_response):
    with patch("_helpers.fetch_raw") as mock_fetch:
        mock_fetch.return_value = sample_ingredient_response
        rows = fetch_page("I2710", 1, 3)
    assert isinstance(rows, list)
    assert all(isinstance(r, dict) for r in rows)


def test_fetch_page_retries_on_connection_error():
    with patch("_helpers.fetch_raw") as mock_fetch:
        mock_fetch.side_effect = [
            requests.exceptions.ConnectionError("timeout"),
            requests.exceptions.ConnectionError("timeout"),
            {"I2710": {"total_count": "1", "row": [{"PRDCT_NM": "test"}], "RESULT": {"CODE": "INFO-000"}}},
        ]
        rows = fetch_page("I2710", 1, 1, max_retries=3, base_delay=0)
    assert rows[0]["PRDCT_NM"] == "test"


def test_fetch_page_raises_after_max_retries():
    with patch("_helpers.fetch_raw") as mock_fetch:
        mock_fetch.side_effect = requests.exceptions.ConnectionError("always fails")
        with pytest.raises(requests.exceptions.ConnectionError):
            fetch_page("I2710", 1, 1, max_retries=2, base_delay=0)
