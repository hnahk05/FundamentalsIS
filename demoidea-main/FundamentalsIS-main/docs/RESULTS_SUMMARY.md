# Tổng hợp kết quả: tái hiện và mở rộng phương pháp

*Bài báo:* Scaramuzza & Tamburri, **Tiny Machine-Learning Operations within Cyber-Physical Systems: a Field Study**, arXiv:2606.20952v2 (24/10/2026). *Phần của:* sinh viên phụ trách tái hiện thực nghiệm và mở rộng phương pháp. *Ngày chạy:* 12/12/2026, CPU 16 luồng, Windows 11, Python 3.11.9, scikit-learn 1.9.1, pandas 3.1.1.

---

## 0. Kết luận ngắn (đọc 1 phút)

1. **Đã chạy được thực nghiệm chưa?** Trước phiên này, repo chỉ tái hiện được 1/20 phép kiểm: thời lượng cáp tính từ metadata. Lý do là dữ liệu cảm biến 1 Hz (4,4 GB) thuộc DEME và **không công khai**. Không có máy nào, kể cả Kaggle, chạy được trên dữ liệu không tồn tại.
2. **Cách giải quyết.** Nhóm dựng **digital twin** (`experiments/simtwin.py`) từ metadata thật: 42 cáp Kaskasi và 11 cáp South Fork, đúng tên, thời điểm UTC, thời lượng và danh mục tầng đất L00–L04. Các cơ chế vật lý lấy từ bài báo: lệch 15 m giữa dụng cụ trước và ACG, ảnh hưởng của hạ sâu, độ bất ổn tải, nhiễu do người vận hành bù tốc độ, và tương tác đá × L01 ở South Fork. Trên twin, nhóm chạy **toàn bộ pipeline**, gồm **chính code gốc** `Pipeline.loop_cables` của tác giả. Máy cá nhân 16 luồng là đủ: toàn bộ ablation mất 52,5 phút. **Không cần Kaggle**, nhưng có hướng dẫn Kaggle trong `docs/CODEX_GUIDE_EXPERIMENT_EXTENSIONS.md` §3.
3. **Tái hiện (A1) so với baseline thô (A0).** Thứ tự khớp bài báo ở tầm dự báo 60 s: AUC 0,684 so với 0,566; FPR ở recall 0,8 là 0,642 so với 0,750. Tuy nhiên, **ở 120–180 s, mô hình gốc mất khả năng dự báo** (AUC ≈ 0,54) và kém cả baseline thô. Đây là hạn chế phương pháp nhóm phát hiện được (L2 bên dưới).
4. **Mở rộng phương pháp của nhóm (A4) vượt bài báo ở mọi cấu hình**: 18/18 cặp (2 chiến dịch × 3 horizon × 3 seed).
   - Kaskasi, h = 60 s: **AUC 0,684 → 0,828 (+0,144)**, **FPR @recall 0,8: 0,642 → 0,322 (−50%)**, cảnh báo sai sau lọc k-of-n **11,1 → 4,1 lần/giờ (−63%)**, thời gian chuông bật 64% → 32%.
   - Kaskasi, h = 120/180 s: AUC **0,546 → 0,715** và **0,541 → 0,709**. Mô hình nhóm vẫn dự báo được tới 3 phút, mô hình gốc thì không.
   - South Fork (chuyển giao, RQ3), h = 60 s: **0,729 → 0,814**, FPR **0,592 → 0,355**.
   - Footprint: 1,1 kB (tham số và trạng thái, float32), vẫn rất nhỏ so với ngân sách 32 kB của bài báo.
