# Backup

## Vị trí

Mọi backup đặt ở `_backup/` ở gốc dự án, giữ đường dẫn tương đối của file gốc: sửa `app/src/a.gd` thì backup vào `_backup/app/src/a.<YYYYMMDD-HHmmss>.gd`. Không đặt `_backup/` cạnh file, vì cách đó rải `_backup/` vào thư mục mã nguồn và engine có thể nạp nhầm (Godot quét mọi thư mục trong `res://`). Script báo lỗi `_backup/` trong mã nguồn, cảnh báo `_backup/` ở chỗ khác ngoài gốc.

`_backup/` luôn có trong `.gitignore`: backup là lưới an toàn cục bộ trước khi sửa, git giữ lịch sử thật. Script cảnh báo khi `_backup/` chưa bị gitignore. Khi dựng mới, luật vị trí backup ghi vào `AGENTS.md` (template đã có).

## Hết dùng

Một bản backup hết dùng khi đủ cả ba:

1. Cũ hơn 30 ngày (`backup_days` trong `config.json`), tính theo tem `YYYYMMDD-HHmmss` trong tên file; không có tem thì theo ngày sửa.
2. Tên file không được nhắc trong `PLAN.md`.
3. File gốc vẫn còn. Mất file gốc thì bản backup có thể là bản duy nhất: giữ, liệt kê riêng, hỏi người dùng khôi phục, giữ hay bỏ.

## Dọn

Chạy ở chế độ Rà soát hoặc khi người dùng yêu cầu dọn:

1. Chạy script, lấy mục `BACKUPS`: `[backup-expired]` là hết dùng, `[backup-keep]` là phải giữ hoặc phải hỏi.
2. Báo một lượt: file, tuổi, dung lượng, tổng dung lượng, kèm nhóm mất file gốc. Hỏi người dùng có chuyển vào thùng rác không. Người dùng từ chối thì không hỏi lại trong phiên đó.
3. Được đồng ý: chuyển từng file vào thùng rác của hệ điều hành, không xóa hẳn, không dùng `rm` hay `del`.

   Windows (PowerShell):
   ```powershell
   Add-Type -AssemblyName Microsoft.VisualBasic; [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile("<path>", 'OnlyErrorDialogs', 'SendToRecycleBin')
   ```
   macOS:
   ```sh
   osascript -e 'tell application "Finder" to delete POSIX file "<đường dẫn tuyệt đối>"'
   ```
   Linux (có GLib):
   ```sh
   gio trash "<path>"
   ```
   Máy không có thùng rác (server, container): hỏi người dùng cách xử lý.
4. Báo đã chuyển những file nào và dung lượng giải phóng.

Không đụng file ngoài `_backup/`.
