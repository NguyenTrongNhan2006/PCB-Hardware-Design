"""Hình block diagram (phần 01) và hình giải thích schematic (phần 02) của báo cáo. Chạy: python3 scripts/draw_report_design.py"""
from math import exp

from report_kit import C, INK, LINE, MUTED, P, R

GRN, GRY, ORG, PUR, BLU, RED, TEA = "#15803D", "#64748B", "#EA580C", "#4338CA", "#2563EB", "#DC2626", "#0F766E"


def block():
    f = R(1000, 648)
    y = 84  # tâm hàng công suất
    f.wire([(104, y), (704, y)], w=6); f.wire([(640, y), (640, 176), (60, 176)], w=4.5)
    for x in (60, 194, 346, 462):
        f.wire([(x, 176), (x, 206)], "power", True, 3.4)
    f.wire([(640, 176), (640, 296), (696, 296)], "power", True, 3.4)
    for x, yy in ((640, y), (640, 176), (194, 176), (346, 176), (462, 176)):
        f.dot(x, yy)
    def blk(x, yy, w, h, t, s, c, tag, size=16):
        f.card(x, yy, w, h, t, s, c, size, 13, dy=4); f.pill(x + w / 2, yy - 3, tag, c, 11.5, solid=True)
    f.card(4, 46, 100, 76, "Nguồn 24 V", "bench,\nhạn dòng", "grey", 15, 13)
    blk(134, 46, 116, 76, "Bảo vệ", "cầu chì F1,\nTVS D1", "red", "01")
    blk(280, 46, 130, 76, "Ideal diode", "U1 + Q1, chặn\nngược cực", "red", "01a")
    blk(440, 46, 140, 76, "Tụ bulk + TVS", "C1, C2 660 µF,\nD3", "red", "01")
    f.pill(640, 60, "VM", "red", 15, solid=True)
    blk(704, 46, 140, 76, "Cầu H", "Q2, Q4, Q5, Q6", "green", "h_bridge", 18)
    f.wire([(844, 72), (890, 72)], w=3, color=INK); f.wire([(844, 96), (890, 96)], w=3, color=INK); f.motor(926, y, 36)
    f.t(926, 30, "Motor DC", 15, True, "middle")
    # hàng nguồn phụ
    blk(4, 210, 112, 70, "Đo VM", "R12, R13", "teal", "02")
    blk(138, 210, 120, 70, "Mạch hãm", "U5, U6, Q3\n+ R hãm ngoài", "orange", "06")
    blk(296, 210, 100, 70, "Buck 12 V", "U2", "purple", "03"); blk(412, 210, 100, 70, "Buck 5 V", "U3", "purple", "04")
    blk(530, 210, 92, 70, "LDO 3,3 V", "U4", "purple", "05", 15)
    f.a([(296, 245), (262, 245)], "purple"); f.t(278, 236, "12V", 11.5, True, "middle", PUR); f.a([(512, 245), (528, 245)], "purple", 2)
    f.t(462, 300, "5 V → encoder, U4", 12.5, False, "middle", MUTED); f.t(576, 300, "3,3 V → U5, U8", 12.5, False, "middle", MUTED)
    # driver
    f.card(752, 160, 92, 40, "R14 shunt", "", "green", 14); f.wire([(798, 122), (798, 160)], "gnd", w=4)
    blk(700, 250, 144, 92, "DRV8701E", "U7, lái gate,\nđo và cắt dòng", "blue", "gate_driver", 18)
    f.a([(726, 236), (726, 126)], "ctrl", 3); f.t(718, 148, "GH, GL", 12.5, True, "end", BLU); f.a([(798, 200), (798, 236)], "sense", 3); f.t(806, 222, "SP, SN", 12.5, True, color=GRN)
    # encoder
    f.raw(f'<path d="M926 120 V178" stroke="{INK}" stroke-width="5" stroke-dasharray="9 5"/>'); f.t(934, 152, "trục", 12.5, color=MUTED)
    f.card(872, 180, 108, 52, "Encoder", "A, B (5 V)", "cyan", 15, 12.5); f.a([(926, 232), (926, 268)], "sense", 3)
    blk(872, 278, 108, 64, "Lọc + Schmitt", "U8, ra 3,3 V", "cyan", "mcu_io", 14)
    blk(560, 336, 88, 52, "NTC", "TH1", "cyan", "mcu_io", 14)
    # MCU
    f.rect(4, 500, 976, 104, "#E8F0FE", 12, "#1D4ED8", 2); f.t(492, 570, "Board STM32F407VET6 (board rời, nối qua header J4)", 20, True, "middle", "#1D4ED8")
    f.t(492, 592, "Đọc cảm biến, tính vòng điều khiển, xuất PWM", 14.5, False, "middle", "#334155")
    for x, s in ((60, "ADC_IN2"), (198, "GPIO PE8"), (604, "ADC_IN3"), (722, "TIM1, GPIO, DAC"), (834, "ADC, BKIN"), (936, "TIM4")):
        f.t(x, 522, s, 12.5, True, "middle", "#1D4ED8")
    f.a([(60, 280), (60, 498)], "sense", 3); f.t(68, 396, "VM_SENSE", 13, True, color=GRN)
    f.a([(198, 280), (198, 498)], "sense", 3); f.t(206, 396, "BRAKE_ON", 13, True, color=GRN)
    f.a([(604, 388), (604, 498)], "sense", 3); f.t(596, 446, "NTC_ADC", 13, True, "end", GRN)
    f.a([(740, 498), (740, 346)], "ctrl", 3.4); f.a([(800, 342), (800, 498)], "sense", 3.4); f.a([(926, 342), (926, 498)], "sense", 3)
    for i, s in enumerate(("PWM_EN", "DIR_PH", "nSLEEP", "VREF")):
        f.t(730, 394 + i * 19, s, 13, True, "end", BLU)
    for i, s in enumerate(("ISENSE", "nFAULT", "SNSOUT")):
        f.t(810, 404 + i * 19, s, 13, True, color=GRN)
    f.t(918, 446, "ENC", 13, True, "end", GRN)
    # chú giải
    for x, c, s in ((20, RED, "đường công suất"), (236, BLU, "lệnh từ MCU"), (420, GRN, "tín hiệu đo về MCU"), (656, PUR, "nguồn phụ")):
        f.raw(f'<path d="M{x} 631 H{x + 34}" stroke="{c}" stroke-width="5"/>'); f.t(x + 44, 636, s, 14)
    f.save("block")


