# Động cơ DC: chế độ chạy và thông số

## Bốn chế độ chạy

![Bốn chế độ chạy của cầu H](images/motor_modes.png)

- **Chỉnh tốc độ:** băm PWM chân EN. EN = 1 thì motor được cấp điện, EN = 0 thì phanh; tỉ lệ giữa hai pha quyết định điện áp trung bình.
- **Đảo chiều khi đang quay nhanh:** giảm tốc trước. Đảo đột ngột thì sức phản điện cộng với điện áp nguồn, dòng tăng vọt.
- **Không bao giờ bật Q2 và Q4 cùng lúc** (hoặc Q5 và Q6): nguồn bị chập thẳng xuống GND. DRV8701E tự chèn thời gian chết để tránh lỗi này.
- **Hãm tái sinh:** giảm duty nhanh, đảo chiều, thả trôi hoặc bị tải kéo thì motor thành máy phát, đẩy dòng về VM. Bản 24 V có ideal diode nên [mạch hãm](design.md) phải đốt phần này. Nếu nối thẳng với pin, giới hạn ≤ 5 A để BMS không cắt. ([TI SLVAF66, tr. 20–21](https://www.ti.com/lit/an/slvaf66/slvaf66.pdf))

## Thông số cần quan tâm

![Mạch tương đương và đường tốc độ của động cơ DC](images/motor_parameters.png)

| Thông số | Quyết định điều gì trên board | Motor tham chiếu |
| --- | --- | --- |
| Điện áp định mức | Dải nguồn, điện áp MOSFET | 12 V |
| Dòng định mức | Cỡ MOSFET, độ rộng đồng, tản nhiệt | 6 A |
| **Điện trở R** | Dòng kẹt trục = V/R, tức là mức giới hạn dòng | 0,115 Ω → 104 A |
| **Điện cảm L** | Tần số PWM, độ gợn dòng | 24,5 µH |
| Hằng số mô-men kt | Dòng cần cho tải | 16,4 mNm/A |
| Encoder | Đầu nối, timer của MCU | chưa có |

## Vì sao L quan trọng

![Ripple dòng với hai giá trị L](images/pwm_ripple.png)

L nhỏ thì dòng lên xuống mạnh trong mỗi chu kỳ PWM: motor nóng, chổi than mau mòn. Motor tham chiếu **không đạt** ở 20 kHz. Motor thật nên có L ≥ 117 µH; nếu không, thêm cuộn cảm nối tiếp hoặc tăng tần số PWM.

Nguồn: [DRV8701 datasheet](https://www.ti.com/lit/ds/symlink/drv8701.pdf) (Table 1, tr. 14). Số của motor lấy gián tiếp từ [trang maxon 148866](https://www.maxongroup.com/maxon/view/product/motor/dcmotor/re/re40/148866), cần đối chiếu lại.
