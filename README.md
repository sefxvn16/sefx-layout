# sefx-layout

Skill cho Claude Code quy định cấu trúc thư mục và file của một dự án, để AI tìm đúng file, đọc trọn file đó trong một lần, mà không phải mở hàng loạt file không liên quan.

Skill viết bằng tiếng Việt, dùng cho dự án mức trung bình (dùng lặp lại, vài file) và chuyên nghiệp (nhiều người dùng, dữ liệu thật, bảo trì lâu). Script, prototype hay dự án dùng một lần thì không cần.

## Vấn đề skill giải quyết

- File tài liệu và kế hoạch phình to dần, tới mức AI đọc bị cắt hoặc tốn nhiều token cho phần không cần.
- File nằm rải rác, AI phải dò cả cây thư mục mới biết đọc gì.
- Mã nguồn trỏ ra ngoài thư mục của nó, copy sang máy khác là hỏng.
- Bản sao lưu `_backup` chất đống không ai dọn.
- AI lấy giả định của chính nó làm quyết định, người dùng khó kiểm lại điều gì đã chốt.

## Tính năng

- **Cấu trúc gốc theo vai trò:** mã nguồn, thiết kế đã chốt (`design/`, chia theo chủ đề như gameplay, cốt truyện, UI/UX, thương hiệu, công nghệ), tài liệu tham khảo và bản nháp (`refs/`), sao lưu (`_backup/`), file tạm (`.sandbox/`). Tên thật khai trong `PROJECT_MAP.md`.
- **Tách đã chốt khỏi giả định:** `design/` chỉ chứa nội dung người dùng đã nói rõ là chốt; giả định của AI ghi vào sổ `design/open.md`, phân loại nhẹ/nặng theo chi phí hoàn tác. AI xin chốt trước khi dựng lên giả định nặng, khi giả định chồng giả định, cuối mỗi chặng, hoặc khi sổ quá 20 mục.
- **`PROJECT_MAP.md` là danh mục đóng:** file không có trong danh mục thì không được tạo khi chưa duyệt.
- **Chỉ mục "Đọc khi nào":** bảng "tình huống → file cần đọc", không có file tài liệu mồ côi.
- **Mã nguồn độc lập:** cấm `../` vượt ra ngoài, đường dẫn tuyệt đối, symlink; file cần dùng thì copy vào `vendor/`.
- **Ngưỡng kích thước** theo dòng và ký tự cho từng loại file, kèm cách tách theo chủ đề và giới hạn chống tách vụn.
- **Đa ngôn ngữ:** từ 2 ngôn ngữ trở lên thì chuỗi hiển thị tách ra `locale/<mã>.json`, mỗi ngôn ngữ một file cùng bộ khóa tiếng Anh, để sửa tay và đối chiếu được. Skill chỉ quy định file; cách app chọn ngôn ngữ thuộc thiết kế sản phẩm.
- **Prototype và tài sản:** prototype tách ở `prototypes/<tên>/`, không import qua lại với mã nguồn; asset bên thứ ba ghi nguồn và license trong `CREDITS.md`.
- **Dự án đang có:** chỉ báo cáo và đề xuất, không tự tách hay di chuyển file.
- **Dọn backup quá 30 ngày:** liệt kê, hỏi người dùng, chuyển vào Recycle Bin, không xóa hẳn.
- **Script kiểm tra** `scripts/check_layout.py`: chỉ đọc, không sửa hay xóa file nào. Có kiểm khóa lệch giữa các file ngôn ngữ và chuỗi có dấu còn sót trong code.

Quy định và bảng ngưỡng đầy đủ: [SKILL.md](SKILL.md).

## Cài đặt

Yêu cầu: Claude Code, Python 3.8 trở lên (cho script kiểm tra).

Cài cho mọi dự án trên máy:

```powershell
git clone https://github.com/sefxvn16/sefx-layout "$env:USERPROFILE\.claude\skills\sefx-layout"
```

Hoặc chỉ cho một dự án: clone vào `.claude/skills/sefx-layout` trong thư mục dự án.

## Cách dùng

Claude tự nạp skill khi bạn dựng dự án mới, tạo file mới, thêm tài liệu, khi file quá dài, hoặc khi nhờ rà soát cấu trúc. Có thể gọi trực tiếp bằng `/sefx-layout`.

Ví dụ câu lệnh:

- "Dựng cấu trúc cho dự án mới này."
- "Rà soát cấu trúc repo này."
- "File này dài quá, tách giúp."
- "Dọn backup cũ."

Chạy script kiểm tra bằng tay:

```powershell
python "$env:USERPROFILE\.claude\skills\sefx-layout\scripts\check_layout.py" . --src app --design design --refs refs
```

- `--src`, `--design`, `--refs`: thư mục mã nguồn, thiết kế, tham khảo; lặp lại được. `--docs` là tên cũ của `--design`.
- `--mode fail`: trả mã thoát 1 khi có lỗi cứng, dùng được trong CI.
- `--allow <file>`: danh sách mẫu đường dẫn được bỏ qua, mỗi dòng một mẫu.
- `--backup-days`: số ngày giữ backup, mặc định 30.
- `--base-lang`: ngôn ngữ gốc để so khóa giữa các file ngôn ngữ, mặc định `en`.

## Cấu trúc thư mục skill

```
sefx-layout/
├── SKILL.md                 # Quy định và quy trình cho AI
├── templates/
│   ├── AGENTS.md            # Khung quy định cứng cho dự án mới
│   └── PROJECT_MAP.md       # Khung danh mục đóng cho dự án mới
└── scripts/
    ├── check_layout.py      # Kiểm tra cấu trúc, chỉ đọc
    └── locale_check.py      # Kiểm file ngôn ngữ, được check_layout.py gọi
```

## Căn cứ của các ngưỡng

- [Tài liệu Claude Code về memory](https://code.claude.com/docs/en/memory): CLAUDE.md nên dưới 200 dòng; CLAUDE.md thư mục con và file rules bị cắt ở 40.000 ký tự.
- [Tài liệu Claude Code về công cụ](https://code.claude.com/docs/en/tools-reference): mỗi lần đọc tối đa 25.000 token, từ chối đọc cả file trên 256 KB.
- Cách đặt ngưỡng và kiểm bằng máy tham khảo từ [rinde/bevy_stagecraft](https://github.com/rinde/bevy_stagecraft), [near/mpc](https://github.com/near/mpc), [generalbots/generalbots](https://github.com/generalbots/generalbots), [gke-labs/kube-agents](https://github.com/gke-labs/kube-agents), [ostendorf-cloud/workflows](https://github.com/ostendorf-cloud/workflows).

Ngưỡng tính theo ký tự, không theo byte, vì chữ tiếng Việt có dấu chiếm 2–3 byte. Đo tay bằng `LC_ALL=C.UTF-8 wc -m <file>`: không có locale UTF-8 (mặc định của Git Bash trên Windows), `wc -m` trả số byte.

## Giấy phép

MIT. Xem [LICENSE](LICENSE).