def powertree():
    f = R(1000, 372)
    def n(x, y, w, v, s, c, h=56):
        f.card(x, y, w, h, v, s, c, 17, 13)
    n(4, 150, 120, "24 V", "nguồn bench", "grey"); f.a([(124, 178), (164, 178)], "power", 3.4); n(168, 150, 130, "VM", "sau ideal diode", "red")
    rows = ((8, "VM trực tiếp", "cầu H, R hãm, chân VM của U7", "red", None), (84, "12 V", "U2, LMR51606", "purple", "U6: cấp gate cho Q3 của mạch hãm"),
            (160, "5 V", "U3, LMR51606", "purple", None), (288, "U7 tự tạo", "ngay trong DRV8701E", "blue", None))
    f.wire([(298, 178), (330, 178)], w=3.4); f.wire([(330, 36), (330, 316)], w=3.4)
    for y, v, s, c, use in rows:
        f.a([(330, y + 28), (366, y + 28)], "power", 3)
        if v == "VM trực tiếp":
            n(370, y, 270, v, s, c)
        else:
            n(370, y, 160, v, s, c)
    f.a([(530, 112), (566, 112)], "purple"); f.card(570, 90, 420, 44, "Cấp gate cho Q3 của mạch hãm (U6)", "", "grey", 14.5)
    f.wire([(530, 188), (548, 188)], w=2.4, color=PUR); f.wire([(548, 176), (548, 240)], w=2.4, color=PUR)
    f.a([(548, 176), (566, 176)], "purple"); f.card(570, 154, 420, 44, "Encoder và pull-up R26, R27", "", "grey", 14.5)
    f.a([(548, 240), (566, 240)], "purple"); f.card(570, 212, 130, 56, "3,3 V", "U4, LDO", "purple", 17, 13)
    f.a([(700, 240), (732, 240)], "purple"); f.card(736, 218, 254, 44, "U5, U8, NTC, R24, R25", "", "grey", 14.5)
    f.a([(530, 316), (566, 316)], "ctrl"); f.card(570, 288, 420, 56, "VCP = VM + 9,5 V;  AVDD 4,8 V;  DVDD 3,3 V", "gate của Q2, Q5 và mạch trong IC", "grey", 14.5, 13)
    f.save("powertree")


