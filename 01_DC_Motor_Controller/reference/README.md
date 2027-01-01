# Board mẫu: cầu H

Hình để tham khảo khi vẽ, không phải thiết kế của project này. Xem theo thứ tự từ dễ đến sát bài.

## Module thật

<img src="images/drv8871_module_photo.jpg" width="520" alt="Module cầu H DRV8871 của Adafruit">

Adafruit DRV8871: cả cầu H nằm trong một IC, chỉ cần tụ, điện trở đặt dòng (Rlim) và hai đầu nối. Board của mình có cùng các phần này, nhưng tách MOSFET ra ngoài để chịu dòng lớn hơn.

## 1. Cầu H cơ bản với IR2110

![Schematic cầu H với IR2110](images/hbridge_ir2110_schematic.png)

- **Học:** cách vẽ đúng hình chữ H, mỗi nửa cầu một driver, tín hiệu HIN/LIN bắt chéo hai bên.
- **Đừng chép:** không có shunt nên không giới hạn được dòng; diode bootstrap 1N4007 quá chậm cho PWM 20 kHz.

## 2. DRV8701 và MOSFET rời

Cùng gate driver với project này, làm bằng KiCad.

<img src="images/hbridge_drv8701_3d.png" width="760" alt="Board hai cầu H dùng DRV8701">

![Schematic DRV8701](images/hbridge_drv8701_schematic.png)

- **Học:** tụ quanh DRV8701 (C14, C15, C12, C13), shunt R20 nối SP/SN, chia áp đặt VREF.
- **Khác bài mình:** shunt 50 mΩ chỉ cho khoảng 3 A; Rev A của mình dùng 20 mΩ, cắt dòng tối đa khoảng 8 A. Board này chưa có cầu chì và chống ngược cực.

![Layout nửa trái của board, lớp trên](images/hbridge_drv8701_layout.png)

- **Học:** MOSFET nằm sát đầu nối motor; VM và OUT là mảng đồng lớn; shunt có via tản nhiệt; tụ sát IC.

## Nguồn và license

| Hình | Tác giả | License | Nguồn |
| --- | --- | --- | --- |
| drv8871_module_photo | Limor Fried/Ladyada, Adafruit Industries | CC BY-SA 3.0 | [Adafruit-DRV8871-Breakout-PCB](https://github.com/adafruit/Adafruit-DRV8871-Breakout-PCB) |
| hbridge_ir2110_schematic | Mohamed Yousry Ragab | MIT | [H-bridge-PCB](https://github.com/Mohamed-U3/H-bridge-PCB) |
| hbridge_drv8701_* | C. Janus (CaptainJaja) | CERN-OHL-S v2 | [DRV8701_2Motors](https://github.com/CaptainJaja/DRV8701_2Motors) |

Ảnh module đã thu nhỏ. Schematic và layout xuất từ file gốc bằng KiCad 10.0.8, đã cắt và thêm nhãn; giữ nguyên license gốc. Hình 3D là render, không phải ảnh chụp.

> Adafruit invests time and resources providing this open source design, please support Adafruit and open-source hardware by purchasing products from [Adafruit](https://www.adafruit.com)!
