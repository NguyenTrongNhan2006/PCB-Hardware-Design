#import "style.typ": *
#show: report
#cover()
#show: inner

// =====================================================================  MỞ ĐẦU
#[#metadata((theme: "front", title: "Giới thiệu tài liệu", code: "", name: "Giới thiệu", sub: "")) <les>]
#block(width: 100%, fill: gradient.linear(themes.front.bg, white), stroke: (left: 3.2pt + themes.front.c), radius: (right: 6pt), inset: (x: 13pt, y: 11pt), below: 13pt)[#text(size: 17pt, weight: 800)[Giới thiệu tài liệu] \ #v(-1pt) #text(size: 10pt, fill: themes.front.c)[Đọc trang này trước khi vào bài]]

#rail[
Dự án vẽ một board nhận nguồn 24 V và điều khiển một động cơ DC chổi than: quay hai chiều, đổi tốc độ, hãm và đo dòng. Bộ não là một board STM32F407VET6 cắm rời.

Tài liệu đi từ câu hỏi "vì sao chọn mạch này" đến "từng khối trong schematic làm gì". Đọc xong, bạn có thể lập BOM và vẽ PCB mà hiểu mỗi linh kiện nằm đó để làm gì.
]

#sec(1, "Dự án có bốn phần")
#bang((auto, 1fr, auto, auto), ("Phần", "Nội dung", "Trạng thái", "Trong tài liệu"),
  [*01*], [Chốt phương án, cơ sở lý thuyết, block diagram], [Xong], [Có],
  [*02*], [Schematic: sheet gốc A3 và ba sheet A4], [Xong, ERC 0 lỗi], [Có],
  [*03*], [BOM và footprint], [Đang làm], [Để sau],
  [*04*], [Vẽ PCB], [Chưa bắt đầu], [Để sau])

#sec(2, "Cách đọc")
- Mỗi hình có một dòng chú thích ngay dưới. Hình cắt từ schematic có #num(1) #num(2) #num(3) chỉ đúng linh kiện được giải thích.
- Trong hình vẽ, #text(fill: rgb("#DC2626"), weight: 700)[đỏ] là nguồn và dòng lớn, #text(fill: rgb("#2563EB"), weight: 700)[xanh dương] là lệnh điều khiển, #text(fill: rgb("#15803D"), weight: 700)[xanh lá] là tín hiệu đo, #text(fill: rgb("#EA580C"), weight: 700)[cam] là đường dòng điện chạy.
- Số trong ngoặc vuông như #c("drv", p: "tr. 14") là nguồn, tra ở cuối tài liệu. Bấm vào để nhảy tới nguồn.

#canhbao(label: "Giới hạn của tài liệu")[Mọi con số đều trích từ datasheet hoặc tự tính. *Chưa có gì được mô phỏng hay đo trên board thật.* Thông số motor lấy từ catalog đọc gián tiếp, và chưa biết motor trong lab thuộc loại cuộn dây nào.]

#sec(3, "Mục lục")
#context {
  let ls = query(<les>).filter(m => m.value.code != "")
  for (th, n) in (("p1", "Phần 01"), ("p2", "Phần 02"), ("back", "Phụ lục")) {
    let t = themes.at(th)
    block(above: 9pt, below: 5pt, text(weight: 800, fill: t.c, size: 9.6pt, t.name))
    for m in ls.filter(m => m.value.theme == th) {
      block(above: 4.4pt, below: 4.4pt, link(m.location(), text(fill: ink, size: 9.2pt, grid(columns: (36pt, auto, 1fr, auto), column-gutter: 4pt, text(fill: t.c, weight: 700, m.value.code), m.value.name, box(width: 100%, repeat(text(fill: hair)[ .])), str(m.location().page())))))
    }
  }
}

// =====================================================================  PHẦN 01
#part("01", "Ý tưởng và cơ sở lý thuyết", "Từ bài toán đến block diagram", "p1", (
  ("01.1", "Bài toán và cách chốt phương án", "Motor trong lab, các hướng được gợi ý, vì sao giữ DRV8701E"),
  ("01.2", "Linh kiện nền tảng", "R, L, C, diode, TVS, transistor, nạp gate, lái khóa phía trên"),
  ("01.3", "Động cơ DC và cầu H", "Mô-men, sức phản điện, PWM, bốn góc phần tư, dòng tái sinh"),
  ("01.4", "Đo và điều khiển", "Đo dòng, cắt dòng, encoder, hai vòng điều khiển"),
  ("01.5", "Block diagram", "Từ vấn đề đến khối, cây nguồn, máy trạng thái")))

// ---------------------------------------------------------------- 01.1
#lesson("01.1", "Bài toán và cách chốt phương án", "Cần làm gì, có những cách nào, vì sao chọn cách này", brk: false)
#sec(1, "Bài toán")
#grid(columns: (1fr, 39mm), column-gutter: 13pt,
  [
    #rail[
      Động cơ DC chổi than chỉ có hai dây. Đảo hai dây thì nó quay ngược, giảm điện áp thì nó quay chậm. Board cần làm hai việc này bằng điện tử, hàng nghìn lần mỗi giây, với dòng vài ampe.

      Khó hơn là lúc *hãm*: motor đang quay sẽ thành máy phát và đẩy dòng ngược về nguồn. Trên ô tô điện, dòng này được nạp lại vào pin. Trên board này, nó phải được kiểm soát để không làm cháy mạch.
    ]
    #muc("Motor có trong lab")
    #bang((auto, 1fr), ("Trên nhãn", "Ý nghĩa"),
      [`1982N53E6`], [Mã motor, hãng Tamagawa Seiki],
      [`60 W`], [Công suất định mức],
      [`1000 C/T`], [Encoder 1000 chu kỳ mỗi vòng quay],
      [`1999.10`], [Sản xuất tháng 10/1999])
  ],
  [#box(radius: 5pt, clip: true, image("motor.jpg", width: 100%)) #v(-3pt) #cap[Motor trong lab]])

#canhbao(label: "Còn thiếu một phép đo")[Nhãn không ghi điện áp. Catalog có hai loại cuộn dây #c("tama"): *25 V* (1,1 Ω, 3,9 A) và *75 V* (10,5 Ω, 1,4 A). Hãy đo điện trở giữa hai dây motor, xoay trục vài vị trí, lấy số nhỏ nhất. Gần 1 Ω là cuộn 25 V, gần 10 Ω là cuộn 75 V. Tài liệu này tính theo cuộn 25 V vì nó cho dòng lớn nhất.]

#sec(2, "Các hướng đã được gợi ý")
#rail[
  Người hướng dẫn gợi ý tìm hiểu *motor quadrants* (bốn góc phần tư): một driver điều khiển được motor ở cả bốn chế độ, rồi nghiên cứu bài toán dòng tái sinh trên ô tô.

  Có hai cách làm mạch. Một là dùng DRV8701, nhưng IC này không có chân cắm và dễ cháy nếu điều khiển sai. Hai là dùng IC nửa cầu như IR2184, IR2110 để lái bốn MOSFET; loại này cũng dễ chết nhưng rẻ và dễ thay hơn.
]
#hinh("options")[Hai cách lái bốn MOSFET của cầu H. Hình B vẽ với IR2184.]

