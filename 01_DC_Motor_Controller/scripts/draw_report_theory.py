"""Hình phần 01 của báo cáo (ý tưởng, cơ sở lý thuyết). Chạy: python3 scripts/draw_report_theory.py"""
from math import exp, pi

from report_kit import C, INK, LINE, MUTED, P, R

GRN, GRY, ORG, PUR, BLU, RED = "#15803D", "#64748B", "#EA580C", "#4338CA", "#2563EB", "#DC2626"


def options():
    f = R(1000, 446)
    f.pane(0, 0, 492, 446, "A. Một IC: DRV8701E (đã chọn)", "green")
    f.pane(508, 0, 492, 446, "B. Hai IC nửa cầu: IR2184 hoặc IR2110", "grey")
    # A
    f.card(18, 150, 92, 86, "MCU", "2 tín hiệu", "blue", 16, 13)
    f.a([(110, 176), (160, 176)]); f.t(135, 168, "EN", 12.5, True, "middle", BLU)
    f.a([(110, 212), (160, 212)]); f.t(135, 204, "PH", 12.5, True, "middle", BLU)
    f.card(164, 70, 128, 246, "", "", "purple")
    f.t(228, 98, "DRV8701E", 17, True, "middle", PUR)
    for i, s in enumerate(("charge pump", "dead time", "chỉnh dòng gate", "khuếch đại dòng", "cắt dòng", "báo lỗi")):
        f.rect(174, 112 + i * 32, 108, 25, "white", 5, "#A5B4FC", 1.2); f.t(228, 129 + i * 32, s, 12.5, False, "middle")
    f.a([(292, 140), (322, 140)], "purple"); f.a([(292, 232), (322, 232)], "purple")
    f.hbridge(316, 92, .46, {1, 4}, "fwd")
    f.t(399, 300, "4 MOSFET rời", 13.5, True, "middle", GRY)
    y = f.para(20, 352, "+ Đủ bộ cho cầu H trong một vỏ 4 × 4 mm.", 14.5, 450, GRN)
    y = f.para(20, y + 3, "+ Đo dòng và cắt dòng có sẵn, hợp mục tiêu học dòng tái sinh.", 14.5, 450, GRN)
    y = f.para(20, y + 3, "− Vỏ QFN không có chân ló ra: khó hàn tay, khó sửa.", 14.5, 450, "#B91C1C")
    f.para(20, y + 3, "− Điện áp tuyệt đối 47 V: phải giữ VM bằng mạch hãm và TVS.", 14.5, 450, "#B91C1C")
    # B
    f.card(526, 150, 84, 86, "MCU", "3–4 tín hiệu", "blue", 16, 12.5)
    for k, yy in ((0, 82), (1, 214)):
        f.card(656, yy, 112, 76, "IR2184", f"nửa cầu {k + 1}", "grey", 16, 13)
        f.card(656, yy + 82, 112, 30, "D + C bootstrap", "", "orange", 12.5)
        f.a([(610, 176 + 34 * k), (634, 176 + 34 * k), (634, yy + 38), (653, yy + 38)])
        f.a([(768, yy + 38), (792, yy + 38)], "grey")
    f.hbridge(818, 92, .46, {1, 4}, "fwd")
    f.card(808, 284, 176, 44, "Tự thêm: op-amp đo dòng,", "mạch cắt quá dòng", "red", 12.5, 12.5, dash="6 4")
    y = f.para(528, 352, "+ Có vỏ cắm PDIP, dễ hàn, dễ thay, giá thấp.", 14.5, 450, GRN)
    y = f.para(528, y + 3, "+ Chịu điện áp rất cao (500–600 V).", 14.5, 450, GRN)
    y = f.para(528, y + 3, "− Cần nguồn gate riêng 10–20 V và tụ bootstrap cho mỗi nửa cầu.", 14.5, 450, "#B91C1C")
    f.para(528, y + 3, "− Không đo dòng, không tự cắt dòng motor.", 14.5, 450, "#B91C1C")
    f.save("options")


