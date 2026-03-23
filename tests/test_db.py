"""
Tests for src/db.py

Defines contracts for the DuckDB-over-parquet query layer.
"""
import pytest
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.db import query, read_table


# ── query ─────────────────────────────────────────────────────────────────────

def test_query_returns_dataframe():
    df = query("SELECT 1 AS x")
    assert isinstance(df, pd.DataFrame)
    assert "x" in df.columns
    assert df["x"].iloc[0] == 1


def test_query_with_multiple_columns():
    df = query("SELECT 42 AS num, 'hello' AS txt")
    assert df["num"].iloc[0] == 42
    assert df["txt"].iloc[0] == "hello"


# ── read_table ────────────────────────────────────────────────────────────────

def test_read_table_returns_dataframe(tmp_path, monkeypatch):
    # Write a minimal parquet file
    table = pa.table({"PRDCT_NM": ["비타민C"], "DAY_INTK_LOWLIMIT": [50.0], "INTK_UNIT": ["mg"]})
    parquet_path = tmp_path / "ingredients.parquet"
    pq.write_table(table, parquet_path)

    # Override PROCESSED_DIR to point at tmp_path
    import src._paths as paths
    monkeypatch.setattr(paths, "PROCESSED_DIR", tmp_path)

    df = read_table("ingredients")
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 1
    assert df["PRDCT_NM"].iloc[0] == "비타민C"


def test_read_table_missing_file_returns_empty(tmp_path, monkeypatch):
    """Missing parquet should return empty DataFrame, not raise."""
    import src._paths as paths
    monkeypatch.setattr(paths, "PROCESSED_DIR", tmp_path)

    df = read_table("nonexistent_table")
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 0


def test_join_products_licenses(tmp_path, monkeypatch):
    """Products and licenses should be joinable on LCNS_NO."""
    products = pa.table({
        "PRDLST_NM": ["제품A"],
        "LCNS_NO": ["20040015039"],
        "BSSH_NM": ["고려인삼과학"],
    })
    licenses = pa.table({
        "LCNS_NO": ["20040015039"],
        "BSSH_NM": ["고려인삼과학"],
        "INDUTY_NM": ["건강기능식품전문제조업"],
    })
    pq.write_table(products, tmp_path / "products.parquet")
    pq.write_table(licenses, tmp_path / "licenses.parquet")

    import src._paths as paths
    monkeypatch.setattr(paths, "PROCESSED_DIR", tmp_path)

    df = query(
        "SELECT p.PRDLST_NM, l.INDUTY_NM "
        "FROM read_parquet(?) AS p "
        "JOIN read_parquet(?) AS l ON p.LCNS_NO = l.LCNS_NO",
        params=[str(tmp_path / "products.parquet"), str(tmp_path / "licenses.parquet")],
    )
    assert len(df) == 1
    assert df["INDUTY_NM"].iloc[0] == "건강기능식품전문제조업"
