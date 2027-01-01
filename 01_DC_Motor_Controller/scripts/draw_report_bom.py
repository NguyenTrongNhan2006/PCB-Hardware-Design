"""Hình cho phần 03 của báo cáo: BOM, footprint, vật liệu, lắp ráp. Chạy: python3 scripts/draw_report_bom.py

Số dòng và số con lấy thẳng từ docs/data/bom.csv, footprint U7 lấy từ hardware/motor_controller.pretty.
"""
import csv
import re
from collections import Counter
from math import log10

from report_kit import INK, LINE, MUTED, P, ROOT, R, width

GRN, ORG, PUR, BLU, RED, TEA = "#15803D", "#C2410C", "#4338CA", "#1D4ED8", "#B91C1C", "#0F766E"
CU, SN, FR, MASK, GLASS, EPOXY, SILI = "#D08B4C", "#AEB8C4", "#D9C58B", "#2F855A", "#E8DDB5", "#3F4A5A", "#8FA3BF"
vn = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")


def bom():
    return [r for r in csv.DictReader(open(ROOT / "docs/data/bom.csv", encoding="utf-8"))]


def poly(f, pts, fill, stroke="none", sw=1, op=1):
    f.raw('<path d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + f'Z" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')


# ------------------------------------------------------------------ 03.1
def flow():
    f = R(1000, 268)
    st = (("Schematic", "linh kiện nào,\nnối với nhau ra sao", "đã xong", "green"), ("BOM", "mua mã nào, hãng nào,\nbao nhiêu con", "xong, còn 3 mã", "orange"),
          ("Footprint", "chân hàn to bao nhiêu,\nnằm ở đâu", "đã gán đủ", "green"), ("Layout PCB", "đặt linh kiện,\nđi đường đồng", "xong Rev A", "green"), ("Lắp ráp", "in kem, đặt, nung,\nkiểm tra", "chưa làm", "grey"))
    for i, (t, d, s, c) in enumerate(st):
        x = 4 + i * 202; col, bg = P[c]; cx = x + 92
        f.rect(x, 2, 184, 262, bg if c != "grey" else "#F8FAFC", 12, col, 1.8)
        y = 64
        if i == 0:
            f.wire([(cx - 62, y), (cx - 26, y)], w=2.6, color=INK); f.raw(f'<path d="M{cx - 26} {y} l6 -12 l10 24 l10 -24 l10 24 l10 -24 l6 12" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'); f.wire([(cx + 26, y), (cx + 62, y)], w=2.6, color=INK)
            f.t(cx, y - 24, "R4  120k", 14, True, "middle")
        elif i == 1:
            for r, a in enumerate((("R4", "120k", "0805"), ("R5", "23,2k", "0805"), ("C12", "22 µF", "1210"))):
                f.rect(x + 12, y - 38 + r * 26, 160, 24, "white", 3, LINE)
                for q, w in enumerate(a):
                    f.t(x + 20 + (0, 46, 108)[q], y - 21 + r * 26, w, 13, q == 0)
        elif i == 2:
            for s2 in (-1, 1):
                f.rect(cx + s2 * 33 - 21, y - 28, 42, 56, CU, 5)
            f.rect(cx - 66, y - 38, 132, 76, "none", 3, "#DB2777", 1.6); f.rect(cx - 12, y - 32, 24, 2.6, INK); f.rect(cx - 12, y + 30, 24, 2.6, INK)
        elif i == 3:
            f.rect(cx - 66, y - 40, 132, 82, "#DCEBE2", 6, "#94A3B8", 1.6)
            for a, b in ((-46, -22), (-46, 12), (-8, -22), (28, 8)):
                f.rect(cx + a, y + b, 24, 13, "#94A3B8", 2)
            f.line([(cx - 22, y - 16), (cx - 8, y - 16)], "#94A3B8", 3); f.line([(cx + 16, y - 16), (cx + 40, y - 16), (cx + 40, y + 8)], "#94A3B8", 3); f.line([(cx - 22, y + 18), (cx + 28, y + 18)], "#94A3B8", 3)
        else:
            f.rect(cx - 66, y + 14, 132, 16, "#DCEBE2", 2, "#94A3B8", 1.4); f.rect(cx - 30, y - 16, 60, 26, "#64748B", 3)
            for s2 in (-1, 1):
                f.rect(cx + (30 if s2 > 0 else -42), y - 16, 12, 26, SN, 2); poly(f, [(cx + s2 * 42, y - 10), (cx + s2 * 60, y + 14), (cx + s2 * 30, y + 14), (cx + s2 * 30, y + 10), (cx + s2 * 42, y + 10)], "#CBD5E1", "#94A3B8")
        f.t(cx, 138, t, 17, True, "middle", col)
        for j, l in enumerate(d.split("\n")):
            f.t(cx, 163 + j * 19, l, 13.5, False, "middle", "#334155", 176)
        f.pill(cx, 234, s, c, 13.5, solid=c != "grey")
        if i < 4:
            f.a([(x + 185, 133), (x + 201, 133)], "grey", 2.6)
    f.save("b-flow")


def stat():
    rows = bom(); on = [r for r in rows if "Không nằm" not in r["Footprint"]]
    lv = Counter(r["Mức khó mua"] for r in rows); n = len(rows)
    f = R(1000, 318)
    f.pane(0, 0, 560, 318, f"{n} dòng BOM, theo độ khó mua", "orange")
    x = 20
    for k, c, t in (("Dễ", "#15803D", "shop trong nước có"), ("Vừa", "#1D4ED8", "đặt LCSC, có mã thay"), ("Khó", "#C2410C", "IC chuyên dụng của TI"), ("Chờ đo motor", "#64748B", "F1, R14, R hãm")):
        w = lv[k] / n * 520; f.rect(x, 62, w - 3, 62, c, 5); f.t(x + w / 2 - 1.5, 101, str(lv[k]), 22, True, "middle", "white"); x += w
    for i, (k, c, t) in enumerate((("Dễ", "#15803D", "shop điện tử trong nước có hàng"), ("Vừa", "#1D4ED8", "đặt qua LCSC, phần lớn có mã thay"), ("Khó", "#C2410C", "IC và MOSFET của TI, 4 shop đã tra không có"), ("Chờ đo motor", "#64748B", "F1, R14, R hãm: chưa chọn được mã"))):
        y = 160 + i * 38; f.rect(20, y - 13, 16, 16, c, 3); f.t(46, y, k, 15, True); f.t(168, y, t, 14, color="#334155")
    f.pane(580, 0, 420, 318, "88 con trên board, theo loại", "orange")
    g = Counter()
    for r in on:
        k = re.match(r"[A-Z]+", r["Reference"])[0]; g[{"R": "Điện trở", "C": "Tụ điện", "U": "IC", "Q": "MOSFET", "J": "Đầu nối", "D": "Diode, LED", "L": "Cuộn cảm", "F": "Cầu chì, NTC", "TH": "Cầu chì, NTC"}[k]] += int(r["SL"])
    assert sum(g.values()) == 88
    for i, (k, v) in enumerate(g.most_common()):
        y = 62 + i * 31; f.t(690, y + 5, k, 14, anchor="end"); f.rect(700, y - 9, v * 8, 19, "#C2410C", 3); f.t(706 + v * 8, y + 6, str(v), 14.5, True)
    f.save("b-stat")


# ------------------------------------------------------------------ 03.2
def sieve():
    f = R(1000, 322)
    st = (("Điện", "blue", "Chịu được áp, dòng và công suất xấu nhất chưa?", "D3 kẹp tới 45,4 V, nên lấy loại 100 V"), ("Vật liệu, nhiệt", "purple", "Giá trị có đổi theo nhiệt, theo điện áp không?", "X7R: ±15 % từ −55 đến 125 °C"),
          ("Vỏ", "teal", "Có footprint, hàn được bằng cách mình có không?", "0805, hàn tay được"), ("Nguồn hàng", "green", "Còn sản xuất, còn tồn, có mã thay không?", "LCSC còn 492 920 con"), ("Giá", "orange", "Giá cho một board, mua tối thiểu mấy con?", "0,0106 USD, tối thiểu 10 con"))
    f.t(4, 18, "Câu phải hỏi", 14.5, True, color=MUTED); f.t(560, 18, "Ví dụ: C20, 100 nF ở chân VM của U7", 14.5, True, color=MUTED)
    for i, (t, c, q, e) in enumerate(st):
        y = 30 + i * 48; col, bg = P[c]; ins = i * 16
        poly(f, [(4 + ins, y), (530 - ins, y), (522 - ins, y + 42), (12 + ins, y + 42)], bg, col, 1.6)
        f.raw(f'<circle cx="{34 + ins}" cy="{y + 21}" r="13" fill="{col}"/>'); f.t(34 + ins, y + 26, str(i + 1), 14, True, "middle", "white")
        f.t(58 + ins, y + 18, t, 15, True, color=col); f.t(58 + ins, y + 35, q, 12.8, color="#334155", maxw=455 - 2 * ins)
        f.line([(538 - ins, y + 21), (554, y + 21)], LINE, 1.4, "3 3"); f.rect(560, y + 2, 436, 38, "white", 6, LINE); f.t(574, y + 26, e, 14.5)
    f.a([(266, 272), (266, 290)], "orange", 3); f.rect(140, 290, 252, 30, "#C2410C", 7); f.t(266, 311, "CL21B104KCFNNNE", 15.5, True, "middle", "white")
    f.rect(560, 290, 436, 30, "#FFF3E8", 7); f.t(574, 311, "Trượt một bước thì quay lại bước 1, không nhảy cóc.", 14, True, color=ORG)
    f.save("b-sieve")


def mpn():
    f = R(1000, 372)
    data = (("Tụ gốm Samsung", (("CL", "tụ gốm\nnhiều lớp", 0), ("21", "vỏ\n0805", 1), ("B", "điện môi\nX7R", 2), ("104", "10 và 4 số 0:\n100 000 pF", 3), ("K", "sai số\n±10 %", 4), ("C", "100 V\n(B: 50, A: 25)", 5), ("FNNNE", "độ dày, lớp mạ,\nkiểu cuộn", 6))),
            ("Điện trở YAGEO", (("RC", "điện trở\nmàng dày", 0), ("0805", "vỏ\n0805", 1), ("F", "sai số\n±1 %", 4), ("R", "băng\ngiấy", 6), ("-", "", 7), ("07", "cuộn\n7 inch", 6), ("10K", "giá trị\n10 kΩ", 3), ("L", "không\nchì", 2))),
            ("IC buck của TI", (("LMR516", "dòng buck\n65 V", 0), ("10", "dòng ra\n1 A", 3), ("X", "400 kHz\n(Y: 1,1 MHz)", 5), ("DBV", "vỏ\nSOT-23", 1), ("R", "cuộn lớn\n3000 con", 6))))
    pal = ("#4338CA", "#0F766E", "#7C3AED", "#C2410C", "#1D4ED8", "#B91C1C", "#64748B", "#94A3B8")
    for r, (t, parts) in enumerate(data):
        y = 6 + r * 124; f.rect(0, y - 4, 1000, 114, "#FBFCFE", 9, LINE, 1.2); f.t(14, y + 32, t, 15, True, color=MUTED)
        ws = [max(width(s, 27, True) + 18, 30 if not d else max(width(l, 12.8) for l in d.split("\n")) + 14) for s, d, _ in parts]
        x = 178 + (806 - sum(ws)) / 2
        for (s, d, c), w in zip(parts, ws):
            f.t(x + w / 2, y + 36, s, 27, True, "middle", pal[c])
            if d:
                f.line([(x + 7, y + 48), (x + w - 7, y + 48)], pal[c], 3)
                for j, l in enumerate(d.split("\n")):
                    f.t(x + w / 2, y + 68 + j * 17, l, 12.8, False, "middle", "#334155")
            x += w
    f.save("b-mpn")


# ------------------------------------------------------------------ 03.3
def size():
    f = R(1000, 470); u = 22.5
    f.rect(0, 0, 1000, 470, "#FBFCFE", 12, LINE, 1.2)
    for k in range(45):
        f.line([(k * u, 1), (k * u, 469)], "#EDF1F6", .8)
    for k in range(21):
        f.line([(1, k * u), (999, k * u)], "#EDF1F6", .8)
    def chip(x, y, w, h, name, sub, body="#2B3442", ec=None, used=True):
        W, H = w * u, h * u; e = (ec or min(.25 * w, .5)) * u
        f.rect(x, y - H / 2, W, H, body, 2); f.rect(x, y - H / 2, e, H, SN, 2); f.rect(x + W - e, y - H / 2, e, H, SN, 2)
        f.t(x + W / 2, 128, name, 15, True, "middle", ORG if used else "#64748B"); f.t(x + W / 2, 146, sub, 12.5, False, "middle", "#334155")
    x = 34
    for n, w, h, used in (("0402", 1.0, .5, 0), ("0603", 1.6, .8, 1), ("0805", 2.0, 1.25, 1), ("1206", 3.2, 1.6, 1), ("1210", 3.2, 2.5, 1), ("2512", 6.3, 3.2, 1)):
        chip(x, 62, w, h, n, f"{vn(w)} × {vn(h, 2) if h == 1.25 else vn(h)}", "#8A6B4F" if n == "1210" else "#2B3442", used=used); x += max(w * u, 62) + 50
    f.rect(820, 30, u, u, "none", 0, RED, 2); f.t(820 + u + 9, 48, "1 ô = 1 mm", 14, True, color=RED); f.t(820, 84, "chữ cam: có trên board", 12.5, color=ORG); f.t(820, 102, "số đo: dài × rộng, mm", 12.5, color=MUTED)
    f.line([(14, 166), (986, 166)], LINE, 1.2)
    # hàng IC
    cy = 292
    def lab(cx, name, sub, who):
        f.t(cx, 404, name, 15, True, "middle", ORG); f.t(cx, 423, sub, 12.5, False, "middle", "#334155"); f.t(cx, 442, who, 12.5, False, "middle", MUTED)
    cx = 70  # SOT-23-6: thân 1,6 x 2,9; phủ chân 2,8
    for s in (-1, 1):
        for k in (-1, 0, 1):
            f.rect(cx + (s * 1.4 * u if s < 0 else .8 * u), cy + k * .95 * u - .2 * u, .6 * u, .4 * u, SN)
    f.rect(cx - .8 * u, cy - 1.45 * u, 1.6 * u, 2.9 * u, "#2B3442", 3); f.raw(f'<circle cx="{cx - .5 * u}" cy="{cy - 1.1 * u}" r="3" fill="#94A3B8"/>'); lab(cx, "SOT-23-6", "2,8 × 2,9", "U1–U3, U5, U6, U8")
    cx = 208  # VQFN-24
    f.rect(cx - 2 * u, cy - 2 * u, 4 * u, 4 * u, "#2B3442", 3)
    for k in range(6):
        o = (-1.25 + k * .5) * u
        for q in ((cx - 2 * u, cy + o - .12 * u, .32 * u, .24 * u), (cx + 1.68 * u, cy + o - .12 * u, .32 * u, .24 * u), (cx + o - .12 * u, cy - 2 * u, .24 * u, .32 * u), (cx + o - .12 * u, cy + 1.68 * u, .24 * u, .32 * u)):
            f.rect(*q, SN)
    f.rect(cx - 1.4 * u, cy - 1.4 * u, 2.8 * u, 2.8 * u, "none", 2, "#94A3B8", 1.4); f.t(cx, cy + 5, "pad giữa", 12.5, False, "middle", "white"); lab(cx, "VQFN-24", "4 × 4", "U7")
    cx = 370  # SON 5x6
    f.rect(cx - 3 * u, cy - 2.5 * u, 6 * u, 5 * u, "#2B3442", 3)
    for k in range(4):
        f.rect(cx - 3 * u, cy + (-1.905 + 1.27 * k - .2) * u, .6 * u, .4 * u, SN); f.rect(cx + 2.4 * u, cy + (-1.905 + 1.27 * k - .2) * u, .6 * u, .4 * u, SN)
    f.rect(cx - 1.4 * u, cy - 1.9 * u, 3.8 * u, 3.8 * u, "none", 2, "#94A3B8", 1.4); f.t(cx + .5 * u, cy + 5, "pad D", 12.5, False, "middle", "white"); lab(cx, "SON 5 × 6", "5 × 6", "Q1–Q6")
    for cx, w, h, o, n, s, who in ((542, 4.3, 3.6, 5.4, "SMB", "5,4 × 3,6", "D1, D3"), (716, 6.9, 5.9, 7.9, "SMC", "7,9 × 5,9", "D2")):
        f.rect(cx - o / 2 * u, cy - .75 * u if n == "SMB" else cy - 1.5 * u, o * u, 1.5 * u if n == "SMB" else 3 * u, SN, 2); f.rect(cx - w / 2 * u, cy - h / 2 * u, w * u, h * u, "#2B3442", 3)
        f.rect(cx - w / 2 * u + 8, cy - h / 2 * u, 6, h * u, "#CBD5E1"); lab(cx, n, s, who)
    cx = 910
    f.rect(cx - 3 * u, cy - 3 * u, 6 * u, 6 * u, "#5B6675", 14); f.raw(f'<circle cx="{cx}" cy="{cy}" r="{2.3 * u}" fill="#7B8796"/>'); f.t(cx, cy + 6, "470", 19, True, "middle", "white"); lab(cx, "SRN6045TA", "6 × 6, cao 4,2", "L1, L2")
    f.save("b-size")


# ------------------------------------------------------------------ 03.4
def chip():
    f = R(1000, 372)
    def solder(x, y, s, w=34, h=52):
        poly(f, [(x, y - h), (x + s * w, y), (x, y)], "#CBD5E1", "#94A3B8", 1.2)
    def base(x):
        f.rect(x + 8, 212, 308, 30, FR); f.rect(x + 30, 204, 84, 8, CU); f.rect(x + 210, 204, 84, 8, CU)
    for k, (t, c) in enumerate((("Điện trở màng dày", "blue"), ("Tụ gốm nhiều lớp (MLCC)", "orange"), ("Shunt tấm kim loại", "green"))):
        f.pane(k * 338, 0, 324, 372, t, c); base(k * 338)
    def tag(n, x, y, tx, ty):
        f.line([(x, y), (tx, ty)], "#64748B", 1.2); f.raw(f'<circle cx="{tx}" cy="{ty}" r="10" fill="white" stroke="#334155" stroke-width="1.5"/>'); f.t(tx, ty + 4.5, str(n), 12.5, True, "middle")
    def key(x, items):
        for i, s in enumerate(items):
            f.t(x + 14, 274 + i * 23, str(i + 1), 13.5, True, color=ORG); f.t(x + 30, 274 + i * 23, s, 13.5, maxw=286)
    # điện trở
    x = 0
    solder(70, 204, -1); solder(254, 204, 1)
    f.rect(72, 140, 180, 62, "#F1EDE4", 0, "#A8A29E", 1.4); f.rect(64, 134, 34, 70, SN, 3); f.rect(226, 134, 34, 70, SN, 3); f.rect(98, 128, 128, 13, "#1E293B", 2); f.rect(106, 116, 112, 12, "#3B82F6", 3, op=.55)
    tag(1, 162, 180, 162, 180); tag(2, 130, 134, 120, 84); tag(3, 190, 121, 200, 84); tag(4, 250, 150, 290, 110)
    key(x, ("Nền gốm alumina: cứng, dẫn nhiệt tốt", "Màng điện trở, khắc laser cho đúng số", "Lớp phủ bảo vệ, in chữ ở mặt này", "Điện cực ba lớp: bạc, niken, thiếc"))
    # MLCC
    x = 338
    solder(x + 62, 204, -1, 34, 84); solder(x + 262, 204, 1, 34, 84)
    f.rect(x + 64, 92, 196, 110, "#E9D8C0", 4, "#B08D64", 1.4)
    for i in range(9):
        y = 103 + i * 11
        f.rect(x + (64 if i % 2 == 0 else 92), y, 168, 3.4, "#475569")
    f.rect(x + 54, 88, 26, 116, SN, 4); f.rect(x + 244, 88, 26, 116, SN, 4)
    tag(1, x + 150, 109, x + 130, 66); tag(2, x + 200, 114, x + 210, 66); tag(3, x + 262, 110, x + 296, 78)
    key(x, ("Gốm điện môi: X7R là barium titanate", "Lá điện cực niken, xen kẽ hai bên", "Đầu cực: đồng, niken, ngoài là thiếc", "Giòn như sứ: bẻ cong board là nứt"))
    # shunt
    x = 676
    solder(x + 62, 204, -1, 34, 34); solder(x + 262, 204, 1, 34, 34)
    f.rect(x + 60, 166, 204, 24, "#B8A06A", 2, "#8A7440", 1.4); f.rect(x + 56, 162, 52, 42, SN, 3); f.rect(x + 216, 162, 52, 42, SN, 3); f.rect(x + 112, 156, 100, 12, "#1E293B", 2)
    f.a([(x + 40, 92), (x + 284, 92)], "orange", 3); f.t(x + 162, 80, "cả dòng motor đi xuyên qua", 13.5, True, "middle", ORG)
    tag(1, x + 162, 180, x + 162, 184); tag(2, x + 196, 160, x + 222, 126); tag(3, x + 70, 184, x + 30, 184)
    key(x, ("Một tấm hợp kim nguyên khối", "Lớp phủ bảo vệ", "Hai đầu mạ niken, thiếc", "Đổi rất ít theo nhiệt: ±50 ppm/°C"))
    f.save("b-chip")


def icpkg():
    f = R(1000, 348)
    for x, t, c in ((0, "VQFN: chip nối ra chân bằng dây mảnh", "blue"), (508, "SON có clip đồng (Q2, Q4, Q5, Q6)", "green")):
        f.pane(x, 0, 492, 348, t, c)
        f.rect(x + 16, 206, 460, 34, FR); f.rect(x + 16, 198, 460, 8, MASK)
    def via(x):
        f.rect(x - 5, 198, 10, 42, "#FFFFFF"); f.rect(x - 8, 198, 3, 42, CU); f.rect(x + 5, 198, 3, 42, CU)
    # QFN
    for a, w in ((52, 62), (146, 200), (378, 62)):
        f.rect(a, 196, w, 10, CU)
    for v in (176, 216, 256, 296, 330):
        via(v - 8)
    f.rect(16, 240, 460, 8, CU)
    for a, w in ((56, 54), (150, 192), (382, 54)):
        f.rect(a, 188, w, 8, "#CBD5E1")
    f.rect(56, 84, 380, 104, EPOXY, 6); f.rect(56, 168, 54, 20, CU); f.rect(382, 168, 54, 20, CU); f.rect(150, 168, 192, 20, CU); f.rect(186, 148, 120, 16, SILI); f.rect(186, 164, 120, 4, "#F1F5F9")
    for s in (-1, 1):
        c0 = 246 + s * 52; c1 = 246 + s * 158
        f.raw(f'<path d="M{c0} 148 C{c0} 100 {c1} 104 {c1} 168" fill="none" stroke="#F59E0B" stroke-width="2.6"/>')
    f.t(246, 118, "nhựa epoxy", 14, True, "middle", "white"); f.t(246, 161, "chip silicon", 12.5, True, "middle", "#0F172A"); f.t(246, 183, "pad giữa", 12.5, True, "middle", "white")
    f.a([(246, 200), (246, 262)], "red", 3.4); f.t(246, 282, "Nhiệt đi thẳng xuống qua pad giữa và via", 14, True, "middle", RED)
    f.para(16, 308, "Dây nối mảnh, hợp với tín hiệu. Đường nhiệt chính là pad giữa nên pad này bắt buộc phải hàn.", 13.5, 462)
    # SON clip
    x = 508
    for a, w in ((40, 84), (150, 302)):
        f.rect(x + a, 196, w, 10, CU)
    f.rect(x + 16, 240, 460, 8, CU)
    for a, w in ((46, 72), (156, 290)):
        f.rect(x + a, 188, w, 8, "#CBD5E1")
    f.rect(x + 46, 84, 400, 104, EPOXY, 6); f.rect(x + 46, 168, 72, 20, CU); f.rect(x + 156, 168, 290, 20, CU); f.rect(x + 196, 146, 200, 18, SILI); f.rect(x + 196, 164, 200, 4, "#F1F5F9")
    poly(f, [(x + 60, 168), (x + 60, 116), (x + 380, 116), (x + 380, 146), (x + 210, 146), (x + 210, 134), (x + 88, 134), (x + 88, 168)], CU, "#8A5A2B", 1.2)
    f.t(x + 240, 130, "clip đồng", 13, True, "middle", "white"); f.t(x + 296, 160, "chip silicon", 12.5, True, "middle", "#0F172A"); f.t(x + 300, 183, "pad D", 12.5, True, "middle", "white"); f.t(x + 82, 183, "S", 13, True, "middle", "white"); f.t(x + 246, 102, "nhựa epoxy", 13, True, "middle", "white")
    f.a([(x + 82, 262), (x + 82, 222)], "orange", 3.4); f.t(x + 82, 282, "dòng motor", 13.5, True, "middle", ORG)
    f.a([(x + 300, 200), (x + 300, 262)], "red", 3.4); f.t(x + 300, 282, "nhiệt và cực D", 13.5, True, "middle", RED)
    f.para(x + 16, 308, "Tấm đồng dày thay cho dây, nên điện trở thấp và chịu dòng lớn. Cực D chính là pad to ở đáy.", 13.5, 462)
    f.save("b-icpkg")


# ------------------------------------------------------------------ 03.5
def layers():
    f = R(1000, 424)
    L = (("F.Cu", "đồng: nơi thiếc bám vào", CU), ("F.Mask", "cửa sổ trong lớp phủ xanh", "#2F855A"), ("F.Paste", "lỗ trên khuôn in kem hàn", "#64748B"), ("F.SilkS", "vạch và chữ in trên board", "#0F172A"), ("F.Fab", "thân linh kiện, chỉ để xem", "#7C3AED"), ("F.CrtYd", "vùng cấm: không con nào lấn vào", "#DB2777"))
    u = 62; ax, ay = .86, .36
    iso = lambda cx, cy, p: [(cx + (a - b) * u * ax, cy + (a + b) * u * ay) for a, b in p]
    box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    pads = (-.9125, .9125)
    for i, (n, d, c) in enumerate(L):
        cx, cy = 176, 352 - i * 57
        pl = iso(cx, cy, box(-1.95, -1.1, 1.95, 1.1)); poly(f, pl, "#FFFFFF" if n != "F.Mask" else "#CDE9D8", "#CBD5E1", 1.3, .93)
        if n in ("F.Cu", "F.Mask", "F.Paste"):
            g = {"F.Cu": 0, "F.Mask": .05, "F.Paste": 0}[n]
            for p in pads:
                poly(f, iso(cx, cy, box(p - .5125 - g, -.7 - g, p + .5125 + g, .7 + g)), {"F.Cu": CU, "F.Mask": "#FFFFFF", "F.Paste": "#94A3B8"}[n], c, 1.5)
        elif n == "F.SilkS":
            for s in (-1, 1):
                q = iso(cx, cy, [(-.23, s * .735), (.23, s * .735)]); f.line(q, c, 3.4)
        elif n == "F.Fab":
            poly(f, iso(cx, cy, box(-1, -.625, 1, .625)), "#EDE9FE", c, 2)
        else:
            poly(f, iso(cx, cy, box(-1.68, -.95, 1.68, .95)), "none", c, 2.4)
        ex = pl[1][0] + 4; ey = pl[1][1]
        f.line([(ex, ey), (396, ey)], c, 1.3, "3 3"); f.pill(402, ey, n, {"F.Cu": "orange", "F.Mask": "green", "F.Paste": "grey", "F.SilkS": "grey", "F.Fab": "purple", "F.CrtYd": "red"}[n], 13.5, "start", True); f.t(496, ey + 5, d, 14.5, maxw=262)
    # nhìn từ trên
    x, y, v = 878, 176, 52
    f.rect(770, 62, 222, 226, "#F8FAFC", 10, LINE); f.t(881, 50, "nhìn từ trên: 0805", 14, True, "middle", MUTED)
    for p in pads:
        f.rect(x + (p - .5625) * v, y - .75 * v, 1.125 * v, 1.5 * v, "#CDE9D8"); f.rect(x + (p - .5125) * v, y - .7 * v, 1.025 * v, 1.4 * v, CU, 4)
    f.rect(x - 1 * v, y - .625 * v, 2 * v, 1.25 * v, "#7C3AED", 0, "#7C3AED", 1.5, .18); f.rect(x - 1.68 * v, y - .95 * v, 3.36 * v, 1.9 * v, "none", 0, "#DB2777", 1.8)
    for s in (-1, 1):
        f.line([(x - .23 * v, y + s * .735 * v), (x + .23 * v, y + s * .735 * v)], INK, 3)
    f.a([(x - 1.425 * v, 252), (x + 1.425 * v, 252)], "grey", 1.6, both=True); f.t(x, 272, "2,85 mm", 13.5, True, "middle")
    f.para(770, 314, "Pad thò ra ngoài thân linh kiện mỗi bên khoảng 0,4 mm, đủ chỗ cho thiếc leo lên và cho mũi hàn chạm vào.", 13.5, 226)
    f.save("b-layers")


def qfn():
    src = next((ROOT / "hardware/motor_controller.pretty").glob("TI_RGE0024F*.kicad_mod")).read_text()
    pad = []
    for b in re.split(r"\n\t\(pad ", src)[1:]:
        n = re.match(r'"(\w*)" (\w+) (\w+)', b); at = [float(v) for v in re.search(r"\(at ([-\d. ]+)\)", b)[1].split()]; sz = [float(v) for v in re.search(r"\(size ([\d. ]+)\)", b)[1].split()]
        pad.append((n[1], n[2], at[0], at[1], sz[0], sz[1], re.search(r"\(layers ([^)]+)\)", b)[1]))
    u = 62; f = R(1000, 412)
    vias = [p for p in pad if p[1] == "thru_hole"]; paste = [p for p in pad if p[0] == "" and "Paste" in p[6]]
    cov = sum(p[4] * p[5] for p in paste) / 2.8 ** 2
    assert len([p for p in pad if p[0] and p[0] != "25"]) == 24
    for k, (t, c) in enumerate((("1. Đồng và via nhiệt", "orange"), ("2. Khuôn in kem hàn", "grey"), ("3. Khi IC nằm lên", "blue"))):
        x0 = k * 338; f.pane(x0, 0, 324, 412, t, c); cx, cy = x0 + 162, 192
        ghost = .22 if k == 1 else 1
        for n, ty, a, b, w, h, ly in pad:
            if n and ty == "smd":
                f.rect(cx + (a - w / 2) * u, cy + (b - h / 2) * u, w * u, h * u, CU, 2, op=ghost)
        if k != 1:
            for v in vias:
                f.raw(f'<circle cx="{cx + v[2] * u:.1f}" cy="{cy + v[3] * u:.1f}" r="{v[4] / 2 * u}" fill="#B87333" stroke="white" stroke-width="1"/><circle cx="{cx + v[2] * u:.1f}" cy="{cy + v[3] * u:.1f}" r="{.1 * u}" fill="white"/>')
        if k == 1:
            for n, ty, a, b, w, h, ly in pad:
                if "Paste" in ly:
                    f.rect(cx + (a - w / 2) * u, cy + (b - h / 2) * u, w * u, h * u, "#64748B", 3)
        if k == 2:
            f.rect(cx - 2 * u, cy - 2 * u, 4 * u, 4 * u, "#1E293B", 4, INK, 1.5, .62); f.raw(f'<circle cx="{cx - 1.6 * u}" cy="{cy - 1.6 * u}" r="7" fill="white"/>'); f.t(cx, cy - 4, "DRV8701E", 17, True, "middle", "white"); f.t(cx, cy + 18, "4 × 4 mm", 14, False, "middle", "white")
            f.t(cx - 1.6 * u + 14, cy - 1.6 * u + 5, "chân 1", 13, True, color="white")
        y = 344
        f.para(x0 + 14, y, ("24 pad nhỏ bước 0,5 mm, một pad giữa 2,8 × 2,8 mm. Bốn via và hơn nữa xuyên xuống lớp GND.", f"Pad giữa chia thành {len(paste)} ô, phủ {cov * 100:.0f} % diện tích. Một ô to sẽ làm IC nổi lên và lệch.", "Pad thò ra ngoài thân 0,2 mm. Chấm trên thân IC phải trùng góc chân 1 của footprint.")[k].replace("Bốn via và hơn nữa xuyên", f"{len(vias)} via 0,2 mm xuyên"), 14, 298)
    f.save("b-qfn")


# ------------------------------------------------------------------ 03.6
def life():
    f = R(1000, 246); W = 192
    st = (("Preview", "chưa bán chính thức", "Chỉ xem, không đưa vào BOM", "grey", "○"), ("Active", "đang sản xuất, đang bán", "Dùng bình thường", "green", "✓"), ("NRND", "không khuyên dùng\ncho thiết kế mới", "Board cũ vẫn mua được, board mới chọn mã khác", "orange", "!"),
          ("Last Time Buy", "lần đặt hàng cuối", "Mua đủ số cần, rồi đổi mã", "orange", "!"), ("Obsolete", "ngừng sản xuất", "Tìm mã thay. Hàng trôi nổi dễ là hàng giả", "red", "×"))
    f.line([(40, 30), (960, 30)], LINE, 6)
    for i, (t, d, a, c, g) in enumerate(st):
        x = 2 + i * 201; col, bg = P[c]; cx = x + W / 2
        f.raw(f'<circle cx="{cx}" cy="30" r="19" fill="{col}" stroke="white" stroke-width="4"/>'); f.t(cx, 37, g, 20, True, "middle", "white")
        f.rect(x, 62, W, 180, bg, 10, col, 1.6); f.t(cx, 90, t, 17, True, "middle", col)
        for j, l in enumerate(d.split("\n")):
            f.t(cx, 112 + j * 18, l, 13.5, False, "middle", "#334155", W - 10)
        f.line([(x + 14, 146), (x + W - 14, 146)], col, 1); f.para(cx, 170, a, 14, W - 20, anchor="middle", bold=True)
    f.save("b-life")


def levels():
    f = R(1000, 356)
    st = (("Khác đuôi đóng gói", "CSD18540Q5B  →  CSD18540Q5BT", "Cùng con chip, cùng vỏ, chỉ khác cuộn 2500 hay 250 con", "Gần như không phải kiểm tra lại", "green"),
          ("Khác hãng, cùng trị số và vỏ", "RC0805FR-0722K1L  →  0805W8F2212T5E", "R3, R7: YAGEO đổi sang UNI-ROYAL, vẫn 22,1k và 4,75k, 1 %", "So trị số, sai số, công suất, vỏ", "green"),
          ("Cùng họ, khác thông số", "LMR51606XDBVR  →  LMR51610XDBVR", "U2, U3: cùng chân, cùng 400 kHz, nhưng 1 A thay cho 0,6 A", "Đọc lại datasheet, tính lại linh kiện đi kèm", "orange"),
          ("Khác trị số", "309k  →  300k;  118k/22,1k  →  120k/23,2k", "R2, R4, R5: rail 12 V còn 11,66 V, rail 5 V còn 4,94 V", "Tính lại mạch, kiểm tra các khối dùng rail đó", "orange"),
          ("Khác vỏ hoặc khác chân", "SMBJ28A  →  SMAJ28A (có ở shop trong nước)", "Nhỏ hơn, không vừa footprint SMB", "Phải sửa footprint, sửa PCB. Tránh nếu được", "red"))
    for i, (t, m, d, k, c) in enumerate(st):
        y = 4 + i * 70; col, bg = P[c]
        f.rect(0, y, 1000, 62, bg, 9, col, 1.5); f.rect(0, y, 50, 62, col, 9); f.t(25, y + 39, str(i + 1), 22, True, "middle", "white")
        f.t(64, y + 26, t, 15.5, True, color=col); f.t(64, y + 48, k, 13.2, color="#334155", maxw=312)
        f.line([(384, y + 10), (384, y + 52)], col, 1); f.t(400, y + 26, m, 15, True, maxw=590); f.t(400, y + 48, d, 13.5, color="#334155", maxw=590)
    f.save("b-levels")


def chain():
    f = R(1000, 216)
    st = (("U2 hết hàng", "LMR51606X\nkhông còn tồn LCSC", "red"), ("Lấy mã cùng họ", "LMR51610X\ncùng chân, cùng vỏ", "blue"), ("Giới hạn đỉnh tăng", "tối đa 1,4 A\nthành 1,95 A", "orange"), ("L1 cũ không đủ", "68 µH bão hòa\nở 1,60 A", "red"), ("Đổi L1", "47 µH bão hòa\nở 2,00 A, cùng vỏ", "green"))
    for i, (t, d, c) in enumerate(st):
        x = 2 + i * 203; f.card(x, 6, 178, 112, t, d, c, 16, 14)
        if i < 4:
            f.a([(x + 180, 62), (x + 202, 62)], "grey", 3)
    f.a([(904, 120), (904, 150)], "grey", 2.4); f.a([(498, 120), (498, 150)], "grey", 2.4)
    f.rect(302, 152, 392, 58, "white", 9, LINE, 1.4); f.para(498, 176, "U2 được phép đẩy dòng đỉnh 1,95 A khi quá tải, nên L1 phải bão hòa ở mức cao hơn số đó.", 13.5, 372, anchor="middle")
    f.rect(714, 152, 284, 58, "white", 9, LINE, 1.4); f.para(856, 176, "Chỉ dư 3 %, và gợn dòng tăng lên 0,36 A ở 28 V.", 13.5, 262, anchor="middle")
    f.save("b-chain")


# ------------------------------------------------------------------ 03.7
def stack():
    f = R(1000, 424)
    lay = (("Phủ xanh (solder mask)", "khoảng 20 µm, chống dính thiếc, chống ẩm; mặt dưới cũng có", MASK, 12), ("Lớp 1: đồng", "35 µm (1 oz), linh kiện và dòng lớn", CU, 18), ("Prepreg", "vải thủy tinh tẩm epoxy, dán các lớp lại", "#E7D9A8", 44), ("Lớp 2: đồng", "mảng GND liền", CU, 14),
           ("Lõi FR-4", "vải thủy tinh và epoxy đã đóng rắn, tạo độ cứng", FR, 128), ("Lớp 3: đồng", "mảng VM, 5 V, 3,3 V và GND", CU, 14), ("Prepreg", "giống phía trên", "#E7D9A8", 44), ("Lớp 4: đồng", "GND, tín hiệu, tản nhiệt", CU, 18), ("Phủ xanh", "", MASK, 12))
    x0, x1, y = 20, 560, 74; ys = []
    for n, d, c, h in lay:
        f.rect(x0, y, x1 - x0, h, c)
        if "Lõi" in n or n == "Prepreg":
            step = 20
            for r in range(int(y) + 11, int(y + h) - 4, step):
                pts = [(x, r + (4 if int((x - x0) / 9) % 2 else -4)) for x in range(x0, x1 + 1, 9)]; f.line(pts, "#F8F3E1", 2.6)
        ys.append((y, h)); y += h
    bot = y
    # khe giữa các vùng đồng
    for a, w, k in ((196, 16, 1), (330, 16, 1), (470, 14, 1), (150, 20, 7), (420, 18, 7), (300, 16, 5)):
        f.rect(a, ys[k][0], w, ys[k][1], MASK if k in (1, 7) else "#E7D9A8")
    # cửa sổ mask + linh kiện
    for a in (120, 212):
        f.rect(a, ys[0][0], 60, 12, "#CBD5E1")
    f.rect(118, 34, 156, 38, "#2B3442", 3); f.rect(118, 34, 34, 40, SN, 3); f.rect(240, 34, 34, 40, SN, 3); f.t(196, 58, "0805", 13, True, "middle", "white")
    # via xuyên
    for vx, filled in ((382, False),):
        f.rect(vx - 20, ys[0][0], 40, 12, CU); f.rect(vx - 20, ys[8][0], 40, 12, CU)
        f.rect(vx - 13, ys[0][0], 26, bot - ys[0][0], CU); f.rect(vx - 7, ys[0][0] - 1, 14, bot - ys[0][0] + 2, "white")
    f.t(382, 62, "via", 14, True, "middle", ORG)
    f.rect(520, 42, 34, 30, "none"); f.a([(8, 74), (8, bot)], "grey", 1.6, both=True)
    f.t(20, bot + 26, "Tổng bề dày phổ biến: 1,6 mm. Hình phóng đại lớp đồng và lớp phủ cho dễ nhìn.", 13.5, color=MUTED)
    ty = [60 + k * 43 for k in range(8)]
    for (n, d, c, h), (yy, hh), t in zip(lay, ys, ty):
        f.line([(x1, yy + hh / 2), (x1 + 30, t + 2), (x1 + 44, t + 2)], "#94A3B8", 1.3); f.t(x1 + 50, t, n, 14.5, True, color=INK if "ồng" not in n else ORG)
        if d:
            f.t(x1 + 50, t + 17, d, 13, color="#475569", maxw=386)
    f.save("b-stack")


def heat():
    f = R(1000, 352)
    d = (("Đồng", 377, "đường mạch, via, pad giữa", CU), ("Silicon", 111, "con chip", SILI), ("Thiếc hàn Sn-Pb", 57.3, "mối hàn", "#94A3B8"), ("Keo gắn chip", 1.1, "giữa chip và pad", "#A78BFA"), ("Nhựa vỏ IC", .92, "phần đen bên ngoài", EPOXY), ("FR-4", .35, "thân board", "#BFA35A"), ("Lớp phủ xanh", .3, "mặt board", MASK))
    lx = lambda v: 186 + (log10(v) + 1) / 4 * 690
    for k, s in ((-1, "0,1"), (0, "1"), (1, "10"), (2, "100"), (3, "1000")):
        f.line([(lx(10 ** k), 52), (lx(10 ** k), 322)], "#E2E8F0", 1.2); f.t(lx(10 ** k), 42, s, 13, False, "middle", MUTED)
    f.t(4, 16, "Độ dẫn nhiệt, W/m·K, thang log: mỗi vạch gấp 10 lần", 13.5, True, color=MUTED)
    for i, (n, v, t, c) in enumerate(d):
        y = 72 + i * 38; f.t(170, y - 3, n, 15, True, "end"); f.t(170, y + 13, t, 12, False, "end", MUTED, 166); f.rect(186, y - 12, lx(v) - 186, 24, c, 3)
        f.t(lx(v) + 8, y + 6, f"{v:g}".replace(".", ","), 15, True)
    f.a([(900, 72), (900, 262)], "red", 2, both=True); f.t(908, 162, "chênh hơn", 14, True, color=RED); f.t(908, 180, "1000 lần", 14, True, color=RED)
    f.save("b-heat")


def copper():
    f = R(1000, 372); f.pane(0, 0, 600, 372, "Bề rộng đồng cần có, lớp ngoài, nóng thêm 10 °C", "orange")
    ox, oy, w, h = 62, 320, 500, 260; X = lambda i: ox + i / 12 * w; Y = lambda b: oy - b / 12 * h
    area = lambda i, dt=10: (i / (.048 * dt ** .44)) ** (1 / .725)  # mil²
    wid = lambda i, oz, dt=10: area(i, dt) / (1.378 * oz) * .0254
    for k in range(0, 13, 2):
        f.line([(X(k), oy), (X(k), oy - h)], "#E8EDF3", 1.1); f.line([(ox, Y(k)), (ox + w, Y(k))], "#E8EDF3", 1.1); f.t(X(k), oy + 19, str(k), 13, False, "middle", MUTED); f.t(ox - 8, Y(k) + 5, str(k), 13, False, "end", MUTED)
    for oz, c in ((1, ORG), (2, BLU)):
        pts = [(X(i / 10), Y(wid(i / 10, oz))) for i in range(1, 121) if wid(i / 10, oz) <= 12]; f.line(pts, c, 3.4)
    f.t(ox + w, oy + 40, "dòng liên tục, A", 13.5, True, "end"); f.t(ox + 4, oy - h - 8, "mm", 13.5, True)
    f.t(X(8.9), Y(7.35), "1 oz (35 µm)", 14, True, "end", ORG); f.t(X(10.2), Y(3.0), "2 oz (70 µm)", 14, True, color=BLU)
    for i, t in ((3.9, "3,9 A"), (8.1, "8,1 A")):
        b = wid(i, 1); f.line([(X(i), oy), (X(i), Y(b)), (ox, Y(b))], "#64748B", 1.4, "5 4"); f.raw(f'<circle cx="{X(i):.1f}" cy="{Y(b):.1f}" r="5.5" fill="{ORG}" stroke="white" stroke-width="2"/>'); f.t(ox + 6, Y(b) - 6, f"{vn(b)} mm", 13.5, True)
    assert abs(wid(8.1, 1) - 5.4) < .05, wid(8.1, 1)
    f.pane(618, 0, 382, 372, "Oz nghĩa là gì", "blue")
    for k, (t, hh, c, n) in enumerate((("0,5 oz", 9, "#E0B184", "18 µm"), ("1 oz", 18, CU, "35 µm"), ("2 oz", 36, "#A9662C", "70 µm"))):
        y = 84 + k * 62; f.rect(636, y - hh, 190, hh, c); f.rect(636, y, 190, 10, FR); f.t(838, y + 4, t, 15, True); f.t(900, y + 4, n, 14, color="#334155")
    f.para(636, 246, "1 oz là lượng đồng nặng 1 ounce trải đều trên 1 foot vuông, dày 35 µm. Xưởng giá rẻ thường mặc định 1 oz cho lớp ngoài.", 14, 350)
    f.para(636, 336, "Đồng dày gấp đôi thì đường hẹp đi một nửa.", 14, 350, bold=True)
    f.save("b-copper")


# ------------------------------------------------------------------ 03.8
def reflow():
    f = R(1000, 420); ox, oy, w, h = 66, 364, 660, 334
    X = lambda t: ox + t / 360 * w; Y = lambda c: oy - c / 310 * h
    for c in range(0, 301, 50):
        f.line([(ox, Y(c)), (ox + w, Y(c))], "#E8EDF3", 1.1); f.t(ox - 8, Y(c) + 5, str(c), 13, False, "end", MUTED)
    for t in range(0, 361, 60):
        f.t(X(t), oy + 19, str(t), 13, False, "middle", MUTED)
    for a, b, n, c in ((0, 90, "1. Làm nóng", "#EFF6FF"), (90, 180, "2. Giữ ấm", "#FFF7ED"), (180, 280, "3. Chảy thiếc", "#FEF2F2"), (280, 360, "4. Nguội", "#F0FDF4")):
        f.rect(X(a), oy - h, X(b) - X(a), h, c); f.t((X(a) + X(b)) / 2, oy - h + 24, n, 14, True, "middle", "#334155")
    f.raw(f'<path d="M{ox} {oy - h} V{oy} H{ox + w}" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    from math import cos, pi
    def curve(pts, c, dash=None):
        q = []
        for (t0, c0), (t1, c1) in zip(pts, pts[1:]):
            for k in range(12):
                s = (1 - cos(pi * k / 12)) / 2 * .55 + k / 12 * .45; q.append((X(t0 + (t1 - t0) * k / 12), Y(c0 + (c1 - c0) * s)))
        q.append((X(pts[-1][0]), Y(pts[-1][1]))); f.line(q, c, 3.6, dash)
    curve(((0, 25), (90, 150), (180, 200), (240, 245), (255, 245), (360, 60)), RED); curve(((0, 25), (90, 100), (180, 150), (240, 215), (255, 215), (360, 50)), BLU, "9 6")
    f.line([(ox, Y(217)), (ox + w, Y(217))], RED, 1.3, "4 4"); f.t(ox + 6, Y(217) - 6, "217 °C: SAC305 chảy", 13.5, True, color=RED)
    f.line([(ox, Y(183)), (ox + w, Y(183))], BLU, 1.3, "4 4"); f.t(ox + 6, Y(183) - 6, "183 °C: Sn63Pb37 chảy", 13.5, True, color=BLU)
    f.line([(ox, Y(260)), (ox + w, Y(260))], "#475569", 1.3, "2 4"); f.t(ox + 6, Y(260) - 5, "260 °C: giới hạn của vỏ IC", 13, True, color="#475569")
    f.t(ox + w, oy + 40, "giây (hình minh họa)", 13, True, "end"); f.t(8, oy - h - 12, "°C", 13.5, True)
    f.pane(746, 20, 254, 370, "Ý nghĩa từng đoạn", "orange")
    for i, (a, b) in enumerate((("Làm nóng", "Tăng chậm, tối đa 3 °C mỗi giây, để gốm không nứt."), ("Giữ ấm", "60–120 giây. Chất trợ hàn tẩy lớp oxit, cả board nóng đều."), ("Chảy thiếc", "60–150 giây trên điểm chảy. Thiếc kéo linh kiện vào giữa pad."), ("Nguội", "Hạ tối đa 6 °C mỗi giây. Đừng chạm vào board."))):
        y = 78 + i * 80; f.t(760, y, a, 14.5, True, color=ORG); f.para(760, y + 20, b, 13.2, 228, "#334155")
    f.save("b-reflow")


def tomb():
    f = R(1000, 300)
    for k, (t, c) in enumerate((("Hai pad nóng đều", "green"), ("Một pad chảy trước", "orange"), ("Linh kiện dựng đứng", "red"))):
        x = k * 338; f.pane(x, 0, 324, 300, t, c); f.rect(x + 14, 206, 296, 22, FR); f.rect(x + 50, 198, 86, 8, CU); f.rect(x + 188, 198, 86, 8, CU)
        if k == 2:
            f.rect(x + 274, 198, 36, 8, CU)
        elif k == 1:
            f.rect(x + 274, 198, 36, 8, CU)
    liq, sol = "#CBD5E1", "#8B95A3"
    for k in (0, 1):
        x = k * 338
        poly(f, [(x + 54, 198), (x + 92, 150), (x + 92, 198)], liq, "#64748B"); poly(f, [(x + 270, 198), (x + 232, 150), (x + 232, 198)], liq if k == 0 else sol, "#64748B")
        f.rect(x + 92, 140, 140, 56, "#2B3442", 4); f.rect(x + 92, 140, 30, 56, SN, 3); f.rect(x + 202, 140, 30, 56, SN, 3)
        f.a([(x + 88, 128), (x + 46, 176)], "red", 3.4)
        if k == 0:
            f.a([(x + 236, 128), (x + 278, 176)], "red", 3.4)
    f.t(162, 110, "hai lực kéo cân nhau", 14, True, "middle", GRN); f.t(338 + 96, 110, "lỏng, kéo mạnh", 13.5, True, "middle", RED); f.t(338 + 236, 110, "chưa chảy", 13.5, True, "middle", MUTED)
    x = 676; poly(f, [(x + 56, 198), (x + 100, 140), (x + 100, 198)], sol, "#64748B"); poly(f, [(x + 134, 198), (x + 156, 180), (x + 156, 198)], sol, "#64748B")
    f.raw(f'<g transform="translate({x + 100},196) rotate(-78)">'); f.rect(0, 0, 130, 46, "#2B3442", 4); f.rect(0, 0, 28, 46, SN, 3); f.rect(102, 0, 28, 46, SN, 3); f.raw("</g>")
    f.t(x + 230, 96, "hở mạch", 14, True, "middle", RED)
    for k, s in enumerate(("Thiếc lỏng ở hai đầu tự kéo linh kiện vào giữa. Đặt lệch một chút vẫn ổn.", "Pad phải nối liền mảng đồng lớn nên nguội hơn. Đầu trái chảy trước và kéo một mình.", "Cách tránh: pad vào mảng GND đi bằng nan mảnh (thermal relief), hai pad bằng nhau.")):
        f.para(k * 338 + 14, 252, s, 13.5, 298)
    f.save("b-tomb")


def bend():
    f = R(1000, 300); f.pane(0, 0, 492, 300, "Board bị bẻ cong thì tụ gốm nứt ở đâu", "red"); f.pane(508, 0, 492, 300, "Hướng đặt ở gần mép cắt và lỗ vít", "green")
    f.raw(f'<path d="M40 216 Q246 160 452 216 L452 236 Q246 180 40 236Z" fill="{FR}" stroke="#A58F4F"/>')
    f.rect(160, 192 - 6, 66, 6, CU); f.rect(266, 192 - 6, 66, 6, CU)
    poly(f, [(160, 186), (190, 140), (190, 186)], "#CBD5E1", "#94A3B8"); poly(f, [(332, 186), (302, 140), (302, 186)], "#CBD5E1", "#94A3B8")
    f.rect(188, 118, 116, 66, "#E9D8C0", 3, "#B08D64", 1.4)
    for i in range(6):
        f.rect(188 + (0 if i % 2 == 0 else 18), 126 + i * 10, 98, 3, "#475569")
    f.rect(184, 116, 24, 70, SN, 3); f.rect(284, 116, 24, 70, SN, 3)
    f.line([(209, 184), (216, 168), (222, 160), (226, 142), (236, 128)], RED, 3.2); f.line([(283, 184), (276, 170)], RED, 3.2)
    f.a([(60, 156), (60, 202)], "red", 3.4); f.a([(432, 156), (432, 202)], "red", 3.4); f.t(246, 76, "vết nứt chéo, mắt thường khó thấy", 13.5, True, "middle", RED); f.line([(246, 82), (230, 136)], RED, 1.2); f.t(60, 146, "lực bẻ", 13.5, True, "middle", RED); f.t(432, 146, "lực bẻ", 13.5, True, "middle", RED)
    f.para(16, 264, "Nứt ngang qua các lá điện cực sẽ làm hai cực chập nhau. Với tụ ngay trên rail VM thì đó là chập nguồn.", 13.5, 462)
    x = 508
    f.rect(x + 24, 52, 444, 152, "#DCEBE2", 6, "#94A3B8", 1.3); f.line([(x + 110, 46), (x + 110, 210)], RED, 2.4, "8 6"); f.t(x + 116, 224, "đường bẻ tách board", 13, True, "start", RED)
    f.raw(f'<circle cx="{x + 420}" cy="128" r="18" fill="white" stroke="#64748B" stroke-width="2"/>'); f.t(x + 420, 166, "lỗ vít", 13, True, "middle", MUTED)
    def cap(cx, cy, v, ok):
        w, h = (20, 46) if v else (46, 20); f.rect(cx - w / 2, cy - h / 2, w, h, "#B08D64", 2)
        for s in (-1, 1):
            f.rect(cx - w / 2 if v else cx + s * 18 - 5, cy + s * 18 - 5 if v else cy - h / 2, w if v else 10, 10 if v else h, SN)
        f.t(cx, cy + (42 if v else 30), "nên" if ok else "tránh", 13, True, "middle", GRN if ok else RED)
    cap(x + 146, 92, False, False); cap(x + 212, 92, True, True); cap(x + 372, 86, False, False); cap(x + 290, 128, True, True)
    f.para(x + 16, 264, "Đặt trục dài của tụ song song với đường bẻ, và để tụ xa lỗ vít. Tụ cỡ 1210 dễ nứt hơn cỡ 0805.", 13.5, 462)
    f.save("b-bend")


def place():
    f = R(1000, 520); f.rect(0, 0, 1000, 470, "#F3FAF6", 14, "#64748B", 2)
    for x, y in ((22, 22), (978, 22), (22, 448), (978, 448)):
        f.raw(f'<circle cx="{x}" cy="{y}" r="9" fill="white" stroke="#64748B" stroke-width="2"/>')
    def b(x, y, w, h, t, d, c, n=None):
        col, bg = P[c]; f.rect(x, y, w, h, bg, 8, col, 1.8); f.t(x + w / 2, y + 23, t, 14.5, True, "middle", col, w - 10)
        for j, l in enumerate(d.split("\n")):
            f.t(x + w / 2, y + 42 + j * 17, l, 12.8, False, "middle", "#334155", w - 10)
        if n:
            f.raw(f'<circle cx="{x}" cy="{y}" r="12" fill="{ORG}" stroke="white" stroke-width="2"/>'); f.t(x, y + 5, str(n), 13.5, True, "middle", "white")
    b(44, 60, 130, 92, "Ngõ vào", "J1, F1, D1", "red"); b(206, 60, 138, 92, "Chống ngược cực", "Q1, U1, C4", "red"); b(376, 60, 138, 92, "Tụ bulk", "C1, C2\n660 µF", "orange", 1)
    b(546, 44, 224, 128, "Cầu H", "Q2, Q4, Q5, Q6\nvà R14 sát bên dưới\nđồng đổ mảng, nhiều via", "orange", 2); b(820, 60, 138, 92, "Ra motor", "J3", "red")
    for p in (((175, 106), (205, 106)), ((345, 106), (375, 106)), ((515, 106), (545, 106)), ((771, 106), (819, 106))):
        f.a(p, "orange", 5)
    b(546, 210, 224, 92, "Gate driver U7", "dây gate ngắn, C20, C21 sát chân\nSP, SN đi cặp từ R14", "blue", 3); f.a([(658, 209), (658, 174)], "ctrl", 3)
    b(820, 210, 138, 92, "Mạch hãm", "Q3, U5, U6\nJ2 ra R hãm", "purple", 4); f.line([(889, 209), (889, 186), (790, 186), (790, 110)], ORG, 3, "6 5")
    b(44, 210, 218, 92, "Nguồn 12 V, 5 V, 3,3 V", "U2, L1, U3, L2, U4\nvòng đóng cắt thật nhỏ", "green", 5); b(294, 210, 220, 92, "Đo VM, đo nhiệt", "R12, R13 cạnh ngõ ADC\nTH1 kề MOSFET nóng nhất", "green")
    f.line([(30, 330), (970, 330)], "#94A3B8", 1.6, "10 7"); f.t(36, 320, "phía trên: dòng lớn, nhiều nhiễu", 13.5, True, color=MUTED); f.t(36, 350, "phía dưới: tín hiệu, cần yên tĩnh", 13.5, True, color=MUTED)
    b(200, 372, 330, 74, "Header nối STM32", "J4, tụ và điện trở lọc", "cyan", 6); b(580, 372, 220, 74, "Encoder", "J5, U8", "cyan")
    f.a([(450, 371), (560, 304)], "ctrl", 2.4)
    f.t(500, 498, "Đề xuất lập trước khi vẽ, không theo tỉ lệ. Board Rev A đã vẽ xong: xem vị trí thật ở bài 04.3.", 14.5, True, "middle", RED)
    f.save("b-place")


if __name__ == "__main__":
    for g in (flow, stat, sieve, mpn, size, chip, icpkg, layers, qfn, life, levels, chain, stack, heat, copper, reflow, tomb, bend, place):
        print(g.__name__, g() or "")
