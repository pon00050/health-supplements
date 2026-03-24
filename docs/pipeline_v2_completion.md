# v0.2 Validation Engine — Completion Report

**Date:** 2026-03-24
**Commit:** `cbf4e21`
**Status:** Complete (combination-rule validation engine live, 128 tests pass)

---

## What Prompted v0.2

v0.1 left the combination-rule engine as the primary open item. With structured intake
limits now available in both `ingredients.parquet` (I2710, 고시형) and
`ingredient_approvals.parquet` (I-0040, 개별인정형, parsed `intk_low/high/unit/component`),
the data was ready. The missing piece was the feature that actually uses it:

> Given a set of `(ingredient_name, quantity, unit)` tuples, validate each against the
> legally approved daily intake limits and report violations.

This is the first feature in the codebase that consumes data rather than producing it.
It is also the first direct expression of the compliance tool's core value proposition.

---

## What Was Built

### New module: `src/rules.py`

The entire v0.2 feature lives in a single file. There are no new pipeline stages, no new
extractors, and no new parquet files.

```
src/rules.py
  ├── Status (str, Enum)           — 6 outcome codes
  ├── ValidationResult (dataclass) — structured result per ingredient
  ├── normalize_to_mg()            — mass unit conversion
  ├── units_compatible()           — unit family check
  ├── _cache / _ensure_loaded()    — module-level parquet cache
  ├── _reset_cache()               — test isolation hook
  ├── lookup_ingredient()          — exact-match lookup across both data sources
  ├── _approval_to_ref()           — internal helper: approvals row → ref dict
  ├── validate_ingredient()        — single-ingredient validation
  └── validate_combination()       — batch entry point
```

#### Status codes

| Code | Meaning |
|---|---|
| `PASS` | Quantity is within the approved daily intake range |
| `EXCEEDS_UPPER` | Quantity exceeds the upper limit |
| `BELOW_LOWER` | Quantity is below the lower limit (where a lower limit is defined) |
| `NO_LIMIT` | Ingredient found in reference data but no parseable high limit on record |
| `UNKNOWN` | Ingredient not found in either I2710 or ingredient_approvals |
| `UNIT_MISMATCH` | Ingredient found but the supplied unit is incompatible with the reference unit |

#### Lookup order

1. `ingredients.parquet` — exact match on `PRDCT_NM` (I2710, 고시형)
2. `ingredient_approvals.parquet` — exact match on `APLC_RAWMTRL_NM` (I-0040)
3. `ingredient_approvals.parquet` — exact match on `intk_component` (parsed component name)

I2710 takes priority over I-0040. If an ingredient exists in both, the 고시형 structured
limit is used — it is the more authoritative source.

#### Unit handling

Units are grouped into families. Comparisons are only valid within a family.
Mass units (mg, g, μg) are auto-converted to mg before comparison.

| Family | Members | Comparison |
|---|---|---|
| Mass | `mg`, `g`, `μg` | Auto-converted to mg |
| Count | `CFU` | Direct (must match exactly) |
| Activity | `IU` | Direct (must match exactly) |
| Volume | `mL`, `ml` | Direct (must match exactly) |

Cross-family comparisons (e.g. querying mg against a CFU reference) return `UNIT_MISMATCH`.

#### Cache design

`_cache` is a module-level dict holding the two DataFrames. `_ensure_loaded()` populates it
on first call. `_reset_cache()` is the test-isolation hook — called in the `autouse` fixture
before and after each test. This pattern mirrors `src/db.py`'s connection management and
avoids repeated parquet reads across calls to `validate_combination`.

#### Public API

```python
from src.rules import validate_combination, Status

results = validate_combination([
    ("비타민 C", 500, "mg"),
    ("마르멜로추출물", 1000, "mg"),
    ("프로바이오틱스", 1e9, "CFU"),
    ("존재하지않는원료", 100, "mg"),
])
for r in results:
    print(f"{r.status.value:17s}  {r.ingredient_name}  "
          f"({r.quantity} {r.unit} vs {r.reference_low}–{r.reference_high} {r.reference_unit})")
```