def rlc():
    f = R(1000, 346)
    data = [("Điện trở R: chia áp, hạn dòng", "purple"), ("Tụ C: giữ điện áp", "blue"), ("Cuộn cảm L: giữ dòng điện", "orange")]
    for i, (t, c) in enumerate(data):
        f.pane(i * 338, 0, 324, 346, t, c, 16)
    # R: cầu chia
    f.wire([(70, 62), (70, 84)], w=2.6, color=INK); f.res(70, 112, L=56); f.wire([(70, 140), (70, 160)], w=2.6, color=INK)
    f.res(70, 188, L=56); f.wire([(70, 216), (70, 226)], w=2.6, color=INK); f.gnd(70, 226)
    f.t(84, 68, "VM", 15, True, color=C["power"]); f.t(90, 117, "R12 100 kΩ", 14); f.t(90, 193, "R13 7,5 kΩ", 14)
    f.dot(70, 150, "sense"); f.a([(70, 150), (196, 150)], "sense"); f.t(204, 155, "1,67 V", 16, True, color=GRN)
    f.t(204, 174, "khi VM = 24 V", 13, color=MUTED)
    f.para(16, 284, "Hai điện trở nối tiếp chia áp theo tỉ lệ. Board dùng để đưa VM về dưới 3,3 V cho ADC.", 14.5, 296)
    # C: nạp RC
    f.axes(372, 226, 270, 160, "thời gian", "áp trên tụ")
    f.line([(372, 90), (630, 90)], "#94A3B8", 1.6, "5 5"); f.t(626, 84, "áp nguồn", 13, False, "end", MUTED)
    f.line([(372 + 2.5 * k, 226 - 136 * (1 - exp(-k / 20))) for k in range(0, 101)], P["blue"][0])
    f.line([(422, 226), (422, 226 - 136 * .632), (372, 226 - 136 * .632)], "#94A3B8", 1.4, "4 4")
    f.t(430, 246, "τ = R·C", 14, True, "middle", P["blue"][0]); f.t(430, 148, "63 %", 13, color=MUTED)
    f.para(354, 284, "Áp trên tụ không nhảy tức thời. Tụ bulk giữ VM phẳng, tụ 100 nF cấp dòng nhanh cho IC.", 14.5, 296)
    # L: dòng tăng đều
    f.axes(710, 226, 270, 160, "thời gian", "dòng qua L")
    pts = [(710, 226)]
    x, y = 710, 226
    for up, dn in ((54, 30),) * 3:
        x += up; y -= up * 1.05; pts.append((x, y)); x += dn; y += dn * .62; pts.append((x, y))
    f.line(pts, P["orange"][0])
    f.t(716, 170, "", 13); f.t(800, 218, "dốc = V / L", 14, True, color=P["orange"][0])
    f.para(692, 284, "Dòng qua cuộn cảm không nhảy tức thời. Motor và mạch buck đều dựa vào tính chất này.", 14.5, 296)
    f.save("rlc")


def diode():
    f = R(1000, 400)
    f.pane(0, 0, 410, 400, "Diode: van một chiều", "teal")
    f.pane(426, 0, 574, 400, "TVS: van xả khi quá áp (ví dụ D3, SMBJ28A)", "red")
    # đặc tuyến diode
    ox, oy = 165, 232
    f.raw(f'<path d="M40 {oy} H385 M{ox} 60 V340" stroke="{INK}" stroke-width="1.8"/>'); f.arrow((40, oy), (385, oy), INK, 9); f.arrow((ox, 340), (ox, 60), INK, 9)
    f.t(385, oy + 20, "V", 15, True, "end"); f.t(ox + 9, 68, "I", 15, True)
    f.line([(ox, oy), (ox + 62, oy - 2), (ox + 78, oy - 8), (ox + 88, oy - 28), (ox + 95, oy - 70), (ox + 100, oy - 150)], GRN, 3.4)
    f.line([(48, oy + 5), (ox, oy + 2)], RED, 3.4)
    f.t(ox + 112, 110, "dẫn", 15, True, color=GRN); f.t(ox + 112, 129, "sụt ≈ 0,7 V", 14)
    f.t(52, oy + 26, "chặn", 15, True, color=RED); f.t(ox + 88, oy + 20, "0,7 V", 13, False, "middle", MUTED)
    f.para(16, 362, "Body diode trong mỗi MOSFET cũng hoạt động như vậy.", 14.5, 380)
    # TVS
    ox, oy, k = 470, 300, 8.6
    f.axes(ox, oy, 505, 236, "điện áp đặt lên TVS (V)", "dòng qua TVS")
    X = lambda v: ox + k * v
    f.line([(X(0), oy - 2), (X(28), oy - 3), (X(31), oy - 8), (X(33.5), oy - 30), (X(38), oy - 92), (X(45.4), oy - 190)], RED, 3.6)
    for v, s, c, h in ((24, "24 V\nlàm việc", GRN, 92), (31.1, "31,1 V\nbắt đầu dẫn", ORG, 150), (45.4, "45,4 V\náp kẹp", RED, 212)):
        f.line([(X(v), oy), (X(v), oy - h)], c, 1.6, "5 4")
        for i, ln in enumerate(s.split("\n")):
            f.t(X(v) - 7, oy - h + 12 + i * 17, ln, 14, i == 0, "end", c)
    f.line([(X(47), oy), (X(47), oy - 222)], INK, 2); f.t(X(47) + 7, oy - 206, "47 V: giới hạn", 13, True); f.t(X(47) + 7, oy - 189, "của DRV8701E", 13)
    f.para(442, 348, "Bình thường TVS gần như hở mạch. Khi có xung, nó dẫn mạnh và giữ áp không lên quá mức kẹp.", 14.5, 545)
    f.save("diode")


