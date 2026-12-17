# Design Calculations — 02_Battery_Management_System

> **Tự động sinh** bởi `calc_bms.py` từ `../02_References/input_data.csv`. Không sửa tay — sửa input/TGT rồi chạy lại.
> Trạng thái mọi kết quả: **Calculated (script, bậc 1)**. Chưa mô phỏng, chưa đo.

## Quy ước

- `IN-xx`: dữ liệu đầu vào trong `02_References/input_data.csv` (nguồn, trang, điều kiện).
- RDS(on),hot của CSD18540Q5B = 2.2 mΩ × 1.55 = 3.41 mΩ (B4 Fig. 8 @125 °C).
- Giả định quan trọng: c_p cell = 0.9 J/(g·K) (IN-53, không có nguồn nhà sản xuất), dung sai CV charger ±0.5 % (TGT), dòng chia đều giữa 2 cell song song.

## Design targets (TGT)

| Tham số | Giá trị | Đơn vị | Ý nghĩa |
|---|---|---|---|
| `n_series` | 4 | - | Số cell nối tiếp (4S) |
| `n_parallel` | 2 | - | Số cell song song (2P) |
| `R_sense` | 0.002 | Ohm | Shunt dòng pack (low-side, SRP/SRN) |
| `R_sense_tol` | 0.01 | - | Dung sai shunt |
| `I_dis_cont` | 10 | A | Dòng xả pack continuous mục tiêu |
| `I_dis_peak` | 20 | A | Dòng xả đỉnh ≤ 2 s (stall motor controller) |
| `I_chg` | 3 | A | Dòng sạc CC của charger ngoài |
| `I_regen_max` | 5 | A | Dòng regen tối đa cho phép từ motor controller |
| `V_charger_tol` | 0.005 | - | Dung sai điện áp CV của charger (ASM) |
| `COV_target` | 4.25 | V | Ngưỡng COV mong muốn trước lượng tử hóa |
| `CUV_target` | 2.53 | V | Ngưỡng CUV mong muốn trước lượng tử hóa |
| `OCC_mV` | 20 | mV | Ngưỡng OCC trên shunt |
| `OCD1_mV` | 60 | mV | Ngưỡng OCD1 trên shunt |
| `OCD2_mV` | 80 | mV | Ngưỡng OCD2 trên shunt |
| `SCD_mV` | 200 | mV | Ngưỡng SCD trên shunt |
| `R_PDSG` | 47 | Ohm | Điện trở predischarge |
| `R_C` | 20 | Ohm | Điện trở lọc ngõ vào cell (VCx) |
| `imbalance_frac` | 0.02 | - | Mức mất cân bằng dung lượng cần cân bằng |
| `Ta_max` | 40 | °C | Nhiệt độ môi trường max khi tính FET |
| `T_start` | 25 | °C | Nhiệt độ cell ban đầu khi tính tự gia nhiệt |

## C-01 — Dải điện áp pack 4S

- **Công thức:** V_pack = nS × V_cell
- **Điều kiện:** Cân bằng hoàn hảo, không tải
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| nS | 4 |
| V_chg [V] | 4.2 |
| V_nom [V] | 3.6 |
| V_dis [V] | 2.5 |

| Kết quả | Giá trị |
|---|---|
| V_pack_max_V | 16.8 |
| V_pack_nom_V | 14.4 |
| V_pack_min_datasheet_V | 10 |

**Quyết định thiết kế:** Bus 10.0-16.8 V (nominal 14.4 V) -> motor controller phải vận hành từ 9 V (có sụt áp tải) đến 16.8 V; chọn MOSFET 60 V, AFE BAT 4.7-80 V.

## C-02 — Dung lượng và năng lượng pack 4S2P

- **Công thức:** C_pack = nP × C_cell ; E_pack = nS × nP × E_cell
- **Điều kiện:** Theo điều kiện đo của B1 (23 °C, CC-CV 2.8 A, xả tới 2.5 V)
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| C_cell typ/min [Ah] | 2.8 / 2.7 |
| E_cell typ/min [Wh] | 10.3 / 9.56 |
| nS × nP | 8 |

