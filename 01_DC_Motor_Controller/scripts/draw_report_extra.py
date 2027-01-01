"""Hình bổ sung cho bản 1.1 của báo cáo (lý thuyết sâu hơn cho phần 01 và 02). Chạy: python3 scripts/draw_report_extra.py

Số motor là cuộn 25 V của Tamagawa (R 1,1 Ω, L 0,9 mH, Ke 0,057), đọc gián tiếp, chưa đo. Mọi đường cong là tính toán.
"""
from math import exp, hypot, log10, pi, sqrt

from report_kit import C, INK, LINE, MUTED, P, R

GRN, GRY, ORG, PUR, BLU, RED, TEA, CYA = "#15803D", "#64748B", "#EA580C", "#4338CA", "#2563EB", "#DC2626", "#0F766E", "#0E7490"
VM, RM, LM, KE, CB = 24, 1.1, .9e-3, .057, 660e-6
OM = lambda n: n * 2 * pi / 60  # rpm -> rad/s
vn = lambda x, d=1: f"{x:.{d}f}".replace(".", ",")


def quad(f, cx, cy, s, ok):
    """Ô bốn góc phần tư thu nhỏ: trục đứng là tốc độ, trục ngang là mô-men."""
    for q, dx, dy in ((1, 2, -s - 2), (2, -s - 2, -s - 2), (3, -s - 2, 2), (4, 2, 2)):
        on = q in ok
        f.rect(cx + dx, cy + dy, s, s, "#BBF7D0" if on else "#F1F5F9", 5, "#15803D" if on else LINE, 1.4)
        f.t(cx + dx + s / 2, cy + dy + s / 2 + 6, str(q), 16, True, "middle", GRN if on else "#94A3B8")
    f.a([(cx, cy + s + 8), (cx, cy - s - 14)], "grey", 1.8); f.a([(cx - s - 8, cy), (cx + s + 14, cy)], "grey", 1.8)
    f.t(cx + 6, cy - s - 12, "ω", 14, True, color=GRY); f.t(cx + s + 20, cy + 5, "T", 14, True, color=GRY)


def topo():
    f = R(1000, 404)
    for i, (t, c) in enumerate((("1 MOSFET + 1 diode", "orange"), ("2 MOSFET: nửa cầu", "blue"), ("4 MOSFET: cầu H", "green"))):
        f.pane(i * 338, 0, 324, 404, t, c)
    # A: chopper
    x = 92
    f.wire([(x, 62), (x, 96)]); f.wire([(x, 156), (x, 198)], w=3.4, color=INK); f.wire([(x, 286), (x, 300)], "gnd"); f.gnd(x, 300)
    f.wire([(x, 76), (x + 62, 76), (x + 62, 100)], w=2.6, color=INK); f.diode(x + 62, 100, 152); f.wire([(x + 62, 152), (x + 62, 176), (x, 176)], w=2.6, color=INK)
    f.t(x - 10, 62, "VM", 15, True, "end", RED); f.motor(x, 126, 28); f.nmos(x, 242, None)
    quad(f, 246, 196, 44, {1})
    f.para(16, 356, "Chỉ quay một chiều. Muốn dừng thì cắt điện rồi chờ motor tự trôi.", 14.5, 294)
    # B: half bridge
    x = 430
    f.wire([(x, 62), (x, 76)]); f.nmos(x, 120, None); f.wire([(x, 164), (x, 198)], w=3.4, color=INK); f.nmos(x, 242, None); f.wire([(x, 286), (x, 300)], "gnd"); f.gnd(x, 300)
    f.t(x - 10, 66, "VM", 15, True, "end", RED); f.wire([(x, 181), (x + 84, 181), (x + 84, 212)], w=3.4, color=INK); f.motor(x + 84, 240, 26); f.wire([(x + 84, 266), (x + 84, 300)], "gnd"); f.gnd(x + 84, 300)
    quad(f, 592, 122, 40, {1, 2})
    f.para(354, 356, "Thêm khóa trên nên hãm được và trả năng lượng về VM, nhưng vẫn chỉ một chiều.", 14.5, 294)
    # C: H bridge
    f.hbridge(672, 62, .6, {1, 4}, "fwd", label=False)
    quad(f, 932, 182, 36, {1, 2, 3, 4})
    f.para(692, 356, "Hai nửa cầu đặt hai đầu motor: đảo được điện áp, đi đủ bốn góc phần tư.", 14.5, 294)
    f.save("x-topo")


def capz():
    f = R(1000, 410)
    f.pane(0, 0, 640, 410, "Trở kháng của ba cỡ tụ theo tần số", "blue")
    ox, oy, w, h = 78, 350, 530, 280
    fx = lambda q: ox + (log10(q) - 3) / 5 * w
    zy = lambda z: oy - (log10(z) + 3) / 6 * h
    for k in range(3, 9):
        f.line([(fx(10 ** k), oy), (fx(10 ** k), oy - h)], "#E2E8F0", 1.2)
        f.t(fx(10 ** k), oy + 19, {3: "1 kHz", 4: "10 kHz", 5: "100 kHz", 6: "1 MHz", 7: "10 MHz", 8: "100 MHz"}[k], 12.5, False, "middle", MUTED)
    for k, s in ((-3, "1 mΩ"), (-2, "10 mΩ"), (-1, "0,1 Ω"), (0, "1 Ω"), (1, "10 Ω"), (2, "100 Ω"), (3, "1 kΩ")):
        f.line([(ox, zy(10 ** k)), (ox + w, zy(10 ** k))], "#E2E8F0", 1.2); f.t(ox - 7, zy(10 ** k) + 4, s, 12.5, False, "end", MUTED)
    for c, esr, esl, col in ((660e-6, .02, 10e-9, ORG), (1e-6, .01, 1.5e-9, BLU), (100e-9, .02, 1e-9, TEA)):
        pts = []
        for i in range(161):
            q = 10 ** (3 + 5 * i / 160); z = hypot(esr, 2 * pi * q * esl - 1 / (2 * pi * q * c)); pts += [(fx(q), zy(z))] if z <= 1000 else []
        f.line(pts, col, 3.6)
    f.line([(fx(2e4), oy), (fx(2e4), oy - h)], RED, 1.8, "7 5"); f.t(fx(2e4) + 7, oy - h + 16, "PWM 20 kHz", 13, True, color=RED)
    f.line([(fx(1.3e6), oy), (fx(1.3e6), oy - h)], PUR, 1.8, "7 5"); f.t(fx(1.3e6) + 7, oy - h + 16, "sườn 268 ns ≈ 1,3 MHz", 13, True, color=PUR)
    f.t(fx(1.2e3), zy(.36), "660 µF", 14.5, True, color=ORG); f.t(fx(4.4e3), zy(8), "1 µF", 14.5, True, color=BLU); f.t(fx(6e4), zy(60), "100 nF", 14.5, True, color=TEA)
    f.t(ox + w, oy + 42, "ESR, ESL là giá trị giả định điển hình, không phải của mã linh kiện thật", 12.5, False, "end", MUTED)
    f.pane(656, 0, 344, 410, "Mỗi cỡ một việc", "grey")
    for i, (a, b, d, c) in enumerate((("660 µF", "C1, C2", "Kho chứa. Cấp dòng giật ở 20 kHz và đón năng lượng hãm.", "orange"),
                                      ("1 µF", "C3", "Cấp dòng trong lúc sườn PWM, khi tụ lớn đã thành cuộn cảm.", "blue"),
                                      ("100 nF", "C16, C20, C27…", "Đặt sát chân IC, lo xung rất ngắn của riêng IC đó.", "teal"))):
        y = 48 + i * 104
        f.rect(670, y, 316, 94, P[c][1], 9); f.t(684, y + 26, a, 17, True, color=P[c][0]); f.t(974, y + 26, b, 13.5, True, "end", P[c][0]); f.para(684, y + 50, d, 14, 292)
    f.para(670, 374, "Đáy mỗi đường là nơi tụ hoạt động tốt nhất. Bên phải đáy, tụ cư xử như một cuộn cảm.", 13.5, 318)
    f.save("x-capz")


