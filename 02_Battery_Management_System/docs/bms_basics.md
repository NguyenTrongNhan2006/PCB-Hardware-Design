# BMS cơ bản

BMS làm ba việc: **đo** từng cell, **cắt** khi nguy hiểm, **cân bằng** các cell.

## Đóng cắt bằng hai MOSFET

![Bốn trạng thái của CHG và DSG](images/fet_states.png)

Một MOSFET chỉ chặn được một chiều vì luôn có body diode bên trong. Muốn chặn cả sạc lẫn xả phải đặt hai con quay lưng vào nhau. Khi dòng chạy qua body diode, BQ76952 có thể tự bật lại MOSFET đó để nó không bị nóng.

## Khi nào cắt

![Ngưỡng điện áp và dòng](images/protection_limits.png)

- Ngưỡng dòng càng cao thì cắt càng nhanh.
- OCD1 (30 A) phải cao hơn dòng khởi động của motor (khoảng 22 A), nếu không BMS sẽ cắt nhầm.

| Nhiệt độ cell | Cho phép | BMS cắt |
| --- | :---: | :---: |
| Khi sạc | 5–45 °C | dưới 2 °C, trên 50 °C |
| Khi xả | −15–50 °C | dưới −20 °C, trên 55 °C |

## Cân bằng cell

![Cân bằng cell thụ động](images/cell_balancing.png)

Nguồn: [BQ76952 datasheet](https://www.ti.com/lit/ds/symlink/bq76952.pdf), [Technical Reference Manual](https://www.ti.com/lit/ug/sluuby2/sluuby2.pdf) (§5.2), [Molicel P28A](https://www.molicel.com/wp-content/uploads/INR18650P28A-V2-80093.pdf).
