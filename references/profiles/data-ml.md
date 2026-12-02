# Profile `data-ml`

Dùng cho phân tích dữ liệu, notebook, pipeline xử lý, huấn luyện và đánh giá mô hình. Khác các profile khác ở hai điểm: dữ liệu lớn không vào git, và notebook là nơi thử còn package là nơi giữ logic.

## Bố cục mã nguồn

```
app/
├── pyproject.toml
├── data/              # (mở) gitignore, trừ README.md và mẫu nhỏ
│   ├── raw/           # dữ liệu gốc, không sửa
│   ├── interim/       # bước trung gian
│   ├── processed/     # dữ liệu cuối cho mô hình
│   └── external/      # dữ liệu bên thứ ba
├── notebooks/         # (mở) <số>-<tên>.ipynb, đánh số theo thứ tự đọc
├── src/
│   └── <gói>/         # (mở) logic dùng lại: đọc dữ liệu, đặc trưng, huấn luyện, đánh giá
├── models/            # (mở) mô hình đã huấn luyện; gitignore hoặc LFS
├── reports/           # (mở) hình và báo cáo sinh từ code
└── tests/
```

- Dữ liệu: `data/README.md` (hoặc `data/manifest.json`) ghi mỗi bộ dữ liệu: nguồn, ngày lấy, license, mã băm SHA-256, lệnh tải. Có một lệnh tải và dựng lại dữ liệu (`python -m <gói>.data` hoặc `make data`) để thư mục mã nguồn vẫn tự đủ khi không có dữ liệu.
- Dữ liệu quá lớn cho ổ chứa repo: đường dẫn qua biến `DATA_DIR` trong `.env`, mặc định `data/`; ghi ngoại lệ này trong sơ đồ. Code phải chạy được với giá trị mặc định.
- `data/raw/` không sửa tay; mọi biến đổi là code chạy lại được.
- Notebook: logic dùng ở từ 2 notebook trở lên chuyển vào `src/<gói>/`. Xóa output trước khi commit (`jupyter nbconvert --clear-output --inplace <file>`); script cảnh báo notebook còn output. Công cụ tự xóa output (nbstripout) hay quản lý dữ liệu (DVC) là dependency ngoài: đề xuất, chờ duyệt.
- Mô hình và kết quả thí nghiệm: mô hình ở `models/` (mức `pro`: LFS hoặc kho mô hình ngoài, ghi trong sơ đồ). Nhật ký thí nghiệm, bảng so sánh kết quả, ảnh biểu đồ dùng làm bằng chứng ở `refs/evidence/`. Thư mục sinh của công cụ theo dõi thí nghiệm (`mlruns/`, `wandb/`, `lightning_logs/`) gitignore.
- Hạt giống ngẫu nhiên và phiên bản dữ liệu ghi trong cấu hình chạy, để kết quả lặp lại được.

Tên file: `snake_case`; notebook `<số>-<tên-ngắn>.ipynb`.

## `design/`

```
design/
├── README.md
├── open.md
├── questions/         # câu hỏi cần trả lời, metric thành công, ngưỡng chấp nhận
├── method/            # cách xử lý dữ liệu, đặc trưng, mô hình, cách đánh giá đã chốt
└── tech/              # pipeline, hạ tầng, lịch chạy, lưu trữ
```

Metric đánh giá, cách chia train/test và định nghĩa nhãn là mục nặng trong sổ giả định: đổi chúng làm mọi kết quả cũ không so sánh được.

## LFS (mức `pro`)

Script mức `pro` báo lỗi với file mô hình và dữ liệu nhị phân (`.parquet`, `.h5`, `.pt`, `.pth`, `.ckpt`, `.onnx`, `.pkl`, `.joblib`, `.npy`, `.npz`, `.safetensors`...) bị git theo dõi mà chưa có luật LFS. File đã gitignore không bị kiểm.

## Gitignore thêm

Đặt trong `.gitignore` của thư mục mã nguồn (mẫu có `/` ở giữa tính từ thư mục chứa file `.gitignore`):

```
data/*
!data/README.md
!data/manifest.json
models/*
!models/README.md
.ipynb_checkpoints/
mlruns/
wandb/
lightning_logs/
__pycache__/
.venv/
.env
```
