# health-supplements — Claude Code Instructions

## Project Overview

Data pipeline for the South Korean 건강기능식품 (health functional food) industry.
v0.0 goal: ingest MFDS public datasets as a foundation for a 맞춤형건강기능식품 compliance tool.

## Setup

```bash
uv sync                   # Install dependencies
cp .env.example .env      # Add API keys (see .env.example for registration instructions)
pytest tests/             # Run tests
```

## Architecture

```
API (foodsafetykorea.go.kr)
  ↓
02_Pipeline/extract_*.py   → 01_Data/raw/{type}/page_N.json
  ↓
02_Pipeline/parse_intake.py  (DAY_INTK_CN parser — used by transform)
  ↓
02_Pipeline/transform.py   → 01_Data/processed/{type}.parquet + run_summary.json
                              ingredient_approvals.parquet gains intk_low/high/unit/component
  ↓
src/db.py                  → DuckDB-in-memory query layer over parquet files
```

## API Inventory (confirmed 2026-03-23, real key approved)

API URL pattern: `http://openapi.foodsafetykorea.go.kr/api/{keyId}/{serviceId}/json/{start}/{end}`

Note: several service IDs use a hyphen (e.g. `I-0050`) — pass through literally in the URL.

### Core pipeline (v0.0)

| Service ID | Service Name | Key Fields | Notes |
|---|---|---|---|
| I0030 | 건강기능식품 품목제조 신고사항 현황 | LCNS_NO, PRDLST_NM, BSSH_NM, PRIMARY_FNCLTY, RAWMTRL_NM, INDIV_RAWMTRL_NM, PRMS_DT (26 fields) | 44,642 products |
| I2710 | 고시형 원료 일일섭취량 기준 | PRDCT_NM, DAY_INTK_LOWLIMIT, DAY_INTK_HIGHLIMIT, INTK_UNIT, PRIMARY_FNCLTY | 고시형 ingredient limits; sample key returns 5 records |
| I-0020 | 건강기능식품 전문.벤처제조업인허가 현황 | LCNS_NO, BSSH_NM, PRSDNT_NM, INDUTY_NM, PRMS_DT, TELNO, LOCP_ADDR | Manufacturer license registry |
| I-0050 | 건강기능식품 개별인정형 정보 | HF_FNCLTY_MTRAL_RCOGN_NO, DAY_INTK_LOWLIMIT, DAY_INTK_HIGHLIMIT, WT_UNIT, RAWMTRL_NM, IFTKN_ATNT_MATR_CN, PRIMARY_FNCLTY | 개별인정형 ingredient limits — hyphen required; was I0050 (ERROR-310) |
| I-0040 | 건강기능식품 기능성 원료인정현황 | HF_FNCLTY_MTRAL_RCOGN_NO, PRMS_DT, BSSH_NM, APLC_RAWMTRL_NM, FNCLTY_CN, DAY_INTK_CN, IFTKN_ATNT_MATR_CN | Approval records: who applied, when, company |
| C003 | 건강기능식품 품목제조신고(원재료) | LCNS_NO, PRDLST_REPORT_NO, PRDLST_NM, RAWMTRL_NM, PRIMARY_FNCLTY (17 fields) | Raw materials per product; joins to I0030 on PRDLST_REPORT_NO |

### Compliance / enforcement (v0.1 — now integrated)

| Service ID | Service Name | Key Fields | Records |
|---|---|---|---|
| I1290 | 건강기능식품판매업 | LCNS_NO, BSSH_NM, PRSDNT_NM, INDUTY_NM, PRMS_DT, LOCP_ADDR, INSTT_NM | ~123,018 |
| I0470 | 행정처분결과 | LCNS_NO, DSPS_TYPECD_NM, VILTCN, DSPSCN, LAWORD_CD_NM, DSPS_DCSNDT | 5,772 |
| I0490 | 회수.판매중지 정보 | PRDTNM, RTRVLPRVNS, BSSHNM, PRDLST_REPORT_NO, LCNS_NO, RTRVL_GRDCD_NM | 335 |

### Previously documented — status corrected

| Service ID | Note |
|---|---|
| I0050 (no hyphen) | ERROR-310 — the correct ID is **I-0050** (with hyphen) |
| I0060 | Works with sample key; superseded by **I-0020** (hyphenated, approved) |
| data.go.kr #15074311 | 폐기됨 — replaced by I-0050 on foodsafetykorea.go.kr |

## Conventions

- **TDD**: write tests before production code. No extractor or transform exists without a passing test.
- **Idempotent stages**: all extractors skip existing output unless `--force` is passed.
- **Path constants**: all modules import paths from `src/_paths.py`. Never hardcode paths.
- **API key**: read from env (`FOOD_SAFETY_API_KEY`), default `"sample"` for testing.
- **Encoding**: foodsafetykorea.go.kr returns Korean as escaped UTF-8 — always decode via `response.json()`.
- **No persistent DuckDB file**: `src/db.py` uses in-memory connections over parquet files.

## Running the pipeline

```bash
# With sample key (limited data — good for development)
python 02_Pipeline/extract_ingredients.py
python 02_Pipeline/extract_products.py --sample 2   # 2 pages only

# With real key (full data) — v0.0 datasets
python 02_Pipeline/extract_products.py          # I0030  — 44,671 records
python 02_Pipeline/extract_ingredients.py        # I2710  — 520 records
python 02_Pipeline/extract_manufacturers.py      # I-0020 — 551 records
python 02_Pipeline/extract_individual_ingredients.py  # I-0050 — 422 records
python 02_Pipeline/extract_ingredient_approvals.py    # I-0040 — 751 records

# v0.1 datasets
python 02_Pipeline/extract_raw_materials.py      # C003   — 44,671 records (~45 pages)
python 02_Pipeline/extract_sanctions.py          # I0470  — 5,772 records (~6 pages)
python 02_Pipeline/extract_recalls.py            # I0490  — 335 records (1 page)
python 02_Pipeline/extract_sales_registry.py     # I1290  — 123,018 records (~124 pages, slow)

# Transform all datasets to parquet (also parses DAY_INTK_CN in ingredient_approvals)
python 02_Pipeline/transform.py

# Verify
python -c "from src.db import query; print(query('SELECT COUNT(*) AS n FROM products'))"
python -c "from src.db import read_table; df = read_table('ingredient_approvals'); print(df[['HF_FNCLTY_MTRAL_RCOGN_NO','intk_high','intk_unit']].head())"
```

## Knowledge layer

`knowledge/` is gitignored. It is Obsidian's private thinking layer — hypotheses, context notes,
regulatory research. Do not read it unless explicitly asked. Do not commit it.

The bridge between pipeline and knowledge is `knowledge/context/analysis-outputs.md`.
