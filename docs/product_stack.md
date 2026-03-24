# Product Stack and Build Strategy

*March 23, 2026. Phase: Pre-discovery.*

---

## The Stack Insight

The three evaluated candidates are not separate products. They are one product in three layers, sharing a common data foundation. The natural build order follows buyer compulsion — enter where buyers are *forced* to pay, then extend upward.

```
Layer 3 — Market Intelligence (later)
  OEM Manufacturer Mapping
  ├── Serves: distributors, investors, regulators
  ├── Built from: same MFDS product/manufacturer pipeline
  └── Revenue model: data subscription, API licensing

Layer 2 — Compliance Intelligence (bundled feature)
  Functional Claim Compliance Checker
  ├── Serves: supplement brand marketing/RA teams
  ├── Built from: same ingredient database (I2710 + I-0050)
  └── Revenue model: bundled into SaaS, or separate API tier

Layer 1 — Entry Point (build first)
  맞춤형 Compliance Management SaaS
  ├── Serves: 맞춤형 operators (pharmacies, clinics) — legally compelled
  ├── Requires: MFDS ingredient database (I2710 + I-0050)
  └── Revenue model: monthly SaaS subscription
```

**Why Layer 1 first:** It is the only layer with a legally compelled buyer today. It also requires building the MFDS ingredient database — which becomes the shared foundation for all three layers. There is no extra cost to building Layer 2 once Layer 1's database exists.

---

## Layer 1 — 맞춤형 Compliance SaaS (MVP Scope)

### Core Features

**1. Combination-Rule Validation Engine**
- Input: list of products selected for a customer's combination
- Logic: checks each functional ingredient across all selected products against MFDS-approved daily intake upper limits (I2710 + I-0050)
- Checks: duplicate-function stacking, dosage form eligibility, maximum items-per-combination limit (별표 2)
- Output: pass/fail per combination with flagged violations and suggested corrections

**2. Customer Consultation Record**
- Per-sale record: customer name, product names, functional ingredients, dosage, date
- Stored with 2-year retention guarantee
- Exportable for MFDS inspection (PDF or structured format)

**3. Supply/Procurement Log**
- Per-shipment record: supplier, product, quantity, date
- 2-year retention
- Exportable

**4. 관리사 Work Log**
- Activity log for the designated 관리사
- Tracks consultation count, dates, products handled
- Ties to the operator's 영업신고 record

**5. Recall Tracking**
- If MFDS issues a recall notice for a product in the operator's inventory, flag it
- Generate customer notification list from consultation records
- Retain recall documentation for 2 years

**6. Label Output Generator**
- Auto-generates the required per-customer label content from consultation record:
  - Customer name, product names, ingredient names, dosage, operator business name/address

### What MVP Explicitly Excludes (Scope Control)

- No consumer-facing interface (B2C recommendation — this is what 에프아이소프트 does; not the target)
- No inventory management (existing pharmacy POS systems handle this)
- No e-prescription integration (complex; add later)
- No 맞춤형 operator search/discovery for consumers

---

## Layer 2 — Claim Compliance Intelligence (Bundled Feature)

Once the MFDS ingredient database is built for Layer 1, the claim compliance checker requires:

1. Parsing the 고시형 / 개별인정형 allowed wording from MFDS guidelines (PDFs → structured DB)
2. Building a wording validator: input marketing copy → output allowed/prohibited classification + recommended wording

**Buyer:** Supplement brand marketing/regulatory affairs staff
**Trigger for adding:** When the Layer 1 pipeline and ingredient DB is stable, this becomes a 2-4 week extension, not a new project

**Revenue model options:**
- Bundled into Layer 1 SaaS (increases value proposition for operators who are also brand agents)
- Separate API product for supplement brands (new buyer segment)

---

## Layer 3 — OEM Manufacturer Intelligence (Later)

Once the product-manufacturer pipeline is mature from Layers 1 and 2, the intelligence layer adds:

1. Brand → Manufacturer relationship mapping (cross-referencing 제조원 field from label data with MFDS registry)
2. Factory concentration scoring (how many products/brands depend on each OEM)
3. Recall blast radius estimation
4. Production volume trends (from I0310 annual data)

**Buyer:** Distributors, investors (M&A due diligence), regulators (systemic risk monitoring)
**Note:** This layer was the weakest on buyer compulsion as a standalone, but becomes defensible when it emerges from an already-built data pipeline rather than a greenfield investment.

---

## Build Sequence and Critical Path

