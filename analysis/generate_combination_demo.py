"""
Generate a self-contained HTML combination validator demo.

Embeds all ingredient limit data as JSON. Validation logic runs entirely
in the browser — no server, no Python, no dependencies.

Usage:
    python analysis/generate_combination_demo.py

Output:
    analysis/combination_validator_demo.html
"""
import json
import math
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from src.db import read_table
from src.rules import validate_combination


# ── Data loading ──────────────────────────────────────────────────────────────

def _clean(val) -> float | None:
    if val is None:
        return None
    try:
        f = float(val)
        return None if math.isnan(f) else f
    except (TypeError, ValueError):
        return None


def _str(val) -> str:
    if val is None:
        return ""
    try:
        if math.isnan(float(val)):
            return ""
    except (TypeError, ValueError):
        pass
    return str(val).strip()


def build_ingredient_data() -> list[dict]:
    """Build unified ingredient list for embedding in HTML."""
    records = []

    ing = read_table("ingredients")
    for _, row in ing.iterrows():
        name = _str(row.get("PRDCT_NM"))
        if not name:
            continue
        records.append({
            "name": name,
            "source": "I2710",
            "low": _clean(row.get("DAY_INTK_LOWLIMIT")),
            "high": _clean(row.get("DAY_INTK_HIGHLIMIT")),
            "unit": _str(row.get("INTK_UNIT")) or None,
        })

    app_df = read_table("ingredient_approvals")
    for _, row in app_df.iterrows():
        name = _str(row.get("APLC_RAWMTRL_NM"))
        if not name:
            continue
        records.append({
            "name": name,
            "source": "I-0040",
            "low": _clean(row.get("intk_low")),
            "high": _clean(row.get("intk_high")),
            "unit": _str(row.get("intk_unit")) or None,
        })

    return records


# ── Scenario computation ──────────────────────────────────────────────────────

SCENARIOS = [
    {
        "title": "시나리오 1 — 안전한 조합",
        "subtitle": "약사가 비타민 C 500 mg + 프로바이오틱스 10억 CFU + 비타민 D 0.005 mg 조합을 권장하는 경우.",
        "combo": [("비타민 C", 500, "mg"), ("프로바이오틱스", 1e9, "CFU"), ("비타민 D", 0.005, "mg")],
    },
    {
        "title": "시나리오 2 — 한도 초과",
        "subtitle": "같은 고객이 별도로 비타민 C 보충제를 이미 복용 중이라면? (누적 1,500 mg)",
        "combo": [("비타민 C", 1500, "mg"), ("프로바이오틱스", 1e9, "CFU"), ("비타민 D", 0.015, "mg")],
    },
]


def compute_scenarios() -> list[dict]:
    out = []
    for s in SCENARIOS:
        rows = []
        for r in validate_combination(s["combo"]):
            rows.append({
                "name": r.ingredient_name,
                "qty": r.quantity,
                "unit": r.unit,
                "status": r.status.value,
                "low": r.reference_low,
                "high": r.reference_high,
                "ref_unit": r.reference_unit or "",
                "source": r.source or "",
            })
        out.append({"title": s["title"], "subtitle": s["subtitle"], "rows": rows})
    return out


# ── HTML generation ───────────────────────────────────────────────────────────

STATUS_META = {
    "PASS":          {"label": "PASS",      "bg": "#d1fae5", "fg": "#065f46"},
    "EXCEEDS_UPPER": {"label": "상한 초과",  "bg": "#fee2e2", "fg": "#991b1b"},
    "BELOW_LOWER":   {"label": "하한 미달",  "bg": "#fef3c7", "fg": "#92400e"},
    "NO_LIMIT":      {"label": "한도 미설정","bg": "#dbeafe", "fg": "#1e40af"},
    "UNKNOWN":       {"label": "미인식",     "bg": "#f3f4f6", "fg": "#6b7280"},
    "UNIT_MISMATCH": {"label": "단위 불일치","bg": "#ede9fe", "fg": "#7c3aed"},
}


def generate_html(ingredient_data: list[dict], scenarios: list[dict]) -> str:
    today = datetime.today().strftime("%Y-%m-%d")
    n_g = sum(1 for r in ingredient_data if r["source"] == "I2710")
    n_a = sum(1 for r in ingredient_data if r["source"] == "I-0040")
    total = len(ingredient_data)

    data_json = json.dumps(ingredient_data, ensure_ascii=False, separators=(",", ":"))
    scenarios_json = json.dumps(scenarios, ensure_ascii=False, separators=(",", ":"))
    status_meta_json = json.dumps(STATUS_META, ensure_ascii=False, separators=(",", ":"))

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>건강기능식품 조합 검증 데모</title>
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Apple SD Gothic Neo",
               "Malgun Gothic", sans-serif;
  font-size: 14px;
  color: #1a1a2e;
  background: #f0f2f5;
  line-height: 1.6;
}}
a {{ color: inherit; text-decoration: none; }}

