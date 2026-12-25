# Thiết kế board cầu H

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
| Q1–Q4 | [CSD18540Q5B](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf) | 60 V, 2,2 mΩ; nóng nhất khoảng 76 °C ở 10 A |
| Shunt | 5 mΩ, ≥ 3 W | 20 A tạo ra 100 mV, đúng vùng đo tốt của driver |
| Tụ bulk | 2 × 330 µF polymer + 4 × 10 µF | Gợn áp nguồn dưới 0,3 V |
| TVS | chịu 26 V, kẹp ≤ 45 V | Driver hỏng ở 47 V |
| Cầu chì, đầu nối, buck 5 V | chưa chọn | Chờ chốt motor |

Shunt 5 mΩ, yêu cầu nhiệt và bảng ngay trên áp dụng cho baseline công suất. Dùng bảng linh kiện prototype 12 V khi chuẩn bị schematic demo.

## Chia sheet trong KiCad 10

| Sheet | Gồm |
| --- | --- |
| `power_in` | Đầu nối nguồn, cầu chì, chống ngược cực, TVS, tụ bulk, buck 5 V |
| `gate_driver` | DRV8701E; tụ CPH–CPL 0,1 µF, VCP 1 µF, AVDD và DVDD 1 µF; lọc RC chân VREF |
| `h_bridge` | Q1–Q4, shunt, đầu nối motor |
| `mcu_io` | Header MCU, chia áp đo VM 100k/10k, bảo vệ chân SO, NTC, encoder |

Kéo nSLEEP và VREF xuống GND: khi MCU chưa chạy, motor không quay.

## Quy tắc đi PCB

Xem hình [layout mẫu](../reference/README.md#2-drv8701-và-mosfet-rời) trong lúc vẽ.

1. Vòng tụ bulk → MOSFET → shunt → GND càng ngắn càng tốt.
2. VM, OUT1, OUT2 dùng mảng đồng, không dùng dây mảnh. Mỗi MOSFET có ít nhất 1 in² đồng 2 oz.
3. SP và SN đi riêng một cặp dây từ đúng hai chân shunt về driver (đo kiểu Kelvin).
4. Tụ của DRV8701 đặt sát chân IC; pad giữa hàn xuống GND qua nhiều via.
5. Dùng 4 lớp, lớp 2 là GND liền. Tín hiệu MCU tránh xa OUT1, OUT2.

## Cần chốt trước khi vẽ

- [ ] Motor thật: V, R, **L**, dòng định mức, encoder
- [ ] Nguồn: giữ 9–26 V hay chỉ dùng pack 4S
- [ ] Chân nối với STM32F407 devkit, đầu nối, cầu chì

Yêu cầu đầy đủ kèm cách kiểm tra: [requirements.csv](data/requirements.csv). Số đầu vào và nguồn: [input_data.csv](data/input_data.csv), [sources.csv](data/sources.csv).
