# Battery Management System

Board bảo vệ và theo dõi pack pin 4S2P (8 cell 18650), cấp nguồn cho [DC Motor Controller](../01_DC_Motor_Controller/README.md). Vẽ schematic và PCB bằng **KiCad 10**.

[![Sơ đồ khối BMS](docs/images/block_diagram.png)](docs/images/block_diagram.pdf)

| | Khối | Vai trò |
| --- | --- | --- |
| 1 | Pack pin | 4 nhóm nối tiếp, mỗi nhóm 2 cell song song |
| 2 | Q1 CHG, Q2 DSG | Hai khóa: một chặn sạc, một chặn xả |
| 3 | PDSG | Nạp trước tụ của tải qua 47 Ω, tránh dòng xung khoảng 312 A |
| 4 | BQ76952 | Đo từng cell, dòng, nhiệt; tự cắt khi lỗi, không cần MCU |
| 5 | Shunt 2 mΩ | Đo dòng sạc và xả |
| 6 | MCU | [STM32F407 devkit](../03_STM32F407VET6devkit_CAN/README.md) cấu hình IC, tính dung lượng còn lại |

| Điện áp pack | Dung lượng | Xả liên tục | Sạc |
| :---: | :---: | :---: | :---: |
| 10–16,8 V | 5,6 Ah | 10 A (20 A trong 2 s) | 3 A |

- [BMS cơ bản: đóng cắt, ngưỡng bảo vệ, cân bằng cell](docs/bms_basics.md)
- [Thiết kế: linh kiện, các sheet KiCad, quy tắc đi PCB](docs/design.md)
- [Board mẫu dùng cùng IC BQ76952: ảnh thật, schematic, layout](reference/README.md)

Trạng thái: chưa vẽ schematic. Số liệu là kết quả tính, chưa mô phỏng và chưa đo.
