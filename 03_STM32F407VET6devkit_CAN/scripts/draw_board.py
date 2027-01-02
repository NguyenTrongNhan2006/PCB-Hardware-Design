"""Hình bố trí và đi dây của báo cáo 03, vẽ từ docs/report/pcb/board.json. Chạy: python3 scripts/draw_board.py"""
import math

from kit import D, F, INK, L1, L2, L3, L4, LINE, MUTED, NET, P, R, V33, V5P, X0, X1, Y0, Y1, Board, pad, side
from measure import route
from shapely.geometry import box

FIGS = []


def fig(fn):
    FIGS.append(fn)
    return fn


def vn(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


# khối chức năng: (tên, màu, danh sách linh kiện)
BLOCKS = [
    ("MCU", "blue", "U1 C1 C2 C3 C5 C6 C9 C10 C11 C12 C13 C14 C35 C41 C42 R1"),
    ("Nguồn", "orange", "J5 F1 D1 U5 U6 U8 C7 C8 C24 C25 C33 C34 R26 R27"),
    ("CAN", "red", "U4 U12 U11 J3 JP1 JP2 R4 R22 C4 C36 C37 C40 R19 R20 J4"),
    ("Thạch anh", "cyan", "Y1 Y2 C19 C20 C38 C39"),
    ("OLED, Flash", "purple", "DS1 U7 U13 C26 C27 C28 C29 C30 C31 C32 C17 R10 R11 R12 R13 R14 R15 R23 R24 R25"),
    ("Cảm biến, RTC", "green", "U2 U3 U14 BT1 C16 C18 C21 R2 R3 R21 R33"),
    ("Biến trở, nút, LED", "teal", "RV1 RV2 R7 R8 C22 C23 SW1 SW2 SW3 R6 R9 D2 D3 D4 D5 D6 D7 R5 R28 R29 R30 R31 R32"),
    ("Nạp, gỡ lỗi", "grey", "U10 U9 Q1 J2 R16 R17 R18 C15")]
COL = {r: c for _, c, rs in BLOCKS for r in rs.split()}
SPECIAL = {"U10": (123.6, 107.7, 153.5, 123.0), "DS1": (130.0, 80.3, 149.2, 106.9)}


def body(ref):
    if ref in SPECIAL:
        return SPECIAL[ref]
    q = [p for ly, ps in F[ref]["g"] if ly.endswith("Fab") for r in ps for p in r[0]]
    return (min(p[0] for p in q), min(p[1] for p in q), max(p[0] for p in q), max(p[1] for p in q)) if q else tuple(F[ref]["crt"])


def draw(b, ref, op=.85, col=None, sw=.12, dash=None, solid=False):
    """Thân linh kiện; gọi giữa open() và close()."""
    x0, y0, x1, y1 = body(ref)
    c = P[col or COL.get(ref, "grey")][0]
    da = f' stroke-dasharray="{dash}"' if dash else ""
    b.f.raw(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}" rx=".25" fill="{P[col or COL.get(ref, "grey")][0 if solid else 1]}" fill-opacity="{op}" stroke="{c}" stroke-width="{sw}"{da}/>')


def mid(ref):
    x0, y0, x1, y1 = body(ref)
    return (x0 + x1) / 2, (y0 + y1) / 2


def thru(ref):
    return side(ref) == "THT"


FRONT = [r for r in F if r in COL and (side(r) == L1 or r in ("SW1", "SW2", "SW3", "J3", "J4", "JP1", "JP2"))]
BACK = [r for r in F if r in COL and (side(r) == L4 or r in ("RV1", "RV2", "J2"))]


def legend(f, x, y, items, size=14, gap=18):
    from report_kit import width
    for c, s in items:
        f.rect(x, y - 11, 14, 14, c, 3); f.t(x + 20, y + 1, s, size, False, color="#334155"); x += 20 + width(s, size) + gap


def dot(b, net, r=.28, col="#EA580C"):
    pass


def trace(b, net, a, c, col, w=4.5, dash2="8 5"):
    """Tô nổi tuyến ngắn nhất a tới c: nét liền trên F.Cu, nét đứt trên In2, chấm trên B.Cu."""
    p = route(net, a, c)["path"]
    seg, cur = [], [p[0]]
    for u, v in zip(p, p[1:]):
        if u[2] == v[2]:
            cur.append(v)
        else:
            if u[:2] != cur[-1][:2]:
                cur.append(u)
            seg.append(cur); cur = [v]
    seg.append(cur)
    for s in seg:
        if len(s) > 1:
            b.flow([q[:2] for q in s], col, w, {L1: None, L3: dash2, L4: "3 4"}[s[0][2]], head=False)
    for s, t in zip(seg, seg[1:]):
        if len(s) > 1 or len(t) > 1:
            x, y = b.px(*t[0][:2]); b.f.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{w * .95:.1f}" fill="white" stroke="{col}" stroke-width="2.4"/>')


@fig
def place():
    f = R(1000, 560)
    lab = {"U1": "U1", "U4": "U4", "U12": "U12", "U13": "U13", "U5": "U5", "J3": "J3", "J4": "J4", "J5": "J5", "JP1": "JP1", "JP2": "JP2", "SW1": "SW1", "SW2": "SW2", "SW3": "SW3",
           "U11": "U11", "U14": "U14", "U7": "U7", "U6": "U6", "U8": "U8", "U9": "U9", "Y1": "Y1", "Y2": "Y2", "BT1": "BT1", "RV1": "RV1", "RV2": "RV2", "F1": "F1", "D1": "D1", "U2": "U2", "U3": "U3", "J2": "J2", "Q1": "Q1"}
    for i, (t, rs, m) in enumerate((("Mặt trước, bỏ OLED và ST-LINK ra", FRONT, False), ("Mặt sau, lật board lại", BACK, True))):
        x = i * 510
        f.t(x, 18, t, 16.5, True)
        b = Board(f, x, 28, 9.8, r=9, mirror=m); b.open(); b.edge("#FBFCFE"); b.pads(L4 if m else L1, col="#CBD5E1")
        for r in rs:
            if r not in SPECIAL:
                draw(b, r)
        if not m:
            for r in SPECIAL:
                draw(b, r, 0, sw=.22, dash=".8 .5")
        b.holes("#E2E8F0"); b.close()
        for r in rs:
            if r in lab:
                b.t(*[v + d for v, d in zip(mid(r), (0, .5))], lab[r], 15 if r in ("U1", "U11", "U14", "BT1") else 12, color=P[COL[r]][0])
        if not m:
            b.t(140, 81.6, "OLED nằm đè lên đây", 12.5, color=P["purple"][0]); b.t(138.6, 116.5, "ST-LINK U10 nằm đè lên đây", 13, color=P["grey"][0])
    legend(f, 0, 544, [(P[c][0], n) for n, c, _ in BLOCKS], 14, 18)
    f.save("b-place")


STEPS = [("Cố định trước", "lỗ vít, cổng USB, header, nút, màn hình", ["J5", "J3", "J4", "JP1", "JP2", "SW1", "SW2", "SW3", "DS1", "U10"], ["J2", "RV1", "RV2", "BT1"]),
         ("Bộ não", "U1 xoay để chân hướng về bạn của nó", ["U1"], []),
         ("Tụ và thạch anh", "tụ nguồn, VCAP, reset, Y1", "C1 C2 C3 C5 C6 C10 C11 C12 C13 C35 C41 C42 R1".split(), "C9 C14 C19 C20 Y1".split()),
         ("Khối CAN", "U4, U12 giữa MCU và J3; U11, Y2 ở mặt sau", "U4 U12 R4 C36".split(), "U11 Y2 C38 C39 R22 C40 R19 R20".split()),
         ("Nguồn", "F1, D1, U5 cạnh USB; U6, U8 cạnh OLED", "U5 C7 C34".split(), "F1 D1 U6 U8 C8 C24 C25 C33 R26 R27".split()),
         ("Phần còn lại", "cảm biến ở góc xa nguồn nóng, R và C cuối cùng", None, None)]


@fig
def steps():
    f = R(1000, 676)
    done_f, done_b = [], []
    for i, (t, s, a, c) in enumerate(STEPS):
        x, y = (i % 3) * 340, (i // 3) * 346
        a = a if a is not None else [r for r in FRONT if r not in done_f]; c = c if c is not None else [r for r in BACK if r not in done_b]
        f.raw(f'<circle cx="{x + 13}" cy="{y + 14}" r="13" fill="{P["red"][0]}"/>'); f.t(x + 13, y + 19.5, str(i + 1), 15, True, "middle", "white"); f.t(x + 34, y + 20, t, 16.5, True); f.para(x, y + 46, s, 13, 312, "#475569", lh=1.3)
        for m, done, new, lx in ((False, done_f, a, x), (True, done_b, c, x + 164)):
            b = Board(f, lx, y + 82, 3.12, r=5, mirror=m); b.open(); b.edge("#FBFCFE")
            for r in done:
                draw(b, r, .5, "grey", .1, ".6 .4" if r in SPECIAL else None) if r not in SPECIAL else draw(b, r, 0, "grey", .25, ".8 .6")
            for r in new:
                draw(b, r, .12 if r in SPECIAL else .8, sw=.3, dash=".9 .6" if r in SPECIAL else None, solid=True)
            b.holes("#E2E8F0"); b.close(); f.t(lx + 78, y + 256, "trước" if not m else "sau", 12.5, False, "middle", MUTED)
            done.extend(r for r in new if r not in done)
        txt = ["Mặt trước đã hết gần nửa chỗ trước khi đặt con chip đầu tiên.", "U1 ở dưới OLED: khuất mắt, nhưng gần OLED, Flash và CAN.", "Tụ nhỏ bám theo chân nguồn; Y1 ở mặt sau, ngay cạnh chân 12, 13.",
               "Đường ra J3 ngắn; phần SPI của Pi đi về J4 ở cạnh dưới.", "Dòng 5 V đi thẳng từ cổng qua cầu chì, diode rồi mới rẽ nhánh.", "Còn chỗ nào trống thì điện trở vào chỗ đó, miễn là gần chân nó phục vụ."][i]
        f.para(x, y + 284, txt, 13.5, 312, "#334155", lh=1.35)
    f.save("b-steps")


@fig
def orient():
    f = R(1000, 520)
    b = Board(f, 0, 0, 10.4, r=9); b.open(); b.edge("#FBFCFE"); b.pads(L1, col="#E2E8F0")
    for r in "D2 D3 D4 D5 D6 D7 U4 U12 U13 SW1 SW2 SW3 J3".split():
        draw(b, r, .85)
    for r in ("Y1", "U7"):
        draw(b, r, .6, dash=".5 .35")
    draw(b, "U1", .95, sw=.25); b.close()
    x0, y0, x1, y1 = body("U1"); cx, cy = mid("U1")
    G = [("trái", "75 … 51", "orange", (x0, cy), (125.6, cy)), ("phải", "25 … 1", "cyan", (x1, cy), (154.4, cy)), ("trên", "50 … 26", "purple", (cx, y0), (cx, 80.6)), ("dưới", "76 … 100", "red", (cx, y1), (cx, 98.9))]
    for _, s, c, a, e in G:
        b.flow([a, e], P[c][0], 5)
    b.t(cx, cy - .4, "U1", 24, color=P["blue"][0]); b.t(cx, cy + 1.3, "xoay 180°", 13.5, color=P["blue"][0])
    for r, dx, dy in (("U4", 0, .4), ("U12", 0, .4), ("U13", 0, .4), ("Y1", 0, .4), ("U7", 0, .4), ("J3", 0, .4), ("SW1", 0, .4), ("SW2", 0, .4), ("SW3", 0, .4)):
        b.t(mid(r)[0] + dx, mid(r)[1] + dy, r, 13, color=P[COL[r]][0])
    b.t(125.6, 101.6, "LED", 13, color=P["teal"][0])
    it = [("Cạnh trái, chân 51 tới 75", "bốn chân LED 59 tới 62, nhìn thẳng ra cột LED ở mép trái", "orange"), ("Cạnh dưới, chân 76 tới 100", "CAN1 81, 82 nhìn xuống U4; I²C 95, 96", "red"), ("Cạnh phải, chân 1 tới 25", "thạch anh 12, 13 cạnh Y1; ADC 15, 16 và nút nhìn về phía biến trở, SW", "cyan"), ("Cạnh trên, chân 26 tới 50", "SPI1 30 tới 36, vòng qua mặt sau tới U7", "purple")]
    for i, (a, s, c) in enumerate(it):
        y = i * 98
        f.card(545, y, 455, 86, "", "", c, r=7); f.t(561, y + 30, a, 16, True, color=P[c][0]); f.para(561, y + 54, s, 14, 424, "#334155", lh=1.35)
    f.para(545, 424, "Xoay chip thử bốn hướng trước khi đi dây. Hướng tốt là hướng mà các sợi ratsnest (dây chỉ nối còn thiếu) ít cắt nhau nhất.", 15, 446, "#334155", lh=1.45)
    f.save("b-orient")


@fig
def stack():
    f = R(1000, 330)
    ly = [("F.Cu", "35 µm", 15, "#DC2626"), ("prepreg", "0,1 mm", 22, "#E9E2C8"), ("In1.Cu", "35 µm", 15, "#64748B"), ("lõi FR-4", "1,24 mm", 150, "#D9CFA8"), ("In2.Cu", "35 µm", 15, "#16A34A"), ("prepreg", "0,1 mm", 22, "#E9E2C8"), ("B.Cu", "35 µm", 15, "#2563EB")]
    y, x0, w = 30, 90, 330
    yy = {}
    for n, t, h, c in ly:
        f.rect(x0, y, w, h, c); yy.setdefault(n, y + h / 2)
        if n.endswith("Cu"):
            f.t(x0 - 10, y + h / 2 + 5, n, 15, True, "end", c); f.t(x0 + w + 8, y + h / 2 + 5, t, 13, False, color=MUTED)
        else:
            f.t(x0 + w / 2 + 60, y + h / 2 + 5, n + " " + t, 13, False, "middle", "#6B5E2E")
        y += h
    for x in (118, 168):
        f.rect(x, 30, 7, y - 30, "#B45309"); f.rect(x + 7, 30, 9, y - 30, "white"); f.rect(x + 16, 30, 7, y - 30, "#B45309")
    f.t(x0 + w / 2, y + 26, "Hình không theo tỉ lệ. Tổng 1,6 mm.", 13, False, "middle", MUTED)
    it = [("F.Cu", "47 linh kiện dán, 1,1 m dây, GND đổ vào chỗ trống", "red"), ("In1.Cu", "chỉ GND, 0 dây: mặt phẳng tham chiếu", "grey"), ("In2.Cu", "3,3 V, hai đảo 5 V, và 1,1 m dây tín hiệu", "green"), ("B.Cu", "56 linh kiện dán, 1,2 m dây, GND đổ vào chỗ trống", "blue")]
    for i, (n, s, c) in enumerate(it):
        yb = 14 + i * 72
        f.card(520, yb, 480, 58, "", "", c, r=7); f.t(534, yb + 36, n, 18, True, color=P[c][0]); f.para(606, yb + 35, s, 14.5, 390)
        f.raw(f'<path d="M478 {yy[n]} L514 {yb + 29}" stroke="{P[c][0]}" stroke-width="1.6" stroke-dasharray="4 4"/>')
    f.save("b-stack")


@fig
def layers():
    f = R(1000, 1062)
    for i, (s, l) in enumerate((("F.Cu: linh kiện trước", L1), ("In1.Cu: GND liền", L2), ("In2.Cu: nguồn và tín hiệu", L3), ("B.Cu: linh kiện sau, nhìn xuyên từ trên", L4))):
        x, y = (i % 2) * 510, 26 + (i // 2) * 524
        f.t(x, y - 8, s, 16.5, True)
        b = Board(f, x, y, 9.8, r=9); b.open(); b.edge("#F8FAFC"); b.zone(l, op=.75 if l != L3 else .45); b.tracks(l); b.pads(l); b.vias(col="#1F2937" if l in (L1, L4) else "#FFFFFF"); b.holes(); b.close()
    legend(f, 0, 1058, [(NET["GND"], "GND"), (NET[V33], "3,3 V"), (NET[V5P], "5 V sau D1"), (NET["/+3V0"], "3,0 V"), (NET["/+3V8"], "3,8 V"), (NET["/PI_3V3"], "3,3 V của Pi"), (NET["/CAN_H"], "CAN_H"), (NET["/CAN_L"], "CAN_L"), ("#7C3AED", "thạch anh"), ("#475569", "tín hiệu khác")], 13, 11)
    f.save("b-layers")


@fig
def under():
    f = R(1000, 380)
    b = Board(f, 0, 0, 12.4, (122.8, 79.5, 154.2, 110.1), r=8); b.open(); b.edge("#FBFCFE"); b.pads(L1, col="#CBD5E1")
    for r in FRONT:
        if r not in SPECIAL:
            draw(b, r, .8)
    draw(b, "DS1", .28, sw=.2, dash=".9 .6"); b.close()
    for r in ("U1", "U4", "U12", "U13"):
        b.t(*mid(r), r, 16, color=P[COL[r]][0])
    b.t(140, 81.6, "mép màn hình OLED", 13, color=P["purple"][0])
    f.pane(400, 0, 600, 380, "Cắt ngang chỗ OLED nằm trên U1", "purple")
    f.rect(430, 250, 540, 26, "#14532D", 3); f.t(700, 268, "PCB 1,6 mm", 13.5, True, "middle", "white")
    f.rect(500, 196, 230, 48, "#22313a", 4); f.t(615, 226, "U1, LQFP-100 cao tối đa 1,6 mm", 13, True, "middle", "white")
    f.raw('<path d="M500 230 h-16 v20 h-14 M730 230 h16 v20 h14" fill="none" stroke="#94A3B8" stroke-width="5"/>')
    f.rect(450, 128, 400, 26, "#312E81", 4); f.t(650, 146, "kính OLED", 13.5, True, "middle", "white")
    f.raw('<path d="M850 141 C 900 141 905 190 905 248" fill="none" stroke="#EA580C" stroke-width="6"/>'); f.t(916, 196, "cáp dẻo", 13.5, True, color="#C2410C"); f.t(916, 214, "FPC", 13.5, True, color="#C2410C")
    f.rect(456, 154, 22, 96, "#FDE68A", 0, "#B45309", 1.2); f.rect(800, 154, 22, 96, "#FDE68A", 0, "#B45309", 1.2); f.t(790, 190, "miếng kê", 13, True, "end", "#92400E")
    f.raw('<path d="M600 156 V194" stroke="#DC2626" stroke-width="2"/>'); f.t(610, 180, "phải có khe", 13, True, color="#DC2626")
    f.para(416, 312, "Kính phải kê cao hơn 1,6 mm, nếu không sẽ tựa lên lưng U1. Hàn và thử xong U1, U4, U12, U13 rồi mới gắn OLED, vì sau đó không với mỏ hàn tới được nữa.", 14.5, 566, "#334155")
    f.save("b-under")


@fig
def c4():
    f = R(1000, 372)
    near = ("R2", "R3", "C36", "U4", "U12", "U5")  # trong vành 3 mm của UM2502 tr. 28, đo mép module tới pad gần nhất
    b = Board(f, 0, 0, 12.4, (122.4, 98.6, 157.6, 128.2), r=8); b.open(); b.edge("#FBFCFE"); b.pads(L1, col="#CBD5E1")
    b.geom(box(123.5, 104.7, 156.5, 125.94), "#FEF3C7", .75, "#D97706", .14, dash=".7 .45")
    draw(b, "U10", .5, sw=.2); b.pads(L1, ["U10"], col="#EAB308")
    for q in near:
        draw(b, q, .85, "orange", .15)
    f.raw('<rect x="125.4" y="110.54" width=".8" height="1.6" rx=".15" fill="#DC2626" stroke="#7F1D1D" stroke-width=".12"/>'); b.close()  # chỗ cũ của C4 ở A56
    b.t(143.4, 117.4, "U10 ST-LINK, nhìn từ trên", 15, color=P["grey"][0]); b.t(129.6, 111.8, "C4 ở A56", 16, color="#DC2626"); b.t(143, 120.4, "khung đứt cam: vành 3 mm ST cấm đặt", 12.5, False, color="#B45309")
    for q in near:
        b.t(mid(q)[0], mid(q)[1] + .35, q, 11.5, color="#9A3412")
    b.dim((126.1, 113.6), (132.9, 113.6), "7 mm tới chân đầu tiên", (28, 20), "#DC2626", 13)
    f.pane(450, 0, 550, 372, "Cắt ngang, phóng to chiều cao", "red")
    f.rect(470, 250, 510, 30, "#14532D", 3); f.t(725, 270, "PCB của board", 13.5, True, "middle", "white")
    f.raw('<g transform="rotate(5 950 246)"><rect x="500" y="186" width="455" height="56" rx="3" fill="#0B3B2A"/></g>'); f.raw('<text x="745" y="204" transform="rotate(5 745 204)" font-size="14" font-weight="700" fill="white" text-anchor="middle" font-family="Inter">module U10, đáy trơn</text>')
    f.rect(520, 208, 46, 42, "#DC2626", 3, "#7F1D1D", 1.4); f.t(543, 234, "C4", 14, True, "middle", "white")
    f.rect(640, 242, 30, 8, "#EAB308"); f.rect(900, 242, 30, 8, "#EAB308")
    f.t(655, 300, "chân bị hở", 13, True, "middle", "#DC2626"); f.raw('<path d="M655 288 V254" stroke="#DC2626" stroke-width="2"/>'); f.t(915, 300, "chân chạm pad", 13, False, "middle", MUTED)
    f.para(466, 330, "Tụ 0603 cao khoảng 0,8 mm. Module nằm phẳng sát board nên không có khe nào cho nó.", 14, 520, "#334155")
    f.t(470, 66, "Góc nghiêng vẽ quá lên cho dễ thấy.", 13, False, color=MUTED)
    f.save("b-c4")


@fig
def c4fix():
    f = R(1000, 400)
    b = Board(f, 0, 0, 46, (147.3, 100.9, 157, 109.6), r=8); b.open(); b.edge("#FBFCFE"); b.zone(L4, op=.5)
    b.tracks(L4, skip=("GND", V33), col="#CBD5E1"); b.pads(L4, col="#CBD5E1"); b.tracks(L1, (V33,), "#FCA5A5", op=.55); b.pads(L1, ["U4"], col=lambda p: {V33: "#DC2626", "GND": "#64748B"}.get(p["net"], "#BFDBFE"), op=.55)
    draw(b, "C15", .5, "grey", .05); draw(b, "C38", .5, "grey", .05)
    b.tracks(L4, ("GND",), "#475569"); b.tracks(L4, (V33,), "#DC2626"); draw(b, "C4", .9, "green", .09); b.pads(L4, ["C4"], col=lambda p: "#DC2626" if p["net"] == V33 else "#475569")
    b.vias(nets=(V33, "GND"), ring="#111827"); b.close()
    b.t(151.87, 105.32, "C4", 20, color="#14532D"); b.t(148.55, 105.65, "C15", 14, color=MUTED); b.t(152.1, 102.95, "C38", 14, color=MUTED)
    b.t(150.6, 101.5, "U4, mặt trước (màu nhạt)", 13.5, color=P["blue"][0]); b.t(151.5, 107.2, "via 3,3 V mới", 14, color="#B91C1C"); b.t(153.6, 103.95, "via GND có sẵn", 14, color="#334155")
    f.pane(470, 0, 530, 192, "Chỗ mới, mặt sau, nhìn xuyên từ trên", "green")
    f.para(486, 62, "C4 nằm ngay dưới chân nguồn của U4. Từ mép pad chân 3 tới tụ khoảng 2 mm đường đồng và một via.\nTrước đó, tụ 100 nF gần U4 nhất cách 5 mm.", 15, 498, "#334155", lh=1.45)
    f.pane(470, 208, 530, 192, "Đã kiểm sau khi dời", "blue")
    for i, t in enumerate(("DRC 0, dây hở 0, lệch schematic 0", "Mô hình 3D: C4 hết va U10, không có va mới", "116 footprint còn lại không đổi vị trí", "Gỡ 5 đoạn dây, thêm 5 đoạn và 1 via")):
        f.raw(f'<circle cx="496" cy="{268 + i * 32}" r="6" fill="#15803D"/>'); f.t(512, 273 + i * 32, t, 15, False, color="#334155")
    f.save("b-c4fix")


@fig
def c40fix():
    f = R(1000, 430)
    pi = "/PI_3V3"
    b = Board(f, 0, 0, 50, (141.6, 98.1, 150.6, 106.7), r=8); b.open(); b.edge("#FBFCFE"); b.zone(L4, op=.5)
    b.tracks(L4, skip=("GND", pi), col="#CBD5E1"); b.pads(L4, col="#CBD5E1"); b.tracks(L1, ("/CAN_H", "/CAN_L"), "#93C5FD", op=.8)
    b.pads(L1, ["U12"], col=lambda p: {pi: "#DC2626", "GND": "#64748B"}.get(p["net"], "#BFDBFE"), op=.6); b.tracks(L3, (pi,), "#F97316", op=.75)
    b.tracks(L4, ("GND",), "#475569"); b.tracks(L1, (pi,), "#DC2626"); b.tracks(L4, (pi,), "#DC2626"); draw(b, "C40", .9, "green", .09); b.pads(L4, ["C40"], col=lambda p: "#DC2626" if p["net"] == pi else "#475569")
    b.vias(nets=(pi, "GND"), ring="#111827"); b.close()
    b.t(146.1, 103.67, "C40", 17, color="#14532D"); b.t(144.07, 99.3, "chân 3", 13, color="#991B1B"); b.t(147.9, 101.7, "dây cam: In2", 14, color="#C2410C"); b.t(144.0, 102.95, "via mới", 14, color="#B91C1C"); b.t(148.9, 104.95, "via GND có sẵn", 13.5, color="#334155"); b.t(143.1, 105.6, "U12, mặt trước", 13.5, color=P["blue"][0])
    f.pane(470, 0, 530, 196, "Đường đồng từ tụ tới chân nguồn U12", "red")
    for i, (n, d, c) in enumerate((("A57", 31.3, "#DC2626"), ("A58", 5.4, "#15803D"))):
        f.t(486, 76 + i * 40, n, 15, True); f.rect(530, 60 + i * 40, d * 11, 22, c, 3); f.t(540 + d * 11, 77 + i * 40, vn(d) + " mm", 15, True, color=c)
    f.para(486, 152, "Ước tính sụt áp mỗi lần đổi bit: khoảng 50 mV xuống 9 mV (1 nH/mm, 33 mA đổi trong 20 ns).", 14, 498, "#334155", lh=1.4)
    f.pane(470, 212, 530, 218, "Đã kiểm sau khi dời", "blue")
    for i, t in enumerate(("DRC 0, ERC 0, dây hở 0, lệch schematic 0", "Mô hình 3D: không có va mới", "Chỉ C37 và C40 đổi chỗ, 115 footprint còn lại giữ nguyên", "Cặp CAN_H, CAN_L không bị đụng tới", "Gỡ 14 đoạn dây và 1 via, thêm 4 đoạn và 1 via")):
        f.raw(f'<circle cx="496" cy="{271 + i * 32}" r="6" fill="#15803D"/>'); f.t(512, 276 + i * 32, t, 15, False, color="#334155")
    f.save("b-c40fix")


@fig
def decap():
    f = R(1000, 478)
    b = Board(f, 0, 0, 24.6, (129.5, 79.9, 155, 99.2), r=8); b.open(); b.edge("#FBFCFE"); b.zone(L1, op=.35)
    for r in ("C1", "C2", "C3", "C5", "C6", "C12", "C13", "C35", "C41", "C42"):
        draw(b, r, .9, "green")
    for r in ("C9", "C14"):
        draw(b, r, .9, "orange", dash=".4 .25")
    b.pads(L1, ["U1"], col=lambda p: {V33: "#DC2626", "GND": "#334155"}.get(p["net"], "#7C3AED" if "VCAP" in p["net"] else "#CBD5E1")); b.pads(L1, ["C1", "C2", "C5", "C6", "C12", "C13", "C35", "C41", "C42"], col="#94A3B8"); b.pads(L4, ["C9", "C14"], col="#FDBA74"); b.close()
    b.t(142.6, 89.6, "U1", 26, color=P["blue"][0]); b.t(142.6, 91.1, "nhìn từ mặt trước", 13, False, color=MUTED)
    best = {100: ("C14", "1,0"), 75: ("C13", "3,7"), 50: ("C12", "5,8"), 28: ("C6", "4,6"), 22: ("C9", "3,5"), 19: ("C9", "4,2"), 11: ("C14", "6,4"), 6: ("C14", "3,9")}
    off = {100: (-22, 4), 75: (4, 22), 50: (30, -10), 28: (-14, 24), 22: (-26, 20), 19: (36, 6), 11: (40, -2), 6: (-46, 2)}
    for n, (r, s) in best.items():
        p = pad("U1", n); q = [q for q in F[r]["pads"] if q["net"] == V33][0]; d = float(s.replace(",", "."))
        b.dim((p["x"], p["y"]), (q["x"], q["y"]), s, off[n], "#15803D" if d < 4.5 else "#C2410C", 13.5)
    for n, r in ((49, "C1"), (73, "C2")):
        p, q = pad("U1", n), [q for q in F[r]["pads"] if q["net"] != "GND"][0]; b.dim((p["x"], p["y"]), (q["x"], q["y"]), "4,4" if n == 49 else "2,3", (0, 24) if n == 49 else (4, 20), "#7C3AED", 13.5)
    for r, dx, dy in (("C1", 0, -1.2), ("C2", -1.1, .2), ("C12", 0, 1.3), ("C42", 0, 1.3), ("C13", 0, 1.3), ("C35", 0, -.8), ("C41", 0, -.8), ("C6", 0, -1.0), ("C5", .2, 1.4)):
        b.t(mid(r)[0] + dx, mid(r)[1] + dy, r, 12.5, color="#14532D")
    for r, dx, dy in (("C9", -.1, 1.5), ("C14", .2, 1.25)):
        b.t(mid(r)[0] + dx, mid(r)[1] + dy, r, 12.5, color="#9A3412")
    x = 640
    f.pane(x, 0, 360, 474, "Chân nguồn và tụ 100 nF gần nhất", "green")
    nm = {6: "VBAT", 11: "VDD", 19: "VDD", 22: "VDDA", 28: "VDD", 50: "VDD", 75: "VDD", 100: "VDD"}
    f.t(x + 16, 62, "Chân", 13, True, color=MUTED); f.t(x + 130, 62, "Tụ", 13, True, color=MUTED); f.t(x + 210, 62, "mm, tâm tới tâm", 13, True, color=MUTED)
    for i, n in enumerate(sorted(best)):
        y = 90 + i * 31; d = float(best[n][1].replace(",", ".")); c = "#15803D" if d < 4.5 else "#C2410C"
        f.t(x + 16, y, f"{n}  {nm[n]}", 15, True); f.t(x + 130, y, best[n][0] + (" sau" if best[n][0] in ("C9", "C14") else ""), 14.5); f.rect(x + 210, y - 13, d * 15, 16, c, 3); f.t(x + 216 + d * 15, y, best[n][1], 14, True, color=c)
    f.para(x + 16, 350, "Đỏ là chân nguồn, xám đậm là GND, tím là VCAP. Viền đứt cam là tụ ở mặt sau.", 13.5, 330, "#334155")
    f.para(x + 16, 404, "Chân 50 và chân 11 xa tụ nhất. Chúng vẫn chạy được nhờ mặt phẳng 3,3 V và GND ở hai lớp trong, nhưng bản sau nên có tụ riêng.", 13.5, 330, "#334155")
    f.save("b-dec")


@fig
def swap():
    f = R(1000, 520)
    b = Board(f, 0, 0, 14.9, (123, 79.4, 158.2, 114.3), r=9); b.open(); b.edge("#FBFCFE"); b.pads(L1, col="#E2E8F0"); b.pads(L4, col="#E2E8F0")
    for r in ("U1", "U2", "U3", "U4", "U9", "U11", "U12", "U13", "U14"):
        draw(b, r, .75, dash=".5 .35" if side(r) == L4 else None)
    for r in ("C4", "C16", "C18", "C21", "C40"):
        draw(b, r, 1, "green", .2)
    for r in ("C37", "C12"):
        draw(b, r, 1, "red", .2)
    b.close()
    for r in ("U1", "U4", "U9", "U11", "U12", "U13", "U14"):
        b.t(mid(r)[0] + (3 if r == "U1" else 0), mid(r)[1] + (5 if r == "U1" else 2.4 if r == "U14" else .5), r, 16, color=P[COL[r]][0])
    hot = lambda r: [(q["x"], q["y"]) for q in F[r]["pads"] if q["net"] != "GND"][0]  # noqa: E731
    for r, u, n, s, o in (("C37", "U11", 18, "11,5", (16, 20)), ("C12", "U14", 2, "7,3", (20, 20))):
        b.dim(hot(r), (pad(u, n)["x"], pad(u, n)["y"]), s + " mm", o, "#DC2626", 14.5); b.t(mid(r)[0], mid(r)[1] + 2.1, r, 13, color="#991B1B")
    b.t(124.1, 104.6, "C18, C16, C21", 13, anchor="start", color="#14532D"); b.t(mid("C4")[0] + 2.4, mid("C4")[1] + .5, "C4", 13, color="#14532D"); b.t(mid("C40")[0], mid("C40")[1] + 2.6, "C40", 13, color="#14532D"); b.t(129.4, 109.4, "U2", 13, color=P["green"][0]); b.t(127.6, 112.4, "U3", 13, color=P["green"][0])
    f.pane(545, 0, 455, 222, "Ba tụ quanh hai cảm biến dùng vài µA", "green"); f.para(561, 62, "BMP280 và TMP102 là hai con ăn ít điện nhất board, vậy mà có tới ba tụ 100 nF đứng cạnh.\nTrên schematic, C16 và C18 được vẽ trong khung MCU DECOUPLING.", 15, 424, "#334155", lh=1.45)
    f.pane(545, 242, 455, 278, "Hai con chip thì tụ vẫn ở xa", "red"); f.para(561, 304, "U11 cách tụ 11,5 mm, U14 cách 7,3 mm. Hai con đứng sát nhau, chỉ hở 0,16 mm giữa hai courtyard, mặt kia lại là U1. Không còn chỗ cho tụ nào.\nU12 và U4 đã có tụ ngay dưới bụng: C40, C4.\nDRC không thấy chuyện này: với nó, mọi tụ cùng net đều như nhau.", 15, 424, "#334155", lh=1.45)
    f.save("b-swap")


@fig
def xtal():
    f = R(1000, 470)
    b = Board(f, 0, 0, 22.6, (142.2, 84.4, 160.4, 105.2), r=8); b.open(); b.edge("#FBFCFE"); b.zone(L4, op=.55)
    xs = ("/HSE_IN", "/HSE_OUT", "/OSC1", "/OSC2")
    b.tracks(L4, skip=xs + ("GND",), col="#94A3B8", op=.8); b.pads(L4, col=lambda p: {"/H": "#7C3AED", "/O": "#0E7490"}[p["net"][:2]] if p["net"] in xs else "#CBD5E1" if p["net"] == "GND" else "#94A3B8")
    for k, c in (("Y1", (151.155, 92.505, 158.345, 97.495)), ("Y2", (153.005, 97.655, 157.995, 104.845))):
        f.raw(f'<rect x="{c[0]}" y="{c[1]}" width="{c[2] - c[0]}" height="{c[3] - c[1]}" fill="none" stroke="#DC2626" stroke-width=".12" stroke-dasharray=".5 .3"/>')
    b.pads(L1, ["U1"], col="#BFDBFE", op=.9); b.tracks(L1, xs, "#DC2626"); b.tracks(L4, ("/HSE_IN", "/HSE_OUT"), "#7C3AED", w=.2); b.tracks(L4, ("/OSC1", "/OSC2"), "#0E7490", w=.2); b.vias(nets=xs, ring="#111827"); b.close()
    b.t(154.75, 95.2, "Y1", 18, color="#5B21B6"); b.t(155.5, 101.4, "Y2", 18, color="#155E75"); b.t(151.8, 88.1, "chân 12, 13", 13, anchor="start", color="#1D4ED8"); b.t(146.9, 85.5, "tới U11", 13, color="#155E75")
    for r, dx, dy in (("C19", 0, 1.7), ("C20", 0, 1.7), ("C38", 0, 1.1), ("C39", -1.6, -.3)):
        b.t(mid(r)[0] + dx, mid(r)[1] + dy, r, 12.5)
    f.pane(450, 0, 550, 470, "Đo trên đường đồng, chưa tính nhánh tới tụ", "cyan")
    rows = [("HSE_IN, chân 12 tới Y1", 11.6, "1 via", "#7C3AED"), ("HSE_OUT, chân 13 tới Y1", 19.5, "1 via", "#7C3AED"), ("OSC1, U11 tới Y2", 26.5, "0 via", "#0E7490"), ("OSC2, U11 tới Y2", 26.2, "2 via", "#0E7490")]
    for i, (a, v, s, c) in enumerate(rows):
        y = 70 + i * 52
        f.t(468, y, a, 14.5, True); f.rect(468, y + 8, v * 13, 15, c, 3); f.t(478 + v * 13, y + 21, f"{vn(v)} mm, {s}", 14, True, color=c)
    f.para(468, 290, "Viền đứt đỏ là vùng cấm quanh Y1 và Y2: luật DRC không cho dây lạ hay via lạ đi qua trên hai lớp ngoài.", 14.5, 516, "#334155")
    f.para(468, 346, "Dây ở mặt sau nhìn lên lớp In2, và chỉ 21 tới 46 % chiều dài có mảng nguồn ngay trên đầu. Bốn dây này dài hơn mức nên có, lại đi song song với nhau. Ở 8 MHz khả năng chạy được là cao, nhưng đây là thứ đầu tiên phải đo khi có board.", 14.5, 516, "#334155")
    f.save("b-xtal")


@fig
def planes():
    f = R(1000, 590)
    for i, (t, l) in enumerate((("In1: GND, không một dây nào", L2), ("In2: 3,3 V bị dây tín hiệu xẻ thành nhiều dải", L3))):
        x = i * 510
        f.t(x, 18, t, 16, True)
        b = Board(f, x, 28, 9.8, r=9); b.open(); b.edge("#FFFFFF"); b.zone(l, op=.95 if i == 0 else .42)
        if i:
            b.tracks(l, skip=(V33,), col=None); b.zone(L3, V5P, op=.5)
        b.vias(nets=("GND",) if i == 0 else (V33,), ring="#1F2937" if i == 0 else "#14532D"); b.pads(l, nets=("GND",) if i == 0 else (V33, V5P)); b.holes(); b.close()
        if i:
            b.t(155, 86, "5 V", 14, color="#991B1B"); b.t(158.6, 125, "5 V", 14, color="#991B1B"); b.t(133, 122, "3,3 V", 15, color="#14532D"); b.t(130.6, 99.8, "PI_3V3", 13, color="#9D174D")
    f.t(0, 550, "Chấm đen: 65 via GND. Đồng phủ 83,7 % diện tích board.", 14.5, True, color="#334155"); f.t(510, 550, "Chấm xanh: 47 via 3,3 V. Mảng này 1104 mm², chưa tới nửa board.", 14.5, True, color="#334155")
    f.t(0, 576, "Dây trên F.Cu được lợi: GND ở ngay dưới, cách 0,1 mm.", 14.5, color="#334155"); f.t(510, 576, "Dây trên B.Cu chịu thiệt: 52 % chiều dài không có mảng nào ngay trên.", 14.5, color="#334155")
    f.save("b-planes")


@fig
def fanout():
    f = R(1000, 470)
    b = Board(f, 0, 0, 26, (132.8, 79.9, 152.6, 98), r=8); b.open(); b.edge("#FBFCFE"); b.zone(L1, op=.35); b.tracks(L1, skip=("GND",)); b.pads(L1, ["U1"], col=lambda p: NET.get(p["net"], "#94A3B8" if p["net"].startswith("unconnected") or not p["net"] else "#1D4ED8")); b.vias(col="#FFFFFF", ring="#1F2937"); b.close()
    b.t(142.6, 89.4, "U1", 24, color=P["blue"][0])
    f.pane(535, 0, 465, 470, "Vì sao dây 0,157 mm, via 0,6 mm", "blue")
    k = 128; x0, y0 = 620, 76
    for i in range(3):
        f.rect(x0 + i * .5 * k - .15 * k, y0, .3 * k, 84, "#1D4ED8", 4)
    f.raw(f'<path d="M{x0} {y0 + 84} V{y0 + 130} M{x0 + k} {y0 + 84} V{y0 + 130}" stroke="#1D4ED8" stroke-width="{.157 * k}"/><path d="M{x0 + .5 * k} {y0 + 84} V{y0 + 180}" stroke="#1D4ED8" stroke-width="{.157 * k}"/>')
    f.raw(f'<circle cx="{x0 + .5 * k}" cy="{y0 + 190}" r="{.3 * k}" fill="#1F2937"/><circle cx="{x0 + .5 * k}" cy="{y0 + 190}" r="{.15 * k}" fill="white"/>')
    f.t(x0 + k + 36, y0 + 30, "chân rộng 0,3 mm,", 14, True); f.t(x0 + k + 36, y0 + 50, "cách nhau 0,5 mm", 14, True); f.t(x0 + k + 36, y0 + 84, "khe giữa hai chân: 0,2 mm", 14); f.t(x0 + k + 36, y0 + 120, "dây 0,157 mm ra thẳng", 14); f.t(x0 + k + 36, y0 + 190, "via 0,6 mm, lỗ 0,3 mm", 14, True)
    f.para(551, 334, "Hai via cạnh nhau cần ít nhất 0,8 mm từ tâm tới tâm, trong khi chân chỉ cách 0,5 mm. Via phải xếp so le thành nhiều hàng, nên khoảng trống dưới bụng U1 thành chỗ xếp via.", 14.5, 434, "#334155")
    f.para(551, 430, "283 via trên 25 cm², hơn 11 via mỗi cm².", 15, 434, "#1D4ED8", bold=True)
    f.save("b-fan")


@fig
def can():
    f = R(1000, 546)
    b = Board(f, 0, 0, 19.6, (141.4, 97.4, 172.6, 122.4), r=8); b.open(); b.edge("#FBFCFE"); b.pads(L1, col="#E2E8F0")
    for r in ("U4", "U12", "J3", "R4", "JP1", "JP2"):
        draw(b, r, .6)
    N = ("/CAN_H", "/CAN_L")
    b.tracks(L4, N, op=.45, w=.34); b.tracks(L1, N, w=.3); b.pads(L1, nets=N); b.vias(nets=N, ring="#111827"); b.close()
    for r, dx, dy in (("U4", 0, .3), ("U12", 0, .3), ("J3", 2.1, 2.6), ("R4", -1.7, 0), ("JP1", 2.3, 0)):
        b.t(mid(r)[0] + dx, mid(r)[1] + dy, r, 16, color=P["red"][0])
    b.t(151.6, 108.1, "CAN_H", 13, color="#A16207"); b.t(152.6, 110.8, "CAN_L", 13, color="#1D4ED8"); b.t(168.3, 106.3, "nhánh tới JP2, R22", 12.5, color="#334155")
    x = 626
    f.pane(x, 0, 374, 304, "Hai dây có bằng nhau không", "orange")
    rows = [("J3 tới U4", 30.5, 29.7), ("J3 tới U12", 18.9, 18.5), ("Cả net", 74.0, 74.9)]
    for i, (a, h, l) in enumerate(rows):
        y = 64 + i * 76
        f.t(x + 16, y, a, 14.5, True); f.rect(x + 16, y + 8, h * 3.2, 13, NET["/CAN_H"], 3); f.t(x + 24 + h * 3.2, y + 20, vn(h), 13.5, True, color="#A16207"); f.rect(x + 16, y + 26, l * 3.2, 13, NET["/CAN_L"], 3); f.t(x + 24 + l * 3.2, y + 38, vn(l) + " mm", 13.5, True, color="#1D4ED8")
    f.t(x + 16, 292, "Lệch chưa tới 1 mm, tương đương 5 ps.", 13.5, False, color="#334155")
    f.pane(x, 318, 374, 226, "Khe và bề rộng", "orange")
    f.rect(x + 40, 372, 60, 16, NET["/CAN_H"], 2); f.rect(x + 175, 372, 60, 16, NET["/CAN_L"], 2); f.rect(x + 24, 414, 320, 10, "#64748B", 2); f.t(x + 70, 364, "0,2", 13.5, True, "middle"); f.t(x + 205, 364, "0,2", 13.5, True, "middle"); f.t(x + 137, 385, "0,25 mm", 13.5, True, "middle"); f.t(x + 344, 406, "GND, cách 0,1 mm", 12.5, False, "end", MUTED)
    f.para(x + 16, 454, "Tính ra khoảng 77 Ω vi sai, không phải 120 Ω của cáp. Dây ngắn 30 mm nên lệch trở kháng ở đây không gây hại.", 14, 344, "#334155")
    f.para(0, 514, "Nét đậm: F.Cu. Nét nhạt: B.Cu. Chấm: via. Cặp dây đổi lớp cùng chỗ với nhau, gần như lần nào cũng đủ cả hai dây.", 14, 600, "#334155")
    f.save("b-can")


@fig
def analog():
    f = R(1000, 520)
    b = Board(f, 0, 0, 10.4, r=9); b.open(); b.edge("#FBFCFE"); b.pads(L1, col="#E2E8F0"); b.pads(L4, col="#E2E8F0")
    for r in ("U1", "RV1", "RV2", "R7", "R8", "C22", "C23"):
        draw(b, r, .8, dash=".5 .35" if side(r) != L1 else None)
    b.close()
    trace(b, "/MAP_ADC", "C23.1", "U1.16", "#DC2626", 4); trace(b, "/IAT_ADC", "C22.1", "U1.15", "#15803D", 4)
    for r, dx, dy in (("U1", 0, .5), ("RV1", 0, 3.4), ("RV2", 0, 3.4), ("C22", 2.4, 1.3), ("C23", 2.3, .3), ("R7", 2.6, .4)):
        b.t(mid(r)[0] + dx, mid(r)[1] + dy, r, 14, color=P["teal"][0] if r != "U1" else P["blue"][0])
    b.t(148.9, 86.9, "15, 16", 12.5, anchor="end", color="#1D4ED8")
    f.pane(545, 0, 455, 182, "Từ tụ lọc tới chân ADC", "red")
    for i, (a, v, s, c) in enumerate((("IAT, C22 tới chân 15", 19.1, "2 via", "#15803D"), ("MAP, C23 tới chân 16", 84.1, "6 via", "#DC2626"))):
        y = 64 + i * 56
        f.t(561, y, a, 14.5, True); f.rect(561, y + 8, v * 3.3, 15, c, 3); f.t(569 + v * 3.3, y + 21, f"{vn(v)} mm, {s}", 14, True, color=c)
    f.para(545, 218, "Hai tụ này cùng một việc, nhưng dây MAP đi vòng nửa board rồi mới về chân 16, dài hơn bốn lần.", 15, 446, "#334155", lh=1.45)
    f.para(545, 300, "Tụ lọc chỉ làm sạch phần dây đứng trước nó. Đoạn 84 mm phía sau vẫn nhặt được nhiễu từ các dây số chạy cạnh. Với biến trở vặn tay thì đọc trung bình là đủ. Với cảm biến thật, bản sau nên dời C23 về sát chân 16.", 15, 446, "#334155", lh=1.45)
    legend(f, 545, 508, [("#334155", "liền: F.Cu"), ("#64748B", "gạch dài: In2"), ("#94A3B8", "chấm: B.Cu")], 13.5, 14)
    f.save("b-adc")


@fig
def power():
    f = R(1000, 520)
    b = Board(f, 0, 0, 10.4, r=9); b.open(); b.edge("#FBFCFE"); b.zone(L3, V33, op=.16); b.zone(L3, V5P, op=.45); b.pads(L1, col="#E2E8F0"); b.pads(L4, col="#E2E8F0")
    for r in ("J5", "F1", "D1", "U5", "U6", "U8", "U7"):
        draw(b, r, .8, dash=".5 .35" if side(r) == L4 else None)
    for l, o in ((L4, .55), (L3, .8), (L1, 1)):
        b.tracks(l, ("/+5V_IN", "Net-(D1-A)", V5P, "/+3V0", "/+3V8"), op=o)
    b.close()
    for r, dx, dy in (("J5", 2.6, 1.2), ("F1", -2.6, 0), ("D1", 0, 3.0), ("U5", -2.4, .4), ("U6", 0, .4), ("U8", 0, .4), ("U7", 0, .4)):
        b.t(mid(r)[0] + dx, mid(r)[1] + dy, r, 14, color=P[COL[r]][0])
    b.t(171.2, 104, "66,6 mm", 14, color="#991B1B")
    it = [("J5 tới F1", "0,5 mm, 10 mm dài", "orange"), ("D1 tới U5", "mảng 5 V trên In2, rất ngắn", "red"), ("D1 tới U6, U8", "dây 0,4 mm men cạnh phải, 67 tới 76 mm", "red"), ("U5 ra 3,3 V", "via xuống mảng lớn trên In2", "green"), ("3,0 V và 3,8 V", "dây 0,4 mm tới OLED, 27 tới 31 mm", "cyan"), ("PI_3V3", "dây 0,4 mm từ J4, tới 80 mm", "red")]
    for i, (a, s, c) in enumerate(it):
        y = 2 + i * 62
        f.card(545, y, 455, 52, "", "", c, r=7); f.t(560, y + 32, a, 15, True, color=P[c][0]); f.t(688, y + 32, s, 14, color="#334155")
    f.para(545, 404, "Dây 0,4 mm đồng 1 oz ở lớp ngoài chịu khoảng 1,2 A khi nóng thêm 10 °C. OLED chỉ dùng vài chục mA nên đường vòng này không đáng lo về nhiệt, chỉ tốn chỗ.", 14.5, 446, "#334155", lh=1.45)
    f.save("b-power")


@fig
def review():
    f = R(1000, 520)
    b = Board(f, 0, 0, 10.4, r=9); b.open(); b.edge("#FBFCFE"); b.zone(L1, op=.35); b.pads(L1, col="#CBD5E1"); b.pads(L4, col="#E2E8F0")
    for r in ("U1", "U11", "U12", "U14", "Y1", "Y2", "J3", "J5", "C23", "U4", "U10"):
        draw(b, r, .7, dash=".5 .35" if side(r) == L4 else None)
    b.close()
    pts = [(140.7, 83.2, "red", "U11, U14 xa tụ nguồn", "tách hai con ra 1,3 mm, đặt tụ vào khe"), (166.9, 90.6, "red", "MAP_ADC vòng 84 mm", "dời C23 về sát chân 16"), (153.6, 91.6, "orange", "Dây thạch anh dài 12 tới 27 mm", "dời Y1, Y2 gần chân hơn"),
           (146.5, 91.6, "orange", "Y2 8 MHz giữ CAN ở 500 kbps", "muốn 1 Mbps: thạch anh 16 MHz"), (161.5, 120.8, "orange", "J5 không có diode TVS trên đường 5 V", "thêm một con TVS 5 V cạnh cổng"), (136, 97.3, "orange", "VDDA thiếu tụ 1 µF", "C17 đang ở cạnh Flash, cách 30 mm"),
           (138, 84, "grey", "U1 bị OLED che", "cần miếng kê, thử trước khi gắn"), (127, 115.3, "grey", "Footprint U10 chưa có courtyard", "vẽ thêm để DRC canh vùng này")]
    f.t(545, 18, "Việc nên làm ở bản sau, theo thứ tự", 16.5, True)
    for i, (x, y, c, a, s) in enumerate(pts):
        b.mark(x, y, i + 1, P[c][0], 14)
        yy = 32 + i * 61
        f.card(545, yy, 455, 54, "", "", c, r=7); f.raw(f'<circle cx="570" cy="{yy + 27}" r="14" fill="{P[c][0]}"/>'); f.t(570, yy + 32.5, str(i + 1), 15.5, True, "middle", "white"); f.t(596, yy + 23, a, 15, True, color=P[c][0]); f.t(596, yy + 43, s, 13.5, color="#334155")
    f.save("b-review")


def full(name, l):
    f = R(1000, 1000)
    b = Board(f, 0, 0, 20, r=0, mirror=False); b.open(); b.edge("#FFFFFF"); b.zone(l, op=.8 if l != L3 else .4); b.tracks(l); b.pads(l); b.vias(col="#1F2937" if l in (L1, L4) else "#FFFFFF"); b.holes(); b.close()
    lab = [r for r in F if r[0] in "UYJ" or r in ("DS1", "D1", "F1", "BT1", "SW1", "SW2", "SW3", "RV1", "RV2", "JP1", "JP2", "Q1")]
    for r in lab:
        if side(r) in (l, "THT") and l in (L1, L4):
            x, y = mid(r) if r not in SPECIAL else ((157.8, 93.6) if r == "DS1" else (138.6, 115.5)); b.t(x, y + .3, r, 17)
    f.save(name)


@fig
def fulls():
    for n, l in (("b-l1", L1), ("b-l2", L2), ("b-l3", L3), ("b-l4", L4)):
        full(n, l)


if __name__ == "__main__":
    for g in FIGS:
        g()
    print(len(FIGS) + 3, "hình board")
