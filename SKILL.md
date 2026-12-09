---
name: sefx-layout
description: 'Cấu trúc thư mục dự án theo mức (trung bình, chuyên nghiệp) và thể loại (game, web/app, backend/CLI, data/ML), cả thư mục skill/plugin Claude: sơ đồ đóng, ngưỡng kích thước, tách đã chốt khỏi giả định, đa ngôn ngữ, backup, ép luật bằng script và hook. Dùng khi dựng dự án, tạo file/thư mục, file quá dài, rà soát hay sắp xếp lại repo, đóng gói skill/plugin. Không dùng cho script dùng một lần, nội dung kế hoạch hay kiến trúc code bên trong.'
---

# sefx-layout

Mục tiêu: AI mở một file chỉ mục nhỏ, biết ngay file nào cần đọc, đọc trọn file đó trong một lần, và không phải đọc thứ không liên quan. Quy định của dự án (`AGENTS.md`, `PROJECT_MAP.md`) thắng skill này khi hai bên khác nhau; yêu cầu trực tiếp của người dùng thắng cả hai.

## Đọc khi nào

| Khi | Đọc |
| --- | --- |
| Đã biết thể loại dự án | `references/profiles/<thể loại>.md` |
| Ghi giả định, chốt thiết kế, sổ `design/open.md` quá dài | [references/open-ledger.md](references/open-ledger.md) |
| Giao diện có từ 2 ngôn ngữ | [references/i18n.md](references/i18n.md) |
| Tạo backup, dọn `_backup/` | [references/backup.md](references/backup.md) |
| Dựng mới, cài pre-commit, CI, chạy hoặc cập nhật script, đọc kết quả script | [references/enforcement.md](references/enforcement.md) |
| Cài hook hoặc khai báo theo từng AI (Claude Code, Antigravity) | [references/agents.md](references/agents.md) |
| Rà soát dự án đang có, áp skill lần đầu, nâng mức | [references/existing-project.md](references/existing-project.md) |
| Dựng, rà soát hoặc đóng gói thư mục skill/plugin Claude (thay cho Bước 1–2) | [references/skill-plugin.md](references/skill-plugin.md) |

## Quy tắc cứng

- Thư mục mới hoặc file mới ở gốc: đề xuất vị trí kèm lý do, chờ duyệt, cập nhật sơ đồ, rồi mới tạo. Người dùng đã nêu đích danh tên và vị trí thì coi là đã duyệt.
- Rà soát: không tự di chuyển, đổi tên hay tách file. Thấy file nằm sai chỗ: báo, không tự dọn.
- Sắp vượt ngưỡng "Cứng": dừng thêm nội dung, đề xuất cách tách (tên file mới, phần nào chuyển), chờ duyệt, tách và cập nhật chỉ mục cùng sơ đồ, rồi mới thêm.

## Bước 1: mức dự án

Mức lấy từ `PLAN.md` hoặc hướng dẫn dự án. Chưa ghi: AI đề xuất mức kèm lý do, người dùng chốt, ghi vào `.sefx-layout/config.json` (`tier`) và hướng dẫn dự án.

| | Đơn giản | Trung bình (`medium`) | Chuyên nghiệp (`pro`) |
| --- | --- | --- | --- |
| Là gì | Script, prototype, dùng một lần hoặc một người | Dùng lặp lại, vài file | Nhiều người dùng, dữ liệu thật, bảo trì lâu |
| Áp skill | Không dựng khung. Nằm trong dự án khác thì đặt ở `prototypes/<tên>/` của dự án đó | Bộ nhẹ | Bộ đủ |
| Sơ đồ thư mục | — | Mục `## Sơ đồ` trong `AGENTS.md` | `PROJECT_MAP.md` |
| `PLAN.md` | — | Khi việc nhiều bước | Bắt buộc |
| `design/` + `open.md` | — | Khi có quyết định thiết kế ngoài code | Bắt buộc |
| `refs/` | — | Khi có tài liệu tham khảo | Bắt buộc |
| `docs/` | — | — | Khi có người dùng ngoài hoặc API công khai |
| Ép luật | — | Hook AI | Hook AI + git pre-commit + CI |
| File nhị phân | — | Cảnh báo file trên 50 MB | Game, data/ML: tài sản nhị phân qua Git LFS |

Nâng mức trung bình lên chuyên nghiệp khi có một trong: người dùng ngoài, dữ liệu thật, nhiều người cùng sửa, `design/` quá 4 file và bắt đầu lẫn đã chốt với đề xuất. Cách nâng: [references/existing-project.md](references/existing-project.md).

## Bước 2: thể loại

Mỗi thư mục mã nguồn khai một profile trong `config.json`. Profile quy định bố cục bên trong mã nguồn theo engine, cây `design/`, quy ước tên, nơi đặt test, thư mục tài sản, định dạng file ngôn ngữ.