def mosfet():
    f = R(1000, 430)
    f.pane(0, 0, 360, 430, "Hai loại transistor", "purple")
    # BJT
    x, y = 92, 128
    f.raw(f'<circle cx="{x}" cy="{y}" r="36" fill="white" stroke="{INK}" stroke-width="2"/><path d="M{x - 62} {y} H{x - 12} M{x - 12} {y - 20} V{y + 20} M{x - 12} {y - 9} L{x + 14} {y - 26} V{y - 54} M{x - 12} {y + 9} L{x + 14} {y + 26} V{y + 54}" fill="none" stroke="{INK}" stroke-width="2.8"/>')
    f.arrow((x - 12, y + 9), (x + 10, y + 23), INK, 11)
    for s, a, b, an in (("B", x - 66, y - 7, "start"), ("C", x + 22, y - 44, "start"), ("E", x + 22, y + 54, "start")):
        f.t(a, b, s, 15, True, an)
    f.t(160, 100, "BJT (NPN)", 17, True, color=GRY); f.para(160, 122, "Điều khiển bằng dòng vào chân B. Muốn dẫn phải bơm dòng liên tục.", 14, 188)
    f.nmos(92, 292, "on"); f.t(40, 284, "G", 15, True); f.t(102, 254, "D", 15, True); f.t(102, 344, "S", 15, True)
    f.t(160, 262, "MOSFET kênh N", 17, True, color=GRN)
    f.para(160, 284, "Điều khiển bằng áp giữa G và S. Khi đã mở gần như không tốn dòng gate.", 14, 188)
    f.para(16, 392, "Board dùng MOSFET cho mọi khóa công suất: Q1 đến Q6.", 14.5, 330, bold=True)
    # mặt cắt
    for i, on in enumerate((False, True)):
        X = 376 + i * 320
        f.pane(X, 0, 304, 430, "V_GS = 0: khóa" if not on else "V_GS đủ lớn: dẫn", "green" if on else "grey", 16)
        bx, by, bw = X + 24, 196, 260
        f.rect(bx, by, bw, 110, "#DBEAFE", 4, "#93C5FD", 1.4); f.t(bx + bw / 2, by + 92, "nền loại P", 14, False, "middle", "#1E40AF")
        for qx, nm in ((bx + 8, "S"), (bx + bw - 78, "D")):
            f.rect(qx, by, 70, 44, "#FDBA74", 4, "#EA580C", 1.4); f.t(qx + 35, by + 28, "N⁺", 15, True, "middle", "#9A3412")
            f.rect(qx + 14, by - 14, 42, 14, "#94A3B8"); f.wire([(qx + 35, by - 14), (qx + 35, by - 70)], w=2.6, color=INK); f.t(qx + 35, by - 78, nm, 17, True, "middle")
        gx = bx + 84
        f.rect(gx, by - 10, 92, 10, "#FDE68A", 0, "#D97706", 1); f.rect(gx, by - 30, 92, 20, "#94A3B8", 2, "#475569", 1.2)
        f.wire([(gx + 46, by - 30), (gx + 46, by - 70)], w=2.6, color=INK); f.t(gx + 46, by - 78, "G", 17, True, "middle")
        f.t(gx + 100, by - 30, "", 12)
        if on:
            f.rect(bx + 76, by, 108, 12, "#F97316", 2)
            f.flow([(bx + 226, by - 60), (bx + 226, by + 7), (bx + 34, by + 7), (bx + 34, by - 60)], w=9, at=(.5,))
            f.t(gx + 46, by + 62, "kênh dẫn hình thành", 14, True, "middle", "#C2410C")
            for k in range(5):
                f.t(gx + 10 + k * 18, by - 15, "+", 15, True, "middle", "#B91C1C")
            f.para(X + 16, 340, "Áp dương ở cổng G hút electron lên sát lớp cách điện, tạo đường dẫn từ D sang S. Lúc này MOSFET như một điện trở rất nhỏ, gọi là R_DS(on).", 14, 278)
        else:
            f.t(gx + 46, by + 62, "không có đường dẫn", 14, True, "middle", GRY)
            f.para(X + 16, 340, "Giữa S và D là vùng bán dẫn loại P nên dòng không đi qua. Lớp oxit (vàng) cách điện cổng G, vì vậy cổng giống một bản tụ.", 14, 278)
    f.save("mosfet")


def gate():
    """Nạp gate CSD18540Q5B bằng nguồn dòng 25 mA: Qgs 8,8 nC, Qgd 6,7 nC, Qg 41 nC ở 10 V."""
    f = R(1000, 380)
    I, q = 25e-3, (0, 8.8e-9, 15.5e-9, 41e-9)
    t = [x / I * 1e9 for x in q]  # ns
    ox, oy, kx, ky = 74, 318, .30, 24
    f.pane(0, 0, 640, 380, "Nạp cổng MOSFET bằng dòng không đổi 25 mA", "purple")
    f.axes(ox, oy, 545, 262); f.t(ox + 545, oy + 44, "thời gian (ns)", 14, True, "end")
    X = lambda ns: ox + ns * kx
    vpl = 2.9
    for a, b, col in ((0, 1, "#DBEAFE"), (1, 2, "#FFEDD5"), (2, 3, "#DCFCE7")):
        f.rect(X(t[a]), oy - 246, X(t[b]) - X(t[a]), 246, col, op=.75)
    f.line([(X(0), oy), (X(t[1]), oy - vpl * ky), (X(t[2]), oy - vpl * ky), (X(t[3]), oy - 9.5 * ky), (X(1740), oy - 9.5 * ky)], PUR, 3.6)
    f.line([(X(0), oy - 222), (X(t[1]), oy - 222), (X(t[2]), oy - 5), (X(1740), oy - 5)], RED, 2.8, "8 5")
    f.t(X(1250), oy - 208, "V_GS", 17, True, "end", PUR); f.t(X(40), oy - 230, "V_DS", 17, True, color=RED)
    for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 3)), 1):
        f.num((X(t[a]) + X(t[b])) / 2, oy - 128 if k != 3 else oy - 60, k, ("#1D4ED8", "#C2410C", "#15803D")[k - 1])
    for v in t[1:]:
        f.line([(X(v), oy), (X(v), oy + 6)], INK, 1.6); f.t(X(v), oy + 22, f"{v:.0f}", 13.5, False, "middle")
    f.t(ox - 8, oy + 5, "0", 13, False, "end"); f.t(ox - 8, oy - vpl * ky + 5, "≈ 3 V", 13, False, "end"); f.t(ox - 8, oy - 9.5 * ky + 5, "9,5 V", 13, False, "end")
    f.t(X(t[1]) - 34, oy + 44, "", 12)
    f.pane(656, 0, 344, 380, "Đọc đồ thị", "grey")
    y = 66
    for n, c, s in ((1, "#1D4ED8", "Cổng được nạp qua ngưỡng V_GS(th) ≈ 1,9 V; MOSFET bắt đầu dẫn."),
                    (2, "#C2410C", "Miller plateau: V_GS đứng yên, V_DS rơi xuống. Đoạn này quyết định tốc độ sườn."),
                    (3, "#15803D", "Nạp tiếp tới 9,5 V để R_DS(on) xuống nhỏ nhất.")):
        f.num(680, y, n, c); y = f.para(706, y + 5, s, 14.5, 278) + 20
    f.t(672, y + 4, "Sườn V_DS ≈ Q_gd / I = 268 ns", 15, True, color="#C2410C")
    f.para(672, y + 30, "Nạp đủ 41 nC mất 1,64 µs, ngắn hơn thời gian bơm gate 2,5 µs của DRV8701E.", 14.5, 312)
    f.save("gate")


