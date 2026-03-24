# MFDS Public Data Infrastructure

*Source: Research agent, March 23, 2026. All APIs are free; authentication via serviceKey from data.go.kr or openapi.foodsafetykorea.go.kr.*

---

## Portal Entry Points

| Portal | URL | What It Covers |
|---|---|---|
| 공공데이터포털 | data.go.kr | All MFDS open APIs; search "건강기능식품" |
| 식품안전나라 API hub | foodsafetykorea.go.kr/apiMain.do | Ingredient DBs, production stats, product info |
| 식의약 데이터 포털 | data.mfds.go.kr | Licensing, inspections, manufacturing records |

---

## API Inventory

### 1. Product Registration Database

**data.go.kr #15056760 — 식품의약품안전처\_건강기능식품정보**

The primary product registry. Every registered supplement SKU.

- Base URL: `https://apis.data.go.kr/1471000/HtfsInfoService03`
- Operations: `getHtfsList01` (list), `getHtfsItem01` (detail)
- Auth: URL-encoded serviceKey (auto-approved)
- Rate limit: 10,000 requests (development key); expandable

Key fields:

| Field | Korean | Notes |
|---|---|---|
| `ENTRPS` | 업체명 | ⚠ Ambiguous — manufacturer of record OR brand depending on filing structure |
| `PRDUCT` | 제품명 | Product name |
| `STTEMNT_NO` | 품목제조관리번호 | Manufacturing control number |
| `REGIST_DT` | 등록일자 | Registration date |
| `MAIN_FNCTN` | 주된기능성 | Primary functional claims |
| `RAWMTRL_NM` | (in C003) | Raw ingredients as free text string |
| `SRV_USE` | 용도용법/섭취량 | Dosage and usage instructions |

**⚠ Critical limitation:** `ENTRPS` is ONE field — it does not separately expose 제조원 (OEM manufacturer) vs 판매원 (brand). Mapping brand → OEM requires cross-referencing with product label `제조원` field, which requires additional work (label scraping or secondary dataset merge).

---

**foodsafetykorea.go.kr C003 — 건강기능식품 품목제조 신고사항 현황**

Manufacturing notification filings per product/SKU.

- Base URL: `http://openapi.foodsafetykorea.go.kr/api/{keyId}/C003/{dataType}/{startIdx}/{endIdx}`
- Rate limit: 1,000 calls, max 1,000 records per request

Key fields:

| Field | Korean | Notes |
|---|---|---|
| `BSSH_NM` | 업소명 | Reporting establishment (manufacturer) |
| `PRDLST_NM` | 품목명 | Product name |
| `PRDLST_REPORT_NO` | 품목제조보고번호 | Filing number |
| `PRIMARY_FNCLTY` | 주된기능성 | Functional claims |
| `RAWMTRL_NM` | 원재료 | Raw ingredient list — free text, not structured table |
| `PRMS_DT` | 보고일자 | Report/filing date |

---

### 2. Functional Ingredient Databases

**data.go.kr #15074311 — 개별인정형 원료 (Individually approved ingredients)**

Novel ingredients that went through MFDS review outside the standard approved list.

- foodsafetykorea.go.kr service ID: `I-0050`
- Rate limit: 500 calls, max 1,000 records per request

Key fields: `HF_FNCLTY_MTRAL_RCOGN_NO` (인정번호), `RAWMTRL_NM` (원재료명), `PRIMARY_FNCLTY` (기능성), `DAY_INTK_HIGHLIMIT` / `DAY_INTK_LOWLIMIT` (1일 섭취량 상하한), `IFTKN_ATNT_MATR_CN` (섭취시주의사항)

**⚠ Gap:** Approval holder (신청자/개발사), approval date, and expiration/renewal date are NOT in the documented API fields.

---

**foodsafetykorea.go.kr I2710 — 고시형 원료 품목분류정보 (Codified ingredient classifications)**

Pre-approved monograph ingredients — the standard approved list, no additional MFDS review required.

