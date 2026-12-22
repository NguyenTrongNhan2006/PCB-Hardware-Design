# Board mẫu: LibreSolar BMS C1

Dùng cùng IC **BQ76952**, vẽ bằng KiCad, đã chế tạo và đo thử. Board này lớn hơn bài mình: 3–16 cell, 70–100 A. Bài mình chỉ 4 cell, 10 A nên mỗi vị trí 1 MOSFET là đủ, thay vì 4.

## Ảnh thật

<img src="images/bms_c1_photo.jpg" width="760" alt="Board LibreSolar BMS C1">
<img src="images/bms_c1_test_setup.jpg" width="520" alt="Board đang được thử với dây công suất và giắc cell">

Trái là phần công suất (MOSFET, cọc đấu dây), phải là phần đo cell.

## Schematic phần công suất

![Schematic MOSFET, shunt và mạch nạp trước](images/bms_c1_power_schematic.png)

- Q2–Q5 là CHG, Q6–Q9 là DSG, đặt quay lưng vào nhau.
- "Bus precharge circuit" là nhánh nạp trước: PMOS + 40 Ω, mắc từ điểm giữa ra PACK+.
- R45 là shunt, có hai chân riêng để đo.

## Schematic BQ76952

![Schematic BQ76952 và lọc cell](images/bms_c1_afe_schematic.png)

Mỗi dây cell qua 20 Ω và 220 nF rồi vào chân VC. Bài mình chỉ có 5 dây, các chân VC còn lại nối tắt.

## Layout

![Layout lớp trên có chú thích](images/bms_c1_layout.png)

## Mạch nạp trước chạy thật

<img src="images/bms_c1_precharge_scope.png" width="520" alt="Dạng sóng khi nạp trước tụ 1200 µF">

Tải có tụ 1200 µF. Vàng: PDSG bật. Xanh: chân DSG dâng dần theo điện áp tụ, sau đó nhảy lên khi MOSFET chính được bật.

Muốn xem thêm board đúng cỡ 4S bằng KiCad 10: [bms-4s-bq76920](https://github.com/RolandoRdzC/bms-4s-bq76920). Board đó đặt MOSFET ở cực âm, khác bài mình, và chưa được chế tạo.

## Nguồn và license

| Hình | Tác giả | License | Nguồn |
| --- | --- | --- | --- |
| Ảnh board, ảnh thử, dạng sóng | Libre Solar Technologies GmbH | CC BY-SA 4.0 | [LibreSolar/bms-c1](https://github.com/LibreSolar/bms-c1) |
| Schematic, layout | Martin Jäger, Libre Solar | CERN-OHL-W v2 | [LibreSolar/bms-c1/kicad](https://github.com/LibreSolar/bms-c1/tree/main/kicad) |

Schematic cắt từ PDF gốc; layout xuất bằng KiCad 10.0.8 và thêm nhãn; giữ nguyên license gốc. Ảnh chụp là bản v0.3, schematic và layout là bản v0.4.2.
