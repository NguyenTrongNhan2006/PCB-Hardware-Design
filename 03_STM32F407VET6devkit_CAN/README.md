# STM32F407 DEVKIT

**Nguyễn Trọng Nhân** · A58 · 02/01/2027 · KiCad 10

Bo mạch thực hành thu thập dữ liệu cảm biến và giao tiếp CAN giữa STM32F407 và Raspberry Pi. Hai biến trở giả lập tín hiệu nhiệt độ khí nạp (IAT) và áp suất đường ống nạp (MAP). Thiết kế hỗ trợ hiển thị trên OLED và lưu dữ liệu kèm thời gian vào Flash.

**Đã hoàn thành schematic và routing PCB.** A58 là A56 với ba tụ được dời: C4 ra khỏi vùng ST-LINK, C40 về sát U12, C37 về phía U11.

| Lỗi DRC | Cảnh báo DRC | Kết nối hở | Sai khác schematic–PCB | Vi phạm ERC |
|:---:|:---:|:---:|:---:|:---:|
| 0 | 0 | 0 | 0 | 0 |

**Tài liệu học:** [PDF 72 trang](docs/report/STM32F407_Devkit_CAN_Report.pdf) · [Lý thuyết bằng hình](docs/devkit_basics.md) · [Cách bố trí và đi dây](docs/layout.md)

[Báo cáo thiết kế](docs/README.md) · [Sơ đồ khối PDF](docs/pdf/Block_Diagram_A56.pdf) · [Schematic A2](docs/pdf/Schematic_A2.pdf) · [BOM Excel](bom/STM32F407_DEVKIT_BOM.xlsx) · [Đặt board](docs/layout.md#6-đặt-board-ở-jlcpcb)

## Bố trí linh kiện

![Hai mặt PCB với vị trí OLED, ST-LINK, CAN, nguồn, RTC, SWD và hai ngõ vào analog](docs/images/A56_Layout.png)

PCB **50 × 50 mm**, 4 lớp, 117 footprint và 4 lỗ bắt vít M2. OLED, nút nhấn và LED nằm ở mặt trước. Pin CR2032 và hai biến trở nằm ở mặt sau để thuận tiện khi thay pin và điều chỉnh tín hiệu. Hình chụp ở bản A56; A58 chỉ khác [vị trí ba tụ](docs/layout.md#4-ba-tụ-đã-dời).

[Mặt trước](docs/images/A56_Front.png) · [Mặt sau](docs/images/A56_Back.png) · [Đường đồng CAN](docs/images/A56_CAN.png) · [Bảng LED](docs/reports/LED_status.csv)

## Kiến trúc hệ thống

[![Sơ đồ khối nguồn, ngoại vi STM32 và hai node CAN](docs/images/Block_Diagram_A56.svg)](docs/pdf/Block_Diagram_A56.pdf)

- **Thu thập dữ liệu.** STM32F407VET6 đọc BMP280, TMP102 và RTC DS3231 qua I²C1. RV1 và RV2 đưa tín hiệu analog vào ADC qua mạch lọc RC.
- **Hiển thị và lưu trữ.** OLED qua buffer SN74LVC541A và Flash W25Q32JV dùng chung SPI1 với hai tín hiệu chọn chip riêng. Pin CR2032 duy trì thời gian cho RTC khi mất nguồn chính.
- **Giao tiếp CAN.** STM32 dùng CAN1 tích hợp. Raspberry Pi điều khiển MCP2515 qua SPI tại J4. Mỗi node có một SN65HVD230, cùng nối vào bus tại J3.
- **Nạp và debug.** STLINK-V3MODS trên bo kết nối qua TMUX1574. J2 cung cấp giao tiếp SWD ngoài.

## Lưu ý trước khi lắp

DRC sạch nhưng vẫn có tám điểm nên biết, xem [danh sách](docs/layout.md#5-nên-sửa-ở-bản-sau). Hai điểm đáng nhớ nhất:

- **CAN tối đa 500 kbps** ở node Raspberry Pi, vì Y2 là thạch anh 8 MHz.
- **Hàn và thử U1 trước khi gắn OLED**, vì màn hình che lên chip.

## Mở project

Tải toàn bộ repository và mở [STM32F407_DEVKIT.kicad_pro](hardware/STM32F407_DEVKIT.kicad_pro) trong thư mục `hardware/`. Giữ nguyên các thư mục thư viện và model đi kèm.

[Schematic KiCad](hardware/STM32F407_DEVKIT.kicad_sch) · [PCB KiCad](hardware/STM32F407_DEVKIT.kicad_pcb) · [Sơ đồ khối có thể chỉnh sửa](docs/images/Block_Diagram_A56.svg) · [DRC](docs/reports/DRC_A58.json) · [ERC](docs/reports/ERC.json)

Kết quả trên thuộc phạm vi kiểm tra thiết kế trong KiCad. Chưa thử nghiệm trên bo thực tế.
