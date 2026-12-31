"""Vẽ hình minh họa mạch điện bằng SVG rồi xuất PNG/PDF (dùng chung cho 01 và 02).

Mỗi ký hiệu là ký hiệu mạch thật (MOSFET có body diode, motor, cell pin, cầu chì, shunt...),
không phải ô chữ. Màu dây: power đỏ, gnd đen, ctrl xanh dương, sense xanh lá, fault cam nét đứt.

Xuất ảnh cần Node.js + playwright (Chromium) và font DejaVu Sans.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
from html import escape
from pathlib import Path

INK, MUTED, LINE = "#1c2b33", "#5d6d75", "#c9d3d7"
C = {"power": "#d23c2e", "gnd": "#33424a", "ctrl": "#1f6fd1", "sense": "#1b8a4b", "fault": "#e07b00", "off": "#b4bfc4"}
W_ = {"power": 5, "gnd": 5, "ctrl": 2.6, "sense": 2.6, "fault": 2.6, "off": 2.6}


def width(s: str, size: float, bold=False) -> float:
    n = sum(0.34 if c in "il.,:;'|!·()[] " else 0.86 if c in "mwMW%Ω→←" else 0.72 if c.isupper() else 0.62 for c in s)
    return n * size * (1.08 if bold else 1.0)


class Fig:
    def __init__(self, w: int, h: int, title: str = ""):
        self.w, self.h, self.p = w, h, []
        if title:
            self.text(36, 50, title, 28, bold=True)

    def raw(self, s):
        self.p.append(s)

    # ------------------------------------------------------------ chữ
    def text(self, x, y, s, size=17, bold=False, anchor="start", color=INK, maxw=None):
        """Nhiều dòng: tách bằng \\n. maxw: báo lỗi nếu chữ rộng hơn khung."""
        for i, ln in enumerate(s.split("\n")):
            if maxw and width(ln, size, bold) > maxw:
                raise ValueError(f"chữ tràn khung ({width(ln, size, bold):.0f} > {maxw}): {ln!r}")
            self.raw(f'<text x="{x}" y="{y + i * size * 1.3:.1f}" font-size="{size}" font-weight="{700 if bold else 400}" '
                     f'text-anchor="{anchor}" fill="{color}">{escape(ln)}</text>')

    def num(self, x, y, n, color=INK):
        self.raw(f'<circle cx="{x}" cy="{y}" r="16" fill="{color}"/>')
        self.text(x, y + 6.5, str(n), 18, True, "middle", "white")

    # ------------------------------------------------------------ dây, mũi tên
    def wire(self, pts, kind="power", arrow=False, w=None, dash=None, color=None):
        col, sw = color or C[kind], w or W_[kind]
        dash = dash or ("9 6" if kind == "fault" else None)
        d = "M" + " L".join(f"{x} {y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{da}/>')
        if arrow:
            self.arrow(pts[-2], pts[-1], col, 6 + 2.2 * sw)

    def arrow(self, a, b, col, s=16):
        """Đầu mũi tên tại b theo hướng a->b."""
        import math
        t = math.atan2(b[1] - a[1], b[0] - a[0])
        q = [(b[0] + s * 0.35 * math.cos(t), b[1] + s * 0.35 * math.sin(t))]
        for k in (2.6, -2.6):
            q.append((b[0] + s * math.cos(t + k), b[1] + s * math.sin(t + k)))
        self.raw(f'<path d="M{q[0][0]:.1f} {q[0][1]:.1f} L{q[1][0]:.1f} {q[1][1]:.1f} L{q[2][0]:.1f} {q[2][1]:.1f}Z" fill="{col}"/>')

    def flow(self, pts, color="#ff9b21", w=13, dash=None, at=(0.16, 0.9)):
        """Đường dòng điện nổi bật (mờ, rộng); mũi tên đặt ở các tỉ lệ `at` trên mỗi đoạn dài."""
        d = "M" + " L".join(f"{x} {y}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity="0.45" stroke-width="{w}" stroke-linejoin="round"{da}/>')
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) + abs(a[1] - b[1]) >= 90:
                for t in at:
                    m = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                    self.arrow(a, m, "#e36f00", 21)

    def dot(self, x, y, kind="power"):
        self.raw(f'<circle cx="{x}" cy="{y}" r="6" fill="{C[kind]}"/>')

    def tag(self, x, y, s, kind="ctrl", anchor="start"):
        """Nhãn net kiểu KiCad."""
        w = width(s, 14, True) + 16
        x0 = {"start": x, "end": x - w, "middle": x - w / 2}[anchor]
        self.raw(f'<rect x="{x0:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="5" fill="white" stroke="{C[kind]}" stroke-width="1.8"/>')
        self.text(x0 + w / 2, y + 5, s, 14, True, "middle", C[kind])

    # ------------------------------------------------------------ khung
    def panel(self, x, y, w, h, fill="#f6f8f9", stroke=LINE, r=14, dash=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{da}/>')

    def chip(self, x, y, w, h, name, sub="", pins=5, fill="#22313a"):
        """IC nhìn từ trên: thân đen, chân hai bên."""
        step = h / (pins + 1)
        for i in range(pins):
            for px in (x - 10, x + w):
                self.raw(f'<rect x="{px}" y="{y + step * (i + 1) - 4:.1f}" width="10" height="8" fill="#9aa7ad"/>')
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}"/><circle cx="{x + 16}" cy="{y + 16}" r="5" fill="#6d7f88"/>')
        n = len(sub.split("\n")) if sub else 0
        y0 = y + h / 2 + 7 - n * 10
        self.text(x + w / 2, y0, name, 22, True, "middle", "white", w - 12)
        if sub:
            self.text(x + w / 2, y0 + 26, sub, 14, False, "middle", "#d5dfe3", w - 8)

    def board(self, x, y, w, h, name, sub="", fill="#1f6d57"):
        """Board ngoài (devkit, controller): PCB xanh với hàng chân."""
        self.raw(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}"/>')
        for cx, cy in ((x + 12, y + 12), (x + w - 12, y + 12), (x + 12, y + h - 12), (x + w - 12, y + h - 12)):
            self.raw(f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="white" stroke="#e8c25a" stroke-width="2.5"/>')
        n = len(sub.split("\n")) if sub else 0
        y0 = y + h / 2 + 6 - n * 10
        self.text(x + w / 2, y0, name, 19, True, "middle", "white", w - 14)
        if sub:
            self.text(x + w / 2, y0 + 25, sub, 14, False, "middle", "#d9efe7", w - 14)

    # ------------------------------------------------------------ linh kiện
    def _g(self, x, y, body, rot=0, flip=False):
        sx = " scale(-1,1)" if flip else ""
        self.raw(f'<g transform="translate({x},{y}){sx} rotate({rot})">{body}</g>')

    def nmos(self, x, y, state=None, rot=0, flip=False, p=False):
        """MOSFET kênh N (p=True: kênh P). Dọc: D trên (y-44), S dưới (y+44), gate bên trái (x-44).
        state: 'on' tô xanh, 'off' xám, None màu mực."""
        col = {"on": "#0f8a4a", "off": "#8d9aa0", None: INK}[state]
        bg = {"on": "#dff5e8", "off": "#f0f2f3", None: "white"}[state]
        a = "M-14 0 L-3 -5.5 L-3 5.5Z" if not p else "M-1 0 L-12 -5.5 L-12 5.5Z"  # kênh N: mũi tên chỉ vào kênh dẫn
        dio = "M16 -7 L9 6 L23 6Z" if not p else "M16 7 L9 -6 L23 -6Z"
        bar = "M8 -8 H24" if not p else "M8 8 H24"
        self._g(x, y, f'''<circle r="33" fill="{bg}" stroke="{col}" stroke-width="2"/>
<g fill="none" stroke="{col}" stroke-width="2.8" stroke-linecap="round">
<path d="M-44 0 H-22 M-22 -17 V17"/><path d="M-15 -20 V-10 M-15 -5 V5 M-15 10 V20"/>
<path d="M-15 -15 H0 V-44 M-15 15 H0 V44 M-15 0 H0 V15"/><path d="M0 -22 H16 V22 H0" stroke-width="2"/><path d="{bar}" stroke-width="2.4"/></g>
<path d="{a}" fill="{col}"/><path d="{dio}" fill="{col}"/>''', rot, flip)

    def motor(self, x, y, r=46, name="M"):
        self.raw(f'<rect x="{x - r - 9}" y="{y - 13}" width="{2 * r + 18}" height="26" rx="4" fill="#8b979d"/>'
                 f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff6e8" stroke="{INK}" stroke-width="3.4"/>')
        self.text(x, y + 13, name, 38, True, "middle")

    def fuse(self, x, y, w=62):
        self.raw(f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" rx="6" fill="white" stroke="{INK}" stroke-width="2.6"/>'
                 f'<path d="M{x - w / 2} {y} H{x + w / 2}" stroke="{C["power"]}" stroke-width="2.4"/>')

    def res(self, x, y, vertical=True, L=60, color=INK):
        a, b = (24, L) if vertical else (L, 24)
        self.raw(f'<rect x="{x - a / 2}" y="{y - b / 2}" width="{a}" height="{b}" rx="3" fill="#fdeed3" stroke="{color}" stroke-width="2.6"/>')

    def cap(self, x, y0, y1, polar=True):
        m = (y0 + y1) / 2
        self.raw(f'<path d="M{x} {y0} V{m - 6} M{x} {m + 6} V{y1}" stroke="{INK}" stroke-width="2.6"/>'
                 f'<path d="M{x - 22} {m - 6} H{x + 22} M{x - 22} {m + 6} H{x + 22}" stroke="{INK}" stroke-width="4.5"/>')
        if polar:
            self.text(x - 38, m - 8, "+", 20, True)

    def tvs(self, x, y0, y1):
        m = (y0 + y1) / 2
        self.raw(f'<path d="M{x} {y0} V{m - 13} M{x} {m + 13} V{y1}" stroke="{INK}" stroke-width="2.6"/>'
                 f'<path d="M{x} {m - 13} L{x - 15} {m + 13} H{x + 15}Z" fill="{INK}"/>'
                 f'<path d="M{x - 21} {m - 7} L{x - 15} {m - 13} H{x + 15} L{x + 21} {m - 19}" fill="none" stroke="{INK}" stroke-width="3"/>')

    def tvs2(self, x, y0, y1):
        """TVS hai chiều: hai diode đối đầu."""
        m = (y0 + y1) / 2
        self.raw(f'<path d="M{x} {y0} V{m - 24} M{x} {m + 24} V{y1}" stroke="{INK}" stroke-width="2.6"/>'
                 f'<path d="M{x} {m} L{x - 14} {m - 24} H{x + 14}Z M{x} {m} L{x - 14} {m + 24} H{x + 14}Z" fill="{INK}"/>'
                 f'<path d="M{x - 20} {m + 6} L{x - 14} {m} H{x + 14} L{x + 20} {m - 6}" fill="none" stroke="{INK}" stroke-width="3"/>')

    def diode(self, x, y0, y1):
        """Diode dọc, cathode ở trên."""
        m = (y0 + y1) / 2
        self.raw(f'<path d="M{x} {y0} V{m - 12} M{x} {m + 12} V{y1}" stroke="{INK}" stroke-width="2.6"/>'
                 f'<path d="M{x} {m - 12} L{x - 14} {m + 12} H{x + 14}Z" fill="{INK}"/>'
                 f'<path d="M{x - 15} {m - 12} H{x + 15}" stroke="{INK}" stroke-width="3.4"/>')

    def ind(self, x, y, n=4, color=INK):
        """Cuộn cảm ngang, bắt đầu tại x, dài 24·n."""
        self.raw(f'<rect x="{x}" y="{y - 5}" width="{24 * n}" height="10" fill="white"/><path d="M{x} {y}'
                 + " a12 12 0 0 1 24 0" * n + f'" fill="none" stroke="{color}" stroke-width="3.4"/>')

    def gnd(self, x, y):
        self.raw(f'<path d="M{x} {y} V{y + 9} M{x - 17} {y + 9} H{x + 17} M{x - 11} {y + 16} H{x + 11} M{x - 5} {y + 23} H{x + 5}" stroke="{INK}" stroke-width="2.8"/>')

    def cell(self, x, y, w=74, h=104, level=0.8, color="#45b36b", label=""):
        """Cell pin trụ, tâm trên cùng tại (x, y); level 0..1 là mức đầy."""
        b, t = y + h, y + 10
        lv = b - 5 - (h - 20) * level
        self.raw(f'<rect x="{x - 13}" y="{y}" width="26" height="12" rx="3" fill="#8b979d"/>'
                 f'<rect x="{x - w / 2}" y="{t}" width="{w}" height="{h - 10}" rx="9" fill="white" stroke="{INK}" stroke-width="2.8"/>'
                 f'<rect x="{x - w / 2 + 5}" y="{lv:.1f}" width="{w - 10}" height="{b - 5 - lv:.1f}" rx="5" fill="{color}"/>')
        if label:
            self.text(x, (t + b) / 2 + 7, label, 18, True, "middle")

    def term(self, x, y, s, side="right", kind="power"):
        self.raw(f'<circle cx="{x}" cy="{y}" r="11" fill="#f2c94c" stroke="{INK}" stroke-width="2.6"/>')
        self.text(x + (20 if side == "right" else -20), y + 6, s, 17, True, "start" if side == "right" else "end")

    def source(self, s, y=None):
        """Dòng nguồn tham khảo ở chân hình."""
        self.text(36, y or self.h - 14, "Nguồn: " + s, 14, color=MUTED, maxw=self.w - 60)

    def legend(self, x, y, kinds):
        names = {"power": "dòng công suất", "gnd": "dòng hồi (GND)", "ctrl": "điều khiển", "sense": "đo lường", "fault": "báo lỗi"}
        for k in kinds:
            self.wire([(x, y), (x + 36, y)], k)
            self.text(x + 46, y + 5.5, names[k], 15, color=MUTED)
            x += 70 + width(names[k], 15)

    # ------------------------------------------------------------ xuất file
    def svg(self) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'font-family="DejaVu Sans, sans-serif"><rect width="100%" height="100%" fill="white"/>{"".join(self.p)}</svg>')


_JS = r"""
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[1], 'utf8'));
  const b = await chromium.launch();
  for (const j of jobs) {
    const p = await b.newPage({ viewport: { width: j.w, height: j.h }, deviceScaleFactor: 1.6 });
    await p.setContent('<style>@page{margin:0;size:' + j.w + 'px ' + j.h + 'px}body{margin:0}svg{display:block}</style>' + j.svg);
    if (j.png) await p.screenshot({ path: j.png });
    if (j.pdf) await p.pdf({ path: j.pdf, width: j.w + 'px', height: j.h + 'px', printBackground: true, pageRanges: '1' });
    await p.close();
  }
  await b.close();
})();
"""


def export(jobs: list[tuple[Fig, Path | None, Path | None]]) -> None:
    """jobs: (hình, đường dẫn PNG, đường dẫn PDF)."""
    data = [dict(w=f.w, h=f.h, svg=f.svg(), png=str(a) if a else None, pdf=str(b) if b else None) for f, a, b in jobs]
    with tempfile.TemporaryDirectory() as d:
        src = Path(d) / "jobs.json"
        src.write_text(json.dumps(data), encoding="utf-8")
        subprocess.run(["node", "-e", _JS, str(src)], check=True)
    for _, a, b in jobs:
        for q in (a, b):
            if q:
                print("wrote", q)
