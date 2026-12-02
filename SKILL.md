---
name: sefx-layout
description: 'Quy định cấu trúc thư mục, danh mục file đóng, ngưỡng kích thước, mã nguồn độc lập, tách thiết kế đã chốt khỏi giả định, tách file đa ngôn ngữ và dọn _backup quá 30 ngày, để AI tìm đúng file và đọc ít mà đủ. Dùng khi dựng dự án, tạo file hoặc thư mục, thêm tài liệu hoặc ngôn ngữ, ghi giả định hoặc chốt thiết kế, file quá dài, rà soát cấu trúc repo, dọn backup; kể cả khi chỉ nói "sắp xếp lại dự án". Không dùng cho dự án đơn giản (script, prototype, dùng một lần), thư mục skill hay plugin, viết nội dung kế hoạch hoặc instruction, hay kiến trúc code bên trong mã nguồn.'
---

# sefx-layout

Mục tiêu: AI mở một file chỉ mục nhỏ, biết ngay file nào cần đọc, đọc trọn file đó trong một lần, và không phải đọc thứ không liên quan. Quy định của dự án (`AGENTS.md`, `PROJECT_MAP.md`) thắng skill này khi hai bên khác nhau; yêu cầu trực tiếp của người dùng thắng cả hai.

## Phạm vi áp dụng

Chỉ áp cho dự án mức **trung bình** (dùng lặp lại, vài file) và **chuyên nghiệp** (nhiều người dùng, dữ liệu thật, bảo trì lâu). Dự án mức **đơn giản** (script, prototype, dùng một lần hoặc một người dùng) không dùng skill này.

- Mức dự án lấy từ `PLAN.md` hoặc hướng dẫn dự án.
- Chưa ghi mức: AI đề xuất mức kèm lý do, người dùng chốt, ghi vào `PLAN.md` hoặc hướng dẫn dự án; chưa chốt thì chưa áp skill.
- Dự án đơn giản lớn dần lên mức trung bình: đề xuất nâng mức một lần, được duyệt thì chạy chế độ Rà soát.

## Chế độ

- **Dựng mới:** copy `templates/AGENTS.md` và `templates/PROJECT_MAP.md` (cùng thư mục skill) về gốc dự án, tạo `CLAUDE.md` chứa một dòng `@AGENTS.md`, điền theo các mục dưới, trình người dùng duyệt danh mục trước khi tạo thư mục.
- **Làm việc hằng ngày:** trước khi tạo file hoặc thư mục, tra `PROJECT_MAP.md`. Không có trong danh mục: đề xuất vị trí kèm lý do, chờ duyệt, cập nhật `PROJECT_MAP.md`, rồi mới tạo. Người dùng đã nêu đích danh tên và vị trí file thì coi là đã duyệt: tạo, cập nhật `PROJECT_MAP.md`, báo một dòng. Nội dung bên trong `_backup/` và `.sandbox/` không cần có trong danh mục. Trước khi thêm nội dung vào một file, xem nó có sắp vượt ngưỡng không (mục Ngưỡng).
- **Rà soát:** chạy `scripts/check_layout.py` (mục Script), báo cáo theo mục Dự án đang có. Không tự di chuyển, đổi tên hay tách file.

## Cấu trúc gốc

Gốc dự án chỉ chứa file điều phối và các thư mục theo vai trò dưới đây. Tên thật của từng thư mục khai trong `PROJECT_MAP.md`; tên mặc định dùng khi dựng mới.

| Vai trò | Tên mặc định | Chứa gì |
| --- | --- | --- |
| Quy định cứng cho agent | `AGENTS.md` | Luật áp cho mọi thay đổi và bảng "Đọc khi nào". Không chứa thiết kế, tiến độ |
| Danh mục đóng | `PROJECT_MAP.md` | Thư mục và file được phép tồn tại, vai trò, ranh giới |
| Tiến độ | `PLAN.md` | Việc đang mở, việc tiếp theo. Dự án không theo dõi tiến độ bằng file thì bỏ |
| Mã nguồn | do dự án đặt, ví dụ `app/` | Mọi thứ chương trình cần để build, chạy, test |
| Thiết kế đã chốt | `design/` | Quy định phải theo: gameplay, cốt truyện và nhân vật, UI/UX, nhận diện thương hiệu, công nghệ. Có `README.md` chỉ mục và sổ giả định `open.md` |
| Tài liệu tham khảo | `refs/` | Ý tưởng, ảnh mẫu, mockup, nghiên cứu, bản nháp, tài liệu bên ngoài; bản ghi kiểm (báo cáo, ảnh chụp, mã băm, nhật ký đo) ở `refs/evidence/`. Không phải luật hiện hành |
| Prototype | `prototypes/<tên>/` | Mỗi prototype tự đủ, bên trong tự do. Mã nguồn và prototype không import qua lại. Không có prototype thì bỏ |
| Bản sao lưu | `_backup/` | Mục Dọn backup |
| File tạm | `.sandbox/` | Gitignore, dọn khi xong việc |

