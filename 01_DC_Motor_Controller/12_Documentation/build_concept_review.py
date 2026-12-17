#!/usr/bin/env python3
"""Build the concept-review PDF for 01_DC_Motor_Controller.

The PDF re-uses the same sources as the Markdown deliverables so numbers cannot drift:
  * tables are extracted verbatim from ../01_Requirements/Requirements_Spec.md and
    ../00_Concept/Concept.md (by section heading),
  * calculation results come from ../04_Design_Calculations/calc_results.json,
  * the block diagram is ../00_Concept/block_diagram.svg.

Usage:  python3 build_concept_review.py
Needs:  Node.js with the `playwright` package and a Chromium build (HTML -> PDF).
Output: DC_Motor_Controller_Concept_Review.pdf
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
FIG = (ROOT / "04_Design_Calculations" / "fig_ripple_loss.png").read_bytes()
FIG = "data:image/png;base64," + base64.b64encode(FIG).decode()
OUT_HTML = Path(tempfile.mkdtemp()) / "concept_review.html"  # print source, not kept
OUT_PDF = HERE / "DC_Motor_Controller_Concept_Review.pdf"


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
L07 = c["C-07"]
calc_summary = [
    ("C-01", "Dòng stall không giới hạn",
     f"{c['C-01']['I_stall_12V']} A @12 V · {c['C-01']['I_stall_16.8V']} A @16.8 V · {c['C-01']['I_stall_26V']} A @26 V",
     CALC["C-01"]["decision"]),
    ("C-02", "R_sense / VREF / ICHOP",
     f"5 mΩ; VREF {c['C-02']['VREF_for_20A [V]']} V → 20 A; band chưa hiệu chuẩn {c['C-02']['ICHOP_band_uncal [A]'][0]}–{c['C-02']['ICHOP_band_uncal [A]'][1]} A; "
     f"P {c['C-02']['P_Rsense_10A [W]']} W @10 A, {c['C-02']['P_Rsense_20A_D1 [W]']} W @20 A",
     CALC["C-02"]["decision"]),
    ("C-03", "OCP phần cứng quy ra dòng",
     f"VSP OCP {c['C-03']['I_VSP_OCP [A]']:.0f} A; VDS OCP {c['C-03']['I_VDS_OCP_hot [A]']:.0f}–{c['C-03']['I_VDS_OCP_25C [A]']:.0f} A",
     CALC["C-03"]["decision"]),
    ("C-04", "Ripple dòng motor (L = 24.5 µH)",
     f"16.8 V: {c['C-04']['dIpp_16.8V_20kHz [A]']} / {c['C-04']['dIpp_16.8V_40kHz [A]']} / {c['C-04']['dIpp_16.8V_50kHz [A]']} A @20/40/50 kHz; "
     f"cần L ≥ {c['C-04']['L_min_for_target_at_20kHz [uH]']:.0f} µH @20 kHz",
     CALC["C-04"]["decision"]),
    ("C-05", "Động học chopping",
     f"overshoot {c['C-05']['overshoot_A']} A; sụt trong tOFF {c['C-05']['decay_in_tOFF_A']} A; f_chop ≤ {c['C-05']['f_chop_max_kHz']} kHz; I_peak {c['C-05']['I_peak_at_chop_A']} A",
     CALC["C-05"]["decision"]),
    ("C-06", "IDRIVE và charge pump",
     f"t_r {c['C-06']['t_rise_ns']:.0f} ns, t_f {c['C-06']['t_fall_ns']:.0f} ns; QG cho phép {c['C-06']['QG_limit_at_40kHz_nC']:.0f} nC @40 kHz (FET 41 nC)",
     CALC["C-06"]["decision"]),
    ("C-07", "Tổn hao FET / Tj (10 A, Ta 40 °C)",
     f"HS FET {L07['10A_16.8V_20kHz']['P_HS_switching_FET_W']} W → {L07['10A_16.8V_20kHz']['Tj_HS_degC']} °C @20 kHz; "
     f"{L07['10A_16.8V_40kHz']['P_HS_switching_FET_W']} W → {L07['10A_16.8V_40kHz']['Tj_HS_degC']} °C @40 kHz; "
     f"{L07['10A_26V_40kHz']['P_HS_switching_FET_W']} W → {L07['10A_26V_40kHz']['Tj_HS_degC']} °C @26 V/40 kHz",
     CALC["C-07"]["decision"]),
    ("C-09", "Tụ bulk",
     f"I_rms {c['C-09']['I_cap_rms_A']} A; C_min {c['C-09']['C_min_uF']:.0f} µF; ΔV {c['C-09']['dV_with_660uF_V']} V với 660 µF",
     CALC["C-09"]["decision"]),
    ("C-10", "Stall 20 A",
     f"FET {c['C-10']['P_FET_static_W']} W → Tj {c['C-10']['Tj_steady_degC']:.0f} °C; cuộn dây {c['C-10']['P_motor_winding_W']:.0f} W, ΔT {c['C-10']['dT_winding_2s_K']} K/2 s",
     CALC["C-10"]["decision"]),
    ("C-14", "So sánh H-bridge tích hợp",
     f"DRV8874: {c['C-14']['P_at_6A_W']} W dẫn @6 A (giới hạn 6 A peak)",
     CALC["C-14"]["decision"]),
]

KEY_IDS = ["REQ-PWR-01", "REQ-OUT-01", "REQ-OUT-02", "REQ-OUT-04", "REQ-OUT-05", "REQ-CTL-02", "REQ-CTL-03",
           "REQ-PWR-06", "REQ-MEA-01", "REQ-PROT-01", "REQ-PROT-02", "REQ-PROT-03", "REQ-PROT-05",
           "REQ-PROT-06", "REQ-THM-01", "REQ-THM-04"]
kh, kr = spec_rows(KEY_IDS)
key_table = html_table(kh, kr, "key", keep=["ID", "Thông số", "Đơn vị", "Min", "Typ", "Max", "Điều kiện", "Loại", "Trạng thái"],
                       widths=["9%", "20%", "5%", "6%", "8%", "6%", "22%", "9%", "15%"])

op_h, op_r = table_after(CONCEPT, "## 4. Điều kiện vận hành dự kiến")
choice_h, choice_r = table_after(CONCEPT, "## 5. Kiến trúc đề xuất")
alt_h, alt_r = table_after(CONCEPT, "## 6. Phương án thay thế và đánh đổi")
tool_h, tool_r = table_after(CONCEPT, "## 7. Công cụ dự kiến")
ref_h, ref_r = table_after(SPEC, "## 3. Dữ liệu tải tham chiếu")
ver_h, ver_r = table_after(SPEC, "## 6. Kế hoạch kiểm chứng")
dec_h, dec_r = table_after(SPEC, "### 7.1 Phải chốt trước schematic")
asm_h, asm_r = table_after(SPEC, "### 7.2 Giả định ảnh hưởng lớn")
trace_h, trace_r = table_after(SPEC, "## 5. Truy vết block diagram")

svg_body = SVG[SVG.index("<svg"):]
svg_body = re.sub(r'width="[^"]+pt" height="[^"]+pt"', '', svg_body, count=1)

calc_rows = "".join(
    f"<tr><td><b>{cid}</b></td><td>{inline(t)}</td><td>{inline(res)}</td><td>{inline(dec)}</td></tr>"
    for cid, t, res, dec in calc_summary
)

doc = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<title>01_DC_Motor_Controller — Concept Review (rev A)</title>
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
</style></head><body>

<h1>01_DC_Motor_Controller — Concept Review (pre-schematic)</h1>
<table class="meta"><tr><td><b>Phiên bản</b></td><td>rev A · 2026-12-17</td><td><b>Trạng thái</b></td><td><span class="badge">Draft — chờ chốt phạm vi, chưa vẽ schematic</span></td></tr>
<tr><td><b>Nguồn số liệu</b></td><td colspan="3"><code>01_Requirements/Requirements_Spec.md</code> · <code>04_Design_Calculations/calc_results.json</code> · <code>02_References/input_data.csv</code>. Mọi phép tính ở mức <b>Calculated (script, bậc 1)</b>; chưa mô phỏng, chưa đo.</td></tr></table>

<div class="cols"><div>
<h2>1. Vấn đề</h2>
<p>Điều khiển hai chiều một motor DC chổi than bằng H-bridge, chạy từ pack Li-ion 4S của project 02 hoặc PSU 12/24 V. Ba điểm khó quyết định kiến trúc:</p>
<ul>
<li><b>Dòng stall ≫ dòng định mức:</b> motor tham chiếu R = 0.115 Ω → {c['C-01']['I_stall_12V']}–{c['C-01']['I_stall_26V']} A khi rotor đứng yên (C-01), so với 6 A continuous → bắt buộc giới hạn dòng cycle-by-cycle bằng phần cứng.</li>
<li><b>Ripple phụ thuộc inductance motor:</b> L = 24.5 µH cho ΔIpp {c['C-04']['dIpp_14.4V_20kHz [A]']}–{c['C-04']['dIpp_16.8V_20kHz [A]']} A ở 20 kHz (C-04) — lớn hơn dòng định mức.</li>
<li><b>Regen khi nguồn là pack có BMS:</b> CHG FET của BMS có thể OFF → năng lượng hãm bơm áp bus VM.</li>
</ul>
<h2>2. Mục tiêu rev A</h2>
<ul>
<li>1 kênh full H-bridge, 10 A continuous, ICHOP 20 A lập trình được, stall ≤ 2 s.</li>
<li>VM 9–26 V; PWM 20 kHz mặc định (15–50 kHz); 100 % duty.</li>
<li>Đo dòng/áp/nhiệt, encoder; bảo vệ UV/OV/OC/OT, ngược cực; trạng thái an toàn khi MCU reset.</li>
<li>Điều khiển bằng STM32F407 devkit có sẵn trong repo (03) qua header 3.3 V.</li>
</ul>
</div><div>
<h2>Điều kiện vận hành</h2>
{html_table(op_h, op_r)}
<h3>Tải tham chiếu (motor chưa được cung cấp)</h3>
{html_table(ref_h, ref_r)}
<p class="small">Dữ liệu maxon là SRC-IND (search index, CDN chặn truy cập trực tiếp) — kiểm tra chéo: kt·(I_nom − I0) = {c['C-11']['T_at_Inom_mNm']} mNm ≈ 94.9 mNm công bố (C-11). Phải xác nhận lại (D-05).</p>
</div></div>

<h2 class="pb">3. Kiến trúc đề xuất và block diagram</h2>
<div class="diagram">{svg_body}</div>
<p class="caption">Hình 1 — Block diagram (nguồn chỉnh sửa: <code>00_Concept/block_diagram.dot</code>). Đỏ đậm = công suất, xanh dương = điều khiển, xanh lá = đo lường, cam nét đứt = bảo vệ/fault.</p>
<div class="cols pb"><div>
<h3>Lựa chọn chính</h3>
{html_table(choice_h, choice_r)}
</div><div>
<h3>Truy vết block ↔ requirements</h3>
{html_table(trace_h, trace_r)}
</div></div>

<h2 class="pb">4. Bảng thông số chính</h2>
<p class="small">Trích nguyên văn từ <code>Requirements_Spec.md</code> (đầy đủ cột nguồn/kiểm chứng ở file spec). Loại: SRC/SRC-IND/CALC/TGT/ASM/TBD. Trạng thái: Proposed / Confirm (chốt trước schematic) / Open / Info.</p>
{key_table}

<h2 class="pb">5. Cơ sở chọn phương án</h2>
<h3>Phương án và đánh đổi</h3>
{html_table(alt_h, alt_r)}
<h3>Phép tính quyết định (calc_motor.py)</h3>
<table><thead><tr><th style="width:5%">ID</th><th style="width:15%">Nội dung</th><th style="width:33%">Kết quả</th><th>Quyết định thiết kế</th></tr></thead><tbody>{calc_rows}</tbody></table>
<div class="fig"><img src="{FIG}"></div>
<p class="caption">Hình 2 — Trái: ripple dòng motor tham chiếu theo f_PWM (D = 0.5). Phải: tổn hao FET high-side switching ở 10 A. Hai trục riêng, không dual-axis.</p>

<h2 class="pb">6. Kế hoạch kiểm chứng</h2>
{html_table(ver_h, ver_r)}
<p class="small">Mô phỏng dự kiến (LTspice, chưa thực hiện): ringing SHx theo IDRIVE; regen + TVS khi nguồn chặn dòng ngược; động học chopping với L motor thật. Tiêu chí pass/fail từng requirement nằm ở cột "Kiểm chứng" của spec.</p>
<h3>Công cụ</h3>
{html_table(tool_h, tool_r)}

<h2 class="pb">7. Quyết định còn mở</h2>
<h3>Phải chốt trước schematic</h3>
{html_table(dec_h, dec_r)}
<h3>Giả định ảnh hưởng lớn</h3>
{html_table(asm_h, asm_r)}
<h3>Nguồn chính</h3>
<ul class="small">
<li>S1 TI DRV8701 datasheet SLVSCX5B (07/2015) — https://www.ti.com/lit/ds/symlink/drv8701.pdf</li>
<li>S2 TI CSD18540Q5B datasheet SLPS488B (04/2017) — https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf</li>
<li>S3 maxon RE 40 148866 product page (truy cập gián tiếp 2026-12-17) — https://www.maxongroup.com/maxon/view/product/motor/dcmotor/re/re40/148866</li>
<li>S4 TI DRV8874 datasheet SLVSF66A (12/2019) — https://www.ti.com/lit/ds/symlink/drv8874.pdf</li>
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
    footerTemplate: '<div style="font-size:7px;width:100%;text-align:center;color:#666;font-family:DejaVu Sans">01_DC_Motor_Controller — Concept Review rev A — trang <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
    margin: { top: '12mm', bottom: '14mm', left: '12mm', right: '12mm' } });
  await b.close();
})();
"""
subprocess.run(["node", "-e", JS, str(OUT_HTML), str(OUT_PDF)], check=True)
print(f"wrote {OUT_PDF}")
