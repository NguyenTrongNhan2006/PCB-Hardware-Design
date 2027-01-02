"""Vẽ board từ docs/report/pcb/board.json lên một hình của report_kit: mảng đồng, pad, dây, via, thân linh kiện."""
import json
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.validation import make_valid

from report_kit import INK, R  # noqa: F401

PCB = Path(__file__).resolve().parents[1] / "docs/report/pcb"
D = json.loads((PCB / "board.json").read_text(encoding="utf-8"))
F = {f["ref"]: f for f in D["fps"]}
L1, L2, L3, L4 = "F.Cu", "In1.Cu", "In2.Cu", "B.Cu"
VM, GND, OUT1, OUT2, LS = "VM", "GND", "/gate_driver/SH1", "/gate_driver/SH2", "/h__bridge/LS_SRC"
VIN, VINF, BRK = "Net-(J1-Pin_1)", "/VIN_F", "/BRK_SW"
V12, V5, V33 = "+12V", "+5V", "+3V3"
NET = {VM: "#DC2626", VIN: "#EA580C", VINF: "#F97316", OUT1: "#7C3AED", OUT2: "#2563EB", LS: "#B45309", BRK: "#DB2777",
       V12: "#C026D3", V5: "#0891B2", V33: "#16A34A", GND: "#CBD5D1"}
POLY = lambda q: make_valid(Polygon(q[0], [h for h in q[1] if len(h) > 2]))  # noqa: E731


def pad(ref, n, i=0):
    return [p for p in F[ref]["pads"] if p["n"] == str(n)][i]


def length(net, layer=None):
    return sum(LineString([t["a"], t["b"]]).length for t in D["tracks"] if t["net"] == net and layer in (None, t["l"]))


def area(layer, net):
    return [z["area"] for z in D["zones"] if z["l"] == layer and z["net"] == net]


def copper(layer, net):
    g = [POLY(q) for z in D["zones"] if z["l"] == layer and z["net"] == net for q in z["poly"]]
    g += [LineString([t["a"], t["b"]]).buffer(t["w"] / 2) for t in D["tracks"] if t["l"] == layer and t["net"] == net]
    g += [POLY(q) for f in D["fps"] for p in f["pads"] if p["net"] == net and layer in p["layers"] for q in p["poly"]]
    return unary_union(g)


