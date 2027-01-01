// Kiểu trình bày của báo cáo: bìa gradient, thanh mục, hộp nhấn, hình cắt từ schematic.
#let ink = rgb("#1F2937")
#let muted = rgb("#64748B")
#let hair = rgb("#CBD5E1")
#let themes = (
  front: (c: rgb("#4338CA"), b: rgb("#8B5CF6"), bg: rgb("#F5F4FF"), name: "Mở đầu"),
  p1: (c: rgb("#4338CA"), b: rgb("#8B5CF6"), bg: rgb("#F0EFFF"), name: "Phần 01: Ý tưởng và cơ sở lý thuyết"),
  p2: (c: rgb("#0F766E"), b: rgb("#10B981"), bg: rgb("#E9F8F4"), name: "Phần 02: Thiết kế schematic"),
  back: (c: rgb("#334155"), b: rgb("#64748B"), bg: rgb("#F1F5F9"), name: "Phụ lục"),
)
#let theme = state("theme", "front")
#let doc-title = "Board điều khiển động cơ DC"
#let les-counter = counter("lesson-fig")
#let les-code = state("les-code", "00")

#let pill(body, fill: rgb("#4338CA"), fg: white, size: 7.5pt) = box(fill: fill, radius: 3pt, inset: (x: 5pt, y: 2.6pt), baseline: 2.4pt, text(size: size, weight: 700, fill: fg, body))

