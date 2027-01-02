"""Tìm linh kiện va nhau theo chiều cao: so hộp bao của từng khối trong mô hình 3D ở hardware/models/.

DRC chỉ so courtyard, nên bỏ sót footprint không có courtyard và màn hình nằm đè lên chip khác.
Chạy: python3 scripts/collide.py   (cần docs/report/pcb/board.json)
"""
import math
import re

from kit import F, ROOT

N = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"


def models():
    """ref -> (offset, rotate, scale) đọc từ file board."""
    t = (ROOT / "hardware/STM32F407_DEVKIT.kicad_pcb").read_text(encoding="utf-8")
    o = {}
    for fp in re.split(r'\n\t\(footprint "', t)[1:]:
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp)
        m = re.search(r'\(model "\$\{KIPRJMOD\}/models/([^"]+)"(.*?)\n\t\t\)', fp, re.S)
        if ref and m:
            v = {k: [float(x) for x in re.search(k + r"\s*\(xyz ([^)]*)\)", m[2]).group(1).split()] for k in ("offset", "scale", "rotate")}
            o[ref[1]] = (m[1], v, re.search(r'\(layer "([FB])\.Cu"\)', fp)[1] == "B")
    return o


def boxes(ref, name, v, back):
    """Hộp bao từng khối, tọa độ board (mm). z = 0 ở mặt trước, mặt sau ở -1,6."""
    fx, fy, rot = F[ref]["x"], F[ref]["y"], math.radians(F[ref]["rot"])
    out = []
    t = (ROOT / "hardware/models" / name).read_text(errors="ignore")
    for m in re.finditer(r"point\s*\[([^\]]+)\]", t):
        q = [float(x) for x in re.findall(N, m[1])]
        P = []
        for x, y, z in zip(q[0::3], q[1::3], q[2::3]):
            x, y, z = [a * 2.54 * s for a, s in zip((x, y, z), v["scale"])]
            a = -math.radians(v["rotate"][2]); x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
            x, y, z = x + v["offset"][0], y + v["offset"][1], z + v["offset"][2]
            if back:  # mặt sau: lật quanh trục ngang rồi quay theo góc của footprint
                y, z = -y, -1.6 - z
            X, Y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
            P.append((fx + X, fy - Y, z))
        out.append([f(p[i] for p in P) for i in range(3) for f in (min, max)])
    return out


def main():
    M = models()
    B = {r: boxes(r, *m) for r, m in M.items() if r in F}
    print(len(B), "linh kiện có mô hình; không có:", sorted(set(F) - set(B)))
    refs, hit = sorted(B), []
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            best = 0
            for p in B[a]:
                for q in B[b]:
                    d = [min(p[k + 1], q[k + 1]) - max(p[k], q[k]) for k in (0, 2, 4)]
                    if min(d) > .05:
                        best = max(best, d[0] * d[1] * d[2]); dd = d
            if best > .01:
                hit.append((round(best, 2), a, b, [round(x, 2) for x in dd]))
    for h in sorted(hit, reverse=True):
        print(h)
    return B


if __name__ == "__main__":
    main()
