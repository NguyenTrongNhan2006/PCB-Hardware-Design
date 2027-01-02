// Cùng tên hàm với style.typ, nhưng xuất HTML có đánh dấu để scripts/build_docx.py dựng bản Word.
// Không dùng trực tiếp: build_docx.py thay "style.typ" bằng file này khi biên dịch.
#import "style.typ": ink, muted, hair, themes, credits, ref-keys, ghianh
#let e(k, body, ..a) = html.elem("div", attrs: ("data-k": k, ..a.named()), body)
#let s(k, body, ..a) = html.elem("span", attrs: ("data-k": k, ..a.named()), body)
#let hex(c) = if type(c) == color { c.to-hex() } else { "" }
#let report(body) = { set std.text(lang: "vi"); body }
#let inner(body) = body
#let text(..a) = { let n = a.named(); s("txt", a.pos().last(), data-c: hex(n.at("fill", default: none)), data-b: if n.at("weight", default: 400) in (400, "regular") { "" } else { "1" }) }
#let block(..a) = a.pos().last()
#let box(..a) = a.pos().last()
#let align(..a) = a.pos().last()
#let v(..a) = none
#let h(..a) = [ ]
#let pagebreak(..a) = none
#let pill(body, fill: rgb("#4338CA"), fg: white, size: 0pt) = s("pill", body, data-c: hex(fill))
#let vis(call, width, body: none) = s("vis", body, data-call: call, data-w: repr(width))
#let image(path, width: 100%, ..a) = vis("image(" + repr(path) + ", width: 100%)", width)
#let grid(columns: (), column-gutter: 0pt, ..a) = e("grid", a.pos().map(x => e("cell", x)).join(), data-cols: repr(columns))

#let cover() = e("cover", none)
#let modau(title, sub) = e("lesson", none, data-code: "", data-title: title, data-sub: sub, data-th: "front")
#let mucluc() = e("toc", none)
#let part(n, title, sub, th, items) = e("part", items.map(((a, b, d)) => e("item", none, data-a: a, data-b: b, data-d: d)).join(), data-n: n, data-title: title, data-sub: sub, data-th: th)
#let lesson(code, title, sub, th: "p1", brk: true) = e("lesson", none, data-code: code, data-title: title, data-sub: sub, data-th: th)
#let sec(n, title, sub: none) = e("sec", [#title], data-n: str(n), data-sub: if sub == none { "" } else { sub })
#let muc(title) = e("muc", [#title])
#let rail(body) = e("rail", body)
#let hop(label, body, c, bg) = e("hop", body, data-label: label, data-c: hex(c), data-bg: hex(bg))
#let canhbao(body, label: "Cảnh báo") = hop(label, body, rgb("#B91C1C"), rgb("#FEF1F0"))
#let hieusau(body, label: "Hiểu sâu hơn") = hop(label, body, rgb("#6D28D9"), rgb("#F6F2FF"))
#let nho(body, label: "Cần nhớ") = hop(label, body, rgb("#B45309"), rgb("#FFF8EA"))
#let cap(body) = e("cap", body)
#let fig(call, caption, width) = e("fig", vis(call, width) + cap(caption))
#let hinh(name, caption, width: 100%) = fig("image(\"figs/" + name + ".svg\", width: 100%)", caption, width)
#let hinh3d(file, caption, width: 100%) = fig("image(\"pcb/" + file + "\", width: 100%)", caption, width)
#let sch-call(file, x0, y0, x1, y1, marks, hide, frame) = "sch(" + (file, x0, y0, x1, y1).map(repr).join(", ") + ", marks: " + repr(marks) + ", hide: " + repr(hide) + ", frame: " + repr(frame) + ")"
#let sch(file, x0, y0, x1, y1, marks: (), hide: (), width: 100%, frame: true) = vis(sch-call(file, x0, y0, x1, y1, marks, hide, frame), width)
#let cat(file, x0, y0, x1, y1, caption, marks: (), hide: (), width: 100%) = fig(sch-call(file, x0, y0, x1, y1, marks, hide, true), caption, width)
#let num(n) = s("num", str(n))
#let chu(..items, cols: 2) = e("chu", items.pos().map(x => e("item", x)).join(), data-n: str(cols))
#let y4(ve: none, cach: none, chay: none, so: none) = e("y4", (("Vẽ gì", ve, "#1D4ED8", "#EFF4FF"), ("Cách vẽ", cach, "#6D28D9", "#F6F2FF"), ("Hoạt động", chay, "#0F766E", "#EAF8F4"), ("Con số", so, "#C2410C", "#FFF4EA")).filter(r => r.at(1) != none).map(r => e("item", r.at(1), data-label: r.at(0), data-c: r.at(2), data-bg: r.at(3))).join())
#let doi(t1, b1, t2, b2) = e("doi", e("item", b1, data-c: "#1D4ED8", data-bg: "#F3F7FF") + e("head", [#t1]) + e("item", b2, data-c: "#C2410C", data-bg: "#FFF8F2") + e("head", [#t2]))
#let buoc(..items) = e("buoc", items.pos().map(x => e("item", x)).join())
#let soat(..items) = e("soat", items.pos().map(x => e("item", x)).join())
#let anhs(h, columns, ..items) = e("anhs", items.pos().map(((f, body)) => e("item", body + [ ] + s("txt", ghianh(f), data-c: "#64748B", data-b: ""), data-src: f)).join(), data-h: repr(h), data-cols: repr(columns))
#let tt(xong, chua) = e("tt", e("item", xong, data-label: "ĐÃ LÀM", data-c: "#15803D", data-bg: "#F0FAF3") + e("item", chua, data-label: "CHƯA LÀM", data-c: "#B91C1C", data-bg: "#FEF3F2"))
#let xem(id, ten, kenh) = [#s("txt", [►], data-c: "#DC2626", data-b: "") #link(if id.starts-with("http") { id } else if id.starts-with("PL") { "https://www.youtube.com/playlist?list=" + id } else { "https://www.youtube.com/watch?v=" + id }, [*#ten*]) \ #s("txt", kenh, data-c: "#64748B", data-b: "")]
#let bang(columns, header, ..cells, size: 0pt, iy: 0pt) = e("bang", header.map(x => e("th", [#x])).join() + cells.pos().map(x => e("td", [#x])).join(), data-cols: repr(columns))
#let c(key, p: none) = { let i = ref-keys.position(k => k == key) + 1; s("ref", "[" + str(i) + if p != none { ", " + p } + "]", data-key: key) }
#let nguon(key, title, by, where, url, note: none) = e("nguon", [*#title*, #by. #s("txt", where, data-c: "#64748B", data-b: "") #if note != none { s("txt", note, data-c: "#B45309", data-b: "") } \ #link(url)], data-key: key, data-n: str(ref-keys.position(k => k == key) + 1))
#let trang(code, name, paper, call, note) = e("trang", note, data-code: code, data-title: name, data-paper: paper, data-call: call)
#let full(code, file, w, h, paper, width, name) = trang(code, name, paper, "sch(" + (file, ..w, ..h).map(repr).join(", ") + ")", none)
#let lop(code, fig, name, note) = trang(code, name, "a4", "image(\"figs/" + fig + ".svg\", width: 100%)", note)
