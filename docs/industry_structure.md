# Korean 건강기능식품 Industry Structure

*Source: Four parallel research agents, March 23, 2026.*

---

## Market Size

| Metric | Value | Year |
|---|---|---|
| Market size (production-based) | ₩5.95 trillion (~$4.4B USD) | 2024 |
| Market size (retail/consumption estimate) | ₩6.04 trillion | 2024 |
| Peak market size | ₩6.14 trillion | 2023 |
| Household penetration | 83.6% have purchased supplements | 2024 |

The market peaked post-COVID and entered stagnation 2023-2025. Vitamins/minerals overtook red ginseng as the #1 production category in 2024. Personalized supplement services are the stated growth driver for 2025-2026.

---

## Manufacturer vs. Brand Structure

| Metric | Count | Year |
|---|---|---|
| GMP-certified manufacturers (제조업체) | ~607 sites | 2024 |
| Retail/distribution businesses (판매업체, all types) | 103,420+ | 2021 peak |
| Specialized distribution-only sellers (유통전문판매업) | ~5,630 | 2023 |

**The ratio is approximately 8:1 — brands to factories.** The regulatory structure enforces this split: GMP certification (mandatory for manufacturers) requires purpose-built facilities, four mandatory management manuals, and periodic MFDS inspection. These barriers are high enough that new entrants default to OEM.

Estimated **80-90%+ of brands by count use OEM for some or all production.** Only KGC (한국인삼공사) and HY (에치와이) operate at meaningful scale with in-house manufacturing.

Top 15 producers = 67.8% of all output (₩2.72 trillion) — manufacturing is highly concentrated while the seller side is fragmented by orders of magnitude.

---

## Major OEM/ODM Manufacturers

### The Big 4 + 1

| Company | 2024 Production | Type | Notes |
|---|---|---|---|
| **Novarex (노바렉스)** | ₩283.2B | Pure OEM/ODM | Self-described "Korea #1 ODM"; ₩1T capex plan for new Osong/Ochang facilities by 2027 |
| **Kolmar BNH (콜마비앤에이치)** | ₩272.9B | Pure OEM/ODM | "No.1 Korea Health Supplements ODM"; supplies 513 pharmacies with private-label products |
| **COSMAX Bio (코스맥스바이오)** | Top 10 | Pure OEM/ODM | Supplies Herbalife, KGC, LG H&H; involved in 2023 ethyl acetate recall |
| **COSMAX NBT (코스맥스엔비티)** | Top 10 | Pure OEM/ODM | Korea's largest automated supplement factory; 600+ global partner brands |
| **Seoheung (서흥)** | ₩370.8B (H1 2025 rev.) | OEM + capsule supply | ~95% domestic market share in hard capsule shells; ~40% Korean supplement OEM share by volume; 2025 H1 op. profit +83.6% YoY |

### Integrated Brands with Own Factories

| Company | 2024 Production | Notes |
|---|---|---|
| **KGC 한국인삼공사** | ₩672.3B | Vertically integrated; 80%+ red ginseng market via Cheong Kwan Jang (정관장) |
| **HY (에치와이, ex-Korea Yakult)** | ₩387.4B | Operates own fermentation/probiotic facilities |
| **종근당건강** | ₩297.4B | Brand primarily; uses Seoheung and others for OEM |

### Brand-Only (OEM users)

고려은단, GNM자연의품격, 동아제약 건강식품, 일동제약 건강기능식품, LG생활건강 건강식품 — all primarily or entirely OEM-dependent.

---

## OEM Concentration Risk Events

### Case 1 — 내츄럴엔도텍 백수오 Scandal (2015)

**The canonical Korean supplement industry risk event.**

내츄럴엔도텍 supplied "에스트로지" (Cynanchum wilfordii complex) as raw material to dozens of brands selling 백수오 supplements targeting menopausal women. In April 2015, the Korea Consumer Agency reported 21 of 32 tested baeksuweo products (65.6%) contained an unauthorized substitute plant (이엽우피소), traced back to a single upstream raw material supplier.

**Impact:** Stock fell ~85% in one month. Multiple brand products pulled from shelves simultaneously — all sharing the same upstream OEM raw material source. A single ingredient supplier failure cascaded across all downstream brands.

Prosecutors ultimately acquitted 내츄럴엔도텍 (June 2015); MFDS found contamination levels negligible (August 2017). Supreme Court upheld this in May 2025. But the cascade mechanism was fully demonstrated.

**Why it matters for this project:** Illustrates exactly why brand → manufacturer concentration mapping is structurally valuable for risk assessment.

### Case 2 — COSMAX Bio / Amorepacific Ethyl Acetate Recall (2023)

MFDS ordered recall of 13 products from two manufacturers: Amorepacific (안성) and COSMAX Bio (제천). Residual solvent ethyl acetate detected in green tea extract, where the ingredient had been declared to MFDS as ethyl-acetate-free.

COSMAX Bio as OEM manufacturer for multiple brands meant a factory-level violation simultaneously affected multiple brand clients.

---

## Industry Graph Structure (What Public Data Enables)

The complete relationship graph reconstructable from public MFDS data:

```
Company (판매원/브랜드)
  ↓
Product (제품명)
  ↓
Manufacturer (제조원) ← via 품목제조신고
  ↓
Functional Ingredient (기능성 원료)
  ↓
Functional Claim (주된기능성)
```

Secondary linkages:
- Company → License (인허가번호)
- Manufacturer → Production Volume (생산실적 보고)
- Ingredient → Adverse Events (이상사례 — aggregate only; no case-level API)

**Critical data limitation:** The `업체명` field in the MFDS product registry is the entity that filed the 품목제조신고 (the manufacturer of record), not the brand name separately. True brand → OEM manufacturer linkage requires cross-referencing the label `제조원` field, which requires either label scraping or secondary dataset merging. Doable, but not directly from a single API call.

---

## Industry Terminology Reference

| Korean Term | English | Notes |
|---|---|---|
| 건강기능식품 | Health Functional Food | Official regulatory term (식품의약품안전처) |
| 건강보조식품 | Health Supplement Food | Older term, still in common use |
| 영양제 | Nutritional supplement | Informal, daily use |
| 제조원 | Manufacturer of record | Required on label |
| 판매원 | Brand/seller | Required on label |
| 유통전문판매업 | Specialized distribution-only sales business | Brand-only operators; no factory |
| 품목제조신고 | Product manufacturing registration | Per-SKU filing with MFDS |
| 고시형 원료 | Codified/notified ingredients | Pre-approved monograph ingredients; no additional MFDS review needed |
| 개별인정형 원료 | Individually recognized ingredients | Novel ingredients requiring separate MFDS approval (120-day review) |
| 맞춤형건강기능식품 | Personalized health functional food | New 2025 system; combining products per individual consultation |
