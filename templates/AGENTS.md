# AGENTS.md

Quy định cứng cho mọi AI agent trong repo này. Thiết kế, tiến độ và cấu trúc nằm ở các file trong bảng dưới, đọc theo tình huống, không đọc hết mỗi phiên. Giới hạn: 150 dòng, 20.000 ký tự.

**Dự án:** <tên> — <một câu mô tả>. Mức: <trung bình / chuyên nghiệp>. Profile: <game / web-app / backend-cli / data-ml>.

## Đọc khi nào

| Khi | Đọc |
| --- | --- |
| Bắt đầu một việc, cần biết việc đang mở | [PLAN.md](PLAN.md) |
| Tạo thư mục mới hoặc file mới ở gốc | Mục Sơ đồ dưới (mức chuyên nghiệp: [PROJECT_MAP.md](PROJECT_MAP.md)) |
| Cần quy định thiết kế | [design/README.md](design/README.md) |
| Sắp giả định, hoặc việc dựa vào nội dung chưa chốt | [design/open.md](design/open.md) |
| <tình huống cụ thể> | [design/<chủ đề>/<file>.md](design/<chủ đề>/<file>.md) |

`refs/`, `_backup/` và `.sandbox/` không phải luật hiện hành. Xóa dòng trỏ tới file dự án không có.

## Môi trường

<ngôn ngữ, phiên bản, framework, công cụ build và test; thứ bị cấm dùng>

## Quy định cứng

- Mọi thư mục và mọi file ở gốc phải có trong sơ đồ. Thư mục mới hoặc file gốc mới: đề xuất vị trí kèm lý do, chờ chủ dự án duyệt, cập nhật sơ đồ, rồi mới tạo. File mới trong thư mục đã khai: tạo theo quy ước tên, báo cuối lượt.
- Mã nguồn trong `<src>/` không trỏ ra ngoài thư mục đó: không `../` vượt ra ngoài, không đường dẫn tuyệt đối, không symlink, không đọc `design/` hay `refs/`.
- Ngưỡng: `AGENTS.md`/`CLAUDE.md` 150 dòng, 20.000 ký tự; chỉ mục 300 dòng, 40.000 ký tự; tài liệu và `PLAN.md` báo 32.000, cứng 40.000 ký tự; mã nguồn báo 400, cứng 600 dòng. Đo ký tự, không đo byte. Sắp vượt cứng: tách theo chủ đề, thêm dòng chỉ mục, không nén chữ.
- Backup đặt ở `_backup/` ở gốc dự án, giữ đường dẫn tương đối của file gốc (`_backup/<đường dẫn>/<tên>.<YYYYMMDD-HHmmss>.<đuôi>`), không đặt `_backup/` cạnh file.
- File trong `design/` chỉ chứa nội dung chủ dự án đã nói rõ là chốt. Giả định, đề xuất của AI và nội dung chưa chốt ghi vào `design/open.md` (mã `O-<số>`, nhẹ/nặng, ảnh hưởng, phụ thuộc, đề xuất). "Ok, làm đi" không phải chốt.
- Xin chốt (gom một lượt, kèm đề xuất) khi: việc sắp làm dựa vào mục nặng chưa chốt; mục mới phụ thuộc mục chưa chốt khác; xong một chặng trong `PLAN.md`; sổ quá 20 mục hoặc 32.000 ký tự. Nặng = sửa lại kéo theo nhiều chỗ (schema, kiến trúc, cơ chế lõi, lore, giao diện công khai).
- Tên biến, hàm, file, khóa dữ liệu bằng tiếng Anh.
- Có từ 2 ngôn ngữ: chuỗi hiển thị chỉ nằm trong file ngôn ngữ của `<src>/`, code chỉ gọi khóa; mọi file ngôn ngữ cùng bộ khóa với file gốc.
- Lỗi script do lượt làm việc gây ra thì sửa trước khi báo xong; lỗi có từ trước thì báo và đề xuất, không tự di chuyển hay tách file.
- <quy định riêng của dự án>

## Sơ đồ

Mức chuyên nghiệp: xóa mục này, sơ đồ nằm ở `PROJECT_MAP.md`. Ghi `(mở)` sau thư mục để không kiểm bên trong nó.

```
<dự án>/
├── CLAUDE.md          # Một dòng: @AGENTS.md
├── AGENTS.md          # File này
├── README.md
├── PLAN.md            # Khi việc nhiều bước
├── plans/             # Khi PLAN.md tách theo task lớn
├── <src>/             # Mã nguồn, tự đủ. Profile: <profile>. Bố cục theo: <engine/framework>. Tên: <quy ước>
│   ├── <thư mục>/
│   └── tests/
├── design/            # Khi có quyết định thiết kế; chỉ mục design/README.md, sổ design/open.md, spec theo tính năng ở design/specs/
└── refs/              # Khi có tài liệu tham khảo
```

## Kiểm trước khi báo xong

```powershell
python .sefx-layout/scripts/check_layout.py . --mode fail --new-only
```

```powershell
<lệnh build>
```

```powershell
<lệnh test>
```