def regions():
    f = R(1000, 410)
    f.pane(0, 0, 600, 410, "Họ đặc tuyến và đường đi khi mở khóa (vẽ minh họa)", "purple")
    ox, oy, kx, ky = 70, 340, 19.6, 27
    X = lambda v: ox + v * kx
    Y = lambda i: oy - i * ky
    f.raw(f'<path d="M{ox} {oy} L{X(0)} {Y(9.4)} H{X(3.6)} Q{X(1.9)} {Y(3.2)} {X(0)} {oy}Z" fill="#DCFCE7"/>')
    f.rect(ox, oy - 9, 25 * kx, 9, "#E2E8F0")
    for vgs, isat, s in ((3.0, 2.2, "V_GS = 3,0 V"), (3.3, 4.6, "V_GS = 3,3 V"), (3.6, 7.6, "V_GS = 3,6 V")):
        vk = sqrt(isat) * 1.05; pts = []
        for k in range(0, 101):
            v = 25 * k / 100; i = isat * (2 * v / vk - (v / vk) ** 2) if v < vk else isat * (1 + .004 * (v - vk)); pts.append((X(v), Y(i)))
        f.line(pts, "#94A3B8", 2.4); f.t(X(21), pts[84][1] - 7, s, 13, True, "end", "#64748B")
    f.axes(ox, oy, 510, 270, "", "I_D (A)")
    f.t(X(25.4), oy + 38, "V_DS (V)", 14, True, "end")
    for v in (6, 12, 18):
        f.t(X(v), oy + 19, str(v), 12.5, False, "middle", MUTED)
    f.line([(X(24), Y(0)), (X(24), Y(3.9))], RED, 4.5); f.line([(X(24), Y(3.9)), (X(.15), Y(3.9))], RED, 4.5)
    f.arrow((X(24), Y(0)), (X(24), Y(2.3)), RED, 16); f.arrow((X(24), Y(3.9)), (X(11), Y(3.9)), RED, 16)
    for x, y, n, c in ((X(24), Y(0), "A", GRY), (X(24), Y(3.9), "B", ORG), (X(.15), Y(3.9), "C", GRN)):
        f.raw(f'<circle cx="{x}" cy="{y}" r="13" fill="{c}" stroke="white" stroke-width="2"/>'); f.t(x, y + 5, n, 14, True, "middle", "white")
    f.t(X(12), Y(3.9) + 22, "nóng nhất trên đoạn này", 13.5, True, "middle", RED)
    f.t(ox, 396, "Từ A đến B dòng tăng, từ B đến C áp giảm. P = V_DS × I_D lớn nhất tại B.", 13.5, color=MUTED)
    f.pane(616, 0, 384, 410, "Ba vùng làm việc", "grey")
    for i, (a, b, d, c) in enumerate((("Tắt", "điểm A", "V_GS dưới ngưỡng. Chịu đủ 24 V nhưng không có dòng, gần như không nóng.", "grey"),
                                      ("Bão hòa", "điểm B", "Dòng bị V_GS giữ lại, V_DS còn cao. Vừa áp vừa dòng nên rất nóng. Chỉ được đi ngang qua.", "orange"),
                                      ("Tuyến tính (ohmic)", "điểm C", "V_GS đủ cao, MOSFET như điện trở 2 mΩ. Đây là nơi khóa phải nằm khi bật.", "green"))):
        y = 48 + i * 116
        f.rect(630, y, 356, 106, P[c][1], 9); f.t(644, y + 26, a, 16.5, True, color=P[c][0]); f.t(974, y + 26, b, 13.5, True, "end", P[c][0]); f.para(644, y + 50, d, 14, 330)
    f.save("x-regions")


def loss():
    """Tổn hao chuyển mạch theo SLUA618A, công thức 13-14; t2 từ Qgs-Qg(th), t3 từ Qgd."""
    f = R(1000, 420)
    I, V = 3.9, 24
    t2, t3, t5, t6 = 2.5 / 25e-3, 6.7 / 25e-3, 6.7 / 50e-3, 2.5 / 50e-3  # ns
    tt = t2 + t3 + t5 + t6
    f.pane(0, 0, 560, 420, "Lúc đóng mở: áp và dòng chồng lên nhau", "red")
    ox, kx = 84, .44
    seq = [(0, V, 0), (90, V, 0), (90 + t2, V, I), (90 + t2 + t3, 0, I), (700, 0, I), (700 + t5, V, I), (700 + t5 + t6, V, 0), (1020, V, 0)]
    YV, YI, YP = (lambda v: 180 - v * 4.1), (lambda i: 180 - i * 19), (lambda p: 352 - p * 1.1)
    pp = []
    for (a, v0, i0), (b, v1, i1) in zip(seq, seq[1:]):
        for k in range(21):
            u = k / 20; pp.append((ox + (a + (b - a) * u) * kx, YP((v0 + (v1 - v0) * u) * (i0 + (i1 - i0) * u))))
    f.line(pp + [(pp[-1][0], 352), (pp[0][0], 352)], RED, 0, fill="#FCA5A5", op=.75); f.line(pp, RED, 2.6)
    for y in (180, 352):
        f.raw(f'<path d="M{ox} {y} H{ox + 458}" stroke="#94A3B8" stroke-width="1.5"/>')
    f.line([(ox + a * kx, YV(v)) for a, v, i in seq], PUR, 3.4); f.line([(ox + a * kx, YI(i)) for a, v, i in seq], ORG, 3.4)
    f.t(ox + 4, YV(V) - 8, "V_DS = 24 V", 14, True, color=PUR); f.t(ox + 200, YI(I) - 8, "I_D = 3,9 A", 14, True, color=ORG)
    f.t(ox - 10, 176, "0", 13, False, "end", MUTED); f.t(ox - 8, 262, "P =", 14, True, "end", RED); f.t(ox - 8, 280, "V × I", 14, True, "end", RED)
    f.t(ox + (90 + t2) * kx + 12, YP(93.6) + 8, "đỉnh 94 W", 14, True, color="#B91C1C")
    f.t(ox + (90 + (t2 + t3) / 2) * kx, 376, f"mở {t2 + t3:.0f} ns", 13.5, True, "middle"); f.t(ox + (700 + (t5 + t6) / 2) * kx, 376, f"tắt {t5 + t6:.0f} ns", 13.5, True, "middle")
    f.t(ox + 575 * kx, 340, "đang dẫn: gần 0", 13, False, "middle", GRN)
    f.t(ox + 458, 404, "trục thời gian rút ngắn đoạn đang dẫn", 12.5, False, "end", MUTED)
    f.pane(576, 0, 424, 420, "Mỗi MOSFET băm nóng bao nhiêu (3,9 A)", "orange")
    x0, k = 650, 205
    f.t(x0, 62, "tổn hao chuyển mạch (W)", 13.5, True, color=ORG); f.t(986, 62, "gợn dòng", 13.5, True, "end", BLU)
    for i, fs in enumerate((5, 10, 20, 40)):
        y = 78 + i * 44; p = .5 * V * I * tt * 1e-9 * fs * 1e3; rip = V * .25 / LM / fs / 1e3
        f.t(x0 - 10, y + 21, f"{fs} kHz", 15, fs == 20, "end"); f.rect(x0, y, p * k, 30, "#FB923C" if fs != 20 else "#EA580C", 4)
        f.t(x0 + p * k + 8, y + 21, vn(p, 2), 15, True, color="#9A3412"); f.t(986, y + 21, f"{vn(rip, 2)} A", 15, True, "end", BLU)
    f.raw(f'<path d="M590 262 H986" stroke="{LINE}" stroke-width="1.4"/>')
    y = f.para(590, 288, "Tổn hao dẫn chỉ khoảng 0,03 W. Vậy ở 20 kHz, MOSFET nóng vì đóng mở chứ không phải vì R_DS(on).", 14, 396)
    f.para(590, y + 8, "Tần số cao: dòng mịn hơn nhưng nóng hơn. 20 kHz vừa ra khỏi dải tai nghe, vừa còn mát.", 14, 396)
    f.save("x-loss")
    return .5 * V * I * tt * 1e-9 * 20e3