| Kết quả | Giá trị |
|---|---|
| C_pack_typ_Ah | 5.6 |
| C_pack_min_Ah | 5.4 |
| E_pack_typ_Wh | 82.4 |
| E_pack_min_Wh | 76.5 |

**Quyết định thiết kế:** Pack 5.6 Ah / 82 Wh (typ). Thời gian chạy ở 10 A ≈ 33 min (bỏ qua derating).

## C-03 — Dòng trên mỗi cell so với giới hạn datasheet

- **Công thức:** I_cell = I_pack / nP (giả định chia dòng đều giữa 2 cell song song)
- **Điều kiện:** Chia dòng đều; thực tế lệch theo IR từng cell (cần ghép cặp cell)
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| nP | 2 |
| I_dis_max cell [A] | 35 |
| I_chg_std / max cell [A] | 2.8 / 8.4 |
| I_pack cont/peak/chg [A] | 10 / 20 / 3 |

| Kết quả | Giá trị |
|---|---|
| I_cell_at_cont_A | 5 |
| util_cont_vs_35A_pct | 14.3 |
| I_cell_at_peak_A | 10 |
| I_cell_chg_A | 1.5 |
| chg_vs_standard_pct | 53.6 |
| I_cell_at_OCC_nominal_A | 5 |
| OCC_vs_max_charge_pct | 59.5 |

**Quyết định thiết kế:** Xả continuous chỉ dùng 14 % định mức cell; sạc 3 A = 54 % dòng chuẩn; OCC 10 A pack (5 A/cell) < 8.4 A max -> có biên cho regen.

## C-04 — Tự gia nhiệt của cell khi xả hết dung lượng (đoạn nhiệt, worst case)

- **Công thức:** P = I_cell²·R_DC ; t = C_pack/I_pack ; ΔT = P·t/(m·c_p)
- **Điều kiện:** Đoạn nhiệt (không tản nhiệt), R_DC hằng số, c_p = 0.9 J/(g·K) (giả định)
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| R_DC [mOhm] | 20 |
| m [g] | 46 |
| c_p [J/gK] (ASM, min) | 0.9 |
| T_start [°C] | 25 |

| Kết quả | Giá trị |
|---|---|
| 10A | P_cell_W: 0.5; P_pack_W: 4; t_full_discharge_min: 33.6; dT_adiabatic_K: 24.3; T_end_degC: 49.3 |
| 15A | P_cell_W: 1.12; P_pack_W: 9; t_full_discharge_min: 22.4; dT_adiabatic_K: 36.5; T_end_degC: 61.5 |
| 20A | P_cell_W: 2; P_pack_W: 16; t_full_discharge_min: 16.8; dT_adiabatic_K: 48.7; T_end_degC: 73.7 |

**Quyết định thiết kế:** 10 A: ΔT ≈ 24 K -> ~49 °C cuối xả, trong giới hạn 60 °C; 15 A: ≈ 37 K -> ~62 °C, vượt OTD 55 °C và giới hạn 60 °C của cell. Chọn I_dis_cont = 10 A (khớp 10 A của motor controller).

## C-05 — Shunt dòng pack R_sense = 2 mΩ

- **Công thức:** I_range = 200 mV / R ; P = I²·R
- **Điều kiện:** Pack current; dòng ≤ 20 A kéo dài ≤ 2 s
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| R_sense [mOhm] | 2 |
| SRP-SRN range [mV] | 200 |

| Kết quả | Giá trị |
|---|---|
| I_measure_range_A | 100 |
| P_at_10A_W | 0.2 |
| P_at_20A_W | 0.8 |
| V_at_3A_charge_mV | 6 |

**Quyết định thiết kế:** 2 mΩ cho dải đo ±100 A (> SCD 100 A) và 6 mV ở dòng sạc 3 A; chọn 2 mΩ 1 %, ≥ 3 W, 4-terminal (Kelvin) footprint.

