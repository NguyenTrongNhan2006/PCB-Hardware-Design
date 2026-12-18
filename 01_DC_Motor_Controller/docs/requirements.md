# 01_DC_Motor_Controller — Requirements Specification (pre-schematic, Rev B)

| Mục | Nội dung |
|---|---|
| Trạng thái tài liệu | **Draft for review** — chưa chốt; không bắt đầu schematic trước khi đóng các mục §7.1 |
| Ngày | Rev B 2026-12-18 (cấu trúc + block diagram) · Rev A 2026-12-17 |
| Nguồn số liệu | [`data/input_data.csv`](data/input_data.csv) (IN-xx) · [`data/calc_results.json`](data/calc_results.json) (C-xx) |
| Block diagram | [`images/block_diagram.svg`](images/block_diagram.svg) · [`pdf/Block_Diagram.pdf`](pdf/Block_Diagram.pdf) |

## 1. Mục đích và phạm vi

Định nghĩa yêu cầu định lượng cho board H-bridge điều khiển 1 motor DC chổi than, đủ để review phạm vi và bắt đầu schematic trong Altium Designer. Phạm vi rev A, use case và kiến trúc: xem [`concept.md`](concept.md).

## 2. Quy ước

**ID:** `REQ-<nhóm>-<số>`. Nhóm: PWR (nguồn), OUT (ngõ ra công suất), CTL (điều khiển), MEA (đo lường), PROT (bảo vệ), THM (nhiệt), IF (giao tiếp/cơ khí).

**Loại dữ liệu (cột "Loại")**

| Mã | Ý nghĩa |
|---|---|
| SRC | Giá trị trích trực tiếp từ datasheet/tài liệu chính thức đã đọc (có trang) |
| SRC-IND | Từ nguồn chính thức nhưng truy cập gián tiếp (search index) — **phải xác nhận lại** |
| CALC | Kết quả tính trong `calc_motor.py` (mã C-xx) |
| TGT | Mục tiêu đề xuất (quyết định thiết kế, có thể đổi khi review) |
| ASM | Giả định chưa có nguồn/đo |
| TBD | Chưa xác định — cần dữ liệu hoặc quyết định |

**Trạng thái:** `Proposed` (đề xuất, chờ chốt) · `Confirm` (phải xác nhận **trước schematic**) · `Open` (chưa đạt/chưa có giá trị) · `Info` (thông tin ràng buộc, không cần chốt).

**Trạng thái kiểm chứng hiện tại:** mọi phép tính = *Calculated (script, bậc 1)*; **chưa có mô phỏng, chưa có phép đo**. Cột "Kiểm chứng" mô tả phương pháp **dự kiến** và tiêu chí pass/fail; mã test `T-xx` ở §6.

## 3. Dữ liệu tải tham chiếu (baseline khi chưa có motor thật)

Motor thật chưa được cung cấp → dùng **maxon RE 40, Ø40 mm, graphite brushes, 150 W, part 148866 (12 V)** làm baseline vì nhà sản xuất công bố đủ R, L, kt, dòng định mức và thông số nhiệt (cần cho C-01, C-04, C-10). Toàn bộ dữ liệu motor là **SRC-IND** (trang maxon bị CDN chặn truy cập tự động; giá trị lấy từ search index ngày 2026-12-17, đã kiểm tra chéo nội bộ ở C-11).

| Thông số | Giá trị | Nguồn |
|---|---|---|
| Điện áp danh định | 12 V | IN-31 (S3) |
| Terminal resistance | 0.115 Ω | IN-32 (S3) |
| Terminal inductance | 24.5 µH | IN-33 (S3) |
| Stall current @12 V | 105 A | IN-34 (S3) |
| Nominal (max continuous) current | 6 A | IN-35 (S3) |
| No-load current | 0.241 A | IN-36 (S3) |
| Torque constant | 16.4 mNm/A | IN-37 (S3) |
| Rth winding–housing / τ winding | 1.93 K/W / 41.9 s | IN-38, IN-39 (S3, S3b) |

