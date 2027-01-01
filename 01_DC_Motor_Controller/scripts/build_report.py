"""Dựng docs/report/DC_Motor_Controller_Report.pdf: vẽ hình rồi biên dịch Typst.

Cần: pip install typst pillow shapely; font Inter và DejaVu Sans Mono.
docs/report/sch/*.svg xuất từ hardware/ bằng: kicad-cli sch export svg -e -n -o <thư mục> 01_DC_Motor_Controller.kicad_sch
Khi PCB đổi, chạy lại pcb_extract.py (Python của KiCad) và pcb_current.py trước; ảnh docs/report/pcb/*.jpg lấy từ kicad-cli pcb render.
Chạy: python3 scripts/build_report.py, sau đó python3 scripts/build_docx.py để có bản Word.
"""
import subprocess
import sys
from pathlib import Path

import typst

HERE = Path(__file__).resolve().parent
REP = HERE.parent / "docs/report"
# sáu script vẽ độc lập với nhau nên chạy song song
run = [subprocess.Popen([sys.executable, str(HERE / f"draw_report_{s}.py")]) for s in ("theory", "design", "extra", "bom", "general", "pcb")]
if any([p.wait() for p in run]):
    sys.exit("Vẽ hình bị lỗi, xem thông báo ở trên.")
out = REP / "DC_Motor_Controller_Report.pdf"
typst.compile(str(REP / "report.typ"), output=str(out), root=str(REP), font_paths=["/usr/share/fonts"], ignore_system_fonts=False)
print(out, out.stat().st_size // 1024, "KiB")
