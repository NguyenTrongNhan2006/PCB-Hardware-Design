"""Bộ vẽ cho báo cáo docs/report: kế thừa ký hiệu mạch của tools/draw.py, đổi sang font Inter và bảng màu báo cáo."""
from __future__ import annotations

import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "tools"))
import draw  # noqa: E402
from draw import C, INK, Fig, W_  # noqa: E402

OUT = ROOT / "docs/report/figs"
MUTED, LINE = "#64748B", "#CBD5E1"
# tên: (màu đậm, màu nền)
P = {
    "purple": ("#4338CA", "#EEF0FF"), "teal": ("#0F766E", "#E7F6F3"), "blue": ("#1D4ED8", "#E8F0FE"),
    "orange": ("#C2410C", "#FFF3E8"), "red": ("#B91C1C", "#FDECEC"), "green": ("#15803D", "#E9F8EF"),
    "cyan": ("#0E7490", "#E6F7FB"), "grey": ("#475569", "#F1F5F9"),
}
C.update(power="#DC2626", gnd="#334155", ctrl="#2563EB", sense="#15803D", fault="#EA580C")
try:
    from PIL import ImageFont
    _F = {b: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{'Bold' if b else 'Regular'}.otf", 100) for b in (0, 1)}

    def width(s, size, bold=False):
        return _F[bool(bold)].getlength(s) * size / 100
except Exception:  # không có Pillow/Inter: dùng ước lượng
    width = draw.width
draw.width = width


class R(Fig):
    def __init__(self, w, h):
        super().__init__(w, h)

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'font-family="Inter">{"".join(self.p)}</svg>')

    def save(self, name):
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / f"{name}.svg").write_text(self.svg(), encoding="utf-8")

    # --- chữ
    def text(self, x, y, s, size=17, bold=False, anchor="start", color=INK, maxw=None):
        """Như Fig.text, thêm chỉ số dưới: V_GS, R_DS(on), Q_gd."""
        n = len(self.p)
        super().text(x, y, s, size, bold, anchor, color, maxw)
        for k in range(n, len(self.p)):
            self.p[k] = re.sub(r"\b([VRQI])_([^\W\d_]+(?:\((?:on|th)\))?)",
                               lambda m: f'{m[1]}<tspan font-size="{size * .72:.1f}" dy="{size * .2:.1f}">{m[2]}</tspan><tspan dy="{-size * .2:.1f}">&#8203;</tspan>', self.p[k])

    def t(self, x, y, s, size=16, bold=False, anchor="start", color=INK, maxw=None):
        self.text(x, y, s, size, bold, anchor, color, maxw)

    def para(self, x, y, s, size=15, maxw=300, color=INK, anchor="start", lh=1.38, bold=False):
        """Tự xuống dòng; trả về y của dòng kế tiếp."""
        s = re.sub(r"(\d) (?=(?:V|A|W|J|mV|mA|ms|µs|ns|nC|µF|%|Ω|kΩ|mΩ|kHz|rpm)\b|%|Ω)", "\\1\u00a0", s)  # số đi liền đơn vị
        for block in s.split("\n"):
            cur = ""
            for w in block.split(" "):
                if cur and width(cur + " " + w, size, bold) > maxw:
                    self.text(x, y, cur, size, bold, anchor, color); y += size * lh; cur = w
                else:
                    cur = (cur + " " + w).strip()
            self.text(x, y, cur, size, bold, anchor, color); y += size * lh
        return y

    def sub(self, x, y, base, sub, size=16, bold=False, anchor="start", color=INK, tail=""):
        self.raw(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" fill="{color}">'
                 f'{escape(base)}<tspan font-size="{size * .7:.1f}" dy="{size * .22:.1f}">{escape(sub)}</tspan>'
                 f'<tspan dy="{-size * .22:.1f}">{escape(tail)}</tspan></text>')

    # --- khung
    def card(self, x, y, w, h, title="", sub="", col="purple", size=17, ssize=14, r=10, dash=None, fill=None, maxw=None, dy=0):
        c, bg = P[col]
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill or bg}" stroke="{c}" stroke-width="1.8"{da}/>')
        lines = sub.split("\n") if sub else []
        tl = title.split("\n") if title else []
        tot = len(tl) * size * 1.22 + len(lines) * ssize * 1.32
        yy = y + h / 2 - tot / 2 + size * .92 + dy
        for ln in tl:
            self.text(x + w / 2, yy, ln, size, True, "middle", c, maxw or w - 8); yy += size * 1.22
        yy += (ssize - size) * .55
        for ln in lines:
            self.text(x + w / 2, yy, ln, ssize, False, "middle", "#334155", maxw or w - 8); yy += ssize * 1.32

    def pane(self, x, y, w, h, title="", col="grey", size=17):
        c, bg = P[col]
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="#FBFCFE" stroke="{LINE}" stroke-width="1.4"/>')
        if title:
            self.raw(f'<path d="M{x} {y + 34} V{y + 12} a12 12 0 0 1 12 -12 H{x + w - 12} a12 12 0 0 1 12 12 V{y + 34}Z" fill="{bg}"/>'
                     f'<path d="M{x} {y + 34} H{x + w}" stroke="{c}" stroke-width="1.6"/>')
            self.text(x + 14, y + 23, title, size, True, "start", c, w - 20)

    def a(self, pts, col="ctrl", w=2.4, dash=None, both=False):
        """Mũi tên mảnh."""
        c = C.get(col) or P[col][0]
        self.wire(pts, "ctrl", True, w, dash, c)
        if both:
            self.arrow(pts[1], pts[0], c, 6 + 2.2 * w)

    def pill(self, x, y, s, col="purple", size=13, anchor="middle", solid=False):
        c, bg = P[col]
        w = width(s, size, True) + 16
        x0 = {"start": x, "end": x - w, "middle": x - w / 2}[anchor]
        self.raw(f'<rect x="{x0:.1f}" y="{y - size * .95:.1f}" width="{w:.1f}" height="{size * 1.75:.1f}" rx="{size * .87:.1f}" '
                 f'fill="{c if solid else "white"}" stroke="{c}" stroke-width="1.5"/>')
        self.text(x0 + w / 2, y + size * .28, s, size, True, "middle", "white" if solid else c)

    def hmos(self, x, y, state=None, s=1.0):
        """MOSFET kênh N nằm ngang: S bên trái (x-44), D bên phải (x+44), gate phía dưới. Body diode dẫn từ trái sang phải."""
        self.raw(f'<g transform="translate({x},{y}) scale({s}) rotate(90)">'); self.nmos(0, 0, state, flip=True); self.raw("</g>")

    def begin(self, x, y, s=1.0):
        self.raw(f'<g transform="translate({x},{y}) scale({s})">')

    def end(self):
        self.raw("</g>")

    # --- đồ thị
    def axes(self, x, y, w, h, xl="", yl="", col=INK):
        """Gốc tại (x, y) góc dưới trái."""
        self.raw(f'<path d="M{x} {y - h} V{y} H{x + w}" fill="none" stroke="{col}" stroke-width="1.8"/>')
        self.arrow((x, y), (x, y - h), col, 9); self.arrow((x, y), (x + w, y), col, 9)
        if yl:
            self.text(x + 8, y - h + 4, yl, 14, True, color=col)
        if xl:
            self.text(x + w, y + 19, xl, 14, True, "end", col)

    def line(self, pts, col="#4338CA", w=3, dash=None, fill=None, op=1):
        d = "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<path d="{d}" fill="{fill or "none"}" fill-opacity="{op}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"{da}/>')

    def rect(self, x, y, w, h, fill, r=0, stroke="none", sw=1, op=1):
        self.raw(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>')

    # --- cầu H: gốc (x, y) là góc trên trái, khổ gốc 360 x 372
    def hbridge(self, x, y, s, on, flow=None, body=(), label=True, shunt=True, dash=None, color="#ff9b21"):
        name = {1: "Q2", 2: "Q4", 3: "Q5", 4: "Q6"}
        self.begin(x, y, s)
        xl, xr, yt, ym, yb = 62, 298, 20, 172, 338
        xm = (xl + xr) // 2
        self.wire([(xl, yt), (xr, yt)]); self.wire([(xl, yb), (xr, yb)], "gnd")
        for q in (xl, xr):
            self.wire([(q, yt), (q, yt + 28)]); self.wire([(q, yt + 116), (q, ym + 38)], w=3.4, color=INK)
            self.wire([(q, ym + 126), (q, yb)], "gnd")
        self.wire([(xl, ym), (xr, ym)], w=3.4, color=INK)
        pth = {
            "fwd": [(xl, yt), (xl, ym), (xr, ym), (xr, yb)], "rev": [(xr, yt), (xr, ym), (xl, ym), (xl, yb)],
            "slow": [(xl, yb), (xl, ym), (xr, ym), (xr, yb), (xl, yb)], "regen": [(xr, yb), (xr, ym), (xl, ym), (xl, yt)],
            "slowr": [(xr, yb), (xr, ym), (xl, ym), (xl, yb), (xr, yb)],
            "coast": [(xl, yb), (xl, ym), (xr, ym), (xr, yt)], "short": [(xl, yt), (xl, yb)],
        }.get(flow)
        if pth:
            self.flow(pth, dash=dash, color="#EF4444" if flow == "short" else color, at=(.2, .86))
        for q, hi, lo, fl in ((xl, 1, 2, False), (xr, 3, 4, True)):
            for n, yy in ((hi, yt + 72), (lo, ym + 82)):
                self.nmos(q, yy, "on" if n in on else "off", flip=fl)
                if label:
                    self.text(q + (-48 if not fl else 48), yy - 14, name[n], 20, True, "end" if not fl else "start",
                              "#15803D" if n in on else ("#C2410C" if n in body else "#64748B"))
        self.motor(xm, ym, 40)
        self.text(xm, yt - 8, "VM", 19, True, "middle", C["power"])
        if shunt:
            self.wire([(xm, yb), (xm, yb + 10)], "gnd"); self.gnd(xm, yb + 10)
        self.end()
