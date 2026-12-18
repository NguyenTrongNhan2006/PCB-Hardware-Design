# DC Motor Controller — H-bridge

**Nguyễn Trọng Nhân** · Rev B · 18/12/2026 · Altium Designer (dự kiến)

Bo điều khiển hai chiều một motor DC chổi than bằng H-bridge 4 MOSFET rời và gate driver DRV8701E. Nguồn từ pack Li-ion 4S của [BMS](../02_Battery_Management_System/README.md) hoặc PSU 12/24 V. Board được điều khiển bởi [STM32F407 devkit](../03_STM32F407VET6devkit_CAN/README.md) qua header 3,3 V.

**Đã xong giai đoạn pre-schematic.** Chưa vẽ schematic. Các con số dưới đây là kết quả tính bậc 1 bằng script; chưa mô phỏng, chưa đo.

| VM | Dòng liên tục | Giới hạn dòng (ICHOP) | PWM | Tj FET nóng nhất | Quyết định phải chốt |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 9–26 V | 10 A | 20 A, stall ≤ 2 s | 20 kHz (15–50) | 65 °C @16,8 V / 76 °C @26 V, 40 kHz | 5 (D-01…D-05) |

[Sơ đồ khối PDF](docs/pdf/Block_Diagram.pdf) · [Concept review PDF](docs/pdf/Concept_Review.pdf) · [Requirements](docs/requirements.md) · [Phép tính](docs/calculations.md)

## Kiến trúc hệ thống

[![Sơ đồ khối: đường công suất, gate driver DRV8701E, đo lường và giao tiếp MCU](docs/images/block_diagram.svg)](docs/pdf/Block_Diagram.pdf)

- **Đường công suất.** VIN đi qua F1, NFET chống ngược cực và TVS, tới tụ bulk 660 µF rồi vào H-bridge Q1–Q4 (CSD18540Q5B). Dòng hồi đi qua R_sense 5 mΩ ở low-side rồi về PGND của nguồn.
- **Gate driver và giới hạn dòng.** DRV8701E dùng charge pump VM + 9,5 V nên chạy được 100 % duty. Bộ khuếch đại dòng nội (AV = 20) cùng VREF 2,05 V từ DAC đặt ICHOP 20 A theo kiểu chopping với off-time cố định. VREF có pull-down để mặc định 0 A khi MCU chưa cấu hình.
- **Đo lường.** SO (0,1 V/A), VM và NTC đi qua khối điều hòa tín hiệu rồi vào ADC; encoder A/B vào timer của MCU.
- **Bảo vệ.** UVLO, OCP (VDS/VSP) và TSD của driver chỉ là lớp dự phòng. Lớp bảo vệ chính là ICHOP, stall timer, OV → brake và giới hạn regen ≤ 5 A (thấp hơn OCC của BMS).

Motor thật chưa được cung cấp. Baseline là maxon RE 40 148866, và motor này **không đạt** yêu cầu ripple ở 20–50 kHz vì L chỉ 24,5 µH (REQ-CTL-03). Muốn giữ 20 kHz, motor thật cần L ≥ 117 µH.

## Tài liệu

| File | Nội dung |
|---|---|
| [docs/concept.md](docs/concept.md) | Bài toán, use case, phạm vi prototype, kiến trúc, so sánh phương án, công cụ |
| [docs/requirements.md](docs/requirements.md) | Bảng requirements (ID, min/typ/max, nguồn, loại dữ liệu, trạng thái, pass/fail), truy vết block, kế hoạch test, quyết định mở |
| [docs/calculations.md](docs/calculations.md) | C-01…C-14: công thức, đầu vào, kết quả, quyết định (file sinh tự động) |
| [docs/references.md](docs/references.md) | Nguồn (trang/bảng/giá trị trích) và bảng dữ liệu đầu vào |
| [docs/datasheets.md](docs/datasheets.md) | Link datasheet gốc, revision, SHA-256 (không lưu PDF do bản quyền) |
| [docs/data/](docs/data) | `input_data.csv` (đầu vào) · `calc_results.json` (kết quả) |

## Tái lập

Chạy trong thư mục này. Cần Python 3, matplotlib, Node.js + Playwright Chromium và font DejaVu.

```sh
python3 scripts/calc_motor.py            # docs/data/calc_results.json, docs/calculations.md, hình
python3 scripts/build_block_diagram.py   # docs/images/block_diagram.svg, docs/pdf/Block_Diagram.pdf
python3 scripts/build_concept_review.py  # docs/pdf/Concept_Review.pdf
```
