# Design Calculations — 01_DC_Motor_Controller

> **Tự động sinh** bởi `calc_motor.py` từ `../02_References/input_data.csv`. Không sửa tay file này — sửa input/TGT rồi chạy lại.
> Trạng thái mọi kết quả: **Calculated (script, bậc 1)**. Chưa có mô phỏng SPICE, chưa có phép đo.

## Quy ước

- `IN-xx`: dữ liệu đầu vào trong `02_References/input_data.csv` (có nguồn, trang, điều kiện).
- `TGT`: mục tiêu/lựa chọn thiết kế khai báo trong script (khối `TGT`).
- Giả định chung: Ta = 40 °C, không quạt; RθJA hiệu dụng của FET = 40 °C/W (yêu cầu layout ≥ 1 in² đồng 2 oz/FET); RDS(on),hot = RDS(on),max(25 °C) × 1.55 = 3.41 mΩ (S2 Fig. 8 @125 °C, đọc từ đồ thị).
- Dữ liệu motor (IN-31…IN-39) là **SRC-INDIRECT**: trích từ trang sản phẩm maxon qua search index, chưa mở trực tiếp được (CDN chặn) — phải xác nhận lại.

## Design targets (TGT)

| Tham số | Giá trị | Đơn vị | Ý nghĩa |
|---|---|---|---|
| `VM_min` | 9 | V | Bus thấp nhất còn vận hành (4S gần CUV / PSU 12 V sụt áp) |
| `VM_nom` | 14.4 | V | 4S Li-ion nominal (project 02) |
| `VM_pack_max` | 16.8 | V | 4S Li-ion sạc đầy |
| `VM_max` | 26 | V | Bus cao nhất (PSU 24 V + dung sai) |
| `I_cont` | 10 | A | Dòng motor continuous mục tiêu |
| `I_chop` | 20 | A | Giới hạn dòng cycle-by-cycle baseline |
| `f_pwm_default` | 20000 | Hz | Tần số PWM mặc định |
| `f_pwm_list` | 20000 / 40000 / 50000 | Hz | Các tần số được đánh giá |
| `dV_bulk_max` | 0.3 | V | Ripple bus cho phép do chuyển mạch |
| `C_bulk_chosen` | 0.00066 | F | Tụ bulk chọn: 2 x 330 uF polymer |
| `ripple_target_frac` | 0.3 | - | Ripple dòng mục tiêu / I_nom motor |
| `t_stall_max` | 2 | s | Thời gian stall tối đa trước khi firmware cắt |
| `Tj_limit` | 125 | °C | Giới hạn thiết kế Tj FET (datasheet 175 °C) |
| `R_div_top` | 100000 | Ohm | Bộ chia đo VM - điện trở trên |
| `R_div_bot` | 10000 | Ohm | Bộ chia đo VM - điện trở dưới |

## C-01 — Dòng stall của motor tham chiếu khi không giới hạn dòng

- **Công thức:** I_stall = VM / R_mot  (bỏ qua RDS(on), R_sense, dây nối -> worst case cao)
- **Điều kiện:** Rotor đứng yên (back-EMF = 0), cuộn dây 25 °C
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| R_mot [Ohm] | 0.115 |
| VM [V] | 12 / 14.4 / 16.8 / 26 |
| Kiểm tra chéo: I_stall datasheet @12 V [A] | 105 |

| Kết quả | Giá trị |
|---|---|
| I_stall_12V | 104.3 |
| I_stall_14.4V | 125.2 |
| I_stall_16.8V | 146.1 |
| I_stall_26V | 226.1 |

**Quyết định thiết kế:** Dòng stall 104-226 A vượt xa mọi mức continuous: bắt buộc giới hạn dòng cycle-by-cycle (ICHOP) bằng phần cứng; không dùng fuse/firmware làm lớp giới hạn chính.

## C-02 — Chọn R_sense và VREF cho current chopping

