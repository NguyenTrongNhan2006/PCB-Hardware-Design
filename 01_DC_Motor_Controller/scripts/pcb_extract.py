"""Đọc file board KiCad, ghi hình học ra docs/report/pcb/board.json cho các script vẽ hình và tính dòng.

Chạy bằng Python của KiCad 10 (có module pcbnew), ví dụ trong image docker kicad/kicad:10.0:
  python3 scripts/pcb_extract.py hardware/01_DC_Motor_Controller.kicad_pcb docs/report/pcb/board.json
Chạy lại mỗi khi sửa PCB. Đơn vị mm, trục y hướng xuống như trong KiCad.
"""
import json
import sys

import pcbnew

src, dst = sys.argv[1:3]
b = pcbnew.LoadBoard(src)
LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]
LID = {n: b.GetLayerID(n) for n in LAYERS}


def mm(v):
    return round(v / 1e6, 3)


def polys(ps):
    """SHAPE_POLY_SET -> [[viền, [lỗ, ...]], ...]"""
    out = []
    for i in range(ps.OutlineCount()):
        ring = lambda c: [[mm(c.CPoint(k).x), mm(c.CPoint(k).y)] for k in range(c.PointCount())]  # noqa: E731
        out.append([ring(ps.Outline(i)), [ring(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]])
    return out


def unf(ps):
    """Vùng đổ của KiCad nối lỗ với viền bằng khe rộng 0; tách ra thành viền + lỗ thật."""
    q = pcbnew.SHAPE_POLY_SET(ps)
    q.Unfracture()
    return q


d = {"fps": [], "tracks": [], "vias": [], "zones": [], "text": []}
for f in b.GetFootprints():
    p = f.GetPosition()
    o = {"ref": f.GetReference(), "val": f.GetValue(), "x": mm(p.x), "y": mm(p.y), "rot": f.GetOrientationDegrees(), "pads": [], "g": []}
    for q in f.Pads():
        on = [n for n in LAYERS if q.IsOnLayer(LID[n])]
        s = pcbnew.SHAPE_POLY_SET()
        if on:
            q.TransformShapeToPolygon(s, LID[on[0]], 0, 5000, pcbnew.ERROR_INSIDE)
        c = q.GetPosition()
        o["pads"].append({"n": q.GetNumber(), "net": q.GetNetname(), "x": mm(c.x), "y": mm(c.y), "layers": on, "drill": mm(q.GetDrillSize().x), "poly": polys(s)})
    for it in f.GraphicalItems():
        if it.GetClass() == "PCB_SHAPE" and it.GetLayerName() in ("F.Silkscreen", "F.Fab", "B.Silkscreen", "B.Fab"):
            s = pcbnew.SHAPE_POLY_SET()
            it.TransformShapeToPolygon(s, it.GetLayer(), 0, 5000, pcbnew.ERROR_INSIDE)
            o["g"].append([it.GetLayerName(), polys(s)])
    for n in ("F_CrtYd", "B_CrtYd"):  # khung courtyard [x0, y0, x1, y1]
        c = f.GetCourtyard(getattr(pcbnew, n))
        if c.OutlineCount():
            c = c.BBox()
            o["crt"] = [mm(c.GetLeft()), mm(c.GetTop()), mm(c.GetRight()), mm(c.GetBottom())]
    d["fps"].append(o)
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        c = t.GetPosition()
        d["vias"].append({"net": t.GetNetname(), "x": mm(c.x), "y": mm(c.y), "d": mm(t.GetWidth(LID["F.Cu"])), "h": mm(t.GetDrillValue())})
    else:
        a, e = t.GetStart(), t.GetEnd()
        d["tracks"].append({"net": t.GetNetname(), "l": b.GetStandardLayerName(t.GetLayer()), "w": mm(t.GetWidth()), "a": [mm(a.x), mm(a.y)], "b": [mm(e.x), mm(e.y)]})
for z in b.Zones():
    for n in LAYERS:
        if z.IsOnLayer(LID[n]) and not z.GetIsRuleArea():
            d["zones"].append({"net": z.GetNetname(), "l": n, "name": z.GetZoneName(), "area": round(z.GetFilledArea() / 1e12, 1), "poly": polys(unf(z.GetFilledPolysList(LID[n])))})
for it in b.GetDrawings():
    if it.GetClass() == "PCB_TEXT":
        c = it.GetPosition()
        d["text"].append([it.GetText(), mm(c.x), mm(c.y), it.GetTextAngleDegrees(), mm(it.GetTextHeight())])
json.dump(d, open(dst, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print({k: len(v) for k, v in d.items()})
