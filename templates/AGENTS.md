# AGENTS.md

Quy định cứng cho mọi AI agent trong repo này. Thiết kế, tiến độ và cấu trúc nằm ở các file trong bảng dưới, đọc theo tình huống, không đọc hết mỗi phiên. Giới hạn: 150 dòng, 20.000 ký tự.

**Dự án:** <tên> — <một câu mô tả>.

## Đọc khi nào

| Khi | Đọc |
| --- | --- |
| Bắt đầu một việc, cần biết việc đang mở | [PLAN.md](PLAN.md) |
| Tạo file hoặc thư mục mới, không chắc đặt ở đâu | [PROJECT_MAP.md](PROJECT_MAP.md) |
| Cần quy định thiết kế (gameplay, cốt truyện, UI/UX, thương hiệu, công nghệ) | [design/README.md](design/README.md) |
| Sắp giả định, hoặc việc dựa vào nội dung chưa chốt | [design/open.md](design/open.md) |
| <tình huống cụ thể> | [design/<chủ đề>/<file>.md](design/<chủ đề>/<file>.md) |

`refs/`, `_backup/` và `.sandbox/` không phải luật hiện hành.

## Môi trường

<ngôn ngữ, phiên bản, framework, công cụ build và test; thứ bị cấm dùng>

## Quy định cứng

- Không tạo file hoặc thư mục không có trong [PROJECT_MAP.md](PROJECT_MAP.md).
- Mã nguồn trong `<src>/` không trỏ ra ngoài thư mục đó: không `../` vượt ra ngoài, không đường dẫn tuyệt đối, không symlink.
- File vượt ngưỡng ở [PROJECT_MAP.md](PROJECT_MAP.md) Mục 7: tách theo chủ đề, thêm dòng chỉ mục cho từng phần, không nén chữ.
- Backup đặt ở `_backup/` ở gốc dự án, giữ đường dẫn tương đối của file gốc (`_backup/<đường dẫn>/<tên>.<YYYYMMDD-HHmmss>.<đuôi>`), không đặt `_backup/` cạnh file.
- File trong `design/` chỉ chứa nội dung chủ dự án đã nói rõ là chốt. Giả định, đề xuất của AI và nội dung chưa chốt ghi vào `design/open.md` (mã `O-<số>`, nhẹ/nặng, ảnh hưởng, phụ thuộc, đề xuất). "Ok, làm đi" không phải chốt.
- Xin chốt (gom một lượt, kèm đề xuất) khi: việc sắp làm dựa vào mục nặng chưa chốt; mục mới phụ thuộc mục chưa chốt khác; xong một chặng trong `PLAN.md`; sổ quá 20 mục hoặc 32.000 ký tự. Nặng = sửa lại kéo theo nhiều chỗ (schema, kiến trúc, cơ chế lõi, lore, giao diện công khai).
- Tên biến, hàm, file, khóa dữ liệu bằng tiếng Anh.
- Có từ 2 ngôn ngữ: chuỗi hiển thị chỉ nằm trong `<src>/locale/<mã>.json`, code chỉ gọi khóa. Chọn ngôn ngữ lúc chạy: lựa chọn đã lưu của người dùng → ngôn ngữ hệ thống → múi giờ → ngôn ngữ gốc. Tự dò không ghi đè lựa chọn của người dùng.
- <quy định riêng của dự án>

## Kiểm trước khi báo xong

```powershell
<lệnh build>
```

```powershell
<lệnh test>
```