class Board:
    n = 0

    def __init__(self, f, x, y, k, crop=(100, 60, 200, 130), r=0, bg="#FFFFFF", frame="#CBD5E1"):
        self.f, self.x, self.y, self.k, self.crop = f, x, y, k, crop
        self.cb = box(*crop)
        x0, y0, x1, y1 = crop
        self.w, self.h = (x1 - x0) * k, (y1 - y0) * k
        Board.n += 1
        cid = f"bd{Board.n}"
        f.raw(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{self.w:.1f}" height="{self.h:.1f}" rx="{r}"/></clipPath>')
        self.cid, self.r, self.frame = cid, r, frame
        f.raw(f'<rect x="{x}" y="{y}" width="{self.w:.1f}" height="{self.h:.1f}" rx="{r}" fill="{bg}"/>')

    def px(self, a, b):
        return self.x + (a - self.crop[0]) * self.k, self.y + (b - self.crop[1]) * self.k

    def open(self):
        self.f.raw(f'<g clip-path="url(#{self.cid})"><g transform="translate({self.x - self.crop[0] * self.k:.2f},{self.y - self.crop[1] * self.k:.2f}) scale({self.k})">')

    def close(self, frame=True):
        self.f.raw("</g></g>")
        if frame:
            self.f.raw(f'<rect x="{self.x}" y="{self.y}" width="{self.w:.1f}" height="{self.h:.1f}" rx="{self.r}" fill="none" stroke="{self.frame}" stroke-width="1.4"/>')

    def geom(self, g, fill, op=1, stroke="none", sw=0, tol=.02, dash=None):
        g = g.intersection(self.cb).simplify(tol)
        ps = [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.geom_type == "Polygon" and p.area > .01]
        ring = lambda c: "M" + "L".join(f"{a:.2f} {b:.2f}" for a, b in list(c.coords)[:-1]) + "Z"  # noqa: E731
        d = "".join(ring(p.exterior) + "".join(ring(i) for i in p.interiors) for p in ps)
        if d:
            da = f' stroke-dasharray="{dash}"' if dash else ""
            self.f.raw(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{da}/>')

    def zone(self, layer, net=None, fill=None, op=1, stroke="none", sw=0):
        for z in D["zones"]:
            if z["l"] == layer and net in (None, z["net"]):
                self.geom(unary_union([POLY(q) for q in z["poly"]]), fill or NET.get(z["net"], "#94A3B8"), op, stroke, sw)

    def tracks(self, layer, nets=None, col=None, op=1, w=None, dash=None, skip=()):
        for t in D["tracks"]:
            if t["l"] == layer and (nets is None or t["net"] in nets) and t["net"] not in skip and self.cb.intersects(LineString([t["a"], t["b"]])):
                da = f' stroke-dasharray="{dash}"' if dash else ""
                self.f.raw(f'<path d="M{t["a"][0]} {t["a"][1]}L{t["b"][0]} {t["b"][1]}" stroke="{col or NET.get(t["net"], "#475569")}" stroke-width="{w or t["w"]}" stroke-linecap="round" fill="none" opacity="{op}"{da}/>')

    def pads(self, layer=L1, refs=None, nets=None, col=None, op=1):
        for f in D["fps"]:
            if refs and f["ref"] not in refs:
                continue
            for p in f["pads"]:
                if layer in p["layers"] and (nets is None or p["net"] in nets):
                    c = col(p) if callable(col) else col or NET.get(p["net"], "#64748B")
                    for q in p["poly"]:
                        self.geom(POLY(q), c, op, tol=.01)
                    if p["drill"] > 0:
                        self.f.raw(f'<circle cx="{p["x"]}" cy="{p["y"]}" r="{p["drill"] / 2}" fill="white"/>')

    def vias(self, nets=None, col="#FFFFFF", ring=None, op=1, skip=()):
        for v in D["vias"]:
            if (nets is None or v["net"] in nets) and v["net"] not in skip and self.cb.contains(Point(v["x"], v["y"])):
                if ring:
                    self.f.raw(f'<circle cx="{v["x"]}" cy="{v["y"]}" r="{v["d"] / 2}" fill="{ring}" opacity="{op}"/>')
                self.f.raw(f'<circle cx="{v["x"]}" cy="{v["y"]}" r="{v["h"] / 2}" fill="{col}" opacity="{op}"/>')

    def holes(self, col="white"):
        for r in ("H1", "H2", "H3", "H4"):
            self.f.raw(f'<circle cx="{F[r]["x"]}" cy="{F[r]["y"]}" r="1.6" fill="{col}" stroke="#94A3B8" stroke-width=".15"/>')

    def edge(self, fill="none", stroke="#334155", sw=.3):
        self.f.raw(f'<rect x="100" y="60" width="100" height="70" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def bbox(self, ref):
        g = [POLY(q) for ly, ps in F[ref]["g"] if ly == "F.Fab" for q in ps]
        g = g or [POLY(q) for p in F[ref]["pads"] for q in p["poly"]]
        return unary_union(g).bounds

    def body(self, ref, fill="#334155", op=.15, stroke="#334155", sw=.12, r=.25):
        x0, y0, x1, y1 = self.bbox(ref)
        if ref in ("C1", "C2"):
            self.f.raw(f'<circle cx="{(x0 + x1) / 2:.2f}" cy="{(y0 + y1) / 2:.2f}" r="{(x1 - x0) / 2:.2f}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>')
        else:
            self.f.raw(f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}" rx="{r}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>')

    # --- chữ và mũi tên đặt theo tọa độ mm (gọi sau close)
    def t(self, a, b, s, size=14, bold=True, anchor="middle", color=INK, halo=True):
        x, y = self.px(a, b)
        if halo:
            self.f.raw(f'<g stroke="white" stroke-width="{size * .28:.1f}" stroke-linejoin="round">'); self.f.text(x, y, s, size, bold, anchor, "white"); self.f.raw("</g>")
        self.f.text(x, y, s, size, bold, anchor, color)

    def flow(self, pts, col="#111827", w=4, dash=None, head=True, halo=True):
        p = [self.px(*q) for q in pts]
        if halo:
            self.f.raw('<path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in p) + f'" fill="none" stroke="white" stroke-width="{w + 3}" stroke-linejoin="round" opacity=".85"/>')
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.f.raw('<path d="M' + " L".join(f"{a:.1f} {b:.1f}" for a, b in p) + f'" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"{da}/>')
        if head:
            self.f.arrow(p[-2], p[-1], col, 6 + 2.4 * w)

    def mark(self, a, b, n, col="#EA580C", r=12):
        x, y = self.px(a, b)
        self.f.raw(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" stroke="white" stroke-width="2"/>')
        self.f.text(x, y + r * .38, str(n), r * 1.15, True, "middle", "white")

    def dim(self, a, b, s, off=(0, 0), col="#111827", size=14, w=1.8, anchor="middle"):
        """Kích thước giữa hai điểm (mm), chữ lệch off (px) so với trung điểm."""
        p, q = self.px(*a), self.px(*b)
        self.f.raw(f'<path d="M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}" stroke="white" stroke-width="{w + 3}"/>')
        self.f.raw(f'<path d="M{p[0]:.1f} {p[1]:.1f}L{q[0]:.1f} {q[1]:.1f}" stroke="{col}" stroke-width="{w}"/>')
        for c in (p, q):
            self.f.raw(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="3" fill="{col}"/>')
        x, y = (p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1]
        self.f.raw(f'<g stroke="white" stroke-width="{size * .28:.1f}" stroke-linejoin="round">'); self.f.text(x, y, s, size, True, anchor, "white"); self.f.raw("</g>")
        self.f.text(x, y, s, size, True, anchor, col)
