# Battery Management System — 4S2P Li-ion

**Nguyễn Trọng Nhân** · Rev B · 18/12/2026 · Altium Designer (dự kiến)

BMS cho pack 4S2P Molicel INR-18650-P28A, cấp nguồn cho [DC Motor Controller](../01_DC_Motor_Controller/README.md). AFE TI BQ76952 tự bảo vệ không cần host; FET CHG/DSG đặt high-side nên PACK− luôn chung GND với tải và host. Host là [STM32F407 devkit](../03_STM32F407VET6devkit_CAN/README.md) qua I²C.

**Đã xong giai đoạn pre-schematic.** Chưa vẽ schematic. Ngưỡng bảo vệ và các con số là kết quả tính bậc 1 bằng script; chưa mô phỏng, chưa đo.

| Pack | Dòng xả liên tục | Sạc | COV / CUV | OCD1 / OCD2 / SCD | Quyết định phải chốt |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 10,0–16,8 V · 5,6 Ah | 10 A (20 A ≤ 2 s) | 3 A CC-CV 16,8 V | 4,2504 / 2,5300 V/cell | 30 / 40 / 100 A | 6 (D-01…D-06) |

[Sơ đồ khối PDF](docs/pdf/Block_Diagram.pdf) · [Concept review PDF](docs/pdf/Concept_Review.pdf) · [Requirements](docs/requirements.md) · [Phép tính](docs/calculations.md)

## Kiến trúc hệ thống

[![Sơ đồ khối: AFE BQ76952, đường công suất high-side và host](docs/images/block_diagram.svg)](docs/pdf/Block_Diagram.pdf)

- **Đường công suất.** Đi từ đỉnh cell stack qua F1 → Q1 CHG (phía cell) → Q2 DSG (phía pack) → PACK+. PFET PDSG + 47 Ω chỉ mắc song song Q2, để nạp trước tụ 660 µF của motor controller (bật thẳng DSG sẽ gây inrush ≈ 312 A, vượt ngưỡng SCD). Dòng hồi đi từ PACK− qua R_sense 2 mΩ về BAT−. Topology theo BQ76952 datasheet Fig. 16-1.
- **Giám sát.** Cell tap đi qua lọc RC 20 Ω / 0,1 µF vào VC0–VC4 (các chân VC5–16 nối tắt). SRP/SRN đo dòng ±100 A; ba NTC 10 kΩ đặt trên cell và ở FET/shunt.
- **Bảo vệ tự động.** COV, CUV, OCC, OCD1/2, SCD, OT/UT xếp tầng không chồng lấn với tải đỉnh 21,7 A của motor controller. Điều kiện phục hồi của từng lỗi nằm ở `docs/requirements.md` §5.6.
- **Host.** I²C 400 kHz, ALERT, CFETOFF/DFETOFF. REG1 3,3 V qua NPN ở chân BREG cấp cho pull-up; devkit cấp nguồn riêng qua USB.

Giới hạn của cell (datasheet) được tách riêng khỏi vùng vận hành và ngưỡng AFE của pack (requirements §4). Điểm cần chú ý: biên giữa COV và điện áp CV của charger chỉ còn 14 mV nếu charger có sai số ±0,5 % (D-03).

## Tài liệu

| File | Nội dung |
|---|---|
| [docs/concept.md](docs/concept.md) | Bài toán, use case, phạm vi prototype, kiến trúc, so sánh phương án, công cụ |
| [docs/requirements.md](docs/requirements.md) | Giới hạn cell vs ngưỡng pack, requirements, cấu hình bảo vệ, phản ứng lỗi và phục hồi, kế hoạch test, quyết định mở |
| [docs/calculations.md](docs/calculations.md) | C-01…C-11 (file sinh tự động) |
| [docs/references.md](docs/references.md) | Nguồn (trang/bảng/giá trị trích) và bảng dữ liệu đầu vào |
| [docs/datasheets.md](docs/datasheets.md) | Link datasheet/TRM gốc, revision, SHA-256 (không lưu PDF do bản quyền) |
| [docs/data/](docs/data) | `input_data.csv` (đầu vào) · `calc_results.json` (kết quả) |

## Tái lập

Chạy trong thư mục này. Cần Python 3, matplotlib, Node.js + Playwright Chromium và font DejaVu.

```sh
python3 scripts/calc_bms.py              # docs/data/calc_results.json, docs/calculations.md, hình
python3 scripts/build_block_diagram.py   # docs/images/block_diagram.svg, docs/pdf/Block_Diagram.pdf
python3 scripts/build_concept_review.py  # docs/pdf/Concept_Review.pdf
```
