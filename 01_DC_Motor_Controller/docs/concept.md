# 01_DC_Motor_Controller — Concept (pre-schematic, Rev B)

| Mục | Nội dung |
|---|---|
| Trạng thái | **Draft — chờ review và chốt phạm vi** (chưa vẽ schematic) |
| Ngày | Rev B 2026-12-18 · Rev A 2026-12-17 |
| Thay đổi Rev B | Chuyển sang cấu trúc `docs/` + `scripts/`; vẽ lại block diagram: thêm đường dòng hồi PGND qua R_sense về nguồn (trước đó dòng motor và dòng shunt bị vẽ như hai nhánh rời), OUT1/OUT2 hai chiều, layout A4 theo devkit A56 |
| Tài liệu liên quan | [requirements.md](requirements.md) · [calculations.md](calculations.md) · [references.md](references.md) · [Block diagram](images/block_diagram.svg) · [PDF review](pdf/Concept_Review.pdf) |

## 1. Bài toán

Cần một board điều khiển **một motor DC chổi than (brushed DC) hai chiều** bằng H-bridge, dùng được với nguồn pack Li-ion 4S của project `02_Battery_Management_System` và với PSU phòng lab 12/24 V. Điểm khó thực sự không nằm ở việc "đảo chiều + PWM" mà ở ba chỗ:

1. **Dòng stall rất lớn so với dòng định mức.** Motor tham chiếu (maxon RE 40, 12 V) có R = 0.115 Ω → khi rotor đứng yên, I = V/R = 104 A @12 V và 146 A @16.8 V (C-01), trong khi dòng continuous chỉ 6 A. Không có giới hạn dòng phần cứng thì mỗi lần khởi động/kẹt tải là một lần quá dòng 15–25×.
2. **Ripple dòng phụ thuộc mạnh vào inductance của motor.** Motor coreless L = 24.5 µH cho ΔIpp = 7.3–8.6 A ở 20 kHz (C-04) — lớn hơn cả dòng định mức. Đây là thông số quyết định tần số PWM và tổn hao, nhưng thường bị bỏ qua khi chọn motor.
3. **Năng lượng hãm (regen) đổ ngược về bus.** Khi nguồn là pack có BMS, CHG FET có thể đang OFF (ví dụ sau OCC/COV) → dòng regen không vào được pack → bus VM bị bơm áp. Board phải tự bảo vệ (TVS + giới hạn regen bằng firmware).

## 2. Tình huống sử dụng

| Use case | Mô tả | Hệ quả thiết kế |
|---|---|---|
| UC-1 Bench bring-up | PSU 12 V có current limit, motor không tải | Kiểm chứng logic, PWM, chiều quay, đo SO |
| UC-2 Chạy với pack 4S | Nguồn từ BMS project 02 (10.0–16.8 V) | VM_min 9 V (sụt áp tải), giới hạn regen ≤ 5 A, ICHOP ≤ OCD1 của BMS |
| UC-3 Khởi động / kẹt tải | Rotor đứng yên, firmware ra lệnh 100 % duty | ICHOP 20 A cycle-by-cycle, stall timer 2 s |
| UC-4 Hãm / đảo chiều | Giảm tốc nhanh, đảo chiều khi đang quay | TVS trên VM, ramp giảm tốc trong firmware |
| UC-5 PSU 24 V | Motor 24 V (khi đổi motor) | VM_max 26 V, FET 60 V, TVS VRWM ≥ 26 V |

## 3. Phạm vi prototype đầu tiên (rev A)

**Trong phạm vi**

- 1 kênh full H-bridge, 4 × N-MOSFET rời + gate driver DRV8701E (PH/EN).
- Giới hạn dòng cycle-by-cycle (fixed off-time chopping) với VREF do DAC MCU đặt.
- Đo dòng (SO), đo VM, đo nhiệt độ board (NTC gần FET), ngõ vào encoder quadrature.
- Bảo vệ: fuse, chống ngược cực, TVS, UVLO/OCP/TSD của driver, stall/I²t/OV/UV/OT trong firmware.
- Giao tiếp với **STM32F407 devkit có sẵn trong repo** (`03_STM32F407VET6devkit_CAN`) qua header 3.3 V.

**Ngoài phạm vi rev A** (đưa vào open decisions nếu cần)

- MCU on-board, CAN transceiver on-board (dùng CAN của devkit).
- Điều khiển vòng kín tốc độ/vị trí ở mức sản phẩm (chỉ cần hook phần cứng: encoder + đo dòng).
- Brushless/BLDC, nhiều kênh, chứng nhận EMC.

## 4. Điều kiện vận hành dự kiến

| Thông số | Giá trị | Loại |
|---|---|---|
| Điện áp VM | 9–26 V (typ 14.4 V pack / 12 V PSU) | TGT |
| Dòng motor | 10 A continuous, ICHOP 20 A, stall ≤ 2 s | TGT |
| Nhiệt độ môi trường | 0–40 °C, bàn lab, không quạt | ASM |
| Tải tham chiếu | maxon RE 40 148866 (12 V, 150 W, graphite brushes) | SRC-INDIRECT |
| Logic | 3.3 V (STM32F407) | ASM |

## 5. Kiến trúc đề xuất

Xem [images/block_diagram.svg](images/block_diagram.svg) (bản PDF: [pdf/Block_Diagram.pdf](pdf/Block_Diagram.pdf); nguồn: `scripts/build_block_diagram.py`).

