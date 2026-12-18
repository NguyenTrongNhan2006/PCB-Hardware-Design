# 02_Battery_Management_System — Requirements Specification (pre-schematic, Rev B)

| Mục | Nội dung |
|---|---|
| Trạng thái tài liệu | **Draft for review** — chưa chốt; không bắt đầu schematic trước khi đóng các mục §8.1 |
| Ngày | Rev B 2026-12-18 (cấu trúc + block diagram) · Rev A 2026-12-17 |
| Nguồn số liệu | [`data/input_data.csv`](data/input_data.csv) (IN-xx) · [`data/calc_results.json`](data/calc_results.json) (C-xx) |
| Block diagram | [`images/block_diagram.svg`](images/block_diagram.svg) · [`pdf/Block_Diagram.pdf`](pdf/Block_Diagram.pdf) |

## 1. Mục đích và phạm vi

Yêu cầu định lượng cho BMS pack 4S2P Li-ion cấp nguồn cho `01_DC_Motor_Controller`. Phạm vi, use case, kiến trúc: [`concept.md`](concept.md).

## 2. Quy ước

ID: `REQ-<nhóm>-<số>`. Nhóm: PCK (pack/cell), ELE (điện), MEA (đo lường), PRT (ngưỡng bảo vệ), BAL (cân bằng), FLT (phản ứng lỗi/phục hồi), IF (giao tiếp/cơ khí).

| Loại | Ý nghĩa |
|---|---|
| SRC | Trích trực tiếp từ datasheet/TRM đã đọc (có trang) |
| CALC | Kết quả `calc_bms.py` (C-xx) |
| TGT | Mục tiêu/ngưỡng đề xuất cho pack (quyết định thiết kế) |
| ASM | Giả định chưa có nguồn/đo |
| TBD | Chưa xác định |

Trạng thái: `Proposed` · `Confirm` (phải xác nhận **trước schematic**) · `Open` · `Info`. Mọi phép tính hiện ở mức *Calculated (script, bậc 1)*; **chưa mô phỏng, chưa đo**.

## 3. Cell tham chiếu và cấu hình pack

Cell chưa được cung cấp → baseline **Molicel INR-18650-P28A** (datasheet chính thức của nhà sản xuất, đọc trực tiếp; B1). Cấu hình **4S2P** để bus 10.0–16.8 V khớp dải VM của motor controller và dòng 10 A chỉ dùng 14 % định mức xả của cell.

## 4. Giới hạn cell (datasheet) và ngưỡng vận hành đề xuất cho pack

Bảng này tách **giới hạn tuyệt đối của cell** (không được vượt) khỏi **vùng vận hành** và **ngưỡng bảo vệ phần cứng** của pack. Mọi ngưỡng bảo vệ nằm *bên trong* giới hạn cell, kể cả khi tính accuracy của AFE.

| Thông số | Giới hạn cell (B1) | Vùng vận hành pack đề xuất (TGT) | Ngưỡng bảo vệ phần cứng (AFE) | Biên worst-case |
|---|---|---|---|---|
| Điện áp sạc | 4.2 V (CC-CV) | Charger CV 4.200 V/cell ±0.5 % (16.80 V pack, ASM) | COV 4.2504 V (code 84), ±15 mV | COV min 4.235 V − charger max 4.221 V = **+14 mV** (C-06) |
| Điện áp xả cuối | 2.5 V | Host soft cut 3.00 V/cell (khi có tải) | CUV 2.5300 V (code 50), ±15 mV | CUV min 2.515 V − 2.5 V = **+15 mV** (C-06) |
| Dòng sạc | 2.8 A chuẩn, 8.4 A max /cell | 1.5 A/cell (3 A pack) | OCC 7.9–12.1 A pack = 3.95–6.05 A/cell | 6.05 < 8.4 A/cell (C-07) |
| Dòng xả | 35 A max /cell | 5 A/cell continuous, 10 A/cell ≤ 2 s | OCD1 27–33 A, OCD2 37–43 A, SCD 84–116 A (pack) | OCD2 max 21.5 A/cell < 35 A; SCD chỉ tồn tại ≤ ~60 µs + t_off |
| Nhiệt độ sạc (ambient) | 0–60 °C | 5–45 °C | UTC 2 °C / OTC 50 °C | 2 K và 10 K bên trong giới hạn cell |
| Nhiệt độ xả (ambient) | −40–60 °C | −15–50 °C | UTD −20 °C / OTD 55 °C | 5 K bên dưới 60 °C |

