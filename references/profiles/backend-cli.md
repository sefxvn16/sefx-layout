# Profile `backend-cli`

Dùng cho server và API, công cụ dòng lệnh, thư viện, script tự động hóa dùng lặp lại. Nguyên tắc chung: bắt đầu phẳng theo chuẩn ngôn ngữ, chỉ tách thư mục khi số file hoặc trách nhiệm đòi hỏi.

## Bố cục mã nguồn theo ngôn ngữ

| Ngôn ngữ | Nhỏ | Lớn hơn | Test | Tên file |
| --- | --- | --- | --- | --- |
| Go | `go.mod`, `main.go` và các file ở gốc thư mục mã nguồn | `cmd/<tên lệnh>/`, `internal/<gói>/` (trình biên dịch chặn import từ ngoài) | `*_test.go` cạnh file; dữ liệu test ở `testdata/` | Gói chữ thường, file `snake_case` |
| Python | `pyproject.toml`, `src/<gói>/` (src layout) | Gói con theo trách nhiệm trong `src/<gói>/` | `tests/` | `snake_case` |
| Node/TypeScript | `package.json`, `src/` | `src/<trách nhiệm>/`; nhiều gói thì workspace `packages/<tên>/` | Cạnh file hoặc `test/` | `kebab-case` |
| Rust | `Cargo.toml`, `src/main.rs` hoặc `src/lib.rs` | Module trong `src/`; nhiều crate thì workspace `crates/<tên>/` | Unit trong file; tích hợp ở `tests/`; `benches/`, `examples/` | `snake_case` |
| .NET | `<Tên>.sln`, `src/<Project>/` | Nhiều project theo tầng trong `src/` | `tests/<Project>.Tests/` | `PascalCase` |
| Script PowerShell/Bash | File ở gốc thư mục mã nguồn | `lib/` cho hàm dùng chung | `tests/` (Pester, bats) | `kebab-case` (PowerShell: `Verb-Noun.ps1`) |

Cấu trúc bên trong gói (tầng, module, feature) là kiến trúc code: khai các thư mục cấp đầu trong sơ đồ, đánh dấu `(mở)` thư mục gói khi cây gói đổi thường xuyên.

Sơ đồ mẫu (Python):

```
app/
├── pyproject.toml
├── src/
│   └── <gói>/         # (mở)
├── tests/
└── migrations/        # (mở) sinh bởi công cụ migration
```

## `design/`

```
design/
├── README.md
├── open.md
├── spec/              # hành vi: lệnh CLI và cờ, endpoint, quy tắc nghiệp vụ, mã lỗi
└── tech/              # kiến trúc, mô hình dữ liệu, hạ tầng, bảo mật
```

Danh sách lệnh hoặc endpoint theo luật "Danh mục thực thể". Schema mà mã nguồn đọc (OpenAPI, JSON Schema, protobuf, SQL migration) nằm trong mã nguồn; `design/` liên kết tới. Đổi giao diện công khai (cờ CLI, endpoint, schema) là mục nặng trong sổ giả định.

## `docs/` (mức `pro`)

Hướng dẫn cài và dùng, tài liệu API công khai của thư viện, ví dụ. Tài liệu sinh tự động từ mã (godoc, Sphinx autodoc, rustdoc, TypeDoc) không commit, trừ khi dự án xuất bản từ repo.

## Bí mật và cấu hình

- Cấu hình đọc từ biến môi trường hoặc file trong mã nguồn; `.env` gitignore, `.env.example` liệt kê biến.
- Đường dẫn dữ liệu chạy (log, cache, upload) cấu hình qua biến môi trường với giá trị mặc định nằm trong thư mục mã nguồn hoặc thư mục hệ thống chuẩn (`%APPDATA%`, `~/.local/share`), không trỏ vào `design/` hay `refs/`.

## Gitignore thêm

```
__pycache__/
*.pyc
.venv/
.pytest_cache/
.mypy_cache/
.ruff_cache/
dist/
build/
target/
**/bin/Debug/
**/bin/Release/
**/obj/
.env
.env.*
!.env.example
```