def torque():
    f = R(1000, 470)
    f.pane(0, 0, 660, 470, "Đường tốc độ theo dòng, cuộn 25 V ở VM 24 V", "green")
    ox, oy, kx, ky = 298, 408, 34.4, .082
    X, Y = (lambda i: ox + i * kx), (lambda n: oy - n * ky)
    f.rect(X(-7.4), 52, 7.4 * kx, oy - 52, "#FFF1E6", op=.9); f.rect(ox, 52, 10 * kx, oy - 52, "#ECFDF3", op=.9)
    f.t(X(-7.2), oy - 12, "HÃM: dòng âm", 14.5, True, color=ORG); f.t(X(9.9), 70, "CHẠY: dòng dương", 14.5, True, "end", GRN)
    rpm = lambda D, i: (D * VM - RM * i) / KE * 60 / 2 / pi
    for D, c in ((1, "#15803D"), (.75, "#22A35A"), (.5, "#6BBF8B"), (.25, "#A7D8BA")):
        a, b = -7.4, 9.9
        b = min(b, D * VM / RM); a = max(a, (D * VM - 4150 * KE * 2 * pi / 60) / RM)
        f.line([(X(a), Y(rpm(D, a))), (X(b), Y(rpm(D, b)))], c, 3.4); f.t(X(3.75 if D == .25 else b) - 2, Y(rpm(D, 2 if D == .25 else b - 1.9)) - 7, f"D = {D * 100:.0f} %", 13.5, True, "end", c)
    for n in (1000, 2000, 3000, 4000):
        f.raw(f'<path d="M{X(-7.4)} {Y(n)} H{X(9.9)}" stroke="#CBD5E1" stroke-width="1" stroke-dasharray="3 5"/>'); f.t(X(-7.4) - 5, Y(n) + 4, str(n), 12.5, False, "end", MUTED)
    f.raw(f'<path d="M{X(-7.4)} {oy} H{X(10)}" stroke="{INK}" stroke-width="1.8"/>'); f.raw(f'<path d="M{ox} {oy} V46" stroke="{INK}" stroke-width="1.8"/>'); f.arrow((ox, oy), (ox, 46), INK, 9)
    f.t(ox + 8, 50, "rpm", 13.5, True)
    for i in (-6, -4, -2, 0, 2, 4, 6, 8):
        f.t(X(i), oy + 18, f"{i}".replace("-", "−"), 12.5, False, "middle", MUTED)
    f.t(X(10), oy + 18, "A", 13.5, True, "end")
    f.line([(X(3.9), oy), (X(3.9), 84)], BLU, 1.8, "7 5"); f.t(X(3.9) + 6, 96, "định mức 3,9 A", 13, True, color=BLU)
    f.t(ox, 452, "mô-men = 0,057 × dòng, nên trục ngang cũng là trục mô-men", 13, False, "middle", MUTED)
    n0 = rpm(1, 3.9); E = KE * OM(n0)
    i75, i50 = (.75 * VM - E) / RM, (.5 * VM - E) / RM
    y = Y(n0)
    f.line([(X(3.9), y), (X(i50), y)], RED, 2.6, "3 5")
    for i, s, c in ((3.9, "1", GRN), (i75, "2", ORG), (i50, "3", RED)):
        f.raw(f'<circle cx="{X(i):.1f}" cy="{y:.1f}" r="12" fill="{c}" stroke="white" stroke-width="2"/>'); f.t(X(i), y + 5, s, 14, True, "middle", "white")
    f.pane(676, 0, 324, 470, "Đọc đồ thị", "grey")
    f.rect(690, 48, 296, 62, "#E9F8EF", 8); f.t(838, 73, "n = (D·VM − R·I) / Ke", 17, True, "middle", GRN); f.t(838, 97, "đường thẳng, D đổi thì tịnh tiến", 13.5, False, "middle")
    for (n, c, s), yy in zip(((1, GRN, f"Chạy đủ tải ở D = 100 %: 3,9 A, khoảng 3300 rpm."), (2, ORG, f"Hạ D xuống 75 % trong tích tắc: tốc độ chưa kịp đổi, dòng nhảy sang {vn(i75)} A. Motor bắt đầu hãm."),
                              (3, RED, f"Hạ thẳng xuống 50 %: dòng thành {vn(i50)} A, hãm rất gắt.")), (146, 206, 302)):
        f.raw(f'<circle cx="704" cy="{yy - 5}" r="12" fill="{c}"/>'); f.t(704, yy, str(n), 14, True, "middle", "white"); f.para(726, yy, s.replace("-", "−"), 14.5, 260)
    f.rect(690, 362, 296, 92, "#FDECEC", 8); f.t(838, 388, "ΔI ≈ ΔD × VM / R", 17, True, "middle", "#B91C1C"); f.para(838, 412, "Mỗi 10 % duty thay đổi đột ngột làm dòng đổi 2,2 A.", 14.5, 276, anchor="middle")
    f.save("x-torque")
    return n0, E, i75, i50


def boost():
    f = R(1000, 444)
    E, I = KE * OM(3000), 3.9
    D = (E - I * RM) / VM
    for k, (t, c, on, fl, s) in enumerate((("EN = 0: tích năng lượng", "blue", {2, 4}, "slowr", "Hai FET dưới nối tắt motor. Chỉ có E đẩy dòng, nên dòng tăng và cuộn cảm tích năng lượng."),
                                           ("EN = 1: đẩy lên VM", "orange", {1, 4}, "regen", "Cuộn cảm không cho dòng dừng. Nó nâng điện áp lên để đẩy dòng qua Q2 vào VM = 24 V."))):
        X = k * 316
        f.pane(X, 0, 302, 444, t, c); f.hbridge(X + 34, 62, .65, on, fl); f.para(X + 16, 356, s, 14.5, 272)
    f.pane(632, 0, 368, 444, "Dòng motor và dòng trả về VM", "grey")
    ox, kx, T = 690, 2.75, 50
    sl = (E - I * RM) / LM * 1e-6
    Ya, Yb = (lambda i: 196 - (i - 3.4) * 110), (lambda i: 352 - i * 19)
    im, ib = [], []
    for n in range(2):
        a = ox + n * T * kx; b = a + (1 - D) * T * kx; c = ox + (n + 1) * T * kx; d = sl * (1 - D) * T / 2
        f.rect(a, 58, b - a, 298, "#DBEAFE", op=.75); f.rect(b, 58, c - b, 298, "#FFEDD5", op=.75)
        im += [(a, Ya(I - d)), (b, Ya(I + d))]; ib += [(a, Yb(0)), (b, Yb(0)), (b, Yb(I + d)), (c, Yb(I - d)), (c, Yb(0))]
        f.t((a + b) / 2, 76, "EN 0", 12.5, True, "middle", BLU); f.t((b + c) / 2, 76, "EN 1", 12.5, True, "middle", ORG)
    im.append((ox + 2 * T * kx, im[0][1]))
    f.line(im, PUR, 3.4); f.line(ib, ORG, 3.4); f.raw(f'<path d="M{ox} 196 H{ox + 2 * T * kx} M{ox} 352 H{ox + 2 * T * kx}" stroke="#94A3B8" stroke-width="1.4"/>')
    f.t(ox - 8, 138, "I motor", 13.5, True, "end", PUR); f.t(ox - 8, 156, "3,9 A", 12.5, False, "end", MUTED); f.t(ox - 8, 300, "I về", 13.5, True, "end", ORG); f.t(ox - 8, 318, "VM", 13.5, True, "end", ORG)
    f.para(646, 384, f"Ở 3000 rpm E ≈ 17,9 V, duty {vn(D * 100, 0)} % giữ dòng hãm 3,9 A. Trung bình có {vn(I * D)} A chảy về VM, tức khoảng {vn(I * D * VM, 0)} W.", 14.5, 344)
    f.save("x-boost")
    return D, I * D * VM


def stops():
    f = R(1000, 444)
    f.pane(0, 0, 1000, 444, "Bốn cách làm motor chậm lại, tính từ 3000 rpm", "orange")
    heads = ((18, "Cách dừng"), (232, "Dòng đỉnh trong motor"), (610, "Năng lượng đi đâu"), (800, "Dùng khi nào"))
    for x, s in heads:
        f.t(x, 60, s, 14, True, color=MUTED)
    rows = (("Thả trôi", "nSLEEP = 0", 0, None, "không có dòng mới, dòng cũ tắt dần", "Ma sát của trục và tải", "Báo lỗi, cần ngắt ngay", "grey"),
            ("Hãm tái sinh", "giảm duty từ từ", 3.9, None, "3,9 A, do firmware chọn", "Về VM: tụ bulk rồi R hãm", "Cách dừng chính", "green"),
            ("Phanh ngắn mạch", "EN = 0", 16.3, None, "16,3 A, giảm theo tốc độ", "Nóng ngay trong cuộn dây", "Giữ trục khi gần dừng", "blue"),
            ("Đảo PH đột ngột", "plugging", 18.3, 38.1, "18 A có cắt dòng, 38 A nếu không", "Cuộn dây, thêm cả năng lượng lấy từ nguồn", "Không dùng", "red"))
    for i, (a, b, v, v2, lab, e, w, c) in enumerate(rows):
        y = 74 + i * 90; col, bg = P[c]
        f.rect(10, y, 980, 82, bg, 9); f.t(24, y + 36, a, 17, True, color=col); f.t(24, y + 58, b, 14, color="#334155")
        k = 9.2
        if v2: f.rect(232, y + 18, v2 * k, 26, "white", 4, col, 1.6)
        f.rect(232, y + 18, max(v * k, 4), 26, col, 4); f.t(232, y + 64, lab, 14, True, color=col)
        f.para(610, y + (36 if len(e) < 26 else 28), e, 14.5, 176); f.para(800, y + 36, w, 14.5, 184, bold=c in ("green", "red"))
    f.save("x-stops")