def fsm():
    f = R(1000, 470)
    def st(x, y, w, t, s, c, h=86):
        col, bg = P[c]
        f.rect(x, y, w, h, bg, 26, col, 2.4); f.t(x + w / 2, y + 33, t, 18, True, "middle", col)
        for i, l in enumerate(s.split("\n")):
            f.t(x + w / 2, y + 54 + i * 18, l, 13.5, False, "middle", "#334155")
    f.raw(f'<circle cx="30" cy="103" r="11" fill="{INK}"/>'); f.a([(41, 103), (76, 103)], "grey", 2.6)
    f.t(4, 78, "có nguồn", 13, False, "start", MUTED)
    st(80, 60, 190, "SLEEP", "nSLEEP = 0\n4 FET tắt", "grey"); st(430, 60, 190, "READY", "nSLEEP = 1, EN = 0\nmotor bị phanh giữ", "blue")
    st(780, 60, 200, "RUN", "EN = PWM, PH = chiều\nvòng dòng + tốc độ", "green")
    st(780, 300, 200, "HÃM", "giảm duty từ từ\ntheo dõi VM", "orange"); st(250, 300, 210, "FAULT", "nSLEEP = 0, 4 FET tắt\nbáo lỗi", "red")
    f.a([(270, 103), (426, 103)], "blue", 2.8); f.t(348, 74, "VM đúng dải,", 13.5, True, "middle"); f.t(348, 92, "chờ ≥ 1 ms", 13.5, True, "middle")
    f.a([(620, 103), (776, 103)], "green", 2.8); f.t(698, 92, "có lệnh chạy", 13.5, True, "middle")
    f.a([(880, 146), (880, 296)], "orange", 2.8); f.t(868, 214, "dừng", 13.5, True, "end"); f.t(868, 232, "hoặc đảo chiều", 13.5, True, "end")
    f.a([(780, 343), (560, 343), (560, 150)], "blue", 2.8); f.t(572, 326, "tốc độ gần 0", 13.5, True)
    f.wire([(500, 146), (500, 318)], w=2.6, color=RED, dash="8 5"); f.a([(500, 318), (464, 318)], "red", 2.6)
    f.wire([(780, 372), (470, 372)], w=2.6, color=RED, dash="8 5"); f.a([(480, 372), (464, 372)], "red", 2.6)
    f.t(490, 196, "nFAULT = 0,", 13.5, True, "end", "#B91C1C"); f.t(490, 214, "VM quá cao,", 13.5, True, "end", "#B91C1C"); f.t(490, 232, "FET quá nóng", 13.5, True, "end", "#B91C1C")
    f.t(620, 393, "từ HÃM và RUN cũng vậy", 13, False, "middle", "#B91C1C")
    f.a([(250, 343), (175, 343), (175, 150)], "grey", 2.8); f.t(164, 250, "hết lỗi và", 13.5, True, "end"); f.t(164, 268, "người dùng reset", 13.5, True, "end")
    f.para(4, 436, "FSM là đề xuất cho firmware, chưa viết. Lớp bảo vệ phần cứng (cắt dòng, mạch hãm, tự tắt khi lỗi) vẫn hoạt động kể cả khi firmware treo.", 14.5, 990)
    f.save("fsm")


def sheetmap():
    f = R(1000, 420)
    def sh(x, y, w, h, t, s, c, items):
        col, bg = P[c]
        f.rect(x, y, w, h, "white", 8, col, 2.2); f.raw(f'<path d="M{x} {y + 38} V{y + 8} a8 8 0 0 1 8 -8 H{x + w - 8} a8 8 0 0 1 8 8 V{y + 38}Z" fill="{col}"/>')
        f.t(x + 14, y + 25, t, 16.5, True, color="white"); f.t(x + w - 12, y + 25, s, 13, True, "end", "white")
        for i, l in enumerate(items):
            f.t(x + 14, y + 62 + i * 20.5, l, 13.8, maxw=w - 22)
    sh(4, 10, 380, 192, "Sheet gốc", "A3, 8 khung", "red", ("01 Ngõ vào và bảo vệ", "01a Ideal diode", "02 Đo VM", "03, 04, 05 Nguồn 12 V, 5 V, 3,3 V", "06 Mạch hãm", "07 Test point"))
    sh(676, 10, 320, 150, "mcu_io", "A4", "teal", ("Header J4 nối STM32", "Chia áp cho tín hiệu SO", "Encoder 5 V sang 3,3 V", "NTC đo nhiệt"))
    sh(4, 262, 320, 130, "gate_driver", "A4", "blue", ("U7 DRV8701E và tụ", "R20 chọn dòng gate", "Lọc VREF, pull-up báo lỗi"))
    sh(676, 262, 320, 130, "h_bridge", "A4", "green", ("Q2, Q4, Q5, Q6", "Shunt R14, NT1, NT2", "J3 ra motor"))
    f.a([(384, 60), (672, 60)], "sense", 3); f.t(528, 50, "VM_SENSE, BRAKE_ON", 13.5, True, "middle", GRN)
    f.a([(672, 130), (440, 130), (440, 300), (328, 300)], "ctrl", 3); f.t(556, 120, "PWM_EN, DIR_PH, nSLEEP, VREF", 13.5, True, "middle", BLU)
    f.a([(324, 332), (480, 332), (480, 156), (672, 156)], "sense", 3); f.t(490, 184, "ISENSE_SO, nFAULT, SNSOUT", 13.5, True, color=GRN)
    f.a([(324, 366), (672, 366)], "ctrl", 3); f.t(574, 356, "GH1, GL1, GH2, GL2", 13.5, True, "middle", BLU)
    f.a([(672, 388), (328, 388)], "sense", 3); f.t(574, 408, "SH1, SH2, SP, SN", 13.5, True, "middle", GRN)
    f.wire([(194, 202), (194, 258)], "power", True, 4.5); f.t(206, 236, "VM, +3V3, GND đi khắp các sheet", 13.5, True, color=RED)
    f.save("sheetmap")