## C-06 — Lượng tử hóa ngưỡng COV/CUV và biên an toàn

- **Công thức:** V_th = round(V_target / 50.6 mV) × 50.6 mV ; dải trip = V_th ± accuracy
- **Điều kiện:** TA = -10..60 °C (dải accuracy của B2 p.21)
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| step [mV] | 50.6 |
| accuracy COV/CUV [mV] | 15 / 15 |
| V_chg cell [V] | 4.2 |
| V_dis cell [V] | 2.5 |
| charger CV tol (ASM) | 0.005 |

| Kết quả | Giá trị |
|---|---|
| COV_code | 84 |
| COV_V | 4.2504 |
| COV_trip_band_V | 4.235 / 4.265 |
| charger_CV_max_per_cell_V | 4.221 |
| COV_margin_to_charger_mV | 14.4 |
| CUV_code | 50 |
| CUV_V | 2.53 |
| CUV_trip_band_V | 2.515 / 2.545 |
| CUV_margin_to_2.5V_mV | 15 |
| pack_V_at_COV_V | 17 |
| pack_V_at_CUV_V | 10.12 |

**Quyết định thiết kế:** COV = 4.2504 V (code 84), CUV = 2.5300 V (code 50). Biên COV-charger chỉ 14 mV -> charger phải đạt ±0.5 % và balancing phải giữ chênh lệch cell < 10 mV ở cuối sạc; nếu không, chuyển COV lên code 85 (4.301 V) - quyết định mở D-03.

## C-07 — Ngưỡng OCC/OCD1/OCD2/SCD quy ra dòng pack (gồm accuracy AFE và dung sai shunt 1 %)

- **Công thức:** I = V_th / R_sense ; band = (V_th ± acc)/(R_sense × (1 ± tol))
- **Điều kiện:** TA = -40..85 °C cho SCD; accuracy OC theo B2 p.22
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| R_sense [mOhm] | 2 |
| OCC/OCD1/OCD2/SCD [mV] | 20 / 60 / 80 / 200 |
| acc 20-56 mV / 56-100 mV [mV] | 4 / 5 |
| acc SCD [%] | 15 |
| I_load_peak motor ctrl [A] | 21.7 |

| Kết quả | Giá trị |
|---|---|
| OCC_nom_A | 10 |
| OCC_band_A | 7.9 / 12.1 |
| OCD1_nom_A | 30 |
| OCD1_band_A | 27.2 / 32.8 |
| OCD2_nom_A | 40 |
| OCD2_band_A | 37.1 / 42.9 |
| SCD_nom_A | 100 |
| SCD_band_A | 84 / 116 |
| checks | OCD1_min_gt_load_peak(21.7A): PASS; OCD2_max_lt_SCD_min: PASS; SCD_max_lt_IDM: PASS; OCC_min_gt_charger+regen: PASS; OCC_max_lt_2x8.4A: PASS |

**Quyết định thiết kế:** Các ngưỡng xếp tầng không chồng lấn: tải 21.7 A < OCD1 (27-33 A, 100 ms) < OCD2 (37-43 A, 20 ms) < SCD (84-116 A, 60 µs) < IDM 400 A. OCC 8-12 A > sạc 3 A và regen 5 A.

## C-08 — MOSFET bảo vệ CHG/DSG (high-side, back-to-back)

- **Công thức:** VDS ≥ 5-10 V/cell [B2 p.69] ; P = I²·RDS,hot ; Tj = Ta + P·RθJA
- **Điều kiện:** Mỗi vị trí CHG/DSG 1 FET (option 2 song song); dòng qua cả 2 FET nối tiếp
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| RDS,hot [mOhm] | 3.41 |
| RθJA [°C/W] | 40 |
| Ta [°C] | 40 |
| V_FETON_HI max [V] | 13 |

