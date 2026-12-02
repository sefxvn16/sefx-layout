# Sổ giả định `design/open.md`

File trong `design/` chỉ chứa nội dung người dùng đã chốt. Giả định, đề xuất của AI và điều người dùng nêu mà chưa nói chốt đều nằm trong sổ `design/open.md`, để AI không lấy giả định của chính nó làm căn cứ và người dùng kiểm lại ở một chỗ.

## Chốt

- **Chốt** chỉ khi người dùng nói rõ chốt hoặc duyệt mục đó ("chốt O-012", "O-012 ok"). "Ok, làm đi" là cho phép làm việc, không phải chốt thiết kế. Người dùng nêu một nội dung mà không nói chốt: ghi vào sổ với nguồn "người dùng nêu", hỏi chốt ở lượt xin chốt kế tiếp.
- Khi chốt: chuyển nội dung vào file chủ đề trong `design/` và xóa mục khỏi sổ trong cùng một lần sửa. Chốt khác giả định thì sửa mọi file ở dòng "Ảnh hưởng". Mục bị bỏ: xóa khỏi sổ, hoàn tác chỗ đã dựng theo nó. Không giữ mục đã đóng trong sổ; git giữ lịch sử.

## Mẫu mục

Mỗi mục khoảng 5 dòng, mã tăng dần, không dùng lại mã cũ:

```markdown
### O-012 · nặng · Đơn vị tiền tệ
- Nội dung: một loại tiền duy nhất, tên tạm "xu". Nguồn: AI. Tạo: 2026-12-01
- Ảnh hưởng: design/gameplay/economy.md, app/data/items.json
- Phụ thuộc: O-007
- Đề xuất: giữ một loại tiền tới khi có cửa hàng thứ hai.
```

- Bản nháp dài (một chương truyện, hồ sơ nhân vật, mockup, đặc tả API dài) đặt ở `refs/drafts/`, mục sổ liên kết tới; chốt thì chuyển vào `design/`.
- File trong `design/` ngoài sổ không chứa dấu đánh dấu chưa chốt: `TBD`, `TODO`, `chưa chốt`, `[giả định]`. Script cảnh báo khi gặp. Chữ "giả định" trong câu văn thường không bị bắt; AI vẫn không được ghi giả định vào file chủ đề.
- Danh mục hạng mục đã chốt (danh sách tính năng, danh sách màn hình, danh sách endpoint) được kèm trạng thái và bằng chứng của từng mục, vì trạng thái gắn với chính mục đó. Tiến độ chung vẫn ở `PLAN.md`.

## Nhẹ hay nặng

Theo chi phí hoàn tác:

| Loại | Ví dụ | AI làm gì |
| --- | --- | --- |
| Nhẹ: sửa lại chỉ chạm một chỗ | con số cân bằng, câu chữ, màu, thời lượng animation, tên tạm, tham số mô hình | Tự giả định, ghi sổ, làm tiếp |
| Nặng: sửa lại kéo theo nhiều chỗ | schema hoặc định dạng dữ liệu, kiến trúc, cơ chế gameplay lõi, lore và quan hệ nhân vật, giao diện công khai (API, CLI), luồng màn hình, metric đánh giá | Ghi sổ, xin chốt trước khi dựng thứ khác lên trên |

## Lúc phải xin chốt

1. Việc sắp làm dựa vào một mục nặng chưa chốt.
2. Mục mới phụ thuộc vào một mục chưa chốt khác (giả định chồng giả định), kể cả khi cả hai đều nhẹ.
3. Xong một chặng trong `PLAN.md`: liệt kê các mục chưa chốt liên quan tới chặng đó.
4. Sổ quá 20 mục hoặc quá 32.000 ký tự.

Gom các mục cần hỏi thành một lượt, mỗi mục kèm đề xuất, để người dùng trả lời gọn ("O-012 ok, O-015 đổi thành X"). Chờ trả lời thì làm tiếp phần không phụ thuộc các mục đó. Không xin chốt theo mốc thời gian; ngày tạo chỉ để hiển thị.

Sổ vẫn quá 40.000 ký tự sau khi rà: tách theo chủ đề thành `design/open/<chủ đề>.md`, cùng cách chia của `design/`; script đếm mục ở cả `open.md` và `open/*.md`.

`PLAN.md` ghi việc đang chờ; sổ ghi nội dung thiết kế đang chờ. Hai file không chép qua lại.

## Mức trung bình không có `design/`

Dự án mức trung bình chưa có quyết định thiết kế ngoài code thì chưa tạo `design/`. Khi xuất hiện giả định nặng đầu tiên (schema, API, cơ chế lõi): đề xuất tạo `design/README.md` và `design/open.md`, cập nhật sơ đồ, rồi ghi sổ.
