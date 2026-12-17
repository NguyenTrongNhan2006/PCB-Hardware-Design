# 01_DC_Motor_Controller — Nguồn tài liệu và dữ liệu đầu vào

Ngày truy cập tất cả nguồn: **2026-12-17**. Bản PDF đã đọc được nhận diện bằng revision + SHA-256 (16 ký tự đầu) để reviewer kiểm tra đúng bản. Datasheet nhà sản xuất **không lưu vào repo** (không có giấy phép phân phối lại rõ ràng) — xem [`03_Datasheets/Datasheet_Index.md`](../03_Datasheets/Datasheet_Index.md).

## 1. Danh mục nguồn

| ID | Tài liệu | Phiên bản / ngày | URL | Phần liên quan | Giá trị trích chính | Dùng cho |
|---|---|---|---|---|---|---|
| S1 | TI DRV8701 Brushed DC Motor Full-Bridge Gate Driver — datasheet | SLVSCX5B, 03/2015, rev. 07/2015 (40 tr., SHA-256 `8f211bc6b6a0ae77`) | https://www.ti.com/lit/ds/symlink/drv8701.pdf | p.5 §6.1/§6.3; p.7–8 §6.5 Electrical Characteristics; p.14 Table 1; p.16–17 §7.3.3–7.3.4 eq.(1)(2); p.20 Table 5/6; p.22 §7.3.10–7.3.11; p.24 §7.3.13 Table 7; p.25 Fig. 32; p.29 eq.(5)–(9) | VM 5.9–45 V, abs 47 V; AV 20 (18–22) V/V; VOFF 50/250 mV; tOFF 25 µs; tBLANK 2 µs; VDS/VSP OCP 0.8–1.0 V; tOCP 4.5 µs; tRETRY 3 ms; IVCP ≥ 10 mA; IDRIVE table; TSD 150 °C | IN-01…IN-18; C-02, C-03, C-05, C-06, C-08, C-13; REQ-PWR-01/02/04, CTL-01/04/05, PROT-01/03/05 |
| S2 | TI CSD18540Q5B 60-V N-Channel NexFET Power MOSFET — datasheet | SLPS488B, 06/2014, rev. 04/2017 (13 tr., SHA-256 `2e43c4a2ac82af8a`) | https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf | p.1 Product Summary + Abs Max + note (1)(2); p.3 §5.1, §5.2; p.6 Fig. 8 | RDS(on) 1.8/2.2 mΩ @10 V; 2.6/3.3 mΩ @4.5 V; Qg 41 nC; Qgd 6.7 nC; Qoss 83 nC; Qrr 145 nC; VSD 0.8/1.0 V; RθJA 40 typ / 50 max °C/W; IDM 400 A; TJ 175 °C; k(125 °C) ≈ 1.55 (đọc đồ thị) | IN-19…IN-30; C-03, C-06, C-07, C-10 |
| S3 | maxon RE 40 Ø40 mm, graphite brushes, 150 W, part 148866 — product page | Trang online (catalog hiện hành); **truy cập gián tiếp** qua search index 2026-12-17 (CDN chặn truy cập tự động) | https://www.maxongroup.com/maxon/view/product/motor/dcmotor/re/re40/148866 | Bảng "Values at nominal voltage", "Characteristics", "Thermal data" | 12 V; 0.115 Ω; 24.5 µH; stall 105 A; I_nom 6 A; I0 241 mA; kt 16.4 mNm/A; Rth wh 1.93 K/W; Rth ha 4.65 K/W | IN-31…IN-38; C-01, C-04, C-05, C-10, C-11 |
| S3b | TraceParts listing cho maxon RE 40 150 W | Online, truy cập gián tiếp | https://www.traceparts.com/en/product/maxon-motor-ag-re-40-o40-mm-graphite-brushes-150-watt?CatalogPath=TRACEPARTS:TP09005002001007&Product=90-08082024-060571 | Thermal data | τ winding 41.9 s | IN-39; C-10 |
| S4 | TI DRV8874 H-Bridge Motor Driver with Integrated Current Sense — datasheet | SLVSF66A, 08/2019, rev. 12/2019 (42 tr., SHA-256 `fa2b0d0bdf490882`) | https://www.ti.com/lit/ds/symlink/drv8874.pdf | p.1 Features; p.4 Abs Max; p.6 §7.5 | 4.5–37 V; IOUT peak 6 A; RDS(on) HS/LS 100 mΩ typ (24 V, 2 A, 25 °C) | IN-40, IN-41; C-14; Concept §6 |
| S5 | STM32F407VET6 devkit (repo này) | `03_STM32F407VET6devkit_CAN/STM32F407_DEVKIT.kicad_pcb`, rev R6, 2026-11-25 | (nội bộ repo) | Title block, footprint list | MCU host có CAN, USB-C, ST-LINK | REQ-IF-01; D-03 |

