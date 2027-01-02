#import "style.typ": *
#show: report
#cover()
#show: inner

// =====================================================================  MỞ ĐẦU
#modau("Giới thiệu tài liệu", "Đọc trang này trước khi vào bài")

#rail[
Board STM32F407 DEVKIT thu dữ liệu từ cảm biến, hiện lên màn hình, ghi vào bộ nhớ và nói chuyện với Raspberry Pi qua bus CAN. Tất cả nằm trên một tấm *50 × 50 mm*, linh kiện ở cả hai mặt, bốn lớp đồng. Bản vẽ A58 đã xong và qua hết các phép kiểm tra của KiCad.

Tài liệu này dùng chính board đó làm bài học. Nó trả lời hai câu hỏi: mỗi khối hoạt động thế nào, và làm sao xếp được chừng ấy thứ vào 25 cm².
]

#sec(1, "Ba phần")
#bang((auto, 1fr, 1.1fr), ("Phần", "Nội dung", "Học xong thì làm được gì"),
  [*01*], [Lý thuyết mới: hệ tối thiểu của MCU, thạch anh, USB-C, I²C, SPI, CAN, ADC, SWD], [Hiểu vì sao có từng linh kiện quanh một con STM32],
  [*02*], [Đọc schematic A2, từng khung một], [Mở một schematic lạ mà không bị ngợp],
  [*03*], [Bố trí và đi dây, đo thẳng trên board A58], [Tự xếp và đi dây một board hai mặt có MCU LQFP-100])

#sec(2, "Những gì đã có ở báo cáo 01 thì không lặp lại")
#rail[
"Báo cáo 01" là tài liệu _Board điều khiển động cơ DC_ trong cùng repo #c("rep1"). Gặp nhãn #b1("02.1") nghĩa là kiến thức đó đã được dạy kỹ ở đấy. Chưa vững mục nào trong bảng dưới thì nên đọc mục đó trước.
]
#bang((1.25fr, 1fr, 1.25fr, 1fr), ("Kiến thức", "Bài trong báo cáo 01", "Kiến thức", "Bài trong báo cáo 01"),
  [Lộ trình học KiCad, video nên xem], [00.1 tới 00.4], [Vỏ linh kiện dán, footprint], [03.3, 03.5],
  [Điện trở, tụ, diode, MOSFET, TVS], [01.2], [FR-4, đồng, stackup], [03.7],
  [Mạch lọc RC], [01.4], [Hàn, reflow, MSL], [03.8],
  [Buck và LDO], [02.3], [Net class, zone, luật PCB], [04.2],
  [Symbol, net label, ERC], [02.1, 02.7], [DRC, parity], [04.8],
  [BOM, chọn mã, thay mã], [03.1, 03.2, 03.6], [Gerber, đặt board], [04.9])

#sec(3, "Cách đọc")
- Hình cắt từ schematic có #num(1) #num(2) #num(3) chỉ đúng linh kiện được giải thích ngay bên dưới.
- Hình board vẽ từ đúng file `.kicad_pcb`, không phải hình minh họa. Mặt sau luôn vẽ như khi *lật board lại*, trừ chỗ ghi "nhìn xuyên từ trên".
- Số trong ngoặc vuông như #c("hvd", p: "tr. 27") là nguồn, tra ở cuối tài liệu.

#canhbao(label: "Ba loại con số trong tài liệu")[
*Đo trên file thiết kế:* khoảng cách, chiều dài dây, diện tích đồng. Đúng với bản vẽ A58. \
*Tính toán:* trở kháng, nhiệt độ, thời gian sườn. Ghi kèm giả thiết. \
*Trích datasheet:* có số trang. \
Board *chưa được làm ra*, nên chưa có con số nào đo bằng đồng hồ hay máy hiện sóng.]

#pagebreak()
#sec(4, "Mục lục")
#mucluc()

// =====================================================================  PHẦN 01
#part("01", "Lý thuyết mới", "Chỉ những gì board này cần mà báo cáo 01 chưa dạy", "p1", (
  ("01.1", "Board này làm gì", "Hai máy tính nhỏ nói chuyện qua một cặp dây"),
  ("01.2", "Để một con STM32 sống được", "Nguồn, tụ, VCAP, reset, BOOT0"),
  ("01.3", "Thạch anh và cây clock", "Từ 8 MHz lên 168 MHz"),
  ("01.4", "USB-C và sáu đường nguồn", "Hai điện trở 5,1 kΩ và ba LDO"),
  ("01.5", "I²C", "Ba con chip trên hai sợi dây"),
  ("01.6", "SPI và dịch mức", "Nhanh hơn I²C, tốn dây hơn"),
  ("01.7", "CAN: lớp vật lý", "Vì sao hai dây, vì sao 120 Ω"),
  ("01.8", "CAN: khung tin và thời gian bit", "Ai được nói trước, đọc bit lúc nào"),
  ("01.9", "ADC, đồng hồ thực và SWD", "Ba mảnh ghép cuối")))

// ---------------------------------------------------------------- 01.1
#lesson("01.1", "Board này làm gì", "Hai máy tính nhỏ nói chuyện với nhau qua một cặp dây", brk: false)
#sec(1, "Ý tưởng")
#rail[
  Trên ô tô, mỗi việc có một hộp điều khiển riêng, gọi là *ECU*. Các hộp nói với nhau qua *CAN*, một bus chỉ có hai dây. Board này thu nhỏ cảnh đó: STM32 đóng vai hộp đọc cảm biến, Raspberry Pi đóng vai hộp nhận dữ liệu.

  Hai biến trở giả làm hai cảm biến thật của động cơ: *IAT* (nhiệt độ khí nạp) và *MAP* (áp suất đường ống nạp). Vặn biến trở là "đổi" nhiệt độ hay áp suất mà không cần động cơ nào.
]
#hinh("t-sys", width: 94%)[Toàn bộ board trên một hình. Nửa trái là STM32, nửa phải là phần của Raspberry Pi.]
#nho[Một node CAN đứng một mình thì không gửi được gì: nó cần ít nhất một node khác xác nhận đã nhận tin (bài 01.8). Đặt sẵn *hai node trên cùng một board* nên cắm điện là thử được ngay, không phải mua thêm thiết bị.]

#sec(2, "Từng nhóm làm một việc")
#bang((auto, 1.2fr, 1.5fr, auto), ("Nhóm", "Linh kiện", "Việc của nó", "Nói chuyện bằng"), iy: 3.6pt,
  [Bộ não], [U1 STM32F407VET6], [Đọc, tính, ghi, gửi], [],
  [Đo], [U2 BMP280, U3 TMP102, RV1, RV2], [Áp suất, nhiệt độ, hai cảm biến giả], [I²C, ADC],
  [Nhớ], [U14 DS3231, U13 W25Q32], [Biết mấy giờ, ghi lại chuyện gì đã xảy ra], [I²C, SPI],
  [Hiện], [DS1 OLED, sáu LED], [Cho người nhìn], [SPI, GPIO],
  [Nói], [U4, U11, U12], [Đưa dữ liệu lên bus CAN], [CAN],
  [Nạp], [U10 ST-LINK, U9, J2], [Nạp chương trình và dừng để soi lỗi], [SWD])

#sec(3, "Board trông như thế nào")
#grid(columns: (1fr, 1fr), column-gutter: 8pt,
  [#box(radius: 5pt, clip: true, stroke: .6pt + hair, image("pcb/top.jpg", width: 100%)) #cap[Mặt trước. OLED nằm trên, ST-LINK nằm dưới.]],
  [#box(radius: 5pt, clip: true, stroke: .6pt + hair, image("pcb/bot.jpg", width: 100%)) #cap[Mặt sau. Khay pin CR2032 và hai biến trở.]])
#rail[Ảnh 3D do KiCad dựng. Y1 và Y2 không có mô hình 3D nên chỗ của chúng trông như còn trống, nhưng footprint thì có.]

// ---------------------------------------------------------------- 01.2
#lesson("01.2", "Để một con STM32 sống được", "Chín thứ tối thiểu quanh chip. Thiếu một thứ là nó không chạy, hoặc chạy chập chờn")
#sec(1, "Chín thứ tối thiểu")
#hinh("t-min")[Chín thứ quanh U1. Số chân theo vỏ LQFP-100 #c("stm", p: "tr. 42–54").]
#rail[
  Một con vi điều khiển mua về chưa chạy được ngay. Nó cần nguồn sạch, một nhịp tim (clock), một tín hiệu bắt đầu (reset), và một chỉ dẫn "chạy chương trình nào" (boot). Cụm mạch lo những việc này gọi là *hệ tối thiểu* (minimum system). Gặp bất kỳ board STM32 nào, hãy tìm chín thứ này trước.
]

#sec(2, "Tụ decoupling: bình nước đặt sát người khát")
#rail[
  Bên trong U1 có hàng triệu khóa đóng cắt theo nhịp 168 MHz. Mỗi nhịp là một ngụm dòng rất ngắn. Dây từ LDO tới chip có điện cảm, và điện cảm cản mọi thay đổi nhanh. LDO cũng không phản ứng kịp trong vài nano giây.

  Vì thế mỗi chân nguồn có một tụ nhỏ bên cạnh, thường là 100 nF. Nó cấp ngụm dòng đó rồi từ từ nạp lại. Tụ kiểu này gọi là *tụ decoupling*. Công thức của ST: mỗi chân VDD một tụ 100 nF, cả chip thêm một tụ 4,7 tới 10 µF #c("an4488", p: "tr. 9"), đặt sát chân hoặc ngay mặt sau bên dưới chân #c("an4488", p: "tr. 37").
]
#hinh("t-dec")[Cùng một con tụ, đặt xa và đặt gần. Hình minh họa, không theo tỉ lệ.]
#muc("Vì sao khoảng cách quan trọng hơn giá trị")
#rail[
  Dây dài thêm 1 mm thì thêm khoảng 0,5 tới 1 nH. Điện áp sụt trên dây là $V = L times (Delta I) / (Delta t)$. Lấy ngụm dòng 50 mA trong 1 ns đi qua 10 nH:
  $ V = 10 "nH" times (50 "mA") / (1 "ns") = 0,5 "V" $
  Nửa vôn trên nguồn 3,3 V là đủ để chip đọc nhầm. Cũng ngụm dòng đó đi qua 2 nH thì chỉ sụt 0,1 V. Đổi tụ 100 nF thành 1 µF không cứu được con tụ đặt xa. Đặt gần thì cứu được.

  Ví dụ trên dùng số tròn để thấy độ lớn. Trên board bốn lớp, hai mặt phẳng nguồn và GND ở bên trong còn giúp thêm một phần nữa.
]
#bang((auto, auto, 1.5fr), ("Giá trị", "Gọi là", "Lo việc gì"),
  [10 nF], [tụ nhỏ], [Ngụm rất nhanh, cho phần analog VDDA],
  [100 nF], [tụ tiêu chuẩn], [Một con cho mỗi chân VDD],
  [1 tới 10 µF], [tụ gom (bulk)], [Thay đổi chậm hơn: cả chip thức dậy, OLED bật sáng])

#sec(3, "VCAP: nguồn của riêng lõi")
#rail[
  Lõi tính toán của STM32F407 không chạy bằng 3,3 V mà bằng *1,2 V*. Chip có sẵn một LDO bên trong để tạo 1,2 V. LDO nào cũng cần tụ ngõ ra, và ST bắt người dùng đặt tụ đó bên ngoài, ở chân VCAP_1 và VCAP_2: mỗi chân *2,2 µF* #c("stm", p: "tr. 68").
]
#canhbao(label: "Lỗi hay gặp nhất với STM32F4")[VCAP *không phải* chân nguồn vào. Nối nó vào 3,3 V là đưa 3,3 V vào lõi 1,2 V và hỏng chip. Quên tụ VCAP thì chip không khởi động, và không báo lỗi gì.]

#sec(4, "VDDA và VREF+: cây thước của ADC")
#rail[
  ADC đo bằng cách so điện áp vào với VREF+. Nếu VREF+ gợn 1 % thì mọi số đo lệch 1 %, dù cảm biến hoàn hảo. Vì vậy VDDA và VREF+ cần nguồn sạch hơn các chân số. Datasheet khuyên đặt 1 µF song song 10 nF sát hai chân này #c("stm", p: "tr. 122"). Tài liệu hướng dẫn phần cứng thì ghi 1 µF với 100 nF #c("an4488", p: "tr. 9"). Điểm chung là *phải có 1 µF*.

  Nhiều board còn đặt một *ferrite bead* giữa 3,3 V và VDDA. Nó gần như trong suốt với DC nhưng cản nhiễu cao tần. Board này nối thẳng, chấp nhận được vì hai kênh ADC chỉ đọc biến trở.
]

#sec(5, "Reset và BOOT0")
#rail[
  *NRST* kéo xuống 0 thì chip khởi động lại. Bên trong đã có điện trở kéo lên khoảng 40 kΩ #c("stm", p: "tr. 103"), nên bên ngoài chỉ cần nút SW1 và tụ C3 100 nF để gai nhiễu không bấm nút thay mình.

  *BOOT0* được đọc đúng một lần ngay sau reset để quyết định chạy từ đâu #c("stm", p: "tr. 22"):
]
#bang((auto, auto, 1.6fr), ("BOOT0", "BOOT1", "Chip chạy từ đâu"),
  [*0*], [bất kỳ], [*Flash*, tức chương trình của bạn. Board này luôn ở đây vì R1 kéo xuống GND],
  [1], [0], [Bootloader của ST, để nạp qua UART hay USB khi không có ST-LINK],
  [1], [1], [RAM, hiếm khi dùng])
#hieusau[Chân BOOT0 thả nổi thì lúc nhận 0, lúc nhận 1, và board "hôm chạy hôm không". R1 chỉ giá vài đồng nhưng loại bỏ hẳn kiểu lỗi khó tìm đó. Mọi chân quyết định trạng thái khởi động đều nên có điện trở kéo.]
#soat([Mỗi chân VDD có một tụ 100 nF riêng], [VCAP_1, VCAP_2 có 2,2 µF, không nối 3,3 V], [VDDA, VREF+ có 1 µF và 10 nF], [NRST có tụ, BOOT0 có điện trở kéo], [Mọi chân VSS đều xuống GND bằng via riêng], [Có ít nhất một đường nạp: SWDIO, SWCLK, GND])

// ---------------------------------------------------------------- 01.3
#lesson("01.3", "Thạch anh và cây clock", "Nhịp tim của board, và cách 8 MHz trở thành 168 MHz")
#sec(1, "Vì sao cần thạch anh")
#rail[
  STM32 có sẵn một bộ dao động bên trong (HSI), sai số khoảng 1 %. Nháy LED thì thừa. Nhưng hai node CAN phải đếm thời gian gần như giống hệt nhau, sai cỡ 0,5 % là bắt đầu rủi ro. Thạch anh sai chỉ vài chục phần *triệu*, tốt hơn hàng trăm lần.

  Thạch anh là một lát tinh thể. Đặt điện áp thì nó co giãn, và nó chỉ thích rung ở một tần số. Bộ khuếch đại trong chip đẩy nó rung, rồi nghe lại chính nhịp rung đó.
]
#hinh("t-xtal")[Mạch dao động Pierce. Chip có sẵn bộ khuếch đại và điện trở 200 kΩ #c("stm", p: "tr. 86"). Người vẽ board lo thạch anh, hai tụ và đường đồng.]

#sec(2, "Chọn hai con tụ")
#rail[
  Nhà sản xuất chỉnh thạch anh để nó rung đúng tần số khi nhìn thấy một điện dung nhất định, gọi là *tụ tải* $C_L$. Thạch anh của board có $C_L$ = 12 pF, chính là số 12 trong mã ECS-80-*12*-30 #c("ecs", p: "tr. 1"). Từ hai đầu thạch anh nhìn ra, hai nhánh tụ mắc nối tiếp qua GND:
  $ C_L = (C_1 times C_2) / (C_1 + C_2) $
  Mỗi nhánh gồm tụ trên board, điện dung chân IC và điện dung dây đồng. Với Y1: 16 + 5 + 1,4 = 22,4 pF và 16 + 5 + 2,8 = 23,8 pF, ra *11,5 pF*. Gần đúng 12.
]
#bang((1fr, auto, auto, 1.4fr), ("Thạch anh", "Tụ", "Tụ tải tính được", "Nhận xét"),
  [Y1, cho STM32], [C19, C20 = 16 pF], [11,5 pF], [Khớp 12 pF],
  [Y2, cho MCP2515], [C38, C39 = 22 pF], [15,2 pF], [Dư 3 pF. Chạy chậm đi cỡ vài chục phần triệu, CAN không để ý])
