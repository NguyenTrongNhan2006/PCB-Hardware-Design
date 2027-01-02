"""Đo khoảng cách, chiều dài dây trên board và tính các con số của báo cáo 03. Ghi docs/report/pcb/measure.json.

Đầu vào: docs/report/pcb/board.json (trích từ file KiCad bằng ../01_DC_Motor_Controller/scripts/pcb_extract.py).
Công thức Z0 là gần đúng IPC-2141 cho microstrip; các giả thiết ghi cạnh từng phép tính.
"""
import collections
import heapq
import json
import math

from kit import D, F, L1, L2, L3, L4, ROOT, V33, V5P, copper, pad, side
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

LAYERS = (L1, L2, L3, L4)


# --- đường đi ngắn nhất theo dây và via (không tính vùng đổ)
def graph(net):
    g, k = collections.defaultdict(list), lambda x, y, ly: (round(x, 2), round(y, 2), ly)

    def link(a, b, d):
        g[a].append((b, d)); g[b].append((a, d))
    tr = [t for t in D["tracks"] if t["net"] == net]
    for t in tr:
        link(k(*t["a"], t["l"]), k(*t["b"], t["l"]), math.dist(t["a"], t["b"]))
    for v in D["vias"]:
        if v["net"] == net:
            n = [k(v["x"], v["y"], ly) for ly in LAYERS]
            for a, b in zip(n, n[1:]):
                link(a, b, 0)
    nodes = list(g)
    for t in tr:  # chữ T: nút của dây này nằm giữa dây kia
        s = LineString([t["a"], t["b"]])
        for n in nodes:
            if n[2] == t["l"] and s.distance(Point(n[:2])) < t["w"] / 2:
                for e in ("a", "b"):
                    if k(*t[e], t["l"]) != n:
                        link(n, k(*t[e], t["l"]), math.dist(n[:2], t[e]))
    for f in D["fps"]:
        for p in f["pads"]:
            if p["net"] == net:
                ps = [Polygon(q[0]).buffer(.21) for q in p["poly"]]
                for n in nodes:
                    if n[2] in p["layers"] and any(q.contains(Point(n[:2])) for q in ps):
                        link(f"{f['ref']}.{p['n']}", n, 0)
    return g


def route(net, a, b):
    g, q, seen, i = graph(net), [(0, 0, a, None)], {}, 0
    while q:
        d, _, n, prev = heapq.heappop(q)
        if n in seen:
            continue
        seen[n] = prev
        if n == b:
            path = [n]
            while seen[path[-1]] is not None:
                path.append(seen[path[-1]])
            path = [x for x in path[::-1] if isinstance(x, tuple)]
            vias = {(x[0], x[1]) for x, y in zip(path, path[1:]) if x[2] != y[2]}
            by = collections.Counter()
            for x, y in zip(path, path[1:]):
                by[x[2]] += math.dist(x[:2], y[:2]) if x[2] == y[2] else 0
            return {"mm": round(d, 1), "via": len(vias), "lop": {m: round(v, 1) for m, v in by.items() if v > .05}, "path": path}
        for m, w in g[n]:
            if m not in seen:
                i += 1; heapq.heappush(q, (d + w, i, m, n))


ROUTES = [("/HSE_IN", "U1.12", "Y1.1"), ("/HSE_OUT", "U1.13", "Y1.2"), ("/OSC1", "U11.8", "Y2.1"), ("/OSC2", "U11.7", "Y2.2"),
          ("/CAN_H", "J3.1", "U4.7"), ("/CAN_L", "J3.2", "U4.6"), ("/CAN_H", "J3.1", "U12.7"), ("/CAN_L", "J3.2", "U12.6"),
          ("/CAN_H", "J3.1", "R4.1"), ("/CAN_H", "J3.1", "R22.1"), ("/CAN1_TX", "U1.82", "U4.1"), ("/CAN1_RX", "U1.81", "U4.4"),
          ("Net-(U11-TXCAN)", "U11.1", "U12.1"), ("Net-(U11-RXCAN)", "U11.2", "U12.4"), ("/IAT_ADC", "C22.1", "U1.15"), ("/MAP_ADC", "C23.1", "U1.16"),
          ("/NRST", "C3.1", "U1.14"), ("Net-(U1-VCAP_1)", "U1.49", "C1.1"), ("Net-(U1-VCAP_2)", "U1.73", "C2.1"), ("/SPI1_SCK", "U1.30", "U13.6"), ("/SPI1_SCK", "U1.30", "U7.2"),
          ("/I2C1_SDA", "U1.96", "U14.15"), ("/I2C1_SDA", "U1.96", "U3.6"), ("/I2C1_SDA", "U1.96", "U2.3"), ("/SWDIO", "U1.72", "U9.4"), ("/SWDIO", "U1.72", "J2.2"),
          ("/PI_3V3", "J4.1", "U11.18"), ("/PI_3V3", "J4.1", "U12.3"), ("/PI_3V3", "C40.1", "U11.18"), ("/PI_3V3", "C37.1", "U12.3"), ("/+5VP", "D1.1", "U6.1"), ("/+5V_IN", "J5.A9", "F1.1")]