**Ghi chú độ tin cậy**

- S1, S2, S4: PDF chính thức của TI đã tải và đọc trực tiếp; số trang là số trang in trên tài liệu (trùng số trang PDF).
- S3/S3b: giá trị **chưa đọc trực tiếp**; kiểm tra chéo nội bộ: kt·(I_nom − I0) = 94.4 mNm khớp nominal torque 94.9 mNm (C-11); V/R = 104 A khớp stall 105 A (C-01). Vẫn phải xác nhận (D-05).
- k(125 °C) = 1.55 đọc từ đồ thị S2 Fig. 8 (đường VGS = 10 V) — sai số đọc ~±0.05.

## 2. Dataset

**Không dùng dataset công khai.** Các phép tính rev A chỉ cần thông số tham số hóa (R, L, kt, RDS(on), Qg, …) đã có trong datasheet; dataset đo motor/driver không làm giảm bất định chính (motor thật chưa chốt, RθJA phụ thuộc layout). Khi có motor thật, dữ liệu đo tại T-03 sẽ được lưu ở `08_Testing_Validation/`.

## 3. Tiêu chuẩn

Không áp dụng chứng nhận cho prototype rev A. Định hướng (chỉ tham khảo, không trích số): IEC 61000-4-2 (ESD) cho các connector ra ngoài board — sẽ đánh giá ở rev B nếu board dùng ngoài lab.

## 4. Bảng dữ liệu đầu vào

Nguồn máy đọc được: [`input_data.csv`](input_data.csv) — đây là file `calc_motor.py` đọc trực tiếp. Bảng dưới là bản hiển thị của cùng file.

Loại: SRC = trích trực tiếp; SRC-INDIRECT = nguồn chính thức truy cập gián tiếp; ASM = giả định; TGT = lựa chọn thiết kế; DES = thiết kế (nguồn = quyết định trong spec).