#bang((74pt, 1fr, 1fr, 1fr), ("Tiêu chí", "DRV8701E", "2 × IR2184", "2 × IR2110"),
  [Vỏ], [VQFN-24, 4 × 4 mm], [PDIP-8 hoặc SOIC-8], [PDIP-14 hoặc SOIC-16],
  [Lệnh từ MCU], [PH (chiều), EN (PWM)], [IN và SD cho mỗi nửa cầu], [HIN và LIN cho mỗi nửa cầu],
  [Dead time], [Tự chèn, khoảng 380 ns], [Tự chèn, khoảng 400 ns], [Không có, MCU phải tạo],
  [Lái khóa trên], [Charge pump, giữ được duty 100 %], [Bootstrap], [Bootstrap],
  [Nguồn cho gate], [Tự tạo từ VM], [Thêm nguồn 10–20 V], [Thêm nguồn 10–20 V],
  [Đo dòng, cắt dòng], [Có sẵn], [Phải làm thêm], [Phải làm thêm],
  [Điện áp tối đa], [45 V (hỏng ở 47 V)], [600 V], [500 V],
  [Nguồn], [#c("drv", p: "tr. 5, 7, 14")], [#c("irs", p: "tr. 1, 3, 4")], [#c("ir2110", p: "tr. 1–5")])

#sec(3, "Phương án đã chốt: DRV8701E")
#rail[
  DRV8701E có sẵn bộ đo dòng và cắt dòng. Đây đúng là hai thứ cần để nghiên cứu dòng tái sinh. Với IC nửa cầu, bạn phải tự thiết kế thêm phần này.

  Cái giá là IC khó hàn và chỉ chịu được 47 V. Vì vậy schematic có thêm ba lớp giữ điện áp: mạch hãm, TVS và ideal diode.
]
#bang((1fr, 1.5fr), ("Rủi ro của DRV8701E", "Cách giảm"),
  [Vỏ không có chân ló ra, khó hàn tay], [Dùng footprint theo bản vẽ của TI, hàn bằng kem hàn và máy khò nhiệt; có 7 test point để đo],
  [Dễ cháy khi điều khiển sai], [Lần đầu cấp nguồn bằng bench có hạn dòng; R21 giữ IC ngủ khi MCU chưa chạy],
  [VM dâng cao khi hãm], [Mạch hãm bật ở 27,95 V; TVS D3 kẹp ở 45,4 V],
  [Dòng quá lớn], [IC tự cắt ở mức VREF, tối đa 8,1 A với R14 = 20 mΩ])

// ---------------------------------------------------------------- 01.2
#lesson("01.2", "Linh kiện nền tảng", "Hiểu vài linh kiện cơ bản là đọc được cả schematic")
#sec(1, "Điện trở, tụ điện, cuộn cảm")
#hinh("rlc")[Ba linh kiện thụ động. Giá trị ở hình trái là mạch đo VM của board.]
#rail[
  Tụ chống lại sự thay đổi của *điện áp*, cuộn cảm chống lại sự thay đổi của *dòng điện*. Motor chứa một cuộn cảm lớn, nên khi tắt khóa đột ngột, dòng motor vẫn phải tìm đường để chạy tiếp. Phần lớn rắc rối của cầu H đến từ điều này.
]

#sec(2, "Diode và TVS")
#hinh("diode")[Đặc tuyến của diode thường và của TVS D3. Đường cong vẽ minh họa; các mốc điện áp lấy từ #c("smbj").]
#rail[
  Diode cho dòng đi một chiều. Trong board, diode quan trọng nhất là *body diode*: mỗi MOSFET có sẵn một diode bên trong, nằm ngược chiều dòng chính #c("slua", p: "tr. 5"). Nó là đường thoát cho dòng motor khi MOSFET vừa tắt.
]

#sec(3, "Transistor: công tắc điều khiển bằng điện")
#hinh("mosfet")[BJT, MOSFET và cách kênh dẫn hình thành. Mặt cắt vẽ kiểu phẳng cho dễ hiểu; MOSFET công suất thật cho dòng đi theo chiều dọc.]
#rail[
  Board dùng MOSFET vì khi dẫn, nó như một điện trở rất nhỏ. Với CSD18540Q5B, R#sub[DS(on)] tối đa là 2,2 mΩ #c("csd18", p: "tr. 1"). Ở dòng 3,9 A, mỗi con chỉ nóng:
  $ P = I^2 dot R_"DS(on)" = 3.9^2 times 0.0022 approx 0.033 "W" $
  R#sub[DS(on)] tăng khoảng 0,7–1 % cho mỗi độ C #c("slua", p: "tr. 3"), nên khi tính nhiệt phải chừa dư.
]

#sec(4, "Đóng mở MOSFET là nạp xả một cái tụ")
#rail[Cổng G cách điện với phần còn lại, nên nó là một cái tụ. Muốn mở MOSFET phải bơm đủ điện tích vào đó. Bơm càng mạnh, MOSFET mở càng nhanh.]
#hinh("gate")[Nạp gate CSD18540Q5B, tính từ Q#sub[gs] 8,8 nC, Q#sub[gd] 6,7 nC, Q#sub[g] 41 nC #c("csd18", p: "tr. 3"). Hình đơn giản hóa từ #c("slua", p: "tr. 10–12").]
#hieusau[Mở nhanh thì ít nóng nhưng sinh nhiễu; mở chậm thì êm nhưng nóng hơn. DRV8701E cho chọn dòng nạp gate bằng một điện trở ở chân IDRIVE. Board chọn 200 kΩ, tức 25 mA khi mở và 50 mA khi tắt #c("drv", p: "tr. 20"). Cách tính thời gian sườn theo #c("slva714", p: "tr. 10").]

#sec(5, "Vì sao khóa phía trên khó lái")
#hinh("highside")[Cổng của Q2 phải cao hơn nguồn. Charge pump và bootstrap là hai cách tạo ra điện áp đó.]
#rail[DRV8701E giữ V#sub[CP] cao hơn VM khoảng 9,5 V #c("drv", p: "tr. 22"). Các IC nửa cầu dùng bootstrap, nên tụ cần được nạp lại mỗi chu kỳ #c("slua", p: "tr. 30–34").]
#nho[MOSFET là công tắc điều khiển bằng điện áp V#sub[GS]. Cổng là một cái tụ. Khóa phía trên cần điện áp cao hơn nguồn. Body diode luôn có mặt.]

// ---------------------------------------------------------------- 01.3
#lesson("01.3", "Động cơ DC và cầu H", "Trái tim của dự án: làm motor quay, dừng và đổi chiều")
#sec(1, "Động cơ DC")
#hinh("motor")[Lực làm rotor quay và mạch điện tương đương. Phương trình theo #c("mot"), thông số theo #c("tama").]
#rail[
  Chỉ cần nhớ hai điều. *Dòng điện tạo ra mô-men*: muốn kéo mạnh phải cho dòng lớn. *Tốc độ tạo ra điện áp ngược E*: motor quay càng nhanh, E càng lớn. Lúc mới khởi động E bằng 0 nên dòng vọt rất cao, vì vậy board phải có mạch cắt dòng.
]