def ideal():
    f = R(1000, 344)
    for i, (t, c, on) in enumerate((("Bình thường: dòng đi vào board", "green", 1), ("Cắm ngược cực", "red", 0), ("Motor trả dòng về", "orange", 0))):
        X = i * 338; f.pane(X, 0, 324, 344, t, c, 16)
        y = 108; yb = 236
        f.wire([(X + 44, y), (X + 290, y)], "power" if i != 1 else "gnd", w=4); f.wire([(X + 44, yb), (X + 290, yb)], "gnd" if i != 1 else "power", w=4)
        if on:
            f.flow([(X + 52, y), (X + 284, y)], at=(.14, .92))
        if i == 2:
            f.flow([(X + 288, y), (X + 214, y)], at=()); f.a([(X + 290, y - 22), (X + 236, y - 22)], "orange", 3)
        f.card(X + 16, 138, 58, 68, "24 V", "", "grey", 14, fill="#F1F5F9"); f.wire([(X + 44, y), (X + 44, 138)], "power" if i != 1 else "gnd", w=4); f.wire([(X + 44, 206), (X + 44, yb)], "gnd" if i != 1 else "power", w=4)
        f.t(X + 82, 156, "+" if i != 1 else "−", 20, True, "middle", RED if i != 1 else INK); f.t(X + 82, 202, "−" if i != 1 else "+", 20, True, "middle", INK if i != 1 else RED)
        f.hmos(X + 164, y, "on" if on else "off"); f.t(X + 164, 62, "Q1", 15, True, "middle")
        f.t(X + 124, y + 22, "S", 13, True, "middle", MUTED); f.t(X + 204, y + 22, "D", 13, True, "middle", MUTED)
        f.card(X + 126, 166, 76, 40, "U1", "", "blue", 15); f.wire([(X + 164, 152), (X + 164, 166)], "ctrl", w=2.6)
        f.card(X + 244, 138, 62, 68, "Board", "", "purple", 14); f.wire([(X + 276, y), (X + 276, 138)], w=4); f.wire([(X + 276, 206), (X + 276, yb)], "gnd", w=4)
        if not on:
            f.raw(f'<path d="M{X + 216} {y - 13} L{X + 240} {y + 13} M{X + 240} {y - 13} L{X + 216} {y + 13}" stroke="{RED}" stroke-width="5.5" stroke-linecap="round"/>' if i == 1 else
                  f'<path d="M{X + 92} {y - 13} L{X + 116} {y + 13} M{X + 116} {y - 13} L{X + 92} {y + 13}" stroke="{RED}" stroke-width="5.5" stroke-linecap="round"/>')
        f.para(X + 16, 272, ("U1 mở Q1, khi tải nhẹ chỉ sụt khoảng 20 mV. Ở 10 A, Q1 chỉ nóng tối đa 0,64 W; diode Schottky mất 6–7 W.",
                             "U1 không có nguồn nên Q1 tắt, body diode cũng bị phân cực ngược. Không có dòng vào board.",
                             "VM cao hơn nguồn. Khi áp trên Q1 đảo đến −11 mV, U1 tắt Q1. Năng lượng ở lại tụ và sang mạch hãm.")[i], 14.5, 296)
    f.save("ideal")