#rail[Con số 5 pF cho mỗi chân IC là *giả thiết*. 22 pF của Y2 đúng bằng giá trị Microchip đã thử với một thạch anh 8 MHz #c("mcp", p: "tr. 56"), nhưng họ dặn phải chỉnh lại theo thạch anh mình dùng. Điện dung dây tính từ chiều dài đường đồng thật. Muốn Y2 cũng khớp thì đổi C38, C39 thành 15 hoặc 16 pF, tiện thể BOM bớt được một mã.]

#sec(3, "Chip có đẩy nổi thạch anh không")
#rail[
  Thạch anh có điện trở nội (ESR). ESR càng lớn thì càng khó đẩy. Bộ khuếch đại trong STM32F407 có độ mạnh $g_m$ = 5 mA/V #c("stm", p: "tr. 86"). ST khuyên lấy dư ít nhất 5 lần #c("an2867", p: "tr. 13, 14"). Mức cần thiết là:
  $ g_"cần" = 4 times "ESR" times (2 pi f)^2 times (C_0 + C_L)^2 $
  Hãng ECS ghi ở 8 MHz: ESR tối đa 100 Ω, $C_0$ tối đa 5 pF #c("ecs", p: "tr. 1"). Lấy $C_L$ = 11,5 pF thì $g_"cần"$ = *0,28 mA/V*. Chip có 5 mA/V, tức *dư 18 lần*. Theo tính toán, Y1 khởi động thoải mái kể cả với con thạch anh kém nhất mà hãng cho phép.
]

#sec(4, "Cây clock: nhân lên rồi chia ra")
#hinh("t-clk")[Một cấu hình clock đạt tốc độ tối đa. Giới hạn 42 và 84 MHz theo #c("stm", p: "tr. 22").]
#rail[
  *PLL* là mạch nhân tần số: nó chỉnh bộ dao động riêng của mình sao cho cứ 336 nhịp của nó thì khớp 1 nhịp mẫu. Từ 168 MHz, các bộ chia đưa nhịp chậm hơn tới từng nhóm ngoại vi.

  Nhớ một con số cho bài sau: *CAN1 chạy bằng 42 MHz*.
]
#nho[Ba ký hiệu HSE, HSI, PLL gặp suốt trong CubeMX. HSE là thạch anh *bên ngoài*, HSI là bộ dao động *bên trong*, PLL là bộ *nhân*. Firmware của board này nên chọn HSE 8 MHz làm gốc, vì CAN cần.]

// ---------------------------------------------------------------- 01.4
#lesson("01.4", "USB-C và sáu đường nguồn", "Cắm cáp vào là có điện? Với USB-C thì chưa chắc")
#sec(1, "Hai điện trở 5,1 kΩ làm gì")
#rail[
  Cổng USB-A cũ luôn có 5 V. Cổng USB-C thì *không*: nguồn chỉ bật 5 V khi biết chắc đầu kia có thiết bị cần điện. Nó biết qua chân *CC*. Phía nguồn kéo CC lên qua Rp. Phía thiết bị kéo CC xuống GND qua *Rd = 5,1 kΩ*. Nguồn thấy điện áp CC tụt xuống đúng mức thì mới đóng điện #c("slyy", p: "tr. 4, 11").
]
#hinh("t-usb", width: 88%)[Chân CC quyết định có điện hay không. Board có R26 và R27, mỗi chân CC một con.]
#canhbao(label: "Lỗi kinh điển của board USB-C")[Quên hai điện trở này thì board vẫn chạy với cáp *A sang C*, vì đầu A luôn có 5 V. Tới khi cắm cáp *C sang C* thì im lặng hoàn toàn. Nối chung CC1 với CC2 vào một con 5,1 kΩ cũng là lỗi, một số cáp sẽ không nhận. Board này làm đúng: hai chân, hai điện trở riêng.]
#rail[J5 là loại *chỉ có nguồn*, sáu chân, không có dây dữ liệu. Chân VBUS của nó chịu được 3 A #c("gct", p: "mục 4.1"), dư xa so với cầu chì F1. Muốn nạp chương trình thì dùng cổng USB của ST-LINK U10.]

#sec(2, "Sáu đường nguồn, một GND")
#hinh("t-rails", width: 88%)[Ai nuôi ai. Số dòng tối đa theo datasheet từng LDO #c("ap", p: "tr. 1") #c("tlv", p: "tr. 1") #c("xc").]
#bang((auto, auto, 1.2fr, 1.5fr), ("Đường", "Điện áp", "Nuôi", "Vì sao cần riêng"),
  [`+5VP`], [khoảng 4,65 V], [Ngõ vào ba LDO], [Sau cầu chì và diode, sạch lỗi cắm nhầm],
  [`+3.3V`], [3,3 V], [Gần như mọi thứ], [Nguồn chính],
  [`+3V0`], [3,0 V], [Logic OLED, U7], [Đảm bảo không vượt mức của chip điều khiển OLED],
  [`+3V8`], [3,8 V], [Mạch bơm áp của OLED], [Bộ bơm cần cao hơn 3,5 V #c("ssd")],
  [`PI_3V3`], [3,3 V], [U11, U12], [Từ Raspberry Pi, để node Pi sống độc lập],
  [Pin BT1], [3 V], [Riêng U14], [Giữ giờ khi rút điện])

#sec(3, "F1 và D1: hai người gác cổng")
#rail[
  *F1* là cầu chì tự phục hồi (PTC). Nguội thì điện trở nhỏ. Dòng quá 1 A thì nó nóng lên, điện trở tăng vọt và gần như ngắt mạch. Để nguội thì nó trở lại. Nó giữ được 0,5 A liên tục ở 23 °C #c("mf", p: "tr. 1"), vừa bằng mức một cổng USB 2.0 cho phép #c("slyy", p: "tr. 2").

  *D1* là diode Schottky, chặn dòng chạy ngược từ board ra cổng USB. Nó ăn mất khoảng 0,3 V #c("ss14").
]

#muc("Cộng thử: còn đủ áp cho LDO 3,8 V không")
#bang((1.6fr, auto, auto), ("", "Thường gặp", "Xấu nhất"),
  [USB-C cấp], [5,0 V], [4,75 V],
  [F1, 0,25 A qua 0,15 tới 1 Ω #c("mf", p: "tr. 1")], [− 0,04 V], [− 0,25 V],
  [D1], [− 0,3 V], [− 0,4 V],
  [*Còn lại ở `+5VP`*], [*4,65 V*], [*4,1 V*],
  [Dư cho U8 (3,8 V)], [0,85 V], [*0,3 V*],
  [Dư cho U5 (3,3 V)], [1,35 V], [0,8 V])
#rail[U5 thoải mái. U8 thì sát: trường hợp xấu nhất chỉ dư 0,3 V. OLED dùng ít dòng nên vẫn đủ, nhưng đây là đường nguồn đầu tiên cần đo nếu màn hình mờ khi cắm vào một cổng USB yếu.]

#muc("LDO U5 nóng bao nhiêu")
#bang((1.5fr, auto, 1.5fr), ("Tải trên 3,3 V", "Dòng", "Lấy từ đâu"),
  [STM32 ở 168 MHz, bật hết ngoại vi], [93 mA], [#c("stm", p: "tr. 71")],
  [U4 khi đẩy bus], [50 mA], [17 mA cho chip #c("hvd", p: "tr. 7"), 33 mA chạy qua 60 Ω],
  [Flash khi ghi], [25 mA], [#c("w25", p: "tr. 62")],
  [Sáu LED, cảm biến, điện trở kéo], [12 mA], [Tính],
  [*Cộng*], [*180 mA*], [Cùng lúc, gần như không bao giờ xảy ra])
#rail[
  Nhiệt: (4,65 − 3,3) × 0,18 = *0,24 W*. Vỏ SOT-23-5 nóng thêm 184 °C cho mỗi watt #c("ap", p: "tr. 3"), vậy nóng thêm khoảng *45 °C*. Ở phòng 30 °C là 75 °C: sờ rất nóng nhưng còn cách xa mức 125 °C. Con số thật sẽ thấp hơn vì vùng đồng quanh U5 kéo bớt nhiệt.
]

// ---------------------------------------------------------------- 01.5
#lesson("01.5", "I²C", "Ba con chip dùng chung hai sợi dây")
#sec(1, "Hai dây, mỗi con chip một số nhà")
#hinh("t-i2c")[Bus I²C1 của board. Địa chỉ do cách nối chân quyết định, trừ DS3231 là cố định.]
#rail[
  *SDA* chở dữ liệu, *SCL* đánh nhịp. STM32 là chủ bus: nó gọi địa chỉ, con chip nào đúng địa chỉ thì trả lời. Hai con chip trùng địa chỉ thì cùng trả lời một lúc và dữ liệu hỏng. Vì vậy chân chọn địa chỉ phải nối hẳn vào GND hoặc 3,3 V, không được thả nổi.
]
#bang((auto, auto, 1.3fr, auto), ("Chip", "Địa chỉ", "Chân quyết định, trên board này", "Nếu nối ngược lại"),
  [U2 BMP280], [`0x76`], [SDO nối GND; CSB nối 3,3 V để chọn I²C #c("bmp", p: "tr. 28")], [`0x77`],
  [U3 TMP102], [`0x48`], [ADD0 nối GND #c("tmp", p: "tr. 11")], [`0x49`],
  [U14 DS3231], [`0x68`], [Cố định trong chip #c("ds3")], [])

#sec(2, "Vì sao phải có điện trở kéo lên")
#rail[
  Chân I²C chỉ biết kéo dây *xuống* GND hoặc *thả ra*. Nó không đẩy lên được. Kiểu chân này gọi là _open-drain_. Cái lợi: hai con chip cùng nói cũng không chập nguồn. Cái giá: phải có điện trở R2, R3 kéo dây về 3,3 V khi không ai kéo xuống.
]
#hinh("t-rise")[Điện dung dây làm sườn lên bị cong. Điện trở lớn thì cong nhiều.]

#sec(3, "Chọn điện trở: bị kẹp giữa hai giới hạn")
#rail[
  *Không được quá lớn.* Dây và chân chip có điện dung $C_b$. Điện trở nạp cho tụ này nên sườn lên mất thời gian $t_r = 0,8473 times R times C_b$ #c("slva", p: "tr. 3"). Chế độ 400 kHz cho tối đa 300 ns.

  *Không được quá nhỏ.* Khi kéo xuống, chip phải nuốt hết dòng qua điện trở, chuẩn chỉ bảo đảm 3 mA. Suy ra $R > (3,3 - 0,4) / 3 "mA" approx 970 Ω$.
]
#bang((1.3fr, auto, auto, auto), ("Board này: 51 pF", "2,2 kΩ", "4,7 kΩ (đang dùng)", "10 kΩ"),
  [Thời gian sườn lên], [95 ns], [*203 ns*], [432 ns],
  [Chạy 100 kHz (cho 1000 ns)], [Được], [*Được*], [Được],
  [Chạy 400 kHz (cho 300 ns)], [Được], [*Được*], [Không])
#hieusau(label: "51 pF ở đâu ra")[Bốn con chip, mỗi chân lấy trần 10 pF là 40 pF. Dây SDA dài tổng cộng 96 mm, mỗi mm khoảng 0,12 pF, thêm 11 pF. Với 4,7 kΩ, bus chịu được tối đa 75 pF ở 400 kHz. Gắn thêm cảm biến qua dây rời 20 cm là vượt ngay, lúc đó hạ về 100 kHz hoặc giảm điện trở.]

// ---------------------------------------------------------------- 01.6
#lesson("01.6", "SPI và dịch mức", "Nhanh hơn I²C vài chục lần, đổi lại tốn dây hơn")
#sec(1, "Bốn loại dây")
#hinh("t-spi", width: 94%)[Hai thiết bị trên SPI1. Ai được kéo CS xuống 0 thì người đó nghe.]
#rail[
  *SCK* đánh nhịp, *MOSI* đi từ chủ tới thiết bị, *MISO* đi ngược lại, *CS* (chip select) chọn người nghe. SPI không dùng địa chỉ: mỗi thiết bị có một dây CS riêng. Chân SPI *đẩy được cả hai chiều* nên sườn dốc, chạy được hàng chục MHz.
]
#bang((1fr, 1.2fr, 1.2fr), ("", "I²C", "SPI"),
  [Số dây cho 2 thiết bị], [2], [5 (SCK, MOSI, MISO, hai CS)],
  [Chọn thiết bị], [Địa chỉ trong dữ liệu], [Dây CS riêng],
  [Tốc độ hay gặp], [0,1 tới 0,4 MHz], [1 tới 40 MHz],
  [Hợp với], [Cảm biến, đồng hồ: ít byte], [Màn hình, Flash: nhiều byte])

#muc("Một khung ảnh mất bao lâu")
#rail[
  OLED 128 × 64 điểm, mỗi điểm 1 bit, tức 1024 byte. Qua I²C 400 kHz mỗi byte tốn 9 nhịp: khoảng *23 ms*. Qua SPI 5,25 MHz: khoảng *1,6 ms*. Đó là lý do màn hình đi SPI chứ không đi I²C.
]

#sec(2, "Hai thiết bị, hai tốc độ")
#rail[
  SPI1 lấy nhịp 84 MHz rồi chia cho 2, 4, 8, 16… OLED nhận tối đa 10 MHz #c("ssd"). Chia 8 ra 10,5 MHz, *vượt một chút*. Chia 16 ra 5,25 MHz, an toàn. Flash thì nhanh hơn nhiều, lệnh đọc thường cũng chịu được 50 MHz #c("w25", p: "tr. 60"), có thể để chia 4 (21 MHz). Firmware đổi bộ chia mỗi khi đổi thiết bị.
]
#canhbao[Hai CS không bao giờ được cùng ở mức 0. Lúc STM32 vừa bật, các chân chưa được cấu hình và thả nổi. Vì vậy `OLED_CS` có R10 và `FLASH_CS` có R25 kéo lên 3,3 V, để cả hai thiết bị đều "bịt tai" cho tới khi chương trình chạy.]

#sec(3, "U7 đứng giữa để làm gì")
#rail[
  Phần logic của OLED chạy 3,0 V. STM32 phát ra 3,3 V. Đưa tín hiệu cao hơn nguồn của chip nhận thì dòng có thể chui ngược vào nguồn qua diode bảo vệ. U7 là một con đệm nuôi bằng 3,0 V: ngõ vào chịu tới 5,5 V dù nguồn thấp hơn #c("lvc", p: "tr. 1, 6"), ngõ ra chỉ lên tới 3,0 V. Nó trễ chừng 5 ns, không đáng kể.

  Năm tín hiệu đi qua U7: SCK, MOSI, CS, DC (phân biệt lệnh với dữ liệu ảnh) và RST. Chiều về không có, vì OLED không nói lại.
]

#sec(4, "Mode 0 hay mode 3: đọc bit lúc nào")
#hinh("t-mode")[Hai mode dùng được trên board này. Giống nhau ở điểm quan trọng nhất: đọc khi SCK đi lên.]
#rail[
  Hai bên phải thống nhất hai điều: lúc nghỉ SCK nằm ở mức nào (*CPOL*), và bit được đọc ở sườn thứ nhất hay thứ hai (*CPHA*). Ghép lại thành bốn mode, đánh số 0 tới 3.

  OLED và Flash trên board đều đọc dữ liệu ở *sườn lên* #c("ssd") #c("w25", p: "tr. 12"), nên chạy được với mode 0 hoặc mode 3. Chọn một mode cho cả hai thì firmware chỉ cần đổi tốc độ, khỏi đổi mode.
]
#bang((auto, auto, auto, 1.5fr), ("Mode", "CPOL", "CPHA", "OLED và Flash trên board"),
  [*0*], [0], [0], [*Được.* Nên chọn, vì là mặc định của đa số thư viện],
  [1], [0], [1], [Không: đọc ở sườn xuống, đúng lúc dữ liệu đang đổi],
  [2], [1], [0], [Không, cùng lý do],
  [*3*], [1], [1], [Được])
#nho(label: "Triệu chứng sai mode")[Flash trả về ID lệch đi một bit, ví dụ ra `0xDE` thay vì `0xEF`, hoặc OLED hiện nhiễu. Đo SCK và MOSI bằng logic analyzer rồi so với hình trên là biết ngay.]

