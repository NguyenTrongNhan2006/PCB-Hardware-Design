"""Hình của phần 04 (PCB): vẽ từ hình học thật trong docs/report/pcb/board.json và kết quả dòng trong current.json.

Trước đó chạy pcb_extract.py (Python của KiCad) và pcb_current.py. Cần shapely.  Chạy: python3 scripts/draw_report_pcb.py [tên hình ...]
"""
import base64
import json
import sys

from shapely.geometry import box

from board_view import (BRK, F, GND, L1, L2, L3, L4, LS, NET, OUT1, OUT2, PCB, V5, V12, V33, VIN, VINF, VM, Board, area, copper, pad)
from report_kit import INK, LINE, MUTED, P, R

CUR = json.loads((PCB / "current.json").read_text(encoding="utf-8"))
PINK = "#BE185D"
P["pink"] = (PINK, "#FDF0F6")
FIGS = {}


def fig(fn):
    FIGS["p-" + fn.__name__] = fn
    return fn


def vn(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def need(i, oz=1, dt=10, k=.048):
    """Bề rộng (mm) theo IPC-2221."""
    return (i / (k * dt ** .44)) ** (1 / .725) * 6.4516e-4 / (.035 * oz)


def amp(w, oz=1, dt=10, k=.048):
    return k * dt ** .44 * (w * .035 * oz / 6.4516e-4) ** .725


def grey(b, skip=()):
    for r in F:
        if r[0] != "H" and not r.startswith(("NT", "TP")) and r not in skip:
            b.body(r, "#94A3B8", .18, "#64748B", .1)


def legend(f, x, y, items, size=14, gap=18):
    from report_kit import width
    for c, s in items:
        f.rect(x, y - 11, 14, 14, c, 3); f.t(x + 20, y + 1, s, size); x += 20 + width(s, size) + gap
    return x


@fig
def flow():
    f = R(1000, 318)
    it = [("Đưa linh kiện sang", "phím F8", "97 linh kiện theo tên net\ntrong schematic", "blue"), ("Vẽ viền board", "lớp Edge.Cuts", "100 × 70 mm, bốn lỗ M3", "blue"),
          ("Khai lớp và luật", "Board Setup", "4 lớp, 4 nhóm dây,\nkhe nhỏ nhất 0,2 mm", "blue"), ("Đặt linh kiện", "kéo thả, xoay R", "11 khối, tất cả ở mặt trên", "orange"),
          ("Đổ mảng đồng", "zone, phím B", "VM, OUT1, OUT2, GND\ncùng các rail", "orange"), ("Đi dây tín hiệu", "phím X", "481 đoạn dây, 456 via", "orange"),
          ("Soát bằng DRC", "Inspect, DRC", "0 lỗi, 0 dây chưa nối,\nkhớp schematic", "green"), ("Xuất file gia công", "Gerber, drill", "14 file, chưa gửi xưởng", "green")]
    w, g = 229, 28
    for i, (a, k, s, c) in enumerate(it):
        r, q = divmod(i, 4)
        x, y = q * (w + g), 6 + r * 160
        f.card(x, y, w, 128, "", "", c)
        f.raw(f'<circle cx="{x + 24}" cy="{y + 26}" r="13" fill="{P[c][0]}"/>'); f.t(x + 24, y + 31.5, str(i + 1), 15, True, "middle", "white")
        f.t(x + 45, y + 32, a, 16.5, True, color=P[c][0])
        f.t(x + 16, y + 64, k, 14, True, color="#475569"); f.para(x + 16, y + 88, s, 14, w - 24, "#334155", lh=1.35)
        if q < 3:
            f.a([(x + w + 3, y + 64), (x + w + g - 6, y + 64)], "ctrl", 2.6)
    x = 3 * (w + g) + w / 2
    f.a([(x, 138), (x, 150), (w / 2, 150), (w / 2, 160)], "ctrl", 2.6)
    f.save("p-flow")


@fig
def stack():
    f = R(1000, 428)
    ly = [("L1", "F.Cu", "35 µm", 16, "#DC2626", "Linh kiện, VM, OUT1, OUT2, gate nửa cầu OUT1"), ("", "prepreg", "0,2 mm", 34, "#E9E2C8", ""),
          ("L2", "In1.Cu", "17,5 µm", 10, "#64748B", "GND liền: 0 dây, phủ 92,9 % diện tích"), ("", "lõi FR-4", "1,075 mm", 128, "#D9CFA8", ""),
          ("L3", "In2.Cu", "17,5 µm", 10, "#EA580C", "Mảng VM, 5 V, 3,3 V và hai mảng GND: 0 dây"), ("", "prepreg", "0,2 mm", 34, "#E9E2C8", ""),
          ("L4", "B.Cu", "35 µm", 16, "#2563EB", "GND, gate nửa cầu OUT2, dây 12 V, 9 tín hiệu")]
    x0, w, y = 92, 400, 62
    ys = {}
    f.t(x0 + w / 2, 30, "Cắt ngang board", 17, True, "middle"); f.t(740, 30, "Mỗi lớp làm gì", 17, True, "middle")
    f.rect(x0, y - 9, w, 9, "#1F6F50"); f.t(x0 - 12, y - 1, "mask", 12.5, False, "end", MUTED)
    for a, b, t, h, c, s in ly:
        f.rect(x0, y, w, h, c); ys[a or b + str(len(ys))] = y + h / 2
        if a:
            f.t(x0 - 12, y + h / 2 + 6, a, 17, True, "end", c)
            f.raw(f'<path d="M{x0 + w + 4} {y + h / 2} H{x0 + w + 92}" stroke="{c}" stroke-width="1.4" stroke-dasharray="3 3"/>')
            f.t(x0 + w + 12, y + h / 2 - 6, t, 13, True, color=c)
        else:
            f.t(x0 + w / 2 + 92, y + h / 2 + 5, f"{b}, {t}", 13.5, False, "middle", "#6B5E2E")
        y += h
    f.rect(x0, y, w, 9, "#1F6F50")
    for x in (112, 180):  # via xuyên
        f.rect(x, 62, 9, y - 62, "#B45309"); f.rect(x + 9, 62, 12, y - 62, "white"); f.rect(x + 21, 62, 9, y - 62, "#B45309")
    f.t(127, y + 30, "via", 13.5, True, "middle", "#B45309"); f.t(195, y + 30, "via", 13.5, True, "middle", "#B45309")
    yy = {"L1": 52, "L2": 112, "L3": 250, "L4": 310}
    cc = {"L1": "red", "L2": "grey", "L3": "orange", "L4": "blue"}
    for a, b, t, h, c, s in ly:
        if a:
            f.card(590, yy[a], 404, 52, "", "", cc[a], r=7); f.t(604, yy[a] + 33, a, 19, True, color=c); f.para(646, yy[a] + 22 if len(s) > 52 else yy[a] + 32, s, 14, 340, lh=1.3)
    # dòng về
    f.pane(590, 176, 404, 62); f.para(604, 200, "L1 cách L2 chỉ 0,2 mm: dòng về chạy ngay dưới dây, vòng dòng gần như phẳng.", 14, 380, "#334155", lh=1.35)
    f.t(x0 + w / 2, y + 56, "Tổng 1,6 mm. Hình không theo tỉ lệ chiều dày.", 13, False, "middle", MUTED)
    f.para(590, 388, "File KiCad ghi đồng L2, L3 là 17,5 µm (0,5 oz). Khi đặt board phải chọn 1 oz.", 14, 400, "#B91C1C", bold=True, lh=1.35)
    f.save("p-stack")


@fig
def layers():
    f = R(1000, 800)
    k = 4.86
    tl = [("L1: linh kiện và công suất", L1), ("L2: GND liền", L2), ("L3: các mảng nguồn", L3), ("L4: GND và tín hiệu", L4)]
    for i, (s, ly) in enumerate(tl):
        x, y = (i % 2) * 514, 26 + (i // 2) * 376
        f.t(x, y - 6, s, 16.5, True)
        b = Board(f, x, y, k, r=9); b.open(); b.edge("#F8FAFC")
        b.zone(ly)
        if ly in (L1, L4):
            b.tracks(ly, skip=(GND,)); b.pads(ly)
        else:
            b.pads(ly, col=lambda p: NET.get(p["net"], "#E2E8F0"))
        b.vias(col="#FFFFFF" if ly != L1 else "#F8FAFC", op=.9); b.holes(); b.close()
        if ly == L1:
            for a, c, s2, col in ((159, 62.6, "VM", "#7F1D1D"), (192.6, 72, "OUT2", "#1E3A8A"), (192.4, 90.4, "OUT1", "#4C1D95"), (110.5, 70.8, "VIN", "#7C2D12"), (120, 118, "GND", "#334155")):
                b.t(a, c, s2, 13, color=col)
        if ly == L3:
            for a, c, s2, col in ((160, 84, "VM", "#7F1D1D"), (112, 112, "5 V", "#155E75"), (142, 112, "3,3 V", "#14532D"), (118, 84, "GND", "#334155"), (186, 120, "GND", "#334155")):
                b.t(a, c, s2, 15, color=col)
    legend(f, 6, 792, [(NET[VM], "VM"), (NET[VIN], "ngõ vào 24 V"), (NET[OUT1], "OUT1"), (NET[OUT2], "OUT2"), (NET[LS], "nguồn FET dưới"), (NET[BRK], "R hãm"), (NET[V12], "12 V"), (NET[V5], "5 V"), (NET[V33], "3,3 V"), (NET[GND], "GND"), ("#475569", "tín hiệu")], 13.5, 13)
    f.save("p-layers")


@fig
def widths():
    f = R(1000, 262)
    it = [(.2, "SP, SN, tụ bơm", "blue"), (.25, "tín hiệu", "blue"), (.4, "gate", "purple"), (.5, "rail 12 V", "teal"), (1.0, "nhóm Power", "orange"), (need(8.1), "VM, OUT: phải là mảng", "red")]
    x = 20
    k = 34
    f.t(20, 24, "Bề rộng dây, phóng 34 lần so với nhau", 15, True, color=MUTED)
    for w, s, c in it:
        bw = w * k
        cx = x + max(bw, 118) / 2
        f.rect(cx - bw / 2, 42, bw, 104, P[c][0], 2)
        f.t(cx, 172, vn(w, 2 if w in (.25,) else 1) + " mm", 16, True, "middle", P[c][0]); f.t(cx, 194, s, 13.5, False, "middle", "#334155")
        f.t(cx, 220, vn(amp(w), 1) + " A", 17, True, "middle"); x += max(bw, 118) + 32
    f.t(20, 254, "Dòng tính theo IPC-2221, lớp ngoài, đồng 1 oz, nóng thêm 10 °C", 13, False, color=MUTED)
    f.save("p-widths")


BLOCK = [("1", "Ngõ vào 24 V", (100.9, 68.2, 141.8, 82.6), "red"), ("2", "Tụ bulk và TVS", (147.3, 61.2, 179.9, 75.2), "red"), ("3", "Cầu H", (180.2, 68.4, 189.2, 94.6), "orange"),
         ("4", "Gate driver", (154.6, 76.3, 172.7, 87.6), "purple"), ("5", "Buck 5 V", (104.6, 83.2, 125.6, 97.6), "blue"), ("6", "Buck 12 V", (127.2, 83.2, 150.4, 97.6), "blue"),
         ("7", "LDO 3,3 V", (109.4, 99.2, 127.1, 105.4), "blue"), ("8", "So áp, lái hãm", (154.4, 95.2, 170.2, 107.4), "green"), ("9", "Chopper hãm", (170.6, 96.4, 199.2, 108.3), "green"),
         ("10", "Encoder", (110, 110.8, 134.1, 128.2), "cyan"), ("11", "Header MCU", (143.6, 109, 173, 127.8), "cyan")]


@fig
def place():
    f = R(1000, 702)
    b = Board(f, 2, 2, 9.96, r=18); b.open(); b.edge("#FBFCFE")
    b.pads(L1, col="#CBD5E1")
    for n, s, (x0, y0, x1, y1), c in BLOCK:
        f.raw(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx=".9" fill="{P[c][1]}" fill-opacity=".72" stroke="{P[c][0]}" stroke-width=".2"/>')
    grey(b); b.holes("#E2E8F0"); b.close()
    b.flow([(105.7, 73), (118, 73), (136, 72)], "#DC2626", 7); b.flow([(140.2, 71), (149, 65.5), (181, 64.6), (184.5, 69.6)], "#DC2626", 7)
    b.flow([(188, 73), (193.4, 78.4)], "#DC2626", 7)
    b.flow([(173, 81.9), (152, 82.6), (122, 82.6), (106.8, 79.2)], "#475569", 4.5, "9 6")
    b.t(139, 81.6, "GND về qua lớp 2", 14.5, color="#475569")
    lab = {"1": (121, 67.4), "2": (160.85, 62.9), "3": (193.6, 67.6), "4": (160, 89.1), "5": (120.6, 97), "6": (144.6, 97), "7": (118.4, 106.9), "8": (161, 94.4), "9": (186, 109.9), "10": (122, 110.2), "11": (179.9, 118.5)}
    for n, s, _, c in BLOCK:
        b.t(*lab[n], f"{n}. {s}", 16.5, color=P[c][0])
    for r, s, a, c in (("J1", "J1", 103, 79.4), ("J3", "J3", 197.2, 82), ("J2", "J2", 197.2, 104), ("J5", "J5", 118, 127.2), ("J4", "J4", 171.4, 123.4), ("F1", "F1", 119.8, 76.6), ("Q1", "Q1", 137.6, 76), ("C1", "C1", 154.2, 69), ("C2", "C2", 167.5, 69), ("U7", "U7", 167.8, 82.2), ("R14", "R14", 176.6, 82.2),
                       ("Q5", "Q5", 184.6, 72.2), ("Q6", "Q6", 184.6, 78.8), ("Q4", "Q4", 184.6, 85.2), ("Q2", "Q2", 184.6, 91.8), ("Q3", "Q3", 177.6, 101.5), ("L1", "L1", 138.6, 87.4), ("L2", "L2", 116.1, 87.4), ("D3", "D3", 177.1, 66.6)):
        b.t(a, c, s, 13.5, color="#1F2937")
    f.save("p-place")


def heatmap(b, name):
    d = base64.b64encode((PCB / name).read_bytes()).decode()
    b.f.raw(f'<image x="100" y="60" width="100" height="70" preserveAspectRatio="none" href="data:image/png;base64,{d}"/>')


@fig
def path():
    f = R(1000, 702)
    b = Board(f, 2, 2, 9.96, r=18); b.open(); b.edge("#F8FAFC")
    b.zone(L1, GND, "#E8EDF2")
    b.zone(L3, VM, "#FCA5A5", .45, "#DC2626", .12)
    for n in (VIN, VINF, VM, OUT1, OUT2, LS):
        b.zone(L1, n, op=.8)
    b.tracks(L1, (VM,), op=.8); b.pads(L1, col=lambda p: NET.get(p["net"], "#94A3B8") if p["net"] != GND else "#B6C2CC", refs=("J1", "F1", "Q1", "C1", "C2", "Q2", "Q4", "Q5", "Q6", "R14", "J3", "D3", "C21", "C3", "D1"))
    b.vias((VM,), "#FFFFFF", "#991B1B")
    for r in ("J1", "F1", "Q1", "C1", "C2", "Q2", "Q4", "Q5", "Q6", "R14", "J3"):
        b.body(r, "#FFFFFF", .25, "#1F2937", .15)
    b.holes(); b.close()
    b.flow([(105.7, 73), (134.2, 72.3)], "#111827", 5); b.flow([(140, 71), (149, 65.6), (179, 64.2)], "#111827", 5)
    b.flow([(183.2, 67), (179.3, 78), (179.3, 91.5), (181.3, 91.5)], "#111827", 5, "10 6")
    b.flow([(188, 90.6), (192, 88.5), (194, 85.6)], "#111827", 5); b.flow([(193.4, 79), (187.4, 78.4)], "#111827", 5)
    b.flow([(182, 78.4), (180.4, 80.6)], "#111827", 5); b.flow([(173, 82), (152, 87), (118, 84), (106.6, 79.2)], "#475569", 4.5, "9 6")
    for n, a, c in ((1, 105.7, 70.4), (2, 119.8, 69.3), (3, 137.6, 68.3), (4, 160.8, 62.4), (5, 184.6, 94), (6, 197.3, 85), (7, 197.3, 78), (8, 189.3, 76.4), (9, 176.6, 79.2), (10, 130, 87.1)):
        b.mark(a, c, n)
    b.t(168, 92.8, "VM qua lớp 3", 15, color="#B91C1C"); b.t(133, 89.6, "GND về qua lớp 2", 15, color="#475569"); b.t(153, 72.8, "VM", 20, color="#7F1D1D")
    b.t(192.6, 72.6, "OUT2", 15, color="#1E3A8A"); b.t(191.6, 91.4, "OUT1", 15, color="#4C1D95"); b.t(110, 76.4, "ngõ vào", 14, color="#7C2D12")
    f.save("p-path")


@fig
def heat():
    f = R(1000, 756)
    k = 6.2
    b = Board(f, 2, 30, k, r=10); b.open(); b.edge("#FFFFFF"); heatmap(b, "heat_L1.png"); b.holes(); b.close()
    f.t(4, 20, "L1: đồng ngoài 1 oz", 16.5, True)
    for (ref, a, c) in (("J1", 104, 83.2), ("F1", 119.8, 79.2), ("Q1", 137.6, 77), ("Q5", 184.6, 67.2), ("Q6", 184.6, 77.4), ("Q4", 184.6, 84.4), ("Q2", 184.6, 92.4), ("J3", 197.4, 82.4)):
        b.t(a, c, ref, 13)
    for n, a, c in ((1, 180.3, 79.1), (2, 189.1, 90.1), (3, 133.5, 72.5)):
        b.mark(a, c, n, "#111827", 10)
    for i, (s, fn, y) in enumerate((("L2: GND, 1 oz", "heat_L2.png", 30), ("L3: VM, 1 oz", "heat_L3.png", 302))):
        q = Board(f, 640, y, 3.57, r=8); q.open(); q.edge("#FFFFFF"); heatmap(q, fn); q.close(); f.t(642, y - 8, s, 16.5, True)
        if i:
            q.mark(175.3, 90.7, 4, "#111827", 10); q.t(137.6, 68.5, "Q1", 13); q.t(184.6, 89.2, "Q2", 13)
        else:
            q.mark(174.6, 79.4, 5, "#111827", 10); q.t(105.7, 86, "J1", 13); q.t(176.6, 90, "R14", 13)
    # thang màu
    st = [(0, "#E2E8F0"), (20, "#BFDBFE"), (50, "#7DD3C8"), (80, "#FACC15"), (100, "#F97316"), (140, "#DC2626"), (180, "#7F1D1D")]
    f.raw('<defs><linearGradient id="hs">' + "".join(f'<stop offset="{a / 1.8:.1f}%" stop-color="{c}"/>' for a, c in st) + "</linearGradient></defs>")
    f.rect(4, 512, 612, 18, "url(#hs)", 4)
    for a in (0, 50, 100, 150):
        x = 4 + 612 * a / 180; f.raw(f'<path d="M{x:.1f} 530 v7" stroke="{INK}" stroke-width="1.4"/>'); f.t(max(x, 14), 554, f"{a} %", 14, a == 100, "middle")
    f.t(616, 554, "180 %", 14, False, "end"); f.t(4, 492, "Mật độ dòng so với mức nóng thêm 10 °C của IPC-2221", 15, True)
    o = CUR
    rows = [("1", "Cổ giữa Q6 và R14", o["ls6"]["1oz"]["max"][L1]["pct"], "red"), ("2", "Chân source của Q2", o["out1h"]["1oz"]["max"][L1]["pct"], "red"), ("3", "Chân source của Q1", o["vinf"]["1oz"]["max"][L1]["pct"], "orange"),
            ("4", "VM trên L3, từ Q1 tới Q2", o["vm2"]["1oz"]["max"][L3]["pct"], "green"), ("5", "GND cạnh R14", o["gnd"]["1oz"]["max"][L2]["pct"], "green")]
    for i, (n, s, v, c) in enumerate(rows):
        x, y = 4 + (i % 3) * 334, 578 + (i // 3) * 88
        f.card(x, y, 322, 76, "", "", c, r=9); f.raw(f'<circle cx="{x + 24}" cy="{y + 38}" r="13" fill="#111827"/>'); f.t(x + 24, y + 43, n, 14.5, True, "middle", "white")
        f.para(x + 48, y + 33 if len(s) > 25 else y + 43, s, 14.5, 166, lh=1.3); f.t(x + 306, y + 46, f"{v} %", 23, True, "end", P[c][0])
    x, y = 672, 666; f.para(x + 4, y + 22, "Quay thuận ở 8,1 A. Ở dòng định mức 3,9 A, mọi con số còn khoảng 0,37 lần.", 14.5, 312, "#334155", lh=1.35)
    f.save("p-heat")


@fig
def neck():
    f = R(1000, 470)
    b = Board(f, 2, 2, 33, crop=(171.5, 75.3, 190.3, 89.3), r=10); b.open()
    b.zone(L1, GND, "#DDE4EA"); b.zone(L1, LS, "#F59E0B", .75); b.zone(L1, OUT2, "#93C5FD", .6); b.zone(L1, OUT1, "#C4B5FD", .6)
    b.pads(L1, ("Q4", "Q6", "R14"), col=lambda p: {LS: "#B45309", GND: "#64748B", OUT1: "#7C3AED", OUT2: "#2563EB"}.get(p["net"], "#475569")); b.vias((GND,), "#FFFFFF", "#64748B")
    for r in ("Q4", "Q6", "R14"):
        b.body(r, "#FFFFFF", .12, "#1F2937", .08)
    b.close()
    b.flow([(185.6, 78.2), (182, 78.1), (180.3, 79.3), (179.6, 81.2)], "#111827", 5); b.flow([(178.4, 82.4), (175.2, 82.4)], "#111827", 5)
    b.mark(180.3, 79.1, "!", "#B91C1C", 13)
    b.t(185.8, 79.9, "Q6", 20); b.t(185.8, 86.2, "Q4", 20); b.t(177.1, 84.6, "R14", 20); b.t(173.4, 77.2, "GND", 16, color="#475569"); b.t(188.6, 76.8, "OUT2", 15, color="#1E3A8A"); b.t(188.6, 87.6, "OUT1", 15, color="#4C1D95")
    b.dim((182.5, 76.1), (182.5, 79.35), "3,25 mm", (46, -40), "#B45309", 15)
    x = 642
    f.pane(x, 2, 356, 132, "Vì sao cổ này hẹp", "red", 16); f.para(x + 14, 62, "Ba pad source của Q6 chỉ cao 3,25 mm. Cả 8,1 A phải chui qua đó rồi bẻ góc xuống R14.", 15, 330, "#334155")
    f.pane(x, 146, 356, 152, "Có đáng lo không", "orange", 16); f.para(x + 14, 206, f"Điện trở cả đoạn chỉ {vn(CUR['ls6']['1oz']['mOhm'], 2)} mΩ, tỏa {CUR['ls6']['1oz']['mW']} mW. Đoạn hẹp dài vài mm, hai đầu là mảng rộng hút nhiệt. Vẫn phải đo bằng camera nhiệt.", 15, 330, "#334155")
    f.pane(x, 310, 356, 152, "Bản sau sửa gì", "green", 16); f.para(x + 14, 370, "Dời dây SP để nới mép trái mảng LS_SRC, hoặc thêm một mảng LS_SRC trên L4 nối xuống bằng hàng via.", 15, 330, "#334155")
    f.save("p-neck")


def near(r1, n1, r2, n2):
    a, b = pad(r1, n1), pad(r2, n2)
    return (a["x"], a["y"]), (b["x"], b["y"]), ((a["x"] - b["x"]) ** 2 + (a["y"] - b["y"]) ** 2) ** .5


SIG = {"/gate_driver/SP": "#15803D", "/gate_driver/SN": "#0891B2", "/gate_driver/GH1": "#7C3AED", "/gate_driver/GL1": "#7C3AED", "/gate_driver/GH2": "#2563EB", "/gate_driver/GL2": "#2563EB"}


@fig
def u7():
    f = R(1000, 560)
    b = Board(f, 2, 2, 47, crop=(160.4, 75.0, 173.4, 86.8), r=10); b.open()
    b.zone(L1, GND, "#E3E9EE"); b.zone(L1, VM, "#FECACA")
    b.tracks(L1, col="#94A3B8", skip=(GND, VM)); b.tracks(L1, (VM,), "#DC2626")
    pc = {"1": "#DC2626", "2": "#C2410C", "3": "#C2410C", "4": "#C2410C", "5": "#64748B", "16": "#64748B", "25": "#64748B", "7": "#0F766E", "8": "#0F766E", "6": "#15803D", "20": "#15803D", "21": "#15803D", "11": "#15803D", "10": "#15803D", "12": "#15803D",
          "17": "#7C3AED", "18": "#7C3AED", "19": "#7C3AED", "22": "#2563EB", "23": "#2563EB", "24": "#2563EB", "13": "#1D4ED8", "14": "#1D4ED8", "15": "#1D4ED8", "9": "#EA580C"}
    b.pads(L1, ("U7",), col=lambda p: pc.get(p["n"], "#64748B"))
    b.pads(L1, ("C20", "C22", "C23", "C24", "C25", "C26"), col=lambda p: {GND: "#64748B", VM: "#DC2626"}.get(p["net"], "#C2410C"))
    b.vias((GND,), "#FFFFFF", "#94A3B8"); b.vias((VM,), "#FFFFFF", "#B91C1C")
    for r in ("C20", "C22", "C23", "C24", "C25", "C26"):
        b.body(r, "#FFFFFF", .2, "#1F2937", .06)
    b.close()
    off = {"C20": (40, -6), "C22": (-34, -6), "C23": (0, 0), "C24": (0, 22), "C25": (0, 24), "C26": (0, -14)}
    for cc, n, m in (("C20", 1, 1), ("C22", 3, 1), ("C22", 4, 2), ("C23", 2, 1), ("C24", 7, 1), ("C25", 8, 1), ("C26", 6, 1)):
        p, q, d = near("U7", n, cc, m)
        if (cc, n) != ("C22", 4):
            b.dim(p, q, "", size=1, col="#111827", w=2)
    for r, a, c in (("C20", 171.3, 77.2), ("C22", 166.2, 76.3), ("C23", 168.5, 75.8), ("C24", 162, 80), ("C25", 162, 82.3), ("C26", 162, 78)):
        b.t(a, c, r, 15)
    b.t(167.8, 81.7, "U7", 20, color="white", halo=False)
    x, y = 636, 2
    f.pane(x, y, 362, 384, "Tụ nào sát chân nào", "purple", 16)
    rows = [("C20", "VM, 100 nF", near("U7", 1, "C20", 1)[2], "sát nhất có thể"), ("C23", "VCP, 1 µF", near("U7", 2, "C23", 1)[2], "sát nhất có thể"), ("C22", "CPH và CPL, 100 nF", near("U7", 3, "C22", 1)[2], "sát nhất có thể"),
            ("C24", "AVDD, 1 µF", near("U7", 7, "C24", 1)[2], "sát nhất có thể"), ("C25", "DVDD, 1 µF", near("U7", 8, "C25", 1)[2], "sát nhất có thể"), ("C26", "VREF, 100 nF", near("U7", 6, "C26", 1)[2], "")]
    for i, (a, t, d, _) in enumerate(rows):
        yy = y + 72 + i * 53
        f.t(x + 16, yy, a, 16, True, color=P["purple"][0]); f.t(x + 66, yy, t, 15, color="#334155"); f.t(x + 346, yy, f"{vn(d)} mm", 18, True, "end")
        if i < 5:
            f.raw(f'<path d="M{x + 14} {yy + 18} H{x + 348}" stroke="{LINE}" stroke-width="1"/>')
    f.pane(x, 398, 362, 158, "Đo từ tâm pad đến tâm pad", "grey", 16)
    f.para(x + 14, 458, "Pad rộng nửa mm trở lên nên khe thật giữa U7 và tụ còn ngắn hơn. Tụ lớn C21 (10 µF) nằm cách chân VM 10 mm, phục vụ cầu H chứ không phải U7.", 14.5, 336, "#334155")
    f.save("p-u7")


@fig
def gate():
    from board_view import length
    f = R(1000, 720)
    k = 24.2
    b = Board(f, 2, 2, k, crop=(164.8, 66.6, 191.2, 95.2), r=10); b.open()
    b.zone(L1, GND, "#EEF2F5"); b.zone(L1, VM, "#FEE2E2"); b.zone(L1, OUT1, "#EDE9FE"); b.zone(L1, OUT2, "#DBEAFE"); b.zone(L1, LS, "#FDE9C8")
    b.pads(L1, ("Q2", "Q4", "Q5", "Q6", "R14", "U7"), col=lambda p: {VM: "#F3A5A5", OUT1: "#C4B5FD", OUT2: "#93C5FD", LS: "#E3B872"}.get(p["net"], "#A8B3BF"))
    for r in ("Q2", "Q4", "Q5", "Q6", "R14", "U7"):
        b.body(r, "#FFFFFF", .1, "#64748B", .08)
    hs = ("/gate_driver/GH1", "/gate_driver/GL1"); h2 = ("/gate_driver/GH2", "/gate_driver/GL2")
    b.tracks(L1, hs, "#6D28D9"); b.tracks(L1, (OUT1,), "#A78BFA"); b.tracks(L1, h2, "#1D4ED8"); b.tracks(L1, (OUT2,), "#60A5FA")
    b.tracks(L4, h2, "#1D4ED8", dash=".9 .7"); b.tracks(L4, (OUT2,), "#60A5FA", dash=".9 .7")
    b.vias(h2 + (OUT2,), "#FFFFFF", "#1E3A8A")
    for r, n in (("Q2", 4), ("Q4", 4), ("Q5", 4), ("Q6", 4)):
        p = pad(r, n); b.f.raw(f'<circle cx="{p["x"]}" cy="{p["y"]}" r=".95" fill="none" stroke="#111827" stroke-width=".14"/>')
    b.close()
    for r, a, c in (("Q5", 184, 72), ("Q6", 185.4, 78.8), ("Q4", 185.4, 85), ("Q2", 184, 92), ("R14", 176.6, 82.2), ("U7", 167.8, 82.2)):
        b.t(a, c, r, 17)
    for s, a, c, col in (("GH2", 177.3, 77.4, "#1D4ED8"), ("SH2", 178, 79.0, "#3B82F6"), ("GL2", 173.2, 81.3, "#1D4ED8"), ("GL1", 177.6, 86.3, "#6D28D9"), ("SH1", 175.4, 87.3, "#8B5CF6"), ("GH1", 178.6, 89.4, "#6D28D9")):
        b.t(a, c, s, 14.5, color=col)
    x = 660
    f.pane(x, 2, 338, 322, "Chiều dài từ U7 đến MOSFET", "purple", 16)
    for i, (n, q, net, ly) in enumerate((("GH1", "Q2", "/gate_driver/GH1", "L1"), ("GL1", "Q4", "/gate_driver/GL1", "L1"), ("GH2", "Q5", "/gate_driver/GH2", "L1, L4"), ("GL2", "Q6", "/gate_driver/GL2", "L1, L4"))):
        y = 72 + i * 62; v = length(net); c = "#6D28D9" if i < 2 else "#1D4ED8"
        f.t(x + 14, y, f"{n} → {q}", 15, True, color=c); f.t(x + 14, y + 19, ly, 13, color=MUTED)
        f.rect(x + 122, y - 13, v * 5.2, 20, c, 3); f.t(x + 130 + v * 5.2, y + 3, f"{vn(v, 0)} mm", 15, True)
    f.pane(x, 336, 338, 186, "Nét liền và nét đứt", "blue", 16)
    f.para(x + 14, 396, "Nét liền nằm trên L1. Nét đứt nằm trên L4, đi qua hai via mỗi dây. Gate Q5, Q6 bị mảng công suất vây kín trên L1 nên phải chui xuống dưới.", 14.5, 312, "#334155")
    f.pane(x, 534, 338, 160, "Đi thành cặp", "green", 16)
    f.para(x + 14, 594, "GH luôn chạy cạnh SH của nó, vì dòng nạp gate đi ra bằng GH và về bằng SH. Vòng hẹp thì gate ít rung.", 14.5, 312, "#334155")
    f.save("p-gate")


@fig
def kelvin():
    f = R(1000, 500)
    b = Board(f, 2, 2, 41, crop=(168.6, 76.4, 184, 88.5), r=10); b.open()
    b.zone(L1, GND, "#DDE4EA"); b.zone(L1, LS, "#F8C77A")
    b.pads(L1, ("R14", "Q6", "Q4"), col=lambda p: {LS: "#B45309", GND: "#64748B"}.get(p["net"], "#B8C2CC")); b.vias((GND,), "#FFFFFF", "#94A3B8")
    b.pads(L1, ("U7",), col=lambda p: SIG.get(p["net"], "#CBD5E1"))
    b.body("R14", "#111827", .1, "#1F2937", .1)
    b.tracks(L1, ("/gate_driver/SP",), SIG["/gate_driver/SP"], w=.24); b.tracks(L1, ("/gate_driver/SN",), SIG["/gate_driver/SN"], w=.24)
    b.pads(L1, ("NT1", "NT2"), col=lambda p: "#111827"); b.close()
    b.flow([(182.2, 77.6), (180.3, 79.2), (179.6, 82.9)], "#EA580C", 7); b.flow([(178.6, 83.9), (172.4, 83.9)], "#EA580C", 7)
    b.t(176.6, 85.4, "dòng motor 8,1 A", 15.5, color="#C2410C"); b.t(176.6, 82.3, "R14  20 mΩ", 17)
    b.t(175.2, 77.35, "SP", 16, color="#15803D"); b.t(171.3, 82.9, "SN", 16, color="#0E7490"); b.t(169.7, 80.7, "U7", 16)
    b.mark(178.1, 80.55, 1, "#111827", 11); b.mark(175.1, 78.75, 2, "#111827", 11)
    x = 650
    f.pane(x, 2, 348, 150, "1 và 2: hai net tie", "green", 16); f.para(x + 14, 62, "Chỗ duy nhất SP chạm LS_SRC và SN chạm GND. KiCad không cho hai net chạm nhau, nên phải có miếng nối này.", 14.5, 322, "#334155")
    f.pane(x, 164, 348, 150, "Vì sao lấy sát R14", "orange", 16); f.para(x + 14, 224, f"Đồng từ Q6 tới R14 có {vn(CUR['ls6']['1oz']['mOhm'], 2)} mΩ, bằng 1,9 % của 20 mΩ. Lấy tín hiệu ở phía Q6 là đo dư chừng đó.", 14.5, 322, "#334155")
    f.pane(x, 326, 348, 172, "Đi thành cặp", "blue", 16); f.para(x + 14, 386, "Hai dây rộng 0,2 mm đi sát nhau về U7. Nhiễu chạm cả hai như nhau, khuếch đại vi sai trong U7 trừ đi là mất. Dây không mang dòng lớn nên mảnh vẫn đúng.", 14.5, 322, "#334155")
    f.save("p-kelvin")


@fig
def buck():
    f = R(1000, 476)
    b = Board(f, 2, 2, 29, crop=(104.6, 82.9, 124.6, 99.2), r=10); b.open()
    b.zone(L1, GND, "#DDE4EA"); b.zone(L1, VM, "#FCA5A5"); b.zone(L1, V5, "#A5E3EE"); b.zone(L1, "Net-(U3-SW)", "#FDBA74")
    b.tracks(L1, skip=(GND, VM, V5, "Net-(U3-SW)"), col="#94A3B8"); b.tracks(L1, ("Net-(U3-FB)",), "#15803D")
    col = {VM: "#DC2626", GND: "#64748B", V5: "#0891B2", "Net-(U3-SW)": "#EA580C", "Net-(U3-FB)": "#15803D"}
    R_ = ("U3", "L2", "C10", "C12", "C11", "R4", "R5")
    b.pads(L1, R_, col=lambda p: col.get(p["net"], "#94A3B8")); b.vias((GND, VM, V5), "#FFFFFF", "#94A3B8")
    for r in R_:
        b.body(r, "#FFFFFF", .22, "#1F2937", .08)
    b.close()
    b.flow([(112.1, 94.2), (112.1, 91.9), (110.9, 91.5), (109.1, 91.6), (108.6, 93.4), (109.1, 94.2)], "#B91C1C", 5)
    b.flow([(112.2, 89.9), (114, 88.6), (114, 87.4)], "#C2410C", 4)
    for r, a, c in (("C10", 110.6, 95.9), ("L2", 116.1, 86.9), ("C12", 117, 92.1), ("C11", 110.5, 87.35), ("R5", 106.5, 91.1), ("R4", 106.5, 95.1), ("U3", 110.5, 89.1)):
        b.t(a, c, r, 15)
    b.t(113.8, 95.9, "vòng nóng", 15, color="#B91C1C", anchor="start"); b.t(114.9, 90, "SW", 15, color="#C2410C"); b.t(107.2, 90.1, "FB", 15, color="#15803D")
    b.t(121.2, 86.6, "5 V", 17, color="#155E75"); b.t(121.8, 97.4, "GND", 15, color="#475569")
    x = 604
    f.pane(x, 2, 394, 186, "Vòng nóng của buck", "red", 16)
    f.para(x + 14, 62, "Dòng trong vòng C10, chân VIN, chân GND bật tắt theo từng chu kỳ. Vòng càng nhỏ, gai điện áp và nhiễu bức xạ càng ít. Trên board: 2,7 mm từ VIN tới tụ, 3,7 mm từ GND tới tụ.", 14.5, 368, "#334155")
    f.pane(x, 200, 394, 124, "Nút SW nhỏ", "orange", 16); f.para(x + 14, 260, f"Chỉ {vn(area(L1, 'Net-(U3-SW)')[0])} mm² đồng. Nút này nhảy 0 đến 24 V nên rộng quá sẽ thành ăng ten.", 14.5, 368, "#334155")
    f.pane(x, 336, 394, 138, "FB ngắn và ở xa SW", "green", 16); f.para(x + 14, 396, "R4, R5 nằm bên trái, cuộn cảm nằm bên phải. Dây FB dài khoảng 4 mm nên khó bắt nhiễu.", 14.5, 368, "#334155")
    f.save("p-buck")


@fig
def ground():
    f = R(1000, 372)
    k = 4.86
    for i, (s, ok) in enumerate((("L1 trên L2: dây nào cũng có GND bên dưới", True), ("L4 dưới L3: có dây vượt qua khe giữa VM và 3,3 V", False))):
        b = Board(f, i * 514, 26, k, r=9); f.t(i * 514, 18, s, 15, True); b.open(); b.edge("#F8FAFC")
        if ok:
            b.zone(L2, GND, "#DDE4EA"); b.tracks(L1, skip=(GND, VM, V12, V5, V33), col="#1D4ED8")
        else:
            for n, c in ((VM, "#FBD5D5"), (V33, "#CDEBD7"), (V5, "#CBEBF1"), (GND, "#DDE4EA")):
                b.zone(L3, n, c)
            b.tracks(L4, ("/nFAULT", "/SNSOUT", "/VREF", "/ISENSE_SO", V12), "#C2410C", w=.5)
            b.tracks(L4, skip=("/nFAULT", "/SNSOUT", "/VREF", "/ISENSE_SO", V12, GND), col="#1D4ED8", w=.4)
        b.holes(); b.close()
        if not ok:
            b.t(185, 84, "VM", 15, color="#7F1D1D"); b.t(139, 112, "3,3 V", 15, color="#14532D"); b.t(112, 112, "5 V", 15, color="#155E75"); b.t(118, 80, "GND", 15, color="#334155"); b.t(187.5, 121, "GND", 15, color="#334155")
            x0, y0 = b.px(151.6, 95.4); x1, y1 = b.px(166, 102.4)
            f.raw(f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" rx="8" fill="none" stroke="#B91C1C" stroke-width="2.6" stroke-dasharray="7 5"/>')
            b.t(167.5, 100.2, "chỗ vượt khe", 14, color="#B91C1C", anchor="start")
        else:
            b.t(118, 84, "GND liền", 16, color="#475569")
    f.save("p-ground")


@fig
def thermal():
    f = R(1000, 430)
    f.pane(0, 2, 560, 300, "Đồng trên L1 nối vào tab của từng MOSFET", "orange", 16)
    rows = [("Q1", "bus VM", 493), ("Q5", "bus VM", 493), ("Q4", "OUT1", area(L1, OUT1)[0]), ("Q6", "OUT2", area(L1, OUT2)[0]), ("Q3", "R hãm", area(L1, BRK)[0]), ("Q2", "mảng VM riêng", [a for a in area(L1, VM) if 80 < a < 100][0])]
    f.raw(f'<path d="M{190 + 645 * .46:.0f} 52 V284" stroke="#15803D" stroke-width="2" stroke-dasharray="6 5"/>'); f.t(190 + 645 * .46 - 6, 62, "1 in² (645 mm²)", 13, True, "end", "#15803D")
    for i, (r, s, a) in enumerate(rows):
        y = 74 + i * 36
        f.t(16, y + 17, r, 16, True, color=P["orange"][0]); f.t(54, y + 17, s, 14, color="#334155"); f.rect(190, y, a * .46, 24, "#F59E0B" if a > 400 else "#EA580C", 3); f.t(*((190 + a * .46 - 10, y + 17, f"{a:.0f} mm²", 15, True, "end", "white") if a > 400 else (198 + a * .46, y + 17, f"{a:.0f} mm²", 15, True)))
    f.pane(572, 2, 426, 300, "Nhiệt độ mối nối ước tính ở 30 °C", "red", 16)
    px = lambda t: 600 + (t - 30) * 2.05  # noqa: E731
    for t in (30, 75, 125, 175):
        f.raw(f'<path d="M{px(t):.0f} 66 V216" stroke="{LINE if t < 175 else "#B91C1C"}" stroke-width="{1.2 if t < 175 else 2.4}"/>'); f.t(px(t), 236, f"{t}", 14, t == 175, "middle", INK if t < 175 else "#B91C1C")
    f.t(px(175) + 6, 82, "giới hạn", 13, True, color="#B91C1C")
    for i, (s, a, c, col) in enumerate((("3,9 A: 0,55 W", 30 + .55 * 50, 30 + .55 * 125, "#15803D"), ("8,1 A: 1,21 W", 30 + 1.21 * 50, 30 + 1.21 * 125, "#B91C1C"))):
        y = 92 + i * 62; f.t(600, y, s, 15, True, color=col); f.rect(px(a), y + 9, px(c) - px(a), 22, col, 4); f.t((px(a) + px(c)) / 2, y + 25, f"{a:.0f} đến {c:.0f} °C", 13.5, True, "middle", "white")
    f.para(588, 262, "Mép trái: 1 in² đồng 2 oz. Mép phải: pad tối thiểu. Board nằm đâu đó ở giữa.", 14, 396, "#334155", lh=1.35)
    f.pane(0, 314, 998, 112, "Nhiệt đi ra bằng đường nào", "grey", 16)
    it = [("Mối nối", "red"), ("Tab dưới Q", "orange"), ("Mảng đồng L1", "orange"), ("Prepreg 0,2 mm", "grey"), ("Mặt GND L2", "blue"), ("Không khí", "cyan")]
    w = 138
    for i, (s, c) in enumerate(it):
        x = 14 + i * 166; f.rect(x, 364, w, 42, P[c][1], 8, P[c][0], 1.4); f.t(x + w / 2, 390, s, 14.5, True, "middle", P[c][0])
        if i < 5:
            f.a([(x + w + 3, 385), (x + 163, 385)], "ctrl", 2.4)
    f.save("p-thermal")


FIX = [("1", 155, 75.4, "red", "Đồng lớp trong", "KiCad khai 0,5 oz, cần 1 oz"), ("2", 196.6, 66.6, "red", "Đồng sát lỗ H2, H3", "còn 0,25 mm, nên nới ra 1 mm"), ("3", 109.2, 69.2, "red", "J1, J2, J3, F1", "chưa rõ cỡ chân và dòng cho phép"),
       ("4", 180.3, 79.2, "orange", "Cổ Q6 sang R14", "183 % ở 8,1 A"), ("5", 175.5, 88.1, "orange", "Dây gate 0,4 mm", "TI khuyên bắt đầu từ 0,5 mm"), ("6", 190.2, 71.4, "orange", "GH2, GL2 đi L4", "hai via mỗi dây, đo sóng gate"),
       ("7", 184.6, 94.4, "orange", "Đồng quanh MOSFET", "92 đến 149 mm², đo nhiệt"), ("8", 173.8, 70.4, "orange", "C21 xa U7 10 mm", "sát U7 chỉ có C20 100 nF"), ("9", 177.2, 76.2, "blue", "R gate và snubber", "chưa chừa chỗ hàn"), ("10", 136, 118, "blue", "Điểm canh máy dán", "chưa có fiducial")]


@fig
def review():
    f = R(1000, 496)
    b = Board(f, 2, 2, 5.55, r=10); b.open(); b.edge("#FFFFFF"); b.zone(L1, op=.45); b.pads(L1, op=.55); grey(b); b.holes("#E2E8F0"); b.close()
    hx = {"red": "#B91C1C", "orange": "#EA580C", "blue": "#1D4ED8"}
    for n, x, y, c, *_ in FIX:
        b.mark(x, y, n, hx[c], 12)
    b.mark(107, 126.6, "2", hx["red"], 12)
    x = 572
    y = 2
    for c, t, hh in (("red", "Xử lý trước khi đặt board", 3), ("orange", "Chạy được, nhưng phải đo", 5), ("blue", "Để bản sau", 2)):
        f.t(x, y + 15, t, 15.5, True, color=hx[c]); y += 25
        for n, _, _, cc, a, s in FIX:
            if cc == c:
                f.raw(f'<circle cx="{x + 12}" cy="{y + 12}" r="11" fill="{hx[c]}"/>'); f.t(x + 12, y + 16.5, n, 13, True, "middle", "white"); f.t(x + 32, y + 17, a, 14.5, True); f.t(x + 190, y + 17, s, 14, color="#334155"); y += 31
        y += 12
    f.pane(2, 400, 556, 94, "Cách đọc", "grey", 15.5)
    f.para(16, 454, "DRC báo 0 lỗi cho cả mười mục này. DRC chỉ soi khe hở, nối mạng và cỡ lỗ; nó không biết dòng, nhiệt, nhiễu hay cỡ chân linh kiện ngoài đời.", 14.5, 530, "#334155")
    f.save("p-review")


@fig
def fab():
    f = R(1000, 300)
    gr = [("Đồng, 4 file", "F_Cu, In1_Cu, In2_Cu, B_Cu", "Hình mảng đồng và dây của từng lớp", "orange"), ("Mặt nạ hàn, 2 file", "F_Mask, B_Mask", "Chỗ hở sơn để hàn", "green"), ("Kem hàn, 2 file", "F_Paste, B_Paste", "Lỗ của tấm stencil", "purple"),
          ("Chữ in, 2 file", "F_Silkscreen, B_Silkscreen", "Tên linh kiện, nhãn chân", "cyan"), ("Viền và khoan, 3 file", "Edge_Cuts, PTH.drl, NPTH.drl", "Viền 100 × 70 mm, lỗ mạ và không mạ", "blue"), ("Mô tả, 1 file", "job.gbrjob", "Lớp, chiều dày, màu. Dòng finish đang ghi None", "red")]
    for i, (a, n, s, c) in enumerate(gr):
        x, y = (i % 3) * 336, 2 + (i // 3) * 112
        f.card(x, y, 326, 100, "", "", c); f.t(x + 14, y + 28, a, 16, True, color=P[c][0]); f.t(x + 14, y + 52, n, 14, True, color="#334155"); f.t(x + 14, y + 77, s, 13.5, color="#475569")
    f.rect(0, 232, 998, 62, "#F8FAFC", 9, "#CBD5E1"); f.t(16, 258, "Lắp bằng máy cần thêm hai file:", 15, True); f.t(16, 281, "revA_pos.csv (vị trí, góc xoay của 88 linh kiện) và bom.csv (mã mua hàng). Thiếu một trong hai thì xưởng không dán được.", 14.5, color="#334155")
    f.save("p-fab")


def full(name, ly):
    f = R(1000, 704)
    b = Board(f, 2, 2, 9.96, r=18); b.open(); b.edge("#F8FAFC"); b.zone(ly)
    if ly in (L1, L4):
        b.tracks(ly, skip=(GND,)); b.pads(ly)
    else:
        b.pads(ly, col=lambda p: NET.get(p["net"], "#E2E8F0"))
    b.vias(col="#FFFFFF", op=.95); b.holes(); b.close()
    if ly == L1:
        for r in F:
            if r[0] in "QUJLF" or r in ("C1", "C2", "R14", "D1", "D2", "D3"):
                x0, y0, x1, y1 = b.bbox(r); b.t((x0 + x1) / 2, (y0 + y1) / 2 + .5, r, 13)
    if ly == L3:
        for a, c, s, col in ((158, 76, "VM", "#7F1D1D"), (112, 112, "5 V", "#155E75"), (142, 112, "3,3 V", "#14532D"), (118, 80, "GND", "#334155"), (186, 120, "GND", "#334155")):
            b.t(a, c, s, 20, color=col)
    if ly == L4:
        for a, c, s in ((185.4, 75.2, "SH2"), (182.6, 72.4, "GH2"), (176.4, 81, "GL2"), (168, 99.8, "12 V"), (151, 95.6, "nFAULT"), (160.6, 91.5, "SNSOUT"), (146, 119.3, "ENC_B"), (167.4, 87.6, "nSLEEP")):
            b.t(a, c, s, 13.5, color="#1F2937")
    f.save(name)


for _n, _l in (("full1", L1), ("full2", L2), ("full3", L3), ("full4", L4)):
    FIGS["p-" + _n] = lambda n=_n, ly=_l: full("p-" + n, ly)


if __name__ == "__main__":
    for n in sys.argv[1:] or FIGS:
        FIGS[n]()