def buck():
    f = R(1000, 404)
    Vo, V, fs, L = 5.07, 24, 400e3, 33e-6
    D = Vo / V; dI = (V - Vo) * D / (fs * L)
    for i, (t, c) in enumerate((("Khóa trên dẫn: nạp năng lượng vào L", "green"), ("Khóa dưới dẫn: L nhả năng lượng", "blue"))):
        Y = i * 206; f.pane(0, Y, 480, 198, t, c, 15.5)
        y, yb = Y + 72, Y + 168
        xs = 156
        f.wire([(60, y), (420, y)], w=3, color=INK); f.wire([(60, yb), (420, yb)], "gnd", w=3)
        f.wire([(60, y), (60, yb)], w=3, color=INK); f.raw(f'<circle cx="60" cy="{(y + yb) / 2}" r="19" fill="white" stroke="{INK}" stroke-width="2.4"/>'); f.t(60, (y + yb) / 2 + 5, "VM", 13, True, "middle")
        f.wire([(xs + 40, y), (xs + 40, yb)], w=3, color=INK)
        if i == 0:
            f.flow([(60, (y + yb) / 2 - 20), (60, y), (420, y), (420, yb), (60, yb)], w=10, at=(.46, .93))
        else:
            f.flow([(xs + 40, yb), (xs + 40, y), (420, y), (420, yb), (xs + 40, yb)], w=10, at=(.12, .9))
        for sx, sy, on, vert in ((112, y, i == 0, False), (xs + 40, (y + yb) / 2, i == 1, True)):
            col = GRN if on else "#94A3B8"
            f.rect(sx - 21, sy - 15, 42, 30, "white", 6, col, 2.6); f.t(sx, sy + 5, "ON" if on else "OFF", 13, True, "middle", col)
        f.ind(252, y, 4); f.t(300, y - 20, "L2 33 µH", 13.5, True, "middle"); f.cap(366, y, yb, False); f.t(354, (y + yb) / 2 + 24, "C12", 13, True, "end")
        f.rect(408, y + 26, 24, 44, "#FFF7E8", 3, INK, 2); f.t(440, (y + yb) / 2 + 5, "tải", 13.5, True)
    f.pane(496, 0, 504, 404, "Dạng sóng của buck 5 V (tính toán)", "purple", 15.5)
    ox, T = 566, 190
    def base(y, n, c):
        f.raw(f'<path d="M{ox} {y} H{ox + 404}" stroke="#CBD5E1" stroke-width="1.4"/>'); f.t(ox - 10, y - 30, n, 14, True, "end", c)
    base(140, "V_SW", RED); base(252, "I_L", ORG)
    sw, il = [], []
    for n in range(2):
        a, b, e = ox + n * T, ox + (n + D) * T, ox + (n + 1) * T
        f.rect(a, 54, b - a, 200, "#DCFCE7", op=.8); sw += [(a, 140), (a, 72), (b, 72), (b, 140), (e, 140)]; il += [(a, 226), (b, 184), (e, 226)]
    f.line(sw, RED); f.line(il, ORG, 3.2); f.t(ox + D * T + 8, 84, "24 V", 13, True, color=RED)
    f.line([(ox, 140 - 68 * D), (ox + 388, 140 - 68 * D)], GRN, 1.8, "6 5"); f.t(ox + 388, 140 - 68 * D - 7, "trung bình 5 V", 13, True, "end", GRN)
    f.t(ox + 388, 180, f"ΔI ≈ {dI:.2f} A".replace(".", ","), 14, True, "end", "#9A3412")
    f.t(ox + D * T / 2, 272, f"{D / fs * 1e6:.2f} µs".replace(".", ","), 12.5, True, "middle", GRN); f.t(ox + T, 272, "chu kỳ 2,5 µs", 12.5, True, "start", MUTED)
    y = f.para(512, 306, "D = V_ra / V_vào = 5,07 / 24 ≈ 21 %. Cuộn cảm và tụ san phẳng xung thành điện áp đều.", 14.5, 470)
    f.para(512, y + 4, "Chân FB so áp chia từ R4/R5 với 0,8 V rồi tự chỉnh D: V_ra = 0,8 × (1 + R4/R5).", 14.5, 470)
    f.save("buck")
    return D, dI


