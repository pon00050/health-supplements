# Framework Scorecard — Seven-Test Analysis

*Applied: March 23, 2026. Framework: Project Selection Framework (crystallized March 2026).*

---

## Three Candidates Evaluated

| ID | Candidate | Description |
|---|---|---|
| A | OEM Manufacturer Intelligence Platform | Public-data-based structured mapping of Brand → Product → Manufacturer → Ingredient at industry scale |
| B | MFDS Functional Claim Compliance Intelligence | Ingredient → allowed claims → prohibited wording structured database; claim validation for supplement brands |
| C | 맞춤형 건강기능식품 Compliance Management SaaS | Software for 맞춤형 operators: combination-rule validation, consultation records, 2-year document retention, 관리사 logs |

---

## Seven-Test Scores

### Test 1 — White Space Verification

**Is the space genuinely unoccupied?**

| Candidate | Score | Evidence |
|---|---|---|
| A | Pass | No tool maps brand → OEM relationships at scale. QOEM/Caretlink is procurement, not intelligence. Euromonitor is aggregate. |
| B | Pass | ChemLinked covers regulatory text but is NOT built on 고시형/개별인정형 claim structures. FoodChain ID is US/EU-native. No Korean-native claim validator exists. |
| C | **Strong Pass** | No purpose-built compliance software exists — confirmed across all search results. Pharmacy POS systems do not cover this. 에프아이소프트 does recommendations, not compliance records. |

---

### Test 2 — Structural Gap

**Is the gap structural — or just overlooked?**

| Candidate | Score | Evidence |
|---|---|---|
| A | Pass | MFDS publishes raw data but has no incentive to productize it. The `업체명` ambiguity (manufacturer vs brand in one field) makes this non-trivial to replicate. Architectural constraint. |
| B | Pass | MFDS defines allowed claims but builds zero execution infrastructure. KHFF runs pre-review but doesn't commoditize it — their revenue depends on the consulting moat. Incentive misalignment gap. |
| C | **Strong Pass** | Textbook "law written, execution infrastructure absent." System launched January 2025. MFDS is already inspecting operators (August-November 2025). 11 months in and no software vendor has entered. |

---

### Test 3 — Public Data

**Is the raw material already publicly available?**

| Candidate | Score | Evidence |
|---|---|---|
| A | Pass | MFDS product registry (C003/HtfsInfoService03), production volume (I0310), licensing data — all public. `RAWMTRL_NM` is free text requiring NLP parsing. Brand → OEM cross-reference requires label scraping. "Public but scattered and unstructured" = the exact gap. |
| B | Pass | 고시형 원료 list (I2710), 개별인정형 API (I-0050), advertising guideline PDFs — public but scattered across multiple MFDS publications. Wording rules require parsing PDFs. |
| C | Pass | Combination-rule engine built on MFDS ingredient databases (I2710, I-0050) — both public. Daily intake limits per ingredient available. The SaaS itself is software built on top of this public data. |

---

### Test 4 — Buyer Compulsion

**Are buyers structurally forced to need this?**

| Candidate | Score | Evidence |
|---|---|---|
| A | **Fail** | Distributors and investors would find it useful, but no buyer is *structurally forced* to pay. No compliance obligation. No workflow failure without it. Due diligence use case exists but is infrequent and small-market. "Useful but can function without it." |
| B | Pass | KHFF pre-review is mandatory before using health claims. Getting claim wording wrong = rejection + rewrite + fine exposure. Small brands can't afford RA consultants for every review. Current workaround (read MFDS PDFs + RA firm) is slow, expensive, error-prone. "If buyer's boss asked them to justify their workaround, they'd be embarrassed." |
| C | **Strong Pass** | Operators are *legally required* to maintain records. MFDS already conducting inspections. Penalties: ₩30M fine / business suspension. Operators with paper records face real audit exposure today. Maximum compulsion signal. |

---

### Test 5 — Interface Position

**Does this sit at the boundary between two systems that don't communicate well?**

| Candidate | Score | Evidence |
|---|---|---|
| A | Pass | Sits between: regulatory filing system ↔ market intelligence layer. If major OEM recall occurred (백수오 2015 scale), this product would become critical for blast radius assessment. |
| B | Pass | Sits between: MFDS regulatory text ↔ brand marketing copy. Two independently designed systems with different languages, formats, and incentives. |
| C | **Strong Pass** | Sits between: MFDS regulatory mandate ↔ pharmacy/clinic daily operations. If MFDS increases enforcement intensity (likely as market grows), this product becomes MORE critical. "If this system collapsed, would this product become more important?" Yes — textbook infrastructure position. |

---

### Test 6 — Leverage

**Can one person serve many via code/automation/structure?**

