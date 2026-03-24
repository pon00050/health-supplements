# v0.0 Pipeline — Completion Report

**Date:** 2026-03-24
**Status:** Complete (5 of 5 datasets extracted and queryable)

---

## What Was Built

A TDD data pipeline that ingests MFDS public datasets from foodsafetykorea.go.kr,
consolidates raw JSON pages into parquet files, and exposes them through a DuckDB
in-memory query layer.

```
foodsafetykorea.go.kr API
  ↓
02_Pipeline/extract_*.py    →   01_Data/raw/{dataset}/page_N.json
  ↓
02_Pipeline/transform.py    →   01_Data/processed/{dataset}.parquet
                                01_Data/processed/run_summary.json
  ↓
src/db.py                   →   DuckDB-in-memory query layer
```

All production code was written test-first. 54 tests pass.

---

## API Inventory (corrected)

Base URL: `http://openapi.foodsafetykorea.go.kr/api/{key}/{serviceId}/json/{start}/{end}`

**Core datasets — v0.0:**

| Service ID | Portal Name | Extractor | Records |
|---|---|---|---|
| I0030 | 건강기능식품 품목제조 신고사항 현황 | extract_products.py | 44,671 |
| I2710 | 건강기능식품 품목분류정보 | extract_ingredients.py | 520 |
| I-0020 | 건강기능식품 전문.벤처제조업인허가 현황 | extract_manufacturers.py | 551 |
| I-0050 | 건강기능식품 개별인정형 정보 | extract_individual_ingredients.py | 422 |
| I-0040 | 건강기능식품 기능성 원료인정현황 | extract_ingredient_approvals.py | 751 |

**Approved, deferred to v0.1:**

| Service ID | Portal Name |
|---|---|
| C003 | 건강기능식품 품목제조신고(원재료) |
| I1290 | 건강기능식품판매업 |
| I0470 | 행정처분결과 |
| I0490 | 회수.판매중지 정보 |

**Critical service ID corrections (do not revert):**

| Wrong | Correct | Reason |
|---|---|---|
| I0050 | I-0050 | Hyphen required; I0050 returns ERROR-310 |
| I0060 | I-0020 | I0060 not approved; superseded by I-0020 |
| data.go.kr #15074311 | I-0050 on foodsafetykorea.go.kr | #15074311 폐기됨 |

---

## Dataset Observations

### I2710 — 고시형 원료 (520 records)

Structured intake limits for every record. Fields are directly usable for
combination-rule validation:
- `PRDCT_NM` — ingredient name
- `DAY_INTK_LOWLIMIT` / `DAY_INTK_HIGHLIMIT` — numeric, coerced to float
- `INTK_UNIT` — mg, g, CFU, IU, mg RE, etc.
- `PRIMARY_FNCLTY` — functionality claim(s)
- `SKLL_IX_IRDNT_RAWMTRL` — active component name

Sample records:
- 아라비아검(아카시아검): 19.99–20.01 g
- 베타카로틴: 0.42–7.0 mg
- 비오틴: 0.009–0.9 mg
- 프로바이오틱스: 100,000,000–10,000,000,000 CFU

Note: sample key returned only 5 records for I2710; real key returns 520.
The full 고시형 catalogue is 520 ingredients.

### I-0050 — 개별인정형 정보 (422 records)

**DAY_INTK_LOWLIMIT and DAY_INTK_HIGHLIMIT are empty for all 422 records.**
The field names exist in the schema but carry no data. Intake limits for
개별인정형 ingredients must be extracted from I-0040 instead.

### I-0040 — 기능성 원료인정현황 (751 records)

Approval records for 개별인정형 ingredients. Intake data is present in
`DAY_INTK_CN` as free text, e.g.:

> "식물스타놀 에스테르" 로서 2.5？3.4 g/일

This field requires parsing to extract structured low/high limits for use
in combination-rule validation. This is a v0.1 task.

Note: 751 approval records for 422 distinct ingredients — the difference
reflects multiple approvals per ingredient (re-approvals, revisions).

### I-0020 — 제조업 인허가 (551 records)

- 건강기능식품전문제조업: 477
- 건강기능식품벤처제조업: 74

Joinable to I0030 products on `LCNS_NO`.

### I0030 — 제품 (44,671 records)

25-field product registry. Key fields for compliance:
- `PRDLST_NM` — product name
- `LCNS_NO` — manufacturer license number (join key)
- `RAWMTRL_NM` — 기능지표성분 (active functional components)
- `INDIV_RAWMTRL_NM` — 개별인정형 원료 used in this product
- `PRIMARY_FNCLTY` — functionality claim
- `PRMS_DT` — registration date
- `PRODUCTION` — whether production has ended

---

## What This Enables

The five parquet files, joined through DuckDB, can now answer:

1. **What ingredients are in a given product?**
   Query I0030 on `PRDLST_NM` → `RAWMTRL_NM`, `INDIV_RAWMTRL_NM`

2. **What are the daily intake limits for a 고시형 ingredient?**
   Query I2710 on `PRDCT_NM` → `DAY_INTK_LOWLIMIT`, `DAY_INTK_HIGHLIMIT`, `INTK_UNIT`

3. **Who manufactures a given product?**
   Join I0030 → I-0020 on `LCNS_NO`

4. **Is a given manufacturer still licensed?**
   Query I-0020 on `BSSH_NM` or `LCNS_NO`

5. **What 개별인정형 ingredients exist and what are they approved for?**
   Query I-0050 on `RAWMTRL_NM` / `PRIMARY_FNCLTY` (intake limits via I-0040)

---

## Open Problems for v0.1

1. **Parse `DAY_INTK_CN` in I-0040** — extract structured low/high limits from
   free text for 개별인정형 ingredients. The `？` separator and mixed formats
   (ranges, single values, component-qualified values) require a parser.

2. **Extract C003** — raw materials per product at a more granular level than
   I0030's `RAWMTRL_NM`. Needed for the combination-rule engine's ingredient
   decomposition step.

3. **Extract I1290** — 건강기능식품판매업 registry. This is the list of
   맞춤형판매업 operators — direct target customers for the compliance tool.

4. **Extract I0470** — 행정처분결과. Sanction history by operator, joinable
   on `LCNS_NO`. Makes the compliance risk score meaningful.

5. **Combination-rule validation engine** — given a set of ingredients and
   their quantities, check each against I2710 / I-0040 limits and flag
   any that exceed the upper bound or fall below the lower bound.