#sec(2, "Cầu H: bốn công tắc, hai chiều quay")
#hinh("states")[Sáu tình huống của cầu H. Màu cam là đường dòng điện; nét đứt là dòng đi qua body diode. Logic PH/EN theo #c("drv", p: "tr. 14, Bảng 1").]
#rail[
  Trong một nhánh, hai MOSFET *không bao giờ* được dẫn cùng lúc, vì VM sẽ chập thẳng xuống GND. DRV8701E chờ gate của con này tắt hẳn rồi mới mở con kia, và chèn thêm khoảng nghỉ gọi là *dead time* #c("drv", p: "tr. 19").

  Với DRV8701E, EN = 0 nghĩa là *phanh*, không phải thả trôi. Muốn thả trôi phải kéo nSLEEP xuống 0.
]

#sec(3, "PWM: chỉnh tốc độ bằng bật tắt nhanh")
#hinh("pwm")[PWM 20 kHz với VM = 24 V, L = 0,9 mH. Dạng sóng do tính toán, chưa đo.]

#sec(4, "Bốn góc phần tư")
#rail[Tốc độ có hai chiều, mô-men cũng có hai chiều, ghép lại được bốn trường hợp. Ở góc 1 và 3, motor nhận điện. Ở góc 2 và 4, motor phát điện. Điều khiển được cả bốn góc gọi là *four-quadrant control*, và cầu H làm được điều này #c("lmd", p: "tr. 3").]
#hinh("quadrants", width: 94%)[Bốn góc phần tư. Các hình nhỏ vẽ lúc EN = 1.]
#hieusau[Không cần lệnh "hãm" riêng. Khi MCU giảm duty để D·VM nhỏ hơn E, dòng motor tự đảo chiều. Lúc EN = 0, dòng tăng lên qua hai FET dưới; lúc EN = 1, cuộn cảm đẩy dòng đó lên VM. Cầu H lúc này hoạt động như một mạch tăng áp. Đây là suy luận từ sơ đồ mạch và Bảng 1 của datasheet.]

#sec(5, "Dòng tái sinh và cách xử lý")
#hinh("regen")[Đường đi của năng lượng khi hãm. Năng lượng vào tụ: ½·C·(27,95² − 24²) ≈ 0,068 J.]
#rail[Nguồn bench thường không nhận dòng ngược, nên VM sẽ dâng. Nếu không có mạch hãm, VM có thể vượt 47 V và làm hỏng driver. TI cũng khuyên dùng điện trở hãm với một MOSFET và mạch so áp #c("af66", p: "tr. 20–21").]
#canhbao[*Driver không tự giới hạn dòng khi phanh.* Lúc EN = 0, dòng chạy vòng qua hai FET dưới, không qua shunt R14, nên bộ cắt dòng không thấy gì #c("drv", p: "tr. 16–17"). Ước tính với cuộn 25 V ở 3000 rpm:
- Giữ EN = 0: dòng khoảng 18 V / 1,1 Ω ≈ *16 A*.
- Đảo PH đột ngột: dòng có thể tới (24 + 18) / 1,1 ≈ *38 A*.
Firmware phải giảm duty từ từ và chờ motor gần dừng rồi mới đảo chiều.]

// ---------------------------------------------------------------- 01.4
#lesson("01.4", "Đo và điều khiển", "Board biết dòng và tốc độ bằng cách nào")
#sec(1, "Đo dòng và tự cắt dòng")
#rail[Dòng motor đi qua R14 = 20 mΩ và tạo ra một điện áp rất nhỏ: 5 A chỉ cho 0,1 V. DRV8701E khuếch đại 20 lần rồi đưa ra chân SO. Cùng lúc, IC so giá trị này với VREF để tự cắt dòng #c("drv", p: "tr. 16–17").]
#hinh("chop")[Dạng sóng tính bằng công thức RL, chưa mô phỏng: motor kẹt, VREF = 2,05 V, R = 1,1 Ω, L = 0,9 mH, thời gian tắt 25 µs #c("drv", p: "tr. 8").]

#sec(2, "Đo tốc độ bằng encoder")
#hinh("encoder")[Encoder hai kênh và cách đếm ×4. Timer của STM32F407 có sẵn chế độ này #c("stm", p: "tr. 30").]

#sec(3, "Hai vòng điều khiển lồng nhau")
#hinh("loop")[Cấu trúc đề xuất cho firmware. TI dùng cùng cách này trong tài liệu điều khiển motor DC có encoder #c("aaem", p: "tr. 5–6").]
#rail[
  Vòng ngoài hỏi: "motor đang chậm hơn mong muốn bao nhiêu?" rồi đặt ra một mức dòng. Vòng trong lo giữ đúng mức dòng đó. Nhờ vậy dòng luôn có giới hạn, dù tải thay đổi.

  Lưu ý: SO chỉ đúng trong lúc EN = 1. MCU phải đọc ADC vào giữa khoảng bật của PWM.
]
#sec(4, "Ba lớp bảo vệ")
#bang((auto, 1fr, 1.25fr, auto), ("Lớp", "Ai làm", "Việc", "Nhanh cỡ nào"),
  [1], [Phần cứng trong DRV8701E], [Cắt dòng ở VREF, ngắt khi chập, khi quá nhiệt hoặc thấp áp], [vài µs],
  [2], [Mạch hãm U5, U6, Q3], [Giữ VM dưới 28 V mà không cần MCU], [vài µs],
  [3], [Firmware trên STM32], [Giới hạn dòng đặt, giảm duty từ từ, xử lý lỗi], [khoảng 50 µs trở lên])

// ---------------------------------------------------------------- 01.5
#lesson("01.5", "Block diagram", "Ghép mọi ý ở trên thành một bức tranh")
#sec(1, "Mỗi vấn đề sinh ra một khối")
#bang((1.25fr, 1fr, 1fr, auto), ("Vấn đề", "Khối giải quyết", "Linh kiện", "Khung schematic"),
  [Chập mạch, xung từ dây nguồn], [Cầu chì, TVS], [F1, D1], [01],
  [Cắm ngược cực, dòng chạy ngược về nguồn], [Ideal diode], [U1, Q1], [01a],
  [PWM hút dòng giật cục], [Tụ bulk], [C1, C2, C3], [01],
  [VM dâng khi hãm], [Mạch hãm, TVS], [U5, U6, Q3, D3], [06, 01],
  [IC cần nguồn thấp hơn 24 V], [Buck, LDO], [U2, U3, U4], [03, 04, 05],
  [Đổi chiều và chỉnh tốc độ], [Cầu H], [Q2, Q4, Q5, Q6], [`h_bridge`],
  [MCU không lái nổi gate], [Gate driver], [U7], [`gate_driver`],
  [Cần biết dòng, áp, nhiệt, tốc độ], [Mạch đo], [R14, R12/R13, TH1, U8], [02, `mcu_io`])

#sec(2, "Sơ đồ khối hoàn chỉnh")
#hinh("block", width: 95%)[Block diagram của board. Nhãn tròn trên mỗi khối là tên khung hoặc tên sheet trong schematic.]
#muc("Cách đọc sơ đồ")
- *Hàng trên* là đường công suất: nguồn → bảo vệ → ideal diode → tụ → cầu H → motor.
- *Hàng giữa* là các khối lấy điện từ VM: đo áp, mạch hãm, nguồn phụ và driver.
- *Hàng dưới* là MCU. Nó chỉ gửi lệnh (xanh dương) và nhận tín hiệu đo (xanh lá), không có dòng lớn đi qua.

#sec(3, "Cây nguồn")
#hinh("powertree")[Một nguồn 24 V sinh ra mọi điện áp trên board.]

