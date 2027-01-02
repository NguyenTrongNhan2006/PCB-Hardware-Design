"""Hình lý thuyết của báo cáo 03 (phần 01 và 02). Chạy: python3 scripts/draw_theory.py"""
import math

from kit import INK, LINE, MUTED, P, R
from report_kit import width

FIGS = []


def fig(fn):
    FIGS.append(fn)
    return fn


def W(f, pts, col=INK, w=2.4, dash=None):
    f.wire(pts, "ctrl", False, w, dash, col)


def sq(f, x, y, bits, dx, h, col, w=3, lead=0):
    """Sóng số: bits là chuỗi '0101', trả về x cuối."""
    pts, prev = [], None
    for i, b in enumerate(bits):
        v = y if b == "1" else y + h
        if prev is not None and v != prev:
            pts.append((x + i * dx, prev))
        pts.append((x + i * dx, v)); prev = v
    pts.append((x + len(bits) * dx, prev))
    f.line(pts, col, w)
    return x + len(bits) * dx


@fig
def sys_():
    f = R(1000, 560)
    f.pane(0, 0, 560, 560, "Nửa STM32, nguồn USB-C 5 V", "blue"); f.pane(600, 0, 400, 300, "Nửa Raspberry Pi, nguồn 3,3 V từ J4", "red")
    f.card(190, 206, 180, 112, "U1  STM32F407", "168 MHz\nbộ não của board", "blue", 19)
    it = [(20, 60, "U2, U3", "nhiệt độ, áp suất", "green"), (20, 142, "U14 + pin", "đồng hồ DS3231", "green"), (20, 282, "RV1, RV2", "hai biến trở giả\nlàm cảm biến", "green"), (20, 376, "SW2, SW3", "nút USER, MODE", "grey")]
    for x, y, a, b, c in it:
        f.card(x, y, 138, 66, a, b, c, 15.5, 13)
    f.a([(158, 93), (232, 93), (232, 204)], "green", both=True); f.t(240, 124, "I²C", 15, True, color=P["green"][0])
    f.a([(158, 175), (205, 175), (205, 204)], "green", both=True)
    f.a([(158, 302), (188, 302)], "green"); f.t(173, 292, "ADC", 12, True, "middle", P["green"][0]); f.a([(158, 409), (232, 409), (232, 321)], "grey")
    f.card(402, 60, 138, 66, "DS1  OLED", "màn hình 128 × 64", "purple", 15.5, 13); f.card(402, 142, 138, 66, "U13  Flash", "4 MB, ghi nhật ký", "purple", 15.5, 13)
    f.a([(330, 204), (330, 93), (400, 93)], "purple"); f.a([(350, 204), (350, 175), (400, 175)], "purple", both=True); f.t(322, 124, "SPI", 15, True, "end", P["purple"][0])
    f.card(402, 376, 138, 66, "U10  ST-LINK", "nạp và gỡ lỗi", "grey", 15.5, 13); f.a([(400, 409), (330, 409), (330, 321)], "grey", both=True); f.t(338, 365, "SWD", 15, True, color=P["grey"][0])
    f.card(20, 470, 520, 74, "J5 USB-C  →  F1  →  D1  →  U5 3,3 V,  U6 3,0 V,  U8 3,8 V", "cầu chì, diode chống dòng ngược, ba mạch hạ áp tuyến tính", "orange", 16.5, 13.5)
    f.card(402, 236, 138, 52, "U4", "bộ thu phát CAN", "blue", 15.5, 13); f.a([(372, 262), (400, 262)], "ctrl", both=True)
    f.card(624, 58, 150, 74, "U11  MCP2515", "bộ điều khiển CAN", "red", 15.5, 13); f.card(824, 58, 150, 74, "J4", "cáp tới Raspberry Pi", "red", 15.5, 13); f.a([(822, 95), (776, 95)], "red", both=True); f.t(799, 84, "SPI", 13.5, True, "middle", P["red"][0])
    f.card(624, 206, 150, 74, "U12", "bộ thu phát CAN", "red", 15.5, 13); f.a([(699, 134), (699, 204)], "red", both=True)
    # bus
    y1, y2 = 356, 376
    f.raw(f'<path d="M600 {y1} H1000" stroke="#CA8A04" stroke-width="5"/><path d="M600 {y2} H1000" stroke="#2563EB" stroke-width="5"/>')
    f.t(992, y1 - 9, "CAN_H", 14, True, "end", "#A16207"); f.t(992, y2 + 20, "CAN_L", 14, True, "end", "#1D4ED8")
    f.raw(f'<path d="M540 256 H582 V{y1} H602 M540 270 H570 V{y2} H602" fill="none" stroke-width="0"/>')
    W(f, [(540, 254), (584, 254), (584, y1), (604, y1)], "#CA8A04", 4); W(f, [(540, 272), (572, 272), (572, y2), (604, y2)], "#2563EB", 4)
    W(f, [(680, 280), (680, y1)], "#CA8A04", 4); W(f, [(716, 280), (716, y2)], "#2563EB", 4)
    f.card(624, 420, 170, 76, "J3", "ra máy tính qua bộ\nCAN sang USB", "grey", 16, 13); W(f, [(680, y1), (680, 420)], "#CA8A04", 4); W(f, [(716, y2), (716, 420)], "#2563EB", 4)
    f.card(820, 420, 160, 76, "R4, R22", "120 Ω, bật bằng\njumper JP1, JP2", "orange", 16, 13); W(f, [(870, y1), (870, 420)], "#CA8A04", 4); W(f, [(920, y2), (920, 420)], "#2563EB", 4)
    f.t(800, 536, "Hai nửa chỉ gặp nhau ở bus CAN và GND.", 15, True, "middle", "#334155")
    f.save("t-sys")