## 4. Bảng requirements

### 4.1 Nguồn (PWR)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng (phương pháp → pass/fail) |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-PWR-01 | Điện áp VM vận hành đầy đủ chức năng | V | 9.0 | 14.4 | 26.0 | 10 A, Ta ≤ 40 °C | Pack 4S 10.0–16.8 V (BMS C-01) + PSU 24 V; DRV8701 5.9–45 V (IN-01) | TGT | Confirm (D-02) | T-01: quét VM 9 / 14.4 / 26 V ở 10 A → không có nFAULT, ICHOP trong REQ-OUT-02 |
| REQ-PWR-02 | VGS gate drive tại VM thấp nhất | V | 5.5 | – | – | VM = 9 V | IN-11: 5.5–7.0 V @VM = 8 V, 8.5–10.5 V @VM > 12 V; 9 V không có trong datasheet | SRC + TBD | Open | T-01: đo VGS của HS/LS FET ở 9 V → ≥ 5.5 V (RDS(on) @4.5 V ≤ 3.3 mΩ, IN-21) |
| REQ-PWR-03 | Quá áp chịu được không hư hỏng (transient) | V | – | – | 40 | Clamp bởi TVS; < 1 ms | DRV8701 abs max 47 V (IN-02), FET 60 V (IN-19) | TGT | Proposed | Sim LTspice regen + TVS; T-07: VM peak ≤ 40 V |
| REQ-PWR-04 | Chống ngược cực | V | −26 | – | – | Liên tục | Mạch NMOS + NPN theo S1 §7.3.14 (p.25, Fig. 32) | TGT | Proposed | T-08: cấp −26 V 10 s → không hư hỏng, I_in < 1 mA |
| REQ-PWR-05 | Fuse ngõ vào | A | – | 20 | – | Slow-blow; ≥ 32 V DC | Lớn hơn 10 A cont, chịu 20 A × 2 s (REQ-OUT-04); part TBD | TBD | Confirm | Review datasheet fuse: I²t chịu stall 20 A/2 s, chảy ở ngắn mạch nguồn |
| REQ-PWR-06 | Tụ bulk VM | µF | 417 | 660 | – | 10 A, 20 kHz, D = 0.5 | C-09: C ≥ I·D(1−D)/(f·ΔV), ΔV = 0.3 V; chọn 2 × 330 µF polymer | CALC | Proposed | T-03: đo ripple VM ≤ 0.3 V pk-pk ở 10 A/20 kHz |
| REQ-PWR-07 | Ripple current rating tổng của tụ bulk | A rms | 5.0 | – | – | D = 0.5, 10 A | C-09: I·√(D(1−D)) | CALC | Proposed | Review datasheet tụ (tổng ripple rating ≥ 5 A rms @20 kHz, 105 °C) |
| REQ-PWR-08 | Nguồn phụ 5 V (encoder, tùy chọn cấp devkit) | V / A | 4.75 / – | 5.0 / – | 5.25 / 0.5 | VM 9–26 V | Buck từ VM; part TBD | TBD | Confirm (D-03) | T-01: đo 5 V ở tải 0.5 A, VM min/max |

