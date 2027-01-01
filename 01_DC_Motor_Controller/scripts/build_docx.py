"""Dựng docs/report/DC_Motor_Controller_Report.docx từ cùng nguồn report.typ với bản PDF.

Cách làm: biên dịch report.typ với style_docx.typ ra HTML có đánh dấu, rồi dựng lại bằng python-docx.
Hình và vùng cắt schematic được Typst vẽ ra PNG; công thức chuyển sang công thức Word qua pandoc; chữ và bảng sửa được trong Word.
Cần: pip install typst python-docx lxml pillow; pandoc; LibreOffice (để lấy số trang cho mục lục); font Inter, Liberation Sans.
Chạy sau build_report.py:  python3 scripts/build_docx.py
"""
import io
import os
import re
import subprocess
import tempfile
import zipfile
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
from pathlib import Path

import typst
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor
from lxml import etree, html
from PIL import Image, ImageFont

REP = Path(__file__).resolve().parents[1] / "docs/report"
OUT = REP / "DC_Motor_Controller_Report.docx"
FONTS = ["/usr/share/fonts"]
W = 170.0  # bề rộng chữ, mm
PPI = {False: 200, True: 300}  # hình vẽ; vùng cắt schematic (nét mảnh, cần nét hơn)
TH = {"front": ("#4338CA", "#F5F4FF", "Mở đầu"), "p0": ("#1D4ED8", "#EAF4FF", "Phần 00: Thông tin chung"), "p1": ("#4338CA", "#F0EFFF", "Phần 01: Ý tưởng và cơ sở lý thuyết"),
      "p2": ("#0F766E", "#E9F8F4", "Phần 02: Thiết kế schematic"), "p3": ("#C2410C", "#FFF4E8", "Phần 03: BOM, footprint và vật liệu"), "p4": ("#BE185D", "#FDF0F6", "Phần 04: Vẽ PCB"), "back": ("#334155", "#F1F5F9", "Phụ lục")}
TITLE = "Board điều khiển động cơ DC"
MATH = "http://schemas.openxmlformats.org/officeDocument/2006/math"


# ------------------------------------------------------------------ nguồn
def source():
    tmp = REP / "_docx.typ"
    tmp.write_text((REP / "report.typ").read_text(encoding="utf-8").replace('#import "style.typ": *', '#import "style_docx.typ": *'), encoding="utf-8")
    try:
        h = typst.compile(str(tmp), format="html", root=str(REP), font_paths=FONTS)
    finally:
        tmp.unlink()
    return html.fromstring(h.decode()).find("body")


def draw(calls):
    """Vẽ mỗi lệnh Typst thành một ảnh đúng bề rộng (mm) sẽ dùng trong Word, chia đều cho các nhân CPU."""
    kind = [[c for c in calls if c[0].startswith("sch(") == k] for k in (False, True)]
    jobs = [x[i::3] for x in kind for i in range(3)]
    n = len(jobs)
    with ProcessPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
        return {k: v for d in ex.map(draw_some, range(n), jobs) for k, v in d.items()}


def draw_some(i, calls):
    tmp = REP / f"_vis{i}.typ"
    body = '#import "style.typ": *\n#set text(font: "Inter", lang: "vi")\n'
    body += "".join(f"#page(width: {w:.1f}mm, height: auto, margin: 0pt, fill: white)[#{c}]\n" for c, w in calls)
    tmp.write_text(body, encoding="utf-8")
    try:
        pages = typst.compile(str(tmp), format="png", ppi=PPI[calls[0][0].startswith("sch(")], root=str(REP), font_paths=FONTS)
    finally:
        tmp.unlink()
    out = {}
    for k, p in zip(calls, pages if isinstance(pages, list) else [pages]):
        im = Image.open(io.BytesIO(p)).convert("RGB")
        b = io.BytesIO()
        if ".jpg" in k[0]:
            im.save(b, "JPEG", quality=86, optimize=True)
        else:
            im.quantize(256, dither=Image.Dither.NONE).save(b, "PNG", optimize=True)
        out[k] = (b.getvalue(), im.width / im.height)
    return out


def omml(nodes):
    """MathML -> công thức Word, nhờ pandoc."""
    src = "<html><body>" + "".join(f"<p>{etree.tostring(n, encoding='unicode', with_tail=False)}</p>" for n in nodes) + "</body></html>"
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "m.html").write_text(src, encoding="utf-8")
        subprocess.run(["pandoc", "-f", "html", "-t", "docx", "-o", d + "/m.docx", d + "/m.html"], check=True)
        x = etree.fromstring(zipfile.ZipFile(d + "/m.docx").read("word/document.xml"))
    res = list(x.iter(f"{{{MATH}}}oMath"))
    assert len(res) == len(nodes), (len(res), len(nodes))
    q = lambda s: f"{{{MATH}}}{s}"  # noqa: E731
    for m in res:  # pandoc xếp vài thẻ sai thứ tự so với chuẩn OOXML
        for d in m.iter(q("dPr")):
            d[:] = sorted(d, key=lambda c: ["begChr", "sepChr", "endChr", "grow", "shp", "ctrlPr"].index(etree.QName(c).localname))
        for r in m.iter(q("rPr")):
            if r.find(q("nor")) is not None:
                for s in r.findall(q("sty")): r.remove(s)
    return res


# ------------------------------------------------------------------ đo chữ
_f = {b: ImageFont.truetype(f"/usr/share/fonts/truetype/liberation/LiberationSans-{'Bold' if b else 'Regular'}.ttf", 200) for b in (0, 1)}


def tw(s, size, bold=False):
    return _f[1 if bold else 0].getlength(s) / 200 * size * 25.4 / 72


def length(s, avail):
    """'40%', '68.03pt' -> mm"""
    return avail * float(s[:-1]) / 100 if s.endswith("%") else float(s[:-2]) * 25.4 / 72


