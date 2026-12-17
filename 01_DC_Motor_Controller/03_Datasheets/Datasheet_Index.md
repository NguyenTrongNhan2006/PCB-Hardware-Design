# 01_DC_Motor_Controller — Datasheet index

**Chính sách lưu trữ:** datasheet của TI và trang dữ liệu maxon là tài liệu có bản quyền, không kèm giấy phép phân phối lại rõ ràng → **không commit PDF vào repo**. Thư mục này chỉ giữ link tới bản gốc, revision đã dùng và phần cần đọc. Khi tải về để làm việc, kiểm tra revision + SHA-256 dưới đây trùng với bản đã dùng cho tính toán; nếu nhà sản xuất ra revision mới, đọc mục "Revision History" và cập nhật `02_References/input_data.csv`.

| Linh kiện | Vai trò (block) | Tài liệu | Revision đã dùng | SHA-256 (16 ký tự đầu) | Link bản gốc | Phần cần đọc trước schematic |
|---|---|---|---|---|---|---|
| DRV8701E | Gate driver (B-04) | Datasheet | SLVSCX5B (07/2015) | `8f211bc6b6a0ae77` | https://www.ti.com/lit/ds/symlink/drv8701.pdf | §5 Pin Functions (p.3–4, bảng external components), §6 (p.5–8), §7.3.3–7.3.6 chopping/SO/IDRIVE (p.16–20), §7.3.13 faults (p.24), §7.3.14 reverse supply (p.25), §8.2 design procedure (p.28–29), Layout (cuối tài liệu) |
| CSD18540Q5B | H-bridge FET (B-03), reverse-polarity FET (B-01) | Datasheet | SLPS488B (04/2017) | `2e43c4a2ac82af8a` | https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf | p.1 Abs Max, p.3 §5.1–5.2, p.6 Fig. 8/10 (SOA), §7.2 Recommended PCB pattern |
| maxon RE 40 148866 | Motor tham chiếu | Product page (online) | Truy cập gián tiếp 2026-12-17 | – | https://www.maxongroup.com/maxon/view/product/motor/dcmotor/re/re40/148866 | Mở bằng trình duyệt, xác nhận bảng §3 của Requirements_Spec (D-05) |
| DRV8874 | Phương án thay thế (không chọn) | Datasheet | SLVSF66A (12/2019) | `fa2b0d0bdf490882` | https://www.ti.com/lit/ds/symlink/drv8874.pdf | p.1, p.4, p.6 (chỉ để đối chiếu trade-off) |
| TVS, fuse, bulk capacitor, buck 5 V, NTC, connector, shunt 5 mΩ | B-01, B-02, B-05, B-06, B-07 | – | **TBD** — chọn part khi chốt D-01…D-04 | – | – | Tiêu chí chọn nằm trong REQ-PWR-03/05/06/07/08, REQ-THM-04, REQ-IF-02 |