#sec(4, "Các trạng thái hoạt động")
#hinh("fsm")[Máy trạng thái đề xuất. Trạng thái HÃM tồn tại để tránh dòng 16 A và 38 A nói ở bài 01.3.]
#nho[Ideal diode không cho dòng quay về nguồn. Vì thế bắt buộc phải có tụ bulk và mạch hãm để đón dòng tái sinh. Ba khối này luôn đi cùng nhau.]

// =====================================================================  PHẦN 02
#part("02", "Thiết kế schematic", "Vẽ gì, vẽ thế nào, hoạt động ra sao", "p2", (
  ("02.1", "Cách tổ chức bản vẽ", "Bốn sheet, các loại nhãn, nguyên tắc vẽ"),
  ("02.2", "Sheet gốc: đường công suất", "Khung 01, 01a, 02"),
  ("02.3", "Sheet gốc: nguồn phụ và mạch hãm", "Khung 03, 04, 05, 06, 07"),
  ("02.4", "Sheet gate_driver", "DRV8701E và các linh kiện quanh nó"),
  ("02.5", "Sheet h_bridge", "Bốn MOSFET, shunt, ngõ ra motor"),
  ("02.6", "Sheet mcu_io", "Header STM32, đo dòng, encoder, nhiệt độ"),
  ("02.7", "Ráp lại và kiểm tra", "Trình tự cấp nguồn, ERC, việc còn mở")))

// ---------------------------------------------------------------- 02.1
#lesson("02.1", "Cách tổ chức bản vẽ", "Bốn sheet nối với nhau bằng nhãn", th: "p2", brk: false)
#sec(1, "Bốn sheet")
#hinh("sheetmap", width: 80%)[Sheet gốc khổ A3 chứa phần nguồn và ba ô liên kết tới ba sheet A4. Bản đầy đủ nằm ở phụ lục.]
#rail[Chia sheet theo chức năng giúp mỗi trang chỉ trả lời một câu hỏi. Phần nguồn giữ ở sheet gốc vì mọi khối khác đều dùng nó.]

#sec(2, "Các ký hiệu nối dây")
#let kh(f, a, b, c2, d, w: 24mm) = sch(f, a, b, c2, d, width: w, frame: false)
#bang((28mm, 92pt, 1fr), ("Trong bản vẽ", "Tên", "Ý nghĩa"),
  kh("root", 65.4, 30.6, 74.4, 35.6), [Global label], [Nối mọi chỗ cùng tên trên *tất cả* các sheet. Board dùng cho `VM`, `VM_SENSE`, `BRAKE_ON`.],
  kh("mcu_io", 123.5, 34.9, 141.4, 40.7), [Hierarchical label], [Cổng ra vào của một sheet con. Tên phải trùng với chân trên ô sheet ở sheet gốc.],
  kh("mcu_io", 65, 113.6, 83, 119.4), [Local label], [Nối các dây cùng tên *trong một sheet*. Dùng để khỏi kéo dây chằng chịt.],
  kh("root", 290.5, 35, 313.5, 43.8), [PWR_FLAG và power symbol], [`+12V`, `GND` là nguồn dùng chung. `PWR_FLAG` báo cho ERC biết net này có nguồn cấp; nó không phải linh kiện thật.],
  kh("mcu_io", 80, 58.9, 91, 63.1), [No connect (dấu ×)], [Chân cố ý để trống, không phải quên nối.],
  kh("h_bridge", 159.5, 115, 174.5, 120.5), [Net tie], [Nối hai net khác tên tại đúng một điểm. Dùng cho đo dòng ở R14.])

#sec(3, "Nguyên tắc vẽ")
- Dòng điện đi *từ trái sang phải*, điện áp cao ở trên, GND ở dưới.
- Mỗi chức năng nằm trong một khung có số và tên, để hỏi đáp và kiểm tra dễ hơn.
- Tụ của IC vẽ cạnh IC; giá trị ghi kèm điện áp chịu đựng, ví dụ `100nF/50V`.

