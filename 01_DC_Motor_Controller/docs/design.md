# Thiết kế board cầu H

## Schematic Rev A (24 V, DRV8701E)

Motor lab: Tamagawa TS1982N53E6, DC servo 60 W, encoder 1000 C/T. **Chưa biết cuộn dây 25 V hay 75 V.** Schematic thay cho prototype 12 V bên dưới.

**Phân biệt cuộn dây bằng đồng hồ vạn năng:** đo điện trở hai dây motor, xoay trục vài vị trí rồi lấy số nhỏ nhất. Khoảng 1,1 Ω là cuộn 25 V, khoảng 10,5 Ω là cuộn 75 V (S18, số đọc gián tiếp).

| Cuộn | Dòng định mức | Dòng stall ở 24 V (tính) | F1 đề xuất | R14 đề xuất |
| --- | --- | --- | --- | --- |
| 25 V | 3,9 A | 21,8 A, driver cắt ở 8,1 A | 7,5 A | 20 mΩ, 3 W |
| 75 V | 1,4 A | 2,3 A | 3 A | 50–100 mΩ |

Cuộn 75 V chạy ở 24 V chỉ đạt khoảng 1300 rpm không tải và 500 rpm ở dòng định mức (tính toán; định mức là 3000 rpm).

Đã vẽ đủ 4 phần, có 7 test point và mã linh kiện ([bom.csv](data/bom.csv)). ERC (kiểm tra lỗi nối dây) bằng KiCad 10.0.5: 0 lỗi, 0 cảnh báo. **Chưa mô phỏng, chưa đo.** Xem [PDF cả 4 sheet](images/schematic.pdf) hoặc mở [project KiCad](../hardware/01_DC_Motor_Controller.kicad_pro).

### 1. Nguồn (sheet gốc)

![Schematic phần nguồn](images/power_in_revA.png)

![Ngõ vào và ideal diode](images/power_input.png)

![Nguồn phụ và đo VM](images/power_rails.png)

![Mạch hãm](images/power_brake.png)

