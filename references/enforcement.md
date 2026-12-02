# Ép luật: script, hook, pre-commit, CI

Quy định chỉ nằm trong văn bản thì AI có thể quên. Dự án dùng skill này có bản copy script trong `.sefx-layout/scripts/` để kiểm cùng một cách trên mọi máy: hook Claude Code chặn lúc làm, pre-commit chặn lúc commit, CI chặn lúc push.

## Dựng mới

1. Chốt với người dùng: mức (`medium`/`pro`), thư mục mã nguồn và profile của từng thư mục, ngôn ngữ gốc.
2. Copy template từ `templates/` của skill:

   | Template | Đích | Ghi chú |
   | --- | --- | --- |
   | `AGENTS.md` | `AGENTS.md` | Mức `pro`: xóa mục `## Sơ đồ`, dùng `PROJECT_MAP.md` |
   | `CLAUDE.md` | `CLAUDE.md` | Một dòng `@AGENTS.md` |
   | `PROJECT_MAP.md` | `PROJECT_MAP.md` | Chỉ mức `pro` |
   | `design-README.md`, `open.md` | `design/README.md`, `design/open.md` | Mức `pro`, hoặc `medium` khi có quyết định thiết kế |
   | `config.json` | `.sefx-layout/config.json` | Điền `tier`, `sources`, `design`, `refs`, `base_lang` |
   | `gitignore.txt` | `.gitignore` | Gộp vào file có sẵn, thêm dòng của profile |
   | `claude-settings.json` | `.claude/settings.json` | Gộp khóa `hooks` vào file có sẵn |
   | `pre-commit` | `.githooks/pre-commit` | Chỉ mức `pro` |
   | `layout.yml` | `.github/workflows/layout.yml` | Chỉ mức `pro`, repo trên GitHub |

3. Copy mọi file `scripts/*.py` của skill vào `.sefx-layout/scripts/`.
4. Điền sơ đồ theo profile, trình người dùng duyệt, rồi tạo thư mục.
5. Mức `pro`: người dùng chạy (hoặc duyệt cho AI chạy) `git config core.hooksPath .githooks`; đây là đổi cấu hình git của repo. Đánh dấu file chạy được để máy macOS, Linux dùng được: `git update-index --chmod=+x .githooks/pre-commit` sau khi `git add`.
6. Chạy `python .sefx-layout/scripts/check_layout.py .`, sửa tới khi 0 lỗi. Commit cả `.sefx-layout/` (trừ `__pycache__/`).

Thêm `.claude/settings.json`, `.githooks/`, `.github/` là đổi cấu hình dự án: nêu rõ trong lượt trình duyệt.

## `config.json`

```json
{
  "tier": "medium",
  "sources": [{"path": "app", "profile": "game", "framework": "godot"}],
  "design": ["design"],
  "refs": ["refs"],
  "base_lang": "en",
  "allow": [],
  "backup_days": 30
}
```

| Khóa | Ý nghĩa |
| --- | --- |
| `tier` | `medium` hoặc `pro` |
| `sources` | Mỗi thư mục mã nguồn: `path` tính từ gốc, `profile` (`game`, `web-app`, `backend-cli`, `data-ml`), `framework` để người đọc biết bố cục theo engine nào |
| `design`, `refs` | Thư mục thiết kế đã chốt và tham khảo; bỏ trống khi chưa có |
| `base_lang` | Ngôn ngữ gốc của file ngôn ngữ |
| `allow` | Mẫu glob tính từ gốc, bỏ qua trong mọi kiểm. Chỉ cho ngoại lệ có chủ đích người dùng đã duyệt, mỗi mẫu kèm lý do trong sơ đồ |
| `backup_days` | Tuổi backup hết dùng |

## Lệnh

```sh
python .sefx-layout/scripts/check_layout.py .
```

| Tùy chọn | Tác dụng |
| --- | --- |
| `--mode fail` | Mã thoát 1 khi có lỗi (mặc định `warn`, mã 0) |
| `--new-only` | Bỏ qua lỗi đã ghi trong `baseline.json` |
| `--write-baseline` | Ghi lỗi hiện có vào `.sefx-layout/baseline.json` (thao tác ghi duy nhất của script) |
| `--src`, `--profile`, `--tier`, `--design`, `--refs`, `--base-lang`, `--backup-days`, `--allow <file>` | Thêm hoặc đè giá trị của `config.json`; dùng khi chưa có `config.json` |
| `--config <file>` | Đọc cấu hình từ file khác |
| `--version` | In phiên bản script |

Mã thoát 2: cấu hình sai (profile lạ, thư mục khai trong cấu hình không tồn tại). Máy chỉ có `python3` (macOS, Linux): thay `python` bằng `python3` trong lệnh, hook và pre-commit.