// --- khung trang
#let current-lesson() = {
  let pg = here().page()
  let l = query(<les>).filter(m => m.location().page() <= pg)
  if l.len() > 0 { l.last().value } else { (theme: "front", title: "") }
}
#let report(body) = {
  set document(title: "Board điều khiển động cơ DC, phần 1 và 2", author: "Nguyễn Trọng Nhân")
  set text(font: "Inter", size: 9.6pt, lang: "vi", fill: ink, hyphenate: false)
  set par(leading: .68em, spacing: .82em, justify: false)
  show raw: set text(font: "DejaVu Sans Mono", size: 8.4pt)
  show raw.where(block: false): it => box(fill: rgb("#EEF2F7"), radius: 2pt, inset: (x: 2.4pt), outset: (y: 2pt), it)
  show math.equation: set text(size: 10.5pt)
  set list(marker: text(fill: rgb("#8B5CF6"))[•], indent: 3pt, body-indent: 6pt, spacing: .68em)
  set enum(indent: 3pt, body-indent: 6pt, spacing: .68em)
  show link: set text(fill: rgb("#1D4ED8"))
  body
}
#let inner(body) = {
  set page(
    paper: "a4", margin: (x: 20mm, top: 25mm, bottom: 21mm),
    background: context { let t = themes.at(current-lesson().theme); place(top, rect(width: 100%, height: 2.6mm, fill: gradient.linear(t.c, t.b))) },
    header: context {
      let l = current-lesson(); let t = themes.at(l.theme)
      set text(size: 7.6pt)
      grid(columns: (1fr, auto), text(fill: t.c, weight: 700, t.name), text(fill: muted, l.title)); v(-5pt); line(length: 100%, stroke: .5pt + hair)
    },
    footer: context {
      set text(size: 7.6pt, fill: muted)
      grid(columns: (1fr, auto), [#doc-title, phần 1 và 2], [Trang #text(weight: 700, fill: themes.at(current-lesson().theme).c, counter(page).display()) / #counter(page).final().first()])
    },
  )
  body
}

// --- mốc
#let lesson(code, title, sub, th: "p1", brk: true) = {
  if brk { pagebreak(weak: true) }
  let t = themes.at(th)
  theme.update(th); les-code.update(code); les-counter.update(0)
  [#metadata((theme: th, title: code + "  " + title, code: code, name: title, sub: sub)) <les>]
  block(width: 100%, fill: gradient.linear(t.bg, white), stroke: (left: 3.2pt + t.c), radius: (right: 6pt), inset: (x: 13pt, y: 11pt), below: 13pt)[
    #pill(if th == "back" { "PHỤ LỤC " } else { "BÀI " } + code, fill: t.c) \ #v(1pt)
    #text(size: 17pt, weight: 800, title) \ #v(-1pt) #text(size: 10pt, fill: t.c, sub)]
}
#let sec(n, title, sub: none) = context {
  let t = themes.at(theme.get())
  block(width: 100%, above: 15pt, below: 9pt, sticky: true, breakable: false, grid(columns: (if str(n).len() > 2 { 27pt } else { 19pt }, 1fr),
    box(width: 100%, height: 19pt, fill: t.c, radius: (left: 3pt), align(center + horizon, text(fill: white, weight: 800, size: 10.5pt, str(n)))),
    box(width: 100%, height: 19pt, fill: gradient.linear(t.bg, white), inset: (x: 8pt), align(horizon)[#text(weight: 700, size: 11.5pt, title)#if sub != none { h(7pt); text(fill: muted, size: 8.8pt, sub) }])))
}
#let muc(title) = context {
  let t = themes.at(theme.get())
  block(above: 12pt, below: 7pt, sticky: true)[#box(width: 2.6pt, height: 8.5pt, fill: t.b, radius: 1pt, baseline: 1pt)#h(6pt)#text(weight: 700, size: 10.3pt, title)]
}
#let rail(body) = context { let t = themes.at(theme.get()); block(width: 100%, stroke: (left: 1.6pt + t.b.lighten(35%)), inset: (left: 9pt, y: 1.5pt), body) }

// --- hộp nhấn
#let hop(label, body, c, bg) = block(width: 100%, breakable: false, fill: bg, stroke: (left: 3pt + c), radius: 4pt, inset: (x: 11pt, y: 9pt), above: 11pt, below: 11pt)[#text(size: 7.8pt, weight: 800, fill: c, upper(label)) \ #v(-1pt) #body]
#let canhbao(body, label: "Cảnh báo") = hop(label, body, rgb("#B91C1C"), rgb("#FEF1F0"))
#let hieusau(body, label: "Hiểu sâu hơn") = hop(label, body, rgb("#6D28D9"), rgb("#F6F2FF"))
#let nho(body, label: "Cần nhớ") = hop(label, body, rgb("#B45309"), rgb("#FFF8EA"))

// --- hình
#let cap(body) = context {
  les-counter.step()
  let t = themes.at(theme.get())
  block(width: 100%, above: 5pt, below: 11pt, fill: t.bg, radius: 3pt, inset: (x: 7pt, y: 4.5pt), text(size: 8pt)[#text(weight: 700, fill: t.c)[Hình #les-code.get()-#context les-counter.display()]#h(5pt)#text(fill: rgb("#475569"), body)])
}
#let hinh(name, caption, width: 100%) = block(breakable: false, width: 100%, above: 9pt, below: 12pt)[#align(center, image("figs/" + name + ".svg", width: width)) #cap(caption)]

// Cắt một vùng của sheet KiCad. Tọa độ tính bằng mm trên sheet; marks = ((x, y, "1"), ...)
#let sheets = (root: (419.98, 297.0), gate_driver: (297.0, 210.0), h_bridge: (297.0, 210.0), mcu_io: (297.0, 210.0))
#let sch(file, x0, y0, x1, y1, marks: (), hide: (), width: 100%, frame: true) = layout(size => {
  let w = if type(width) == ratio { size.width * width } else { width }
  let pad = if frame { 4pt } else { 0pt }
  let k = (w - 2 * pad) / (x1 - x0)
  align(center, box(width: w, fill: white, stroke: if frame { .7pt + hair } else { none }, radius: 5pt, inset: pad,
    box(width: k * (x1 - x0), height: k * (y1 - y0), clip: true, {
      place(top + left, dx: -x0 * k, dy: -y0 * k, image("sch/" + file + ".svg", width: sheets.at(file).at(0) * k, height: sheets.at(file).at(1) * k))
      // che phần chữ bị cắt dở ở mép vùng
      for (a, b, c, d) in hide { place(top + left, dx: (a - x0) * k, dy: (b - y0) * k, rect(width: (c - a) * k, height: (d - b) * k, fill: white)) }
      for (x, y, n) in marks {
        place(top + left, dx: (x - x0) * k - 6.5pt, dy: (y - y0) * k - 6.5pt, circle(radius: 6.5pt, fill: rgb("#EA580C"), stroke: 1pt + white, inset: 0pt, align(center + horizon, text(size: 7.6pt, weight: 800, fill: white, n))))
      }
    })))
})
#let cat(file, x0, y0, x1, y1, caption, marks: (), hide: (), width: 100%) = block(breakable: false, width: 100%, above: 9pt, below: 10pt)[#sch(file, x0, y0, x1, y1, marks: marks, hide: hide, width: width) #cap(caption)]
#let num(n) = box(circle(radius: 5.6pt, fill: rgb("#EA580C"), inset: 0pt, align(center + horizon, text(size: 7pt, weight: 800, fill: white, str(n)))), baseline: 2.6pt)
#let chu(..items, cols: 2) = block(above: 10pt, below: 12pt, breakable: false, grid(columns: (1fr,) * cols, column-gutter: 14pt, row-gutter: 7pt,
  ..items.pos().enumerate().map(((i, s)) => grid(columns: (16pt, 1fr), num(i + 1), text(size: 9pt, s)))))

// Bốn ý cho mỗi khối schematic
#let y4(ve: none, cach: none, chay: none, so: none) = {
  let row(l, b, c, bg) = if b == none { () } else { (table.cell(fill: bg, align: horizon, text(size: 8pt, weight: 800, fill: c, l)), b) }
  block(above: 4pt, below: 11pt, breakable: false, table(columns: (62pt, 1fr), inset: (x: 8pt, y: 6.5pt), stroke: (x, y) => (top: if y > 0 { .5pt + hair }, rest: none),
    ..row("Vẽ gì", ve, rgb("#1D4ED8"), rgb("#EFF4FF")), ..row("Cách vẽ", cach, rgb("#6D28D9"), rgb("#F6F2FF")), ..row("Hoạt động", chay, rgb("#0F766E"), rgb("#EAF8F4")), ..row("Con số", so, rgb("#C2410C"), rgb("#FFF4EA"))))
}

// --- bảng
#let bang(columns, header, ..cells, size: 8.5pt) = context {
  let t = themes.at(theme.get())
  block(above: 9pt, below: 11pt, {
    set text(size: size); set par(leading: .55em)
    table(columns: columns, inset: (x: 6pt, y: 5.2pt), align: horizon + left, stroke: .5pt + hair,
      fill: (x, y) => if y == 0 { t.c } else if calc.even(y) { t.bg } else { white },
      table.header(..header.map(h => text(fill: white, weight: 700, h))), ..cells)
  })
}

