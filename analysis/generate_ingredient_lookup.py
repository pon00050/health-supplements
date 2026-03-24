"""
Generate a self-contained static HTML ingredient lookup page.

Reads the two parquet ingredient datasets and produces a single HTML file
with all ~1,267 ingredients embedded as JSON. No server required.

Usage:
    python analysis/generate_ingredient_lookup.py

Output:
    analysis/ingredient_lookup.html
"""
import json
import math
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import pandas as pd
from src.db import read_table


def _clean(val) -> float | None:
    """Convert a value to float or None, treating NaN/None/empty as None."""
    if val is None:
        return None
    try:
        f = float(val)
        return None if math.isnan(f) else f
    except (TypeError, ValueError):
        return None


def _str(val) -> str:
    """Convert to string, treating NaN/None as empty string."""
    if val is None:
        return ""
    try:
        if math.isnan(float(val)):
            return ""
    except (TypeError, ValueError):
        pass
    return str(val).strip()


def build_ingredient_records() -> list[dict]:
    records = []

    # --- I2710: 고시형 ---
    ing = read_table("ingredients")
    for _, row in ing.iterrows():
        name = _str(row.get("PRDCT_NM"))
        if not name:
            continue
        records.append({
            "name": name,
            "source": "고시형",
            "low": _clean(row.get("DAY_INTK_LOWLIMIT")),
            "high": _clean(row.get("DAY_INTK_HIGHLIMIT")),
            "unit": _str(row.get("INTK_UNIT")) or None,
            "function": _str(row.get("PRIMARY_FNCLTY")),
        })

    # --- I-0040: 개별인정형 ---
    app_df = read_table("ingredient_approvals")
    for _, row in app_df.iterrows():
        name = _str(row.get("APLC_RAWMTRL_NM"))
        if not name:
            continue
        unit = _str(row.get("intk_unit")) or None
        fnclty = _str(row.get("FNCLTY_CN")) or _str(row.get("PRIMARY_FNCLTY"))
        records.append({
            "name": name,
            "source": "개별인정형",
            "low": _clean(row.get("intk_low")),
            "high": _clean(row.get("intk_high")),
            "unit": unit,
            "function": fnclty,
        })

    return records


def _fmt_num(v: float | None) -> str:
    if v is None:
        return "—"
    return f"{v:g}"