## Đọc kết quả

| Loại | Mức | Nghĩa |
| --- | --- | --- |
| `map` | lỗi | Thư mục hoặc file gốc không có trong sơ đồ |
| `size` | lỗi/cảnh báo | Vượt ngưỡng dòng hoặc ký tự |
| `outbound`, `link`, `src` | lỗi | Mã nguồn trỏ ra ngoài, symlink, `_backup/` hay `.sandbox/` trong mã nguồn |
| `link` | lỗi | Liên kết Markdown hoặc `@import` hỏng |
| `orphan` | lỗi | File trong `design/` không được chỉ mục nào trỏ tới |
| `unsettled`, `ledger` | cảnh báo | Dấu chưa chốt trong file thiết kế; sổ quá 20 mục |
| `locale` | lỗi/cảnh báo | Khóa thừa, file ngôn ngữ hỏng (lỗi); khóa thiếu, rỗng, chuỗi có dấu trong code (cảnh báo) |
| `locale-ui` | cảnh báo | Có vẻ là chuỗi giao diện viết thẳng trong code (dò heuristic) |
| `depth`, `crowded` | cảnh báo | Lồng quá 4 cấp ngoài mã nguồn; thư mục quá 20 file |
| `large`, `lfs` | lỗi/cảnh báo | File trên 100 MB không qua LFS (lỗi), trên 50 MB (cảnh báo); mức `pro` game, data/ML: tài sản nhị phân chưa có luật LFS (lỗi) |
| `secret` | lỗi | `.env` bị git theo dõi |
| `gitignore`, `backup`, `notebook` | cảnh báo | `_backup/` hoặc `.sandbox/` chưa gitignore; `_backup/` cạnh file; notebook còn output |
| `BACKUPS` | thông tin | Backup hết dùng hoặc phải giữ |

Kiểm dựa vào git (LFS, `.env`, gitignore) bỏ qua khi thư mục không phải repo git.

## Hook Claude Code

`templates/claude-settings.json`:

- `PreToolUse` với `Write`: tạo file mới trong thư mục chưa khai, hoặc file mới ở gốc chưa khai, bị chặn; AI nhận lý do, đề xuất vị trí cho người dùng, cập nhật sơ đồ sau khi được duyệt rồi tạo lại. Sửa file có sẵn, file trong `_backup/`, `.sandbox/`, `.claude/`, vendor và bên trong prototype không bị chặn.
- `Stop`: còn lỗi ngoài baseline thì không cho kết thúc lượt, AI nhận danh sách lỗi. Lần dừng thứ hai liên tiếp (`stop_hook_active`) luôn được cho qua, nên hook không lặp vô hạn. Lỗi do lượt làm việc gây ra thì sửa; lỗi khác thì báo người dùng và đề xuất.

Thử tay một hook:

```sh
echo '{"tool_input":{"file_path":"<gốc dự án>/misc/a.txt"}}' | python .sefx-layout/scripts/hook.py pre
```

Mã thoát 2 kèm lý do là chặn; 0 là cho qua. Hook gặp cấu hình sai thì cho qua và in cảnh báo, không chặn công việc.

## Pre-commit và CI (mức `pro`)

- `.githooks/pre-commit` chạy `check_layout.py . --mode fail --new-only`; còn lỗi mới thì không cho commit. Bỏ qua bằng `git commit --no-verify` chỉ khi người dùng quyết định.
- `.github/workflows/layout.yml` chạy cùng lệnh trên mỗi push và pull request. CI checkout không kéo file LFS; kiểm dùng con trỏ LFS và `.gitattributes`, vẫn đúng.

## Baseline

Dự án đang có thường có lỗi từ trước (file đã vượt ngưỡng, thư mục cũ). Để hook và CI chỉ chặn lỗi mới:

1. Rà soát, báo người dùng danh sách lỗi hiện có kèm đề xuất.
2. Người dùng đồng ý giữ tạm: chạy `--write-baseline`, commit `baseline.json`.
3. Baseline chỉ được giảm: sửa xong lỗi nào thì chạy lại `--write-baseline` để bỏ dòng đó. Không ghi baseline để che lỗi mới khi chưa có người dùng duyệt.

Baseline so theo loại lỗi và đường dẫn, không theo số dòng: file đã trong baseline mà dài thêm thì script không bắt, nên luật "không làm file đã vượt ngưỡng dài thêm" vẫn do AI giữ.

## Cập nhật script

Ở chế độ Rà soát, so `python .sefx-layout/scripts/check_layout.py --version` với `VERSION` trong `scripts/common.py` của skill. Bản trong dự án cũ hơn: đề xuất copy đè `scripts/*.py`, chạy lại, báo khác biệt trong kết quả.