| Candidate | Score | Evidence |
|---|---|---|
| A | Pass | Dataset serves multiple buyers. Pipeline directly recombines kr-forensic-finance architecture (ETL, DuckDB, API layer). Reusable artifact (dataset/API). |
| B | Pass | One claim database serves all brands. API-based delivery. Recombines Python + API + NLP skills. |
| C | Pass | SaaS serves all 743+ current operators (and growing). Combination-rule engine built once, serves all. Recombines Python + data pipeline skills already demonstrated. Note: this candidate requires more full-stack SaaS work than A or B, which are more purely data pipeline. |

---

### Test 7 — Smart Adversary

**Would a smart adversary who wanted to kill this idea be able to?**

| Candidate | Score | Evidence |
|---|---|---|
| A | **Fail** | Strongest argument: "Korean supplement brands don't have a culture of paying for structured competitive intelligence, and no single identified buyer is compelled to pay. The product is interesting but not essential." No strong structural counter available. This remains a genuine blocker. |
| B | Pass | Adversary: "KHFF could build this and bundle it into membership, killing any commercial product." Counter: They've had years and haven't — their incentive is to preserve the consulting moat, not commoditize review. MFDS guideline maintenance is execution cost, not structural risk. |
| C | **Partial Pass** | Adversary 1: "Market is tiny — 743 outlets at ₩100K/month = ₩89M ARR ceiling." Counter: 2.5% penetration in an 11-month market; enforcement tightening drives adoption; window closes when large pharmacy POS vendors add this feature (estimated 18-24 months). Adversary 2: "대한약사회 could build free software, killing commercial products." Counter: They've had a year; their incentive is training fees, not software. Strongest remaining argument is timing/execution risk, not structural blocker. |

---

## Summary Table

| Test | A: OEM Map | B: Claim Intelligence | C: 맞춤형 SaaS |
|---|---|---|---|
| 1. White space | Pass | Pass | **Strong Pass** |
| 2. Structural gap | Pass | Pass | **Strong Pass** |
| 3. Public data | Pass | Pass | Pass |
| 4. Buyer compelled | **Fail** | Pass | **Strong Pass** |
| 5. Interface position | Pass | Pass | **Strong Pass** |
| 6. Leverage | Pass | Pass | Pass |
| 7. Survives adversary | **Fail** | Pass | Partial Pass |
| **Verdict** | **No-go** | **Viable (module)** | **Build** |

---

## Weighted Opportunity Score (7 Dimensions)

| Dimension | Weight | A | B | C |
|---|---|---|---|---|
| Infrastructure role | 25% | 20 | 20 | **25** |
| Interface position | 20% | 15 | 18 | **20** |
| Regulatory density | 15% | 10 | 12 | **15** |
| Leverage potential | 15% | 12 | 12 | 10 |
| Network capital exposure | 10% | 5 | 7 | **10** |
| AI-augmentable | 10% | 8 | 9 | 7 |
| Energy sustainability | 5% | 4 | 4 | 4 |
| **Total** | | **74** | **82** | **91** |

Threshold: 70/100. All three pass. C scores highest by significant margin.

---

## Hard Exclusion Filter Check (Candidate C)

| Filter | Status |
|---|---|
| Output is consulting labor, not a reusable artifact | ❌ Not excluded — output is a SaaS product |
| Requires fighting a well-funded incumbent in core market | ❌ Not excluded — no incumbent exists |
| Revenue model depends on discretionary buyer behavior | ❌ Not excluded — legally compelled buyer |
| Requires 2+ years of domain acquisition before output | ❌ Not excluded — domain acquirable; kr-forensic-finance architecture reusable |
| Gap only visible with optimistic regulatory assumptions | ❌ Not excluded — MFDS is already inspecting operators |
| Product operates at end-user layer, not infrastructure | ❌ Not excluded — sits between regulatory mandate and daily operations |

No hard exclusions triggered.

---

## Capital Accumulation (Candidate C)

| Capital Type | What Accumulates |
|---|---|
| Structural | Owns the only combination-rule engine + compliance record infrastructure for this regulatory requirement. Proprietary transaction data across all registered operators over time. |
| Institutional | Relationship with 대한약사회 (training channel partner), MFDS compliance ecosystem, pharmacy community — equivalent to what Embassy/전산법인 would provide in other domains |
| Network | Direct access to pharmacists, healthcare professionals, eventually 한국건강기능식품협회 |
| Technical | MFDS API integration, rule-engine architecture, compliance SaaS — extends kr-forensic-finance pipeline experience into healthcare compliance domain |
| Narrative | "Built Korea's first 맞춤형 건강기능식품 compliance infrastructure" — specific, credible, defensible |

A project that produces revenue AND accumulates all five capital types passes the capital logic test.
