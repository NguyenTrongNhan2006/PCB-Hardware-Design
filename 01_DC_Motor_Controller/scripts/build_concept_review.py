#!/usr/bin/env python3
"""Build docs/pdf/Concept_Review.pdf for 01_DC_Motor_Controller.

Numbers cannot drift from the Markdown deliverables because the PDF re-uses them:
  * tables are extracted verbatim from docs/requirements.md and docs/concept.md (by heading),
  * calculation results come from docs/data/calc_results.json,
  * the block diagram sheet is docs/images/block_diagram.svg (scripts/build_block_diagram.py).

Usage (from 01_DC_Motor_Controller/):  python3 scripts/build_concept_review.py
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
FIG = "data:image/png;base64," + base64.b64encode((DOCS / "images" / "fig_ripple_loss.png").read_bytes()).decode()
OUT_PDF = DOCS / "pdf" / "Concept_Review.pdf"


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
kh, kr = spec_rows(SPEC, KEY_IDS)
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

svg_body = svg_inline(SVG)

calc_rows = "".join(
    f"<tr><td><b>{cid}</b></td><td>{inline(t)}</td><td>{inline(res)}</td><td>{inline(dec)}</td></tr>"
    for cid, t, res, dec in calc_summary
)

doc = f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<title>01_DC_Motor_Controller — Concept Review (rev B)</title>
<style>{REPORT_CSS}</style></head><body>

<h1>01_DC_Motor_Controller — Concept Review (pre-schematic)</h1>
<table class="meta"><tr><td><b>Phiên bản</b></td><td>Rev B · 2026-12-18 (rev A: 2026-12-17)</td><td><b>Trạng thái</b></td><td><span class="badge">Draft — chờ chốt phạm vi, chưa vẽ schematic</span></td></tr>
<tr><td><b>Nguồn số liệu</b></td><td colspan="3"><code>docs/requirements.md</code> · <code>docs/data/calc_results.json</code> · <code>docs/data/input_data.csv</code>. Mọi phép tính ở mức <b>Calculated (script, bậc 1)</b>; chưa mô phỏng, chưa đo.</td></tr></table>

<div class="cols"><div>
<h2>1. Vấn đề</h2>
<p>Điều khiển hai chiều một motor DC chổi than bằng H-bridge, chạy từ pack Li-ion 4S của project 02 hoặc PSU 12/24 V. Ba điểm khó quyết định kiến trúc:</p>
<ul>
<li><b>Dòng stall ≫ dòng định mức:</b> motor tham chiếu R = 0.115 Ω → {c['C-01']['I_stall_12V']}–{c['C-01']['I_stall_26V']} A khi rotor đứng yên (C-01), so với 6 A continuous → bắt buộc giới hạn dòng cycle-by-cycle bằng phần cứng.</li>
<li><b>Ripple phụ thuộc inductance motor:</b> L = 24.5 µH cho ΔIpp {c['C-04']['dIpp_14.4V_20kHz [A]']}–{c['C-04']['dIpp_16.8V_20kHz [A]']} A ở 20 kHz (C-04) — lớn hơn dòng định mức.</li>
<li><b>Regen khi nguồn là pack có BMS:</b> CHG FET của BMS có thể OFF → năng lượng hãm bơm áp bus VM.</li>
</ul>
<h2>2. Mục tiêu prototype rev A</h2>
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

<div class="sheet">{svg_body}</div>
<h2>3. Kiến trúc đề xuất</h2>
<p class="small">Trang trước: sơ đồ khối Rev B (nguồn: <code>scripts/build_block_diagram.py</code> → <code>docs/images/block_diagram.svg</code>). Thẻ B-xx khớp bảng truy vết.</p>
<div class="cols"><div>
<h3>Lựa chọn chính</h3>
{html_table(choice_h, choice_r)}
</div><div>
<h3>Truy vết block ↔ requirements</h3>
{html_table(trace_h, trace_r)}
</div></div>

<h2 class="pb">4. Bảng thông số chính</h2>
<p class="small">Trích nguyên văn từ <code>docs/requirements.md</code> (đầy đủ cột nguồn/kiểm chứng ở file spec). Loại: SRC/SRC-IND/CALC/TGT/ASM/TBD. Trạng thái: Proposed / Confirm (chốt trước schematic) / Open / Info.</p>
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
<li>Danh mục đầy đủ, trang/bảng và giá trị trích: <code>docs/references.md</code></li>
</ul>
</body></html>
"""
print_pdf(doc, OUT_PDF, footer="01_DC_Motor_Controller — Concept Review rev B")
print(f"wrote {OUT_PDF}")
