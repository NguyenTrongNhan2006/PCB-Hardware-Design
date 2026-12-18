#!/usr/bin/env python3
"""Block diagram of 01_DC_Motor_Controller -> docs/images/block_diagram.svg + docs/pdf/Block_Diagram.pdf.

Layout is hand-placed on the A4 sheet (1120 x 792 units) of tools/blockdiag.py.
Block tags B-xx match the traceability table in docs/requirements.md §5.
Numbers shown come from docs/data/calc_results.json (same source as the spec).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from blockdiag import Sheet  # noqa: E402
from docbuild import svg_to_pdf  # noqa: E402

R = json.loads((ROOT / "docs/data/calc_results.json").read_text(encoding="utf-8"))
T, C = R["targets"], {k: v["outputs"] for k, v in R["calcs"].items()}
vref = f'{C["C-02"]["VREF_for_20A [V]"]:.2f}'.replace(".", ",")
ichop = f'{T["I_chop"]:.0f}'

s = Sheet(
    title="Sơ đồ khối",
    subtitle="DC MOTOR CONTROLLER · H-BRIDGE",
    rev="Rev B   /   18.12.2026",
    meta="Nguyễn Trọng Nhân   ·   pre-schematic   ·   10 A cont / ICHOP 20 A",
    sheet_id="DC_MOTOR_CONTROLLER  /  1",
)

# ---------------------------------------------------------------- 01 power path
s.band(114, "01", "ĐƯỜNG CÔNG SUẤT")
j1 = s.box(36, 130, 150, 78, "J1 · Nguồn VIN", ["9–26 V DC", "pack 4S / PSU"], style="ext")
b01 = s.box(236, 130, 200, 78, "Bảo vệ đầu vào", ["F1 20 A · NFET ngược cực", "TVS: VC ≤ 45 V"], tag="B-01")
b02 = s.box(486, 130, 165, 78, "Tụ bulk VM", ["2 × 330 µF polymer", "+ 4 × 10 µF X7R"], tag="B-02")
b03 = s.box(701, 130, 195, 78, "Q1–Q4 · H-bridge", ["4 × CSD18540Q5B", "60 V · 2,2 mΩ max"], tag="B-03")
mot = s.box(944, 130, 140, 78, "J2 · Motor DC", ["ref. RE 40 · 12 V", "I_nom 6 A"], style="ext")
b05 = s.box(701, 236, 195, 52, "R_sense 5 mΩ", ["low-side · Kelvin · ≥ 3 W"], tag="B-05")
b10 = s.box(944, 236, 140, 52, "Encoder", ["A/B · 5 V"], tag="B-10")

y = 169
s.wire([(j1.r, y), (b01.x, y)], "power", "VIN", at=(211, y - 9))
s.wire([(b01.r, y), (b02.x, y)], "power", "VM", at=(461, y - 9))
s.wire([(b02.r, y), (b03.x, y)], "power", "VM", at=(676, y - 9))
s.wire([(b03.r, y), (mot.x, y)], "power", "OUT1/2", at=(920, y - 9), start=True)
s.wire([(798, b03.b), (798, b05.y)], "power")
x_vm, x_g = 568, 680  # VM drop to the driver; gate bus up to the bridge
s.wire([(b05.x, 262), (111, 262), (111, j1.b)], "power", "PGND · dòng hồi ≤ 22 A", at=(330, 255),
       hops=[(x_vm, 262), (x_g, 262)])
s.wire([(1014, mot.b), (1014, b10.y)], "meas")

# ---------------------------------------------------------------- 02 control / sense / protection
s.band(342, "02", "ĐIỀU KHIỂN, ĐO VÀ BẢO VỆ")
b06 = s.box(36, 356, 300, 62, "Nguồn phụ 5 V", ["buck từ VM · 0,5 A → encoder, devkit"], tag="B-06")
b08 = s.box(36, 440, 300, 80, "VREF · giới hạn dòng", ["DAC → RC · pull-down = 0 A", f"{vref} V ⇒ ICHOP {ichop} A"], tag="B-08")
u1 = s.core(400, 356, 300, 200, "U1  /  GATE DRIVER", "DRV8701E", "PH/EN · charge pump VM + 9,5 V",
            ["CSA AV = 20 V/V · chopping tOFF 25 µs", "UVLO · OCP VDS/VSP · TSD 150 °C", "IDRIVE 100/200 mA"], tag="B-04")
b07 = s.box(784, 356, 300, 80, "Điều hòa tín hiệu", ["SO: 1 kΩ + clamp 3,3 V", "VM 100k/10k · NTC 10 k"], tag="B-07")

s.wire([(x_vm, b02.b), (x_vm, u1.y)], "power", "VM", at=(x_vm + 6, 336), anchor="start")
s.dot(x_vm, 318, "power")
s.wire([(x_vm, 318), (300, 318), (300, b06.y)], "power")
s.wire([(x_vm, 318), (934, 318), (934, b07.y)], "meas", "VM sense", at=(860, 311), hops=[(x_g, 318), (760, 318)])
s.wire([(x_g, u1.y), (x_g, 195), (b03.x, 195)], "control", "GHx/GLx", at=(x_g - 6, 300), anchor="end")
s.wire([(760, b05.b), (760, 380), (u1.r, 380)], "meas", "SP/SN", at=(766, 352), anchor="start")
s.wire([(u1.r, 410), (b07.x, 410)], "meas", "SO", at=(742, 403))
s.wire([(b08.r, 480), (u1.x, 480)], "control", "VREF", at=(368, 472))

# ---------------------------------------------------------------- 03 MCU interface
s.band(606, "03", "GIAO TIẾP MCU")
dev = s.box(36, 620, 300, 70, "STM32F407 devkit", ["repo 03 · TIM PWM · DAC · ADC · CAN"], style="ext")
j3 = s.box(784, 620, 300, 70, "J3 · Header MCU 3,3 V", ["PWM · GPIO · DAC · ADC · ENC"], tag="B-09")

s.wire([(dev.r, 655), (j3.x, 655)], "control", "header · pin map TBD", at=(560, 647), start=True)
s.wire([(850, j3.y), (850, 530), (u1.r, 530)], "control", "PH · EN (PWM) · nSLEEP", at=(775, 548))
s.wire([(u1.r, 500), (900, 500), (900, j3.y)], "prot", "nFAULT · SNSOUT", at=(800, 492))
s.wire([(820, j3.y), (820, 596), (260, 596), (260, b08.b)], "control", "DAC", at=(540, 589))
s.wire([(1050, b07.b), (1050, j3.y)], "meas", "ADC", at=(1044, 560), anchor="end")
s.wire([(b10.r, 262), (1100, 262), (1100, 655), (j3.r, 655)], "meas")

svg = s.svg("Rev B: vẽ lại theo bố cục A56, thêm đường hồi PGND qua R_sense. Số liệu: docs/requirements.md · docs/data/calc_results.json.")
out_svg = ROOT / "docs/images/block_diagram.svg"
out_svg.write_text(svg, encoding="utf-8")
svg_to_pdf(svg, ROOT / "docs/pdf/Block_Diagram.pdf")
print(f"wrote {out_svg} and docs/pdf/Block_Diagram.pdf")
