"""Giải phân bố dòng một chiều trên đồng thật của board (lưới điện trở), so với IPC-2221 ở mức nóng thêm 10 °C.

Đọc docs/report/pcb/board.json. Ghi docs/report/pcb/current.json và heat_L1.png, heat_L2.png, heat_L3.png.
Trạng thái tính: quay thuận ở mức cắt 8,1 A, dòng đi J1, F1, Q1, Q2, OUT1, motor, OUT2, Q6, R14, GND, J1.
Giới hạn: dòng một chiều, đồng ở 20 °C, pad coi như đẳng thế, chưa tính nhiệt.
Cần: pip install numpy scipy pillow.  Chạy: python3 scripts/pcb_current.py
"""
import json
import math
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import uniform_filter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

PCB = Path(__file__).resolve().parents[1] / "docs/report/pcb"
D = json.loads((PCB / "board.json").read_text(encoding="utf-8"))
F = {f["ref"]: f for f in D["fps"]}
X0, Y0, W, H = 100, 60, 100, 70
RHO, PLATE, AMP = 1.724e-8, 20e-6, 8.1
Z = {"F.Cu": 0, "In1.Cu": .235, "In2.Cu": 1.33, "B.Cu": 1.55}
ALL = list(Z)
SRC3 = lambda q: [(q, "1"), (q, "2"), (q, "3")]  # noqa: E731
CASES = {  # tên: net, lớp, pad vào, pad ra, cỡ ô (mm)
    "vin": ("Net-(J1-Pin_1)", ["F.Cu"], [("J1", "1")], [("F1", "1")], .2),
    "vinf": ("/VIN_F", ["F.Cu"], [("F1", "2")], SRC3("Q1"), .2),
    "vm5": ("VM", ["F.Cu", "In2.Cu"], [("Q1", "5")], [("Q5", "5")], .2),
    "vm2": ("VM", ["F.Cu", "In2.Cu"], [("Q1", "5")], [("Q2", "5")], .2),
    "out1h": ("/gate_driver/SH1", ["F.Cu"], SRC3("Q2"), [("J3", "1")], .2),
    "out1l": ("/gate_driver/SH1", ["F.Cu"], [("J3", "1")], [("Q4", "5")], .2),
    "out2h": ("/gate_driver/SH2", ["F.Cu"], SRC3("Q5"), [("J3", "2")], .2),
    "out2l": ("/gate_driver/SH2", ["F.Cu"], [("J3", "2")], [("Q6", "5")], .2),
    "ls6": ("/h__bridge/LS_SRC", ["F.Cu"], SRC3("Q6"), [("R14", "1")], .2),
    "ls4": ("/h__bridge/LS_SRC", ["F.Cu"], SRC3("Q4"), [("R14", "1")], .2),
    "gnd": ("GND", ALL, [("R14", "2")], [("J1", "2")], .4),
}


def allowed(i, t, outer, dt=10):
    """A/mm: dòng trên mỗi mm bề rộng mà IPC-2221 cho phép khi tổng dòng là i, đồng dày t (mm)."""
    k = .048 if outer else .024
    return i / ((i / (k * dt ** .44)) ** (1 / .725) * 6.4516e-4 / t)