### 4.2 Ngõ ra công suất (OUT)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-OUT-01 | Dòng motor continuous | A | – | – | 10 | Ta 40 °C, không quạt, VM ≤ 26 V, f ≤ 40 kHz | 1.67 × I_nom motor tham chiếu 6 A (IN-35); C-07 | TGT | Confirm (D-01) | T-03: chạy 30 min ở 10 A → REQ-THM-01 đạt |
| REQ-OUT-02 | Giới hạn dòng cycle-by-cycle (ICHOP) — baseline | A | 19 | 20 | 21 | Sau hiệu chuẩn VREF 2 điểm | C-02: VREF = 2.05 V, R_sense = 5 mΩ; band chưa hiệu chuẩn 16.4–22.8 A | TGT + CALC | Proposed | T-02: kẹp rotor, đo dòng bằng current probe → 19–21 A |
| REQ-OUT-03 | Dải ICHOP lập trình được | A | 2.5 | – | 40 | VREF 0.3 V … VSP ≤ 200 mV | C-02 (VREF ≥ 0.3 V, IN-18; vùng gain 50–200 mV, IN-03) | CALC | Info | T-02: quét VREF 0.3/1/2/3 V → tuyến tính ±10 % |
| REQ-OUT-04 | Dòng đỉnh khi chopping | A | – | 21.7 | 22 | Stall, VM 16.8 V, motor ref. | C-05: ICHOP + VM/L·(tBLANK + tPD) = 20 + 1.7 A | CALC | Info | T-02: scope dòng đỉnh ≤ 22 A |
| REQ-OUT-05 | Thời gian stall tối đa trước khi cắt | s | – | 2 | 2 | ICHOP 20 A | C-10: FET Tj steady 95 °C; motor ΔT ≈ 4 K/2 s; I_stall không giới hạn = 104–226 A (C-01) | TGT | Proposed | T-04: kẹp rotor → bridge disable sau 2.0 ± 0.1 s, nFAULT/log |
| REQ-OUT-06 | Duty cycle | % | 0 | – | 100 | – | Charge pump VM + 9.5 V cho phép 100 % (S1 §7.3.10 p.22; C-06) | SRC + CALC | Info | T-01: duty 100 % liên tục 60 s → không có CPUV |

### 4.3 Điều khiển (CTL)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-CTL-01 | Chế độ: forward / reverse / brake (slow decay) / coast | – | – | – | – | PH, EN, nSLEEP | DRV8701E Table 1 (S1 p.14); coast = nSLEEP = 0 (Hi-Z) | SRC | Info | T-01: truth table 4 trạng thái |
| REQ-CTL-02 | Tần số PWM | kHz | 15 | 20 | 50 | Mặc định 20 kHz | Trên ngưỡng nghe; DRV8701 ≤ 100 kHz (IN-12); thermal tính tới 40–50 kHz (C-07) | TGT | Confirm (D-01) | T-03 ở 20 và 40 kHz |
| REQ-CTL-03 | Ripple dòng motor ΔIpp | A | – | – | 1.8 | D = 0.5, VM 16.8 V | 30 % × I_nom; C-04: motor ref. cho 8.6 / 4.3 / 3.4 A tại 20 / 40 / 50 kHz → **không đạt**; cần L ≥ 117 µH @20 kHz | CALC | **Open (D-01)** | T-03: current probe trên dây motor |
| REQ-CTL-04 | Thời gian wake từ sleep | ms | – | – | 1 | VM > UVLO | tON (S1 p.7) | SRC | Info | T-01 |
| REQ-CTL-05 | Mức logic điều khiển | V | – | 3.3 | – | PH/EN/nSLEEP | DRV8701 hỗ trợ logic 1.8/3.3/5 V (S1 p.1); nFAULT/SNSOUT open-drain, pull-up ≥ 10 kΩ lên 3.3 V (S1 p.4) | SRC | Info | Review schematic |
| REQ-CTL-06 | VREF | V | 0 | 2.05 | 3.3 | DAC MCU → RC filter | Pull-down VREF → mặc định ICHOP ≈ 0 khi MCU chưa cấu hình (an toàn) | TGT | Proposed | T-02 + T-09 (reset MCU) |

