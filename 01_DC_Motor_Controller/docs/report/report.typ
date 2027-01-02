#import "style.typ": *
#show: report
#cover()
#show: inner

// =====================================================================  MỞ ĐẦU
#modau("Giới thiệu tài liệu", "Đọc trang này trước khi vào bài")

#rail[
Dự án vẽ một board nhận nguồn 24 V và điều khiển một động cơ DC chổi than: quay hai chiều, đổi tốc độ, hãm và đo dòng. Bộ não là một board STM32F407VET6 cắm rời.

Phần 00 chỉ chỗ học KiCad và các video nên xem theo chuyên ngành. Từ phần 01, tài liệu đi từ câu hỏi "vì sao chọn mạch này" đến "từng khối trong schematic làm gì". Phần 03 đi tiếp từ schematic sang linh kiện thật: chọn mã, footprint, vật liệu và cách lắp. Phần 04 mổ xẻ tấm PCB đã vẽ: bốn lớp, đường dòng lớn, dây gate, nhiệt, và những điểm cần sửa trước khi đặt làm.
]

#sec(1, "Một phần mở đầu và bốn phần của dự án")
#bang((auto, 1fr, auto, auto), ("Phần", "Nội dung", "Trạng thái", "Trong tài liệu"),
  [*00*], [Thông tin chung: lộ trình học, nguồn và video nên xem], [Link đã mở thử, chưa xem trọn video], [Có],
  [*01*], [Chốt phương án, cơ sở lý thuyết, block diagram], [Xong], [Có],
  [*02*], [Schematic: sheet gốc A3 và ba sheet A4], [Xong, ERC 0 lỗi], [Có],
  [*03*], [BOM, footprint, vật liệu và lắp ráp], [BOM và footprint xong; F1, R14, R hãm chờ đo motor], [Có, mức tổng quan],
  [*04*], [Vẽ PCB 4 lớp, kiểm tra, xuất file gia công], [Rev A vẽ xong, DRC 0 lỗi. *Chưa đặt làm*], [Có])

#sec(2, "Cách đọc")
- Mỗi hình có một dòng chú thích ngay dưới. Hình cắt từ schematic có #num(1) #num(2) #num(3) chỉ đúng linh kiện được giải thích.
- Trong hình vẽ, #text(fill: rgb("#DC2626"), weight: 700)[đỏ] là nguồn và dòng lớn, #text(fill: rgb("#2563EB"), weight: 700)[xanh dương] là lệnh điều khiển, #text(fill: rgb("#15803D"), weight: 700)[xanh lá] là tín hiệu đo, #text(fill: rgb("#EA580C"), weight: 700)[cam] là đường dòng điện chạy.
- Bài nào còn việc dở thì có ô #text(fill: rgb("#B91C1C"), weight: 700)[CHƯA LÀM] ngay đầu bài. Ảnh chụp từ bên ngoài có ghi tên tác giả và giấy phép ngay dưới ảnh.
- Số trong ngoặc vuông như #c("drv", p: "tr. 14") là nguồn, tra ở cuối tài liệu. Bấm vào để nhảy tới nguồn.

#canhbao(label: "Giới hạn của tài liệu")[Mọi con số đều trích từ datasheet hoặc tự tính. *Chưa có gì được mô phỏng hay đo trên board thật.* Thông số motor lấy từ catalog đọc gián tiếp, và chưa biết motor trong lab thuộc loại cuộn dây nào.]

#sec(3, "Mục lục")
#mucluc()

// =====================================================================  PHẦN 00
#part("00", "Thông tin chung", "General: học ở đâu, xem gì trước, xem gì cho chuyên ngành", "p0", (
  ("00.1", "Lộ trình học", "Tám chặng từ mở KiCad đến board bốn lớp, và chỗ bạn đang đứng"),
  ("00.2", "Nguồn tiếng Việt", "Nên xem trước: KiCad 10, bài giảng layout, nhận xét bài cầu H"),
  ("00.3", "Nguồn tiếng Anh và board bốn lớp", "Khóa KiCad 9 và 10, tài liệu chính thức, 2 lớp hay 4 lớp"),
  ("00.4", "Nên xem: BMS, motor, ô tô", "Video theo chuyên ngành và bốn board mở để mở bằng KiCad"),
  ("00.5", "Mô phỏng và xem 3D", "Mô phỏng phần nào của board này, soát gì trong 3D viewer")))

// ---------------------------------------------------------------- 00.1
#lesson("00.1", "Lộ trình học", "Học vẽ board là một con đường có thứ tự, không phải một danh sách video", th: "p0", brk: false)
#sec(1, "Tám chặng")
#rail[
  Một board đi qua cùng một chuỗi việc, dù nó là mạch nháy LED hay hộp điều khiển trên ô tô. Học theo đúng chuỗi đó thì mỗi video xem xong đều dùng được ngay.

  Hình dưới đặt tám chặng lên một con đường. Board động cơ của báo cáo này đã qua bảy chặng, tức là bản vẽ đã xong. Việc kế tiếp là đặt làm và đo.
]
#hinh("g-road")[Lộ trình từ mở KiCad lần đầu đến ghép được mạch chuyên ngành. Trạng thái tính cho board động cơ DC của dự án.]
#bang((26pt, 1.1fr, 1.5fr, 1.35fr), ("", "Chặng", "Dấu hiệu đã xong chặng", "Học ở đâu"),
  [1], [Làm quen KiCad], [Mở được project này, đi vào được từng sheet con], [Bài 00.2, hàng đầu],
  [2], [Schematic và ERC], [ERC 0 lỗi, và giải thích được vì sao có từng linh kiện], [Bài 00.2, phần 02],
  [3], [Symbol, footprint], [Tự vẽ được một footprint từ bản vẽ của hãng], [Bài 00.2, bài 03.5],
  [4], [BOM], [Mỗi dòng có mã đặt hàng và một mã thay], [Bài 03.1 đến 03.6],
  [5], [PCB và DRC], [DRC (máy soát khoảng cách đồng) 0 lỗi, không còn dây chưa nối], [Bài 00.2, 00.3, phần 04],
  [6], [3D viewer], [Không linh kiện nào va nhau hay quay ngược], [Bài 00.5],
  [7], [Từ 2 lên 4 lớp], [Nói được lớp nào làm gì và dòng về đi đường nào], [Bài 00.3, 03.7, 04.2],
  [8], [Mạch chuyên ngành], [Đọc được schematic của một BMS hay một ECU lạ], [Bài 00.4])

#sec(2, "Bốn cửa sổ của KiCad")
#rail[
  KiCad không phải một chương trình mà là một bộ cửa sổ dùng chung một project. Người mới hay lạc vì không biết mình đang ở cửa sổ nào. Chỉ cần nhớ bốn cái dưới đây.
]
#hinh("g-windows")[Bốn cửa sổ và cách đi giữa chúng. Phím tắt theo tài liệu KiCad 10 #c("kisch") #c("kipcb").]
#nho[Dữ liệu chảy từ schematic sang PCB. Thấy sai trên PCB thì sửa ở *schematic* rồi bấm `F8` lại, đừng sửa riêng trên PCB. Sửa một bên là hai bản vẽ lệch nhau.]

#sec(3, "Xem video thế nào cho ra kết quả")
#buoc(
  [*Xem một chặng, không xem hết.* Xem xong chặng nào thì làm chặng đó trên board của mình rồi mới xem tiếp.],
  [*Mở KiCad cạnh video.* Dừng lại và làm theo từng thao tác. Chỉ ngồi xem thì hôm sau quên phím tắt.],
  [*Hỏi "vì sao", đừng chép "bao nhiêu".* Giá trị trong video tính cho mạch của họ. Lấy cách chọn, rồi tính lại bằng số của mình.],
  [*Đối chiếu datasheet.* Video có thể sai hoặc cũ. Khi video và datasheet nói khác nhau, tin datasheet.],
  [*Ghi lại một dòng* cho mỗi video: học được gì, áp dụng vào đâu trên board.])
#canhbao(label: "Cài KiCad từ đúng chỗ")[Chỉ tải KiCad từ trang chính thức `kicad.org`. Khi tìm "KiCad" bằng tiếng Việt, YouTube trả về nhiều playlist cùng kiểu tên "tải và cài siêu nhanh". Không tải file cài đặt từ link trong phần mô tả video.]