Cấp gốc chia theo thẩm quyền (`design/` phải theo, `refs/` không bắt buộc); bên trong `design/` chia theo chủ đề, mỗi chủ đề một thư mục con khai trong `PROJECT_MAP.md`. Ví dụ game: `gameplay/`, `narrative/` (cốt truyện, nhân vật, lore), `ux/`, `brand/`, `tech/`; app: `product/`, `ux/`, `brand/`, `tech/`. Cốt truyện và nhân vật đã chốt là luật như gameplay, nên nằm trong `design/`, không nằm trong `refs/`. Tên thư mục không có dấu cách (`game-design/`, không `Game Design/`), vì dấu cách làm hỏng liên kết Markdown và lệnh shell. Tên thư mục nói vai trò: không tạo `misc/`, `temp/`, `old/`, `new/`, `utils2/`.

Bên trong thư mục mã nguồn: engine hoặc framework có bố cục chính thức (Godot, Unity, Next.js, Vite...) thì theo bố cục đó và ghi trong `PROJECT_MAP.md` là theo engine nào; không dựng cây riêng chồng lên. Quy ước tên file theo engine nếu engine có (Godot: `snake_case`), còn lại `kebab-case`, ghi một quy ước duy nhất trong `PROJECT_MAP.md`.

Ngoài ra chỉ có `CLAUDE.md`, `README.md`, `LICENSE`, `.gitignore`, `.gitattributes` và thư mục cấu hình công cụ (`.git/`, `.claude/`, `.github/`, `.vscode/`). Ảnh, ghi chú, bản xuất, file nháp không nằm rời ở gốc. Thư mục bản build, nếu có, khai trong `PROJECT_MAP.md` và gitignore.

Theo tài liệu Claude Code, `AGENTS.md` chỉ được đọc khi không có `CLAUDE.md` ở thư mục làm việc hoặc thư mục cha. Vì vậy luôn tạo `CLAUDE.md` ở gốc với một dòng `@AGENTS.md`; luật viết trong `AGENTS.md` để dùng chung cho mọi công cụ.

## PROJECT_MAP.md

- Là danh mục đóng: file hoặc thư mục không có trong đó thì không được tạo.
- Chỉ ghi thứ ít đổi: vai trò thư mục, danh mục file và trách nhiệm từng file, ranh giới, chiều phụ thuộc, điều cấm. Không ghi tiến độ, trạng thái "xong", lịch sử thay đổi; git và `PLAN.md` giữ những thứ đó.
- Thư mục có nhiều file cùng loại không cần liệt kê từng file (tài sản, dữ liệu theo màn, fixture): ghi mẫu tên, ví dụ `maps/<map_id>.json`.
- Thấy file nằm sai chỗ: báo, không tự dọn.

## Chỉ mục "Đọc khi nào"

- `AGENTS.md` có bảng hai cột: tình huống → file cần đọc. Thư mục tài liệu có nhiều hơn 3 file thì có `README.md` chỉ mục cùng dạng. Viết tình huống cụ thể ("khi thêm dependency", "khi test lệch giữa hai lần chạy"), không viết chủ đề chung ("về kiến trúc").
- Mọi file trong `design/` phải được liên kết từ một chỉ mục, trực tiếp hoặc qua chỉ mục con. File mồ côi coi như không tồn tại với AI.
- Mỗi dữ kiện viết ở một chỗ, nơi khác liên kết tới, không chép lại.
- Sửa dòng chỉ mục chỉ khi thêm, xóa, đổi tên file hoặc đổi tình huống đọc.

