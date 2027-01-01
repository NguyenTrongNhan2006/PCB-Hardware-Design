#!/usr/bin/env python3
"""docs/data/bom.csv -> docs/data/bom.xlsx (tô màu theo mức khó mua). Sửa bom.csv rồi chạy lại; không sửa tay bom.xlsx.

Giá trị của công thức chỉ hiện sau khi mở bằng Excel hoặc LibreOffice.
"""
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

DATA = Path(__file__).resolve().parents[1] / "docs/data"
LEVELS = [
    ("Khó", "F8B4B4", "Không thấy ở 4 shop Việt Nam đã tra, IC/MOSFET chuyên dụng: đặt LCSC, mua trước"),
    ("Vừa", "FCD9A8", "Shop Việt Nam không có loại tương đương chắc chắn; LCSC có sẵn"),
    ("Dễ", "CDEBC5", "Mua được ở Việt Nam hoặc là hàng phổ thông"),
    ("Chờ đo motor", "FFF2A8", "Chưa chốt được mã, chưa mua"),
]
WIDTH = {"Reference": 17, "Value": 17, "Footprint": 30, "SL": 6, "MPN": 21, "Hãng": 18, "Link datasheet": 13, "Nơi mua": 15,
         "Trạng thái": 38, "Mức khó mua": 13, "Tồn LCSC": 11, "Giá LCSC (USD)": 11, "Mua tối thiểu": 10, "Thành tiền (USD)": 11,
         "Hàng ở Việt Nam": 36, "Mã thay thế": 30, "Từ khóa Shopee": 27, "Ghi chú mua": 48}
NUM = {"SL": "0", "Tồn LCSC": "#,##0", "Giá LCSC (USD)": "0.0000", "Mua tối thiểu": "0"}
FONT, HEAD = "Arial", PatternFill("solid", fgColor="1F3A5F")
LINE = Border(*[Side(style="thin", color="BFBFBF")] * 4)

rows = list(csv.DictReader(open(DATA / "bom.csv", encoding="utf-8", newline="")))
cols = list(rows[0])
cols.insert(cols.index("Mua tối thiểu") + 1, "Thành tiền (USD)")
L = {c: get_column_letter(i) for i, c in enumerate(cols, 1)}
fill = {n: PatternFill("solid", fgColor=c) for n, c, _ in LEVELS}
assert all(r["Mức khó mua"] in fill for r in rows)

wb = Workbook()
ws = wb.active
ws.title = "BOM"
ws.append(cols)
for c in ws[1]:
    c.font, c.fill, c.border = Font(name=FONT, bold=True, color="FFFFFF", size=10), HEAD, LINE
    c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
for y, r in enumerate(rows, 2):
    for x, name in enumerate(cols, 1):
        c = ws.cell(y, x)
        c.font, c.border = Font(name=FONT, size=9), LINE
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if name == "Thành tiền (USD)":
            if r["Giá LCSC (USD)"] != "TBD":
                c.value = f"={L['Giá LCSC (USD)']}{y}*MAX({L['SL']}{y},{L['Mua tối thiểu']}{y})"
            else:
                c.value = "TBD"
            c.number_format = "0.00"
        elif name in NUM and r[name] != "TBD":
            c.value, c.number_format = float(r[name]) if "Giá" in name else int(r[name]), NUM[name]
        elif name == "Link datasheet" and r[name].startswith("http"):
            c.value, c.hyperlink, c.font = "Mở", r[name], Font(name=FONT, size=9, color="0563C1", underline="single")
        else:
            c.value = r[name]
        if name in ("Reference", "MPN", "Mức khó mua"):
            c.fill = fill[r["Mức khó mua"]]
        if name == "Ghi chú mua" and r[name].startswith("ĐÃ THAY"):
            c.font = Font(name=FONT, size=9, bold=True, color="9C0006")
    longest = max(-(-len(str(r.get(n, ""))) // max(int(WIDTH[n] * 1.05), 1)) for n in cols if n != "Link datasheet")
    ws.row_dimensions[y].height = 12.5 * max(longest, 1) + 3
last = len(rows) + 1
ws.cell(last + 1, 1, "Tổng").font = Font(name=FONT, bold=True)
for name, fmt in (("SL", "0"), ("Thành tiền (USD)", "0.00")):
    c = ws[f"{L[name]}{last + 1}"]
    c.value, c.number_format, c.font = f"=SUM({L[name]}2:{L[name]}{last})", fmt, Font(name=FONT, bold=True)
for name in cols:
    ws.column_dimensions[L[name]].width = WIDTH[name]
ws.row_dimensions[1].height = 30
ws.freeze_panes = "B2"
ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{last}"
ws.page_setup.orientation, ws.page_setup.paperSize = "landscape", 8
ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_title_rows = "1:1"

g = wb.create_sheet("Chú thích")
g.append(["Mức khó mua", "Số dòng", "Ý nghĩa"])
for i, (n, _, d) in enumerate(LEVELS, 2):
    g.append([n, f"=COUNTIF(BOM!${L['Mức khó mua']}$2:${L['Mức khó mua']}${last},A{i})", d])
    g.cell(i, 1).fill = fill[n]
g.append([])
for s in ("Giá và tồn kho đọc ngày 01/01/2027, sẽ thay đổi; mở lại trang trước khi đặt.",
          "Shop Việt Nam đã tra: Thegioiic, ICdayroi, Hshop, Nshop. Hàng không tên hãng cần hỏi lại thông số.",
          "Shopee không đọc được giá và tồn từ môi trường này: cột Từ khóa Shopee chỉ để tự tìm, chưa xác nhận có hàng.",
          "Thành tiền = giá bậc đầu của LCSC × số lớn hơn giữa SL và số mua tối thiểu; chưa gồm phí ship và thuế.",
          "Chữ đỏ ĐÃ THAY: mã mới đã được ghi vào symbol trong KiCad. Trị số và ERC đã kiểm trên bản vẽ, chưa thử trên board thật.",
          "File này sinh từ bom.csv bằng scripts/make_bom_xlsx.py."):
    g.append([s])
for row in g.iter_rows():
    for c in row:
        c.font = Font(name=FONT, size=10, bold=c.row == 1)
for c, w in zip("ABC", (16, 10, 95)):
    g.column_dimensions[c].width = w
wb.save(DATA / "bom.xlsx")
print("wrote", DATA / "bom.xlsx", len(rows), "dòng")
