# Dự án đang có

## Áp skill lần đầu

1. Chốt mức và profile như dựng mới. Không di chuyển gì trước khi người dùng duyệt.
2. Tạo `.sefx-layout/config.json` và copy `scripts/` (xem [enforcement.md](enforcement.md)).
3. Viết sơ đồ theo cây hiện có (mục Sơ đồ trong `AGENTS.md` hoặc `PROJECT_MAP.md`), đánh dấu chỗ lệch chuẩn để hỏi.
4. Chạy script, báo cáo (mục dưới), chờ người dùng chọn: sửa ngay, hay ghi baseline rồi sửa dần.
5. Cài hook (và pre-commit, CI ở mức `pro`) sau khi đã có baseline hoặc 0 lỗi, để hook không chặn liên tục vì lỗi cũ.

Dự án đã dùng bản skill trước 2.0 (chưa có `.sefx-layout/`): làm bước 2, chuyển các cờ `--src`, `--design`, `--refs`, `--base-lang` đang dùng vào `config.json`, chuyển nội dung file `--allow` vào khóa `allow`, rồi làm tiếp bước 3–5.

## Báo cáo rà soát

- Liệt kê theo loại: file vượt ngưỡng, thư mục ngoài sơ đồ, file mồ côi, file thiết kế lẫn nội dung chưa chốt, liên kết hỏng, đường dẫn trỏ ra ngoài mã nguồn, khóa ngôn ngữ lệch, chuỗi giao diện trong code, file lớn và LFS, `.env` bị theo dõi, backup hết dùng, script trong dự án cũ hơn skill.
- Mỗi vấn đề kèm đề xuất cách sửa và lý do. Gom thành một lượt hỏi.
- Tài liệu thiết kế lẫn nội dung chốt và chưa chốt: không tự phân loại. Liệt kê các đoạn nghi chưa chốt, hỏi người dùng từng nhóm; phần người dùng không xác nhận là chốt thì chuyển vào sổ.
- File đã vượt ngưỡng: không tự tách. Chờ duyệt, tách từng file một, mỗi file một thay đổi riêng. Không làm file đã vượt ngưỡng "Cứng" dài thêm; số file vượt ngưỡng "Cứng" chỉ được giảm.
- Tách hoặc di chuyển file trong mã nguồn: chạy lại build và test của dự án.
- Di chuyển thư mục mà engine theo dõi bằng ID hoặc đường dẫn (Godot `res://`, Unity `.meta`, Unreal redirector): di chuyển trong editor của engine, không bằng lệnh shell.

## Nâng mức trung bình lên chuyên nghiệp

1. Tách mục `## Sơ đồ` của `AGENTS.md` thành `PROJECT_MAP.md` (template), `AGENTS.md` giữ dòng "Đọc khi nào" trỏ tới đó.
2. Tạo phần còn thiếu: `PLAN.md`, `design/` + `open.md`, `refs/`, `docs/` khi có người dùng ngoài, `CHANGELOG.md`.
3. Đổi `tier` thành `pro`; game và data/ML: thêm luật LFS vào `.gitattributes` và chuyển tài sản nhị phân có sẵn sang LFS (`git lfs migrate`, viết lại lịch sử: cần xác nhận riêng).
4. Cài pre-commit và CI.
5. Chạy script tới khi 0 lỗi hoặc chỉ còn lỗi trong baseline.

Mã nguồn giữ nguyên khi nâng mức.

## Hạ mức hoặc dừng áp

Dự án quay về dùng một lần: người dùng quyết. Gỡ hook trong `.claude/settings.json`, `.agents/hooks.json`, `.githooks/`, workflow; giữ `AGENTS.md` và sơ đồ làm tài liệu.