| ID | Thông số | Ký hiệu | Min | Typ | Max | Đơn vị | Điều kiện | Nguồn | Vị trí | Loại | Dùng cho |
|---|---|---|---|---|---|---|---|---|---|---|---|
| IN-01 | VM operating voltage DRV8701 | VM_drv | 5.9 |  | 45 | V | Recommended operating | S1 | p.5 §6.3; p.7 §6.5 | SRC | REQ-PWR-01 C-06 |
| IN-02 | VM absolute maximum DRV8701 | VM_drv_abs | -0.3 |  | 47 | V | Absolute maximum | S1 | p.5 §6.1 | SRC | REQ-PWR-03 |
| IN-03 | Current shunt amplifier gain | AV | 18 | 20 | 22 | V/V | 50 mV < VSP < 200 mV; VSN = GND | S1 | p.8 §6.5 | SRC | C-02 C-13 |
| IN-04 | SO output offset | VOFF |  | 0.05 | 0.25 | V | VSP = VSN = GND | S1 | p.8 §6.5 | SRC | C-02 C-13 |
| IN-05 | PWM current regulation off-time | tOFF |  | 25 |  | us |  | S1 | p.8 §6.5 | SRC | C-05 |
| IN-06 | PWM blanking time | tBLANK |  | 2 |  | us |  | S1 | p.8 §6.5 | SRC | C-05 |
| IN-07 | VDS overcurrent trip level | VDS_OCP | 0.8 | 1.0 |  | V | High-side VM-SHx; low-side SHx-SP | S1 | p.8 §6.5 | SRC | C-03 |
| IN-08 | VSP overcurrent trip level | VSP_OCP | 0.8 | 1.0 |  | V | VSP w.r.t. GND | S1 | p.8 §6.5 | SRC | C-03 |
| IN-09 | Overcurrent deglitch / retry time | tOCP / tRETRY |  | 4.5 / 3000 |  | us |  | S1 | p.8 §6.5 | SRC | REQ-PROT-03 |
| IN-10 | Charge pump current capacity | IVCP | 10 |  |  | mA | 8 V < VM < 12 V (12 mA min for VM > 12 V) | S1 | p.7 §6.5 | SRC | C-06 |
| IN-11 | High-side VGS gate drive | VGHS | 8.5 | 9.5 | 10.5 | V | VM > 12 V (VM = 8 V: 5.5-7.0 V) | S1 | p.7 §6.5 | SRC | C-06 |
| IN-12 | Applied PWM frequency limit | fPWM_max |  |  | 100 | kHz | PH/EN or IN1/IN2 | S1 | p.5 §6.3 | SRC | REQ-CTL-02 |
| IN-13 | IDRIVE source / sink setting (selected) | IDRIVE |  | 100 / 200 |  | mA | IDRIVE pin High-Z or >500 kOhm to GND | S1 | p.20 Table 5/6 | SRC | C-06 C-07 |
| IN-14 | Output dead time | tDEAD |  | 380 |  | ns | Observed tDEAD depends on IDRIVE | S1 | p.7 §6.5 | SRC | C-07 |
| IN-15 | Thermal shutdown die temperature | TTSD | 150 |  |  | degC | Hysteresis 20 degC | S1 | p.8 §6.5 | SRC | REQ-PROT-05 |
| IN-16 | VM UVLO falling threshold | VUVLO |  | 5.4 | 5.8 | V | VM falling | S1 | p.8 §6.5 | SRC | REQ-PROT-01 |
| IN-17 | AVDD / DVDD regulator output | AVDD/DVDD |  | 4.8 / 3.3 |  | V | 0-30 mA load each | S1 | p.7 §6.5 | SRC | C-13 |
| IN-18 | VREF input range for chopping | VREF | 0.3 |  | AVDD | V | Accuracy degraded below 0.3 V | S1 | p.8 §6.5 | SRC | C-02 |
| IN-19 | MOSFET VDS rating | VDS_fet |  |  | 60 | V | Absolute maximum | S2 | p.1 Abs Max | SRC | REQ-PWR-03 |
| IN-20 | MOSFET RDS(on) at VGS = 10 V | RDS10 |  | 1.8 | 2.2 | mOhm | ID = 28 A; TA = 25 degC | S2 | p.3 §5.1 | SRC | C-03 C-07 |
| IN-21 | MOSFET RDS(on) at VGS = 4.5 V | RDS45 |  | 2.6 | 3.3 | mOhm | ID = 28 A; TA = 25 degC | S2 | p.3 §5.1 | SRC | C-06 |
| IN-22 | Normalized RDS(on) at TC = 125 degC | kT125 |  | 1.55 |  | - | VGS = 10 V; ID = 28 A; read from graph | S2 | p.6 Fig. 8 | SRC | C-03 C-07 |
| IN-23 | Total gate charge at 10 V | Qg |  | 41 | 53 | nC | VDS = 30 V; ID = 28 A | S2 | p.3 §5.1 | SRC | C-06 |
| IN-24 | Gate-to-drain charge | Qgd |  | 6.7 |  | nC | VDS = 30 V; ID = 28 A | S2 | p.3 §5.1 | SRC | C-06 C-07 |
| IN-25 | Output charge | Qoss |  | 83 |  | nC | VDS = 30 V; VGS = 0 V | S2 | p.3 §5.1 | SRC | C-07 |
| IN-26 | Body diode reverse recovery charge | Qrr |  | 145 |  | nC | VDS = 30 V; IF = 28 A; di/dt = 300 A/us | S2 | p.3 §5.1 | SRC | C-07 |
| IN-27 | Body diode forward voltage | VSD |  | 0.8 | 1.0 | V | ISD = 28 A | S2 | p.3 §5.1 | SRC | C-07 |
| IN-28 | Junction-to-ambient thermal resistance | RthJA |  | 40 | 50 | degC/W | 1 in2 2-oz Cu pad on FR4 (typ p.1; max p.3) | S2 | p.1 note (1); p.3 §5.2 | SRC | C-07 C-10 |
| IN-29 | Pulsed drain current | IDM |  |  | 400 | A | TA = 25 degC; pulse <= 100 us; duty <= 1% | S2 | p.1 Abs Max | SRC | C-03 |
| IN-30 | Max junction temperature | TJmax |  |  | 175 | degC |  | S2 | p.1 Abs Max | SRC | REQ-THM-01 |
| IN-31 | Reference motor nominal voltage | VN_mot |  | 12 |  | V | maxon RE 40 148866 (150 W graphite brush) | S3 | product page data | SRC-INDIRECT | C-01 C-11 |
| IN-32 | Reference motor terminal resistance | R_mot |  | 0.115 |  | Ohm | at 25 degC | S3 | product page data | SRC-INDIRECT | C-01 C-05 C-10 |
| IN-33 | Reference motor terminal inductance | L_mot |  | 24.5 |  | uH |  | S3 | product page data | SRC-INDIRECT | C-04 C-05 |
| IN-34 | Reference motor stall current | I_stall_N |  | 105 |  | A | at VN = 12 V | S3 | product page data | SRC-INDIRECT | C-01 |
| IN-35 | Reference motor nominal (max continuous) current | I_nom_mot |  | 6 |  | A |  | S3 | product page data | SRC-INDIRECT | REQ-OUT-01 C-11 |
| IN-36 | Reference motor no-load current | I0_mot |  | 0.241 |  | A | at VN | S3 | product page data | SRC-INDIRECT | C-11 |
| IN-37 | Reference motor torque constant | kt |  | 16.4 |  | mNm/A |  | S3 | product page data | SRC-INDIRECT | C-11 |
| IN-38 | Reference motor thermal resistance winding-housing | Rth_wh |  | 1.93 |  | K/W |  | S3 | product page data | SRC-INDIRECT | C-10 |
| IN-39 | Reference motor winding thermal time constant | tau_w |  | 41.9 |  | s |  | S3b | TraceParts listing | SRC-INDIRECT | C-10 |
| IN-40 | Integrated H-bridge alternative peak current | IOUT_8874 |  |  | 6 | A | DRV8874 | S4 | p.1 Features; p.4 Abs Max | SRC | Concept trade-off |
| IN-41 | Integrated H-bridge alternative RDS(on) HS / LS | RDS_8874 |  | 100 / 100 | 120 / 120 | mOhm | VVM = 24 V; IO = 2 A; TJ = 25 degC | S4 | p.6 §7.5 | SRC | Concept trade-off |
| IN-42 | Ambient temperature (bench prototype) | Ta | 0 | 25 | 40 | degC | Indoor bench; no forced airflow | ASM | - | ASM | C-07 C-10 |
| IN-43 | Current sense resistor (design choice) | R_sense |  | 5 |  | mOhm | 1% metal element; >= 3 W | DES | - | TGT | C-02 C-03 C-13 |
| IN-44 | Effective FET RthJA on prototype PCB | RthJA_pcb |  | 40 |  | degC/W | Assume >= 1 in2 2-oz copper per FET (equal to S2 test board) | ASM | - | ASM | C-07 C-10 |
| IN-45 | MCU ADC full scale | V_ADC_FS |  | 3.3 |  | V | STM32F407 devkit (repo 03) with VDDA = 3.3 V | ASM | - | ASM | C-12 C-13 |
