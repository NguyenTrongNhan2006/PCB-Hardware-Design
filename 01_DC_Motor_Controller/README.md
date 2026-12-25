# DC Motor Controller

Board cầu H điều khiển động cơ DC chổi than: đảo chiều, chỉnh tốc độ bằng PWM, giới hạn dòng, đo dòng. Vẽ schematic và PCB bằng **KiCad 10**.

[![Sơ đồ khối board cầu H](docs/images/block_diagram.png)](docs/images/block_diagram.pdf)

| | Khối | Vai trò |
| --- | --- | --- |
| 1 | Nguồn vào | Pack 4S của [BMS](../02_Battery_Management_System/README.md) hoặc nguồn 12/24 V |
| 2 | Bảo vệ và tụ bulk | Cầu chì, chống ngược cực, TVS; tụ gánh dòng xung của PWM |
| 3 | Cầu H | 4 MOSFET CSD18540Q5B, shunt 5 mΩ |
| 4 | Gate driver | DRV8701E lái 4 gate, khuếch đại dòng và giới hạn dòng theo VREF |
| 5 | MCU | [STM32F407 devkit](../03_STM32F407VET6devkit_CAN/README.md) cấp PWM, đọc dòng và encoder |

**Baseline công suất tham chiếu**

| Điện áp | Dòng liên tục | Giới hạn dòng | PWM |
| :---: | :---: | :---: | :---: |
| 9–26 V | 10 A | 20 A, tối đa 2 s | 20 kHz |

- [Động cơ DC: các chế độ chạy và thông số cần biết](docs/dc_motor_basics.md)
- [Thiết kế: linh kiện, các sheet KiCad, quy tắc đi PCB](docs/design.md)
- [Board mẫu: schematic, layout, ảnh](reference/README.md)

**Prototype 12 V:** dùng Pololu #4885 làm motor tham chiếu cho mô hình cửa gió. Xem [danh sách linh kiện demo](docs/design.md#linh-kiện-cho-prototype-12-v). Bảng công suất và hình trên mô tả baseline dùng maxon RE 40.

Trạng thái: đã chọn linh kiện chính cho pre-schematic. Cần xác nhận motor trong lab và số đo thực tế.