- **Công thức:** ICHOP = (VREF - VOFF) / (AV x R_sense)  [S1 eq. (1)/(9), p.16/p.29];  P = I^2 x R_sense (D = 1)
- **Điều kiện:** VREF từ DAC của MCU qua RC filter; 50 mV < VSP < 200 mV để AV nằm trong 18-22 V/V
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| AV [V/V] min/typ/max | 18 / 20 / 22 |
| VOFF [V] min(ASM)/typ/max | 0 / 0.05 / 0.25 |
| R_sense [mOhm] | 5 |
| ICHOP mục tiêu [A] | 20 |

| Kết quả | Giá trị |
|---|---|
| VREF_for_20A [V] | 2.05 |
| VSP_at_ICHOP [mV] | 100 |
| ICHOP_band_uncal [A] | 16.4 / 22.8 |
| ICHOP_min_settable_VREF0.3V [A] | 2.5 |
| I_max_in_gain_spec_200mV [A] | 40 |
| P_Rsense_10A [W] | 0.5 |
| P_Rsense_20A_D1 [W] | 2 |

**Quyết định thiết kế:** R_sense = 5 mΩ, 1 %, ≥ 3 W (2512/2725 metal element). VSP = 100 mV @20 A nằm giữa vùng gain được đảm bảo. Dải ICHOP chưa hiệu chuẩn rộng (±~20 %) -> hiệu chuẩn VREF trong firmware ở 2 điểm dòng.

## C-03 — Ngưỡng OCP phần cứng (VDS và VSP) quy ra dòng

- **Công thức:** I_OCP = V_OCP(min) / R ; R = RDS(on),max x k(T) hoặc R_sense
- **Điều kiện:** Ngưỡng min của S1; RDS(on) max nóng 125 °C
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| VDS_OCP min [V] | 0.8 |
| VSP_OCP min [V] | 0.8 |
| RDS(on) max 25 °C [mOhm] | 2.2 |
| k(125 °C) | 1.55 |
| R_sense [mOhm] | 5 |
| IDM FET [A] | 400 |

| Kết quả | Giá trị |
|---|---|
| I_VDS_OCP_hot [A] | 235 |
| I_VDS_OCP_25C [A] | 364 |
| I_VSP_OCP [A] | 160 |

**Quyết định thiết kế:** OCP của DRV8701 chỉ là backstop chống ngắn mạch cứng (≥160 A, deglitch 4.5 µs, < IDM 400 A). Bảo vệ quá tải thực tế = ICHOP + firmware (I²t, stall timer).

## C-04 — Ripple dòng motor theo tần số PWM (drive / brake slow-decay)

- **Công thức:** ΔIpp = VM·D·(1-D)/(L·f) -> max tại D = 0.5: ΔIpp,max = VM/(4·L·f)  (bỏ qua R vì τ = L/R >> 1/f)
- **Điều kiện:** Worst case D = 0.5; L của motor tham chiếu (coreless, rất nhỏ)
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| L_mot [uH] | 24.5 |
| VM [V] | 14.4 / 16.8 |
| f [kHz] | 20 / 40 / 50 |
| Ripple mục tiêu [A] (30 % x I_nom) | 1.8 |

| Kết quả | Giá trị |
|---|---|
| dIpp_14.4V_20kHz [A] | 7.35 |
| dIpp_14.4V_40kHz [A] | 3.67 |
| dIpp_14.4V_50kHz [A] | 2.94 |
| dIpp_16.8V_20kHz [A] | 8.57 |
| dIpp_16.8V_40kHz [A] | 4.29 |
| dIpp_16.8V_50kHz [A] | 3.43 |
| L_min_for_target_at_20kHz [uH] | 117 |
| f_min_for_target_ref_motor [kHz] | 95 |

**Quyết định thiết kế:** Với motor coreless L = 24.5 µH, 20 kHz cho ripple 7.3-8.6 A > I_nom: không chấp nhận. Mở quyết định D-01: motor thật phải có L ≥ ~117 µH để dùng 20 kHz; nếu không -> thêm cuộn cảm nối tiếp hoặc tăng f (40-50 kHz vẫn chưa đạt mục tiêu, phải đánh đổi tổn hao). PCB/thermal được tính cho 40 kHz.