@fig
def mincore():
    f = R(1000, 590)
    f.chip(370, 162, 260, 278, "STM32F407VET6", "LQFP-100", 9)
    it = [(0, 0, 300, 118, "1  Nguồn số VDD", "6 chân: 11, 19, 28, 50, 75, 100\n100 nF cạnh từng chân\n+ một tụ 4,7 µF cho cả chip", "red", [(200, 118), (200, 140), (430, 140), (430, 160)]),
          (350, 0, 300, 118, "2  Nguồn analog VDDA, VREF+", "chân 22 và 21\n1 µF song song 10 nF\nmọi phép đo ADC so với chân này", "orange", [(500, 120), (500, 160)]),
          (700, 0, 300, 118, "3  VCAP_1, VCAP_2", "chân 49 và 73\n2,2 µF mỗi chân, không nối 3,3 V\nđây là lõi 1,2 V bên trong chip", "purple", [(800, 118), (800, 140), (570, 140), (570, 160)]),
          (0, 176, 300, 108, "4  Thạch anh HSE", "chân 12, 13\nY1 8 MHz, C19 và C20 16 pF", "cyan", [(300, 230), (367, 230)]),
          (0, 322, 300, 108, "5  Reset NRST", "chân 14\nC3 100 nF và nút SW1", "blue", [(300, 376), (367, 376)]),
          (700, 176, 300, 108, "6  BOOT0", "chân 94, R1 10 kΩ kéo xuống\nluôn chạy chương trình trong Flash", "blue", [(700, 230), (633, 230)]),
          (700, 322, 300, 108, "7  SWD", "chân 72 SWDIO, chân 76 SWCLK\nhai dây là đủ nạp và gỡ lỗi", "green", [(700, 376), (633, 376)]),
          (175, 478, 300, 108, "8  VBAT", "chân 6, ở đây nối 3,3 V\nvì đồng hồ thật nằm ở U14", "grey", [(430, 476), (430, 443)]),
          (525, 478, 300, 108, "9  GND, VSSA", "chân 10, 27, 74, 99 và 20\nmỗi chân một via xuống lớp GND", "grey", [(570, 476), (570, 443)])]
    for x, y, w, h, a, s, c, pts in it:
        f.a(pts, c, 2.6)
        f.card(x, y, w, h, a, s, c, 17, 13.8)
    f.save("t-min")


@fig
def decouple():
    f = R(1000, 434)
    for k, (t, c, d, L) in enumerate((("Tụ nằm xa chân", "red", 210, "dây dài, cản dòng nhanh"), ("Tụ nằm sát chân", "green", 74, "vòng dòng nhỏ"))):
        x = k * 510
        f.pane(x, 0, 490, 250, t, c)
        f.raw(f'<rect x="{x + 330}" y="74" width="130" height="120" rx="8" fill="#22313a"/>'); f.t(x + 395, 126, "Chip", 18, True, "middle", "white"); f.t(x + 395, 150, "đóng cắt", 13.5, False, "middle", "#CBD5E1")
        cx = x + 330 - d
        W(f, [(x + 24, 96), (x + 330, 96)], "#DC2626", 3.4); W(f, [(x + 24, 172), (x + 330, 172)], "#334155", 3.4)
        f.cap(cx, 96, 172, False)
        f.t(x + 24, 86, "3,3 V từ LDO", 13, False, color=MUTED); f.t(x + 24, 192, "GND", 13, False, color=MUTED)
        f.line([(cx + 26, 108), (x + 318, 108), (x + 318, 160), (cx + 26, 160)], "#EA580C", 3, "7 5"); f.arrow((cx + 90 if d > 100 else cx + 30, 108), (cx + d * .62 + 10, 108), "#EA580C", 13)
        f.t(x + 245, 226, L, 14.5, True, "middle", P[c][0])
        # sóng
        y0 = 320
        f.axes(x + 24, 410, 440, 126, "t", "")
        f.t(x + 32, 292, "điện áp ở chân chip", 13.5, True)
        pts = []
        for i in range(0, 411, 3):
            v = 0
            for s0 in (60, 190, 320):
                if i >= s0:
                    u = i - s0
                    v += (-46 * math.exp(-u / 26) * math.cos(u / 7.5) if k == 0 else -9 * math.exp(-u / 9))
            pts.append((x + 26 + i, y0 + 8 - v))
        f.line(pts, P[c][0], 3)
        for s0 in (60, 190, 320):
            f.raw(f'<path d="M{x + 26 + s0} 396 V404" stroke="{MUTED}" stroke-width="2"/>')
        f.t(x + 96, 404, "lần đóng cắt", 12, False, "start", MUTED)
    f.save("t-dec")


@fig
def xtal():
    f = R(1000, 400)
    f.pane(0, 0, 560, 400, "Dao động Pierce: nửa trong chip, nửa ngoài board", "cyan")
    f.raw('<rect x="120" y="56" width="320" height="130" rx="10" fill="#22313a"/>'); f.t(136, 78, "trong STM32", 13.5, False, color="#CBD5E1")
    f.raw('<path d="M250 84 V140 L304 112Z" fill="none" stroke="white" stroke-width="2.6"/><circle cx="310" cy="112" r="6" fill="none" stroke="white" stroke-width="2.6"/>')
    W(f, [(180, 112), (250, 112)], "white", 2.4); W(f, [(316, 112), (380, 112)], "white", 2.4)
    f.raw('<path d="M180 112 V158 H250 M310 158 H380 V112" fill="none" stroke="white" stroke-width="2.4"/><rect x="250" y="149" width="60" height="18" fill="none" stroke="white" stroke-width="2.4"/>'); f.t(280, 144, "200 kΩ", 11.5, False, "middle", "#CBD5E1")
    W(f, [(180, 112), (180, 300)]); W(f, [(380, 112), (380, 300)])
    f.t(172, 206, "OSC_IN, chân 12", 13, True, "end"); f.t(388, 206, "OSC_OUT, chân 13", 13, True)
    W(f, [(180, 236), (256, 236)]); W(f, [(304, 236), (380, 236)])
    f.raw('<path d="M258 218 V254 M302 218 V254" stroke="#0E7490" stroke-width="4"/><rect x="267" y="214" width="26" height="44" rx="3" fill="#E6F7FB" stroke="#0E7490" stroke-width="3"/>'); f.t(280, 276, "Y1  8 MHz", 15, True, "middle", P["cyan"][0])
    for x, n in ((180, "C19"), (380, "C20")):
        f.cap(x, 290, 344, False); f.gnd(x, 344); f.t(x + (-26 if x < 200 else 26), 322, n + " 16 pF", 14.5, True, "end" if x < 200 else "start")
        f.dot(x, 236, "ctrl")
    f.t(280, 392, "hai tụ nối tiếp nhau khi nhìn từ hai đầu thạch anh", 13, False, "middle", MUTED)
    f.pane(590, 0, 410, 400, "Tụ tải mà thạch anh nhìn thấy", "cyan")
    rows = [("Tụ trên board", "16", "16", "22", "22"), ("Chân IC (giả thiết)", "5", "5", "5", "5"), ("Dây đồng, tính từ board", "1,4", "2,8", "3,3", "3,3"), ("Cộng mỗi bên", "22,4", "23,8", "30,3", "30,3")]
    f.t(836, 62, "Y1, pF", 14, True, "middle", P["cyan"][0]); f.t(938, 62, "Y2, pF", 14, True, "middle", P["orange"][0])
    for i, r in enumerate(rows):
        y = 92 + i * 34
        f.raw(f'<path d="M604 {y + 11} H986" stroke="{LINE}" stroke-width="1"/>')
        b = i == 3
        f.t(606, y, r[0], 14, b)
        for xx, v in zip((812, 860, 914, 962), r[1:]):
            f.t(xx, y, v, 14, b, "middle")
    f.card(606, 232, 184, 74, "Y1: khoảng 11,5 pF", "", "cyan", 16); f.card(802, 232, 184, 74, "Y2: khoảng 15,2 pF", "", "orange", 16)
    f.para(606, 338, "Mã thạch anh ghi tụ tải 12 pF. Y1 trúng. Y2 dư khoảng 3 pF nên chạy chậm đi rất ít, xa ngưỡng làm hỏng CAN.", 14, 376, "#334155")
    f.save("t-xtal")


