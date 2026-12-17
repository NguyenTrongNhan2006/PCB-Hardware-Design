# 02_Battery_Management_System — Nguồn tài liệu và dữ liệu đầu vào

Ngày truy cập tất cả nguồn: **2026-12-17**. PDF đã đọc được nhận diện bằng revision + SHA-256 (16 ký tự đầu). Tài liệu nhà sản xuất **không lưu vào repo** (không có giấy phép phân phối lại rõ ràng) — xem [`03_Datasheets/Datasheet_Index.md`](../03_Datasheets/Datasheet_Index.md).

## 1. Danh mục nguồn

| ID | Tài liệu | Phiên bản / ngày | URL | Phần liên quan | Giá trị trích chính | Dùng cho |
|---|---|---|---|---|---|---|
| B1 | Molicel INR-18650-P28A — Product Data Sheet (E-One Moli Energy) | 1 trang; PDF tạo 2021-04-16 (file `INR18650P28A-V2-80093`), SHA-256 `925e9522826d1136` | https://www.molicel.com/wp-content/uploads/INR18650P28A-V2-80093.pdf | Bảng Cell Characteristics; Physical Characteristics; đồ thị Charge / Discharge Rate / Cycle | 2800/2700 mAh; 10.3/9.56 Wh; 3.6 / 4.2 / 2.5 V; sạc 2.8 A chuẩn, 8.4 A max; xả 35 A max; IR AC ≤ 20 mΩ, DC 20 mΩ (10 A/1 s); sạc 0–60 °C, xả −40–60 °C; 46 g; cut 50 mA | IN-01…IN-15; C-01…C-04, C-06; §4 Requirements |
| B2 | TI BQ76952 3-Series to 16-Series Battery Monitor and Protector — datasheet | SLUSE13B, 01/2020, rev. 11/2021 (87 tr., SHA-256 `5d89ba9a52308a06`) | https://www.ti.com/lit/ds/symlink/bq76952.pdf | p.1, p.4 (device family), p.7–8 §7.1, p.9–10 §7.3, p.10–11 §7.5, p.18 §7.20/§7.23, p.20 §7.25, p.21–22 §7.26, p.35–36 §10.1, p.63 §15, p.68–69 §16.2 | BAT 4.7–80 V; Vcell ±5 mV (25 °C), ±10 mV (0–60 °C); COV/CUV step 50.6 mV ±15 mV; OCC/OCD 2 mV step ±4/±5 mV; SCD 10–500 mV ±15 %; R_CB 15/28/46 Ω; I_CB ≤ 100 mA; R_C 20–100 Ω; C_C 0.1–1 µF; FET drive 10–13 V; I_NORMAL 286 µA | IN-16…IN-44; C-05…C-11; REQ-MEA/PRT/BAL/IF |
| B3 | TI BQ76952 Technical Reference Manual | SLUUBY2B, 09/2020, rev. 05/2022 (207 tr., SHA-256 `89d061fa414c36e3`) | https://www.ti.com/lit/ug/sluuby2/sluuby2.pdf | §5.2.2 body diode (p.33), §5.2.4 COV (p.35), §5.2.5 CUV (p.37), §5.2.6 SCD (p.38), §5.2.7 OCC (p.40), §5.2.8 OCD (p.41), §5.2.9–5.2.11 OT (p.43), §5.2.16 host watchdog (p.45), §5.2.18 load detect (p.46), §8 cell balancing (p.71) | Cơ chế recovery: COV_HYS/CUV_HYS 100 mV–1 V step 50 mV; OCC/OCD/SCD recovery; latch COVL/OCDL/SCDL | REQ-FLT-01…08, REQ-PRT-10/11, REQ-BAL-04 |
| B4 | TI CSD18540Q5B — datasheet | SLPS488B, rev. 04/2017 (SHA-256 `2e43c4a2ac82af8a`) | https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf | p.1 Abs Max, p.3 §5.1–5.2, p.6 Fig. 8 | 60 V, ±20 V; 1.8/2.2 mΩ @10 V; k(125 °C) ≈ 1.55; RθJA 40/50 °C/W; IDM 400 A | IN-45…IN-49; C-08, C-09 |
| B5 | `01_DC_Motor_Controller` (repo này) | Requirements rev A + `calc_results.json` | (nội bộ) | C-09 (bulk 660 µF), REQ-OUT-01/02/05, REQ-PROT-06 | C_load 660 µF; 10 A cont; ICHOP 20 A ≤ 2 s; regen ≤ 5 A | IN-50…IN-52; C-07, C-09 |