5. **RQ2 (E4).** Meta-analysis thay cho đọc dấu hệ số: đúng 18/21 so với 17/21, **0 khẳng định sai** so với 1, và có thêm q-value, kích thước hiệu ứng, I². Phát hiện thêm: nhãn tương đối μ + kσ làm mờ hiệu ứng H4.
6. **Thời gian chạy.** Bộ đệm vòng O(1) trên thiết bị nhanh hơn **3,3×**, bộ nhớ trạng thái **−42%**, sai số 4×10⁻¹¹ so với pandas. Rolling CV nhanh hơn **6,2×** mà AUC không đổi. Phân tích hệ số RQ2 nhanh hơn **33×** với cùng kết luận. Lượng tử hóa int8 giảm **49%** byte hệ số, AUC chỉ giảm 0,0001.

> **Cảnh báo trung thực (phải nói khi thuyết trình):** mọi con số trên được đo trên digital twin, **không phải dữ liệu thực địa**. Twin được hiệu chỉnh để tái hiện thứ tự kết quả của bài báo, nhưng giá trị tuyệt đối (AUC 0,684 so với 0,84) không so trực tiếp được. Cải tiến của nhóm chứng minh **giá trị của phương pháp dưới các cơ chế vật lý bài báo mô tả**. Cần xác nhận lại trên dữ liệu DEME.

---

## 1. Hiện trạng code trước phiên này

| Hạng mục | Trạng thái | Bằng chứng |
|---|---|---|
| E01 thời lượng 42 cáp Kaskasi, 11 cáp South Fork từ metadata | Đã chạy, khớp 42/42 | `results/metadata/summary.json` |
| Kiểm thử thời gian, nhân quả (4 test) | Pass | `results/tests.log` |
| Suy luận edge trên desktop | Khớp sklearn tới 2,2×10⁻¹⁶ | `results/edge-desktop.json` |
| E02–E20 (nhãn, hệ số, AUC, FPR, footprint, South Fork) | **BLOCKED**: không có dữ liệu cảm biến | `REPRODUCTION_SUMMARY.md` |

Phiên này mở khóa E03–E13 và E15–E19 **trên twin**. E14 (NPT −11%) và E20 (phân rã theo pha) vẫn cần nhật ký vận hành thật.

## 2. Dữ liệu dùng để tái hiện: digital twin

| Thuộc tính | Kaskasi II | South Fork |
|---|---|---|
| Số cáp (thật, từ Zenodo) | 42 | 11 |
| Số bản ghi 1 Hz sinh ra | 496.980 (≈ 3,29 giờ/cáp) | 398.220 (≈ 10,06 giờ/cáp) |
| Đặc trưng cảm biến | 15 cột theo schema `EXPORT <cáp>.csv` của tác giả: KP, Timestamp, độ sâu chôn, tải ACG, tốc độ, áp suất phun trước/sau, áp bơm LP (đối chứng), xác suất đá, tỷ phần L00–L04 | như Kaskasi |
| Tỷ lệ nhãn đỉnh (luật 3 cửa sổ của tác giả, giữ nguyên) | 3,67% (seed 0) | 3,67% (seed 0) |
| Tốc độ đào trung bình | 250 m/h | 120 m/h (đất cứng hơn) |
| Đá tảng | gần như không có, nên H7 không kiểm được (đúng như bài báo) | có, tác động qua tương tác với L01 |

Các cơ chế được mã hóa và căn cứ trong bài báo:
- Hạ sâu ACG làm tăng nguy cơ (H2 *Confirmed*).
- Chế độ tải bất ổn làm tăng nguy cơ (H4 *Confirmed*).
- Tác động của tốc độ có dấu ngẫu nhiên theo cáp, cộng với kế hoạch BAS giảm tốc ở đất cứng (H3 *Not supported*).
- Điện trở tầng đất dị biệt theo cáp (H5 *Inconsistent*).
- Thấu kính cứng được dụng cụ phía trước "chạm" trước ACG 15 m (mục V-B).
- Đá × L01 (mục VII-D).

Trôi khái niệm: tải nền tăng dần theo chỉ số cáp. Mọi thứ cố định seed (0, 1, 2).

## 3. Giao thức thực nghiệm (giống và khác tác giả)