// ---------------------------------------------------------------- 02.2
#lesson("02.2", "Sheet gốc: đường công suất", "Từ giắc nguồn đến rail VM", th: "p2")
#sec("01", "Ngõ vào và bảo vệ", sub: "POWER IN / PROTECTION")
#cat("root", 11.1, 11.1, 189.3, 77.4, marks: ((27.8, 29.4, "1"), (44.4, 37.2, "2"), (52.4, 43, "3"), (65.9, 27.2, "4"), (88, 50.4, "5"), (125.6, 50.4, "6"), (143, 50.4, "7"), (160.2, 44.4, "8")))[Khung 01, cắt từ sheet gốc.]
#chu([*J1*: giắc nguồn 24 V], [*F1*: cầu chì, chờ đo motor mới chọn], [*D1* SMBJ26CA: TVS hai chiều], [Khoảng hở giữa `VIN_F` và `VM`: chỗ của Q1], [*C1, C2*: tụ bulk 2 × 330 µF], [*C3*: tụ gốm 1 µF], [*D3* SMBJ28A: TVS một chiều], [*R1, D4*: đèn báo có VM])
#y4(
  ve: [Một rail nằm ngang từ J1 đến VM. Linh kiện bảo vệ và tụ treo từ rail xuống GND.],
  cach: [`VIN_F` và `VM` là *hai net khác nhau*. Dây ở đây cố ý để hở, vì Q1 trong khung 01a mới nối chúng lại.],
  chay: [F1 đứt khi quá dòng kéo dài. D1 cắt xung trên dây nguồn theo cả hai chiều. C1, C2 cấp dòng giật cho cầu H và đón dòng tái sinh. C3 lo phần nhiễu nhanh. D3 là chốt chặn cuối cho VM.],
  so: [660 µF cho motor 60 W là 11 µF/W, cao hơn quy tắc 2 µF/W của TI #c("af66", p: "tr. 12"). D3 kẹp ở 45,4 V, thấp hơn 47 V của U7. Đèn D4 ăn khoảng 3,2 mA.])

#sec("01a", "Ideal diode", sub: "U1 + Q1 thay cho diode Schottky")
#grid(columns: (69mm, 1fr), column-gutter: 12pt,
  [#sch("root", 62.2, 77.4, 127, 139.6, marks: ((104, 97.4, "1"), (99.1, 123, "2"), (83.2, 119.2, "3"), (71.6, 99, "4"))) #cap[Khung 01a.]],
  [#chu(cols: 1, [*Q1* CSD19531Q5A: MOSFET 100 V, nối `VIN_F` với `VM`], [*U1* LM74700-Q1: IC so điện áp hai đầu Q1], [*C4*: tụ cho charge pump của U1], [*C5*: tụ lọc ngõ vào])
  #rail[Diode Schottky cũng chặn được dòng ngược, nhưng nóng. Ideal diode là một MOSFET được IC bật tắt sao cho nó cư xử như diode, mà gần như không sụt áp #c("idio", p: "tr. 3–7").]])
#hinh("ideal", width: 96%)[Ba tình huống của ideal diode. Ngưỡng 20 mV và −11 mV theo #c("lm747", p: "tr. 12").]
#y4(
  cach: [Cực S của Q1 quay về phía nguồn, cực D về phía board. Ngược với thói quen, nhưng phải vậy thì body diode mới chặn được dòng từ board chạy về.],
  so: [Khi có xung âm, Q1 chịu khoảng 27,9 + 42,1 ≈ 70 V nên chọn loại 100 V. R#sub[DS(on)] tối đa 6,4 mΩ #c("csd19", p: "tr. 3") cho 0,64 W ở 10 A. Số 6–7 W của Schottky giả định sụt áp 0,6–0,7 V.])

#sec("02", "Đo điện áp VM", sub: "VM Measurement")
#grid(columns: (42mm, 1fr), column-gutter: 12pt,
  [#sch("root", 11.5, 77.4, 62.2, 139.6) #cap[Khung 02.]],
  [#rail[
    ADC của STM32 chỉ chịu tối đa 3,3 V, nên VM phải được chia nhỏ. R12 và R13 chia 14,3 lần; C18 lọc nhiễu PWM.
    $ V_"SENSE" = "VM" times 7.5 / (100 + 7.5) $
    ]
    #bang((1fr, 1fr), ("VM", "VM_SENSE"), [24 V], [1,67 V], [27,95 V (bắt đầu hãm)], [1,95 V], [45,4 V (D3 kẹp)], [3,17 V])
    #rail[Ngay cả khi D3 đang kẹp, ADC vẫn an toàn. MCU dùng số này để biết motor có đang trả năng lượng về hay không.]
  ])

// ---------------------------------------------------------------- 02.3
#lesson("02.3", "Sheet gốc: nguồn phụ và mạch hãm", "Tạo 12 V, 5 V, 3,3 V và đốt năng lượng thừa", th: "p2")
#sec("03", "Hai mạch buck: 12 V và 5 V", sub: "khung 03 và 04, cùng một kiểu mạch")
#cat("root", 127, 77.4, 252.6, 139.6, width: 90%, marks: ((133.6, 104.6, "1"), (161.3, 99.6, "2"), (177, 95, "3"), (203.5, 95.2, "4"), (204.8, 112, "5"), (222.6, 114.2, "6")))[Khung 04, mạch 5 V. Khung 03 (12 V) giống hệt, chỉ khác L1, R2 và có thêm một tụ ra.]
#chu([*C10*: tụ vào, cấp dòng xung cho U3], [*U3* LMR51606: buck 400 kHz, có sẵn hai khóa], [*C11*: tụ bootstrap cho khóa trên], [*L2*: cuộn cảm 33 µH], [*R4, R5*: chia áp hồi tiếp về chân FB], [*C12*: tụ ra 22 µF])
#hinh("buck", width: 94%)[Nguyên lý buck. Công thức theo #c("buck", p: "tr. 2–3").]
#bang((1fr, auto, auto, auto, 1.5fr), ("Rail", "L", "Chia áp FB", "V ra (tính)", "Cấp cho"),
  [*12 V* (U2)], [68 µH], [309k / 22,1k], [11,99 V], [Chỉ cấp cho U6 trong mạch hãm],
  [*5 V* (U3)], [33 µH], [118k / 22,1k], [5,07 V], [Encoder, pull-up, LDO 3,3 V])
#rail[Dùng buck thay vì LDO vì từ 24 V xuống 5 V, LDO sẽ đốt bỏ gần 80 % năng lượng thành nhiệt. Giá trị L, C và điện trở lấy theo bảng thiết kế của TI #c("lmr", p: "tr. 17").]

#sec("05", "3,3 V và test point", sub: "khung 05 và 07")
#grid(columns: (1fr, 1fr), column-gutter: 10pt,
  [#sch("root", 254.1, 77.4, 332.6, 113) #cap[Khung 05: U4 AP2112K.]], [#sch("root", 254.1, 113, 332.6, 139.6) #v(7.6mm) #cap[Khung 07: điểm đo cho que đo.]])
#rail[Từ 5 V xuống 3,3 V chênh ít và dòng nhỏ nên LDO là đủ, lại ít nhiễu. U4 chịu tối đa 6 V ở ngõ vào #c("ap", p: "tr. 1–3"), vì vậy nó lấy điện từ 5 V chứ không từ VM. TP1 đến TP5 giúp đo lần lượt từng nguồn khi cấp điện lần đầu.]

#sec("06", "Mạch hãm", sub: "khối quan trọng nhất cho dòng tái sinh")
#cat("root", 11.5, 146.3, 139, 233.7, width: 92%, marks: ((16.4, 203.4, "1"), (36.6, 211.1, "2"), (108.4, 219.4, "3"), (73.7, 182.8, "4"), (124.4, 219.6, "5")))[Khung 06, nửa trái: phần *quyết định* khi nào hãm.]
#chu([*R6, R7*: chia VM xuống quanh 1,24 V], [*C15*: lọc nhiễu, khoảng 4,4 µs], [*U5* TLV3012: bộ so sánh, có sẵn áp chuẩn 1,242 V #c("tlv", p: "tr. 6")], [*R8*: hồi tiếp, tạo hai ngưỡng bật và tắt], [`BRAKE_ON`: báo cho U6 và cho MCU])
#cat("root", 127.6, 161.1, 314.8, 233.7, hide: ((126, 221.6, 142, 227.8),), marks: ((139.6, 196.4, "1"), (183.4, 210.9, "2"), (198.3, 216.7, "3"), (238.2, 197.6, "4"), (240, 172.6, "5"), (286.8, 172.6, "6")))[Khung 06, nửa phải: phần *ra tay*.]
#chu([*U6* UCC27511A: lái gate Q3 bằng 12 V], [*R9, R10*: chỉnh tốc độ mở (10 Ω) và tắt (4,7 Ω)], [*R11*: giữ Q3 tắt khi chưa có nguồn], [*Q3* CSD19531Q5A: khóa 100 V], [*D2* MBRS3100: cho dòng của dây R hãm chạy tiếp khi Q3 tắt], [*J2*: nối điện trở hãm đặt ngoài board])
#hinh("brake")[Hai ngưỡng giúp mạch hãm bật tắt dứt khoát.]
#y4(
  cach: [U5 dùng nguồn 3,3 V còn Q3 cần gate 12 V, nên phải có U6 đứng giữa. Chân IN− của U6 nối GND để IC không đảo tín hiệu #c("ucc", p: "tr. 3").],
  chay: [Mạch này *không cần MCU*. Firmware có treo thì VM vẫn được giữ dưới 28 V, miễn là R hãm đủ nhỏ để rút hết dòng tái sinh.],
  so: [Ngưỡng bật 1,242 × (1 + R6 / (R7 ∥ R8)) ≈ 27,95 V, tắt ≈ 26,45 V. R hãm 10 Ω rút 2,8 A, tức 78 W trong lúc bật. Do sai số, ngưỡng tắt có thể xuống 25,2 V nên *không chỉnh nguồn bench quá 25 V*.])

// ---------------------------------------------------------------- 02.4
#lesson("02.4", "Sheet gate_driver", "DRV8701E: người phiên dịch giữa MCU và bốn MOSFET", th: "p2")
#sec(1, "Bản vẽ")
#cat("gate_driver", 111.4, 50.3, 262.9, 147, marks: ((146, 78.6, "1"), (195, 53.2, "2"), (231, 66.5, "3"), (178.4, 87.4, "4"), (201.3, 87.4, "5"), (177.2, 111.8, "6"), (200, 111.8, "7"), (229.9, 116, "8"), (177.2, 137.1, "9")))[Sheet `gate_driver`.]
#chu([*U7* DRV8701E], [*C20, C21*: tụ nguồn VM cho IC], [*C22*: tụ bơm của charge pump], [*C23*: tụ chứa VCP, nối lên VM chứ không xuống GND], [*C24, C25*: tụ cho AVDD 4,8 V và DVDD 3,3 V], [*R20* 200 kΩ: chọn dòng gate 25/50 mA], [*R21*: kéo nSLEEP xuống, IC ngủ khi MCU chưa chạy], [*R22, C26, R23*: lọc VREF; không có VREF thì dòng cắt về 0], [*R24, R25*: pull-up cho nFAULT và SNSOUT])

#sec(2, "Bên trong IC")
#hinh("drv", width: 94%)[Sơ đồ chức năng rút gọn của U7, dựng lại từ datasheet #c("drv", p: "tr. 14–24").]

#sec(3, "Ba chân điều khiển")
#bang((auto, auto, auto, auto, 1fr), ("nSLEEP", "EN", "PH", "MOSFET dẫn", "Motor"),
  [0], [bất kỳ], [bất kỳ], [không có], [Thả trôi, IC ngủ],
  [1], [0], [bất kỳ], [Q4, Q6], [Phanh (slow decay)],
  [1], [1], [1], [Q2, Q6], [Quay thuận],
  [1], [1], [0], [Q5, Q4], [Quay nghịch])
#y4(
  cach: [Chân của U7 chỉ gắn nhãn, tụ và điện trở vẽ thành nhóm bên phải. Bản vẽ gọn, nhưng khi đi PCB phải nhớ đặt từng tụ sát đúng chân của nó.],
  chay: [MCU băm PWM vào EN và chọn chiều ở PH. IC tự chọn cặp MOSFET, chèn dead time, bơm gate. Khi có lỗi, IC kéo `nFAULT` xuống 0; với lỗi quá dòng nó tắt cầu H rồi thử lại sau 3 ms #c("drv", p: "tr. 24").],
  so: [Dòng cắt = (VREF − 0,05) / (20 × 0,02). VREF 2,05 V cho 5 A; 3,3 V cho 8,1 A. Sau khi kéo nSLEEP lên 1, chờ ít nhất 1 ms #c("drv", p: "tr. 7").])

// ---------------------------------------------------------------- 02.5
#lesson("02.5", "Sheet h_bridge", "Nơi dòng motor thật sự chạy qua", th: "p2")
#sec(1, "Bản vẽ")
#cat("h_bridge", 83.9, 42.3, 206.4, 145.2, width: 88%, marks: ((95.2, 86, "1"), (188.2, 84, "2"), (140.9, 77.6, "3"), (136.2, 119.2, "4"), (173, 123.8, "5")))[Sheet `h_bridge`.]
#chu([*Q2, Q4*: nửa cầu 1, điểm giữa là `SH1`], [*Q5, Q6*: nửa cầu 2, điểm giữa là `SH2`], [*J3*: giắc ra motor, nối giữa hai nửa cầu], [*R14* 20 mΩ: shunt đo dòng chung cho cả cầu], [*NT1, NT2*: net tie, tách đường đo khỏi đường dòng lớn])
#y4(
  ve: [Hình chữ H đúng nghĩa: hai nhánh đứng là bốn MOSFET, thanh ngang là motor.],
  cach: [Bốn gate và hai điểm `SH1`, `SH2` đi ra bằng hierarchical label về sheet `gate_driver`. Không có điện trở gate, vì U7 đã giới hạn dòng gate qua chân IDRIVE.],
  chay: [Quay thuận: VM → Q2 → motor → Q6 → R14 → GND. Quay nghịch: VM → Q5 → motor → Q4 → R14 → GND.],
  so: [MOSFET chịu 60 V, cao hơn mức kẹp 45,4 V của D3. R14 tối đa cho dòng 8,1 A ở VREF 3,3 V.])

#sec(2, "Đo dòng kiểu Kelvin")
#hinh("kelvin")[Vì sao cần NT1 và NT2. Ví dụ 1 mΩ đồng so với 20 mΩ của R14 là sai số 5 %.]
#rail[Trong schematic, dây nào cũng có điện trở bằng 0, nên `SP` và `LS_SRC` trông như một. Net tie đặt cho chúng hai tên khác nhau. Khi vẽ PCB, KiCad sẽ buộc bạn đi đường đo riêng từ đúng pad của R14.]

#sec(3, "Nhiệt sinh ra ở đâu", sub: "tính toán, dùng khi chọn linh kiện và vẽ PCB")
#bang((1.3fr, 1fr, 1fr, 1fr), ("Linh kiện", "Công thức", "Ở 3,9 A (định mức)", "Ở 8,1 A (mức cắt)"),
  [Mỗi MOSFET đang dẫn], [I² × 2,2 mΩ], [0,03 W], [0,14 W],
  [Shunt R14], [I² × 20 mΩ], [0,30 W], [1,3 W],
  [Q1 của ideal diode], [I² × 6,4 mΩ], [0,10 W], [0,42 W])
#rail[R14 nóng nhất, nên nó cần loại 2 W trở lên và mảng đồng đủ rộng. Bảng này tính ở 25 °C và *chưa gồm tổn hao chuyển mạch* của MOSFET khi chạy PWM 20 kHz.]

// ---------------------------------------------------------------- 02.6
#lesson("02.6", "Sheet mcu_io", "Cửa ngõ giữa board công suất và STM32", th: "p2")
#sec("01", "Header nối STM32")
#grid(columns: (86mm, 1fr), column-gutter: 11pt,
  [#sch("mcu_io", 49, 29.7, 141.1, 80.9, marks: ((75, 40, "1"), (124.6, 44.6, "2"), (105, 66.2, "3"))) #cap[Header J4 và điện trở nối tiếp.]
   #chu(cols: 1, [*J4*: 2 × 10 chân], [*R15, R16* (100 Ω), *R17* (1 kΩ): hạn dòng khi một board mất nguồn], [Chân chẵn 12–20 là GND, nằm đối diện các tín hiệu analog])
   #rail[Hai board *chỉ chung GND*, không nối 3,3 V hay 5 V. Nếu nối, hai nguồn sẽ đẩy dòng vào nhau.]],
  bang((auto, 1fr, auto, 1fr), ("J4", "Tín hiệu", "Chân", "Ngoại vi"), size: 7.6pt,
    [2], [`PWM_EN`], [PE9], [TIM1_CH1], [4], [`DIR_PH`], [PE11], [GPIO], [5], [`nSLEEP`], [PE13], [GPIO], [6], [`nFAULT`], [PE15], [TIM1_BKIN],
    [7], [`SNSOUT`], [PE10], [GPIO], [8], [`BRAKE_ON`], [PE8], [GPIO], [9], [`ENC_A`], [PB6], [TIM4_CH1], [10], [`ENC_B`], [PB7], [TIM4_CH2],
    [13], [`VREF`], [PA4], [DAC_OUT1], [15], [`ISENSE_ADC`], [PA1], [ADC_IN1], [17], [`VM_SENSE`], [PA2], [ADC_IN2], [19], [`NTC_ADC`], [PA3], [ADC_IN3]))
#rail[
  Pin map là đề xuất, chưa thử. Các chân đều có trên header của board đen STM32_F4VE #c("mca") và đúng chức năng theo datasheet #c("stm", p: "tr. 30, 45–46"). Không cắm màn TFT hay module NRF24 vì trùng chân.

  `nFAULT` đi vào BKIN, chân ngắt khẩn cấp của timer: có lỗi là phần cứng tắt PWM ngay, không chờ firmware.
]

#sec("02", "Đo dòng và đo nhiệt", sub: "khung 02 và 04")
#block(breakable: false, grid(columns: (1.25fr, 1fr), column-gutter: 11pt,
  [#sch("mcu_io", 19.3, 109.1, 83.2, 138.9, width: 82%) #cap[Khung 02: chia tín hiệu SO.]
   #rail[SO có thể lên tới 4,8 V, quá mức chịu của ADC. R18 và R19 chia còn 2/3, tức tối đa 3,2 V. C19 lọc nhiễu. MCU tính ngược lại:
   $ I = (V_"ADC" times 1.5 - 0.05) / (20 times 0.02) $]],
  [#sch("mcu_io", 12.8, 156.4, 91, 198.4, width: 94%) #cap[Khung 04: NTC.]
   #rail[TH1 giảm điện trở khi nóng, nên `NTC_ADC` giảm theo: 1,65 V ở 25 °C, 0,77 V ở 60 °C, 0,31 V ở 100 °C (tính với B = 3380 K).]]))

#sec("03", "Encoder 5 V sang 3,3 V", sub: "khung 03")
#cat("mcu_io", 95.2, 109, 281.6, 163, marks: ((99.4, 124.6, "1"), (123, 118.4, "2"), (137.4, 128.6, "3"), (165.4, 117, "4"), (205, 134.4, "5"), (273, 146, "6")))[Khung 03, cắt từ sheet `mcu_io`.]
#chu([*J5*: nguồn 5 V, GND, kênh A, kênh B], [*R26, R27* 4,7 kΩ: pull-up lên 5 V], [*R28/C28, R29/C29*: lọc nhiễu 0,1 µs], [*U8A, U8B* SN74LVC2G17: đệm Schmitt trigger], [*U8C, C27*: phần nguồn 3,3 V của U8], [*C31*: tụ lọc 5 V tại giắc encoder])
#hinh("schmitt")[Tín hiệu qua từng chặng, vẽ minh họa. U8 nhận được áp tới 5,5 V dù chỉ cấp 3,3 V #c("lvc", p: "tr. 1").]

// ---------------------------------------------------------------- 02.7
#lesson("02.7", "Ráp lại và kiểm tra", "Board sống dậy thế nào, và còn gì phải chốt", th: "p2")
#sec(1, "Trình tự khi cấp nguồn")
#hinh("startup", width: 90%)[Sáu bước từ lúc cắm điện đến lúc motor quay. Thời gian buck theo #c("lmr", p: "tr. 5").]
#rail[Tụ bulk 660 µF hút một dòng lớn ngay khi cắm điện, và board *chưa có mạch hạn dòng nạp*. Tạm thời phải dùng nguồn bench có current limit.]

#sec(2, "Kết quả kiểm tra ERC")
#bang((1fr, auto, 1.6fr), ("Hạng mục", "Kết quả", "Ghi chú"),
  [Lỗi nối dây (Errors)], [*0*], [Chạy lại bằng KiCad 10.0.9 trên commit `b7a9a39`],
  [Cảnh báo (Warnings)], [6], [Symbol Q1 đến Q6 khác bản trong thư viện máy chạy kiểm tra; không ảnh hưởng nối dây])