// ---------------------------------------------------------------- 01.7
#lesson("01.7", "CAN: lớp vật lý", "Vì sao hai dây, vì sao 120 Ω, và dây nào được dài bao nhiêu")
#sec(1, "Nói bằng hiệu điện áp")
#hinh("t-candiff", width: 86%)[Nhiễu đẩy cả hai dây cùng lúc. Lấy hiệu thì nhiễu tự triệt tiêu.]
#rail[
  Bó dây trong xe nằm cạnh bugi, máy phát, motor. Một dây đơn sẽ bắt đủ thứ nhiễu. CAN dùng hai dây xoắn vào nhau nên nhiễu rơi vào cả hai gần như bằng nhau. Bên nhận chỉ nhìn *hiệu* CAN_H − CAN_L.

  Bus có hai trạng thái. *Dominant* (trội) là bit 0: bộ phát đẩy CAN_H lên và kéo CAN_L xuống, hiệu khoảng 2 V. *Recessive* (lặn) là bit 1: không ai đẩy, điện trở kéo hai dây về bằng nhau, quanh 2,3 V #c("hvd", p: "tr. 7"). Bên nhận coi trên 0,9 V là 0, dưới 0,5 V là 1.
]
#nho[Chỉ cần *một* node đẩy là cả bus thành 0. "Trội" nghĩa là vậy. Cả cơ chế xác nhận và tranh quyền ở bài sau đều dựa vào tính chất này.]

#sec(2, "Ai làm việc gì: controller và transceiver")
#bang((1fr, 1.3fr, 1.3fr), ("", "Node STM32", "Node Raspberry Pi"), iy: 4pt,
  [*Controller*: xếp khung, tính CRC, tranh quyền], [Có sẵn trong U1 (CAN1)], [U11 MCP2515, vì Pi không có CAN],
  [*Transceiver*: đổi 0/1 thành hai mức điện áp], [U4 SN65HVD230], [U12 SN65HVD230],
  [Nguồn], [`+3.3V` của board], [`PI_3V3` từ Pi],
  [Clock], [Y1, chia từ 42 MHz], [Y2 8 MHz])
#rail[Rút nguồn một bên thì sao? Transceiver này khi mất nguồn sẽ tự thả bus ra ở trở kháng cao #c("hvd", p: "tr. 20"). Node còn lại vẫn nói chuyện được với máy tính qua J3.]

#sec(3, "120 Ω ở hai đầu dây")
#rail[
  Tín hiệu chạy trên cáp như sóng trên dây thừng. Tới đầu dây hở, sóng dội ngược lại và chồng lên bit kế tiếp. Gắn ở mỗi đầu một điện trở *bằng trở kháng của cáp* (120 Ω) thì sóng bị nuốt hết, không dội #c("slla", p: "tr. 6–7"). Hai con song song cho 60 Ω: đó là con số cần thấy khi đo giữa CAN_H và CAN_L lúc tắt nguồn.
]
#hinh("t-canterm")[Ba tình huống với JP1 và JP2. Quy tắc chỉ có một: cả bus có đúng hai điện trở, ở hai đầu xa nhất.]

#sec(4, "Nhánh rẽ được dài bao nhiêu")
#rail[
  Mỗi node nối vào bus bằng một đoạn nhánh, gọi là *stub*. Stub không có điện trở cuối nên cũng dội sóng. Nếu nó đủ ngắn thì sóng dội về kịp trước khi sườn tín hiệu kết thúc, và không ai thấy. TI khuyên giữ stub dưới 1/3 chiều dài tới hạn #c("slla", p: "tr. 9"). Chuẩn ISO 11898 đặt trần 0,3 m ở 1 Mbps #c("hvd", p: "tr. 28").
]
#hinh("t-stub")[Thang đo chiều dài, chia theo bội 10. Đường CAN trên board ngắn hơn giới hạn khoảng mười lần.]
#rail[Nhờ vậy, cặp CAN trên board không cần đạt đúng 120 Ω vi sai. Tính ra nó chỉ khoảng 77 Ω, và ở độ dài 30 mm điều đó không gây hại. Bài 03.7 sẽ quay lại.]

#sec(5, "Chân Rs: chọn sườn dốc hay êm")
#bang((auto, auto, 1.6fr), ("Nối Rs", "Sườn", "Dùng khi nào"),
  [*GND*], [Dốc nhất, khoảng 25 ns], [*Board này.* Chạy được tới 1 Mbps, phát nhiễu nhiều hơn],
  [Qua 10 tới 100 kΩ xuống GND], [Êm hơn], [Bus chậm, cần giảm phát nhiễu],
  [3,3 V], [Ngừng phát], [Ngủ, chỉ nghe])
#rail[Nguồn: #c("hvd", p: "tr. 4–5, 8, 20"). Chừa chỗ cho một điện trở thay vì nối cứng Rs xuống GND thì sau này chỉnh được độ dốc mà không phải làm lại board.]

// ---------------------------------------------------------------- 01.8
#lesson("01.8", "CAN: khung tin và thời gian bit", "Ai được nói trước, và đọc mỗi bit vào lúc nào")
#sec(1, "Một khung tin")
#hinh("t-frame")[Khung CAN 2.0A, ID 11 bit #c("sloa", p: "tr. 3–5"). Một khung 8 byte dài 108 bit, chưa tính bit chèn và 3 bit nghỉ sau khung.]
#rail[
  CAN *không có địa chỉ người nhận*. ID nói đây là loại tin gì, ví dụ `0x120` là nhiệt độ. Node nào quan tâm thì nhận.

  Sau phần CRC, người gửi thả bus lên 1 rồi chờ. Bất kỳ node nào nhận đúng đều kéo xuống 0. Đó là bit *ACK*. Không ai kéo thì người gửi coi là lỗi và gửi lại mãi. Đây chính là lý do một node đứng một mình không gửi được.
]
#hieusau(label: "Bit chèn (bit stuffing)")[CAN không có dây clock, các node tự chỉnh đồng hồ theo mỗi lần bus đổi mức. Gửi một dãy dài toàn 0 thì không có gì để chỉnh. Vì vậy cứ 5 bit giống nhau liên tiếp, bộ phát chèn thêm một bit ngược lại, bộ nhận bỏ nó đi #c("sloa", p: "tr. 6").]

#sec(2, "Hai node cùng nói: ID nhỏ thắng")
#hinh("t-arb")[STM32 gửi `0x120`, Pi gửi `0x128` cùng lúc. Bit 0 trội nên `0x120` đi tiếp.]
#rail[
  Cả hai vừa gửi vừa nghe. Ai gửi 1 mà nghe thấy 0 thì biết có người ưu tiên cao hơn, và im lặng. Tin thắng *không bị hỏng, không phải gửi lại*. Đó là điểm CAN hơn hẳn Ethernet đời đầu. Khi thiết kế ID, hãy cho tin khẩn cấp số nhỏ.
]

#sec(3, "Chia một bit thành nhiều lát")
#hinh("t-bit")[Cùng 500 kbps nhưng hai controller chia lát khác nhau. Chúng vẫn hiểu nhau vì độ dài bit và điểm đọc gần như trùng.]
#rail[
  Mỗi bit được chia thành nhiều lát nhỏ gọi là *tq* (time quantum). Mức trên bus được đọc ở một thời điểm gọi là *điểm đọc* (sample point), thường đặt quanh 75 tới 80 % để sóng kịp ổn định #c("slla", p: "tr. 11").
]
#bang((1.1fr, 1.2fr, 1.2fr), ("500 kbps", "STM32", "MCP2515"),
  [Nhịp vào], [42 MHz], [8 MHz],
  [Chia], [6, ra 7 MHz, tq = 143 ns], [2 × (BRP + 1) = 2, ra 4 MHz, TQ = 250 ns],
  [Số lát], [1 + 10 + 3 = 14], [1 + 2 + 3 + 2 = 8],
  [Điểm đọc], [11 / 14 = 78,6 %], [6 / 8 = 75 %],
  [Trong phần mềm], [Prescaler 6, BS1 10, BS2 3, SJW 1], [Linux tự tính khi khai `oscillator=8000000`])
#canhbao(label: "Board này không chạy được 1 Mbps")[
MCP2515 luôn chia thạch anh cho ít nhất 2. Y2 8 MHz cho lát ngắn nhất 250 ns. Ở 1 Mbps một bit dài 1 µs, chỉ còn *4 lát*. Một bit hợp lệ của MCP2515 cần tối thiểu *5 lát*: đoạn đồng bộ 1, truyền 1, pha một 1, pha hai 2 #c("mcp", p: "tr. 40"). Vậy trần thực tế của node Pi là *500 kbps*. \
Muốn 1 Mbps thì đổi Y2 thành 16 MHz và khai lại `oscillator=16000000`. Footprint giữ nguyên.]
#rail[500 kbps là tốc độ phổ biến của mạng CAN chính trên ô tô, nên giới hạn này không làm hỏng mục đích của board. Nhưng phải biết để khỏi mất một buổi tối đi tìm lỗi.]

// ---------------------------------------------------------------- 01.9
#lesson("01.9", "ADC, đồng hồ thực và SWD", "Ba mảnh ghép cuối của phần lý thuyết")
#sec(1, "ADC: múc một gáo nước từ cái bể")
#hinh("t-adc")[Đường IAT từ biến trở tới ADC. Kênh MAP giống hệt. Điện trở 6 kΩ và tụ 4 pF theo #c("stm", p: "tr. 118").]
#rail[
  Khi đo, ADC nối một tụ rất nhỏ (4 pF) vào chân rồi ngắt ra. Nguồn tín hiệu phải nạp đầy tụ đó trong khoảnh khắc nối. C22 đứng sẵn như một bể nước lớn nên chiếc gáo đầy ngay, dù biến trở có điện trở vài kΩ.

  R7 và C22 đồng thời là bộ lọc RC (#b1("01.4")). Tùy vị trí con chạy, tần số cắt từ 455 Hz tới 1592 Hz. Tay người vặn không nhanh hơn vài Hz nên không mất gì.
]
#muc("Từ số ADC ra nhiệt độ và áp suất")
#rail[
  ADC 12 bit cho số từ 0 tới 4095 ứng với 0 tới 3,3 V. Biến trở chỉ *giả* cảm biến, nên phép đổi sang °C hay kPa là do bạn tự quy ước trong firmware. Ví dụ: 0 tới 3,3 V ứng với 20 tới 250 kPa. Ghi quy ước này vào một chỗ duy nhất trong code.
]

#sec(2, "DS3231: đồng hồ có pin riêng")
#rail[
  STM32 cũng có đồng hồ bên trong, nhưng cần thêm thạch anh 32,768 kHz. DS3231 thì có sẵn thạch anh và bộ bù nhiệt trong vỏ, sai khoảng 2 phần triệu, tức chừng một phút mỗi năm #c("ds3"). Mất nguồn chính, nó tự chuyển sang pin CR2032.

  Chân INT/SQW phát ra sóng vuông 1 Hz khi được cấu hình. Board đưa nó tới LED D5: LED RTC nháy mỗi giây một lần nghĩa là đồng hồ đang chạy.
]

#sec(3, "SWD: nạp và soi chương trình bằng hai dây")
#rail[
  *SWD* (Serial Wire Debug) là cổng gỡ lỗi của mọi chip ARM Cortex-M: SWDIO chở dữ liệu, SWCLK đánh nhịp. Qua hai dây này máy tính nạp được Flash, dừng chương trình ở một dòng, và xem từng biến.

  Board có *hai đường nạp*: ST-LINK U10 hàn sẵn, và đầu cắm J2 cho bộ nạp ngoài. Hai bộ nạp cùng đẩy vào một dây thì đánh nhau. U9 giải quyết chuyện đó: nó là bốn công tắc điện tử, đóng lại chỉ khi U10 có điện.
]
#hinh("t-swd")[Công tắc U9 tự nghe theo nguồn USB của ST-LINK #c("tmux", p: "tr. 24").]
#nho[Cổng USB của ST-LINK *không nuôi board*. Nó chỉ nuôi chính nó. Muốn nạp thì cắm cả hai: J5 cho board có điện, và cổng của U10 để nói chuyện với máy tính.]

// =====================================================================  PHẦN 02
#part("02", "Đọc schematic", "Một sheet A2, 14 khung, đọc theo đường đi của điện rồi tới đường đi của dữ liệu", "p2", (
  ("02.1", "Toàn cảnh", "14 khung nằm đâu, đọc theo thứ tự nào"),
  ("02.2", "Nguồn và USB-C", "Từ cổng USB tới ba LDO"),
  ("02.3", "STM32 và những thứ quanh nó", "Lõi, reset, thạch anh, tụ"),
  ("02.4", "Hai node CAN", "U4 cho STM32, U11 và U12 cho Raspberry Pi"),
  ("02.5", "OLED và Flash", "Hai thiết bị SPI"),
  ("02.6", "Cảm biến, đồng hồ, nút và LED", "Những khối nhỏ"),
  ("02.7", "Nạp, gỡ lỗi và những điều cần biết", "U10, U9, J2; và 7 điểm dễ nhầm khi đọc lại")))

// ---------------------------------------------------------------- 02.1
#lesson("02.1", "Toàn cảnh", "Một tờ A2 thay cho nhiều sheet con", th: "p2", brk: false)
#sec(1, "Mười bốn khung")
#cat("root", 30, 16, 586, 392, marks: ((214, 27, "1"), (212, 169, "2"), (214, 88, "3"), (326, 155, "4"), (409, 134, "5"), (409, 198, "6"), (549, 27, "7"), (516, 134, "8"), (133, 293, "9"), (214, 309, "10"), (432, 286, "11"), (323, 271, "12"), (323, 332, "13"), (575, 263, "14")), width: 68%)[Sheet A2 thu nhỏ. Bản đầy đủ ở phụ lục D.]
#grid(columns: (1fr, 1fr), column-gutter: 12pt,
  bang((20pt, 1fr, auto), ("", "Khung", "Bài"), iy: 3.4pt, [1], [Nguồn], [02.2], [2], [USB-C], [02.2], [3], [Nạp và debug], [02.7], [4], [STM32], [02.3], [5], [Reset, boot, HSE], [02.3], [6], [Tụ cho MCU], [02.3], [7], [CAN controller của Pi], [02.4]),
  bang((20pt, 1fr, auto), ("", "Khung", "Bài"), iy: 3.4pt, [8], [CAN transceiver], [02.4], [9], [OLED], [02.5], [10], [RTC và Flash], [02.5, 02.6], [11], [Cảm biến I²C], [02.6], [12], [ADC], [02.6], [13], [Nút, LED RUN], [02.6], [14], [LED trạng thái], [02.6]))

#sec(2, "Một tờ lớn hay nhiều sheet nhỏ")
#doi("Một tờ A2, như board này", [Thấy hết trong một lần nhìn, in ra dán tường được. Không phải nhảy qua lại giữa các sheet. Hợp với board có nhiều khối nhỏ, độc lập.],
  "Nhiều sheet, như báo cáo 01", [Mỗi sheet một việc, dễ dùng lại cho board khác. Hợp với board có khối lớn và nhiều người cùng vẽ. Xem #b1("02.1").])
#rail[
  Trên tờ này các khung *không nối dây với nhau*. Chúng nối bằng *net label*: hai đầu dây cùng tên thì cùng một net. Muốn biết `SPI1_SCK` đi đâu, bấm vào nhãn rồi dùng lệnh tô sáng net, mọi chỗ cùng tên sẽ sáng lên.
]
#nho[Đọc một schematic lạ theo bốn bước: (1) tìm *nguồn vào* và các LDO, (2) tìm *MCU* và chín thứ tối thiểu, (3) đi theo từng *bus* ra ngoại vi, (4) cuối cùng mới tới LED, nút, đầu cắm.]

// ---------------------------------------------------------------- 02.2
#lesson("02.2", "Nguồn và USB-C", "Khung 1 và 2. Mọi thứ trên board bắt đầu từ đây", th: "p2")
#sec(1, "USB-C", sub: "khung 2")
#grid(columns: (50mm, 1fr), column-gutter: 12pt,
  [#sch("root", 146, 172, 216, 226, marks: ((157, 196, "1"), (199, 185.4, "2"), (192.9, 195, "3"))) #cap[J5, R26, R27.]],
  [#rail[
    #num(1) *J5*: cổng USB-C loại chỉ có nguồn. Không có chân D+, D−.

    #num(2) *VBUS* ra nhãn `+5V_IN`, sang khung nguồn.

    #num(3) *R26, R27* = 5,1 kΩ, mỗi chân CC một con. Nhờ hai con này mà củ sạc C mới bật 5 V (bài 01.4).

    Vỏ kim loại SHIELD nối thẳng GND.
  ]])