/* Layout */
.page {{ max-width: 900px; margin: 0 auto; padding: 24px 16px; }}

/* Header */
header {{
  background: linear-gradient(135deg, #16213e 0%, #0f3460 100%);
  color: #fff;
  padding: 28px 32px 24px;
  border-radius: 10px;
  margin-bottom: 24px;
}}
header h1 {{ font-size: 22px; font-weight: 700; margin-bottom: 6px; }}
header p {{ font-size: 13px; opacity: 0.75; margin-top: 4px; }}
.header-meta {{
  display: flex; gap: 16px; margin-top: 14px; flex-wrap: wrap;
}}
.pill {{
  background: rgba(255,255,255,0.12);
  border-radius: 20px;
  padding: 4px 12px;
  font-size: 12px;
  font-weight: 600;
}}

/* Cards */
.card {{
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  margin-bottom: 20px;
  overflow: hidden;
}}
.card-header {{
  padding: 16px 20px 12px;
  border-bottom: 1px solid #f0f0f0;
}}
.card-header h2 {{ font-size: 16px; font-weight: 700; color: #16213e; }}
.card-header p {{ font-size: 12px; color: #888; margin-top: 3px; }}
.card-body {{ padding: 0; }}

/* Tables */
table {{
  width: 100%;
  border-collapse: collapse;
}}
thead th {{
  background: #1a1a2e;
  color: #fff;
  font-size: 12px;
  font-weight: 600;
  padding: 9px 14px;
  text-align: left;
  white-space: nowrap;
}}
tbody tr:hover {{ background: #f5f7ff; }}
td {{
  padding: 9px 14px;
  border-bottom: 1px solid #f0f0f0;
  font-size: 13px;
  vertical-align: middle;
}}
tbody tr:last-child td {{ border-bottom: none; }}
.ing-name {{ font-weight: 600; color: #16213e; }}
.num {{ font-variant-numeric: tabular-nums; }}

/* Status badge */
.badge {{
  display: inline-block;
  padding: 3px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 700;
  white-space: nowrap;
}}

/* Interactive section */
.controls {{
  display: flex;
  gap: 12px;
  padding: 16px 20px;
  flex-wrap: wrap;
  align-items: flex-end;
  border-bottom: 1px solid #f0f0f0;
}}
.field {{ display: flex; flex-direction: column; gap: 4px; }}
.field label {{ font-size: 12px; font-weight: 600; color: #555; }}
input[type=text], input[type=number], select {{
  padding: 8px 12px;
  font-size: 14px;
  border: 1.5px solid #d0d5dd;
  border-radius: 6px;
  outline: none;
  background: #fff;
  transition: border-color 0.15s;
  font-family: inherit;
}}
input[type=text]:focus, input[type=number]:focus, select:focus {{
  border-color: #0f3460;
  box-shadow: 0 0 0 3px rgba(15,52,96,0.08);
}}
#name-input {{ width: 220px; }}
#qty-input {{ width: 110px; }}
#unit-select {{ width: 90px; }}

.result-area {{ padding: 16px 20px; min-height: 80px; }}
.result-big {{
  border-radius: 8px;
  padding: 14px 18px;
  font-size: 17px;
  font-weight: 700;
  margin-bottom: 12px;
  display: inline-block;
}}
.result-table {{ margin-top: 4px; width: auto; }}
.result-table td {{
  padding: 5px 14px 5px 0;
  border: none;
  font-size: 13px;
  color: #444;
}}
.result-table td:first-child {{ font-weight: 600; color: #222; width: 90px; }}
.placeholder {{ color: #aaa; font-size: 13px; padding: 8px 0; }}

/* Footer */
footer {{
  text-align: center;
  padding: 16px;
  font-size: 12px;
  color: #999;
  margin-top: 8px;
}}
</style>
</head>
<body>
<div class="page">

<header>
  <h1>건강기능식품 맞춤형 조합 검증</h1>
  <p>Health Functional Food — MFDS Combination Compliance Validator</p>
  <p style="margin-top:8px;font-size:12px;opacity:0.65">
    맞춤형건강기능식품판매업(2025.1.3 시행) 시행규칙 별표 2 조합 규정 준수 여부를
    식약처 공개 데이터 기반으로 실시간 검증합니다.
  </p>
  <div class="header-meta">
    <span class="pill">I2710 고시형 {n_g}종</span>
    <span class="pill">I-0040 개별인정형 {n_a}종</span>
    <span class="pill">총 {total:,}종 원료</span>
    <span class="pill">Generated {today}</span>
  </div>
</header>

<!-- Scenarios rendered by JS on load -->
<div id="scenarios"></div>

<!-- Interactive validator -->
<div class="card">
  <div class="card-header">
    <h2>직접 검증해보기</h2>
    <p>원료명 · 일일 섭취량 · 단위를 입력하면 MFDS 기준과 비교한 결과를 즉시 표시합니다.</p>
  </div>
  <div class="card-body">
    <div class="controls">
      <div class="field">
        <label for="name-input">원료명</label>
        <input type="text" id="name-input" placeholder="예: 비타민 C" autocomplete="off">
      </div>
      <div class="field">
        <label for="qty-input">일일 섭취량</label>
        <input type="number" id="qty-input" value="500" min="0" step="any">
      </div>
      <div class="field">
        <label for="unit-select">단위</label>
        <select id="unit-select">
          <option value="mg">mg</option>
          <option value="g">g</option>
          <option value="μg">μg</option>
          <option value="CFU">CFU</option>
          <option value="IU">IU</option>
          <option value="mL">mL</option>
        </select>
      </div>
    </div>
    <div class="result-area" id="result-area">
      <p class="placeholder">원료명을 입력하세요.</p>
    </div>
  </div>
</div>

</div><!-- .page -->

<footer>
  데이터 출처: 식품의약품안전처 (MFDS) foodsafetykorea.go.kr &nbsp;|&nbsp;
  I2710 고시형 + I-0040 개별인정형 &nbsp;|&nbsp; Generated: {today}
</footer>

<script>
// ─── Embedded data ────────────────────────────────────────────────────────────
const INGREDIENTS = {data_json};
const SCENARIOS   = {scenarios_json};
const STATUS_META = {status_meta_json};

// ─── Validation engine (mirrors src/rules.py) ─────────────────────────────────
const MASS_UNITS = new Set(["mg", "g", "μg"]);
const TO_MG = {{ mg: 1, g: 1000, "μg": 0.001 }};

// Build lookup map: name → record (I2710 takes priority)
const LOOKUP = {{}};
// Add I-0040 first (lower priority)
for (const r of INGREDIENTS) {{
  if (r.source === "I-0040") LOOKUP[r.name] = r;
}}
// Overwrite with I2710 (higher priority)
for (const r of INGREDIENTS) {{
  if (r.source === "I2710") LOOKUP[r.name] = r;
}}

function normToMg(qty, unit) {{
  return qty * TO_MG[unit];
}}

function unitsCompatible(a, b) {{
  if (MASS_UNITS.has(a) && MASS_UNITS.has(b)) return true;
  return a === b;
}}

function validate(name, qty, unit) {{
  const ref = LOOKUP[name.trim()];
  if (!ref) return {{ status: "UNKNOWN", ref: null }};

  if (ref.high === null || ref.high === undefined) {{
    return {{ status: "NO_LIMIT", ref }};
  }}

  const refUnit = ref.unit;
  if (refUnit && !unitsCompatible(unit, refUnit)) {{
    return {{ status: "UNIT_MISMATCH", ref }};
  }}

  let qtyCmp, highCmp, lowCmp;
  if (MASS_UNITS.has(unit) && MASS_UNITS.has(refUnit)) {{
    qtyCmp  = normToMg(qty, unit);
    highCmp = normToMg(ref.high, refUnit);
    lowCmp  = ref.low !== null ? normToMg(ref.low, refUnit) : null;
  }} else {{
    qtyCmp  = qty;
    highCmp = ref.high;
    lowCmp  = ref.low;
  }}

  if (qtyCmp > highCmp)                           return {{ status: "EXCEEDS_UPPER", ref }};
  if (lowCmp !== null && qtyCmp < lowCmp)         return {{ status: "BELOW_LOWER",   ref }};
  return {{ status: "PASS", ref }};
}}

// ─── Rendering helpers ────────────────────────────────────────────────────────
function esc(s) {{
  return String(s ?? "").replace(/&/g,"&amp;").replace(/</g,"&lt;")
         .replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}}

function fmtNum(v) {{
  if (v === null || v === undefined) return "—";
  const n = Number(v);
  if (n >= 1e9) return (n / 1e9).toLocaleString() + "×10⁹";
  if (n >= 1e6) return n.toLocaleString();
  return n % 1 === 0 ? n.toFixed(0) : n.toPrecision(4).replace(/\\.?0+$/, "");
}}

function badge(status) {{
  const m = STATUS_META[status] || {{ label: status, bg: "#f3f4f6", fg: "#333" }};
  return `<span class="badge" style="background:${{esc(m.bg)}};color:${{esc(m.fg)}}">${{esc(m.label)}}</span>`;
}}

function refRange(ref) {{
  if (!ref) return "—";
  const lo = ref.low !== null ? fmtNum(ref.low) : "제한없음";
  const hi = ref.high !== null ? fmtNum(ref.high) : "—";
  const u  = ref.unit || "";
  return `${{lo}} – ${{hi}} ${{u}}`.trim();
}}

// ─── Render scenarios ─────────────────────────────────────────────────────────
function renderScenarios() {{
  const container = document.getElementById("scenarios");
  let html = "";
  for (const s of SCENARIOS) {{
    let rows = "";
    for (const r of s.rows) {{
      const m = STATUS_META[r.status] || {{ bg: "#f3f4f6", fg: "#333", label: r.status }};
      const lo = r.low !== null ? fmtNum(r.low) : "제한없음";
      const hi = r.high !== null ? fmtNum(r.high) : "—";
      const refStr = `${{lo}} – ${{hi}} ${{r.ref_unit}}`.trim();
      rows += `<tr>
        <td class="ing-name">${{esc(r.name)}}</td>
        <td class="num">${{fmtNum(r.qty)}} ${{esc(r.unit)}}</td>
        <td><span class="badge" style="background:${{m.bg}};color:${{m.fg}}">${{m.label}}</span></td>
        <td class="num" style="color:#555">${{refStr}}</td>
        <td style="color:#aaa;font-size:12px">${{esc(r.source)}}</td>
      </tr>`;
    }}
    html += `
    <div class="card">
      <div class="card-header">
        <h2>${{esc(s.title)}}</h2>
        <p>${{esc(s.subtitle)}}</p>
      </div>
      <div class="card-body">
        <table>
          <thead><tr>
            <th>원료명</th><th>섭취량</th><th>결과</th>
            <th>MFDS 기준</th><th>출처</th>
          </tr></thead>
          <tbody>${{rows}}</tbody>
        </table>
      </div>
    </div>`;
  }}
  container.innerHTML = html;
}}

// ─── Interactive validator ────────────────────────────────────────────────────
function runValidation() {{
  const name = document.getElementById("name-input").value.trim();
  const qty  = parseFloat(document.getElementById("qty-input").value);
  const unit = document.getElementById("unit-select").value;
  const area = document.getElementById("result-area");

  if (!name) {{
    area.innerHTML = '<p class="placeholder">원료명을 입력하세요.</p>';
    return;
  }}
  if (isNaN(qty) || qty < 0) {{
    area.innerHTML = '<p class="placeholder">유효한 섭취량을 입력하세요.</p>';
    return;
  }}

  const {{ status, ref }} = validate(name, qty, unit);
  const m = STATUS_META[status] || {{ label: status, bg: "#f3f4f6", fg: "#333" }};

  const refRangeStr = ref ? refRange(ref) : "—";
  const matchedName = ref ? esc(ref.name) : "—";
  const source      = ref ? esc(ref.source) : "—";

  area.innerHTML = `
    <div class="result-big" style="background:${{m.bg}};color:${{m.fg}}">${{esc(m.label)}}</div>
    <table class="result-table">
      <tr><td>원료명</td><td>${{esc(name)}}</td></tr>
      <tr><td>입력값</td><td class="num">${{fmtNum(qty)}} ${{esc(unit)}}</td></tr>
      <tr><td>MFDS 기준</td><td class="num">${{refRangeStr}}</td></tr>
      <tr><td>DB 일치명</td><td>${{matchedName}}</td></tr>
      <tr><td>출처</td><td>${{source}}</td></tr>
    </table>`;
}}

document.getElementById("name-input").addEventListener("input",  runValidation);
document.getElementById("qty-input").addEventListener("input",   runValidation);
document.getElementById("unit-select").addEventListener("change", runValidation);

// ─── Init ─────────────────────────────────────────────────────────────────────
renderScenarios();
document.getElementById("name-input").focus();
</script>
</body>
</html>
"""


# ── Entry point ───────────────────────────────────────────────────────────────

def main() -> None:
    import sys as _sys
    _sys.stdout.reconfigure(encoding="utf-8")

    print("Loading data...")
    ingredient_data = build_ingredient_data()
    n_g = sum(1 for r in ingredient_data if r["source"] == "I2710")
    n_a = sum(1 for r in ingredient_data if r["source"] == "I-0040")
    print(f"  I2710  (gosihyeong):  {n_g:>4} records")
    print(f"  I-0040 (gaebyyeol):   {n_a:>4} records")

    print("Computing scenarios...")
    scenarios = compute_scenarios()
    for s in scenarios:
        for r in s["rows"]:
            print(f"  {r['name'][:20]:20s} -> {r['status']}")

    print("Generating HTML...")
    html = generate_html(ingredient_data, scenarios)

    out = Path(__file__).parent / "combination_validator_demo.html"
    out.write_text(html, encoding="utf-8")
    print(f"\n[OK] Written to {out}")
    print(f"     Size: {out.stat().st_size / 1024:.0f} KB")
    print(f"     Open: file:///{out.as_posix()}")


if __name__ == "__main__":
    main()