#rail[ERC chỉ kiểm tra cách nối dây: chân bỏ trống, hai ngõ ra chập nhau, net không có nguồn. Nó *không* biết mạch có chạy đúng hay không.]

#sec(3, "Việc còn mở trước khi sang phần 3 và 4")
#bang((1.1fr, 1.5fr, auto), ("Việc", "Vì sao quan trọng", "Ảnh hưởng"),
  [Đo điện trở motor], [Biết cuộn 25 V hay 75 V. Cuộn 75 V chạy 24 V chỉ đạt khoảng 1300 rpm không tải], [F1, R14, R hãm],
  [Xác định ngõ ra encoder], [Mạch hiện tại nhận push-pull và open collector. Loại vi sai A+/A− cần thêm IC nhận], [U8, J5],
  [Firmware giới hạn dòng phanh], [Phần cứng không cắt được dòng khi phanh (bài 01.3)], [Firmware],
  [Hạn dòng nạp tụ], [Dòng nạp lớn có thể làm đứt F1], [Sheet gốc],
  [Xem lại J1, J3, L1], [Giắc chịu 10 A theo UL #c("phx"), đủ cho 8,1 A nhưng dư ít. L1 bão hòa ở 1,60 A #c("srn", p: "tr. 1"), dư 14 % so với giới hạn 1,4 A của U2], [BOM])
#nho(label: "Nếu chỉ nhớ năm điều")[
+ Motor đang quay là một máy phát. Hãm nghĩa là nó trả năng lượng về.
+ Ideal diode không cho năng lượng đó về nguồn, nên mạch hãm phải đốt nó.
+ DRV8701E tự cắt dòng khi *chạy*, nhưng không cắt được dòng khi *phanh*.
+ EN = 0 là phanh. nSLEEP = 0 mới là thả trôi.
+ Trước khi chọn F1, R14 và R hãm, hãy đo điện trở motor.]

