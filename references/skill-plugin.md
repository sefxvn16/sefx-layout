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
2. Mục `## Quy tắc cứng` (hoặc `## Hard rules`): điều cấm, điểm dừng chờ duyệt, giới hạn vòng sửa, việc không hoàn tác. Mọi quy tắc mà mất đi thì gây hại nằm trong mục này, không rải ở các mục sau; mục sau cần nhắc thì trỏ về.
3. Bảng "Đọc khi nào": tình huống cụ thể → file trong `references/`.
4. Quy trình theo bước.
5. Chi tiết dài (bảng tra, ví dụ, mẫu): chuyển sang `references/`.

Mục quy tắc cứng phải kết thúc trước ký tự 12.500; script đo vị trí kết thúc (tiêu đề cùng cấp hoặc cao hơn kế tiếp). SKILL.md ngắn hơn 12.500 ký tự thì không bắt buộc có mục này. Mục quá dài: giữ ở đây câu quy tắc, chuyển lý do và ví dụ sang `references/`.

Quy ước (không có nguồn chính thức): dòng dài trên 400 ký tự thì tách thành gạch đầu dòng con, giữ nguyên chữ. Dòng quá dài khó tìm chuỗi duy nhất khi sửa và khó đọc lướt.

## Tự đủ

Quy ước khi skill/plugin được phát hành cho người khác:

- Không yêu cầu cài skill/plugin khác và không nhắc tên skill/plugin khác, trừ tính năng có sẵn của Claude Code hoặc Claude. Cần quy tắc nào thì viết thẳng quy tắc đó vào skill.
- Nguồn tham khảo (kể cả skill/plugin của người khác) chỉ ghi trong `SOURCES.md`, mỗi nguồn một mã (`[S1]`) và tên; không link hay ghi đường dẫn tới file bên trong nguồn đó. File khác cần dẫn nguồn thì ghi mã, không ghi tên.
- Không trỏ tới cấu hình riêng của người viết (CLAUDE.md, mục "§3" của file cá nhân, memory).
- Không chứa đường dẫn máy riêng (`C:\Users\...`, ổ đĩa, thư mục đồng bộ). Đường dẫn cài chuẩn (`~/.claude/skills/<tên>`) trong README thì được.
- Script chỉ dùng thư viện chuẩn hoặc khai dependency trong README; plugin gọi script qua `${CLAUDE_PLUGIN_ROOT}` [N3].

## Gói phát hành

Không nằm trong thư mục skill/plugin, hoặc phải được gitignore: `_backup/`, `.sandbox/`, `__pycache__/`, `*.pyc`, bản nháp, kết quả eval, báo cáo chạy thử có ngày. Backup đặt ở `_backup/` gốc repo theo [backup.md](backup.md). File zip trong `dist/` build lại sau mỗi lần sửa.

## Kiểm

```
python scripts/check_layout.py <thư mục skill hoặc plugin> --skill --names-from <thư mục chứa các skill/plugin khác> [--mode fail]
```

`--names-from` (lặp được) lấy tên từ mọi `SKILL.md`, `plugin.json`, `marketplace.json` trong thư mục đó, bỏ tên của chính skill/plugin đang kiểm (kể cả agent, command và marketplace ở thư mục cha), rồi tìm trong mọi file văn bản. Tên có gạch nối khớp như một từ; tên một từ chỉ khớp khi viết "skill tên", "plugin tên", `tên@x`, `x@tên` hoặc `tên:x`, để từ thường và lệnh ("human", `start`) không bị báo. `SOURCES.md` được nhắc tên nguồn; ở mọi file khác, tên nguồn bị báo và thay bằng mã nguồn.

| Mã | Kiểm | Mức |
| --- | --- | --- |
| `skill-name`, `skill-desc`, `skill-size` | `name`, độ dài `description`, số dòng `SKILL.md` | Lỗi |
| `skill-early` | Mục quy tắc cứng kết thúc sau ký tự 12.500, hoặc SKILL.md dài hơn mốc mà không có mục này | Cảnh báo |
| `skill-dup` | Bản dịch `SKILL.*.md` nằm trong thư mục skill | Cảnh báo |
| `skill-toc`, `skill-depth` | Reference trên 100 dòng thiếu mục lục; reference trỏ tới file SKILL.md không nhắc | Cảnh báo |
| `skill-junk` | `_backup/`, `.sandbox/`, `__pycache__/` trong thư mục (đã gitignore thì chỉ cảnh báo) | Lỗi |
| `skill-json`, `skill-hook` | JSON manifest/hook hỏng; script mà `hooks.json` gọi qua `${CLAUDE_PLUGIN_ROOT}` không tồn tại | Lỗi |
| `skill-xref` | Nhắc tên skill/plugin khác ngoài `SOURCES.md` (cần `--names-from`) | Cảnh báo |
| `skill-source` | `SOURCES.md` ghi đường dẫn tới file thay vì tên nguồn (cần `--names-from`) | Cảnh báo |
| `skill-path` | Đường dẫn máy riêng | Cảnh báo |
| `size` | Code viết tay quá 400/600 dòng | Cảnh báo/Lỗi |

Kiểm tay, script không làm được:

- Mục quy tắc cứng có đủ quy tắc chưa: đọc lại các mục sau, tìm câu "không", "cấm", "dừng", "chờ duyệt" nằm ngoài mục này.
- Description đủ để chọn đúng skill: thử vài câu yêu cầu nên và không nên gọi skill.

## Nguồn

- [N1] Claude Code, Skills: https://code.claude.com/docs/en/skills
- [N2] Agent Skills overview: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- [N3] Claude Code, Plugins reference: https://code.claude.com/docs/en/plugins-reference
- [N4] Agent Skills best practices: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