#sec(2, "Từ 5 V ra ba mức áp", sub: "khung 1")
#cat("root", 38, 23, 219, 84, marks: ((66, 42, "1"), (88.8, 42.5, "2"), (123.6, 43.6, "3"), (93.3, 57.2, "4"), (185.6, 43.2, "5"), (77.6, 61.8, "6")), width: 90%)[Khung nguồn.]
#chu([*F1* MF-MSMF050: cầu chì tự phục hồi 0,5 A], [*D1* SS14: chặn dòng chạy ngược ra USB], [*U5* AP2112K: 3,3 V, tối đa 600 mA], [*C7, C8* 4,7 µF: tụ vào và ra của U5], [*U6* TLV75530: 3,0 V cho logic OLED và U7], [*U8* XC6206: 3,8 V cho mạch bơm áp OLED])
#y4(
  ve: [Một đường 5 V đi qua F1, D1 rồi rẽ ra ba LDO song song.],
  cach: [Chân EN của U5 và U6 nối thẳng ngõ vào, tức là có điện là chạy. U8 không có chân EN.],
  chay: [Cắm J5, `+5VP` lên khoảng 4,65 V, ba LDO cùng lên trong vài trăm micro giây. LED D3 (PWR) sáng khi có 3,3 V.],
  so: [Mỗi LDO có tụ vào và tụ ra từ 1 µF trở lên như datasheet yêu cầu #c("tlv", p: "tr. 5") #c("ap", p: "tr. 1"). Tổng tụ gốm trên đường 5 V là 6,7 µF, dưới mức 10 µF mà chuẩn USB cho phép khi cắm nóng.])
#hieusau(label: "Hình thoi nhỏ trên dây là gì")[Đó là *PWR_FLAG*. ERC chỉ tin một net có nguồn khi có chân loại "power output" trên đó. Sau D1 thì KiCad không thấy nguồn nữa, nên người vẽ đặt cờ này để nói "ở đây có điện thật". Nó không có trên board.]

// ---------------------------------------------------------------- 02.3
#lesson("02.3", "STM32 và những thứ quanh nó", "Khung 4, 5 và 6. Đối chiếu với chín thứ tối thiểu ở bài 01.2", th: "p2")
#sec(1, "Lõi STM32", sub: "khung 4")
#grid(columns: (1.16fr, 1fr), column-gutter: 10pt,
  [#sch("root", 229, 23, 331, 120, marks: ((239, 62.3, "1"), (266, 45.7, "2"), (244.5, 74.3, "3"), (241, 78.8, "4"), (239, 84.5, "5"), (247.5, 92.8, "6"), (312, 32.5, "7"))) #cap[Nửa trên của U1.]],
  [#sch("root", 229, 160, 331, 222, marks: ((231.8, 193, "8"), (241.5, 202, "9"), (283, 212, "10"))) #cap[Nửa dưới của U1.]
  #rail[Chân không dùng có dấu *X* (no connect) để ERC biết là cố ý. Trong firmware nên đặt chúng về chế độ analog: tốn ít điện nhất và không thả nổi.]])
#chu(cols: 2, [*C36* ở chân VBAT. Board không nuôi VBAT bằng pin (giờ do U14 giữ), nên nối vào 3,3 V kèm 100 nF đúng như ST khuyên #c("an4488", p: "tr. 9")], [*VDD* sáu chân nối chung, *VDDA* chân 22], [*NRST*: nút SW1, C3, J2 và U9 cùng vào đây], [*BOOT0*: R1 kéo xuống], [*VREF+*: nối 3,3 V, thước đo của ADC], [*HSE_IN, HSE_OUT*: ra Y1], [*J2*: cổng nạp SWD ngoài, 5 chân], [*C1* 2,2 µF cho VCAP_1], [*C2* 2,2 µF cho VCAP_2], [*VSS, VSSA*: xuống GND])

#sec(2, "Reset, boot, thạch anh và tụ", sub: "khung 5 và 6")
#block(breakable: false, grid(columns: (1fr, 1fr), column-gutter: 10pt,
  [#sch("root", 338, 130, 414, 191, marks: ((360.7, 150.8, "1"), (374.5, 149.5, "2"), (392.6, 155, "3"), (370.7, 176.3, "4"), (350.8, 175, "5"), (378.4, 177, "6"))) #cap[Khung 5.]],
  [#sch("root", 338, 194, 414, 254, marks: ((341, 204.5, "1"), (344, 231.5, "2"), (373.4, 231.5, "3"), (358.6, 231.5, "4"))) #cap[Khung 6: tụ cho MCU.]]))
#rail[
  *Khung 5.* #num(1) SW1 nối NRST xuống GND khi bấm. #num(2) C3 100 nF lọc gai. #num(3) R1 10 kΩ giữ BOOT0 ở 0. #num(4) Y1 8 MHz. #num(5) #num(6) C19, C20 16 pF.

  *Khung 6.* #num(1) Sáu tụ 100 nF C9 tới C14, một con cho mỗi chân VDD. #num(2) C15 4,7 µF là tụ gom. #num(3) C17 1 µF và #num(4) C16, C18 100 nF.
]
#canhbao(label: "Schematic không nói tụ đứng ở đâu")[
Trên giấy, mười tụ này cùng nằm trong khung "MCU DECOUPLING", nối giữa `+3.3V` và GND. Trên board thì C16, C18 đứng cạnh cảm biến, C17 đứng cạnh Flash. Ngược lại, tụ C5, C6, C35, C36, C41, C42 vẽ ở khung khác lại đứng quanh U1.

Về điện thì chúng cùng net nên KiCad không báo gì. Người đặt linh kiện phải tự biết con nào của ai. Bài 03.3 đo lại toàn bộ. Cách phòng: *ghi tên chân ngay cạnh tụ trên schematic*, ví dụ "C12: U1.50".]

// ---------------------------------------------------------------- 02.4
#lesson("02.4", "Hai node CAN", "Khung 7 và 8. Cùng một loại transceiver, hai bộ điều khiển khác nhau", th: "p2")
#sec(1, "Node STM32", sub: "khung 8")
#grid(columns: (1.1fr, 1fr), column-gutter: 12pt,
  [#sch("root", 419, 130, 521, 222, marks: ((458.8, 177.5, "1"), (430.3, 177.8, "2"), (506.5, 167.5, "3"), (452.5, 212.5, "4"), (474.5, 212.5, "5"))) #cap[U4, J3 và điện trở cuối dây.]],
  [#rail[
    #num(1) *U4* SN65HVD230. Chân D nhận từ `CAN1_TX`, chân R trả về `CAN1_RX`. Không bắt chéo như UART: TX đi vào D, RX đi ra từ R.

    #num(2) Chân *Rs* nối GND: chế độ nhanh.

    #num(3) *J3*: CAN_H, CAN_L, GND ra ngoài. Dây GND này bắt buộc phải nối, vì hai đầu bus cần chung một mốc điện áp.

    #num(4) *R4* 120 Ω và #num(5) *JP1*: có jumper thì điện trở cuối dây được nối vào bus.
  ]])

#sec(2, "Node Raspberry Pi", sub: "khung 7")
#cat("root", 338, 23, 554, 116, marks: ((381, 46.5, "1"), (471, 55.3, "2"), (372, 99, "3"), (458.6, 97, "4"), (535.5, 73.5, "5"), (379.8, 37, "6"), (450.8, 42, "7"), (408, 91.3, "8")))[Khung CAN controller, toàn bộ ăn nguồn `PI_3V3`.]
#chu([*U11* MCP2515: nhận lệnh SPI từ Pi, xếp khung CAN], [*U12* SN65HVD230: transceiver thứ hai], [*Y2* 8 MHz và hai tụ 22 pF], [*R22*, *JP2*: điện trở cuối dây thứ hai], [*J4*: bảy dây sang Raspberry Pi], [*C37*: tụ vẽ cạnh U11], [*C40*: tụ vẽ cạnh U12], [*R19* kéo RESET lên, R20 kéo CS lên])
#muc("Nối J4 với Raspberry Pi")
#bang((auto, auto, auto, auto, auto, auto, auto, auto), ("Chân J4", "1", "2", "3", "4", "5", "6", "7"),
  [Tín hiệu], [3,3 V], [GND], [MOSI], [MISO], [SCLK], [CE0], [INT],
  [Chân Pi], [1], [6], [19], [21], [23], [24], [22],
  [Tên GPIO], [], [], [10], [9], [11], [8], [25])
#rail[
  Phía Pi, thêm một dòng vào `config.txt` để Linux nạp driver, rồi bật giao diện. Tên và tham số lấy từ danh sách overlay chính thức #c("ovl").
]
```
dtoverlay=mcp2515-can0,oscillator=8000000,interrupt=25
sudo ip link set can0 up type can bitrate 500000
```
#y4(
  cach: [Tụ C40 vẽ bên U12 và nằm ngay dưới bụng nó. Tụ C37 vẽ bên U11 nhưng đứng cách 11,5 mm vì quanh U11 hết chỗ. Xem bài 03.3.],
  chay: [Pi gửi khung qua SPI cho U11, U11 đẩy nối tiếp ra U12, U12 đẩy lên bus. U4 nghe thấy, CAN1 trong STM32 kiểm CRC rồi kéo bit ACK.],
  so: [Khai sai `oscillator` thì tốc độ sai đúng tỉ lệ đó. Khai 16 MHz trong khi thạch anh 8 MHz, bus chạy 250 kbps thay vì 500 và không ai hiểu ai.])

// ---------------------------------------------------------------- 02.5
#lesson("02.5", "OLED và Flash", "Khung 9 và nửa phải của khung 10. Hai thiết bị chung SPI1", th: "p2")
#sec(1, "U7 và các điện trở kéo", sub: "nửa trên khung 9")
#grid(columns: (1.15fr, 1fr), column-gutter: 12pt,
  [#sch("root", 38, 165, 138, 219.5, marks: ((74, 174.5, "1"), (118, 185, "2"), (70.5, 202, "3"), (51, 205, "4"))) #cap[Bộ đệm U7.]],
  [#rail[
    #num(1) *U7* SN74LVC541A, nuôi 3,0 V.

    #num(2) Năm ngõ ra có đuôi `_O`: cùng tín hiệu, nhưng mức 3,0 V.

    #num(3) Ba ngõ vào thừa và hai chân cho phép nối GND. *Ngõ vào CMOS không được thả nổi*, nếu không nó tự bật tắt và tốn dòng.

    #num(4) *R10, R11* kéo CS và RST của OLED lên.
  ]])
#sec(2, "Màn hình DS1", sub: "nửa dưới khung 9")
#cat("root", 38, 219.5, 138, 298, width: 78%, marks: ((45.4, 225.6, "1"), (43, 258, "2"), (94.8, 226, "3"), (114.3, 245, "4"), (60.3, 291, "5"), (85.5, 284, "6")))[DS1 là tấm kính OLED trần, 30 chân FPC. Chip điều khiển SSD1306 nằm trên kính.]
#chu([*DS1*: BS0, BS1, BS2 = 0 chọn SPI 4 dây #c("ssd")], [D2 thả nổi, D3 tới D7 nối GND theo yêu cầu của chế độ SPI], [*C26, C27*: tụ bay của mạch bơm áp], [*C28 tới C31*: tụ giữ áp cho VBAT, VDD, VCOMH, VCC], [*R12* 390 kΩ: đặt dòng sáng của điểm ảnh], [*R13, R14, R15*: giữ SCK, MOSI, DC ở 0 lúc mới bật])
#rail[
  Điểm ảnh OLED cần khoảng 7,5 V mới sáng, trong khi board chỉ có 3,8 V. Mạch bơm áp (_charge pump_) nạp tụ C26, C27 rồi xếp chồng chúng lên để ra áp cao hơn. Vì vậy quanh một tấm kính OLED luôn có một cụm tụ 1 µF tới 4,7 µF.
]

#sec(3, "Flash W25Q32", sub: "nửa phải khung 10")
#grid(columns: (1fr, 1fr), column-gutter: 12pt,
  [#sch("root", 139, 311, 218, 365, marks: ((189, 334.5, "1"), (156, 357, "2"), (213.8, 344, "3"))) #cap[U13, 32 Mbit, tức 4 MB.]],
  [#rail[
    #num(1) *U13* nhận SCK, MOSI thẳng từ STM32, không qua U7 vì nó chạy 3,3 V.

    #num(2) *R23, R24, R25* 10 kΩ kéo lên WP, HOLD và CS. Thả nổi HOLD thì Flash có lúc tự "tạm dừng".

    #num(3) *C41* vẽ cho U13.

    4 MB chứa được bao nhiêu? Mỗi bản ghi 32 byte, mỗi giây một bản: *36 giờ*. Flash chỉ xóa được theo cụm 4 KB và mỗi cụm chịu ít nhất 100 000 lần xóa #c("w25", p: "tr. 5"), nên hãy ghi xoay vòng cả chip thay vì ghi đè một chỗ.
  ]])

// ---------------------------------------------------------------- 02.6
#lesson("02.6", "Cảm biến, đồng hồ, nút và LED", "Khung 10 tới 14. Khối nhỏ nhưng nhiều chi tiết dễ quên", th: "p2")
#sec(1, "Hai cảm biến I²C", sub: "khung 11")
#cat("root", 335, 298, 437, 382, width: 84%, marks: ((374, 358, "1"), (343, 362.5, "2"), (428, 362.5, "3"), (417.5, 372, "4"), (433, 345.5, "5"), (407.5, 303, "6"), (397, 316, "7")))[U2 đo áp suất và nhiệt độ, U3 đo nhiệt độ.]
#chu([*U2* BMP280], [CSB nối 3,3 V: chọn I²C. SDO nối GND: địa chỉ `0x76`], [*U3* TMP102, sai số ±0,5 °C #c("tmp")], [ADD0 nối GND: địa chỉ `0x48`], [*R21* kéo chân ALERT lên, báo động khi quá nhiệt], [*R2, R3* 4,7 kΩ: kéo lên cho cả bus, chỉ cần một cặp], [*C4, C21* 100 nF (trên board, C4 đứng cạnh U4, xem bài 03.2), C5 10 nF])
#rail[Hai cảm biến cùng đo nhiệt độ thì để làm gì? Để so với nhau. Lệch quá 2 tới 3 °C nghĩa là một con đang bị linh kiện nóng bên cạnh làm sai, hoặc đã hỏng.]

#sec(2, "Đồng hồ DS3231", sub: "nửa trái khung 10")
#grid(columns: (1.25fr, 1fr), column-gutter: 12pt,
  [#sch("root", 38.5, 315, 136, 365, marks: ((78.6, 331, "1"), (43.4, 338, "2"), (116.5, 334.5, "3"), (110, 346, "4"))) #cap[U14 và pin BT1.]],
  [#rail[
    #num(1) *U14* DS3231SN. #num(2) *BT1* CR2032 vào chân VBAT. #num(3) *C42* vẽ cho VCC. #num(4) `RTC_SQW` ra LED D5, kéo lên bằng R33.

    Chân RST và 32KHZ không dùng nên để hở, đúng theo datasheet #c("ds3").
  ]])

#sec(3, "Hai biến trở", sub: "khung 12")
#cat("root", 226, 272, 328, 315, width: 88%, marks: ((228.8, 294.7, "1"), (255.2, 300.5, "2"), (261.8, 301.5, "3")))[Kênh IAT bên trái, kênh MAP bên phải.]
#rail[#num(1) *RV1* 10 kΩ là cầu chia áp chỉnh được, từ 0 tới 3,3 V. #num(2) *R7* 1 kΩ vừa lọc vừa hạn dòng nếu lỡ cấu hình chân thành ngõ ra. #num(3) *C22* là bể nước cho ADC (bài 01.9).]

#sec(4, "Nút và LED", sub: "khung 13 và 14")
#block(breakable: false, grid(columns: (1fr, .94fr), column-gutter: 12pt,
  [#sch("root", 226, 334, 328, 384, marks: ((264, 349, "1"), (284.5, 360.5, "2"), (257.8, 380, "3"), (309.8, 380, "4"))) #cap[Nút USER, MODE và LED RUN.]
  #rail[
    #num(1) R6, R9 kéo lên 10 kΩ. #num(2) SW2, #num(3) SW3: bấm là *0*, nhả là *1*.

    Không có tụ chống dội. Lá đồng trong nút nảy vài mili giây mỗi lần bấm, nên firmware phải đợi khoảng 10 tới 20 ms rồi đọc lại.

    #num(4) LED RUN: nhấp nháy khi chương trình còn sống.
  ]],
  [#sch("root", 450, 259, 580, 371, marks: ((546, 281.8, "1"), (546, 297.2, "2"), (546, 312.3, "3"), (546, 327.7, "4"), (546, 342.7, "5"), (546, 361, "6"))) #cap[Năm LED và điện trở kéo SQW.]]))
#bang((auto, auto, auto, 1.7fr), ("LED", "Màu", "Dòng", "Sáng khi"),
  [PWR (D3)], [xanh], [1,4 mA], [Có 3,3 V. Không cần chương trình],
  [RUN (D2)], [đỏ], [1,5 mA], [PD12 đảo mỗi 500 ms],
  [SENS (D4)], [vàng], [1,45 mA], [Đọc được cả hai cảm biến],
  [RTC (D5)], [đỏ], [0,8 tới 1,0 mA], [SQW xuống 0, tức nửa chu kỳ của sóng 1 Hz],
  [CAN (D6)], [xanh], [1,4 mA], [Vừa gửi hoặc nhận một khung],
  [LOG (D7)], [vàng], [1,45 mA], [Vừa ghi xong một bản ghi Flash])