// =====================================================================  PHỤ LỤC
#lesson("A", "Nguồn tham khảo", "Tài liệu đã dùng, kèm trang và đường dẫn", th: "back")
#rail[Số trang ghi trong bài là trang của file PDF. Nguồn có dòng chữ màu nâu là nguồn *đọc gián tiếp* (qua kết quả tìm kiếm hoặc trang nhà phân phối), cần đối chiếu lại khi có bản gốc.]
#let ti(x) = "https://www.ti.com/lit/" + x
#nguon("drv", "DRV8701 Brushed DC Motor Full-Bridge Gate Driver", "Texas Instruments", "SLVSCX5B, 07/2015", ti("ds/symlink/drv8701.pdf"))
#nguon("irs", "IRS2184 / IRS21844 Half-Bridge Driver", "Infineon (International Rectifier)", "PD60252 rev. A. Đây là bản \"S\" của dòng IR2184", "https://www.infineon.com/assets/row/public/documents/24/49/infineon-irs2184-datasheet-en.pdf")
#nguon("ir2110", "IR2110 / IR2113 High and Low Side Driver", "Infineon (International Rectifier)", "PD60147 rev. V", "https://www.infineon.com/assets/row/public/documents/24/49/infineon-ir2110-datasheet-en.pdf")
#nguon("lmd", "AN-694 A DMOS 3A, 55V, H-Bridge: The LMD18200", "Texas Instruments", "SNOA170C, 04/2013", ti("pdf/snoa170"))
#nguon("slua", "Fundamentals of MOSFET and IGBT Gate Driver Circuits", "Texas Instruments", "SLUA618A", ti("pdf/slua618"))
#nguon("slva714", "Understanding Smart Gate Drive", "Texas Instruments", "SLVA714D", ti("pdf/slva714"))
#nguon("af66", "System Design Considerations for High-Power Motor Driver Applications", "Texas Instruments", "SLVAF66, 06/2021", ti("pdf/slvaf66"))
#nguon("aft0", "Bulk Capacitor Sizing for DC Motor Drive Applications", "Texas Instruments", "SLVAFT0, 07/2024. Đọc thêm về tụ bulk", ti("pdf/slvaft0"))
#nguon("lm747", "LM74700-Q1 Ideal Diode Controller", "Texas Instruments", "SNOSD17G, 12/2020", ti("ds/symlink/lm74700-q1.pdf"))
#nguon("idio", "Basics of Ideal Diodes", "Texas Instruments", "SLVAE57B", ti("pdf/slvae57"))
#nguon("lmr", "LMR51606 / LMR51610 Synchronous Buck Converter", "Texas Instruments", "SLUSEY1B, 12/2023", ti("ds/symlink/lmr51606.pdf"))
#nguon("buck", "Basic Calculation of a Buck Converter's Power Stage", "Texas Instruments", "SLVA477", ti("pdf/slva477"))
#nguon("tlv", "TLV3012 Comparator with Voltage Reference", "Texas Instruments", "SBOS300C, 04/2023", ti("ds/symlink/tlv3012.pdf"))
#nguon("ucc", "UCC27511A Single-Channel Gate Driver", "Texas Instruments", "SLUSD95A, 01/2024", ti("ds/symlink/ucc27511a.pdf"))
#nguon("csd18", "CSD18540Q5B 60-V N-Channel MOSFET", "Texas Instruments", "SLPS488B, 04/2017", ti("ds/symlink/csd18540q5b.pdf"))
#nguon("csd19", "CSD19531Q5A 100-V N-Channel MOSFET", "Texas Instruments", "SLPS406B, 05/2014", ti("ds/symlink/csd19531q5a.pdf"))
#nguon("ap", "AP2112 600 mA CMOS LDO Regulator", "Diodes Incorporated", "DS39724 rev. 2-2", "https://www.diodes.com/assets/Datasheets/AP2112.pdf")
#nguon("lvc", "SN74LVC2G17 Dual Schmitt-Trigger Buffer", "Texas Instruments", "", ti("ds/symlink/sn74lvc2g17.pdf"))
#nguon("aaem", "Sensored Brushed DC Motor Control Based on MSPM0", "Texas Instruments", "SLAAEM1, 06/2024", ti("pdf/slaaem1"))
#nguon("stm", "STM32F405xx / STM32F407xx datasheet", "STMicroelectronics", "bản PDF lưu trong kho mcauser/BLACK_F407VE", "https://github.com/mcauser/BLACK_F407VE/blob/master/docs/STM32F407VET6_datasheet.pdf")
#nguon("mca", "STM32_F4VE V2.0 (BLACK_F407VE): sơ đồ chân", "mcauser, GitHub", "", "https://github.com/mcauser/BLACK_F407VE")
#nguon("smbj", "SMBJ Series TVS Diodes (SMBJ26CA, SMBJ28A)", "Littelfuse", "", "https://www.digikey.ca/en/products/detail/littelfuse-inc/SMBJ26CA/286000", note: "Đọc qua trang nhà phân phối.")
#nguon("tama", "DC Servo Motor, TRE series (TS1982, 60 W)", "Tamagawa Seiki", "", "https://garnet.it/wp-content/uploads/2020/09/dc_servo_motor_tamagawa.pdf", note: "Đọc qua kết quả tìm kiếm; việc ghép từng cột số với loại cuộn dây là suy luận.")
#nguon("phx", "MKDS 1,5/ 2-5,08 (1715721)", "Phoenix Contact", "", "https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mkds-15-2-508-1715721", note: "Đọc qua kết quả tìm kiếm.")
#nguon("srn", "SRN6045TA Series Power Inductors", "Bourns", "rev. 06/24", "https://www.bourns.com/docs/Product-Datasheets/SRN6045TA.pdf")
#nguon("mot", "DC Permanent Magnet Motor basics, 2.141 Modeling and Simulation of Dynamic Systems", "MIT OpenCourseWare", "", "https://ocw.mit.edu/courses/2-141-modeling-and-simulation-of-dynamic-systems-fall-2006/307d7151ccf4eba25289e17da2a3fe56_dcpmm_basics.pdf", note: "Đọc qua kết quả tìm kiếm.")
#rail[*Schematic và ảnh:* schematic của dự án, nhánh `claude/optimistic-noether-31treg`, commit `b7a9a39`. Ảnh motor do tác giả chụp. Các hình còn lại do dự án tự vẽ bằng `scripts/draw_report_*.py`.]