def vmrise():
    f = R(1000, 384)
    f.pane(0, 0, 640, 384, "VM dâng bao nhiêu khi tụ phải nuốt hết", "red")
    ox, oy, kx, ky = 74, 322, 840, 9.4
    X, Y = (lambda e: ox + e * kx), (lambda v: oy - (v - 20) * ky)
    f.rect(ox, Y(47) - 24, 535, 24, "#FECACA", op=.9); f.rect(ox, Y(27.95), 535, oy - Y(27.95), "#ECFDF3", op=.9)
    for v, s, c in ((47, "47 V: U7 hỏng", RED), (45.4, "45,4 V: D3 kẹp", ORG), (27.95, "27,95 V: mạch hãm bật", GRN)):
        f.line([(ox, Y(v)), (ox + 535, Y(v))], c, 1.8, "7 5"); f.t(*((ox + 8, Y(v) + (16 if v > 45 and v < 46 else -6)) if v > 30 else (ox + 527, Y(v) - 7)), s, 13.5, True, "start" if v > 30 else "end", c)
    f.line([(X(e / 100), Y(sqrt(VM ** 2 + 2 * e / 100 / CB))) for e in range(0, 62)], PUR, 4)
    f.axes(ox, oy, 548, 276, "", ""); f.t(ox + 535, oy + 42, "năng lượng trả về (J)", 13.5, True, "end")
    for e in (0, .1, .2, .3, .4, .5):
        f.t(X(e), oy + 18, vn(e, 1), 12.5, False, "middle", MUTED)
    for v in (24, 30, 36, 42):
        f.t(ox - 8, Y(v) + 4, f"{v} V", 12.5, False, "end", MUTED)
    for e, v, s in ((.0677, 27.95, "0,068 J"), (.49, 45.4, "0,49 J")):
        f.raw(f'<circle cx="{X(e)}" cy="{Y(v)}" r="7" fill="{PUR}" stroke="white" stroke-width="2"/>'); f.t(X(e) + (10 if e < .1 else 4), Y(v) + (20 if e < .1 else 28), s, 14, True, color=PUR)
    f.pane(656, 0, 344, 384, "Ý nghĩa", "grey")
    f.rect(670, 48, 316, 48, "#EEF0FF", 8); f.t(828, 78, "VM = √(24² + 2·E / C)", 17, True, "middle", PUR)
    y = f.para(670, 126, "Động năng của rotor và tải là ½·J·ω². Catalog không đọc được J, nên chưa biết mỗi lần hãm trả về bao nhiêu.", 14.5, 316)
    y = f.para(670, y + 8, "Nhưng đồ thị cho biết sức chứa: tụ 660 µF chỉ nuốt được 0,49 J trước khi D3 phải kẹp.", 14.5, 316)
    f.para(670, y + 8, "Ở 3000 rpm, 0,49 J ứng với J chỉ 1 × 10⁻⁵ kg·m². Gắn thêm bánh đà hay bánh xe là rất dễ vượt.", 14.5, 316)
    f.save("x-vmrise")


# ------------------------------------------------------------------ 01.4
def adc():
    f = R(1000, 430)
    f.pane(0, 0, 640, 430, "Một chu kỳ 50 µs, duty 40 %", "teal")
    ox, k = 104, 10.1
    X = lambda t: ox + t * k
    f.rect(X(0), 52, 20 * k, 330, "#FFEDD5", op=.6)
    lanes = ((96, "PWM EN", BLU), (186, "I motor", ORG), (280, "chân SO", GRN), (366, "ADC", PUR))
    for y, s, c in lanes:
        f.raw(f'<path d="M{X(0)} {y} H{X(51)}" stroke="#CBD5E1" stroke-width="1.4"/>'); f.t(ox - 12, y - 10, s, 14, True, "end", c)
    f.line([(X(0), 96), (X(0), 62), (X(20), 62), (X(20), 96), (X(50), 96), (X(50), 62), (X(51), 62)], BLU, 3)
    f.line([(X(0), 158), (X(20), 132), (X(50), 158), (X(51), 156.7)], ORG, 3.2); f.t(X(36), 128, "dòng vẫn chạy khi EN = 0", 13, False, "middle", ORG)
    pts = [(X(0), 276), (X(.5), 276)] + [(X(.5 + t / 10), 276 - (54 + t / 10 * 1.15) * (1 - exp(-t / 10 / .9))) for t in range(1, 200)]
    pts += [(X(20.5 + t / 10), 276 - 77 * exp(-t / 10 / .9)) for t in range(0, 60)] + [(X(50), 276)]
    f.line(pts, GRN, 3.2); f.t(X(38), 262, "SO về gần 0: không phải dòng motor", 13, False, "middle", "#B91C1C")
    f.rect(X(.5), 212, 4.8 * k, 68, "#FECACA", op=.75); f.t(X(3), 298, "chờ 5,3 µs", 13, True, "middle", "#B91C1C")
    f.line([(X(10), 52), (X(10), 366)], PUR, 2, "6 5"); f.rect(X(10), 340, 1.6 * k, 26, PUR, 2); f.t(X(12.2), 358, "đọc ISENSE_ADC ở giữa khoảng bật", 13.5, True, color=PUR)
    for t in (0, 10, 20, 50):
        f.t(X(t), 402, f"{t}", 12.5, False, "middle", MUTED)
    f.t(X(51), 420, "thời gian (µs)", 12.5, False, "end", MUTED)
    f.pane(656, 0, 344, 430, "Vì sao phải chờ", "grey")
    y = f.para(670, 64, "Từ lúc EN lên 1 đến lúc số đọc đáng tin:", 14.5, 316)
    for a, b in (("trễ truyền của U7", "0,5 µs"), ("khuếch đại ổn định", "1,5 µs"), ("lọc R18, R19, C19 (5τ)", "3,3 µs")):
        f.t(682, y + 4, a, 14.5); f.t(976, y + 4, b, 14.5, True, "end"); y += 25
    f.raw(f'<path d="M682 {y - 10} H976" stroke="{LINE}" stroke-width="1.5"/>'); f.t(682, y + 12, "tổng", 14.5, True); f.t(976, y + 12, "5,3 µs", 15, True, "end", "#B91C1C")
    y = f.para(670, y + 46, "Đọc ở giữa nên khoảng bật phải dài ít nhất 10,6 µs, tức duty từ 21 % trở lên.", 14.5, 316)
    y = f.para(670, y + 8, "Duty thấp hơn thì đọc ở cuối khoảng bật (còn 11 %), hoặc ước lượng dòng từ tốc độ.", 14.5, 316)
    f.para(670, y + 8, "Giữa khoảng bật cũng là lúc dòng bằng đúng trị trung bình, nên một mẫu là đủ.", 14.5, 316)
    f.save("x-adc")


def pistep():
    f = R(1000, 404)
    f.pane(0, 0, 640, 404, "Yêu cầu 3 A: bộ P so với bộ PI", "blue")
    wc = 2 * pi * 1000; Kp, Ki = LM * wc, RM * wc; dt = 1e-6
    ox, oy, kx, ky = 70, 318, 66, 76
    X, Y = (lambda t: ox + t * kx), (lambda i: oy - i * ky)
    f.rect(X(1.5), 52, 6 * kx, oy - 52, "#F1F5F9"); f.t(X(4.5), 72, "motor quay nhanh dần, E tăng từ 0 lên 6 V", 13, False, "middle", MUTED)
    res = {}
    for name, ki, c in (("P", 0, ORG), ("PI", Ki, GRN)):
        i = z = 0; pts = []
        for n in range(8300):
            t = n * dt; E = max(0, min(6, (t - 1.5e-3) * 1000)); e = 3 - i
            z += ki * e * dt; v = Kp * e + z; i += (v - E - RM * i) / LM * dt
            if n % 20 == 0: pts.append((X(t * 1e3), Y(i)))
        f.line(pts, c, 3.8); res[name] = i
    f.line([(X(0), Y(3)), (X(8.3), Y(3))], RED, 1.8, "7 5"); f.t(ox - 8, Y(3) + 5, "3 A", 14, True, "end", RED)
    f.axes(ox, oy, 560, 268, "", ""); f.t(X(2.2), Y(3) + 34, "PI: bám sát và tự kéo về 3 A", 14.5, True, color=GRN); f.t(X(4.4), Y(1.62), f"P: tụt còn {vn(res['P'])} A", 14.5, True, color=ORG)
    for t in range(0, 9):
        f.t(X(t), oy + 18, str(t), 12.5, False, "middle", MUTED)
    for v in (1, 2):
        f.t(ox - 8, Y(v) + 5, f"{v} A", 12.5, False, "end", MUTED)
    f.t(X(8.3), oy + 38, "thời gian (ms)", 13, True, "end"); f.t(ox, 388, "Giải phương trình RL từng bước 1 µs, bỏ qua PWM và trễ lấy mẫu. Chưa đo.", 12.5, False, "start", MUTED)
    f.pane(656, 0, 344, 404, "Chọn Kp và Ki", "grey")
    f.rect(670, 48, 316, 92, "#E8F0FE", 8); f.t(828, 76, "Kp = L × ωc", 18, True, "middle", "#1D4ED8"); f.t(828, 102, "Ki = R × ωc", 18, True, "middle", "#1D4ED8"); f.t(828, 127, "ωc = 2π × tần số cắt mong muốn", 13.5, False, "middle")
    y = f.para(670, 170, f"Cắt ở 1 kHz: Kp = {vn(Kp)} V/A, Ki ≈ {round(Ki, -2):.0f} V/(A·s). Dòng đạt 63 % sau 0,16 ms.", 14.5, 316)
    y = f.para(670, y + 8, "P phản ứng ngay theo sai số hiện tại. I cộng dồn sai số cũ cho đến khi hết sai số.", 14.5, 316)
    f.para(670, y + 8, "Nếu chỉ có P, phải luôn còn sai số thì mới có điện áp ra. Vì vậy dòng không bao giờ tới 3 A.", 14.5, 316)
    f.save("x-pistep")
    return Kp, Ki, res