def solve(args):
    name, t_in = args
    net, layers, src, dst, h = CASES[name]
    nx, ny, ss = round(W / h), round(H / h), 4
    k = ss / h

    def mask(layer):
        im = Image.new("1", (nx * ss, ny * ss))
        g = ImageDraw.Draw(im)
        q = lambda pts: [((x - X0) * k, (y - Y0) * k) for x, y in pts]  # noqa: E731
        for z in D["zones"]:
            if z["net"] == net and z["l"] == layer:
                for ring, holes in z["poly"]:
                    g.polygon(q(ring), fill=1)
                    for o in holes:
                        g.polygon(q(o), fill=0)
        for t in D["tracks"]:
            if t["net"] == net and t["l"] == layer:
                g.line(q([t["a"], t["b"]]), fill=1, width=max(1, round(t["w"] * k)))
        for f in D["fps"]:
            for p in f["pads"]:
                if p["net"] == net and layer in p["layers"]:
                    for ring, _ in p["poly"]:
                        g.polygon(q(ring), fill=1)
        for v in D["vias"]:
            if v["net"] == net:
                (x, y), r = q([(v["x"], v["y"])])[0], v["d"] / 2 * k
                g.ellipse([x - r, y - r, x + r, y + r], fill=1)
        return np.asarray(im, float).reshape(ny, ss, nx, ss).mean((1, 3)) >= .5

    m = np.stack([mask(x) for x in layers])
    idx = -np.ones(m.shape, int)
    idx[m] = np.arange(m.sum())
    n = int(m.sum())
    thick = [.035 if x in ("F.Cu", "B.Cu") else t_in for x in layers]
    g = [t * 1e-3 / RHO for t in thick]
    r, c, v = [], [], []

    def add(a, b, w):
        r.extend([a, b, a, b]); c.extend([a, b, b, a]); v.extend([w, w, -w, -w])

    for li in range(len(layers)):
        for a, b in ((idx[li][:-1], idx[li][1:]), (idx[li][:, :-1], idx[li][:, 1:])):
            ok = (a >= 0) & (b >= 0)
            add(a[ok], b[ok], np.full(ok.sum(), g[li]))
    barrels = [(x["x"], x["y"], x["h"], "via") for x in D["vias"] if x["net"] == net]
    barrels += [(p["x"], p["y"], p["drill"], "pad") for f in D["fps"] for p in f["pads"] if p["net"] == net and p["drill"] > 0 and len(p["layers"]) == 4]
    link = []
    for x, y, dr, kind in barrels:
        for i in range(len(layers) - 1):
            lz = (Z[layers[i + 1]] - Z[layers[i]]) * 1e-3
            gg = math.pi * dr * 1e-3 * PLATE / (RHO * lz) / 4
            for ax, ay in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                j, l = int((y + ay * (dr / 2 + .08) - Y0) / h), int((x + ax * (dr / 2 + .08) - X0) / h)
                a, b = idx[i, j, l], idx[i + 1, j, l]
                if a >= 0 and b >= 0:
                    add(np.array([a]), np.array([b]), np.array([gg]))
                    link.append((a, b, gg, (x, y), kind, i))
    mat = coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), shape=(n, n)).tocsr()

    def nodes(spec):
        im = Image.new("1", (nx, ny))
        dr = ImageDraw.Draw(im)
        for ref, num in spec:
            for p in F[ref]["pads"]:
                if p["n"] == num and p["net"] == net:
                    for ring, _ in p["poly"]:
                        dr.polygon([((x - X0) / h, (y - Y0) / h) for x, y in ring], fill=1)
        return idx[0][np.asarray(im) & m[0]]

    s, e = nodes(src), nodes(dst)
    lab = connected_components(mat)[1]
    live = np.isin(lab, np.unique(lab[s]))
    u, fix = np.zeros(n), np.zeros(n, bool)
    u[s] = 1; fix[s] = fix[e] = True
    free = live & ~fix
    u[free] = spsolve(mat[free][:, free].tocsc(), -mat[free][:, fix] @ u[fix], permc_spec="MMD_AT_PLUS_A")
    res = 1 / (mat @ u)[s].sum()
    u *= AMP * res
    dens, spots = np.zeros(m.shape), {}
    w = round(2 / h)
    for li, layer in enumerate(layers):
        pot = np.full((ny, nx), np.nan)
        pot[m[li]] = np.where(live[idx[li][m[li]]], u[idx[li][m[li]]], np.nan)
        dx, dy = np.nan_to_num(np.diff(pot, axis=1)) * g[li], np.nan_to_num(np.diff(pot, axis=0)) * g[li]
        ex, ey = np.zeros((ny, nx)), np.zeros((ny, nx))
        ex[:, :-1] += dx / 2; ex[:, 1:] += dx / 2; ey[:-1] += dy / 2; ey[1:] += dy / 2
        on = m[li].astype(float)
        j = uniform_filter(np.hypot(ex, ey) / h * on, w) / np.maximum(uniform_filter(on, w), .35) * on  # trung bình ô 2 mm
        dens[li] = j / allowed(AMP, thick[li], layer in ("F.Cu", "B.Cu"))
        a, b = np.unravel_index(dens[li].argmax(), dens[li].shape)
        spots[layer] = {"pct": round(dens[li].max() * 100), "A_mm": round(float(j[a, b]), 2), "x": round(X0 + (b + .5) * h, 1), "y": round(Y0 + (a + .5) * h, 1)}
    amps = {}
    for a, b, gg, pos, kind, i in link:
        if kind == "via":
            amps[(pos, i)] = amps.get((pos, i), 0) + (u[a] - u[b]) * gg
    out = {"mOhm": round(res * 1e3, 2), "mV": round(res * AMP * 1e3, 1), "mW": round(res * AMP ** 2 * 1e3), "max": spots}
    if amps:
        out["via_A"] = round(max(abs(x) for x in amps.values()), 2)
    return name, t_in, out, dict(zip(layers, dens)), dict(zip(layers, m)), h


