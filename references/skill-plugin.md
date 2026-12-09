# Thư mục skill và plugin

Đọc khi dựng, rà soát hoặc đóng gói một skill hay plugin Claude. Thư mục skill/plugin không theo mức dự án, không có `AGENTS.md`, `design/`, `refs/`; phần còn lại của SKILL.md (ngưỡng code, backup, mỗi dữ kiện một chỗ) vẫn áp dụng.

Mục lục: [Cấu trúc](#cấu-trúc) · [Ngưỡng](#ngưỡng) · [Thứ tự trong SKILL.md](#thứ-tự-trong-skillmd) · [Tự đủ](#tự-đủ) · [Gói phát hành](#gói-phát-hành) · [Kiểm](#kiểm) · [Nguồn](#nguồn)

## Cấu trúc

Skill:

```
<tên-skill>/
├── SKILL.md        # frontmatter name, description + phần thân
├── references/     # tài liệu đọc khi cần, SKILL.md trỏ tới
├── scripts/        # việc tất định: chạy, chỉ kết quả vào ngữ cảnh
├── templates/      # file mẫu để copy
└── tests/          # test của script (không nạp vào ngữ cảnh)
```

Plugin:

```
<tên-plugin>/
├── .claude-plugin/plugin.json   # manifest (không bắt buộc)
├── skills/<tên>/SKILL.md        # mỗi skill một thư mục
├── agents/<tên>.md
├── commands/<tên>.md
├── hooks/hooks.json             # lệnh hook trỏ script qua ${CLAUDE_PLUGIN_ROOT}
└── README.md
```

- `CLAUDE.md` ở gốc plugin không được nạp làm ngữ cảnh; luật cho AI đặt trong skill [N3].
- `README.md` dành cho người; AI không tự nạp. Không chép luật từ SKILL.md sang README, chỉ tóm tắt và trỏ tới.
- Một thư mục skill chỉ có một `SKILL.md`. Bản dịch (`SKILL.en.md`, `*.en.md`) đặt ngoài thư mục skill: nằm trong thì grep trả cả hai bản và hai bản dễ lệch nhau.

## Ngưỡng

| Mục | Ngưỡng | Nguồn |
| --- | --- | --- |
| `name` | Tối đa 64 ký tự, chỉ chữ thường, số, gạch nối | [N2] |
| `description` | Tối đa 1.024 ký tự; Claude Code cắt mô tả + `when_to_use` ở 1.536 ký tự trong danh sách skill | [N2], [N1] |
| Tổng mô tả mọi skill | Chung ngân sách 1% cửa sổ ngữ cảnh; vượt thì mô tả của skill ít dùng bị bỏ | [N1] |
| Thân `SKILL.md` | Dưới 500 dòng | [N4], [N1] |
| Sau khi nén ngữ cảnh | Mỗi skill đã gọi chỉ giữ 5.000 token đầu, tổng 25.000 token | [N1] |
| Tham chiếu | Một tầng tính từ SKILL.md | [N4] |
| Reference trên 100 dòng | Có mục lục ở đầu file | [N4] |
| Code viết tay | Báo 400, cứng 600 dòng | Ngưỡng của SKILL.md |

`description` nạp vào mọi phiên và mọi subagent, kể cả khi skill không được gọi: viết ngắn nhất mà vẫn đủ để chọn đúng skill (làm gì, dùng khi nào, không dùng khi nào). Chi tiết chuyển vào thân.

5.000 token đổi ra ký tự: chưa có số đo bằng tokenizer. Script dùng mốc bảo thủ 12.500 ký tự (giả định 2,5 ký tự/token cho tiếng Việt có dấu) và ghi rõ là ước tính.

## Thứ tự trong SKILL.md

Skill đã gọi nằm lại trong hội thoại và không được đọc lại ở lượt sau; khi nén ngữ cảnh, phần sau 5.000 token đầu bị bỏ [N1]. Vì vậy:

1. Mục tiêu một câu.
2. Quy tắc cứng: điều cấm, điểm dừng chờ duyệt, giới hạn vòng sửa, việc không hoàn tác.
3. Bảng "Đọc khi nào": tình huống cụ thể → file trong `references/`.
4. Quy trình theo bước.
5. Chi tiết dài (bảng tra, ví dụ, mẫu): chuyển sang `references/`.

Quy ước (không có nguồn chính thức): dòng dài trên 400 ký tự thì tách thành gạch đầu dòng con, giữ nguyên chữ. Dòng quá dài khó tìm chuỗi duy nhất khi sửa và khó đọc lướt.

## Tự đủ

Quy ước khi skill/plugin được phát hành cho người khác:

- Không yêu cầu cài skill/plugin khác và không nhắc tên skill/plugin khác, trừ tính năng có sẵn của Claude Code hoặc Claude. Cần quy tắc nào thì viết thẳng quy tắc đó vào skill.
- Không trỏ tới cấu hình riêng của người viết (CLAUDE.md, mục "§3" của file cá nhân, memory).
- Không chứa đường dẫn máy riêng (`C:\Users\...`, ổ đĩa, thư mục đồng bộ). Đường dẫn cài chuẩn (`~/.claude/skills/<tên>`) trong README thì được.
- Script chỉ dùng thư viện chuẩn hoặc khai dependency trong README; plugin gọi script qua `${CLAUDE_PLUGIN_ROOT}` [N3].

## Gói phát hành

Không nằm trong thư mục skill/plugin, hoặc phải được gitignore: `_backup/`, `.sandbox/`, `__pycache__/`, `*.pyc`, bản nháp, kết quả eval, báo cáo chạy thử có ngày. Backup đặt ở `_backup/` gốc repo theo [backup.md](backup.md). File zip trong `dist/` build lại sau mỗi lần sửa.

## Kiểm

```
python scripts/check_layout.py <thư mục skill hoặc plugin> --skill [--mode fail]
```

Script kiểm: `name`, độ dài `description`, số dòng và số ký tự `SKILL.md`, bản dịch nằm trong thư mục skill, reference trên 100 dòng thiếu mục lục, reference trỏ tới file mà SKILL.md không trỏ, thư mục rác trong gói, JSON của manifest và hook, script mà `hooks.json` gọi có tồn tại, đường dẫn máy riêng, kích thước code.

Kiểm tay, script không làm được:

- Tên skill/plugin khác: `grep -rnE "<tên1>|<tên2>|..." <thư mục>` với danh sách tên skill đang cài trên máy.
- Quy tắc cứng nằm trước mốc 12.500 ký tự: tìm vị trí từng quy tắc (`grep -bo`, hoặc đếm `head -c`), so với mốc.
- Description đủ để chọn đúng skill: thử vài câu yêu cầu nên và không nên gọi skill.

## Nguồn

- [N1] Claude Code, Skills: https://code.claude.com/docs/en/skills
- [N2] Agent Skills overview: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- [N3] Claude Code, Plugins reference: https://code.claude.com/docs/en/plugins-reference
- [N4] Agent Skills best practices: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