// ---------------------------------------------------------------- 00.2
#lesson("00.2", "Nguồn tiếng Việt", "Nên xem trước, vì nghe tiếng mẹ đẻ thì chỉ còn phải học một thứ mới", th: "p0")
#tt([Mở thử từng link ngày 01/01/2027: còn sống, đúng tên, đúng kênh.], [Chưa xem trọn video nào. Chọn theo tên, kênh, mô tả và thời lượng.])
#sec(1, "Trục chính: một khóa KiCad 10 ngắn")
#rail[
  Kênh *Điện tử & AI* có loạt bài "KiCad v10, tự học thiết kế mạch điện tử". Đây là nguồn tiếng Việt duy nhất tìm được dùng đúng KiCad 10 và đi đủ từ schematic đến xuất Gerber, bộ file gửi cho xưởng làm board. Cả loạt khoảng 1 giờ 40 phút nếu bỏ bài 6, vì bài đó nói về gia công board.
]
#bang((1.9fr, 46pt, 1.5fr), ("Video", "Dài", "Xem để làm được gì"),
  [#xem("PLGO08UEBZa70", "KiCad v10, tự học thiết kế mạch điện tử (cả loạt)", "Điện tử & AI, KiCad 10")], [14 video], [Mở playlist, xem từ bài 1],
  [#xem("RvQI2o8LGdM", "Bài 1: quy trình 7 bước thiết kế PCB", "Điện tử & AI, KiCad 10")], [7:44], [Thấy toàn cảnh trước khi bấm chuột],
  [#xem("8UDCxEzNF4E", "Bài 2: môi trường ECAD và quản lý dự án", "Điện tử & AI, KiCad 10")], [14:52], [Biết file nào là file nào trong project],
  [#xem("Vu1FCnLR3ZI", "Bài 3: thiết kế schematic và bắt lỗi ERC", "Điện tử & AI, KiCad 10")], [22:55], [Đọc hiểu thông báo ERC],
  [#xem("rRcq_35WTik", "Bài 4: thư viện ECAD, QFN-24 và thermal pad", "Điện tử & AI, KiCad 10, hai phần")], [19:19], [Đúng loại vỏ của U7 (DRV8701E)],
  [#xem("TY4Ki4ZcnQ4", "Bài 5: layout một lớp và kiểm tra", "Điện tử & AI, KiCad 10, hai phần")], [16:04], [Làm quen đi dây trên mạch nhỏ],
  [#xem("5k34y6uajIQ", "Bài 7: PCB 2 lớp SMD, GND liền, xuất Gerber và BOM", "Điện tử & AI, KiCad 10, hai phần")], [20:04], [Bài sát với board này nhất trong loạt])

#sec(2, "Đào sâu từng kỹ năng: kênh Son-Elec")
#rail[
  *Son-Elec* dạy KiCad cho lớp online và đăng lại phần sửa bài. Điểm hay là được xem người có nghề *chỉ lỗi trên bài của học viên*, thứ mà video hướng dẫn thường không có. Xem theo lúc cần, không cần theo thứ tự.
]
#bang((62pt, 1.9fr, 40pt, 1.4fr), ("Việc", "Video", "Dài", "Liên quan tới board này"),
  [Schematic], [#xem("roDRYieGPaE", "Phân biệt các loại Label và thiết lập Net Class", "Son-Elec")], [9:56], [Đặt bề rộng cho VM, OUT1, OUT2],
  [Footprint], [#xem("IHJxc3CPgTU", "Thiết kế footprint theo datasheet", "Son-Elec")], [16:47], [Như U7, Q và J trong bài 03.5],
  [BOM], [#xem("7NmxqYhXJcI", "Chỉnh sửa file BOM và upload lên Digikey mua hàng", "Son-Elec")], [12:11], [Chặng sau của bài 03.1],
  [Sang PCB], [#xem("Lh4lXFwAXys", "Sửa lỗi xuất từ nguyên lý sang PCB không khớp chân", "Son-Elec")], [5:56], [Lỗi hay gặp ở lần bấm `F8` đầu],
  [Các lớp], [#xem("qVS-7chYxts", "Phân tích các thành phần layer cần thiết, P1/3", "Son-Elec")], [12:01], [Mask, paste, silkscreen, courtyard],
  [Đặt linh kiện], [#xem("Rwe2Smj2jyA", "Kinh nghiệm trong bố trí linh kiện và đi dây", "Son-Elec")], [16:39], [Xem cùng bài 04.3],
  [Phủ đồng], [#xem("Ug9bUUTlgA8", "Phân tích lỗi \"thắt cổ chai\" trong khi phủ mass", "Son-Elec")], [14:46], [Đường 8 A không được có chỗ hẹp],
  [Cầu H], [#xem("o7EDRsWKZrk", "Nhận xét layout bài mạch cầu H của học viên", "Son-Elec")], [7:53], [Cùng loại mạch, xem lỗi của người khác],
  [Cả loạt], [#xem("PLrpZFkmBLoKSxjTgiq94UmIHdWzNpveIu", "Học phân tích và thiết kế PCB trên KiCad", "Son-Elec, 40 video")], [], [Tra khi vướng])

#sec(3, "Làm trọn một mạch nhỏ, rồi nhìn lên nhiều lớp")
#bang((1.9fr, 44pt, 1.55fr), ("Video", "Dài", "Vì sao nên xem"),
  [#xem("wMbe_XGZByg", "Vẽ mạch in với KiCad, bài 3: mạch điều chỉnh tốc độ động cơ DC cơ bản", "VMTech Labs, bản KiCad cũ, đăng khoảng 3 năm trước")], [50:00], [Mạch motor đơn giản nhất: một chiều, chưa có cầu H. So với board này để thấy nó thiếu gì],
  [#xem("PLkpRviP5ODp1K3_IW87C-wrCdEPKwcJir", "Vẽ mạch in với KiCad: LM7805, LM2596, động cơ DC, nghịch lưu", "VMTech Labs, 5 video")], [2 giờ 39], [Bốn mạch trọn vẹn từ dễ đến khó, hợp để tập tay],
  [#xem("Lq4kX3aGrxs", "Thiết kế PCB 6 lớp, bài 15: chọn số lớp và cách xếp lớp", "vienkmt, tên video không ghi phần mềm dùng")], [12:49], [Cách nghĩ về số lớp dùng được cho cả board 4 lớp],
  [#xem("81XV6nVL6Wc", "Thiết kế PCB 6 lớp, bài 13: bố trí các khối nguồn DC-DC", "vienkmt")], [30:03], [Áp dụng cho U2, U3 và L1, L2])
#rail[Chưa tìm được khóa tiếng Việt nào dạy trọn một board *4 lớp bằng KiCad*. Phần đó phải dùng nguồn tiếng Anh ở bài 00.3.]

// ---------------------------------------------------------------- 00.3
#lesson("00.3", "Nguồn tiếng Anh và board bốn lớp", "Từ mạch đầu tiên đến bốn lớp, và vì sao board này chọn bốn lớp", th: "p0")
#sec(1, "Từ cơ bản đến nâng cao")
#rail[
  KiCad 9 và KiCad 10 giống nhau ở gần hết thao tác vẽ. Video KiCad 9 vẫn theo được, chỉ vài nút và hộp thoại nằm khác chỗ. Bật phụ đề tự dịch của YouTube nếu nghe chưa kịp.
]
#bang((54pt, 1.9fr, 46pt, 1.4fr), ("Mức", "Video", "Dài", "Xem để"),
  [Cơ bản], [#xem("3NSjzMN1xyc", "Learn KiCAD10 in 7 steps", "The Design Graveyard, KiCad 10")], [31:48], [Đi hết một vòng trong nửa giờ],
  [Cơ bản], [#xem("PLEBQazB0HUyQ5YJSdCBb79orXaR3Uk5vm", "KiCad 9.0, Getting Started (7 phần)", "DigiKey, KiCad 9")], [1 giờ 01], [Chia nhỏ từng việc, dễ dừng lại làm theo],
  [Trung bình], [#xem("g3vxpdG1chs", "KiCad 10 Made Simple, From Zero Experience To A Real PCB", "EmbeddedU, KiCad 10")], [2:10:09], [Một project trọn vẹn bằng đúng KiCad 10],
  [Trung bình], [#xem("QUDk8r5OVR0", "STM32 Hardware Design from Scratch in KiCad 10, part 1", "Shourov Paul, KiCad 10")], [33:45], [Hiểu bên trong board MCU đang cắm vào J4],
  [Nâng cao], [#xem("O-zNn5k5Bn4", "KiCad 9 Hardware Design Tutorial, 1/2: schematic", "Phil's Lab số 165, KiCad 9")], [1:56:17], [Cách một kỹ sư nghĩ khi vẽ từng khối],
  [Nâng cao], [#xem("igQWdVGZGpI", "KiCad 9 Hardware Design Tutorial, 2/2: PCB", "Phil's Lab số 166, KiCad 9")], [2:31:45], [Đặt linh kiện, đi dây, phủ đồng cho board thật],
  [4 lớp], [#xem("QoU0WWNgO2g", "Design an ESP32-S3 IoT 4-layer PCB, Complete Guide", "made by morten, KiCad 9")], [3:22:15], [Board 4 lớp từ đầu đến cuối],
  [4 lớp], [#xem("LO9AO0XTX3M", "Design & assemble an ESP32 IoT 4-layer PCB", "Tech Explorations, KiCad 9")], [5:52:21], [Chậm và kỹ hơn. Bỏ đoạn lắp ráp ở cuối],
  [Nghề], [#xem("W-9w_EDOKKA", "How Professionals Use KiCad (with Petr Dvorak)", "Robert Feranec")], [1:27:46], [Thói quen của người làm nghề])

#sec(2, "Hai lớp hay bốn lớp")
#rail[
  Dòng điện đi ra bao nhiêu thì phải quay về nguồn bấy nhiêu. Người mới chỉ vẽ đường đi, quên đường về. Đường về nằm ở GND, và với tín hiệu nhanh nó muốn chạy *ngay dưới* dây tín hiệu.
]
#rail[
  Board hai lớp vẫn làm tốt được nếu giữ lớp dưới gần như liền. Nhưng mạch càng nhiều dây thì lớp dưới càng bị cắt nhiều, và dòng về phải đi vòng. Thêm hai lớp là mua lại một tấm GND nguyên vẹn.
]
#bang((84pt, 1fr, 1.15fr), ("", "2 lớp", "4 lớp"),
  [Hợp với], [Mạch thưa dây, tín hiệu chậm], [Mạch có phần công suất cạnh phần đo, MCU],
  [GND], [Dùng chung với dây tín hiệu, dễ bị cắt], [Có riêng một lớp, không đi dây trên đó],
  [Tản nhiệt], [Chỉ có hai mặt đồng], [Thêm đồng ở lớp trong, nối bằng via],
  [Giá], [Rẻ hơn], [Đắt hơn, tùy xưởng. Chưa xin báo giá],
  [Trong ba project], [Chưa có board nào], [Board 03 đã vẽ xong 4 lớp. Board 01 chọn 4 lớp, lớp 2 là GND])
#hinh("g-layers")[Cùng một dây tín hiệu. Bên trái GND bị một dây khác cắt thành khe, bên phải GND còn nguyên một tấm.]
#hieusau[Bài tập gần nhất nằm ngay trong repo: mở board `03_STM32F407VET6devkit_CAN` bằng KiCad, tắt hết các lớp, chỉ bật In1.Cu. Đó là một tấm GND liền, không có dây nào đi trên đó. Board 01 cần một lớp y như vậy.]

#sec(3, "Tài liệu để đọc và tra")
#bang((1.5fr, 1.5fr), ("Tài liệu", "Dùng khi nào"),
  [#link("https://docs.kicad.org/10.0/en/getting_started_in_kicad/getting_started_in_kicad.html")[*Getting Started in KiCad 10*] #c("kigs")], [Lần đầu mở KiCad. Có bài thực hành trọn vẹn từ project đến 3D viewer],
  [#link("https://docs.kicad.org/10.0/en/eeschema/eeschema.html")[*Schematic Editor, KiCad 10*] #c("kisch")], [Tra một nút lạ, sheet phân cấp, ERC, mô phỏng],
  [#link("https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html")[*PCB Editor, KiCad 10*] #c("kipcb")], [Khai báo các lớp, luật DRC, phủ đồng, 3D viewer, xuất file],
  [*Best Practices for Board Layout of Motor Drivers* #c("lay")], [Cùng lúc với phần 04],
  [*Datasheet DRV8701* #c("drv"), mục Layout], [Khi đặt U7, tụ bơm điện và shunt])
#rail[Tài liệu KiCad 10 chưa có bản tiếng Việt: mở địa chỉ tiếng Việt thì trang trả về bản tiếng Anh. Trình duyệt dịch tự động đọc được, trừ tên menu, nên đọc tên menu bằng tiếng Anh.]

// ---------------------------------------------------------------- 00.4
#lesson("00.4", "Nên xem: BMS, motor, ô tô", "Ba loại board của chuyên ngành, và chúng giống nhau tới đâu", th: "p0")
#sec(1, "Ba board là ba đoạn của một hệ thống")
#rail[
  Xe điện nào cũng có một pack pin, một mạch canh pin, một mạch lái motor và nhiều hộp điều khiển nói chuyện với nhau. Ba project trong repo là bản thu nhỏ của hệ thống đó.
]
#hinh("g-major")[Ba board nối với nhau ra sao, và mỗi board giải cùng một việc theo cách nào. Board 02 mới có thiết kế, chưa vẽ schematic.]
#nho[Học kỹ một board thì đã hiểu quá nửa board kế tiếp. Chống ngược cực, MOSFET, shunt và buck lặp lại khắp nơi; cái khác là *IC trung tâm* và *chuyện gì xảy ra khi hỏng*.]
#anhs(104pt, (1fr, 1.35fr, 1fr),
  ("bms_c1.jpg", [Board BMS mở, cùng IC BQ76952 với project 02. Trái là MOSFET, phải là dây cell.]),
  ("drv8701_3d.jpg", [Board hai cầu H dùng DRV8701, xem trong 3D viewer của KiCad.]),
  ("a56_front.jpg", [Board 03 của dự án, STM32F407 và CAN, 4 lớp.]))

#sec(2, "Điều khiển động cơ DC")
#bang((1.9fr, 46pt, 1.6fr), ("Video", "Dài", "Xem để"),
  [#xem("u9bfSr_8dU0", "Điều khiển MOSFET phía điện áp cao trong mạch cầu H", "Bùi Đại Dương, tiếng Việt")], [16:31], [Nền cho bài 01.2: vì sao gate phía trên cần điện áp cao hơn VM],
  [#xem("Rlbk4kxo8RA", "Design of DC Motor Driver/Controller using DRV8701 in KiCAD", "Magnetized Labs, tiếng Anh, 04/2026")], [10:53], [*Cùng IC với board này.* Có schematic, PCB và hình 3D],
  [#xem("TXMtbqLN8es", "DC Motor Speed Controller PCB Hardware Design in KiCad", "Maya crazy A B C, tiếng Anh")], [12:20], [Mạch nhỏ, xem để quen nhịp từ schematic sang layout],
  [#xem("dJjxcjJOlN0", "ESC Hardware Design", "Phil's Lab số 66, tiếng Anh, video có tài trợ")], [18:39], [Ba pha thay vì một cầu H, nhưng cách đặt MOSFET và shunt giống nhau],
  [#xem("AmfLhT5SntE", "Switching Regulator PCB Design", "Phil's Lab số 60, tiếng Anh")], [25:06], [Layout mạch buck, dùng cho U2 và U3],
  [#xem("PLdUFNJ5KIl3zW_L9Hyze8xBLe6gypI9FZ", "Designing DC/DC Converters in KiCad", "Kevin Does EE, tiếng Anh, bản KiCad cũ")], [5 video], [Buck 24 V xuống 5 V, cùng bài toán với U3. Bỏ video cuối về đo thử])
#canhbao(label: "Xem để học cách nghĩ, đừng chép giá trị")[Video DRV8701 dùng shunt 5 mΩ và ghi dòng tải khoảng 29 A, theo mô tả của tác giả. Board này dùng shunt 20 mΩ và cắt ở khoảng 8 A. Chép nguyên giá trị shunt thì ngưỡng cắt dòng của U7 sẽ cao gấp bốn.]

#sec(3, "Mạch quản lý và bảo vệ pin (BMS)")
#bang((1.9fr, 46pt, 1.6fr), ("Video", "Dài", "Xem để"),
  [#xem("qfGj3WH6rPk", "Tìm hiểu nguyên lý hoạt động mạch BMS bảo vệ pin", "Điện Tử Udanchi, tiếng Việt")], [13:50], [Hiểu mạch bảo vệ pin phổ thông trước khi sang IC lớn],
  [#xem("f0sG9cH1m8Q", "Introduction to the BQ76942 / BQ76952", "Texas Instruments, tiếng Anh")], [4:40], [Làm quen đúng IC của project 02],
  [#xem("_uG8abjeupo", "BQ76942 / BQ76952: FET configurations and cell balancing", "Texas Instruments, tiếng Anh")], [9:53], [Vì sao hai MOSFET quay lưng vào nhau, cân bằng cell chạy ra sao],
  [#xem("Iu1HuxDV6GM", "Creating the Schematic for BQ769x2 Battery Monitors", "Texas Instruments, tiếng Anh")], [27:41], [*Xem trước khi vẽ schematic 02.* Hãng chỉ cách vẽ cho đúng IC],
  [#xem("dHi4b9t5NYw", "Talking About Schematic and PCB: battery management circuit", "Robert Feranec, tiếng Anh")], [59:16], [Nghe hai kỹ sư đọc một mạch quản lý pin mã nguồn mở],
  [#xem("PLJJ-NKzzRQygLr5ta54anSxbbq5CFP0W2", "BMS Design Series, xem phần 01 đến 05", "EETEngineer, tiếng Anh, IC BQ77915")], [nhiều giờ], [Từ yêu cầu, chọn cell, chọn IC, đến schematic và PCB])
#canhbao(label: "Pin lithium")[Tập bằng bản vẽ và mô phỏng là an toàn. Khi tới lúc thử thật, design của project 02 yêu cầu dùng nguồn chỉnh và cầu điện trở giả cell trước, rồi mới nối pin.]

#sec(4, "Điện tử ô tô và ECU")
#rail[*ECU* (Electronic Control Unit) là hộp điều khiển điện tử trên xe: đọc cảm biến, tính toán, rồi lái van, rơ-le hoặc motor. Chúng nói chuyện với nhau qua *CAN*, một cặp dây chung cho nhiều hộp.]
#bang((1.9fr, 46pt, 1.6fr), ("Video", "Dài", "Xem để"),
  [#xem("PTqtd2FQhss", "Phân tích mạch nguồn hộp ECM xe Toyota Innova 2014", "Học điện ô tô online, VATC, tiếng Việt")], [6:11], [Thấy một ECU thật lấy nguồn từ ắc quy qua relay và khóa điện],
  [#xem("CekKXjznUEI", "Hướng dẫn vẽ mạch in cho ECU ô tô, phần 1", "Nam Phương Automation, tiếng Việt, tên video không ghi phần mềm")], [3:21:14], [Video tiếng Việt hiếm có về vẽ mạch ECU],
  [#xem("L74c2ZLB_7Y", "Hướng dẫn vẽ mạch in cho ECU ô tô, phần 2", "Nam Phương Automation, tiếng Việt")], [3:26:44], [Phần tiếp theo],
  [#xem("bAszWWh4dEY", "What's Inside a Car ECU? How ECU Hardware Works", "Hackster Automotive, tiếng Anh")], [14:44], [Bản đồ các khối của một ECU: MCU, CAN, bộ nhớ, nguồn],
  [#xem("VKNWuQLxVVU", "Designing My First Ever Automotive PCB in KiCad", "Garage Tinkering, tiếng Anh")], [35:33], [Một người làm board ô tô lần đầu, bằng KiCad],
  [#xem("1AviyicSTP0", "STM32 CAN Bus Dev Board PCB Design, part 1: schematic", "PajoPCB, tiếng Anh. Phần 2 làm bằng EasyEDA")], [34:40], [So với board 03, cùng ý tưởng STM32 và CAN],
  [#xem("V6vwgGb58K8", "Make a Great Automotive PCB for EMC & Thermal", "Monolithic Power Systems, tiếng Anh")], [35:07], [Vì sao board ô tô khắt khe hơn về nhiễu và nhiệt])
#hieusau(label: "Board ô tô khác board thường ở đâu")[
  Nguồn xe không sạch: khi ắc quy tuột ra lúc máy phát đang chạy, đường 12 V có thể vọt lên rất cao trong tới vài trăm mili giây, gọi là *load dump*. Dây ắc quy cũng có thể bị đấu ngược. Vì vậy ECU thường bắt đầu bằng đúng hai khối mà board này đã có: chống ngược cực và TVS.

  Khác nữa là linh kiện phải qua tiêu chuẩn cho ô tô (họ AEC-Q) và board phải chịu rung, nóng, ẩm nhiều năm. Board 01 *không* nhắm tới các tiêu chuẩn đó.
]

#sec(5, "Bốn board mở để mở bằng KiCad")
#rail[Xem video là nhìn người khác lái xe. Mở file gốc, bấm vào từng dây, là ngồi vào ghế lái. Bốn board dưới đây đều có file KiCad.]
#bang((1.25fr, 1.2fr, 1.7fr), ("Board", "Loại", "Mở ra rồi tìm gì"),
  [#link("https://github.com/CaptainJaja/DRV8701_2Motors")[*DRV8701_2Motors*]], [Hai cầu H, cùng họ IC với board 01], [Tụ quanh U, shunt, khoảng cách từ driver đến gate],
  [#link("https://github.com/LibreSolar/bms-c1")[*LibreSolar BMS C1*]], [BMS 3 đến 16 cell, BQ76952], [Nhánh nạp trước, lọc dây cell, mảng đồng công suất],
  [#link("https://github.com/rusefi/hw_microRusEfi")[*microRusEFI*]], [ECU động cơ xăng], [Khối nguồn vào, ngõ ra lái kim phun, đầu nối],
  [#link("https://github.com/speeduino/Hardware")[*Speeduino Hardware*]], [ECU mở, nhiều phiên bản], [So các phiên bản để thấy họ sửa gì qua từng lần])
#rail[Mỗi board có giấy phép riêng. Xem và học thì thoải mái; chép một phần vào board của mình thì phải đọc giấy phép và ghi nguồn. Hai board đầu đã được phân tích kèm ảnh trong thư mục `reference/` của project 01 và 02.]

// ---------------------------------------------------------------- 00.5
#lesson("00.5", "Mô phỏng và xem 3D", "Hai cách bắt lỗi trước khi tốn tiền làm board", th: "p0")
#tt([Chọn phần đáng mô phỏng và danh sách soát 3D.], [Chưa chạy mô phỏng nào. Ảnh 3D của board 01 nằm ở bài 04.1.])
#sec(1, "Mô phỏng ngay trong KiCad")
#rail[
  KiCad có sẵn bộ mô phỏng dùng lõi *ngspice* #c("kisch"). Vẽ mạch, gắn mô hình cho từng linh kiện, rồi xem điện áp và dòng điện thay đổi theo thời gian.

  Điểm khó không phải là bấm nút chạy mà là *tìm mô hình*. Điện trở, tụ, diode cơ bản có sẵn. IC như DRV8701E hay LMR51610 thì phải tự tìm mô hình của hãng, và không phải IC nào cũng có bản chạy được trong KiCad.
]
#bang((1.9fr, 40pt, 1.5fr), ("Video", "Dài", "Xem để"),
  [#xem("nvtybUhoTOQ", "ngspice in KiCad 8: simulation basics", "Danh sách phát của kênh KiCad, tiếng Anh")], [5:30], [Chạy được mô phỏng đầu tiên],
  [#xem("NpxQedV0qpI", "ngspice in KiCad 8: inverting amplifier with generic opamp", "Danh sách phát của kênh KiCad, tiếng Anh")], [12:38], [Dùng mô hình có sẵn cho op-amp],
  [#xem("PL-reVyOy0P87Rh0A5iAa0bIVUVvFffghv", "ngspice in KiCad 8, cả loạt 7 video", "Kênh KiCad, tiếng Anh")], [1 giờ 22], [Học tiếp khi đã chạy được hai bài trên])
#muc("Nên mô phỏng phần nào của board này")
#bang((1.15fr, 1.5fr, 1.35fr), ("Phần", "Câu hỏi cần trả lời", "Độ khó"),
  [Lọc RC của đường đo dòng], [Bao lâu sau khi dòng đổi thì ADC thấy đúng giá trị?], [Dễ, chỉ có R và C],
  [Chia áp đo VM], [Điện áp tại chân ADC khi VM bằng 28 V là bao nhiêu?], [Dễ, so được với tính tay],
  [Tụ đầu vào và dây nguồn], [Cắm điện thì điện áp vọt lên bao nhiêu?], [Vừa, phải đoán điện cảm của dây],
  [Một nửa cầu H với motor], [Dòng gợn bao nhiêu khi PWM 20 kHz?], [Vừa, motor thay bằng R, L và một nguồn áp],
  [DRV8701E, buck LMR51610], [Khởi động, bảo vệ, vòng hồi tiếp], [Khó, cần mô hình của hãng. Để sau])
#nho[Mô phỏng hai hàng đầu trước, vì đã biết trước đáp án từ phần 01 và 02. Khi mô phỏng khớp với số tính tay thì mới đủ tin để dùng nó cho chỗ chưa biết.]

#sec(2, "3D viewer: soát bằng mắt")
#rail[
  DRC chỉ biết đồng và khoảng cách. Nó không biết đầu nối quay ngược hay tụ cao che mất lỗ vít. Những lỗi đó chỉ mắt người thấy, và thấy nhanh nhất khi xem 3D.
]
#hinh("g-see3d", width: 92%)[Bốn lỗi DRC thường không báo nhưng 3D viewer cho thấy ngay.]
#block(breakable: false, width: 100%, above: 6pt, below: 8pt)[#align(center, image("photos/a56_layout.jpg", width: 50%)) #cap[Board 03 nhìn từ hai mặt. Mặt sau mang pin CR2032 và hai biến trở.]]
#bang((1.9fr, 40pt, 1.5fr), ("Video", "Dài", "Xem để"),
  [#xem("I31sNmrmHDg", "KiCad 8: 3D viewer", "Tech Explorations, tiếng Anh")], [3:07], [Xoay, tắt bật từng loại linh kiện],
  [#xem("MeFAjyUaPfo", "Master KiCAD 10 3D Models in 10 Minutes", "The Design Graveyard, tiếng Anh, KiCad 10")], [9:16], [Gắn mô hình 3D cho footprint tự vẽ như U7])
#rail[Bấm `Alt+3` trong PCB Editor để mở #c("kipcb"). Mô hình chỉ hiện khi footprint đã gắn file 3D, nên một chỗ trống trong hình chưa chắc là chỗ trống thật.]
#soat([Miệng các đầu nối J1, J3, J5 quay ra mép board], [Tụ C1, C2 không che lỗ vít, không chạm nắp hộp], [Chấm chân 1 của mọi IC trùng dấu trên board], [Board MCU ở J4 không đè linh kiện cao], [MOSFET có chỗ gắn tản nhiệt nếu cần], [Chữ tên linh kiện đọc được, không bị vỏ che])

#sec(3, "Nếu chỉ có bốn giờ")
#rail[Bảng này gom phần đáng xem nhất, xếp theo thứ tự dùng ngay cho board 01 rồi mới tới chuyên ngành.]
#bang((20pt, 2.3fr, 52pt, 1.4fr), ("", "Xem", "Dài", "Rồi làm ngay"),
  [1], [Điện tử & AI, bài 1 đến 5 và bài 7], [1 giờ 41], [Mở schematic 01, chạy lại ERC],
  [2], [Bùi Đại Dương, MOSFET phía điện áp cao], [17 phút], [Đọc lại bài 01.2],
  [3], [Magnetized Labs, DRV8701 trong KiCad], [11 phút], [So với sheet `gate_driver`],
  [4], [Son-Elec, nhận xét layout cầu H và thắt cổ chai], [23 phút], [Ghi năm điều cần tránh],
  [5], [TI, vẽ schematic cho BQ76952], [28 phút], [Phác sheet `afe` của project 02],
  [6], [Hackster, bên trong một ECU], [15 phút], [Chỉ ra các khối đó trên board 03])
#rail[Cộng lại khoảng 3 giờ 15 phút xem, phần còn lại để làm. Danh sách này cố ý bỏ qua video về hàn, làm board và đo thử. Các việc đó thuộc chặng sau khi PCB đã vẽ xong.]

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

#muc("Vì sao phải có đủ bốn công tắc")
#rail[
  Cách đơn giản nhất để điều khiển motor là đặt một MOSFET giữa motor và GND. Băm nhanh con MOSFET đó thì motor chạy nhanh hay chậm tùy ý. Nhưng dòng chỉ đi được một chiều, nên motor chỉ quay một hướng và không hãm được bằng điện.

  Đặt hai MOSFET chồng lên nhau thì được một *nửa cầu*. Điểm giữa của nó nối được lên VM hoặc xuống GND. Dòng motor giờ đi được hai chiều nên đã hãm được, nhưng motor vẫn chỉ quay một hướng, vì đầu dây kia gắn chết vào GND.

  Hai nửa cầu cho phép *mỗi đầu dây motor* tự chọn VM hoặc GND. Đây là mạch ít linh kiện nhất làm được cả ba việc: quay hai chiều, chỉnh tốc độ và hãm ở cả hai chiều.
]
#hinh("x-topo")[Từ một công tắc đến cầu H. Ô xanh là các góc phần tư mà mạch đi vào được; trục ngang là mô-men T, trục đứng là tốc độ ω. Bốn góc này được giải thích ở bài 01.3.]

#muc("Từ bài toán đến con số thiết kế")
#rail[
  Trước khi chọn linh kiện, phải đổi câu "điều khiển một motor" thành những con số. Người thiết kế schematic làm việc với con số, không làm việc với mong muốn. Mỗi dòng dưới đây sẽ quyết định vài linh kiện ở phần 2.
]
#bang((1.15fr, 52pt, 1.5fr, 1.1fr), ("Câu hỏi", "Con số", "Lấy từ đâu", "Quyết định cái gì"),
  [Nguồn bao nhiêu vôn?], [24 V], [Gần điện áp định mức của cuộn dây 25 V], [Buck, tụ, cầu chia áp],
  [Dòng chạy lâu dài?], [3,9 A], [Catalog, cuộn 25 V #c("tama")], [F1, R14, bề rộng đường đồng],
  [Dòng lớn nhất cho phép?], [8,1 A], [Mức cắt khi VREF = 3,3 V và R14 = 20 mΩ], [Giắc J1, J3, công suất R14],
  [VM cao nhất là bao nhiêu?], [45,4 V], [Mức kẹp của D3, phải thấp hơn 47 V của U7], [MOSFET 60 V, tụ bulk 63 V],
  [Băm nhanh cỡ nào?], [20 kHz], [Vừa qua ngưỡng tai nghe, gợn dòng còn 0,33 A], [Dòng gate, nhiệt MOSFET],
  [Có phải hãm không?], [Có], [Yêu cầu chạy đủ bốn góc phần tư], [Tụ bulk, mạch hãm, R hãm],
  [MCU chịu bao nhiêu vôn?], [3,3 V], [Ngõ vào ADC của STM32], [R12/R13, R18/R19, U8])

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

#muc("So sánh hai phương án sao cho công bằng")
#rail[
  Nhìn riêng một con IC thì IR2184 thắng: rẻ, có chân cắm, dễ thay. Nhưng phải so *cả cụm mạch* làm được cùng một việc.

  Chọn IR2184, bạn cần thêm nguồn 10–20 V, hai bộ bootstrap, một op-amp đo dòng, một mạch so áp để cắt dòng và một mạch phát hiện chập. Mỗi thứ thêm vào là một chỗ có thể vẽ sai và một nhóm linh kiện phải tìm mua.

  DRV8701E gom các phần đó vào một vỏ 4 × 4 mm. Đổi lại, khi IC chết thì mất hết cùng lúc, và thay nó khó hơn nhiều so với rút một con PDIP ra khỏi đế.
]
#nho(label: "Khi nào nên chọn ngược lại")[Chọn IR2184 hoặc IR2110 khi điện áp motor vượt 45 V, khi không có máy khò để hàn vỏ VQFN, hoặc khi mục tiêu là học cách tự dựng từng khối. Không có phương án đúng cho mọi trường hợp, chỉ có phương án hợp với yêu cầu đã viết ra ở bảng trên.]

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

#muc("Tụ và cuộn cảm là hai kho năng lượng")
#rail[
  Vì cất năng lượng bên trong nên tụ và cuộn cảm không thể thay đổi tức thời. Tụ cất năng lượng trong điện áp, cuộn cảm cất trong dòng điện:
  $ E_C = 1/2 C V^2 quad quad quad E_L = 1/2 L I^2 $
  Trên board, 660 µF ở 24 V cất 0,19 J. Cuộn dây motor 0,9 mH ở 5 A chỉ cất 0,011 J. Rotor đang quay còn có động năng ½·J·ω², và đó mới là phần khó xử lý khi hãm (bài 01.3).
]

#muc("Hằng số thời gian: nhanh hay chậm so với cái gì")
#rail[
  Ghép R với C, hoặc R với L, thì mạch có một nhịp riêng gọi là *hằng số thời gian* τ. Sau một τ, tín hiệu đi được 63 % quãng đường. Sau năm τ, coi như đã tới nơi.
  $ tau = R C quad quad tau = L / R quad quad f_c = 1 / (2 pi tau) $
  Thứ gì thay đổi chậm hơn τ nhiều lần thì đi qua nguyên vẹn. Thứ gì nhanh hơn τ nhiều lần thì bị làm phẳng. Thiết kế một bộ lọc chỉ là chọn τ nằm giữa tín hiệu muốn giữ và nhiễu muốn bỏ.
]
#bang((1.2fr, 1fr, 48pt, 1.9fr), ("Chỗ trên board", "Giá trị", "τ", "Đọc ra điều gì"),
  [Cuộn dây motor], [0,9 mH và 1,1 Ω], [0,82 ms], [Dài bằng 16 chu kỳ PWM, nên dòng motor gần như phẳng dù điện áp bị băm],
  [Lọc VREF: R22, C26], [1 kΩ và 100 nF], [0,1 ms], [MCU đổi mức cắt dòng thì khoảng 0,5 ms sau IC mới thấy đủ],
  [Lọc VM_SENSE: R12 ∥ R13, C18], [7 kΩ và 1 nF], [7 µs], [Bỏ được gai nhọn, vẫn theo kịp lúc VM dâng khi hãm],
  [Lọc encoder: R28, C28], [1 kΩ và 100 pF], [0,1 µs], [Ngắn hơn nhiều so với chu kỳ 20 µs của kênh A ở 3000 rpm])

#muc("Vì sao một rail cần nhiều cỡ tụ")
#rail[
  Tụ thật không chỉ có điện dung. Nó còn có một điện trở nhỏ gọi là *ESR* và một điện cảm nhỏ ở chân và lớp bản cực, gọi là *ESL*. Ở tần số cao, ESL thắng, và cái tụ cư xử như một cuộn cảm.

  Tụ hóa 330 µF chứa nhiều nhưng phản ứng chậm. Tụ gốm nhỏ chứa ít nhưng phản ứng nhanh. Mắc song song thì mỗi con lo một dải tần. Vì vậy khi thấy ba tụ nằm cạnh nhau trên cùng một rail, đó không phải là vẽ thừa.
]
#hinh("x-capz")[Trở kháng của ba cỡ tụ. Đường càng thấp, tụ càng giữ được điện áp đứng yên ở tần số đó.]
#hieusau(label: "Tụ gốm nhỏ đi khi có điện áp")[C21 ghi 10 µF/50 V, nhưng theo đồ thị của Samsung, khi đặt 24 V lên thì nó mất khoảng 55 % và chỉ còn chừng 4,5 µF #c("cl32"). Đây là lý do TI khuyên chọn tụ gốm có điện áp chịu đựng ít nhất gấp đôi điện áp làm việc #c("af66", p: "tr. 12"). U7 đòi tối thiểu 10 µF ở chân VM #c("drv", p: "tr. 3"), nên phải kể cả C1 và C2 mới đủ, không trông vào một mình C21 được.]

#sec(2, "Diode và TVS")
#hinh("diode")[Đặc tuyến của diode thường và của TVS D3. Đường cong vẽ minh họa; các mốc điện áp lấy từ #c("smbj").]
#rail[
  Diode cho dòng đi một chiều. Trong board, diode quan trọng nhất là *body diode*: mỗi MOSFET có sẵn một diode bên trong, nằm ngược chiều dòng chính #c("slua", p: "tr. 5"). Nó là đường thoát cho dòng motor khi MOSFET vừa tắt.
]

#muc("Chọn TVS: ba con số và một chuỗi bất đẳng thức")
#rail[
  Datasheet của TVS có ba mức điện áp. *Áp làm việc*: dưới mức này TVS gần như không ăn dòng. *Áp đánh thủng*: bắt đầu dẫn. *Áp kẹp*: mức cao nhất khi đang xả dòng xung. Chọn đúng khi cả chuỗi sau được thỏa:
  $ "VM thường" < "áp làm việc" < "áp kẹp" < "áp hỏng của linh kiện sau nó" $
  Với D3, chuỗi này là 24 V < 28 V < 45,4 V < 47 V. Khe hở cuối chỉ còn 1,6 V, nên D3 là chốt chặn sau cùng chứ không phải cách giữ điện áp hằng ngày.

  TVS sinh ra để nuốt những xung rất ngắn. Hãm motor thì kéo dài hơn nhiều, với công suất tới vài chục watt. Bắt TVS gánh việc đó thì nó sẽ cháy. Vì vậy board mới cần một mạch hãm riêng.
]

#sec(3, "Transistor: công tắc điều khiển bằng điện")
#hinh("mosfet")[BJT, MOSFET và cách kênh dẫn hình thành. Mặt cắt vẽ kiểu phẳng cho dễ hiểu; MOSFET công suất thật cho dòng đi theo chiều dọc.]
#rail[
  Board dùng MOSFET vì khi dẫn, nó như một điện trở rất nhỏ. Với CSD18540Q5B, R#sub[DS(on)] tối đa là 2,2 mΩ #c("csd18", p: "tr. 1"). Ở dòng 3,9 A, mỗi con chỉ nóng:
  $ P = I^2 dot R_"DS(on)" = "3,9"^2 times "0,0022" approx "0,033 W" $
  R#sub[DS(on)] tăng khoảng 0,7–1 % cho mỗi độ C #c("slua", p: "tr. 3"), nên khi tính nhiệt phải chừa dư.
]

#muc("Ba vùng làm việc của MOSFET")
#rail[
  Gọi MOSFET là "công tắc" thì chỉ đúng ở hai đầu: tắt hẳn hoặc mở hẳn. Ở giữa có một vùng mà nó cư xử như một van hé: vừa chịu điện áp cao, vừa có dòng lớn chạy qua. Nhiệt sinh ra bằng tích của hai thứ đó.

  Trong một mạch công tắc tốt, MOSFET chỉ *đi ngang* vùng giữa trong vài trăm nano giây rồi thoát ra. Nếu gate được nạp quá yếu, nó bị kẹt ở đó và cháy, dù dòng motor vẫn nằm trong giới hạn.
]
#hinh("x-regions")[Đường đi của điểm làm việc khi mở khóa với tải là motor. Đặc tuyến vẽ minh họa, không phải của mã linh kiện thật.]

#muc("Đọc datasheet MOSFET: bảy dòng đáng xem")
#bang((62pt, 84pt, 84pt, 1fr), ("Thông số", "CSD18540Q5B (Q2, Q4, Q5, Q6)", "CSD19531Q5A (Q1, Q3)", "Vì sao cần xem"),
  [V#sub[DS] tối đa], [60 V], [100 V], [Phải cao hơn mức kẹp 45,4 V. Q1 có thể gặp xung 70 V nên cần loại 100 V],
  [V#sub[GS(th)]], [1,5 / 1,9 / 2,3 V], [2,2 / 2,7 / 3,3 V], [Ngưỡng *bắt đầu hé mở*, không phải điện áp để dùng],
  [R#sub[DS(on)] ở 10 V], [1,8 / 2,2 mΩ], [5,3 / 6,4 mΩ], [Nhiệt khi đang dẫn. Luôn tính với số lớn nhất],
  [Q#sub[g] ở 10 V], [41 / 53 nC], [37 / 48 nC], [Driver phải bơm bao nhiêu điện tích cho mỗi lần mở],
  [Q#sub[gd]], [6,7 nC], [6,6 nC], [Quyết định V#sub[DS] đổi nhanh hay chậm],
  [Q#sub[rr]], [145 nC], [226 nC], [Body diode tắt chậm bao nhiêu, sinh thêm nhiệt và nhiễu],
  [R#sub[θJA]], [50 °C/W], [50 °C/W], [Nóng thêm bao nhiêu độ cho mỗi watt])
#rail[Các số viết dạng a / b / c là nhỏ nhất, điển hình, lớn nhất; dạng a / b là điển hình, lớn nhất. Nguồn: #c("csd18", p: "tr. 3") và #c("csd19", p: "tr. 3").]
#canhbao(label: "Hiểu lầm hay gặp")[V#sub[GS(th)] bằng 1,9 V *không* có nghĩa là chân 3,3 V của MCU mở được MOSFET. Ở ngưỡng đó chỉ có 250 µA chạy qua. Con số 2,2 mΩ chỉ đúng khi V#sub[GS] = 10 V. Đó là lý do board cần U7 để lái cầu H ở khoảng 9,5 V và U6 để lái Q3 ở 12 V.]

#sec(4, "Đóng mở MOSFET là nạp xả một cái tụ")
#rail[Cổng G cách điện với phần còn lại, nên nó là một cái tụ. Muốn mở MOSFET phải bơm đủ điện tích vào đó. Bơm càng mạnh, MOSFET mở càng nhanh.]
#hinh("gate")[Nạp gate CSD18540Q5B, tính từ Q#sub[gs] 8,8 nC, Q#sub[gd] 6,7 nC, Q#sub[g] 41 nC #c("csd18", p: "tr. 3"). Hình đơn giản hóa từ #c("slua", p: "tr. 10–12").]
#hieusau[Mở nhanh thì ít nóng nhưng sinh nhiễu; mở chậm thì êm nhưng nóng hơn. DRV8701E cho chọn dòng nạp gate bằng một điện trở ở chân IDRIVE. Board chọn 200 kΩ, tức 25 mA khi mở và 50 mA khi tắt #c("drv", p: "tr. 20"). Cách tính thời gian sườn theo #c("slva714", p: "tr. 10").]

#muc("Nhiệt của MOSFET đến từ bốn chỗ")
#rail[
  Nhiều người chỉ nhìn R#sub[DS(on)] rồi kết luận MOSFET sẽ mát. Với PWM 20 kHz thì điều đó sai. Mỗi lần đóng hay mở, MOSFET phải đi ngang vùng nóng một lần, và nó làm việc này bốn mươi nghìn lần mỗi giây.
]
#bang((70pt, 1.15fr, 1.35fr, 68pt), ("Loại tổn hao", "Xảy ra khi", "Công thức gần đúng", "Ở 3,9 A, 20 kHz"),
  [Dẫn], [Kênh đang mở hẳn], [I² × R#sub[DS(on)]], [0,03 W],
  [Chuyển mạch], [V#sub[DS] và dòng cùng lớn], [½ × VM × I × (t#sub[mở] + t#sub[tắt]) × f], [*0,52 W*],
  [Dead time], [Dòng phải đi qua body diode], [V#sub[SD] × I × 2 × t#sub[dead] × f], [0,05 W],
  [Phục hồi diode], [Diode đang dẫn bị ép tắt], [Q#sub[rr] × VM × f], [0,07 W])
#hinh("x-loss")[Tổn hao chuyển mạch tính theo phương pháp của #c("slua", p: "tr. 13–14") với t#sub[mở] 368 ns và t#sub[tắt] 184 ns.]
#rail[
  Ở 20 kHz, tổn hao chuyển mạch lớn hơn mười lần tổn hao dẫn. Vì vậy mua MOSFET có R#sub[DS(on)] nhỏ hơn nữa gần như vô ích. Muốn mát hơn thì phải mở nhanh hơn hoặc băm chậm hơn.

  Chính TI cũng viết rằng gần như không thể tính tổn hao chuyển mạch thật chính xác #c("slua", p: "tr. 14"). Hãy xem các số này là để so sánh và chọn linh kiện, còn nhiệt độ thật thì phải đo.
]
#hieusau(label: "Mở quá nhanh thì sao")[
  Khi Q2 mở, điểm SH1 nhảy từ 0 lên 24 V. Qua tụ ký sinh C#sub[gd], cú nhảy này bơm một dòng vào gate của Q4 đang tắt. Nhảy càng nhanh, dòng bơm càng lớn. Nếu gate Q4 bị đẩy quá 1,5 V, nó hé mở và cả hai MOSFET cùng dẫn #c("af66", p: "tr. 7").

  DRV8701E chống việc này bằng cách ghì gate phía dưới xuống thật mạnh trong lúc khóa trên đang mở #c("drv", p: "tr. 19"). Dù vậy, chọn sườn vừa đủ nhanh vẫn an toàn hơn chọn nhanh nhất.]

#sec(5, "Vì sao khóa phía trên khó lái")
#hinh("highside")[Cổng của Q2 phải cao hơn nguồn. Charge pump và bootstrap là hai cách tạo ra điện áp đó.]
#rail[DRV8701E giữ V#sub[CP] cao hơn VM khoảng 9,5 V #c("drv", p: "tr. 22"). Các IC nửa cầu dùng bootstrap, nên tụ cần được nạp lại mỗi chu kỳ #c("slua", p: "tr. 30–34").]

#muc("Bootstrap và charge pump khác nhau ở chỗ nào")
#bang((78pt, 1fr, 1fr), ("", "Bootstrap (IR2184, IR2110)", "Charge pump (DRV8701E)"),
  [Điện tích từ đâu], [Một tụ, nạp lại mỗi lần khóa dưới mở], [Một máy bơm chạy liên tục, khoảng 400 kHz],
  [Duty 100 %], [Không giữ được lâu, tụ cạn dần], [Được],
  [Linh kiện ngoài], [Diode và tụ cho *từng* nửa cầu, thêm nguồn 10–20 V], [C22 và C23 dùng chung cho cả IC],
  [Giới hạn], [Duty tối đa và tần số tối thiểu], [Dòng bơm tối đa 12 mA #c("drv", p: "tr. 7")])
#rail[Mỗi thời điểm chỉ một khóa trên bị băm PWM, nên charge pump phải cấp trung bình 41 nC × 20 kHz ≈ 0,8 mA. So với 12 mA thì dư hơn mười lần. Phép nhân đơn giản này là cách kiểm tra một driver có lái nổi MOSFET đã chọn hay không.]

#nho[MOSFET là công tắc điều khiển bằng điện áp V#sub[GS]. Cổng là một cái tụ. Khóa phía trên cần điện áp cao hơn nguồn. Body diode luôn có mặt.]

// ---------------------------------------------------------------- 01.3
#lesson("01.3", "Động cơ DC và cầu H", "Trái tim của dự án: làm motor quay, dừng và đổi chiều")
#sec(1, "Động cơ DC")
#hinh("motor")[Lực làm rotor quay và mạch điện tương đương. Phương trình theo #c("mot"), thông số theo #c("tama").]
#rail[
  Chỉ cần nhớ hai điều. *Dòng điện tạo ra mô-men*: muốn kéo mạnh phải cho dòng lớn. *Tốc độ tạo ra điện áp ngược E*: motor quay càng nhanh, E càng lớn. Lúc mới khởi động E bằng 0 nên dòng vọt rất cao, vì vậy board phải có mạch cắt dòng.
]

#muc("Hai phương trình và một đường thẳng")
#rail[
  Mạch tương đương ở hình trên viết ra thành hai phương trình:
  $ V = R I + L (dif I) / (dif t) + E, quad E = K_e omega quad quad quad T = K_t I $
  Trong đơn vị SI, K#sub[t] và K#sub[e] bằng nhau về trị số. Với cuộn 25 V, suy ra từ catalog, cả hai khoảng 0,057. Khi dòng đã ổn định, số hạng L·dI/dt bằng 0. Cầu H đặt lên motor điện áp trung bình D·VM, nên:
  $ omega = (D dot "VM" - R I) / K_e $
  Đây là một đường thẳng. Tải càng nặng thì dòng càng lớn và tốc độ càng tụt. Đổi duty không đổi độ dốc, chỉ nâng hoặc hạ cả đường.
]
#hinh("x-torque")[Đường tốc độ theo dòng ở bốn mức duty, cuộn 25 V, VM = 24 V. Ba điểm đánh số cho thấy điều gì xảy ra khi hạ duty đột ngột.]
#rail[
  Đọc từ đồ thị: không tải ở 24 V, motor quay khoảng 4020 rpm; ở 3,9 A còn khoảng 3300 rpm. Khi duty bị hạ nhanh, tốc độ chưa kịp đổi vì rotor có quán tính, nên điểm làm việc *nhảy ngang* sang đường mới. Nhảy qua khỏi trục đứng thì dòng đổi dấu, và motor chuyển từ chạy sang hãm.
]

#muc("Lúc khởi động: chỉ có 213 µs để phản ứng")
#rail[
  Motor đứng yên thì E = 0, chỉ còn điện trở cuộn dây cản dòng: 24 / 1,1 ≈ 21,8 A. Cuộn cảm không cho dòng nhảy ngay mà tăng dần với τ = 0,82 ms. Dòng chạm 5 A sau khoảng *213 µs*, tức hơn bốn chu kỳ PWM.

  Một vòng lặp firmware 1 ms sẽ tới quá muộn. Vì vậy việc cắt dòng phải nằm trong phần cứng của U7, còn firmware chỉ đặt mức cắt qua VREF. Nguyên tắc chung: việc nào cần nhanh hơn một chu kỳ vòng lặp thì giao cho phần cứng.
]

#sec(2, "Cầu H: bốn công tắc, hai chiều quay")
#hinh("states")[Sáu tình huống của cầu H. Màu cam là đường dòng điện; nét đứt là dòng đi qua body diode. Logic PH/EN theo #c("drv", p: "tr. 14, Bảng 1").]
#rail[
  Trong một nhánh, hai MOSFET *không bao giờ* được dẫn cùng lúc, vì VM sẽ chập thẳng xuống GND. DRV8701E chờ gate của con này tắt hẳn rồi mới mở con kia, và chèn thêm khoảng nghỉ gọi là *dead time* #c("drv", p: "tr. 19").

  Với DRV8701E, EN = 0 nghĩa là *phanh*, không phải thả trôi. Muốn thả trôi phải kéo nSLEEP xuống 0.
]

#sec(3, "PWM: chỉnh tốc độ bằng bật tắt nhanh")
#hinh("pwm")[PWM 20 kHz với VM = 24 V, L = 0,9 mH. Dạng sóng do tính toán, chưa đo.]

#muc("Chọn tần số PWM")
#rail[
  Tần số PWM là một sự nhượng bộ giữa hai thứ. Gợn dòng tỉ lệ *nghịch* với tần số, còn nhiệt chuyển mạch tỉ lệ *thuận*:
  $ Delta I = ("VM" dot D (1 - D)) / (L f) $
  Gợn dòng không tạo thêm mô-men trung bình, nhưng làm nóng cuộn dây và gây tiếng rít. Nó lớn nhất ở D = 50 %.
]
#bang((56pt, 1fr, 1.2fr, 1.7fr), ("Tần số", "Gợn dòng lớn nhất", "Nhiệt chuyển mạch mỗi FET, 3,9 A", "Nhận xét"),
  [5 kHz], [1,33 A], [0,13 W], [Nghe tiếng rít rõ, gợn bằng một phần ba dòng định mức],
  [10 kHz], [0,67 A], [0,26 W], [Vẫn còn trong dải tai nghe],
  [*20 kHz*], [*0,33 A*], [*0,52 W*], [Đã chọn: vừa qua ngưỡng nghe, nhiệt còn chịu được],
  [40 kHz], [0,17 A], [1,03 W], [Êm hơn chút ít, đổi lại nóng gấp đôi])
#rail[Nếu đo ra cuộn dây có L nhỏ hơn 0,9 mH thì gợn tăng theo, và lúc đó mới có lý do để tăng tần số.]

#muc("Slow decay và fast decay")
#rail[Khi EN về 0, dòng motor phải giảm. Nó giảm nhanh hay chậm là do điện áp đặt lên cuộn cảm. Có hai kiểu #c("dec", p: "tr. 4–6"):]
#doi([Slow decay: nối tắt hai đầu motor], [Chỉ có E và R·I kéo dòng xuống. Ở 3,9 A và 1500 rpm là 13,2 V, tức dòng giảm 14,7 A mỗi mili giây.\ Gợn nhỏ, êm. Năng lượng cuộn cảm cháy trong điện trở.],
  [Fast decay: đảo cực cả cầu], [VM cũng góp sức kéo dòng xuống. Cùng điều kiện đó là 37,2 V, tức 41 A mỗi mili giây.\ Dòng bám lệnh rất nhanh. Gợn lớn hơn và năng lượng bị đẩy về VM.])
#rail[
  Bảng 1 của DRV8701E chỉ có phanh khi EN = 0, không có trạng thái fast decay riêng #c("drv", p: "tr. 14"). Board này vì vậy luôn chạy slow decay. Với motor quay bình thường thì đây là lựa chọn tốt.

  Điểm yếu lộ ra khi chính E đang *đẩy* dòng lên thay vì kéo xuống, ví dụ lúc vừa đảo chiều. Khi đó slow decay không hãm được dòng. Con số 18 A ở cuối bài sinh ra từ đây.
]

#sec(4, "Bốn góc phần tư")
#rail[Tốc độ có hai chiều, mô-men cũng có hai chiều, ghép lại được bốn trường hợp. Ở góc 1 và 3, motor nhận điện. Ở góc 2 và 4, motor phát điện. Điều khiển được cả bốn góc gọi là *four-quadrant control*, và cầu H làm được điều này #c("lmd", p: "tr. 3").]
#hinh("quadrants", width: 94%)[Bốn góc phần tư. Các hình nhỏ vẽ lúc EN = 1.]
#hieusau[Không cần lệnh "hãm" riêng. Khi MCU giảm duty để D·VM nhỏ hơn E, dòng motor tự đảo chiều. Lúc EN = 0, dòng tăng lên qua hai FET dưới; lúc EN = 1, cuộn cảm đẩy dòng đó lên VM. Cầu H lúc này hoạt động như một mạch tăng áp. Đây là suy luận từ sơ đồ mạch và Bảng 1 của datasheet.]

#muc("Cầu H tăng áp như thế nào khi hãm")
#rail[
  Motor ở 3000 rpm chỉ tự sinh khoảng 18 V, thấp hơn VM 24 V. Nước không tự chảy lên dốc, vậy làm sao dòng về được VM? Nhờ cuộn dây motor đóng vai cuộn cảm của một mạch boost, còn bốn MOSFET đóng vai công tắc của mạch boost đó.
]
#hinh("x-boost")[Hai nửa chu kỳ của hãm tái sinh. Tính với cuộn 25 V ở 3000 rpm, chưa đo.]

#muc("Duty thấp nhất mà firmware được phép dùng")
#rail[
  Khi hãm, dòng trong motor là (E − D·VM) / R. Duty càng thấp thì hãm càng gắt. Muốn dòng hãm không vượt I#sub[max], duty phải giữ trên một mức sàn:
  $ D_"min" = (K_e omega - I_"max" R) / "VM" $
  Ở 3000 rpm với I#sub[max] = 3,9 A: D#sub[min] = (17,9 − 4,3) / 24 ≈ *57 %*. Motor chậm lại thì mức sàn cũng hạ theo, và khi E nhỏ hơn 4,3 V (khoảng 720 rpm) thì EN = 0 hoàn toàn cũng không sao.

  Điều hay là công thức chỉ cần tốc độ từ encoder. Firmware tính được mức sàn này dù phần cứng không đo được dòng hãm.
]

#sec(5, "Dòng tái sinh và cách xử lý")
#hinh("regen")[Đường đi của năng lượng khi hãm. Năng lượng vào tụ: ½·C·(27,95² − 24²) ≈ 0,068 J.]
#rail[Nguồn bench thường không nhận dòng ngược, nên VM sẽ dâng. Nếu không có mạch hãm, VM có thể vượt 47 V và làm hỏng driver. TI cũng khuyên dùng điện trở hãm với một MOSFET và mạch so áp #c("af66", p: "tr. 20–21").]

#muc("VM dâng bao nhiêu nếu không ai đốt năng lượng")
#rail[
  Tụ nhận thêm năng lượng thì điện áp tăng theo căn bậc hai. Gấp đôi dung lượng chỉ mua thêm được gấp đôi năng lượng, trong khi tụ thì to và đắt. Mạch hãm rẻ hơn nhiều so với việc cứ thêm tụ.
]
#hinh("x-vmrise", width: 84%)[VM theo năng lượng dồn vào 660 µF. J là mô-men quán tính, tức độ "ì" của rotor và tải.]

#canhbao[*Driver không tự giới hạn dòng khi phanh.* Lúc EN = 0, dòng chạy vòng qua hai FET dưới, không qua shunt R14, nên bộ cắt dòng không thấy gì #c("drv", p: "tr. 16–17"). Ước tính với cuộn 25 V ở 3000 rpm:
- Giữ EN = 0: dòng khoảng 18 V / 1,1 Ω ≈ *16 A*.
- Đảo PH đột ngột: dòng có thể tới (24 + 18) / 1,1 ≈ *38 A*.
Firmware phải giảm duty từ từ và chờ motor gần dừng rồi mới đảo chiều.]

#sec(6, "Bốn cách dừng motor")
#rail[Dừng motor nghĩa là lấy động năng ra khỏi rotor. Bốn cách dưới đây khác nhau ở chỗ năng lượng đó đi đâu và dòng lên tới bao nhiêu.]
#hinh("x-stops", width: 88%)[So sánh bốn cách dừng, tính với cuộn 25 V từ 3000 rpm.]
#hieusau(label: "Nên hiểu con số 38 A thế nào")[
  38 A là cận trên, tính khi không có gì cắt dòng. Thực tế bộ cắt dòng của U7 vẫn chạy: dòng chạm mức VREF thì IC tự chuyển sang slow decay. Nhưng vừa đảo chiều thì E lại cùng hướng với dòng, nên trong slow decay dòng *tiếp tục tăng* thay vì giảm.

  Giải số phương trình RL với mức cắt 5 A, dòng dừng ở khoảng *18 A*. Chưa mô phỏng bằng SPICE, chưa đo. Bài học: bộ cắt dòng chỉ chặn được phần dòng do VM bơm vào, không chặn được phần do chính motor bơm vào.]

// ---------------------------------------------------------------- 01.4
#lesson("01.4", "Đo và điều khiển", "Board biết dòng và tốc độ bằng cách nào")
#sec(1, "Đo dòng và tự cắt dòng")
#rail[Dòng motor đi qua R14 = 20 mΩ và tạo ra một điện áp rất nhỏ: 5 A chỉ cho 0,1 V. DRV8701E khuếch đại 20 lần rồi đưa ra chân SO. Cùng lúc, IC so giá trị này với VREF để tự cắt dòng #c("drv", p: "tr. 16–17").]
#hinh("chop")[Dạng sóng tính bằng công thức RL, chưa mô phỏng: motor kẹt, VREF = 2,05 V, R = 1,1 Ω, L = 0,9 mH, thời gian tắt 25 µs #c("drv", p: "tr. 8").]

#muc("Chọn đúng lúc để đọc ADC")
#rail[
  Dòng motor chạy liên tục, nhưng chân SO thì không kể lại liên tục. Nó chỉ đúng trong lúc EN = 1, và cũng không đúng ngay. Phải chờ ba việc nối tiếp nhau: lệnh đi qua U7, bộ khuếch đại ổn định #c("drv", p: "tr. 7–8"), rồi mạch lọc R18, R19, C19 nạp xong.
]
#hinh("x-adc")[Một chu kỳ PWM và điểm lấy mẫu. Dạng sóng vẽ theo tính toán.]
#rail[TIM1 của STM32 kích ADC được trực tiếp bằng phần cứng #c("stm", p: "tr. 36"), nên điểm lấy mẫu luôn rơi đúng giữa khoảng bật mà không cần ngắt. Nếu đọc ADC ở một thời điểm bất kỳ, số đọc sẽ lúc đúng lúc gần 0, và vòng dòng sẽ rung lắc mà rất khó tìm nguyên nhân.]

#muc("Ba lúc SO không nói thật")
- *EN = 0*: dòng đi vòng qua hai FET dưới, không qua R14, nên SO gần 0 dù motor vẫn có dòng.
- *Đang hãm, EN = 1*: dòng chạy ngược qua R14. Datasheet chỉ mô tả SO cho chiều dương #c("drv", p: "tr. 17"), nên coi như không dùng được. Đây là suy luận, cần thử lại trên board.
- *Dòng rất nhỏ*: SO có sẵn độ lệch điển hình 50 mV, tối đa 250 mV #c("drv", p: "tr. 8"). Quy ra dòng là 0,13 A và 0,6 A. Firmware nên đo độ lệch này lúc chưa cấp dòng rồi trừ đi.
#rail[Hệ số khuếch đại cũng không đúng 20 tuyệt đối mà nằm từ 18 đến 22. Đặt mức cắt 5 A thì thực tế là 4,5–5,6 A. Vì vậy đừng đặt mức cắt sát giới hạn chịu đựng của linh kiện.]

#sec(2, "Đo tốc độ bằng encoder")
#hinh("encoder")[Encoder hai kênh và cách đếm ×4. Timer của STM32F407 có sẵn chế độ này #c("stm", p: "tr. 30").]

#muc("Từ số đếm ra tốc độ")
#rail[
  Encoder 1000 chu kỳ, đếm ×4, cho 4000 số đếm mỗi vòng. Có hai cách đổi số đếm thành tốc độ: cứ 1 ms xem số đếm tăng bao nhiêu, hoặc bấm giờ một chu kỳ của kênh A. Cả hai đều có sai số vì số đếm là số nguyên.
]
#hinh("x-speedres")[Sai số tối đa do lệch một số đếm. Cách đếm xung tốt ở tốc độ cao, cách đo thời gian tốt ở tốc độ thấp.]
#rail[Một số đếm trong 1 ms đã là 15 rpm. Bộ điều khiển nhìn thấy tốc độ nhảy từng nấc 15 rpm và sẽ phản ứng với những cú nhảy giả đó. Lấy trung bình 10 ms thì mỗi nấc còn 1,5 rpm, đủ mịn cho vòng tốc độ của một motor 60 W.]

#sec(3, "Hai vòng điều khiển lồng nhau")
#hinh("loop")[Cấu trúc đề xuất cho firmware. TI dùng cùng cách này trong tài liệu điều khiển motor DC có encoder #c("aaem", p: "tr. 5–6").]
#rail[
  Vòng ngoài hỏi: "motor đang chậm hơn mong muốn bao nhiêu?" rồi đặt ra một mức dòng. Vòng trong lo giữ đúng mức dòng đó. Nhờ vậy dòng luôn có giới hạn, dù tải thay đổi.

  Lưu ý: SO chỉ đúng trong lúc EN = 1. MCU phải đọc ADC vào giữa khoảng bật của PWM.
]

#muc("PI: nhìn sai số hiện tại và sai số đã qua")
#rail[
  Mỗi vòng dùng một bộ *PI*. Phần P nhìn sai số *hiện tại*: lệch nhiều thì đẩy mạnh. Phần I cộng dồn sai số *đã qua*: còn lệch thì còn tăng, đến khi hết lệch mới thôi.

  Chỉ dùng P thì không bao giờ tới đích, vì hết sai số là hết lực đẩy. Muốn giữ 3 A trong lúc E đã lên 6 V, bộ P dừng ở 1,6 A. Thêm I thì dòng về đúng 3 A.
]
#hinh("x-pistep")[Đáp ứng của vòng dòng, giải số với R = 1,1 Ω và L = 0,9 mH.]

#muc("Tính hệ số thay vì dò mò")
#rail[
  Vòng dòng có thể tính thẳng từ R và L của motor #c("foc", p: "tr. 404–409"). Chọn tần số cắt f#sub[c] = 1 kHz, bằng 1/20 tần số PWM:
  $ K_p = L dot 2 pi f_c approx "5,7 V/A" quad quad K_i = R dot 2 pi f_c approx 6900 "V/(A·s)" $
  Tỉ số K#sub[i] / K#sub[p] = R / L làm phần PI triệt đúng cái trễ của cuộn dây. Vòng tốc độ ở ngoài nên chậm hơn khoảng mười lần để vòng dòng kịp bám theo. Đây là điểm khởi đầu trên giấy; có board thật thì phải chỉnh lại.
]
#canhbao(label: "Integral windup")[Khi duty đã chạm 100 % hoặc dòng đặt đã chạm giới hạn, phần I vẫn tiếp tục cộng dồn một "món nợ". Lúc tải nhẹ đi, món nợ đó làm motor vọt quá tốc độ. Cách chữa: ngừng cộng khi ngõ ra đã chạm giới hạn #c("foc", p: "tr. 405, 421–422").]

#sec(4, "Ba lớp bảo vệ")
#bang((auto, 1fr, 1.25fr, auto), ("Lớp", "Ai làm", "Việc", "Nhanh cỡ nào"),
  [1], [Phần cứng trong DRV8701E], [Cắt dòng ở VREF, ngắt khi chập, khi quá nhiệt hoặc thấp áp], [vài µs],
  [2], [Mạch hãm U5, U6, Q3], [Giữ VM dưới 28 V mà không cần MCU], [vài µs],
  [3], [Firmware trên STM32], [Giới hạn dòng đặt, giảm duty từ từ, xử lý lỗi], [khoảng 50 µs trở lên])

#muc("Mức dòng nào, ai canh")
#hinh("x-protect")[Các mức dòng trên một thước logarit. Nhãn phía trên và phía dưới chỉ để khỏi chồng chữ.]
#rail[
  Đọc thước từ trái sang phải. Dưới 3,9 A, motor chạy lâu dài được. Từ đó đến 8,1 A là vùng của VREF, firmware đặt điểm cắt ở đâu tùy ý. Trên 40 A, U7 coi là chập mạch và tắt cả cầu sau khoảng 4,5 µs #c("drv", p: "tr. 8").

  Ở giữa, từ 8 đến 40 A, có một *khoảng trống*: khi motor đang phanh thì không mạch nào canh. Chỉ firmware lấp được nó, bằng mức sàn duty ở bài 01.3. Biết bảo vệ của mình hở ở đâu cũng quan trọng như biết nó chặn được gì.
]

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

#muc("Ba câu hỏi để hiểu một khối")
#rail[
  Nhìn vào mỗi khối và tự hỏi: *cái gì đi vào, cái gì đi ra, và nếu khối bên cạnh chưa chạy thì sao?* Câu thứ ba hay bị quên nhất. STM32 cần thời gian khởi động, và lúc đó mọi chân của nó đều thả nổi. Board công suất phải tự đứng yên trong lúc chờ.
]
#bang((66pt, 62pt, 1fr, 1.55fr), ("Tín hiệu", "Từ → đến", "Ý nghĩa", "Khi STM32 chưa chạy hoặc chưa cắm"),
  [`nSLEEP`], [MCU → U7], [1 là thức], [R21 kéo xuống 0: IC ngủ, motor thả trôi],
  [`PWM_EN`], [MCU → U7], [1 là cấp điện cho motor], [Điện trở có sẵn trong U7 kéo xuống 0 #c("drv", p: "tr. 7")],
  [`DIR_PH`], [MCU → U7], [Chiều quay], [Cũng bị kéo xuống 0, không ảnh hưởng vì IC đang ngủ],
  [`VREF`], [MCU → U7], [Mức cắt dòng], [R23 kéo về 0 V: mức cắt gần bằng 0],
  [`nFAULT`], [U7 → MCU], [0 là có lỗi], [R24 kéo lên 3,3 V; U7 kéo xuống khi có lỗi],
  [`BRAKE_ON`], [U5 → U6, MCU], [1 là đang hãm], [Vẫn chạy bình thường, không cần MCU])
#rail[Bốn tín hiệu đầu đều tự rơi về phía an toàn. Cách thiết kế này gọi là *fail-safe*: mất điều khiển thì motor không tự quay.]

#muc("Đi theo một lệnh tăng tốc")
#buoc([Firmware so tốc độ đặt với số đếm encoder, thấy motor chậm, và tăng dòng đặt.],
  [Vòng dòng đọc `ISENSE_ADC`, thấy dòng còn thấp, tăng duty ở chân PE9.],
  [`PWM_EN` qua R15 vào U7. U7 chờ hết dead time rồi bơm 25 mA vào gate của Q2.],
  [Q2 dẫn. Dòng đi VM → Q2 → motor → Q6 → R14 → GND và tăng dần theo L/R.],
  [Áp trên R14 được nhân 20, ra chân SO, chia còn 2/3 rồi quay lại ADC. Vòng dòng khép kín.],
  [Motor nhanh lên, E tăng, dòng tự giảm về mức vừa đủ thắng tải.])

#sec(3, "Cây nguồn")
#hinh("powertree")[Một nguồn 24 V sinh ra mọi điện áp trên board.]

#muc("Mỗi rail gánh bao nhiêu")
#rail[Vẽ xong cây nguồn thì phải cộng thử dòng của từng nhánh. Cột thứ ba là ước tính, trong đó dòng encoder là *giả định* vì chưa có datasheet của nó.]
#bang((52pt, 1.6fr, 1.3fr, 1fr), ("Rail", "Ai dùng", "Dòng ước tính", "Nguồn cấp được"),
  [12 V], [U6 nạp gate Q3], [Dưới 1 mA], [1 A (U2)],
  [5 V], [Encoder, R26, R27, và cả nhánh 3,3 V], [Khoảng 0,2 A nếu encoder ăn 200 mA], [1 A (U3)],
  [3,3 V], [U5, U8, các pull-up, NTC], [Vài mA], [0,6 A (U4)],
  [VCP], [Gate của Q2 và Q5], [0,8 mA], [12 mA (U7)])
#hieusau(label: "Bảng này chỉ ra một chỗ thừa")[Cả mạch buck 12 V, gồm một IC, một cuộn cảm, các tụ và hai điện trở, chỉ để nuôi U6 với chưa tới 1 mA. Mạch vẫn đúng, nhưng phiên bản sau có thể thay bằng một LDO nhỏ chịu được áp cao và tiết kiệm diện tích. Cộng dòng từng rail là cách nhanh nhất để thấy những chỗ như vậy.]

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

#muc("Vẽ một khối theo thứ tự nào")
#rail[
  Người mới hay mở KiCad ra và kéo dây ngay. Cách đó thường kết thúc bằng một bản vẽ trông ổn nhưng giá trị sai. Mỗi khối trên board này đi qua sáu bước, và chỉ bước thứ tư là vẽ.
]
#hinh("x-drawflow")[Sáu bước cho một khối, lấy khung 04 (buck 5 V) làm ví dụ.]
#rail[
  Bước hai không có gì đáng ngại. Mạch mẫu trong datasheet đã được hãng chạy thử. Việc của người thiết kế là hiểu *mạch mẫu giả định điều gì*: nguồn vào bao nhiêu, tải bao nhiêu, rồi tính lại những chỗ khác với board của mình. Chép mà không tính lại mới là lỗi.
]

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

#muc("Xếp mọi mức điện áp lên một cái thang")
#rail[
  Trước khi chọn điện áp chịu đựng cho từng linh kiện, hãy xếp tất cả lên một trục. Thứ tự đúng là: điện áp làm việc, mức mạch hãm, mức kẹp của TVS, rồi mới tới giới hạn của linh kiện. Nếu có linh kiện nằm thấp hơn mức kẹp, nó sẽ chết trước khi được bảo vệ.
]
#hinh("x-vladder")[Thang điện áp của rail VM. Bên trái phóng to vùng mạch hãm, bên phải là toàn thang.]

#muc("Vì sao lại là 22,1k, 23,2k, 120k")
#rail[
  Điện trở không bán theo giá trị bất kỳ mà theo các dãy chuẩn. Dãy *E24* có những số quen thuộc như 1k, 4,7k, 10k, 120k. Dãy *E96* dành cho loại 1 % và có bước nhỏ hơn: 4,75k, 22,1k, 23,2k.

  Chỗ nào *tỉ số* quyết định kết quả, như cầu hồi tiếp của buck hay ngưỡng mạch hãm, thì dùng E96. Chỗ nào chỉ cần "kéo lên" hay "kéo xuống", như R21 hay R24, thì 10k loại nào cũng được. Nhìn giá trị điện trở là đoán được nó thuộc nhóm nào.
]

#muc("Bảy lỗi schematic hay gặp")
#bang((16pt, 1.2fr, 1.25fr, 1.25fr), ("", "Lỗi", "Hậu quả", "Board này tránh bằng cách nào"),
  [1], [Hai net trùng tên ngoài ý muốn], [Hai khối ở hai trang bị nối tắt], [Global label chỉ dùng cho vài net nguồn và tín hiệu chung],
  [2], [Hai net khác tên nhưng tưởng đã nối], [Hở mạch, ERC có thể báo hoặc không], [Kiểm tra riêng cặp `VIN_F` và `VM`],
  [3], [Ngõ vào để lơ lửng], [Trạng thái ngẫu nhiên lúc khởi động], [R11, R21, R23 kéo xuống sẵn],
  [4], [Ngõ ra open-drain thiếu pull-up], [Không bao giờ lên được mức 1], [R24, R25, R26, R27],
  [5], [Nối chung nguồn 3,3 V của hai board], [Hai nguồn đẩy dòng vào nhau], [J4 chỉ chung GND],
  [6], [Ghi giá trị tụ mà quên điện áp], [Mua nhầm tụ 16 V cho rail 24 V], [Ghi đủ, ví dụ `1uF/100V`],
  [7], [Số chân symbol khác footprint], [Board hỏng, khó cứu bằng dây], [So từng chân với bản vẽ cơ khí của hãng])
#rail[ERC bắt được lỗi 3 và một phần lỗi 2. Năm lỗi còn lại phải tự soát bằng mắt, nên bài 02.7 có một danh sách để đánh dấu.]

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

#muc("Từng linh kiện: nếu thiếu thì sao")
#bang((40pt, 1.1fr, 1.25fr, 1.5fr), ("Linh kiện", "Nhiệm vụ", "Nếu thiếu", "Chọn giá trị theo"),
  [F1], [Cắt khi chập kéo dài], [Dây hoặc đường đồng cháy thay cho nó], [Cao hơn dòng làm việc, thấp hơn 10 A của giắc; chờ đo motor],
  [D1], [Cắt xung trên dây nguồn], [Xung lúc cắm nóng đập thẳng vào Q1, U1], [Loại hai chiều, để cắm ngược nguồn nó không dẫn],
  [C1, C2], [Chứa năng lượng, làm phẳng VM], [VM sụt và dâng theo từng nhịp PWM], [Dung lượng, dòng gợn, và 63 V cao hơn mức kẹp 45,4 V],
  [C3], [Lo phần nhanh mà tụ hóa không kịp], [Gai nhọn trên VM], [Tụ gốm X7R loại 100 V],
  [D3], [Chốt chặn cuối của VM], [VM vượt 47 V là U7 hỏng], [Áp kẹp thấp hơn 47 V],
  [R1, D4], [Báo VM còn điện], [Rút nguồn rồi chạm tay khi tụ chưa xả], [(24 − 2) / 6,8k ≈ 3,2 mA])

#muc("Tụ bulk phải chịu dòng, không chỉ chứa điện")
#rail[
  Cầu H hút dòng theo từng nhịp: EN = 1 thì hút đủ dòng motor, EN = 0 thì hút gần bằng 0. Nguồn ở xa chỉ cấp nổi phần trung bình. Phần nhấp nhô do C1 và C2 gánh:
  $ I_"C,rms" = I sqrt(D (1 - D)) $
  Ở D = 50 % là 1,95 A hiệu dụng khi motor ăn 3,9 A, và 4,05 A khi ăn 8,1 A. Dòng này chạy qua ESR và làm nóng tụ từ bên trong, nên tụ hóa hỏng vì dòng gợn nhiều hơn là vì thiếu microfarad. Hai tụ song song chia đôi phần đó. Khi lập BOM, phải so con số này với dòng ripple ghi trong datasheet của tụ.
]

#muc("Cú hút dòng lúc cắm điện")
#rail[
  Tụ rỗng trông giống như một chỗ chập mạch. Với nguồn bench hạn dòng 3 A, nạp 660 µF lên 24 V mất C·V/I ≈ 5,3 ms và không có gì nguy hiểm. Với pin hay nguồn không hạn dòng, chỉ còn điện trở dây cản lại, nên dòng nạp có thể cao gấp nhiều lần dòng motor và tạo tia lửa ở giắc. Đó là lý do bài 02.7 để "hạn dòng nạp tụ" trong việc còn mở.
]

#sec("01a", "Ideal diode", sub: "U1 + Q1 thay cho diode Schottky")
#grid(columns: (69mm, 1fr), column-gutter: 12pt,
  [#sch("root", 62.2, 77.4, 127, 139.6, marks: ((104, 97.4, "1"), (99.1, 123, "2"), (83.2, 119.2, "3"), (71.6, 99, "4"))) #cap[Khung 01a.]],
  [#chu(cols: 1, [*Q1* CSD19531Q5A: MOSFET 100 V, nối `VIN_F` với `VM`], [*U1* LM74700-Q1: IC so điện áp hai đầu Q1], [*C4*: tụ cho charge pump của U1], [*C5*: tụ lọc ngõ vào])
  #rail[Diode Schottky cũng chặn được dòng ngược, nhưng nóng. Ideal diode là một MOSFET được IC bật tắt sao cho nó cư xử như diode, mà gần như không sụt áp #c("idio", p: "tr. 3–7").]])
#hinh("ideal", width: 96%)[Ba tình huống của ideal diode. Ngưỡng 20 mV và −11 mV theo #c("lm747", p: "tr. 12").]

#muc("Vì sao không dùng cách rẻ hơn")
#hinh("x-rpp")[Bốn cách chống cắm ngược. Cột "dòng trả về" nói mạch có chặn được dòng từ VM chạy ngược ra nguồn hay không.]
#rail[
  Một diode Schottky là đủ nếu board chỉ ăn vài trăm mA. Ở 10 A, nó đốt khoảng 6 W và cần tản nhiệt. P-MOSFET thì mát nhưng khi đã mở, nó dẫn được cả hai chiều, nên dòng tái sinh vẫn chạy ngược ra nguồn bench.

  Ideal diode là cách duy nhất trong bốn cách vừa mát vừa chặn được cả hai trường hợp. Nhưng nó cũng *buộc* board phải tự lo năng lượng hãm. Mỗi lựa chọn trong schematic đều kéo theo một khối khác.
]
#muc("Chọn Q1 và C4")
#rail[
  U1 điều khiển Q1 bằng cách nhìn sụt áp trên chính Q1. Sụt áp quá nhỏ thì U1 khó phân biệt dòng đang đi chiều nào. TI khuyên chọn R#sub[DS(on)] sao cho ở dòng làm việc, sụt áp nằm giữa 20 và 50 mV #c("lm747", p: "tr. 17"). Với 3,9 A, khoảng đó là 5,1–12,8 mΩ, và 5,3 mΩ của Q1 vừa lọt vào. Đây là một ví dụ hiếm gặp: MOSFET "tốt hơn" lại cho kết quả kém hơn.

  C4 nuôi gate của Q1. TI yêu cầu ít nhất mười lần C#sub[iss], tức 39 nF #c("lm747", p: "tr. 17"). Board dùng 100 nF.
]
#canhbao(label: "Board này dành cho nguồn bench")[Nếu sau này gắn lên hệ 24 V của xe, phần ngõ vào phải thiết kế lại. Với pin 24 V trên xe, TI dùng hai TVS một chiều thay cho một TVS hai chiều #c("lm747", p: "tr. 18–19"). Ngoài ra, khi có xung âm, hai đầu Q1 và U1 phải chịu khoảng 70 V trong khi U1 chỉ chịu được 75 V, nên phần dư rất mỏng.]

#y4(
  cach: [Cực S của Q1 quay về phía nguồn, cực D về phía board. Ngược với thói quen, nhưng phải vậy thì body diode mới chặn được dòng từ board chạy về.],
  so: [Khi có xung âm, Q1 chịu khoảng 27,9 + 42,1 ≈ 70 V nên chọn loại 100 V. R#sub[DS(on)] tối đa 6,4 mΩ #c("csd19", p: "tr. 3") cho 0,64 W ở 10 A. Số 6–7 W của Schottky giả định sụt áp 0,6–0,7 V.])

#sec("02", "Đo điện áp VM", sub: "VM Measurement")
#grid(columns: (42mm, 1fr), column-gutter: 12pt,
  [#sch("root", 11.5, 77.4, 62.2, 139.6) #cap[Khung 02.]],
  [#rail[
    ADC của STM32 chỉ chịu tối đa 3,3 V, nên VM phải được chia nhỏ. R12 và R13 chia 14,3 lần; C18 lọc nhiễu PWM.
    $ V_"SENSE" = "VM" times "7,5" / (100 + "7,5") $
    ]
    #bang((1fr, 1fr), ("VM", "VM_SENSE"), [24 V], [1,67 V], [27,95 V (bắt đầu hãm)], [1,95 V], [45,4 V (D3 kẹp)], [3,17 V])
    #rail[Ngay cả khi D3 đang kẹp, ADC vẫn an toàn. MCU dùng số này để biết motor có đang trả năng lượng về hay không.]
  ])

#muc("Chọn hai điện trở chia áp: ba ràng buộc")
#rail[
  *Tỉ số.* VM cao nhất 45,4 V phải ra dưới 3,3 V, tức chia ít nhất 13,8 lần. Board chọn 14,3 lần. Chia nhiều hơn nữa thì an toàn hơn nhưng mất độ phân giải: hiện tại mỗi nấc ADC 12 bit ứng với 11,5 mV trên VM.

  *Độ lớn.* Điện trở lớn thì ít tốn điện: 24 V / 107,5 kΩ ≈ 0,22 mA. Nhưng lớn quá thì ADC lấy mẫu không kịp. C18 giải quyết chuyện này: 1 nF lớn gấp 250 lần tụ lấy mẫu 4 pF bên trong ADC #c("stm", p: "tr. 118"), nên mỗi lần lấy mẫu chỉ làm điện áp tụt nhiều nhất khoảng 0,4 %.

  *Sai số.* Hai điện trở 1 % có thể lệch ngược nhau, cho sai số tới khoảng 1,9 %, tức 0,45 V ở 24 V. Đo một lần bằng đồng hồ rồi lưu hệ số vào firmware là hết.
]

// ---------------------------------------------------------------- 02.3
#lesson("02.3", "Sheet gốc: nguồn phụ và mạch hãm", "Tạo 12 V, 5 V, 3,3 V và đốt năng lượng thừa", th: "p2")
#sec("03", "Hai mạch buck: 12 V và 5 V", sub: "khung 03 và 04, cùng một kiểu mạch")
#cat("root", 127, 77.4, 252.6, 139.6, width: 90%, marks: ((133.6, 104.6, "1"), (161.3, 99.6, "2"), (177, 95, "3"), (203.5, 95.2, "4"), (204.8, 112, "5"), (222.6, 114.2, "6")))[Khung 04, mạch 5 V. Khung 03 (12 V) giống hệt, chỉ khác L1, R2 và có thêm một tụ ra.]
#chu([*C10*: tụ vào, cấp dòng xung cho U3], [*U3* LMR51610: buck 400 kHz, có sẵn hai khóa], [*C11*: tụ bootstrap cho khóa trên], [*L2*: cuộn cảm 33 µH], [*R4, R5*: chia áp hồi tiếp về chân FB], [*C12*: tụ ra 22 µF])
#hinh("buck", width: 94%)[Nguyên lý buck. Công thức theo #c("buck", p: "tr. 2–3").]
#bang((1fr, auto, auto, auto, 1.5fr), ("Rail", "L", "Chia áp FB", "V ra (tính)", "Cấp cho"),
  [*12 V* (U2)], [47 µH], [300k / 22,1k], [11,66 V], [Chỉ cấp cho U6 trong mạch hãm],
  [*5 V* (U3)], [33 µH], [120k / 23,2k], [4,94 V], [Encoder, pull-up, LDO 3,3 V])
#rail[Dùng buck thay vì LDO vì từ 24 V xuống 5 V, LDO sẽ đốt bỏ gần 80 % năng lượng thành nhiệt. Giá trị L, C và điện trở lấy theo hướng dẫn thiết kế của TI #c("lmr", p: "tr. 17–19").]

#muc("Tính thử mạch 5 V")
#rail[
  *Điện áp ra.* U3 chỉnh sao cho chân FB luôn bằng 0,8 V. Cầu chia R4, R5 vì thế quyết định ngõ ra: 0,8 × (1 + 120 / 23,2) = 4,94 V #c("lmr", p: "tr. 18").

  *Duty.* Buck hạ áp bằng cách băm, nên duty ≈ 5 / 24 ≈ 21 %. Cùng nguyên lý với PWM của motor; chỉ khác là ở đây cuộn cảm và tụ nằm trên board.

  *Gợn dòng cuộn cảm.* Với L = 33 µH và f = 400 kHz:
  $ Delta I = (V_"ra" (V_"vào" - V_"ra")) / (V_"vào" L f) = (5 times 19) / (24 times 33 "µH" times 400 "kHz") approx "0,30 A" $
  Bằng 30 % dòng tối đa 1 A của U3, nằm trong khoảng 20–60 % mà TI khuyên #c("lmr", p: "tr. 19"). Cuộn nhỏ hơn thì gợn vượt khoảng này; cuộn lớn hơn thì to và đáp ứng chậm.
]
#bang((46pt, 1.15fr, 1.35fr, 1.3fr), ("Linh kiện", "Nhiệm vụ", "Nếu sai hoặc thiếu", "Chọn theo"),
  [C10], [Cấp dòng xung cho U3], [Gai áp ở chân VIN], [2,2 µF, loại 100 V vì VM có lúc lên 45 V #c("lmr", p: "tr. 20")],
  [C11], [Nuôi gate khóa trên trong IC], [Buck không chạy], [0,1 µF, từ 16 V trở lên #c("lmr", p: "tr. 20")],
  [L2], [Biến xung thành dòng phẳng], [Bão hòa thì dòng vọt, IC tự ngắt rồi thử lại], [Dòng bão hòa cao hơn mức giới hạn đỉnh của IC],
  [R4, R5], [Báo cho IC biết áp ra], [R4 hở thì IC tưởng áp thấp và đẩy lên hết mức], [Loại 1 %, đặt sát chân FB],
  [C12], [Giữ áp khi tải đổi đột ngột], [Áp ra dao động], [22 µF/25 V, đã trừ phần hao do điện áp])

#sec("05", "3,3 V và test point", sub: "khung 05 và 07")
#grid(columns: (1fr, 1fr), column-gutter: 10pt,
  [#sch("root", 254.1, 77.4, 332.6, 113) #cap[Khung 05: U4 AP2112K.]], [#sch("root", 254.1, 113, 332.6, 139.6) #v(7.6mm) #cap[Khung 07: điểm đo cho que đo.]])
#rail[Từ 5 V xuống 3,3 V chênh ít và dòng nhỏ nên LDO là đủ, lại ít nhiễu. U4 chịu tối đa 6 V ở ngõ vào #c("ap", p: "tr. 1–3"), vì vậy nó lấy điện từ 5 V chứ không từ VM. TP1 đến TP5 giúp đo lần lượt từng nguồn khi cấp điện lần đầu.]

#muc("Khi nào dùng LDO, khi nào dùng buck")
#rail[LDO đốt phần điện áp thừa thành nhiệt: P = (V#sub[vào] − V#sub[ra]) × I. Từ 5 V xuống 3,3 V với 10 mA chỉ là 17 mW, nên LDO rẻ và sạch là lựa chọn đúng. Từ 24 V xuống 5 V với 0,2 A là 3,8 W, một vỏ SOT-23 không chịu nổi, nên phải dùng buck. Cứ nhân thử hai số này trước khi chọn loại mạch.]

#sec("06", "Mạch hãm", sub: "khối quan trọng nhất cho dòng tái sinh")
#cat("root", 11.5, 146.3, 139, 233.7, width: 92%, marks: ((16.4, 203.4, "1"), (36.6, 211.1, "2"), (108.4, 219.4, "3"), (73.7, 182.8, "4"), (124.4, 219.6, "5")))[Khung 06, nửa trái: phần *quyết định* khi nào hãm.]
#chu([*R6, R7*: chia VM xuống quanh 1,24 V], [*C15*: lọc nhiễu, khoảng 4,4 µs], [*U5* TLV3012: bộ so sánh, có sẵn áp chuẩn 1,242 V #c("tlv", p: "tr. 6")], [*R8*: hồi tiếp, tạo hai ngưỡng bật và tắt], [`BRAKE_ON`: báo cho U6 và cho MCU])
#cat("root", 127.6, 161.1, 314.8, 233.7, hide: ((126, 221.6, 142, 227.8),), marks: ((139.6, 196.4, "1"), (183.4, 210.9, "2"), (198.3, 216.7, "3"), (238.2, 197.6, "4"), (240, 172.6, "5"), (286.8, 172.6, "6")))[Khung 06, nửa phải: phần *ra tay*.]
#chu([*U6* UCC27511A: lái gate Q3 bằng 12 V], [*R9, R10*: chỉnh tốc độ mở (10 Ω) và tắt (4,7 Ω)], [*R11*: giữ Q3 tắt khi chưa có nguồn], [*Q3* CSD19531Q5A: khóa 100 V], [*D2* MBRS3100: cho dòng của dây R hãm chạy tiếp khi Q3 tắt], [*J2*: nối điện trở hãm đặt ngoài board])
#hinh("brake")[Hai ngưỡng giúp mạch hãm bật tắt dứt khoát.]

#muc("Một cầu chia áp, hai ngưỡng")
#rail[
  Nếu chỉ có một ngưỡng, mạch sẽ tự rung: VM chạm ngưỡng, R hãm bật, VM tụt một chút, R hãm tắt, VM lại lên, cứ thế hàng nghìn lần mỗi giây. R8 chữa việc này bằng cách đưa *ngõ ra* của U5 quay lại ngõ vào.
]
#hinh("x-hyst")[R8 kéo điểm giữa xuống hoặc lên tùy theo ngõ ra, nên cùng một mạch có hai ngưỡng.]
#rail[
  Viết tổng dòng tại điểm giữa bằng 0, với điểm giữa đúng bằng 1,242 V lúc U5 đổi trạng thái:
  $ "VM" = "1,242" (1 + R_6 / R_7 + R_6 / R_8) - V_"BRAKE_ON" dot R_6 / R_8 $
  Thay BRAKE_ON = 0 được ngưỡng bật 27,95 V. Thay 3,3 V được ngưỡng tắt thấp hơn đúng 3,3 × 100 / 220 = 1,5 V. Vậy muốn vùng trễ rộng hay hẹp thì chỉ cần đổi R8, còn muốn dời cả hai ngưỡng thì đổi R7.
]

#y4(
  cach: [U5 dùng nguồn 3,3 V còn Q3 cần gate 12 V, nên phải có U6 đứng giữa. Chân IN− của U6 nối GND để IC không đảo tín hiệu #c("ucc", p: "tr. 3").],
  chay: [Mạch này *không cần MCU*. Firmware có treo thì VM vẫn được giữ dưới 28 V, miễn là R hãm đủ nhỏ để rút hết dòng tái sinh.],
  so: [Ngưỡng bật 1,242 × (1 + R6 / (R7 ∥ R8)) ≈ 27,95 V, tắt ≈ 26,45 V. R hãm 10 Ω rút 2,8 A, tức 78 W trong lúc bật. Do sai số, ngưỡng tắt có thể xuống 25,2 V nên *không chỉnh nguồn bench quá 25 V*.])

#muc("Chọn điện trở hãm")
#rail[
  R hãm bị kẹp giữa hai giới hạn. Lớn quá thì rút không kịp và VM vẫn dâng. Nhỏ quá thì dòng qua Q3, J2 và chính điện trở vượt sức chịu. Muốn biết "lớn quá" là bao nhiêu, phải biết motor trả về nhiều nhất bao nhiêu công suất.
]
#hinh("x-regenpower")[Công suất trả về theo dòng hãm, so với sức rút của hai giá trị R hãm tại 27,95 V. Cuộn 25 V, chưa tính tổn hao của MOSFET.]
#bang((1fr, 1fr, 1fr, 2.2fr), ("R hãm", "Dòng khi bật", "Công suất khi bật", "Nhận xét"),
  [5,6 Ω], [5,0 A], [139 W], [Đủ cho cả 4000 rpm, nhưng điện trở to và dòng gần bằng dòng motor],
  [8,2 Ω], [3,4 A], [95 W], [Dư vừa phải],
  [10 Ω], [2,8 A], [78 W], [Vừa đủ ở 3000 rpm],
  [15 Ω], [1,9 A], [52 W], [Không đủ khi hãm ở dòng định mức])
#rail[
  Đề xuất hiện tại là 8,2–10 Ω, loại từ 50 W trở lên. Con số này phụ thuộc cuộn dây motor, nên chỉ chốt sau khi đo điện trở.
]
#muc("Q3 bật tắt nhanh cỡ nào")
#rail[
  Dòng trả về nạp 660 µF từ 26,45 lên 27,95 V, rồi R hãm xả xuống. Với dòng trả về 1 A và R hãm 10 Ω, mỗi vòng mất khoảng 0,99 + 0,58 = 1,6 ms, tức hơn 600 Hz. Chậm hơn PWM của motor nhiều lần, nên nhiệt chuyển mạch của Q3 không đáng kể và giá trị R9, R10 không khó tính.
]
#hieusau(label: "Vì sao D2 không được quên")[Dây nối ra R hãm cũng là một cuộn cảm. Giả sử 1 µH và dòng 2,8 A bị cắt trong 100 ns, nó sinh ra 1 µH × 2,8 A / 100 ns = 28 V, cộng chồng lên VM. D2 mở đường cho dòng này chạy vòng về VM rồi tắt dần, nên cực D của Q3 không bị đẩy lên cao. Quy tắc: chỗ nào MOSFET cắt dòng qua dây dài, chỗ đó phải có đường thoát cho dòng.]

// ---------------------------------------------------------------- 02.4
#lesson("02.4", "Sheet gate_driver", "DRV8701E: người phiên dịch giữa MCU và bốn MOSFET", th: "p2")
#sec(1, "Bản vẽ")
#cat("gate_driver", 111.4, 50.3, 262.9, 147, marks: ((146, 78.6, "1"), (195, 53.2, "2"), (231, 66.5, "3"), (178.4, 87.4, "4"), (201.3, 87.4, "5"), (177.2, 111.8, "6"), (200, 111.8, "7"), (229.9, 116, "8"), (177.2, 137.1, "9")))[Sheet `gate_driver`.]
#chu([*U7* DRV8701E], [*C20, C21*: tụ nguồn VM cho IC], [*C22*: tụ bơm của charge pump], [*C23*: tụ chứa VCP, nối lên VM chứ không xuống GND], [*C24, C25*: tụ cho AVDD 4,8 V và DVDD 3,3 V], [*R20* 200 kΩ: chọn dòng gate 25/50 mA], [*R21*: kéo nSLEEP xuống, IC ngủ khi MCU chưa chạy], [*R22, C26, R23*: lọc VREF; không có VREF thì dòng cắt về 0], [*R24, R25*: pull-up cho nFAULT và SNSOUT])

#sec(2, "Bên trong IC")
#hinh("drv", width: 94%)[Sơ đồ chức năng rút gọn của U7, dựng lại từ datasheet #c("drv", p: "tr. 14–24").]

#muc("Từng chân của U7")
#rail[Cách chắc chắn nhất để không vẽ sai một IC là đi qua từng chân và trả lời được: nối vào đâu, vì sao. Bảng này gom lại từ #c("drv", p: "tr. 3–4").]
#bang((64pt, 74pt, 1.3fr, 1.2fr), ("Chân", "Nối với", "Nhiệm vụ", "Cần nhớ"),
  [1 VM], [C20, C21], [Nguồn vào của IC], [0,1 µF và ít nhất 10 µF],
  [2 VCP], [C23 lên VM], [Nguồn cho gate phía trên], [Tụ nối lên VM, không xuống GND],
  [3, 4 CPH, CPL], [C22], [Tụ bơm của charge pump], [Chịu được cả VM, nên dùng loại 100 V],
  [5, 16, tấm nhiệt], [GND], [Đất và đường thoát nhiệt], [Tấm nhiệt dưới bụng cũng phải hàn],
  [6 VREF], [R22, R23, C26], [Đặt mức cắt dòng], [Từ 0,3 V trở lên mới chính xác],
  [7, 8 AVDD, DVDD], [C24, C25], [Hai nguồn nhỏ IC tự tạo], [Tối đa 30 mA, tắt khi IC ngủ],
  [9, 10 nFAULT, SNSOUT], [R24, R25], [Báo lỗi, báo đang cắt dòng], [Open-drain, bắt buộc có pull-up],
  [11 SO], [R18, R19, C19], [Dòng motor dạng điện áp], [Không treo quá 1 nF trực tiếp vào chân],
  [12 IDRIVE], [R20], [Chọn dòng gate], [Để hở là 100 mA, không phải 0],
  [13, 14, 15], [nSLEEP, EN, PH], [Ba lệnh từ MCU], [Bên trong có sẵn điện trở kéo xuống],
  [17, 19, 22, 24], [GH1, GL1, GL2, GH2], [Lái bốn gate], [Đi ngắn, kèm đường SH về],
  [18, 23 SH1, SH2], [Hai điểm giữa], [Mốc 0 V của gate phía trên], [Là một phần của vòng lái gate],
  [20, 21 SN, SP], [NT2, NT1], [Đọc áp trên R14], [Đi thành cặp, không chung đường dòng lớn])

#muc("Charge pump: lấy đâu ra 33,5 V")
#hinh("x-cpump")[Hai pha của charge pump với C22 và C23 của board. Số liệu theo #c("drv", p: "tr. 7, 22").]
#rail[Hiểu hình này thì nhớ được hai điều khi vẽ: C22 nối giữa hai chân đang nhảy điện áp nên phải nằm sát IC, còn C23 nối lên VM. Nối nhầm C23 xuống GND thì nó phải chịu 33,5 V trong khi chỉ là loại 25 V.]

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

#muc("Dead time nhìn từng bước")
#hinh("x-deadtime")[Nửa cầu 1 khi băm PWM quay thuận. Thời gian trễ và dead time theo #c("drv", p: "tr. 7")\; dạng sóng vẽ minh họa.]
#rail[Trong dead time, dòng đi qua body diode và sụt khoảng 0,8 V thay vì vài milivôn. Đó là lý do dead time phải đủ dài để an toàn nhưng không nên dài hơn cần thiết. U7 tự lo việc này, và đây là một phần lớn của lý do chọn nó.]

#muc("Vì sao R20 là 200 kΩ")
#rail[
  U7 bơm dòng I#sub[DRIVE] vào gate trong tối đa 2,5 µs, sau đó chuyển sang dòng giữ yếu hơn. TI yêu cầu gate phải nạp xong trong khoảng đó, nếu không MOSFET sẽ nóng quá mức #c("drv", p: "tr. 19"). Lấy 41 nC chia cho từng mức dòng:
]
#bang((1.3fr, 1fr, 1fr, 1fr, 1.3fr), ("Nối ở chân IDRIVE", "Dòng mở", [Sườn V#sub[DS]], "Nạp đủ gate", "Kết luận"),
  [Nối thẳng GND], [6 mA], [1,1 µs], [6,8 µs], [Quá 2,5 µs, loại],
  [33 kΩ], [12,5 mA], [0,54 µs], [3,3 µs], [Quá 2,5 µs, loại],
  [*200 kΩ*], [*25 mA*], [*0,27 µs*], [*1,6 µs*], [*Đã chọn*],
  [Để hở], [100 mA], [0,07 µs], [0,41 µs], [Được, nhưng nhiễu hơn],
  [68 kΩ lên AVDD], [150 mA], [0,04 µs], [0,27 µs], [Được, nhiễu nhất])
#rail[25 mA là mức *êm nhất mà vẫn hợp lệ*. Ngay cả khi lấy Q#sub[g] lớn nhất là 53 nC, thời gian nạp 2,1 µs vẫn dưới 2,5 µs. Đổi MOSFET khác thì phải làm lại phép chia này.]

#muc("Khi U7 báo lỗi")
#bang((70pt, 1.35fr, 1.1fr, 1.25fr), ("Lỗi", "Điều kiện", "Tự chạy lại khi", "Nghi ngờ đầu tiên"),
  [Thấp áp VM], [VM dưới khoảng 5,4–5,8 V], [VM lên lại], [Nguồn yếu, F1 đứt, Q1 không mở],
  [Thấp áp VCP], [VCP không đủ cao hơn VM], [VCP lên lại], [C22 hoặc C23 hàn hở],
  [Quá dòng], [Áp trên một FET hoặc trên R14 vượt 0,8–1 V], [Sau 3 ms], [Chập ngõ ra motor, hàn dính],
  [Lỗi lái gate], [Gate không qua nổi 1 V sau 2,5 µs], [Sau 3 ms], [Gate chập, FET hỏng],
  [Quá nhiệt], [Chip trên 150 °C], [Nguội đi 20 °C], [Tấm nhiệt hàn không ăn])
#rail[
  Nguồn: #c("drv", p: "tr. 8, 24"). Mọi lỗi đều kéo `nFAULT` xuống 0, và mọi lỗi đều *tự chạy lại*. Nghĩa là nếu firmware không làm gì, motor có thể giật đi giật lại mỗi 3 ms trong khi vẫn đang chập. Firmware nên đếm số lần lỗi và hạ nSLEEP sau vài lần.
]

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

#muc("Vòng dòng nhảy: nơi sinh nhiễu mạnh nhất")
#rail[
  Dòng qua motor đổi chậm vì có cuộn cảm. Nhưng dòng qua *từng MOSFET* thì nhảy từ 0 lên 3,9 A trong vài chục nano giây. Dòng nhảy chạy trong một vòng kín: tụ → khóa trên → khóa dưới → về tụ. Mọi đoạn dây trong vòng này đều có điện cảm, và điện cảm sinh ra gai áp L·dI/dt.
]
#hinh("x-hotloop")[Cùng một cú nhảy dòng, hai vòng dây khác nhau. 50 nH, 10 nH và 50 ns là giá trị giả định để so sánh.]
#rail[Cách chữa không phải là thêm tụ to, mà là thêm tụ *gần*. Một tụ gốm nhỏ đặt sát nửa cầu cho dòng nhảy một đường tắt, nên vòng dây thu lại còn vài milimét.]
#canhbao(label: "Điểm nên cải thiện")[
  Sheet `h_bridge` hiện *chưa có tụ gốm nào* dành riêng cho hai nửa cầu. C3 chỉ có một con và nằm ở khung ngõ vào. TI khuyên đặt tụ gốm nhỏ ngay cạnh tầng công suất #c("lay", p: "tr. 21"), và gợi ý tụ 0,01–1 µF nối từ cực D khóa trên xuống cực S khóa dưới #c("af66", p: "tr. 14").

  Đề xuất: thêm hai tụ 1 µF/100 V, mỗi nửa cầu một con. Schematic *chưa sửa*, vì việc này cần cập nhật cả BOM.]

#sec(2, "Đo dòng kiểu Kelvin")
#hinh("kelvin")[Vì sao cần NT1 và NT2. Ví dụ 1 mΩ đồng so với 20 mΩ của R14 là sai số 5 %.]
#rail[Trong schematic, dây nào cũng có điện trở bằng 0, nên `SP` và `LS_SRC` trông như một. Net tie đặt cho chúng hai tên khác nhau. Khi vẽ PCB, KiCad sẽ buộc bạn đi đường đo riêng từ đúng pad của R14. Hình thật trên đồng ở bài 04.5.]

#muc("Vì sao shunt là 20 mΩ")
#rail[Shunt lớn thì tín hiệu rõ nhưng nóng. Shunt nhỏ thì mát nhưng tín hiệu chìm trong độ lệch 50 mV của SO. Ngoài ra, nó còn quyết định dòng lớn nhất mà VREF 3,3 V đặt được.]
#bang((46pt, 1fr, 1fr, 1fr, 1.7fr), ("R14", "Nhiệt ở 5 A", "SO cho mỗi ampe", "Mức cắt tối đa", "Kết luận"),
  [5 mΩ], [0,13 W], [0,1 V], [32,5 A], [Độ lệch 50 mV đã bằng 0,5 A, quá thô],
  [10 mΩ], [0,25 W], [0,2 V], [16,3 A], [Dùng được, hợp motor lớn hơn],
  [*20 mΩ*], [*0,5 W*], [*0,4 V*], [*8,1 A*], [Đã chọn: gấp đôi dòng định mức 3,9 A],
  [50 mΩ], [1,25 W], [1,0 V], [3,3 A], [Thấp hơn 3,9 A, motor không chạy đủ tải])
#rail[Nếu motor là cuộn 75 V với dòng định mức 1,4 A thì bảng này đổi kết luận: 50 mΩ sẽ đo rõ hơn và vẫn đủ dòng. Đây là lý do phải đo motor trước khi mua R14.]

#sec(3, "Nhiệt sinh ra ở đâu", sub: "tính toán, dùng khi chọn linh kiện và vẽ PCB")
#bang((1.3fr, 1fr, 1fr, 1fr), ("Linh kiện", "Công thức", "Ở 3,9 A (định mức)", "Ở 8,1 A (mức cắt)"),
  [Mỗi MOSFET đang dẫn], [I² × 2,2 mΩ], [0,03 W], [0,14 W],
  [Shunt R14], [I² × 20 mΩ], [0,30 W], [1,3 W],
  [Q1 của ideal diode], [I² × 6,4 mΩ], [0,10 W], [0,42 W])
#rail[R14 nóng nhất, nên nó cần loại 2 W trở lên và mảng đồng đủ rộng. Bảng này tính ở 25 °C và *chưa gồm tổn hao chuyển mạch* của MOSFET khi chạy PWM 20 kHz.]

#muc("Từ watt ra độ C")
#rail[
  Nhiệt độ tăng thêm = công suất × R#sub[θJA]. Với CSD18540Q5B là 50 °C/W, đo trên 6,45 cm² đồng dày #c("csd18", p: "tr. 3"). Con MOSFET bị băm gánh cả tổn hao dẫn lẫn chuyển mạch:
]
#bang((1.6fr, 1fr, 1fr, 1fr), ("MOSFET bị băm, 20 kHz", "Tổng nhiệt", "Nóng thêm", "Ở phòng 30 °C"),
  [Dòng 3,9 A], [0,03 + 0,52 = 0,55 W], [28 °C], [58 °C],
  [Dòng 8,1 A], [0,14 + 1,07 = 1,21 W], [61 °C], [91 °C])
