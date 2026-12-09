# sefx-layout

Skill cho Claude Code và Antigravity quy định cấu trúc thư mục và file của một dự án, để AI tìm đúng file, đọc trọn file đó trong một lần, mà không phải mở hàng loạt file không liên quan. Quy định được ép bằng script, hook AI (`.claude/settings.json`, `.agents/hooks.json`), git pre-commit và CI, không chỉ nằm trong văn bản.

Skill viết bằng tiếng Việt, dùng cho dự án mức trung bình (dùng lặp lại, vài file) và chuyên nghiệp (nhiều người dùng, dữ liệu thật, bảo trì lâu), thuộc bốn thể loại: game, web/app, backend/CLI, data/ML. Script, prototype hay dự án dùng một lần thì không cần.

## Vấn đề skill giải quyết

- File tài liệu và kế hoạch phình to dần, tới mức AI đọc bị cắt hoặc tốn nhiều token cho phần không cần.
- File và thư mục mọc rải rác, AI phải dò cả cây thư mục mới biết đọc gì.
- Mã nguồn trỏ ra ngoài thư mục của nó, copy sang máy khác là hỏng.
- AI lấy giả định của chính nó làm quyết định, người dùng khó kiểm lại điều gì đã chốt.
- Chuỗi giao diện viết thẳng trong code, bản dịch lệch khóa.
- File nhị phân lớn, bí mật `.env` lọt vào git; bản sao lưu chất đống không ai dọn.
- Quy định viết ra rồi AI quên làm theo.

## Tính năng

- **Hai trục:** mức dự án (trung bình dùng bộ nhẹ, chuyên nghiệp dùng bộ đủ) × thể loại (profile `game`, `web-app`, `backend-cli`, `data-ml`, kết hợp được). Mỗi profile có bố cục theo engine/framework (Godot, Unity, Unreal, Next.js, Android, iOS, Flutter, Go, Python, Rust, .NET, notebook...), cây `design/`, quy ước tên, tài sản và LFS.
- **Sơ đồ đóng ở mức thư mục:** mọi thư mục và file ở gốc phải có trong sơ đồ (`## Sơ đồ` trong `AGENTS.md` ở mức trung bình, `PROJECT_MAP.md` ở mức chuyên nghiệp); file trong thư mục đã khai thì AI tự tạo. Đánh dấu `(mở)` cho thư mục engine quản lý.
- **Tách đã chốt khỏi giả định:** `design/` chỉ chứa nội dung người dùng đã nói rõ là chốt; giả định của AI ghi vào sổ `design/open.md`, phân loại nhẹ/nặng, AI xin chốt đúng lúc.
- **Chỉ mục "Đọc khi nào":** bảng "tình huống → file cần đọc", không có file thiết kế mồ côi; hiểu cả link Markdown lẫn `@import` của Claude Code.
- **Mã nguồn độc lập:** cấm `../` vượt ra ngoài, đường dẫn tuyệt đối, symlink; file cần dùng thì copy vào vendor.
- **Ngưỡng kích thước** theo dòng, ký tự và dung lượng cho từng loại file, kèm cách tách và giới hạn chống tách vụn.
- **Đa ngôn ngữ:** kiểm khóa lệch cho JSON, Flutter ARB, CSV của Godot, gettext PO, Android `strings.xml`, Apple `.strings`; cảnh báo chuỗi có dấu và chuỗi giao diện tiếng Anh viết thẳng trong code.
- **Git:** file trên 100 MB ngoài LFS, tài sản nhị phân ngoài LFS (game, data/ML mức chuyên nghiệp), `.env` bị theo dõi, `_backup/` chưa gitignore, notebook còn output.
- **Ép luật:** hook `PreToolUse` chặn tạo file ở thư mục chưa khai; hook `Stop` không cho kết thúc lượt khi còn lỗi (cho qua ở lần lặp tiếp theo để không kẹt); hỗ trợ cả Claude Code lẫn Antigravity ([references/agents.md](references/agents.md)); pre-commit và GitHub Actions ở mức chuyên nghiệp; baseline để dự án đang có chỉ bị chặn lỗi mới.
- **Backup:** đặt ở `_backup/` ở gốc, dọn bản quá 30 ngày vào thùng rác của Windows, macOS hoặc Linux sau khi hỏi.

Quy định đầy đủ: [SKILL.md](SKILL.md) và [references/](references/).

## Cài đặt

Yêu cầu: Claude Code hoặc Antigravity, Python 3.8 trở lên, git (cho các kiểm liên quan tới git).

Cài cho mọi dự án trên máy:

```powershell
# Claude Code
git clone https://github.com/sefxvn16/sefx-layout "$env:USERPROFILE\.claude\skills\sefx-layout"

# Antigravity
git clone https://github.com/sefxvn16/sefx-layout "$env:USERPROFILE\.gemini\config\skills\sefx-layout"
```