---

## Test Coverage

### `tests/test_rules.py` — 26 tests

| Group | Tests | What is verified |
|---|---|---|
| Unit conversion helpers | 7 | `normalize_to_mg` for mg/g/μg/CFU; `units_compatible` for mass/non-mass/same-family |
| Lookup | 4 | I2710 exact match, approvals APLC_RAWMTRL_NM, approvals intk_component, not-found |
| PASS | 3 | Within range, at upper boundary, at lower boundary |
| EXCEEDS_UPPER | 2 | I2710 source, I-0040 source |
| BELOW_LOWER | 1 | I2710 source with defined lower limit |
| Unit handling | 3 | g→mg conversion, cross-family mismatch, CFU exact match |
| Edge cases | 4 | UNKNOWN, NO_LIMIT, approval with no lower limit, full ValidationResult fields |
| validate_combination | 2 | Multi-ingredient batch (PASS + EXCEEDS_UPPER + UNKNOWN), empty input |

**Fixture pattern:** `autouse` fixture writes two minimal parquet files to `tmp_path`, monkeypatches `PROCESSED_DIR`, and resets the cache. Follows the same `monkeypatch.setattr(paths, "PROCESSED_DIR", tmp_path)` pattern established in `test_db.py`.

Test data:
- **I2710 (5 rows):** 비타민 C (70–2000 mg), 비오틴 (0.009–0.9 mg), 아라비아검(아카시아검) (19.99–20.01 g), 프로바이오틱스 (1×10⁸–1×10¹⁰ CFU), 베타카로틴 (0.42–7.0 mg)
- **ingredient_approvals (4 rows):** 마르멜로추출물 (300–900 mg), 은행잎추출물 (upper-only 120 mg), 테스트원료 (NaN/NaN — NO_LIMIT case), 홍경천추출물 (200–600 mg)

### Full suite

| Test file | Tests | Focus |
|---|---|---|
| `test_helpers.py` | 17 | API helpers, retry, URL building |
| `test_db.py` | 7 | DuckDB query layer |
| `test_transform.py` | 8 | Raw→parquet + enrich + dedup |
| `test_extractors.py` | 36 | Schema + idempotency for all 10 extractors |
| `test_intake_parser.py` | 34 | Every DAY_INTK_CN format variant observed in production data |
| `test_rules.py` | 26 | Validation engine — unit conversion, lookup, all status codes |

**Total: 128 tests, all passing. Zero regressions from v0.1.**

---

## Planning

v0.2 was planned in the same session that completed v0.1. The plan was written before any
implementation. Key design decisions made during planning:

**Decision: exact-match only (no fuzzy matching)**
v0.2 takes ingredient names exactly as the caller provides them. Whitespace normalisation,
parenthetical content stripping, and abbreviation handling are deferred to v0.3. This keeps
the validation logic simple and its failure mode transparent: if a name doesn't match,
`UNKNOWN` is returned — not a silently wrong match.

**Decision: I2710 takes priority over I-0040**
Where an ingredient appears in both datasets, the 고시형 structured limit is used.
고시형 ingredients are governed by a published standard (MFDS 고시); 개별인정형 ingredients
are approved case-by-case. The authoritative limit for an ingredient that appears in both
is the 고시 entry.

**Decision: `NO_LIMIT` is a distinct status, not `UNKNOWN`**
Some I-0040 entries have a parseable approval record but no extractable numeric limit
(the 6% of records where `intk_high` is NaN after parsing). These are distinct from
unknown ingredients: the ingredient is recognised in the reference data, but the approved
daily dose is not on record in a structured form. The caller should treat these differently
— e.g. "recognised but unquantified" vs "not found at all".

**Decision: `validate_combination` calls `_ensure_loaded()` but delegates to `validate_ingredient`**
Loading the cache once before iterating over a batch means the DataFrames are read from
parquet only once per call, regardless of batch size.