# --- tính điện
def microstrip(w, h, er=4.5, t=.035):
    """Z0 (Ω), điện dung (pF/mm). IPC-2141, gần đúng."""
    z = 87 / math.sqrt(er + 1.41) * math.log(5.98 * h / (.8 * w + t))
    return z, 3.34 * math.sqrt(.475 * er + .67) / z


def main():
    o = {"routes": {f"{n} {a}-{b}": {k: v for k, v in (route(n, a, b) or {}).items() if k != "path"} for n, a, b in ROUTES}}
    o["net"] = {n: {"mm": round(sum(math.dist(t["a"], t["b"]) for t in D["tracks"] if t["net"] == n), 1), "via": sum(v["net"] == n for v in D["vias"])}
                for n in ("/CAN_H", "/CAN_L", "/I2C1_SCL", "/I2C1_SDA", "/SPI1_SCK", "/SPI1_MOSI", "/SPI1_MISO", "/HSE_IN", "/HSE_OUT", "/OSC1", "/OSC2", "/SWDIO", "/SWCLK", "/NRST")}
    caps = [r for r in F if r[0] == "C" and {p["net"] for p in F[r]["pads"]} == {V33, "GND"}]
    hot = lambda r: [p for p in F[r]["pads"] if p["net"] == V33][0]  # noqa: E731
    o["vdd"] = {n: [[r, F[r]["val"], side(r), round(math.dist((pad("U1", n)["x"], pad("U1", n)["y"]), (hot(r)["x"], hot(r)["y"])), 1)]
                    for r in sorted(caps, key=lambda r: math.dist((pad("U1", n)["x"], pad("U1", n)["y"]), (hot(r)["x"], hot(r)["y"])))[:3]] for n in (6, 11, 19, 21, 22, 28, 50, 75, 100)}
    gnd, pl = copper(L2, "GND").simplify(.01), unary_union([copper(L3, V33), copper(L3, V5P)]).simplify(.01)
    o["B_tren_plane_In2_%"] = {}
    for n in ("/HSE_IN", "/HSE_OUT", "/OSC1", "/OSC2", "/CAN_H", "/CAN_L", None):
        ls = unary_union([LineString([t["a"], t["b"]]) for t in D["tracks"] if t["l"] == L4 and (t["net"] == n if n else t["net"] != "GND")])
        o["B_tren_plane_In2_%"][n or "moi tin hieu"] = round(100 * ls.intersection(pl).length / ls.length)
    o["In1_phu_%"] = round(100 * gnd.area / 2500, 1)
    z2, c2 = microstrip(.2, .1); z1, c1 = microstrip(.157, .1)
    o["z0_0.2mm"], o["zdiff_can"] = round(z2, 1), round(2 * z2 * (1 - .48 * math.exp(-.96 * .25 / .1)), 1)
    o["c_0.157mm_pF_mm"] = round(c1, 3)
    # thạch anh: giả thiết 5 pF mỗi chân IC, cộng điện dung dây
    for name, a, b, c in (("Y1", "/HSE_IN", "/HSE_OUT", 16), ("Y2", "/OSC1", "/OSC2", 22)):
        s = [c + 5 + o["net"][n]["mm"] * c1 for n in (a, b)]
        o["CL_" + name + "_pF"] = round(s[0] * s[1] / sum(s), 1)
    # I2C: bốn IC, 10 pF mỗi chân (trần của chuẩn), cộng dây
    cb = 40 + o["net"]["/I2C1_SDA"]["mm"] * c1
    o["i2c"] = {"Cb_pF": round(cb), "tr_ns": round(.8473 * 4.7e3 * cb * 1e-3), "Cb_max_400k_pF": round(300 / (.8473 * 4.7), 1), "Rp_min_ohm": round((3.3 - .4) / 3e-3)}
    # LDO U5: F1 và D1 ăn khoảng 0,35 V; dòng cộng trần các tải
    i = {"STM32 168 MHz": 93, "U4 khi dominant": 17 + 33, "Flash khi ghi": 25, "6 LED": 8, "cam bien, keo len": 4}
    o["u5"] = {"mA": sum(i.values()), "W": round((4.65 - 3.3) * sum(i.values()) / 1e3, 3), "dT": round((4.65 - 3.3) * sum(i.values()) / 1e3 * 184)}
    o["adc_fc_Hz"] = [round(1 / (2 * math.pi * r * 100e-9)) for r in (3500, 1000)]
    o["can"] = {"STM32 500k": "42 MHz / 6 = 7 MHz, 14 tq", "MCP2515 500k": "8 MHz / 2 = 4 MHz, 8 TQ", "MCP2515 1M": "4 TQ < 5 TQ toi thieu"}
    (ROOT / "docs/report/pcb/measure.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(o, ensure_ascii=False, indent=0))


if __name__ == "__main__":
    main()