// --- nguồn
#let refs = state("refs", ())
#let ref-keys = ("drv", "irs", "ir2110", "lmd", "slua", "slva714", "af66", "aft0", "lm747", "idio", "lmr", "buck", "tlv", "ucc", "csd18", "csd19", "ap", "lvc", "aaem", "stm", "mca", "smbj", "tama", "phx", "srn", "mot")
#let c(key, p: none) = { let i = ref-keys.position(k => k == key) + 1; link(label("ref-" + key), text(size: .88em, fill: rgb("#4338CA"))[[#i#if p != none [, #p]]]) }
#let nguon(key, title, by, where, url, note: none) = {
  let i = ref-keys.position(k => k == key) + 1
  block(below: 7.5pt, breakable: false, grid(columns: (24pt, 1fr), text(weight: 700, fill: rgb("#334155"), size: 8.6pt)[[#i]#label("ref-" + key)],
    text(size: 8.6pt)[*#title*, #by. #text(fill: muted, where)#if note != none [ #text(fill: rgb("#B45309"), note)] \ #text(size: 7.8pt, link(url))]))
}

// --- bìa và trang phần
#let card(n, title, kw, c1, c2, w, dim: false) = align(right, box(width: w, height: 17.5mm, radius: 4pt, stroke: .9pt + c2, fill: white, clip: true, grid(columns: (17.5mm, 1fr), rows: 17.5mm,
  rect(width: 100%, height: 100%, fill: gradient.linear(c1, c2, angle: 35deg), align(center + horizon, text(fill: white, weight: 800, size: 14pt, n))),
  align(horizon, pad(x: 11pt, grid(columns: (auto, 1fr), column-gutter: 8pt, align(left, text(fill: c1, weight: 700, size: 11.4pt, title)), align(right + horizon, text(size: 8pt, fill: muted, kw))))))))
#let cover() = page(margin: 0pt, paper: "a4", header: none, footer: none)[
  #place(top, rect(width: 100%, height: 150mm, fill: gradient.linear(rgb("#1E1B4B"), rgb("#312E81"), rgb("#2E4A7F"), rgb("#0F766E"), angle: 28deg)))
  #place(top + right, dy: 14mm, { for i in range(16) { place(top + right, dy: i * 8mm, line(length: 92mm, stroke: .35pt + rgb("#FFFFFF2A"))) }; for i in range(12) { place(top + right, dx: -i * 8mm, line(start: (0mm, 0mm), end: (0mm, 120mm), stroke: .35pt + rgb("#FFFFFF2A"))) } })
  #place(top + left, dx: 22mm, dy: 26mm, box(fill: rgb("#FFFFFF2E"), radius: 3pt, inset: (x: 8pt, y: 5pt), text(fill: white, weight: 600, size: 8.6pt)[Đồ án PCB với KiCad 10  |  Phần 1 và Phần 2]))
  #place(top + left, dx: 22mm, dy: 43mm, box(width: 165mm)[#set par(leading: .42em); #text(fill: white, weight: 800, size: 38pt)[Board điều khiển \ động cơ DC]])
  #place(top + left, dx: 22mm, dy: 84mm, text(fill: white, weight: 700, size: 13.5pt)[Từ ý tưởng, lý thuyết đến schematic])
  #place(top + left, dx: 22mm, dy: 92mm, text(fill: rgb("#DDE3F5"), size: 9.8pt)[Cầu H 24 V, driver DRV8701E, hãm tái sinh, MCU STM32F407VET6])
  #place(top + left, dx: 0mm, dy: 131mm, pad(x: 22mm, box(width: 166mm, stack(spacing: 4.6mm,
    card("04", "Vẽ PCB", "để sau", rgb("#1D4ED8"), rgb("#0891B2"), 127mm), card("03", "BOM và footprint", "để sau", rgb("#C2410C"), rgb("#F59E0B"), 140mm),
    card("02", "Thiết kế schematic", "4 sheet, 8 khung, 88 linh kiện", rgb("#0F766E"), rgb("#10B981"), 153mm), card("01", "Ý tưởng và cơ sở lý thuyết", "phương án, MOSFET, cầu H, block diagram", rgb("#4338CA"), rgb("#8B5CF6"), 166mm)))))
  #place(bottom + left, dx: 22mm, dy: -20mm, text(size: 8.8pt, fill: muted)[Nguyễn Trọng Nhân  |  01/01/2027  |  Bản 1.0 \ Schematic theo commit `b7a9a39`. Mọi số liệu là tính toán hoặc trích datasheet, chưa mô phỏng, chưa đo.])
]
#let part(n, title, sub, th, items) = {
  let t = themes.at(th)
  page(margin: 0pt, paper: "a4", header: none, footer: none, background: none)[
    #metadata((theme: th, title: sub, code: n, name: title, sub: none)) <part>
    #place(top, rect(width: 100%, height: 104mm, fill: gradient.linear(t.c, t.b, angle: 30deg)))
    #place(top + left, dx: 22mm, dy: 37mm, box(width: 160mm)[#text(fill: white, size: 11.5pt, weight: 600)[Phần #n] \ #v(2pt) #text(fill: white, size: 27pt, weight: 800, title) \ #v(3pt) #text(fill: rgb("#FFFFFFD8"), size: 11.5pt, sub)])
    #place(top + left, dx: 22mm, dy: 118mm, box(width: 166mm, grid(columns: (21mm, 1fr), row-gutter: 13pt, ..items.map(((a, b, d)) => (pill(a, fill: t.bg, fg: t.c, size: 8.6pt), [#text(weight: 700, size: 10.6pt, b) \ #text(size: 8.8pt, fill: muted, d)])).flatten())))
  ]
}