#rail[
  Bốn MOSFET không nóng như nhau. Khi quay thuận, Q2 bị băm nên nóng nhất, Q6 mở suốt nên mát nhất. Quay nghịch thì đến lượt Q5. Khi vẽ PCB, hãy ưu tiên đồng cho hai con phía trên. Nếu mảng đồng nhỏ hơn 6,45 cm² thì con số 50 °C/W không còn đúng và sẽ nóng hơn.
]

#muc("Những chỗ nên để sẵn cho phiên bản sau")
#bang((1.2fr, 1.6fr, 70pt), ("Thêm gì", "Được gì", "Mức cần"),
  [Tụ gốm 1 µF/100 V cho mỗi nửa cầu], [Giảm gai áp do vòng dòng nhảy], [Nên làm],
  [Điện trở 0 Ω nối tiếp mỗi gate], [Chỉnh được sườn sau khi đo, và có chỗ kẹp que đo #c("af66", p: "tr. 9")], [Tùy chọn],
  [Chỗ cho R và C snubber ở SH1, SH2], [Chỉ hàn vào nếu đo thấy rung #c("af66", p: "tr. 13")], [Tùy chọn])
#rail[Để sẵn chỗ trên PCB mà không hàn thì gần như không tốn gì. Thiếu chỗ mà sau này cần thì phải làm lại board.]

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

#muc("Chọn chân theo ngoại vi, không theo vị trí")
- *PE9 và PE15* cùng thuộc TIM1. Chân ngắt khẩn cấp chỉ tắt được PWM của chính timer đó, nên hai tín hiệu này phải đi cùng nhau.
- *PB6 và PB7* là hai kênh đầu của TIM4, timer có sẵn chế độ đếm encoder. Cắm sang chân khác thì phải đếm bằng ngắt, và 200 nghìn số đếm mỗi giây ở 3000 rpm sẽ ăn hết CPU.
- *PA4* là một trong hai chân có DAC, cần cho VREF là điện áp thật chứ không phải xung.
- *PA1, PA2, PA3* đều là ngõ vào ADC, nằm liền nhau để quét một lượt.

#muc("Hai IC có hiểu nhau không")
#rail[Nối hai IC với nhau thì phải so *mức ra* của bên này với *mức vào* của bên kia. Đây là bước hay bị bỏ qua nhất, vì trên bản vẽ nó chỉ là một sợi dây.]
#bang((1.35fr, 1fr, 1.35fr, 1.1fr), ("Đường tín hiệu", "Bên phát", "Bên nhận cần", "Kết luận"),
  [EN, PH, nSLEEP → U7], [0 / 3,3 V], [Dưới 0,8 V và trên 1,5 V #c("drv", p: "tr. 7")], [Đạt, dư nhiều],
  [BRAKE_ON → U6], [0 / 3,3 V], [Dưới 1,0 V và trên 2,4 V #c("ucc", p: "tr. 5")], [Đạt, dư 0,9 V],
  [nFAULT → STM32], [Open-drain], [Mức 1 là 3,3 V], [Đạt nhờ R24],
  [Encoder → U8], [0 / 5 V], [Chịu được tới 5,5 V #c("lvc", p: "tr. 1")], [Đạt],
  [SO → ADC], [Tới 4,8 V], [Không quá 3,3 V], [*Không đạt*, phải chia áp])

#sec("02", "Đo dòng và đo nhiệt", sub: "khung 02 và 04")
#block(breakable: false, grid(columns: (1.25fr, 1fr), column-gutter: 11pt,
  [#sch("mcu_io", 19.3, 109.1, 83.2, 138.9, width: 82%) #cap[Khung 02: chia tín hiệu SO.]
   #rail[SO có thể lên tới 4,8 V, quá mức chịu của ADC. R18 và R19 chia còn 2/3, tức tối đa 3,2 V. C19 lọc nhiễu. MCU tính ngược lại:
   $ I = (V_"ADC" times "1,5" - "0,05") / (20 times "0,02") $]],
  [#sch("mcu_io", 12.8, 156.4, 91, 198.4, width: 94%) #cap[Khung 04: NTC.]
   #rail[TH1 giảm điện trở khi nóng, nên `NTC_ADC` giảm theo: 1,65 V ở 25 °C, 0,77 V ở 60 °C, 0,31 V ở 100 °C (tính với B = 3380 K).]]))

#muc("Mỗi bộ lọc chặn từ tần số nào")
#bang((1.35fr, 1fr, 56pt, 2fr), ("Bộ lọc", "R và C", "Tần số cắt", "Vì sao chọn mức đó"),
  [VREF: R22, C26], [1 kΩ, 100 nF], [1,6 kHz], [VREF gần như đứng yên, lọc càng kỹ càng tốt],
  [NTC: R30 ∥ TH1, C30], [5 kΩ, 100 nF], [0,3 kHz], [Nhiệt độ đổi trong vài giây],
  [VM_SENSE: R12 ∥ R13, C18], [7 kΩ, 1 nF], [23 kHz], [Phải kịp thấy VM dâng trong một mili giây],
  [Ngõ vào U5: R6 ∥ R7 ∥ R8, C15], [4,4 kΩ, 1 nF], [36 kHz], [Mạch hãm phải nhanh, chỉ bỏ gai nhọn],
  [ISENSE: R18 ∥ R19, C19], [667 Ω, 1 nF], [239 kHz], [Phải ổn định xong trong khoảng bật của PWM],
  [Encoder: R28, C28], [1 kΩ, 100 pF], [1,6 MHz], [Xung nhanh nhất 50 kHz phải qua nguyên vẹn])
#rail[
  Điện trở dùng để tính là điện trở mà *tụ nhìn thấy*. Với cầu chia áp, đó là hai điện trở mắc song song, không phải nối tiếp.

  Cùng là tụ 1 nF nhưng tần số cắt chênh nhau mười lần, vì R khác nhau. Lọc mạnh không phải lúc nào cũng tốt: nếu tăng C19 lên 10 nF cho ISENSE mượt hơn, số đọc sẽ trễ 33 µs và hỏng hẳn cách lấy mẫu giữa chu kỳ.

  Encoder còn một bộ lọc ẩn. Nếu ngõ ra của nó là open collector (xem cuối bài), sườn lên do R26 kéo: 4,7 kΩ với khoảng 120 pF cho τ ≈ 0,57 µs, chậm hơn sườn xuống nhưng vẫn nhỏ so với chu kỳ 20 µs ở 3000 rpm.
]

#sec("03", "Encoder 5 V sang 3,3 V", sub: "khung 03")
#cat("mcu_io", 95.2, 109, 281.6, 163, marks: ((99.4, 124.6, "1"), (123, 118.4, "2"), (137.4, 128.6, "3"), (165.4, 117, "4"), (205, 134.4, "5"), (273, 146, "6")))[Khung 03, cắt từ sheet `mcu_io`.]
#chu([*J5*: nguồn 5 V, GND, kênh A, kênh B], [*R26, R27* 4,7 kΩ: pull-up lên 5 V], [*R28/C28, R29/C29*: lọc nhiễu 0,1 µs], [*U8A, U8B* SN74LVC2G17: đệm Schmitt trigger], [*U8C, C27*: phần nguồn 3,3 V của U8], [*C31*: tụ lọc 5 V tại giắc encoder])
#hinh("schmitt")[Tín hiệu qua từng chặng, vẽ minh họa. U8 nhận được áp tới 5,5 V dù chỉ cấp 3,3 V #c("lvc", p: "tr. 1").]

#muc("Ba kiểu ngõ ra của encoder")
#hinh("x-encout", width: 78%)[Ba kiểu ngõ ra hay gặp và board hiện tại nhận được kiểu nào.]
#rail[
  Encoder servo công nghiệp hay dùng line driver vì dây dài và nhiều nhiễu, nên motor trong lab có thể là loại thứ ba. Hãy đếm số dây: bốn dây (nguồn, GND, A, B) thường là hai loại đầu, có thêm A−, B− là vi sai. Đây là kinh nghiệm chung, phải đo để xác nhận.
]

// ---------------------------------------------------------------- 02.7
#lesson("02.7", "Ráp lại và kiểm tra", "Board sống dậy thế nào, và còn gì phải chốt", th: "p2")
#sec(1, "Trình tự khi cấp nguồn")
#hinh("startup", width: 90%)[Sáu bước từ lúc cắm điện đến lúc motor quay. Thời gian buck theo #c("lmr", p: "tr. 5").]
#rail[Tụ bulk 660 µF hút một dòng lớn ngay khi cắm điện, và board *chưa có mạch hạn dòng nạp*. Tạm thời phải dùng nguồn bench có current limit.]

#muc("Lần cấp nguồn đầu tiên")
#rail[Đừng hàn xong rồi cắm điện hết cỡ. Đi từng nấc, mỗi nấc có một con số phải đạt mới được đi tiếp. Hạn dòng của nguồn bench là thứ cứu board nếu có chỗ hàn dính.]
#bang((16pt, 1.5fr, 1.35fr, 1.3fr), ("", "Làm gì", "Phải thấy", "Nếu không đạt"),
  [1], [Chưa cấp điện. Đo thông mạch từ TP1, TP2, TP3, TP4 xuống TP5], [Không chập], [Soi chỗ hàn dính, nhất là U7],
  [2], [Bench 24 V, hạn dòng 0,1 A. Chưa cắm motor, STM32, R hãm], [Dòng vọt khoảng 0,2 s rồi tụt còn vài mA, D4 sáng], [Rút nguồn ngay, tìm chỗ nóng],
  [3], [Đo TP1 (VM)], [Thấp hơn nguồn chừng 20 mV], [Thấp hơn khoảng 0,7 V: Q1 chỉ dẫn qua body diode, xem lại U1 và C4],
  [4], [Đo TP2, TP3, TP4], [11,66 V, 4,94 V, 3,3 V], [Xem lại cầu FB và cuộn cảm],
  [5], [*Vẫn chưa gắn R hãm.* Tăng nguồn từ từ lên 28,5 V rồi hạ về 24 V], [BRAKE_ON lên 3,3 V quanh 27,95 V, về 0 quanh 26,45 V], [Xem lại R6, R7, R8],
  [6], [Cắm STM32, nSLEEP = 1, EN = 0], [nFAULT = 1, TP7 đúng bằng mức DAC đặt], [Đo VCP, xem C22 và C23],
  [7], [Gắn motor và R hãm, VREF = 0,45 V (cắt ở 1 A), duty 10 %], [Motor quay chậm, không giật], [Tắt nSLEEP, xem dạng sóng SH1, SH2])
