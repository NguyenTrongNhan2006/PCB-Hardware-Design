# 02_Battery_Management_System — Concept (pre-schematic, Rev B)

| Mục | Nội dung |
|---|---|
| Trạng thái | **Draft — chờ review và chốt phạm vi** (chưa vẽ schematic) |
| Ngày | Rev B 2026-12-18 · Rev A 2026-12-17 |
| Thay đổi Rev B | Chuyển sang cấu trúc `docs/` + `scripts/`; vẽ lại block diagram: PDSG chỉ song song DSG FET (trước đó vẽ bypass cả CHG và DSG), CHG FET phía cell, tách tải và charger, bỏ mũi tên fuse vô nghĩa |
| Tài liệu liên quan | [requirements.md](requirements.md) · [calculations.md](calculations.md) · [references.md](references.md) · [Block diagram](images/block_diagram.svg) · [PDF review](pdf/Concept_Review.pdf) |

## 1. Bài toán

Cần một BMS cho pack Li-ion nhỏ cấp nguồn cho `01_DC_Motor_Controller` (bus 9–17 V, 10 A continuous, 20 A ≤ 2 s). BMS phải: (1) giữ **mỗi cell** trong giới hạn datasheet về điện áp, dòng, nhiệt độ; (2) cắt tải/sạc tự động, không phụ thuộc firmware host; (3) đo đủ để host tính SOC và ghi log; (4) cân bằng cell; (5) xử lý đúng hai tương tác với motor controller mà BMS "thông thường" hay bỏ qua:

- **Inrush vào tụ bulk 660 µF** của motor controller: bật DSG FET trực tiếp → ≈ 300 A (C-09) → tự kích SCD. Cần predischarge.
- **Dòng regen** từ motor controller là dòng *sạc* đối với pack: phải nằm dưới OCC, và motor controller phải chịu được việc BMS chặn chiều sạc (CHG OFF).

## 2. Tình huống sử dụng

| Use case | Mô tả | Hệ quả thiết kế |
|---|---|---|
| UC-1 Sạc | Charger CC-CV ngoài 16.8 V, 3 A, cắt ở 100 mA | COV, OCC, UTC/OTC, balancing khi sạc |
| UC-2 Xả vào motor controller | 10 A continuous, 20 A ≤ 2 s (stall chop), regen ≤ 5 A | OCD1/OCD2 > tải đỉnh; OCC > regen |
| UC-3 Lỗi | Ngắn mạch ngõ ra, quá tải, quá nhiệt, cell yếu | SCD/OCD/OT/CUV tự cắt; ALERT báo host |
| UC-4 Bring-up an toàn | Dùng **cell simulator** (nguồn chính xác + chuỗi điện trở) trước khi gắn cell thật | Cho phép test ngưỡng COV/CUV không phá cell |
| UC-5 Lưu kho | Pack không dùng nhiều tuần | SHUTDOWN mode, I ≈ 1 µA |

## 3. Phạm vi prototype đầu tiên (rev A)

**Trong phạm vi**

- Pack tham chiếu **4S2P Molicel INR-18650-P28A** (8 cell), cell holder/nickel strip ngoài PCB.
- AFE **TI BQ76952** (monitor + protector), cấu hình từ host lúc khởi động (RAM), chưa ghi OTP.
- Protection FET **high-side back-to-back** (CHG + DSG) bằng CSD18540Q5B, predischarge PFET + 47 Ω.
- Shunt 2 mΩ low-side, 3 NTC 10 k, REG1 3.3 V cho pull-up.
- Passive balancing bằng FET nội của AFE.
- Header I2C + ALERT + CFETOFF/DFETOFF tới STM32F407 devkit (repo 03).

**Ngoài phạm vi rev A**

- Charger on-board (dùng charger ngoài CC-CV).
- Thuật toán SOC/SOH mức sản phẩm (host làm coulomb counting đơn giản để thử).
- Bảo vệ cấp 2 độc lập (secondary OV protector + chemical fuse qua chân FUSE) — xem D-05.
- CAN transceiver on-board, chứng nhận (IEC 62133-2, UN 38.3).

## 4. Điều kiện vận hành dự kiến

| Thông số | Giá trị | Loại |
|---|---|---|
| Điện áp pack | 10.0–16.8 V (nominal 14.4 V) | CALC (C-01) |
| Dòng xả | 10 A continuous; 20 A ≤ 2 s | TGT |
| Dòng sạc | 3.0 A CC, 16.80 V CV | TGT |
| Nhiệt độ cho phép sạc / xả (pack) | 5–45 °C / −15–50 °C (vùng vận hành) | TGT (trong giới hạn cell 0–60 / −40–60 °C) |
| Môi trường | Bàn lab, không quạt, pack hở | ASM |

## 5. Kiến trúc đề xuất

Xem [images/block_diagram.svg](images/block_diagram.svg) (bản PDF: [pdf/Block_Diagram.pdf](pdf/Block_Diagram.pdf); nguồn: `scripts/build_block_diagram.py`).

```
BAT+ ─[B-02 F1]─[B-05 Q1 CHG]─┬─[B-05 Q2 DSG]─┬─ PACK+ ─┬─ motor controller (01)
   (cell stack top)            └─[B-06 PDSG]──┘          └─ charger CC-CV
                              PFET + 47 Ω song song Q2 (BQ76952 Fig. 16-1, p.66)
BAT− ←──────────────────────── [B-07 R_sense 2 mΩ] ←──────── PACK−
cell taps → [B-04 RC 20 Ω / 0.1 µF] → [B-03 BQ76952] ← SRP/SRN (B-07), PACK/LD, TS (B-08)
                                        CHG/DSG/PDSG gate → Q1/Q2/PDSG ; I2C/ALERT ⇄ [B-10] ⇄ STM32F407 devkit
```