## C-05 — Động học current chopping khi stall (overshoot và độ sụt trong tOFF)

- **Công thức:** ΔI_over ≈ VM/L × (tBLANK + tPD);  ΔI_off ≈ I·(R_mot + 2·RDS)·tOFF/L;  f_chop,max = 1/(tOFF + tBLANK)  [S1 eq. (6)]
- **Điều kiện:** Stall, VM = 16.8 V, back-EMF = 0
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| VM [V] | 16.8 |
| L [uH] | 24.5 |
| tBLANK [us] | 2 |
| tPD [us] | 0.5 |
| tOFF [us] | 25 |
| R_loop [mOhm] | 121.8 |

| Kết quả | Giá trị |
|---|---|
| overshoot_A | 1.71 |
| decay_in_tOFF_A | 2.49 |
| f_chop_max_kHz | 37 |
| I_peak_at_chop_A | 21.7 |

**Quyết định thiết kế:** Dòng đỉnh thực tế ≈ ICHOP + 1.7 A; tần số chop ≤ 37 kHz (nằm trên ngưỡng nghe với motor có L lớn hơn). Dùng I_peak ≈ 22 A cho định mức FET/shunt.

## C-06 — IDRIVE, thời gian chuyển mạch và ngân sách charge pump

- **Công thức:** t_r ≈ Qgd/IDRIVE,SRC ; t_f ≈ Qgd/IDRIVE,SNK  [S1 eq. (8)];  QG < IVCP/fPWM  [S1 eq. (5)]
- **Điều kiện:** IDRIVE pin High-Z (100/200 mA); giá trị bậc 1, bỏ qua Qgs và R_G
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| Qgd [nC] | 6.7 |
| Qg@10V [nC] | 41 |
| IDRIVE src/snk [mA] | 100 / 200 |
| IVCP min (8 V < VM < 12 V) [mA] | 10 |

| Kết quả | Giá trị |
|---|---|
| t_rise_ns | 67 |
| t_fall_ns | 34 |
| QG_limit_at_40kHz_nC | 250 |
| I_chargepump_used_at_40kHz_mA | 1.64 |

**Quyết định thiết kế:** Chọn IDRIVE 100/200 mA (t_r ≈ 67 ns, t_f ≈ 34 ns) để giữ tổn hao chuyển mạch thấp; bố trí footprint 200 kΩ (25/50 mA) làm phương án giảm EMI/ringing. Charge pump dư (41 nC ≪ 250 nC) -> 100 % duty khả thi.

## C-07 — Tổn hao MOSFET và nhiệt độ junction (PH/EN: HS1 switching, LS1 sync, LS2 luôn ON)

- **Công thức:** P_cond = I_rms²·RDS(on),hot·D ; P_sw = ½·VM·I·(t_r+t_f)·f ; P_Qrr = Qrr·VM·f ; P_oss = ½·Qoss·VM·f ; P_dead = 2·VSD·I·t_dead·f ; Tj = Ta + P·RθJA
- **Điều kiện:** I = 10 A, D = 0.5, Ta = 40 °C, không quạt; ripple theo motor tham chiếu
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| RDS(on),hot [mOhm] | 3.41 |
| Ta [°C] | 40 |
| RθJA [°C/W] | 40 |
| Qrr [nC] | 145 |
| Qoss [nC] | 83 |
| VSD [V] | 0.8 |
| t_dead [ns] | 380 |
| D | 0.5 |