| Yếu tố | Tác giả | Nhóm |
|---|---|---|
| Nhãn | 3 cửa sổ: 600 s tâm 2,5σ; 1.200 s tâm 2,5σ; 30 s đuôi 3σ | **Giống**: dùng nguyên `peak_definer` |
| Bỏ đầu/cuối cáp | 200 quan sát | **Giống** |
| Đặc trưng mô hình cuối | `config.yaml`: diff độ sâu, mean đá (−60,60), mean L01 (−60,60), var tải (−100,30), tương tác bậc 2 | **Giống** (A1) |
| Mô hình | Logistic L1, liblinear, C = 1 | **Giống** (A1). Mở rộng dùng chuẩn hóa từ cáp quá khứ, C = 0,1 |
| Đánh giá | "rolling temporal CV", học trên cáp đã thấy, test cáp kế | **Giống**, cụ thể hóa: học 1..k−2, hiệu chỉnh ngưỡng (recall 0,8) trên k−1, test k |
| Đích dự báo | "đỉnh tới 3 phút trước", không nêu rõ | Is_Peak(t + h), h ∈ {60, 120, 180} s |
| Baseline thô | "raw features", không liệt kê | 12 tín hiệu tức thời tại t, chuẩn hóa, tương tác bậc 2 |
| FPR ở recall khớp | "≈ 50% lower at matched recall" | FPR tại recall 0,8 trên đường ROC test, và FPR vận hành với ngưỡng hiệu chỉnh |
| Thêm (khác tác giả) | — | Chỉ số theo sự kiện: FA/giờ, recall sự kiện, duty cycle, lọc k-of-n 6/10; 3 seed; thinning ×5 khi học |

## 4. Kết quả tái hiện (Bảng IV) — A0 so với A1

| Chiến dịch, h | AUC A0 (thô) | AUC A1 (bài báo) | FPR@R0,8 A0 | FPR@R0,8 A1 | Footprint A1 |
|---|---|---|---|---|---|
| Kaskasi, 60 s | 0,566 ± 0,007 | **0,684 ± 0,012** | 0,750 | **0,642** | 840 B |
| Kaskasi, 120 s | **0,618** | 0,546 | **0,647** | 0,743 | 840 B |
| Kaskasi, 180 s | **0,651** | 0,541 | **0,610** | 0,748 | 834 B |
| South Fork, 60 s | 0,584 | **0,729** | 0,711 | **0,592** | 862 B |
| South Fork, 120 s | **0,604** | 0,542 | **0,663** | 0,757 | 850 B |
| South Fork, 180 s | **0,611** | 0,538 | **0,650** | 0,736 | 850 B |

*Nguồn: nhóm tự chạy trên digital twin, 3 seed. File `results/ext/table_iv_ablation_summary.csv`.*

**Đối chiếu với tác giả:**
- "Mô hình có tri thức tốt hơn mô hình thô": **tái hiện được ở h = 60 s**.
- "FPR giảm ≈ 50%": **chỉ giảm 14%** (0,750 → 0,642).
- "Báo trước tới 3 phút": **không tái hiện được** với các mã hóa của tác giả.
- "Footprint 32 kB": phần tham số và trạng thái chỉ 0,84 kB. Con số 32 kB của tác giả gồm cả runtime, nên **khớp về bậc độ lớn**.

**Phát hiện về code gốc khi tái hiện:**
1. `Pipeline.aggregate_current_cable` đặt tên cột theo `<biến>_<phép>`. Hai cửa sổ của **cùng một biến** (tốc độ trực tiếp (−3,3) và trễ (−60,24) trong Bảng III) **ghi đè lên nhau**. Nhóm phải tạo cột bí danh để chạy Bảng III.
2. Tham số `penalty="l1"` đã bị scikit-learn 1.8 đánh dấu lỗi thời và **sẽ bị gỡ ở bản 1.10**. Nhóm đã kiểm tra: bản 1.9 vẫn áp dụng L1 đúng (1/20 hệ số khác 0).
3. CLI gốc không xuất AUC ngoài mẫu. Bản sửa shift âm gây rò rỉ dữ liệu tương lai đã có trong phiên trước.

