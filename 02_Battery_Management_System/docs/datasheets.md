# 02_Battery_Management_System — Datasheet index

**Chính sách lưu trữ:** datasheet/TRM của TI và product data sheet của Molicel có bản quyền và không kèm giấy phép phân phối lại → **không commit PDF**. Chỉ giữ link bản gốc, revision đã dùng, SHA-256 và phần cần đọc.

| Linh kiện | Vai trò (block) | Tài liệu | Revision đã dùng | SHA-256 (16 ký tự đầu) | Link bản gốc | Phần cần đọc trước schematic |
|---|---|---|---|---|---|---|
| Molicel INR-18650-P28A | Cell (B-01) | Product Data Sheet | PDF 2021-04-16 (`INR18650P28A-V2-80093`) | `925e9522826d1136` | https://www.molicel.com/wp-content/uploads/INR18650P28A-V2-80093.pdf | Toàn bộ (1 trang) |
| BQ76952 | AFE (B-03) | Datasheet | SLUSE13B (11/2021) | `5d89ba9a52308a06` | https://www.ti.com/lit/ds/symlink/bq76952.pdf | §6 Pin config; §7 Specs (p.7–31); §10.1.2 unused VC (p.35–36); §16 Application (p.64–75, gồm Table 16-3 unused pins p.75); §17 Power supply; §18 Layout (p.75–78) |
| BQ76952 | AFE (B-03) | Technical Reference Manual | SLUUBY2B (05/2022) | `89d061fa414c36e3` | https://www.ti.com/lit/ug/sluuby2/sluuby2.pdf | §5 Protections (p.29–51), §6.3 LDO, §7 power modes, §8 balancing, §13 data memory (giá trị/đơn vị từng tham số) |
| CSD18540Q5B | CHG/DSG FET (B-05) | Datasheet | SLPS488B (04/2017) | `2e43c4a2ac82af8a` | https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf | p.1, p.3, p.6 Fig. 8/10 (SOA cho SCD) |
| BQ76952EVM | Tham khảo schematic | EVM user guide | **Chưa tải** | – | Tìm trên TI product folder BQ76952 | Mapping VC cho < 16 cell, mạch BREG, PDSG |
| PFET predischarge, R 47 Ω pulse, shunt 2 mΩ, NTC 10 k, fuse, connector, NPN BREG | B-02, B-06, B-07, B-08, B-09 | – | **TBD** | – | – | Tiêu chí ở REQ-ELE-09/10/11, REQ-MEA-04, REQ-IF-03/06 |
