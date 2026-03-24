# v0.1 Pipeline — Completion Report

**Date:** 2026-03-25
**Commit:** `47835fd`
**Status:** Complete (9 datasets extracted and queryable, 102 tests pass)

---

## What Prompted v0.1

v0.0 left two open questions that blocked the combination-rule engine:

1. **Why are all 422 I-0050 records NULL for DAY_INTK_LOWLIMIT / DAY_INTK_HIGHLIMIT?**
2. **Is I-0040's DAY_INTK_CN parseable as a fallback for intake limits?**

These were answered by querying the existing parquets directly (no new API calls):

- **Q1 answer:** The structured limit columns are intentionally empty in I-0050. 개별인정형 approvals are ad-hoc; the approved dose lives in the I-0040 approval record, not the ingredient catalogue. `RAWMTRL_NM` contains no embedded numeric limits either (0 rows matched). **I-0050 cannot supply limits. I-0040 is the only source.**
- **Q2 answer:** 580/751 records parseable overall (77%). Excluding the 134 dot/empty records (legitimately no limit on record), **94% of records that have limit text are parseable.** Separators are `？`, `~`, `～`, `∼` — all handleable with one regex. 13 edge cases (Korean numerals, truncated CLA entries, scientific notation) require minor special handling.

These answers defined v0.1's scope: build the parser first, then integrate 4 new data sources while the parser is being validated.

---

## What Was Built

### New module: `02_Pipeline/parse_intake.py`

`parse_intake_text(text: str) -> dict | None`

Returns `{"low": float|None, "high": float, "unit": str, "component": str|None}` or `None` for unparseable inputs.

**Parsing strategy (in order of attempt):**
1. Early exit for `None`, empty, `.`, `-`, `별도첨부`
2. Strip outer parentheses
3. Extract component qualifier — everything before `로서`/`으로서`/`으로써`/`로써`; fall back if remainder has no digits (handles parenthetical suffixes like `(SOD 활성으로서)`)
4. Korean numeral handler: `N억` → N × 10⁸, `N만` → N × 10⁴
5. Scientific notation: `N×10^M`, `NxM`, `NE+M`
6. Range: `NUM SEP NUM UNIT` where SEP ∈ `{？, ~, ～, ∼, -, –}`
7. Single: `NUM UNIT`
8. Return `None` if no unit found after number

**Units recognised:** `mg`, `g`, `CFU`/`CFUs`, `IU`, `ml`, `mL`, `μg`

**Comma-separated numbers** (e.g. `2,800`) handled by stripping commas before conversion.

### Transform enrichment

`transform.py` gained two new functions called post-transform for `ingredient_approvals`:

- `enrich_ingredient_approvals(df)` — applies `parse_intake_text` to every `DAY_INTK_CN` value, adds `intk_low`, `intk_high`, `intk_unit`, `intk_component` columns
- `dedup_approvals(df)` — keeps latest approval per `HF_FNCLTY_MTRAL_RCOGN_NO` (sort by `PRMS_DT` descending, drop_duplicates keep first)

Result: 751 raw approval records → 747 after dedup (4 recognition numbers had 2 approvals each; latest kept).

### 4 new extractors

| File | Service | Records | Pages |
|---|---|---|---|
| `extract_raw_materials.py` | C003 | 44,671 | 45 |
| `extract_sales_registry.py` | I1290 | 123,018 | 124 |
| `extract_sanctions.py` | I0470 | 5,772 | 6 |
| `extract_recalls.py` | I0490 | 335 | 1 |

All follow the exact template established in v0.0: `SERVICE_ID`, `DEFAULT_RAW_DIR`, `parse_*_rows()`, `extract_*()`, CLI with `--force`/`--sleep`. `extract_raw_materials.py` also supports `--sample N` (same as `extract_products.py`).

---

## Full Dataset Inventory (post-v0.1)

| File | Service | Records | Join keys |
|---|---|---|---|
| `products.parquet` | I0030 | 44,671 | `LCNS_NO`, `PRDLST_REPORT_NO` |
| `ingredients.parquet` | I2710 | 520 | `PRDCT_NM` |
| `manufacturers.parquet` | I-0020 | 551 | `LCNS_NO` |
| `individual_ingredients.parquet` | I-0050 | 422 | `HF_FNCLTY_MTRAL_RCOGN_NO` |
| `ingredient_approvals.parquet` | I-0040 | 747 | `HF_FNCLTY_MTRAL_RCOGN_NO` |
| `raw_materials.parquet` | C003 | 44,671 | `PRDLST_REPORT_NO`, `LCNS_NO` |
| `sales_registry.parquet` | I1290 | 123,018 | `LCNS_NO` |
| `sanctions.parquet` | I0470 | 5,772 | `LCNS_NO` |
| `recalls.parquet` | I0490 | 335 | `PRDLST_REPORT_NO`, `LCNS_NO` |

**Total: 219,534 records across 9 parquets.**

`ingredient_approvals.parquet` now carries four additional columns from the parser:

| Column | Type | Description |
|---|---|---|
| `intk_low` | float64 | Lower daily intake limit (None = single value or unparseable) |
| `intk_high` | float64 | Upper (or only) daily intake limit |
| `intk_unit` | str | Unit: `mg`, `g`, `CFU`, `IU`, `ml`, `mL`, `μg` |
| `intk_component` | str | Active component extracted from qualifier phrase (e.g. `은행잎 추출물`) |