#rail[Bước 5 là ngoại lệ duy nhất cho quy tắc "không chỉnh nguồn quá 25 V". Nó an toàn vì chưa có R hãm để nóng, và 28,5 V vẫn thấp hơn mức 31,1 V mà D3 bắt đầu dẫn. Làm xong phải hạ về 24 V trước khi gắn R hãm.]

#sec(2, "Kết quả kiểm tra ERC")
#bang((1fr, auto, 1.6fr), ("Hạng mục", "Kết quả", "Ghi chú"),
  [Lỗi nối dây (Errors)], [*0*], [Chạy lại bằng KiCad 10.0.9 trên commit `3a73a95`],
  [Cảnh báo (Warnings)], [6], [Symbol Q1 đến Q6 khác bản trong thư viện máy chạy kiểm tra; không ảnh hưởng nối dây])
#rail[ERC chỉ kiểm tra cách nối dây: chân bỏ trống, hai ngõ ra chập nhau, net không có nguồn. Nó *không* biết mạch có chạy đúng hay không.]

#muc("Danh sách tự soát những gì ERC không thấy")
#soat([Mỗi chân của mỗi IC đã so với bảng chân trong datasheet],
  [Mỗi tụ có ghi điện áp, và ít nhất gấp đôi áp làm việc nếu là tụ gốm],
  [Không linh kiện nào trên VM chịu dưới 45,4 V],
  [Chân enable, sleep, gate nào cũng có trạng thái mặc định],
  [Ngõ ra open-drain nào cũng có đúng một pull-up],
  [Mức logic hai đầu mỗi dây đã so với nhau],
  [Cực tính của diode, TVS, tụ hóa, LED đúng chiều],
  [Chiều của Q1: cực S về phía nguồn],
  [Cầu chia áp nào cũng đã tính lại bằng giá trị ghi trên bản vẽ],
  [Có điểm đo cho mỗi rail và cho tín hiệu cần chỉnh],
  [Giắc cắm có ghi thứ tự chân, và cắm ngược thì không cháy],
  [Số chân của symbol trùng với pad của footprint])
