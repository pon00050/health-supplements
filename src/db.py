"""
DuckDB-over-parquet query layer.

All queries run against an in-memory DuckDB instance that reads
directly from parquet files. No persistent DuckDB file is created.
"""
import duckdb
import pandas as pd
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

import src._paths as _paths

PARQUET_TABLES = {
    "products": "products.parquet",
    "ingredients": "ingredients.parquet",
    "licenses": "licenses.parquet",
    "manufacturers": "manufacturers.parquet",
    "individual_ingredients": "individual_ingredients.parquet",
    "ingredient_approvals": "ingredient_approvals.parquet",
    "raw_materials": "raw_materials.parquet",
    "sales_registry": "sales_registry.parquet",
    "sanctions": "sanctions.parquet",
    "recalls": "recalls.parquet",
}


def query(sql: str, params: list | None = None) -> pd.DataFrame:
    """Execute a SQL query and return the result as a DataFrame.

    DuckDB functions like read_parquet() are available in the SQL.
    Positional parameters are passed as a list and substituted for '?'.
    """
    con = duckdb.connect()
    if params:
        return con.execute(sql, params).df()
    return con.execute(sql).df()


def read_table(name: str) -> pd.DataFrame:
    """Read a named parquet table from PROCESSED_DIR.

    Returns an empty DataFrame if the file does not exist.
    """
    parquet_file = _paths.PROCESSED_DIR / PARQUET_TABLES.get(name, f"{name}.parquet")
    if not parquet_file.exists():
        return pd.DataFrame()
    return query(f"SELECT * FROM read_parquet(?)", params=[str(parquet_file)])