## Đã chốt và giả định

File trong `design/` chỉ chứa nội dung người dùng đã chốt. Giả định, đề xuất của AI và điều người dùng nêu mà chưa nói chốt đều nằm trong sổ `design/open.md`, để AI không lấy giả định của chính nó làm căn cứ và người dùng kiểm lại ở một chỗ.

- **Chốt** chỉ khi người dùng nói rõ chốt hoặc duyệt mục đó ("chốt O-012", "O-012 ok"). "Ok, làm đi" là cho phép làm việc, không phải chốt thiết kế. Người dùng nêu một nội dung mà không nói chốt: ghi vào sổ với nguồn "người dùng nêu", hỏi chốt ở lượt xin chốt kế tiếp.
- Khi chốt: chuyển nội dung vào file chủ đề trong `design/` và xóa mục khỏi sổ trong cùng một lần sửa. Chốt khác giả định thì sửa mọi file ở dòng "Ảnh hưởng". Mục bị bỏ: xóa khỏi sổ, hoàn tác chỗ đã dựng theo nó. Không giữ mục đã đóng trong sổ; git giữ lịch sử.
- Mỗi mục khoảng 5 dòng, mã tăng dần, không dùng lại mã cũ:

  ```markdown
  ### O-012 · nặng · Đơn vị tiền tệ
  - Nội dung: một loại tiền duy nhất, tên tạm "xu". Nguồn: AI. Tạo: 2026-12-01
  - Ảnh hưởng: design/gameplay/economy.md, app/data/items.json
  - Phụ thuộc: O-007
  - Đề xuất: giữ một loại tiền tới khi có cửa hàng thứ hai.
  ```

- Bản nháp dài (một chương truyện, hồ sơ nhân vật, mockup) đặt ở `refs/drafts/`, mục sổ liên kết tới; chốt thì chuyển vào `design/`.
- File trong `design/` ngoài sổ không chứa "giả định", "chưa chốt", "TBD"; script cảnh báo khi gặp.
- Danh mục hạng mục đã chốt (danh sách tính năng, danh sách màn hình) được kèm trạng thái và bằng chứng của từng mục, vì trạng thái gắn với chính mục đó. Tiến độ chung vẫn ở `PLAN.md`.

Nhẹ hay nặng, theo chi phí hoàn tác:

| Loại | Ví dụ | AI làm gì |
| --- | --- | --- |
| Nhẹ: sửa lại chỉ chạm một chỗ | con số cân bằng, câu chữ, màu, thời lượng animation, tên tạm | Tự giả định, ghi sổ, làm tiếp |
| Nặng: sửa lại kéo theo nhiều chỗ | schema hoặc định dạng dữ liệu, kiến trúc, cơ chế gameplay lõi, lore và quan hệ nhân vật, giao diện công khai, luồng màn hình | Ghi sổ, xin chốt trước khi dựng thứ khác lên trên |

Phải xin chốt khi:

1. Việc sắp làm dựa vào một mục nặng chưa chốt.
2. Mục mới phụ thuộc vào một mục chưa chốt khác (giả định chồng giả định), kể cả khi cả hai đều nhẹ.
3. Xong một chặng trong `PLAN.md`: liệt kê các mục chưa chốt liên quan tới chặng đó.
4. Sổ quá 20 mục hoặc quá 32.000 ký tự.

Gom các mục cần hỏi thành một lượt, mỗi mục kèm đề xuất, để người dùng trả lời gọn ("O-012 ok, O-015 đổi thành X"). Chờ trả lời thì làm tiếp phần không phụ thuộc các mục đó. Không xin chốt theo mốc thời gian; ngày tạo chỉ để hiển thị. Sổ vẫn quá 40.000 ký tự sau khi rà: tách theo chủ đề thành `design/open/<chủ đề>.md`, cùng cách chia của `design/`.

`PLAN.md` ghi việc đang chờ; sổ ghi nội dung thiết kế đang chờ. Hai file không chép qua lại.

## Mã nguồn độc lập

Thư mục mã nguồn tự đủ: copy nó sang máy khác là build, chạy, test được.

