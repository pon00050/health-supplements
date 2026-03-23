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
02_Pipeline/extract_*.py  → 01_Data/raw/{type}/page_N.json
  ↓
02_Pipeline/transform.py  → 01_Data/processed/{type}.parquet + run_summary.json
  ↓
src/db.py                 → DuckDB-in-memory query layer over parquet files
```

## Confirmed API Inventory (tested 2026-03-23)

| Service ID | Description | Records | Status |
|---|---|---|---|
| I0030 | 품목제조신고 (25 fields) | 44,642 | ✅ primary product dataset |
| I2710 | 고시형 원료 / daily intake limits | 5 (sample) | ✅ core for combination rules |
| I0060 | 업소 인허가 / manufacturer licenses | 1,600 | ✅ manufacturer registry |
| I0050 | 개별인정형 원료 | — | ❌ ERROR-310 on foodsafetykorea; use data.go.kr #15074311 |

API URL pattern: `http://openapi.foodsafetykorea.go.kr/api/{keyId}/{serviceId}/json/{start}/{end}`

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
python 02_Pipeline/extract_licenses.py
python 02_Pipeline/extract_products.py --sample 2   # 2 pages only

# With real key (full data)
python 02_Pipeline/extract_products.py
python 02_Pipeline/extract_ingredients.py
python 02_Pipeline/extract_licenses.py
python 02_Pipeline/transform.py

# Verify
python -c "from src.db import query; print(query('SELECT COUNT(*) AS n FROM products'))"
```

## Knowledge layer

`knowledge/` is gitignored. It is Obsidian's private thinking layer — hypotheses, context notes,
regulatory research. Do not read it unless explicitly asked. Do not commit it.

The bridge between pipeline and knowledge is `knowledge/context/analysis-outputs.md`.
