# Nguồn

Chi tiết các nguồn mà SKILL.md và `references/` dẫn bằng mã `[Sn]`. File này miễn ngưỡng ký tự và dung lượng; AI không cần đọc khi làm việc, tra theo mã bằng `grep` khi cần kiểm căn cứ.

## [S1] Claude Code, Memory

https://code.claude.com/docs/en/memory

- `CLAUDE.md` nên dưới 200 dòng; file dài hơn làm giảm mức tuân thủ.
- Với cửa sổ ngữ cảnh 200K, `CLAUDE.md` thư mục con và file rules chỉ được nạp 40.000 ký tự đầu.
- `AGENTS.md` chỉ được tự đọc khi không có `CLAUDE.md` ở thư mục làm việc hoặc thư mục cha; vì vậy `CLAUDE.md` một dòng `@AGENTS.md` giữ một nguồn luật cho mọi công cụ.

## [S2] Claude Code, Hooks

https://code.claude.com/docs/en/hooks

- `PreToolUse` và `Stop` chặn bằng mã thoát 2.
- `stop_hook_active` cho biết hook `Stop` đang chạy lại, dùng để tránh lặp.

## [S3] Claude Code, Tools reference

https://code.claude.com/docs/en/tools-reference

- Công cụ Read trả tối đa 25.000 token mỗi lần.

## [S4] GitHub, file lớn

- GitHub cảnh báo file trên 50 MB và chặn file trên 100 MB không qua Git LFS.

## [S5] Claude Code, Skills

https://code.claude.com/docs/en/skills

- `SKILL.md` dưới 500 dòng.
- Trong danh sách skill, mô tả + `when_to_use` của mỗi skill bị cắt ở 1.536 ký tự.
- Mô tả của mọi skill dùng chung ngân sách 1% cửa sổ ngữ cảnh; vượt thì mô tả của skill ít dùng bị bỏ.
- Skill đã gọi nằm lại trong hội thoại, không được đọc lại ở lượt sau.
- Khi nén ngữ cảnh, mỗi skill đã gọi chỉ giữ 5.000 token đầu; các skill dùng chung 25.000 token.

## [S6] Agent Skills, Overview

https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview

- `name`: tối đa 64 ký tự, chỉ chữ thường, số, gạch nối.
- `description`: không rỗng, tối đa 1.024 ký tự.

## [S7] Claude Code, Plugins reference

https://code.claude.com/docs/en/plugins-reference

- Manifest ở `.claude-plugin/plugin.json`, không bắt buộc.
- Skill của plugin: `skills/<tên>/SKILL.md`; ngoài ra `agents/`, `commands/`, `hooks/hooks.json`.
- `CLAUDE.md` ở gốc plugin không được nạp làm ngữ cảnh.
- Script của plugin gọi qua `${CLAUDE_PLUGIN_ROOT}`.

## [S8] Agent Skills, Best practices

https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices

- Thân `SKILL.md` dưới 500 dòng.
- Tham chiếu một tầng tính từ `SKILL.md`.
- Reference dài hơn 100 dòng có mục lục ở đầu file.
- Ưu tiên script cho việc tất định; chỉ kết quả vào ngữ cảnh.

## [S9] Cách đặt ngưỡng và kiểm bằng máy

Tham khảo cách các repo sau đặt ngưỡng kích thước và kiểm cấu trúc bằng script: rinde/bevy_stagecraft, near/mpc, generalbots/generalbots, gke-labs/kube-agents, ostendorf-cloud/workflows (GitHub).

## [S10] Ước tính của skill

- 5.000 token đổi ra khoảng 12.500 ký tự, giả định 2,5 ký tự/token cho tiếng Việt có dấu. Chưa đo bằng tokenizer; chỉ dùng làm mốc cảnh báo.