| Profile | Dùng cho | Đọc |
| --- | --- | --- |
| `game` | Godot, Unity, Unreal, web game | [references/profiles/game.md](references/profiles/game.md) |
| `web-app` | Web, ứng dụng di động, desktop | [references/profiles/web-app.md](references/profiles/web-app.md) |
| `backend-cli` | Server, API, CLI, thư viện, công cụ tự động hóa | [references/profiles/backend-cli.md](references/profiles/backend-cli.md) |
| `data-ml` | Phân tích dữ liệu, notebook, pipeline, huấn luyện mô hình | [references/profiles/data-ml.md](references/profiles/data-ml.md) |

Dự án kết hợp (game + server, app + API): mỗi thư mục mã nguồn một profile; cây `design/` gộp chủ đề của các profile. Hai thư mục mã nguồn dùng mã của nhau chỉ qua workspace của trình quản lý gói (npm/pnpm workspaces, Cargo workspace, Go workspace...), không qua `../`.

## Chế độ

- **Dựng mới:** chốt mức và profile, làm theo mục "Dựng mới" ở [references/enforcement.md](references/enforcement.md): copy template, tạo `CLAUDE.md` một dòng `@AGENTS.md` (nếu dùng Claude Code), điền sơ đồ, copy `scripts/` vào `.sefx-layout/scripts/`, cài hook theo [references/agents.md](references/agents.md). Trình người dùng duyệt sơ đồ trước khi tạo thư mục.
- **Làm việc hằng ngày:** tạo file mới trong thư mục đã khai: tự tạo đúng quy ước tên, báo cuối lượt. Thư mục mới hoặc file mới ở gốc: theo Quy tắc cứng. Trước khi thêm nội dung vào một file, xem nó có sắp vượt ngưỡng không.
- **Rà soát:** chạy script, báo cáo theo [references/existing-project.md](references/existing-project.md), theo Quy tắc cứng.

## Cấu trúc gốc

Gốc chỉ chứa file điều phối và các thư mục theo vai trò dưới đây. Tên thật khai trong sơ đồ; tên mặc định dùng khi dựng mới.

| Vai trò | Tên mặc định | Chứa gì |
| --- | --- | --- |
| Quy định cứng cho agent | `AGENTS.md` | Luật áp cho mọi thay đổi, bảng "Đọc khi nào", mục Sơ đồ (mức trung bình). Không chứa thiết kế, tiến độ |
| Sơ đồ (chuyên nghiệp) | `PROJECT_MAP.md` | Thư mục được phép tồn tại, vai trò, ranh giới, điều cấm |
| Tiến độ | `PLAN.md`, `plans/` | Việc đang mở, việc tiếp theo. `PLAN.md` quá lớn thì thành chỉ mục, mỗi task lớn một file trong `plans/` (cách chia do skill lập kế hoạch quy định) |
| Mã nguồn | do dự án đặt, ví dụ `app/` | Mọi thứ chương trình cần để build, chạy, test |
| Thiết kế đã chốt | `design/` | Quy định phải theo, chia chủ đề theo profile. Có `README.md` chỉ mục và sổ giả định `open.md`. Spec theo tính năng (hành vi, tiêu chí nghiệm thu) ở `design/specs/` |
| Tài liệu tham khảo | `refs/` | Ý tưởng, ảnh mẫu, mockup, nghiên cứu, bản nháp (`refs/drafts/`), bản ghi kiểm (`refs/evidence/`), lưu trữ kế hoạch (`refs/plan-archive/`). Không phải luật |
| Tài liệu cho người dùng | `docs/` | Hướng dẫn dùng, tài liệu API công khai. Chỉ mức chuyên nghiệp |
| Prototype | `prototypes/<tên>/` | Mỗi prototype tự đủ, bên trong tự do. Mã nguồn và prototype không import qua lại |
| Công cụ layout | `.sefx-layout/` | `config.json`, `baseline.json`, bản copy `scripts/` |
| Bản sao lưu | `_backup/` | Gitignore. [references/backup.md](references/backup.md) |
| File tạm | `.sandbox/` | Gitignore, dọn khi xong việc |

Ngoài ra chỉ có `CLAUDE.md`, `README.md`, `LICENSE`, `.gitignore`, `.gitattributes`, thư mục cấu hình công cụ (`.git/`, `.claude/`, `.agents/`, `.studio/`, `.vscode/`, `.idea/`), và ở mức chuyên nghiệp `CHANGELOG.md`, `.github/`, `.githooks/`; `CONTRIBUTING.md`, `SECURITY.md`, `CODEOWNERS` khi repo công khai hoặc có nhóm. Mọi mục ở gốc trừ `.git/`, `.gitignore`, `.gitattributes`, `.claude/`, `.agents/`, `.studio/`, `.vscode/`, `.idea/`, `.sefx-layout/`, `_backup/`, `.sandbox/` phải có trong sơ đồ. Ảnh, ghi chú, bản xuất, file nháp không nằm rời ở gốc. Thư mục bản build khai trong sơ đồ và gitignore.