## 5. Hạn chế của phương pháp gốc và mở rộng tương ứng

| # | Hạn chế (nguồn) | Mở rộng của nhóm | File |
|---|---|---|---|
| L1 | Đích "tới 3 phút" không được định nghĩa; đánh giá theo từng giây đếm trùng các giây liền nhau (IX, *construct*) | **E1** Đích Is_Peak(t+h) rõ ràng; chỉ số theo sự kiện (recall sự kiện, FA/giờ, duty); lọc k-of-n | `evaluation.py` |
| L2 | Cửa sổ thời gian cố định, trong khi độ trễ vật lý = 15 m / v thay đổi theo tốc độ (X, tác giả nêu là việc tương lai) | **E2b** Đặc trưng **miền khoảng cách**: dị thường áp suất phun do dụng cụ trước ghi lại tại **chính vị trí ACG sẽ tới** sau h giây. Bộ đệm theo mét, chỉ dùng các mét đã đi qua nên nhân quả | `features.py::extension_features('precursor')` |
| L2' | Đặc trưng gốc có "trí nhớ" ngắn: diff 1 giây; var kết thúc ở t−70 | **E2c** Đa thang đo: tăng độ sâu trong 30 và 120 s, z-score tải theo 600 s, var 30 s, độ dốc 30 s | `'multiscale'` |
| L3 | Tỷ phần tầng đất cộng bằng 1, gây **đồng tuyến**, dấu hệ số bất ổn (IX, *internal*) | **E3** Biến đổi **ILR** (Egozcue 2003) | `features.ilr` |
| L3' | Đặc trưng địa chất lấy tại vị trí hiện tại, trong khi khảo sát BAS **đã biết trước** địa chất phía trước | **E2a** Thành phần đất và xác suất đá **trên quãng ACG sắp cày** [x−15, x−15+v·h] | `'lookahead'` |
| L4 | Kết luận RQ2 dựa trên "dấu ổn định", **không có kiểm định**, không có kích thước hiệu ứng (IX, *conclusion*) | **E4** Meta-analysis hiệu ứng ngẫu nhiên DerSimonian–Laird trên hệ số chuẩn hóa từng cáp, SE bằng bootstrap khối (chuỗi tự tương quan), BH-FDR, I²; thêm 2 biến nhiễu đối chứng | `rq2_verdicts.py` |
| L5 | Trôi khái niệm giữa các cáp (IX) | **E5** Trọng số mẫu giảm theo tuổi cáp (half-life 10 cáp) | `ModelSpec.half_life` |
| L6 | Hiệu ứng tuyến tính có thể không đủ (X) | **E6** GAM-lite: cơ sở spline bậc 2, 5 nút, L1 | `ModelSpec.spline` |

## 6. Kết quả mở rộng phương pháp (ablation cộng dồn)

**Kaskasi II, h = 60 s** (trung bình ± sd, 3 seed):

| Mô hình | AUC | AP | FPR@R0,8 | FPR vận hành (recall ≈ 0,77) | FA/giờ (k-of-n) | Duty chuông | Footprint |
|---|---|---|---|---|---|---|---|
| A0 Thô | 0,566 ± 0,007 | 0,054 | 0,750 | 0,695 | 5,1 | 69% | 1.368 B |
| A1 Bài báo (tái hiện) | 0,684 ± 0,012 | 0,184 | 0,642 | 0,630 | 11,1 | 64% | 840 B |
| A2 + E2c đa thang đo | 0,720 ± 0,004 | 0,314 | 0,610 | 0,585 | 9,3 | 58% | 972 B |
| A3 + E2a/E3 địa chất phía trước (ILR) | 0,722 ± 0,003 | 0,315 | 0,607 | 0,582 | 8,6 | 58% | 1.052 B |
| **A4 + E2b tín hiệu báo trước, lag theo tốc độ** | **0,828 ± 0,007** | **0,341** | **0,322** | **0,308** | **4,1** | **32%** | 1.126 B |
| A5 + E5 trọng số gần đây | 0,826 ± 0,008 | 0,340 | 0,329 | 0,307 | 4,0 | 32% | 1.120 B |
| A6 + E6 spline | 0,825 ± 0,005 | 0,341 | 0,329 | 0,313 | 4,3 | 32% | 2.266 B |