def brake():
    """VM khi hãm: C = 660 µF, R hãm 10 Ω, dòng tái sinh giả định 1,5 A giảm về 0 trong 12 ms, tải nền 30 mA."""
    f = R(1000, 420)
    Cb, Rb, on_, off_ = 660e-6, 10, 27.95, 26.45
    v, on, dt, t, pts, seg = 24.0, False, 2e-6, 0, [], []
    t0 = 1.5e-3
    while t < 15e-3:
        ir = max(0, 1.5 * (1 - (t - t0) / 12e-3)) if t > t0 else 0
        dv = (ir - (.03 if t > t0 else 0) - (v / Rb if on else 0)) / Cb * dt
        v = max(24.0, v + dv)
        if not on and v >= on_: on = True; seg.append([t, None])
        if on and v <= off_: on = False; seg[-1][1] = t
        pts.append((t, v)); t += dt
    f.pane(0, 0, 664, 420, "VM khi motor bị hãm (tính với giả định)", "orange")
    ox, kx = 92, 36
    X = lambda s: ox + s * 1e3 * kx
    Y = lambda u: 262 - (u - 23.5) * 40
    for a, b in seg:
        f.rect(X(a), 56, X(b or 15e-3) - X(a), 300, "#FFEDD5", op=.95)
    f.axes(ox, 276, 552, 226); f.line([(X(a), Y(b)) for a, b in pts[::12]], RED, 3)
    for u, s, c in ((on_, "27,95 V: bật", ORG), (off_, "26,45 V: tắt", GRN), (24, "24 V", GRY)):
        f.line([(ox, Y(u)), (ox + 545, Y(u))], c, 1.6, "6 5"); f.t(ox - 8, Y(u) + 5, s.split(" V")[0] + " V", 13, True, "end", c)
    f.t(ox + 8, 50, "VM", 15, True)
    f.t(ox - 8, 338, "BRAKE_ON", 12.5, True, "end", BLU)
    s = [(ox, 352)]
    for a, b in seg:
        s += [(X(a), 352), (X(a), 314), (X(b or 15e-3), 314), (X(b or 15e-3), 352)]
    s.append((X(15e-3), 352)); f.line(s, BLU, 2.8)
    for k in range(0, 16, 3):
        f.t(X(k * 1e-3), 378, str(k), 13, False, "middle", MUTED)
    f.t(X(15e-3), 402, "thời gian (ms)", 13, True, "end", MUTED); f.t(X(1.5e-3), 402, "↑ bắt đầu hãm", 13, True, "start", ORG)
    f.pane(680, 0, 320, 420, "Cách đọc", "grey")
    y = f.para(696, 66, "1. Dòng tái sinh nạp vào tụ, VM dâng.", 14.5, 290)
    y = f.para(696, y + 6, "2. Chạm 27,95 V: Q3 dẫn, R hãm rút dòng, VM tụt.", 14.5, 290)
    y = f.para(696, y + 6, "3. Xuống 26,45 V: Q3 tắt. Lặp lại đến khi motor hết năng lượng.", 14.5, 290)
    f.rect(696, y + 2, 288, 62, "#FFF3E8", 8); f.para(708, y + 28, "Khoảng cách 1,5 V (hysteresis) giữ Q3 không bật tắt liên tục.", 14, 266, bold=True, color="#9A3412")
    f.para(696, y + 92, "Giả định: R hãm 10 Ω, dòng tái sinh 1,5 A giảm dần về 0 trong 12 ms.", 13.5, 290, MUTED)
    f.save("brake")
    return len(seg)