Ghi chú: giới hạn nhiệt của B1 là **nhiệt độ môi trường**; NTC đo **bề mặt cell** (thường cao hơn ambient khi xả) → dùng ngưỡng chặt hơn là có chủ ý.

## 5. Bảng requirements

### 5.1 Pack và cell (PCK)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng (phương pháp → pass/fail) |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-PCK-01 | Cấu hình pack | – | – | 4S2P | – | – | 8 × INR-18650-P28A (B1) | TGT | Confirm (D-01) | Review |
| REQ-PCK-02 | Điện áp pack | V | 10.0 | 14.4 | 16.8 | Không tải, cân bằng | C-01 (4 × 2.5 / 3.6 / 4.2 V, IN-03…05) | CALC | Info | T-01 |
| REQ-PCK-03 | Dung lượng pack | Ah | 5.4 | 5.6 | – | 23 °C, CC-CV 2.8 A, xả tới 2.5 V | C-02 (IN-01) | CALC | Info | T-06: xả 3 A tới CUV, đo Ah ≥ 5.4 |
| REQ-PCK-04 | Năng lượng pack | Wh | 76.5 | 82.4 | – | như trên | C-02 (IN-02) | CALC | Info | T-06 |
| REQ-PCK-05 | Ghép cặp cell song song | mV / mΩ | – | – | 10 / 2 | Trước khi hàn | Chia dòng đều là giả định của C-03 | ASM | Proposed | Đo OCV và IR từng cell trước lắp |

### 5.2 Điện (ELE)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-ELE-01 | Dòng xả continuous | A | – | – | 10 | Xả hết dung lượng, Ta ≤ 25 °C, không quạt | C-04: ΔT cell ≈ 24 K (đoạn nhiệt) → ~49 °C; 15 A → ~62 °C (vượt) | CALC + TGT | Confirm (D-02) | T-05: xả 10 A tới CUV, T cell ≤ 50 °C |
| REQ-ELE-02 | Dòng xả đỉnh | A | – | – | 20 | ≤ 2 s (stall chop motor controller) | Motor controller REQ-OUT-02/05; C-08 FET Tj 95 °C | TGT | Proposed | T-04: xung 20 A/2 s → không trip |
| REQ-ELE-03 | Dòng sạc CC (charger ngoài) | A | – | 3.0 | 3.0 | CV 16.80 V, term. 100 mA | 54 % dòng chuẩn cell (C-03); term. = 2 × 50 mA (IN-14) | TGT | Proposed | T-02 |
| REQ-ELE-04 | Dòng regen cho phép từ tải | A | – | – | 5 | Khi CHG ON | < OCC min 7.9 A (C-07) | TGT | Confirm (cùng D-04 của project 01) | T-04 |
| REQ-ELE-05 | Sụt áp đường công suất BMS (FET × 2 + shunt) | mV | – | – | 90 | 10 A, FET nóng | 10 A × (2 × 3.41 + 2) mΩ = 88 mV (C-08, C-05) | CALC | Info | T-05 |
| REQ-ELE-06 | MOSFET CHG/DSG: VDS / VGS | V | 40 / – | – | – / 20 | – | Cần 5–10 V/cell (B2 p.69) = 20–40 V; gate 10–13 V (IN-38) < ±20 V (IN-47) | SRC + CALC | Info | Review |
| REQ-ELE-07 | Tj FET CHG/DSG | °C | – | 54 | 125 | 10 A cont; 95 °C ở 20 A ≤ 2 s | C-08 (1 FET/vị trí, RθJA 40 °C/W giả định) | CALC | Proposed | T-05: T_case ≤ 80 °C |
| REQ-ELE-08 | Predischarge trước khi bật DSG | ms | 100 | – | – | C_load 660 µF, 16.8 V | C-09: inrush không predischarge ≈ 312 A > SCD; 47 Ω → 0.36 A, τ = 31 ms, 3τ = 93 ms | CALC | Proposed | T-03: inrush đo ≤ 1 A, không SCD |
| REQ-ELE-09 | Điện trở predischarge: định mức xung | J / W | 0.093 / 6.0 | – | – | Mỗi lần bật | C-09 (E = ½CV², P_peak = V²/R) | CALC | Proposed | Review datasheet điện trở (pulse rating) |
| REQ-ELE-10 | Shunt dòng | mΩ / W | – / 3 | 2 / – | – | 1 %, Kelvin | C-05: ±100 A đo được, 0.2 W @10 A, 0.8 W @20 A | CALC + TGT | Proposed | Review |
| REQ-ELE-11 | Fuse chính (cell-side) | A | 30 | – | – | Slow; I²t > sự kiện SCD, chảy ở ngắn mạch cell-side | Part TBD | TBD | Confirm | Review I²t |
| REQ-ELE-12 | Dòng tĩnh AFE (NORMAL / SLEEP / SHUTDOWN) | µA | – | 286 / 41 / 1 | – / – / 3.1 | Không tính host | B2 §7.5 p.10–11 (IN-40…42); C-11 | SRC | Info | T-07: đo dòng BAT |

