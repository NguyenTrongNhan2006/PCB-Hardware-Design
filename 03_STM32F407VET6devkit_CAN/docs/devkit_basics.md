# Lý thuyết của board devkit

Bản rút gọn bằng hình. Bản đầy đủ có nguồn từng trang: [PDF 71 trang](report/STM32F407_Devkit_CAN_Report.pdf). Kiến thức nền (linh kiện, LDO, ERC, BOM, hàn) nằm ở [báo cáo project 01](../../01_DC_Motor_Controller/docs/report/DC_Motor_Controller_Report.pdf).

![Toàn bộ board: nửa STM32 và nửa Raspberry Pi gặp nhau ở bus CAN](images/t_sys.png)

## 1. Chín thứ để một con STM32 sống được

![Chín nhóm chân quanh U1](images/t_min.png)

- **VCAP** cần tụ 2,2 µF và không bao giờ nối 3,3 V: đó là lõi 1,2 V.
- **BOOT0** phải có điện trở kéo, nếu không board "hôm chạy hôm không".

Mỗi chân nguồn có một tụ 100 nF đứng sát, gọi là **tụ decoupling**. Tụ đặt xa thì dây cản mất ngụm dòng nhanh:

![Tụ xa và tụ gần](images/t_dec.png)

## 2. USB-C chỉ bật 5 V khi thấy Rd

![Chân CC và điện trở 5,1 kΩ](images/t_usb.png)

Hai chân CC, hai điện trở 5,1 kΩ riêng (R26, R27). Thiếu chúng thì cáp C sang C im lặng.

## 3. I²C: hai dây, mỗi chip một địa chỉ

![Bus I²C1 với ba chip](images/t_i2c.png)

Chip chỉ kéo dây xuống, nên cần R2, R3 kéo lên. 4,7 kΩ cho sườn lên khoảng 203 ns (tính), đủ cho 400 kHz.

## 4. CAN: nói bằng hiệu hai dây

![Nhiễu vào cả hai dây, lấy hiệu thì mất](images/t_candiff.png)

Cả bus có đúng **hai** điện trở 120 Ω, ở hai đầu xa nhất. Tắt nguồn, đo giữa CAN_H và CAN_L phải ra 60 Ω.

![Ba tình huống của JP1 và JP2](images/t_canterm.png)

> Y2 là thạch anh 8 MHz nên node Raspberry Pi chạy tối đa **500 kbps**. Muốn 1 Mbps thì đổi Y2 thành 16 MHz.

Phía Raspberry Pi:

```bash
# thêm vào config.txt: dtoverlay=mcp2515-can0,oscillator=8000000,interrupt=25
sudo ip link set can0 up type can bitrate 500000
```

## 5. Dòng đi bao nhiêu, về bấy nhiêu

![Dòng về trên mặt phẳng liền và mặt phẳng bị xẻ](images/t_return.png)

Dòng về chạy ngay dưới dây tín hiệu. Vì vậy lớp In1 để nguyên một tấm GND, không đi dây nào.

Tiếp theo: [cách bố trí và đi dây](layout.md).
