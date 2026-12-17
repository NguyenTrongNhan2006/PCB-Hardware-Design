#!/usr/bin/env python3
"""Build the concept-review PDF for 02_Battery_Management_System.

The PDF re-uses the same sources as the Markdown deliverables so numbers cannot drift:
  * tables are extracted verbatim from ../01_Requirements/Requirements_Spec.md and
    ../00_Concept/Concept.md (by section heading),
  * calculation results come from ../04_Design_Calculations/calc_results.json,
  * the block diagram is ../00_Concept/block_diagram.svg.

Usage:  python3 build_concept_review.py
Needs:  Node.js with the `playwright` package and a Chromium build (HTML -> PDF).
Output: Battery_Management_System_Concept_Review.pdf
"""
from __future__ import annotations

import html
import json
import re
import base64
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SPEC = (ROOT / "01_Requirements" / "Requirements_Spec.md").read_text(encoding="utf-8")
CONCEPT = (ROOT / "00_Concept" / "Concept.md").read_text(encoding="utf-8")
CALC = json.loads((ROOT / "04_Design_Calculations" / "calc_results.json").read_text(encoding="utf-8"))["calcs"]
SVG = (ROOT / "00_Concept" / "block_diagram.svg").read_text(encoding="utf-8")
FIG = (ROOT / "04_Design_Calculations" / "fig_thresholds.png").read_bytes()
FIG = "data:image/png;base64," + base64.b64encode(FIG).decode()
OUT_HTML = Path(tempfile.mkdtemp()) / "concept_review.html"  # print source, not kept
OUT_PDF = HERE / "Battery_Management_System_Concept_Review.pdf"


