# PROJECT_MAP

Sơ đồ **đóng** của dự án (mức chuyên nghiệp). Mọi thư mục và mọi file ở gốc phải có ở đây: thư mục mới hoặc file gốc mới thì đề xuất, chờ chủ dự án duyệt, cập nhật file này, rồi mới tạo. File mới trong thư mục đã khai: tạo theo quy ước tên. Ghi `(mở)` sau thư mục để không kiểm bên trong nó. Thấy file nằm sai chỗ thì báo, không tự dọn. File này chỉ ghi thứ ít đổi; tiến độ ở `PLAN.md`. Giới hạn: 300 dòng, 40.000 ký tự.

Mức: chuyên nghiệp. Cấu hình kiểm: `.sefx-layout/config.json`.

## 1. Gốc

```
<dự án>/
├── CLAUDE.md          # Một dòng: @AGENTS.md
├── AGENTS.md          # Quy định cứng, bảng "Đọc khi nào"
├── PROJECT_MAP.md     # File này
├── PLAN.md            # Tiến độ; khi tách thì là chỉ mục của plans/
├── plans/             # Kế hoạch từng task lớn tách từ PLAN.md. Không có thì bỏ
├── README.md          # Giới thiệu cho người
├── CHANGELOG.md
├── LICENSE
├── .githooks/         # pre-commit chạy kiểm layout
├── .github/           # workflow CI
├── <src>/             # Mã nguồn, tự đủ
├── design/            # Thiết kế đã chốt, chỉ mục ở design/README.md
├── refs/              # Tham khảo, bản nháp, bản ghi kiểm, không có thẩm quyền
├── docs/              # Tài liệu cho người dùng cuối. Không có thì bỏ
└── prototypes/        # (mở) Mỗi prototype một thư mục, tự đủ. Không có thì bỏ
```

Luôn được phép, không cần khai: `.git/`, `.gitignore`, `.gitattributes`, `.claude/`, `.agents/`, `.studio/`, `.vscode/`, `.idea/`, `.sefx-layout/`, `_backup/` (gitignore), `.sandbox/` (gitignore).

## 2. Ranh giới mã nguồn

`<src>/` tự đủ để build, chạy, test. Không tham chiếu ra ngoài dưới mọi hình thức: không `../` vượt khỏi thư mục, không đường dẫn tuyệt đối, không symlink, không đọc `design/` hay `refs/`. File cần từ nơi khác copy vào thư mục vendor, ghi nguồn và ngày copy ở `README.md` của thư mục đó.

## 3. `<src>/`

Profile: <profile>. Bố cục theo: <engine/framework>. Quy ước tên: <snake_case / kebab-case / PascalCase>. Kiểu chia: <theo tính năng / theo loại>.

```
<src>/
├── <manifest>         # package.json, project.godot, pyproject.toml...
├── <thư mục code>/
├── <thư mục tài sản>/ # (mở) CREDITS.md cho tài sản bên thứ ba
├── <thư mục dữ liệu>/
├── locale/            # Khi có từ 2 ngôn ngữ
├── tests/
└── vendor/            # Thư viện copy vào. Không sửa
```

Ngôn ngữ gốc: `en`. Các ngôn ngữ: <`en`, `vi`, ...>.

| Thư mục | Trách nhiệm |
| --- | --- |
| `<src>/<thư mục>/` | <một câu> |

Chiều phụ thuộc: <tầng A> ← <tầng B>. Cấm gọi ngược chiều. Dự án có sổ module máy đọc được (ví dụ `.studio/modules.json`): chỉ trỏ tới sổ đó, không chép lại chiều phụ thuộc ở đây.

## 4. `design/`

Chỉ chứa nội dung chủ dự án đã nói rõ là chốt. Danh mục file ở [design/README.md](design/README.md).

```
design/
├── README.md          # Chỉ mục "Đọc khi nào"
├── open.md            # Sổ giả định và nội dung chưa chốt
├── specs/             # Spec theo tính năng: hành vi, quy tắc, tiêu chí nghiệm thu. Không có thì bỏ
└── <chủ đề>/          # Theo profile
```

## 5. `refs/`

| Thư mục | Chứa gì |
| --- | --- |
| `refs/drafts/` | Bản nháp dài chưa chốt, được mục trong `design/open.md` liên kết tới |
| `refs/plan-archive/` | Phần `PLAN.md` đã xong, `<YYYY-MM>.md` |
| `refs/evidence/` (mở) | Bản ghi kiểm: báo cáo, ảnh chụp, mã băm, nhật ký đo, kết quả thí nghiệm |
| `refs/<nhóm>/` | <ý tưởng, ảnh mẫu, mockup, tài liệu ngoài> |

## 6. Ngoại lệ đã duyệt

Mỗi mẫu trong `allow` của `.sefx-layout/config.json` một dòng lý do.

| Mẫu | Lý do |
| --- | --- |
| <mẫu glob> | <lý do> |

## 7. Những gì không được xuất hiện

| Điều cấm | Phạm vi |
| --- | --- |
| `../` ra ngoài `<src>/`, đường dẫn tuyệt đối, symlink | `<src>/` |
| `_backup/`, file nháp, file tạm | `<src>/` |
| Thư mục hoặc file gốc không có trong sơ đồ | Mọi nơi |
| `TBD`, `TODO`, `chưa chốt`, `[giả định]` | `design/` ngoài `open.md` |
| `.env` bị git theo dõi, tài sản nhị phân ngoài LFS (game, data/ML) | Mọi nơi |

## 8. Ngưỡng kích thước

Đo ký tự, không đo byte. Vượt "Báo": nêu và đề xuất tách. Sắp vượt "Cứng": tách trước, rồi mới thêm nội dung.

| Loại file | Báo khi | Cứng |
| --- | --- | --- |
| `AGENTS.md`, `CLAUDE.md` ở gốc | — | 150 dòng, 20.000 ký tự |
| `PROJECT_MAP.md`, `README.md` | — | 300 dòng, 40.000 ký tự |
| Tài liệu, `PLAN.md` | 32.000 ký tự | 40.000 ký tự |
| Mã nguồn viết tay, kể cả test | 400 dòng | 600 dòng |
| File trong repo | 50 MB | 100 MB nếu không qua LFS |

Miễn: file sinh tự động, lockfile, vendor, dữ liệu JSON/CSV, notebook. `refs/` chỉ báo, không bắt tách.
