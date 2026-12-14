# TinyMLOps · Dự báo đỉnh tải khi đào rãnh chôn cáp biển

**[Đọc báo cáo trên GitHub](FundamentalsIS-main/docs/TONG_HOP_THUC_NGHIEM.md)** · [PDF 9 trang](FundamentalsIS-main/docs/TONG_HOP_THUC_NGHIEM.pdf) · [Bản Word](FundamentalsIS-main/docs/TONG_HOP_THUC_NGHIEM.docx) · [Excel 26 trang tính](FundamentalsIS-main/results/ext/x_paper/Study.xlsx)

Dự án nghiên cứu hai câu hỏi. Mô hình có thể dự báo đỉnh tải tại bộ dẫn cáp (ACG) trước bao lâu? Khi chuyển điểm dự báo thành cảnh báo cho người vận hành, mô hình phát hiện được bao nhiêu sự kiện và gây bao nhiêu báo động sai?

> **Phạm vi dữ liệu.** Phụ lục công khai cung cấp thời đoạn của 42 cáp Kaskasi và 11 cáp South Fork cùng danh mục tầng đất. Nhóm dùng [Digital Twin](FundamentalsIS-main/experiments/simtwin.py) để mô phỏng tín hiệu 1 Hz. Dữ liệu cảm biến thực địa của DEME chưa công khai. Các kết quả dưới đây chỉ áp dụng cho mô phỏng.

## Kết quả nổi bật

Ở mốc **60 giây**, mô hình mở rộng A4 tăng ROC-AUC từ 0,6954 lên 0,8069 so với A1. Sau lọc, số báo sai giảm từ 20,09 xuống 8,35 đợt/giờ, nhưng tỷ lệ sự kiện được báo trước cũng giảm từ 28,92% xuống 16,23%. Ở **120 giây**, A4 phát hiện được nhiều sự kiện hơn A1 và cũng gây nhiều báo sai hơn.

| Mốc dự báo | Mô hình | ROC-AUC | Sự kiện được báo trước | Đợt báo sai/giờ |
|---|---|---:|---:|---:|
| 60 giây | A1 · Tri thức chuyên gia | 0,6954 | 28,92% | 20,09 |
| 60 giây | A4 · Đặc trưng mở rộng | 0,8069 | 16,23% | 8,35 |
| 120 giây | A1 · Tri thức chuyên gia | 0,5326 | 10,31% | 2,56 |
| 120 giây | A4 · Đặc trưng mở rộng | 0,7187 | 22,14% | 7,22 |

Nguồn: [X2.csv](FundamentalsIS-main/results/ext/x_paper/X2.csv), trung bình đều 18 lượt cho mỗi hàng trên cáp thứ 6–8 của hai chiến dịch, seed 10–12. Ngưỡng được chọn trên cáp trước ở recall theo giây 0,8. Bộ lọc yêu cầu ít nhất 6 trong 10 giây gần nhất vượt ngưỡng. Mỗi đợt cảnh báo chỉ được ghép với tối đa một sự kiện sau đó.

![ROC-AUC ở chín mốc dự báo và chênh lệch giữa B5 với A4](FundamentalsIS-main/results/ext/x_paper/horizons.png)

A0 dùng tín hiệu thô. A1 triển khai đặc trưng theo bài báo. A4 bổ sung đặc trưng đa thang thời gian, địa chất phía trước và tín hiệu áp suất từ dụng cụ trước. B5 bỏ khối địa chất phía trước của A4 và vẫn giữ các biến địa chất nền. Trên chín mốc dự báo, B5 hơn A4 trung bình 0,0018 AUC và thắng [95 trong 162 cặp](FundamentalsIS-main/results/ext/x_paper/paired_auc.csv).

## Hai hướng nghiên cứu

