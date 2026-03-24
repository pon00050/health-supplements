# 맞춤형건강기능식품 Regulatory Framework

*Source: Research agent, March 23, 2026.*

---

## Legislative Timeline

| Date | Event |
|---|---|
| January 23, 2024 | 건강기능식품에 관한 법률 amendment passed (법률 제20138호) — creates 맞춤형건강기능식품판매업 as a new business category |
| January 3, 2025 | Law enters into force (공포·시행) — system legally operative |
| March 19, 2025 | 시행규칙 amendments promulgated (총리령 제2027호) — full technical rules in place: facility standards, qualification requirements, record-keeping formats, labeling rules, combination limits |
| March 2025 onward | Operators begin registering and operating |
| August–November 2025 | MFDS conducts nationwide compliance inspections (실태조사) — hygiene, dosage form compliance, consultation record storage, labeling |
| February 2026 | ~743 registered outlets (~2.5% penetration) |

**Governing law:** 건강기능식품에 관한 법률 (Act on Health Functional Foods), as amended
**Implementing rules:** 건강기능식품에 관한 법률 시행규칙 별표 2 신설 (March 2025)
**Full text:** law.go.kr → search 건강기능식품에 관한 법률

---

## Who Can Operate

Any business that:
1. Employs (or is operated by) a qualified **맞춤형건강기능식품관리사**
2. Has the required 소분·조합 (portioning/combination) facility — may be outsourced (위탁)
3. Files a business notification (영업신고) with the regional 지방식약청

**Not restricted to pharmacies.** Eligible professions for the mandatory 관리사 role:
의사 / 치과의사 / 한의사 / 약사 / 한약사 / 간호사 / 영양사

The 관리사 must complete a **6-hour initial training** (신규교육, online) and **3-hour refresher training** (보수교육).

Training portals:
- 대한약사회: eduhff.kpanet.or.kr
- 한국영양사협회: dietitian.or.kr

---

## Registered Outlet Count (February 2026)

| Type | Count |
|---|---|
| Pharmacies (약국) | ~626 |
| 한의원 | 14 |
| 내과 | 11 |
| General clinics | 11 |
| Other specialties | ~81 |
| **Total** | **~743** |

**National pharmacy count:** ~25,000 (HIRA, 2024)
**Current penetration:** ~2.5% — early-adoption phase

Growth trajectory: ~600+ pharmacies by January 2026, ~20 new registrations/week as of February 2026. Clinic-type registrations growing faster proportionally. Adoption pace has slowed from initial burst — compliance software or association incentives would be the primary accelerants.

---

## Compliance Obligations

### A. Combination Work Records (소분·조합 작업기록) — 2-year retention

Per-sale record must include:
- Product name(s)
- Quantity
- Date of combination/portioning
- Sales date and details (판매명세내역)

### B. Supply/Procurement Records (공급받은 건강기능식품 내역) — 2-year retention

Per-shipment record must include:
- Supplier business name
- Product name
- Quantity
- Transaction date
- Supplier contact information

### C. Recall Records — 2-year retention from recall date

If a product is found or suspected unsafe, operator must execute recall and retain documentation.

### D. 관리사 Work Log

The designated 관리사 must maintain a professional activity log. Failure triggers fine (see below).

### E. 관리사 Appointment/Dismissal Notification

Changes in the designated 관리사 must be reported to authorities.

---

## Per-Customer Label Requirements

Every product delivered to a customer must include on its container:

- Customer's name (상담한 소비자 성명)
- Component product name(s) (제품명)
- Functional ingredient name(s) (기능성 원료명)
- Daily serving amount and method (일일섭취량 및 섭취방법)
- Business name and address (영업소 명칭 및 소재지)

Additionally: all labeling information for every combined/portioned product must be provided to the customer before or at point of sale.

---

## Combination Rules (시행규칙 별표 2)

- **Daily intake cap enforcement:** Combined products cannot push any single functional ingredient above its approved daily intake upper limit (일일섭취량 상한). The combination-rule engine must check each ingredient across all items in the combination.
- **Dosage form restrictions:** Only specified eligible 제형 (dosage forms) may be mixed together.
- **Duplicate function restriction:** Products sharing the same 기능성 (functional claim) cannot be combined in a way that causes double-dosing above the allowed limit.
- **Maximum items per combination:** An explicit upper limit exists on the number of distinct products combinable in a single package (exact ceiling in 별표 2 full text at law.go.kr).
- **No pharmaceutical products:** No 의약품 components permitted.

Full text of 별표 2 (HWP): https://www.law.go.kr/flDownload.do?flSeq=150032201

---

## Penalties

| Violation | Penalty |
|---|---|
| Operating without 영업신고 (unlicensed) | 5 years imprisonment or ₩50 million fine |
| Operating without designated 맞춤형건강기능식품관리사 | **3 years imprisonment or ₩30 million fine** |
| Failure to report 관리사 appointment/dismissal | Up to ₩3 million administrative fine (과태료) |
| Failure to maintain 관리사 work records | Up to ₩3 million administrative fine (과태료) |
| Failure to maintain supply/sales records (2-year retention) | Up to ₩3 million administrative fine (과태료) |
| Repeat/severe violations | Business suspension, registration revocation |
| Post-suspension continued operation | Fines up to 2× value of sales during suspension (과징금) |

The ₩30M / 3-year penalty for operating without a 관리사 is the highest-stakes compliance risk for individual operators. This makes 관리사 designation tracking and record maintenance the primary compliance pain points.

---

## Existing Software Vendors

**No purpose-built compliance management software for 맞춤형건강기능식품 has been identified as of March 2026.**

Adjacent players:
- **에프아이소프트:** Personalized HFF *recommendation engine* (not compliance records) — clients include 안국건강, 대웅제약, HY
- **Existing pharmacy POS systems (HiROM, YakPo, etc.):** Cover prescription dispensing and inventory; not designed for combination-rule validation, consultation logging, or 2-year regulatory record retention
- **팜엑스포 2026 vendors:** Showcasing nascent "consultation and algorithm analysis programs" — demonstrations, not deployed products

MFDS has been conducting compliance inspections since August 2025. Operators using paper records or basic spreadsheets already face audit exposure.

---

## Implied TAM

| Scenario | Registered outlets | Monthly SaaS fee | Annual ARR |
|---|---|---|---|
| Current market (Feb 2026) | 743 | ₩100,000 | ₩890M |
| 10% pharmacy penetration | ~2,500 | ₩100,000 | ₩3.0B |
| 50% pharmacy penetration | ~12,500 | ₩100,000 | ₩15.0B |

Clinics/hospitals add a further increment. The 25,000-pharmacy addressable market grows by ~450 net new pharmacies/year.

The current market is small by SaaS standards. The strategic bet is on enforcement maturation (MFDS tightening) driving registration penetration from 2.5% toward 20-30% over 3-5 years.