#rail[Dòng lấy từ `docs/reports/LED_status.csv`, tính theo điện áp thuận của LED. Khoảng 1 mA là đủ sáng trong nhà và không làm nóng chân GPIO.]

// ---------------------------------------------------------------- 02.7
#lesson("02.7", "Nạp, gỡ lỗi và những điều cần biết", "Khung 3, và bảy điểm dễ nhầm khi mở lại board này sau vài tháng", th: "p2")
#sec(1, "Một công tắc cho hai bộ nạp", sub: "khung 3")
#cat("root", 38, 84, 219, 158, marks: ((73.5, 123, "1"), (137.2, 133.5, "2"), (193, 147.5, "3"), (98, 95.3, "4"), (168, 109.5, "5"), (183, 131, "6"), (122, 114, "7")))[Mạch nạp và debug.]
#chu([*U10* STLINK-V3MODS: bộ nạp thu nhỏ của ST #c("stl", p: "tr. 19, 20")], [*U9* TMUX1574: bốn công tắc, chung chân chọn SEL và chân cho phép EN], [*Q1A*: transistor đảo mức. Nửa còn lại Q1B không dùng nên nối tắt], [*R17* 47 kΩ: lấy 5 V của ST-LINK đưa vào cực B], [*R18* 100 kΩ: giữ Q1 tắt khi ST-LINK không có điện], [*R16* 10 kΩ: kéo EN lên, tức mặc định công tắc hở], [Kênh S4 đưa 3,3 V của board về `T_VCC`, để ST-LINK biết điện áp của chip cần nạp])
#muc("Vì sao phải có công tắc này")
#rail[
  Khi chưa cắm USB của ST-LINK, các chân ra của nó ở trạng thái *không đoán trước được*. ST yêu cầu board phải có mạch cách ly mọi tín hiệu trong trường hợp đó #c("stl", p: "tr. 10"). U9 và Q1 chính là mạch ấy: ST-LINK mất điện thì công tắc tự hở.
]
#muc("Q1 có dẫn đủ mạnh không")
#rail[
  Dòng vào cực B: (5 − 0,7) / 47 kΩ − 0,7 / 100 kΩ ≈ *84 µA*. Dòng cực C cần có: 3,3 / 10 kΩ = *0,33 mA*. Transistor chỉ cần khuếch đại 4 lần, trong khi BC847B có khoảng 150 tới 200 lần #c("bc", p: "tr. 2"). Nó dẫn bão hòa hoàn toàn, EN xuống sát 0.
]

#sec(2, "Bảy điểm dễ nhầm")
#bang((18pt, 1.1fr, 1.7fr), ("", "Điểm", "Cần nhớ"),
  [1], [USB của ST-LINK không nuôi board], [Phải cắm J5 thì board mới có điện],
  [2], [Trần CAN là 500 kbps], [Do Y2 8 MHz ở node Pi (bài 01.8)],
  [3], [U11, U12 chết khi chưa nối Pi], [Chúng ăn `PI_3V3` từ J4. Chưa có Pi thì cấp 3,3 V rời vào J4 chân 1 và 2],
  [4], [Y2 và Y1 cùng mã nhưng tụ khác nhau], [22 pF và 16 pF, không thay lẫn khi hàn],
  [5], [LED RTC sáng ngược], [Sáng khi chân SQW ở mức 0],
  [6], [Tụ trên giấy không đứng cạnh chip trên board], [Tra hình ở bài 03.3 trước khi dò lỗi nguồn],
  [7], [J3, J5 không có diode TVS], [Chạm tay vào GND trước khi cắm. Transceiver tự chịu ±16 kV theo mô hình cơ thể người #c("hvd", p: "tr. 6"), nhưng đường 5 V thì không có gì che])

// =====================================================================  PHẦN 03
#part("03", "Bố trí và đi dây", "117 footprint, 512 pad, 83 net, trên 25 cm²", "p3", (
  ("03.1", "Bài toán và bộ luật", "Diện tích có bao nhiêu, và luật phải đặt trước khi vẽ"),
  ("03.2", "Sáu bước đặt linh kiện", "Thứ tự, hướng của U1, và một chỗ va mà DRC không thấy"),
  ("03.3", "Tụ của ai đứng cạnh người đó", "Đo từng chân nguồn của U1, và chỗ tụ bị đổi chỗ"),
  ("03.4", "Thạch anh", "Vùng cấm và chiều dài dây"),
  ("03.5", "Bốn lớp và đường về", "Vì sao lớp GND phải liền"),
  ("03.6", "Thoát chân LQFP-100", "Dây nhỏ, via so le, thứ tự đi dây"),
  ("03.7", "Cặp CAN", "Hai dây đi cùng nhau từ J3 tới hai con chip"),
  ("03.8", "Nguồn và tín hiệu analog", "Dây to cho dòng, dây ngắn cho ADC"),
  ("03.9", "Kiểm tra", "Từ 10 chỗ hở ở A43 tới 0 ở A58"),
  ("03.10", "Nhận xét và bản sau", "Việc nên sửa, lắp ráp, bật điện lần đầu")))

// ---------------------------------------------------------------- 03.1
#lesson("03.1", "Bài toán và bộ luật", "Trước khi đặt con chip đầu tiên, phải biết mình có bao nhiêu chỗ", th: "p3", brk: false)
#sec(1, "Có bao nhiêu chỗ")
#hinh("b-place")[Vị trí thật của mọi linh kiện trên A58, tô màu theo khối chức năng.]
#bang((1.3fr, auto, 1.6fr), ("Con số", "A58", "Nghĩa là gì"),
  [Kích thước], [50 × 50 mm], [Bằng một cuốn sổ tay nhỏ gập đôi],
  [Footprint], [117], [47 dán mặt trước, 56 dán mặt sau, 14 loại chân cắm và lỗ vít],
  [Pad], [512], [Trung bình 20 pad mỗi cm²],
  [Dây], [3,4 m], [Trước 1,1 m, sau 1,2 m, In2 1,1 m, In1 không có],
  [Via], [283], [65 cho GND, 47 cho 3,3 V, còn lại cho tín hiệu])
#rail[
  Riêng OLED và ST-LINK đã chiếm gần 1000 mm² mặt trước, tức khoảng 40 %. Khay pin chiếm hơn 400 mm² mặt sau. Cách duy nhất để vừa là *dùng cả hai mặt* và *để linh kiện thấp nằm dưới linh kiện cao*.
]

#sec(2, "Đặt luật trước, vẽ sau")
#rail[
  Luật nằm ở hai chỗ. _Board Setup_ giữ các mức tối thiểu chung (#b1("04.2")). File `.kicad_dru` giữ các luật riêng mà bạn tự viết: máy sẽ canh giùm trong lúc vẽ.
]
#bang((1.3fr, auto, 1.6fr), ("Luật chung", "Giá trị", "Vì sao"),
  [Khe giữa hai đồng], [0,2 mm], [Xưởng phổ thông làm tốt, và vừa bằng khe giữa hai chân U1],
  [Đồng tới mép board], [0,5 mm], [Lưỡi cắt lệch cũng không chạm đồng],
  [Dây nhỏ nhất], [0,15 mm], [Đủ để dây 0,157 mm lách ra khỏi LQFP-100],
  [Via], [0,6 mm, lỗ 0,3 mm], [Cỡ không phải trả thêm tiền ở đa số xưởng],
  [Net class CAN_DIFF], [dây 0,2, khe 0,25 mm], [Giữ hai dây CAN đều nhau])
#muc("Ba kiểu luật riêng đáng học theo")
```
(rule "No_tracks_on_In1_GND_plane"
  (layer "In1.Cu")
  (constraint disallow track))
```
#rail[Cấm *mọi dây* trên lớp GND. Lỡ tay đi một đoạn trên In1, KiCad báo ngay. Nhờ luật này mà In1 của A58 có đúng 0 dây.]
```
(rule "Y1_outer_copper_quiet_area"
  (condition "A.intersectsArea('Y1_courtyard_plus_0p5')
     && A.NetName != '/HSE_IN' && A.NetName != '/HSE_OUT' && A.NetName != 'GND'")
  (constraint disallow track via))
```
#rail[Trong vùng mang tên `Y1_courtyard_plus_0p5`, chỉ dây của chính thạch anh và GND được vào.]
```
(rule "5V input minimum width"
  (condition "A.NetName == '/+5V_IN'")
  (constraint track_width (min 0.5mm) (opt 0.5mm)))
```
#rail[Dây nguồn vào không được nhỏ hơn 0,5 mm. `opt` là bề rộng KiCad tự chọn khi bạn bắt đầu kéo dây. Cú pháp theo #c("kipcb").]
#nho[Luật tự viết có giá trị hơn lời tự nhắc. Ba tháng sau bạn sẽ quên vì sao chỗ đó phải để trống, còn DRC thì không.]

// ---------------------------------------------------------------- 03.2
#lesson("03.2", "Sáu bước đặt linh kiện", "Đặt đúng thì dây tự ngắn. Đặt sai thì không đường dây nào cứu nổi", th: "p3")
#sec(1, "Trình tự")
#hinh("b-steps")[Sáu bước, mỗi bước vẽ mặt trước và mặt sau. Màu đậm là linh kiện vừa đặt, xám là đã có từ trước.]
#rail[Repo không ghi lại thứ tự tác giả đã đặt. Sáu bước trên là *trình tự sắp lại từ kết quả*, để bạn làm theo được khi vẽ board khác.]
#buoc(
  [*Những thứ không được chọn chỗ.* Lỗ vít ở bốn góc. Cổng USB phải sát mép. Nút, LED, màn hình phải ở chỗ tay và mắt tới được. Đặt xong thì *khóa lại* để không lỡ tay kéo đi.],
  [*Con chip nhiều chân nhất.* U1 đặt gần giữa những thứ nó nối tới, rồi xoay thử bốn hướng.],
  [*Những thứ đòi ở gần U1.* Tụ decoupling, VCAP, tụ reset, thạch anh. Đặt ngay lúc còn chỗ. Để sau cùng thì chỗ tốt đã mất.],
  [*Từng khối đi thành cụm.* CAN: transceiver đứng giữa MCU và J3, tín hiệu chạy một chiều, không vòng lại.],
  [*Nguồn theo đường dòng điện.* J5, F1, D1, tụ, LDO xếp đúng thứ tự trên schematic.],
  [*Còn lại.* Cảm biến ra góc xa chỗ nóng, rồi tới điện trở kéo và LED.])

#sec(2, "Xoay U1 cho đúng hướng")
#hinh("b-orient")[U1 trên A58 được xoay 180° so với hướng chân 1 ở góc trên trái.]
#rail[
  Đây là quyết định lời nhất trong cả board. Bốn nhóm chân của U1 nhìn thẳng về bốn nhóm bạn của nó. Xoay sai 90° thì gần như mọi dây phải vòng quanh chip, tốn thêm via và chỗ.

  Nếu xoay hướng nào cũng rối, hãy nghĩ tới việc *đổi chân*. STM32 cho chọn nhiều chân cho cùng một chức năng. Sửa trên schematic trước, rồi F8 đưa sang board.
]

#sec(3, "Linh kiện nằm dưới linh kiện khác")
#hinh("b-under")[U1, U12, U13 nằm dưới tấm kính OLED, U4 nằm dưới mép của nó.]
#canhbao[Nằm dưới OLED nghĩa là *không sửa được* sau khi dán kính. Ba việc phải làm trước khi gắn OLED: hàn xong và soi cầu thiếc quanh U1, đo đủ các đường nguồn, nạp thử chương trình và chạy thử CAN.]
#rail[DRC không biết ở đó có một tấm kính, vì courtyard của footprint OLED chỉ bao phần chân FPC. Mô hình 3D của board đặt kính cao *3,4 mm* so với mặt board, tức miếng kê cũng phải cỡ đó. Để ý thêm: cáp dẻo phủ lên nửa phải của U4, C3 và C5.]

#sec(4, "Một chỗ va thật, và cách sửa")
#hinh("b-c4")[Bản A56: tụ C4 nằm trọn trong vùng của module U10, cùng mặt board.]
#rail[
  Ở bản A56, C4 đứng ngay dưới module ST-LINK. Module hàn áp mặt xuống board bằng chân ở hai mép, nên hai vật không thể cùng ở một chỗ: module sẽ vênh lên và một phần chân không chạm pad. Mô hình 3D của chính board cũng cho thấy thân C4 đâm vào đáy module.

  *ST cấm thẳng điều này.* Hình land pattern của hãng ghi "không đặt linh kiện" trên toàn bộ vùng dưới module *và vành rộng ít nhất 3 mm quanh nó* #c("stl", p: "tr. 28"). Trong vành vẫn còn sáu con: R2, R3 (cách 1,05 mm), C36 (1,2), U4 (1,65), U12 (1,95) và U5 (2,6 mm). Chúng không va vào module, chỉ làm khó lúc hàn và sửa.

  *Vì sao DRC báo 0 lỗi?* DRC tìm va chạm bằng cách so courtyard. Footprint U10 *không có courtyard*, và phép kiểm tra "thiếu courtyard" thì đang tắt (bài 03.9). Hai điều kiện cộng lại thành một điểm mù.
]
#muc("Dời đi đâu: bản A57")
#rail[
  Chỗ nghĩ tới đầu tiên là sát U3, con chip mà C4 được vẽ cho. *Không có chỗ.* U2, C21 và khay pin vây kín; vị trí hợp lệ gần nhất cách U3 hơn 7 mm. Mà U3 cũng không thiếu: C21 cách nó 4 mm, đủ cho một cảm biến dùng chừng 10 µA.

  Vì vậy hãy hỏi ngược lại: *chip nào đang thiếu tụ mà bên cạnh còn chỗ?* Câu trả lời là U4. TI yêu cầu một tụ 100 nF sát chân nguồn của transceiver #c("hvd", p: "tr. 32"), còn U4 chỉ có C15 4,7 µF cách 3,6 mm.
]
#hinh("b-c4fix")[Bản A57: C4 chuyển xuống mặt sau, ngay dưới chân nguồn của U4.]
#nho[Dời một linh kiện luôn gồm ba việc: tìm chỗ *có ích* chứ không chỉ chỗ trống, đi lại dây, rồi chạy lại DRC *và* xem 3D. Schematic không phải sửa, vì C4 vẫn nối đúng hai net cũ.]

#sec(5, "Thao tác KiCad cho board hai mặt")
#bang((auto, 1.3fr, 1.4fr), ("Phím", "Việc", "Dùng khi"),
  [`F`], [Lật linh kiện sang mặt kia], [Chuyển tụ xuống mặt sau],
  [`T`], [Gõ tên để "gọi" linh kiện tới con trỏ], [Tìm C37 giữa 117 footprint],
  [`P`], [Gom các linh kiện đang chọn thành một cụm rồi kéo đi], [Đem cả khối nguồn ra ngoài rồi xếp],
  [`O`], [Chọn mọi linh kiện còn dây chưa nối tới con đang chọn], [Xem U4 cần ai ở gần],
  [`Ctrl` + `H`], [Làm mờ hoặc ẩn các lớp không dùng], [Chỉ nhìn một lớp],
  [_View → Flip board view_], [Nhìn board từ mặt sau], [Đặt linh kiện mặt sau mà không bị ngược chữ])
#rail[Nguồn: #c("kipcb"). Mẹo: mở schematic và PCB cạnh nhau. Chọn cả khối trên schematic thì các footprint tương ứng cũng được chọn bên PCB, bấm `P` là có ngay một cụm.]