### 4.4 Đo lường (MEA)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-MEA-01 | Đo dòng bridge (SO → ADC) — thang | A | 0 | – | 32 | Chỉ hợp lệ ở pha drive | C-13: 0.1 V/A + VOFF; S1 p.16–17 | CALC | Proposed | T-05: so với DMM/shunt chuẩn 1/5/10/20 A |
| REQ-MEA-02 | Sai số đo dòng sau hiệu chuẩn | % FS | – | – | ±3 | 2 điểm, 25 °C | AV 18–22 V/V, VOFF ≤ 250 mV chưa hiệu chuẩn (IN-03/04) | TGT | Proposed | T-05 |
| REQ-MEA-03 | Đo VM | V | 0 | – | 36.3 | 100 k/10 k, 1 % | C-12 | CALC | Proposed | T-05: sai số ≤ ±2 % |
| REQ-MEA-04 | Nhiệt độ board (NTC gần FET) | °C | 0 | – | 125 | – | NTC 10 k (part TBD) | TBD | Proposed | T-03: so với thermocouple ±3 °C |
| REQ-MEA-05 | Encoder quadrature | – | – | – | – | 5 V supply, A/B | Tần số cạnh max TBD theo encoder thật | TBD | Confirm (D-01) | T-06 |
| REQ-MEA-06 | Tín hiệu trạng thái | – | – | – | – | nFAULT, SNSOUT → GPIO/EXTI | S1 §7.3.4.1, §7.3.13 | SRC | Info | T-04, T-08 |

### 4.5 Bảo vệ (PROT)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-PROT-01 | Undervoltage: HW UVLO / FW cut-off | V | – | 5.4–5.8 / 8.5 | – | VM giảm | UVLO S1 p.8; FW cut 8.5 V, phục hồi khi VM > 9.0 V | SRC + TGT | Proposed | T-01: hạ VM → bridge disable ở 8.5 ± 0.2 V |
| REQ-PROT-02 | Overvoltage (regen) — phản ứng | V | – | 27.5 | – | VM tăng | FW: OV → **brake** (EN = 0), không coast (coast đẩy năng lượng qua body diode lên bus); TVS là backstop | TGT | Proposed | T-07: hãm gấp từ tốc độ max, nguồn không nhận dòng ngược → VM peak ≤ 40 V |
| REQ-PROT-03 | OCP phần cứng (backstop) | A | 160 | – | 364 | Deglitch 4.5 µs, retry 3 ms | C-03: VSP OCP 0.8 V/5 mΩ = 160 A; VDS OCP 235–364 A; S1 p.8, Table 7 p.24 | CALC + SRC | Info | T-08: ngắn mạch ngõ ra qua công tắc, PSU giới hạn → nFAULT, retry 3 ms |
| REQ-PROT-04 | Xử lý OCP lặp lại (firmware) | lần | – | 3 | – | Trong 1 s | Sau 3 lần nFAULT liên tiếp → disable, chờ lệnh reset | TGT | Proposed | T-08 |
| REQ-PROT-05 | Quá nhiệt: derate / shutdown / phục hồi (NTC) | °C | – | 90 / 100 / 80 | – | NTC board | DRV8701 TSD 150 °C, hyst 20 °C (S1 p.8) là backstop | TGT + SRC | Proposed | T-03: gia nhiệt bằng heat gun → derate/shutdown đúng ngưỡng ±3 °C |
| REQ-PROT-06 | Giới hạn dòng regen trả về nguồn | A | – | – | 5 | Nguồn là pack BMS | Phải < OCC min của BMS 7.9 A (BMS C-07); FW ramp giảm tốc | TGT | Confirm (D-04) | T-07: đo dòng ngõ vào âm ≤ 5 A |
| REQ-PROT-07 | Trạng thái an toàn khi power-up / reset MCU | – | – | – | – | – | nSLEEP và VREF pull-down → bridge Hi-Z, ICHOP ≈ 0 | TGT | Proposed | T-09: reset MCU khi đang chạy → bridge Hi-Z < 1 ms |