| Kết quả | Giá trị |
|---|---|
| VDS_needed_DC_peak_V | 20 / 40 |
| VGS_drive_max_V | 13 |
| VGS_abs_max_V | 20 |
| 10A_1FET | P_W: 0.34; Tj_degC: 54 |
| 10A_2FET_parallel | P_each_W: 0.09; Tj_degC: 43 |
| 20A_1FET | P_W: 1.36; Tj_degC: 95 |
| 20A_2FET_parallel | P_each_W: 0.34; Tj_degC: 54 |

**Quyết định thiết kế:** CSD18540Q5B (60 V, VGS ±20 V) đạt: 20-40 V cần thiết, 13 V gate < 20 V. 1 FET/vị trí: 0.34 W @10 A (Tj ≈ 54 °C), 1.36 W @20 A (≈ 95 °C, chỉ ≤ 2 s). Giữ footprint FET song song DNP.

## C-09 — Inrush khi bật DSG vào tụ bulk của motor controller và predischarge

- **Công thức:** I_inrush ≈ V/R_loop ; I_PDSG = V/R_PDSG ; τ = R·C ; E_R = ½·C·V²
- **Điều kiện:** Tụ tải rỗng, pack đầy 16.8 V; bỏ qua ESL
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| C_load [uF] | 660 |
| V_pack [V] | 16.8 |
| R_loop [mOhm] | 53.8 |
| R_PDSG [Ohm] | 47 |

| Kết quả | Giá trị |
|---|---|
| I_inrush_no_predischarge_A | 312 |
| I_PDSG_peak_A | 0.357 |
| P_PDSG_peak_W | 6 |
| tau_ms | 31 |
| t_95pct_ms | 93 |
| E_resistor_J | 0.093 |

**Quyết định thiết kế:** Không predischarge -> inrush ≈ 300 A, vượt SCD -> pack tự cắt. Dùng PDSG (PFET + 47 Ω pulse-rated) ≥ 100 ms trước khi bật DSG.

## C-10 — Cân bằng thụ động bằng FET nội BQ76952

- **Công thức:** I_bal = V_cell/(2·R_C + R_CB) ; P_die = I²·R_CB ; t = ΔQ/(I_bal·duty)
- **Điều kiện:** Cân bằng tối đa 2 cell không kề nhau cùng lúc (4S: cell 1+3 hoặc 2+4)
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| R_C [Ohm] | 20 |
| R_CB min/typ/max [Ohm] | 15 / 28 / 46 |
| V_cell [V] | 4.2 |
| I_CB abs max [mA] | 100 |
| slots/loop | 21 |

| Kết quả | Giá trị |
|---|---|
| I_bal_min_mA | 48.8 |
| I_bal_typ_mA | 61.8 |
| I_bal_max_mA | 76.4 |
| P_R_C_max_mW | 117 |
| P_die_per_cell_worst_W | 0.11 |
| dT_die_2cells_K | 14.6 |
| duty_est | 0.86 |
| t_balance_2pct_h | 2.1 |

**Quyết định thiết kế:** R_C = 20 Ω -> 49-76 mA (< 100 mA abs max). R_C ≥ 1206 (0.25 W). ΔT die ≈ 15 K khi cân bằng 2 cell. Cân bằng 2 % dung lượng mất ≈ 2.1 h -> đủ cho prototype; external balancing không cần.

## C-11 — Dòng tĩnh của AFE và thời gian xả pack

- **Công thức:** t = C_pack / I_q
- **Điều kiện:** Chỉ AFE; host MCU (devkit) cấp nguồn riêng qua USB
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| I_NORMAL [uA] | 286 |
| I_SLEEP [uA] | 41 |
| I_SHUTDOWN [uA] | 1 |
| C_pack [Ah] | 5.6 |

| Kết quả | Giá trị |
|---|---|
| t_NORMAL_days | 816 |
| t_SLEEP_days | 5691 |
| t_SHUTDOWN_years | 639 |

**Quyết định thiết kế:** AFE không phải nguồn xả chính; host MCU thì có -> prototype cấp nguồn devkit qua USB, không lấy từ REG1. Lưu kho: dùng SHUTDOWN (khi đó self-discharge của cell chiếm ưu thế, con số năm chỉ mang tính so sánh).