Cấp gốc chia theo thẩm quyền (`design/` phải theo, `refs/` không bắt buộc); bên trong `design/` chia theo chủ đề. Cốt truyện và nhân vật đã chốt là luật như gameplay, nên nằm trong `design/`. Tên thư mục không có dấu cách và nói vai trò: không tạo `misc/`, `temp/`, `old/`, `new/`, `utils2/`.

`CLAUDE.md` ở gốc chỉ có một dòng `@AGENTS.md`: Claude Code chỉ tự đọc `AGENTS.md` khi không có `CLAUDE.md` ở thư mục làm việc hoặc thư mục cha, nên import giữ một nguồn luật cho mọi công cụ.

## Sơ đồ và danh mục đóng

- Đóng ở mức thư mục, toàn cây: mọi thư mục phải có trong sơ đồ; file ở gốc phải có trong sơ đồ. File trong thư mục đã khai thì tự do, theo quy ước tên của profile; file trong `design/` phải có dòng ở chỉ mục.
- Sơ đồ viết bằng cây trong khối code (`├──`, `└──`). Khối đầu tiên là gốc; khối sau bắt đầu bằng dòng `<thư mục>/` là cây con của thư mục đó. Thư mục trong bảng (`` `refs/drafts/` ``) cũng tính là đã khai.
- Ghi `(mở)` trong chú thích của một thư mục để bên trong nó không bị kiểm: thư mục engine sinh hoặc quản lý (route của Next.js, `Assets/` của Unity), thư mục tài sản, `prototypes/`. Thư mục vendor và bên trong `prototypes/<tên>/` luôn tự do.
- `<tên>` trong sơ đồ là mẫu, khớp mọi tên (`maps/<map_id>.json`, `prototypes/<tên>/`).
- Chỉ ghi thứ ít đổi: vai trò thư mục, ranh giới, chiều phụ thuộc, điều cấm. Không ghi tiến độ, trạng thái "xong", lịch sử thay đổi.

## Chỉ mục "Đọc khi nào"

- `AGENTS.md` có bảng hai cột: tình huống → file cần đọc. Thư mục tài liệu có hơn 3 file thì có `README.md` chỉ mục cùng dạng. Viết tình huống cụ thể ("khi thêm dependency"), không viết chủ đề chung ("về kiến trúc").
- Mọi file trong `design/` phải được liên kết (link Markdown hoặc `@path`) từ một chỉ mục, trực tiếp hoặc qua chỉ mục con. File mồ côi coi như không tồn tại với AI.
- Mỗi dữ kiện viết ở một chỗ, nơi khác liên kết tới, không chép lại.

## Đã chốt và giả định

File trong `design/` chỉ chứa nội dung người dùng đã chốt. Giả định, đề xuất của AI và điều người dùng nêu mà chưa nói chốt nằm trong sổ `design/open.md`. "Ok, làm đi" là cho phép làm việc, không phải chốt thiết kế. Mẫu mục, nhẹ/nặng, lúc phải xin chốt, cách chốt: [references/open-ledger.md](references/open-ledger.md).

## Mã nguồn độc lập

Thư mục mã nguồn tự đủ: copy nó sang máy khác là build, chạy, test được.

- Cấm trỏ ra ngoài thư mục mã nguồn: `../` vượt khỏi thư mục, đường dẫn tuyệt đối của máy, symlink, biến môi trường trỏ tới thư mục ngoài, đọc `design/` hay `refs/` lúc chạy hoặc lúc test.
- File cần dùng từ nơi khác: copy vào thư mục vendor (`vendor/`, hoặc thư mục engine quy định như `addons/` của Godot, `Plugins/` của Unreal), ghi nguồn và ngày copy vào `README.md` của thư mục vendor. Không sửa vendor; cần sửa thì copy lại từ nguồn. Plugin tự viết mà engine bắt đặt trong thư mục vendor: ghi rõ trong sơ đồ là mã dự án; script không kiểm ngưỡng phần này, kiểm tay.
- Tài sản bên thứ ba (ảnh, model, âm thanh, font): mỗi file một dòng nguồn và license trong `CREDITS.md` ở thư mục tài sản.
- Thư viện cài qua trình quản lý gói được dùng, với điều kiện khai trong manifest nằm trong thư mục mã nguồn.
- Dữ liệu chương trình đọc nằm trong thư mục mã nguồn. Ngoại lệ dữ liệu lớn của data/ML theo profile.
- Bí mật: file `.env` trong thư mục mã nguồn, gitignore, kèm `.env.example` không chứa giá trị thật.
- Không đặt `_backup/`, file nháp hay file tạm trong thư mục mã nguồn: engine có thể nạp nhầm.
- Tên biến, hàm, lớp, file, thư mục trong mã nguồn và khóa dữ liệu bằng tiếng Anh.
- Chuỗi hiển thị cho người dùng, khi có từ 2 ngôn ngữ: [references/i18n.md](references/i18n.md).