- Cấm trỏ ra ngoài thư mục mã nguồn dưới mọi hình thức: `../` vượt khỏi thư mục, đường dẫn tuyệt đối của máy (`C:\...`, `/Users/...`), symlink, biến môi trường trỏ tới thư mục ngoài, và đọc `design/` hay `refs/` lúc chạy hoặc lúc test.
- File cần dùng từ nơi khác (thư viện tự viết, asset, bảng dữ liệu): copy vào thư mục vendor của mã nguồn (`vendor/`, hoặc thư mục engine quy định như `addons/` của Godot), thêm một dòng ghi nguồn và ngày copy vào `README.md` của thư mục vendor. Không sửa nội dung vendor; cần sửa thì copy lại từ nguồn. Plugin do dự án tự viết mà engine bắt đặt trong `addons/` thì ghi rõ trong `PROJECT_MAP.md` là mã dự án; script coi `addons/` là vendor nên không kiểm ngưỡng phần này, kiểm tay.
- Asset bên thứ ba (ảnh, model, âm thanh, font): mỗi file một dòng nguồn và license trong `CREDITS.md` ở thư mục tài sản.
- Thư viện cài qua trình quản lý gói (npm, pip, cargo...) được dùng, với điều kiện khai trong manifest nằm trong thư mục mã nguồn.
- Dữ liệu chương trình đọc (cấu hình, chỉ số, chuỗi hiển thị) nằm trong thư mục mã nguồn. Tài liệu thiết kế là đầu vào cho người và agent, không phải cho mã nguồn.
- Bí mật (khóa API, mật khẩu) không nằm trong repo: dùng file `.env` trong thư mục mã nguồn, gitignore, kèm `.env.example` không chứa giá trị thật.
- Không đặt `_backup/`, file nháp hay file tạm trong thư mục mã nguồn: engine có thể nạp nhầm chúng (Godot quét mọi thư mục trong `res://`).
- Tên biến, hàm, lớp, file, thư mục trong mã nguồn và khóa dữ liệu luôn bằng tiếng Anh, kể cả dự án chỉ có một ngôn ngữ.

## Đa ngôn ngữ

Áp khi giao diện có từ 2 ngôn ngữ trở lên, hoặc đã định có. Mục tiêu: người không đọc code vẫn sửa và đối chiếu được bản dịch. Mục này chỉ quy định file ngôn ngữ; cách app chọn và đổi ngôn ngữ thuộc thiết kế sản phẩm.

- Chuỗi hiển thị cho người dùng không viết trong code. Mỗi ngôn ngữ một file `<src>/locale/<mã>.json`, mã theo BCP 47 (`en`, `vi`, `pt-BR`). Code chỉ gọi khóa, ví dụ `tr("menu.start")`. Nền tảng có định dạng dịch riêng (gettext `.po`, Android `values-<mã>/strings.xml`) thì dùng định dạng đó, vẫn một file một ngôn ngữ; script chỉ kiểm file JSON.
- Khóa bằng tiếng Anh, chữ thường, phân nhóm bằng dấu chấm theo màn hoặc tính năng (`menu.start`, `battle.victory`). Không lấy câu gốc làm khóa.
- Một ngôn ngữ gốc, mặc định `en`, ghi trong `PROJECT_MAP.md`. Các file khác có đúng bộ khóa của file gốc. Thêm khóa thì thêm vào mọi file cùng lúc; chưa dịch thì bỏ khóa đó khỏi file ngôn ngữ đích để lúc chạy lấy chuỗi gốc, script báo thiếu. Đổi tên hoặc xóa khóa thì sửa mọi file và mọi chỗ gọi.
- Giá trị thay đổi trong câu dùng chỗ trống có tên (`"Còn {count} lượt"`), không ghép chuỗi trong code, vì thứ tự từ mỗi ngôn ngữ khác nhau.
- File ngôn ngữ là dữ liệu, miễn ngưỡng dòng. Quá 40.000 ký tự thì tách theo khu vực, `locale/<mã>/<khu vực>.json`, mọi ngôn ngữ cùng bộ file.

## Ngưỡng

Đo ký tự, không đo byte (chữ tiếng Việt có dấu chiếm 2–3 byte): dùng `scripts/check_layout.py`, hoặc `LC_ALL=C.UTF-8 wc -m <file>`. `wc -m` khi không có locale UTF-8 (mặc định của Git Bash trên Windows) trả số byte. Claude Code cắt CLAUDE.md thư mục con và file rules ở 40.000 ký tự; công cụ Read trả tối đa 25.000 token mỗi lần và từ chối đọc cả file trên 256 KB.

