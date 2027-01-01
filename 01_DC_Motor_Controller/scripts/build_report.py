"""Dựng docs/report/DC_Motor_Controller_Report.pdf: vẽ hình rồi biên dịch Typst.

Cần: pip install typst pillow; font Inter và DejaVu Sans Mono.
docs/report/sch/*.svg xuất từ hardware/ bằng: kicad-cli sch export svg -e -n -o <thư mục> 01_DC_Motor_Controller.kicad_sch
Chạy: python3 scripts/build_report.py
"""
import subprocess
import sys
from pathlib import Path

import typst

HERE = Path(__file__).resolve().parent
REP = HERE.parent / "docs/report"
for s in ("draw_report_theory.py", "draw_report_design.py", "draw_report_extra.py", "draw_report_bom.py", "draw_report_general.py"):
    subprocess.run([sys.executable, str(HERE / s)], check=True)
out = REP / "DC_Motor_Controller_Report.pdf"
typst.compile(str(REP / "report.typ"), output=str(out), root=str(REP), font_paths=["/usr/share/fonts"], ignore_system_fonts=False)
print(out, out.stat().st_size // 1024, "KiB")