def highside():
    f = R(1000, 372)
    for i, (t, c) in enumerate((("Vấn đề: cực S của Q2 không nằm ở GND", "red"), ("Cách của DRV8701E: charge pump", "green"), ("Cách của IR2184: bootstrap", "grey"))):
        f.pane(i * 338, 0, 324, 372, t, c, 15)
    def leg(x0, on):
        f.wire([(x0, 62), (x0, 92)]); f.nmos(x0, 136, "on" if on else None); f.wire([(x0, 180), (x0, 224)], w=3.4, color=INK)
        f.wire([(x0, 224), (x0 + 48, 224)], w=3, color=INK); f.t(x0 + 54, 229, "motor", 14, color=MUTED)
        f.t(x0 + 10, 70, "VM = 24 V", 15, True, color=RED); f.t(x0 + 38, 141, "Q2", 16, True)
    leg(190, True); f.t(200, 206, "S ≈ 24 V", 15, True, color=ORG)
    f.wire([(66, 136), (146, 136)], "ctrl"); f.t(62, 126, "G cần", 14, True, color=BLU); f.t(62, 160, "≈ 33,5 V", 16, True, color=BLU)
    f.para(16, 280, "Khi Q2 dẫn, cực S bị kéo lên gần 24 V. Muốn V_GS = 9,5 V thì cổng phải cao hơn nguồn: 24 + 9,5 = 33,5 V. MCU hay nguồn 12 V không làm được.", 14.5, 294)
    leg(566, True)
    f.card(360, 84, 92, 104, "VCP", "VM + 9,5 V", "green", 18, 13); f.a([(452, 136), (520, 136)], "green")
    f.t(360, 214, "C22 bơm, C23 chứa", 13.5, color=MUTED)
    f.para(354, 280, "Tụ C22 được nạp rồi “đội” lên trên VM hàng trăm nghìn lần mỗi giây, đổ vào C23. Luôn có sẵn áp cao nên Q2 dẫn liên tục được, kể cả duty 100 %.", 14.5, 294)
    leg(896, None)
    f.card(700, 100, 76, 40, "12 V", "", "grey", 15); f.wire([(738, 100), (738, 78), (800, 78)], w=2.4, color=INK)
    f.raw(f'<path d="M782 66 L804 78 L782 90Z" fill="{INK}"/><path d="M805 65 V91" stroke="{INK}" stroke-width="3"/>')
    f.wire([(806, 78), (826, 78), (826, 136), (860, 136)], w=2.4, color=INK); f.cap(826, 136, 224, False); f.wire([(826, 224), (896, 224)], w=2.4, color=INK); f.dot(826, 136, "ctrl")
    f.t(798, 186, "C", 15, True, "end")
    f.para(692, 280, "Tụ C chỉ được nạp khi MOSFET dưới dẫn. Nếu MOSFET trên dẫn mãi thì tụ cạn dần, nên không giữ duty 100 % được lâu.", 14.5, 294)
    f.save("highside")


