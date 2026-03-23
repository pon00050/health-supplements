# Incumbent Analysis — White Space Verification

*Source: Research agent, March 23, 2026. Purpose: Test 1 (White Space) of the project selection framework.*

---

## Summary Finding

**The space is genuinely unoccupied.**

No Korean startup and no global platform has built a structured, public-data-based industry intelligence or compliance management product for the Korean 건강기능식품 sector. What exists is a fragmented set of point solutions — government raw data portals, B2B OEM procurement marketplaces, manual RA consulting services, and broad global market reports — none of which combine regulatory, manufacturer, product, and compliance data into a commercial product layer.

---

## Category Map

### 1. Government Data Infrastructure (Not Commercial Products)

**MFDS 식의약 데이터 포털** (data.mfds.go.kr) / **식품안전나라** (foodsafetykorea.go.kr) / **공공데이터포털** (data.go.kr)

What it does: Raw open API endpoints and file downloads covering HFF product registrations, licensing, ingredient DBs, adverse event statistics.

What it does NOT do: No search interface for competitive intelligence, no entity linking across datasets, no trend analysis, no compliance checking. It is raw upstream data, not a product.

Space occupied: None commercially. It is input material.

---

**FMIS 기능성농식품자원정보서비스** (fmis.kr) — Korea Food Research Institute

What it does: Reference library for approved functional ingredient lists (고시형 + 개별인정형), export guidelines, market statistics.

What it does NOT do: Explicitly states data cannot be used as legal grounds. No product-to-manufacturer mapping, no claim audit, no competitive intelligence.

Space occupied: None commercially.

---

### 2. Korean Market Intelligence — Trade Associations (Not Platforms)

**한국건강기능식품협회 KHFF** (khff.or.kr)

What it does: Annual market size surveys, consumer purchase surveys, trade journal (건식투데이), member education. Data published as PDFs/press releases.

What it does NOT do: No API, no structured database product, no competitor mapping. Detailed data requires membership or report purchase.

Space occupied: Annual aggregate statistics only, in static formats. No structured queryable product.

---

**aT 한국농수산식품유통공사 FIS** (atfis.or.kr)

What it does: Food industry statistics portal covering production output and export/import by category.

What it does NOT do: No brand-level or manufacturer-level granularity, no real-time data, no compliance tooling.

Space occupied: None commercially relevant.

---

### 3. OEM/Manufacturer Matching — Transactional, Not Intelligence

**QOEM, Caretlink (칼렛링크), Bionce, K홀세일, 건강산**

What they do: B2B OEM brokerage and wholesale distribution platforms — connect brands with GMP-certified factories for small-run supplement production. Production matchmaking.

What they do NOT do: No regulatory compliance data, no ingredient claim databases, no manufacturer regulatory history, no structured intelligence layer. These are procurement platforms.

Space occupied: Production/logistics matchmaking only. Not competitive with an intelligence or compliance positioning.

---

**Foodpolis 한국식품산업클러스터진흥원** (foodpolis.kr)

What it does: Government-sponsored cluster platform with contract manufacturing matchmaking, raw material supplier listings.

What it does NOT do: Not a commercial SaaS. Patchwork data, no competitive intelligence, no compliance audit.

Space occupied: Quasi-government portal.

---

### 4. Regulatory Compliance Consulting — Manual Services, Not Platforms

**Freyr Solutions Korea** (freyrsolutions.co.kr)

What it does: End-to-end MFDS regulatory submission services — product classification, label review, dossier compilation. Claims "regulatory software solutions" but these are internal workflow tools for consultants, not a market-facing data platform.

What it does NOT do: No self-serve intelligence product, no industry-wide data layer, no manufacturer mapping.

Space occupied: Compliance consulting for individual product registrations only.

---

**REACH24H / ChemLinked** (chemlinked.com)

What it does: Asia-Pacific multi-market regulatory intelligence platform. Covers Korean food and supplement regulations. Provides regulatory alerts, ingredient compliance research, expert interpretation of MFDS rules.

What it does NOT do: Not Korea-supplement-specific. Does not map manufacturers, product registries, or OEM relationships. Does not aggregate MFDS product data into a competitive intelligence layer. Focused on regulatory text interpretation — "what does the regulation say" — not market mapping.