---

## Execution Log

Execution was clean. The plan was approved at the start of the session. All 26 tests passed
on the first run. No bugs were encountered.

### Sequence

1. `tests/test_rules.py` written (TDD — all 26 tests before any implementation)
2. `src/rules.py` written
3. `pytest tests/test_rules.py -v` → **26/26 passed, first run**
4. `pytest tests/ -v` → **128/128 passed, zero regressions**
5. `CLAUDE.md` updated (architecture diagram + usage section)
6. `git commit` — clean

### Why no bugs

The validation logic is entirely in-memory DataFrame operations with no I/O paths that can
fail at test time (I/O is redirected by the fixture). The data types involved (float
comparisons, string matching) are simple. The unit conversion table (`CONVERSION_TO_MG`)
was specified exactly in the plan and had no ambiguity. The `_approval_to_ref` null-handling
for `intk_unit` (which can be `None` from Arrow when the field was written as a null
string) required a guard — `isinstance(unit, float) and pd.isna(unit)` — but this was
anticipated during implementation and covered by the `NO_LIMIT` test case.

### Note on the commit

The commit (`cbf4e21`) shows 26 files changed. This is because the directory renames
(`02_Pipeline/` → `pipeline/`, numbered docs → `docs/`) were staged as modified files
from earlier work and committed alongside the v0.2 changes. The v0.2 delta is 3 files:
`src/rules.py` (new), `tests/test_rules.py` (new), `CLAUDE.md` (edited).

---

## What v0.2 Explicitly Excludes

- **Fuzzy/substring matching** — names must match exactly. Ingredient names with minor
  spacing differences (e.g. `은행잎추출물` vs `은행잎 추출물`), parenthetical content
  (e.g. `프로바이오틱스(유산균)`), or abbreviations will return `UNKNOWN`. v0.3 scope.

- **Product decomposition** — parsing `RAWMTRL_NM` / `INDIV_RAWMTRL_NM` to automatically
  extract the ingredient list from a product record. v0.2 takes explicit `(name, qty, unit)`
  tuples from the caller. Product-level intake validation is future work.

- **Multi-claim limit selection** — some I-0040 records specify different limits for
  different health claims. v0.2 uses the first (and only, post-dedup) match.
  Claim-aware limit selection is future work.

- **Web/API interface** — v0.2 is a Python API only. A FastAPI or MCP server wrapper is
  future work.

---

## Open Problems for v0.3

1. **Fuzzy name matching** — the most practically blocking limitation. A 맞춤형판매업
   operator querying "비타민C" or "Vitamin C" will get `UNKNOWN`. Candidate approaches:
   - Whitespace/punctuation normalisation (strip spaces around parentheses, unify half/full-width)
   - Latin/Hangul alias table for common ingredients (e.g. `MSM` ↔ `메틸설포닐메탄`)
   - Substring or token-based fallback after exact-match failure

2. **Multi-claim limit selection** — a small number of I-0040 approval records list
   different intake ranges for different health claims. Currently the parser extracts
   only the first numeric range. The engine needs a `claim=` parameter to select the
   relevant limit.

3. **Product decomposition** — parsing `RAWMTRL_NM` (comma-separated, with mg quantities
   sometimes embedded) and `INDIV_RAWMTRL_NM` to auto-generate the ingredient list for a
   registered product. This enables product-level compliance checks without the caller
   having to extract ingredients manually.

4. **C003 join enrichment** — `raw_materials.parquet` provides a more granular ingredient
   breakdown per product than `I0030.RAWMTRL_NM`. Useful for decomposition once
   product-level validation is in scope.

5. **I1290 맞춤형판매업 filtering** — the full I1290 dataset covers all 건강기능식품판매업
   types. The compliance tool targets only 맞춤형판매업 operators:
   `WHERE INDUTY_NM LIKE '%맞춤형%'`.