**Ghi chú độ tin cậy**

- B1 là bản do Molicel phát hành trên website chính thức (đọc trực tiếp). B1 ghi rõ "for reference only… subject to change"; không có điều kiện nhiệt cho dòng 35 A → không dùng 35 A làm giá trị thiết kế, chỉ làm trần.
- Giá trị "~80 % sau 500 chu kỳ" (IN-15) đọc từ đồ thị, chỉ để tham khảo.
- Mọi số trang của B2/B3 là số trang in (trùng số trang PDF).

## 2. Dataset

**Không dùng dataset công khai.** Các quyết định rev A (ngưỡng, dòng, nhiệt FET, predischarge, balancing) chỉ cần giới hạn datasheet và thông số AFE. Dataset lão hóa/OCV công khai sẽ hữu ích cho thuật toán SOC/SOH (ngoài phạm vi rev A) — khi đó phải ghi rõ giấy phép, cell model (phải trùng hoặc gần P28A) và cách lọc.

## 3. Tiêu chuẩn liên quan (định hướng, không trích số)

| Tiêu chuẩn | Liên quan | Trạng thái |
|---|---|---|
| IEC 62133-2 (an toàn cell/pack Li-ion di động) | Cấu trúc bảo vệ, thử quá sạc/ngắn mạch | Không áp dụng cho prototype bench; xem lại nếu dùng ngoài lab. Không có bản trong repo (có bản quyền, mua tại IEC webstore) |
| UN 38.3 (vận chuyển pin Li) | Chỉ khi vận chuyển pack | Ngoài phạm vi |

## 4. Bảng dữ liệu đầu vào

Nguồn máy đọc được: [`input_data.csv`](input_data.csv) — `calc_bms.py` đọc trực tiếp file này. Bảng dưới là bản hiển thị.

