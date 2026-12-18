#!/usr/bin/env python3
"""Build docs/pdf/Concept_Review.pdf for 02_Battery_Management_System.

Numbers cannot drift from the Markdown deliverables because the PDF re-uses them:
  * tables are extracted verbatim from docs/requirements.md and docs/concept.md (by heading),
  * calculation results come from docs/data/calc_results.json,
  * the block diagram sheet is docs/images/block_diagram.svg (scripts/build_block_diagram.py).

Usage (from 02_Battery_Management_System/):  python3 scripts/build_concept_review.py
Needs: Node.js + `playwright` with Chromium (see tools/docbuild.py).
"""
from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT.parent / "tools"))
from docbuild import REPORT_CSS, html_table, inline, print_pdf, spec_rows, svg_inline, table_after  # noqa: E402

SPEC = (DOCS / "requirements.md").read_text(encoding="utf-8")
CONCEPT = (DOCS / "concept.md").read_text(encoding="utf-8")
CALC = json.loads((DOCS / "data" / "calc_results.json").read_text(encoding="utf-8"))["calcs"]
SVG = (DOCS / "images" / "block_diagram.svg").read_text(encoding="utf-8")
FIG = "data:image/png;base64," + base64.b64encode((DOCS / "images" / "fig_thresholds.png").read_bytes()).decode()
OUT_PDF = DOCS / "pdf" / "Concept_Review.pdf"


# ----------------------------------------------------------------- content
c = {k: v["outputs"] for k, v in CALC.items()}
h4 = c["C-04"]
calc_summary = [
    ("C-01", "Dải điện áp pack", f"{c['C-01']['V_pack_min_datasheet_V']}–{c['C-01']['V_pack_max_V']} V (nom {c['C-01']['V_pack_nom_V']} V)", CALC["C-01"]["decision"]),
    ("C-03", "Dòng mỗi cell", f"{c['C-03']['I_cell_at_cont_A']} A/cell @10 A ({c['C-03']['util_cont_vs_35A_pct']} % của 35 A); sạc {c['C-03']['I_cell_chg_A']} A/cell", CALC["C-03"]["decision"]),
    ("C-04", "Tự gia nhiệt (đoạn nhiệt)",
     f"10 A: +{h4['10A']['dT_adiabatic_K']} K → {h4['10A']['T_end_degC']} °C; 15 A: +{h4['15A']['dT_adiabatic_K']} K → {h4['15A']['T_end_degC']} °C; 20 A: → {h4['20A']['T_end_degC']} °C",
     CALC["C-04"]["decision"]),
    ("C-05", "Shunt 2 mΩ", f"±{c['C-05']['I_measure_range_A']:.0f} A; {c['C-05']['P_at_10A_W']} W @10 A; {c['C-05']['P_at_20A_W']} W @20 A", CALC["C-05"]["decision"]),
    ("C-06", "Lượng tử hóa COV/CUV",
     f"COV {c['C-06']['COV_V']} V (band {c['C-06']['COV_trip_band_V'][0]}–{c['C-06']['COV_trip_band_V'][1]}), biên charger {c['C-06']['COV_margin_to_charger_mV']} mV; "
     f"CUV {c['C-06']['CUV_V']} V (band {c['C-06']['CUV_trip_band_V'][0]}–{c['C-06']['CUV_trip_band_V'][1]}), biên {c['C-06']['CUV_margin_to_2.5V_mV']} mV",
     CALC["C-06"]["decision"]),
    ("C-07", "Ngưỡng dòng",
     f"OCC {c['C-07']['OCC_band_A'][0]}–{c['C-07']['OCC_band_A'][1]} A; OCD1 {c['C-07']['OCD1_band_A'][0]}–{c['C-07']['OCD1_band_A'][1]} A; "
     f"OCD2 {c['C-07']['OCD2_band_A'][0]}–{c['C-07']['OCD2_band_A'][1]} A; SCD {c['C-07']['SCD_band_A'][0]:.0f}–{c['C-07']['SCD_band_A'][1]:.0f} A; "
     f"kiểm tra xếp tầng: {'PASS' if all(c['C-07']['checks'].values()) else 'FAIL'}",
     CALC["C-07"]["decision"]),
    ("C-08", "FET CHG/DSG", f"10 A: {c['C-08']['10A_1FET']['P_W']} W → {c['C-08']['10A_1FET']['Tj_degC']:.0f} °C; 20 A: {c['C-08']['20A_1FET']['P_W']} W → {c['C-08']['20A_1FET']['Tj_degC']:.0f} °C (1 FET/vị trí)", CALC["C-08"]["decision"]),
    ("C-09", "Inrush / predischarge", f"không PDSG: {c['C-09']['I_inrush_no_predischarge_A']:.0f} A; 47 Ω: {c['C-09']['I_PDSG_peak_A']} A, τ {c['C-09']['tau_ms']} ms, E {c['C-09']['E_resistor_J']} J", CALC["C-09"]["decision"]),
    ("C-10", "Cân bằng", f"{c['C-10']['I_bal_min_mA']}–{c['C-10']['I_bal_max_mA']} mA; die +{c['C-10']['dT_die_2cells_K']} K (2 cell); 2 % trong {c['C-10']['t_balance_2pct_h']} h", CALC["C-10"]["decision"]),
]

