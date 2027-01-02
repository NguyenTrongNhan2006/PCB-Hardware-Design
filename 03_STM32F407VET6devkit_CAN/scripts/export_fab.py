"""Xuất bộ file đặt board cho JLCPCB vào hardware/fab/: zip Gerber + drill và file tọa độ linh kiện (CPL).

Chạy:  python3 scripts/export_fab.py
Cần kicad-cli 10. Nếu không có trong PATH, đặt biến môi trường KICAD_CLI (được phép là cả một lệnh docker).
Dừng ngay nếu DRC hoặc đối chiếu schematic với board còn lỗi.
"""
import csv, json, math, os, shlex, subprocess, sys, tempfile, zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
TEN = "STM32F407_DEVKIT"
BAN = "A58"
BOARD = GOC / "hardware" / f"{TEN}.kicad_pcb"
BOM = GOC / "bom" / f"{TEN}.csv"
FAB = GOC / "hardware" / "fab"
CLI = shlex.split(os.environ.get("KICAD_CLI", "kicad-cli"))
LOP = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"

# Thư viện của JLCPCB vẽ nhiều IC ở góc 0° khác với KiCad. Góc bù tìm bằng cách chồng pad của footprint
# trên trang LCSC lên pad trong board (02/01/2027). Linh kiện không có trong bảng thì bù 0°.
# Diode, LED và khay pin: cực cùng phía với KiCad, bù 0°.
BU = {"U1": 270, "U2": 90, "U3": 270, "U4": 270, "U5": 270, "U6": 180, "U7": 270, "U8": 180,
      "U9": 270, "U11": 270, "U12": 270, "U13": 270, "U14": 270}
# JLCPCB lấy gốc linh kiện ở tâm các pad. Chỉ J5 có gốc KiCad khác chỗ đó: (dx, dy) trong hệ của footprint, mm, y hướng lên.
LECH = {"J5": (0, 1.14)}


def cli(*a):
    r = subprocess.run([*CLI, *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"kicad-cli lỗi: {' '.join(map(str, a))}\n{r.stdout}{r.stderr}")


def goc_jlc(goc, mat_sau, bu):
    """Góc JLCPCB nhìn thẳng vào mặt có linh kiện; KiCad luôn nhìn từ mặt trước."""
    return ((180 - goc if mat_sau else goc) + bu) % 360


def main():
    FAB.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=FAB) as t:
        t = Path(t)
        cli("pcb", "drc", "--refill-zones", "--all-track-errors", "--severity-all", "--schematic-parity",
            "--format", "json", "-o", t / "drc.json", BOARD)
        d = json.loads((t / "drc.json").read_text())
        loi = [len(d[k]) for k in ("violations", "unconnected_items", "schematic_parity")]
        if any(loi):
            sys.exit(f"Chưa xuất: DRC {loi[0]}, hở mạch {loi[1]}, lệch schematic {loi[2]}")

        g = t / "g"
        g.mkdir()
        # JLCPCB yêu cầu: đuôi file Protel, gốc tọa độ tuyệt đối, chữ không đè lên pad
        cli("pcb", "export", "gerbers", "--check-zones", "--subtract-soldermask", "-l", LOP, "-o", f"{g}/", BOARD)
        cli("pcb", "export", "drill", "--format", "excellon", "--drill-origin", "absolute", "--excellon-units", "mm",
            "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate", "--excellon-separate-th",
            "-o", f"{g}/", BOARD)
        zf = FAB / f"{TEN}_{BAN}_gerber.zip"
        with zipfile.ZipFile(zf, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(g.iterdir()):
                z.write(f, f.name)

        cli("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both", "-o", t / "pos.csv", BOARD)
        pos = {r["Ref"]: r for r in csv.DictReader(open(t / "pos.csv", encoding="utf-8"))}

    may = [r for dong in csv.DictReader(open(BOM, encoding="utf-8-sig")) for r in dong["Designator"].split(",")]
    thieu = [r for r in may if r not in pos]
    if thieu:
        sys.exit(f"BOM có nhưng board không có: {thieu}")
    cf = FAB / f"{TEN}_{BAN}_cpl.csv"
    with open(cf, "w", newline="", encoding="utf-8") as o:
        w = csv.writer(o)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in may:
            p = pos[r]
            sau = p["Side"] == "bottom"
            dx, dy = LECH.get(r, (0, 0))
            a = math.radians(float(p["Rot"]))
            x = float(p["PosX"]) + dx * math.cos(a) - dy * math.sin(a)
            y = float(p["PosY"]) + dx * math.sin(a) + dy * math.cos(a)
            w.writerow([r, f"{x:.4f}", f"{y:.4f}", "Bottom" if sau else "Top",
                        f"{goc_jlc(float(p['Rot']), sau, BU.get(r, 0)):g}"])
    print(f"{zf.name}: {len(zipfile.ZipFile(zf).namelist())} file, {zf.stat().st_size // 1024} KiB")
    print(f"{cf.name}: {len(may)} linh kiện, {len(may) - sum(pos[r]['Side'] == 'bottom' for r in may)} mặt trước")
    print("Không nằm trong file (hàn tay):", ", ".join(sorted(set(pos) - set(may))))


if __name__ == "__main__":
    main()