#rail[Nên in danh sách này ra và soát vào một ngày khác với ngày vẽ. Mắt người rất dễ bỏ qua lỗi của chính mình vừa vẽ xong.]

#sec(3, "Việc còn mở trước khi đặt board")
#bang((1.1fr, 1.5fr, auto), ("Việc", "Vì sao quan trọng", "Ảnh hưởng"),
  [Đo điện trở motor], [Biết cuộn 25 V hay 75 V. Cuộn 75 V chạy 24 V chỉ đạt khoảng 1300 rpm không tải], [F1, R14, R hãm],
  [Xác định ngõ ra encoder], [Cáp có năm dây (đỏ, đen, xanh lá, trắng, vàng) nên nhiều khả năng là A/B không vi sai, loại mạch hiện tại nhận được. Đây là suy luận: dò từng dây trước khi cắm J5], [U8, J5],
  [Firmware giới hạn dòng phanh], [Phần cứng không cắt được dòng khi phanh (bài 01.3)], [Firmware],
  [Hạn dòng nạp tụ], [Dòng nạp lớn có thể làm đứt F1], [Sheet gốc],
  [Xem lại J1, J3, L1], [Giắc chịu 10 A theo UL #c("phx"), đủ cho 8,1 A nhưng dư ít. L1 bão hòa ở 2,00 A #c("srn", p: "tr. 1"), chỉ dư 3 % so với giới hạn đỉnh 1,95 A của U2], [BOM])
#nho(label: "Nếu chỉ nhớ năm điều")[
+ Motor đang quay là một máy phát. Hãm nghĩa là nó trả năng lượng về.
+ Ideal diode không cho năng lượng đó về nguồn, nên mạch hãm phải đốt nó.
+ DRV8701E tự cắt dòng khi *chạy*, nhưng không cắt được dòng khi *phanh*.
+ EN = 0 là phanh. nSLEEP = 0 mới là thả trôi.
+ Trước khi chọn F1, R14 và R hãm, hãy đo điện trở motor.]

// =====================================================================  PHẦN 03
#part("03", "BOM, footprint và vật liệu", "Từ ký hiệu trên giấy đến linh kiện cầm trên tay", "p3", (
  ("03.1", "Từ schematic đến BOM", "BOM là gì, đọc thế nào, BOM của board này có gì"),
  ("03.2", "Chọn mã linh kiện", "Năm câu hỏi, chừa biên, đọc mã, hãng nên dùng, chỗ mua"),
  ("03.3", "Các loại linh kiện dán", "Kích thước thật, vỏ nào hàn tay được"),
  ("03.4", "Vật liệu bên trong linh kiện", "Gốm, kim loại, ferrite, nhôm, silicon, nhựa và hơi ẩm"),
  ("03.5", "Footprint", "Sáu lớp của một footprint, ba footprint vẽ riêng, cách soát"),
  ("03.6", "Khi linh kiện hết hàng", "Vòng đời, năm mức thay thế, sáu lần thay thật trên board"),
  ("03.7", "Vật liệu của tấm PCB", "FR-4, đồng, lớp phủ, lớp mạ, nên đặt board loại nào"),
  ("03.8", "Đặt và hàn linh kiện", "In kem, gắp đặt, lò nung, hàn tay, vị trí trên board"),
  ("03.9", "Đã làm gì, chưa làm gì", "Bảng trạng thái thật của phần 03")))

// ---------------------------------------------------------------- 03.1
#lesson("03.1", "Từ schematic đến BOM", "Schematic nói cần gì. BOM nói mua gì", th: "p3", brk: false)
#tt([BOM 57 dòng, 54 dòng đã có mã đặt hàng.], [Mã cho F1, R14 và R hãm: chờ đo motor. Chưa đặt mua.])
#sec(1, "Bức tranh chung")
#rail[
  Schematic chỉ ghi "R4, 120k". Ngoài chợ không ai bán món đó. Họ bán `0805W8F1203T5E`: một con điện trở 120 kΩ, sai số 1 %, cỡ 0805, của một hãng cụ thể.

  Phần 03 là bước nối giữa hai thế giới. Mỗi ký hiệu phải có thêm hai thứ: một *mã đặt hàng* để mua, và một *footprint* để hàn.
]
#hinh("b-flow")[Năm chặng của một linh kiện, lấy R4 làm ví dụ. Chặng cuối chưa làm.]

#sec(2, "BOM là gì")
#rail[
  BOM (Bill of Materials) là danh sách mọi thứ phải có để làm ra một board. Nó trả lời ba người khác nhau: người mua cần *mã và hãng*, người vẽ PCB cần *footprint*, người hàn cần biết *con nào nằm ở đâu*. File của dự án là `docs/data/bom.csv`, bản tô màu để đọc là `bom.xlsx`.
]
#bang((92pt, 1fr, 1.1fr), ("Nhóm cột", "Cột", "Dùng để"),
  [Nhận dạng], [Reference, Value, SL], [Biết linh kiện nào trên schematic, mấy con],
  [Hàn], [Footprint], [Vẽ PCB. Sai cột này thì hỏng cả lô board],
  [Mua], [MPN, Hãng, Link datasheet, Nơi mua], [Đặt đúng món. MPN là mã đặt hàng đầy đủ của hãng],
  [Tình trạng], [Mức khó mua, Tồn LCSC, Giá, Mua tối thiểu, Hàng ở Việt Nam], [Biết món nào phải đặt trước],
  [Dự phòng], [Mã thay thế, Trạng thái, Ghi chú mua], [Hết hàng thì làm gì, và điều gì *không được* đổi])

#sec(3, "BOM của board này")
#hinh("b-stat")[Thống kê từ `bom.csv`, tra tồn kho ngày 01/01/2027. R hãm nằm ngoài board nên không tính vào 88 con.]
#rail[
  *Nhiều con không có nghĩa là tốn tiền.* Tụ và điện trở chiếm 61 trong 88 con nhưng giá rất nhỏ. Bốn MOSFET cầu H tốn 13,46 USD, tức 45 % tiền linh kiện.

  *Giá một board và số tiền phải trả là hai con số khác nhau.* Cộng đúng số lượng cần thì hết 30,14 USD. Cộng theo số mua tối thiểu thì hết 45,62 USD, vì điện trở phải mua từ 100 con. Cả hai chưa gồm ba mã TBD, phí vận chuyển, thuế và tiền làm PCB.
]
#nho[Món cần đặt trước không phải món đắt nhất, mà là món *còn ít nhất và khó thay nhất*. Trên board này là U5: LCSC còn 129 con, và bốn shop trong nước đã tra đều không có.]

// ---------------------------------------------------------------- 03.2
#lesson("03.2", "Chọn mã linh kiện", "Vì sao cùng là 100 nF mà không con nào thay được con nào", th: "p3")
#tt([54 dòng đã qua năm câu hỏi bên dưới.], [Chưa có đồ thị DC-bias cho mọi tụ gốm. Chưa gộp bớt giá trị.])
#sec(1, "Năm câu hỏi, theo đúng thứ tự")
#hinh("b-sieve")[Cái phễu chọn linh kiện. Ví dụ bên phải là tụ C20, giá và tồn kho theo `bom.csv`.]
#rail[
  Người mới thường hỏi giá trước. Làm vậy dễ chọn được con rẻ rồi mới phát hiện nó chỉ chịu 50 V. Hãy để giá ở cuối: bốn câu đầu loại dần, câu cuối chỉ chọn giữa những con *đã dùng được*.
]

#sec(2, "Chừa biên: đừng dùng hết sức của linh kiện")
#rail[
  Con số trong datasheet là mép vực, không phải chỗ đứng. Chừa một khoảng gọi là *derating*. Linh kiện nóng hơn, già đi, hoặc gặp xung bất ngờ thì vẫn còn đường lùi.
]
#bang((62pt, 1.25fr, 1fr, 52pt, 1.1fr), ("Linh kiện", "Trường hợp xấu nhất", "Chịu được", "Đã dùng", "Nhận xét"),
  [C20, C22], [45,4 V, lúc D3 kẹp], [100 V], [45 %], [Tốt. Loại 50 V chỉ dư 10 %],
  [C1, C2], [45,4 V], [63 V], [72 %], [Được],
  [Q2, Q4, Q5, Q6], [45,4 V], [60 V #c("csd18", p: "tr. 1")], [76 %], [Được, với điều kiện đường dây ngắn],
  [R1], [(28 − 2)² / 6,8k ≈ 0,1 W], [Khoảng 0,25 W (1206)], [40 %], [Lý do R1 không dùng cỡ 0603],
  [J1, J3], [8,1 A, mức cắt dòng], [10 A theo UL #c("phx")], [81 %], [Dư ít],
  [L1], [1,95 A, giới hạn đỉnh của U2 #c("lmr", p: "tr. 6")], [2,00 A #c("srn", p: "tr. 1")], [*98 %*], [Điểm yếu, xem bài 03.6])
#rail[Bảng này là tính toán. Công suất theo cỡ của điện trở dán là mức phổ biến: 0603 khoảng 0,1 W, 0805 khoảng 0,125 W, 1206 khoảng 0,25 W. Mua mã nào thì xem lại datasheet mã đó.]

#sec(3, "Đọc mã như đọc biển số xe")
#rail[Mỗi hãng có một cách ghép mã, nhưng đều gói đủ cỡ vỏ, trị số, sai số, điện áp và kiểu cuộn. Đọc được mã thì phát hiện đặt nhầm trước khi trả tiền.]
#hinh("b-mpn")[Ba mã có thật trong BOM. Mã LMR theo bảng của TI #c("lmr", p: "tr. 3")\; hai mã trên đọc theo quy ước của hãng và đã khớp với thông số trong `bom.csv`.]
#canhbao(label: "Một chữ cái đổi cả mạch")[`LMR51610X` chạy 400 kHz, `LMR51610Y` chạy 1,1 MHz: cùng vỏ, cùng chân, nhưng cuộn cảm phải khác. `DRV8701E` và `DRV8701P` khác hẳn cách điều khiển. Chữ cuối của `SMBJ28A` và `SMBJ28CA` quyết định TVS một chiều hay hai chiều.]

#sec(4, "Hãng nào")
#rail[Cột giữa là hãng đang có trong BOM. Cột phải là gợi ý để tìm khi cần thay, *chưa tra mã cụ thể*.]
#bang((1fr, 1.15fr, 1.35fr), ("Loại", "Đang dùng trên board", "Hãng khác cùng hạng"),
  [Điện trở thường], [YAGEO, UNI-ROYAL], [Vishay, Panasonic, KOA],
  [Shunt đo dòng], [Chưa chốt. Gợi ý Bourns CRA2512 #c("cra")], [Vishay, Isabellenhütte],
  [Tụ gốm], [Samsung, YAGEO], [Murata, TDK, Taiyo Yuden],
  [Tụ hóa], [Nichicon], [Panasonic, Rubycon, Nippon Chemi-Con],
  [Cuộn cảm công suất], [Bourns], [Würth, TDK, Coilcraft],
  [IC và MOSFET], [Texas Instruments], [Infineon, onsemi, ST: thường *không cùng chân*],
  [Diode, TVS, LED, LDO], [Littelfuse, onsemi, Lite-On, Diodes Inc.], [Vishay, Nexperia],
  [Đầu nối], [Phoenix Contact, JST, XFCN], [Würth, Molex, Degson],
  [NTC], [Murata], [TDK, Vishay])

#sec(5, "Mua ở đâu")
#grid(columns: (1fr, 45mm), column-gutter: 12pt,
  bang((88pt, 1fr), ("Nơi", "Hợp với"),
    [LCSC], [Gần như đủ cả BOM, giá thấp. Phí gửi cố định nên gom một lần],
    [DigiKey, Mouser], [Hàng chính hãng, trang sản phẩm ghi rõ vòng đời. Giá cao hơn],
    [Thegioiic, ICdayroi, hshop, nshop], [Điện trở, tụ thường, LED, giắc. Có trong ngày, hợp để bù món thiếu],
    [Shopee, AliExpress], [Dây, giắc, header, dụng cụ. *Không* mua U7, MOSFET hay shunt ở đây]),
  anhs(38mm, 1fr, ("fake.jpg", [Hai con NE5534 cùng in chữ TI. Con trên được cho là hàng thật, con dưới đáng ngờ.])))
#rail[IC giả không phải lúc nào cũng chết ngay. Con chip bên trong có thể là loại rẻ hơn cùng chân, chạy được ở bàn thử rồi hỏng khi có tải. Với linh kiện công suất, rẻ bất thường là một dấu hiệu, không phải một món hời.]
#nho(label: "Gộp bớt dòng, việc nên làm")[BOM có 21 dòng cho 30 điện trở. R11 (10k, 0805) và R21 (10k, 0603) làm cùng một kiểu việc nhưng khác cỡ, nên phải mua hai gói 100 con. Đưa về một cỡ sẽ bớt dòng BOM, bớt tiền và bớt cơ hội hàn nhầm. *Chưa làm*, vì phải sửa lại schematic.]

// ---------------------------------------------------------------- 03.3
#lesson("03.3", "Các loại linh kiện dán", "Nhìn vỏ là đoán được cách hàn", th: "p3")
#tt([Đã chốt vỏ cho cả 88 linh kiện.], [Chưa hàn thử con nào.])
#sec(1, "Dán và cắm")
#doi([Linh kiện dán (SMD)], [Nằm trên mặt board, hàn vào pad. Nhỏ, chân ngắn nên ít điện cảm ký sinh, máy đặt được. Nhược: khó cầm, khó tháo, chịu lực kéo kém.],
  [Linh kiện cắm (THT)], [Chân xuyên qua lỗ rồi hàn ở mặt dưới. To, chắc, chịu rút cắm. Board này giữ THT cho thứ bị tay người tác động hoặc quá to: J1–J5, F1 và C1, C2.])
#anhs(47mm, (1.25fr, 1fr), ("smd_board.jpg", [Một board đầy linh kiện dán: điện trở có in số, tụ gốm màu nâu, IC chân cánh chim.]), ("ruler.jpg", [Thẻ đo cỡ linh kiện đặt cạnh thước. Dòng chữ là cỡ hệ mét và cỡ hệ inch.]))

#sec(2, "Kích thước thật")
#hinh("b-size")[Mọi linh kiện dán trên board, cùng một tỉ lệ, phóng to khoảng 3,8 lần. Số đo là giá trị điển hình.]
#canhbao(label: "Bẫy tên gọi")[Tên 0603 có hai nghĩa. Theo hệ inch, 0603 là 1,6 × 0,8 mm. Theo hệ mét, 0603 là 0,6 × 0,3 mm, nhỏ hơn hạt cát to. KiCad ghi cả hai để tránh nhầm: `R_0603_1608Metric`.]

#sec(3, "Vỏ nào hàn được bằng tay")
#bang((78pt, 1.1fr, 62pt, 1.5fr), ("Vỏ", "Trên board", "Hàn tay", "Lưu ý"),
  [0603, 0805], [R và C tín hiệu], [Dễ], [0603 là cỡ nhỏ nhất nên chọn cho người mới],
  [1206, 1210, 2512], [C3, C5, tụ nguồn, R1, R14], [Dễ], [To nên hút nhiều nhiệt, giữ mũi hàn lâu hơn. Tụ 1210 phải làm nóng từ từ],
  [SOT-23-5, SOT-23-6], [U1–U6, U8], [Vừa], [Chân cách nhau 0,95 mm. Dễ hàn ngược: tìm chấm chân 1],
  [SMB, SMC], [D1, D2, D3], [Dễ], [Vạch trên thân là cathode. D1 hai chiều nên không có vạch],
  [SON 5 × 6 mm], [Q1–Q6], [Khó], [Pad D nằm dưới bụng. Cần kem hàn và máy khò hoặc bàn nhiệt],
  [VQFN-24], [U7], [*Khó nhất*], [Chân cách 0,5 mm, pad giữa bắt buộc hàn. Mỏ hàn thường không với tới])

