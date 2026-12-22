# Thiết kế board cầu H

## Linh kiện chính

| Vị trí | Chọn | Lý do |
| --- | --- | --- |
| Gate driver | [DRV8701E](https://www.ti.com/lit/ds/symlink/drv8701.pdf) | Lái được 4 MOSFET rời, có sẵn đo dòng và cắt dòng, chạy được 100 % duty |
| Q1–Q4 | [CSD18540Q5B](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf) | 60 V, 2,2 mΩ; nóng nhất khoảng 76 °C ở 10 A |
| Shunt | 5 mΩ, ≥ 3 W | 20 A tạo ra 100 mV, đúng vùng đo tốt của driver |
| Tụ bulk | 2 × 330 µF polymer + 4 × 10 µF | Gợn áp nguồn dưới 0,3 V |
| TVS | chịu 26 V, kẹp ≤ 45 V | Driver hỏng ở 47 V |
| Cầu chì, đầu nối, buck 5 V | chưa chọn | Chờ chốt motor |

Không dùng IC cầu H tích hợp như DRV8874 vì chỉ chịu 6 A đỉnh.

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