def speedres():
    f = R(1000, 400)
    f.pane(0, 0, 640, 400, "Sai số do đếm rời rạc, encoder 1000 C/T", "purple")
    ox, oy, w, h = 82, 334, 530, 262
    X, Y = (lambda n: ox + (log10(n) - 1) / (log10(4000) - 1) * w), (lambda e: oy - (log10(e) + 2) / 4 * h)
    for n in (10, 30, 100, 300, 1000, 3000):
        f.line([(X(n), oy), (X(n), oy - h)], "#E2E8F0", 1.2); f.t(X(n), oy + 18, str(n), 12.5, False, "middle", MUTED)
    for e, s in ((.01, "0,01 %"), (.1, "0,1 %"), (1, "1 %"), (10, "10 %"), (100, "100 %")):
        f.line([(ox, Y(e)), (ox + w, Y(e))], "#E2E8F0", 1.2); f.t(ox - 7, Y(e) + 4, s, 12.5, False, "end", MUTED)
    em = lambda n: 1500 / n; et = lambda n: n * 1000 / 60 * 1e-6 * 100
    m = [10 * (400 ** (i / 80)) for i in range(81)]
    f.line([(X(n), Y(em(n))) for n in m if em(n) <= 100], ORG, 4); f.line([(X(n), Y(et(n))) for n in m], BLU, 4)
    f.t(X(95), Y(28), "Đếm xung trong 1 ms", 14.5, True, color=ORG); f.t(X(40), Y(.022), "Đo thời gian một chu kỳ A", 14.5, True, color=BLU)
    x = X(949); f.line([(x, oy), (x, oy - h)], GRN, 2, "7 5"); f.t(x - 8, oy - h + 16, "giao nhau ≈ 950 rpm", 13.5, True, "end", GRN)
    f.t(ox + w, oy + 42, "tốc độ (rpm)", 13.5, True, "end"); f.t(ox, oy + 42, "sai số tối đa của một số đếm", 12.5, False, "start", MUTED)
    f.pane(656, 0, 344, 400, "Hai cách đo bổ sung cho nhau", "grey")
    for i, (a, b, d, c) in enumerate((("Đếm xung", "hợp tốc độ cao", "Ở 3000 rpm có 200 số đếm mỗi ms, sai 0,5 %. Ở 60 rpm chỉ có 4, lệch một là sai 25 %.", "orange"),
                                      ("Đo thời gian", "hợp tốc độ thấp", "Dùng timer 1 µs đo một chu kỳ kênh A. Ở 60 rpm chu kỳ dài 1000 µs, sai 0,1 %.", "blue"))):
        y = 48 + i * 124
        f.rect(670, y, 316, 114, P[c][1], 9); f.t(684, y + 27, a, 16.5, True, color=P[c][0]); f.t(974, y + 27, b, 13.5, True, "end", P[c][0]); f.para(684, y + 52, d, 14.5, 292)
    f.para(670, 318, "Cách dễ làm trước: đếm trong 10 ms rồi lọc. Sai số giảm mười lần, đổi lại vòng tốc độ chậm hơn.", 14.5, 316)
    f.save("x-speedres")


def protect():
    f = R(1000, 356)
    f.pane(0, 0, 1000, 356, "Thước đo dòng điện: ai canh ở mức nào", "red")
    ox, w, y = 40, 920, 196
    X = lambda i: ox + (log10(i)) / log10(600) * w
    for a, b, bg, c, s in ((1, 3.9, "#DCFCE7", GRN, "vùng làm việc"), (3.9, 8.1, "#DBEAFE", BLU, "VREF cắt dòng"), (8.1, 40, "#FECACA", "#B91C1C", "khi phanh: không ai canh"), (40, 600, "#FFEDD5", ORG, "ngắt khẩn cấp: nFAULT")):
        f.rect(X(a), y - 22, X(b) - X(a), 44, bg, 0, c, 1.4); f.t((X(a) + X(b)) / 2, y + 6, s, 13.5, True, "middle", c, X(b) - X(a) - 8)
    marks = ((3.9, "3,9 A", "định mức", 1, GRN), (5, "5 A", "VREF 2,05 V", 0, BLU), (8.1, "8,1 A", "VREF 3,3 V", 1, BLU), (16.3, "16 A", "EN = 0 ở 3000 rpm", 0, RED), (18.3, "18 A", "đảo PH", 1, RED),
             (21.8, "21,8 A", "motor kẹt, không cắt", 0, GRY), (40, "40–50 A", "áp trên R14 vượt 0,8–1 V", 1, ORG), (364, "364–455 A", "V_DS một FET vượt 0,8–1 V", 0, ORG))
    for i, a, b, up, c in marks:
        x = X(i); k = {16.3: -50, 21.8: 56, 18.3: 0}.get(i, 0)
        if up: f.line([(x, y - 22), (x, y - 62)], c, 2); f.t(x + k, y - 90, a, 15.5, True, "middle", c); f.t(x + k, y - 71, b, 13, False, "middle", "#334155")
        else: f.line([(x, y + 22), (x, y + 46), (x + k, y + 56)], c, 2); f.t(x + k, y + 76, a, 15.5, True, "middle", c); f.t(x + k, y + 95, b, 13, False, "middle", "#334155")
    for i in (1, 10, 100):
        f.raw(f'<path d="M{X(i)} {y + 104} v8" stroke="{MUTED}" stroke-width="1.6"/>'); f.t(X(i), y + 127, f"{i} A", 12.5, False, "middle", MUTED)
    f.raw(f'<path d="M{ox} {y + 104} H{ox + w}" stroke="{MUTED}" stroke-width="1.4"/>'); f.t(ox + w, y + 146, "thang logarit", 12.5, False, "end", MUTED)
    f.save("x-protect")


# ------------------------------------------------------------------ 02.1, 02.2
def drawflow():
    f = R(1000, 300)
    st = (("1", "Đọc datasheet", "chức năng từng chân,\ngiới hạn tuyệt đối", "LMR51610, tr. 5", "purple"), ("2", "Chép mạch mẫu", "hình Typical\nApplication", "Hình 8-1, tr. 17", "purple"), ("3", "Tính lại giá trị", "theo nguồn và tải\ncủa board mình", "120k/23,2k: 4,94 V", "blue"),
          ("4", "Vẽ và đặt tên", "tụ cạnh chân IC,\nnet có nghĩa", "+5V, GND", "teal"), ("5", "Chạy ERC", "sửa hết lỗi, hiểu\ntừng cảnh báo", "0 lỗi", "teal"), ("6", "Soi từng chân", "so bản vẽ với\ndatasheet lần nữa", "6 chân của U3", "orange"))
    for i, (n, t, d, e, c) in enumerate(st):
        x = 4 + i * 167; col, bg = P[c]
        f.rect(x, 34, 152, 176, bg, 12, col, 1.8); f.raw(f'<circle cx="{x + 76}" cy="34" r="19" fill="{col}" stroke="white" stroke-width="3"/>'); f.t(x + 76, 41, n, 18, True, "middle", "white")
        f.t(x + 76, 84, t, 15.5, True, "middle", col)
        for j, l in enumerate(d.split("\n")):
            f.t(x + 76, 112 + j * 19, l, 13.5, False, "middle", "#334155")
        f.rect(x + 8, 156, 136, 40, "white", 7, LINE); f.t(x + 76, 181, e, 13, True, "middle", col, 130)
        if i < 5: f.a([(x + 153, 122), (x + 165, 122)], "grey", 2.6)
    f.wire([(915, 212), (915, 240), (413, 240)], w=2.4, color=ORG, dash="8 5"); f.a([(413, 240), (413, 214)], "orange", 2.4)
    f.t(664, 262, "sai một chân hay một giá trị: quay lại bước 3", 14, True, "middle", "#9A3412")
    f.t(4, 290, "Hàng chữ trong khung trắng là ví dụ của khối buck 5 V trên board này.", 13.5, False, "start", MUTED)
    f.save("x-drawflow")


def vladder():
    f = R(1000, 430)
    f.pane(0, 0, 1000, 204, "Vùng gần 24 V: nơi mạch hãm làm việc", "green"); f.pane(0, 218, 1000, 212, "Toàn thang: ai hỏng ở đâu", "red")
    X = lambda v: 60 + (v - 23) / 9.5 * 880
    y = 118
    for a, b, bg in ((23, 25, "#DCFCE7"), (25, 26.45, "#FEF9C3"), (26.45, 27.95, "#FFEDD5"), (27.95, 31.1, "#FED7AA"), (31.1, 32.5, "#FECACA")):
        f.rect(X(a), y - 16, X(b) - X(a), 32, bg)
    f.raw(f'<path d="M{X(23)} {y} H{X(32.5)}" stroke="{INK}" stroke-width="2"/>')
    for v, a, b, up, c in ((24, "24 V", "làm việc", 1, GRN), (25, "25 V", "nguồn bench tối đa", 0, GRN), (26.45, "26,45 V", "R hãm tắt", 1, ORG), (27.95, "27,95 V", "R hãm bật", 0, ORG), (31.1, "31,1 V", "D3 bắt đầu dẫn", 1, RED)):
        x = X(v); f.raw(f'<circle cx="{x}" cy="{y}" r="7" fill="{c}" stroke="white" stroke-width="2"/>')
        yy = y - 48 if up else y + 40
        f.t(x, yy, a, 16, True, "middle", c); f.t(x, yy + 18, b, 13.5, False, "middle", "#334155")
    X2 = lambda v: 60 + (v - 20) / 84 * 880
    y = 330
    for a, b, bg in ((20, 27.95, "#DCFCE7"), (27.95, 45.4, "#FFEDD5"), (45.4, 104, "#FECACA")):
        f.rect(X2(a), y - 16, X2(b) - X2(a), 32, bg)
    f.raw(f'<path d="M{X2(20)} {y} H{X2(104)}" stroke="{INK}" stroke-width="2"/>')
    for v, a, b, up, c, dx in ((24, "24 V", "làm việc", 1, GRN, 0), (45, "45 V", "U7 khuyến nghị", 1, ORG, -34), (45.4, "45,4 V", "D3 kẹp", 0, ORG, -34), (47, "47 V", "U7 hỏng", 0, RED, 34), (60, "60 V", "Q2, Q4, Q5, Q6", 1, GRY, 0), (63, "63 V", "C1, C2", 0, GRY, 0),
                              (65, "65 V", "U2, U3", 1, GRY, 54), (75, "75 V", "U1 (hai đầu Q1)", 0, GRY, 20), (100, "100 V", "Q1, Q3, D2", 1, GRY, 0)):
        x = X2(v); f.raw(f'<circle cx="{x}" cy="{y}" r="6.5" fill="{c}" stroke="white" stroke-width="2"/>')
        yy = y - 48 if up else y + 40
        f.t(x + dx, yy, a, 15.5, True, "middle", c); f.t(x + dx, yy + 17, b, 13, False, "middle", "#334155")
    f.t(60, 418, "Khoảng cách từ mức kẹp 45,4 V đến mức hỏng 47 V chỉ có 1,6 V. Vì vậy mạch hãm phải làm việc trước, D3 chỉ là chốt cuối.", 14, True, color="#B91C1C")
    f.save("x-vladder")