#sec(4, "Cuộn, khay, ống")
#anhs(50mm, (1fr, 1.5fr), ("packing.jpg", [Ba kiểu đóng gói: khay, ống và băng cuộn.]), ("feeder.jpg", [Bộ nạp của máy đặt: kéo băng, bóc lớp màng rồi đưa từng con ra vị trí gắp.]))
#rail[Đuôi của mã thường nói về kiểu đóng gói, không nói về con chip. TI dùng *R* cho cuộn lớn và *T* cho cuộn nhỏ, ví dụ `CSD18540Q5B` là cuộn 2500 con còn `CSD18540Q5BT` là cuộn 250 con #c("csd18", p: "tr. 1"). Mua lẻ thì cửa hàng cắt một đoạn băng, gọi là *cut tape*.]

// ---------------------------------------------------------------- 03.4
#lesson("03.4", "Vật liệu bên trong linh kiện", "Biết nó làm bằng gì thì đoán được nó hỏng kiểu gì", th: "p3")
#tt([Đã chọn X7R cho tụ nguồn, C0G cho tụ lọc 100 pF.], [Chưa đo điện dung thật khi có điện áp.])
#sec(1, "Điện trở, tụ gốm, shunt")
#hinh("b-chip")[Mặt cắt ba linh kiện dán hai đầu. Dựng theo mô tả của Panasonic #c("pan", p: "tr. 4–5"), Murata #c("mur") và Bourns #c("cra", p: "tr. 1")\; không theo tỉ lệ.]
#rail[
  *Điện trở thường* là một lớp mực dẫn điện in trên miếng gốm alumina rồi nung. In xong thì trị số chưa chuẩn, nên máy dùng laser khắc một rãnh để ép dòng đi vòng và trị số tăng dần tới đúng mức.

  *Shunt* không dùng lớp mực đó. Cả thân là một tấm hợp kim, nên trị số rất nhỏ, chịu dòng lớn và gần như không đổi theo nhiệt. Đo dòng cần đúng điều này: nếu shunt đổi 5 % vì nóng thì dòng đo được cũng sai 5 %.
]
#anhs(40mm, (1.15fr, 1fr, 1fr), ("thickfilm.jpg", [Mạch màng dày: các ô xanh là điện trở in, vết rạch là chỗ laser chỉnh trị số.]), ("shunt.jpg", [Shunt tấm kim loại, loại 200 µΩ.]), ("mlccs.jpg", [Tụ gốm nhiều cỡ. Tụ gốm dán thường không in trị số.]))

#muc("X7R và C0G khác nhau ở chất gốm")
#bang((86pt, 1fr, 1fr), ("", "C0G (loại 1)", "X7R, X5R (loại 2)"),
  [Chất gốm], [Calcium zirconate], [Barium titanate],
  [Khi có điện áp DC], [Không đổi], [*Giảm mạnh*],
  [Khi nhiệt độ đổi], [Gần như không đổi], [X7R: ±15 % trong −55 đến 125 °C],
  [Theo thời gian], [Không đổi], [Giảm dần],
  [Điện dung đạt được], [Nhỏ], [Lớn],
  [Trên board], [C28, C29 (100 pF, lọc tín hiệu)], [Mọi tụ nguồn])
#rail[
  Bảng theo Murata #c("mur"). Barium titanate có những vùng điện tích tự sắp hàng theo điện trường; đặt sẵn điện áp DC thì chúng đã bị kéo căng, không còn chỗ để chứa thêm. Vì vậy C21 ghi 10 µF nhưng ở 24 V chỉ còn khoảng 4,5 µF #c("cl32").

  Cỡ vỏ càng nhỏ thì lớp gốm càng mỏng và mất càng nhiều. Đó là lý do cột ghi chú của C21 viết "không đổi sang cỡ nhỏ hơn".
]

#sec(2, "Tụ hóa và cuộn cảm")
#anhs(45mm, (1fr, 1fr, 1fr), ("elko_cut.jpg", [Tụ hóa cắt dọc: hai lá nhôm cuộn lại, nút cao su bịt ở đầu chân.]), ("elko_open.jpg", [Lá nhôm và giấy tẩm điện phân khi gỡ ra.]), ("inductor.jpg", [Cuộn cảm dán cắt đôi: dây đồng quấn trong lõi.]))
#rail[
  *Tụ hóa nhôm* dùng một lớp oxit cực mỏng trên lá nhôm làm điện môi, và chất điện phân lỏng làm cực còn lại. Nhờ vậy nó chứa được rất nhiều trong một thân nhỏ. Cái giá phải trả: cắm ngược thì lớp oxit bị phá và tụ phồng, và chất lỏng khô dần theo năm tháng. Quy tắc quen dùng là nóng thêm 10 °C thì tuổi thọ còn khoảng một nửa.

  Vì thế C1, C2 nên nằm xa MOSFET nóng nhưng vẫn gần cầu H. Hai yêu cầu này kéo ngược nhau, và người vẽ PCB phải cân.

  *Cuộn cảm* L1, L2 có lõi ferrite, dây đồng tráng men, phủ epoxy pha bột từ #c("srn", p: "tr. 1"). Dòng tăng tới một mức thì lõi *bão hòa*: nó không chứa thêm từ trường được nữa, điện cảm tụt và dòng vọt lên. Bourns định nghĩa I#sub[sat] là lúc điện cảm đã giảm 30 %.
]

#sec(3, "Bên trong một con IC")
#hinh("b-icpkg")[Hai kiểu đóng gói có trên board, vẽ theo cấu tạo điển hình. Chữ "clip" của CSD18540Q5B lấy từ tên vỏ VSON-CLIP trong datasheet #c("csd18").]
#rail[Con chip silicon thật chỉ chiếm một phần nhỏ. Phần đen bên ngoài là epoxy, dẫn nhiệt kém hơn đồng khoảng 400 lần. Nhiệt vì vậy không đi lên qua mặt IC mà đi *xuống* pad giữa. Nếu quên hàn pad giữa, IC vẫn chạy lúc thử rồi tự ngắt vì nóng khi có tải.]

#sec(4, "Hơi ẩm trong vỏ nhựa: MSL")
#grid(columns: (1fr, 1.25fr), column-gutter: 14pt,
  rail[
    Epoxy hút ẩm từ không khí. Khi vào lò 245 °C, nước bên trong hóa hơi và có thể làm vỏ nứt, gọi là *popcorn*.

    Mỗi IC có một mức *MSL* cho biết được để ngoài túi bao lâu trước khi hàn. Quá hạn thì sấy khô rồi mới hàn.
  ],
  bang((36pt, 62pt, 1fr), ("MSL", "Để ngoài", "Trên board"),
    [1], [Không hạn], [U7, U8, Q1–Q6, L1, L2],
    [2], [1 năm], [U1, U2, U3, U5, U6],
    [3], [168 giờ], [Không có]))
#rail[Thời hạn theo TI, ở 30 °C và độ ẩm 60 %, riêng mức 1 là 85 % #c("msl", p: "tr. 3"). Mức của từng con lấy từ trang đóng gói trong datasheet của nó. Board này không có con nào khó tính, nhưng đừng xé túi hút ẩm rồi để quên trong ngăn kéo.]

#muc("Gom lại thành một bảng")
#bang((92pt, 1.1fr, 1.5fr), ("Vật liệu", "Nằm ở", "Điều phải nhớ"),
  [Gốm alumina], [Thân điện trở], [Cứng, dẫn nhiệt tốt, giòn],
  [Barium titanate], [Tụ X7R], [Mất điện dung khi có DC, nứt khi board cong],
  [Nhôm và oxit nhôm], [Tụ hóa], [Có cực. Già đi theo nhiệt],
  [Hợp kim điện trở], [Shunt], [Ổn định theo nhiệt],
  [Ferrite], [Cuộn cảm], [Bão hòa khi quá dòng, giòn],
  [Silicon], [Chip], [Giới hạn thường 150 hoặc 175 °C],
  [Epoxy], [Vỏ IC], [Hút ẩm, dẫn nhiệt kém],
  [Đồng, niken, thiếc], [Chân và điện cực], [Niken chặn đồng tan vào thiếc; thiếc ngoài cùng để dễ hàn])

// ---------------------------------------------------------------- 03.5
#lesson("03.5", "Footprint", "Hình in trên board để linh kiện ngồi vào", th: "p3")
#tt([Đã gán footprint cho 88 linh kiện, trong đó ba loại vẽ riêng theo TI.], [Chưa in giấy 1:1 để ướm. Chưa đo lỗ của giắc thay thế.])
#sec(1, "Một footprint có sáu lớp")
#hinh("b-layers")[Các lớp của footprint 0805 trong KiCad. Kích thước pad lấy từ thư viện KiCad 10.]
#rail[
  *Pad to hơn chân một chút* là có chủ ý. Infineon khuyên pad hơi lớn hơn chân linh kiện nhưng không lệch tâm; sai kích thước thì linh kiện trôi, nghiêng hoặc dựng đứng #c("ifx", p: "tr. 19").

  *Lớp mask nên hở rộng hơn pad*, khoảng 50–75 µm mỗi bên #c("ifx", p: "tr. 20"). Cách này gọi là NSMD: mép pad do đồng quyết định, chính xác hơn mép lớp sơn. TI cũng khuyên dùng kiểu này cho QFN #c("qfn", p: "tr. 5").

  *Courtyard* là khoảng trống tối thiểu quanh linh kiện. KiCad báo lỗi khi hai courtyard chạm nhau, trước khi bạn phát hiện mỏ hàn không lọt vào.
]

#sec(2, "Footprint khó nhất: U7")
#hinh("b-qfn", width: 78%)[Footprint của DRV8701E, vẽ từ file `TI_RGE0024F…kicad_mod` trong dự án.]
#grid(columns: (1fr, 42mm), column-gutter: 13pt,
  rail[
    *Vì sao có via dưới bụng IC.* Via là ống đồng dẫn nhiệt xuống lớp GND. TI gợi ý bắt đầu với lỗ 0,3 mm, cách nhau khoảng 1 mm; lỗ nhỏ hơn thì ít hút mất thiếc hơn #c("qfn", p: "tr. 7"). Footprint này dùng 5 lỗ 0,2 mm theo bản vẽ của TI. Lỗ 0,2 mm có thể bị tính thêm tiền, nên hỏi xưởng trước khi đặt.

    *Vì sao chia ô kem hàn.* Một ô lớn chứa quá nhiều thiếc, khi chảy sẽ đội IC lên làm các chân nhỏ không chạm. Chia ô còn cho khí thoát ra.
  ],
  anhs(24mm, 1fr, ("qfn.jpg", [Mặt dưới một IC không chân, loại 28 chân.])))

#sec(3, "Ba footprint phải vẽ riêng")
#rail[Footprint có sẵn của KiCad gần đúng nhưng pad nhỏ hơn bản vẽ của hãng, nghĩa là ít thiếc hơn ở chỗ dòng lớn đi qua.]
#bang((88pt, 1.1fr, 2.1fr), ("Linh kiện", "Footprint có sẵn", "Footprint vẽ lại"),
  [Q2, Q4, Q5, Q6], [Pad S và G chỉ 0,85 × 0,5 mm], [1,372 × 0,71 mm, diện tích gấp 2,3 lần; pad D 4,44 × 4,52 mm],
  [Q1, Q3], [Pad D 4,55 × 4,41 mm], [4,95 × 4,46 mm],
  [U7], [Pad giữa 2,7 mm], [2,8 mm, 5 via. Mã bản vẽ RGE0024F suy ra từ BOM của board mẫu TI])

#sec(4, "Lỗ cho chân cắm")
#rail[
  Lỗ phải lớn hơn chân để thiếc chui lên được, thường dư 0,2–0,3 mm. J1–J3 đang có lỗ 1,3 mm theo giắc Phoenix; C1, C2 có lỗ 1,2 mm. Giắc KF128 thay thế cùng bước chân 5,08 mm nhưng *chưa ai đo đường kính chân*. Chân to hơn 1,3 mm thì giắc không vào, và board làm xong không khoan lại được vì mất đồng trong lỗ.
]
#muc("Soát footprint trước khi đặt board")
#soat([Số chân và thứ tự chân trùng bản vẽ *nhìn từ trên*, không phải nhìn từ dưới], [Dấu chân 1 thấy được cả sau khi hàn], [Cực của diode, tụ hóa và LED in rõ trên silkscreen],
  [Pad giữa nối đúng net, thường là GND], [Mặt phẳng pad D của MOSFET có đủ via], [In 1:1 ra giấy, đặt linh kiện thật lên],
  [Lỗ giắc lớn hơn chân đo được bằng thước kẹp], [Courtyard không chồng nhau, mỏ hàn còn lối vào])

// ---------------------------------------------------------------- 03.6
#lesson("03.6", "Khi linh kiện hết hàng", "Hết tạm thời, sắp ngừng, và đã ngừng là ba chuyện khác nhau", th: "p3")
#tt([Đã thay sáu chỗ vì hết hàng, schematic và ERC đã cập nhật.], [Chưa thử mã thay nào trên board thật.])
#sec(1, "Vòng đời của một mã")
#hinh("b-life")[Năm trạng thái theo cách gọi của TI #c("life"). Hãng khác dùng tên gần giống.]
#rail[*Hết hàng* chỉ là kho của một chỗ bán đang trống; đợi hoặc sang chỗ khác là có. *Obsolete* là hãng không làm nữa. Trang tồn kho không phân biệt hai chuyện này, nên phải mở trang sản phẩm của hãng hoặc trang đóng gói ở cuối datasheet.]
#canhbao(label: "Lỗi đã sửa khi viết bài này")[`bom.csv` từng ghi mã thay cho U7 là `DRV8701ERGET` (cuộn nhỏ), nhưng datasheet của TI ghi mã này *Obsolete* #c("drv", p: "trang đóng gói"). Mã thay giờ là `DRV8701ERGERG4`: cùng chip, cùng vỏ, cùng chữ in 8701E, vẫn Active. Ngày 01/01/2027 mã này hết hàng trên TI.com, nên nó chỉ là *dự phòng trên giấy*. Cách chắc hơn là mua dư một, hai con `DRV8701ERGER`. Các mã cuộn nhỏ của U1, U5, U6 và MOSFET đã kiểm tra lại, đều Active.]

#sec(2, "Năm mức thay thế")
#hinh("b-levels")[Từ dễ đến khó. Bốn mức đầu là những lần thay có thật trong `bom.csv`; mức 5 là một lần đã từ chối.]
#rail[Mức 1 và 2 người mua tự quyết được. Từ mức 3 trở đi phải quay lại người thiết kế, vì *một mã mới kéo theo các linh kiện quanh nó*.]

#muc("Ví dụ kéo theo: đổi U2 thì phải đổi L1")
#hinh("b-chain")[Chuỗi thay đổi của mạch 12 V. Số lấy từ #c("lmr", p: "tr. 6") và #c("srn", p: "tr. 1")\; gợn dòng là tính toán.]
#rail[
  Nhìn qua, `LMR51610X` tốt hơn mã cũ ở mọi mặt: cùng chân, cùng tần số, dòng cao hơn. Chính vì "mạnh hơn" mà nó cho dòng đỉnh lớn hơn khi ngắn mạch, và cuộn cảm cũ không chịu nổi.

  Khoảng dư 3 % hiện tại là mỏng, lại so với giá trị điển hình của cuộn cảm. Cần thử ngắn mạch rail 12 V trên board thật. Nếu muốn chắc hơn thì tìm cuộn 47 µH có I#sub[sat] khoảng 2,5 A trở lên, nhưng vỏ sẽ to hơn.
]

#sec(3, "Quy trình khi phải thay")
#buoc([*Xem vòng đời.* Hết hàng tạm thời thì tìm chỗ bán khác trước khi đổi mã.],
  [*Thử đuôi khác* của cùng mã: cuộn nhỏ, cuộn lớn. Kiểm tra trạng thái của chính cái đuôi đó.],
  [*Tìm cùng vỏ, cùng chân.* So từng chân trong bảng chức năng, không chỉ nhìn hình.],
  [*So các giới hạn tuyệt đối*: điện áp, dòng, nhiệt độ. Mã mới phải bằng hoặc hơn ở mọi dòng có liên quan.],
  [*Tìm thứ mạnh hơn quá mức.* Dòng đỉnh, tốc độ đóng cắt, điện dung ngõ vào tăng lên đều có thể làm hỏng linh kiện bên cạnh.],
  [*Tính lại, sửa schematic, chạy ERC, sửa BOM*, ghi lý do vào cột ghi chú.])

#sec(4, "Còn phải đối chiếu")
#bang((58pt, 1.2fr, 1.7fr), ("Linh kiện", "Mã thay đang ghi", "Chưa kiểm tra"),
  [U4], [RT9013-33], [Thứ tự chân và điện áp vào tối đa],
  [U8], [74LVC2G17 hãng khác], [Thứ tự chân],
  [D2], [SS510 vỏ SMC], [Datasheet hãng, dòng rò khi nóng],
  [F1], [Đế Keystone 3568], [Nhà phân phối ghi 20 A chỗ này, 30 A chỗ khác],
  [C1, C2], [Nichicon thay Panasonic], [ESR tăng từ 33 lên 85 mΩ: cần đo gợn áp của VM])
#nho[Thay linh kiện an toàn nhất là thay *trước khi vẽ PCB*. Chọn sẵn mã dự phòng cùng vỏ cho mọi con IC thì lúc hết hàng chỉ cần đổi một dòng BOM.]

// ---------------------------------------------------------------- 03.7
#lesson("03.7", "Vật liệu của tấm PCB", "Tấm xanh đó làm bằng vải, keo và đồng", th: "p3")
#tt([Chốt hướng: FR-4, 4 lớp, lớp 2 là GND liền.], [Chưa chọn xưởng, chưa đặt làm. Board thật ở phần 04.])
#sec(1, "Cắt ngang một tấm PCB bốn lớp")
#hinh("b-stack")[Cấu tạo điển hình. Việc của bốn lớp đồng ghi theo board Rev A (bài 04.2).]
#anhs(49mm, (1.35fr, 1fr), ("xsec.jpg", [Mặt cắt thật của một module RAM: các đường nâu đỏ là lớp đồng, cột đồng bên phải là một via.]), ("glass.jpg", [Vải thủy tinh. Nó chịu lực, còn epoxy giữ các sợi dính vào nhau.]))
#rail[
  *FR-4* là vải sợi thủy tinh tẩm epoxy chống cháy. *Lõi* là tấm đã cứng, có đồng sẵn hai mặt. *Prepreg* là cùng vật liệu nhưng keo chưa khô hẳn; khi ép nóng, nó chảy ra và dán các lớp lại.

  Làm board là *bớt đi* chứ không phải thêm vào: đồng phủ kín từ đầu, hóa chất ăn mòn phần không cần, phần còn lại thành đường mạch.
]

#sec(2, "Tg: khi nào tấm board mềm ra")
#grid(columns: (1fr, 1.15fr), column-gutter: 14pt,
  rail[
    *Tg* là nhiệt độ mà epoxy chuyển từ cứng sang mềm dẻo. Nó không chảy, nhưng bắt đầu nở rất nhanh theo chiều dày.

    Lò hàn không chì lên tới khoảng 245 °C, tức *luôn vượt Tg*. Vì vậy điều đáng lo là nó nở bao nhiêu khi đã vượt, và chịu được bao lâu.
  ],
  bang((1.5fr, 1fr, 1fr), ("Thông số", "FR-4 thường R-1766", "Loại tốt hơn R-1755M"),
    [Tg (đo bằng DSC)], [140 °C], [153 °C],
    [Nhiệt độ phân hủy], [315 °C], [355 °C],
    [Nở chiều dày, dưới Tg], [65 ppm/°C], [40 ppm/°C],
    [Nở chiều dày, trên Tg], [270 ppm/°C], [240 ppm/°C],
    [Chịu 288 °C], [1 phút], [18 phút]))
#rail[
  Số liệu điển hình của Panasonic #c("fr4") #c("hip"). Tính thử cho tấm dày 1,6 mm loại thường: từ 140 lên 245 °C, nó nở thêm khoảng 45 µm. Ống đồng trong via chỉ muốn nở khoảng 3 µm. Phần chênh đó kéo căng thành via, và đây là lý do board bị nung nhiều lần thì via có thể đứt.

  Với board này, Tg 150 °C là lựa chọn dễ chịu: giá thường không chênh nhiều, mà chịu được vài lần khò để sửa.
]

#sec(3, "Đồng dẫn nhiệt, FR-4 thì không")
#hinh("b-heat")[Độ dẫn nhiệt của các vật liệu quanh một con IC, theo bảng TI dùng để mô phỏng #c("kt", p: "tr. 8").]
#rail[Đồng dẫn nhiệt tốt hơn FR-4 khoảng một nghìn lần. Nhiệt của MOSFET vì vậy lan trong *mảng đồng* và xuống dưới qua *via*, gần như không đi qua tấm nền. Muốn mát thì thêm diện tích đồng và thêm via, tăng bề dày board không giúp được gì.]
#hinh("b-copper")[Bề rộng đồng theo dòng, tính bằng công thức IPC-2221 quen dùng cho lớp ngoài.]
#rail[Ở mức cắt 8,1 A cần mảng rộng 5,4 mm với đồng 1 oz. Con số này là tính toán và chưa xét hơi nóng từ MOSFET bên cạnh, nên trên board thật cứ đổ mảng rộng nhất có thể. Cũng vì vậy VM, OUT1 và OUT2 không đi bằng "dây" mà bằng mảng.]

#sec(4, "Lớp phủ và lớp mạ")
#rail[Đồng trần gỉ trong vài ngày và khi đó thiếc không bám. Chỗ không hàn được sơn *solder mask* che. Chỗ phải hàn được mạ một lớp bảo vệ, gọi là *surface finish*.]
#bang((78pt, 1.2fr, 1.2fr, 1.1fr), ("Lớp mạ", "Là gì", "Ưu và nhược", "Hợp với board này?"),
  [*HASL*], [Nhúng thiếc rồi thổi phẳng], [Rẻ, dễ hàn. Mặt gồ ghề, ít hợp với chân cách dưới 0,65 mm], [Không, vì U7 cách 0,5 mm],
  [*ENIG*], [3–7 µm niken, phủ vàng rất mỏng], [Phẳng, để lâu được. Đắt hơn], [*Nên chọn*],
  [*OSP*], [Lớp hữu cơ mỏng dưới 1 µm], [Phẳng, rẻ. Dễ xước, khó hàn lại nhiều lần], [Được nếu xưởng hàn ngay])
#rail[Theo Infineon #c("ifx", p: "tr. 15"). Cột cuối là nhận xét cho board này. Màu solder mask chủ yếu là thẩm mỹ; xanh lá thường rẻ và dễ soi đường mạch nhất.]
#anhs(44mm, (1.3fr, 1fr), ("colors.jpg", [Mẫu board nhiều màu solder mask.]), ("alu.jpg", [Board nền nhôm cho đèn LED: tản nhiệt tốt nhưng thường chỉ có một lớp mạch.]))

#muc("Nền nào cho việc gì")
#bang((92pt, 1.3fr, 1.4fr), ("Nền", "Hợp với", "Vì sao không chọn ở đây"),
  [FR-4], [Hầu hết mọi board], [*Đang chọn*],
  [Nhôm], [Đèn LED, nguồn đơn giản], [Thường chỉ một lớp, không có GND liền bên dưới],
  [Giấy phenolic (FR-1)], [Đồ gia dụng rẻ], [Yếu, không mạ được lỗ, kém chịu nhiệt],
  [Polyimide], [Mạch dẻo, máy ảnh, điện thoại], [Đắt, không cần uốn],
  [Laminate cao tần], [Ăng-ten, radar], [Board này chạy 20 kHz đến 400 kHz, không cần])

#pagebreak(weak: true)
#sec(5, "Nên đặt board loại nào")
#bang((104pt, 1fr, 1.6fr), ("Mục", "Đề xuất", "Lý do"),
  [Số lớp], [4], [Cần một lớp GND liền ngay dưới cầu H],
  [Vật liệu], [FR-4, Tg từ 150 °C], [Chịu được vài lần nung và khò],
  [Bề dày], [1,6 mm], [Cứng, vừa các loại giắc cắm],
  [Đồng lớp ngoài], [1 oz; 2 oz nếu không đủ chỗ], [Mảng 5,4 mm ở 8,1 A. 2 oz thì khe hở tối thiểu phải rộng hơn],
  [Lớp mạ], [ENIG], [U7 chân cách 0,5 mm, pad giữa cần phẳng],
  [Lỗ nhỏ nhất], [0,2 mm dưới U7, chỗ khác 0,3 mm], [Hỏi xưởng về phụ phí lỗ 0,2 mm],
  [Khuôn in kem], [Thép 0,12 mm, đặt kèm], [TI gợi ý 0,125 mm cho chân cách 0,5 mm #c("qfn", p: "tr. 10")])
#canhbao(label: "Đối chiếu với board đã vẽ")[Board Rev A theo đúng các dòng về số lớp, bề dày, đồng ngoài 1 oz và cỡ lỗ. Đồng lớp trong phải chọn *1 oz* (bài 04.4). Lớp mạ, Tg và xưởng gia công vẫn là đề xuất, chốt khi đặt hàng ở bài 04.9.]

// ---------------------------------------------------------------- 03.8
#lesson("03.8", "Đặt và hàn linh kiện", "Từ tấm board trống đến board chạy được", th: "p3")
#tt([Lý thuyết và đề xuất sắp xếp. Layout đã vẽ ở phần 04.], [Khuôn in kem, hàn, đo: tất cả chưa làm.])
#sec(1, "Dây chuyền dán linh kiện")
#buoc([*In kem hàn.* Đặt tấm thép đục lỗ lên board, gạt kem qua. Lỗ nào ứng với pad đó.],
  [*Đặt linh kiện.* Máy hút từng con bằng đầu chân không, camera chỉnh góc rồi thả lên kem. Kem dính giữ nó lại.],
  [*Nung.* Cả board đi qua lò, kem chảy thành thiếc rồi đông lại.],
  [*Kiểm tra.* Soi bằng mắt hoặc máy ảnh. QFN phải chụp X-quang mới thấy pad giữa.],
  [*Hàn chân cắm.* Giắc, tụ hóa, đế cầu chì hàn sau cùng.])
