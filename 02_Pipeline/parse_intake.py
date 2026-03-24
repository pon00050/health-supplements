"""
Parser for I-0040 DAY_INTK_CN free-text intake limit field.

Extracts structured (low, high, unit, component) from Korean free-text values.
Returns None for unparseable, empty, or legitimately limit-free records.
"""

import re

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

# Units recognised (order matters — longer first to avoid partial matches)
_UNIT_PAT = r'(?:CFUs?|IU|mL|ml|mg|μg|g)'

# Range separators: ？ ~ ～ ∼ - –
_SEP_PAT = r'[？~～∼\u2013\-]'

# Component qualifiers
_QUALIFIER_PAT = r'(?:으로서|로서|으로써|로써)'

# Strings that mean "no limit on record" — return None immediately
_NULL_VALUES = {'', '.', '-', '–', '별도첨부', '별도 첨부', '-'}

# Scientific notation: 2×10^9, 1.2 X 10^9, 3x10^12, 1×E+10
_SCI_RE = re.compile(
    r'(\d+(?:\.\d+)?)\s*[×xX]\s*10\^(\d+)',
    re.IGNORECASE,
)

# E-notation: 1E+10, 1.0E+10, 1E10, 1×E+10
_E_RE = re.compile(
    r'(\d+(?:\.\d+)?)\s*[×xX]?\s*[Ee][+]?(\d+)',
)

# Korean numeral: 100억, 20억, 50만
_KOREAN_NUM_RE = re.compile(r'(\d+(?:\.\d+)?)\s*(억|만)')

# Number (possibly comma-separated): 1,200,000 or 750 or 2.5
_NUM_PAT = r'\d[\d,]*(?:\.\d+)?'

# Range: NUM SEP NUM UNIT
_RANGE_RE = re.compile(
    rf'({_NUM_PAT})\s*{_SEP_PAT}\s*({_NUM_PAT})\s*({_UNIT_PAT})(?:/(?:일|day|g일))?',
    re.IGNORECASE,
)

# Single: NUM UNIT
_SINGLE_RE = re.compile(
    rf'({_NUM_PAT})\s*({_UNIT_PAT})(?:/(?:일|day|g일))?',
    re.IGNORECASE,
)

# Component: everything before the qualifier (strips surrounding quotes)
_COMPONENT_RE = re.compile(
    r'^[\(\s]*["\u201c\u201d\u2018\u2019]?(.+?)["\u201c\u201d\u2018\u2019]?\s*' + _QUALIFIER_PAT,
    re.DOTALL,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _clean_number(s: str) -> float:
    """Remove commas and convert to float."""
    return float(s.replace(',', ''))


def _parse_scientific(text: str) -> float | None:
    """Try ×10^N and E+N patterns. Returns float or None."""
    m = _SCI_RE.search(text)
    if m:
        return float(m.group(1)) * (10 ** int(m.group(2)))
    m = _E_RE.search(text)
    if m:
        return float(m.group(1)) * (10 ** int(m.group(2)))
    return None


def _parse_korean_numeral(text: str) -> float | None:
    """Try Korean 억/만 numerals. Returns float or None."""
    m = _KOREAN_NUM_RE.search(text)
    if m:
        base = float(m.group(1))
        unit_ko = m.group(2)
        multiplier = 1e8 if unit_ko == '억' else 1e4
        return base * multiplier
    return None


def _extract_component(text: str) -> tuple[str | None, str]:
    """
    Extract component name (before qualifier) and return (component, remainder).
    Strips leading parens/whitespace from remainder.
    """
    m = _COMPONENT_RE.match(text.strip())
    if m:
        component = m.group(1).strip().strip('"\'')
        remainder = text[m.end():].strip()
        return component, remainder
    return None, text.strip()


def _normalise_unit(unit: str) -> str:
    """Normalise CFUs → CFU, keep everything else as-is."""
    if unit.upper().startswith('CFU'):
        return 'CFU'
    return unit


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_intake_text(text: str) -> dict | None:
    """
    Parse DAY_INTK_CN free text into a structured intake limit dict.

    Returns:
        {"low": float|None, "high": float, "unit": str, "component": str|None}
        or None if the text carries no parseable numeric limit.
    """
    if text is None:
        return None

    text = text.strip()

    # Null / stub values
    if text in _NULL_VALUES:
        return None

    # Strip outer parentheses: "(X)" → "X"
    if text.startswith('(') and text.endswith(')'):
        text = text[1:-1].strip()

    # Extract component qualifier (로서 / 으로서 / etc.)
    component, remainder = _extract_component(text)

    # If the component extraction left no numeric content in the remainder,
    # the qualifier was in a parenthetical suffix (e.g. "(SOD 활성으로서)") — fall back.
    if component is not None and not re.search(r'\d', remainder):
        component = None
        remainder = text.strip()

    # --- Try Korean numeral + CFU unit ---
    # Must come before plain numeric so "100억 CFU" doesn't confuse _SINGLE_RE
    ko_val = _parse_korean_numeral(remainder)
    if ko_val is not None:
        unit_m = re.search(_UNIT_PAT, remainder, re.IGNORECASE)
        unit = _normalise_unit(unit_m.group(0)) if unit_m else 'CFU'
        return {"low": None, "high": ko_val, "unit": unit, "component": component}

    # --- Try scientific notation + unit ---
    sci_val = _parse_scientific(remainder)
    if sci_val is not None:
        unit_m = re.search(_UNIT_PAT, remainder, re.IGNORECASE)
        unit = _normalise_unit(unit_m.group(0)) if unit_m else 'CFU'
        return {"low": None, "high": sci_val, "unit": unit, "component": component}

    # --- Try range: NUM SEP NUM UNIT ---
    m = _RANGE_RE.search(remainder)
    if m:
        try:
            low = _clean_number(m.group(1))
            high = _clean_number(m.group(2))
            unit = _normalise_unit(m.group(3))
            return {"low": low, "high": high, "unit": unit, "component": component}
        except (ValueError, AttributeError):
            pass

    # --- Try single: NUM UNIT ---
    m = _SINGLE_RE.search(remainder)
    if m:
        try:
            high = _clean_number(m.group(1))
            unit = _normalise_unit(m.group(2))
            return {"low": None, "high": high, "unit": unit, "component": component}
        except (ValueError, AttributeError):
            pass

    # No parseable limit found
    return None