**AUC theo horizon** (A0 / A1 / **A4**):

| | 60 s | 120 s | 180 s |
|---|---|---|---|
| Kaskasi | 0,566 / 0,684 / **0,828** | 0,618 / 0,546 / **0,715** | 0,651 / 0,541 / **0,709** |
| South Fork (chuyển giao) | 0,584 / 0,729 / **0,814** | 0,604 / 0,542 / **0,682** | 0,611 / 0,538 / **0,673** |

Chênh AUC A4 − A1 theo từng seed: Kaskasi +0,13…+0,18; South Fork +0,05…+0,17. **Dương ở cả 18/18 cặp.** Kiểm định dấu một phía: p = 2⁻¹⁸ ≈ 4×10⁻⁶.

**Diễn giải (dùng khi trình bày):**
- **E2b là đóng góp chính.** Nó khai thác đúng hình học của máy: dụng cụ phía trước "dò" đất trước ACG 15 m. Ở 250 m/h, khoảng này là 216 s, nên báo trước được 1–3 phút. Mô hình gốc chỉ nhìn lại quá khứ của ACG nên mất tín hiệu khi h > 60 s.
- **E2c, E2a/E3** cải thiện vừa phải: AUC +0,036, AP +0,13. ILR giúp hệ số địa chất ổn định, xem §7.
- **E5 và E6 không cải thiện** trên twin. Đây là **kết quả âm, cần báo cáo trung thực**: trôi trên twin nhỏ, và quan hệ gần tuyến tính sau khi mã hóa đúng. E6 còn tăng footprint gấp đôi. Vì vậy nhóm **chọn A4 làm mô hình đề xuất**.
- **Đánh đổi:** A4 có recall sự kiện thấp hơn (0,66 so với 0,90 sau k-of-n). Nguyên nhân là A1 "bật chuông" 64% thời gian nên gần như mọi sự kiện đều trúng. Ở cùng recall theo từng giây (≈ 0,77–0,79), A4 báo sai ít hơn một nửa.

## 7. RQ2: kiểm định giả thuyết chuyên gia (E4)

**Thiết lập.** Đặc trưng Bảng III (diff độ sâu; var tải (−100,30); avgdiff tốc độ (−3,3) và (−60,24); mean L00–L04 (−60,60)). Nhóm thêm 3 biến **đối chứng** không có quan hệ nhân quả: áp bơm LP, nhiễu nhanh, nhiễu chậm. Đích Is_Peak(t), đúng như code gốc. Twin biết trước sự thật, nên chấm được kết luận nào đúng.

- **Cách đọc của tác giả (đã hình thức hóa):** *Confirmed* nếu hệ số tích lũy cuối cùng đúng dấu kỳ vọng **và** ≥ 70% hệ số từng cáp (khác 0) cùng dấu.
- **E4 (của nhóm):** hệ số chuẩn hóa từng cáp, SE bằng bootstrap khối 300 s, gộp bằng hiệu ứng ngẫu nhiên DerSimonian–Laird, BH-FDR trên 12 giả thuyết. *Confirmed* nếu q < 0,05, đúng dấu và ≥ 2/3 số cáp cùng dấu. Ngoài ra báo I² (dị biệt giữa các cáp).