@fig
def clock():
    f = R(1000, 322)
    def box(x, y, w, a, b, c, h=64):
        f.card(x, y, w, h, a, b, c, 16.5, 13)
    box(0, 112, 110, "Y1", "8 MHz", "cyan"); box(150, 112, 110, "÷ M = 8", "1 MHz", "grey"); box(300, 112, 120, "× N = 336", "336 MHz", "purple"); box(460, 112, 110, "÷ P = 2", "168 MHz", "purple"); box(460, 232, 110, "÷ Q = 7", "48 MHz", "grey")
    for a, b in ((110, 148), (260, 298), (420, 458)):
        f.a([(a, 144), (b, 144)], "ctrl", 2.6)
    f.a([(360, 178), (360, 264), (458, 264)], "ctrl", 2.2)
    f.t(360, 104, "PLL", 15, True, "middle", P["purple"][0]); f.t(580, 292, "cho USB, board này không dùng", 13.5, False, color=MUTED)
    box(650, 8, 150, "Lõi Cortex-M4", "168 MHz, trần 168", "red"); box(650, 112, 150, "APB2  ÷ 2", "84 MHz, trần 84", "orange"); box(650, 200, 150, "APB1  ÷ 4", "42 MHz, trần 42", "blue", 58)
    f.a([(570, 144), (648, 144)], "ctrl", 2.6); f.a([(610, 144), (610, 40), (648, 40)], "ctrl", 2.6); f.a([(610, 144), (610, 226), (648, 226)], "ctrl", 2.6)
    box(840, 112, 160, "SPI1, ADC1", "OLED, Flash, biến trở", "orange"); box(840, 196, 160, "CAN1, I²C1", "hai bus chậm hơn", "blue")
    f.a([(800, 144), (838, 144)], "orange"); f.a([(800, 228), (838, 228)], "ctrl")
    f.save("t-clk")


@fig
def usbc():
    f = R(1000, 348)
    f.pane(0, 0, 300, 250, "Máy tính hay củ sạc", "grey"); f.pane(700, 0, 300, 250, "Board này, J5", "blue")
    f.raw('<rect x="330" y="60" width="340" height="176" rx="14" fill="#F1F5F9" stroke="#94A3B8" stroke-width="1.5"/>'); f.t(500, 84, "cáp USB-C", 14, True, "middle", MUTED)
    W(f, [(40, 110), (960, 110)], "#DC2626", 5); f.t(500, 102, "VBUS 5 V, chỉ bật sau khi thấy tải", 14.5, True, "middle", "#DC2626")
    W(f, [(200, 164), (860, 164)], "#2563EB", 3.4); f.t(500, 156, "CC", 14.5, True, "middle", "#1D4ED8")
    W(f, [(40, 218), (960, 218)], "#334155", 4); f.t(500, 211, "GND", 14, True, "middle", "#334155")
    f.raw('<g transform="translate(200,137)">'); f.res(0, 0, True, 54); f.raw("</g>"); f.t(184, 142, "Rp", 16, True, "end")
    f.raw('<g transform="translate(860,191)">'); f.res(0, 0, True, 54); f.raw("</g>"); f.t(876, 196, "Rd 5,1 kΩ", 16, True); f.t(876, 176, "R26, R27", 13, False, color=MUTED)
    f.raw('<path d="M70 110 L104 92" stroke="#DC2626" stroke-width="4"/>'); f.t(40, 84, "công tắc 5 V", 13, False, color=MUTED)
    x = 0
    for a, b, c in (("Không có Rd", "nguồn không thấy gì trên CC,\ncổng C nối C không cấp 5 V", "red"), ("Có Rd ở cả CC1 và CC2", "cắm xuôi hay ngược đều được nhận,\n5 V được bật", "green"), ("Điện áp trên CC", "cho biết nguồn cấp được bao nhiêu.\nBoard không đọc mức này", "grey")):
        f.card(x, 266, 320, 80, a, b, c, 15.5, 13); x += 340
    f.save("t-usb")