```
VIN+ 9–26 V → [B-01 F1 + NFET ngược cực + TVS] → [B-02 bulk 660 µF] → [B-03 H-bridge 4×CSD18540Q5B] ⇄ OUT1/OUT2 ⇄ motor
                                                                          ↑ GHx/GLx (VGS ≈ 9.5 V)   ↓ low-side source
VIN− ←──────────────── PGND (dòng hồi ≤ 22 A) ←──────────────────────── [B-05 R_sense 5 mΩ]
MCU (devkit) ⇄ [B-09 header] → PH/EN/nSLEEP → [B-04 DRV8701E] ← SP/SN (B-05) ; nFAULT/SNSOUT → B-09
DAC → [B-08 RC] → VREF → B-04 ;  SO/VM/NTC → [B-07 conditioning] → ADC ; encoder → [B-10] → B-09
```

Các lựa chọn chính:

| Lựa chọn | Giá trị | Lý do |
|---|---|---|
| Gate driver | **TI DRV8701E** (PH/EN) | Charge pump VM+9.5 V → cho phép 100 % duty (không cần bootstrap refresh); có sẵn CSA AV = 20 V/V, current chopping fixed off-time, VDS OCP, UVLO, TSD; VM 5.9–45 V phủ dải 9–26 V |
| Interface | PH/EN (biến thể "E") | 1 PWM + 1 GPIO; EN = 0 là brake slow-decay; coast qua nSLEEP. Biến thể "P" (IN1/IN2) chỉ cần nếu muốn coast chủ động từng chu kỳ |
| MOSFET | **TI CSD18540Q5B** ×4 | 60 V (≥ 2.3× VM_max), 2.2 mΩ max, Qg 41 nC, SON5×6; cùng part với BMS → giảm BOM |
| Current sense | 5 mΩ low-side, chung cho bridge | VSP = 100 mV @20 A, nằm giữa vùng 50–200 mV có gain đảm bảo (C-02) |
| PWM | 20 kHz mặc định, cấu hình 15–50 kHz | Trên ngưỡng nghe; thermal tính cho 40 kHz (C-07) |
| IDRIVE | 100/200 mA (pin High-Z) | t_r ≈ 67 ns, t_f ≈ 34 ns (C-06); footprint dự phòng 200 kΩ → 25/50 mA nếu ringing/EMI |

## 6. Phương án thay thế và đánh đổi

| Tiêu chí | **A. DRV8701 + 4 FET rời (chọn)** | B. H-bridge tích hợp (DRV8874) | C. 2 × half-bridge driver + PWM bù từ MCU |
|---|---|---|---|
| Dòng khả dụng | 10 A cont / 20 A chop — giới hạn bởi FET + PCB | 6 A peak abs max; RDS(on) HS+LS ≈ 200 mΩ → 7.2 W @6 A (C-14) | Như A |
| Giới hạn dòng phần cứng | Có (chopping + CSA) | Có (tích hợp) | Không — phải tự làm comparator/blanking |
| 100 % duty | Có (charge pump) | Có | Thường cần bootstrap refresh |
| Độ phức tạp PCB | Trung bình (power loop, Kelvin sense) | Thấp | Cao (dead-time, 2 driver, sense riêng) |
| Giá trị học tập về layout công suất | Cao | Thấp | Cao |
| Rủi ro chính | Layout power loop, ringing SHx | Không đủ dòng cho motor tham chiếu | Shoot-through do firmware |

**Kết luận:** A là phương án duy nhất trong ba đáp ứng 10 A/20 A mà vẫn có giới hạn dòng phần cứng. B chỉ hợp lý nếu motor thật có I_stall (đã giới hạn) ≤ ~3 A. C chỉ đáng làm nếu cần 4-quadrant synchronous control chi tiết hoặc PWM > 100 kHz (giới hạn fPWM của DRV8701).

## 7. Công cụ dự kiến

| Giai đoạn | Công cụ | Vai trò |
|---|---|---|
| Tính toán | Python 3 (`scripts/calc_motor.py`) | Nguồn duy nhất cho mọi con số CALC; chạy lại khi đổi motor/target |
| Mô phỏng | LTspice (ADI, miễn phí) | Transient H-bridge: ringing SHx với L_loop ước lượng, overshoot chopping, bus pump-up khi regen + TVS. Model MOSFET: lấy từ TI product folder nếu có (chưa xác minh) |
| Mô phỏng (tùy chọn) | TI TINA-TI / PSpice for TI | Nếu TI cung cấp model DRV8701 (chưa xác minh) |
| Thiết kế | Altium Designer | Schematic, PCB 4 lớp, rule cho power loop/Kelvin sense, xuất BOM/Gerber |
| Firmware test | STM32CubeIDE trên devkit repo 03 | PWM, DAC → VREF, ADC đồng bộ PWM, stall timer |
| Đo kiểm | PSU có current limit, oscilloscope ≥ 100 MHz + current probe, DMM, thermal camera hoặc thermocouple, tải cơ (phanh/kẹp rotor) | Kiểm chứng ICHOP, ripple, nhiệt, fault response (xem Requirements §6) |

## 8. Rủi ro và quyết định mở (tóm tắt)

Chi tiết và chủ sở hữu quyết định: [requirements.md §7](requirements.md#7-quyết-định-mở-và-giả-định-ảnh-hưởng-lớn).

- **D-01** Motor thật (R, L, I_nom, V): quyết định f_PWM, cuộn cảm nối tiếp, ICHOP.
- **D-02** Dải VM: 9–26 V (hiện tại) hay chỉ 4S (9–17 V) → đổi TVS, có thể dùng FET 40 V.
- **D-03** Phương án giao tiếp/nguồn với MCU: header tới devkit (hiện tại) hay MCU on-board.
- **D-04** Chính sách regen khi nguồn là pack có BMS.