## Ngưỡng

Đo ký tự, không đo byte: dùng script, hoặc `LC_ALL=C.UTF-8 wc -m <file>` (`wc -m` không có locale UTF-8 trả số byte). Với cửa sổ ngữ cảnh 200K, Claude Code chỉ nạp 40.000 ký tự đầu của CLAUDE.md thư mục con và file rules; công cụ Read trả tối đa 25.000 token mỗi lần.

| Loại file | Báo khi | Cứng |
| --- | --- | --- |
| `AGENTS.md`, `CLAUDE.md` ở gốc (nạp mỗi phiên) | — | 150 dòng, 20.000 ký tự |
| Chỉ mục: `PROJECT_MAP.md`, `README.md` | — | 300 dòng, 40.000 ký tự |
| Tài liệu đọc khi cần, file rules, CLAUDE.md thư mục con, `PLAN.md` | 32.000 ký tự | 40.000 ký tự |
| Mã nguồn viết tay, kể cả test | 400 dòng | 600 dòng |
| File trong repo | 50 MB | 100 MB nếu không qua Git LFS (GitHub chặn) |

Miễn ngưỡng dòng và ký tự: file sinh tự động (5 dòng đầu có `@generated`, `auto-generated` hoặc `DO NOT EDIT`), lockfile, vendor, dữ liệu JSON/CSV, notebook. Tài liệu trong `refs/` chỉ báo khi quá 40.000 ký tự. Với các file này, đọc bằng `grep`, `jq` hoặc theo đoạn.

Chạm "Báo": được sửa tiếp, nêu trong câu trả lời và đề xuất cách tách. Sắp vượt "Cứng": theo Quy tắc cứng.

## Tách file

- Tách theo chủ đề hoặc trách nhiệm, mỗi phần một file, thêm một dòng chỉ mục cho từng phần. Không nén chữ, viết tắt hay bỏ ý để lọt ngưỡng.
- Tài liệu dạng sổ (quyết định, câu hỏi mở): tách theo khối có mã, chỉ mục giữ bảng "mã → file".
- Danh mục thực thể (nhân vật, quái, vật phẩm, màn, trang, endpoint): mỗi loại một file gồm bảng tổng và mỗi thực thể một mục `###`. Thực thể nào riêng nó dài trên 100 dòng mới tách thành `<loại>/<tên>.md`.
- `PLAN.md` và file trong `plans/`: phần đã xong chuyển nguyên văn sang `refs/plan-archive/<YYYY-MM>.md`, file kế hoạch giữ phần đang mở và một dòng trỏ tới lưu trữ.
- Mã nguồn: tách theo trách nhiệm, giữ giao diện công khai, chuyển test theo, chạy lại build và test.

Chống tách vụn: không tạo file phần dưới 100 dòng trừ khi nó là một trách nhiệm riêng; một thư mục không quá 20 file trực tiếp, trừ thư mục tài sản và dữ liệu; ngoài thư mục mã nguồn, thư mục lồng không quá 4 cấp tính từ gốc (bên trong mã nguồn theo engine). Một việc bình thường phải mở hơn 3 file ngoài file đang sửa là dấu hiệu tách quá vụn: đề xuất gộp hoặc thêm chỉ mục.

## Backup

Mọi backup đặt ở `_backup/` ở gốc dự án, giữ đường dẫn tương đối của file gốc (`_backup/app/src/a.<YYYYMMDD-HHmmss>.gd`), không đặt `_backup/` cạnh file. `_backup/` luôn gitignore. Dọn bản quá 30 ngày: [references/backup.md](references/backup.md).

## Script

`.sefx-layout/scripts/check_layout.py` (bản copy trong dự án), chỉ thư viện chuẩn Python, chỉ đọc (trừ `--write-baseline`). Chạy `python .sefx-layout/scripts/check_layout.py .`; cấu hình đọc từ `.sefx-layout/config.json`. Tùy chọn, mã thoát, hook, pre-commit, CI và cách đọc kết quả: [references/enforcement.md](references/enforcement.md). Script báo, AI quyết: kết quả là căn cứ cho báo cáo, không phải lệnh tự sửa; lỗi do chính lượt làm việc gây ra thì sửa, lỗi có từ trước thì báo và đề xuất.