def drv():
    f = R(1000, 500)
    f.rect(170, 10, 640, 480, "#F8FAFF", 16, "#1D4ED8", 2.4); f.t(490, 36, "DRV8701E (U7)", 19, True, "middle", "#1D4ED8")
    def b(x, y, w, h, t, s, c):
        f.card(x, y, w, h, t, s, c, 15, 12.5)
    b(196, 56, 190, 74, "Nguồn trong IC", "AVDD 4,8 V, DVDD 3,3 V", "purple"); b(196, 156, 190, 74, "Charge pump", "VCP = VM + 9,5 V", "purple")
    b(196, 256, 190, 92, "Logic PH/EN", "chọn cặp FET,\nchèn dead time", "blue"); b(196, 374, 190, 92, "So sánh dòng", "chạm VREF → tắt 25 µs", "orange")
    b(446, 156, 150, 74, "Lái gate trên", "nguồn VCP", "green"); b(446, 256, 150, 74, "Lái gate dưới", "nguồn nội", "green")
    b(636, 56, 150, 100, "Bảo vệ", "thấp áp, quá dòng,\nlỗi gate, quá nhiệt", "red"); b(636, 374, 150, 92, "Khuếch đại ×20", "bù 50 mV", "teal")
    f.a([(386, 193), (442, 193)], "purple"); f.wire([(386, 302), (416, 302)], w=2.4, color=BLU); f.wire([(416, 302), (416, 214)], w=2.4, color=BLU); f.a([(416, 214), (442, 214)]); f.a([(416, 302), (442, 302)])
    f.a([(636, 420), (390, 420)], "sense"); f.a([(290, 374), (290, 352)], "orange"); f.a([(636, 140), (414, 140), (414, 240), (360, 240), (360, 252)], "red", 2, "6 4")
    def pin(y, s, side, c, d, note="", to=None):
        x = 170 if side == "l" else 810; o = -1 if side == "l" else 1
        f.rect(x - 7, y - 7, 14, 14, "#1D4ED8", 2)
        f.t(x + o * 62, y - 4 if note else y + 5, s, 14, True, "end" if side == "l" else "start", c)
        if note: f.t(x + o * 62, y + 13, note, 12.5, False, "end" if side == "l" else "start", MUTED)
        a, e = (x + o * 56, y), (x + o * 10, y)
        f.a([a, e] if d == "in" else [e, a], "ctrl" if c == BLU else ("sense" if c == GRN else ("power" if c == RED else "grey")), 2.2)
        if to: f.wire([(x - o * 7, y), (to, y)], w=1.6, color="#94A3B8")
    pin(94, "VM", "l", RED, "in", "C20, C21", 196); pin(176, "CPH, CPL", "l", INK, "in", "C22 bơm", 196); pin(214, "VCP", "l", INK, "out", "C23 chứa", 196)
    pin(274, "PWM_EN", "l", BLU, "in", "", 196); pin(302, "DIR_PH", "l", BLU, "in", "", 196); pin(330, "nSLEEP", "l", BLU, "in", "", 196); pin(420, "VREF", "l", BLU, "in", "mức cắt dòng", 196)
    pin(106, "nFAULT", "r", GRN, "out", "kéo xuống khi lỗi", 786); pin(184, "GH1, GH2", "r", BLU, "out", "gate Q2, Q5", 596); pin(284, "GL1, GL2", "r", BLU, "out", "gate Q4, Q6", 596)
    pin(330, "IDRIVE", "r", INK, "in", "R20 200 kΩ"); pin(396, "SP, SN", "r", GRN, "in", "từ R14", 786); pin(444, "SO", "r", GRN, "out", "= 20·I·R14 + 0,05", 786)
    f.t(290, 484, "", 12)
    f.save("drv")


def kelvin():
    f = R(1000, 300)
    for i, (t, c) in enumerate((("Sai: lấy tín hiệu trên đường dòng lớn", "red"), ("Đúng: lấy riêng từ hai pad (Kelvin)", "green"))):
        X = i * 508; f.pane(X, 0, 492, 300, t, c, 16)
        f.rect(X + 60, 62, 34, 210, "#F59E0B", 3, op=.35); f.flow([(X + 77, 62), (X + 77, 270)], w=12, at=(.12, .97))
        f.rect(X + 50, 132, 54, 62, "#E2E8F0", 4, INK, 2); f.rect(X + 50, 122, 54, 16, "#94A3B8", 2); f.rect(X + 50, 188, 54, 16, "#94A3B8", 2); f.t(X + 77, 168, "R14", 14, True, "middle")
        f.t(X + 116, 76, "dòng lớn", 13.5, True, color=ORG)
        y1, y2 = (92, 240) if i == 0 else (130, 196)
        f.wire([(X + 96 if i == 0 else X + 104, y1), (X + 210, y1), (X + 210, 148), (X + 262, 148)], "sense", w=2.6); f.wire([(X + 96 if i == 0 else X + 104, y2), (X + 210, y2), (X + 210, 178), (X + 262, 178)], "sense", w=2.6)
        f.raw(f'<path d="M{X + 262} 122 L{X + 322} 163 L{X + 262} 204Z" fill="#E7F6F3" stroke="{TEA}" stroke-width="2.4"/>'); f.t(X + 281, 168, "×20", 13.5, True, "middle", TEA)
        f.t(X + 218, 141, "SP", 13.5, True, color=GRN); f.t(X + 218, 196, "SN", 13.5, True, color=GRN)
        if i == 1:
            for yy, nm in ((130, "NT1"), (196, "NT2")):
                f.rect(X + 138, yy - 5, 28, 10, "#BBF7D0", 2, GRN, 1.6); f.t(X + 152, yy - 11 if yy < 150 else yy + 22, nm, 13, True, "middle", GRN)
        f.para(X + 340, 112, ("Sụt áp trên đoạn đồng cũng bị đo. Chỉ 1 mΩ đồng đã làm sai 5 %." if i == 0 else "Dây đo gần như không có dòng nên không sụt áp. IC chỉ thấy đúng áp của R14."), 14.5, 142)
    f.save("kelvin")


