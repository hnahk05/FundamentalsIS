# Hướng dẫn cho CodeX: mở rộng thực nghiệm và kết luận

> Tài liệu này dành cho agent CodeX của bạn cùng nhóm. Phần **tái hiện** và **mở rộng phương pháp** (E1–E6, T1–T3) đã xong. Kết quả nằm ở `results/ext/`, tóm tắt ở `docs/RESULTS_SUMMARY.md`. Nhiệm vụ của CodeX là **mở rộng thực nghiệm** (kịch bản, độ nhạy, độ bền) và viết **kết luận**. Không sửa các file phương pháp đã có, trừ khi ghi rõ lý do trong commit.

## 0. Bối cảnh bắt buộc phải hiểu trước

1. Dữ liệu cảm biến 1 Hz của bài báo (DEME) **không công khai**. Repo chỉ có metadata thật trong `supplement-v2.zip`: tên cáp, thời điểm UTC, thời lượng và danh mục tầng đất.
2. Vì vậy nhóm dựng **digital twin** `experiments/simtwin.py`. Twin dùng đúng 42 cáp Kaskasi và 11 cáp South Fork (tên, thời điểm, thời lượng thật), cùng danh mục L00–L04 thật. Các cơ chế được mã hóa theo kết luận định tính của paper. Twin được hiệu chỉnh để thứ tự kết quả của tái hiện khớp paper: mô hình có tri thức tốt hơn mô hình thô ở h = 60 s. **Giá trị tuyệt đối không so trực tiếp với 0,84 của paper.** Mọi kết luận viết dạng: "trên twin, X tốt hơn Y …".
3. Giao thức chuẩn: rolling temporal CV, học trên cáp 1..k−2, hiệu chỉnh ngưỡng (recall 0,8) trên cáp k−1, kiểm tra trên cáp k. Thông số: TRIM = 200, TRAIN_STRIDE = 5, cửa sổ đặc trưng nhân quả theo quy ước (−a, b).
4. Kiểm tra rò rỉ: `experiments/test_extensions.py` phải luôn pass. Mọi đặc trưng mới phải thêm test "đổi dữ liệu sau t không làm đổi đặc trưng tại ≤ t".

Lệnh nền (PowerShell, tại thư mục gốc repo):

```powershell
.venv/Scripts/python.exe -m unittest experiments/test_extensions.py -v
```

```powershell
.venv/Scripts/python.exe experiments/run_all.py --seeds 0 1 2 --horizons 60 120 180 --jobs 8
```

Một job (chiến dịch × seed × horizon) mất khoảng 10–25 phút trên CPU 16 luồng. Dùng `--jobs` bằng khoảng nửa số nhân.

## 1. Danh sách mở rộng thực nghiệm (ưu tiên từ trên xuống)

Mỗi mục ghi: mục tiêu, cách làm, đầu ra, và câu kết luận cần trả lời.

### X1. Độ nhạy của luật gán nhãn (đe dọa *construct validity* tác giả nêu ở mục IX)
- Thay `windows` trong `peak_definer` theo lưới: k ∈ {2,0; 2,5; 3,0}, cửa sổ tâm ∈ {300, 600, 1200}, cửa sổ đuôi ∈ {15, 30, 60}.
- Viết `experiments/x1_label_sensitivity.py`. Gọi `simtwin.generate_campaign`, gán lại nhãn bằng `peak_definer(df, windows=...)` rồi chạy `rolling_cv` cho A1 (paper) và `run_all.FINAL`.
- Đầu ra: bảng AUC/AP/FPR@recall theo từng cấu hình, và heatmap `results/ext/x1_heatmap.png`.
- Kết luận cần trả lời: thứ hạng A1 < FINAL có giữ nguyên trên mọi luật nhãn không? Tỷ lệ dương thay đổi bao nhiêu? Với luật nhãn nào thì H4 (phương sai tải) được xác nhận? Trên twin hiện tại H4 bị nhãn tương đối μ + kσ làm mờ (RESULTS_SUMMARY §7); chạy lại `rq2_verdicts.py --fast` cho từng luật nhãn.

### X2. Đường cong theo horizon và thời gian cảnh báo trước
- Horizon h ∈ {15, 30, 60, 90, 120, 180, 240, 300} s, chỉ chạy A0, A1, FINAL, seed 0–2.
- Đầu ra: hình AUC theo h (3 đường, dải ±sd), và hình FA/h theo h.
- Kết luận: horizon nào mô hình gốc mất khả năng dự báo (AUC < 0,6)? Mở rộng giữ AUC ≥ 0,7 tới bao nhiêu giây? Liên hệ với độ trễ hình học 15 m / v: 216 s ở 250 m/h.

### X3. Tăng số seed và kiểm định thống kê
- Chạy 10 seed (0–9) cho h = 60 và 120.
- Kiểm định Wilcoxon theo cặp (FINAL vs A1, FINAL vs A0) trên AUC và FPR@recall theo seed, bằng `scipy.stats.wilcoxon`. Kèm khoảng tin cậy bootstrap 95%.
- Đầu ra: `results/ext/x3_stats.csv`.

### X4. Ablation bỏ từng khối (leave-one-block-out)
- Từ FINAL, bỏ lần lượt: `multiscale`, `lookahead`, `precursor`, recency (`half_life=None`).
- Kết luận: khối nào đóng góp nhiều nhất ở mỗi horizon? Kỳ vọng: precursor quan trọng nhất khi h lớn.