### 4.6 Nhiệt (THM)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-THM-01 | Tj MOSFET nóng nhất | °C | – | 65 / 76 | 125 | 10 A, 40 kHz, VM 16.8 / 26 V, Ta 40 °C | C-07 (RθJA 40 °C/W giả định, RDS,hot 3.41 mΩ); TJmax 175 °C (IN-30) | CALC | Proposed | T-03: thermal camera, T_case FET ≤ 100 °C |
| REQ-THM-02 | Tổn hao toàn bridge | W | – | 1.1–1.7 | – | 10 A, 20–50 kHz | C-07 | CALC | Info | T-03: P_in − P_motor (ước lượng) |
| REQ-THM-03 | Tj FET khi stall 20 A (steady) | °C | – | 95 | 125 | Ta 40 °C | C-10 | CALC | Info | T-04 |
| REQ-THM-04 | Công suất R_sense / định mức | W | 3 | – | – | 0.5 W @10 A; 2 W @20 A, D = 1 | C-02 | CALC | Proposed | Review datasheet shunt |
| REQ-THM-05 | Tiêu tán DRV8701 | W | – | 0.44 | – | VM 26 V, 40 kHz | C-08; thermal pad + via xuống GND | CALC | Info | T-03 |
| REQ-THM-06 | Đồng tản nhiệt mỗi FET (ràng buộc layout) | in² | 1 | – | – | 2 oz | Điều kiện để RθJA ≈ 40 °C/W (IN-28, IN-44) | ASM | Confirm | Review PCB + T-03 |

### 4.7 Giao tiếp và cơ khí (IF)

| ID | Thông số | Đơn vị | Min | Typ | Max | Điều kiện | Nguồn / phép tính | Loại | Trạng thái | Kiểm chứng |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-IF-01 | Header MCU: PH, EN(PWM), nSLEEP, VREF(DAC), nFAULT, SNSOUT, SO_ADC, VM_ADC, NTC_ADC, ENC_A/B, 3V3, GND, 5V(opt) | – | – | – | – | 3.3 V logic, ADC 0–3.3 V | Pin map STM32F407 devkit (repo 03) TBD | TBD | Confirm (D-03) | Review pin map với timer/DAC/ADC khả dụng |
| REQ-IF-02 | Connector nguồn và motor | A | 30 | – | – | Liên tục | Ứng viên XT60 (định mức chưa xác minh) | TBD | Confirm | Review datasheet connector |
| REQ-IF-03 | PCB | – | – | 4 lớp, 2 oz ngoài | – | – | Cho RθJA và power loop thấp | TGT | Proposed | Review stack-up với nhà sản xuất PCB |

## 5. Truy vết block diagram ↔ requirements

| Block | Tên | Requirements chính |
|---|---|---|
| B-01 | Input protection (fuse, reverse-polarity NFET, TVS) | PWR-03, PWR-04, PWR-05, PROT-02 |
| B-02 | Bulk + decoupling | PWR-06, PWR-07 |
| B-03 | H-bridge 4 × CSD18540Q5B | OUT-01, OUT-04, OUT-06, THM-01, THM-02, THM-03, THM-06 |
| B-04 | Gate driver DRV8701E | PWR-01, PWR-02, CTL-01, CTL-02, CTL-04, PROT-01, PROT-03, THM-05 |
| B-05 | Current sense 5 mΩ | OUT-02, OUT-03, MEA-01, THM-04 |
| B-06 | Aux 5 V | PWR-08 |
| B-07 | Sensing & conditioning | MEA-01…MEA-04, PROT-05 |
| B-08 | VREF filter | CTL-06, OUT-02, PROT-07 |
| B-09 | MCU header | CTL-05, MEA-06, IF-01, PROT-04, PROT-06, PROT-07 |
| B-10 | Encoder input | MEA-05 |

## 6. Kế hoạch kiểm chứng