def rpp():
    f = R(1000, 400)
    f.pane(0, 0, 470, 400, "Nhiệt trên linh kiện nối tiếp", "orange")
    ox, oy, kx, ky = 62, 330, 38, 40
    X, Y = (lambda i: ox + i * kx), (lambda p: oy - p * ky)
    for p in range(1, 7):
        f.line([(ox, Y(p)), (ox + 385, Y(p))], "#E2E8F0", 1.2); f.t(ox - 8, Y(p) + 5, f"{p} W", 12.5, False, "end", MUTED)
    f.line([(X(0), Y(0)), (X(10), Y(6))], ORG, 4)
    f.line([(X(i / 10), Y(max(i / 10 * .02, (i / 10) ** 2 * .0064))) for i in range(101)], GRN, 4)
    f.axes(ox, oy, 398, 270, "", ""); f.t(X(5.6), Y(3.36) - 30, "Schottky", 15, True, "end", ORG); f.t(X(5.6), Y(3.36) - 12, "sụt 0,6 V (giả định)", 13, False, "end", MUTED)
    f.t(X(9.9), Y(.64) - 12, "Q1 + U1: 0,64 W", 15, True, "end", GRN)
    for i in (0, 2, 4, 6, 8, 10):
        f.t(X(i), oy + 18, str(i), 12.5, False, "middle", MUTED)
    f.t(X(10), oy + 40, "dòng vào (A)", 13.5, True, "end")
    f.pane(486, 0, 514, 400, "Bốn cách chống ngược cực", "grey")
    cols = (660, 770, 870, 952)
    for x, s in zip(cols, ("Cắm ngược", "Dòng trả về", "Nóng ở 10 A", "Giá, độ khó")):
        f.t(x, 62, s, 12.5, True, "middle", MUTED)
    rows = (("Cầu chì + diode", "song song", "đứt cầu chì", "không chặn", "0 W", "rẻ", (ORG, RED, GRN, GRN)), ("Schottky", "nối tiếp", "chặn", "chặn", "6 W", "rẻ", (GRN, GRN, RED, GRN)),
            ("P-MOSFET", "nối tiếp", "chặn", "không chặn", "dưới 1 W", "vừa", (GRN, RED, GRN, ORG)), ("Ideal diode", "Q1 + U1, đã chọn", "chặn", "chặn", "0,64 W", "cao nhất", (GRN, GRN, GRN, ORG)))
    for i, (a, b, *v, cs) in enumerate(rows):
        y = 76 + i * 78; sel = i == 3
        f.rect(494, y, 498, 70, "#E9F8EF" if sel else "#F8FAFC", 8, GRN if sel else LINE, 2 if sel else 1)
        f.t(504, y + 32, a, 14, True, color=GRN if sel else INK); f.t(504, y + 51, b, 12.5, color=MUTED)
        for x, s, c in zip(cols, v, cs):
            f.t(x, y + 41, s, 13.5, True, "middle", {GRN: "#15803D", RED: "#B91C1C", ORG: "#B45309"}[c])
    f.save("x-rpp")


# ------------------------------------------------------------------ 02.3
def hyst():
    f = R(1000, 396)
    f.pane(0, 0, 452, 396, "Vòng trễ của mạch hãm", "orange")
    ox, oy = 78, 300
    X, Y = (lambda v: ox + (v - 25.5) * 100), (lambda b: oy - b * 52)
    f.rect(X(26.45), 64, X(27.95) - X(26.45), oy - 64, "#FFEDD5", op=.7)
    f.axes(ox, oy, 352, 244, "", "BRAKE_ON"); f.t(ox + 352, oy + 42, "VM", 14, True, "end"); f.t(ox - 8, Y(3.3) + 5, "3,3 V", 13, False, "end", MUTED); f.t(ox - 8, oy + 5, "0", 13, False, "end", MUTED)
    f.line([(X(25.6), Y(0) - 3), (X(27.95), Y(0) - 3), (X(27.95), Y(3.3))], RED, 4); f.line([(X(28.9), Y(3.3) - 4), (X(26.45), Y(3.3) - 4), (X(26.45), Y(0) - 3)], BLU, 4)
    f.arrow((X(26.6), Y(0) - 3), (X(27.3), Y(0) - 3), RED, 15); f.arrow((X(27.95), Y(.5)), (X(27.95), Y(1.8)), RED, 15); f.arrow((X(28), Y(3.3) - 4), (X(27.1), Y(3.3) - 4), BLU, 15); f.arrow((X(26.45), Y(3)), (X(26.45), Y(1.5)), BLU, 15)
    f.t(X(27.95) + 10, Y(1.6), "VM tăng:", 14, True, color=RED); f.t(X(27.95) + 10, Y(1.6) + 18, "bật", 14, True, color=RED); f.t(X(26.45) - 10, Y(1.6), "VM giảm:", 14, True, "end", BLU); f.t(X(26.45) - 10, Y(1.6) + 18, "tắt", 14, True, "end", BLU)
    f.t(X(26.45), oy + 20, "26,45 V", 14, True, "middle", BLU); f.t(X(27.95), oy + 20, "27,95 V", 14, True, "middle", RED); f.t((X(26.45) + X(27.95)) / 2, Y(1.6) + 8, "trễ 1,5 V", 14, True, "middle", "#9A3412")
    f.t(16, 378, "Trong dải cam, ngõ ra giữ nguyên trạng thái trước đó.", 13.5, False, "start", MUTED)
    for k, (t, c, v, y2, eq) in enumerate((("Đang tắt: BRAKE_ON = 0 V", "red", "0 V", "R8 kéo điểm giữa xuống, VM phải cao hơn mới đủ 1,242 V.", "ngưỡng bật 27,95 V"),
                                           ("Đang bật: BRAKE_ON = 3,3 V", "blue", "3,3 V", "R8 kéo điểm giữa lên, VM phải thấp hơn mới xuống dưới 1,242 V.", "ngưỡng tắt 26,45 V"))):
        x0 = 468 + k * 268; f.pane(x0, 0, 256, 396, t, c, 15)
        x = x0 + 74; col = P[c][0]
        f.t(x, 62, "VM", 15, True, "middle", RED); f.wire([(x, 68), (x, 84)]); f.res(x, 110, L=48); f.wire([(x, 134), (x, 186)], w=2.6, color=INK); f.res(x, 212, L=48); f.wire([(x, 236), (x, 246)], "gnd", w=3); f.gnd(x, 246)
        f.t(x - 18, 115, "R6", 14, True, "end"); f.t(x - 18, 217, "R7", 14, True, "end"); f.dot(x, 160, "sense")
        f.wire([(x, 160), (x + 26, 160)], w=2.6, color=INK); f.res(x + 52, 160, False, 50); f.wire([(x + 77, 160), (x + 104, 160)], w=2.6, color=INK); f.t(x + 52, 140, "R8", 14, True, "middle"); f.pill(x + 128, 160, v, c, 14, solid=True)
        f.t(x + 14, 190, "1,242 V", 13.5, True, color=GRN)
        y = f.para(x0 + 14, 304, y2, 13.5, 230); f.t(x0 + 128, 374, eq, 15, True, "middle", col)
    f.save("x-hyst")