Key fields: `PRDCT_NM` (품목명), `SKLL_IX_IRDNT_RAWMTRL` (성분명), `PRIMARY_FNCLTY` (기능성), `DAY_INTK_LOWLIMIT` / `DAY_INTK_HIGHLIMIT` (일일섭취량 상하한), `INTK_UNIT` (단위), `IFTKN_ATNT_MATR_CN` (주의사항)

**This is the critical table for the 맞춤형 combination-rule validation engine** — it contains the legally approved daily intake ranges per ingredient.

---

### 3. Production Volume Data

**foodsafetykorea.go.kr I0310 — 건강기능식품 생산실적 보고 품목 현황**

Annual production performance report per company/product.

- Rate limit: 500 calls, max 1,000 records per request

Key fields:

| Field | Korean |
|---|---|
| `BSSH_NM` | 업소명 (manufacturer) |
| `PRDLST_NM` | 품목명 |
| `EVL_YR` | 보고년도 |
| `FYER_PRDCTN_ABRT_QY` | 연간생산능력 (KG) |
| `PRDCTN_QY` | 생산량 (KG) |
| `LCNS_NO` | 인허가번호 |

This dataset enables market share estimation by manufacturer and category.

---

### 4. Licensing and Manufacturer Registration

**data.mfds.go.kr — 건강기능식품업소 인허가 변경 정보** (released 2025-07-01)

License change history for 건강기능식품 전문제조업 (specialized manufacturers) and 벤처제조업.

Fields: 인허가번호, 업소명, 인허가관할기관, 업종명, 인허가일자, 변경이력

**data.mfds.go.kr — 건강기능식품 폐업정보** (released 2022-08-26)

Business closure records — useful for tracking defunct manufacturers.

**data.mfds.go.kr — 건강기능식품제조업/판매업 지도단속 계획 및 실적현황**

Inspection records — dates, results, facility names.

---

### 5. Adverse Event Data

**data.go.kr #15099480 — 건강기능식품 이상사례 신고 현황**

**⚠ Major limitation: NOT an API. File download only (HWPX format). Aggregate statistics only — no individual case-level records.**

What's available:
- Report counts by year (1,117 in 2022 → 2,316 in 2024)
- Breakdown by gender/age, product category, symptom type, purchase channel, hospital visit
- Probiotic-related cases up 314% YoY in 2023-2024

**There is no real-time or case-level adverse event API.** Individual case records are not publicly exposed. This significantly limits the "adverse event risk intelligence" angle for any commercial product.

---

## Rate Limit Summary

| Portal | Auth | Default Rate Limit | Cost |
|---|---|---|---|
| data.go.kr APIs | URL serviceKey | 10,000 req/key (dev) | Free |
| foodsafetykorea.go.kr APIs | keyId in URL path | **500 calls/service** | Free |
| data.mfds.go.kr REST APIs | Login required | Varies by agency | Free |

**The 500 calls/service limit on foodsafetykorea.go.kr is the binding constraint** for I-0050 (개별인정형) and I2710 (고시형) — both needed for the combination-rule engine. Expandable via formal request.

---

## Data Gap Summary

| Data Point | Available? | Notes |
|---|---|---|
| Product name + manufacturer | ✅ | via C003 / HtfsInfoService03 |
| Brand name (판매원) separate from OEM | ⚠ Partial | Requires cross-reference with label `제조원` field |
| Functional claims per product | ✅ | `PRIMARY_FNCLTY` field |
| Raw ingredient list per product | ⚠ Free text | `RAWMTRL_NM` is not structured; requires NLP parsing |
| Daily intake limits per ingredient | ✅ | I2710 (고시형), I-0050 (개별인정형) |
| Annual production volume by company | ✅ | I0310 |
| Manufacturer license history | ✅ | data.mfds.go.kr |
| Adverse events per product (case-level) | ❌ | Aggregate statistics only; no API; HWPX download |
| Approval holder for 개별인정형 | ❌ | Not in documented API fields |
| 맞춤형 operator registry | ⚠ | No dedicated public API found; accessible via MFDS inspection records |
