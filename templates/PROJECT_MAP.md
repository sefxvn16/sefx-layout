# PROJECT_MAP

Danh mục **đóng** các thư mục và file của dự án. File hoặc thư mục không có ở đây thì không được tạo: đề xuất, chờ chủ dự án duyệt, cập nhật file này, rồi mới tạo. Thấy file nằm sai chỗ thì báo, không tự dọn. File này chỉ ghi thứ ít đổi; tiến độ ở `PLAN.md`. Giới hạn: 300 dòng, 40.000 ký tự.

## 1. Gốc

```
<dự án>/
├── CLAUDE.md          # Một dòng: @AGENTS.md
├── AGENTS.md          # Quy định cứng, bảng "Đọc khi nào"
├── PROJECT_MAP.md     # File này
├── PLAN.md            # Tiến độ
├── README.md          # Giới thiệu cho người
├── .gitignore
├── <src>/             # Mã nguồn, tự đủ
├── design/            # Thiết kế đã chốt, chỉ mục ở design/README.md
├── refs/              # Tham khảo, bản nháp, bản ghi kiểm, không có thẩm quyền
├── prototypes/        # Mỗi prototype một thư mục, tự đủ. Không có thì bỏ
├── _backup/           # Bản sao lưu, dọn sau 30 ngày
└── .sandbox/          # File tạm. Gitignore
```

## 2. Ranh giới mã nguồn

`<src>/` tự đủ để build, chạy, test. Không tham chiếu ra ngoài dưới mọi hình thức: không `../` vượt khỏi thư mục, không đường dẫn tuyệt đối, không symlink, không đọc `design/` hay `refs/`. File cần từ nơi khác copy vào `<src>/vendor/`, ghi nguồn và ngày copy ở `<src>/vendor/README.md`.

## 3. `<src>/`

```
<src>/
├── <manifest>         # package.json, project.godot, pyproject.toml...
│                      # Bố cục theo: <engine/framework, hoặc "tự đặt"> · Quy ước tên: <snake_case / kebab-case>
├── <thư mục code>/
├── <thư mục dữ liệu>/
├── locale/            # Khi có từ 2 ngôn ngữ: <mã>.json mỗi ngôn ngữ một file
├── tests/
└── vendor/            # Thư viện copy vào. Không sửa
```

Ngôn ngữ gốc: `en`. Các ngôn ngữ: <`en`, `vi`, ...>. File ngôn ngữ khác có đúng bộ khóa của file gốc.

| Thư mục / file | Trách nhiệm |
| --- | --- |
| `<path>` | <một câu> |

Chiều phụ thuộc: <tầng A> ← <tầng B>. Cấm gọi ngược chiều.

## 4. `design/`

Chỉ chứa nội dung chủ dự án đã nói rõ là chốt. Danh mục file ở [design/README.md](design/README.md).

```
design/
├── README.md          # Chỉ mục "Đọc khi nào"
├── open.md            # Sổ giả định và nội dung chưa chốt
└── <chủ đề>/          # Ví dụ: gameplay/, narrative/, ux/, brand/, tech/
```

| Thư mục | Chứa gì |
| --- | --- |
| `design/<chủ đề>/` | <một câu> |

## 5. `refs/`

| Thư mục | Chứa gì |
| --- | --- |
| `refs/drafts/` | Bản nháp dài chưa chốt, được mục trong `design/open.md` liên kết tới |
| `refs/plan-archive/` | Phần `PLAN.md` đã xong, `<YYYY-MM>.md` |
| `refs/evidence/` | Bản ghi kiểm: báo cáo, ảnh chụp, mã băm, nhật ký đo |
| `refs/<nhóm>/` | <ý tưởng, ảnh mẫu, mockup, tài liệu ngoài> |

## 6. Những gì không được xuất hiện

| Điều cấm | Phạm vi |
| --- | --- |
| `../` ra ngoài `<src>/`, đường dẫn tuyệt đối, symlink | `<src>/` |
| `_backup/`, file nháp, file tạm | `<src>/` |
| File rời ở gốc ngoài danh sách Mục 1 | Gốc |
| Giả định, "TBD", nội dung chưa chốt | `design/` ngoài `open.md` |
| File không có trong danh mục này | Mọi nơi |

## 7. Ngưỡng kích thước

Đo ký tự, không đo byte: `LC_ALL=C.UTF-8 wc -m <file>` (`wc -m` không có locale UTF-8 trả số byte). Vượt "Báo": nêu và đề xuất tách. Sắp vượt "Cứng": tách trước, rồi mới thêm nội dung.

| Loại file | Báo khi | Cứng |
| --- | --- | --- |
| `AGENTS.md`, `CLAUDE.md` ở gốc | — | 150 dòng, 20.000 ký tự |
| `PROJECT_MAP.md`, `README.md` | — | 300 dòng, 40.000 ký tự |
| Tài liệu, `PLAN.md` | 32.000 ký tự | 40.000 ký tự |
| Mã nguồn viết tay, kể cả test | 400 dòng | 600 dòng |

Miễn: file sinh tự động, lockfile, `vendor/`, dữ liệu JSON/CSV. `refs/` chỉ báo, không bắt tách.
