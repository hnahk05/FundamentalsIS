# Hồ sơ thực nghiệm TinyMLOps

Đọc trước **docs/TONG_HOP_THUC_NGHIEM.pdf** hoặc bản Word cùng tên. Bảng tính **results/ext/x_paper/Study.xlsx** có trang Hướng dẫn và các trang chi tiết. Mở **docs/CONTROLLED_EXPERIMENTS.md** nếu cần chi tiết đợt 1. Bản trong kho làm việc nằm tại `/workspace/demoidea/FundamentalsIS-main/`.

## Cách phân biệt phần làm của mỗi người

- Tác giả bài báo — Scaramuzza và Tamburri, arXiv:2606.20952v2. Phụ lục nằm tại supplement-v2.zip. Đối chiếu Bảng III và IV, các mục VII, IX–XI.
- Nhóm trước — mô phỏng và mô hình ở experiments/simtwin.py, features.py, evaluation.py, run_all.py, rq2_verdicts.py, runtime.py. Đọc docs/RESULTS_SUMMARY.md và results/ext/table_iv_ablation_raw.csv. Những câu so sánh với bài báo trong tài liệu cũ phải hiểu là so với A1 trên mô phỏng. Báo cáo mới tách số liệu thực địa khỏi số liệu mô phỏng.
- Kiểm chứng và mở rộng — các tệp experiments/x_*.py, hai script .sh, thư mục results/ext/x_control và results/ext/x_paper. Đợt 1 đã chạy R0, X0, X3, X4, X6. Đợt 2 đã chạy X1, X2, X5, X7 và phân tích thời đoạn thật, hệ số theo từng luật nhãn. Phạm vi cụ thể theo báo cáo, không bao gồm X8 tùy chọn hay đo trên phần cứng thật.

## Tái chạy trong thư mục giải nén

Dùng Linux hoặc WSL, Python 3.12, chạy từ thư mục có pyproject.toml và supplement-v2.zip. Để giữ bản kết quả đi kèm, dùng bản sao riêng khi tái chạy. Hai script ghi lại các tệp cùng tên trong thư mục đầu ra tương ứng. Báo cáo tổng hợp là bản thảo học thuật đã đối chiếu với lần chạy được giao. Khi thay dữ liệu hoặc cấu hình cần cập nhật số liệu và diễn giải trong bản thảo trước khi xuất lại.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r experiments/requirements-study.txt
python -m pip install --no-deps -e .
export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
python -m unittest discover -s scripts
python -m unittest experiments/test_extensions.py
python experiments/x_checks.py
python experiments/x_verify.py
JOBS=4 bash experiments/x_run.sh
JOBS=4 bash experiments/x_paper_run.sh
```

Nếu chỉ muốn tái chạy đợt 2, giữ thư mục x_control kèm theo vì x_visuals.py đọc các bảng đó để tạo Excel. Có thể giảm JOBS xuống 1–2 nếu thiếu RAM. Các phiên bản chính được ghi theo môi trường đã chạy, không phải khóa toàn bộ phụ thuộc bắc cầu. Không cần tài khoản OSIsoft, PostgreSQL hoặc quyền truy cập DEME. Không chạy script nhập dữ liệu thật.

## Tạo lại bảng và hình từ CSV, không huấn luyện lại

```bash
source .venv/bin/activate
python experiments/x_summary.py
python experiments/x_tables.py
python experiments/x_visuals.py
python experiments/x_export.py
```

x_export.py dùng font DejaVu Sans của Linux tại /usr/share/fonts/truetype/dejavu/. Bản ZIP bỏ các tệp NPZ điểm dự báo trung gian, thư mục môi trường, dữ liệu tạm và bản chạy trùng lặp. CSV alarm_*.csv đủ để tổng hợp X6. Muốn thay bộ lọc, hãy chạy x_run.sh để sinh lại NPZ trước. Mã và kết quả gốc không bị ghi đè bởi các script trên.

## Bản đồ mã và kết quả

| Công việc | Mã tại experiments/ | Kết quả quan trọng |
|---|---|---|
| Tái hiện, đối sánh | x_replay.py, x_control.py, x_full.py | R0.csv, X0.csv, X0_full.csv |
| Thống kê và ablation | x_control.py, x_soil.py, x_summary.py | X3.csv, X4.csv, SOIL_MEANS.csv |
| Cảnh báo | x_alarm.py, x_checks.py | X6.csv, alarm_*.csv |
| Thời đoạn thật | x_metadata.py | public_cables.csv, public_totals.csv, archive.json |
| Quy tắc đỉnh, horizon | x_paper.py | X1.csv, X2.csv, paper_*.csv, paired_auc.csv |
| Giả thuyết H2 và H4 | x_signs.py | X1_signs.csv, signs_by_cable.csv |
| Chuyển giao | x_transfer.py | X5.csv, transfer_*.csv |
| Độ bền cảm biến | x_stress.py | X7.csv, stress_*.csv |
| Kiểm tra và xuất bản | x_verify.py, x_tables.py, x_visuals.py, x_export.py | run_info.json, Study.xlsx, các hình, PDF, DOCX |

Ký hiệu A5 của chuỗi mô hình cũ khác B5 của ablation. A5 dùng trọng số theo thời gian. B5 giữ đa thang và tín hiệu dụng cụ trước, bỏ khối địa chất nhìn trước. B7 tương đương A4. Các trường fit_seconds lặp lại khi dùng chung mô hình, không cộng chúng thành thời gian chạy. Chỉ so sánh giữa các dòng có cùng giao thức và tập mẫu.