| Giả thuyết | Sự thật trên twin | Tác giả (seed 0/1/2) | E4 (seed 0/1/2) | E4: μ chuẩn hóa, q (seed 0) |
|---|---|---|---|---|
| H2 Δ độ sâu (diff) | Có | ✓ ✓ ✓ | ✓ ✓ ✓ | μ = −0,38, q = 2×10⁻²⁶, 90% cáp cùng dấu |
| H4 phương sai tải (−100,30) | Có (ở mức sự kiện) | ✗ ✗ ✗ | ✗ ✗ ✗ | μ = −0,04, q = 0,71 |
| H3 tốc độ trực tiếp (−3,3) | Không | ✗ ✗ **✓ (sai)** | ✗ ✗ ✗ | I² = 0,50 ⇒ "Inconsistent" |
| H3 tốc độ trễ (−60,24) | Không | ✗ ✗ ✗ | ✗ ✗ ✗ | q = 0,59 |
| Đối chứng: áp bơm LP | Không | ✗ ✗ ✗ | ✗ ✗ ✗ | q = 0,59 |
| Đối chứng: nhiễu nhanh / chậm | Không | ✗ ✗ ✗ / ✗ ✗ ✗ | ✗ ✗ ✗ / ✗ ✗ ✗ | q ≥ 0,78 |

**Tổng hợp trên 21 lần đánh giá có sự thật rõ (7 giả thuyết × 3 seed):**

| Cách đọc | Đúng | Khẳng định sai (FP) | Bỏ sót (FN) | Có p/q-value, kích thước hiệu ứng, I² |
|---|---|---|---|---|
| Tác giả: dấu ổn định | 17/21 | **1** (H3 tốc độ, seed 2: 76% cáp cùng dấu do ngẫu nhiên) | 3 (H4) | Không |
| **E4 meta-analysis** | **18/21** | **0** | 3 (H4) | **Có** |

**Diễn giải:**
1. E4 **loại được khẳng định sai** mà cách đọc dấu gặp phải. Với 42 cáp, 76% cùng dấu vẫn có thể xảy ra do ngẫu nhiên khi hiệu ứng thật bằng 0. Kiểm định có tính tới dị biệt giữa các cáp (τ²) và tự tương quan (bootstrap khối) thì không bị đánh lừa.
2. **H4 không được xác nhận bởi cả hai cách.** Trên twin, chế độ bất ổn làm tần suất *sự kiện* tải tăng gần ×5 (0,0296 so với 0,0060 sự kiện/giây), nhưng nhãn tương đối μ + kσ **tự hấp thụ** phần lớn hiệu ứng: σ cục bộ tăng thì ngưỡng cũng tăng theo. Tỷ lệ nhãn đỉnh chỉ tăng ×1,6 (5,1% so với 3,3%). Đây là minh họa định lượng cho đe dọa *construct validity* tác giả nêu ở mục IX: **định nghĩa nhãn có thể làm mờ chính giả thuyết đang kiểm**. Nhóm ghi nhận đây là sai khác với kết luận Bảng III của tác giả.
3. Tầng đất: cả hai cách gần như đều "Not supported". Riêng E4 ở seed 2 xác nhận L01 (−) và L04 (+), phù hợp với điện trở trung bình L04 > L01 trong twin. Tỷ phần tầng tổng bằng 1 nên hệ số từng tầng phải đọc tương đối (xem E3).
4. **Hiệu năng.** Code gốc `Pipeline.loop_cables` mất **4.960 s/seed** (42 lần huấn luyện tích lũy trên dữ liệu chưa chuẩn hóa). Chế độ `--fast` dùng cùng bộ ước lượng nhưng chỉ fit cáp riêng lẻ và lần tích lũy cuối, mất **148 s (33×)**, cho **cùng kết luận** ở seed 0 (hệ số độ sâu −184,69 so với −184,77). Meta-analysis E4 mất thêm khoảng 25 s.

*Nguồn: `results/ext/rq2/seed0/` (code gốc) và `results/ext/rq2_fast/seed{0,1,2}/` (chế độ nhanh).*