| Loại file | Báo khi | Cứng |
| --- | --- | --- |
| `AGENTS.md`, `CLAUDE.md` ở gốc (nạp mỗi phiên) | — | 150 dòng, 20.000 ký tự |
| Chỉ mục: `PROJECT_MAP.md`, `README.md` | — | 300 dòng, 40.000 ký tự |
| Tài liệu đọc khi cần, file rules, CLAUDE.md thư mục con | 32.000 ký tự | 40.000 ký tự |
| `PLAN.md` | 32.000 ký tự | 40.000 ký tự |
| Mã nguồn viết tay, kể cả test | 400 dòng | 600 dòng |

Miễn ngưỡng: file sinh tự động (5 dòng đầu có `@generated`, `auto-generated` hoặc `DO NOT EDIT`), lockfile, snapshot, thư mục vendor, dữ liệu JSON/CSV. Tài liệu trong `refs/` không bắt tách, chỉ báo khi quá 40.000 ký tự. Với các file này, đọc bằng `grep` hoặc `jq` hoặc theo đoạn, không đọc cả file.

Chạm ngưỡng "Báo": được sửa tiếp, nhưng nêu trong câu trả lời và đề xuất cách tách. Một thay đổi sắp làm file vượt ngưỡng "Cứng": dừng thêm nội dung, đề xuất cách tách (tên file mới, phần nào chuyển sang), chờ người dùng duyệt, tách và cập nhật chỉ mục cùng `PROJECT_MAP.md`, rồi mới thêm nội dung.

## Tách file

- Tách theo chủ đề hoặc trách nhiệm, mỗi phần một file, thêm một dòng chỉ mục cho từng phần. Không nén chữ, viết tắt hay bỏ ý để lọt ngưỡng.
- Tài liệu dài dạng sổ (quyết định, câu hỏi mở): tách theo khối có mã, file chỉ mục giữ bảng "mã → file".
- Danh mục thực thể (nhân vật, quái, vật phẩm, màn chơi, trang): mỗi loại một file gồm một bảng tổng (mỗi thực thể một dòng) và mỗi thực thể một mục `###`. Thực thể nào riêng nó dài trên 100 dòng mới tách thành `<loại>/<tên>.md`.
- `PLAN.md`: chặng hoặc mục đã xong chuyển nguyên văn sang `refs/plan-archive/<YYYY-MM>.md`, `PLAN.md` chỉ giữ phần đang mở và một dòng trỏ tới lưu trữ.
- Mã nguồn: tách thành file hoặc module con theo trách nhiệm, giữ giao diện công khai không đổi, chuyển test theo.

Chống tách vụn:

- Không tạo file phần dưới 100 dòng, trừ khi nó là một trách nhiệm riêng (một module, một màn).
- Một thư mục không quá 20 file trực tiếp, trừ thư mục tài sản và dữ liệu.
- Thư mục lồng không quá 4 cấp tính từ gốc dự án.
- Dấu hiệu tách quá vụn: một việc bình thường thường phải mở hơn 3 file ngoài file đang sửa (chỉ mục, file chủ đề, file liên quan). Gặp nhiều lần thì đề xuất gộp hoặc thêm chỉ mục.

## Dự án đang có

- Báo cáo: file vượt ngưỡng, file mồ côi, file thiết kế lẫn nội dung chưa chốt, liên kết hỏng, đường dẫn trỏ ra ngoài mã nguồn, mục ở gốc không có trong `PROJECT_MAP.md`, khóa ngôn ngữ lệch giữa các file, chuỗi có dấu nằm trong code. Mỗi vấn đề kèm đề xuất cách sửa và lý do.
- Tài liệu thiết kế lẫn nội dung chốt và chưa chốt: không tự phân loại. Liệt kê các đoạn nghi chưa chốt, hỏi người dùng từng nhóm, phần nào người dùng không xác nhận là chốt thì chuyển vào sổ.
- File đã vượt ngưỡng: không tự tách. Chờ người dùng duyệt, rồi tách từng file một, mỗi file một thay đổi riêng.
- Không làm một file đã vượt ngưỡng "Cứng" dài thêm. Số file vượt ngưỡng "Cứng" chỉ được giảm.
- Khi tách hoặc di chuyển file trong mã nguồn: chạy lại build và test của dự án.

