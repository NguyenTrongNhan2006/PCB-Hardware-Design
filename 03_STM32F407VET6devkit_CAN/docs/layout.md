# Cách bố trí và đi dây board 50 × 50 mm

Mọi con số đo trên file A58 bằng `scripts/measure.py`. Bản đầy đủ: phần 03 của [PDF](report/STM32F407_Devkit_CAN_Report.pdf).

## 1. Sáu bước đặt linh kiện

![Sáu bước, mặt trước và mặt sau](images/b_steps.png)

Thứ bị cố định trước (lỗ vít, USB, nút, màn hình), rồi MCU, rồi tụ và thạch anh. Repo không ghi lại thứ tự tác giả đã làm; đây là trình tự sắp lại từ kết quả.

**Xoay MCU** là quyết định lời nhất: U1 xoay 180° để bốn cạnh nhìn về bốn nhóm bạn.

![Hướng của U1](images/b_orient.png)

## 2. Tụ đứng cạnh ai

![Khoảng cách từ chân nguồn U1 tới tụ](images/b_dec.png)

Sáu trong tám chân nguồn của U1 có tụ trong 5 mm. Ba chip khác thì không:

![Tụ của U11, U12, U14 ở xa](images/b_swap.png)

KiCad coi mọi tụ 100 nF cùng net là như nhau, nên không báo gì.

## 3. Bốn lớp

![In1 GND liền, In2 vừa nguồn vừa tín hiệu](images/b_planes.png)

| Lớp | Việc | Đo được |
| --- | --- | --- |
| F.Cu | 47 linh kiện dán, tín hiệu | 1,1 m dây |
| In1 | GND liền | phủ 83,7 %, 0 dây |
| In2 | 3,3 V, 5 V, tín hiệu | 1,1 m dây |
| B.Cu | 56 linh kiện dán, tín hiệu | 1,2 m dây |

Thạch anh có vùng cấm riêng, viết thành luật DRC:

![Dây thạch anh và vùng cấm](images/b_xtal.png)

## 4. Ba tụ đã dời

**C4 (A57).** Ở A56 nó nằm dưới module U10, nơi ST cấm đặt linh kiện ([UM2502](https://www.st.com/resource/en/user_manual/um2502-stlinkv3mods-and-stlinkv3mini-debuggerprogrammer-tiny-probes-for-stm32-microcontrollers-stmicroelectronics.pdf) trang 28). DRC không thấy vì footprint U10 không có courtyard (đường bao chiếm chỗ).

![C4 dưới U10 ở bản A56](images/b_c4.png)

Giờ C4 ở mặt sau, dưới chân nguồn U4:

![Chỗ mới của C4](images/b_c4fix.png)

**C40 (A58)** về dưới bụng U12, đường đồng từ 31,3 còn 5,4 mm:

![Chỗ mới của C40](images/b_c40fix.png)

**C37** vào chỗ cũ của C40. U11 vẫn cách tụ 11,5 mm: nó đứng sát U14 nên không còn chỗ nào gần hơn đáng kể.

## 5. Nên sửa ở bản sau

![Tám điểm theo thứ tự](images/b_review.png)

**MAP_ADC dài 84 mm** từ tụ lọc tới chân ADC, trong khi IAT_ADC chỉ 19 mm:

![Hai kênh ADC](images/b_adc.png)

## 6. Đặt board ở JLCPCB

Nạp ba file: [Gerber và drill](../hardware/fab/STM32F407_DEVKIT_A58_gerber.zip), [vị trí linh kiện](../hardware/fab/STM32F407_DEVKIT_A58_cpl.csv), [BOM](../bom/STM32F407_DEVKIT.csv).

Chọn: 4 lớp, 1,6 mm, ENIG, chồng lớp **JLC04161H-3313**, lắp Standard hai mặt, viền 10 mm bốn phía. Lý do và cách soát preview: bài 03.10 của PDF.

## 7. Soát lại

```bash
python3 scripts/collide.py        # linh kiện va nhau trong mô hình 3D
python3 scripts/build_report.py   # vẽ lại hình và PDF
python3 scripts/export_fab.py     # DRC rồi xuất Gerber, drill, CPL
```

- [x] DRC, ERC, so schematic với board: 0 lỗi (KiCad 10.0.9)
- [ ] Tách U11 và U14 để có chỗ cho tụ
- [x] Chốt mã LCSC, xuất file đặt board (02/01/2027)
- [ ] Xem preview trên trang JLCPCB
- [ ] Tìm nguồn mua U2 BMP280: LCSC đã ngừng bán
- [ ] Đo trên board thật
