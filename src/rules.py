"""
Combination-rule validation engine.

Validates ingredient intake quantities against I2710 (고시형) and
ingredient_approvals (개별인정형) daily intake limits.
"""
from dataclasses import dataclass
from enum import Enum

import pandas as pd

from src import db


class Status(str, Enum):
    PASS = "PASS"
    EXCEEDS_UPPER = "EXCEEDS_UPPER"
    BELOW_LOWER = "BELOW_LOWER"
    NO_LIMIT = "NO_LIMIT"
    UNKNOWN = "UNKNOWN"
    UNIT_MISMATCH = "UNIT_MISMATCH"


@dataclass
class ValidationResult:
    ingredient_name: str
    quantity: float
    unit: str
    status: Status
    reference_low: float | None
    reference_high: float | None
    reference_unit: str | None
    source: str | None       # "I2710" or "I-0040"
    matched_name: str | None


# ── Unit conversion ───────────────────────────────────────────────────────────

MASS_UNITS = {"mg", "g", "μg"}
CONVERSION_TO_MG = {"mg": 1.0, "g": 1000.0, "μg": 0.001}


def normalize_to_mg(quantity: float, unit: str) -> float | None:
    """Convert mass units to mg. Returns None if unit is not a mass unit."""
    factor = CONVERSION_TO_MG.get(unit)
    if factor is None:
        return None
    return quantity * factor


def units_compatible(unit_a: str, unit_b: str) -> bool:
    """Check if two units can be compared (same family)."""
    if unit_a in MASS_UNITS and unit_b in MASS_UNITS:
        return True
    return unit_a == unit_b


# ── Cache and loading ─────────────────────────────────────────────────────────

_cache: dict[str, pd.DataFrame] = {}


def _ensure_loaded() -> None:
    if "ingredients" not in _cache:
        _cache["ingredients"] = db.read_table("ingredients")
        _cache["approvals"] = db.read_table("ingredient_approvals")


def _reset_cache() -> None:
    """Clear cached DataFrames (for test isolation)."""
    _cache.clear()


# ── Lookup ────────────────────────────────────────────────────────────────────

def lookup_ingredient(name: str) -> tuple[dict | None, str | None]:
    """
    Look up ingredient by exact name match.

    Search order:
      1. I2710 PRDCT_NM
      2. ingredient_approvals APLC_RAWMTRL_NM
      3. ingredient_approvals intk_component

    Returns (reference_dict, source) or (None, None) if not found.
    reference_dict keys: low, high, unit, matched_name
    """
    _ensure_loaded()
    ingredients = _cache["ingredients"]
    approvals = _cache["approvals"]

    # 1. I2710 exact match
    match = ingredients[ingredients["PRDCT_NM"] == name]
    if len(match) > 0:
        row = match.iloc[0]
        low = row["DAY_INTK_LOWLIMIT"]
        high = row["DAY_INTK_HIGHLIMIT"]
        return {
            "low": None if pd.isna(low) else float(low),
            "high": None if pd.isna(high) else float(high),
            "unit": row["INTK_UNIT"],
            "matched_name": row["PRDCT_NM"],
        }, "I2710"

    # 2. Approvals — APLC_RAWMTRL_NM
    match = approvals[approvals["APLC_RAWMTRL_NM"] == name]
    if len(match) > 0:
        return _approval_to_ref(match.iloc[0]), "I-0040"

    # 3. Approvals — intk_component
    match = approvals[approvals["intk_component"] == name]
    if len(match) > 0:
        return _approval_to_ref(match.iloc[0]), "I-0040"

    return None, None


def _approval_to_ref(row) -> dict:
    low = row["intk_low"]
    high = row["intk_high"]
    unit = row["intk_unit"]
    return {
        "low": None if pd.isna(low) else float(low),
        "high": None if pd.isna(high) else float(high),
        "unit": None if (unit is None or (isinstance(unit, float) and pd.isna(unit))) else str(unit),
        "matched_name": row["APLC_RAWMTRL_NM"],
    }


# ── Validation ────────────────────────────────────────────────────────────────

def validate_ingredient(name: str, quantity: float, unit: str) -> ValidationResult:
    """Validate a single ingredient's quantity against reference limits."""
    ref, source = lookup_ingredient(name)

    if ref is None:
        return ValidationResult(
            ingredient_name=name, quantity=quantity, unit=unit,
            status=Status.UNKNOWN,
            reference_low=None, reference_high=None, reference_unit=None,
            source=None, matched_name=None,
        )

    ref_unit = ref["unit"]

    if ref["high"] is None:
        return ValidationResult(
            ingredient_name=name, quantity=quantity, unit=unit,
            status=Status.NO_LIMIT,
            reference_low=ref["low"], reference_high=None, reference_unit=ref_unit,
            source=source, matched_name=ref["matched_name"],
        )

    if ref_unit is not None and not units_compatible(unit, ref_unit):
        return ValidationResult(
            ingredient_name=name, quantity=quantity, unit=unit,
            status=Status.UNIT_MISMATCH,
            reference_low=ref["low"], reference_high=ref["high"], reference_unit=ref_unit,
            source=source, matched_name=ref["matched_name"],
        )

    # Normalize to common unit for comparison
    if unit in MASS_UNITS and ref_unit in MASS_UNITS:
        qty_cmp = normalize_to_mg(quantity, unit)
        high_cmp = normalize_to_mg(ref["high"], ref_unit)
        low_cmp = normalize_to_mg(ref["low"], ref_unit) if ref["low"] is not None else None
    else:
        # Same non-mass unit (CFU, IU, mL) — compare directly
        qty_cmp = quantity
        high_cmp = ref["high"]
        low_cmp = ref["low"]

    if qty_cmp > high_cmp:
        return ValidationResult(
            ingredient_name=name, quantity=quantity, unit=unit,
            status=Status.EXCEEDS_UPPER,
            reference_low=ref["low"], reference_high=ref["high"], reference_unit=ref_unit,
            source=source, matched_name=ref["matched_name"],
        )

    if low_cmp is not None and qty_cmp < low_cmp:
        return ValidationResult(
            ingredient_name=name, quantity=quantity, unit=unit,
            status=Status.BELOW_LOWER,
            reference_low=ref["low"], reference_high=ref["high"], reference_unit=ref_unit,
            source=source, matched_name=ref["matched_name"],
        )

    return ValidationResult(
        ingredient_name=name, quantity=quantity, unit=unit,
        status=Status.PASS,
        reference_low=ref["low"], reference_high=ref["high"], reference_unit=ref_unit,
        source=source, matched_name=ref["matched_name"],
    )


def validate_combination(
    ingredients: list[tuple[str, float, str]],
) -> list[ValidationResult]:
    """Validate a list of (ingredient_name, quantity, unit) tuples."""
    if not ingredients:
        return []
    _ensure_loaded()
    return [validate_ingredient(name, qty, unit) for name, qty, unit in ingredients]