## 8. Thời gian chạy (T1–T3)

| ID | Nội dung | Trước | Sau | Ghi chú |
|---|---|---|---|---|
| T1 | Tính đặc trưng trên thiết bị: tính lại cửa sổ O(w) so với bộ đệm vòng, tổng chạy O(1) | 28,7 µs/mẫu; trạng thái 1.616 B | **8,8 µs/mẫu (3,3×); 932 B (−42%)** | Sai số so với pandas 3,9×10⁻¹¹. Đo bằng CPython, trên MCU tỷ lệ còn lớn hơn khi cửa sổ dài |
| T2 | Rolling CV 40 fold: kiểu tác giả (tính lại đặc trưng mọi cáp mỗi fold, học trên mọi giây) so với cache đặc trưng + thinning ×5 | 253 s | **41 s (6,2×)** | AUC 0,5551 → 0,5537 (h = 120, A1). Tự tương quan 1 Hz nên thinning gần như không mất thông tin |
| T3 | Lượng tử hóa hệ số (mô hình A5) | float32: 142 B, AUC 0,7560 | **int8: 73 B (−49%), AUC 0,7559** | float16: 96 B, AUC 0,7560 |
| T4 | Phân tích hệ số RQ2: 42 lần fit tích lũy (code gốc) so với fit từng cáp + 1 lần tích lũy cuối | 4.960 s/seed | **148 s/seed (33×)** | Cùng kết luận, hệ số lệch < 0,05% |
| — | Solver liblinear tol 10⁻² thay cho 10⁻⁴ (mô hình mở rộng) | 12,4 s/fit | **1,9 s/fit (6,6×)** | AUC 0,6517 → 0,6481 (thử nghiệm phát triển) |

*T1–T3 đo khi các job khác chạy song song, nên giá trị tuyệt đối có nhiễu. Tỷ lệ là thông tin chính.*

## 9. Cách chạy lại

```powershell
.venv/Scripts/python.exe -m unittest experiments/test_extensions.py -v
```
```powershell
.venv/Scripts/python.exe experiments/run_all.py --seeds 0 1 2 --horizons 60 120 180 --jobs 8
```
```powershell
.venv/Scripts/python.exe experiments/rq2_verdicts.py --seeds 0 --n-boot 20
```
```powershell
.venv/Scripts/python.exe experiments/rq2_verdicts.py --seeds 0 1 2 --n-boot 20 --fast --out results/ext/rq2_fast
```
```powershell
.venv/Scripts/python.exe experiments/runtime.py
```
```powershell
.venv/Scripts/python.exe experiments/make_figures.py
```

Đầu ra nằm trong `results/ext/`: CSV kết quả, `figures/*.png` (nhãn tiếng Việt), log. Dữ liệu twin sinh lại được bằng seed và nằm ở `data_synth/` (không commit).

## 10. File giao nộp

| File | Nội dung |
|---|---|
| `experiments/simtwin.py` | Digital twin dựng từ metadata thật |
| `experiments/features.py` | Mã hóa của tác giả và các mở rộng E2a/b/c, E3 |
| `experiments/evaluation.py` | Rolling CV, mô hình, chỉ số theo dòng và theo sự kiện (E1, E5, E6) |
| `experiments/run_all.py` | Ablation A0–A6 |
| `experiments/rq2_verdicts.py` | Code gốc `Pipeline.loop_cables` + E4 meta-analysis |
| `experiments/runtime.py` | T1–T3 |
| `experiments/test_extensions.py` | 5 test chống rò rỉ và kiểm tra tính đúng |
| `docs/RELATED_WORK.md` | Bài trích dẫn và bài được trích dẫn |
| `docs/CODEX_GUIDE_EXPERIMENT_EXTENSIONS.md` | Việc cho bạn cùng nhóm (CodeX) |
| `docs/SLIDE_GUIDE.md` | Hướng dẫn 15 slide |