KEY_IDS = ["REQ-PCK-01", "REQ-PCK-02", "REQ-PCK-03", "REQ-ELE-01", "REQ-ELE-02", "REQ-ELE-03", "REQ-ELE-04",
           "REQ-ELE-07", "REQ-ELE-08", "REQ-ELE-10", "REQ-MEA-01", "REQ-MEA-02", "REQ-MEA-04", "REQ-BAL-02", "REQ-BAL-03"]
kh, kr = spec_rows(SPEC, KEY_IDS)
key_table = html_table(kh, kr, "key", keep=["ID", "Thông số", "Đơn vị", "Min", "Typ", "Max", "Điều kiện", "Loại", "Trạng thái"],
                       widths=["9%", "20%", "6%", "6%", "8%", "6%", "21%", "9%", "15%"])

op_h, op_r = table_after(CONCEPT, "## 4. Điều kiện vận hành dự kiến")
choice_h, choice_r = table_after(CONCEPT, "## 5. Kiến trúc đề xuất")
alt_h, alt_r = table_after(CONCEPT, "## 6. Phương án thay thế và đánh đổi")
tool_h, tool_r = table_after(CONCEPT, "## 7. Công cụ dự kiến")
lim_h, lim_r = table_after(SPEC, "## 4. Giới hạn cell (datasheet)")
prt_h, prt_r = table_after(SPEC, "### 5.4 Ngưỡng bảo vệ (PRT)")
flt_h, flt_r = table_after(SPEC, "### 5.6 Phản ứng lỗi và điều kiện phục hồi (FLT)")
ver_h, ver_r = table_after(SPEC, "## 7. Kế hoạch kiểm chứng")
dec_h, dec_r = table_after(SPEC, "### 8.1 Phải chốt trước schematic")
asm_h, asm_r = table_after(SPEC, "### 8.2 Giả định ảnh hưởng lớn")
trace_h, trace_r = table_after(SPEC, "## 6. Truy vết block diagram")

svg_body = svg_inline(SVG)
calc_rows = "".join(
    f"<tr><td><b>{cid}</b></td><td>{inline(t)}</td><td>{inline(res)}</td><td>{inline(dec)}</td></tr>"
    for cid, t, res, dec in calc_summary
)

doc = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<title>02_Battery_Management_System — Concept Review (rev B)</title>
<style>{REPORT_CSS}</style>
</head><body>

<h1>02_Battery_Management_System — Concept Review (pre-schematic)</h1>
<table class="meta"><tr><td><b>Phiên bản</b></td><td>Rev B · 2026-12-18 (rev A: 2026-12-17)</td><td><b>Trạng thái</b></td><td><span class="badge">Draft — chờ chốt phạm vi, chưa vẽ schematic</span></td></tr>
<tr><td><b>Nguồn số liệu</b></td><td colspan="3"><code>docs/requirements.md</code> · <code>docs/data/calc_results.json</code> · <code>docs/data/input_data.csv</code>. Mọi phép tính ở mức <b>Calculated (script, bậc 1)</b>; chưa mô phỏng, chưa đo.</td></tr></table>

<div class="cols"><div>
<h2>1. Vấn đề</h2>
<p>Pack Li-ion nhỏ cấp nguồn cho <code>01_DC_Motor_Controller</code> (10 A continuous, 20 A ≤ 2 s). BMS phải giữ <b>từng cell</b> trong giới hạn datasheet, tự cắt không phụ thuộc host, đo đủ cho SOC/log, cân bằng cell, và xử lý hai tương tác với motor controller:</p>
<ul>
<li><b>Inrush vào 660 µF bulk:</b> bật DSG trực tiếp → ≈ {c['C-09']['I_inrush_no_predischarge_A']:.0f} A (C-09) → tự kích SCD → cần predischarge.</li>
<li><b>Regen là dòng sạc:</b> phải nằm dưới OCC ({c['C-07']['OCC_band_A'][0]}–{c['C-07']['OCC_band_A'][1]} A); khi CHG OFF, motor controller phải tự hấp thụ năng lượng hãm.</li>
<li><b>Self-heating giới hạn dòng continuous</b>, không phải định mức 35 A của cell (C-04).</li>
</ul>
<h2>2. Mục tiêu prototype rev A</h2>
<ul>
<li>Pack tham chiếu 4S2P Molicel INR-18650-P28A: 10.0–16.8 V, 5.6 Ah.</li>
<li>AFE BQ76952, FET high-side back-to-back, shunt 2 mΩ, 3 NTC, predischarge, balancing nội.</li>
<li>Ngưỡng bảo vệ nằm trong giới hạn cell kể cả accuracy AFE; phản ứng lỗi và phục hồi xác định.</li>
<li>Host: STM32F407 devkit (repo 03) qua I2C + ALERT; bring-up bằng cell simulator trước cell thật.</li>
</ul>
</div><div>
<h2>Điều kiện vận hành</h2>
{html_table(op_h, op_r)}
</div></div>