### 5.3 Đo lường (MEA)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-MEA-01 | Sai số đo điện áp cell | mV | −10 | – | 10 | 0–60 °C, sau board offset calibration; ±5 mV ở 25 °C | B2 p.10 §7.3 (IN-17, IN-18) | SRC | Info | T-01: cell simulator 2.5/3.6/4.2 V vs DMM 6½ digit |
| REQ-MEA-02 | Dải đo dòng pack | A | −100 | – | 100 | R_sense 2 mΩ | ±200 mV (IN-32); C-05 | CALC | Proposed | T-02/T-05 |
| REQ-MEA-03 | Sai số đo dòng sau hiệu chuẩn | % | – | – | ±1 | 1–20 A, 25 °C | Mục tiêu; phụ thuộc shunt 1 % + hiệu chuẩn gain (B2 §10.10) | TGT | Proposed | T-05 vs shunt chuẩn |
| REQ-MEA-04 | Nhiệt độ cell (2 NTC) + FET/shunt (1 NTC) + nội AFE | °C | −20 | – | 85 | NTC 10 k, pull-up nội 18 k (14.4–21.6 kΩ) | B2 p.18 §7.23 (IN-39); part NTC TBD | SRC + TBD | Confirm | T-08: so với thermocouple, sai số ≤ ±2 °C (TGT) |
| REQ-MEA-05 | Đo PACK và LD (phát hiện charger/tải) | V | 0 | – | 80 | Accuracy ±0.5 V | B2 p.10 §7.3 | SRC | Info | T-03 |

### 5.4 Ngưỡng bảo vệ (PRT) — cấu hình AFE đề xuất

| ID | Bảo vệ | Ngưỡng nominal | Dải trip (accuracy) | Delay | FET cắt | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|
| REQ-PRT-01 | COV | 4.2504 V/cell (code 84) | 4.235–4.265 V | 1 s | CHG | C-06; step 50.6 mV, ±15 mV (IN-19/20); delay 10–6753 ms (IN-23) | CALC + TGT | Confirm (D-03) | T-01: cell simulator ramp → trip trong dải, delay 1 s ±10 % |
| REQ-PRT-02 | CUV | 2.5300 V/cell (code 50) | 2.515–2.545 V | 2 s | DSG | C-06 (IN-21/22) | CALC + TGT | Proposed | T-01 |
| REQ-PRT-03 | OCC | 20 mV → 10 A pack | 7.9–12.1 A | 100 ms | CHG | C-07 (IN-27, IN-29) | CALC + TGT | Proposed | T-02: PSU bơm dòng sạc 6 / 13 A → không trip / trip |
| REQ-PRT-04 | OCD1 | 60 mV → 30 A | 27.2–32.8 A | 100 ms | DSG | C-07 (IN-28, IN-30); > tải đỉnh 21.7 A | CALC + TGT | Proposed | T-04: e-load 25 A → không trip; 35 A → trip |
| REQ-PRT-05 | OCD2 | 80 mV → 40 A | 37.1–42.9 A | 20 ms | DSG | C-07 | CALC + TGT | Proposed | T-04 |
| REQ-PRT-06 | SCD | 200 mV → 100 A | 84–116 A | 60 µs | DSG | C-07; SCD ±15 % (IN-25), delay 15–450 µs (IN-26); < IDM 400 A (IN-49) | CALC + TGT | Proposed | T-04: ngắn mạch có kiểm soát (pack giảm số cell/PSU) + scope VDS |
| REQ-PRT-07 | OTC / UTC (sạc) | 50 °C / 2 °C | ±NTC accuracy (TBD) | 2 s | CHG | §4; cell 0–60 °C (IN-11) | TGT | Proposed | T-08 |
| REQ-PRT-08 | OTD / UTD (xả) | 55 °C / −20 °C | ±NTC accuracy (TBD) | 2 s | DSG | §4; cell −40–60 °C (IN-12) | TGT | Proposed | T-08 |
| REQ-PRT-09 | OTF (FET/shunt NTC) | 100 °C | TBD | 2 s | CHG + DSG | Giữ Tj FET < 125 °C | TGT | Proposed | T-08 |
| REQ-PRT-10 | Host watchdog | – | – | 5 s | Theo cấu hình | B3 §5.2.16 p.45; giá trị như ví dụ B2 Table 16-1 | TGT | Proposed | T-09: ngừng I2C → fault sau 5 s |
| REQ-PRT-11 | Body diode protection (series FET) | TBD mA | – | – | CHG/DSG tự bật lại | B3 §5.2.2 p.33: bật FET đang OFF khi dòng qua body diode > ngưỡng | SRC + TBD | Proposed | T-03 |