// ---------------------------------------------------------------- 03.3
#lesson("03.3", "Tụ của ai đứng cạnh người đó", "Đo lại từng tụ decoupling trên A58, kể cả chỗ chưa tốt", th: "p3")
#sec(1, "Quanh U1")
#hinh("b-dec")[Khoảng cách từ mỗi chân nguồn của U1 tới tụ 100 nF gần nhất.]
#rail[
  Sáu trong tám chân có tụ trong vòng 5 mm. Chân 100 tốt nhất: C14 ở mặt sau, *ngay bên dưới* chân, cách 1 mm. Đây là lợi thế của board hai mặt: chỗ dưới bụng chip ở mặt kia là chỗ đẹp nhất cho tụ.

  VCAP_2 tốt: dây 1,5 mm trên cùng một lớp. VCAP_1 dài 4,9 mm và phải chui qua hai via. Vẫn dùng được, nhưng kém hơn.
]
#muc("Nối tụ thế nào cho đúng")
#doi("Nên", [Nguồn → *pad tụ* → chân chip. Via GND đặt sát pad GND của tụ. Dây ngắn và to, khoảng 0,3 tới 0,4 mm.],
  "Tránh", [Tụ treo ở cuối một nhánh rẽ dài. Hai tụ dùng chung một via GND. Tụ ở mặt sau mà via nằm cách 5 mm.])

#sec(2, "Chỗ tụ bị đổi chỗ")
#hinh("b-swap")[Xanh lá là tụ quanh cảm biến và hai tụ đã dời. Đỏ là tụ gần nhất của hai con chip thiếu tụ.]
#rail[
  Ba tụ đứng quanh hai cảm biến gần như không tốn điện, trong khi hai con chip đóng cắt thật sự lại xa tụ: U11 (MCP2515) và U14 (DS3231).
]
#bang((auto, auto, auto, 1.5fr), ("Chip", "Tụ gần nhất", "Khoảng cách", "Ảnh hưởng dự đoán"),
  [U11], [C37], [11,5 mm, dây 19 mm], [Rủi ro lỗi SPI khi chạy nhanh],
  [U14], [C12], [7,3 mm], [Nhỏ: DS3231 dùng rất ít dòng],
  [U12], [C40], [3,6 mm, dây 5,4 mm], [Tốt, sửa ở bản A58],
  [U4], [C4], [mặt sau, dây khoảng 2 mm], [Tốt, sửa ở bản A57],
  [U13], [C17], [3,4 mm], [Ổn])

#hieusau(label: "Vì sao chuyện này hay xảy ra")[
  Hai tụ 100 nF cùng nối `+3.3V` và GND là *hoàn toàn giống nhau* đối với KiCad. Khi chỗ chật, người vẽ lấy con nào tiện tay con đó, và vai trò trên schematic trôi mất. Không phép kiểm tra nào báo.

  Ba cách phòng: ghi tên chân cạnh tụ trên schematic; đặt tụ *cùng lúc* với chip của nó; và cuối cùng, mở từng chip ra hỏi "tụ của anh đâu", như bảng trên.
]
#sec(3, "Sửa cho U12, và vì sao chưa sửa được U11")
#hinh("b-c40fix")[Bản A58: C40 ở mặt sau, dưới bụng U12. Nhìn xuyên từ trên.]
#rail[
  Tới bản A57, hai tụ của node Pi đứng *ngược vai*. C40 vẽ cạnh U12 trên schematic thì nằm ở góc trên board, còn C37 vẽ cạnh U11 thì nằm gần J3. Mỗi bit dominant, U12 đẩy khoảng 33 mA ra bus trong vài chục nano giây, mà tụ của nó cách tới 31 mm đường đồng.

  Bản A58 trả C40 về U12. Nó đổi từ cỡ 0805 sang *0603*, vì khe giữa U9 và C15 không đủ cho 0805 cùng một via. C37 dọn vào đúng chỗ C40 để lại.

  *U11 thì chưa sửa được.* Quét mọi vị trí hợp lệ cho cỡ 0603 và 0805 ở cả hai mặt: chỗ gần nhất cách chân nguồn 11,1 mm, không hơn gì 11,5 mm hiện tại. Lý do nằm ở bước đặt chip: U11 và U14 đứng sát nhau tới mức không lọt con tụ nào.
]
#doi("Cho bản sau", [Tách U11 và U14 ra khoảng 1,3 mm rồi đặt hai tụ 0402 vào khe. Một khe phục vụ cả hai chân nguồn. Phải dời C9 và đi lại dây quanh U11. Đây mới là phép tính kích thước, chưa thử đi dây.],
  "Bài học", [Đặt tụ *cùng lúc* với chip. Khi mọi chip đã vào chỗ và dây đã đi, chỗ cho tụ không còn nữa.])

// ---------------------------------------------------------------- 03.4
#lesson("03.4", "Thạch anh", "Tín hiệu yếu nhất trên board, và cách giữ cho nó yên tĩnh", th: "p3")
#sec(1, "Ba quy tắc")
#rail[
  Dòng chạy qua thạch anh rất nhỏ. Dây dài thì vừa bắt nhiễu, vừa thêm điện dung làm lệch tần số. Hướng dẫn của ST gói lại thành ba ý #c("an2867", p: "tr. 45"): *gần*, *ngắn*, và *có GND bao quanh*.
]
#buoc([*Gần.* Thạch anh đứng sát hai chân OSC, hai tụ tải đứng sát thạch anh.], [*Không ai đi ngang.* Không dây số nào chạy dưới hoặc cạnh thạch anh.], [*GND bên dưới.* Hai tụ tải nối GND thật ngắn xuống mặt phẳng.])
#sec(2, "Trên A58")
#hinh("b-xtal")[Y1 và Y2 nằm ở mặt sau. Hình nhìn xuyên từ trên xuống.]
#bang((auto, 1.4fr, 1.4fr), ("Quy tắc", "Đạt", "Chưa đạt"),
  [Gần], [C19, C20 sát Y1. C38, C39 sát Y2], [Y1 cách tâm U1 13,5 mm. Y2 ở rất xa U11],
  [Ngắn], [`HSE_IN` 11,6 mm], [`HSE_OUT` 19,5 mm, OSC1 và OSC2 hơn 26 mm],
  [Yên tĩnh], [Vùng cấm quanh cả hai con, có luật DRC canh], [Bốn dây đi song song cách nhau vài phần mười mm],
  [GND bên dưới], [Mặt sau có GND đổ quanh], [Lớp liền kề là In2, đã bị dây tín hiệu xẻ])
#rail[
  Board này có chạy không? Ở 8 MHz, bước sóng là hàng chục mét nên 26 mm vẫn là ngắn. Điện dung dây đã tính vào $C_L$ ở bài 01.3 và vẫn hợp lý. Bộ khuếch đại cũng còn dư 18 lần. Rủi ro thật là *nhiễu chéo* giữa hai thạch anh. Vì vậy hãy đo HSE đầu tiên khi có board.
]
#sec(3, "Tự tạo một vùng cấm")
#buoc(
  [Chọn lớp `F.Cu`, mở _Draw Rule Areas_ (`Ctrl` + `Shift` + `K`), vẽ một hình chữ nhật lớn hơn courtyard của thạch anh 0,5 mm mỗi phía.],
  [Trong hộp thoại, đặt *tên* cho vùng, ví dụ `Y1_courtyard_plus_0p5`. Chọn các lớp ngoài.],
  [Không tích các ô cấm có sẵn: chúng cấm luôn cả dây của thạch anh.],
  [Viết luật trong _Board Setup → Custom Rules_ như ở bài 03.1, chừa net của thạch anh và GND ra.],
  [Chạy DRC. Cố tình kéo một dây lạ qua vùng đó, phải thấy báo lỗi. Xong thì xóa.])
#nho(label: "Thử lại luật")[Luật viết sai tên vùng thì *im lặng*, không báo lỗi, và bạn tưởng mình được bảo vệ. Bước cuối ở trên là bắt buộc.]

// ---------------------------------------------------------------- 03.5
#lesson("03.5", "Bốn lớp và đường về", "Dòng điện đi bao nhiêu thì phải về bấy nhiêu. Câu hỏi là về đường nào", th: "p3")
#sec(1, "Chia việc cho bốn lớp")
#hinh("b-stack")[Xếp lớp của A58, đọc từ file board.]
#rail[
  Hai lớp ngoài cho linh kiện và tín hiệu, In1 cho GND, In2 cho nguồn. Đây là cách xếp phổ biến nhất của board bốn lớp. Để ý prepreg chỉ dày *0,1 mm*: F.Cu rất gần In1, và B.Cu rất gần In2. Hai lớp giữa thì cách nhau tới 1,24 mm.
]

#sec(2, "Dòng về đi sát bên dưới dây đi")
#hinh("t-return")[Nhìn từ trên xuống. Cùng một tín hiệu, hai mặt phẳng GND khác nhau.]
#rail[
  Với tín hiệu nhanh, dòng về không chọn đường ngắn nhất mà chọn đường *ít điện cảm nhất*, tức là nằm ngay dưới dây đi. Có mặt phẳng liền thì nó làm được điều đó. Có khe thì nó phải vòng, và cái vòng ấy phát nhiễu.

  Vì vậy "GND liền, không một dây nào" là luật số một của board này.
]

#sec(3, "Nhìn hai lớp trong của A58")
#hinh("b-planes")[In1 và In2, nhìn xuyên từ trên. Các lỗ trắng trên In1 là khe chừa quanh via của net khác.]
#rail[
  *In1 rất tốt.* Phủ 83,7 % diện tích, liền một khối, không có khe dài. Mọi dây trên F.Cu đều có đường về ngay bên dưới.

  *In2 thì gánh hai việc.* Nó vừa là mặt phẳng 3,3 V vừa chở 1,1 m dây tín hiệu. Các bó dây dọc xẻ mảng 3,3 V thành nhiều dải. Lớp B.Cu dựa vào In2 làm mặt tham chiếu, nên 52 % chiều dài dây ở mặt sau không có đồng nguồn ngay đối diện.
]
#bang((1.5fr, auto, 1.5fr), ("Dây trên B.Cu", "Phần có mảng ở In2", "Đáng lo không"),
  [Mọi tín hiệu], [48 %], [Đa số chậm, không đáng lo],
  [CAN_H, CAN_L], [34 %], [Không: cặp vi sai tự làm đường về cho nhau],
  [HSE_OUT, OSC1], [27 %, 21 %], [Có, vì đây là tín hiệu yếu],
  [CAN1_TX, CAN1_RX], [15 %], [Ít: 0,5 MHz, dây dưới 21 mm])
#doi("Khi nào In2 kiểu này là đủ", [Board chậm (dưới vài chục MHz), dây ngắn, không phải đo chứng nhận EMC. Board học tập này nằm ở đây.],
  "Khi nào phải làm khác", [USB tốc độ cao, Ethernet, RAM ngoài, hay sản phẩm phải qua đo EMC. Khi đó giữ In2 liền, hoặc lên sáu lớp.])

#sec(4, "Bốn lớp cạnh nhau")
#hinh("b-layers", width: 88%)[Cả bốn lớp cùng nhìn từ trên. Bản lớn ở phụ lục E tới H.]

// ---------------------------------------------------------------- 03.6
#lesson("03.6", "Thoát chân LQFP-100", "Một trăm chân cách nhau nửa milimét. Làm sao để dây ra được", th: "p3")
#sec(1, "Hình học quyết định cỡ dây")
#hinh("b-fan")[Đường đồng thật quanh U1 trên F.Cu. Chấm trắng là via.]
#rail[
  *Thoát chân* (fan-out) là đưa từng chân ra chỗ rộng hơn bằng một đoạn dây ngắn rồi một via. Trên LQFP, dây có thể thoát *ra ngoài* hoặc *vào trong bụng chip*. Dùng cả hai phía thì số chỗ tăng gấp đôi. A58 làm đúng như vậy: dưới bụng U1 đầy via.
]
#nho[Dưới bụng LQFP-100 *không có pad tản nhiệt*, nên khoảng đó hoàn toàn là của bạn. Với vỏ QFN thì không: giữa bụng là pad GND lớn.]

#sec(2, "Dây nào đi trước")
#rail[Dây đi trước được chọn đường đẹp nhất. Vì vậy đi theo thứ tự *khó tính*, không theo thứ tự gần xa.]
#bang((18pt, 1.2fr, auto, 1.5fr), ("", "Nhóm", "Dài trên A58", "Vì sao ở vị trí này"),
  [1], [Tụ decoupling, VCAP], [1 tới 6 mm], [Ngắn nhất có thể, trên cùng một lớp],
  [2], [Thạch anh], [12 tới 27 mm], [Yếu, không được có ai bên cạnh],
  [3], [Cặp CAN], [19 tới 31 mm], [Hai dây phải đi cùng nhau],
  [4], [Nguồn 5 V, 3,0 V, 3,8 V], [tới 77 mm], [Dây to, chiếm chỗ],
  [5], [SPI], [12 tới 29 mm], [Nhanh nhất trong các tín hiệu số],
  [6], [ADC], [19 và 84 mm], [Chậm nhưng dễ bắt nhiễu],
  [7], [I²C, SWD], [13 tới 83 mm], [Chậm, chịu được đường vòng],
  [8], [LED, nút, reset], [tùy], [Đi đâu cũng được],
  [9], [GND], [], [Không đi dây: mỗi pad một via xuống In1, rồi đổ đồng])
#muc("Hai lớp ngoài đi hai hướng")
#rail[
  Nếu F.Cu chủ yếu đi ngang thì B.Cu chủ yếu đi dọc. Dây trên hai lớp cắt nhau vuông góc nên ít nhiễu chéo, và gặp vật cản thì chỉ cần một via là đổi hướng. Đo trên A58: In2 có 58 % chiều dài đi dọc và 11 % đi ngang, B.Cu thì 44 % đi ngang và 19 % đi dọc. F.Cu không theo hướng nào, vì nó lo thoát chân.
]
#sec(3, "Sáu thói quen nhỏ")
#soat([Bẻ góc 45°, không bẻ 90°], [Không đi dây giữa hai pad của tụ 0603 trừ khi bí], [Dùng chế độ đẩy dây (_shove_) để bó dây tự dồn lại], [Đi xong một nhóm thì chạy DRC, đừng để dồn tới cuối], [Tô sáng net (phím #raw("`")) trước khi xóa bất kỳ đoạn nào], [Via GND đặt cạnh mỗi via tín hiệu đổi lớp, nếu còn chỗ])

// ---------------------------------------------------------------- 03.7
#lesson("03.7", "Cặp CAN", "Từ J3 vào hai transceiver, hai dây luôn đi cạnh nhau", th: "p3")
#sec(1, "Đường đi thật")
#hinh("b-can")[Cặp CAN trên A58, từ J3 tỏa ra U4, U12 và hai cụm điện trở.]
#rail[
  J3 là ngã ba. Từ đó đi ra ba nhánh: hai transceiver bên trái, R4 với JP1 ở dưới, R22 với JP2 ở trên. Nhánh dài nhất khoảng 30 mm. So với giới hạn stub 0,3 m ở bài 01.7, chúng ngắn hơn mười lần.
]
#bang((1.2fr, auto, auto, auto), ("Đoạn", "CAN_H", "CAN_L", "Lệch"),
  [J3 tới U4], [30,5 mm, 4 via], [29,7 mm, 4 via], [0,8 mm],
  [J3 tới U12], [18,9 mm, 2 via], [18,5 mm, 2 via], [0,4 mm],
  [Toàn net], [74,0 mm], [74,9 mm], [0,9 mm])
#rail[Lệch 0,9 mm làm một dây tới trễ hơn khoảng 5 pico giây. Sườn tín hiệu dài 25 nano giây, gấp 5000 lần. Không cần chỉnh chiều dài bằng đường ngoằn ngoèo.]

#sec(2, "Vì sao không cần đúng 120 Ω")
#rail[
  Với dây 0,2 mm, khe 0,25 mm, cách GND 0,1 mm, trở kháng vi sai tính ra khoảng *77 Ω* (công thức gần đúng kiểu IPC-2141 #c("ipc"), sai số cỡ 10 %). Muốn 120 Ω trên lớp prepreg mỏng này thì dây phải nhỏ hơn mức xưởng thường làm.

  Trở kháng chỉ quan trọng khi dây dài so với sườn tín hiệu. Ở đây dây dài 30 mm, chiều dài tới hạn là vài mét. Điều cần giữ là hai dây *đối xứng* và *có GND bên dưới*.
]

