#!/usr/bin/env python3
"""Vẽ các hình của 02_Battery_Management_System vào docs/images/ (số lấy từ docs/data/).

Chạy trong 02_Battery_Management_System/:  python3 scripts/draw_figures.py
Thứ tự FET theo BQ76952 datasheet SLUSE13B Fig. 16-1: BAT+ -> CHG -> DSG -> PACK+, PDSG song song DSG.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
from draw import C, INK, LINE, MUTED, Fig, export  # noqa: E402

R = json.loads((ROOT / "docs/data/calc_results.json").read_text(encoding="utf-8"))
T, K = R["targets"], {k: v["outputs"] for k, v in R["calcs"].items()}
GREEN, RED, ORG = "#1b8a4b", "#d23c2e", "#e07b00"


def vn(x, nd=0):
    return f"{x:.{nd}f}".replace(".", ",")


def chg(f, x, y, st=None):
    f.nmos(x, y, st, rot=-90, flip=True)   # S bên cell, D ở giữa, gate hướng xuống


def dsg(f, x, y, st=None):
    f.nmos(x, y, st, rot=-90)              # D ở giữa, S bên PACK+, gate hướng xuống


def pdsg(f, x, y, st=None):
    f.nmos(x, y, st, rot=-90, flip=True, p=True)


# ===================================================================== 1. sơ đồ khối
def block_diagram():
    f = Fig(1400, 900, "BMS cho pack 4S2P")
    f.legend(330, 872, ["power", "gnd", "ctrl", "sense", "fault"])
    y, yb = 230, 800
    xs = [(110, 268 + 118 * i) for i in range(4)]
    # đường công suất
    f.wire([(110, 270), (110, y), (1370, y)])
    f.wire([(110, 738), (110, yb), (1180, yb)], "gnd")
    for i, (x, t) in enumerate(xs):
        f.cell(x, t, 84, 110, 0.78, label=f"C{4 - i}")
        if i:
            f.wire([(x, t - 8), (x, t + 2)], w=4, color=INK)
    f.text(36, 846, "Cell 4S2P · Molicel P28A", 16, True)
    f.text(36, 870, "10–16,8 V · 5,6 Ah", 15, color=MUTED)
    f.fuse(280, y)
    f.text(280, y - 26, "Cầu chì ≥ 30 A", 15, False, "middle")
    f.wire([(690, y), (690, 118), (930, 118), (930, y)], w=3.4)
    f.res(858, 118, False, 62)
    f.text(858, 92, "47 Ω", 15, True, "middle")
    pdsg(f, 760, 118)
    f.text(810, 60, "PDSG: nạp trước tụ tải", 16, True, "middle")
    chg(f, 600, y)
    dsg(f, 800, y)
    f.text(642, y + 40, "Q1 CHG", 17, True)
    f.text(842, y + 40, "Q2 DSG", 17, True)
    for x in (690, 930):
        f.dot(x, y)
    f.term(1180, y, "")
    f.text(1180, y - 22, "PACK+", 18, True, "middle")
    f.term(1180, yb, "PACK−")
    f.res(880, yb, False, 74)
    f.text(880, yb + 36, "Shunt 2 mΩ", 16, True, "middle")
    # AFE
    f.chip(500, 360, 380, 320, "BQ76952", "đo từng cell · đo dòng · đo nhiệt\ntự cắt FET khi có lỗi\ncân bằng cell", 9)
    f.wire([(600, 356), (600, 280)], "ctrl", True)
    f.wire([(800, 356), (800, 280)], "ctrl", True)
    f.text(612, 326, "CHG", 15, True, color=C["ctrl"])
    f.text(812, 326, "DSG", 15, True, color=C["ctrl"])
    f.wire([(690, 356), (690, 300)], "ctrl")
    f.tag(690, 296, "PDSG", "ctrl", "middle")
    f.tag(760, 172, "PDSG", "ctrl", "middle")
    # dây đo cell
    taps = [254, 380, 498, 616, 754]
    chipy = [392, 424, 456, 488, 520]
    for i, (a, b) in enumerate(zip(taps, chipy)):
        xb = (250, 232, 214, 232, 250)[i]
        f.dot(110, a, "sense")
        f.wire([(110, a), (xb, a), (xb, b), (486, b)], "sense")
    f.panel(326, 376, 84, 160, "#ecf7f0", GREEN, 8)
    f.text(368, 440, "Lọc RC", 15, True, "middle", GREEN)
    f.text(368, 462, "20 Ω", 14, False, "middle", GREEN)
    f.text(368, 482, "0,22 µF", 14, False, "middle", GREEN)
    f.text(449, 380, "VC0–VC4", 13.5, True, "middle", GREEN)
    f.wire([(300, 650), (486, 650)], "sense", True)
    f.tag(300, 650, "NTC", "sense", "middle")
    f.text(394, 634, "3 cảm biến nhiệt", 15, False, "middle", GREEN)
    f.wire([(850, 786), (850, 744), (690, 744), (690, 694)], "sense", True)
    f.wire([(910, 786), (910, 744), (850, 744)], "sense")
    f.text(770, 734, "SRP / SRN", 15, True, "middle", GREEN)
    # host + ngoài
    f.board(1090, 420, 250, 170, "STM32F407", "devkit (project 03)\ncấu hình, tính SOC, log")
    f.wire([(894, 460), (1084, 460)], "ctrl", True)
    f.wire([(1084, 460), (894, 460)], "ctrl", True)
    f.text(988, 450, "I²C 400 kHz", 15, True, "middle", C["ctrl"])
    f.wire([(894, 540), (1084, 540)], "fault", True)
    f.text(988, 530, "ALERT", 15, True, "middle", C["fault"])
    f.board(1090, 270, 250, 100, "Motor controller", "project 01 · 10 A", "#7a4a1d")
    f.board(1090, 640, 250, 100, "Charger", "CC-CV 16,8 V · 3 A", "#444f87")
    f.wire([(1370, y), (1370, 690), (1346, 690)])
    f.wire([(1370, 320), (1346, 320)])
    f.text(1215, 772, "cực âm tải và sạc về PACK−", 14, False, "middle", MUTED)
    for x, yy, n in ((36, 250, 1), (530, 190, 2), (662, 84, 3), (470, 344, 4), (792, 830, 5), (1072, 406, 6)):
        f.num(x, yy, n)
    return f


# ===================================================================== 2. trạng thái FET
def fet_states():
    f = Fig(1400, 860, "BMS đóng cắt thế nào: 4 trạng thái của hai MOSFET")
    f.text(36, 84, "Cam: dòng xả ra tải. Xanh dương: dòng sạc vào pin. MOSFET xanh lá = ON, xám = OFF.", 17, color=MUTED)
    D = [
        ("Bình thường", "CHG ON · DSG ON", "on", "on", None, "Xả và sạc đều được.", GREEN),
        ("Pin cạn, quá dòng xả, ngắn mạch", "CHG ON · DSG OFF", "on", "off", None, "Cắt xả. Vẫn sạc lại được (qua body diode của DSG).", RED),
        ("Pin đầy, quá dòng sạc", "CHG OFF · DSG ON", "off", "on", None, "Cắt sạc. Vẫn xả được (qua body diode của CHG).", RED),
        ("Vừa nối tải có tụ lớn", "PDSG ON · DSG OFF", "on", "off", "on", f"Nạp tụ qua 47 Ω ({vn(K['C-09']['I_PDSG_peak_A'], 2)} A) ≥ 100 ms rồi mới bật DSG.", ORG),
    ]
    for i, (t, st, a, b, p, note, col) in enumerate(D):
        X, Y = 36 + (i % 2) * 674, 112 + (i // 2) * 370
        f.panel(X, Y, 654, 350)
        f.text(X + 26, Y + 42, t, 23, True)
        f.text(X + 26, Y + 72, st, 16, True, color=col)
        y = Y + 212
        l, r_, m = X + 104, X + 566, X + 326
        f.wire([(l, y), (r_, y)], w=4, color=INK)
        f.wire([(m, y), (m, y - 90), (X + 484, y - 90), (X + 484, y)], w=3, color=INK if p else C["off"])
        xa, xb = X + 226, X + 410
        if i == 0:
            f.flow([(l + 14, y), (r_ - 14, y)], at=(0.12, 0.93))
            f.wire([(r_ - 40, y + 78), (l + 40, y + 78)], w=4, color="#1f6fd1", arrow=True)
        elif i == 1:
            f.flow([(l + 14, y), (m + 20, y)], at=(0.2,))
            f.wire([(r_ - 40, y + 78), (l + 40, y + 78)], w=4, color="#1f6fd1", arrow=True)
        elif i == 2:
            f.flow([(l + 14, y), (r_ - 14, y)], dash="16 9", at=(0.12, 0.93))
        else:
            f.flow([(l + 14, y), (m, y), (m, y - 90), (X + 484, y - 90), (X + 484, y), (r_ - 8, y)], at=(0.14,))
        chg(f, xa, y, a)
        dsg(f, xb, y, b)
        f.nmos(X + 390, y - 90, p or "off", rot=-90, flip=True, p=True) if p else None
        if p:
            f.res(X + 452, y - 90, False, 36)
        else:
            f.text(m + 79, y - 98, "PDSG tắt", 13, False, "middle", "#8d9aa0")
        f.text(xa, y + 62, "CHG", 16, True, "middle", GREEN if a == "on" else "#8d9aa0")
        f.text(xb, y + 62, "DSG", 16, True, "middle", GREEN if b == "on" else "#8d9aa0")
        f.text(l - 12, y + 7, "BAT+", 17, True, "end")
        f.text(r_ + 10, y + 7, "PACK+", 17, True)
        if i in (1, 2):
            cx, cy = (r_ - 50, y) if i == 1 else (0, 0)
            if i == 1:
                f.wire([(cx - 13, cy - 13), (cx + 13, cy + 13)], w=6, color=RED)
                f.wire([(cx - 13, cy + 13), (cx + 13, cy - 13)], w=6, color=RED)
            else:
                f.wire([(r_ - 40, y + 78), (xa + 70, y + 78)], w=4, color="#1f6fd1", arrow=True)
                cx, cy = xa + 34, y + 78
                f.wire([(cx - 12, cy - 12), (cx + 12, cy + 12)], w=6, color=RED)
                f.wire([(cx - 12, cy + 12), (cx + 12, cy - 12)], w=6, color=RED)
        f.text(X + 26, Y + 330, note, 16.5, maxw=616)
    return f


# ===================================================================== 3. ngưỡng bảo vệ
def protection():
    f = Fig(1400, 720, "Khi nào BMS cắt?")
    f.panel(36, 84, 640, 600)
    f.text(60, 122, "Theo điện áp từng cell", 20, True)
    c6, c7 = K["C-06"], K["C-07"]
    y0, y1, vlo, vhi, x = 640, 160, 2.3, 4.5, 170

    def Y(v):
        return y0 - (y0 - y1) * (v - vlo) / (vhi - vlo)
    for a, b, col in ((vlo, c6["CUV_V"], "#f6b5ae"), (c6["CUV_V"], 3.0, "#fbe3b8"), (3.0, 4.2, "#a9dfbd"),
                      (4.2, c6["COV_V"], "#fbe3b8"), (c6["COV_V"], vhi, "#f6b5ae")):
        f.raw(f'<rect x="{x}" y="{Y(b):.1f}" width="110" height="{Y(a) - Y(b):.1f}" fill="{col}"/>')
    f.raw(f'<rect x="{x}" y="{y1}" width="110" height="{y0 - y1}" rx="6" fill="none" stroke="{INK}" stroke-width="2.6"/>')
    f.text(x + 55, Y(3.6) + 6, "vùng chạy", 16, True, "middle", GREEN)
    f.text(x + 55, Y(4.4) + 4, "CẮT SẠC", 15, True, "middle", "#b5301f")
    f.text(x + 55, Y(2.4) + 6, "CẮT XẢ", 15, True, "middle", "#b5301f")
    for v, t, ly, col in ((c6["COV_V"], f"{vn(c6['COV_V'], 2)} V  COV: AFE cắt sạc", Y(4.25) - 14, "#b5301f"),
                          (4.2, "4,20 V  đầy (giới hạn cell)", Y(4.2) + 16, INK), (3.6, "3,60 V  danh định", Y(3.6), INK),
                          (3.0, "3,00 V  MCU báo dừng tải", Y(3.0), ORG),
                          (c6["CUV_V"], f"{vn(c6['CUV_V'], 2)} V  CUV: AFE cắt xả", Y(2.53) - 14, "#b5301f"),
                          (2.5, "2,50 V  cạn (giới hạn cell)", Y(2.5) + 16, INK)):
        f.wire([(x + 110, Y(v)), (x + 128, Y(v)), (x + 146, ly), (x + 158, ly)], w=2, color=col)
        f.text(x + 168, ly + 6, t, 17, col != INK, color=col, maxw=330)
    # dòng
    f.panel(696, 84, 668, 600)
    f.text(720, 122, "Theo dòng xả của pack", 20, True)
    ax, aw = 740, 560
    rows = [(T["I_dis_cont"], "Chạy liên tục", f"xả hết pin: ~{vn(K['C-04']['10A']['t_full_discharge_min'])} phút", GREEN), (T["I_dis_peak"], "Motor khởi động / kẹt", "tối đa 2 s", GREEN),
            (c7["OCD1_nom_A"], "OCD1: quá dòng", "cắt sau 100 ms", ORG), (c7["OCD2_nom_A"], "OCD2: quá dòng nặng", "cắt sau 20 ms", ORG),
            (c7["SCD_nom_A"], "SCD: ngắn mạch", "cắt sau 60 µs", RED)]
    for i, (a, n, tm, col) in enumerate(rows):
        yy = 176 + i * 98
        w = aw * a / 110
        f.text(ax, yy - 8, n, 17, True)
        f.text(ax + aw + 26, yy - 8, tm, 16, False, "end", col)
        f.raw(f'<rect x="{ax}" y="{yy}" width="{aw + 26}" height="38" rx="6" fill="#e9eef0"/><rect x="{ax}" y="{yy}" width="{w:.0f}" height="38" rx="6" fill="{col}"/>')
        big = w > 90
        f.text(ax + w - 12 if big else ax + w + 12, yy + 26, f"{vn(a)} A", 18, True, "end" if big else "start", "white" if big else INK)
    f.text(ax, 660, f"Chiều sạc: OCC cắt ở {vn(c7['OCC_nom_A'])} A. Charger chỉ 3 A, motor hãm trả về ≤ 5 A.", 15, color=MUTED, maxw=610)
    return f


# ===================================================================== 4. cân bằng
def balancing():
    f = Fig(1400, 520, "Cân bằng cell: xả bớt cell cao để các cell đầy cùng lúc")
    c = K["C-10"]
    for j, (t, lv, sub) in enumerate((("Trước: C3 đầy trước", (0.72, 0.95, 0.70, 0.74), "Phải ngừng sạc trong khi cell khác chưa đầy."),
                                      ("Sau: bốn cell bằng nhau", (0.9, 0.9, 0.9, 0.9), "Dùng được hết dung lượng pack."))):
        X = 36 + j * 674
        f.panel(X, 84, 654, 400)
        f.text(X + 26, 124, t, 22, True)
        for i, v in enumerate(lv):
            x = X + 110 + i * 145
            hot = j == 0 and i == 1
            f.cell(x, 160, 88, 200, v, "#f08a3c" if hot else "#45b36b", f"C{4 - i}")
            if hot:
                f.wire([(x + 13, 166), (x + 72, 166), (x + 72, 230)], w=3, color=ORG)
                f.wire([(x + 72, 290), (x + 72, 376), (x, 376), (x, 362)], w=3, color=ORG)
                f.res(x + 72, 260, True, 60, ORG)
        if j == 0:
            f.text(X + 330, 414, f"AFE nối điện trở vào C3, xả khoảng {vn(c['I_bal_typ_mA'])} mA", 17, True, "middle", ORG)
        f.text(X + 26, 458, sub if j else sub + f" Lệch 2 % mất khoảng {vn(c['t_balance_2pct_h'], 1)} giờ.", 15.5, maxw=616)
    return f


if __name__ == "__main__":
    out = ROOT / "docs/images"
    out.mkdir(parents=True, exist_ok=True)
    export([(block_diagram(), out / "block_diagram.png", out / "block_diagram.pdf"), (fet_states(), out / "fet_states.png", None),
            (protection(), out / "protection_limits.png", None), (balancing(), out / "cell_balancing.png", None)])