def schmitt():
    f = R(1000, 340)
    f.pane(0, 0, 640, 340, "Tín hiệu encoder đi qua R28, C28 và U8", "teal")
    ox, w = 96, 530
    def sig(t):  # xung 5 V có sườn lên chậm và nhiễu
        p = (t % 130) / 130
        v = 5 * (1 - exp(-p * 130 / 9)) if p < .5 else 5 * exp(-(p - .5) * 130 / 4)
        return v
    spikes = {38: 1.0, 40: -2.0, 97: 1.1, 168: -1.5, 232: 1.2, 300: -1.9, 352: .9}
    raw = [(ox + t, 120 - 13 * (sig(t) + spikes.get(t, 0))) for t in range(0, w - 8)]
    flt, y = [], sig(0)
    for t in range(0, w - 8):
        y += (sig(t) + spikes.get(t, 0) - y) * .28; flt.append((ox + t, y))
    for lab, yy, c in (("J5", 92, ORG), ("sau RC", 186, PUR), ("ra MCU", 284, BLU)):
        f.t(ox - 12, yy, lab, 14, True, "end", c)
    f.line(raw, ORG, 2.4); f.line([(a, 220 - 13 * b) for a, b in flt], PUR, 2.6)
    f.line([(ox, 220 - 13 * 1.7), (ox + 524, 220 - 13 * 1.7)], RED, 1.3, "5 4"); f.line([(ox, 220 - 13 * 1.05), (ox + 524, 220 - 13 * 1.05)], GRN, 1.3, "5 4")
    out, st = [], 0
    for a, b in flt:
        n = 1 if b > 1.7 else (0 if b < 1.05 else st)
        if n != st: out.append((a, 306 - 42 * st)); st = n
        out.append((a, 306 - 42 * st))
    f.line(out, BLU, 3)
    f.pane(656, 0, 344, 340, "Ba việc của mạch này", "grey")
    y = 66
    for n, c, s in ((1, ORG, "R26, R27 kéo lên 5 V, vì ngõ ra open collector chỉ biết kéo xuống."), (2, PUR, "R28 và C28 (0,1 µs) lọc xung nhiễu hẹp."),
                    (3, BLU, "U8 có hai ngưỡng (đỏ: lên, xanh lá: xuống) nên ra sườn sạch. U8 chạy 3,3 V, ngõ vào chịu 5 V.")):
        f.num(680, y, n, c); y = f.para(706, y + 5, s, 14.5, 280) + 20
    f.save("schmitt")


def startup():
    f = R(1000, 216)
    steps = [("1", "Cắm 24 V", "body diode của Q1\ndẫn trước", "red"), ("2", "U1 mở Q1", "VM đầy,\nLED D4 sáng", "red"), ("3", "Buck chạy", "5 V và 12 V lên\nsau 2–3 ms", "purple"),
             ("4", "LDO ra 3,3 V", "U5, U8 có nguồn,\nmạch hãm canh VM", "purple"), ("5", "MCU đánh thức", "nSLEEP = 1,\nchờ ít nhất 1 ms", "blue"), ("6", "Motor chạy", "đặt VREF, PH\nrồi tăng duty", "green")]
    for i, (n, t, s, c) in enumerate(steps):
        x = i * 167; col, bg = P[c]
        f.raw(f'<path d="M{x + 2} 12 H{x + 142} L{x + 163} 84 L{x + 142} 156 H{x + 2} L{x + (20 if i else 2)} 84Z" fill="{bg}" stroke="{col}" stroke-width="1.8" stroke-linejoin="round"/>')
        cx = x + 82; f.num(cx, 40, int(n), col); f.t(cx + 2, 80, t, 15, True, "middle", col, 122)
        for k, l in enumerate(s.split("\n")):
            f.t(cx + 2, 104 + k * 18, l, 12.5, False, "middle", "#334155", 122)
    f.para(4, 186, "Trước bước 5, R21 giữ nSLEEP ở mức thấp nên bốn FET tắt: cắm nguồn mà MCU chưa chạy thì motor không quay.", 14.5, 990)
    f.save("startup")


if __name__ == "__main__":
    block(); powertree(); fsm(); sheetmap(); ideal(); drv(); kelvin(); schmitt(); startup()
    print("buck D, dI", buck()); print("so lan ham", brake())
