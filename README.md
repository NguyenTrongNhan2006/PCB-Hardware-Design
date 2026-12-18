# PCB-Hardware-Design

**Nguyễn Trọng Nhân** · cập nhật 18/12/2026

Các project thiết kế PCB, mỗi thư mục là một board. Ba board tạo thành một hệ: pack 4S có BMS cấp nguồn cho bộ điều khiển motor, và cả hai được điều khiển hoặc giám sát bởi STM32F407 devkit.

| Project | Board | Công cụ | Trạng thái | Tài liệu |
|---|---|---|---|---|
| [01_DC_Motor_Controller](01_DC_Motor_Controller/README.md) | H-bridge DRV8701E, 10 A / ICHOP 20 A, 9–26 V | Altium Designer (dự kiến) | Pre-schematic Rev B · chờ chốt motor thật | [Sơ đồ khối](01_DC_Motor_Controller/docs/pdf/Block_Diagram.pdf) · [Concept review](01_DC_Motor_Controller/docs/pdf/Concept_Review.pdf) · [Requirements](01_DC_Motor_Controller/docs/requirements.md) |
| [02_Battery_Management_System](02_Battery_Management_System/README.md) | BMS 4S2P, BQ76952, FET high-side, 10 A | Altium Designer (dự kiến) | Pre-schematic Rev B · chờ chốt cell/pack | [Sơ đồ khối](02_Battery_Management_System/docs/pdf/Block_Diagram.pdf) · [Concept review](02_Battery_Management_System/docs/pdf/Concept_Review.pdf) · [Requirements](02_Battery_Management_System/docs/requirements.md) |
| [03_STM32F407VET6devkit_CAN](03_STM32F407VET6devkit_CAN/README.md) | STM32F407 devkit A56, CAN, 50 × 50 mm, 4 lớp | KiCad 10.0.8 | Hoàn thành schematic + routing (DRC/ERC 0) · chưa test bo thật | [Báo cáo](03_STM32F407VET6devkit_CAN/docs/README.md) · [Sơ đồ khối](03_STM32F407VET6devkit_CAN/docs/pdf/Block_Diagram_A56.pdf) · [Schematic](03_STM32F407VET6devkit_CAN/docs/pdf/Schematic_A2.pdf) |

## Liên kết giữa các board

| Từ | Sang | Thông số ràng buộc |
|---|---|---|
| 02 BMS | 01 Motor | Bus 10,0–16,8 V; OCD1 27–33 A phải lớn hơn tải đỉnh 21,7 A; dòng regen ≤ 5 A phải nhỏ hơn OCC min 7,9 A |
| 01 Motor | 02 BMS | Tụ bulk 660 µF → cần predischarge 47 Ω (không có thì inrush ≈ 312 A) |
| 03 Devkit | 01, 02 | Header 3,3 V: PWM, DAC, ADC, GPIO (01); I²C, ALERT, CFETOFF/DFETOFF (02) |

## Cấu trúc một project

```
<project>/
├── README.md        tổng quan: trạng thái, số liệu chính, sơ đồ khối, link
├── docs/            concept, requirements, calculations, references, datasheets
│   ├── data/        input_data.csv (đầu vào có nguồn) · calc_results.json
│   ├── images/      block_diagram.svg (sơ đồ khối chỉnh sửa được) · hình
│   └── pdf/         Block_Diagram.pdf (A4) · Concept_Review.pdf
├── scripts/         phép tính và build tài liệu (01, 02)
├── hardware/        project ECAD (có khi bắt đầu schematic; 03 đã có)
└── bom/             BOM (03 đã có)
```

`tools/` chứa các module dùng chung để vẽ sơ đồ khối (`blockdiag.py`) và build PDF (`docbuild.py`). Datasheet của nhà sản xuất không lưu trong repo; mỗi project ghi link, revision và SHA-256 trong `docs/datasheets.md`.