---

## Test Coverage

| Test file | Tests | Focus |
|---|---|---|
| `test_helpers.py` | 17 | API helpers, retry, URL building |
| `test_db.py` | 7 | DuckDB query layer |
| `test_transform.py` | 8 | Raw→parquet + enrich + dedup |
| `test_extractors.py` | 36 | Schema + idempotency for all 10 extractors |
| `test_intake_parser.py` | 34 | Every DAY_INTK_CN format variant observed in production data |

**Total: 102 tests, all passing.**

---

## Execution Log — What Happened and How Smooth It Was

Execution was smooth. The plan was detailed enough that no architectural decisions had to be made mid-execution. The sequence was: tests → implementation → integration → pipeline run → commit, with each step confirmed green before proceeding.

Two bugs were caught immediately by the test suite and fixed in under 2 minutes each:

### Bug 1 — `test_iu_unit` failed on first parser run

**Input:** `'500~1,00 IU/일 (SOD 활성으로서)'`

**What happened:** The component regex (`_COMPONENT_RE`) is anchored to the start of the string and uses non-greedy `.+?` before the qualifier pattern. In this input, `으로서` appears inside a parenthetical suffix `(SOD 활성으로서)` at the end. The non-greedy match captured `500~1,00 IU/일 (SOD 활성` as the component name, leaving `)` as the remainder. Since `)` contains no digits, no number was found and the function returned `None`.

**Fix:** One line added after component extraction — if the remainder contains no digits, the qualifier was in a parenthetical suffix, not a genuine component prefix. Fall back to `component=None` and use the full text as remainder.

```python
if component is not None and not re.search(r'\d', remainder):
    component = None
    remainder = text.strip()
```

**Was this a surprise?** No — the `(SOD 활성으로서)` pattern was visible in the raw data during the data quality investigation the previous session. It was noted as an edge case but not reflected in the parser design. The test caught it on the first run.

### Bug 2 — 3 idempotent skip tests failed (`test_raw_material_idempotent_skip`, `test_sales_registry_idempotent_skip`, `test_sanction_idempotent_skip`)

**Error:** `TypeError: Object of type MagicMock is not JSON serializable`

**What happened:** The plan specified patching `get_total_count` with realistic record counts (`44671`, `123018`, `5772`). These values generate 45, 124, and 6 pages respectively. With `page_001.json` already present, the extractor correctly skips page 1 — but then proceeds to fetch pages 2–N, calling the mocked `fetch_page` which returns a `MagicMock`. The extractor then tries to `json.dumps` the mock rows, which fails.

**Fix:** Set `get_total_count` return values to ≤ 1000 (1 page) in all three idempotency tests — `3`, `2`, `2` respectively. With only 1 page and that page already on disk, the extractor skips everything.

**Was this a surprise?** No — this exact pattern bit v0.0 and was documented in the session summary. It was an oversight in the plan: the fix was already known but wasn't applied to the new test cases upfront. Pattern for future reference: **idempotency tests must set `get_total_count` return value ≤ page_size (1000).**

### Timing

- `extract_recalls.py` (1 page): ~1s
- `extract_sanctions.py` (6 pages): ~4s
- `extract_raw_materials.py` (45 pages): ~25s
- `extract_sales_registry.py` (124 pages): ~65s at 0.5s/page sleep — expected, ran in background
- `transform.py` (all 10 datasets): ~8s

---

## What v0.1 Explicitly Excludes

- **Combination-rule engine** — deferred to v0.2. Intake limits are now structured and queryable, but the validation logic (given a product's ingredient quantities, check each against limits and flag violations) is a separate feature.
- **C003 join enrichment** — C003 joins to I0030 on `PRDLST_REPORT_NO` for granular raw material analysis. This is a query-time operation, not a pipeline step.
- **I1290 맞춤형판매업 filtering** — the full I1290 dataset includes all 건강기능식품판매업 types. Filtering to only 맞춤형판매업 operators (the target customers for the compliance tool) is a query-time `WHERE INDUTY_NM LIKE '%맞춤형%'` operation.

---

## Open Problems for v0.2

1. **Combination-rule engine** — given a set of `(ingredient, quantity, unit)` tuples:
   - Look up the ingredient in I2710 (고시형) → structured `low`/`high`/`unit` directly available
   - Look up in `ingredient_approvals` (개별인정형) → use `intk_low`/`intk_high`/`intk_unit` from parsed fields
   - Flag violations: quantity > `intk_high` or quantity < `intk_low`
   - Handle unit normalisation (mg vs g, CFU vs 억 CFU)
   - Handle ingredients that appear in neither dataset (unknown ingredients)

2. **Parser coverage gap** — 6% of non-empty I-0040 records are still unparseable (primarily the 9 truncated `공액리놀레산` CLA entries and 4 records with no numeric content). These return `None` for `intk_high` — the rule engine must treat `None` as "no limit on record" rather than "zero".

3. **Multi-functionality ingredients** — some I-0040 records list multiple intake levels for different health claims (e.g. `1) 항산화: X 로서 50~100 mg/일  2) 위건강: X 로서 100 mg/일`). Current parser extracts only the first match. The rule engine will need to know which claim is being made to select the correct limit.