### 5.5 Cân bằng (BAL)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-BAL-01 | Phương pháp | – | – | Passive, FET nội AFE, autonomous | – | Khi sạc và relax | B2 §15 p.63; B3 §8 | SRC | Proposed | – |
| REQ-BAL-02 | Dòng cân bằng | mA | 48.8 | 61.8 | 76.4 | 4.2 V, R_C = 20 Ω, R_CB 15–46 Ω | C-10; abs max 100 mA (IN-34) | CALC | Proposed | T-06: đo dòng tap |
| REQ-BAL-03 | Số cell cân bằng đồng thời | cell | – | – | 2 | Không kề nhau (1+3 / 2+4) | Giới hạn nhiệt die: +14.6 K (C-10) | CALC + TGT | Proposed | T-06: nhiệt AFE ≤ +20 K |
| REQ-BAL-04 | Ngưỡng bắt đầu cân bằng (Min Delta / Min Cell V) | mV / V | – | 20 / 3.9 | – | Khi sạc | Đề xuất; phạm vi tham số xem B3 §8 data memory | TGT | Proposed | T-06: chênh lệch cuối sạc ≤ 10 mV (cần cho biên COV) |
| REQ-BAL-05 | Thời gian cân bằng 2 % dung lượng | h | – | 2.1 | – | Duty ≈ 0.86 | C-10 | CALC | Info | T-06 |

### 5.6 Phản ứng lỗi và điều kiện phục hồi (FLT)