```
Step 1: Ingest MFDS Ingredient Databases
  ├── I2710 (고시형 원료) — daily intake limits, allowed claims
  ├── I-0050 (개별인정형 원료) — individually approved ingredients
  └── Parse 별표 2 combination rules from law.go.kr HWP file
  → This is the data foundation for ALL three layers

Step 2: Build Combination-Rule Validation Engine
  ├── Rule logic: intake limits, duplicate function, dosage form eligibility
  └── Test against known product combinations
  → Core technical differentiator; must be correct

Step 3: Build Record Management (Consultation, Supply, Recall)
  ├── Simple CRUD with 2-year retention
  └── Export to PDF for MFDS inspection compliance
  → Relatively standard SaaS work

Step 4: Build Label Output Generator
  ├── Template from regulatory requirements (03_regulatory_framework.md)
  └── Auto-fills from consultation record
  → Reduces operator manual work significantly

Step 5: MVP Launch + Operator Onboarding
  ├── Target: 5-10 pharmacies in early cohort
  ├── Channel: 대한약사회 or 한국영양사협회 connections
  └── Validate: Does the combination engine catch real violations? Do operators actually use the record system?

Step 6: Claim Compliance Intelligence (after MVP stable)
  └── Extend the ingredient database to claim wording validation

Step 7: Market Intelligence Layer (after sufficient pipeline data)
  └── OEM mapping, production concentration, recall intelligence
```

---

## Key Risks and Mitigations

| Risk | Probability | Mitigation |
|---|---|---|
| Large pharmacy POS vendors (HiROM, YakPo) add 맞춤형 compliance module | Medium (18-24 month window) | Speed to market; establish operator relationships before they enter |
| 대한약사회 or KHFF builds free software | Low (1 year has passed; incentive misaligned) | Partnership approach instead of adversarial positioning |
| MFDS enforcement intensity remains low (operators don't feel urgency) | Medium | Target operators who already got inspection visits; word-of-mouth from those caught with inadequate records |
| Market stays too small to sustain SaaS business (< 1,000 outlets registering) | Low | Industry tailwinds (personalization trend); enforcement will increase as MFDS builds capacity |
| 별표 2 combination rules are revised, breaking the validation engine | Low (regulations recently finalized) | Build rule engine with update architecture; subscribe to MFDS 입법예고 alerts |

---

## Distribution Channel Options

| Channel | Access Path | Notes |
|---|---|---|
| 대한약사회 | Training portal (eduhff.kpanet.or.kr) | 6-hour mandatory training — every new 맞춤형 operator goes through this; natural partnership for software handoff |
| 한국영양사협회 | Training portal (dietitian.or.kr) | Growing nutritionist segment; separate channel from pharmacy |
| Direct outreach to registered operators | MFDS operator registry (if accessible) or regional 지방식약청 announcements | Cold outreach to 743 known registered outlets |
| Industry events | 팜엑스포, 건강기능식품 industry conferences | Vendors already demonstrating nascent tools — good place to enter |
| KHFF membership network | Requires relationship building | Long-term channel; not immediate |

---

## Relationship to Existing Projects

| Project | Connection |
|---|---|
| kr-forensic-finance | Direct architecture reuse: ETL pipeline, DuckDB analytics layer, FastAPI, FastMCP server patterns all directly applicable to MFDS API ingestion and the SaaS backend |
| QA learning curriculum | Test suite methodology (301 tests) directly applicable to validating combination-rule engine correctness |
| Career development | 맞춤형 SaaS could become the structural capital project to demonstrate before July 2026 deadline; compatible with the A+C (Network + Structural) optimization strategy |

---

## Open Questions for Discovery Phase

These must be answered with actual operator interviews before committing to a build:

1. **How are operators currently managing their records?** (Paper? Excel? Basic notes?) What pain do they feel?
2. **Have any operators been inspected?** What did inspectors check for? Were any cited for inadequate records?
3. **What is the pharmacy operator's actual technical sophistication?** Will they adopt a SaaS or need a simpler tool?
4. **What are they already paying for software?** (Existing pharmacy POS, accounting, etc.) — establishes willingness-to-pay anchor
5. **Is the combination-rule complexity actually painful?** Or do operators mostly stick to 1-2 products per customer and avoid the combinatorial edge cases?
6. **Who is the actual decision-maker at a pharmacy for software purchases?** Pharmacist-owner, manager, or admin?

Target: 5-10 interviews with registered 맞춤형 operators before writing a line of code.