def motor():
    f = R(1000, 432)
    f.pane(0, 0, 470, 432, "Vì sao motor quay", "orange"); f.pane(486, 0, 514, 432, "Mạch tương đương của motor", "purple")
    cx, cy = 236, 176
    f.raw(f'<path d="M58 106 H118 A104 104 0 0 0 118 246 H58Z" fill="#FCA5A5" stroke="#B91C1C" stroke-width="2"/><path d="M414 106 H354 A104 104 0 0 1 354 246 H414Z" fill="#93C5FD" stroke="#1D4ED8" stroke-width="2"/>')
    f.t(84, 184, "N", 26, True, "middle", "#7F1D1D"); f.t(388, 184, "S", 26, True, "middle", "#1E3A8A")
    f.raw(f'<circle cx="{cx}" cy="{cy}" r="82" fill="#F8FAFC" stroke="{INK}" stroke-width="2.4"/>')
    # B hướng sang phải; cạnh trái dòng đi ra (·) chịu lực lên, cạnh phải dòng đi vào (×) chịu lực xuống -> quay theo chiều kim đồng hồ
    for xx, sgn, d in ((cx - 56, "·", -1), (cx + 56, "×", 1)):
        f.wire([(xx, cy + 20 * d), (xx, cy + 74 * d)], "ctrl", True, 3.8, color=GRN)
        f.t(xx + 13 * d, cy + 64 * d + (6 if d > 0 else 4), "F", 18, True, "start" if d > 0 else "end", GRN)
        f.raw(f'<circle cx="{xx}" cy="{cy}" r="15" fill="#FED7AA" stroke="#C2410C" stroke-width="2.4"/>')
        if sgn == "·":
            f.raw(f'<circle cx="{xx}" cy="{cy}" r="4.5" fill="#C2410C"/>')
        else:
            f.raw(f'<path d="M{xx - 8} {cy - 8} L{xx + 8} {cy + 8} M{xx + 8} {cy - 8} L{xx - 8} {cy + 8}" stroke="#C2410C" stroke-width="2.6"/>')
    for yy in (cy - 48, cy + 48):
        f.wire([(122, yy), (148, yy)], w=1.8, color="#64748B", arrow=True); f.wire([(324, yy), (350, yy)], w=1.8, color="#64748B", arrow=True)
    f.t(130, cy - 56, "B", 15, True, "middle", GRY)
    f.raw(f'<path d="M{cx - 17} {cy + 10} A 20 20 0 1 1 {cx + 14} {cy + 14}" fill="none" stroke="{GRN}" stroke-width="3"/>'); f.arrow((cx + 19, cy + 5), (cx + 11, cy + 17), GRN, 12)
    f.para(16, 300, "Dây có dòng nằm trong từ trường chịu lực F. Hai cạnh khung dây chịu lực ngược nhau nên rotor quay. Chổi than và cổ góp đảo dòng đúng lúc để lực luôn đẩy cùng một chiều.", 14.5, 438)
    f.t(16, 410, "Mô-men tỉ lệ với dòng:  T = Kt · I", 16, True, color="#C2410C")
    # mạch tương đương
    x0, x1, yt, yb = 530, 958, 92, 222
    f.wire([(x0, yt), (x1, yt)], w=3, color=INK); f.wire([(x0, yb), (x1, yb)], w=3, color=INK); f.wire([(x1, yt), (x1, yb)], w=3, color=INK)
    f.res(640, yt, False, 66); f.t(640, yt - 21, "R = 1,1 Ω", 15, True, "middle"); f.ind(742, yt, 4); f.t(790, yt - 21, "L = 0,9 mH", 15, True, "middle")
    f.raw(f'<circle cx="{x1}" cy="157" r="31" fill="#FFF7ED" stroke="#C2410C" stroke-width="2.6"/>'); f.t(x1, 164, "E", 22, True, "middle", "#C2410C")
    f.t(x1 - 40, 180, "sức phản điện", 13.5, True, "end", "#C2410C"); f.t(x1 - 40, 198, "E = Ke · ω", 14, False, "end")
    for yy in (yt, yb):
        f.raw(f'<circle cx="{x0}" cy="{yy}" r="7" fill="white" stroke="{INK}" stroke-width="2.6"/>')
    f.t(x0, 163, "V", 22, True, "middle", RED); f.a([(556, yt + 22), (604, yt + 22)], "orange"); f.t(580, yt + 42, "I", 16, True, "middle", ORG)
    f.rect(502, 246, 482, 40, "#EEF0FF", 8); f.t(743, 272, "V = R·I + L·(dI/dt) + E", 19, True, "middle", PUR)
    y = f.para(502, 314, "Đứng yên: E = 0, dòng lớn nhất = 24 / 1,1 ≈ 21,8 A.", 14.5, 484)
    y = f.para(502, y + 2, "Quay càng nhanh, E càng lớn, dòng càng nhỏ.", 14.5, 484)
    y = f.para(502, y + 2, "E > V: dòng đổi chiều, motor trở thành máy phát.", 14.5, 484, "#B91C1C", bold=True)
    f.t(502, 418, "R, L của loại cuộn 25 V theo catalog Tamagawa, chưa đo trên motor thật.", 13, color=MUTED)
    f.save("motor")