| ID | Lỗi | Phản ứng | Điều kiện phục hồi (đề xuất) | Cơ chế AFE (nguồn) | Trạng thái |
|---|---|---|---|---|---|
| REQ-FLT-01 | COV | CHG OFF, ALERT; DSG vẫn ON (cho phép xả) | Max cell < 4.2504 − 0.10 = 4.150 V trong Recovery:Time (đề xuất 3 s); COVL latch sau 3 lần/giờ → host reset | COV_HYS 100 mV–1 V, step 50 mV (B3 §5.2.4 p.35) | Proposed |
| REQ-FLT-02 | CUV | DSG OFF, ALERT; CHG ON (cho phép sạc; body diode protection bật DSG khi có dòng sạc) | Min cell > 2.53 + 0.50 = 3.03 V trong Recovery:Time; host chỉ cho phép xả lại khi đã phát hiện sạc (tránh dao động do cell hồi áp) | CUV_HYS (B3 §5.2.5 p.37); body diode (B3 §5.2.2) | Proposed |
| REQ-FLT-03 | OCC | CHG OFF | Có dòng xả hoặc PACK < BAT trong Recovery:Time | B3 §5.2.7 p.40 | Proposed |
| REQ-FLT-04 | OCD1 / OCD2 | DSG OFF | Dòng sạc ≥ OCD Recovery Threshold trong Recovery:Time, hoặc host gửi lệnh sau khi xác nhận tải đã ngắt; OCDL latch sau 3 lần | B3 §5.2.8 p.41 | Proposed |
| REQ-FLT-05 | SCD | DSG OFF trong ≤ ~60 µs + t_off FET | Tự phục hồi sau SCD:Recovery Time (đề xuất 5 s); SCDL latch sau 2 lần → chỉ phục hồi khi load detect báo tải ngắt hoặc host lệnh | B3 §5.2.6 p.38; load detect §5.2.18 p.46 | Proposed |
| REQ-FLT-06 | OTC/UTC/OTD/UTD/OTF | FET tương ứng OFF | Nhiệt độ quay lại 5 K bên trong ngưỡng trong Recovery:Time | B3 §5.2.9–5.2.11 p.43 | Proposed |
| REQ-FLT-07 | Mất giao tiếp host | Theo host watchdog | Host giao tiếp lại | B3 §5.2.16 | Proposed |
| REQ-FLT-08 | Sau POR / AFE chưa được host cấu hình | CHG và DSG **OFF** cho tới khi host ghi xong cấu hình và kiểm tra CRC/đọc lại | Host hoàn tất cấu hình | Cơ chế cụ thể (FET_EN, OTP) — D-04 | Confirm (D-04) |
| REQ-FLT-09 | Tác động lên motor controller | Khi DSG OFF: VM sụt về 0 → motor controller UV (REQ-PROT-01 của project 01). Khi CHG OFF: dòng regen bị chặn → motor controller phải brake + TVS (REQ-PROT-02/06 của project 01) | – | – | Info |

### 5.7 Giao tiếp và cơ khí (IF)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-IF-01 | Host bus | kHz | – | 100 | 400 | I2C, pull-up lên REG1 3.3 V | B2 p.1 (I2C 400 kHz, SPI, HDQ); part BQ76952 mặc định I2C, CRC off, REG1 off (B2 p.4) | SRC | Info | T-09 |
| REQ-IF-02 | Tín hiệu header | – | – | SCL, SDA, ALERT, CFETOFF, DFETOFF, RST_SHUT, 3V3, GND | – | 3.3 V | B2 pin functions §6 | SRC | Confirm (D-06) | Review pin map devkit |
| REQ-IF-03 | REG1 | V / mA | – | 3.3 / – | – / 45 | BREG NPN | B2 §16.2.2 p.69 | SRC | Info | T-07 |
| REQ-IF-04 | Cell input filter | Ω / µF | 20 / 0.1 | 20 / 0.1 | 100 / 1 | VC0–VC4 | B2 p.9 §7.3 (IN-35, IN-36) | SRC + TGT | Proposed | Review |
| REQ-IF-05 | Nối chân VC không dùng (5…16) | – | – | Ngắn mạch với chân kề | – | 4S | B2 §10.1.2 p.35–36, Fig. 10-2; mapping chính xác chốt khi vẽ schematic | SRC + TBD | Confirm | Review với BQ76952EVM user guide |
| REQ-IF-06 | Connector pack / balance | A | 30 | – | – | – | Ứng viên XT60 (chưa xác minh), JST-XH 5 pin cho tap | TBD | Confirm | Review |

## 6. Truy vết block diagram ↔ requirements

| Block | Tên | Requirements |
|---|---|---|
| B-01 | Cell stack 4S2P | PCK-01…05, ELE-01, ELE-03 |
| B-02 | Main fuse | ELE-11 |
| B-03 | AFE BQ76952 | MEA-01/05, PRT-01…11, BAL-01…05, FLT-01…08, ELE-12 |
| B-04 | Cell input filter | IF-04, IF-05, MEA-01 |
| B-05 | Protection FETs | ELE-05/06/07, PRT-11 |
| B-06 | Predischarge | ELE-08, ELE-09 |
| B-07 | Shunt 2 mΩ | ELE-10, MEA-02/03, PRT-03…06 |
| B-08 | NTC ×3 | MEA-04, PRT-07…09 |
| B-09 | REG1 3.3 V | IF-03 |
| B-10 | Host interface | IF-01, IF-02, PRT-10, FLT-07/08 |