@fig
def rails():
    f = R(1000, 430)
    def box(x, y, w, a, b, c, h=70):
        f.card(x, y, w, h, a, b, c, 16.5, 13)
    box(0, 60, 112, "J5", "USB-C 5,0 V", "orange"); box(148, 60, 112, "F1", "tự phục hồi\n0,5 A", "orange"); box(296, 60, 112, "D1", "Schottky\nrơi cỡ 0,3 V", "orange")
    for a in (112, 260):
        f.a([(a, 95), (a + 34, 95)], "power", 3.4)
    f.raw('<path d="M408 95 H474 V330" fill="none" stroke="#DC2626" stroke-width="4.5"/>'); f.t(474, 40, "+5VP", 17, True, "middle", "#DC2626"); f.t(474, 60, "khoảng 4,65 V", 13.5, False, "middle", MUTED)
    for y, n, v, load, c in ((66, "U5  AP2112K", "3,3 V, tối đa 600 mA", "STM32, U4, cảm biến, Flash, RTC, LED", "green"), (184, "U6  TLV75530", "3,0 V, tối đa 500 mA", "phần logic của OLED và đệm U7", "cyan"), (294, "U8  XC6206", "3,8 V, tối đa 200 mA", "bơm điện áp cho điểm ảnh OLED", "purple")):
        W(f, [(474, y + 36), (520, y + 36)], "#DC2626", 4); f.arrow((500, y + 36), (528, y + 36), "#DC2626", 13)
        box(530, y, 190, n, v, c, 74); f.a([(720, y + 37), (754, y + 37)], c, 3); f.card(756, y, 244, 74, "", "", c); f.para(770, y + (31 if len(load) > 34 else 42), load, 14, 222, "#334155")
    f.card(0, 184, 408, 74, "J4 chân 1:  PI_3V3", "3,3 V của Raspberry Pi, chỉ nuôi U11 và U12", "red", 16.5, 13.5)
    f.card(0, 294, 408, 74, "BT1:  CR2032 3 V", "chỉ vào chân VBAT của U14, giữ giờ khi rút điện", "grey", 16.5, 13.5)
    f.t(0, 412, "Sáu đường nguồn, một GND chung. Cổng USB của ST-LINK không nuôi board: muốn board chạy phải cắm J5.", 15, True, color="#B91C1C")
    f.save("t-rails")


@fig
def i2c():
    f = R(1000, 372)
    f.t(0, 48, "+3,3 V", 15, True, color="#DC2626"); W(f, [(60, 43), (380, 43)], "#DC2626", 3)
    ya, yb = 138, 170
    W(f, [(20, ya), (980, ya)], "#15803D", 4); W(f, [(20, yb), (980, yb)], "#0E7490", 4); f.t(988, ya - 8, "SDA", 15, True, "end", "#15803D"); f.t(988, yb + 20, "SCL", 15, True, "end", "#0E7490")
    for x, y, n in ((250, ya, "R3"), (360, yb, "R2")):
        W(f, [(x, 43), (x, 60)], INK); f.raw(f'<g transform="translate({x},88)">'); f.res(0, 0, True, 56); f.raw("</g>"); W(f, [(x, 114), (x, y)], INK); f.t(x + 16, 84, n, 14, True); f.t(x + 16, 102, "4,7 kΩ", 13)
        f.dot(x, y, "ctrl")
    it = [(40, "U1  STM32", "chủ bus, chân 95, 96", "blue", ""), (290, "U2  BMP280", "áp suất, nhiệt độ", "green", "0x76"), (540, "U3  TMP102", "nhiệt độ", "green", "0x48"), (790, "U14  DS3231", "đồng hồ", "green", "0x68")]
    for x, a, b, c, ad in it:
        W(f, [(x + 60, ya), (x + 60, 236)], "#15803D", 3); W(f, [(x + 110, yb), (x + 110, 236)], "#0E7490", 3); f.dot(x + 60, ya, "ctrl"); f.dot(x + 110, yb, "ctrl")
        f.card(x, 236, 180, 84, a, b, c, 17, 13.5)
        if ad:
            f.pill(x + 90, 346, "địa chỉ " + ad, "green", 14)
    f.raw('<path d="M560 60 h28 v-22 M588 38 v-14 M588 60 v22" stroke="none" fill="none"/>')
    f.pane(520, 0, 460, 104, "", "grey"); f.para(536, 28, "Chân I²C chỉ biết kéo xuống GND hoặc thả ra. Điện trở mới là thứ kéo dây lên 3,3 V. Vì vậy hai con cùng nói cũng không chập nguồn.", 14.5, 430, "#334155")
    f.save("t-i2c")


@fig
def rise():
    f = R(1000, 300)
    f.axes(60, 262, 560, 236, "thời gian, ns", "V trên SDA")
    X = lambda t: 60 + t * .88  # noqa: E731
    Y = lambda v: 262 - v * 62  # noqa: E731
    for v, s in ((3.3, "3,3"), (2.31, "70 %"), (.99, "30 %")):
        f.raw(f'<path d="M60 {Y(v)} H600" stroke="{LINE}" stroke-width="1.3" stroke-dasharray="5 5"/>'); f.t(54, Y(v) + 5, s, 13, False, "end", MUTED)
    for rp, c, n in ((2200, "#2563EB", "2,2 kΩ"), (4700, "#15803D", "4,7 kΩ (board này)"), (10000, "#DC2626", "10 kΩ")):
        t = rp * 51e-12 * 1e9
        f.line([(X(i), Y(3.3 * (1 - math.exp(-i / t)))) for i in range(0, 601, 6)], c, 3.4)
    f.t(X(606), Y(3.36), "2,2 kΩ", 14, True, "start", "#2563EB"); f.t(X(606), Y(2.94), "4,7 kΩ", 14, True, "start", "#15803D"); f.t(X(606), Y(2.2), "10 kΩ", 14, True, "start", "#DC2626")
    for t in (100, 200, 300, 400, 500):
        f.t(X(t), 280, str(t), 13, False, "middle", MUTED)
    f.pane(660, 0, 340, 300, "Từ 30 % lên 70 %, với 51 pF", "green")
    for i, (a, b, c) in enumerate((("2,2 kΩ", "95 ns", "blue"), ("4,7 kΩ", "203 ns", "green"), ("10 kΩ", "432 ns", "red"))):
        f.t(680, 74 + i * 34, a, 16, True, color=P[c][0]); f.t(800, 74 + i * 34, b, 16, True); f.t(880, 74 + i * 34, "đạt" if i < 2 else "quá chậm", 14, False, color=P[c][0])
    f.para(680, 186, "Chuẩn 400 kHz cho phép tối đa 300 ns. 51 pF là ước lượng: 10 pF cho mỗi chân trong bốn IC, cộng 96 mm dây trên board.", 14, 306, "#334155")
    f.save("t-rise")