| Khối | Linh kiện | Ghi chú | Nguồn |
| --- | --- | --- | --- |
| Ngõ vào | F1 (TBD), D1 SMBJ26CA, U1 LM74700-Q1 + Q1 CSD19531Q5A | Chặn ngược cực và dòng trả về nguồn | [S6, tr. 12–15](https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf) |
| Rail VM | C1, C2 330 µF/63 V, C3 1 µF, D3 SMBJ28A, R1 + D4 | D3 kẹp 45,4 V, driver chịu tối đa 47 V | [S1, tr. 5](https://www.ti.com/lit/ds/symlink/drv8701.pdf), S13 |
| Đo VM | R12/R13 100k/7,5k, C18 1 nF | 24 V → 1,67 V; D3 kẹp 45,4 V → 3,17 V | Tính toán |
| 12 V và 5 V | U2, U3 LMR51610XDBVR; L 47 µH và 33 µH | 11,66 V và 4,94 V; 12 V chỉ cấp cho driver mạch hãm | [S7, tr. 17–19](https://www.ti.com/lit/ds/symlink/lmr51606.pdf) |
| 3,3 V | U4 AP2112K-3.3; C13, C14 1 µF/25 V 0603 | | [S14](https://www.diodes.com/assets/Datasheets/AP2112.pdf) |
| Mạch hãm | U5 TLV3012, U6 UCC27511A, Q3 CSD19531Q5A, D2 MBRS3100, J2 | Bật khi VM > 27,9 V, tắt dưới 26,4 V; R hãm ngoài (TBD) | [S11, tr. 21](https://www.ti.com/lit/an/slvaf66/slvaf66.pdf), [S8, tr. 6](https://www.ti.com/lit/ds/symlink/tlv3012.pdf) |

Mã S1–S14 tra ở [sources.csv](data/sources.csv). S13 đọc qua nhà phân phối, chưa đối chiếu datasheet hãng.

- [x] **Q1 = CSD19531Q5A (100 V), D1 = SMBJ26CA (kẹp 42,1 V).** TI khuyên MOSFET 75 V cho hệ 24 V ([S6, tr. 19](https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf)). Khi có xung âm, Q1 và chân CATHODE–ANODE của U1 chịu 27,9 + 42,1 ≈ 70 V, dưới mức 100 V và 75 V.
- [x] **R13 = 7,5k** giữ `VM_SENSE` dưới 3,3 V ở mức D3 kẹp, nên không cần diode kẹp.
- [ ] Chọn F1, R14 và R hãm sau khi đo motor (R hãm đề xuất 8,2–10 Ω, ≥ 50 W); thêm hạn dòng nạp tụ. Tạm thời đặt current limit ở nguồn bench.

**Ideal diode** (thay diode Schottky): IC so áp hai đầu MOSFET, mở khi dòng đi vào board, ngắt khi dòng chảy ngược. Tổn hao ở 10 A tối đa 0,64 W ở 25 °C ([S10, tr. 3](https://www.ti.com/lit/ds/symlink/csd19531q5a.pdf)); Schottky là 6–7 W (giả định sụt 0,6–0,7 V).

| Chân LM74700 (SOT-23-6) | Nối vào |
| --- | --- |
| 6 ANODE, 3 EN | `VIN_F` (source của FET, chân 1–3) |
| 4 CATHODE | `VM` (drain, chân 5) |
| 5 GATE | gate, chân 4 |
| 1 VCAP | 100 nF về `VIN_F` |
| 2 GND | GND |

Thêm 100 nF từ `VIN_F` xuống GND. TI yêu cầu tối thiểu: ANODE 22 nF, CATHODE 100 nF, VCAP–ANODE 100 nF ([datasheet](https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf)).

Nguồn bench không chỉnh quá 25 V, vì tính sai số thì ngưỡng tắt hãm có thể xuống 25,2 V.

### 2. Gate driver

![Schematic gate driver DRV8701E](images/sch_gate_driver.png)

- R20 200k ở chân IDRIVE: dòng nạp/xả gate 25/50 mA. Tụ theo [S1, tr. 4](https://www.ti.com/lit/ds/symlink/drv8701.pdf).
- R21 và R23 kéo nSLEEP, VREF xuống GND: MCU chưa chạy thì motor không quay.

### 3. Cầu H

![Schematic cầu H](images/sch_hbridge.png)

- R14 tạm chọn **20 mΩ, 1%, 2 W**; chốt lại sau khi đo motor. Ở 8,1 A, R14 tỏa 1,3 W (tính toán).
- Dòng cắt = (VREF − 0,05) / (20 × 0,02): VREF 2,05 V → 5 A, 3,3 V → 8,1 A (tính toán).
- NT1, NT2 (net tie, điểm nối hai net) tách riêng dây đo SP, SN từ hai pad của R14.

### 4. Nối MCU

![Schematic header MCU, đo dòng, encoder, NTC](images/sch_mcu_io.png)

- MCU là board STM32F407VET6 rời, cắm qua J4. Pin map trong hình là đề xuất, chưa thử.
- J4 chỉ chung GND, **không nối 3V3/5V** (khác REQ-IF-01) để hai nguồn không đấu vào nhau.
- R18/R19 chia SO còn 2/3: SO tối đa 4,8 V → ADC 3,2 V.
- U8 đổi encoder 5 V sang 3,3 V. Dùng được với ngõ ra push-pull hoặc open-collector; loại vi sai cần thêm line receiver.

## BOM và footprint Rev A

[bom.csv](data/bom.csv): 88 linh kiện trên board, 56 dòng, thêm R hãm nằm ngoài board. Bản tô màu theo mức khó mua: [bom.xlsx](data/bom.xlsx). MPN (mã đặt hàng) và hãng cũng nằm trong symbol KiCad. F1, R14 và R hãm ghi `TBD`, chờ đo motor. Tồn kho xem ngày 01/01/2027.

**Footprint** nằm trong `hardware/motor_controller.pretty`, vẽ theo land pattern (hình pad khuyến nghị) của TI:

| Linh kiện | Footprint cũ của KiCad | Footprint mới | Nguồn |
| --- | --- | --- | --- |
| Q2, Q4, Q5, Q6 | TDSON-8-1: pad source và gate 0,85 × 0,5 mm | 1,372 × 0,71 mm; drain 4,44 × 4,52 mm | S2, tr. 9 |
| Q1, Q3 | TDSON-8-1: drain 4,55 × 4,41 mm | 0,75 × 0,65 mm; drain 4,95 × 4,46 mm | S10, tr. 10–11 |
| U7 | RGE0024H: pad giữa 2,7 mm | RGE0024F: pad giữa 2,8 mm, 5 via 0,2 mm | S15 |

Datasheet DRV8701 hiện hành không còn bản vẽ pad giữa; mã RGE0024F suy ra từ BOM của board mẫu TI (S15).

**Tụ gốm và DC-bias** (điện dung giảm khi có áp DC):

- C6, C10: 2,2 µF/100 V X7R, đúng khuyến nghị của TI là định mức ≥ 2 lần VIN (S7, mục 8.2.2.6). C8, C9, C12 đúng Bảng 8-1.
- C21 10 µF/50 V giảm khoảng 55 % ở 24 V, còn khoảng 4,5 µF (đọc đồ thị, [S21](https://docs.rs-online.com/95c4/0900766b813d6930.pdf)). TI cần ≥ 10 µF trên VM (S1, tr. 4); phần thiếu do C1, C2 (660 µF) bù.
- Các tụ gốm khác chưa có đường cong DC-bias.

**Mã đã thay vì hết hàng** (chi tiết trong `bom.csv`, chưa thử trên board):

- U2, U3: LMR51606X → LMR51610X, cùng datasheet, chân và tần số.
- L1: 68 → 47 µH. LMR51610X giới hạn dòng đỉnh tối đa 1,95 A (S7, mục 6.5); loại 47 µH có Isat 2,00 A, loại 68 µH chỉ 1,60 A (S16, giá trị điển hình). Gợn dòng 0,36 A ở 28 V, nằm trong mức 20–60 % TI cho phép (tính toán). Biên bão hòa chỉ 3 %: cần thử ngắn mạch rail 12 V.
- R2 300k: rail 12 V còn 11,66 V. R4/R5 120k/23,2k: rail 5 V từ 4,78 đến 5,10 V khi tính sai số.
- C1, C2: Nichicon UPW1J331MHD, ESR 85 mΩ thay cho 33 mΩ. Cần đo gợn áp VM.

**Đầu nối J1, J2, J3** (Phoenix 1715721): 17,5 A theo IEC, 10 A theo UL (S19). Đủ cho mức cắt 8,1 A, **không đủ** cho baseline 10 A liên tục, 20 A đỉnh.

**Test point:** TP1 VM, TP2 +12V, TP3 +5V, TP4 +3V3, TP5 GND, TP6 ISENSE_SO, TP7 VREF_DRV.

## Linh kiện cho prototype 12 V

Bản demo actuator cửa gió chạy bằng nguồn bench 12 V giới hạn dòng. STM32F407 devkit có nguồn riêng và dùng chung GND tín hiệu với board cầu H. Ghép pack 4S và xác nhận cấu hình 10 A là các bước riêng.

| Khối | Linh kiện đề xuất | SL | Cơ sở chọn |
| --- | --- | ---: | --- |
| Motor | Pololu #4885, brushed DC 12 V, hộp số 47:1, encoder A/B | 1 | 120 rpm và 60 mA không tải tại 12 V. Stall ngoại suy 0,9 A. [Pololu](https://www.pololu.com/product/4885) |
| Gate driver | TI DRV8701ERGER, VQFN-24 | 1 | Giữ phương án PH/EN với bốn MOSFET rời. [TI, mục 7.3–7.4](https://www.ti.com/lit/ds/symlink/drv8701.pdf) |
| Cầu H | TI CSD18540Q5B, N-MOSFET 60 V, SON 5 × 6 mm | 4 | Dùng lại loại trong baseline để giữ kiến trúc đang học. [TI](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf) |
| Shunt | Vishay WSL2512R1000FEA, 100 mΩ, 1%, 1 W | 1 | Ở 0,9 A, shunt cho 90 mV và tiêu tán khoảng 81 mW. [Vishay](https://www.vishay.com/docs/30100/wsl.pdf) |
| Encoder A/B | TI SN74LVC2G17DBVR, SOT-23-6 | 1 | Cấp encoder 5 V đã ổn áp. Buffer cấp 3,3 V để đưa A/B về STM32. [Pololu](https://www.pololu.com/product/4885), [TI](https://www.ti.com/product/SN74LVC2G17/part-details/SN74LVC2G17DBVR) |
| Tụ bulk | Panasonic EEUFR1V221, 220 µF / 35 V | 1 | Giá trị khởi điểm. Kiểm tra gợn VM và xung khi dừng motor. [Panasonic](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-lead/models/EEUFR1V221) |
| TVS | Littelfuse SMBJ18A, một chiều | 1 | Ứng viên kẹp xung cho cấu hình bench 12 V. Kiểm tra năng lượng xung và điện áp kẹp trên VM. [Littelfuse](https://origin-savvis.littelfuse.com/~/media/electronics/datasheets/tvs_diodes/littelfuse_tvs_diode_smbj_datasheet.pdf.pdf#page=2) |
| Đầu nối VIN và motor | Phoenix Contact 1715721, 2 chân, 5,08 mm | 2 | Một đầu cho VIN, một đầu cho hai dây motor. [Phoenix Contact](https://www.phoenixcontact.com/en-gb/products/printed-circuit-board-terminal-mkds-15-2-508-1715721) |

Tụ theo TI: VM 100 nF sát IC, CPH–CPL 100 nF X7R, VCP–VM 1 µF / 16 V, AVDD và DVDD mỗi chân 1 µF / ≥ 6,3 V. Tụ bulk nằm song song trên VM. [TI, trang 4](https://www.ti.com/lit/ds/symlink/drv8701.pdf#page=4)

**Trước schematic:** xác nhận motor lab, dòng khởi động/có tải và điện cảm. Chốt VREF, IDRIVE, PWM, bảo vệ ADC ở chân SO, cầu chì/chống ngược cực và pin map. Hiệu chuẩn SO vì độ lợi thay đổi ở tín hiệu shunt nhỏ và SO chỉ phản ánh dòng bridge trong pha drive. 0,9 A là số stall ngoại suy của motor tham chiếu. [TI, mục 6.5 và 7.3.4](https://www.ti.com/lit/ds/symlink/drv8701.pdf)

## Baseline 9–26 V / 10 A dùng để tham chiếu

| Vị trí | Chọn | Lý do |
| --- | --- | --- |
| Gate driver | [DRV8701E](https://www.ti.com/lit/ds/symlink/drv8701.pdf) | Lái được 4 MOSFET rời, có sẵn đo dòng và cắt dòng, chạy được 100 % duty |
| Q2, Q4, Q5, Q6 | [CSD18540Q5B](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf) | 60 V, 2,2 mΩ; nóng nhất khoảng 76 °C ở 10 A |
| Shunt | 5 mΩ, ≥ 3 W | 20 A tạo ra 100 mV, đúng vùng đo tốt của driver |
| Tụ bulk | 2 × 330 µF polymer + 4 × 10 µF | Gợn áp nguồn dưới 0,3 V |
| TVS | chịu 26 V, kẹp ≤ 45 V | Driver hỏng ở 47 V |
| Cầu chì, đầu nối, buck 5 V | chưa chọn | Chờ chốt motor |

Shunt 5 mΩ, yêu cầu nhiệt và bảng ngay trên áp dụng cho baseline công suất. Schematic Rev A dùng 20 mΩ.

## Chia sheet trong KiCad 10

| Sheet | Gồm |
| --- | --- |
| Sheet gốc | Đầu nối nguồn, cầu chì, chống ngược cực, TVS, tụ bulk, nguồn phụ, đo VM, mạch hãm |
| `gate_driver` | DRV8701E; tụ CPH–CPL 0,1 µF, VCP 1 µF, AVDD và DVDD 1 µF; lọc RC chân VREF |
| `hbridge` | Q2, Q4, Q5, Q6, shunt, đầu nối motor |
| `mcu_io` | Header MCU, bảo vệ chân SO, NTC, encoder |

## PCB Rev A

![Mặt trên board](images/pcb_3d_top.png)

![Bốn lớp đồng](images/pcb_layers.png)

100 × 70 mm, 4 lớp, 1,6 mm, 4 lỗ M3, toàn bộ linh kiện ở mặt trên ([sơ đồ các khối](images/pcb_place_plan.png)). KiCad 10.0.5: DRC 0 lỗi, 0 net chưa nối, schematic parity 0, ERC 0. **Chưa mô phỏng, chưa đo.**

File gia công: [Gerber + drill](../hardware/fab/01_DC_Motor_Controller_revA_gerber.zip), [vị trí linh kiện](../hardware/fab/01_DC_Motor_Controller_revA_pos.csv). Khi đặt, chọn **đồng ngoài 1 oz, đồng trong 1 oz**, track và khe nhỏ nhất 0,2 mm, lỗ nhỏ nhất 0,2 mm (5 via dưới U7). Các giới hạn này lấy theo S22, mới đọc gián tiếp: hỏi lại xưởng.

Kiểm tra ở mức nặng nhất 8,1 A. Cột phải là mật độ dòng cao nhất so với mức tăng 10 °C của IPC-2221 (tính toán, lấy trung bình ô 2 mm):

| Đường | Mảng hẹp nhất | Điện trở, đồng trong 0,5 / 1 oz | So với mức 10 °C, 0,5 / 1 oz |
| --- | --- | --- | --- |
| VM: Q1 → Q5 (L1 + L3) | 5,7 mm | 1,7 / 1,3 mΩ | 109 / 75 % |
| VM: Q1 → Q2 (qua L3, 36 via xuống, 24 via lên) | L3 | 2,2 / 1,5 mΩ | 146 / 88 % |
| OUT2, OUT1 | 10,6 và 9,6 mm | 0,4–0,7 mΩ | 96 và 125 % |
| Source Q6 → R14 | 2,6 mm, dài vài mm | 0,4 mΩ | 161 % |
| GND: R14 → J1 (L2) | mặt phẳng | 1,1 / 0,8 mΩ | 164 / 83 % |

Ở dòng định mức 3,9 A của cuộn 25 V, mọi chỗ đều dưới 80 %. Những điểm chưa đạt hoặc cần đo:

- Hàng pad source của MOSFET chỉ rộng 3,25 mm, nên mức ≥ 5,4 mm đạt ở mảng đồng, không đạt ngay tại pad.
- Mỗi MOSFET cầu H chỉ có 92–149 mm² đồng 1 oz trên L1 (Q5 chung mảng VM lớn hơn), ít hơn quy tắc 1 in² đồng 2 oz bên dưới. Đo nhiệt trước khi chạy quá 3,9 A.
- GH2, SH2 và GL2 đi trên L4 (2 via mỗi dây) vì pad gate Q5, Q6 bị mảng công suất vây trên L1. Đo dạng sóng gate.
- C21 cách chân VM của U7 10,1 mm (đo tâm pad); sát U7 chỉ có C20.
- Tính lại độc lập trong [báo cáo, bài 04.4](report/DC_Motor_Controller_Report.pdf) cho Q6 → R14 183 %, GND 123 / 72 %: hai lần tính lệch tới khoảng 25 %, chỉ coi là ước lượng.

## Quy tắc đi PCB

Xem hình [layout mẫu](../reference/README.md#2-drv8701-và-mosfet-rời) trong lúc vẽ.

1. Vòng tụ bulk → MOSFET → shunt → GND càng ngắn càng tốt.
2. VM, OUT1, OUT2 dùng mảng đồng, không dùng dây mảnh. Mỗi MOSFET có ít nhất 1 in² đồng 2 oz.
3. SP và SN đi riêng một cặp dây từ đúng hai chân shunt về driver (đo kiểu Kelvin).
4. Tụ của DRV8701 đặt sát chân IC; pad giữa hàn xuống GND qua nhiều via.
5. Dùng 4 lớp, lớp 2 là GND liền. Tín hiệu MCU tránh xa OUT1, OUT2.
6. Với motor 60 W, đồng ngoài 1 oz là đủ: mức cắt 8,1 A cần mảng rộng ≥ 5,4 mm để nóng thêm khoảng 10 °C (IPC-2221, tính toán).

## Cần chốt trước khi đặt gia công

- [ ] Motor TS1982N53E6: đo R để biết cuộn 25 V hay 75 V, đo **L**. Cáp encoder có 5 dây (đỏ, đen, xanh lá, trắng, vàng) nên suy ra loại A/B không vi sai; dò từng dây trước khi cắm J5
- [ ] Nguồn: giữ 9–26 V hay chỉ dùng pack 4S
- [ ] Thử pin map trên board STM32F407VET6; chọn F1, R14, R hãm
- [x] Mã L1, L2, C1, C2, D2, J5; footprint Q1–Q6 và U7 theo TI
- [ ] Đổi J1, J3 nếu board phải chạy 10 A liên tục
- [x] Board 100 × 70 mm, 4 lỗ M3; giữ cỡ này để dễ hàn tay
- [ ] KF128 có vừa lỗ 1,3 mm của J1–J3 không
- [ ] Hàn U7, Q1–Q6: pad nằm dưới thân, cần máy khò hoặc bếp nhiệt và stencil
- [ ] Board Setup đang khai đồng trong 17,5 µm (0,5 oz): sửa thành 35 µm cho khớp đơn đặt 1 oz
- [ ] L3: mảng VM và 5 V chỉ cách thành lỗ vít H2, H3 0,25 mm; vẽ vùng cấm đồng rộng hơn lỗ 1 mm
- [ ] Đế cầu chì Keystone 3568: nhà phân phối ghi 20 A hoặc 30 A, cần xem datasheet hãng

Yêu cầu đầy đủ kèm cách kiểm tra: [requirements.csv](data/requirements.csv). Số đầu vào và nguồn: [input_data.csv](data/input_data.csv), [sources.csv](data/sources.csv).