| Lựa chọn | Giá trị | Lý do |
|---|---|---|
| AFE | **TI BQ76952** | 3–16S (dùng 4S, chừa đường lên 5–16S), protection tự động không cần host, high-side NFET driver tích hợp (charge pump 11 V), ADC cell ±10 mV (0–60 °C), coulomb counter ±200 mV, balancing nội, PDSG/PCHG, 3 TS + chân đa năng |
| Vị trí FET | **High-side** | Giữ PACK− = BAT− (GND chung) → host, motor controller, charger dùng chung mass; low-side switching làm "trôi" GND tải khi FET OFF, gây lỗi giao tiếp và dòng ngược qua đường tín hiệu |
| Cấu hình FET | Series CHG + DSG (back-to-back) | Chặn được độc lập chiều sạc (COV/OCC/OTC) và chiều xả (CUV/OCD/SCD/OTD) |
| Cell | Molicel P28A 4S2P | Datasheet chính thức có đủ giới hạn; 35 A max/cell → dùng 14 % ở 10 A pack (C-03) |
| Shunt | 2 mΩ | ±100 A đo được; OCC 20 mV/OCD 60–80 mV nằm trong vùng accuracy ±4–5 mV (C-05, C-07) |

## 6. Phương án thay thế và đánh đổi

| Tiêu chí | **A. BQ76952 + host (chọn)** | B. AFE 3–5S low-side thế hệ cũ (ví dụ họ BQ7692x) + host | C. Protector độc lập không MCU (ví dụ họ BQ7790x) |
|---|---|---|---|
| Bảo vệ tự động không cần host | Có (cấu hình được, autonomous recovery — B2 §11, B3 §5.2) | Có ở mức phần cứng, recovery do host (cần xác minh) | Có, ngưỡng cố định theo biến thể (cần xác minh) |
| Đo cell / dòng / SOC | Có (ADC + CC) | Có | Không |
| Vị trí FET | High-side tích hợp (B2 p.69) | Low-side (cần xác minh) | Low-side (cần xác minh) |
| Độ phức tạp cấu hình | Cao (data memory lớn, TRM 207 tr.) | Trung bình | Thấp |
| Giá trị cho project | Cao — học đủ chuỗi monitor/protect/balance | Trung bình | Thấp — không có dữ liệu cho host |

Cột B và C mô tả **định tính**; chưa trích số liệu datasheet cho các họ này (không cần cho quyết định vì yêu cầu high-side + autonomous đã loại B và C). Nếu review muốn xét lại, phải bổ sung datasheet vào `references.md` và `datasheets.md`.

**Rủi ro của A:** cấu hình nằm trong RAM → sau POR, AFE chạy với giá trị mặc định cho đến khi host ghi cấu hình; phải bảo đảm FET không được bật trước khi cấu hình xong (D-04). Về lâu dài: ghi OTP.

## 7. Công cụ dự kiến

| Giai đoạn | Công cụ | Vai trò |
|---|---|---|
| Tính toán | Python 3 (`scripts/calc_bms.py`) | Nguồn duy nhất cho số CALC: ngưỡng, lượng tử hóa, accuracy band, nhiệt, predischarge, balancing |
| Mô phỏng | LTspice | Turn-off DSG khi SCD với L dây pack 0.5–1 µH (spike VDS), predischarge vào 660 µF, RC lọc cell input |
| Cấu hình AFE | TI BQStudio + BQ76952EVM (nếu có) hoặc host STM32 | Thử data memory (ngưỡng, delay, recovery) trước khi chốt; xuất cấu hình cho firmware |
| Thiết kế | Altium Designer | Schematic, PCB (Kelvin cho shunt, khoảng cách VC lines, đồng cho FET) |
| Firmware | STM32CubeIDE (devkit repo 03) | I2C driver, ghi cấu hình lúc boot, log, coulomb counting |
| Đo kiểm | Cell simulator (PSU chính xác + chuỗi điện trở), DMM 6½ digit, electronic load CC, PSU CC-CV, scope + current probe, thermocouple/thermal camera, buồng nhiệt hoặc heat gun/peltier cho NTC | Kiểm chứng ngưỡng, accuracy, fault response (§6 của spec) |

## 8. Quyết định mở (tóm tắt)

Chi tiết: [requirements.md §8](requirements.md#8-quyết-định-mở-và-giả-định-ảnh-hưởng-lớn).

- **D-01** Cell và cấu hình pack thật (4S2P P28A là baseline).
- **D-02** Dòng xả continuous 10 A (giới hạn bởi tự gia nhiệt cell, C-04) — có cần nhiều hơn?
- **D-03** COV 4.2504 V (biên 14 mV với charger ±0.5 %) hay 4.301 V.
- **D-04** Cấu hình AFE: RAM-at-boot (rev A) hay OTP; chính sách FET mặc định khi chưa cấu hình.
- **D-05** Có thêm bảo vệ cấp 2 độc lập (secondary OV + fuse) ở rev A không.
- **D-06** Cách ly I2C host (isolator) hay GND chung.