@fig
def spi():
    f = R(1000, 430)
    f.card(0, 40, 190, 216, "U1  STM32", "SPI1, chủ bus", "blue", 18, 14)
    f.card(420, 20, 170, 110, "U7  LVC541A", "đệm, nuôi 3,0 V", "orange", 16.5, 13.5); f.card(760, 20, 240, 110, "DS1  OLED SSD1306", "chỉ nhận, không trả lời", "purple", 16.5, 13.5)
    f.card(760, 168, 240, 108, "U13  Flash W25Q32", "nhận và trả lời", "purple", 16.5, 13.5)
    for i, (n, c, t1, t2) in enumerate((("SCK", "#4338CA", 1, 1), ("MOSI", "#0E7490", 1, 1))):
        y = 62 + i * 26
        W(f, [(190, y), (420, y)], c, 3.4); f.t(204, y - 6, n, 13.5, True, color=c); W(f, [(590, y), (758, y)], c, 3.4); f.arrow((700, y), (756, y), c, 12)
        x = 300 + i * 36; f.dot(x, y, "ctrl"); W(f, [(x, y), (x, 190 + i * 24), (756, 190 + i * 24)], c, 3.4); f.arrow((700, 190 + i * 24), (756, 190 + i * 24), c, 12)
    W(f, [(190, 114), (420, 114)], "#C2410C", 3); f.t(204, 109, "OLED_CS", 13.5, True, color="#C2410C"); W(f, [(590, 114), (758, 114)], "#C2410C", 3); f.arrow((700, 114), (756, 114), "#C2410C", 12)
    W(f, [(190, 238), (756, 238)], "#15803D", 3); f.t(204, 233, "MISO", 13.5, True, color="#15803D"); f.arrow((240, 238), (192, 238), "#15803D", 12)
    W(f, [(190, 250), (236, 250), (236, 262), (756, 262)], "#B91C1C", 3); f.t(246, 257 + 20, "FLASH_CS", 13.5, True, color="#B91C1C")
    # sóng
    y = 312
    f.t(0, y + 14, "OLED_CS", 13, True, color="#C2410C"); sq(f, 110, y, "1" + "0" * 9 + "1" * 12, 40, 18, "#C2410C")
    f.t(0, y + 46, "FLASH_CS", 13, True, color="#B91C1C"); sq(f, 110, y + 32, "1" * 12 + "0" * 9 + "1", 40, 18, "#B91C1C")
    f.t(0, y + 80, "SCK", 13, True, color="#4338CA"); sq(f, 110, y + 66, "000" + "01" * 8 + "0000000" + "01" * 8 + "00", 20, 18, "#4338CA")
    f.t(330, y + 112, "đang nói với OLED", 13.5, True, "middle", "#C2410C"); f.t(770, y + 112, "đang nói với Flash", 13.5, True, "middle", "#B91C1C")
    f.save("t-spi")


@fig
def mode():
    f = R(1000, 262)
    for k, (n, idle, c, d) in enumerate((("Mode 0", 0, "blue", "SCK nghỉ ở mức 0"), ("Mode 3", 1, "green", "SCK nghỉ ở mức 1"))):
        x = k * 510
        f.pane(x, 0, 490, 262, f"{n}: {d}", c); col = P[c][0]
        bits = "1011"
        f.t(x + 14, 92, "SCK", 13.5, True, color=col); f.t(x + 14, 168, "MOSI", 13.5, True, color="#0E7490")
        w, x0 = 84, x + 92
        pts, v = [(x0 - 26, 100 - idle * 32)], idle
        for b in range(4):  # sườn lên ở giữa bit
            a = x0 + b * w
            if idle:
                pts += [(a, 68), (a, 100)]
            pts += [(a + w / 2, 100), (a + w / 2, 68)]
            if not idle:
                pts += [(a + w, 68), (a + w, 100)]
        pts += [(x0 + 4 * w + 24, 100 - idle * 32)]; f.line(pts, col, 3)
        for b, t in enumerate(bits):
            a = x0 + b * w; f.rect(a + 2, 146, w - 4, 34, "#E6F7FA", 4, "#0E7490", 1.4); f.t(a + w / 2 + 12, 169, t, 15, True, color="#0E7490")
            f.raw(f'<path d="M{a + w / 2} 60 V196" stroke="#EA580C" stroke-width="1.8" stroke-dasharray="4 4"/>')
        f.t(x0 + 2 * w, 218, "đường cam: thiết bị đọc bit, đúng lúc SCK đi lên", 13, True, "middle", "#EA580C")
        f.t(x0 + 2 * w, 240, "dữ liệu chỉ đổi khi SCK đi xuống", 13, False, "middle", MUTED)
    f.save("t-mode")


