#!/usr/bin/env python3
"""Block diagram of 02_Battery_Management_System -> docs/images/block_diagram.svg + docs/pdf/Block_Diagram.pdf.

Power-path topology follows BQ76952 datasheet SLUSE13B Fig. 16-1 (p.66): cell stack ->
CHG FET (cell side) -> DSG FET (pack side) -> PACK+, predischarge PFET in parallel with
the DSG FET only, sense resistor between PACK- and the cell stack bottom.
Block tags B-xx match docs/requirements.md §6. Numbers come from docs/data/calc_results.json.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from blockdiag import Sheet  # noqa: E402
from docbuild import svg_to_pdf  # noqa: E402

R = json.loads((ROOT / "docs/data/calc_results.json").read_text(encoding="utf-8"))
C = {k: v["outputs"] for k, v in R["calcs"].items()}


def vn(x, nd):
    return f"{x:.{nd}f}".replace(".", ",")


s = Sheet(
    title="Sơ đồ khối",
    subtitle="BATTERY MANAGEMENT SYSTEM · 4S2P",
    rev="Rev B   /   18.12.2026",
    meta="Nguyễn Trọng Nhân   ·   pre-schematic   ·   10 A cont / 20 A ≤ 2 s",
    sheet_id="BATTERY_MANAGEMENT_SYSTEM  /  1",
)

# ---------------------------------------------------------------- 01 monitor / protect
s.band(114, "01", "GIÁM SÁT VÀ BẢO VỆ")
ntc = s.box(36, 130, 260, 62, "NTC × 3 · 10 kΩ", ["2 trên cell · 1 ở FET/shunt"], tag="B-08")
flt = s.box(36, 214, 260, 70, "Lọc cell input", ["R_C 20 Ω · C_C 0,1 µF", "VC0–VC4 · VC5–16 nối tắt"], tag="B-04")
u1 = s.core(370, 130, 330, 200, "U1  /  AFE", "BQ76952", "monitor + protector · dùng 4S (tối đa 16S)",
            ["COV · CUV · OCC · OCD1/2 · SCD · OT/UT", "ADC cell ±10 mV · CC ±200 mV",
             f"balancing nội {vn(C['C-10']['I_bal_min_mA'], 0)}–{vn(C['C-10']['I_bal_max_mA'], 0)} mA"], tag="B-03")
reg = s.box(784, 130, 300, 62, "REG1 3,3 V", ["BREG + NPN ngoài · ≤ 45 mA"], tag="B-09")
hif = s.box(784, 224, 300, 80, "J3 · Host interface", ["I2C 400 kHz · ALERT", "CFETOFF · DFETOFF · RST_SHUT"], tag="B-10")

s.wire([(ntc.r, 161), (u1.x, 161)], "meas", "TS", at=(333, 153))
s.wire([(flt.r, 249), (u1.x, 249)], "meas", "VC", at=(333, 241))
s.wire([(u1.r, 161), (reg.x, 161)], "power", "BREG", at=(742, 153))
s.wire([(934, reg.b), (934, hif.y)], "power", "3,3 V", at=(940, 213), anchor="start")
s.wire([(u1.r, 250), (hif.x, 250)], "control", "I2C", at=(742, 242), start=True)
s.wire([(u1.r, 285), (hif.x, 285)], "prot", "ALERT", at=(742, 278))

# ---------------------------------------------------------------- 02 power path
s.band(362, "02", "ĐƯỜNG CÔNG SUẤT · FET HIGH-SIDE", x=140)
y = 413
cel = s.box(36, 378, 160, 70, "Cell 4S2P", ["Molicel P28A × 8", "10,0–16,8 V · 5,6 Ah"], tag="B-01", style="ext")
fus = s.box(236, 378, 130, 70, "F1 · fuse", ["≥ 30 A · TBD"], tag="B-02", style="ext")
q1 = s.box(406, 378, 150, 70, "Q1 · CHG", ["CSD18540Q5B", "phía cell"], tag="B-05")
q2 = s.box(596, 378, 150, 70, "Q2 · DSG", ["CSD18540Q5B", "phía pack"], tag="B-05")
pds = s.box(596, 470, 150, 52, "PDSG", ["PFET + 47 Ω"], tag="B-06")
j1 = s.box(786, 378, 130, 70, "J1 · PACK", ["PACK+ / PACK−", "XT60 · TBD"])
load = s.box(956, 378, 128, 52, "Motor ctrl 01", ["10 A · 660 µF"], style="ext", title_size=13)
chg = s.box(956, 442, 128, 52, "Charger CC-CV", ["16,8 V · 3 A"], style="ext", title_size=13)
rs = s.box(786, 528, 140, 62, "R_sense 2 mΩ", ["Kelvin · ≥ 3 W"], tag="B-07", title_size=14.5)

s.wire([(cel.r, y), (fus.x, y)], "power", "BAT+", at=(216, y - 9))
s.wire([(fus.r, y), (q1.x, y)], "power")
s.wire([(q1.r, y), (q2.x, y)], "power")
s.wire([(q2.r, y), (j1.x, y)], "power", hops=[(756, y)], end=True)
s.dot(576, y, "power")
s.dot(766, y, "power")
s.wire([(576, y), (576, 496), (pds.x, 496)], "power")
s.wire([(pds.r, 496), (766, 496), (766, y)], "power", end=False)
s.wire([(j1.r, 404), (load.x, 404)], "power", hops=[(944, 404)])
s.wire([(chg.x, 468), (930, 468), (930, 440), (j1.r, 440)], "power", hops=[(944, 468)])
s.wire([(851, j1.b), (851, rs.y)], "power", "PACK−", at=(857, 494), anchor="start")
s.wire([(rs.x, 559), (116, 559), (116, cel.b)], "power", "BAT− · dòng hồi ≤ 20 A", at=(330, 549))

s.wire([(116, cel.y), (116, flt.b)], "meas", "VC0–VC4", at=(122, 334), anchor="start")
s.wire([(481, u1.b), (481, q1.y)], "control", "CHG", at=(487, 357), anchor="start")
s.wire([(671, u1.b), (671, q2.y)], "control", "DSG", at=(665, 357), anchor="end")
s.wire([(690, u1.b), (690, 352), (756, 352), (756, 483), (pds.r, 483)], "control", "PDSG", at=(762, 470), anchor="start")
s.dot(776, y, "meas")
s.wire([(776, y), (776, 300), (u1.r, 300)], "meas", "PACK · LD", at=(782, 372), anchor="start")
s.wire([(rs.r, 559), (944, 559), (944, 316), (u1.r, 316)], "meas", "SRP/SRN", at=(950, 520), anchor="start",
       hops=[(776, 316)])

# ---------------------------------------------------------------- 03 host + thresholds
s.band(606, "03", "HOST VÀ NGƯỠNG BẢO VỆ ĐỀ XUẤT")
c6, c7 = C["C-06"], C["C-07"]
notes = [
    f"COV {vn(c6['COV_V'], 4)} V/cell · CUV {vn(c6['CUV_V'], 4)} V/cell (bước 50,6 mV, ±15 mV)",
    f"OCC {vn(c7['OCC_nom_A'], 0)} A · OCD1 {vn(c7['OCD1_nom_A'], 0)} A · OCD2 {vn(c7['OCD2_nom_A'], 0)} A · SCD {vn(c7['SCD_nom_A'], 0)} A (shunt 2 mΩ)",
    "OTC 50 °C · UTC 2 °C · OTD 55 °C · UTD −20 °C · OTF 100 °C",
]
for i, t in enumerate(notes):
    s.text(36, 640 + i * 22, t, size=13, fill="#3e545b", maxw=700)
dev = s.box(784, 620, 300, 70, "STM32F407 devkit", ["repo 03 · I2C master · USB-powered"], style="ext")
s.wire([(hif.r, 264), (1100, 264), (1100, 655), (dev.r, 655)], "control", "I2C · GPIO", at=(1094, 600), anchor="end", start=True)

svg = s.svg("Rev B: PDSG song song DSG (BQ76952 Fig. 16-1), tách tải/charger. Số liệu: docs/requirements.md · docs/data/calc_results.json.")
out_svg = ROOT / "docs/images/block_diagram.svg"
out_svg.write_text(svg, encoding="utf-8")
svg_to_pdf(svg, ROOT / "docs/pdf/Block_Diagram.pdf")
print(f"wrote {out_svg} and docs/pdf/Block_Diagram.pdf")