| Test | Mục đích | Thiết bị | Requirements |
|---|---|---|---|
| T-01 | Bring-up: nguồn, logic, truth table, VGS, UV | PSU có current limit, scope, DMM | PWR-01/02/08, OUT-06, CTL-01/04, PROT-01 |
| T-02 | Hiệu chuẩn và kiểm tra ICHOP (rotor kẹp) | PSU ≥ 25 A hoặc pack + fuse, current probe | OUT-02/03/04, CTL-06 |
| T-03 | Chạy nhiệt 30 min ở 10 A, 20 và 40 kHz | Tải cơ (phanh), thermal camera/thermocouple | OUT-01, CTL-02/03, THM-01/02/05/06, PWR-06, MEA-04, PROT-05 |
| T-04 | Stall timer | Kẹp rotor, logic analyzer | OUT-05, THM-03, MEA-06 |
| T-05 | Độ chính xác đo dòng/áp | Shunt chuẩn hoặc DMM 6½ digit | MEA-01/02/03 |
| T-06 | Encoder | Motor có encoder hoặc signal generator | MEA-05 |
| T-07 | Regen / hãm gấp với nguồn không nhận dòng ngược (diode nối tiếp) | Scope differential trên VM | PWR-03, PROT-02, PROT-06 |
| T-08 | Ngắn mạch ngõ ra, ngược cực | PSU giới hạn dòng, công tắc ngắn mạch | PWR-04, PROT-03, PROT-04 |
| T-09 | Reset MCU khi đang chạy | Devkit, logic analyzer | PROT-07, CTL-06 |

Mô phỏng dự kiến (LTspice, chưa thực hiện): (S-1) ringing SHx với L_loop 5–10 nH và IDRIVE 100/200 mA vs 25/50 mA; (S-2) regen + TVS clamp khi nguồn chặn dòng ngược; (S-3) động học chopping với L motor 24.5 µH và motor thật.

## 7. Quyết định mở và giả định ảnh hưởng lớn

### 7.1 Phải chốt trước schematic

| ID | Quyết định | Ảnh hưởng | Đề xuất mặc định |
|---|---|---|---|
| D-01 | Motor thật: V, R, **L**, I_nom, I_stall, encoder | f_PWM, cuộn cảm nối tiếp, ICHOP, connector, REQ-CTL-03 | Nếu L ≥ 117 µH: giữ 20 kHz. Nếu motor coreless như RE 40: thêm cuộn cảm nối tiếp ~100 µH/≥ 12 A (footprint dự phòng) hoặc chấp nhận 40 kHz + ripple 4.3 A |
| D-02 | Dải VM: 9–26 V hay chỉ 4S (9–17 V) | TVS, buck 5 V, có thể đổi FET 40 V | Giữ 9–26 V (linh hoạt PSU 24 V) |
| D-03 | MCU: header tới devkit (repo 03) hay MCU on-board | Header, nguồn 5 V, pin map | Header tới devkit cho rev A |
| D-04 | Chính sách regen khi nguồn là pack BMS | REQ-PROT-02/06, TVS, firmware | Giới hạn regen ≤ 5 A bằng ramp; OV → brake |
| D-05 | Xác nhận trực tiếp dữ liệu maxon (SRC-IND) | Toàn bộ C-01/04/05/10/11 | Mở trang maxon 148866 bằng trình duyệt, đối chiếu bảng §3 |

### 7.2 Giả định ảnh hưởng lớn

| ID | Giả định | Nếu sai thì |
|---|---|---|
| A-01 | RθJA hiệu dụng FET = 40 °C/W (≥ 1 in² đồng 2 oz/FET) | Tj tăng tỉ lệ; layout 2 lớp 1 oz có thể > 60 °C/W → Tj ~ 80–95 °C @40 kHz |
| A-02 | Tổn hao chuyển mạch bậc 1: t ≈ Qgd/IDRIVE | Ringing/plateau dài hơn → P_sw thực tế có thể gấp 1.5–2× |
| A-03 | Ta ≤ 40 °C, không quạt | Ngoài trời/kín hộp → giảm REQ-OUT-01 |
| A-04 | VOFF min = 0 V (datasheet không cho min) | Band ICHOP chưa hiệu chuẩn có thể rộng hơn |
| A-05 | ADC STM32F407 full scale 3.3 V | Đổi bộ chia/clamp |
