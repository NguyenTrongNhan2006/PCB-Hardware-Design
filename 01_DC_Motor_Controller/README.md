# DC Motor Controller

Board cầu H điều khiển động cơ DC chổi than: đảo chiều, chỉnh tốc độ bằng PWM, giới hạn dòng, đo dòng. Vẽ schematic và PCB bằng **KiCad 10**.

[![Sơ đồ khối board cầu H](docs/images/block_diagram.png)](docs/images/block_diagram.pdf)

| | Khối | Vai trò |
| --- | --- | --- |
| 1 | Nguồn vào | Nguồn lab 24 V; baseline cũ dùng pack 4S của [BMS](../02_Battery_Management_System/README.md) |
| 2 | Nguồn | Cầu chì, TVS, ideal diode, tụ bulk, nguồn phụ, mạch hãm |
| 3 | Cầu H | 4 MOSFET CSD18540Q5B, shunt 20 mΩ (tạm) |
| 4 | Gate driver | DRV8701E lái 4 gate, khuếch đại dòng và giới hạn dòng theo VREF |
| 5 | MCU | Board STM32F407VET6 rời, cấp PWM, đọc dòng và encoder |

**Baseline công suất tham chiếu**

| Điện áp | Dòng liên tục | Giới hạn dòng | PWM |
| :---: | :---: | :---: | :---: |
| 9–26 V | 10 A | 20 A, tối đa 2 s | 20 kHz |

[![PCB Rev A](docs/images/pcb_3d_top.png)](docs/design.md#pcb-rev-a)

- [Động cơ DC: các chế độ chạy và thông số cần biết](docs/dc_motor_basics.md)
- [Thiết kế: linh kiện, các sheet KiCad, quy tắc đi PCB](docs/design.md)
- [Board mẫu: schematic, layout, ảnh](reference/README.md)
- Báo cáo đầy đủ từ lý thuyết đến PCB: [PDF](docs/report/DC_Motor_Controller_Report.pdf), [Word](docs/report/DC_Motor_Controller_Report.docx)

**Prototype 12 V:** dùng Pololu #4885 làm motor tham chiếu cho mô hình cửa gió. Xem [danh sách linh kiện demo](docs/design.md#linh-kiện-cho-prototype-12-v). Bảng công suất trên là baseline dùng maxon RE 40; hình là bản 24 V.

Trạng thái: đã vẽ xong schematic ([PDF](docs/images/schematic.pdf), [KiCad](hardware/)), ERC 0 lỗi; đã có [BOM](docs/data/bom.csv). [PCB Rev A](docs/design.md#pcb-rev-a) 100 × 70 mm, 4 lớp đã đi dây, DRC 0 lỗi, có [file gia công](hardware/fab/). Chưa mô phỏng, chưa đo, chưa đặt gia công. Cần xác nhận motor trong lab.