<div class="sheet">{svg_body}</div>
<h2>3. Kiến trúc đề xuất</h2>
<p class="small">Trang trước: sơ đồ khối Rev B (nguồn: <code>scripts/build_block_diagram.py</code> → <code>docs/images/block_diagram.svg</code>). Thẻ B-xx khớp bảng truy vết.</p>
<h3>Lựa chọn chính</h3>
{html_table(choice_h, choice_r)}
<h3>Truy vết block ↔ requirements</h3>
{html_table(trace_h, trace_r)}

<h2 class="pb">4. Bảng thông số chính</h2>
<h3>Giới hạn cell (datasheet) và ngưỡng đề xuất cho pack</h3>
{html_table(lim_h, lim_r)}
<div class="fig"><img src="{FIG}"></div>
<p class="caption">Hình 2 — Hai đầu của cửa sổ điện áp cell: dải = accuracy AFE (±15 mV, −10…60 °C) hoặc dung sai charger (giả định ±0.5 %).</p>

<h3 class="pb">Thông số pack, điện, đo lường, cân bằng</h3>
<p class="small">Trích nguyên văn từ <code>docs/requirements.md</code> (cột nguồn/kiểm chứng đầy đủ ở file spec).</p>
{key_table}

<h3 class="pb">Cấu hình bảo vệ AFE đề xuất</h3>
{html_table(prt_h, prt_r, keep=["ID", "Bảo vệ", "Ngưỡng nominal", "Dải trip (accuracy)", "Delay", "FET cắt", "Loại", "Trạng thái", "Kiểm chứng"])}
<h3>Phản ứng lỗi và điều kiện phục hồi</h3>
{html_table(flt_h, flt_r)}

<h2 class="pb">5. Cơ sở chọn phương án</h2>
<h3>Phương án và đánh đổi</h3>
{html_table(alt_h, alt_r)}
<h3>Phép tính quyết định (calc_bms.py)</h3>
<table><thead><tr><th style="width:5%">ID</th><th style="width:13%">Nội dung</th><th style="width:35%">Kết quả</th><th>Quyết định thiết kế</th></tr></thead><tbody>{calc_rows}</tbody></table>

<h2 class="pb">6. Kế hoạch kiểm chứng</h2>
{html_table(ver_h, ver_r)}
<p class="small">Thứ tự bắt buộc: cell simulator (T-01, T-07, T-09) → PSU giới hạn dòng (T-03, T-02, T-04) → cell thật (T-05, T-06, T-08). Mô phỏng dự kiến (LTspice, chưa làm): spike VDS khi cắt SCD với L dây 0.5–1 µH; predischarge vào 660 µF.</p>
<h3>Công cụ</h3>
{html_table(tool_h, tool_r)}

<h2 class="pb">7. Quyết định còn mở</h2>
<h3>Phải chốt trước schematic</h3>
{html_table(dec_h, dec_r)}
<h3>Giả định ảnh hưởng lớn</h3>
{html_table(asm_h, asm_r)}
<h3>Nguồn chính</h3>
<ul class="small">
<li>B1 Molicel INR-18650-P28A Product Data Sheet (PDF 2021-04-16) — https://www.molicel.com/wp-content/uploads/INR18650P28A-V2-80093.pdf</li>
<li>B2 TI BQ76952 datasheet SLUSE13B (11/2021) — https://www.ti.com/lit/ds/symlink/bq76952.pdf</li>
<li>B3 TI BQ76952 Technical Reference Manual SLUUBY2B (05/2022) — https://www.ti.com/lit/ug/sluuby2/sluuby2.pdf</li>
<li>B4 TI CSD18540Q5B datasheet SLPS488B (04/2017) — https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf</li>
<li>Danh mục đầy đủ, trang/bảng và giá trị trích: <code>docs/references.md</code></li>
</ul>
</body></html>
"""
print_pdf(doc, OUT_PDF, footer="02_Battery_Management_System — Concept Review rev B")
print(f"wrote {OUT_PDF}")