### X5. Chuyển giao South Fork (RQ3) và trôi khái niệm
- Ba chế độ: (a) zero-shot, chỉ học Kaskasi rồi test toàn bộ South Fork; (b) rolling, như hiện tại; (c) few-shot, Kaskasi cộng m cáp South Fork đầu tiên (m = 1, 2, 3).
- Quét `half_life` ∈ {None, 3, 5, 10, 20} cáp.
- Kết luận: recency weighting có giúp khi đổi địa chất không? Cần bao nhiêu cáp mới để hồi phục AUC?

### X6. Bộ lọc cảnh báo (k-of-n) và đánh đổi vận hành
- Lưới k/n ∈ {(1,1), (3,5), (6,10), (10,20)} và refractory ∈ {0, 30, 60} s, dùng `evaluation.debounce`.
- Vẽ đường cong FA/h theo event recall. Chọn điểm làm việc có event recall ≥ 0,8 và FA/h nhỏ nhất.

### X7. Kiểm tra độ bền (stress test)
- Nhiễu cảm biến ×2, mất mẫu 1–5% (điền forward-fill), lệch đồng hồ ±5 s giữa nguồn, tốc độ trung bình giảm 30%. Riêng mục cuối kiểm tra ưu điểm của lag thích ứng theo tốc độ (E2b) so với cửa sổ thời gian cố định.
- Thêm tham số vào `simtwin.Campaign` hoặc biến đổi DataFrame sau khi sinh. Không sửa cơ chế gốc.

### X8. Mô hình tham chiếu không tiny (cận trên)
- `HistGradientBoostingClassifier` (sklearn) trên cùng đặc trưng FINAL. Báo AUC và kích thước mô hình (pickle bytes).
- Kết luận: khoảng cách giữa mô hình tuyến tính tiny và cận trên phi tuyến là bao nhiêu? So với footprint bao nhiêu kB?

## 2. Mở rộng thực nghiệm về thời gian chạy

| ID | Việc | Cách đo |
|---|---|---|
| R1 | Quét `TRAIN_STRIDE` ∈ {1, 2, 5, 10, 20} | Thời gian fit và AUC. Chứng minh thinning do tự tương quan không làm giảm AUC. |
| R2 | Song song hóa chuẩn bị đặc trưng theo cáp (`joblib`) | Thời gian `prepare_cable` cho 42 cáp với 1/4/8 worker. |
| R3 | Warm-start giữa các fold | `LogisticRegression(solver="saga", warm_start=True)` khởi tạo từ hệ số fold trước, so với fit lại từ đầu. Đo tổng thời gian rolling CV và chênh AUC. |
| R4 | Port MicroPython thật | Chạy `experiments/runtime.py::StreamingPaperFeatures` + `src/trencher/model/edge.py` trên MicroPython Unix port, hoặc board STM32/ESP32 nếu có. Đo µs/mẫu và `gc.mem_free()`. |
| R5 | Lượng tử hóa đầu vào int8 (ngoài hệ số) | Chênh AUC và bytes. |

## 3. Chạy trên Kaggle (nếu máy bạn yếu)

1. Nén repo thành zip, bỏ `.venv` và `data_synth`, rồi tạo Kaggle Dataset từ file zip.
2. Notebook CPU (4 nhân, 30 GB RAM). Ô đầu:
   ```
   !cp -r /kaggle/input/<dataset>/FundamentalsIS /kaggle/working/ && cd /kaggle/working/FundamentalsIS && pip install -e . -q
   ```
3. Chạy `!python experiments/run_all.py --seeds 0 --horizons 60 120 --jobs 3`. Mỗi lần chạy dưới khoảng 1,5 giờ. Phiên Kaggle giới hạn 12 giờ, nên chia seed ra nhiều phiên rồi ghép CSV.
4. Lưu `results/ext/*.csv` vào Output để tải về.

## 4. Gợi ý viết phần Kết luận (CodeX soạn, nhóm duyệt)

Cấu trúc 4 đoạn:
1. **Tóm tắt tái hiện.** Đã chạy lại toàn bộ pipeline của tác giả, gồm cả code gốc `Pipeline.loop_cables`, trên twin dựng từ metadata thật. Thứ tự kết quả khớp paper (informed > raw ở h ngắn). Có hạn chế: giá trị tuyệt đối không so trực tiếp với dữ liệu thật.
2. **Đóng góp phương pháp.** E2b (lag thích ứng theo tốc độ, miền khoảng cách), E2a/E3 (nhìn trước địa chất trên đường đi của ACG, ILR), E4 (meta-analysis thay cho đọc dấu hệ số), E5/E6. Dẫn số liệu từ `docs/RESULTS_SUMMARY.md`.
3. **Kết quả mở rộng thực nghiệm (X1–X8).** Mức độ bền vững của các cải tiến.
4. **Hạn chế và hướng tiếp.** Cần xác nhận trên dữ liệu DEME thật; thử thực địa có đối chứng; đo trên Cortex-M4 thật.

## 5. Quy ước

- Mọi script mới để ở `experiments/x*_*.py`, kết quả ở `results/ext/x*/`. Seed cố định, ghi `run_info.json`.
- Bảng và hình dùng trong báo cáo phải **chuyển nhãn sang tiếng Việt** (yêu cầu của thầy).
- Không đưa số liệu của twin vào báo cáo như số liệu thực địa. Ghi chú nguồn dưới mỗi bảng: "Nguồn: nhóm tự chạy trên digital twin".