# ----------------------------------------------------------------- markdown helpers
def inline(md: str) -> str:
    s = html.escape(md.strip(), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table_after(md: str, heading: str, nth: int = 0) -> tuple[list[str], list[list[str]]]:
    """Return (header, rows) of the nth markdown table after a heading line."""
    idx = md.index(heading)
    lines = md[idx:].splitlines()
    tables, cur = [], []
    for ln in lines[1:]:
        if ln.startswith("#") and tables and not cur:
            break
        if ln.startswith("|"):
            cur.append(ln)
        elif cur:
            tables.append(cur)
            cur = []
            if len(tables) > nth:
                break
    if cur:
        tables.append(cur)
    t = tables[nth]
    return split_row(t[0]), [split_row(r) for r in t[2:]]


def html_table(header, rows, cls="", keep=None, widths=None) -> str:
    cols = list(range(len(header))) if keep is None else [header.index(k) for k in keep]
    out = [f'<table class="{cls}"><thead><tr>']
    for j, c in enumerate(cols):
        w = f' style="width:{widths[j]}"' if widths else ""
        out.append(f"<th{w}>{inline(header[c])}</th>")
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>" + "".join(f"<td>{inline(r[c])}</td>" for c in cols) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def spec_rows(ids: list[str]) -> tuple[list[str], list[list[str]]]:
    header = None
    found = {}
    for line in SPEC.splitlines():
        if line.startswith("| ID | Thông số"):
            header = split_row(line)
        m = re.match(r"\| (REQ-[A-Z]+-\d+) \|", line)
        if m and m.group(1) in ids:
            found[m.group(1)] = split_row(line)
    missing = [i for i in ids if i not in found]
    if missing:
        raise SystemExit(f"IDs not found in spec: {missing}")
    return header, [found[i] for i in ids]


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
kh, kr = spec_rows(KEY_IDS)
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

svg_body = SVG[SVG.index("<svg"):]
svg_body = re.sub(r'width="[^"]+pt" height="[^"]+pt"', '', svg_body, count=1)
calc_rows = "".join(
    f"<tr><td><b>{cid}</b></td><td>{inline(t)}</td><td>{inline(res)}</td><td>{inline(dec)}</td></tr>"
    for cid, t, res, dec in calc_summary
)

doc = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<title>02_Battery_Management_System — Concept Review (rev A)</title>
<style>
@page {{ size: A4 landscape; margin: 12mm 12mm 14mm 12mm; }}
body {{ font-family: "DejaVu Sans", sans-serif; font-size: 8.6pt; color: #191919; line-height: 1.32; }}
h1 {{ font-size: 17pt; margin: 0 0 2mm 0; }}
h2 {{ font-size: 12pt; margin: 4mm 0 1.5mm 0; border-bottom: 1.2pt solid #257de0; padding-bottom: 0.8mm; }}
h3 {{ font-size: 9.6pt; margin: 2.5mm 0 1mm 0; }}
p, li {{ margin: 0.8mm 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; page-break-inside: auto; }}
tr {{ page-break-inside: avoid; }}
th, td {{ border: 0.5pt solid #c8c8c8; padding: 0.9mm 1.4mm; vertical-align: top; text-align: left; }}
th {{ background: #eef3fa; font-weight: bold; }}
code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 7.8pt; background: #f3f3f3; padding: 0 1px; }}
.meta td {{ border: none; padding: 0.4mm 2mm 0.4mm 0; }}
.badge {{ display: inline-block; background: #fff4ec; border: 0.6pt solid #f47230; padding: 0.6mm 2mm; border-radius: 2mm; font-weight: bold; }}
.small {{ font-size: 7.6pt; color: #444; }}
.cols {{ display: flex; gap: 6mm; }} .cols > div {{ flex: 1; }}
.fig {{ text-align: center; margin: 1mm 0; }}
.fig img {{ width: 78%; }}
.caption {{ font-size: 7.6pt; color: #555; text-align: center; margin-top: 0.5mm; }}
.pb {{ page-break-before: always; }}
td:first-child {{ white-space: nowrap; }}
.key td:nth-child(1), .key td:nth-child(8), .key td:nth-child(9) {{ white-space: nowrap; }}
.diagram {{ text-align: center; }} .diagram svg {{ width: 100%; height: 160mm; }}
</style>
</head><body>

<h1>02_Battery_Management_System — Concept Review (pre-schematic)</h1>
<table class="meta"><tr><td><b>Phiên bản</b></td><td>rev A · 2026-12-17</td><td><b>Trạng thái</b></td><td><span class="badge">Draft — chờ chốt phạm vi, chưa vẽ schematic</span></td></tr>
<tr><td><b>Nguồn số liệu</b></td><td colspan="3"><code>01_Requirements/Requirements_Spec.md</code> · <code>04_Design_Calculations/calc_results.json</code> · <code>02_References/input_data.csv</code>. Mọi phép tính ở mức <b>Calculated (script, bậc 1)</b>; chưa mô phỏng, chưa đo.</td></tr></table>

<div class="cols"><div>
<h2>1. Vấn đề</h2>
<p>Pack Li-ion nhỏ cấp nguồn cho <code>01_DC_Motor_Controller</code> (10 A continuous, 20 A ≤ 2 s). BMS phải giữ <b>từng cell</b> trong giới hạn datasheet, tự cắt không phụ thuộc host, đo đủ cho SOC/log, cân bằng cell, và xử lý hai tương tác với motor controller:</p>
<ul>
<li><b>Inrush vào 660 µF bulk:</b> bật DSG trực tiếp → ≈ {c['C-09']['I_inrush_no_predischarge_A']:.0f} A (C-09) → tự kích SCD → cần predischarge.</li>
<li><b>Regen là dòng sạc:</b> phải nằm dưới OCC ({c['C-07']['OCC_band_A'][0]}–{c['C-07']['OCC_band_A'][1]} A); khi CHG OFF, motor controller phải tự hấp thụ năng lượng hãm.</li>
<li><b>Self-heating giới hạn dòng continuous</b>, không phải định mức 35 A của cell (C-04).</li>
</ul>
<h2>2. Mục tiêu rev A</h2>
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

<h2 class="pb">3. Kiến trúc đề xuất và block diagram</h2>
<div class="diagram">{svg_body}</div>
<p class="caption">Hình 1 — Block diagram (nguồn chỉnh sửa: <code>00_Concept/block_diagram.dot</code>). Đỏ đậm = công suất, xanh dương = điều khiển, xanh lá = đo lường, cam nét đứt = bảo vệ/fault; nền xám = ngoài BMS PCB.</p>

<h2 class="pb">4. Bảng thông số chính</h2>
<h3>Giới hạn cell (datasheet) và ngưỡng đề xuất cho pack</h3>
{html_table(lim_h, lim_r)}
<div class="fig"><img src="{FIG}"></div>
<p class="caption">Hình 2 — Hai đầu của cửa sổ điện áp cell: dải = accuracy AFE (±15 mV, −10…60 °C) hoặc dung sai charger (giả định ±0.5 %).</p>

<h3 class="pb">Thông số pack, điện, đo lường, cân bằng</h3>
<p class="small">Trích nguyên văn từ <code>Requirements_Spec.md</code> (cột nguồn/kiểm chứng đầy đủ ở file spec).</p>
{key_table}

<h3 class="pb">Cấu hình bảo vệ AFE đề xuất</h3>
{html_table(prt_h, prt_r, keep=["ID", "Bảo vệ", "Ngưỡng nominal", "Dải trip (accuracy)", "Delay", "FET cắt", "Loại", "Trạng thái", "Kiểm chứng"])}
<h3>Phản ứng lỗi và điều kiện phục hồi</h3>
{html_table(flt_h, flt_r)}

<h2 class="pb">5. Cơ sở chọn phương án</h2>
<h3>Lựa chọn chính</h3>
{html_table(choice_h, choice_r)}
<h3>Phương án và đánh đổi</h3>
{html_table(alt_h, alt_r)}
<h3>Phép tính quyết định (calc_bms.py)</h3>
<table><thead><tr><th style="width:5%">ID</th><th style="width:13%">Nội dung</th><th style="width:35%">Kết quả</th><th>Quyết định thiết kế</th></tr></thead><tbody>{calc_rows}</tbody></table>
<h3>Truy vết block ↔ requirements</h3>
{html_table(trace_h, trace_r)}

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
<li>Danh mục đầy đủ, trang/bảng và giá trị trích: <code>02_References/References.md</code></li>
</ul>
</body></html>
"""
OUT_HTML.write_text(doc, encoding="utf-8")

JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [src, out] = process.argv.slice(1);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + src, { waitUntil: 'load' });
  await p.pdf({ path: out, format: 'A4', landscape: true, printBackground: true,
    displayHeaderFooter: true, headerTemplate: '<div></div>',
    footerTemplate: '<div style="font-size:7px;width:100%;text-align:center;color:#666;font-family:DejaVu Sans">02_Battery_Management_System — Concept Review rev A — trang <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
    margin: { top: '12mm', bottom: '14mm', left: '12mm', right: '12mm' } });
  await b.close();
})();
"""
subprocess.run(["node", "-e", JS, str(OUT_HTML), str(OUT_PDF)], check=True)
print(f"wrote {OUT_PDF}")
