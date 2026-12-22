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


VREF = vn(K["C-02"]["VREF_for_20A [V]"], 2)


# ===================================================================== 1. sơ đồ khối
def block_diagram():
    f = Fig(1400, 850, "Board cầu H điều khiển động cơ DC")
    f.legend(150, 822, ["power", "gnd", "ctrl", "sense", "fault"])
    top, bot = 160, 770
    # nền vùng cầu H
    f.panel(820, 100, 544, 700, "#fff8f0", "#f0cfa6")
    f.text(1092, 136, "CẦU H", 18, True, "middle", "#b5651d")

    # nguồn vào
    f.wire([(84, 340), (84, top), (1244, top), (1244, 226)])
    f.wire([(940, top), (940, 226)])
    f.wire([(84, 500), (84, bot), (1092, bot), (1092, 716)], "gnd")
    f.cell(84, 330, 96, 180, 0.8)
    f.text(84, 410, "4S", 26, True, "middle")
    f.text(84, 440, "Li-ion", 16, False, "middle")
    f.text(150, 360, "Nguồn vào", 18, True)
    f.text(150, 384, "9–26 V", 17, color=MUTED)
    f.fuse(190, top)
    f.text(190, 130, "Cầu chì 20 A", 15, anchor="middle")
    f.nmos(320, top, rot=90)
    f.text(320, 226, "Chống ngược cực", 15, anchor="middle")
    f.tvs(450, top, 262)
    f.gnd(450, 262)
    f.text(450, 308, "TVS", 15, anchor="middle")
    f.cap(580, top, 262)
    f.gnd(580, 262)
    f.text(580, 308, "Tụ bulk 660 µF", 15, anchor="middle")
    for x in (450, 580, 940):
        f.dot(x, top)
    f.text(730, 146, "VM", 18, True, "middle", C["power"])

    # cầu H
    for x, hs, ls, fl, g in ((940, "Q1", "Q2", False, "1"), (1244, "Q3", "Q4", True, "2")):
        f.wire([(x, 314), (x, 506)])
        f.wire([(x, 594), (x, 640), (1092, 640), (1092, 656)])
        f.nmos(x, 270, flip=fl)
        f.nmos(x, 550, flip=fl)
        f.dot(x, 410)
        tx, an = (x + 44, "start") if not fl else (x - 44, "end")
        f.text(tx, 277, hs, 18, True, an)
        f.text(tx, 557, ls, 18, True, an)
        gx, ga = (x - 44, "end") if not fl else (x + 44, "start")
        f.tag(gx, 270, f"GH{g}", anchor=ga)
        f.tag(gx, 550, f"GL{g}", anchor=ga)
    f.wire([(940, 410), (1244, 410)])
    f.wire([(1092, 360), (1092, 316)], "sense")
    f.tag(1092, 304, "Encoder → MCU", "sense", "middle")
    f.motor(1092, 410, 54)
    f.text(1092, 496, "Động cơ DC", 16, True, "middle")
    f.res(1092, 686)
    f.text(1120, 682, "Shunt 5 mΩ", 16, True)
    f.text(1120, 704, "đo dòng motor", 14, color=MUTED)
    f.text(420, 756, "Dòng hồi về cực âm nguồn", 15, color=MUTED)

    # driver + MCU
    f.board(150, 480, 220, 210, "STM32F407", "devkit (project 03)\nPWM · ADC · DAC")
    f.chip(560, 480, 170, 210, "DRV8701E", "gate driver\n+ khuếch đại\ndòng", 7)
    for y, t, kind, d in ((506, "PH: chiều quay", "ctrl", 1), (546, "EN: PWM 20 kHz", "ctrl", 1),
                          (586, "VREF: giới hạn 20 A", "ctrl", 1),
                          (630, "SO: dòng → ADC", "sense", 0), (670, "nFAULT", "fault", 0)):
        a, b = (376, y), (542, y)
        f.wire([a, b] if d else [b, a], kind, True)
        f.text(460, y - 8, t, 13.5, True, "middle", C[kind])
    f.wire([(750, 548), (808, 548)], "ctrl", True, 7)
    f.text(782, 524, "4 gate", 15, True, "middle", C["ctrl"])
    f.wire([(1078, 664), (1030, 664), (1030, 726), (645, 726), (645, 702)], "sense", True)
    f.text(760, 718, "SP / SN", 14, True, "middle", C["sense"])
    f.wire([(690, top), (690, 472)], "power", True, 3)
    f.dot(690, top)

    for x, y, n in ((36, 306, 1), (520, 204, 2), (850, 132, 3), (582, 454, 4), (172, 454, 5)):
        f.num(x, y, n)
    return f


# ===================================================================== 2. bốn chế độ chạy
def modes():
    f = Fig(1400, 1130, "Cầu H: 4 chế độ chạy của động cơ DC")
    f.text(36, 84, "Vệt cam là đường dòng điện. MOSFET xanh = ON, xám = OFF.", 17, color=MUTED)
    data = [
        ("Quay thuận", "nSLEEP 1 · EN 1 · PH 1", {1, 4}, "Q1 + Q4 dẫn. PWM ở EN quyết định tốc độ.", "fwd"),
        ("Quay nghịch", "nSLEEP 1 · EN 1 · PH 0", {2, 3}, "Q3 + Q2 dẫn. Áp trên motor đảo dấu nên đảo chiều.", "rev"),
        ("Phanh (brake)", "nSLEEP 1 · EN 0", {2, 4}, "Hai đầu motor chập nhau qua Q2, Q4: dừng nhanh.", "brk"),
        ("Thả trôi (coast)", "nSLEEP 0", set(), "Tất cả OFF, dòng dư xả qua body diode về nguồn.", "cst"),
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
                f.text(x + (-56 if not fl else 56), y + 7, f"Q{n}", 19, True, "end" if not fl else "start",
                       "#0f8a4a" if n in on else "#8d9aa0")
        f.motor(xm, ym, 42)
        f.text(xm, yt - 10, "VM", 17, True, "middle", C["power"])
        f.text(xm, yb + 24, "dòng chạy vòng, không qua shunt" if kind == "brk" else "GND (qua shunt)", 14, False, "middle", MUTED)
        f.text(X + 26, Y + 460, note, 16.5, maxw=610)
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
    return f


if __name__ == "__main__":
    out = ROOT / "docs/images"
    out.mkdir(parents=True, exist_ok=True)
    export([(block_diagram(), out / "block_diagram.png", out / "block_diagram.pdf"), (modes(), out / "motor_modes.png", None),
            (motor_params(), out / "motor_parameters.png", None), (ripple(), out / "pwm_ripple.png", None)])