def cols(spec, avail, need=None, least=None, pad=0.0):
    it = [x.strip() for x in spec.strip("()").split(",") if x.strip()] or ["1fr"]
    n = len(need) if need else len(it)
    it = (it * n)[:n] if len(it) < n else it
    w = [length(x, avail) * 1.1 if x.endswith("pt") and need else length(x, avail) if x.endswith("pt") else min(need[i], avail * .42) if x == "auto" and need else 0 for i, x in enumerate(it)]
    fr = [float(x[:-2]) if x.endswith("fr") else 0 for x in it]
    rest = avail - pad * (n - 1) - sum(w)
    if sum(fr):
        w = [a + rest * f / sum(fr) for a, f in zip(w, fr)]
    else:
        w = [a * (avail - pad * (n - 1)) / sum(w) for a in w]
    if least:  # không để từ dài bị ngắt giữa chừng
        for _ in range(4):
            lack = [max(0, m - a) for m, a in zip(least, w)]
            spare = [max(0, a - m) if f or not sum(fr) else 0 for m, a, f in zip(least, w, fr)]
            if sum(lack) < .1 or sum(spare) < .1:
                break
            k = min(1, sum(lack) / sum(spare))
            w = [a + b - c * k for a, b, c in zip(w, lack, spare)]
    return w


# ------------------------------------------------------------------ công cụ XML
def el(tag, **a):
    x = OxmlElement(tag)
    for k, v in a.items():
        x.set(qn("w:" + k), str(v))
    return x


def rgb(h):
    return RGBColor.from_string(h.lstrip("#").upper()[:6])


def shade(pr, fill):
    for o in pr.findall(qn("w:shd")):
        pr.remove(o)
    x = el("w:shd", val="clear", color="auto", fill=fill.lstrip("#").upper())
    pr.append(x)
    return x


