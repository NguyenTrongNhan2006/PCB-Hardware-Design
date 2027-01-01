#!/usr/bin/env python3
"""Vẽ các hình của 01_DC_Motor_Controller vào docs/images/ (số lấy từ docs/data/).

Chạy trong 01_DC_Motor_Controller/:  python3 scripts/draw_figures.py
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from draw import C, INK, LINE, MUTED, Fig, export  # noqa: E402

R = json.loads((ROOT / "docs/data/calc_results.json").read_text(encoding="utf-8"))
T, K = R["targets"], {k: v["outputs"] for k, v in R["calcs"].items()}
IN = {r["id"]: r for r in csv.DictReader((ROOT / "docs/data/input_data.csv").open(encoding="utf-8"))}


def vn(x, nd=0):
    return f"{x:.{nd}f}".replace(".", ",")


def cut1(x):
    """Cắt (không làm tròn) còn 1 số lẻ, khớp ngưỡng 27,9/26,4 V trong design.md."""
    return vn(int(x * 10) / 10, 1)


# Trị số linh kiện của sheet power_in (đổi schematic thì sửa ở đây)
VIN, RDS_Q1 = 24.0, 6.4e-3            # Q1 CSD19531Q5A, max ở 10 V, 25 °C
C_BULK, V_REF, V_FB = 660e-6, 1.242, 0.8
R6, R7, R8 = 100.0, 4.75, 220.0       # kΩ
V_ON = V_REF * (1 + R6 / R7 + R6 / R8)
V_OFF = V_ON - 3.3 * R6 / R8
V12, V5 = V_FB * (1 + 309 / 22.1), V_FB * (1 + 118 / 22.1)
R12, R13, V_CLAMP = 100.0, 7.5, 45.4  # kΩ; D3 SMBJ28A kẹp 45,4 V
K_VM = 1 + R12 / R13
E_BULK = C_BULK * (V_ON**2 - VIN**2) / 2
DONE = ("#f1faf5", "#9ed3b6")


# ===================================================================== 1. sơ đồ khối
def block_diagram():
    f = Fig(1640, 980, "Board điều khiển động cơ DC 24 V")
    f.legend(780, 936, ["power", "gnd", "ctrl", "sense", "fault"])
    top, bot = 190, 900
    f.panel(190, 84, 830, 470, *DONE)
    f.text(212, 116, "Nguồn (sheet gốc)", 18, True, color="#0f8a4a")
    f.panel(1076, 84, 540, 760, *DONE)
    f.text(1098, 116, "Cầu H (hbridge)", 18, True, color="#0f8a4a")
    f.panel(590, 590, 296, 254, *DONE)
    f.text(608, 618, "gate_driver", 16, True, color="#0f8a4a")

    # đường công suất
    f.wire([(100, 300), (100, top), (1496, top), (1496, 246)])
    f.wire([(1192, top), (1192, 246)])
    f.wire([(100, 400), (100, bot), (1344, bot), (1344, 780)], "gnd")
    f.raw(f'<rect x="36" y="300" width="128" height="100" rx="10" fill="white" stroke="{INK}" stroke-width="2.8"/>')
    f.text(100, 344, "24 V DC", 20, True, "middle")
    f.text(100, 370, "nguồn lab", 15, False, "middle", MUTED)
    f.text(250, 924, "Dòng hồi về cực âm nguồn", 15, color=MUTED)

    f.fuse(256, top)
    f.text(256, 164, "Cầu chì", 15, anchor="middle")
    f.tvs2(346, top, 286)
    f.gnd(346, 286)
    f.text(346, 332, "TVS", 15, anchor="middle")
    f.nmos(446, top, rot=-90, flip=True)
    f.text(446, 144, "Ideal diode", 15, True, "middle")
    f.text(446, 260, "LM74700", 15, anchor="middle")
    f.cap(560, top, 286)
    f.gnd(560, 286)
    f.text(560, 332, "Tụ 660 µF", 15, anchor="middle")
    f.text(640, 172, "VM", 20, True, "middle", C["power"])
    # mạch hãm
    f.wire([(760, top), (760, 306)])
    f.res(760, 238)
    f.nmos(760, 336)
    f.gnd(760, 380)
    f.text(782, 234, "Điện trở hãm", 15, True)
    f.text(782, 254, f"bật khi VM > {cut1(V_ON)} V", 14, color=MUTED)
    f.text(806, 342, "Mạch hãm", 15, True)
    # nguồn phụ
    f.wire([(660, top), (660, 440), (644, 440)], "power", True, 3)
    f.chip(400, 402, 226, 116, "Nguồn phụ", "2 buck + 1 LDO", 3)
    for y, t in ((431, "12 V"), (460, "5 V"), (489, "3,3 V")):
        f.wire([(390, y), (330, y)], "power", True, 3)
        f.text(312, y + 6, t, 17, True, "end", C["power"])
    # chia áp
    f.wire([(960, top), (960, 440)], "power", w=3)
    f.res(960, 330, L=52)
    f.res(960, 440, L=52)
    f.gnd(960, 466)
    f.text(940, 446, f"Chia áp {vn(K_VM, 1)}:1", 15, True, "end")
    f.wire([(960, 386), (998, 386), (998, 572), (300, 572), (300, 626)], "sense", True)
    f.dot(960, 386, "sense")
    f.text(440, 594, "đo VM → ADC", 14, True, "middle", C["sense"])
    f.wire([(1048, top), (1048, 656), (846, 656)], "power", True, 3)
    f.text(964, 646, "VM cấp cho driver", 14, True, "middle", C["power"])
    for x in (346, 560, 660, 760, 960, 1048, 1192):
        f.dot(x, top)

    # cầu H
    for x, hs, ls, fl, g in ((1192, "Q-H1", "Q-L1", False, "1"), (1496, "Q-H2", "Q-L2", True, "2")):
        f.wire([(x, 334), (x, 546)])
        f.wire([(x, 634), (x, 700), (1344, 700), (1344, 720)])
        f.nmos(x, 290, flip=fl)
        f.nmos(x, 590, flip=fl)
        f.dot(x, 440)
        gx, ga = (x - 44, "end") if not fl else (x + 44, "start")
        f.tag(gx, 290, f"GH{g}", anchor=ga)
        f.tag(gx, 590, f"GL{g}", anchor=ga)
    f.wire([(1192, 440), (1496, 440)])
    f.motor(1344, 440, 54)
    f.text(1344, 528, "Động cơ DC 24 V, 60 W", 15, True, "middle")
    f.res(1344, 750)
    f.text(1372, 746, "Shunt", 16, True)
    f.text(1372, 768, "đo dòng motor", 14, color=MUTED)

    # encoder: về MCU qua bộ đệm U8 ở mcu_io
    f.wire([(1344, 590), (1344, 672), (1100, 672), (1100, 872), (300, 872), (300, 850)], "sense", True)
    f.raw(f'<rect x="1284" y="552" width="120" height="38" rx="7" fill="white" stroke="{INK}" stroke-width="2.4"/>')
    f.text(1344, 577, "Encoder", 16, True, "middle")
    f.text(738, 864, "encoder A, B → timer (qua bộ đệm 5 V → 3,3 V ở mcu_io)", 14, True, "middle", C["sense"])

    # MCU, driver
    f.board(200, 640, 200, 204, "STM32F407", "board rời, nối qua J4")
    f.chip(650, 640, 176, 190, "DRV8701E", "lái 4 MOSFET\nđo và giới hạn dòng", 7)
    for y, t, kind, d in ((662, "PH: chiều quay", "ctrl", 1), (702, "EN: PWM tốc độ", "ctrl", 1),
                          (742, "VREF: giới hạn dòng", "ctrl", 1), (782, "SO: dòng → ADC", "sense", 0),
                          (822, "nFAULT: báo lỗi", "fault", 0)):
        q, r = (406, y), (632, y)
        f.wire([q, r] if d else [r, q], kind, True)
        f.text(494, y - 8, t, 13.5, True, "middle", C[kind])
    f.wire([(842, 700), (1066, 700)], "ctrl", True, 7)
    f.text(976, 682, "4 tín hiệu gate", 15, True, "middle", C["ctrl"])
    f.wire([(1326, 728), (1290, 728), (1290, 790), (846, 790)], "sense", True)
    f.text(976, 780, "đo dòng", 14, True, "middle", C["sense"])
    f.source("TI DRV8701 (SLVSCX5B) tr. 14, 16; TI LM74700-Q1 (SNOSD17G) tr. 12; mạch hãm theo TI SLVAF66 tr. 21. Điện áp, công suất motor: thông số motor lab.")
    return f


# ===================================================================== 1b. ngõ vào và ideal diode
def power_input():
    f = Fig(1640, 850, "Ngõ vào: Q1 và U1 (ideal diode) chỉ cho dòng đi một chiều")
    f.text(36, 84, "Vệt cam là đường dòng điện. MOSFET xanh = ON, xám = OFF.", 17, color=MUTED)
    W = 510
    data = (("1. Chạy bình thường", "run", "Dòng đi từ nguồn vào board.", "U1 mở Q1, sụt áp chỉ vài chục mV."),
            ("2. Cắm ngược cực", "rev", "Q1 tắt, body diode cũng chặn.", "D1 hai chiều nên không dẫn, F1 không cháy."),
            ("3. Motor trả năng lượng về", "regen", "VM cao hơn nguồn, U1 tắt Q1.", "Dòng dồn vào tụ, VM tăng: cần mạch hãm."))
    for i, (t, k, n1, n2) in enumerate(data):
        X, Y = 36 + i * (W + 19), 108
        f.panel(X, Y, W, 440)
        f.text(X + 22, Y + 38, t, 22, True)
        yt, yb = Y + 130, Y + 300
        xs, xf, xd, xq, xc, xe = X + 46, X + 116, X + 194, X + 290, X + 380, X + 462
        f.wire([(xs, yt + 48), (xs, yt), (xe, yt), (xe, yt + 46)])
        f.wire([(xs, yb - 48), (xs, yb), (xe, yb), (xe, yb - 44)], "gnd")
        if k == "run":
            f.flow([(xs, yb), (xs, yt), (xe, yt), (xe, yb), (xs, yb)], at=(0.28, 0.87))
        if k == "regen":
            f.flow([(xe, yb), (xe, yt), (xc, yt), (xc, yb), (xe, yb)], at=(0.2,))
        f.raw(f'<rect x="{xs - 32}" y="{yt + 48}" width="64" height="{yb - yt - 96}" rx="8" fill="white" stroke="{INK}" stroke-width="2.6"/>')
        up, dn = ("−", "+") if k == "rev" else ("+", "−")
        f.text(xs, yt + 70, up, 22, True, "middle", C["power"] if up == "+" else INK)
        f.text(xs, yt + 91, "24 V", 15, True, "middle")
        f.text(xs, yt + 114, dn, 22, True, "middle", C["power"] if dn == "+" else INK)
        f.fuse(xf, yt, 52)
        f.text(xf, yt - 24, "F1", 16, True, "middle")
        f.tvs2(xd, yt, yb)
        f.text(xd + 26, (yt + yb) / 2 + 6, "D1", 16, True)
        f.nmos(xq, yt, "on" if k == "run" else "off", rot=-90, flip=True)
        f.text(xq, yt - 44, "Q1", 16, True, "middle")
        f.wire([(xq, yt + 44), (xq, yt + 66)], "ctrl")
        f.raw(f'<rect x="{xq - 34}" y="{yt + 66}" width="68" height="36" rx="6" fill="#22313a"/>')
        f.text(xq, yt + 90, "U1", 16, True, "middle", "white")
        f.cap(xc, yt, yb)
        f.text(xc, yb + 26, "C1, C2", 15, True, "middle")
        f.text(xc, yt - 16, "VM", 18, True, "middle", C["power"])
        if k == "regen":
            f.motor(xe, (yt + yb) / 2, 32)
        else:
            f.raw(f'<rect x="{xe - 34}" y="{yt + 46}" width="68" height="{yb - yt - 90}" rx="8" fill="#fff6e8" stroke="{INK}" stroke-width="2.6"/>')
            f.text(xe, (yt + yb) / 2 + 6, "Tải", 16, True, "middle")
        for x in (xd, xc):
            f.dot(x, yt)
            f.dot(x, yb, "gnd")
        if k != "run":
            xx = xq - 62
            f.raw(f'<path d="M{xx - 11} {yt - 11} l22 22 M{xx + 11} {yt - 11} l-22 22" stroke="#d23c2e" stroke-width="6" stroke-linecap="round"/>')
        f.text(X + 22, Y + 380, n1, 17, True, maxw=W - 40)
        f.text(X + 22, Y + 410, n2, 16, color=MUTED, maxw=W - 30)
    # so sánh tổn hao
    f.panel(36, 570, 1568, 232)
    f.text(60, 608, "Vì sao không dùng một con Schottky: nhiệt tỏa ra ở 10 A (tính toán)", 20, True)
    p1, p2, k = 10 * 0.65, 100 * RDS_Q1, 150
    for y, n, p, col, lab in ((648, "Schottky", p1, "#d23c2e", "6–7 W  =  10 A × 0,6–0,7 V (giả định)"),
                              (716, "Ideal diode", p2, "#1b8a4b", f"{vn(p2, 2)} W  =  (10 A)² × 6,4 mΩ (Q1 tối đa, 25 °C)")):
        f.text(200, y + 26, n, 18, True, "end")
        f.raw(f'<rect x="220" y="{y}" width="{p * k:.0f}" height="38" rx="5" fill="{col}"/>')
        f.text(236 + p * k, y + 26, lab, 17, True, color=col)
    f.text(220, 784, "Motor lab chỉ cần khoảng 2,5–3 A (ước tính); 10 A là mức thiết kế của board.", 15, color=MUTED)
    f.source("TI LM74700-Q1 (SNOSD17G) tr. 12, 15; Rds(on) 6,4 mΩ max ở 10 V: TI CSD19531Q5A (SLPS406B) tr. 3. Sụt áp Schottky và dòng motor: ước tính.")
    return f


# ===================================================================== 1c. nguồn phụ và đo VM
def power_rails():
    f = Fig(1640, 910, "Từ VM tạo ra 12 V, 5 V, 3,3 V và tín hiệu đo")
    f.panel(36, 90, 1568, 240)
    f.panel(36, 350, 1568, 240)
    f.panel(36, 610, 1568, 260)
    f.wire([(110, 130), (110, 660)], w=6)
    f.text(110, 118, "VM 24 V", 20, True, "middle", C["power"])

    def buck(y, u, l, rt, out, nets):
        f.wire([(110, y), (240, y)])
        f.dot(110, y)
        f.chip(250, y - 50, 190, 128, u, "buck LMR51606\n400 kHz", 3)
        f.wire([(450, y - 18), (700, y - 18), (1010, y - 18)], "power", True)
        f.ind(500, y - 18)
        f.text(548, y - 42, l, 16, True, "middle")
        f.wire([(690, y - 18), (690, y + 116)], w=2.6, color=INK)
        f.res(690, y + 20, L=44)
        f.res(690, y + 86, L=44)
        f.gnd(690, y + 108)
        f.wire([(690, y + 53), (450, y + 53)], "sense", True)
        f.dot(690, y + 53, "sense")
        f.dot(690, y - 18)
        f.text(712, y + 26, rt[0], 15, True)
        f.text(712, y + 92, rt[1], 15, True)
        f.text(566, y + 44, "FB = 0,8 V", 14, True, "middle", C["sense"])
        f.cap(880, y - 18, y + 76, False)
        f.gnd(880, y + 76)
        f.dot(880, y - 18)
        f.text(908, y + 34, nets[0], 15, True)
        f.text(1036, y - 10, out, 26, True, color=C["power"])

    buck(190, "U2", "L1 68 µH", ("R2 309k", "R3 22,1k"), "12 V", ("C8, C9",))
    f.text(1150, 154, "Cấp cho U6 để lái gate Q3 (mạch hãm)", 18, True, maxw=440)
    f.text(1150, 184, "U6 chỉ chịu 4,5–18 V nên không lấy\nthẳng 24 V được.", 16, color=MUTED, maxw=440)
    f.text(1150, 260, f"0,8 × (1 + 309/22,1) = {vn(V12, 2)} V", 17, True, color=C["sense"])
    buck(450, "U3", "L2 33 µH", ("R4 118k", "R5 22,1k"), "5 V", ("C12",))
    f.wire([(1100, 432), (1180, 432)], "power", True)
    f.chip(1200, 386, 150, 92, "U4", "LDO", 2)
    f.wire([(1360, 432), (1430, 432)], "power", True)
    f.text(1456, 440, "3,3 V", 26, True, color=C["power"])
    f.text(1150, 520, f"0,8 × (1 + 118/22,1) = {vn(V5, 2)} V", 17, True, color=C["sense"])
    f.text(1150, 550, "5 V cho encoder; 3,3 V cho U5 và tín hiệu logic", 16, color=MUTED, maxw=440)
    # đo VM
    f.wire([(110, 660), (300, 660), (300, 690)], w=3)
    f.res(300, 706, L=44)
    f.wire([(300, 728), (300, 786)], w=2.6, color=INK)
    f.res(300, 800, L=44)
    f.gnd(300, 822)
    f.text(278, 712, "R12 100k", 15, True, "end")
    f.text(278, 806, f"R13 {vn(R13, 1)}k", 15, True, "end")
    f.wire([(300, 754), (640, 754)], "sense", True)
    f.dot(300, 754, "sense")
    f.cap(450, 754, 822, False)
    f.dot(450, 754, "sense")
    f.gnd(450, 822)
    f.text(478, 800, "C18 1 nF", 15, True)
    f.tag(660, 754, "VM_SENSE", "sense")
    f.text(800, 760, "→ ADC của STM32 (tối đa 3,3 V)", 17)
    f.text(1150, 680, f"Chia áp {vn(K_VM, 1)} lần", 18, True)
    f.text(1150, 716, f"VM 24 V → {vn(VIN / K_VM, 2)} V", 17, True, color="#1b8a4b")
    f.text(1150, 746, f"VM {vn(V_CLAMP, 1)} V → {vn(V_CLAMP / K_VM, 2)} V: vẫn dưới 3,3 V", 17, True, color="#1b8a4b")
    f.text(1150, 776, "45,4 V là mức D3 kẹp. Nhờ R13 = 7,5k nên\nkhông cần thêm diode kẹp cho chân ADC.", 16, color=MUTED)
    f.source("TI LMR51606 (SLUSEY1B) tr. 13 công thức (1), tr. 17 Bảng 8-1; TI UCC27511A (SLUSD95A) tr. 4. Phần chia áp: tính toán.")
    return f


# ===================================================================== 1d. mạch hãm
def brake():
    f = Fig(1640, 916, "Mạch hãm: VM lên cao thì đốt bớt năng lượng qua điện trở")
    f.panel(36, 84, 1568, 380)
    y = 290
    # lấy mẫu
    f.wire([(130, 150), (130, 176)])
    f.text(130, 140, "VM", 18, True, "middle", C["power"])
    f.wire([(130, 176), (130, 392)], w=2.6, color=INK)
    f.res(130, 214, L=52)
    f.res(130, 356, L=52)
    f.gnd(130, 390)
    f.text(152, 220, "R6 100k", 15, True)
    f.text(152, 362, "R7 4,75k", 15, True)
    f.wire([(130, y), (420, y)], "sense", True)
    f.dot(130, y, "sense")
    # comparator
    f.raw(f'<path d="M430 240 V372 L560 306Z" fill="white" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    f.text(440, 296, "+", 22, True)
    f.text(440, 346, "−", 22, True)
    f.text(496, 313, "U5", 17, True, "middle")
    f.wire([(360, 340), (420, 340)], "sense", True)
    f.text(352, 346, "1,242 V", 16, True, "end", C["sense"])
    f.wire([(560, 306), (700, 306)], "ctrl", True)
    f.wire([(620, 306), (620, 190), (330, 190), (330, y)], "ctrl")
    f.dot(620, 306, "ctrl")
    f.dot(330, y, "sense")
    f.res(470, 190, False, 60)
    f.text(470, 168, "R8 220k: tạo hai ngưỡng", 15, True, "middle")
    f.wire([(620, 306), (620, 390)], "ctrl", True)
    f.tag(620, 412, "BRAKE_ON → MCU", "ctrl", "middle")
    # driver
    f.chip(720, 254, 150, 104, "U6", "lái gate, 12 V", 3)
    f.wire([(880, 306), (1116, 306)], "ctrl", True)
    f.res(980, 306, False, 52)
    f.text(980, 280, "R9, R10", 15, True, "middle")
    # công suất
    f.wire([(1170, 150), (1170, 262)])
    f.text(1170, 140, "VM", 18, True, "middle", C["power"])
    f.wire([(1170, 160), (1290, 160)])
    f.wire([(1170, 250), (1290, 250)])
    f.dot(1170, 160)
    f.dot(1170, 250)
    f.res(1170, 205, L=56)
    f.diode(1290, 160, 250)
    f.nmos(1170, 306, "on")
    f.gnd(1170, 350)
    f.flow([(1170, 152), (1170, 352)], at=(0.62,))
    f.text(1144, 196, "Điện trở hãm", 15, True, "end")
    f.text(1144, 216, "gắn ngoài, ở J2", 14, False, "end", MUTED)
    f.text(1216, 312, "Q3", 16, True)
    f.text(1322, 210, "D2", 16, True)
    for i, (n, t) in enumerate((("Lấy mẫu", 130), ("So sánh", 495), ("Lái gate", 795), ("Đốt năng lượng", 1190))):
        f.num(t - 60 if i else 80, 440, i + 1)
        f.text(t - 36 if i else 104, 446, n, 17, True)
    f.text(1376, 200, "Chạy bằng phần cứng:\nMCU treo vẫn hãm.", 16, True)
    f.text(1376, 262, "Chưa cắm điện trở\nthì mạch chưa có\ntác dụng.", 16, color="#b5301f")

    # dạng sóng VM
    f.panel(36, 484, 1568, 392)
    f.text(60, 520, "VM theo thời gian khi motor trả năng lượng về (hình minh họa, chưa đo)", 19, True)
    ax, ay, aw, v0, s = 190, 836, 1000, 22.0, 26.0
    Y = lambda v: round(ay - (v - v0) * s, 1)
    f.raw(f'<rect x="{ax}" y="{Y(V_ON)}" width="{aw}" height="{Y(V_OFF) - Y(V_ON):.1f}" fill="#fff1dc"/>')
    f.wire([(ax, 540), (ax, ay), (ax + aw + 16, ay)], w=2.4, color=INK)
    for v, t, col in ((24.0, "24 V", MUTED), (V_OFF, f"{cut1(V_OFF)} V", "#0f8a4a"), (V_ON, f"{cut1(V_ON)} V", "#d23c2e"), (31.1, "≈ 31 V", MUTED)):
        f.wire([(ax, Y(v)), (ax + aw, Y(v))], w=1.8, dash="8 6", color=col)
        f.text(ax - 12, Y(v) + 6, t, 16, True, "end", col)
    f.text(ax + aw + 24, Y(31.1) + 6, "D3 bắt đầu dẫn, đỡ xung ngắn", 16, color=MUTED)
    f.text(ax + aw + 24, Y(V_ON) + 6, "BẬT: Q3 dẫn, VM giảm", 16, True, color="#d23c2e")
    f.text(ax + aw + 24, Y(V_OFF) + 6, "TẮT: Q3 ngắt", 16, True, color="#0f8a4a")
    f.text(ax + aw + 24, Y(24) + 6, "Nguồn cấp bình thường", 16, color=MUTED)
    pts, x = [(ax, Y(24)), (ax + 150, Y(24)), (ax + 330, Y(V_ON))], ax + 330
    for _ in range(4):
        pts += [(x + 44, Y(V_OFF)), (x + 114, Y(V_ON))]
        x += 114
    pts += [(x + 44, Y(V_OFF)), (x + 160, Y(24)), (ax + aw, Y(24))]
    f.wire(pts, w=4.5, color="#1f6fd1")
    f.text(ax + 75, Y(24) + 30, "chạy thường", 15, False, "middle", MUTED)
    f.text(ax + 236, Y(29.6), f"tụ chỉ chứa thêm\n≈ {vn(E_BULK, 3)} J", 15, True, "middle")
    f.text(ax + 570, Y(29.2), "Q3 đóng cắt liên tục, giữ VM trong dải này", 15, True, "middle")
    f.text(x + 260, Y(24) + 30, "hết năng lượng trả về", 15, False, "middle", MUTED)
    f.source("TI SLVAF66 tr. 21 (nguyên lý); TI TLV3012 (SBOS300C) tr. 6 (1,242 V); 31 V: SMBJ28A theo nhà phân phối. Ngưỡng và năng lượng: tính toán.")
    return f


# ===================================================================== 2. bốn chế độ chạy
def modes():
    f = Fig(1400, 1136, "Cầu H: 4 chế độ chạy của động cơ DC")
    f.text(36, 84, "Vệt cam là đường dòng điện. MOSFET xanh = ON, xám = OFF.", 17, color=MUTED)
    name = {1: "Q2", 2: "Q4", 3: "Q5", 4: "Q6"}  # tên trong hbridge.kicad_sch
    data = [
        ("Quay thuận", "nSLEEP 1 · EN 1 · PH 1", {1, 4}, "Q2 + Q6 dẫn. PWM ở EN quyết định tốc độ.", "fwd"),
        ("Quay nghịch", "nSLEEP 1 · EN 1 · PH 0", {2, 3}, "Q5 + Q4 dẫn. Áp trên motor đảo dấu nên đảo chiều.", "rev"),
        ("Phanh (brake)", "nSLEEP 1 · EN 0", {2, 4}, "Hai đầu motor chập nhau qua Q4, Q6: dừng nhanh.", "brk"),
        ("Thả trôi (coast)", "nSLEEP 0", set(), "Tất cả OFF, dòng dư xả qua body diode về tụ VM.", "cst"),
    ]
    for i, (t, logic, on, note, kind) in enumerate(data):
        X, Y = 36 + (i % 2) * 674, 112 + (i // 2) * 502
        f.panel(X, Y, 654, 482)
        f.text(X + 26, Y + 42, t, 25, True)
        f.tag(X + 628, Y + 34, logic, "ctrl", "end")
        xl, xr, yt, ym, yb = X + 175, X + 479, Y + 84, Y + 236, Y + 402
        xm = (xl + xr) // 2
        f.wire([(xl, yt), (xr, yt)])
        f.wire([(xl, yb), (xr, yb)], "gnd")
        for x, h, l, fl in ((xl, 1, 2, False), (xr, 3, 4, True)):
            f.wire([(x, yt), (x, yt + 28)])
            f.wire([(x, yt + 116), (x, ym + 38)], w=3.4, color=INK)
            f.wire([(x, ym + 126), (x, yb)], "gnd")
        f.wire([(xl, ym), (xr, ym)], w=3.4, color=INK)
        P = {
            "fwd": [(xl, yt), (xl, ym), (xr, ym), (xr, yb)],
            "rev": [(xr, yt), (xr, ym), (xl, ym), (xl, yb)],
            "brk": [(xl, yb), (xl, ym), (xr, ym), (xr, yb), (xl, yb)],
            "cst": [(xl, yb), (xl, ym), (xr, ym), (xr, yt)],
        }[kind]
        f.flow(P, dash="16 9" if kind == "cst" else None)
        for x, h, l, fl in ((xl, 1, 2, False), (xr, 3, 4, True)):
            for n, y in ((h, yt + 72), (l, ym + 82)):
                f.nmos(x, y, "on" if n in on else "off", flip=fl)
                f.text(x + (-56 if not fl else 56), y + 7, name[n], 19, True, "end" if not fl else "start",
                       "#0f8a4a" if n in on else "#8d9aa0")
        f.motor(xm, ym, 42)
        f.text(xm, yt - 10, "VM", 17, True, "middle", C["power"])
        f.text(xm, yb + 24, "dòng chạy vòng, không qua shunt" if kind == "brk" else "GND (qua shunt)", 14, False, "middle", MUTED)
        f.text(X + 26, Y + 460, note, 16.5, maxw=610)
    f.source("TI DRV8701 (SLVSCX5B) tr. 14, Bảng 1; TI SLVAF66 tr. 20 (thả trôi).")
    return f


# ===================================================================== 3. thông số motor
def motor_params():
    V, Rm, L = 12.0, float(IN["IN-32"]["typ"]), float(IN["IN-33"]["typ"])
    kt, I0, Inom = float(IN["IN-37"]["typ"]), float(IN["IN-36"]["typ"]), float(IN["IN-35"]["typ"])
    f = Fig(1400, 640, "Động cơ DC nhìn từ phía mạch điện")
    # mạch tương đương
    f.panel(36, 84, 620, 520)
    f.text(60, 122, "Mạch tương đương", 20, True)
    x0, x1, yt, yb = 110, 560, 190, 400
    f.wire([(x0, yt), (x1, yt), (x1, yb), (x0, yb), (x0, yt)], w=3.4, color=INK)
    f.raw(f'<circle cx="{x0}" cy="295" r="34" fill="white" stroke="{INK}" stroke-width="3"/>')
    f.text(x0, 302, "V", 22, True, "middle", C["power"])
    f.res(240, yt, False, 86)
    f.text(240, 160, "R", 22, True, "middle")
    f.raw(f'<rect x="350" y="{yt - 8}" width="112" height="16" fill="#f6f8f9"/><path d="M350 {yt}' + "".join(" a14 14 0 0 1 28 0" for _ in range(4)) + f'" fill="none" stroke="{INK}" stroke-width="3.4"/>')
    f.text(406, 160, "L", 22, True, "middle")
    f.motor(x1, 295, 36, "E")
    f.wire([(170, 226), (300, 226)], "power", True, 3)
    f.text(320, 233, "I", 20, True, color=C["power"])
    f.text(336, 300, "E = sức phản điện\ntăng theo tốc độ", 16, color=MUTED, anchor="middle")
    f.text(60, 452, "V = I·R + L·di/dt + E", 21, True)
    f.text(60, 490, "Mô-men = kt · I", 19)
    f.text(290, 490, "E = ke · tốc độ", 19)
    f.text(60, 530, f"Đứng yên thì E = 0, chỉ còn R chặn dòng:\nI stall = V/R = {vn(V, 0)} V / {vn(Rm, 3)} Ω ≈ {vn(V / Rm)} A", 17, color="#b5301f")
    # đường đặc tính
    f.panel(676, 84, 688, 520)
    f.text(700, 122, "Đường tốc độ theo tải (motor tham chiếu, 12 V)", 20, True)
    ax, ay, aw, ah = 780, 500, 540, 320
    Is, n0 = V / Rm, 6920.0

    def P(i):
        return ax + aw * i / Is, ay - ah * (1 - (i - I0) / (Is - I0))
    xi, _ = P(T["I_chop"])
    f.raw(f'<rect x="{ax}" y="{ay - ah - 6}" width="{xi - ax:.0f}" height="{ah + 6}" fill="#dff5e8"/>'
          f'<rect x="{xi:.0f}" y="{ay - ah - 6}" width="{ax + aw - xi:.0f}" height="{ah + 6}" fill="#fdecea"/>')
    f.wire([(ax, ay - ah - 16), (ax, ay), (ax + aw + 14, ay)], w=2.4, color=INK)
    f.wire([P(I0), P(Is)], w=4, color="#1f6fd1")
    f.text(ax + aw - 14, ay - ah + 165, "Vùng cấm:\nICHOP cắt ở 20 A", 17, True, "end", "#b5301f")
    for i, t, lx, ly in ((I0, "Không tải: 6920 rpm · 0,24 A", 20, -12), (Inom, "Định mức: 6 A liên tục", 116, 26),
                         (T["I_chop"], "Khởi động: tối đa 20 A", 180, 70), (Is, f"Kẹt trục: {vn(Is)} A", 416, 222)):
        x, y = P(i)
        if i > 1:
            f.wire([(round(x), round(y)), (ax + lx - 8, ay - ah + ly - 6)] if i < 50 else [(round(x), round(y)), (round(x), ay - ah + ly + 8)], w=1.6, color=MUTED)
        f.raw(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="8" fill="#1f6fd1" stroke="white" stroke-width="2.5"/>')
        f.text(ax + lx, ay - ah + ly, t, 16, True)
    for i in (0, 20, 40, 60, 80, 100):
        f.text(ax + aw * i / Is, ay + 24, str(i), 15, False, "middle", MUTED)
    f.text(ax + aw / 2, ay + 52, "Dòng điện (A), tỉ lệ với mô-men", 16, False, "middle", MUTED)
    f.raw(f'<text transform="translate({ax - 26},{ay - ah / 2}) rotate(-90)" font-size="16" text-anchor="middle" fill="{MUTED}">Tốc độ</text>')
    f.source("thông số maxon RE 40, mã 148866 (đọc gián tiếp, cần đối chiếu lại).")
    return f


# ===================================================================== 4. ripple PWM
def ripple():
    f = Fig(1400, 520, "Vì sao phải biết L của motor: ripple dòng ở PWM 20 kHz")
    Inom, VM = float(IN["IN-35"]["typ"]), T["VM_pack_max"]
    L1 = float(IN["IN-33"]["typ"])
    L2 = K["C-04"]["L_min_for_target_at_20kHz [uH]"]
    for j, (L, ok) in enumerate(((L1, False), (L2, True))):
        X = 36 + j * 674
        f.panel(X, 84, 654, 400)
        d = VM / (4 * L * 1e-6 * T["f_pwm_default"])
        col = "#1b8a4b" if ok else "#d23c2e"
        f.text(X + 26, 122, f"L = {vn(L, 1 if L < 100 else 0)} µH", 22, True)
        f.text(X + 628, 122, f"ΔI = {vn(d, 1)} A" + (" · đạt" if ok else " · quá lớn"), 20, True, "end", col)
        ax, ay, aw, s = X + 70, 440, 552, 24.0
        for a in (0, 3, 6, 9, 12):
            f.wire([(ax, ay - a * s), (ax + aw, ay - a * s)], w=1, color=LINE)
            f.text(ax - 12, ay - a * s + 5, str(a), 14, False, "end", MUTED)
        f.wire([(ax, ay - Inom * s), (ax + aw, ay - Inom * s)], w=2, dash="8 6", color=MUTED)
        n, tp = 4, aw / 4
        pts = []
        for k in range(n):
            pts += [(ax + k * tp, ay - (Inom - d / 2) * s), (ax + (k + .5) * tp, ay - (Inom + d / 2) * s)]
        pts.append((ax + aw, ay - (Inom - d / 2) * s))
        f.wire([(round(a, 1), round(b, 1)) for a, b in pts], w=4.5, color=col)
        f.text(ax + aw / 2, ay + 28, "4 chu kỳ PWM (200 µs) · nét đứt: trung bình 6 A", 15, False, "middle", MUTED)
        f.text(X + 24, 150, "A", 15, True, color=MUTED)
    f.source("L = 24,5 µH: maxon RE 40, mã 148866 (đọc gián tiếp). Ripple: tính toán.")
    return f


if __name__ == "__main__":
    out = ROOT / "docs/images"
    out.mkdir(parents=True, exist_ok=True)
    export([(block_diagram(), out / "block_diagram.png", out / "block_diagram.pdf"),
            (power_input(), out / "power_input.png", None), (power_rails(), out / "power_rails.png", None),
            (brake(), out / "power_brake.png", None), (modes(), out / "motor_modes.png", None),
            (motor_params(), out / "motor_parameters.png", None), (ripple(), out / "pwm_ripple.png", None)])