def regenpower():
    f = R(1000, 404)
    f.pane(0, 0, 640, 404, "Công suất motor trả về VM khi hãm", "orange")
    ox, oy, kx, ky = 76, 336, 52, 1.72
    X, Y = (lambda i: ox + i * kx), (lambda p: oy - p * ky)
    for p in (40, 80, 120):
        f.line([(ox, Y(p)), (ox + 530, Y(p))], "#E2E8F0", 1.2); f.t(ox - 8, Y(p) + 5, f"{p} W", 12.5, False, "end", MUTED)
    for n, c in ((3000, ORG), (4000, RED)):
        E = KE * OM(n); f.line([(X(i / 10), Y(E * i / 10 - RM * i * i / 100)) for i in range(101)], c, 4)
    for p, s in ((139.5, "R hãm 5,6 Ω rút được 139 W"), (78.1, "R hãm 10 Ω rút được 78 W")):
        f.line([(ox, Y(p)), (ox + 530, Y(p))], GRN, 2.2, "8 5"); f.t(ox + 8, Y(p) - 7, s, 13.5, True, color=GRN)
    f.line([(X(3.9), oy), (X(3.9), Y(118))], BLU, 1.8, "6 5"); f.t(X(3.9) + 6, oy - 10, "3,9 A", 13.5, True, color=BLU)
    f.raw(f'<circle cx="{X(3.9)}" cy="{Y(53.1)}" r="7" fill="{ORG}" stroke="white" stroke-width="2"/>'); f.t(X(3.9) + 12, Y(53.1) + 20, "53 W", 14, True, color=ORG)
    f.t(X(8.8), Y(72.9) + 24, "3000 rpm", 14.5, True, "middle", ORG); f.t(X(7.3), Y(113) - 12, "4000 rpm", 14.5, True, "end", RED)
    f.axes(ox, oy, 542, 270, "", "")
    for i in range(0, 11, 2):
        f.t(X(i), oy + 18, str(i), 12.5, False, "middle", MUTED)
    f.t(ox + 530, oy + 40, "dòng hãm trong motor (A)", 13.5, True, "end")
    f.pane(656, 0, 344, 404, "Điều kiện để VM không vượt", "grey")
    f.rect(670, 48, 316, 84, "#FFF3E8", 8); f.t(828, 77, "P về = E·I − R·I²", 17, True, "middle", "#9A3412"); f.t(828, 105, "R hãm < 27,95² / P về", 17, True, "middle", "#9A3412")
    f.t(828, 125, "R là điện trở cuộn dây motor", 12.5, False, "middle", MUTED)
    y = f.para(670, 162, "Dòng càng lớn, phần năng lượng cháy ngay trong cuộn dây (R·I²) càng nhiều. Vì vậy đường cong có đỉnh.", 14.5, 316)
    y = f.para(670, y + 8, "Ở 3000 rpm, đỉnh là 73 W: R hãm 10 Ω đủ cho mọi mức dòng.", 14.5, 316, bold=True)
    f.para(670, y + 8, "Ở 4000 rpm thì chỉ đủ khi dòng hãm dưới khoảng 3,9 A. Đây là lý do firmware vẫn phải giới hạn dòng.", 14.5, 316)
    f.save("x-regenpower")
    return [(n, (KE * OM(n)) ** 2 / 4 / RM) for n in (3000, 4000)]


# ------------------------------------------------------------------ 02.4
def hdiode(f, x, y, on=True):
    f.raw(f'<g transform="translate({x},{y}) rotate(90)" opacity="{1 if on else .3}">'); f.diode(0, -28, 28); f.raw("</g>")


def cpump():
    f = R(1000, 404)
    for k, (t, c, s) in enumerate((("Pha 1: nạp C22", "blue", "CPL xuống GND. Dòng từ VM nạp C22, hai đầu tụ gần bằng VM."), ("Pha 2: nâng lên và rót", "orange", "CPL nhảy lên VM, kéo cả C22 lên theo. CPH cao hơn VM, điện tích rót sang C23."))):
        x0 = k * 336; f.pane(x0, 0, 322, 404, t, c); hi = k == 1
        y, yb = 138, 262
        xa, xc, xv = x0 + 44, x0 + 142, x0 + 250
        f.wire([(xa, y), (xa + 21, y)], w=3.4); hdiode(f, xa + 49, y, not hi); f.wire([(xa + 77, y), (xc, y)], w=3.4, color=INK)
        f.wire([(xc, y), (xc + 26, y)], w=3.4, color=INK); hdiode(f, xc + 54, y, hi); f.wire([(xc + 82, y), (xv, y)], w=3.4, color=P["purple"][0])
        f.cap(xc, y, yb, False); f.t(xc + 30, 206, "C22", 14.5, True); f.t(xc + 30, 224, "0,1 µF", 13, color=MUTED)
        f.t(xa - 6, y - 16, "VM", 15, True, "middle", RED); f.t(xc, y - 16, "CPH", 14.5, True, "middle"); f.t(xc - 12, yb - 4, "CPL", 14.5, True, "end"); f.t(xv, y - 16, "VCP", 15, True, "middle", PUR)
        f.cap(xv, y, 250, False); f.t(xv + 27, 190, "C23", 14.5, True); f.t(xv + 27, 226, "1 µF", 13, color=MUTED); f.t(xv, 272, "VM", 15, True, "middle", RED)
        if hi:
            f.wire([(xc, yb), (xc, 292), (xa, 292)], w=3.4); f.t(xa - 6, 297, "VM", 15, True, "end", RED)
            f.flow([(xa, 292), (xc, 292), (xc, y), (xv, y), (xv, 250)], at=()); f.arrow((xa, 292), (xa + 60, 292), "#e36f00", 21); f.arrow((xc, 292), (xc, 228), "#e36f00", 21); f.arrow((xv, y), (xv, 172), "#e36f00", 21)
        else:
            f.wire([(xc, yb), (xc, 284)], "gnd"); f.gnd(xc, 284); f.flow([(xa, y), (xc, y), (xc, 284)], at=()); f.arrow((xa, y), (xa + 17, y), "#e36f00", 18); f.arrow((xc, y), (xc, 176), "#e36f00", 21); f.arrow((xc, y), (xc, 246), "#e36f00", 21)
        f.para(x0 + 14, 346, s, 14, 296)
    f.pane(672, 0, 328, 404, "Đối chiếu với schematic", "grey")
    y = f.para(686, 64, "Hai pha lặp lại khoảng 400 000 lần mỗi giây. U7 giữ VCP ở mức VM + 9,5 V.", 14.5, 300)
    f.rect(686, y, 300, 62, "#EEF0FF", 8); f.t(836, y + 26, "VM 24 V → VCP 33,5 V", 16.5, True, "middle", PUR); f.t(836, y + 49, "đủ mở Q2, Q5 kể cả ở duty 100 %", 13.5, False, "middle")
    y = f.para(686, y + 92, "C22 chịu cả VM, lúc hãm lên tới 45 V, nên dùng loại 100 V.", 14.5, 300)
    y = f.para(686, y + 8, "C23 nối lên VM chứ không xuống GND: hai đầu chỉ chênh 9,5 V, nên loại 25 V là đủ.", 14.5, 300)
    f.para(686, y + 8, "Hai diode ở đây là cách vẽ nguyên lý. Bên trong IC dùng khóa bán dẫn.", 13.5, 300, MUTED)
    f.save("x-cpump")


def deadtime():
    f = R(1000, 440)
    f.pane(0, 0, 690, 440, "Một lần EN xuống rồi lên (không theo tỉ lệ)", "blue")
    x0 = 92
    ev = dict(a=150, b=206, c=246, d=312, e=352, f=430, g=486, h=526, i=592, j=632, k=672)
    for p, q, s in ((ev["c"], ev["d"], "dead time"), (ev["h"], ev["i"], "dead time")):
        f.rect(p, 54, q - p, 326, "#FECACA", op=.7); f.t((p + q) / 2, 398, s, 13, True, "middle", "#B91C1C"); f.t((p + q) / 2, 415, "380 ns", 13, False, "middle", "#B91C1C")
    f.rect(ev["a"], 54, ev["b"] - ev["a"], 326, "#E0E7FF", op=.8); f.t((ev["a"] + ev["b"]) / 2, 398, "trễ", 13, True, "middle", PUR); f.t((ev["a"] + ev["b"]) / 2, 415, "500 ns", 13, False, "middle", PUR)
    f.rect(ev["f"], 54, ev["g"] - ev["f"], 326, "#E0E7FF", op=.8); f.t((ev["f"] + ev["g"]) / 2, 398, "trễ", 13, True, "middle", PUR); f.t((ev["f"] + ev["g"]) / 2, 415, "500 ns", 13, False, "middle", PUR)
    L = {"EN": (104, BLU), "GH1 (Q2)": (184, PUR), "GL1 (Q4)": (264, TEA), "SH1": (350, ORG)}
    for s, (y, c) in L.items():
        f.raw(f'<path d="M{x0} {y} H{ev["k"]}" stroke="#CBD5E1" stroke-width="1.4"/>'); f.t(x0 - 8, y - 16, s, 14, True, "end", c)
    f.line([(x0, 64), (ev["a"], 64), (ev["a"], 104), (ev["f"], 104), (ev["f"], 64), (ev["k"], 64)], BLU, 3.2)
    f.line([(x0, 140), (ev["b"], 140), (ev["c"], 184), (ev["i"], 184), (ev["j"], 140), (ev["k"], 140)], PUR, 3.2)
    f.line([(x0, 264), (ev["d"], 264), (ev["e"], 220), (ev["g"], 220), (ev["h"], 264), (ev["k"], 264)], TEA, 3.2)
    f.line([(x0, 300), (ev["b"] + 12, 300), (ev["c"], 358), (ev["d"] + 14, 358), (ev["d"] + 18, 350), (ev["h"] - 14, 350), (ev["h"] - 10, 358), (ev["i"] + 10, 358), (ev["j"], 300), (ev["k"], 300)], ORG, 3.2)
    f.t(x0 + 4, 294, "24 V", 12.5, False, "start", MUTED); f.t((ev["c"] + ev["d"]) / 2, 375, "−0,8 V", 12.5, True, "middle", "#9A3412"); f.t((ev["h"] + ev["i"]) / 2, 375, "−0,8 V", 12.5, True, "middle", "#9A3412")
    f.t((ev["e"] + ev["f"]) / 2, 336, "gần 0 V", 12.5, False, "middle", MUTED)
    f.pane(706, 0, 294, 440, "Chuyện gì xảy ra", "grey")
    for i, (t, s, c) in enumerate((("EN xuống 0", "U7 chờ nửa micro giây rồi xả gate Q2.", PUR), ("Dead time thứ nhất", "Cả Q2 và Q4 đều tắt. Dòng motor không dừng được nên chạy qua body diode của Q4, SH1 xuống −0,8 V.", "#B91C1C"),
                                   ("Q4 mở", "Dòng chuyển từ diode sang kênh dẫn. Sụt áp từ 0,8 V còn vài mV.", TEA), ("EN lên 1", "Thứ tự đảo lại: Q4 tắt trước, chờ hết dead time, Q2 mới mở.", BLU))):
        y = (62, 130, 240, 332)[i]
        f.rect(718, y - 15, 5, (54, 96, 78, 78)[i], c, 2); f.t(732, y, t, 15, True, color=c); f.para(732, y + 21, s, 14, 256)
    f.save("x-deadtime")