P_ORDER = ["pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl", "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs", "suppressAutoHyphens", "spacing", "ind", "contextualSpacing", "jc", "outlineLvl", "rPr", "sectPr"]
TC_ORDER = ["tcW", "gridSpan", "vMerge", "tcBorders", "shd", "noWrap", "tcMar", "vAlign"]
R_ORDER = ["rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "strike", "color", "spacing", "position", "sz", "szCs", "u", "shd", "vertAlign"]


def order(pr, names):
    key = {qn("w:" + n): i for i, n in enumerate(names)}
    kids = sorted(pr, key=lambda c: key.get(c.tag, 99))
    for c in kids:
        pr.remove(c)
    pr.extend(kids)


class Book:
    def __init__(self, pics, pages):
        self.d = Document()
        self.pics, self.pages, self.want = pics, pages, []
        self.th, self.code, self.nfig, self.bm, self.nid = "front", "", 0, 100, 0
        self.toc = []
        self.setup()

    # --- kiểu chữ
    def setup(self):
        d = self.d
        d.core_properties.title = TITLE + ", phần 0 đến 4"
        d.core_properties.author = "Nguyễn Trọng Nhân"
        d.core_properties.language = "vi-VN"
        st = d.styles

        def font(s, size, color=None, bold=None):
            s.font.name = "Arial"; s.font.size = Pt(size)
            rp = s.element.get_or_add_rPr()
            f = rp.find(qn("w:rFonts"))
            for k in list(f.attrib):
                del f.attrib[k]
            for k in ("ascii", "hAnsi", "cs", "eastAsia"):
                f.set(qn("w:" + k), "Arial")
            if color: s.font.color.rgb = rgb(color)
            if bold is not None: s.font.bold = bold

        def para(s, before, after, line=1.12, keep=False):
            p = s.paragraph_format
            p.space_before, p.space_after, p.line_spacing, p.keep_with_next = Pt(before), Pt(after), line, keep

        n = st["Normal"]; font(n, 11, "#1F2937"); para(n, 0, 6)
        lang = el("w:lang", val="vi-VN", eastAsia="vi-VN"); n.element.get_or_add_rPr().append(lang)
        for i, (size, b, a) in enumerate(((26, 0, 10), (18, 18, 2), (13.5, 14, 6), (11.5, 10, 4)), 1):
            s = st[f"Heading {i}"]; font(s, size, "#1F2937", True); s.font.italic = False; para(s, b, a, 1.05, True)
        cap = st["Caption"]; font(cap, 9, "#475569", False); cap.font.italic = False; para(cap, 3, 11, 1.08)
        from docx.enum.style import WD_STYLE_TYPE as T
        for name, size, color, b, a in (("Lead", 11, "#475569", 0, 10), ("Rail", 11, None, 0, 6), ("Callout", 10.5, None, 0, 4), ("Cell", 9.5, None, 0, 0), ("Small", 9, "#475569", 0, 4)):
            s = st.add_style(name, T.PARAGRAPH); s.base_style = n; font(s, size, color); para(s, b, a, 1.06 if name == "Cell" else 1.12)
        for i, (b, ind) in enumerate(((8, 0), (1, 6)), 1):
            try:
                s = st[f"TOC {i}"]
            except KeyError:
                s = st.add_style(f"TOC {i}", T.PARAGRAPH)
            s.base_style = n; font(s, 10.5 if i == 1 else 10, None, i == 1); para(s, b, 1, 1.05)
            s.paragraph_format.left_indent = Mm(ind)
        num = d.part.numbering_part.element
        for c in list(num):
            num.remove(c)
        self.num = num
        defs = {1: ("bullet", "•", "Arial"), 2: ("decimal", "%1.", "Arial"), 3: ("bullet", "☐", "Segoe UI Symbol")}
        for aid, (fmt, txt, fn) in defs.items():
            a = el("w:abstractNum", abstractNumId=aid); a.append(el("w:multiLevelType", val="singleLevel"))
            l = el("w:lvl", ilvl=0); l.append(el("w:start", val=1)); l.append(el("w:numFmt", val=fmt)); l.append(el("w:lvlText", val=txt)); l.append(el("w:lvlJc", val="left"))
            pp = el("w:pPr"); pp.append(el("w:ind", left=454, hanging=340)); l.append(pp)
            rp = el("w:rPr"); rp.append(el("w:rFonts", ascii=fn, hAnsi=fn, cs=fn, eastAsia=fn))
            if fmt == "decimal": rp.append(el("w:b"))
            rp.append(el("w:color", val="7C3AED")); l.append(rp); a.append(l); num.append(a)
        s = d.sections[0]
        s.page_width, s.page_height = Mm(210), Mm(297)
        self.margins(s)
        z = d.settings.element.find(qn("w:zoom"))
        if z is not None: z.set(qn("w:percent"), "100")
        d.core_properties.comments = ""
        # tương thích Word 2013 trở lên
        cp = d.settings.element.find(qn("w:compat"))
        if cp is None:
            cp = el("w:compat"); d.settings.element.append(cp)
        cs = el("w:compatSetting", name="compatibilityMode", uri="http://schemas.microsoft.com/office/word", val=15)
        cp.append(cs)

    def margins(self, s):
        s.left_margin = s.right_margin = Mm(20); s.top_margin, s.bottom_margin = Mm(20), Mm(17)
        s.header_distance, s.footer_distance = Mm(9), Mm(8)

    def newnum(self, kind):
        self.nid += 1
        x = el("w:num", numId=self.nid); x.append(el("w:abstractNumId", val=kind))
        o = el("w:lvlOverride", ilvl=0); o.append(el("w:startOverride", val=1))
        if kind == 2: x.append(o)
        self.num.append(x)
        return self.nid

    # --- đoạn văn
    def par(self, box, style="Normal", fill=None, left=None, bar=None, keep=False, size=None, align=None, first=False):
        if first and getattr(box, "paragraphs", None) and box is not self.d and len(box.paragraphs) == 1 and not box.paragraphs[0].runs and not box.tables:
            p = box.paragraphs[0]; p.style = self.d.styles[style]
        else:
            p = box.add_paragraph(style=style)
        pr = p._p.get_or_add_pPr()
        if keep: p.paragraph_format.keep_with_next = True
        if bar or fill:
            b = el("w:pBdr")
            if fill:
                b.append(el("w:top", val="single", sz=4, space=3, color=fill.lstrip("#")))
            b.append(el("w:left", val="single", sz=24 if fill else 12, space=7, color=(bar or fill).lstrip("#")))
            if fill:
                b.append(el("w:bottom", val="single", sz=4, space=3, color=fill.lstrip("#")))
                b.append(el("w:right", val="single", sz=4, space=5, color=fill.lstrip("#")))
            pr.append(b)
            if fill: shade(pr, fill)
            p.paragraph_format.left_indent = Mm(left if left is not None else 3.4)
            if fill: p.paragraph_format.right_indent = Mm(2)
        if align: p.alignment = align
        order(pr, P_ORDER)
        return p

    def run(self, p, text, **f):
        r = el("w:r"); t = None
        rp = el("w:rPr")
        if f.get("mono"): rp.append(el("w:rFonts", ascii="Consolas", hAnsi="Consolas", cs="Consolas"))
        if f.get("bold"): rp.append(el("w:b"))
        if f.get("italic"): rp.append(el("w:i"))
        if f.get("color"): rp.append(el("w:color", val=f["color"].lstrip("#").upper()[:6]))
        if f.get("size"): rp.append(el("w:sz", val=int(f["size"] * 2)))
        if f.get("under"): rp.append(el("w:u", val="single"))
        if f.get("fill"): shade(rp, f["fill"])
        if f.get("vert"): rp.append(el("w:vertAlign", val=f["vert"]))
        order(rp, R_ORDER)
        if len(rp): r.append(rp)
        t = OxmlElement("w:t"); t.text = text; t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve"); r.append(t)
        p.append(r)
        return r

    def brk(self, p, kind=None):
        r = el("w:r"); r.append(el("w:br", **({"type": kind} if kind else {}))); p.append(r)

    def field(self, p, code, shown="1", **f):
        for k in ("begin", None, "separate", "txt", "end"):
            r = self.run(p, shown if k == "txt" else "", **f)
            t = r.find(qn("w:t"))
            if k == "txt": continue
            r.remove(t)
            if k is None:
                i = OxmlElement("w:instrText"); i.set("{http://www.w3.org/XML/1998/namespace}space", "preserve"); i.text = f" {code} "; r.append(i)
            else:
                r.append(el("w:fldChar", fldCharType=k))

    def mark(self, p, name):
        self.bm += 1
        a, b = el("w:bookmarkStart", id=self.bm, name=name), el("w:bookmarkEnd", id=self.bm)
        i = 1 if len(p._p) and p._p[0].tag == qn("w:pPr") else 0
        p._p.insert(i, a); p._p.append(b)

    def inline(self, p, node, **f):
        """Chữ của node và các con, ghi vào phần tử p (w:p hoặc w:hyperlink)."""
        def txt(s):
            s = re.sub(r"\s+", " ", s or "")
            if s: self.run(p, s, **f)
        if node.text: txt(node.text)
        for c in node:
            k, tag = c.get("data-k"), c.tag if isinstance(c.tag, str) else ""
            if k == "txt":
                g = dict(f)
                if c.get("data-c"): g["color"] = c.get("data-c")
                if c.get("data-b"): g["bold"] = True
                self.inline(p, c, **g)
            elif k == "pill":
                self.run(p, "\u00a0" + "".join(c.itertext()) + "\u00a0", bold=True, color="#FFFFFF", fill=c.get("data-c"), size=8)
            elif k == "num":
                self.run(p, f"\u00a0{''.join(c.itertext())}\u00a0", bold=True, color="#FFFFFF", fill="#EA580C", size=8.5)
            elif k == "ref":
                h = el("w:hyperlink", anchor="ref_" + c.get("data-key"), history=1); self.run(h, "".join(c.itertext()), **{**f, "color": "#4338CA", "size": (f.get("size") or 11) * .88}); p.append(h)
            elif tag == "a":
                h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), self.d.part.relate_to(c.get("href"), RT.HYPERLINK, is_external=True))
                self.inline(h, c, **{**f, "color": "#1D4ED8", "under": True}); p.append(h)
            elif tag == "strong":
                self.inline(p, c, **{**f, "bold": True})
            elif tag == "em":
                self.inline(p, c, **{**f, "italic": True})
            elif tag == "code":
                self.inline(p, c, **{**f, "mono": True, "size": (f.get("size") or 11) * .92, "fill": "#EEF2F7"})
            elif tag == "sub":
                self.inline(p, c, **{**f, "vert": "subscript"})
            elif tag == "br":
                self.brk(p)
            elif tag == "math":
                p.append(deepcopy(self.om[c.get("data-i")]))
            elif tag in ("span", "p") or k in ("rail",):
                self.inline(p, c, **f)
            elif tag:
                raise ValueError(f"chưa xử lý: {tag} {k}")
            if c.tail: txt(c.tail)

    # --- khối: duyệt con của node, gom chữ liền nhau thành đoạn
    def flow(self, box, node, avail, style="Normal", first=False, **o):
        """o: fill, bar, size, color chuyển cho từng đoạn. Trả về danh sách đoạn đã tạo."""
        made, buf = [], None
        f = {k: o[k] for k in ("size", "color", "bold") if k in o}
        po = {k: o[k] for k in ("fill", "bar", "left", "align", "keep") if k in o}

        def new():
            p = self.par(box, style, first=first and not made, **po); made.append(p)
            return p
        shell = lambda: html.Element("span")  # noqa: E731

        def flush():
            nonlocal buf
            if buf is not None and ("".join(buf.itertext()).strip() or len(buf)):
                if buf.text: buf.text = buf.text.lstrip()
                self.inline(new()._p, buf, **f)
            buf = None

        def add_text(s):
            nonlocal buf
            if not s or (buf is None and not s.strip()): return
            if buf is None: buf = shell()
            if len(buf): buf[-1].tail = (buf[-1].tail or "") + s
            else: buf.text = (buf.text or "") + s
        add_text(node.text)
        for c in node:
            tag, k = c.tag, c.get("data-k")
            inl = tag in ("strong", "em", "code", "sub", "br", "a") or k in ("txt", "pill", "num", "ref") or (tag == "math" and c.get("display") != "block")
            if inl:
                if buf is None: buf = shell()
                x = deepcopy(c); x.tail = None; buf.append(x)
            else:
                flush()
                if tag == "p":
                    made += self.flow(box, c, avail, style, first=first and not made, **o)
                elif tag == "math":
                    para = etree.SubElement(new()._p, f"{{{MATH}}}oMathPara")  # công thức đứng riêng một dòng
                    etree.SubElement(etree.SubElement(para, f"{{{MATH}}}oMathParaPr"), f"{{{MATH}}}jc").set(f"{{{MATH}}}val", "center")
                    para.append(deepcopy(self.om[c.get("data-i")]))
                elif tag in ("ul", "ol"):
                    made += self.items(box, [x for x in c if x.tag == "li"], 2 if tag == "ol" else 1, avail, style, **o)
                elif k == "vis":
                    p = new(); self.pic(p, c, avail)
                else:
                    self.block(box, c, avail)
            add_text(c.tail)
        flush()
        return made

    def items(self, box, lis, kind, avail, style="Normal", **o):
        n, made = self.newnum(kind), []
        for li in lis:
            ps = self.flow(box, li, avail, style, **o)
            for i, p in enumerate(ps):
                pr = p._p.get_or_add_pPr()
                if i == 0:
                    x = el("w:numPr"); x.append(el("w:ilvl", val=0)); x.append(el("w:numId", val=n)); pr.append(x)
                base = 454 if not (o.get("fill") or o.get("bar")) else 650
                for a in pr.findall(qn("w:ind")): pr.remove(a)
                pr.append(el("w:ind", left=base, hanging=340 if i == 0 else 0, right=113 if o.get("fill") else 0))
                p.paragraph_format.space_after = Pt(3.5)
                order(pr, P_ORDER)
            made += ps
        if made: made[-1].paragraph_format.space_after = Pt(8 if style != "Cell" else 2)
        return made

    # --- ảnh
    def pic(self, p, vis, avail, alt=""):
        w = length(vis.get("data-w"), avail) if vis.get("data-w") else avail
        self.put(p, (vis.get("data-call"), round(min(w, avail), 1)), alt)

    def put(self, p, key, alt="", hmax=205):
        if key not in self.want: self.want.append(key)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.0
        if key in self.pics:
            data, ar = self.pics[key]
            w = min(key[1], hmax * ar)
            self.img(p, io.BytesIO(data), w, alt)

    def img(self, p, f, w, alt):
        r = p.add_run(); r.add_picture(f, width=Mm(w))
        il = r._r.find(".//" + qn("wp:inline"))
        for k in ("distT", "distB", "distL", "distR"): il.set(k, "0")  # thiếu thì LibreOffice tự thêm lề 3,2 mm
        dp = r._r.find(".//" + qn("wp:docPr")); dp.set("descr", alt[:250] or "Hình minh họa"); dp.set("name", f"Hinh {len(self.d.inline_shapes)}")

    def caption(self, box, cap, size=9, after=11):
        self.nfig += 1
        c, bg, _ = TH[self.th]
        p = self.par(box, "Caption", first=True)
        p.paragraph_format.space_after = Pt(after)
        self.run(p._p, f"Hình {self.code}-{self.nfig}", bold=True, color=c, size=size); self.run(p._p, "  ", size=size)
        self.inline(p._p, self.lst(cap), size=size)
        return p

    def lst(self, node):
        x = deepcopy(node)
        if x.text: x.text = x.text.lstrip()
        return x

    def photo(self, src, w, h):
        im = Image.open(REP / "photos" / src).convert("RGB")
        r = w / h
        if im.width / im.height > r:
            nw = round(im.height * r); x = (im.width - nw) // 2; im = im.crop((x, 0, x + nw, im.height))
        else:
            nh = round(im.width / r); y = (im.height - nh) // 2; im = im.crop((0, y, im.width, y + nh))
        t = round(w / 25.4 * 220)
        if im.width > t: im = im.resize((t, round(t / r)), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "JPEG", quality=86, optimize=True); b.seek(0)
        return b

    # --- bảng
    def table(self, box, rows, widths, border="#CBD5E1", avail=W):
        t = box.add_table(rows, len(widths)) if box is self.d else box.add_table(rows, len(widths))
        t.autofit = False
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        pr = t._tbl.tblPr
        for x in list(pr):
            if x.tag in (qn("w:tblW"), qn("w:tblStyle"), qn("w:tblLook")): pr.remove(x)
        tot = sum(round(w * 56.7) for w in widths)
        pr.append(el("w:tblW", w=tot, type="dxa"))
        b = el("w:tblBorders")
        for s in ("top", "left", "bottom", "right", "insideH", "insideV"):
            b.append(el("w:" + s, val="single" if border else "nil", sz=4, space=0, color=(border or "#FFFFFF").lstrip("#")))
        pr.append(b)
        m = el("w:tblCellMar")
        for s, v in (("top", 50), ("left", 90), ("bottom", 50), ("right", 90)):
            m.append(el("w:" + s, w=v if border else (0 if s in ("top", "bottom") else 60), type="dxa"))
        pr.append(m)
        order(pr, ["tblStyle", "tblpPr", "tblOverlap", "tblW", "jc", "tblCellSpacing", "tblInd", "tblBorders", "shd", "tblLayout", "tblCellMar", "tblLook"])
        for g, w in zip(t._tbl.tblGrid, widths):
            g.set(qn("w:w"), str(round(w * 56.7)))
        for r in t.rows:
            tp = r._tr.get_or_add_trPr(); tp.append(el("w:cantSplit"))
            for c, w in zip(r.cells, widths):
                c.width = Mm(w); c.paragraphs[0].style = self.d.styles["Cell"]
        return t

    def cell(self, c, fill=None, mid=True, mar=None):
        pr = c._tc.get_or_add_tcPr()
        if fill: shade(pr, fill)
        if mid: pr.append(el("w:vAlign", val="center"))
        if mar is not None:
            m = el("w:tcMar")
            for s in ("top", "left", "bottom", "right"):
                m.append(el("w:" + s, w=mar if s in ("left", "right") else round(mar * .7), type="dxa"))
            pr.append(m)
        order(pr, TC_ORDER)
        return c

    def gap(self, box, pt=8):
        p = box.add_paragraph(style="Cell"); p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = Pt(pt)
        return p

    # --- từng loại khối
    def block(self, box, n, avail=W):
        k = n.get("data-k")
        if k is None:
            raise ValueError("khối lạ: " + n.tag)
        getattr(self, "b_" + k)(box, n, avail)

    def b_rail(self, box, n, avail):
        self.flow(box, n, avail, "Rail", bar=self.light())

    def light(self):
        return {"front": "#C7C2F4", "p0": "#A5D8F7", "p1": "#CFC2FB", "p2": "#A7E3CF", "p3": "#FAD39B", "p4": "#F9C0DB", "back": "#CBD5E1"}[self.th]

    def b_lesson(self, box, n, avail):
        self.th, self.code, self.nfig = n.get("data-th"), n.get("data-code") or "0", 0
        c, bg, _ = TH[self.th]
        name = (self.code + "  " if n.get("data-code") else "") + n.get("data-title")
        p = self.par(box, "Heading 2", fill=bg, bar=c, keep=True)
        if self.fresh: self.fresh = False
        else: p.paragraph_format.page_break_before = True
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
        order(p._p.pPr, P_ORDER)
        if n.get("data-code"): self.run(p._p, self.code + "  ", color=c)
        self.run(p._p, n.get("data-title"))
        self.entry(p, 2, name)
        q = self.par(box, "Lead", fill=bg, bar=c, keep=True); self.run(q._p, n.get("data-sub"), color=c)
        q.paragraph_format.space_after = Pt(0); self.gap(box, 8).paragraph_format.keep_with_next = True  # tách khỏi tiêu đề mục ngay sau

    def entry(self, p, lv, name):
        m = f"_Toc{9000 + len(self.toc)}"
        self.mark(p, m); self.toc.append((lv, name, m, self.th))

    def b_sec(self, box, n, avail):
        c, bg, _ = TH[self.th]
        p = self.par(box, "Heading 3", fill=bg, bar=c, keep=True)
        self.run(p._p, n.get("data-n") + "   ", color=c); self.inline(p._p, n)
        if n.get("data-sub"): self.run(p._p, "   " + n.get("data-sub"), color="#64748B", size=10)
        for r in p._p.findall(qn("w:r"))[-1:] if n.get("data-sub") else []:
            r.find(qn("w:rPr")).append(el("w:b", val=0)); order(r.find(qn("w:rPr")), R_ORDER)

    def b_muc(self, box, n, avail):
        p = self.par(box, "Heading 4", keep=True); self.inline(p._p, n, color=TH[self.th][0])

    def b_hop(self, box, n, avail):
        c, bg = n.get("data-c"), n.get("data-bg")
        p = self.par(box, "Callout", fill=bg, bar=c, keep=True); self.run(p._p, n.get("data-label").upper(), bold=True, color=c, size=9)
        p.paragraph_format.space_before = Pt(6)
        ps = [p] + self.flow(box, n, avail, "Callout", fill=bg, bar=c, size=10.5)
        for q in ps[:-1]: q.paragraph_format.keep_with_next = True
        for q in ps: q.paragraph_format.keep_together = True
        ps[-1].paragraph_format.space_after = Pt(12)
        for q in ps: order(q._p.pPr, P_ORDER)

    def b_fig(self, box, n, avail):
        v, cap = n[0], n[1]
        p = self.par(box, "Normal", keep=True, first=True); p.paragraph_format.space_before = Pt(4); p.paragraph_format.space_after = Pt(3)
        self.pic(p, v, avail, re.sub(r"\s+", " ", "".join(cap.itertext())).strip())
        self.caption(box, cap)

    def b_cap(self, box, n, avail):
        self.caption(box, n, after=6)

    def b_vis(self, box, n, avail):
        p = self.par(box, "Normal", keep=True, first=True); p.paragraph_format.space_after = Pt(3); self.pic(p, n, avail)

    def b_tt(self, box, n, avail):
        t = self.table(box, 1, [avail / 2] * 2, None)
        for c, it in zip(t.rows[0].cells, n):
            self.cell(c, it.get("data-bg"), True, 110)
            p = c.paragraphs[0]; self.run(p._p, f"\u00a0{it.get('data-label')}\u00a0", bold=True, color="#FFFFFF", fill=it.get("data-c"), size=8); self.run(p._p, "  ")
            self.inline(p._p, it, size=9.5)
        b = el("w:tcBorders"); b.append(el("w:right", val="single", sz=36, space=0, color="FFFFFF")); pr = t.rows[0].cells[0]._tc.tcPr; pr.append(b); order(pr, TC_ORDER)
        self.gap(box, 9)

    def b_bang(self, box, n, avail):
        c, bg, _ = TH[self.th]
        th, td = [x for x in n if x.get("data-k") == "th"], [x for x in n if x.get("data-k") == "td"]
        m = len(th)
        rows = [td[i:i + m] for i in range(0, len(td), m)]
        size = 9.5 if avail > 120 or m < 3 else 8.5

        def words(x):
            s = "".join(x.itertext())
            for v in x.iter("span"):
                if v.get("data-k") == "vis": return length(v.get("data-w"), 30) + 4, length(v.get("data-w"), 30) + 4
            b = x.get("data-k") == "th" or x.find(".//strong") is not None
            mono = 1.12 if x.find(".//code") is not None else 1
            pl = 1.1 if any(v.get("data-k") == "pill" for v in x.iter("span")) else 1
            parts = [y for y in re.split(r"[\s]+", s) if y] if pl == 1 else [s]
            return tw(s, size, b) * mono + 4.6, max([tw(y, size, b) for y in parts] or [0]) * mono + 4.2
        ms = [[words(x) for x in r] for r in [th] + rows]
        need = [max(r[i][0] for r in ms if i < len(r)) for i in range(m)]
        least = [max(r[i][1] for r in ms if i < len(r)) for i in range(m)]
        ws = cols(n.get("data-cols"), avail, need, least)
        t = self.table(box, len(rows) + 1, ws)
        t.rows[0]._tr.trPr.append(el("w:tblHeader"))
        for x, cc in zip(th, t.rows[0].cells):
            self.cell(cc, c); self.inline(cc.paragraphs[0]._p, x, bold=True, color="#FFFFFF", size=size); cc.paragraphs[0].paragraph_format.keep_with_next = True
        for i, r in enumerate(rows):
            for j, x in enumerate(r):
                cc = self.cell(t.cell(i + 1, j), bg if i % 2 else "#FFFFFF")
                if any(v.get("data-k") == "vis" for v in x.iter("span")):
                    self.pic(cc.paragraphs[0], x.find(".//span[@data-k='vis']"), ws[j] - 3.4, "Ký hiệu trên schematic")
                else:
                    self.inline(cc.paragraphs[0]._p, x, size=size)
                if len(rows) <= 9 and i < len(rows) - 1: cc.paragraphs[0].paragraph_format.keep_with_next = True
        self.gap(box, 9)

    def two(self, box, its, m, avail, put):
        rows = -(-len(its) // m)
        t = self.table(box, rows, [avail / m] * m, None)
        for i, x in enumerate(its):
            put(t.cell(i // m, i % m), x, i)
        self.gap(box, 7)

    def b_chu(self, box, n, avail):
        def put(c, x, i):
            p = c.paragraphs[0]; self.run(p._p, f"\u00a0{i + 1}\u00a0", bold=True, color="#FFFFFF", fill="#EA580C", size=8.5); self.run(p._p, "  ")
            self.inline(p._p, x, size=10); p.paragraph_format.space_after = Pt(5); p.paragraph_format.left_indent = Mm(6); p.paragraph_format.first_line_indent = Mm(-6)
        self.two(box, list(n), int(n.get("data-n")), avail, put)

    def b_y4(self, box, n, avail):
        t = self.table(box, len(n), [26, avail - 26], "#E2E8F0")
        for i, x in enumerate(n):
            a, b = t.rows[i].cells
            self.cell(a, x.get("data-bg")); self.run(a.paragraphs[0]._p, x.get("data-label"), bold=True, color=x.get("data-c"), size=9.5)
            self.cell(b); self.flow(b, x, avail - 30, "Cell", first=True, size=10)
        self.gap(box, 9)

    def b_doi(self, box, n, avail):
        its = [(n[1], n[0]), (n[3], n[2])]
        t = self.table(box, 2, [avail / 2] * 2)
        for j, (h, b) in enumerate(its):
            a = self.cell(t.cell(0, j), b.get("data-c")); self.inline(a.paragraphs[0]._p, h, bold=True, color="#FFFFFF", size=10); a.paragraphs[0].paragraph_format.keep_with_next = True
            a = self.cell(t.cell(1, j), b.get("data-bg"), False, 110); self.flow(a, b, avail / 2, "Cell", first=True, size=10)
        self.gap(box, 9)

    def b_buoc(self, box, n, avail):
        self.items(box, list(n), 2, avail)

    def b_soat(self, box, n, avail):
        self.items(box, list(n), 3, avail)

    def b_anhs(self, box, n, avail):
        its, h = list(n), length(n.get("data-h"), 0)
        ws = cols(n.get("data-cols"), avail, [1] * len(its)) if "," in n.get("data-cols") else [avail / len(its)] * len(its)
        t = self.table(box, 2, ws, None)
        for j, x in enumerate(its):
            a, b = t.cell(0, j), t.cell(1, j); p = a.paragraphs[0]; p.paragraph_format.keep_with_next = True; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(3)
            w = ws[j] - 2.4
            self.img(p, self.photo(x.get("data-src"), w, h * w / ws[j]), w, re.sub(r"\s+", " ", "".join(x.itertext())).strip())
            self.caption(b, x, 8.5, 2)
        self.gap(box, 9)

    def b_grid(self, box, n, avail):
        cells = list(n)
        ws = cols(n.get("data-cols"), avail, None, None, 3)
        hard = [any(x.get("data-k") in ("bang", "buoc", "anhs") for x in c.iter("div")) for c in cells]
        if any(hard):  # Word khó xếp bảng lồng bảng: cho xuống hàng
            for c, w in zip(cells, ws):
                pic = [x for x in c.iter("span") if x.get("data-k") == "vis"]
                if len(c.findall("div")) and c[0].get("data-k") == "anhs":
                    c[0].set("data-h", f"{length(c[0].get('data-h'), 0) * 72 / 25.4 * 1.25}pt")
                    x = c[0]; m = len(x)
                    half = self.table(box, 1, [avail * (.5 if m == 1 else 1)], None); self.b_anhs_in(half.cell(0, 0), x, avail * (.5 if m == 1 else 1)); self.gap(box, 9)
                elif pic and not [x for x in c.iter("div") if x.get("data-k") not in (None, "cap", "cell")]:
                    self.flow(box, c, min(avail, w))
                else:
                    self.flow(box, c, avail)
            return
        t = self.table(box, 1, [w + 1.5 for w in ws], None)
        for a, c, w in zip(t.rows[0].cells, cells, ws):
            self.flow(a, c, w, first=True)
            for q in a.paragraphs:  # bỏ đoạn rỗng mà Word bắt buộc có ở cuối ô
                if not q.text and not q._p.findall(".//" + qn("w:drawing")) and len(a._tc) > 2: q.paragraph_format.line_spacing = Pt(1)
        self.gap(box, 7)

    def b_anhs_in(self, cell, n, avail):
        its, h = list(n), length(n.get("data-h"), 0)
        if len(its) == 1:
            p = cell.paragraphs[0]; self.img(p, self.photo(its[0].get("data-src"), avail - 3, h), avail - 3, "".join(its[0].itertext())); p.paragraph_format.keep_with_next = True
            self.caption(cell, its[0], 8.5, 2)
        else:
            n.set("data-cols", "(" + ", ".join(["1fr"] * len(its)) + ")"); self.b_anhs(cell, n, avail - 3)

    def b_nguon(self, box, n, avail):
        p = self.par(box, "Normal"); p.paragraph_format.left_indent = Mm(10); p.paragraph_format.first_line_indent = Mm(-10); p.paragraph_format.space_after = Pt(5); p.paragraph_format.keep_together = True
        p.paragraph_format.tab_stops.add_tab_stop(Mm(10))
        self.run(p._p, f"[{n.get('data-n')}]", bold=True, size=9.5, color="#334155"); r = el("w:r"); r.append(el("w:tab")); p._p.append(r)
        self.inline(p._p, self.lst(n), size=9.5); self.mark(p, "ref_" + n.get("data-key")); order(p._p.pPr, P_ORDER)

    # --- bìa, mục lục, trang phần
    def b_cover(self, box, n, avail):
        t = self.table(box, 1, [W], None); c = self.cell(t.cell(0, 0), "#2A2F74", True, 420)
        t.rows[0].height = Mm(112)
        p = c.paragraphs[0]; self.run(p._p, "Đồ án PCB với KiCad 10  |  Phần 0 đến 4", color="#DDE3F5", size=10, bold=True); p.paragraph_format.space_after = Pt(22)
        p = c.add_paragraph(style="Cell"); self.run(p._p, "Board điều khiển", color="#FFFFFF", size=34, bold=True); self.brk(p._p); self.run(p._p, "động cơ DC", color="#FFFFFF", size=34, bold=True); p.paragraph_format.space_after = Pt(26)
        p = c.add_paragraph(style="Cell"); self.run(p._p, "Từ nguồn học, ý tưởng, schematic, BOM đến PCB bốn lớp", color="#FFFFFF", size=13, bold=True); p.paragraph_format.space_after = Pt(6)
        p = c.add_paragraph(style="Cell"); self.run(p._p, "Cầu H 24 V, driver DRV8701E, hãm tái sinh, MCU STM32F407VET6", color="#DDE3F5", size=10.5)
        self.gap(box, 20)
        rows = (("00", "Thông tin chung", "lộ trình học KiCad, video nên xem", "p0"), ("01", "Ý tưởng và cơ sở lý thuyết", "phương án, MOSFET, cầu H, block diagram", "p1"), ("02", "Thiết kế schematic", "4 sheet, 8 khung, 88 linh kiện", "p2"),
                ("03", "BOM, footprint và vật liệu", "chọn mã, thay mã, lắp ráp", "p3"), ("04", "Vẽ PCB", "4 lớp, 100 × 70 mm, DRC 0 lỗi", "p4"))
        t = self.table(box, 5, [18, 72, 80], "#FFFFFF")
        for r, (a, b, s, th) in zip(t.rows, rows):
            r.height = Mm(13); col, bg, _ = TH[th]
            for c, x, kw, fill in zip(r.cells, (a, b, s), (dict(bold=True, color="#FFFFFF", size=14), dict(bold=True, color=col, size=12), dict(color="#475569", size=9.5)), (col, bg, bg)):
                self.cell(c, fill); self.run(c.paragraphs[0]._p, x, **kw)
            r.cells[0].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        self.gap(box, 30)
        p = self.par(box, "Small"); self.run(p._p, "Nguyễn Trọng Nhân  |  01/01/2027  |  Bản 1.4", size=9.5); self.brk(p._p)
        self.run(p._p, "Schematic, BOM và PCB theo commit 582a0f6. Mọi số liệu là tính toán hoặc trích datasheet, chưa mô phỏng, chưa đo.", size=9.5)
        self.section("front"); self.fresh = True

    def section(self, th, land=None):
        s = self.d.add_section(WD_SECTION.NEW_PAGE)
        w, h = (297, 420) if land == "a3" else (210, 297)
        s.orientation = WD_ORIENT.LANDSCAPE if land else WD_ORIENT.PORTRAIT
        s.page_width, s.page_height = (Mm(h), Mm(w)) if land else (Mm(w), Mm(h))
        self.margins(s)
        if land: s.left_margin = s.right_margin = Mm(14)
        full = (h if land else w) - (28 if land else 40)
        col, _, name = TH[th]
        for part, left, right in ((s.header, name, TITLE), (s.footer, TITLE + ", phần 0 đến 4", None)):
            part.is_linked_to_previous = False
            p = part.paragraphs[0]; p.style = self.d.styles["Small"]; p.paragraph_format.tab_stops.add_tab_stop(Mm(full), 2)
            for r in list(p.runs): r._r.getparent().remove(r._r)
            self.run(p._p, left, size=8.5, bold=right is not None, color=col if right else "#64748B"); r = el("w:r"); r.append(el("w:tab")); p._p.append(r)
            if right: self.run(p._p, right, size=8.5, color="#64748B")
            else:
                self.run(p._p, "Trang ", size=8.5, color="#64748B"); self.field(p._p, "PAGE", size=8.5, bold=True, color=col); self.run(p._p, " / ", size=8.5, color="#64748B"); self.field(p._p, "NUMPAGES", "150", size=8.5, color="#64748B")
            if right:
                b = el("w:pBdr"); b.append(el("w:bottom", val="single", sz=4, space=3, color="CBD5E1")); p._p.get_or_add_pPr().append(b); order(p._p.pPr, P_ORDER)
        return s

    def b_toc(self, box, n, avail):
        self.tocp = self.par(box, "Normal")

    def fill_toc(self):
        """Mục lục thật của Word (TOC \\o 1-2), điền sẵn mục và số trang để mở ra là thấy."""
        at = self.tocp._p
        n = len(self.toc)
        for i, (lv, name, m, th) in enumerate(self.toc):
            p = self.d.add_paragraph(style=f"TOC {lv}"); q = p._p; q.getparent().remove(q); at.addprevious(q)
            p.paragraph_format.tab_stops.add_tab_stop(Mm(W), 2, 1)
            if i == 0:
                for k in ("begin", None, "separate"):
                    r = el("w:r")
                    if k: r.append(el("w:fldChar", fldCharType=k))
                    else:
                        x = OxmlElement("w:instrText"); x.set("{http://www.w3.org/XML/1998/namespace}space", "preserve"); x.text = ' TOC \\o "1-2" \\h \\z \\u '; r.append(x)
                    q.append(r)
            h = el("w:hyperlink", anchor=m, history=1); self.run(h, name, color=TH[th][0] if lv == 1 else None, bold=lv == 1)
            r = el("w:r"); r.append(el("w:tab")); h.append(r); self.field(h, f"PAGEREF {m} \\h", str(self.pages.get(m, 1))); q.append(h)
            if i == n - 1:
                r = el("w:r"); r.append(el("w:fldChar", fldCharType="end")); q.append(r)
        at.getparent().remove(at)

    def b_part(self, box, n, avail):
        th = n.get("data-th"); self.section(th); self.th = th
        col, bg, _ = TH[th]
        p = self.par(box, "Heading 1", fill=col, bar=col, left=4)
        p.paragraph_format.space_after = Pt(0); p.paragraph_format.space_before = Pt(0)
        for b in p._p.pPr.find(qn("w:pBdr")): b.set(qn("w:space"), "24" if b.tag in (qn("w:top"),) else "8")
        self.run(p._p, f"Phần {n.get('data-n')}: {n.get('data-title')}", color="#FFFFFF"); self.entry(p, 1, f"Phần {n.get('data-n')}: {n.get('data-title')}")
        q = self.par(box, "Lead", fill=col, bar=col, left=4); self.run(q._p, n.get("data-sub"), color="#FFFFFF", size=12); q.paragraph_format.space_after = Pt(26)
        for b in q._p.pPr.find(qn("w:pBdr")): b.set(qn("w:space"), "24" if b.tag == qn("w:bottom") else "8")
        t = self.table(box, len(n), [18, W - 18], None)
        for r, x in zip(t.rows, n):
            a, b = r.cells
            self.run(a.paragraphs[0]._p, x.get("data-a"), bold=True, color=col, size=11)
            self.run(b.paragraphs[0]._p, x.get("data-b"), bold=True, size=11.5); q = b.add_paragraph(style="Cell"); self.run(q._p, x.get("data-d"), color="#64748B", size=10); q.paragraph_format.space_after = Pt(11)
        self.fresh = False

    def b_trang(self, box, n, avail):
        a3 = n.get("data-paper") == "a3"
        self.section("back", "a3" if a3 else "a4"); self.fresh = True
        self.th, self.code = "back", n.get("data-code"); c, bg, _ = TH["back"]
        p = self.par(box, "Heading 2", keep=True); p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(6)
        self.run(p._p, self.code + "  ", color=c); self.run(p._p, n.get("data-title")); self.entry(p, 2, f"{self.code}  {n.get('data-title')}")
        p = self.par(box, "Normal"); p.paragraph_format.space_after = Pt(2)
        self.put(p, (n.get("data-call"), 380.0 if a3 else 250.0), n.get("data-title"), hmax=212 if a3 else 138)
        if "".join(n.itertext()).strip():
            p = self.par(box, "Small", align=WD_ALIGN_PARAGRAPH.CENTER); self.inline(p._p, n, size=9)

    # --- cả tài liệu
    def build(self, body):
        self.fresh = True
        ms = list(body.iter("math"))
        for i, m in enumerate(ms): m.set("data-i", str(i))
        self.om = {str(i): x for i, x in enumerate(self.om_list)}
        seen_back = False
        for n in body:
            if n.get("data-k") == "lesson" and n.get("data-th") == "back" and not seen_back:
                seen_back = True; self.section("back"); self.th = "back"
                col = TH["back"][0]; p = self.par(self.d, "Heading 1", fill=col, bar=col, left=4, keep=True); self.run(p._p, "Phụ lục", color="#FFFFFF"); self.entry(p, 1, "Phụ lục"); self.fresh = True
            box = html.Element("div"); box.append(deepcopy(n)); box[-1].tail = None
            if isinstance(n.tag, str) and (n.get("data-k") or n.tag in ("p", "ul", "ol", "math")):
                self.flow(self.d, box, W)
        self.fill_toc()


def pagenums(path, book):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["soffice", "--headless", f"-env:UserInstallation=file://{d}/p", "--convert-to", "pdf", "--outdir", d, str(path)], check=True, capture_output=True)
        txt = subprocess.run(["pdftotext", "-layout", str(next(Path(d).glob("*.pdf"))), "-"], check=True, capture_output=True, text=True).stdout.split("\f")
    norm = [re.sub(r"\s+", " ", t) for t in txt]
    out, at = {}, next(i for i, t in enumerate(norm) if "Phần 00: Thông tin chung" in t and "Tám chặng từ mở KiCad" in t)
    for lv, name, m, _ in book.toc:
        key = re.sub(r"\s+", " ", name)
        if m == "_Toc9000":
            out[m] = 2; continue
        j = next((i for i in range(at, len(norm)) if key in norm[i]), None)
        if j is None: print("không thấy trang của", key); continue
        out[m] = j + 1; at = j + (1 if name.startswith("Phần ") else 0)  # trang bìa của phần cũng liệt kê tên bài
    return out, len(txt) - 1


if __name__ == "__main__":
    body = source()
    om = omml(list(body.iter("math")))

    def make(pics, pages):
        b = Book(pics, pages); b.om_list = om; b.build(body); return b
    b = make({}, {})
    pics = draw(b.want)
    b = make(pics, {})
    with tempfile.TemporaryDirectory() as d:
        b.d.save(d + "/a.docx"); pages, n = pagenums(d + "/a.docx", b)
    b = make(pics, pages)
    b.d.save(OUT)
    print(OUT, OUT.stat().st_size // 1024, "KiB,", n, "trang,", len(pics), "hình vẽ")
