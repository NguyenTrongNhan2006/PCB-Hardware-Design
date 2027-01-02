"""Hình cho phần 00 của báo cáo: lộ trình học, các cửa sổ KiCad, 2 lớp và 4 lớp, mô phỏng, xem 3D.
Chạy: python3 scripts/draw_report_general.py
"""
from math import cos, exp, pi, sin

from report_kit import INK, LINE, MUTED, P, R

CU, CORE, MASK, SN, BODY = "#D08B4C", "#E7DDB8", "#2F855A", "#AEB8C4", "#2B3442"


def poly(f, pts, fill, stroke="none", sw=1, op=1):
    f.raw('<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + f'Z" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')


# ------------------------------------------------------------------ 00.1
def road():
    f = R(1000, 486)
    X, top, bot = (118, 363, 608, 853), 118, 346
    d = f"M{X[0]} {top} H{X[3]} A114 114 0 0 1 {X[3]} {bot} H{X[0]}"
    f.raw(f'<path d="{d}" fill="none" stroke="#E2E8F0" stroke-width="30" stroke-linecap="round"/><path d="{d}" fill="none" stroke="white" stroke-width="2.4" stroke-dasharray="12 12"/>')
    S = ((0, top, "1", "Làm quen KiCad", "cài đặt, mở project", "green", "xong"), (1, top, "2", "Schematic và ERC", "vẽ sheet, soát lỗi nối dây", "green", "xong, phần 02"),
         (2, top, "3", "Symbol, footprint", "chân nào hàn vào đâu", "green", "xong, bài 03.5"), (3, top, "4", "BOM", "mã nào, hãng nào", "green", "còn 3 mã, phần 03"),
         (3, bot, "5", "PCB và DRC", "đặt linh kiện, đi dây", "green", "xong, phần 04"), (2, bot, "6", "3D viewer", "soát lắp ghép bằng mắt", "green", "xong, bài 04.1"),
         (1, bot, "7", "Từ 2 lên 4 lớp", "GND liền một lớp", "green", "xong, bài 04.2"), (0, bot, "8", "BMS, motor, ECU", "ghép các khối lại", "orange", "chặng kế tiếp"))
    for i, y, n, t, s, c, st in S:
        x = X[i]; col = P[c][0]
        f.raw(f'<circle cx="{x}" cy="{y}" r="25" fill="{col if c != "grey" else "white"}" stroke="{col}" stroke-width="3"/>')
        f.t(x, y + 8, n, 23, True, "middle", "white" if c != "grey" else col)
        f.t(x, y - 64, t, 17, True, "middle", col); f.t(x, y - 42, s, 13.5, False, "middle", "#334155", 210)
        f.pill(x, y + 50, st, c, 13, solid=c == "orange")
    # mô phỏng là nhánh phụ của chặng 2
    f.raw(f'<path d="M{X[1]} {top + 68} V{top + 94}" stroke="{P["purple"][0]}" stroke-width="2.4" stroke-dasharray="5 5" fill="none"/>')
    f.pill(X[1], top + 108, "nhánh phụ: mô phỏng", "purple", 13)
    for i, (c, t) in enumerate((("green", "đã đi qua"), ("orange", "đang đứng trước chặng này"), ("grey", "phía trước"))):
        x = 250 + (0, 130, 370)[i]; f.raw(f'<circle cx="{x}" cy="468" r="8" fill="{P[c][0] if c != "grey" else "white"}" stroke="{P[c][0]}" stroke-width="2.4"/>'); f.t(x + 16, 473, t, 14, color="#334155")
    f.save("g-road")


def windows():
    f = R(1000, 470)

    def win(x, y, w, h, t, key, c):
        col, bg = P[c]
        f.rect(x, y, w, h, "white", 10, col, 2); f.raw(f'<path d="M{x} {y + 32} V{y + 10} a10 10 0 0 1 10 -10 H{x + w - 10} a10 10 0 0 1 10 10 V{y + 32}Z" fill="{col}"/>')
        for k in range(3):
            f.raw(f'<circle cx="{x + w - 16 - k * 15}" cy="{y + 16}" r="4.5" fill="white" fill-opacity=".75"/>')
        f.t(x + 14, y + 22, t, 16, True, color="white")
        if key:
            f.t(x + 14, y + h - 14, key, 13.5, False, color="#334155", maxw=w - 20)
    # schematic
    win(0, 0, 380, 214, "Schematic Editor", "linh kiện nào, nối với nhau ra sao", "teal")
    y = 104
    f.wire([(34, y), (80, y)], w=2.4, color=INK); f.raw(f'<path d="M80 {y} l7 -13 l12 26 l12 -26 l12 26 l12 -26 l7 13" fill="none" stroke="{INK}" stroke-width="2.4"/>'); f.wire([(142, y), (262, y)], w=2.4, color=INK)
    f.wire([(200, y), (200, y + 22)], w=2.4, color=INK); f.rect(182, y + 22, 36, 4, INK); f.rect(182, y + 32, 36, 4, INK); f.wire([(200, y + 36), (200, y + 50)], w=2.4, color=INK); f.rect(184, y + 50, 32, 3, INK); f.rect(190, y + 56, 20, 3, INK)
    f.t(111, y - 22, "R", 15, True, "middle"); f.t(232, y + 36, "C", 15, True, "middle"); f.rect(262, y - 28, 84, 56, "#FFFBEA", 3, INK, 2); f.t(304, y + 6, "MCU", 15, True, "middle")
    # simulator
    win(0, 256, 380, 214, "Simulator", "điện áp, dòng điện theo thời gian", "purple")
    f.axes(44, 418, 300, 108, "", "")
    f.line([(44 + t, 418 - 84 * (1 - exp(-t / 52))) for t in range(0, 284, 4)], "#4338CA", 3)
    f.line([(44, 418 - 84), (330, 418 - 84)], "#DC2626", 1.8, "6 5"); f.t(330, 326, "điện áp trên tụ", 13, True, "end", "#4338CA")
    # pcb
    win(620, 0, 380, 214, "PCB Editor", "linh kiện nằm đâu, đồng đi thế nào", "orange")
    f.rect(650, 46, 318, 134, "#DCEBE2", 6, "#64748B", 1.6)
    for a, b, w, h in ((676, 70, 30, 20), (676, 130, 30, 20), (760, 76, 64, 64), (890, 66, 54, 30), (890, 126, 54, 30)):
        f.rect(a, b, w, h, "none", 2, "#DB2777", 1.6)
        for s in (0, 1):
            f.rect(a + (4 if s == 0 else w - 11), b + 4, 7, h - 8, CU, 1)
    for q in ([(706, 80), (740, 80), (752, 92), (760, 92)], [(706, 140), (736, 140), (752, 124), (760, 124)], [(824, 92), (860, 92), (872, 80), (890, 80)], [(824, 124), (858, 124), (874, 140), (890, 140)]):
        f.line(q, "#C2410C", 4)
    # 3D
    win(620, 256, 380, 214, "3D Viewer", "có va nhau, che nhau, quay ngược không", "blue")
    b = [(660, 388), (760, 340), (962, 366), (870, 428)]
    poly(f, [(x, y + 9) for x, y in b], "#14532D"); poly(f, b, MASK, "#14532D", 1.5)

    def box(x, y, w, d, h, c1, c2, c3):
        u, v = (w, w * .13), (d, -d * .48)
        p = lambda a, b2, z: (x + a * u[0] + b2 * v[0], y + a * u[1] + b2 * v[1] - z)
        poly(f, [p(0, 0, 0), p(1, 0, 0), p(1, 0, h), p(0, 0, h)], c1); poly(f, [p(1, 0, 0), p(1, 1, 0), p(1, 1, h), p(1, 0, h)], c2); poly(f, [p(0, 0, h), p(1, 0, h), p(1, 1, h), p(0, 1, h)], c3)
    box(760, 392, 62, 50, 10, "#1F2937", "#111827", "#374151"); box(700, 385, 24, 20, 8, "#B45309", "#92400E", "#D97706"); box(866, 404, 40, 34, 30, "#1D4ED8", "#1E3A8A", "#3B82F6")
    f.raw(f'<path d="M776 345 v-34 a18 7 0 0 1 36 0 v34 a18 7 0 0 1 -36 0Z" fill="#94A3B8"/><ellipse cx="794" cy="311" rx="18" ry="7" fill="#E2E8F0"/>')
    # mũi tên
    f.a([(384, 96), (616, 96)], "grey", 3.4); f.pill(500, 70, "F8", "grey", 16, solid=True); f.t(500, 122, "đưa linh kiện và", 13.5, False, "middle", "#334155"); f.t(500, 140, "dây nối sang PCB", 13.5, False, "middle", "#334155")
    f.a([(190, 218), (190, 252)], "purple", 3.2); f.t(206, 241, "Inspect, Simulator", 13.5, False, color="#334155")
    f.a([(810, 218), (810, 252)], "blue", 3.2); f.pill(862, 238, "Alt+3", "blue", 14, solid=True)
    f.a([(616, 366), (384, 366)], "grey", 2.6, "7 6"); f.t(500, 350, "thấy sai thì quay", 13.5, False, "middle", "#334155"); f.t(500, 388, "về sửa schematic", 13.5, False, "middle", "#334155")
    f.save("g-windows")


# ------------------------------------------------------------------ 00.3
def layers():
    f = R(1000, 470)
    for k, (x, t, c) in enumerate(((0, "Hai lớp", "orange"), (510, "Bốn lớp", "teal"))):
        f.pane(x, 0, 490, 470, t, c); x0, w = x + 24, 442
        f.t(x0, 58, "Cắt ngang", 14, True, color="#334155")
        for a, n in ((112, "IC 1"), (292, "IC 2")):
            f.rect(x0 + a, 60, 62, 26, BODY, 3); f.t(x0 + a + 31, 78, n, 13, True, "middle", "white"); f.rect(x0 + a + 5, 86, 10, 6, SN); f.rect(x0 + a + 47, 86, 10, 6, SN)
        f.rect(x0 + 156, 92, 156, 7, "#C2410C")
        if k == 0:
            f.rect(x0, 99, 300, 66, CORE); f.rect(x0, 165, 214, 7, CU); f.rect(x0 + 226, 165, 10, 7, "#2563EB"); f.rect(x0 + 248, 165, 52, 7, CU); f.rect(x0 + 300, 99, 12, 66, CORE)
            f.t(x0 + 322, 124, "lớp trên: tín hiệu", 13, color="#334155", maxw=122); f.t(x0 + 322, 171, "lớp dưới: GND", 13, color="#334155", maxw=122); f.rect(x0 + 300, 165, 12, 7, CU)
        else:
            f.rect(x0, 99, 312, 73, CORE)
            for y, cc in ((110, CU), (150, "#E2A15E"), (166, CU)):
                f.rect(x0, y, 312, 7, cc)
            f.t(x0 + 322, 119, "L2: GND liền", 13, True, color="#334155", maxw=122); f.t(x0 + 322, 155, "L3: nguồn", 13, color="#334155"); f.t(x0 + 322, 175, "L4: tín hiệu", 13, color="#334155")
        # nhìn từ trên xuống lớp GND
        f.t(x0, 206, "Nhìn từ trên xuống lớp GND", 14, True, color="#334155"); y0, h = 216, 148
        f.rect(x0, y0, w, h, "#EBCDA6", 4, CU, 1.6)
        for a, n in ((12, "IC 1"), (w - 66, "IC 2")):
            f.rect(x0 + a, y0 + 34, 54, 44, BODY, 3, op=.9); f.t(x0 + a + 27, y0 + 61, n, 13, True, "middle", "white")
        if k == 0:
            f.rect(x0 + w / 2 - 12, y0 + 8, 24, 108, "#FBFCFE", 3, CU, 1.4); f.line([(x0 + w / 2, y0 + 16), (x0 + w / 2, y0 + 108)], "#2563EB", 6)
            f.t(x0 + w / 2 + 22, y0 + 24, "khe do dây khác cắt qua", 13, color="#1D4ED8")
        f.line([(x0 + 66, y0 + 48), (x0 + w - 66, y0 + 48)], "#C2410C", 5)
        ey = y0 + 66
        if k == 0:
            f.raw(f'<path d="M{x0 + w - 66} {ey} H{x0 + w / 2 + 44} C{x0 + w / 2 + 20} {ey} {x0 + w / 2 + 34} {y0 + 132} {x0 + w / 2} {y0 + 132} C{x0 + w / 2 - 34} {y0 + 132} {x0 + w / 2 - 20} {ey} {x0 + w / 2 - 44} {ey} H{x0 + 84}" fill="none" stroke="#DC2626" stroke-width="3.4" stroke-dasharray="9 6"/>')
        else:
            f.raw(f'<path d="M{x0 + w - 66} {y0 + 58} H{x0 + 84}" fill="none" stroke="#DC2626" stroke-width="3.4" stroke-dasharray="9 6"/>'); ey = y0 + 58
        f.arrow((x0 + 96, ey), (x0 + 68, ey), "#DC2626", 13)
        f.t(x0 + 78, y0 + 40, "tín hiệu đi", 13, True, color="#C2410C"); f.t(x0 + 78, y0 + 92, "dòng về", 13, True, color="#DC2626")
        tx = (("Dòng về phải đi vòng qua đầu khe.", "Vòng càng rộng, nhiễu càng lớn."), ("Dòng về chạy ngay dưới dây tín hiệu.", "Vòng hẹp nên ít nhiễu."))[k]
        f.rect(x + 18, 380, 454, 76, P[c][1], 8); f.t(x + 245, 412, tx[0], 15.5, True, "middle", P[c][0]); f.t(x + 245, 437, tx[1], 14.5, False, "middle", "#334155")
    f.save("g-layers")


# ------------------------------------------------------------------ 00.4
def major():
    f = R(1000, 500)
    # hàng trên: dòng năng lượng
    def gear(cx, cy, r):
        f.raw(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#E2E8F0" stroke="{INK}" stroke-width="2.4"/>'); f.t(cx, cy + 9, "M", 25, True, "middle")
        for s in (-1, 1):
            f.rect(cx + s * (r + 4) - 4, cy - 11, 8, 22, "#64748B", 2)
    for i in range(4):
        f.rect(6 + i * 29, 70, 25, 62, "#FEE2E2", 4, "#B91C1C", 2); f.rect(12 + i * 29, 63, 13, 8, "#B91C1C", 1)
    f.t(63, 156, "Pack pin 4S2P", 15, True, "middle", "#B91C1C"); f.t(63, 176, "10 đến 16,8 V", 13, False, "middle", "#334155")
    f.card(188, 50, 210, 104, "BMS", "project 02\nkhi nào được sạc, xả", "green", 20, 14); f.card(486, 50, 230, 104, "Điều khiển motor", "project 01, báo cáo này\nquay, hãm, đo dòng", "orange", 19, 14)
    gear(872, 102, 44); f.t(872, 172, "Motor", 15, True, "middle")
    f.wire([(124, 102), (186, 102)], "power", True, 6); f.wire([(400, 102), (484, 102)], "power", True, 6); f.wire([(718, 102), (818, 102)], "power", True, 6)
    f.card(300, 214, 290, 76, "ECU: STM32F407", "project 03, đã vẽ xong PCB 4 lớp", "blue", 19, 14)
    f.a([(360, 212), (310, 158)], "ctrl", 3, both=True); f.a([(530, 212), (590, 158)], "ctrl", 3, both=True); f.t(606, 202, "EN, PH, đo dòng", 13.5, True, color="#2563EB"); f.t(322, 202, "I²C", 13.5, True, "end", "#2563EB")
    f.a([(592, 252), (700, 252)], "ctrl", 3, both=True); f.t(714, 248, "CAN, đi tới các", 13.5, True, color="#2563EB"); f.t(714, 266, "hộp khác trên xe", 13.5, True, color="#2563EB")
    # cùng một việc, mỗi board làm một kiểu
    cols = ("Bảo vệ đầu vào", "MOSFET công suất", "Đo dòng", "Hạ áp cho IC", "IC trung tâm", "Nói chuyện bằng")
    M = (("BMS", "green", ("cầu chì, tự ngắt\nkhi lỗi", "2 con quay lưng\nvào nhau", "shunt 2 mΩ", "3,3 V từ trong\nBQ76952", "BQ76952", "I²C")),
         ("Motor", "orange", ("cầu chì, chống\nngược cực, TVS", "4 con thành\ncầu H", "shunt 20 mΩ", "buck 11,66 V\nvà 4,94 V", "DRV8701E", "EN (PWM), PH")),
         ("ECU", "blue", ("cầu chì PTC,\ndiode SS14", "không có", "không có", "U5 xuống 3,3 V", "STM32F407", "CAN, I²C, SPI")))
    x0, w, y0 = 92, 151, 318
    for j, t in enumerate(cols):
        f.t(x0 + w * j + 8, y0 + 18, t, 14, True, color="#334155", maxw=w - 10)
    for i, (n, c, m) in enumerate(M):
        y = y0 + 30 + i * 52; f.rect(0, y, 1000, 47, P[c][1], 6); f.t(14, y + 30, n, 16, True, color=P[c][0])
        for j, v in enumerate(m):
            l = v.split("\n")
            for q, a in enumerate(l):
                f.t(x0 + w * j + 8, y + (30 if len(l) == 1 else 20 + q * 18), a, 13.5, color="#94A3B8" if v == "không có" else INK, maxw=w - 10)
    f.save("g-major")


# ------------------------------------------------------------------ 00.5
def see3d():
    f = R(1000, 300)
    for k, (t, c) in enumerate((("Đầu nối quay ngược", "red"), ("Tụ cao che lỗ vít", "red"), ("Thiếu mô hình 3D", "orange"), ("Chân 1 đặt sai góc", "red"))):
        x = k * 252; f.pane(x, 0, 244, 300, t, c, 16); cx = x + 122
        if k < 3:
            poly(f, [(cx - 96, 168), (cx - 40, 134), (cx + 98, 148), (cx + 48, 190)], MASK, "#14532D", 1.5); poly(f, [(cx - 96, 168), (cx + 48, 190), (cx + 48, 198), (cx - 96, 176)], "#14532D"); poly(f, [(cx + 48, 190), (cx + 98, 148), (cx + 98, 156), (cx + 48, 198)], "#0F3D22")
        if k == 0:
            poly(f, [(cx + 22, 184), (cx + 64, 149), (cx + 64, 112), (cx + 22, 146)], "#3B82F6", "#1E3A8A", 1.4); poly(f, [(cx - 12, 180), (cx + 22, 184), (cx + 22, 146), (cx - 12, 141)], "#1D4ED8", "#1E3A8A", 1.4); poly(f, [(cx - 12, 141), (cx + 22, 146), (cx + 64, 112), (cx + 32, 108)], "#60A5FA", "#1E3A8A", 1.4)
            for s in (0, 1):
                f.raw(f'<ellipse cx="{cx - 3 + s * 15}" cy="{165 + s * 2}" rx="5" ry="7" fill="#0B1F52"/>')
            f.a([(cx - 62, 128), (cx - 18, 152)], "red", 3); f.t(cx - 62, 116, "miệng quay vào trong", 13, True, "middle" if 0 else "start", "#B91C1C", 150) if 0 else f.t(x + 14, 62, "miệng dây quay vào trong", 13, True, "start", "#B91C1C")
        elif k == 1:
            f.raw(f'<ellipse cx="{cx - 56}" cy="164" rx="11" ry="6" fill="white" stroke="#CBD5E1" stroke-width="3"/>')
            f.raw(f'<path d="M{cx - 50} 160 v-66 a26 10 0 0 1 52 0 v66 a26 10 0 0 1 -52 0Z" fill="#475569"/><ellipse cx="{cx - 24}" cy="94" rx="26" ry="10" fill="#CBD5E1"/>')
            f.t(x + 14, 62, "tua vít không đưa xuống được", 13, True, "start", "#B91C1C"); f.a([(cx - 78, 92), (cx - 62, 152)], "red", 3)
        elif k == 2:
            for a, b in ((-34, 158), (-4, 162), (-18, 148), (12, 152)):
                poly(f, [(cx + a, b), (cx + a + 15, b + 2), (cx + a + 21, b - 3), (cx + a + 6, b - 5)], "#F1C27D")
            f.raw(f'<path d="M{cx - 40} 156 v-34 l26 -14 l58 7 v34" fill="none" stroke="#C2410C" stroke-width="2" stroke-dasharray="6 5"/>'); f.t(x + 14, 62, "chỉ thấy pad, không thấy vỏ", 13, True, "start", "#C2410C")
        else:
            for s, ok in ((-54, 1), (54, 0)):
                f.rect(cx + s - 30, 108, 60, 60, BODY, 4)
                for q in range(4):
                    f.rect(cx + s - 40, 113 + q * 14, 10, 7, SN); f.rect(cx + s + 30, 113 + q * 14, 10, 7, SN)
                px, py = (cx + s - 20, 118) if ok else (cx + s + 20, 158)
                f.raw(f'<circle cx="{px}" cy="{py}" r="4.5" fill="white"/>'); f.raw(f'<circle cx="{cx + s - 46}" cy="103" r="5" fill="none" stroke="#B45309" stroke-width="2.4"/>')
                f.t(cx + s, 194, "đúng" if ok else "xoay 180°", 13.5, True, "middle", "#15803D" if ok else "#B91C1C")
            f.t(x + 14, 62, "so chấm trên vỏ với dấu trên board", 13, True, "start", "#B91C1C", 222)
        f.para(x + 14, 232, ("Sửa: xoay footprint, xem lại miệng dây nằm ở mép board.", "Sửa: dời lỗ vít hoặc tụ, chừa chỗ cho đầu vít và tua vít.", "Sửa: gắn file STEP vào footprint. Thiếu mô hình thì không soát được.", "Sửa: so lại số chân với bản vẽ trong datasheet, không chỉ nhìn hình.")[k], 13.5, 218, "#334155")
    f.save("g-see3d")


for fn in (road, windows, layers, major, see3d):
    fn()