# ------------------------------------------------------------------ 02.5, 02.6
def hotloop():
    f = R(1000, 420)
    for k, (t, c) in enumerate((("Hiện tại: tụ bulk ở xa nửa cầu", "red"), ("Đề xuất: thêm 1 µF/100 V sát nửa cầu", "green"))):
        x0 = k * 506; f.pane(x0, 0, 494, 420, t, c)
        yt, yb = 86, 316; xc, xh = x0 + 66, x0 + 372
        if k == 0: f.rect(xc, yt, xh - xc, yb - yt, "#FECACA", 0, op=.75)
        else: f.rect(xh - 88, yt, 88, yb - yt, "#BBF7D0", 0, op=.95)
        f.wire([(xc, yt), (xh, yt), (xh, yt + 30)]); f.wire([(xc, yb), (xh, yb), (xh, yb - 30)], "gnd"); f.wire([(xh, 160), (xh, 242)], w=3.4, color=INK)
        f.cap(xc, yt, yb); f.t(xc + 30, 196, "C1, C2", 14.5, True); f.t(xc + 30, 215, "660 µF", 13, color=MUTED)
        for y in (yt, yb): f.ind(xc + 92, y, 3, "#B45309")
        f.t(xc + 128, yt - 21, "L dây", 13.5, True, "middle", "#B45309"); f.t(xc + 128, yb + 26, "L dây", 13.5, True, "middle", "#B45309")

        f.begin(xh, yt + 52, .86); f.nmos(0, 0, None, flip=True); f.end(); f.begin(xh, yb - 52, .86); f.nmos(0, 0, None, flip=True); f.end()
        f.t(xh + 44, yt + 42, "Q2", 15, True); f.t(xh + 44, yb - 56, "Q4", 15, True); f.wire([(xh, 201), (xh + 52, 201)], w=3, color=INK); f.t(xh + 56, 206, "SH1", 14, True)
        if k: f.cap(xh - 88, yt, yb, False); f.t(xh - 82, 180, "1 µF", 14, True, color=GRN); f.dot(xh - 88, yt); f.dot(xh - 88, yb, "gnd")
        else: f.t((xc + xh) / 2 + 40, 196, "vòng lớn", 15, True, "middle", "#B91C1C"); f.t((xc + xh) / 2 + 40, 215, "≈ 50 nH", 14, False, "middle", "#B91C1C")
        f.rect(x0 + 14, 352, 466, 56, P[c][1], 8)
        f.t(x0 + 247, 375, ("Gai áp = 50 nH × 3,9 A / 50 ns ≈ 3,9 V", "Gai áp = 10 nH × 3,9 A / 50 ns ≈ 0,8 V")[k], 15.5, True, "middle", P[c][0])
        f.t(x0 + 247, 396, ("ở 8,1 A là 8 V, cộng thêm vào VM", "dòng nhảy chỉ chạy trong vòng nhỏ")[k], 13.5, False, "middle")
    f.save("x-hotloop")


def encout():
    f = R(1000, 420)
    for k, (t, c, v, s) in enumerate((("Push-pull", "green", "cắm được ngay", "Encoder tự kéo lên 5 V và xuống 0 V. R26 không cần nhưng cũng không hại."),
                                      ("Open collector", "green", "cắm được, cần R26", "Encoder chỉ biết kéo xuống. Mức 1 do R26 tạo ra. Thiếu R26 thì không có xung."),
                                      ("Line driver (vi sai)", "red", "cần thêm IC nhận", "Mỗi kênh có hai dây A+ và A− luôn ngược nhau. Phải có IC nhận RS-422 đổi về một dây."))):
        x0 = k * 338; f.pane(x0, 0, 324, 420, t, c); f.pill(x0 + 312, 18, v, c, 12, "end")
        f.rect(x0 + 14, 54, 146, 244, "#F8FAFC", 9, "#94A3B8", 1.5); f.t(x0 + 87, 318, "trong encoder", 13, False, "middle", MUTED); f.t(x0 + 240, 318, "trên board", 13, False, "middle", MUTED)
        xe, xb, y = x0 + 82, x0 + 232, 176
        if k < 2:
            f.begin(xe, 226, .8); f.nmos(0, 0, None); f.end(); f.wire([(xe, 261), (xe, 266)], "gnd", w=3); f.gnd(xe, 264)
            f.wire([(xe, y + 15), (xe, y), (xb + 24, y)], w=3, color=INK); f.dot(xe, y, "sense"); f.t(x0 + 176, y - 10, "A", 15, True, "middle", BLU)
            if k == 0:
                f.begin(xe, 126, .8); f.nmos(0, 0, None); f.end(); f.wire([(xe, 161), (xe, y)], w=3, color=INK); f.wire([(xe, 91), (xe, 80)], w=3); f.t(xe, 74, "5 V", 14, True, "middle", RED)
            col = "#94A3B8" if k == 0 else INK
            f.raw(f'<g opacity="{.45 if k == 0 else 1}">'); f.wire([(xb - 24, y), (xb - 24, 146)], w=2.6, color=INK); f.res(xb - 24, 122, L=46); f.wire([(xb - 24, 98), (xb - 24, 80)], w=3); f.t(xb - 24, 74, "5 V", 14, True, "middle", RED); f.t(xb - 6, 122, "R26", 14, True); f.t(xb - 6, 139, "4,7 kΩ", 12.5, color=MUTED); f.raw("</g>")
            f.raw(f'<path d="M{xb + 26} {y - 26} L{xb + 74} {y} L{xb + 26} {y + 26}Z" fill="#E7F6F3" stroke="{TEA}" stroke-width="2"/>'); f.t(xb + 42, y + 5, "U8", 13, True, "middle", TEA)
        else:
            f.raw(f'<path d="M{xe - 32} 140 L{xe + 30} 176 L{xe - 32} 212Z" fill="#F1F5F9" stroke="{INK}" stroke-width="2"/>')
            f.wire([(xe + 8, 163), (xe + 8, 142), (xb + 4, 142)], w=3, color=INK); f.raw(f'<circle cx="{xe + 8}" cy="196" r="6" fill="white" stroke="{INK}" stroke-width="2"/>'); f.wire([(xe + 8, 202), (xe + 8, 212), (xb + 4, 212)], w=3, color=INK)
            f.t(x0 + 182, 132, "A+", 15, True, "middle", BLU); f.t(x0 + 182, 232, "A−", 15, True, "middle", BLU)
            f.raw(f'<path d="M{xb + 4} 126 L{xb + 66} 177 L{xb + 4} 228Z" fill="#FDECEC" stroke="{RED}" stroke-width="2" stroke-dasharray="7 5"/>'); f.t(xb + 24, 172, "IC", 13, True, "middle", "#B91C1C"); f.t(xb + 26, 190, "nhận", 12.5, True, "middle", "#B91C1C")
            f.t(xb + 24, 254, "chưa có", 13, True, "middle", "#B91C1C"); f.t(xb + 24, 271, "trên board", 13, True, "middle", "#B91C1C")
        f.para(x0 + 14, 350, s, 14, 298)
    f.save("x-encout")


PART1 = (topo, capz, regions, loss, torque, boost, stops, vmrise, adc, pistep, speedres, protect)
PART2 = (drawflow, vladder, rpp, hyst, regenpower, cpump, deadtime, hotloop, encout)
if __name__ == "__main__":
    for g in PART1 + PART2:
        print(g.__name__, g() or "")