- **Từ bài báo gốc.** [Scaramuzza & Tamburri, *Tiny Machine-Learning Operations within Cyber-Physical Systems: a Field Study*](https://arxiv.org/abs/2606.20952v2) đặt vấn đề về độ ổn định của giả thuyết chuyên gia, định nghĩa đỉnh tải và khả năng chuyển giao. X1, X2 và X5 khảo sát các câu hỏi này trên dữ liệu mô phỏng. [Đối chiếu thời đoạn thực](FundamentalsIS-main/results/ext/x_paper/public_totals.csv) sử dụng trực tiếp [phụ lục](FundamentalsIS-main/supplement-v2.zip).
- **Từ phần mở rộng của nhóm.** [Báo cáo phương pháp E1–E6](FundamentalsIS-main/docs/RESULTS_SUMMARY.md) mô tả bộ mô phỏng và các mô hình A0–A6. [Báo cáo kiểm chứng đợt 1](FundamentalsIS-main/docs/CONTROLLED_EXPERIMENTS.md) trình bày cách khớp mẫu, tách đóng góp từng khối đặc trưng và đánh giá cảnh báo. Đợt 2 dùng seed mới để kiểm tra cả B5 và độ bền trước lỗi cảm biến.

## Tra cứu thực nghiệm

| Mã | Nội dung | Mã nguồn | Kết quả |
|---|---|---|---|
| R0, X0 | Tái chạy và đối sánh cùng cáp, thời điểm, nhãn | [Tái chạy](FundamentalsIS-main/experiments/x_replay.py) · [Đối sánh](FundamentalsIS-main/experiments/x_full.py) | [R0](FundamentalsIS-main/results/ext/x_control/R0.csv) · [X0 toàn chiến dịch](FundamentalsIS-main/results/ext/x_control/X0_full.csv) |
| X1 | Sáu luật nhãn và dấu hệ số độ sâu, phương sai tải | [Luật nhãn](FundamentalsIS-main/experiments/x_paper.py) · [Hệ số](FundamentalsIS-main/experiments/x_signs.py) | [Dự báo](FundamentalsIS-main/results/ext/x_paper/X1.csv) · [H2 và H4](FundamentalsIS-main/results/ext/x_paper/X1_signs.csv) |
| X2 | Chín mốc từ 15 đến 300 giây | [Dự báo](FundamentalsIS-main/experiments/x_paper.py) | [Theo chiến dịch](FundamentalsIS-main/results/ext/x_paper/X2_by_campaign.csv) |
| X3 | Wilcoxon ghép cặp và bootstrap trên 10 seed | [Thống kê](FundamentalsIS-main/experiments/x_summary.py) | [Khoảng tin cậy](FundamentalsIS-main/results/ext/x_control/X3.csv) |
| X4 | Tám tổ hợp đặc trưng và biến đổi ILR | [Ablation](FundamentalsIS-main/experiments/x_control.py) · [ILR](FundamentalsIS-main/experiments/x_soil.py) | [Tổ hợp](FundamentalsIS-main/results/ext/x_control/X4.csv) · [ILR](FundamentalsIS-main/results/ext/x_control/SOIL_MEANS.csv) |
| X5 | Chuyển giao từ Kaskasi sang South Fork | [Chuyển giao](FundamentalsIS-main/experiments/x_transfer.py) | [Các chế độ học](FundamentalsIS-main/results/ext/x_paper/X5.csv) |
| X6 | Tám bộ lọc cảnh báo và ba mức recall | [Cảnh báo](FundamentalsIS-main/experiments/x_alarm.py) | [Đánh đổi vận hành](FundamentalsIS-main/results/ext/x_control/X6.csv) |
| X7 | Mất mẫu, nhiễu, trễ và kẹt cảm biến | [Mô phỏng lỗi](FundamentalsIS-main/experiments/x_stress.py) | [Độ bền](FundamentalsIS-main/results/ext/x_paper/X7.csv) |

**Khi so sánh số liệu**, lưu ý đợt 1 gộp điểm dự báo giữa các cáp trong từng seed. Đợt 2 tính AUC từng cáp rồi lấy trung bình đều. Các đợt cũng khác nhau về tập cáp và khoảng thời gian loại bỏ ở hai đầu. Xem [giao thức chi tiết](FundamentalsIS-main/docs/TONG_HOP_THUC_NGHIEM.md) trước khi so sánh chéo.

## Chạy lại trên Linux hoặc WSL

Từ thư mục gốc của kho, dùng Python 3.12. Các thực nghiệm mô phỏng chạy với phụ lục có sẵn, không cần kết nối OSIsoft PI hay PostgreSQL.

```bash
cd FundamentalsIS-main
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r experiments/requirements-study.txt
python -m pip install --no-deps -e .
export PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
```

### Kiểm tra cài đặt

```bash
python -m unittest discover -s scripts
python -m unittest experiments/test_extensions.py
python experiments/x_checks.py
python experiments/x_verify.py
```

### Tạo lại bảng, hình và Excel từ CSV có sẵn

```bash
python experiments/x_summary.py
python experiments/x_tables.py
python experiments/x_visuals.py
```

### Huấn luyện và đánh giá lại

Các lệnh tổng hợp và chạy lại sẽ ghi vào các tệp kết quả cùng tên. Nếu cần giữ bản đối chiếu, hãy sao lưu hai thư mục [x_control](FundamentalsIS-main/results/ext/x_control/) và [x_paper](FundamentalsIS-main/results/ext/x_paper/) trước khi chạy.

```bash
JOBS=4 bash experiments/x_run.sh
JOBS=4 bash experiments/x_paper_run.sh
```

Có thể giảm `JOBS` xuống 1 hoặc 2 nếu máy ít RAM. Xem [hướng dẫn tái lập và xuất báo cáo](FundamentalsIS-main/HUONG_DAN.md) hoặc [README của pipeline Trencher](FundamentalsIS-main/README.md) để tìm hiểu cách xử lý dữ liệu nguồn.