def generate_html(records: list[dict]) -> str:
    data_json = json.dumps(records, ensure_ascii=False, separators=(",", ":"))
    today = datetime.today().strftime("%Y-%m-%d")
    total = len(records)

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>건강기능식품 원료 일일섭취량 조회</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Apple SD Gothic Neo",
                 "Malgun Gothic", sans-serif;
    font-size: 14px;
    color: #1a1a2e;
    background: #f8f9fa;
  }}
  header {{
    background: #16213e;
    color: #fff;
    padding: 20px 24px 16px;
  }}
  header h1 {{ font-size: 20px; font-weight: 700; margin-bottom: 4px; }}
  header p {{ font-size: 13px; opacity: 0.7; }}
  .controls {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 14px 24px;
    background: #fff;
    border-bottom: 1px solid #e0e0e0;
    flex-wrap: wrap;
  }}
  #search {{
    flex: 1;
    min-width: 200px;
    padding: 8px 12px;
    font-size: 15px;
    border: 1.5px solid #ccc;
    border-radius: 6px;
    outline: none;
    transition: border-color 0.2s;
  }}
  #search:focus {{ border-color: #0f3460; }}
  #source-filter {{
    padding: 8px 10px;
    font-size: 14px;
    border: 1.5px solid #ccc;
    border-radius: 6px;
    background: #fff;
    cursor: pointer;
  }}
  #count {{
    font-size: 13px;
    color: #555;
    white-space: nowrap;
  }}
  .table-wrap {{
    overflow-x: auto;
    padding: 0 24px 24px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin-top: 16px;
    background: #fff;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(0,0,0,0.08);
  }}
  thead th {{
    position: sticky;
    top: 0;
    background: #16213e;
    color: #fff;
    font-weight: 600;
    padding: 10px 14px;
    text-align: left;
    white-space: nowrap;
  }}
  tbody tr:nth-child(even) {{ background: #f5f7fa; }}
  tbody tr:hover {{ background: #e8f0fe; cursor: pointer; }}
  td {{
    padding: 8px 14px;
    border-bottom: 1px solid #eee;
    vertical-align: top;
  }}
  .badge {{
    display: inline-block;
    padding: 2px 7px;
    border-radius: 10px;
    font-size: 11px;
    font-weight: 600;
    white-space: nowrap;
  }}
  .badge-고시형 {{ background: #dbeafe; color: #1e40af; }}
  .badge-개별인정형 {{ background: #dcfce7; color: #166534; }}
  .limit {{ font-variant-numeric: tabular-nums; }}
  .unit {{ color: #555; }}
  .func {{ color: #444; max-width: 260px; }}
  .func.truncated {{ cursor: pointer; }}
  .func.truncated:hover {{ color: #0f3460; text-decoration: underline; }}
  #no-results {{
    text-align: center;
    padding: 40px;
    color: #888;
    display: none;
  }}
  footer {{
    text-align: center;
    padding: 20px;
    font-size: 12px;
    color: #888;
    border-top: 1px solid #e0e0e0;
    margin-top: 8px;
  }}
</style>
</head>
<body>
<header>
  <h1>건강기능식품 원료 일일섭취량 조회</h1>
  <p>Health Functional Food — MFDS-Approved Daily Intake Reference</p>
</header>
<div class="controls">
  <input type="text" id="search" placeholder="원료명 검색 (예: 비타민, 프로바이오틱스)..." autofocus>
  <select id="source-filter">
    <option value="all">전체 구분</option>
    <option value="고시형">고시형만</option>
    <option value="개별인정형">개별인정형만</option>
  </select>
  <span id="count"></span>
</div>
<div class="table-wrap">
  <table>
    <thead>
      <tr>
        <th>원료명</th>
        <th>구분</th>
        <th>하한</th>
        <th>상한</th>
        <th>단위</th>
        <th>기능성</th>
      </tr>
    </thead>
    <tbody id="tbody"></tbody>
  </table>
  <div id="no-results">검색 결과 없음 — 다른 원료명으로 검색해보세요.</div>
</div>
<footer>
  데이터 출처: 식품의약품안전처 (MFDS) via foodsafetykorea.go.kr &nbsp;|&nbsp;
  I2710 고시형 원료 ({total - sum(1 for r in records if r['source']=='개별인정형')}종)
  &nbsp;+&nbsp;
  I-0040 개별인정형 원료인정현황 ({sum(1 for r in records if r['source']=='개별인정형')}종)
  &nbsp;|&nbsp; Generated: {today}
</footer>
<script>
const DATA = {data_json};
const TOTAL = DATA.length;

function esc(s) {{
  return (s || "").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
}}

function fmtNum(v) {{
  if (v === null || v === undefined) return '<span style="color:#bbb">—</span>';
  const s = Number(v) % 1 === 0 ? v.toFixed(0) : v.toString();
  return '<span class="limit">' + esc(s) + '</span>';
}}

function truncFunc(s) {{
  if (!s) return '<span style="color:#bbb">—</span>';
  if (s.length <= 80) return esc(s);
  return '<span class="func truncated" title="' + esc(s) + '">' + esc(s.slice(0, 80)) + '…</span>';
}}

function render(rows) {{
  const tbody = document.getElementById("tbody");
  const noResults = document.getElementById("no-results");
  if (!rows.length) {{
    tbody.innerHTML = "";
    noResults.style.display = "block";
    document.querySelector("table").style.display = "none";
    document.getElementById("count").textContent = "0 / " + TOTAL.toLocaleString() + "종";
    return;
  }}
  noResults.style.display = "none";
  document.querySelector("table").style.display = "";
  document.getElementById("count").textContent =
    rows.length.toLocaleString() + " / " + TOTAL.toLocaleString() + "종";
  tbody.innerHTML = rows.map(r => `<tr>
    <td><strong>${{esc(r.name)}}</strong></td>
    <td><span class="badge badge-${{esc(r.source)}}">${{esc(r.source)}}</span></td>
    <td>${{fmtNum(r.low)}}</td>
    <td>${{fmtNum(r.high)}}</td>
    <td class="unit">${{esc(r.unit || "")}}</td>
    <td class="func">${{truncFunc(r.function)}}</td>
  </tr>`).join("");
}}

function filter() {{
  const q = document.getElementById("search").value.toLowerCase().replace(/\\s+/g,"");
  const src = document.getElementById("source-filter").value;
  const rows = DATA.filter(r => {{
    const nameMatch = r.name.toLowerCase().replace(/\\s+/g,"").includes(q);
    const srcMatch = src === "all" || r.source === src;
    return nameMatch && srcMatch;
  }});
  render(rows);
}}

document.getElementById("search").addEventListener("input", filter);
document.getElementById("source-filter").addEventListener("change", filter);

render(DATA);
</script>
</body>
</html>
"""


def main() -> None:
    print("Loading ingredient data from parquets...")
    records = build_ingredient_records()
    n_g = sum(1 for r in records if r['source'] == '\uace0\uc2dc\ud615')
    n_a = sum(1 for r in records if r['source'] == '\uac1c\ubcc4\uc778\uc815\ud615')
    print(f"  gosihyeong (I2710):    {n_g:>4} records")
    print(f"  gaebyyeol  (I-0040):   {n_a:>4} records")
    print(f"  Total:                 {len(records):>4} records")

    html = generate_html(records)

    out = Path(__file__).parent / "ingredient_lookup.html"
    out.write_text(html, encoding="utf-8")
    print(f"\n[OK] Written to {out}")
    print(f"  File size: {out.stat().st_size / 1024:.0f} KB")
    print(f"  Open in browser: file:///{out.as_posix()}")


if __name__ == "__main__":
    main()