#anhs(43mm, (1fr, 1.1fr, 1.25fr), ("paste.jpg", [Kem hàn dưới kính hiển vi: những hạt thiếc nhỏ trộn trong chất trợ hàn.]), ("pnp.jpg", [Bên trong máy gắp đặt, loại bốn đầu hút.]), ("oven.jpg", [Lò nung nhiều vùng nhiệt. Board đi qua trên băng tải.]))
#rail[
  *Vì sao đặt hơi lệch vẫn ổn.* Khi thiếc lỏng, sức căng bề mặt kéo linh kiện về giữa pad. Máy đặt chính xác khoảng ±50 µm. TI cho rằng lệch dưới 50 % pad vẫn tự về #c("qfn", p: "tr. 13")\; Infineon thận trọng hơn, khuyên không quá 20 % #c("ifx", p: "tr. 25"). Nên theo số nhỏ.
]

#sec(2, "Lò nung chạy theo một đường cong")
#hinh("b-reflow")[Đường nhiệt minh họa cho hai loại thiếc. Các giới hạn lấy từ onsemi #c("sold", p: "tr. 50") và TI #c("msl", p: "tr. 4–5").]
#bang((92pt, 1fr, 1fr), ("", "SAC305 (không chì)", "Sn63Pb37 (có chì)"),
  [Thành phần], [96,5 % thiếc, 3 % bạc, 0,5 % đồng], [63 % thiếc, 37 % chì],
  [Chảy ở], [217 °C], [183 °C, chảy và đông ngay tại một điểm],
  [Mối hàn], [Hơi mờ là bình thường], [Sáng bóng],
  [Dùng khi], [Xưởng lắp ráp, hàng bán ra thị trường], [Tự hàn mẫu thử: dễ hơn, ít nóng hơn],
  [Lưu ý], [Nóng hơn, mũi hàn mau mòn], [Chì độc: hút khói, rửa tay, không ăn uống khi hàn])

#sec(3, "Ba lỗi hàn hay gặp")
#anhs(38mm, (1.3fr, 1.2fr, 1fr), ("tomb.jpg", [*Tombstone*: hai điện trở 0603 dựng đứng.]), ("bridge.jpg", [*Cầu thiếc*: thiếc nối hai chân cạnh nhau.]), ("cold.jpg", [*Hàn nguội*: thiếc vón cục, không loang ra.]))
#hinh("b-tomb")[Vì sao linh kiện dựng đứng. Nguyên nhân là hai đầu nóng không đều, chứ không phải do máy đặt.]
#bang((76pt, 1.3fr, 1.5fr), ("Lỗi", "Nguyên nhân", "Cách tránh"),
  [Tombstone], [Một pad nối liền mảng đồng lớn, chảy muộn hơn], [Nan nối mảnh vào mảng, hai pad bằng nhau, không in dư kem],
  [Cầu thiếc], [Kem quá nhiều, pad sát nhau, khuôn lệch], [Giữ dải mask giữa hai pad; chữa bằng dây hút thiếc và trợ hàn],
  [Hàn nguội], [Pad chưa đủ nóng, bề mặt gỉ], [Làm nóng cả pad lẫn chân rồi mới đưa thiếc],
  [Rỗng dưới pad giữa], [Khí kẹt trong một ô kem lớn], [Chia ô kem, như footprint của U7])

#sec(4, "Chỗ đặt ảnh hưởng đến độ bền")
#hinh("b-bend")[Tụ gốm và lực bẻ. Cách đặt theo hướng dẫn của Murata #c("grm", p: "tr. 17").]
#rail[Board này có sáu tụ 1210 và hai tụ 1206, phần lớn nằm trên rail nguồn. Hãy để chúng xa mép cắt, xa lỗ vít và xa giắc J1–J3, nơi tay người vặn vít làm cong board mỗi lần đấu dây.]

#sec(5, "Sắp xếp trên board này")
#hinh("b-place")[Đề xuất đưa ra trước khi vẽ. Số trong vòng cam là thứ tự ưu tiên khi đặt. Cách đặt thật ở bài 04.3.]
#buoc([*Tụ bulk và tụ gốm cạnh cầu H.* Vòng tụ, MOSFET, shunt, GND càng nhỏ thì gai áp càng thấp.],
  [*Bốn MOSFET và R14* thành một cụm. Mỗi MOSFET cần khoảng 1 inch vuông (6,45 cm²) đồng để tản nhiệt.],
  [*U7 sát cầu H*, dây gate ngắn. SP và SN đi thành cặp từ đúng hai đầu R14.],
  [*Mạch hãm gần VM*, J2 ở mép board vì R hãm nằm ngoài và rất nóng.],
  [*Hai mạch buck* gọn trong một góc: tụ vào sát IC, cuộn cảm sát chân SW.],
  [*J4 và phần đo* ở phía đối diện cầu H. Dây analog không chạy dưới OUT1, OUT2.])

#sec(6, "Nếu tự hàn bằng tay")
#grid(columns: (1fr, 46mm), column-gutter: 13pt,
  [#buoc([*U7 và sáu MOSFET trước*, bằng kem hàn với máy khò hoặc bàn nhiệt, khi board còn trống.], [*Kiểm tra chập* giữa các chân U7 rồi mới hàn tiếp.], [*IC SOT-23*, rồi tới R và C nhỏ, rồi cuộn cảm và diode.],
    [*Dựng nguồn phụ và thử* 12 V, 5 V, 3,3 V trước khi có cầu H chạy.], [*Giắc, tụ hóa, đế cầu chì* sau cùng, vì chúng cao và vướng tay.])],
  anhs(40mm, 1fr, ("scope.jpg", [Hàn linh kiện dán dưới kính hiển vi.]), ("wire.jpg", [Dây thiếc có lõi nhựa thông bên trong.])))
#rail[Trợ hàn là thứ người mới hay tiết kiệm nhất, và cũng là thứ cứu mối hàn nhiều nhất. Nó tẩy lớp oxit để thiếc loang ra thay vì vón cục.]

// ---------------------------------------------------------------- 03.9
#lesson("03.9", "Đã làm gì, chưa làm gì", "Bảng trạng thái thật, ngày 01/01/2027", th: "p3")
#let ok = pill("ĐÃ LÀM", fill: rgb("#15803D"))
#let do = pill("MỘT PHẦN", fill: rgb("#B45309"))
#let no = pill("CHƯA LÀM", fill: rgb("#B91C1C"))
#bang((1.1fr, 66pt, 1.9fr), ("Việc", "Trạng thái", "Chi tiết"),
  [Danh sách linh kiện], ok, [57 dòng, khớp 88 linh kiện trên schematic],
  [Mã đặt hàng], do, [54 dòng có mã. Còn F1, R14, R hãm],
  [Tra tồn kho và giá], ok, [LCSC và bốn shop trong nước, ngày 01/01/2027. Số này đổi mỗi ngày],
  [Mã thay thế], do, [U4, U8, D2 chưa đối chiếu datasheet. Mã thay của U7 đang hết hàng trên TI.com],
  [Gán footprint], ok, [Đủ 88 linh kiện, ba loại vẽ riêng theo TI],
  [Kiểm tra footprint với linh kiện thật], no, [Chưa có linh kiện trên tay],
  [Đo lỗ giắc KF128, đế cầu chì], no, [Cần thước kẹp và hàng thật],
  [Gộp bớt giá trị điện trở], no, [Việc nên làm, không bắt buộc],
  [Đặt mua], no, [Nên đặt U5 trước, LCSC còn 129 con],
  [Chốt loại PCB], do, [4 lớp, 1,6 mm, 1 oz đã chốt. Lớp mạ và xưởng chưa chốt],
  [Layout PCB], ok, [Rev A, xem phần 04],
  [Hàn và đo], no, [Chưa có board])
#sec(1, "Ba việc chặn đường")
#buoc([*Đo điện trở hai dây motor.* Khoảng 1 Ω là cuộn 25 V; khoảng 10 Ω là cuộn 75 V. Có số này mới chọn được F1, R14 và R hãm. Hai mốc này suy từ catalog đọc gián tiếp.],
  [*Mua mẫu giắc và linh kiện khó trước*: U1, U5, U6, U7, MOSFET, một giắc KF128. Ướm lên bản in 1:1.],
  [*Sửa ba việc đỏ* ở bài 04.8, rồi mới đặt board.])
#nho(label: "Nếu chỉ nhớ năm điều của phần 03")[
+ Chọn linh kiện theo thứ tự: điện, vật liệu, vỏ, nguồn hàng, rồi mới tới giá.
+ Mã mới "mạnh hơn" vẫn có thể làm hỏng linh kiện bên cạnh.
+ Tụ gốm ghi 10 µF chưa chắc là 10 µF khi có điện áp.
+ Nhiệt đi bằng đồng và via, không đi bằng FR-4.
+ Footprint sai là lỗi đắt nhất, và là lỗi dễ tránh nhất: in ra giấy rồi ướm thử.]

// =====================================================================  PHẦN 04
#part("04", "Vẽ PCB", "Từ 88 ký hiệu trên giấy đến một tấm board 100 × 70 mm", "p4", (
  ("04.1", "Từ schematic sang board", "Tám bước, và board này bằng số"),
  ("04.2", "Bốn lớp và bộ luật", "Mỗi lớp làm gì, nhóm dây, khe hở, so với khả năng của xưởng"),
  ("04.3", "Đặt linh kiện", "Mười một khối, ai được đứng gần ai"),
  ("04.4", "Đường công suất", "24 V đi đâu, rơi bao nhiêu, chỗ nào đồng nóng nhất"),
  ("04.5", "Gate driver và đo dòng", "Dây gate, tụ quanh U7, hai net tie ở R14"),
  ("04.6", "Buck, GND và tín hiệu", "Vòng nóng, mặt GND liền, chỗ dây vượt khe"),
  ("04.7", "Nhiệt", "Mỗi MOSFET có bao nhiêu đồng, nóng tới đâu"),
  ("04.8", "Kiểm tra", "DRC nói gì, không nói gì, mười điểm cần nhớ"),
  ("04.9", "File gia công và đặt board", "14 file trong gói Gerber, chọn gì trên trang đặt hàng"),
  ("04.10", "Đã làm gì, chưa làm gì", "Bảng trạng thái thật của phần 04")))

// ---------------------------------------------------------------- 04.1
#lesson("04.1", "Từ schematic sang board", "Schematic nói nối với ai. PCB nói nối bằng đường nào", th: "p4", brk: false)
#tt([Board Rev A vẽ xong: 4 lớp, 100 × 70 mm, DRC 0 lỗi.], [Chưa đặt gia công, chưa hàn, chưa đo.])
#hinh3d("iso.jpg")[Board Rev A, KiCad dựng từ file PCB của dự án. Ảnh dựng, chưa phải board thật.]
#sec(1, "Vì sao phải vẽ thêm lần nữa")
#rail[
  Schematic coi mọi dây là lý tưởng: không điện trở, không điện cảm, không nóng. Trên board thật, dây nào cũng có cả ba thứ đó. Phần 04 là chỗ hai thế giới gặp nhau.

  Vì vậy vẽ PCB không phải là nối cho hết dây. Nó là chọn xem dòng lớn đi đường nào, dòng về đi đường nào, và linh kiện nào phải đứng cạnh nhau.
]
#hinh("p-flow")[Tám bước đã đi qua để có board Rev A. Xanh dương là chuẩn bị, cam là vẽ, xanh lá là soát và xuất.]
#sec(2, "Board này bằng số")
#bang((1fr, auto, 1.5fr), ("Mục", "Giá trị", "Ghi chú"),
  [Kích thước, bề dày], [100 × 70 × 1,6 mm], [Bốn lỗ M3 ở góc, tâm cách mép 4 mm],
  [Linh kiện trên board], [88 con], [Khớp BOM. Thêm 7 điểm đo, 2 net tie, 4 lỗ vít; tất cả nằm ở mặt trên],
  [Chân hàn], [332 pad dán, 44 lỗ cắm], [Linh kiện chiếm 31 % mặt trên],
  [Đoạn dây, via], [481 và 456], [332 via là GND, 75 via là VM],
  [Dây và khe nhỏ nhất], [0,2 mm], [Chỉ ở quanh U7],
  [Lỗ nhỏ nhất], [0,2 mm], [Năm via dẫn nhiệt dưới U7; các via khác 0,3 và 0,4 mm])
#rail[Số liệu đọc thẳng từ file `.kicad_pcb` bằng script của dự án. Các phím dùng nhiều nhất khi vẽ board này: F8 đưa linh kiện sang, X đi dây, V đặt via, B đổ lại mảng đồng, Alt+3 xem 3D #c("kipcb").]
#hinh3d("top.jpg", width: 80%)[Mặt trên. Nhãn in ở mọi giắc đã được đối chiếu với tên net: cả năm giắc đều khớp.]

// ---------------------------------------------------------------- 04.2
#lesson("04.2", "Bốn lớp và bộ luật", "Chia việc cho từng lớp trước, rồi mới đi dây", th: "p4")
#tt([Bốn lớp, bốn nhóm dây, luật khe hở đã khai trong KiCad.], [Xưởng chưa chọn. Độ dày đồng lớp trong còn phải sửa cho khớp.])
#sec(1, "Mỗi lớp một việc")
#hinh("p-stack")[Bốn lớp của board, số đo lấy từ Board Setup trong file PCB.]
#rail[
  Lớp 2 là *GND liền*: không một sợi dây nào được chạy trên đó. Mọi dây ở lớp 1 đều có GND nằm ngay dưới 0,2 mm, nên dòng về luôn có đường ngắn nhất.

  Lớp 3 chở nguồn. VM chiếm nửa phải vì cầu H và mạch hãm nằm ở đó. 5 V và 3,3 V chia nhau góc dưới bên trái, nơi có encoder và header MCU.
]
#hinh("p-layers")[Bốn lớp đồng thật của board, tô màu theo net. Hình lớn từng lớp ở phụ lục G đến J.]
#canhbao(label: "Lệch giữa file và yêu cầu")[File KiCad khai đồng lớp trong là 17,5 µm (0,5 oz). Phần tính dòng lại cần 1 oz. Sửa Board Setup cho khớp, và *tự tay chọn 1 oz* ở mục inner copper khi đặt board.]

#sec(2, "Nhóm dây")
#rail[Thay vì nhớ từng dây phải rộng bao nhiêu, ta xếp chúng vào *net class*. KiCad lấy đúng bề rộng của nhóm mỗi khi bấm X, và DRC dùng cùng bộ số đó để soát.]
#bang((62pt, auto, auto, 1.6fr), ("Nhóm", "Dây", "Via / lỗ", "Dùng cho"),
  [Default], [0,2 mm], [0,6 / 0,3 mm], [Mọi tín hiệu. Thực tế đi 0,25 mm khi đủ chỗ],
  [Gate], [0,4 mm], [0,6 / 0,3 mm], [GH1, GL1, GH2, GL2],
  [Rail], [0,5 mm], [0,6 / 0,3 mm], [12 V, 5 V, 3,3 V và hai nút SW],
  [Power], [1,0 mm], [0,8 / 0,4 mm], [VM, ngõ vào, OUT1, OUT2, LS_SRC, nút hãm])
#hinh("p-widths")[Mỗi bề rộng chở được bao nhiêu dòng. Ô cuối cho thấy vì sao VM và OUT phải là mảng đồng.]
#hieusau[1,0 mm của nhóm Power chỉ chịu 2,4 A, chưa bằng một phần ba mức cắt 8,1 A. Con số đó là mức *tối thiểu* để dây không mảnh hơn. Dòng lớn thật sự đi trong các *zone*, tức mảng đồng đổ kín một vùng.]

#sec(3, "Luật của board so với khả năng của xưởng")
#bang((1.2fr, auto, auto, 1.4fr), ("Luật", "Trong KiCad", "Xưởng làm được", "Nhận xét"),
  [Khe giữa hai đồng], [0,2 mm], [khoảng 0,09 mm], [Dư hơn hai lần, giá vẫn ở mức thường],
  [Đồng cách mép board], [0,5 mm], [0,2 đến 0,3 mm], [Dư],
  [Lỗ nhỏ nhất], [0,2 mm], [0,15 đến 0,3 mm], [Tùy xưởng, có nơi tính thêm tiền],
  [Vành đồng quanh lỗ], [0,1 mm], [chưa tra], [Via thật có vành 0,15 đến 0,2 mm])
#rail[Cột thứ ba là năng lực công bố cho board bốn lớp 1 oz #c("jlc"), mới đọc gián tiếp. Hỏi lại đúng xưởng sẽ đặt.]

// ---------------------------------------------------------------- 04.3
#lesson("04.3", "Đặt linh kiện", "Đặt đúng chỗ thì dây tự ngắn", th: "p4")
#tt([101 footprint đã đặt, chia 11 khối, khoảng cách đã đo lại.], [Chưa in 1:1 để ướm linh kiện thật.])
#sec(1, "Ai đứng cạnh ai")
#hinh("p-place")[Mười một khối trên board. Mũi tên đỏ là đường 24 V, nét đứt là đường về.]
#rail[
  Dòng lớn đi theo một hình chữ U ở nửa trên: vào ở J1 bên trái, qua cầu chì, diode lý tưởng, hai tụ bulk, tới cầu H rồi ra J3 bên phải. Nửa dưới dành cho tín hiệu nhỏ. Hai thế giới đó chỉ gặp nhau ở U7.

  So với đề xuất ở bài 03.8, board thật đi đúng thứ tự ưu tiên: tụ cạnh cầu H, bốn MOSFET cùng R14 thành một cột, U7 sát bên, mạch buck gom hai góc, J4 ở phía đối diện cầu H.
]
#pagebreak(weak: true)
#sec(2, "Khoảng cách quan trọng, đo trên file")
#bang((1.35fr, auto, 1.6fr, auto), ("Cặp", "Đo được", "Vì sao phải gần", "Nhận xét"),
  [Tụ 100 nF C20 tới chân VM của U7], [2,0 mm], [TI yêu cầu đặt ngay cạnh chân VM #c("drv", p: "tr. 33")], [Đạt],
  [Tụ bơm C22, C23 tới U7], [1,3 đến 3,1 mm], [Bơm điện tích ở tần số cao], [Đạt],
  [Tụ vào hai mạch buck], [2,7 mm], [Giữ vòng nóng nhỏ #c("lmr", p: "tr. 23")], [Đạt],
  [C3 tới drain Q2], [5,4 mm], [Dập gai khi Q2 đóng cắt], [Đạt],
  [C21 tới drain Q5], [8,5 mm], [Dập gai khi Q5 đóng cắt], [Hơi xa],
  [C21 tới chân VM của U7], [10,1 mm], [TI muốn có thêm tụ từ 10 µF trên VM #c("drv", p: "tr. 33")], [Hơi xa],
  [C4 tới Q1], [9,6 mm], [TI khuyên *tránh xa* MOSFET vì nóng #c("lm747", p: "tr. 23")], [Đạt])
#rail[Đo từ tâm pad đến tâm pad. Hai dòng "hơi xa" vẫn chạy được, vì đường VM giữa chúng là một mảng rộng chứ không phải dây. Bản sau có thể dời C21 xuống gần Q5 và U7 hơn.]
#nho[Thứ tự đặt tốt: giắc và lỗ vít trước vì chúng bị ràng buộc bởi vỏ hộp, rồi đường dòng lớn, rồi IC, cuối cùng là R và C nhỏ bám theo chân IC.]

// ---------------------------------------------------------------- 04.4
#lesson("04.4", "Đường công suất", "Đi theo 8,1 A từ J1 ra motor rồi quay về", th: "p4")
#tt([Đã tính phân bố dòng trên đúng hình đồng của board.], [Chưa đo sụt áp, chưa chụp nhiệt. Mọi con số trong bài là tính toán.])
#sec(1, "Một vòng dòng khép kín")
#hinh("p-path")[Quay thuận. Nét liền chạy trên L1, nét đứt đen là VM qua L3, nét đứt xám là GND qua L2.]
#chu([J1 nhận 24 V.], [F1 đứt khi chập mạch.], [Q1 chặn cắm ngược cực.], [C1, C2 giữ VM phẳng.], [Q2 băm xung, cấp dòng ra OUT1.], [J3 chân OUT1 ra motor.], [J3 chân OUT2 nhận dòng về.], [Q6 mở suốt khi quay thuận.], [R14 đo dòng.], [GND về J1 trong mặt phẳng L2.])
#rail[
  Q2 nằm cuối cột MOSFET, xa cụm tụ bulk nhất. VM không thể tới đó bằng L1 vì OUT1, OUT2 chắn ngang. Board giải bằng cách cho VM *lặn xuống L3* qua 36 via ở hai cụm cạnh Q1 và Q5, rồi *trồi lên* qua 24 via cạnh Q2.
]

#sec(2, "Chỗ nào đồng làm việc nặng nhất")
#rail[Dòng điện không chia đều trong mảng đồng. Nó chen nhau ở chỗ thắt và ở chân linh kiện. Hình dưới giải lưới điện trở trên đúng hình đồng của board, rồi so từng chỗ với mức mà IPC-2221 cho là nóng thêm 10 °C.]
#hinh("p-heat")[Dòng chen nhau ở đâu. 100 % nghĩa là nóng thêm khoảng 10 °C nếu cả dải đồng dài chịu như vậy.]
#bang((1.5fr, auto, auto, auto, auto), ("Đoạn, ở 8,1 A", "Điện trở", "Sụt áp", "Nhiệt", "Chỗ căng nhất"),
  [J1 tới F1], [0,51 mΩ], [4,1 mV], [33 mW], [94 %],
  [F1 tới Q1], [0,68 mΩ], [5,5 mV], [44 mW], [114 %],
  [VM, Q1 tới Q2 (qua L3)], [1,32 mΩ], [10,7 mV], [87 mW], [94 %],
  [Q2 tới J3 (OUT1)], [0,68 mΩ], [5,5 mV], [44 mW], [*143 %*],
  [J3 tới Q6 (OUT2)], [0,37 mΩ], [3,0 mV], [24 mW], [88 %],
  [Q6 tới R14], [0,38 mΩ], [3,1 mV], [25 mW], [*183 %*],
  [R14 về J1 (GND)], [0,56 mΩ], [4,5 mV], [37 mW], [72 %],
  [*Cả vòng*], [*4,5 mΩ*], [*36 mV*], [*0,3 W*], [])
#rail[
  Đồng trong tính theo 1 oz, đồng ở 20 °C. Cả vòng chỉ ăn 36 mV trong 24 V, tức 0,15 %. Để so sánh, riêng R14 đã là 20 mΩ. Đồng của board vì vậy không phải chỗ tốn điện; câu hỏi chỉ là vài điểm *nóng cục bộ*.
]
#pagebreak(weak: true)
#bang((1.5fr, auto, auto, 1.6fr), ("Nếu đồng lớp trong là", "0,5 oz", "1 oz", "Nghĩa là"),
  [VM từ Q1 tới Q2, chỗ căng nhất], [151 %], [94 %], [0,5 oz thì L3 vượt mức 10 °C],
  [VM từ Q1 tới Q5, chỗ căng nhất], [113 %], [76 %], [Như trên],
  [GND từ R14 về J1, chỗ căng nhất], [123 %], [72 %], [Như trên])
#canhbao(label: "Điều kiện của các con số này")[Muốn có cột 1 oz thì phải *đặt* 1 oz. Nếu quên chọn, board về với 0,5 oz vẫn chạy ở 3,9 A, nhưng không còn dư ở 8,1 A.]

#sec(3, "Cái cổ 2,6 mm giữa Q6 và R14")
#hinh("p-neck")[Phóng to cụm Q4, Q6, R14. Dấu chấm than là điểm nóng nhất của toàn bộ đồng trên board.]
#hieusau(label: "183 % có phải là hỏng không")[Không hẳn. Công thức IPC-2221 dành cho một dải đồng *dài và đều*. Ở đó 183 % ứng với nóng thêm khoảng 27 °C. Cổ này chỉ dài vài mm, hai đầu là mảng rộng kéo nhiệt đi, nên thực tế sẽ thấp hơn. Nhưng nó nằm ngay cạnh hai MOSFET đang nóng, vì vậy vẫn là chỗ đầu tiên cần chụp nhiệt. Bảng tính trước đó trong `docs/design.md` cho 161 %, và ở các chỗ khác hai lần tính lệch nhau tới khoảng một phần tư. Hãy đọc chúng như ước lượng, không phải số đo.]

#sec(4, "Via cũng là dây dẫn")
#bang((1.5fr, auto, auto, 1.5fr), ("Nhóm via", "Via nóng nhất", "TI cho phép", "Nhận xét"),
  [VM xuống và lên L3, lỗ 0,4 mm], [0,9 A], [1,1 A], [Đạt],
  [GND quanh R14, lỗ 0,3 mm], [khoảng 1,2 A], [0,84 A], [*Vượt ở 8,1 A*. Ở 3,9 A còn khoảng 0,6 A, đạt])
#rail[Cột "TI cho phép" lấy từ bảng cho mức nóng thêm 10 °C #c("lay", p: "tr. 12"). Các via không chia đều dòng: hàng gần pad của R14 gánh nhiều nhất. Bản sau nên thêm một hàng via sát mép pad GND của R14.]

// ---------------------------------------------------------------- 04.5
#lesson("04.5", "Gate driver và đo dòng", "Phần khó nhất của board nằm trong một ô 30 × 30 mm", th: "p4")
#tt([Bốn dây gate, sáu tụ quanh U7 và cặp dây đo đã đi xong.], [Chưa đo sóng gate. Chưa có chỗ hàn điện trở gate.])
#sec(1, "Tụ sát chân U7")
#hinh("p-u7")[Quanh U7. Màu pad: đỏ VM, cam bơm điện tích, tím OUT1, xanh dương OUT2, xanh lá đo dòng.]
#rail[Tụ gốm là bình nước nhỏ đặt cạnh người khát. Ở xa thì nước vẫn tới, nhưng trễ vài nano giây, và trong vài nano giây đó điện áp đã tụt. Vì vậy tụ *nhỏ nhất* phải nằm *gần nhất* #c("lay", p: "tr. 19–20").]

#sec(2, "Bốn dây gate")
#hinh("p-gate")[Đường đi thật của dây gate (đậm) và dây SH (nhạt). Vòng tròn đen là pad gate.]
#rail[
  Mỗi lần mở MOSFET, U7 bơm 25 mA vào gate trong khoảng 1,6 µs (bài 02.4). Dây gate càng dài thì điện cảm càng lớn, gate càng dễ rung. Dây dài nhất trên board là GH2, 25 mm; dòng gate đã chọn mức êm nên rủi ro rung không cao.

  Gate của Q5 và Q6 bị các mảng VM, OUT và LS_SRC vây kín trên L1. Lối ra duy nhất là chui xuống L4. Cái giá là hai via mỗi dây, và mặt phẳng nằm trên chúng là VM ở L3 chứ không phải GND.
]
#doi("Đúng theo TI", [GH đi cặp với SH. Góc bẻ 45°. Dây rộng 0,4 mm, chỉ thu về 0,25 mm ở sát chân U7. U7 ngay cạnh cầu H.],
  "Lệch so với TI", [TI khuyên bắt đầu từ 0,5 mm #c("lay", p: "tr. 16"), board dùng 0,4 mm. Chưa chừa chỗ cho điện trở gate 0 Ω và snubber như gợi ý ở bài 02.5.])
#rail[
  Lệch 0,1 mm không làm mạch hỏng. Thiếu chỗ hàn điện trở gate thì đáng tiếc hơn: nếu sóng gate rung, cách chỉnh duy nhất còn lại là đổi R nối chân IDRIVE của U7, và nó chỉnh cả bốn MOSFET cùng lúc.
]

#sec(3, "Đo dòng đúng chỗ: hai net tie")
#hinh("p-kelvin")[Dòng motor (cam) và dây đo SP, SN (xanh) chỉ gặp nhau tại hai đầu R14.]
#rail[
  Đây là *Kelvin sensing* ở bài 02.5, nay thành hình trên đồng thật. *Net tie* là một footprint đặc biệt gồm hai pad nối liền nhau. Nó cho phép hai net chạm nhau tại đúng một điểm mà DRC không báo chập.
]
#bang((1fr, auto, auto, 1.5fr), ("Dây đo", "Dài", "Rộng", "Ghi chú"),
  [SP], [15,3 mm], [0,2 mm], [Lấy từ mép trong của pad nóng R14],
  [SN], [8,0 mm], [0,2 mm], [Lấy từ mép trên của pad GND R14],
  [ISENSE_SO về J4], [37 mm], [0,25 mm], [Ngõ ra đã khuếch đại 20 lần nên đỡ sợ nhiễu])

