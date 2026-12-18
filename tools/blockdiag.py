"""Tiny SVG block-diagram toolkit shared by the project diagrams.

Visual language follows docs/images/Block_Diagram_A56.svg of 03_STM32F407VET6devkit_CAN:
A4 landscape sheet (1120 x 792 user units), title block, numbered bands, rounded boxes,
orthogonal wires with bus labels, footer with sheet number.

Wire kinds (also drawn in the legend):
  power    thick red        - power / current path
  control  teal             - control signals
  meas     blue             - measurement / sense signals
  prot     orange, dashed   - protection / fault signals
Box styles: "block" (on-board), "core" (main IC, highlighted), "ext" (off-board, dashed).

Every text is width-checked against its box (DejaVu Sans estimate); overflow raises
ValueError so a too-long label never reaches the PDF silently.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from html import escape

W, H = 1120, 792
INK, INK2, ACCENT, RULE, BORDER = "#172e36", "#3e545b", "#28635f", "#b7c6c7", "#98a9ad"
KINDS = {
    "power": dict(color="#b03a2e", width=3.2, dash=None, name="Công suất"),
    "control": dict(color="#28635f", width=1.8, dash=None, name="Điều khiển"),
    "meas": dict(color="#2f63a8", width=1.8, dash=None, name="Đo lường"),
    "prot": dict(color="#c2730c", width=1.8, dash="6 4", name="Bảo vệ / fault"),
}
FONT = "Inter, DejaVu Sans, sans-serif"


def text_width(s: str, size: float, bold: bool = False) -> float:
    """Rough DejaVu Sans advance width (px) - good enough for overflow checks."""
    w = 0.0
    for ch in s:
        if ch in "il.,:;'|!·":
            w += 0.32
        elif ch in " ()[]/-–":
            w += 0.40
        elif ch.isupper() or ch in "mwMW%µΩ≥≤±→⇄⇒":
            w += 0.72
        elif ch.isdigit():
            w += 0.64
        else:
            w += 0.58
    return w * size * (1.07 if bold else 1.0)


@dataclass
class Box:
    x: float
    y: float
    w: float
    h: float

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    @property
    def r(self):
        return self.x + self.w

    @property
    def b(self):
        return self.y + self.h


@dataclass
class Sheet:
    title: str
    subtitle: str
    rev: str
    meta: str
    sheet_id: str
    parts: list[str] = field(default_factory=list)

    # ------------------------------------------------------------------ text
    def text(self, x, y, s, size=13.5, bold=False, anchor="start", fill=INK2, maxw=None):
        if maxw is not None and text_width(s, size, bold) > maxw:
            raise ValueError(f"text too wide ({text_width(s, size, bold):.0f} > {maxw:.0f}): {s!r}")
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{700 if bold else 400}" '
            f'text-anchor="{anchor}" fill="{fill}">{escape(s)}</text>'
        )

    def band(self, y, num, label, x=36):
        self.text(x, y, f"{num}    {label}", size=14, bold=True, fill=ACCENT)

    # ------------------------------------------------------------------ boxes
    def box(self, x, y, w, h, title, lines=(), tag=None, style="block", title_size=15.5):
        fill, stroke, sw, dash = {
            "block": ("white", BORDER, 1.35, None),
            "core": ("#e8f1f0", ACCENT, 1.8, None),
            "ext": ("#f5f7f7", BORDER, 1.35, "5 4"),
        }[style]
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
        )
        n = len(lines)
        line_h = 19
        block_h = 20 + n * line_h
        y0 = y + (h - block_h) / 2 + 15
        self.text(x + w / 2, y0, title, size=title_size, bold=True, anchor="middle", fill=INK, maxw=w - 14)
        for i, ln in enumerate(lines):
            self.text(x + w / 2, y0 + 22 + i * line_h, ln, size=13, anchor="middle", fill=INK2, maxw=w - 14)
        if tag:
            self.text(x + 7, y + 13, tag, size=9.5, bold=True, fill=ACCENT)
        return Box(x, y, w, h)

    def core(self, x, y, w, h, kicker, title, sub, lines, tag=None):
        """Main IC box in the style of the A56 MCU block."""
        self.parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="#e8f1f0" stroke="{ACCENT}" stroke-width="1.8"/>'
        )
        cx = x + w / 2
        self.text(cx, y + 30, kicker, size=13, bold=True, anchor="middle", fill=ACCENT, maxw=w - 20)
        self.text(cx, y + 58, title, size=20, bold=True, anchor="middle", fill=INK, maxw=w - 20)
        self.text(cx, y + 80, sub, size=13, anchor="middle", fill=INK2, maxw=w - 20)
        self.parts.append(f'<path d="M{x + 24} {y + 96} H{x + w - 24}" stroke="{RULE}" stroke-width="1"/>')
        for i, ln in enumerate(lines):
            self.text(cx, y + 120 + i * 21, ln, size=13, anchor="middle", fill=INK2, maxw=w - 20)
        if tag:
            self.text(x + 7, y + 13, tag, size=9.5, bold=True, fill=ACCENT)
        return Box(x, y, w, h)

    # ------------------------------------------------------------------ wires
    def wire(self, pts, kind, label=None, at=None, anchor="middle", start=False, end=True, hops=(), lsize=12):
        """Orthogonal polyline. hops = [(x, y)] crossing points drawn as a small bridge
        (only on horizontal segments)."""
        k = KINDS[kind]
        d = f"M{pts[0][0]} {pts[0][1]}"
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            seg_hops = sorted(
                [hx for hx, hy in hops if hy == y0 == y1 and min(x0, x1) < hx < max(x0, x1)],
                reverse=x1 < x0,
            )
            for hx in seg_hops:
                s = 1 if x1 > x0 else -1
                d += f" H{hx - 6 * s} a6 6 0 0 {1 if s > 0 else 0} {12 * s} 0"
            d += f" H{x1}" if y0 == y1 else f" V{y1}" if x0 == x1 else f" L{x1} {y1}"
        mk = k["color"].lstrip("#")
        dash = f' stroke-dasharray="{k["dash"]}"' if k["dash"] else ""
        ms = f' marker-start="url(#s{mk})"' if start else ""
        me = f' marker-end="url(#e{mk})"' if end else ""
        self.parts.append(
            f'<path d="{d}" stroke="{k["color"]}" fill="none" stroke-width="{k["width"]}" '
            f'stroke-linejoin="round"{dash}{ms}{me}/>'
        )
        if label:
            lx, ly = at
            for i, part in enumerate(label.split("\n")):
                self.text(lx, ly + i * 15, part, size=lsize, bold=(i == 0), anchor=anchor, fill=k["color"])

    def dot(self, x, y, kind):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="3.6" fill="{KINDS[kind]["color"]}"/>')

    # ------------------------------------------------------------------ output
    def svg(self, footer_note: str) -> str:
        defs = []
        for k in KINDS.values():
            c = k["color"]
            m = c.lstrip("#")
            defs.append(
                f'<marker id="e{m}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">'
                f'<path d="M0 0L8 4L0 8Z" fill="{c}"/></marker>'
                f'<marker id="s{m}" viewBox="0 0 8 8" refX="1" refY="4" markerWidth="6" markerHeight="6" orient="auto">'
                f'<path d="M8 0L0 4L8 8Z" fill="{c}"/></marker>'
            )
        head = Sheet(self.title, self.subtitle, self.rev, self.meta, self.sheet_id)
        head.text(36, 42, self.title, size=30, bold=True, fill=INK)
        head.text(36, 70, self.subtitle, size=16, bold=True, fill=ACCENT)
        head.text(1084, 41, self.rev, size=16, bold=True, anchor="end", fill=ACCENT)
        head.text(1084, 68, self.meta, size=14, anchor="end", fill=INK)
        head.parts.append(f'<path d="M36 88 H1084" stroke="{RULE}" stroke-width="1.2"/>')
        # footer: legend + note + sheet id
        foot = Sheet("", "", "", "", "")
        foot.parts.append(f'<path d="M36 742 H1084" stroke="{RULE}" stroke-width="1.2"/>')
        x = 36
        for k in KINDS.values():
            dash = f' stroke-dasharray="{k["dash"]}"' if k["dash"] else ""
            m = k["color"].lstrip("#")
            foot.parts.append(
                f'<path d="M{x} 724 H{x + 34}" stroke="{k["color"]}" stroke-width="{k["width"]}"{dash} marker-end="url(#e{m})"/>'
            )
            foot.text(x + 42, 728.5, k["name"], size=12, fill=INK2)
            x += 42 + text_width(k["name"], 12) + 26
        foot.parts.append(
            f'<rect x="{x}" y="716" width="34" height="16" rx="4" fill="#f5f7f7" stroke="{BORDER}" stroke-dasharray="5 4"/>'
        )
        foot.text(x + 42, 728.5, "Ngoài board", size=12, fill=INK2)
        foot.text(36, 766, footer_note, size=12.5, fill=INK2, maxw=880)
        foot.text(1084, 766, self.sheet_id, size=12.5, bold=True, anchor="end", fill=ACCENT)
        body = "\n".join(head.parts + self.parts + foot.parts)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 {W} {H}">\n'
            f"<title>{escape(self.title)} — {escape(self.subtitle)}</title>\n"
            f'<defs>{"".join(defs)}</defs>\n<rect width="{W}" height="{H}" fill="white"/>\n'
            f'<g xml:space="preserve" font-family="{FONT}" fill="{INK}">\n{body}\n</g>\n</svg>\n'
        )