Space occupied: Regulatory text intelligence. Overlapping on "what does Korean regulation say" but not on structured industry mapping or compliance management.

**This is the closest incumbent.** The gap between what ChemLinked does (text interpretation) and what the target product does (structured data product + compliance execution layer) is well-defined.

---

**RegASK** (regask.com)

What it does: Agentic AI regulatory intelligence — interprets global regulatory documents, flags updates. Has published MFDS-related content.

What it does NOT do: Not Korea-specialist or supplement-specialist. No Korean HFF data layer.

Space occupied: None in Korean supplement compliance specifically.

---

### 5. Consumer-Facing Supplement Apps (B2C, Not B2B)

**건강비밀 (by ㈜와이즈셀렉션)**

What it does: B2C supplement recommendation app. MFDS/MoHW data-sourced recommendation algorithm. Also licenses a B2B API to retailers and pharmacies.

What it does NOT do: Not a B2B intelligence platform. No manufacturer data, no compliance audit, no industry mapping.

Space occupied: Consumer recommendation vertical.

---

**에프아이소프트**

What it does: B2B personalized HFF *recommendation engine* using health survey data and prescription data. Clients: 안국건강, 대웅제약, HY.

What it does NOT do: Recommendation only — not compliance record management, no combination-rule validation, no regulatory filings support.

Space occupied: Recommendation engine only. **Does not compete with compliance management.**

---

### 6. Brand Protection (Adjacent, Not Intelligence)

**Marqvision (마크비전)**

What it does: AI-based brand protection platform monitoring Korean e-commerce for unauthorized/counterfeit supplement listings.

What it does NOT do: No regulatory compliance data, no manufacturer mapping, no product registry intelligence.

Space occupied: IP/channel enforcement only.

---

### 7. Global Market Research

**Euromonitor International**

What it does: Annual "Dietary Supplements in South Korea" report — market size, brand share, category segmentation, distribution analysis, 5-year forecast.

What it does NOT do: No product-level data, no ingredient claim compliance, no manufacturer registry, no OEM mapping. Reports are static PDFs costing thousands of USD — not a queryable platform.

Space occupied: High-level market sizing only, static annual format.

**Mintel, SPINS, Grand View Research, Polaris Market Research**

All produce static reports or US-centric retail scan data. Korean HFF coverage is thin, at aggregate level, no manufacturer detail. Space occupied: None.

---

**FoodChain ID**

What it does: Supplement label compliance checker covering 220+ countries. Formula/ingredient regulatory status, dosage checks, health claim validation, labeling generation.

What it does NOT do: Built for US/EU supplement frameworks. Korean HFF claim compliance (고시형/개별인정형 functionality claims) is not its focus. No Korean product registry data, no manufacturer mapping.

Space occupied: Partial overlap on label compliance only, but not built for MFDS-specific claim structures. Not designed for 맞춤형 system.

---

## White Space Map

| Dimension | Incumbent | Gap |
|---|---|---|
| Regulatory text intelligence (what rules say) | ChemLinked (partial), RegASK (shallow) | Korea-native, MFDS-structured interpretation |
| Product registry / market mapping | MFDS open API (raw), Euromonitor (aggregate) | No queryable, structured, live product-manufacturer-ingredient map |
| Manufacturer capability + regulatory track record | QOEM/Caretlink (transactional brokerage) | No GMP status + production history + recall record layer |
| Claim compliance checker (MFDS-native) | FoodChain ID (US/EU-centric) | No tool built on 고시형/개별인정형 claim structures |
| Adverse event intelligence | MFDS internal (no private layer) | No commercial monitoring product |
| Competitive intelligence (live, structured) | Euromonitor (static PDF, annual) | No live queryable competitive intelligence product |
| OEM-to-brand relationship mapping | None | Entirely unoccupied |
| 맞춤형 compliance management | None | **Entirely unoccupied. No software vendor.** |

The space of "structured, public-data-based industry compliance infrastructure" for the Korean HFF industry is genuinely unoccupied as of March 2026.
