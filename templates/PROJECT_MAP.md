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
├── docs/              # Tài liệu có thẩm quyền, chỉ mục ở docs/README.md
├── refs/              # Tài liệu tham khảo, không có thẩm quyền
├── _backup/           # Bản sao lưu, dọn sau 30 ngày
└── .sandbox/          # File tạm. Gitignore
```

## 2. Ranh giới mã nguồn

`<src>/` tự đủ để build, chạy, test. Không tham chiếu ra ngoài dưới mọi hình thức: không `../` vượt khỏi thư mục, không đường dẫn tuyệt đối, không symlink, không đọc `docs/` hay `refs/`. File cần từ nơi khác copy vào `<src>/vendor/`, ghi nguồn và ngày copy ở `<src>/vendor/README.md`.

## 3. `<src>/`

```
<src>/
├── <manifest>         # package.json, project.godot, pyproject.toml...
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

## 4. `docs/`

Danh mục file ở [docs/README.md](docs/README.md).

## 5. `refs/`

| Thư mục | Chứa gì |
| --- | --- |
| `refs/<nhóm>/` | <ý tưởng, ảnh mẫu, mockup, tài liệu ngoài> |

## 6. Những gì không được xuất hiện

| Điều cấm | Phạm vi |
| --- | --- |
| `../` ra ngoài `<src>/`, đường dẫn tuyệt đối, symlink | `<src>/` |
| `_backup/`, file nháp, file tạm | `<src>/` |
| File rời ở gốc ngoài danh sách Mục 1 | Gốc |
| File không có trong danh mục này | Mọi nơi |

## 7. Ngưỡng kích thước

Đo ký tự bằng `wc -m`. Vượt "Báo": nêu và đề xuất tách. Sắp vượt "Cứng": tách trước, rồi mới thêm nội dung.

| Loại file | Báo khi | Cứng |
| --- | --- | --- |
| `AGENTS.md`, `CLAUDE.md` ở gốc | — | 150 dòng, 20.000 ký tự |
| `PROJECT_MAP.md`, `README.md` | — | 300 dòng, 40.000 ký tự |
| Tài liệu, `PLAN.md` | 32.000 ký tự | 40.000 ký tự |
| Mã nguồn viết tay, kể cả test | 400 dòng | 600 dòng |

Miễn: file sinh tự động, lockfile, `vendor/`, dữ liệu JSON/CSV. `refs/` chỉ báo, không bắt tách.