#sec(3, "Đi cặp vi sai trong KiCad")
#buoc(
  [Gán `CAN_H` và `CAN_L` vào net class `CAN_DIFF`: dây 0,2 mm, khe 0,25 mm.],
  [Phím `6` là lệnh đi cặp vi sai. Lệnh này chỉ nhận cặp tên kết thúc bằng *P và N*, hoặc *+ và −* #c("kipcb"). Tên `CAN_H`, `CAN_L` không khớp.],
  [Có hai lựa chọn: đổi tên thành `CAN_P`, `CAN_N`, hoặc đi từng dây rồi giữ khe bằng tay. A58 giữ tên H và L vì đó là tên mọi người trong nghề CAN dùng.],
  [Mỗi lần đổi lớp thì đặt hai via cạnh nhau, và thêm một via GND gần đó.],
  [Ở gần chân chip, hai dây buộc phải tách ra. Giữ đoạn tách này thật ngắn.])
#hieusau(label: "Điện trở cuối dây đặt ở đâu")[R4 và R22 nên nằm *gần J3*, vì J3 mới là đầu cáp. Trên A58, R4 cách J3 15,9 mm và R22 cách 23,8 mm theo đường đồng. Ngắn hơn nhiều so với mức đáng lo, nên đạt.]

#sec(4, "Chỗ chưa đẹp: dây giữa U11 và U12")
#rail[
  Hai chip này chỉ cách nhau 16 mm, nhưng dây TXCAN dài tới *90 mm* vì phải vòng qua In2 và mặt sau. RXCAN dài 46 mm. Ở 500 kbps, 90 mm chỉ làm trễ khoảng 0,6 nano giây so với một bit 2000 nano giây, nên *không ảnh hưởng hoạt động*. Cái mất là chỗ: 90 mm đồng và bốn via đáng lẽ dành cho dây khác. Nguyên nhân là U11 nằm ở mặt sau, phía trên, còn U12 ở mặt trước, phía dưới U1.
]

// ---------------------------------------------------------------- 03.8
#lesson("03.8", "Nguồn và tín hiệu analog", "Dây to cho dòng lớn, dây ngắn cho tín hiệu nhạy", th: "p3")
#sec(1, "Đường 5 V và ba nhánh")
#hinh("b-power")[Từ J5 ở góc dưới phải tới các LDO. Mảng đỏ nhạt là đồng 5 V trên In2.]
#bang((1.1fr, auto, auto, 1.5fr), ("Đường", "Bề rộng", "Dòng dự kiến", "Nhận xét"),
  [`+5V_IN`], [0,5 mm], [tới 0,25 A], [Dư nhiều. Hai pad VBUS của J5 cùng nối vào],
  [`+5VP` tới U5], [mảng đồng], [0,18 A], [Rất ngắn, tốt],
  [`+5VP` tới U6, U8], [0,4 mm, 67 tới 76 mm], [dưới 0,05 A], [Sụt khoảng 4 mV, không đáng kể],
  [`+3.3V`], [mảng In2, 47 via], [0,18 A], [Mỗi chip lấy điện qua via riêng],
  [`PI_3V3`], [0,4 mm, tới 80 mm], [0,06 A], [Đủ dòng. Yếu về tụ, xem bài 03.3])
#rail[
  Cách tính sụt áp: đồng 35 µm có điện trở khoảng 0,5 mΩ cho mỗi ô vuông. Dây 76 mm rộng 0,4 mm gồm 190 ô, tức 95 mΩ. Nhân 0,05 A ra 4,7 mV.
]
#muc("Nhiệt của U5")
#rail[Nguồn nhiệt lớn nhất trên board là U5, khoảng 0,24 W ở mức xấu nhất. Nó đứng ở góc dưới, trong khi hai cảm biến nhiệt độ U2, U3 ở mép trái, cách *31 mm*. Đó là chủ ý tốt. Điểm trừ: U2, U3 lại nằm dưới mép module ST-LINK và gần pin. Khi ST-LINK chạy, số đo nhiệt độ có thể cao hơn phòng một chút.]

#sec(2, "Hai kênh ADC: một ngắn, một dài")
#hinh("b-adc")[Cùng một kiểu mạch, hai kết quả đi dây khác nhau.]
#rail[
  Lọc RC chỉ có ích khi *tụ đứng cạnh chân ADC*. Kênh IAT làm đúng hơn: 19 mm. Kênh MAP thì tụ ở một đầu board, chân ADC ở đầu kia, giữa là 84 mm dây chạy qua ba lớp, cạnh các dây SPI và I²C.

  Với biến trở vặn tay, lấy trung bình 16 mẫu là đủ che nhiễu. Nếu sau này thay bằng cảm biến MAP thật, hãy hàn thêm một tụ 10 nF ở phía chân 16, hoặc sửa vị trí C23 ở bản sau.
]
#nho(label: "Thứ tự đúng của bộ lọc")[Cảm biến → điện trở → *dây dài* → tụ → chân ADC. Không phải: cảm biến → điện trở → tụ → *dây dài* → chân ADC.]

// ---------------------------------------------------------------- 03.9
#lesson("03.9", "Kiểm tra", "Máy soát hình học. Người soát ý nghĩa", th: "p3")
#sec(1, "Kết quả trên A58")
#bang((1.4fr, auto, 1.6fr), ("Phép kiểm tra", "Kết quả", "Ý nghĩa"),
  [DRC, mọi mức độ], [*0*], [Không có chỗ nào phạm luật hình học],
  [Dây chưa nối], [*0*], [Mọi pad cùng net đã liền nhau],
  [So board với schematic], [*0*], [Không thiếu, thừa hay lệch linh kiện nào],
  [ERC], [*0*], [Schematic không có chân hở hay nguồn đấu nhau])
#rail[Chạy lại ngày 02/01/2027 bằng KiCad 10.0.9, có đổ lại mảng đồng trước khi soát. Hai lệnh dưới đây chạy trong thư mục `hardware/`.]
```
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity STM32F407_DEVKIT.kicad_pcb
kicad-cli sch erc --severity-all STM32F407_DEVKIT.kicad_sch
```

#sec(2, "Từ A43 tới A58")
#bang((auto, auto, auto, 1.9fr), ("Bản", "Chỗ hở", "Cảnh báo", "Chuyện gì xảy ra"),
  [A43], [10], [0], [Mười net còn bị tách đôi: CAN1_TX, CAN1_RX, SCL, SDA, SWDIO…],
  [A55], [0], [1], [Nối xong cả mười. Còn một mẩu dây SWDIO thừa dài 0,18 mm trên In2],
  [A56], [0], [0], [Gỡ mẩu dây thừa. C4 còn nằm dưới ST-LINK mà không phép kiểm tra nào báo],
  [A57], [0], [0], [Dời C4 sang mặt sau, cạnh U4],
  [*A58*], [*0*], [*0*], [Dời C40 về U12, đổi sang cỡ 0603. C37 vào chỗ cũ của C40, phía U11])
#rail[
  Mười chỗ hở ở A43 là *mười dây cuối cùng*, và luôn là mười dây khó nhất, vì mọi lối đẹp đã bị chiếm. Gặp cảnh này đừng cố lách. Hãy tô sáng net, tìm dây *dễ tính* đang chắn đường (LED, nút), gỡ nó ra, nhường đường, rồi đi lại nó sau.
]
#hieusau(label: "Giữ lại phần đã tốt")[Khi sửa A43 thành A56, tác giả đối chiếu lại cả 121 đoạn dây và via của cặp CAN theo mã UUID để chắc rằng không đoạn nào bị đổi. Mỗi vật trong file KiCad có một UUID riêng. So hai bản bằng UUID là cách tốt để chứng minh "tôi chỉ sửa đúng chỗ cần sửa".]

#sec(3, "Những gì DRC đang bị bảo im")
#bang((1.3fr, 1.9fr), ("Phép kiểm tra đang tắt", "Nên biết"),
  [`missing_courtyard`], [*Nên bật lại.* Footprint thiếu courtyard không được soát va chạm. Chính vì vậy mà ở A56, C4 nằm dưới U10 không ai báo (bài 03.2)],
  [`track_not_centered_on_via`], [Dây chạm via nhưng lệch tâm. Vẫn dẫn điện],
  [`footprint_type_mismatch`], [Loại footprint (dán, cắm) khai không khớp với pad],
  [`footprint_filters_mismatch`], [Footprint không nằm trong danh sách gợi ý của symbol],
  [ERC: `single_global_label`, `four_way_junction`, …], [Nhãn chỉ xuất hiện một lần, ngã tư dây])
#rail["0 lỗi" chỉ có nghĩa khi biết đã tắt những gì. Tắt không sai, nhưng phải mở danh sách này ra đọc một lần trước khi đặt board.]

