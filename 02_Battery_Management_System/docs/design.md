# Thiết kế board BMS

## Linh kiện chính

| Vị trí | Chọn | Lý do |
| --- | --- | --- |
| IC đo và bảo vệ | [BQ76952](https://www.ti.com/lit/ds/symlink/bq76952.pdf) | Tự cắt không cần MCU; lái MOSFET ở cực dương nên GND luôn chung với tải |
| Q1, Q2 | [CSD18540Q5B](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf) | 60 V, 2,2 mΩ; cùng loại với board motor |
| Shunt | 2 mΩ, ≥ 3 W | Đo được ±100 A |
| Nạp trước | PMOS + 47 Ω chịu xung | Dòng nạp tụ chỉ 0,36 A |
| Lọc chân cell | 20 Ω + 0,22 µF | Lọc nhiễu, đồng thời đặt dòng cân bằng khoảng 62 mA |
| Cell | [Molicel P28A](https://www.molicel.com/wp-content/uploads/INR18650P28A-V2-80093.pdf) | 2,8 Ah, xả tối đa 35 A mỗi cell |
| Cầu chì, NTC, đầu nối | chưa chọn | Cầu chì ≥ 30 A |

Xả liên tục chỉ 10 A vì cell tự nóng: ở 15 A, cell lên khoảng 62 °C, vượt giới hạn 60 °C.

## Chia sheet trong KiCad 10

| Sheet | Gồm |
| --- | --- |
| `afe` | Giắc dây cell, lọc RC, BQ76952, NTC. Các chân VC không dùng nối tắt vào chân kề |
| `power_path` | Cầu chì, Q1, Q2, nhánh PDSG, shunt, đầu nối PACK |
| `host` | Nguồn 3,3 V từ REG1, header I²C, ALERT, CFETOFF, DFETOFF |

## Quy tắc đi PCB

Xem hình [layout mẫu](../reference/README.md#layout) trong lúc vẽ.

1. Đường BAT+ → Q1 → Q2 → PACK+ là mảng đồng rộng, nhiều via.
2. SRP và SRN đi riêng một cặp dây từ đúng hai chân shunt (đo kiểu Kelvin).
3. Các dây đo cell đi song song, theo đúng thứ tự cell; điện trở và tụ lọc sát IC.
4. Tách phần công suất và phần đo ra hai phía của board.
5. Thử bằng nguồn chỉnh và cầu điện trở giả cell trước, rồi mới nối pin thật.

## Cần chốt trước khi vẽ

- [ ] Cell và cách ghép pack thật
- [ ] Ngưỡng cắt sạc 4,25 V: chỉ cách charger 14 mV, cần charger sai số ≤ 0,5 %. Nếu không có, dùng 4,30 V
- [ ] Cấu hình IC lưu ở MCU (nạp mỗi lần bật) hay ghi cố định vào IC. Dù cách nào, MOSFET phải tắt tới khi cấu hình xong
- [ ] Bảo vệ quá áp thứ hai, độc lập với BQ76952: bắt buộc nếu để chạy không người trông

Yêu cầu đầy đủ kèm cách kiểm tra: [requirements.csv](data/requirements.csv). Số đầu vào và nguồn: [input_data.csv](data/input_data.csv), [sources.csv](data/sources.csv).
