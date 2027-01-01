# Thiết kế board cầu H

## Schematic Rev A (24 V, DRV8701E)

Motor lab: DC servo 24 V, 60 W, encoder 1000 PPR. Schematic thay cho prototype 12 V bên dưới.

Đã vẽ đủ 4 phần, ERC (kiểm tra lỗi nối dây) bằng KiCad 10.0.5: 0 lỗi, 0 cảnh báo. **Chưa mô phỏng, chưa đo.** Xem [PDF cả 4 sheet](images/schematic.pdf) hoặc mở [project KiCad](../hardware/01_DC_Motor_Controller.kicad_pro).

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
| 12 V và 5 V | U2, U3 LMR51606XDBVR; L 68 µH và 33 µH | 12 V chỉ cấp cho driver mạch hãm | [S7, tr. 17, Bảng 8-1](https://www.ti.com/lit/ds/symlink/lmr51606.pdf) |
| 3,3 V | U4 AP2112K-3.3 | | S14 |
| Mạch hãm | U5 TLV3012, U6 UCC27511A, Q3 CSD19531Q5A, D2, J2 | Bật khi VM > 27,9 V, tắt dưới 26,4 V; R hãm ngoài (TBD) | [S11, tr. 21](https://www.ti.com/lit/an/slvaf66/slvaf66.pdf), [S8, tr. 6](https://www.ti.com/lit/ds/symlink/tlv3012.pdf) |

Mã S1–S14 tra ở [sources.csv](data/sources.csv). S13 và S14 đọc qua nhà phân phối, chưa đối chiếu datasheet hãng.

- [x] **Q1 = CSD19531Q5A (100 V), D1 = SMBJ26CA (kẹp 42,1 V).** TI khuyên MOSFET 75 V cho hệ 24 V ([S6, tr. 19](https://www.ti.com/lit/ds/symlink/lm74700-q1.pdf)). Khi có xung âm, Q1 và chân CATHODE–ANODE của U1 chịu 27,9 + 42,1 ≈ 70 V, dưới mức 100 V và 75 V.
- [x] **R13 = 7,5k** giữ `VM_SENSE` dưới 3,3 V ở mức D3 kẹp, nên không cần diode kẹp.
- [ ] Chọn F1 và R hãm sau khi đo motor; thêm hạn dòng nạp tụ. Tạm thời đặt current limit ở nguồn bench.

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

- R14 tạm chọn **20 mΩ, 1%, 2 W** cho motor 60 W; chốt lại khi có dòng motor thật.
- Dòng cắt = (VREF − 0,05) / (20 × 0,02): VREF 2,05 V → 5 A, 3,3 V → 8,1 A (tính toán).
- NT1, NT2 (net tie, điểm nối hai net) tách riêng dây đo SP, SN từ hai pad của R14.

### 4. Nối MCU

![Schematic header MCU, đo dòng, encoder, NTC](images/sch_mcu_io.png)

- MCU là board STM32F407VET6 rời, cắm qua J4. Pin map trong hình là đề xuất, chưa thử.
- J4 chỉ chung GND, **không nối 3V3/5V** (khác REQ-IF-01) để hai nguồn không đấu vào nhau.
- R18/R19 chia SO còn 2/3: SO tối đa 4,8 V → ADC 3,2 V.
- U8 đổi encoder 5 V sang 3,3 V. Dùng được với ngõ ra push-pull hoặc open-collector; loại vi sai cần thêm line receiver.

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

## Quy tắc đi PCB

Xem hình [layout mẫu](../reference/README.md#2-drv8701-và-mosfet-rời) trong lúc vẽ.

1. Vòng tụ bulk → MOSFET → shunt → GND càng ngắn càng tốt.
2. VM, OUT1, OUT2 dùng mảng đồng, không dùng dây mảnh. Mỗi MOSFET có ít nhất 1 in² đồng 2 oz.
3. SP và SN đi riêng một cặp dây từ đúng hai chân shunt về driver (đo kiểu Kelvin).
4. Tụ của DRV8701 đặt sát chân IC; pad giữa hàn xuống GND qua nhiều via.
5. Dùng 4 lớp, lớp 2 là GND liền. Tín hiệu MCU tránh xa OUT1, OUT2.

## Cần chốt trước khi đi PCB

- [ ] Motor thật: V, R, **L**, dòng định mức, encoder
- [ ] Nguồn: giữ 9–26 V hay chỉ dùng pack 4S
- [ ] Thử pin map trên board STM32F407VET6; chọn cầu chì, mã L1/L2 (dòng bão hòa ≥ 1,5 A) và đầu nối
- [ ] Footprint tạm: C1, C2, D2, J5, F1. Kiểm tra pad tản nhiệt của U7 và land pattern của Q2, Q4, Q5, Q6 theo TI

Yêu cầu đầy đủ kèm cách kiểm tra: [requirements.csv](data/requirements.csv). Số đầu vào và nguồn: [input_data.csv](data/input_data.csv), [sources.csv](data/sources.csv).