@fig
def candiff():
    f = R(1000, 420)
    bits = "1101001110"
    dx, x0 = 82, 110
    Y = lambda v: 210 - (v - 1) * 46  # noqa: E731
    f.pane(0, 0, 1000, 232, "", "grey")
    f.t(14, 28, "Trên hai dây", 16, True)
    for v, s in ((3.3, ""), (2.3, "2,3 V"), (1.3, "")):
        if s:
            f.raw(f'<path d="M100 {Y(v)} H940" stroke="{LINE}" stroke-width="1.3" stroke-dasharray="5 5"/>'); f.t(94, Y(v) + 5, s, 13, False, "end", MUTED)
    noise = lambda i: 9 * math.exp(-((i - 455) / 9) ** 2) * 2.4  # noqa: E731
    for sgn, c, n in ((1, "#CA8A04", "CAN_H"), (-1, "#2563EB", "CAN_L")):
        pts, v = [], 0
        for i in range(0, len(bits) * dx, 3):
            tgt = 1 if bits[i // dx] == "0" else 0
            v += (tgt - v) * .34
            pts.append((x0 + i, Y(2.3 + sgn * v) - noise(i)))
        f.line(pts, c, 3.6); f.t(996, Y(2.3 + sgn * .55) + 5, n, 13.5, True, "end", c)
    for i, b in enumerate(bits):
        f.raw(f'<path d="M{x0 + i * dx} 44 V404" stroke="{LINE}" stroke-width="1"/>'); f.t(x0 + i * dx + dx / 2, 50, b, 17, True, "middle", "#DC2626" if b == "0" else "#475569")
    f.t(x0 + 455, 68 + 158, "nhiễu đẩy cả hai dây", 13, True, "middle", "#EA580C")
    f.t(0, 262, "CAN_H trừ CAN_L", 16, True)
    Z = lambda v: 372 - v * 42  # noqa: E731
    for v, s, c in ((.5, "0,5 V", "#475569"), (.9, "0,9 V", "#DC2626")):
        f.raw(f'<path d="M100 {Z(v)} H940" stroke="{c}" stroke-width="1.2" stroke-dasharray="4 5"/>'); f.t(94, Z(v) + (10 if v < .6 else 0), s, 12.5, False, "end", c)
    pts, v = [], 0
    for i in range(0, len(bits) * dx, 3):
        v += ((1 if bits[i // dx] == "0" else 0) - v) * .34; pts.append((x0 + i, Z(2 * v)))
    f.line(pts, "#4338CA", 3.8); f.t(950, Z(1) + 5, "2 V", 14, True, color="#4338CA")
    f.t(x0 + 455, 404, "nhiễu biến mất sau phép trừ", 13, True, "middle", "#4338CA")
    f.save("t-candiff")


@fig
def canterm():
    f = R(1000, 540)
    def bus(y, x0=90, x1=910):
        W(f, [(x0, y), (x1, y)], "#CA8A04", 4.5); W(f, [(x0, y + 46), (x1, y + 46)], "#2563EB", 4.5)
    def term(x, y, on=True, s="120 Ω", side="end"):
        c = "#15803D" if on else "#CBD5E1"
        W(f, [(x, y), (x, y + 6)], c, 3); f.raw(f'<g transform="translate({x},{y + 23})">'); f.res(0, 0, True, 34, c); f.raw("</g>"); W(f, [(x, y + 40), (x, y + 46)], c, 3)
        f.t(x + (-18 if side == "end" else 18), y + 29, s, 15, True, side, c if on else "#94A3B8")
    f.pane(0, 0, 1000, 176, "Mẫu đúng của mọi bus CAN", "green"); bus(66); term(90, 66); term(910, 66, side="start")
    for x in (270, 430, 590, 750):
        f.card(x - 46, 128, 92, 38, "node", "", "blue", 14.5); W(f, [(x - 12, 66), (x - 12, 128)], "#CA8A04", 3); W(f, [(x + 12, 112), (x + 12, 128)], "#2563EB", 3)
    f.t(500, 56, "hai đầu dây có điện trở, ở giữa không có", 14, True, "middle", "#15803D")
    cs = [("Chỉ dùng trong board", "JP1 và JP2 đều đóng", 1, 1, 0, "60 Ω: đúng", "green"), ("Nối ra cáp, board ở một đầu", "đóng JP1, mở JP2, đầu kia có 120 Ω", 1, 0, 1, "60 Ω: đúng", "green"), ("Quên mở JP2", "ba điện trở cùng lúc", 1, 1, 1, "40 Ω: sai, tín hiệu yếu đi", "red")]
    for i, (a, b, j1, j2, ext, s, c) in enumerate(cs):
        y = 196 + i * 116
        f.pane(0, y, 1000, 106); f.t(16, y + 30, a, 16, True); f.para(16, y + 54, b, 13.5, 250, "#475569")
        W(f, [(330, y + 30), (790, y + 30)], "#CA8A04", 4); W(f, [(330, y + 76), (790, y + 76)], "#2563EB", 4)
        term(380, y + 30, j1, "R4", "start"); term(480, y + 30, j2, "R22", "start")
        f.raw(f'<rect x="316" y="{y + 12}" width="236" height="82" rx="8" fill="none" stroke="#94A3B8" stroke-width="1.4" stroke-dasharray="6 5"/>'); f.t(560, y + 22, "trên board", 12, False, color=MUTED)
        if ext:
            term(760, y + 30, True, "ở đầu kia", "end")
        else:
            f.raw(f'<rect x="640" y="{y + 14}" width="160" height="76" fill="#FBFCFE"/>'); f.t(716, y + 58, "J3 để trống", 13.5, False, "middle", MUTED)
        f.pill(900, y + 56, s.split(":")[0] + ":" + s.split(":")[1].split(",")[0], c, 15, solid=True)
    f.save("t-canterm")


@fig
def stub():
    f = R(1000, 236)
    X = lambda m: 190 + 250 * (math.log10(m) + 2)  # noqa: E731
    f.raw(f'<path d="M190 196 H980" stroke="{INK}" stroke-width="1.8"/>')
    for m, s in ((.01, "1 cm"), (.1, "10 cm"), (1, "1 m"), (10, "10 m")):
        f.raw(f'<path d="M{X(m)} 190 V202" stroke="{INK}" stroke-width="1.8"/>'); f.t(X(m), 220, s, 14, False, "middle", MUTED)
    for y, m, s, c, v in ((20, .0305, "J3 tới U4 trên board", "green", "30,5 mm"), (62, .3, "Nhánh rẽ dài nhất ISO 11898 cho phép ở 1 Mbps", "blue", "0,3 m"), (104, 1.67, "1/3 chiều dài tới hạn, sườn 50 ns", "orange", "1,7 m"), (146, 5.0, "Chiều dài tới hạn: sóng đi và về vừa hết một sườn", "red", "5 m")):
        f.rect(190, y, X(m) - 190, 30, P[c][1], 4, P[c][0], 1.6); f.t(182, y + 21, v, 15, True, "end", P[c][0]); f.t(X(m) + 10 if m < 1 else X(m) - 10, y + 21, s, 14, True, "start" if m < 1 else "end", P[c][0])
    f.save("t-stub")


@fig
def frame():
    f = R(1000, 214)
    it = [("SOF", 1, "red"), ("ID", 11, "blue"), ("RTR", 1, "grey"), ("IDE", 1, "grey"), ("r0", 1, "grey"), ("DLC", 4, "purple"), ("Dữ liệu", 16, "green"), ("CRC", 15, "orange"), ("", 1, "grey"), ("ACK", 1, "red"), ("", 1, "grey"), ("EOF", 7, "grey")]
    u = [max(b * 15.5, 34) if b > 1 else 40 if n else 14 for n, b, _ in it]
    k = 1000 / sum(u); x = 0; pos = {}
    for (n, b, c), w in zip(it, u):
        w *= k
        f.rect(x, 50, w - 2, 62, P[c][1], 3, P[c][0], 1.6); pos[n] = x + w / 2
        f.t(x + w / 2, 79, n, 14 if w > 44 else 11.5, True, "middle", P[c][0], w - 4)
        if n:
            f.t(x + w / 2, 100, ("0 tới 64" if n == "Dữ liệu" else str(b)) + (" bit" if w > 50 else ""), 12, False, "middle", "#475569", w - 2)
        x += w
    for n, s, y, c in (("SOF", "bit bắt đầu", 136, "red"), ("ID", "loại tin, số nhỏ ưu tiên", 30, "blue"), ("DLC", "mấy byte", 30, "purple"), ("Dữ liệu", "tối đa 8 byte", 30, "green"), ("CRC", "kiểm lỗi", 30, "orange"), ("EOF", "7 bit 1", 30, "grey")):
        f.t(pos[n] if n != "SOF" else 0, y, s, 13.5, True, "start" if n == "SOF" else "middle", P[c][0])
    f.a([(pos["ACK"], 158), (pos["ACK"], 116)], "red", 2.6)
    f.t(pos["ACK"] + 60, 180, "node nhận kéo bus xuống mức 0 để nói: đã nhận", 14, True, "end", P["red"][0]); f.t(pos["ACK"] + 60, 202, "không ai trả lời thì node gửi coi là lỗi và gửi lại", 14, False, "end", "#475569")
    f.save("t-frame")


@fig
def arb():
    f = R(1000, 330)
    ids = [("STM32 gửi 0x120", "00100100000", "blue"), ("Pi gửi 0x128", "00100101000", "red")]
    dx, x0 = 62, 200
    for i in range(11):
        f.t(x0 + i * dx + dx / 2, 20, str(10 - i), 13, False, "middle", MUTED); f.raw(f'<path d="M{x0 + i * dx} 28 V286" stroke="{LINE}" stroke-width="1"/>')
    f.t(x0 - 12, 20, "bit ID", 13, False, "end", MUTED)
    for k, (n, b, c) in enumerate(ids):
        y = 44 + k * 84
        f.t(0, y + 24, n, 15, True, color=P[c][0])
        if k == 0:
            sq(f, x0, y, b, dx, 42, P[c][0], 3.6)
        else:
            sq(f, x0, y, b[:8], dx, 42, P[c][0], 3.6); f.line([(x0 + 8 * dx, y), (x0 + 11 * dx, y)], "#CBD5E1", 3.6, "8 6")
        for i, v in enumerate(b):
            if k == 0 or i < 8:
                f.t(x0 + i * dx + dx / 2, y + (62 if v == "0" else -5 if 0 else 62), v, 14, True, "middle", "#334155")
    f.rect(x0 + 7 * dx, 30, dx, 258, "#F59E0B", 0, op=.16)
    y = 224
    f.t(0, y + 24, "Trên bus", 15, True); sq(f, x0, y, ids[0][1], dx, 42, INK, 3.6)
    f.t(x0 + 7.5 * dx, 312, "Pi thả mức 1 nhưng thấy bus là 0: thua, dừng nói, chờ lượt sau", 14.5, True, "middle", "#C2410C")
    f.save("t-arb")


@fig
def bittime():
    f = R(1000, 352)
    for k, (t, sub, seg, c, sp) in enumerate((("STM32, CAN1", "42 MHz ÷ 6 = 7 MHz, một tq dài 143 ns", ((1, "đồng bộ", "grey"), (10, "BS1 = 10", "blue"), (3, "BS2 = 3", "cyan")), "blue", "78,6 %"),
                                              ("MCP2515, Y2", "8 MHz ÷ 2 = 4 MHz, một TQ dài 250 ns", ((1, "đồng bộ", "grey"), (2, "Prop = 2", "red"), (3, "PS1 = 3", "orange"), (2, "PS2 = 2", "orange")), "red", "75 %"))):
        y = 30 + k * 126
        n = sum(s[0] for s in seg); u = 760 / n; x = 200
        f.t(0, y + 24, t, 16, True, color=P[c][0]); f.para(0, y + 46, sub, 13, 180, "#475569")
        for b, s, cc in seg:
            f.rect(x, y, b * u, 56, P[cc][1], 0, P[cc][0], 1.8)
            for i in range(1, b):
                f.raw(f'<path d="M{x + i * u} {y + 40} V{y + 56}" stroke="{P[cc][0]}" stroke-width="1.2"/>')
            f.t(x + b * u / 2, y + 28, s, 14.5 if b > 1 else 11.5, True, "middle", P[cc][0], b * u - 2); x += b * u
        xs = 960 - seg[-1][0] * u
        f.raw(f'<path d="M{xs} {y - 12} V{y + 68}" stroke="#DC2626" stroke-width="3"/>'); f.t(xs - 8, y + 80, "điểm đọc " + sp, 14, True, "end", "#DC2626")
    f.raw('<path d="M200 282 H960" stroke="#334155" stroke-width="1.8"/>'); f.arrow((300, 282), (200, 282), "#334155", 12); f.arrow((860, 282), (960, 282), "#334155", 12); f.t(580, 274, "một bit = 2 µs ở 500 kbps", 15, True, "middle")
    f.t(0, 320, "Muốn 1 Mbps thì một bit chỉ còn 4 TQ trên MCP2515 với Y2 8 MHz, trong khi nó cần ít nhất 5 TQ.", 15, True, color="#B91C1C")
    f.t(0, 344, "Vì vậy board này dừng ở 500 kbps. Lên 1 Mbps phải thay Y2 bằng thạch anh 16 MHz.", 15, False, color="#334155")
    f.save("t-bit")


@fig
def adc():
    f = R(1000, 330)
    f.raw('<rect x="700" y="26" width="300" height="250" rx="12" fill="#E8F0FE" stroke="#1D4ED8" stroke-width="1.8"/>'); f.t(716, 52, "trong STM32", 14, True, color="#1D4ED8")
    f.t(54, 24, "+3,3 V", 14, True, "middle", "#DC2626"); W(f, [(54, 30), (54, 60)], "#DC2626", 3); f.raw('<g transform="translate(54,118)">'); f.res(0, 0, True, 116); f.raw("</g>"); W(f, [(54, 174), (54, 250)], INK); f.gnd(54, 250)
    W(f, [(76, 118), (230, 118)]); f.arrow((130, 118), (66, 118), INK, 13); f.t(92, 78, "RV1 10 kΩ", 14.5, True)
    f.raw('<g transform="translate(268,118) rotate(90)">'); f.res(0, 0, True, 76); f.raw("</g>"); W(f, [(306, 118), (700, 118)]); f.t(268, 94, "R7 1 kΩ", 14.5, True, "middle")
    f.cap(400, 118, 232, False); f.gnd(400, 232); f.t(424, 180, "C22 100 nF", 14.5, True); f.t(424, 200, "bể chứa lớn", 13, False, color=MUTED); f.dot(400, 118, "ctrl")
    f.t(560, 108, "dây trên board", 13.5, False, "middle", MUTED)
    W(f, [(700, 118), (742, 118)], "#1D4ED8"); f.raw('<path d="M742 118 L774 98" stroke="#1D4ED8" stroke-width="3"/><circle cx="742" cy="118" r="4" fill="#1D4ED8"/><circle cx="780" cy="118" r="4" fill="#1D4ED8"/>'); W(f, [(780, 118), (906, 118)], "#1D4ED8")
    f.raw('<g transform="translate(836,118) rotate(90)">'); f.res(0, 0, True, 60, "#1D4ED8"); f.raw("</g>"); f.t(836, 92, "6 kΩ", 13.5, True, "middle", "#1D4ED8")
    f.cap(906, 118, 226, False); f.gnd(906, 226); f.t(874, 168, "4 pF", 15, True, "end", "#1D4ED8"); f.t(874, 188, "gáo múc", 13, False, "end", MUTED); f.t(760, 142, "lấy mẫu", 13, False, "middle", MUTED)
    f.t(500, 312, "100 nF gấp 25 000 lần 4 pF: mỗi lần múc, bể chỉ vơi khoảng 1/6 của một bậc ADC 12 bit.", 15, True, "middle", "#15803D")
    f.save("t-adc")


@fig
def swd():
    f = R(1000, 420)
    f.card(0, 30, 200, 120, "U10  ST-LINK", "có cổng USB riêng", "grey", 17, 14); f.card(400, 30, 200, 120, "U9  TMUX1574", "bốn công tắc", "orange", 17, 14); f.card(800, 30, 200, 120, "U1  STM32", "SWDIO, SWCLK, NRST", "blue", 17, 14)
    for i, y in enumerate((56, 82, 108)):
        W(f, [(200, y), (400, y)], "#15803D", 3); W(f, [(600, y), (800, y)], "#15803D", 3); f.dot(690 + i * 16, y, "ctrl"); W(f, [(690 + i * 16, y), (690 + i * 16, 196)], "#15803D", 2.4)
    f.card(640, 196, 130, 54, "J2", "bộ nạp ngoài", "grey", 15.5, 13)
    W(f, [(100, 150), (100, 203), (290, 203)], "#DC2626", 3); f.t(110, 172, "5 V từ USB của ST-LINK", 13, True, color="#DC2626")
    f.card(290, 176, 130, 54, "Q1", "đảo mức", "purple", 15.5, 13); f.a([(420, 203), (500, 203), (500, 152)], "purple", 3); f.t(508, 190, "EN, mức 0 là bật", 13.5, True, color=P["purple"][0])
    rows = [("Cắm J5 và USB của ST-LINK", "Q1 dẫn, EN = 0", "công tắc đóng: nạp qua U10", "green"), ("Chỉ cắm J5", "EN được R16 kéo lên 3,3 V", "công tắc hở: J2 dùng tự do", "blue"), ("Chỉ cắm USB của ST-LINK", "U9 không có nguồn", "công tắc hở, không tuồn điện ngược vào STM32", "orange")]
    for i, (a, b, s, c) in enumerate(rows):
        y = 272 + i * 50
        f.rect(0, y, 1000, 42, P[c][1], 6, P[c][0], 1.4); f.t(16, y + 27, a, 15, True, color=P[c][0]); f.t(330, y + 27, b, 14.5, False, color="#334155"); f.t(600, y + 27, s, 14.5, True, color="#334155")
    f.save("t-swd")


@fig
def t_return():
    """Dòng về chạy ngay dưới dây nếu có mặt phẳng liền, phải đi vòng nếu mặt phẳng bị xẻ."""
    f = R(1000, 400)
    for k, (t, c, cut) in enumerate((("Mặt phẳng liền bên dưới", "green", False), ("Mặt phẳng bị xẻ một khe", "red", True))):
        x = k * 510
        f.pane(x, 0, 490, 400, t, c)
        f.rect(x + 24, 62, 442, 190, "#DDE3E1", 6)
        if cut:
            f.rect(x + 226, 62, 34, 138, "white")
        f.line([(x + 60, 112), (x + 430, 112)], "#DC2626", 6); f.arrow((x + 200, 112), (x + 216, 112), "#DC2626", 15)
        for q, n in ((x + 60, "chip A"), (x + 430, "chip B")):
            f.rect(q - 15, 98, 30, 28, "#22313a", 4); f.t(q, 90, n, 13, True, "middle")
        if cut:
            p = [(x + 430, 136), (x + 290, 136), (x + 276, 218), (x + 210, 218), (x + 196, 136), (x + 60, 136)]
            f.t(x + 243, 186, "khe", 12.5, True, "middle", "#B91C1C")
        else:
            p = [(x + 430, 124), (x + 60, 124)]
        f.line(p, "#2563EB", 4, dash="9 6"); f.arrow((p[-1][0] + 60, p[-1][1]), (p[-1][0] + 30, p[-1][1]), "#2563EB", 14)
        f.t(x + 40, 240, "đồng GND", 13, False, color="#64748B")
        f.t(x + 24, 282, "Đỏ: dòng đi. Xanh đứt: dòng về.", 13.5, True, color="#334155")
        f.para(x + 24, 308, "Dòng về tự chọn đường nằm sát dưới dây đi. Vòng nhỏ, ít phát nhiễu và cũng ít bắt nhiễu." if not cut else "Dòng về phải đi vòng qua đầu khe. Vòng to ra như một ăng-ten, và hai dây cùng vượt khe sẽ nhiễu sang nhau.", 14.5, 444, "#334155", lh=1.4)
    f.save("t-return")


if __name__ == "__main__":
    for g in FIGS:
        g()
    print(len(FIGS), "hình lý thuyết")
