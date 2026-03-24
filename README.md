# 건강기능식품 데이터 파이프라인 & 컴플라이언스 엔진

Data pipeline and combination-rule validation engine for the South Korean 건강기능식품 (health functional food) industry.
Built on public MFDS APIs. Foundation for a 맞춤형건강기능식품판매업 compliance tool.

---

## 결과물 바로 보기 / Live Deliverables

**원료 일일섭취량 기준 조회 (no Python required):**
[ingredient_lookup.html — 1,264종 MFDS 원료 검색](https://raw.githack.com/pon00050/health-supplements/master/analysis/ingredient_lookup.html)
I2710 고시형 519종 + I-0040 개별인정형 745종 · 즉시 검색 · Python 없이 바로 보기

**맞춤형 조합 검증 데모 (no Python required):**
[combination_validator_demo.html — 조합 규정 준수 검증](https://raw.githack.com/pon00050/health-supplements/master/analysis/combination_validator_demo.html)
일일섭취량 PASS / 상한 초과 / 하한 미달 실시간 검증 · MFDS 기준 근거 포함

**건강기능식품 행정처분 데이터 분석:**
[sanctions_briefing.md — 5,772건 전수 분석](https://github.com/pon00050/health-supplements/blob/master/analysis/output/sanctions_briefing.md)
2024→2025 HF 처분 68% 급증 · 행정처분+회수 동시 업체 6곳 · 판매업 등록 유지 업체 11곳

---

## Pipeline

```
MFDS API (foodsafetykorea.go.kr)
  ↓
pipeline/extract_*.py       →  data/raw/{type}/page_N.json        (10 sources)
  ↓
pipeline/transform.py       →  data/processed/{type}.parquet
  ↓
src/db.py                   →  DuckDB in-memory query layer
  ↓
src/rules.py                →  Combination-rule validation engine (v0.2)
```

| API | Description | Records |
|-----|-------------|---------|
| I0030 | 건강기능식품 품목제조 신고 | 44,671 |
| I2710 | 고시형 원료 일일섭취량 기준 | 519 |
| I-0020 | 제조업 인허가 현황 | 551 |
| I-0050 | 개별인정형 원료 정보 | 422 |
| I-0040 | 기능성 원료 인정현황 | 751 |
| C003 | 품목제조신고 원재료 | 44,671 |
| I1290 | 건강기능식품 판매업 | 123,018 |
| I0470 | 행정처분 결과 | 5,772 |
| I0490 | 회수·판매중지 정보 | 335 |

---

## Setup

```bash
uv sync
cp .env.example .env   # add FOOD_SAFETY_API_KEY
pytest tests/          # 128 tests
```

---

## Validation Engine

```python
from src.rules import validate_combination

results = validate_combination([
    ("비타민 C", 500, "mg"),
    ("프로바이오틱스", 1e9, "CFU"),
    ("비타민 D", 0.005, "mg"),
])
for r in results:
    print(r.ingredient_name, r.status.value, r.reference_low, r.reference_high, r.reference_unit)
```

Status codes: `PASS` · `EXCEEDS_UPPER` · `BELOW_LOWER` · `NO_LIMIT` · `UNKNOWN` · `UNIT_MISMATCH`

Lookup order: I2710 `PRDCT_NM` → I-0040 `APLC_RAWMTRL_NM` → I-0040 `intk_component`
Unit families: mg / g / μg (auto-converted to mg) · CFU · IU · mL (exact match)

---

*Data source: 식품의약품안전처 (MFDS) foodsafetykorea.go.kr*