## Dọn backup

Một bản backup coi là hết dùng khi đủ cả ba:

1. Cũ hơn 30 ngày, tính theo tem `YYYYMMDD-HHmmss` trong tên file; không có tem thì theo ngày sửa.
2. Tên file không được nhắc trong `PLAN.md` (nếu dự án có).
3. File gốc vẫn còn. Mất file gốc thì bản backup có thể là bản duy nhất: giữ, liệt kê riêng và hỏi người dùng có khôi phục, giữ hay bỏ.

Quy trình, chạy ở chế độ Rà soát hoặc khi người dùng yêu cầu dọn:

1. Chạy `scripts/check_layout.py`, lấy danh sách backup hết dùng.
2. Báo một lượt: file, tuổi, dung lượng, tổng dung lượng, kèm nhóm mất file gốc. Hỏi người dùng có chuyển vào Recycle Bin không. Người dùng từ chối thì không hỏi lại trong phiên đó.
3. Được đồng ý: chuyển từng file vào Recycle Bin, không xóa hẳn. Trên Windows:
   ```powershell
   Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile("<path>", 'OnlyErrorDialogs', 'SendToRecycleBin')
   ```
   Máy không có Recycle Bin: hỏi người dùng cách xử lý, không dùng `rm`.
4. Báo đã chuyển những file nào và dung lượng giải phóng.

Không đụng file ngoài `_backup/`.

Vị trí backup: mọi backup đặt ở `_backup/` ở gốc dự án, giữ đường dẫn tương đối của file gốc (sửa `app/src/a.gd` thì backup vào `_backup/app/src/a.<YYYYMMDD-HHmmss>.gd`). Không đặt `_backup/` cạnh file, vì cách đó rải `_backup/` vào thư mục mã nguồn. Khi dựng mới, ghi luật này vào `AGENTS.md` của dự án (template đã có).

## Script

`scripts/check_layout.py` (gọi kèm `scripts/locale_check.py`), chỉ dùng thư viện chuẩn Python, chỉ đọc, không sửa hay xóa file:

```powershell
python "<thư mục skill>/scripts/check_layout.py" "<gốc dự án>" --src "<thư mục mã nguồn>" --design design --refs refs
```

- `--src`, `--design`, `--refs` lặp lại được khi có nhiều thư mục; thiếu `--src` thì bỏ qua kiểm mã nguồn; thiếu `--design` thì bỏ qua kiểm file mồ côi và sổ giả định. `--docs` là tên cũ của `--design`, vẫn dùng được.
- Sổ giả định: trong `--design`, đếm mục `### O-<số>` ở `open.md` và `open/*.md`, cảnh báo khi quá 20 mục; cảnh báo file thiết kế khác có chữ "giả định", "chưa chốt", "TBD".
- `--mode fail` trả mã thoát 1 khi có lỗi cứng (mặc định `warn`, trả 0). Thư mục truyền vào không tồn tại: mã thoát 2.
- `--allow <file>` bỏ qua các đường dẫn khớp mẫu glob tính từ gốc dự án, mỗi dòng một mẫu, cho ngoại lệ có chủ đích người dùng đã duyệt (ví dụ đường dẫn xuất bản build ra ngoài thư mục mã nguồn). File allowlist đặt ở `.sandbox/` hoặc khai trong `PROJECT_MAP.md`.
- Đa ngôn ngữ: trong `--src`, thư mục tên `locale`, `locales`, `i18n` hoặc `lang` có từ 2 file `<mã>.json` (hoặc 2 thư mục `<mã>/`) thì so khóa với ngôn ngữ gốc (`--base-lang`, mặc định `en`). Khóa thừa so với gốc là lỗi; khóa thiếu, giá trị rỗng, khóa không phải ASCII là cảnh báo. Khi đó script cũng cảnh báo file code có chuỗi trong ngoặc chứa chữ ngoài ASCII.
- Bỏ qua: `.git`, `node_modules`, `.godot`, `build`, `dist`, `.claude/worktrees` và các thư mục vendor.
- Script báo, AI quyết. Kết quả của script là căn cứ cho báo cáo, không phải lệnh tự sửa.
