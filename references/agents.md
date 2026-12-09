# Khai báo và hook theo từng AI

Lõi của skill (`SKILL.md`, `AGENTS.md`, `PROJECT_MAP.md`, `check_layout.py`, `pre-commit`, CI) dùng chung cho mọi AI. Phần cài đặt skill, file khai báo và giao thức hook riêng của từng AI nằm tại đây.

| Thành phần | Claude Code | Antigravity |
| --- | --- | --- |
| Cài skill (toàn máy) | `~/.claude/skills/sefx-layout` | `~/.gemini/config/skills/sefx-layout` |
| Cài skill (riêng dự án) | `.claude/skills/sefx-layout` | `.agents/skills/sefx-layout` |
| File luật agent tự đọc | `CLAUDE.md` (1 dòng `@AGENTS.md`) | `AGENTS.md` (đọc trực tiếp) |
| Cấu hình hook trong dự án | `.claude/settings.json` | `.agents/hooks.json` |
| Template hook | `templates/claude-settings.json` | `templates/agy-hooks.json` |
| Lệnh hook | `hook.py pre` / `hook.py stop` | `hook.py agy-pre` / `hook.py agy-stop` |
| Thư mục gốc được miễn | `.claude/` | `.agents/` |

## Claude Code

- **Khai báo luật:** tạo `CLAUDE.md` một dòng `@AGENTS.md` ở gốc dự án. Claude Code chỉ tự đọc `AGENTS.md` khi không có `CLAUDE.md` ở thư mục làm việc hoặc thư mục cha, nên import giữ một nguồn luật duy nhất.
- **Cài hook:** gộp khóa `hooks` từ `templates/claude-settings.json` vào `.claude/settings.json`:
  - `PreToolUse` (matcher `Write`): chạy `hook.py pre`, đọc `tool_input.file_path`. Chặn tạo file mới ở thư mục hoặc file gốc chưa khai; sửa file có sẵn, file trong `_backup/`, `.sandbox/`, `.claude/`, `.agents/`, `.studio/`, vendor và bên trong prototype không bị chặn.
  - `Stop`: chạy `hook.py stop`, chặn bằng mã thoát 2 + thông báo trên `stderr` khi còn lỗi ngoài baseline. Lần dừng thứ hai liên tiếp (`stop_hook_active`) luôn được cho qua để tránh lặp.
- **Thử tay hook:**

```sh
echo '{"tool_input":{"file_path":"<gốc dự án>/misc/a.txt"}}' | python .sefx-layout/scripts/hook.py pre
```

Mã thoát 2 kèm lý do là chặn; 0 là cho qua.

## Antigravity

- **Khai báo luật:** Antigravity tự nạp `AGENTS.md` ở gốc dự án, không bắt buộc có `CLAUDE.md`.
- **Cài hook:** gộp khóa `sefx-layout` từ `templates/agy-hooks.json` vào `.agents/hooks.json`. Lưu ý Antigravity chạy hook với thư mục làm việc là thư mục chứa `hooks.json` (`.agents/`), nên đường dẫn tới script là `../.sefx-layout/scripts/hook.py`:
  - `PreToolUse` (matcher `write_file`): chạy `hook.py agy-pre`, đọc `toolCall.args.Path`. Trả JSON trên `stdout` với mã thoát 0: `{"decision": "deny", "reason": "..."}` để chặn hoặc `{"decision": "allow"}` để cho qua.
  - `Stop`: chạy `hook.py agy-stop`. Khi còn lỗi ngoài baseline, trả `{"decision": "continue", "reason": "..."}` để buộc tiếp tục xử lý; khi `continuationActive` là `true` hoặc `terminationReason` thuộc `USER_CANCELED` / `ERROR` / giới hạn lượt (`MAX_*`), trả `{}` để dừng an toàn.
- **Thử tay hook:**

```sh
echo '{"toolCall":{"args":{"Path":"<gốc dự án>/misc/a.txt"}}}' | python .sefx-layout/scripts/hook.py agy-pre
```

Kết quả mong đợi: `{"decision": "deny", "reason": "..."}`.

## Dùng song song cả hai AI

Một dự án có thể bật đồng thời cả Claude Code và Antigravity mà không xung đột:

1. Giữ `AGENTS.md` làm nguồn luật chung; thêm `CLAUDE.md` (`@AGENTS.md`) cho Claude Code.
2. Cài cả `.claude/settings.json` lẫn `.agents/hooks.json`; cả hai cùng gọi `.sefx-layout/scripts/hook.py` và dùng chung `.sefx-layout/config.json` + `baseline.json`.
3. `check_layout.py` tự miễn cả `.claude/` lẫn `.agents/` ở gốc và bỏ qua `.claude/skills`, `.claude/plugins`, `.agents/skills`, `.agents/plugins`.

Máy chỉ có `python3` (macOS, Linux): đổi `python` thành `python3` trong các file cấu hình hook. Hook gặp cấu hình sai luôn cho qua và ghi cảnh báo ra `stderr` để không làm kẹt phiên làm việc.
