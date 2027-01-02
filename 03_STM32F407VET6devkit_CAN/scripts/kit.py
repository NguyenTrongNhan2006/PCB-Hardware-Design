"""Bộ vẽ của báo cáo 03: dùng lại report_kit.py và board_view.py của 01, đổi dữ liệu board, màu net và chiều nhìn."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "01_DC_Motor_Controller/scripts"))
import board_view as bv  # noqa: E402
import report_kit as rk  # noqa: E402
from report_kit import INK, LINE, MUTED, P, R  # noqa: E402,F401

rk.OUT = ROOT / "docs/report/figs"
bv.D = D = json.loads((ROOT / "docs/report/pcb/board.json").read_text(encoding="utf-8"))
bv.F = F = {f["ref"]: f for f in D["fps"]}
L1, L2, L3, L4 = bv.L1, bv.L2, bv.L3, bv.L4
X0, Y0, X1, Y1 = 123.5, 80, 173.5, 130
V33, V5P, PI33 = "+3.3V", "/+5VP", "/PI_3V3"
NET = {"GND": "#CBD5D1", V33: "#16A34A", V5P: "#DC2626", "/+5V_IN": "#EA580C", "Net-(D1-A)": "#F97316", "/+3V0": "#0891B2", "/+3V8": "#C026D3", PI33: "#DB2777",
       "/CAN_H": "#CA8A04", "/CAN_L": "#2563EB", "/HSE_IN": "#7C3AED", "/HSE_OUT": "#7C3AED", "/OSC1": "#7C3AED", "/OSC2": "#7C3AED"}
bv.NET.clear(); bv.NET.update(NET)
pad, length, copper, POLY = bv.pad, bv.length, bv.copper, bv.POLY


def side(ref):
    return L1 if any(L1 in p["layers"] and p["drill"] == 0 for p in F[ref]["pads"]) else L4 if any(p["drill"] == 0 for p in F[ref]["pads"]) else "THT"


class Board(bv.Board):
    """mirror=True: nhìn từ mặt sau, lật theo trục đứng như khi cầm board."""

    def __init__(self, f, x, y, k, crop=(X0, Y0, X1, Y1), mirror=False, **a):
        super().__init__(f, x, y, k, crop, **a)
        self.mirror = mirror

    def px(self, a, b):
        x, y = super().px(a, b)
        return (2 * self.x + self.w - x if self.mirror else x), y

    def open(self):
        if not self.mirror:
            return super().open()
        self.f.raw(f'<g clip-path="url(#{self.cid})"><g transform="translate({self.x + self.w + self.crop[0] * self.k:.2f},{self.y - self.crop[1] * self.k:.2f}) scale({-self.k},{self.k})">')

    def holes(self, col="white"):
        for r in ("H1", "H2", "H3", "H4"):
            self.f.raw(f'<circle cx="{F[r]["x"]}" cy="{F[r]["y"]}" r="1.1" fill="{col}" stroke="#94A3B8" stroke-width=".12"/>')

    def edge(self, fill="none", stroke="#334155", sw=.2):
        self.f.raw(f'<rect x="{X0}" y="{Y0}" width="50" height="50" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
