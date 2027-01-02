# Báo cáo thiết kế PCB STM32F407 DEVKIT

**Nguyễn Trọng Nhân** · A58 · 02/01/2027 · KiCad 10

[Tổng quan](../README.md) · [Lý thuyết](devkit_basics.md) · [Bố trí và đi dây](layout.md) · [PDF tài liệu học](report/STM32F407_Devkit_CAN_Report.pdf) · [Sơ đồ khối A4](pdf/Block_Diagram_A56.pdf) · [Schematic A2](pdf/Schematic_A2.pdf) · [PCB](../hardware/STM32F407_DEVKIT.kicad_pcb) · [BOM](../bom/STM32F407_DEVKIT_BOM.xlsx)

## Kết quả

**A56 đã hoàn thành routing.** Cả 10 net từng bị tách thành hai nhóm pad ở A43 nay chỉ còn một nhóm trên mỗi net. Đối chiếu 512 pad theo UUID xác nhận mọi kết nối có sẵn được giữ nguyên.

| Phiên bản | Lỗi DRC | Cảnh báo | Kết nối hở | Sai khác schematic–PCB | Vi phạm ERC |
|---|---:|---:|---:|---:|---:|
| A43 | 0 | 0 | 10 | 0 | 0 |
| A55 | 0 | 1 | 0 | 0 | 0 |
| A56 | 0 | 0 | 0 | 0 | 0 |
| A57 | 0 | 0 | 0 | 0 | 0 |
| **A58** | **0** | **0** | **0** | **0** | **0** |

- **A57:** C4 từ dưới module ST-LINK sang mặt sau, cạnh chân nguồn U4.
- **A58:** C40 về dưới bụng U12 và đổi từ 0805 sang 0603 (schematic, BOM đã sửa theo). C37 vào chỗ cũ của C40, phía U11.

114 footprint còn lại giữ nguyên vị trí. [Lý do và hình](layout.md#4-ba-tụ-đã-dời).

Bảng dưới là 10 net đã nối từ A43 tới A56.

| Nhóm | Net đã nối | Điểm kiểm tra |
|---|---|---|
| CAN1 | `CAN1_TX`, `CAN1_RX` | U1.82 ↔ U4.1 và U1.81 ↔ U4.4 |
| Cảm biến và RTC | `I2C1_SCL`, `I2C1_SDA`, `TEMP_ALERT` | U1 ↔ U2, U3, U14 trên I²C1. U3.3 nối U1.18 |
| Analog và clock | `IAT_ADC`, `OSC2` | U1.15 nối R7/C22. U11.7 nối Y2/C39 |
| Debug | `SWDIO`, `T_JCLK/T_SWCLK`, `Base` | U1.72, U9.4 và J2.2 cùng net. U10.13 nối U9.5. Q1.2 nối R17/R18 |

A56 gỡ đoạn `SWDIO` thừa dài 0,1816 mm trên `In2.Cu` gây cảnh báo ở A55. Không thay đổi schematic, vị trí 117 footprint, vùng cấm quanh Y1/Y2 hay quy tắc DRC.

[Đối chiếu pad theo net](reports/Connectivity_A56.csv) · [DRC A58](reports/DRC_A58.json) · [DRC A57](reports/DRC_A57.json) · [DRC A56](reports/DRC_A56.json) · [ERC JSON](reports/ERC.json) · [ERC dạng text](reports/ERC.rpt)

## PCB và nguồn

Bo 50 × 50 mm có bốn lỗ Ø2,2 mm ở bốn góc. [Hình bố trí hai mặt](images/A56_Layout.png) cho thấy vị trí đầu nối, giao diện người dùng và các khối chức năng.

| Lớp | Chức năng |
|---|---|
| F.Cu | Linh kiện mặt trước, tín hiệu và vùng GND |
| In1.Cu | Mặt phẳng GND tham chiếu, một vùng đồng liên tục và 0 track |
| In2.Cu | Phân phối nguồn và một phần đường tín hiệu |
| B.Cu | Linh kiện mặt sau, tín hiệu và vùng GND |

USB-C J5 cấp 5 V qua F1 và D1 tới `+5VP`. U5 tạo 3,3 V cho STM32 và ngoại vi. U6 và U8 cấp 3,0 V và 3,8 V cho khối OLED. J4 cấp `PI_3V3` riêng cho U11 và U12, dùng chung GND với STM32. Sau khi refill, 131 pad GND cùng một nhóm. Mỗi rail nguồn còn lại cũng có một nhóm pad liên thông.

## Hai node trên cùng bus CAN

U4 chuyển tín hiệu logic CAN1 của STM32 sang bus vi sai. Ở node Raspberry Pi, MCP2515 (U11) điều khiển U12. Hai transceiver cùng nối đến J3 qua `CAN_H` (chân 1) và `CAN_L` (chân 2). Chân 3 là GND. JP1 và JP2 cho phép đóng từng điện trở kết thúc 120 Ω tương ứng với R4 và R22.

![Đường đồng CAN_H và CAN_L trên F.Cu và B.Cu, cùng hướng nhìn](images/A56_CAN.png)

Đối chiếu với A43 xác nhận cả 121 track và via của cặp CAN giữ nguyên UUID, lớp và hình học. Hai net đã nối thêm ở khối CAN nằm giữa MCU và U4.

## Tái lập kiểm tra

Chạy trong thư mục `hardware/` với KiCad 10.0.8.

```sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o drc.json STM32F407_DEVKIT.kicad_pcb
kicad-cli sch erc --severity-all --format json -o erc.json STM32F407_DEVKIT.kicad_sch
```

Các báo cáo liệt kê phép kiểm tra ở mức Ignore trong `ignored_checks`. Project không có DRC/ERC exclusion. [BOM CSV](../bom/STM32F407_DEVKIT.csv) đã có mã LCSC cho mọi dòng cần JLCPCB lắp, nhưng ngày 02/01/2027 bốn dòng hết hàng và phải thay mã trước khi đặt: C1/C2/C30, LED D3/D6, LED D4/D7, U2. Hoạt động của nguồn, cảm biến, SWD và bus CAN cần được xác nhận trên bo thực tế.