| Kết quả | Giá trị |
|---|---|
| 10A_16.8V_20kHz | P_HS_switching_FET_W: 0.412; P_LS_sync_FET_W: 0.303; P_LS_static_FET_W: 0.362; P_bridge_total_W: 1.08; Tj_HS_degC: 56.5; Tj_LS_static_degC: 54.5; breakdown_HS: cond: 0.181; sw: 0.169; qrr: 0.049; oss: 0.014 |
| 10A_16.8V_40kHz | P_HS_switching_FET_W: 0.636; P_LS_sync_FET_W: 0.416; P_LS_static_FET_W: 0.346; P_bridge_total_W: 1.4; Tj_HS_degC: 65.4; Tj_LS_static_degC: 53.8; breakdown_HS: cond: 0.173; sw: 0.338; qrr: 0.097; oss: 0.028 |
| 10A_16.8V_50kHz | P_HS_switching_FET_W: 0.751; P_LS_sync_FET_W: 0.476; P_LS_static_FET_W: 0.344; P_bridge_total_W: 1.57; Tj_HS_degC: 70; Tj_LS_static_degC: 53.8; breakdown_HS: cond: 0.172; sw: 0.422; qrr: 0.122; oss: 0.035 |
| 10A_26V_40kHz | P_HS_switching_FET_W: 0.893; P_LS_sync_FET_W: 0.42; P_LS_static_FET_W: 0.354; P_bridge_total_W: 1.67; Tj_HS_degC: 75.7; Tj_LS_static_degC: 54.1; breakdown_HS: cond: 0.177; sw: 0.523; qrr: 0.151; oss: 0.043 |

**Quyết định thiết kế:** FET nóng nhất (HS switching) ≈ 0.64 W @40 kHz/16.8 V -> Tj ≈ 65 °C; ở 26 V/40 kHz ≈ 0.89 W -> Tj ≈ 76 °C (< 125 °C mục tiêu, dư ~50 K cho sai số RθJA). Một FET/vị trí là đủ; layout phải đạt ≥ 1 in² đồng 2 oz cho mỗi FET (giả định RθJA = 40 °C/W). Tổn hao cả bridge 1.1-1.7 W.

## C-08 — Công suất tiêu tán DRV8701

- **Công thức:** P ≈ VM·(IVM + 2·Qg·f) + (VM - AVDD)·I_LDO  [S1 eq. (3)]
- **Điều kiện:** VM = 26 V, 40 kHz
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| VM [V] | 26 |
| IVM max [mA] | 9.5 |
| I_LDO ext [mA] (ASM) | 5 |
| f [kHz] | 40 |

| Kết quả | Giá trị |
|---|---|
| P_DRV8701_W | 0.44 |

**Quyết định thiết kế:** ≈ 0.4 W -> cần thermal pad hàn xuống GND plane có via; không cấp nguồn MCU từ AVDD/DVDD (giới hạn 30 mA).

## C-09 — Tụ bulk VM: ripple current và ripple điện áp

- **Công thức:** I_C,rms ≈ I·√(D(1-D)) ; C ≥ I·D(1-D)/(f·ΔV)
- **Điều kiện:** Worst case D = 0.5, 20 kHz, bỏ qua ESR
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| I [A] | 10 |
| D | 0.5 |
| f [kHz] | 20 |
| ΔV cho phép [V] | 0.3 |

| Kết quả | Giá trị |
|---|---|
| I_cap_rms_A | 5 |
| C_min_uF | 417 |
| dV_with_660uF_V | 0.189 |

**Quyết định thiết kế:** Bulk = 2 × 330 µF polymer (≥ 35 V, tổng ripple rating ≥ 5 A rms) + ≥ 4 × 10 µF X7R sát half-bridge. Giá trị 660 µF này là đầu vào cho tính predischarge của BMS.

## C-10 — Nhiệt khi stall ở ICHOP (FET và cuộn dây motor)

- **Công thức:** P_FET = ICHOP²·RDS,hot ; Tj = Ta + P·RθJA (steady, worst) ; ΔT_winding ≈ P·Rth_wh·(1 - e^(-t/τw))
- **Điều kiện:** Stall kéo dài ở 20 A, Ta = 40 °C
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| ICHOP [A] | 20 |
| RDS,hot [mOhm] | 3.41 |
| R_mot [Ohm] | 0.115 |
| Rth_wh [K/W] | 1.93 |
| τw [s] | 41.9 |
| t_stall [s] | 2 |