#sec(4, "Những thứ không máy nào soát giùm")
#soat([Tụ có đứng cạnh đúng chip của nó không], [Chiều cao: có gì nằm dưới module, màn hình, khay pin không], [Chân 1 của mỗi IC trên board khớp datasheet], [Cổng USB thò ra mép đúng hướng], [Chữ trên board đọc được sau khi hàn], [Khay pin: đầu + quay đúng phía])
#grid(columns: (1fr, 1fr), column-gutter: 8pt,
  [#box(radius: 5pt, clip: true, stroke: .6pt + hair, image("pcb/iso.jpg", width: 100%)) #cap[3D viewer, mặt trước: soát độ cao và hướng giắc.]],
  [#box(radius: 5pt, clip: true, stroke: .6pt + hair, image("pcb/iso_b.jpg", width: 100%)) #cap[Mặt sau: pin, biến trở, U11, U14.]])

// ---------------------------------------------------------------- 03.10
#lesson("03.10", "Nhận xét và bản sau", "Board đã xong, không có nghĩa là không còn gì để học từ nó", th: "p3")
#sec(1, "Làm tốt")
- *Mặt GND liền tuyệt đối*, được canh bằng luật chứ không bằng trí nhớ.
- *U1 xoay đúng hướng*: bốn nhóm chân nhìn về bốn nhóm linh kiện.
- *Vùng yên tĩnh cho thạch anh* viết thành luật DRC.
- *Cặp CAN đối xứng*, lệch chưa tới 1 mm trên cả net.
- *Hai bộ nạp không đánh nhau* nhờ U9 tự đóng mở theo nguồn.
- *Cảm biến nhiệt xa LDO*, chừa 31 mm.

#sec(2, "Nên sửa ở bản sau")
#hinh("b-review")[Tám điểm, xếp theo mức đáng làm. Đỏ nên sửa trước.]
#bang((18pt, 1.1fr, 1.6fr, auto), ("", "Điểm", "Nếu cứ để vậy", "Công sửa"),
  [1], [Tụ của U11, U14], [Nhiễu nguồn trên MCP2515, lỗi SPI lác đác khó tìm], [Tách hai chip],
  [2], [Dây MAP_ADC 84 mm], [Số đo MAP nhiễu hơn IAT], [Dời C23],
  [3], [Dây thạch anh dài], [Nhạy nhiễu, trái khuyến cáo đặt sát của ST], [Dời Y1, Y2],
  [4], [Y2 8 MHz], [Kẹt ở 500 kbps], [Đổi mã linh kiện],
  [5], [5 V không có TVS], [Cắm nóng bằng cáp dài có thể tạo xung], [Thêm 1 linh kiện],
  [6], [VDDA thiếu 1 µF], [ADC kém ổn định vài bậc], [Dời C17],
  [7], [OLED che U1], [Không sửa được sau khi lắp], [Thêm miếng kê],
  [8], [U10 chưa có courtyard], [DRC vẫn mù ở vùng này nếu đặt thêm linh kiện], [Vẽ courtyard])
#rail[Khoảng cách và chiều dài là số đo trên bản vẽ. Cột giữa là *dự đoán* từ lý thuyết phần 01; đo trên board thật mới biết mức độ. Cột phải là hướng sửa, *chưa kiểm* là quanh đó còn chỗ hay không.]

#sec(3, "Trước khi đặt mua")
Còn hàng ở LCSC và JLCPCB ngày 02/01/2027 #c("lcsc"). Cách chốt một mã: #b1("03.2").
#bang((1.25fr, auto, 1.25fr, auto), ("Linh kiện", "Mã LCSC", "Linh kiện", "Mã LCSC"), iy: 3.3pt,
  [U1 STM32F407VET6], [C28730], [Q1 BC847BDW1T1G], [C82368],
  [U6 TLV75530PDBVR], [C507268], [J5 USB4125-GF-A], [C3151650],
  [U7 SN74LVC541APWR], [C113281], [F1 MF-MSMF050-2], [C17313],
  [U8 XC6206P382MR-G], [C7414639], [R12 390 kΩ 0603], [C137735],
  [U11 MCP2515T-I/SO], [C153782], [R4, R22 120 Ω 1206 #text(fill: gray)[(mã thay)]], [C17909],
  [U14 DS3231SN\#T&R], [C9866], [C19, C20 16 pF C0G #text(fill: gray)[(mã thay)]], [C1646],
  [Y1, Y2 ECS-80-12-30-JGN-TR], [C6548035], [BT1 khay pin CR2032-BS-6], [C22363833],
  [C1, C2, C30 2,2 µF X7R #text(fill: gray)[(mã thay)]], [C19110], [LED xanh D3, D6 #text(fill: gray)[(mã thay)]], [C965805],
  [LED vàng D4, D7 #text(fill: gray)[(mã thay)]], [C965802], [U2 BMP280], [*chưa có*])
#rail[*U2*: LCSC đã ngừng bán, phải mua nơi khác. Để trống thì mất áp suất, LED SENS không sáng. \
*U8 còn 120 con, Y1/Y2 còn 183 con*, mua trước. U8 phải là mã *382* (3,8 V); mã 332 là 3,3 V, OLED sẽ tối. \
*BT1* đã so bản vẽ hãng #c("lx"): chân dài từ 14,40 tới 15,95 mm, nằm gọn trong pad 12,35 tới 16,55 mm.]

#sec(4, "Đặt board ở JLCPCB")
Ba file nạp lên: `STM32F407_DEVKIT_A58_gerber.zip` và `STM32F407_DEVKIT_A58_cpl.csv` trong `hardware/fab/`, `STM32F407_DEVKIT.csv` trong `bom/`. Lệnh xuất lại: `python3 scripts/export_fab.py`. Cách đọc Gerber: #b1("04.9").
#bang((1fr, 1.35fr, 1.9fr), ("Mục", "Chọn", "Vì sao"), iy: 3.8pt,
  [Số lớp, độ dày], [4 lớp, 1,6 mm], [Như file KiCad],
  [Chồng lớp (_stackup_)], [*JLC04161H-3313*], [Mặt GND cách F.Cu 0,1 mm như thiết kế; loại mặc định 7628 cách 0,21 mm #c("jlcs"). Đồng lớp trong còn 0,015 mm, vẫn đủ cho dây nguồn 0,4 mm trên In2],
  [Mạ pad], [ENIG (vàng nhúng)], [Pad phẳng, dễ hàn U1 chân 0,5 mm và U2, U3],
  [Dịch vụ lắp], [Standard, hai mặt], [Loại Economic chỉ lắp một mặt #c("jlca")],
  [Ghép tấm], [Viền (_edge rail_) bốn phía 10 mm, xưởng thêm điểm ngắm], [Dịch vụ này cần tấm từ 70 × 70 mm, có viền và điểm ngắm (_fiducial_) #c("jlca"). Board 50 × 50 mm chưa có],
  [Bỏ viền], [Nhờ xưởng cắt], [C1, C7, C18, C25, C34, C37 cách mép 1,0 tới 1,1 mm. Bẻ tay dễ làm nứt tụ gốm])
#rail[*Xem preview trước khi trả tiền.* Thư viện của JLCPCB vẽ 13 IC ở góc khác KiCad, nên file CPL đã xoay bù. Góc bù tính bằng cách chồng pad trên trang LCSC lên pad của board, *chưa* kiểm trên trang đặt hàng. Soi chân 1 của mọi IC, cực của D1, sáu LED và BT1. \
*Phí cố định* của lắp hai mặt khoảng 125 USD mỗi đơn: cài đặt 51,12, khuôn kem hàn 16,42, nạp liệu 1,53 cho mỗi mã #c("jlcp"). Chưa gồm linh kiện, board và ship.]

#sec(5, "Lắp board hai mặt")
Nhờ JLCPCB lắp thì hai bước đầu do xưởng làm.
#buoc(
  [*Mặt sau trước.* In kem hàn, đặt 56 linh kiện, nung.],
  [*Lật lại, mặt trước.* In kem, đặt 45 linh kiện, nung lần hai. Linh kiện mặt dưới bám lại nhờ sức căng của thiếc lỏng. Nặng nhất là U11 và U14; nếu lo, chấm một giọt keo đỏ dưới bụng chúng.],
  [*Hàn tay:* đầu cắm, biến trở, nút, module ST-LINK. Pin CR2032 lắp sau khi hàn xong hết.],
  [*Kiểm tra điện* theo mục 6.],
  [*Cuối cùng mới gắn OLED*, có miếng kê cao hơn 1,6 mm.])

#sec(6, "Bật điện lần đầu")
#bang((18pt, 1.5fr, auto, 1.3fr), ("", "Làm", "Phải thấy", "Nếu không"), iy: 3.8pt,
  [1], [Chưa cắm gì. Đo điện trở `+3.3V` với GND], [trên 100 Ω], [Có cầu thiếc, soi lại U1],
  [2], [Cấp 5 V có giới hạn 200 mA vào J5], [dưới 50 mA], [Ngắt ngay],
  [3], [Đo sau D1], [khoảng 4,7 V], [F1 hoặc D1],
  [4], [Đo tụ C8, C25, C34], [3,3; 3,0; 3,8 V], [LDO tương ứng],
  [5], [Đo C1, C2 (VCAP)], [khoảng 1,2 V], [U1 chưa chạy, xem lại VDD],
  [6], [Cắm ST-LINK, đọc ID chip], [đọc được], [U9, Q1, hoặc thử qua J2],
  [7], [Nạp chương trình bật HSE, đọc cờ HSERDY], [cờ lên 1], [Y1, C19, C20, mối hàn mặt sau],
  [8], [Tắt nguồn, đóng JP1 và JP2, đo J3 chân 1 với 2], [60 Ω], [R4, R22, jumper],
  [9], [Nối Pi, 500 kbps, gửi thử `cansend can0 120#01`], [LED CAN nháy], [Sai tốc độ bit hoặc đảo H, L])
#rail[Ở bước 7 đừng chạm que đo vào thạch anh, vì que đo thêm cỡ 10 pF là đủ làm nó lệch hoặc tắt. Các mức "phải thấy" là suy từ thiết kế, *chưa kiểm trên board thật*.]
#nho(label: "Mang theo từ bài này")[Một board tốt được quyết định ở *khâu đặt linh kiện*. Đi dây chỉ là trả giá cho cách đặt. Mỗi khi thấy một dây phải vòng quá ba lần khoảng cách thật, hãy dừng lại và dời linh kiện, đừng đi tiếp.]

// =====================================================================  PHỤ LỤC
#let gt = "Chưa mở được trang hãng, số lấy qua kết quả tìm kiếm."
#let ti(x) = "https://www.ti.com/lit/" + x
#lesson("A", "Nguồn tham khảo", "Tài liệu đã dùng, kèm trang và đường dẫn", th: "back")
#muc("Vi điều khiển và clock")
#nguon("stm", "STM32F405xx / STM32F407xx datasheet", "STMicroelectronics", "DocID 022152 rev. 2, bản PDF lưu trong kho mcauser/BLACK_F407VE", "https://github.com/mcauser/BLACK_F407VE/blob/master/docs/STM32F407VET6_datasheet.pdf")
#nguon("an2867", "AN2867, Oscillator design guide for STM8 and STM32", "STMicroelectronics", "AN2867 rev. 25", "https://www.st.com/resource/en/application_note/an2867-oscillator-design-guide-for-stm8afals-stm32-mcus-and-mpus-stmicroelectronics.pdf")
#nguon("an4488", "AN4488, Getting started with STM32F4xxxx hardware development", "STMicroelectronics", "AN4488 rev. 7", "https://www.st.com/resource/en/application_note/an4488-getting-started-with-stm32f4xxxx-mcu-hardware-development-stmicroelectronics.pdf")
#nguon("ecs", "ECX-53 SMD Crystal, mã ECS-80-12-30-JGN-TR", "ECS Inc", "Rev. 2017", "https://ecsxtal.com/store/pdf/ECX-53.pdf")
#muc("CAN")
#nguon("hvd", "SN65HVD230, 3.3-V CAN Bus Transceivers", "Texas Instruments", "SLOS346O", ti("ds/symlink/sn65hvd230.pdf"))
#nguon("slla", "Controller Area Network Physical Layer Requirements", "Texas Instruments", "SLLA270", ti("an/slla270/slla270.pdf"))
#nguon("sloa", "Introduction to the Controller Area Network", "Texas Instruments", "SLOA101", ti("an/sloa101b/sloa101b.pdf"))
#nguon("mcp", "MCP2515, Stand-Alone CAN Controller with SPI", "Microchip", "DS20001801J", "https://ww1.microchip.com/downloads/en/DeviceDoc/MCP2515-Stand-Alone-CAN-Controller-with-SPI-20001801J.pdf")
#nguon("ovl", "Raspberry Pi firmware, overlays README", "Raspberry Pi", "mục mcp2515-can0, đọc 02/01/2027", "https://github.com/raspberrypi/firmware/blob/master/boot/overlays/README")
#muc("Nguồn và USB")
#nguon("slyy", "A Primer on USB Type-C and USB Power Delivery", "Texas Instruments", "SLYY109", ti("wp/slyy109b/slyy109b.pdf"))
#nguon("gct", "USB4125, USB Type-C power only receptacle", "GCT", "bản A3, 20/12/2024", "https://gct.co/files/specs/usb4125-spec.pdf")
#nguon("mf", "MF-MSMF Series PTC Resettable Fuses", "Bourns", "", "https://www.bourns.com/docs/Product-Datasheets/mfmsmf.pdf")
#nguon("ss14", "SS12 tới SS16, Schottky 1 A", "Vishay", "", "https://www.vishay.com/docs/88746/ss12.pdf", note: gt)
#nguon("ap", "AP2112 600 mA CMOS LDO Regulator", "Diodes Incorporated", "DS39724 rev. 2-2", "https://www.diodes.com/assets/Datasheets/AP2112.pdf")
#nguon("tlv", "TLV755P, 500-mA Low-IQ LDO", "Texas Instruments", "", ti("ds/symlink/tlv755p.pdf"))
#nguon("xc", "XC6206 Series LDO", "Torex", "", "https://product.torexsemi.com/en/series/xc6206", note: gt)
#muc("SPI, OLED, Flash")
#nguon("lvc", "SN74LVC541A Octal Buffer/Driver", "Texas Instruments", "", ti("ds/symlink/sn74lvc541a.pdf"))
#nguon("ssd", "SSD1306, 128 x 64 OLED Driver", "Solomon Systech", "", "https://cdn-shop.adafruit.com/datasheets/SSD1306.pdf", note: gt)
#nguon("w25", "W25Q32JV, 3V 32M-bit Serial Flash", "Winbond", "Revision G", "https://www.winbond.com/resource-files/w25q32jv%20revg%2003272018%20plus.pdf")
#muc("I²C, cảm biến, đồng hồ")
#nguon("slva", "I2C Bus Pullup Resistor Calculation", "Texas Instruments", "SLVA689", ti("an/slva689/slva689.pdf"))
#nguon("um", "UM10204, I2C-bus specification and user manual", "NXP", "", "https://www.nxp.com/docs/en/user-guide/UM10204.pdf", note: gt)
#nguon("bmp", "BMP280 Digital Pressure Sensor", "Bosch Sensortec", "BST-BMP280-DS001-26", "https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmp280-ds001.pdf")
#nguon("tmp", "TMP102, Low-Power Digital Temperature Sensor", "Texas Instruments", "", ti("ds/symlink/tmp102.pdf"))
#nguon("ds3", "DS3231, Extremely Accurate I²C-Integrated RTC/TCXO/Crystal", "Analog Devices (Maxim)", "", "https://www.analog.com/media/en/technical-documentation/data-sheets/ds3231.pdf", note: gt)
#muc("Nạp và gỡ lỗi")
#nguon("tmux", "TMUX1574, 2:1 (SPDT), 4-Channel Switch", "Texas Instruments", "", ti("ds/symlink/tmux1574.pdf"))
#nguon("bc", "BC846BDW1, BC847BDW1, BC848CDW1, Dual NPN", "onsemi", "", "https://www.onsemi.com/pdf/datasheet/bc846bdw1t1-d.pdf")
#nguon("stl", "UM2502, STLINK-V3MODS and STLINK-V3MINI", "STMicroelectronics", "UM2502 rev. 3", "https://www.st.com/resource/en/user_manual/um2502-stlinkv3mods-and-stlinkv3mini-debuggerprogrammer-tiny-probes-for-stm32-microcontrollers-stmicroelectronics.pdf")
#muc("PCB và KiCad")
#nguon("kipcb", "PCB Editor, bản 10.0", "KiCad", "trang web, đọc 02/01/2027", "https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html")
#nguon("ipc", "Microstrip Impedance (công thức gần đúng của IPC-2141)", "IPC", "dùng trong scripts/measure.py; sai số cỡ 10 %", "https://www.ipc.org", note: "Công thức quen thuộc trong nghề, không đọc từ bản tiêu chuẩn gốc.")
#nguon("lcsc", "Trang sản phẩm của các mã trong mục 03.10", "LCSC, JLCPCB", "tồn kho, vỏ, giá; đọc 02/01/2027", "https://www.lcsc.com/product-detail/C28730.html")
#nguon("jlca", "PCB Assembly Capabilities", "JLCPCB", "đọc 02/01/2027", "https://jlcpcb.com/capabilities/pcb-assembly-capabilities")
#nguon("jlcs", "Controlled Impedance PCB Layer Stackup", "JLCPCB", "bảng chồng lớp 4 lớp, 1,6 mm; đọc 02/01/2027", "https://jlcpcb.com/impedance")
#nguon("jlcp", "How to Reduce Prototype PCB Assembly Cost", "JLCPCB", "giá ngày 09/10/2026", "https://jlcpcb.com/blog/reduce-pcb-assembly-cost-prototype")
#nguon("lx", "CR2032-BS-6, bản vẽ khay pin", "Lian Xin Technology", "1 trang", "https://www.lcsc.com/datasheet/C22363833.pdf")
#nguon("rep1", "Board điều khiển động cơ DC, báo cáo phần 0 đến 4", "Nguyễn Trọng Nhân", "01_DC_Motor_Controller/docs/report", "https://github.com/NguyenTrongNhan2006/PCB-Hardware-Design/blob/main/01_DC_Motor_Controller/docs/report/DC_Motor_Controller_Report.pdf")
#rail[*Board:* `hardware/STM32F407_DEVKIT.kicad_pcb`, bản A58. Mọi khoảng cách và chiều dài đo bằng `scripts/measure.py`, va chạm 3D bằng `scripts/collide.py`. Hình vẽ bằng `scripts/draw_theory.py` và `scripts/draw_board.py`. Ảnh 3D do KiCad 10 dựng. Không dùng ảnh của bên thứ ba.]

#lesson("B", "Thuật ngữ mới", "Chỉ các từ chưa có trong báo cáo 01", th: "back")
#bang((110pt, 1fr), size: 8pt, iy: 4pt, brk: true, ("Từ", "Nghĩa trong tài liệu này"),
  [ACK], [Bit xác nhận trong khung CAN: node nhận kéo bus xuống 0 để nói "đã nhận"],
  [APB1, APB2], [Hai đường clock nuôi ngoại vi của STM32, tối đa 42 và 84 MHz],
  [Arbitration], [Tranh quyền nói trên bus CAN. ID nhỏ thắng],
  [Bit stuffing], [Chèn một bit ngược sau 5 bit giống nhau để bên nhận còn chỗ chỉnh đồng hồ],
  [BOOT0], [Chân quyết định STM32 chạy chương trình từ đâu lúc khởi động],
  [CC1, CC2], [Hai chân cấu hình của USB-C, cho nguồn biết có thiết bị hay không],
  [Charge pump], [Mạch dùng tụ để bơm điện áp lên cao, ở đây nuôi điểm ảnh OLED],
  [Controller CAN], [Phần số: xếp khung, tính CRC, tranh quyền],
  [Cross-probe], [Chọn bên schematic thì bên PCB cũng được chọn, và ngược lại],
  [CPOL, CPHA], [Hai cài đặt quyết định SCK nghỉ ở mức nào và đọc bit ở sườn nào],
  [CS], [Chip Select, dây chọn thiết bị trên bus SPI, mức 0 là được chọn],
  [C#sub[L] (tụ tải)], [Điện dung mà thạch anh cần nhìn thấy để rung đúng tần số],
  [Decoupling], [Tụ nhỏ cạnh chân nguồn, cấp ngụm dòng nhanh cho chip],
  [Dominant, recessive], [Hai trạng thái của bus CAN: trội (bit 0) và lặn (bit 1)],
  [ESR của thạch anh], [Điện trở nội của thạch anh. Càng lớn càng khó khởi động],
  [Fan-out], [Đưa các chân dày của chip ra chỗ rộng bằng dây ngắn và via],
  [Ferrite bead], [Linh kiện cho DC đi qua nhưng cản nhiễu cao tần],
  [FPC], [Cáp dẻo mỏng, ở đây là chân của tấm OLED],
  [HSE, HSI], [Nguồn clock bên ngoài (thạch anh) và bên trong của STM32],
  [IAT, MAP], [Nhiệt độ khí nạp và áp suất đường ống nạp của động cơ xe],
  [I²C], [Bus hai dây SDA, SCL; mỗi chip có một địa chỉ],
  [Keep-out (vùng cấm)], [Vùng trên board mà dây hoặc via lạ không được vào],
  [Mặt phẳng tham chiếu], [Lớp đồng liền nằm sát dây tín hiệu, nơi dòng về chạy],
  [NRST], [Chân reset của STM32, mức 0 là khởi động lại],
  [Open-drain], [Chân chỉ kéo xuống được, cần điện trở kéo lên],
  [PLL], [Mạch nhân tần số clock],
  [Ratsnest], [Các sợi chỉ mảnh trong PCB Editor, báo dây nào chưa đi],
  [Rd, Rp], [Điện trở kéo xuống và kéo lên trên chân CC của USB-C],
  [RTC], [Real-Time Clock, đồng hồ thực chạy bằng pin],
  [Sample point], [Thời điểm trong một bit mà bộ nhận đọc mức của bus],
  [SPI], [Bus nhanh gồm SCK, MOSI, MISO và một CS cho mỗi thiết bị],
  [Stub], [Nhánh rẽ từ bus chính tới một node],
  [SWD], [Cổng nạp và gỡ lỗi hai dây của chip ARM],
  [Termination], [Điện trở 120 Ω ở hai đầu bus để sóng không dội lại],
  [tq, TQ], [Time quantum, lát thời gian nhỏ nhất khi chia một bit CAN],
  [Transceiver CAN], [Phần tương tự: đổi 0 và 1 thành điện áp trên hai dây],
  [VCAP], [Chân nối tụ cho LDO 1,2 V nằm trong STM32F4],
  [VDDA, VREF+], [Nguồn và điện áp chuẩn của phần analog])

#lesson("C", "Bảng chân U1", "Các chân có nối, xếp theo cạnh của chip trên board", th: "back")
#let chan = csv("pcb/u1_pins.csv", row-type: dictionary)
#let canh(t, n) = [#muc(t) #bang((26pt, 42pt, 1fr), size: 8pt, iy: 3.2pt, ("Chân", "Tên", "Net trên board"), ..chan.filter(m => m.canh == n).map(m => (m.chan, m.ten, m.net)).flatten())]
#grid(columns: (1fr, 1fr), column-gutter: 14pt, [#canh("Cạnh phải (chân 1 tới 25)", "phai") #canh("Cạnh trái (chân 51 tới 75)", "trai")], [#canh("Cạnh trên (chân 26 tới 50)", "tren") #canh("Cạnh dưới (chân 76 tới 100)", "duoi")])
#rail[Hướng trái, phải, trên, dưới tính theo board nhìn từ mặt trước. Chân không có trong bảng là chân để hở.]

#full("D", "root", (34, 18), (584, 392), "a3", 392mm, "Schematic đầy đủ (A2 thu về A3)")
#lop("E", "b-l1", "PCB: lớp 1 (F.Cu)", [Nhìn từ mặt trên. Xám GND, xanh lá 3,3 V, đỏ 5 V, vàng CAN_H, xanh dương CAN_L.])
#lop("F", "b-l2", "PCB: lớp 2 (In1.Cu)", [GND liền, 0 dây. Chấm trắng là khe chừa quanh via của net khác.])
#lop("G", "b-l3", "PCB: lớp 3 (In2.Cu)", [Mảng 3,3 V, hai đảo 5 V và dây tín hiệu. Nhìn xuyên từ mặt trên.])
#lop("H", "b-l4", "PCB: lớp 4 (B.Cu)", [Linh kiện mặt sau. Nhìn xuyên từ mặt trên, không lật gương.])