#v(8pt)
#lesson("B", "Thuật ngữ", "Giải thích ngắn các từ hay gặp", th: "back", brk: false)
#bang((98pt, 1fr), ("Từ", "Nghĩa trong tài liệu này"),
  [Back-EMF (E)], [Điện áp motor tự sinh ra khi quay, tỉ lệ với tốc độ],
  [Body diode], [Diode có sẵn trong mỗi MOSFET, hướng từ S sang D],
  [Bootstrap], [Cách tạo áp cho gate phía trên bằng một diode và một tụ nạp lại mỗi chu kỳ],
  [Bulk capacitor], [Tụ lớn trên rail VM, giữ điện áp phẳng],
  [Charge pump], [Mạch dùng tụ để bơm ra điện áp cao hơn nguồn],
  [Dead time], [Khoảng nghỉ ngắn khi cả hai MOSFET trong một nhánh cùng tắt],
  [Duty (D)], [Tỉ lệ thời gian bật trong một chu kỳ PWM],
  [ERC], [Electrical Rules Check, kiểm tra lỗi nối dây trong KiCad],
  [Hysteresis], [Ngưỡng bật và ngưỡng tắt khác nhau, tránh bật tắt liên tục],
  [Kelvin sensing], [Đo áp trên shunt bằng hai dây riêng, không dùng chung đường dòng lớn],
  [Miller plateau], [Đoạn V#sub[GS] đứng yên trong lúc V#sub[DS] thay đổi],
  [Net], [Các điểm được nối điện với nhau, có chung một tên],
  [Shoot-through], [Hai MOSFET cùng nhánh dẫn một lúc, gây chập nguồn],
  [Shunt], [Điện trở rất nhỏ dùng để đo dòng],
  [Slow decay], [Dòng motor chạy vòng qua hai MOSFET dưới và giảm chậm],
  [TVS], [Diode kẹp xung điện áp để bảo vệ mạch],
  [VM], [Rail nguồn công suất của motor, nằm sau ideal diode])

// --- schematic đầy đủ
#let full(code, file, w, h, paper, width, name) = {
  set page(paper: paper, flipped: true, margin: (x: 12mm, top: 20mm, bottom: 15mm))
  [#metadata((theme: "back", title: code + "  " + name, code: code, name: name, sub: none)) <les>]
  align(center + horizon, sch(file, ..w, ..h, width: width))
}
#full("C", "root", (8, 8), (408, 282), "a3", 374mm, "Schematic: sheet gốc (A3)")
#full("D", "gate_driver", (106, 46), (268, 152), "a4", 256mm, "Schematic: gate_driver")
#full("E", "h_bridge", (78, 38), (212, 149), "a4", 200mm, "Schematic: h_bridge")
#full("F", "mcu_io", (10, 11), (285, 199), "a4", 246mm, "Schematic: mcu_io")
