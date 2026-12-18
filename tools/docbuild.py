"""Shared helpers for the project document builds (Markdown tables -> HTML -> PDF).

Used by <project>/scripts/build_*.py. PDF printing uses Node.js + the `playwright`
package with Chromium (A4 landscape). Fonts: DejaVu Sans (Vietnamese glyphs).
"""
from __future__ import annotations

import html
import re
import subprocess
import tempfile
from pathlib import Path


# ----------------------------------------------------------------- markdown
def inline(md: str) -> str:
    s = html.escape(md.strip(), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    return s


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table_after(md: str, heading: str, nth: int = 0) -> tuple[list[str], list[list[str]]]:
    """(header, rows) of the nth Markdown table after the line that starts with `heading`."""
    lines = md.splitlines()
    try:
        start = next(i for i, ln in enumerate(lines) if ln.startswith(heading))
    except StopIteration:
        raise SystemExit(f"heading not found: {heading!r}") from None
    tables, cur = [], []
    for ln in lines[start + 1:]:
        if ln.startswith("#") and not cur and ln.count("#") <= heading.count("#"):
            break
        if ln.startswith("|"):
            cur.append(ln)
        elif cur:
            tables.append(cur)
            cur = []
            if len(tables) > nth:
                break
    if cur:
        tables.append(cur)
    t = tables[nth]
    return split_row(t[0]), [split_row(r) for r in t[2:]]


def html_table(header, rows, cls="", keep=None, widths=None) -> str:
    cols = list(range(len(header))) if keep is None else [header.index(k) for k in keep]
    out = [f'<table class="{cls}"><thead><tr>']
    for j, c in enumerate(cols):
        w = f' style="width:{widths[j]}"' if widths else ""
        out.append(f"<th{w}>{inline(header[c])}</th>")
    out.append("</tr></thead><tbody>")
    for r in rows:
        out.append("<tr>" + "".join(f"<td>{inline(r[c])}</td>" for c in cols) + "</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def spec_rows(spec: str, ids: list[str]) -> tuple[list[str], list[list[str]]]:
    """Header + rows (by REQ ID) from the standard requirement tables of a spec."""
    header, found = None, {}
    for line in spec.splitlines():
        if line.startswith("| ID | Thông số"):
            header = split_row(line)
        m = re.match(r"\| (REQ-[A-Z]+-\d+) \|", line)
        if m and m.group(1) in ids:
            found[m.group(1)] = split_row(line)
    missing = [i for i in ids if i not in found]
    if missing:
        raise SystemExit(f"IDs not found in spec: {missing}")
    return header, [found[i] for i in ids]


def svg_inline(svg_text: str) -> str:
    """SVG element without fixed width/height so CSS can size it."""
    body = svg_text[svg_text.index("<svg"):]
    return re.sub(r'width="[^"]+" height="[^"]+"', "", body, count=1)


# ----------------------------------------------------------------- styles
REPORT_CSS = """
@page { size: A4 landscape; margin: 12mm 12mm 14mm 12mm; }
body { font-family: "DejaVu Sans", sans-serif; font-size: 8.6pt; color: #172e36; line-height: 1.32; }
h1 { font-size: 17pt; margin: 0 0 2mm 0; }
h2 { font-size: 12pt; margin: 4mm 0 1.5mm 0; border-bottom: 1.2pt solid #28635f; padding-bottom: 0.8mm; color: #172e36; }
h3 { font-size: 9.6pt; margin: 2.5mm 0 1mm 0; color: #28635f; }
p, li { margin: 0.8mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; }
tr { page-break-inside: avoid; }
th, td { border: 0.5pt solid #c8d3d4; padding: 0.9mm 1.4mm; vertical-align: top; text-align: left; }
th { background: #e8f1f0; font-weight: bold; }
td:first-child { white-space: nowrap; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 7.8pt; background: #f2f5f5; padding: 0 1px; }
.meta td { border: none; padding: 0.4mm 2mm 0.4mm 0; }
.badge { display: inline-block; background: #fff4e6; border: 0.6pt solid #c2730c; padding: 0.6mm 2mm; border-radius: 2mm; font-weight: bold; }
.small { font-size: 7.6pt; color: #3e545b; }
.cols { display: flex; gap: 6mm; } .cols > div { flex: 1; }
.fig { text-align: center; margin: 1mm 0; } .fig img { width: 78%; }
.caption { font-size: 7.6pt; color: #3e545b; text-align: center; margin-top: 0.5mm; }
.pb { page-break-before: always; }
.sheet { page-break-before: always; page-break-after: always; height: 180mm; display: flex; align-items: center; justify-content: center; }
.sheet svg { width: 100%; height: 100%; }
"""


# ----------------------------------------------------------------- printing
_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const [src, out, footer] = process.argv.slice(1);
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file://' + src, { waitUntil: 'load' });
  const opt = { path: out, format: 'A4', landscape: true, printBackground: true };
  if (footer) {
    Object.assign(opt, { displayHeaderFooter: true, headerTemplate: '<div></div>',
      footerTemplate: '<div style="font-size:7px;width:100%;text-align:center;color:#666;font-family:DejaVu Sans">'
        + footer + ' — trang <span class="pageNumber"></span>/<span class="totalPages"></span></div>',
      margin: { top: '12mm', bottom: '14mm', left: '12mm', right: '12mm' } });
  } else {
    Object.assign(opt, { margin: { top: '0', bottom: '0', left: '0', right: '0' } });
  }
  await p.pdf(opt);
  await b.close();
})();
"""


def print_pdf(html_doc: str, out_pdf: Path, footer: str | None = None) -> None:
    tmp = Path(tempfile.mkdtemp()) / "doc.html"
    tmp.write_text(html_doc, encoding="utf-8")
    subprocess.run(["node", "-e", _JS, str(tmp), str(out_pdf), footer or ""], check=True)


def svg_to_pdf(svg_text: str, out_pdf: Path) -> None:
    """One A4-landscape page, no margins: the SVG sheet already carries its frame."""
    doc = (
        '<!DOCTYPE html><html><head><meta charset="utf-8"><style>'
        "@page{size:A4 landscape;margin:0}html,body{margin:0}svg{display:block;width:297mm;height:209.5mm}"
        f"</style></head><body>{svg_inline(svg_text)}</body></html>"
    )
    print_pdf(doc, out_pdf)