## 7. Kế hoạch kiểm chứng

| Test | Mục đích | Thiết bị | Requirements |
|---|---|---|---|
| T-01 | Đo cell + COV/CUV bằng **cell simulator** (không dùng cell thật) | 4 nguồn chính xác hoặc PSU + chuỗi điện trở, DMM 6½ digit | MEA-01, PRT-01/02, FLT-01/02 |
| T-02 | Sạc, OCC | PSU CC-CV có current limit | ELE-03, PRT-03, FLT-03, MEA-02 |
| T-03 | Predischarge + bật DSG vào 660 µF; body diode | Tụ 660 µF, scope + current probe | ELE-08/09, PRT-11, MEA-05 |
| T-04 | OCD1/OCD2/SCD, xung 20 A/2 s, regen 5 A | Electronic load CC, công tắc ngắn mạch có fuse, scope VDS | ELE-02/04, PRT-04/05/06, FLT-04/05 |
| T-05 | Xả 10 A tới CUV: nhiệt cell/FET, sụt áp, accuracy dòng | E-load, thermocouple | ELE-01/05/07, MEA-03 |
| T-06 | Dung lượng, cân bằng | E-load 3 A, cell lệch có chủ ý 50 mV | PCK-03/04, BAL-02…05 |
| T-07 | Dòng tĩnh các mode | µA-meter trên BAT | ELE-12, IF-03 |
| T-08 | NTC và OT/UT | Heat gun/peltier, thermocouple | MEA-04, PRT-07…09, FLT-06 |
| T-09 | Host: I2C, watchdog, cấu hình sau POR | Devkit, logic analyzer | IF-01, PRT-10, FLT-07/08 |

Thứ tự bắt buộc: T-01, T-07, T-09 (cell simulator) → T-03, T-02, T-04 (PSU giới hạn dòng) → cell thật (T-05, T-06, T-08). Mô phỏng dự kiến (chưa làm): spike VDS khi DSG cắt ở SCD với L dây 0.5–1 µH (chọn R gate và TVS PACK+), predischarge vào 660 µF.

## 8. Quyết định mở và giả định ảnh hưởng lớn

### 8.1 Phải chốt trước schematic

| ID | Quyết định | Ảnh hưởng | Đề xuất mặc định |
|---|---|---|---|
| D-01 | Cell và cấu hình pack thật | Toàn bộ ngưỡng, dòng, nhiệt | 4S2P Molicel P28A |
| D-02 | Dòng xả continuous | FET, shunt, connector, fuse | 10 A (C-04); > 10 A cần tản nhiệt cell hoặc cell khác |
| D-03 | COV code 84 (4.2504 V) hay 85 (4.301 V) | Biên với charger (14 mV) vs mức quá sạc | Code 84 + charger ±0.5 % + balancing ≤ 10 mV |
| D-04 | Cấu hình AFE: RAM lúc boot hay OTP; FET mặc định OFF trước khi cấu hình | An toàn khi host lỗi | RAM cho rev A, FET OFF tới khi cấu hình xong; OTP ở rev B |
| D-05 | Bảo vệ cấp 2 độc lập (secondary OV protector + fuse) | Thêm IC + fuse | Không ở rev A (bench, có giám sát); bắt buộc nếu dùng không giám sát |
| D-06 | Cách ly I2C với host | GND loop qua USB PC | GND chung + điện trở nối tiếp; footprint isolator dự phòng |

### 8.2 Giả định ảnh hưởng lớn

| ID | Giả định | Nếu sai thì |
|---|---|---|
| A-01 | c_p cell = 0.9 J/(g·K), R_DC = 20 mΩ hằng số | ΔT ở 10 A lệch ±10–20 %; vẫn kiểm chứng bằng T-05 |
| A-02 | Charger CV ±0.5 % | Charger ±1 % → biên COV âm → phải dùng COV code 85 |
| A-03 | Dòng chia đều trong 2P | Cell IR thấp hơn gánh nhiều dòng hơn; ghép cặp REQ-PCK-05 |
| A-04 | RθJA FET 40 °C/W | Tj FET cao hơn; còn footprint FET song song |
| A-05 | Load bulk 660 µF (từ project 01 C-09) | Đổi R_PDSG/thời gian predischarge |