def states():
    f = R(1000, 806)
    data = [("Quay thuận", "EN 1, PH 1", {1, 4}, "fwd", "Q2 và Q6 dẫn, dòng đi từ VM qua motor xuống GND.", "green", ()),
            ("Quay nghịch", "EN 1, PH 0", {2, 3}, "rev", "Q5 và Q4 dẫn, áp trên motor đảo dấu.", "green", ()),
            ("Phanh, slow decay", "EN 0", {2, 4}, "slow", "Hai FET dưới dẫn, dòng chạy vòng trong motor.", "blue", ()),
            ("Dead time", "khoảng 380 ns", {4}, "slow", "Q2 vừa tắt, Q4 chưa mở: dòng đi qua body diode của Q4.", "orange", (2,)),
            ("Thả trôi (coast)", "nSLEEP 0", set(), "coast", "Cả bốn FET tắt, dòng dư chạy qua body diode về VM.", "orange", (2, 3)),
            ("CẤM: chập nguồn", "shoot-through", {1, 2}, "short", "Q2 và Q4 cùng dẫn: VM nối thẳng xuống GND.", "red", ())]
    for i, (t, lg, on, fl, note, col, body) in enumerate(data):
        X, Y = (i % 3) * 338, (i // 3) * 406
        f.pane(X, Y, 324, 396, t, col, 16); f.pill(X + 312, Y + 18, lg, col, 12.5, "end")
        f.hbridge(X + 41, Y + 62, .67, on, fl, body, dash="15 9" if body else None)
        f.para(X + 16, Y + 346, note, 14.5, 294)
    f.save("states")


def pwm():
    """Dòng motor xác lập với PWM slow decay: V=24, D=0,6, f=20 kHz, L=0,9 mH."""
    f = R(1000, 420)
    V, D, T, L, R_, Ia = 24, .6, 50, .9e-3, 1.1, 3.9
    dI = V * D * (1 - D) * T * 1e-6 / L
    ox, k = 92, 5.4
    f.pane(0, 0, 690, 420, "PWM 20 kHz, duty 60 %", "blue")
    def lane(y, name, c):
        f.raw(f'<path d="M{ox} {y} H{ox + 575}" stroke="#CBD5E1" stroke-width="1.4"/>'); f.t(ox - 12, y - 18, name, 15, True, "end", c)
    lane(118, "EN", BLU); lane(222, "V motor", RED); lane(372, "I motor", ORG)
    en, vm, im = [], [], []
    for n in range(2):
        a, b, c = ox + n * T * k, ox + (n + D) * T * k, ox + (n + 1) * T * k
        f.rect(a, 62, b - a, 318, "#FFEDD5", op=.55)
        en += [(a, 118), (a, 74), (b, 74), (b, 118), (c, 118)]; vm += [(a, 222), (a, 150), (b, 150), (b, 222), (c, 222)]
        im += [(a, 318), (b, 268), (c, 318)]
    f.line(en, BLU); f.line(vm, RED); f.line(im, ORG, 3.4)
    f.line([(ox, 222 - 72 * D), (ox + 560, 222 - 72 * D)], RED, 1.8, "7 5"); f.t(ox + 556, 222 - 72 * D - 6, "trung bình 14,4 V", 13.5, True, "end", RED)
    f.line([(ox, 293), (ox + 560, 293)], "#9A3412", 1.5, "6 5"); f.t(ox + 548, 340, f"gợn ΔI ≈ {dI:.2f} A".replace(".", ","), 15, True, "end", "#9A3412")
    f.t(ox + D * T * k / 2, 404, "bật 30 µs", 13.5, True, "middle", "#9A3412"); f.t(ox + (D + .2) * T * k, 404, "tắt 20 µs", 13.5, True, "middle", GRY)
    f.pane(706, 0, 294, 420, "Ý nghĩa", "grey")
    y = f.para(722, 66, "MCU bật tắt EN rất nhanh. Motor chỉ cảm nhận điện áp trung bình:", 14.5, 262)
    f.t(853, y + 12, "V_tb = D × VM", 18, True, "middle", RED)
    y = f.para(722, y + 50, "Cuộn cảm giữ dòng gần như phẳng. Độ gợn:", 14.5, 262)
    f.t(853, y + 10, "ΔI = VM·D·(1−D) / (L·f)", 16, True, "middle", "#9A3412")
    f.para(722, y + 46, f"Với L = 0,9 mH, gợn lớn nhất 0,33 A ở D = 50 %, khoảng 9 % dòng định mức 3,9 A.", 14.5, 262)
    f.save("pwm")
    return dI


def quadrants():
    f = R(1000, 648)
    cx, cy = 500, 316
    Q = [(1, 512, 20, "green", "Góc 1: chạy thuận", "fwd", {1, 4}, "Tốc độ +, mô-men +", "D·VM > E. Nguồn cấp điện cho motor.", "motor"),
         (2, 20, 20, "orange", "Góc 2: hãm khi đang quay thuận", "regen", {1, 4}, "Tốc độ +, mô-men −", "D·VM < E. Motor phát điện, dòng chạy ngược lên VM.", "máy phát"),
         (3, 20, 330, "green", "Góc 3: chạy nghịch", "rev", {2, 3}, "Tốc độ −, mô-men −", "PH = 0, D·VM > |E|. Nguồn cấp điện cho motor.", "motor"),
         (4, 512, 330, "orange", "Góc 4: hãm khi đang quay nghịch", "coast", {2, 3}, "Tốc độ −, mô-men +", "PH = 0, D·VM < |E|. Năng lượng lại chạy về VM.", "máy phát")]
    for n, x, y, c, t, fl, on, a, b, m in Q:
        col, bg = P[c]
        f.rect(x, y, 468, 290, bg, 12, col, 1.4, .55)
        f.t(x + 16, y + 30, t, 17.5, True, color=col)
        f.hbridge(x + 18, y + 58, .58, on, fl, label=False)
        f.t(x + 246, y + 92, a, 15.5, True)
        yy = f.para(x + 246, y + 120, b, 14.5, 208)
        f.pill(x + 246, yy + 12, m, c, 13.5, "start", True)
    # trục
    f.raw(f'<path d="M{cx - 2} 640 V6 M8 {cy + 4} H992" stroke="{INK}" stroke-width="2.4"/>'); f.arrow((cx - 2, 630), (cx - 2, 6), INK, 13); f.arrow((8, cy + 4), (992, cy + 4), INK, 13)
    f.rect(cx - 52, 0, 100, 24, "white", 6, LINE); f.t(cx - 2, 17, "tốc độ ω", 14.5, True, "middle")
    f.rect(872, cy + 10, 118, 24, "white", 6, LINE); f.t(931, cy + 27, "mô-men T (dòng I)", 12.5, True, "middle")
    f.save("quadrants")


def regen():
    f = R(1000, 318)
    f.pane(0, 0, 1000, 318, "Khi hãm, năng lượng đi về đâu", "orange")
    y, yb = 118, 246
    f.wire([(80, y), (920, y)]); f.wire([(80, yb), (920, yb)], "gnd")
    f.flow([(860, y), (436, y), (436, yb)], at=(.35, .8)); f.flow([(640, y), (640, yb)], at=(.2,), color="#F87171")
    f.card(26, 146, 108, 72, "Nguồn 24 V", "bench", "grey", 15, 13, fill="#F1F5F9"); f.wire([(80, y), (80, 146)]); f.wire([(80, 218), (80, yb)], "gnd")
    f.hmos(250, y, "off"); f.t(250, 72, "Q1 + U1 đã ngắt", 14.5, True, "middle", GRY)
    f.raw(f'<path d="M318 {y - 15} L348 {y + 15} M348 {y - 15} L318 {y + 15}" stroke="{RED}" stroke-width="6" stroke-linecap="round"/>')
    f.cap(436, y, yb); f.t(470, 176, "C1, C2", 15.5, True); f.t(470, 195, "660 µF", 14, color=MUTED); f.t(470, 213, "VM tăng dần", 14, True, color=ORG)
    f.res(640, 152, L=44); f.t(662, 150, "R hãm", 15, True); f.t(662, 168, "đốt thành nhiệt", 13.5, color=MUTED); f.begin(640, 212, .72); f.nmos(0, 0, "on"); f.end(); f.t(672, 218, "Q3", 15, True)
    f.card(790, 146, 72, 72, "Cầu H", "", "purple", 15); f.wire([(826, y), (826, 146)]); f.wire([(826, 218), (826, yb)], "gnd")
    f.motor(934, 182, 30); f.wire([(862, 172), (900, 172)], w=3, color=INK); f.wire([(862, 194), (900, 194)], w=3, color=INK)
    f.a([(896, 158), (868, 158)], "orange")
    f.t(20, 296, "Nguồn không nhận lại được vì Q1 chặn ngược. Tụ chứa được khoảng 0,068 J khi VM lên 27,95 V; phần còn lại phải đốt ở R hãm.", 14.5)
    f.save("regen")


def chop():
    """Motor bị kẹt (E = 0): dòng tăng tới ICHOP = 5 A, driver nghỉ 25 µs, lặp lại."""
    f = R(1000, 430)
    V, Rm, L, dt = 24, 1.1, .9e-3, .5e-6
    i = t = 0; off = -1; pts = []; seg = []
    while t < 420e-6:
        on = off <= 0
        i += ((V if on else 0) - Rm * i) / L * dt
        if on and i >= 5: off = 25e-6; seg.append((t, t + 25e-6))
        elif not on: off -= dt
        t += dt; pts.append((t * 1e6, i))
    ox, kx = 84, 1.38
    f.pane(0, 0, 690, 430, "Motor bị kẹt: driver tự cắt dòng ở 5 A (tính toán)", "red")
    Y = lambda a: 262 - a * 34
    for a, b in seg:
        f.rect(ox + a * 1e6 * kx, 62, min(25, 420 - a * 1e6) * kx, 320, "#DBEAFE", op=.8)
    f.axes(ox, 262, 592, 200, "", "dòng motor"); f.line([(ox, Y(5)), (ox + 580, Y(5))], RED, 1.6, "7 5"); f.t(ox - 8, Y(5) + 5, "5 A", 14, True, "end", RED)
    f.line([(ox + a * kx, Y(b)) for a, b in pts[::2]], ORG, 3.4)
    f.t(ox - 8, 346, "SNSOUT", 13.5, True, "end", BLU)
    s = [(ox, 318)]
    for a, b in seg:
        s += [(ox + a * 1e6 * kx, 318), (ox + a * 1e6 * kx, 362), (ox + min(b * 1e6, 420) * kx, 362), (ox + min(b * 1e6, 420) * kx, 318)]
    f.line(s, BLU, 2.8)
    for v in (0, 100, 200, 300, 400):
        f.t(ox + v * kx, 402, f"{v}", 13, False, "middle", MUTED)
    f.t(ox + 580, 420, "thời gian (µs)", 13, True, "end", MUTED)
    f.pane(706, 0, 294, 430, "Cách đọc", "grey")
    y = f.para(722, 66, "1. Dòng tăng vì motor đứng yên, E = 0.", 14.5, 262)
    y = f.para(722, y + 6, "2. Áp trên R14 × 20 chạm VREF: driver chuyển sang phanh 25 µs (vùng xanh).", 14.5, 262)
    y = f.para(722, y + 6, "3. Hết 25 µs, driver bật lại.", 14.5, 262)
    f.rect(722, y + 6, 262, 76, "#FDECEC", 8); f.t(853, y + 34, "I = (VREF − 0,05) / (20·R14)", 15, True, "middle", "#B91C1C")
    f.t(853, y + 62, "2,05 V → 5 A;  3,3 V → 8,1 A", 14, False, "middle")
    f.para(722, y + 112, "Nếu không cắt, dòng sẽ lên 21,8 A.", 14.5, 262, bold=True)
    f.save("chop")
    return seg[1][0] - seg[0][1]


def encoder():
    f = R(1000, 372)
    f.pane(0, 0, 640, 372, "Hai kênh A, B lệch nhau 90°", "teal")
    def sq(y, ph, x0, n, q, c, h=46, inv=False):
        pts = []; lv = lambda k: ((k + ph) // 2) % 2
        for k in range(n + 1):
            v = lv(k); yy = y - h * v
            if k: pts.append((x0 + k * q, pts[-1][1]))
            pts.append((x0 + k * q, yy))
        f.line(pts[:-1], c, 3.4)
    q = 30
    f.t(20, 72, "Quay thuận: A sớm hơn B", 15, True, color=GRN)
    f.t(20, 118, "A", 17, True, color=BLU); sq(126, 2, 48, 18, q, BLU); f.t(20, 184, "B", 17, True, color=ORG); sq(192, 1, 48, 18, q, ORG)
    for k in range(1, 18):
        f.line([(48 + k * q, 76), (48 + k * q, 196)], "#CBD5E1", 1, "3 4"); f.t(48 + k * q, 212, str(k), 12, False, "middle", MUTED)
    f.t(20, 246, "Quay nghịch: B sớm hơn A", 15, True, color="#B91C1C")
    f.t(20, 284, "A", 17, True, color=BLU); sq(292, 1, 48, 18, q, BLU, 34); f.t(20, 338, "B", 17, True, color=ORG); sq(346, 2, 48, 18, q, ORG, 34)
    f.pane(656, 0, 344, 372, "Từ xung ra tốc độ", "grey")
    y = f.para(672, 66, "Timer của STM32 đếm cả 4 cạnh trong mỗi chu kỳ (chế độ ×4):", 14.5, 312)
    f.t(828, y + 10, "1000 × 4 = 4000 xung / vòng", 17, True, "middle", "#0F766E")
    y = f.para(672, y + 44, "Mỗi xung ứng với 0,09° góc trục. Kênh nào đi trước cho biết chiều quay.", 14.5, 312)
    f.rect(672, y + 2, 312, 42, "#E7F6F3", 8); f.t(828, y + 29, "rpm = ΔN × 60 / (4000 × Δt)", 16, True, "middle", "#0F766E")
    f.para(672, y + 74, "Ở 3000 rpm, mỗi kênh có tần số 50 kHz.", 14.5, 312)
    f.save("encoder")


def loop():
    f = R(1000, 372)
    y = 124
    f.rect(118, 36, 440, 168, "#EEF0FF", 12, "#A5B4FC", 1.4, .6); f.t(130, 58, "Firmware trên STM32 (đề xuất, chưa viết)", 14, True, color=PUR)
    f.rect(574, 36, 412, 168, "#E9F8EF", 12, "#86EFAC", 1.4, .6); f.t(586, 58, "Board cầu H", 14, True, color=GRN)
    f.t(10, y - 14, "tốc độ đặt", 14, True); f.a([(8, y), (138, y)])
    for x in (156, 342):
        f.raw(f'<circle cx="{x}" cy="{y}" r="17" fill="white" stroke="{PUR}" stroke-width="2.4"/>'); f.t(x, y + 6, "Σ", 18, True, "middle", PUR)
    f.a([(173, y), (200, y)]); f.card(204, y - 28, 94, 56, "PI tốc độ", "", "purple", 15); f.a([(298, y), (322, y)]); f.t(311, y - 34, "dòng đặt", 12.5, True, "middle", MUTED)
    f.a([(359, y), (386, y)]); f.card(390, y - 28, 94, 56, "PI dòng", "", "purple", 15); f.a([(484, y), (598, y)]); f.t(522, y - 36, "duty, chiều", 12.5, True, "middle", BLU)
    f.card(602, y - 32, 168, 64, "DRV8701E + cầu H", "tự cắt ở mức VREF", "green", 15, 13); f.a([(770, y), (818, y)], "power"); f.motor(866, y, 32)
    f.card(924, y - 24, 56, 48, "ENC", "", "teal", 14)
    f.wire([(686, y + 32), (686, 262), (342, 262)], "sense"); f.a([(342, 262), (342, y + 19)], "sense"); f.t(520, 254, "dòng đo: SO → ISENSE_ADC", 14, True, "middle", GRN)
    f.wire([(952, y + 24), (952, 306), (156, 306)], "ctrl", color=P["teal"][0]); f.a([(156, 306), (156, y + 19)], "teal"); f.t(520, 298, "tốc độ đo: encoder → U8 → TIM4", 14, True, "middle", P["teal"][0])
    f.t(168, y + 30, "−", 20, True); f.t(354, y + 30, "−", 20, True)
    f.para(8, 340, "Vòng trong giữ dòng (mô-men) và phản ứng nhanh. Vòng ngoài giữ tốc độ và phản ứng chậm hơn.", 15, 980)
    f.save("loop")


if __name__ == "__main__":
    options(); rlc(); diode(); mosfet(); gate(); highside(); motor(); states(); quadrants(); regen(); encoder(); loop()
    print("ripple", pwm()); print("t_on khi cắt dòng", chop())