Hoặc chỉ cho một dự án: clone vào `.claude/skills/sefx-layout` (Claude Code) hoặc `.agents/skills/sefx-layout` (Antigravity) trong thư mục dự án. Chi tiết cấu hình riêng theo từng AI và cách bật song song: [references/agents.md](references/agents.md).

## Cách dùng

Claude tự nạp skill khi bạn dựng dự án mới, tạo file hoặc thư mục, thêm tài liệu, khi file quá dài, hoặc khi nhờ rà soát cấu trúc. Có thể gọi trực tiếp bằng `/sefx-layout`.

Ví dụ câu lệnh:

- "Dựng cấu trúc cho dự án game Godot mới, mức chuyên nghiệp."
- "Áp sefx-layout cho repo này."
- "Rà soát cấu trúc repo này."
- "File này dài quá, tách giúp."
- "Nâng dự án lên mức chuyên nghiệp."
- "Dọn backup cũ."

Khi dựng mới, skill copy script vào `.sefx-layout/scripts/` của dự án và tạo `.sefx-layout/config.json`. Chạy kiểm tra trong dự án:

```powershell
python .sefx-layout/scripts/check_layout.py .
```

- `--mode fail`: trả mã thoát 1 khi có lỗi.
- `--new-only`: bỏ qua lỗi đã ghi trong `.sefx-layout/baseline.json`; `--write-baseline` ghi lỗi hiện có.
- `--src`, `--profile`, `--tier`, `--design`, `--refs`, `--base-lang`, `--allow`, `--backup-days`: dùng khi chưa có `config.json` hoặc để đè giá trị.

Chi tiết cấu hình, hook, pre-commit, CI, cách đọc kết quả: [references/enforcement.md](references/enforcement.md).

Nâng cấp từ bản 1.x: xem mục "Áp skill lần đầu" trong [references/existing-project.md](references/existing-project.md).

## Cấu trúc thư mục skill

```
sefx-layout/
├── SKILL.md                 # Lõi: mức, profile, cấu trúc gốc, sơ đồ, ngưỡng
├── references/
│   ├── open-ledger.md       # Sổ giả định
│   ├── i18n.md              # Đa ngôn ngữ
│   ├── backup.md            # Backup và dọn backup
│   ├── enforcement.md       # Cấu hình, script, pre-commit, CI, baseline
│   ├── agents.md            # Khai báo và hook riêng cho Claude Code, Antigravity
│   ├── existing-project.md  # Rà soát, áp lần đầu, nâng mức
│   ├── skill-plugin.md      # Thư mục skill/plugin Claude: cấu trúc, ngưỡng, tự đủ, đóng gói
│   └── profiles/            # game.md, web-app.md, backend-cli.md, data-ml.md
├── templates/               # AGENTS.md, CLAUDE.md, PROJECT_MAP.md, design-README.md, open.md,
│                            # config.json, claude-settings.json, agy-hooks.json, pre-commit, layout.yml, gitignore.txt
├── scripts/                 # check_layout.py (chạy; --skill cho thư mục skill/plugin), hook.py (hook AI) và các module kiểm
└── tests/                   # unittest: python -m unittest discover -s tests
```

## Căn cứ của các ngưỡng

- [Tài liệu Claude Code về memory](https://code.claude.com/docs/en/memory): CLAUDE.md nên dưới 200 dòng; với cửa sổ 200K, CLAUDE.md thư mục con và file rules chỉ được nạp 40.000 ký tự đầu; `AGENTS.md` chỉ được tự đọc khi không có `CLAUDE.md`.
- [Tài liệu Claude Code về hook](https://code.claude.com/docs/en/hooks): `PreToolUse` và `Stop` chặn bằng mã thoát 2; `stop_hook_active` để tránh lặp.
- [Tài liệu Claude Code về công cụ](https://code.claude.com/docs/en/tools-reference): mỗi lần đọc tối đa 25.000 token.
- GitHub cảnh báo file trên 50 MB và chặn file trên 100 MB.
- Skill và plugin: [Skills](https://code.claude.com/docs/en/skills), [Agent Skills best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Plugins reference](https://code.claude.com/docs/en/plugins-reference); chi tiết trong [references/skill-plugin.md](references/skill-plugin.md).
- Cách đặt ngưỡng và kiểm bằng máy tham khảo từ [rinde/bevy_stagecraft](https://github.com/rinde/bevy_stagecraft), [near/mpc](https://github.com/near/mpc), [generalbots/generalbots](https://github.com/generalbots/generalbots), [gke-labs/kube-agents](https://github.com/gke-labs/kube-agents), [ostendorf-cloud/workflows](https://github.com/ostendorf-cloud/workflows).

Ngưỡng tính theo ký tự, không theo byte, vì chữ tiếng Việt có dấu chiếm 2–3 byte. Đo tay bằng `LC_ALL=C.UTF-8 wc -m <file>`: không có locale UTF-8 (mặc định của Git Bash trên Windows), `wc -m` trả số byte.

## Giấy phép

MIT. Xem [LICENSE](LICENSE).
