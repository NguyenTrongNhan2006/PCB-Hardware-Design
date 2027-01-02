"""Dựng docs/report/STM32F407_Devkit_CAN_Report.pdf: vẽ hình rồi biên dịch Typst.

Cần: pip install typst pillow shapely; font Inter và DejaVu Sans Mono.
Khi PCB đổi: chạy ../01_DC_Motor_Controller/scripts/pcb_extract.py bằng Python của KiCad để có docs/report/pcb/board.json, rồi scripts/measure.py.
docs/report/sch/root.svg: kicad-cli sch export svg -e -n. Ảnh docs/report/pcb/*.jpg: kicad-cli pcb render.
Chạy: python3 scripts/build_report.py
"""
import subprocess
import sys
from pathlib import Path

import typst

HERE = Path(__file__).resolve().parent
REP = HERE.parent / "docs/report"
run = [subprocess.Popen([sys.executable, str(HERE / f"draw_{s}.py")]) for s in ("theory", "board")]
if any([p.wait() for p in run]):
    sys.exit("Vẽ hình bị lỗi, xem thông báo ở trên.")
out = REP / "STM32F407_Devkit_CAN_Report.pdf"
typst.compile(str(REP / "report.typ"), output=str(out), root=str(REP), font_paths=["/usr/share/fonts"], ignore_system_fonts=False)
print(out, out.stat().st_size // 1024, "KiB")

# hình cho README và docs/*.md: cùng bản vẽ với PDF, xuất PNG
PNG = ("t-sys", "t-min", "t-dec", "t-usb", "t-i2c", "t-candiff", "t-canterm", "t-return", "b-steps", "b-orient", "b-dec", "b-swap", "b-c4", "b-c4fix", "b-c40fix", "b-xtal", "b-planes", "b-adc", "b-review")
for n in PNG:
    src = f'#set page(width: 720pt, height: auto, margin: 6pt, fill: white)\n#image("figs/{n}.svg", width: 100%)'
    png = typst.compile(src.encode(), format="png", ppi=160, root=str(REP), font_paths=["/usr/share/fonts"])
    (REP.parent / "images" / f"{n.replace('-', '_')}.png").write_bytes(png)
print(len(PNG), "PNG vào docs/images")