| Kết quả | Giá trị |
|---|---|
| P_FET_static_W | 1.36 |
| Tj_steady_degC | 95 |
| P_motor_winding_W | 46 |
| dT_winding_2s_K | 4.1 |

**Quyết định thiết kế:** FET chịu được stall 20 A kể cả steady-state (Tj ≈ 95 °C). Motor tiêu tán 46 W -> firmware cắt stall sau 2 s (ΔT cuộn dây ≈ 4 K) là đủ an toàn.

## C-11 — Điểm làm việc của motor tham chiếu (kiểm tra chéo dữ liệu)

- **Công thức:** T = kt·(I - I0)
- **Điều kiện:** 25 °C
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| kt [mNm/A] | 16.4 |
| I0 [A] | 0.241 |
| I_nom [A] | 6 |
| ICHOP [A] | 20 |

| Kết quả | Giá trị |
|---|---|
| T_at_Inom_mNm | 94.4 |
| T_at_ICHOP_mNm | 324 |

**Quyết định thiết kế:** T(I_nom) = 94.4 mNm khớp 94.9 mNm (nominal torque) của nguồn S3 -> bộ dữ liệu gián tiếp nhất quán. ICHOP 20 A cho ≈ 324 mNm khởi động.

## C-12 — Bộ chia đo VM cho ADC

- **Công thức:** V_ADC = VM·R_bot/(R_top + R_bot)
- **Điều kiện:** ADC 3.3 V
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| R_top [kOhm] | 100 |
| R_bot [kOhm] | 10 |
| ADC FS [V] | 3.3 |

| Kết quả | Giá trị |
|---|---|
| V_ADC_at_26V | 2.36 |
| VM_fullscale_V | 36.3 |

**Quyết định thiết kế:** 100 kΩ/10 kΩ: đo tới 36.3 V (bao vùng TVS clamp), 26 V -> 2.36 V. Thêm 100 nF tại ADC.

## C-13 — Thang đo SO (current sense) vào ADC MCU

- **Công thức:** SO = AV·R_sense·I + VOFF ; I_FS = (V_ADC_FS - VOFF)/(AV·R_sense)
- **Điều kiện:** SO chỉ hợp lệ trong pha drive (S1 p.16-17)
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| AV | 20 |
| R_sense [mOhm] | 5 |
| VOFF typ [V] | 0.05 |
| AVDD (SO max) [V] | 4.8 |

| Kết quả | Giá trị |
|---|---|
| SO_gain_V_per_A | 0.1 |
| I_ADC_fullscale_A | 32.5 |
| SO_at_ICHOP_V | 2.05 |

**Quyết định thiết kế:** 0.1 V/A, đo tới ≈ 32 A. SO có thể lên tới AVDD (4.4-5.2 V) -> cần R nối tiếp 1 kΩ + clamp về 3.3 V trước ADC. Lấy mẫu ADC đồng bộ giữa pha ON của PWM.

## C-14 — So sánh: tổn hao dẫn của H-bridge tích hợp (DRV8874) ở dòng mục tiêu

- **Công thức:** P = I²·(RDS,HS + RDS,LS)
- **Điều kiện:** TJ = 25 °C (giá trị nóng còn cao hơn)
- **Trạng thái:** Calculated (script)

| Đầu vào | Giá trị |
|---|---|
| RDS HS+LS typ 25 °C [mOhm] | 200 |
| IOUT peak abs [A] | 6 |

| Kết quả | Giá trị |
|---|---|
| P_at_6A_W | 7.2 |
| P_at_10A_W_(vượt định mức) | 20 |

**Quyết định thiết kế:** H-bridge tích hợp class 6 A không đáp ứng 10 A continuous / 20 A chop -> loại cho baseline; giữ làm phương án nếu motor thật ≤ 3 A.