def heat(maps, masks, fn):
    """Ảnh nhiệt: phần trăm so với mức 10 °C, 0 đến 180 %."""
    n = (700, 1000)
    val, on = np.zeros(n), np.zeros(n, bool)
    for a, b in zip(maps, masks):
        s = n[0] // a.shape[0]
        if s * a.shape[0] == n[0]:
            a, b = np.kron(a, np.ones((s, s))), np.kron(b, np.ones((s, s))) > 0
        else:
            a = np.asarray(Image.fromarray(a.astype("float32")).resize(n[::-1], Image.BILINEAR)); b = np.asarray(Image.fromarray(b).resize(n[::-1], Image.NEAREST))
        val, on = np.maximum(val, a * b), on | b
    stops = [0, .2, .5, .8, 1, 1.4, 1.8]
    cols = np.array([(226, 232, 240), (191, 219, 254), (125, 211, 200), (250, 204, 21), (249, 115, 22), (220, 38, 38), (127, 29, 29)], float)
    rgb = np.stack([np.interp(val, stops, cols[:, c]) for c in range(3)] + [np.where(on, 255, 0)], -1).astype("uint8")
    Image.fromarray(rgb).save(PCB / fn, optimize=True)


if __name__ == "__main__":
    jobs = [(c, t) for c in CASES for t in ((.0175, .035) if len(CASES[c][1]) > 1 else (.035,))]
    with Pool(4) as p:
        res = p.map(solve, jobs, chunksize=1)
    js = {}
    for name, t, out, *_ in res:
        js.setdefault(name, {})["0.5oz" if t < .03 else "1oz"] = out
    (PCB / "current.json").write_text(json.dumps(js, indent=1), encoding="utf-8")
    got = {(a, t): (d, m) for a, t, _, d, m, _ in res}
    fwd = ["vin", "vinf", "vm2", "out1h", "out2l", "ls6", "gnd"]
    heat([got[(c, .035)][0]["F.Cu"] for c in fwd], [got[(c, .035)][1]["F.Cu"] for c in fwd], "heat_L1.png")
    heat([got[("gnd", .035)][0]["In1.Cu"]], [got[("gnd", .035)][1]["In1.Cu"]], "heat_L2.png")
    heat([got[("vm2", .035)][0]["In2.Cu"]], [got[("vm2", .035)][1]["In2.Cu"]], "heat_L3.png")
    for a, x in js.items():
        print(a, x)