// ---------------------------------------------------------------- 04.6
#lesson("04.6", "Buck, GND và tín hiệu", "Ba chuyện nhỏ quyết định board có nhiễu hay không", th: "p4")
#tt([Hai mạch buck, mặt GND và toàn bộ tín hiệu đã đi xong.], [Chưa đo gợn áp ở 12 V, 5 V, 3,3 V.])
#sec(1, "Vòng nóng của mạch buck")
#hinh("p-buck")[Buck 5 V quanh U3, trên L1. Buck 12 V quanh U2 có cùng cách xếp.]
#rail[TI xếp theo thứ tự: tụ vào sát VIN và GND trước, rồi tới nút SW ngắn, rồi dây FB ngắn #c("lmr", p: "tr. 23"). Cả hai mạch buck trên board theo đúng thứ tự đó. Mặt GND ở L2 nằm ngay dưới vòng nóng, làm từ trường của nó tự triệt tiêu bớt.]

#sec(2, "Dòng về chọn đường nào")
#hinh("p-ground")[Trái: dây tín hiệu L1 trên nền GND L2. Phải: dây L4 dưới các mảng nguồn của L3.]
#rail[
  Dòng một chiều về bằng đường ít *điện trở* nhất, tức là tỏa rộng. Dòng đổi nhanh về bằng đường ít *điện cảm* nhất, tức là bám ngay dưới dây đi. Nếu mặt phẳng bên dưới bị cắt, dòng về phải đi vòng, và cái vòng đó phát nhiễu.

  Trên L1 điều này không xảy ra, vì L2 liền. Trên L4 có năm dây vượt khe giữa VM và 3,3 V của L3: 12 V, VREF, ISENSE_SO, nFAULT, SNSOUT. Chúng đều là tín hiệu chậm và có GND của L4 chạy song song, nên rủi ro thấp. PWM, DIR và encoder kênh A đi hoàn toàn trên L1.
]
#sec(3, "Giắc và nhãn in")
#bang((40pt, 1.5fr, 1fr, 1.3fr), ("Giắc", "Chân theo nhãn in", "Hướng", "Lưu ý khi đấu"),
  [J1], [+24V IN, GND], [Cửa dây ở mép trái], [Cắm ngược thì Q1 chặn],
  [J3], [OUT2, OUT1], [Mép phải], [Đảo hai dây thì motor quay ngược],
  [J2], [SW, VM], [Mép phải], [Chỉ nối R hãm. *Không nối motor vào đây*],
  [J5], [5V, GND, A, B, NC], [Mép dưới], [Dò từng dây encoder trước khi cắm],
  [J4], [2 × 10 chân, nhãn cạnh từng chân], [Mép dưới], [Chân 1 ở góc dưới bên trái])
#canhbao[J2 và J3 cùng loại giắc, cùng cỡ, tâm cách nhau 22 mm. Cắm nhầm motor vào J2 thì motor nằm thẳng trên VM mỗi khi Q3 mở. Nên dán nhãn hai màu hoặc dùng giắc khác màu.]

// ---------------------------------------------------------------- 04.7
#lesson("04.7", "Nhiệt", "Board đủ rộng cho dòng, nhưng chưa chắc đủ rộng cho nhiệt", th: "p4")
#tt([Đã đo diện tích đồng của từng MOSFET và ước nhiệt độ.], [Chưa đo nhiệt. Đây là rủi ro lớn nhất còn lại của board.])
#hinh("p-thermal", width: 94%)[Diện tích đồng đo từ file. Nhiệt độ tính từ hai mốc trong datasheet CSD18540Q5B.]
#sec(1, "Đọc hai mốc của datasheet")
#rail[
  TI cho hai con số tối đa của R#sub[θJA]: *50 °C/W* khi có 1 in² đồng 2 oz, và *125 °C/W* khi chỉ có pad tối thiểu #c("csd18", p: "tr. 3"). Board có 92 đến 149 mm² đồng 1 oz cho Q2, Q4, Q6, cộng mặt GND bên dưới. Con số thật nằm giữa hai mốc, và chưa ai biết ở đâu cho tới khi đo.
]
#bang((1fr, auto, auto, auto), ("MOSFET nóng nhất (Q2)", "Công suất", "Nếu 50 °C/W", "Nếu 125 °C/W"),
  [3,9 A, dòng định mức], [0,55 W], [58 °C], [99 °C],
  [8,1 A, mức cắt, chạy lâu], [1,21 W], [90 °C], [*181 °C, vượt 175 °C*])
#rail[Tính ở không khí 30 °C. Dòng đầu an toàn ở cả hai đầu. Dòng sau thì không chắc, nên *đừng giữ quá 3,9 A lâu trước khi đo nhiệt*. Vọt lên 8,1 A trong lúc khởi động thì được, vì khối đồng cần thời gian mới nóng lên.]
#sec(2, "Ba đường thoát nhiệt trên board")
- *Lan ngang trong L1.* Q5 và Q1 có lợi nhất vì tab nối vào bus VM 493 mm². Q2 thiệt nhất: mảng VM riêng của nó chỉ 92 mm².
- *Xuống L3 qua via VM.* Quanh Q2 có một hàng via nối mảng riêng đó với 2434 mm² đồng VM ở L3. Đây là lối thoát chính của Q2.
- *Xuyên prepreg 0,2 mm* xuống GND, ước khoảng 5 °C/W cho mảng 140 mm². Q4 và Q6 dựa vào đường này vì tab của chúng là OUT.
#rail[Bản sau có thể đục via dưới tab Q4, Q6 xuống một mảng OUT trên L4 để đón nhiệt. Đổi lại, nút OUT to hơn sẽ phát nhiễu nhiều hơn. Đây là đánh đổi thường gặp nhất khi vẽ cầu H.]

// ---------------------------------------------------------------- 04.8
#lesson("04.8", "Kiểm tra", "Máy soát được hình học. Người phải soát ý nghĩa", th: "p4")
#tt([DRC, ERC, khớp schematic, khớp Gerber, khớp BOM.], [Chưa ướm linh kiện thật, chưa có người thứ hai soát.])
#sec(1, "Kết quả chạy máy")
#bang((1.3fr, auto, 1.7fr), ("Phép kiểm", "Kết quả", "Nghĩa là"),
  [DRC, đổ lại mọi mảng đồng trước khi chạy], [*0 lỗi*], [Không chỗ nào sát hơn luật, không chập],
  [Dây chưa nối], [*0*], [Mọi net đã nối đủ],
  [Khớp với schematic (parity)], [*0 lệch*], [Board không thiếu, không thừa linh kiện],
  [ERC của schematic], [0 lỗi, 6 cảnh báo], [Sáu symbol Q1–Q6 khác bản trong thư viện, không ảnh hưởng nối dây],
  [Gerber xuất lại rồi so từng file], [Khớp], [Đồng, mask, kem, viền, lỗ khoan đúng với file PCB. Chữ in chỉ khác do tùy chọn cắt theo mask],
  [File vị trí và BOM], [88 / 88], [Mã linh kiện và tọa độ khớp board])
#rail[Chạy lại ngày 01/01/2027 bằng KiCad 10.0.9, trên commit `582a0f6`.]

#sec(2, "Điều máy không thấy")
#hinh("p-review")[Mười điểm rút ra khi soát tay. Đỏ: xử lý trước khi đặt. Cam: chạy được nhưng phải đo. Xanh: để bản sau.]
#pagebreak(weak: true)
#bang((32pt, 1.1fr, 1.9fr), ("", "Việc", "Làm cụ thể"),
  [1], [Khai lại đồng lớp trong], [Board Setup, Physical Stackup: đổi In1.Cu và In2.Cu thành 0,035 mm. Chạy lại DRC, xuất lại Gerber],
  [2], [Nới đồng quanh H2, H3], [Trên L3, mảng VM và 5 V chỉ cách thành lỗ 0,25 mm. Vẽ vùng cấm đồng rộng hơn lỗ 1 mm],
  [3], [Ướm giắc và đế cầu chì], [Đo chân KF128 so với lỗ 1,3 mm. Xem datasheet Keystone 3568 để chốt 20 A hay 30 A],
  [4], [Cổ Q6 sang R14], [Chụp nhiệt ở 3,9 A, rồi tăng dần. Bản sau nới mảng LS_SRC và thêm via GND cạnh R14],
  [5, 6], [Dây gate], [Đo V#sub[GS] của Q5, Q6 bằng que đo ngắn. Rung quá 20 V là phải dừng],
  [7], [Đồng quanh MOSFET], [Gắn cặp nhiệt lên Q2, đọc sau mười phút ở 3,9 A],
  [8], [C21 ở xa], [Đo gợn VM ngay tại chân U7 khi PWM chạy],
  [9, 10], [Chỗ hàn phụ], [Thêm footprint R gate 0 Ω, RC snubber ở OUT1, OUT2 và ba fiducial])
#canhbao(label: "Ba việc đỏ")[Chỉ ba việc đầu cần xong *trước khi* bấm đặt board. Việc 1 và 2 sửa trong KiCad mất vài phút. Việc 3 cần linh kiện thật và một cây thước kẹp.]

#sec(3, "Danh sách tự soát cho board sau")
#soat([Đổ lại mảng đồng (phím B) rồi mới chạy DRC], [Bật mục so với schematic trong cửa sổ DRC], [Mở 3D, xoay một vòng, nhìn hướng giắc], [Mở Gerber bằng trình xem riêng, không phải PCB Editor], [Lần theo dòng lớn bằng ngón tay từ nguồn tới tải rồi về], [Chân 1 của mọi IC và cực của mọi tụ, diode], [Nhãn in ở giắc khớp tên net], [In 1:1, đặt linh kiện thật lên giấy])

// ---------------------------------------------------------------- 04.9
#lesson("04.9", "File gia công và đặt board", "Xưởng không mở KiCad. Xưởng đọc Gerber", th: "p4")
#tt([Đã xuất gói Gerber, file khoan và file vị trí.], [*Chưa gửi xưởng, chưa đặt hàng.* Gói hiện tại cần xuất lại sau khi sửa việc 1 và 2.])
#sec(1, "Trong gói có gì")
#hinh("p-fab")[14 file trong `01_DC_Motor_Controller_revA_gerber.zip`.]
#rail[*Gerber* là bản in từng lớp: mỗi file một lớp, chỉ gồm hình và tọa độ. *File khoan* ghi vị trí và cỡ từng lỗ, tách riêng lỗ mạ đồng (PTH) và lỗ trơn (NPTH). Xưởng không biết gì về schematic, nên lỗi nào có trong Gerber thì sẽ có trên board.]

#sec(2, "Chọn gì trên trang đặt hàng")
#bang((1fr, auto, 1.7fr), ("Mục", "Chọn", "Lý do"),
  [Số lớp, kích thước], [4 lớp, 100 × 70 mm], [Theo file],
  [Vật liệu, bề dày], [FR-4 Tg từ 150 °C, 1,6 mm], [Chịu được vài lần khò (bài 03.7)],
  [Đồng lớp ngoài], [1 oz], [Các phép tính ở bài 04.4 dựa trên số này],
  [*Đồng lớp trong*], [*1 oz*], [*Dễ sót nhất.* Nhiều nơi để sẵn 0,5 oz],
  [Lớp mạ], [ENIG], [U7 chân cách 0,5 mm cần mặt phẳng. File mô tả đang để trống mục này],
  [Dây, khe nhỏ nhất], [0,2 / 0,2 mm], [Theo file],
  [Lỗ nhỏ nhất], [0,2 mm], [Hỏi phụ phí. Nếu đắt, đổi năm via dưới U7 sang 0,3 mm],
  [Khuôn in kem], [Đặt kèm, thép 0,12 mm], [U7 và sáu MOSFET có pad nằm dưới thân])
#sec(3, "Trước khi bấm đặt")
#buoc([*Sửa ba việc đỏ* ở bài 04.8, chạy lại DRC.], [*Xuất lại* Gerber, khoan và file vị trí. Không dùng gói cũ.], [*Mở gói bằng trình xem Gerber*, đếm đủ bốn lớp đồng và nhìn đúng thứ tự lớp.],
  [*Đo R motor* để chốt F1, R14. Hai con này không đổi hình board, nhưng đổi BOM.], [*Đặt số lượng nhỏ.* Rev A là bản để học và đo, gần như chắc chắn sẽ có Rev B.])

// ---------------------------------------------------------------- 04.10
#v(10pt)
#lesson("04.10", "Đã làm gì, chưa làm gì", "Bảng trạng thái thật, ngày 01/01/2027", th: "p4", brk: false)
#bang((1.1fr, 66pt, 1.9fr), iy: 3.9pt, ("Việc", "Trạng thái", "Chi tiết"),
  [Viền board, đặt linh kiện], ok, [100 × 70 mm, bốn lỗ M3, 88 linh kiện ở mặt trên],
  [Đi dây, đổ đồng], ok, [0 dây chưa nối],
  [DRC, khớp schematic], ok, [0 lỗi, 0 lệch],
  [Tính dòng trên hình đồng thật], ok, [Một chiều, ở 20 °C, chưa kể nhiệt],
  [Khai báo lớp đồng], do, [File ghi 0,5 oz cho lớp trong, cần 1 oz],
  [File gia công], do, [Đã xuất và khớp file PCB. Cần xuất lại sau khi sửa],
  [In 1:1, ướm linh kiện], no, [Chưa có linh kiện trên tay],
  [Mô phỏng nhiệt, mô phỏng gate], no, [Nên có trước khi chạy quá 3,9 A],
  [Chọn xưởng, đặt board], no, [Chờ xong ba việc đỏ ở bài 04.8],
  [Hàn, đo, chạy motor], no, [Chưa có board])
#sec(1, "Khi board về: đo theo thứ tự này")
#buoc([*Chưa hàn gì:* đo điện trở VM với GND, 12 V, 5 V, 3,3 V với GND. Không chỗ nào được chập.], [*Hàn phần nguồn phụ*, cấp 24 V qua nguồn có giới hạn 0,2 A. Đọc 12 V, 5 V, 3,3 V ở TP2, TP3, TP4.],
  [*Hàn U7 và cầu H*, chưa nối motor. Xem sóng gate và OUT1, OUT2 với duty 10 %.], [*Nối motor*, giới hạn dòng 1 A, rồi tăng dần. So ISENSE_SO với ampe kìm.], [*Chạy 3,9 A mười phút*, chụp nhiệt Q2, Q6, R14 và cổ LS_SRC.])
#nho(label: "Nếu chỉ nhớ năm điều của phần 04")[
+ Đặt linh kiện quyết định phần lớn chất lượng board. Đi dây chỉ là hệ quả.
+ Mỗi dòng đi đều có dòng về. Giữ một mặt GND liền để nó tự tìm đường ngắn nhất.
+ Dòng lớn cần *mảng* và nhiều via, và luôn chen ở chỗ thắt.
+ Dây đo bắt đầu từ đúng pad của shunt, không từ mảng đồng gần đó.
+ DRC 0 lỗi nghĩa là *làm được*, chưa nghĩa là *chạy tốt*.]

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
#nguon("dec", "Current Recirculation and Decay Modes", "Texas Instruments", "SLVA321A, 04/2021", ti("pdf/slva321"))
#nguon("foc", "InstaSPIN-FOC and InstaSPIN-MOTION User's Guide, chương 11: Tuning Regulators", "Texas Instruments", "SPRUHJ1I, 10/2021", ti("pdf/spruhj1"))
#nguon("lay", "Best Practices for Board Layout of Motor Drivers", "Texas Instruments", "SLVA959B, 10/2021", ti("pdf/slva959"))
#nguon("cl32", "CL32B106KBJNNNE, tụ gốm 10 µF/50 V X7R: đồ thị điện dung theo điện áp", "Samsung Electro-Mechanics", "bản lưu tại RS Components, 1 trang", "https://docs.rs-online.com/95c4/0900766b813d6930.pdf")
#nguon("kigs", "Getting Started in KiCad, bản 10.0", "KiCad", "trang web, đọc 01/01/2027", "https://docs.kicad.org/10.0/en/getting_started_in_kicad/getting_started_in_kicad.html")
#nguon("kisch", "Schematic Editor, bản 10.0", "KiCad", "trang web, đọc 01/01/2027", "https://docs.kicad.org/10.0/en/eeschema/eeschema.html")
#nguon("kipcb", "PCB Editor, bản 10.0", "KiCad", "trang web, đọc 01/01/2027", "https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html")
#nguon("ifx", "General recommendations for board assembly of Infineon packages", "Infineon", "rev. 5.00, 09/2022", "https://www.infineon.com/assets/row/public/packages/73/package_download/infineon-board-assembly-recommendations-general-package-en.pdf?fileId=5546d4625cc9456a015ccaf4a1fe3a32")
#nguon("qfn", "QFN and SON PCB Attachment", "Texas Instruments", "SLUA271C, 12/2023", ti("pdf/slua271"))
#nguon("sold", "Soldering and Mounting Techniques Reference Manual", "onsemi", "SOLDERRM/D rev. 15, 03/2025", "https://www.onsemi.com/pub/collateral/solderrm-d.pdf")
#nguon("msl", "MSL Ratings and Reflow Profiles", "Texas Instruments", "SPRABY1B", ti("pdf/spraby1"))
#nguon("pan", "Surface Mount Resistors Technical Guide", "Panasonic", "Ver. 3", "https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL11.pdf")
#nguon("cra", "CRA Series High Power Current Sense Resistors", "Bourns", "", "https://www.bourns.com/docs/Product-Datasheets/CRA.pdf")
#nguon("mur", "FAQ: điện dung của tụ gốm thay đổi theo điện áp, nhiệt độ và thời gian", "Murata", "", "https://www.murata.com/en-us/support/faqs/capacitor/ceramiccapacitor/char/0017")
#nguon("grm", "GR442QR73D471KW01, mục lưu ý khi thiết kế và lắp ráp", "Murata", "", "https://pim.murata.com/asset/pim4/ceramicCapacitorSMD/GR442QR73D471KW01-06B-EN_PDF_CERAMICCAPACITORSMD")
#nguon("life", "Product life cycle", "Texas Instruments", "trang web, đọc 01/01/2027", "https://www.ti.com/support-quality/quality-policies-procedures/product-life-cycle.html")
#nguon("kt", "AN-1520 A Guide to Board Layout for Best Thermal Resistance for Exposed Packages", "Texas Instruments", "SNVA183B", ti("pdf/snva183"))
#nguon("fr4", "R-1766, vật liệu FR-4 cho PCB nhiều lớp", "Panasonic", "giá trị điển hình", "https://industrial.panasonic.com/ww/products/pt/glass-epoxy-multi/ger1766")
#nguon("hip", "HIPER M, R-1755M", "Panasonic", "giá trị điển hình", "https://industrial.panasonic.com/ww/products/pt/hiper/hiperm")
#nguon("jlc", "Năng lực gia công PCB bốn lớp", "JLCPCB, PCBWay", "trang năng lực", "https://jlcpcb.com/features/4-layer-pcb", note: "Đọc qua kết quả tìm kiếm, chưa mở được trang hãng.")
#rail[*Dữ liệu BOM:* `docs/data/bom.csv` của dự án, tồn kho và giá tra ngày 01/01/2027.]

#rail[*PCB:* `hardware/01_DC_Motor_Controller.kicad_pcb`, commit `582a0f6`. Khoảng cách, diện tích và phân bố dòng tính bằng `scripts/pcb_extract.py` và `scripts/pcb_current.py`. Ảnh 3D do KiCad 10 dựng, dùng mô hình linh kiện của thư viện KiCad.]

#rail[*Schematic và ảnh:* schematic của dự án, nhánh `claude/optimistic-noether-31treg`, commit `3a73a95`. Ảnh motor do tác giả chụp. Các hình còn lại do dự án tự vẽ bằng `scripts/draw_report_*.py`.]

#muc("Ảnh chụp từ bên ngoài")
#rail[Ảnh linh kiện lấy từ Wikimedia Commons, ảnh hai board mẫu lấy từ GitHub. Chỉ dùng ảnh có giấy phép cho phép dùng lại. Ảnh đã được thu nhỏ và cắt khung khi dàn trang. Bấm vào tên để mở trang gốc.]
#bang((1.9fr, 1fr, 92pt), size: 7.8pt, ("Ảnh", "Tác giả", "Giấy phép"), ..credits.map(m => (link(m.url, text(fill: rgb("#4338CA"), m.ten_goc)), m.tac_gia, m.giay_phep)).flatten())

#v(8pt)
#lesson("B", "Thuật ngữ", "Giải thích ngắn các từ hay gặp", th: "back")
#bang((98pt, 1fr), size: 8pt, iy: 4pt, ("Từ", "Nghĩa trong tài liệu này"),
  [Back-EMF (E)], [Điện áp motor tự sinh ra khi quay, tỉ lệ với tốc độ],
  [Bão hòa], [Lõi cuộn cảm không chứa thêm từ trường được nữa, điện cảm tụt và dòng vọt lên],
  [BMS], [Battery Management System, mạch đo và bảo vệ pack pin],
  [Body diode], [Diode có sẵn trong mỗi MOSFET, hướng từ S sang D],
  [BOM], [Bill of Materials, danh sách linh kiện cần mua cho một board],
  [Boost], [Mạch nâng áp: tích năng lượng vào cuộn cảm rồi đẩy lên điện áp cao hơn],
  [Bootstrap], [Cách tạo áp cho gate phía trên bằng một diode và một tụ nạp lại mỗi chu kỳ],
  [Bulk capacitor], [Tụ lớn trên rail VM, giữ điện áp phẳng],
  [CAN], [Bus hai dây để các hộp điều khiển trên xe nói chuyện với nhau],
  [Charge pump], [Mạch dùng tụ để bơm ra điện áp cao hơn nguồn],
  [Courtyard], [Khoảng trống tối thiểu quanh một linh kiện trên PCB],
  [Dãy E24, E96], [Các giá trị điện trở chuẩn được sản xuất; E96 dành cho loại 1 %],
  [DC-bias], [Điện dung của tụ gốm X7R giảm khi có điện áp DC đặt lên],
  [Dead time], [Khoảng nghỉ ngắn khi cả hai MOSFET trong một nhánh cùng tắt],
  [Derating], [Cố ý dùng linh kiện thấp hơn mức tối đa của nó],
  [DRC], [Design Rules Check, kiểm tra khoảng cách và dây chưa nối trên PCB],
  [Duty (D)], [Tỉ lệ thời gian bật trong một chu kỳ PWM],
  [ECU], [Electronic Control Unit, hộp điều khiển điện tử trên xe],
  [ERC], [Electrical Rules Check, kiểm tra lỗi nối dây trong KiCad],
  [ESR, ESL], [Điện trở và điện cảm ký sinh nằm sẵn trong mọi con tụ],
  [Fail-safe], [Mất điều khiển thì mạch tự rơi về trạng thái an toàn],
  [Fast decay], [Dòng motor giảm nhanh vì VM cũng kéo nó xuống],
  [Fiducial], [Chấm đồng tròn để camera của máy dán canh vị trí board],
  [Footprint], [Hình pad đồng trên board để hàn một linh kiện],
  [FR-4], [Tấm nền PCB phổ biến: vải thủy tinh tẩm epoxy],
  [Gerber], [Bộ file mô tả từng lớp của PCB, gửi cho xưởng để làm board],
  [Hằng số thời gian (τ)], [Thời gian để tín hiệu đi được 63 % quãng đường; bằng R·C hoặc L/R],
  [Hot loop (vòng nóng)], [Vòng dòng bật tắt nhanh nhất trong một mạch đóng cắt, cần làm nhỏ nhất],
  [Hysteresis], [Ngưỡng bật và ngưỡng tắt khác nhau, tránh bật tắt liên tục],
  [IPC-2221], [Tiêu chuẩn thiết kế PCB, có công thức bề rộng đồng theo dòng và độ nóng],
  [Kelvin sensing], [Đo áp trên shunt bằng hai dây riêng, không dùng chung đường dòng lớn],
  [Line driver], [Ngõ ra vi sai, mỗi kênh có hai dây luôn ngược nhau],
  [Load dump], [Điện áp vọt lên khi ắc quy tuột ra lúc máy phát đang chạy],
  [Miller plateau], [Đoạn V#sub[GS] đứng yên trong lúc V#sub[DS] thay đổi],
  [MLCC], [Tụ gốm nhiều lớp, loại tụ dán phổ biến nhất],
  [MPN], [Mã đặt hàng đầy đủ của hãng],
  [MSL], [Mức nhạy ẩm của vỏ IC, cho biết được để ngoài túi bao lâu],
  [Net], [Các điểm được nối điện với nhau, có chung một tên],
  [Net class], [Nhóm các net dùng chung bề rộng dây, cỡ via và khe hở],
  [Net tie], [Footprint nối hai net khác tên tại đúng một điểm],
  [ngspice], [Lõi mô phỏng mạch nằm sẵn trong KiCad],
  [NPTH, PTH], [Lỗ không mạ đồng (lỗ vít) và lỗ có mạ đồng (chân cắm, via)],
  [Nửa cầu], [Hai MOSFET chồng nhau, điểm giữa nối ra tải],
  [Open-drain, open collector], [Ngõ ra chỉ kéo xuống được, cần điện trở kéo lên],
  [Parity], [Phép so board với schematic: thiếu, thừa hay lệch linh kiện],
  [PI], [Bộ điều khiển cộng hai phần: theo sai số hiện tại và theo sai số cộng dồn],
  [Pull-up, pull-down], [Điện trở giữ một dây ở mức 1 hoặc mức 0 khi không ai lái nó],
  [Push-pull], [Ngõ ra tự kéo được cả lên lẫn xuống],
  [Reflow], [Hàn bằng cách nung cả board để kem hàn chảy],
  [Shoot-through], [Hai MOSFET cùng nhánh dẫn một lúc, gây chập nguồn],
  [Shunt], [Điện trở rất nhỏ dùng để đo dòng],
  [Slow decay], [Dòng motor chạy vòng qua hai MOSFET dưới và giảm chậm],
  [Snubber], [Cặp R và C nhỏ dùng để dập rung ở điểm đóng cắt],
  [Solder mask], [Lớp sơn phủ board, chừa lỗ ở chỗ cần hàn],
  [Stencil], [Tấm thép đục lỗ để in kem hàn lên pad],
  [Stackup], [Cách xếp các lớp đồng và lớp cách điện trong PCB],
  [Switching loss], [Nhiệt sinh ra trong lúc MOSFET đang đóng hoặc mở],
  [Tg], [Nhiệt độ mà epoxy trong FR-4 bắt đầu mềm],
  [Thermal relief], [Pad nối vào mảng đồng bằng vài nan mảnh, để dễ hàn],
  [Tombstone], [Linh kiện dựng đứng một đầu vì hai pad nóng không đều],
  [TVS], [Diode kẹp xung điện áp để bảo vệ mạch],
  [Via], [Ống đồng nối các lớp của PCB],
  [VM], [Rail nguồn công suất của motor, nằm sau ideal diode],
  [Windup], [Phần I của bộ PI cộng dồn quá mức khi ngõ ra đã chạm giới hạn],
  [Zone], [Mảng đồng đổ kín một vùng, tự chừa khe quanh net khác])

// --- schematic đầy đủ
#full("C", "root", (8, 8), (408, 282), "a3", 374mm, "Schematic: sheet gốc (A3)")
#full("D", "gate_driver", (106, 46), (268, 152), "a4", 256mm, "Schematic: gate_driver")
#full("E", "h_bridge", (78, 38), (212, 149), "a4", 200mm, "Schematic: h_bridge")
#full("F", "mcu_io", (10, 11), (285, 199), "a4", 246mm, "Schematic: mcu_io")

// --- bốn lớp đồng
#lop("G", "p-full1", "PCB: lớp 1 (F.Cu)", [Nhìn từ mặt trên. Đỏ VM, cam ngõ vào, xanh dương OUT2, tím OUT1, nâu LS_SRC, hồng R hãm, xám GND.])
#lop("H", "p-full2", "PCB: lớp 2 (In1.Cu)", [GND liền, không có dây. Chấm trắng là lỗ chừa quanh via của net khác.])
#lop("I", "p-full3", "PCB: lớp 3 (In2.Cu)", [Các mảng nguồn. Nhìn xuyên từ mặt trên.])
#lop("J", "p-full4", "PCB: lớp 4 (B.Cu)", [GND, dây gate của nửa cầu OUT2 và tín hiệu. Nhìn xuyên từ mặt trên, không lật gương.])
