# PCB-Hardware-Design

**Nguyễn Trọng Nhân** · KiCad 10

Ba board ghép thành một hệ: pin có BMS cấp nguồn cho board cầu H, STM32F407 devkit điều khiển cả hai.

| Project | Board | Trạng thái |
| --- | --- | --- |
| [01 DC Motor Controller](01_DC_Motor_Controller/README.md) | Cầu H 10 A, DRV8701E | Xong schematic và PCB, chưa mô phỏng và chưa đo |
| [02 Battery Management System](02_Battery_Management_System/README.md) | BMS 4S, BQ76952 | Đang chuẩn bị schematic |
| [03 STM32F407 devkit CAN](03_STM32F407VET6devkit_CAN/README.md) | Devkit 50 × 50 mm, 4 lớp | Xong schematic và PCB, chưa thử trên board thật. Có [PDF tự học](03_STM32F407VET6devkit_CAN/docs/report/STM32F407_Devkit_CAN_Report.pdf) |

| [![Cầu H](01_DC_Motor_Controller/docs/images/block_diagram.png)](01_DC_Motor_Controller/README.md) | [![BMS](02_Battery_Management_System/docs/images/block_diagram.png)](02_Battery_Management_System/README.md) |
| :---: | :---: |
| 01 · Cầu H | 02 · BMS |

Mỗi project gồm: `README.md` (tổng quan), `docs/` (kiến thức và thiết kế), `reference/` (board mẫu có hình), `scripts/` (tính toán và vẽ hình), `hardware/` (file KiCad, có khi bắt đầu vẽ).