| ID | Thông số | Ký hiệu | Min | Typ | Max | Đơn vị | Điều kiện | Nguồn | Vị trí | Loại | Dùng cho |
|---|---|---|---|---|---|---|---|---|---|---|---|
| IN-01 | Cell capacity | C_cell | 2700 | 2800 |  | mAh | Min / typical | B1 | Cell Characteristics table | SRC | C-02 |
| IN-02 | Cell energy | E_cell | 9.56 | 10.3 |  | Wh | Min / typical | B1 | Cell Characteristics table | SRC | C-02 |
| IN-03 | Cell nominal voltage | V_nom_cell |  | 3.6 |  | V |  | B1 | Cell Characteristics table | SRC | C-01 |
| IN-04 | Cell charge voltage | V_chg_cell |  | 4.2 |  | V | CC-CV | B1 | Cell Characteristics table + Charge Characteristics plot | SRC | C-01 C-06 |
| IN-05 | Cell discharge end voltage | V_dis_cell |  | 2.5 |  | V | Cut-off | B1 | Cell Characteristics table | SRC | C-01 C-06 |
| IN-06 | Cell standard charge current | I_chg_std |  | 2.8 |  | A | CC-CV 4.2 V; 50 mA cut; 1.5 h | B1 | Cell Characteristics table | SRC | C-03 |
| IN-07 | Cell maximum charge current | I_chg_max |  |  | 8.4 | A |  | B1 | Cell Characteristics table | SRC | C-03 |
| IN-08 | Cell maximum discharge current | I_dis_max |  |  | 35 | A | No temperature condition stated | B1 | Cell Characteristics table | SRC | C-03 |
| IN-09 | Cell internal resistance DC | R_DC |  | 20 |  | mOhm | 10 A / 1 s | B1 | Cell Characteristics table | SRC | C-04 |
| IN-10 | Cell internal resistance AC | R_AC |  |  | 20 | mOhm | 1 kHz | B1 | Cell Characteristics table | SRC | C-04 |
| IN-11 | Ambient temperature charge | T_chg | 0 |  | 60 | degC |  | B1 | Cell Characteristics table | SRC | REQ-TMP-01 |
| IN-12 | Ambient temperature discharge | T_dis | -40 |  | 60 | degC |  | B1 | Cell Characteristics table | SRC | REQ-TMP-02 |
| IN-13 | Cell mass | m_cell |  | 46 |  | g | Typical | B1 | Physical Characteristics | SRC | C-04 |
| IN-14 | Charge termination current | I_term_cell |  | 50 |  | mA | CC-CV 4.2 V at 23 degC | B1 | Charge Characteristics plot note | SRC | REQ-CHG-03 |
| IN-15 | Cycle retention at 10 A / 20 A discharge | - |  | ~80 |  | % after 500 cycles | Read from Cycle Characteristics plot | B1 | Cycle Characteristics plot | SRC | Info |
| IN-16 | BQ76952 BAT supply range | VBAT | 4.7 |  | 80 | V | Normal operation | B2 | p.9 §7.3 | SRC | REQ-AFE-01 |
| IN-17 | Cell voltage measurement accuracy | VCELL_ACC | -10 |  | 10 | mV | 2 V < Vcell < 5 V; TA = 0-60 degC; after board offset calibration | B2 | p.10 §7.3 | SRC | C-06 REQ-MEA-01 |
| IN-18 | Cell voltage measurement accuracy 25 degC | VCELL_ACC25 | -5 |  | 5 | mV | TA = 25 degC | B2 | p.10 §7.3 | SRC | REQ-MEA-01 |
| IN-19 | COV threshold range and step | V_OVP | 1.012 | 50.6 | 5.566 | V (step mV) | Nominal setting in 50.6 mV steps | B2 | p.21 §7.26 | SRC | C-06 |
| IN-20 | COV threshold accuracy | V_OVP_ACC | -15 |  | 15 | mV | TA = -10..60 degC; setting 3.036-5.06 V | B2 | p.21 §7.26 | SRC | C-06 |
| IN-21 | CUV threshold range and step | V_UVP | 1.012 | 50.6 | 4.048 | V (step mV) | Nominal setting in 50.6 mV steps | B2 | p.21 §7.26 | SRC | C-06 |
| IN-22 | CUV threshold accuracy | V_UVP_ACC | -15 |  | 15 | mV | TA = -10..60 degC; setting 1.518-3.542 V | B2 | p.21 §7.26 | SRC | C-06 |
| IN-23 | COV/CUV detection delay range | t_OVUV | 10 | 3.3 | 6753 | ms (step ms) | Nominal setting 3.3 ms steps | B2 | p.21 §7.26 | SRC | REQ-PRT table |
| IN-24 | SCD threshold settings | V_SCD | 10 |  | 500 | mV | Discrete settings 10..500 mV (VSRP-VSRN) | B2 | p.22 §7.26 | SRC | C-07 |
| IN-25 | SCD threshold accuracy | V_SCD_ACC | -15 |  | 15 | % of setting | Settings >= 20 mV; TA = -40..85 degC | B2 | p.22 §7.26 | SRC | C-07 |
| IN-26 | SCD delay range | t_SCD | 15 | 15 | 450 | us (step us) | Nominal setting 15 us steps | B2 | p.22 §7.26 | SRC | C-07 |
| IN-27 | OCC threshold range | V_OCC | 4 | 2 | 124 | mV (step mV) | VSRP-VSRN | B2 | p.22 §7.26 | SRC | C-07 |
| IN-28 | OCD1/OCD2 threshold range | V_OCD | 4 | 2 | 200 | mV (step mV) | VSRN-VSRP | B2 | p.22 §7.26 | SRC | C-07 |
| IN-29 | OCC/OCD accuracy 20-56 mV setting | V_OC_ACC_2056 | -4 |  | 4 | mV |  | B2 | p.22 §7.26 | SRC | C-07 |
| IN-30 | OCC/OCD accuracy 56-100 mV setting | V_OC_ACC_56100 | -5 |  | 5 | mV |  | B2 | p.22 §7.26 | SRC | C-07 |
| IN-31 | OCC/OCD/OCD2 delay range | t_OC | 10 | 3.3 | 425 | ms (step ms) |  | B2 | p.22 §7.26 | SRC | C-07 |
| IN-32 | Current sense input range | V_SRP_SRN | -200 |  | 200 | mV | While measuring current | B2 | p.9 §7.3 | SRC | C-05 |
| IN-33 | Internal cell balancing resistance | R_CB | 15 | 28 | 46 | Ohm | VCx-VCx-1 = 1.5 V | B2 | p.18 §7.20 | SRC | C-10 |
| IN-34 | Maximum cell balancing current | I_CB_abs |  |  | 100 | mA | VC0-VC16 absolute maximum | B2 | p.8 §7.1 | SRC | C-10 |
| IN-35 | External cell input resistance | R_C | 20 |  | 100 | Ohm | Recommended | B2 | p.9 §7.3 | SRC | C-10 |
| IN-36 | External cell input capacitance | C_C | 0.1 | 0.22 | 1 | uF | Recommended | B2 | p.9 §7.3 | SRC | REQ-AFE-03 |
| IN-37 | Package thermal resistance | RthJA_AFE |  | 66 |  | degC/W | TQFP-48 JEDEC board | B2 | p.10 §7.4 | SRC | C-10 |
| IN-38 | NFET gate drive high overdrive | V_FETON_HI | 10 | 11 | 13 | V | 8 V <= VBAT <= 80 V; CL = 20 nF | B2 | p.20 §7.25 | SRC | C-08 |
| IN-39 | Thermistor internal pull-up | R_TS_PU | 14.4 | 18.3 | 21.6 | kOhm | 18 kOhm setting | B2 | p.18 §7.23 | SRC | REQ-MEA-03 |
| IN-40 | NORMAL mode supply current | I_NORMAL |  | 286 |  | uA | REG1 3.3 V no load; FETs on; no comm | B2 | p.10 §7.5 | SRC | C-11 |
| IN-41 | SLEEP mode supply current | I_SLEEP |  | 41 |  | uA | SLEEP_1 conditions | B2 | p.10 §7.5 | SRC | C-11 |
| IN-42 | SHUTDOWN supply current | I_SHUT |  | 1 | 3.1 | uA |  | B2 | p.11 §7.5 | SRC | C-11 |
| IN-43 | Measurement loop slots | n_slots | 18 | 21 | 21 | slots | 3 ms per slot (1.5 ms FASTADC) | B2 | p.35 §10.1.1 | SRC | C-10 |
| IN-44 | Protection FET VDS rating guideline | V_FET_guide | 5 |  | 10 | V per series cell | DC / peak | B2 | p.69 §16.2.2 | SRC | C-08 |
| IN-45 | MOSFET RDS(on) at VGS = 10 V | RDS10 |  | 1.8 | 2.2 | mOhm | ID = 28 A; 25 degC | B4 | p.3 §5.1 | SRC | C-08 |
| IN-46 | Normalized RDS(on) at TC = 125 degC | kT125 |  | 1.55 |  | - | VGS = 10 V; read from graph | B4 | p.6 Fig. 8 | SRC | C-08 |
| IN-47 | MOSFET VDS / VGS rating | VDS/VGS |  |  | 60 / 20 | V | Absolute maximum | B4 | p.1 Abs Max | SRC | C-08 |
| IN-48 | MOSFET RthJA | RthJA_fet |  | 40 | 50 | degC/W | 1 in2 2-oz Cu | B4 | p.1 note (1); p.3 §5.2 | SRC | C-08 |
| IN-49 | MOSFET pulsed drain current | IDM |  |  | 400 | A | <= 100 us; duty <= 1% | B4 | p.1 Abs Max | SRC | C-07 |
| IN-50 | Load bulk capacitance (motor controller) | C_load |  | 660 |  | uF | From 01_DC_Motor_Controller C-09 (2 x 330 uF) | B5 | 01_DC_Motor_Controller/04_Design_Calculations C-09 | CALC | C-09 |
| IN-51 | Motor controller continuous current | I_load_cont |  | 10 |  | A | From 01_DC_Motor_Controller REQ-OUT-01 | B5 | 01_DC_Motor_Controller/01_Requirements | TGT | C-03 |
| IN-52 | Motor controller current limit | I_load_chop |  | 20 |  | A | ICHOP baseline; stall <= 2 s | B5 | 01_DC_Motor_Controller/01_Requirements | TGT | C-07 |
| IN-53 | Cell specific heat capacity | cp_cell | 0.9 | 0.95 | 1.0 | J/(g*K) | Typical 18650 Li-ion (no manufacturer value) | ASM | - | ASM | C-04 |
| IN-54 | Interconnect + connector resistance (pack) | R_wire |  | 5 |  | mOhm | Nickel strip + XT60 + wires (estimate) | ASM | - | ASM | C-09 |
