# Dự báo đỉnh tải trên thiết bị đào rãnh

## Hai hướng mở rộng và kết quả chính

Phần thực nghiệm trước chủ yếu kiểm chứng các phương pháp mà thành viên trong nhóm đã phát triển. Đợt bổ sung đặt câu hỏi trực tiếp từ bài báo, đồng thời kiểm tra lại các phát hiện của nhóm trên ba seed mô phỏng mới. Hai hướng cùng dùng một bộ mô phỏng và không phải hai nguồn dữ liệu thực địa độc lập.

| Nguồn | Đã có | Phần đóng góp thực nghiệm |
|---|---|---|
| Bài báo, Bảng III và mục IX-A | Giả thuyết vật lý và định nghĩa đỉnh | X1 thay sáu luật nhãn, đo tỷ lệ hệ số đúng hướng và chất lượng dự báo |
| Bài báo, Bảng IV và mục VII | So sánh tín hiệu thô với tri thức chuyên gia, cảnh báo đến ba phút | X2 so A0 với A1 ở chín mốc, phân biệt dự báo từng giây và từng sự kiện |
| Bài báo, RQ3 | Áp dụng phương pháp tại South Fork | X5 tách chuyển nguyên mô hình, hiệu chỉnh ngưỡng và huấn luyện lại |
| Thành viên trước, E1–E6 | Digital Twin, đặc trưng đa thang, đất, tín hiệu trước, thống kê, trọng số và spline | R0, X0, X3, X4, X6 kiểm soát so sánh. X1, X2, X5 và X7 kiểm tra độ bền, B5 và chuyển giao |

Nguồn: bài báo [1], tài liệu nhóm [2] và thiết kế của hai đợt thực nghiệm.

## Kết luận để sử dụng trong bài luận

Mô hình có tri thức A1 xếp hạng tốt hơn tín hiệu thô A0 ở 30, 60 và 90 giây trên tập kiểm chứng mới. Ở 120–300 giây, A0 cao hơn. Đặc trưng đa thang và áp suất dụng cụ trước giúp A4 giữ lợi thế so với A1 trong cả chín mốc. Mô hình rút gọn B5 có AUC trung bình chỉ nhỉnh hơn A4 khoảng 0,0018. Chưa có căn cứ khẳng định B5 tốt hơn trên mọi cáp.

Ở 60 giây, A4 giảm số báo sai so với A1 từ 20,09 xuống 8,35 đợt/giờ nhưng cũng báo trước được ít sự kiện hơn. Chỉ số xếp hạng đơn lẻ chưa đủ để chọn hệ thống cảnh báo. Bộ lọc, chi phí bỏ sót và chất lượng tín hiệu cần được xét cùng nhau.

## Ranh giới bằng chứng

Chỉ thời đoạn cáp và danh mục tầng đất đến từ phụ lục công khai. Mọi kết quả ML trong báo cáo này dùng Digital Twin. Không thể xác nhận lợi ích năng suất, hiệu quả tại DEME hoặc ngân sách bộ nhớ thiết bị qua các phép thử này.

---

# Dữ liệu và cách đối chiếu

## Bài báo thực địa

Scaramuzza và Tamburri [1] nghiên cứu quy trình TinyMLOps có thể giải thích để dự báo đỉnh tải tại bộ dẫn cáp ACG. Tác giả phân tách khâu huấn luyện ngoại tuyến và suy luận trên thiết bị, dùng hồi quy logistic, tri thức chuyên gia, cửa sổ trễ và đánh giá theo thứ tự cáp.

Bảng IV công bố ROC-AUC 0,84, báo trước tối đa 3 phút, tỷ lệ cảnh báo sai thấp hơn khoảng 50% tại cùng recall và dung lượng 32 kB. Mức giảm 11% thời gian không sản xuất là ước tính từ phát lại. Tác giả không cung cấp toàn bộ chuỗi cảm biến, danh sách đầy đủ của baseline thô hay AUC riêng cho từng mốc. Vì vậy không lấy 0,84 trừ AUC mô phỏng.

## Kiểm tra độc lập từ phụ lục

Mã x_metadata.py đọc hai bảng thời đoạn trong supplement-v2.zip, kiểm tra cáp duy nhất, thời lượng dương và thứ tự không chồng lấn. Tệp peak_definer.py trong dự án trùng từng byte với tệp trong phụ lục. Mã SHA-256 được lưu ở archive.json.

| Chiến dịch | Cáp | Tổng theo UTC | Tổng khai báo | Số cáp lệch | Chênh lệch |
|---|---:|---:|---:|---:|---:|
| Kaskasi | 42 | 138 giờ 03 | 138 giờ 03 | 0 | 0 phút |
| South Fork | 11 | 110 giờ 37 | 105 giờ 33 | 8 | 304 phút |

Nguồn: phụ lục bài báo [1], public_cables.csv và public_totals.csv. Đây là số liệu thời gian thật.

Ở South Fork, lấy thời điểm kết thúc trừ bắt đầu cho tổng cao hơn 4,80% so với cột thời lượng. Chênh lệch lớn nhất là 70 phút. Không có bằng chứng xác định nguyên nhân. Giữ quy ước UTC của bộ sinh để đối chiếu với nhóm. Khi giả định số đợt cố định, dùng tổng UTC làm mẫu số sẽ cho tỷ suất mỗi giờ thấp hơn khoảng 4,58% so với dùng thời lượng khai báo. Đây là phép phân tích mẫu số, chưa phải mức sai lệch quan sát của mô hình.

## Phần kế thừa

Nhóm trước xây dựng simtwin.py trên metadata, mô phỏng tải, tốc độ, đất, áp suất và điều khiển ở 1 Hz. Nhóm đã chạy A0–A6, phân tích hệ số E4, tối ưu bộ đệm, huấn luyện và lượng tử hóa. Kết quả T1–T4 và RQ2 cũ nằm trong RESULTS_SUMMARY.md. Đợt này không đo lại vi điều khiển. Bộ sinh có cùng cơ chế sức cản địa chất trong tín hiệu trước và nguy cơ tải, nên có thể thuận lợi cho E2b.

---

# Giao thức và khả năng tái lập

## Mô hình so sánh

| Mã | Cấu hình và nguồn |
|---|---|
| A0 | Nhóm chọn 12 tín hiệu thô, chuẩn hóa, tương tác bậc hai, C = 1. |
| A1 | Đại diện công thức gốc. Sai phân cao độ, trung bình đá và L01, phương sai tải trễ, tương tác bậc hai, C = 1. |
| A2, A3 | Lần lượt thêm khối đa thang và địa chất phía trước có ILR, đồng thời A2 thay đổi cấu hình học so với A1. |
| A4 | Thêm tín hiệu áp suất dụng cụ trước theo khoảng cách dự kiến. Chuẩn hóa, C = 0,1, không tương tác đa thức. |
| A5, A6 | A5 thêm trọng số bán rã 10 cáp. A6 thêm spline. A5 là FINAL trong mã gốc của nhóm. |
| B5 | Biến thể X4 giữ đa thang và tín hiệu trước, bỏ khối địa chất phía trước. Vẫn có biến địa chất nền của A1. |

Nguồn: nhóm trước [2] và mã run_all.py, x_control.py, x_paper.py. Các mô hình dự báo dùng logistic L1.

## Hai đợt với hai đơn vị phân tích

Đợt 1 dùng seed 0–2, riêng X3 dùng 0–9. R0 và X0 toàn chiến dịch gộp điểm các cáp trong mỗi seed. X3, X4, X6 dùng năm cáp đầu của từng chiến dịch riêng, kiểm tra cáp 3–5. Mô hình học từ các cáp trước cáp hiệu chỉnh. Từ các tín hiệu đến giây t, dự báo nhãn tại t+h. X0 khớp chỉ số từ 599 đến N−201 cho A1 và A4.

Đợt 2 dùng seed mới 10–12. X1 dự báo, X2 và X7 kiểm tra cáp 6, 7, 8 của từng chiến dịch theo thời gian. Với cáp k, học cáp 1 đến k−2 và chọn ngưỡng trên k−1. Mỗi trung bình chung là trung bình đều 18 lượt (2 chiến dịch × 3 seed × 3 cáp). Tính AUC từng cáp trước khi lấy trung bình. Kết quả không so trực tiếp với AUC gộp đợt 1. Các mã cáp trùng với những mô phỏng trước. Điểm mới là các chuỗi ngẫu nhiên.

Cắt 1.200 giây mỗi đầu ở đợt 2 để tất cả luật nhãn và mốc dự báo đều có đủ cửa sổ. Chỉ lấy mỗi mẫu thứ năm khi học. Các phép chuẩn hóa của mô hình dự báo dùng dữ liệu học. Ngưỡng đặt tại recall mẫu 0,8 trên cáp hiệu chỉnh. X5 có giao thức chuyển giao riêng. X1 và X2 dùng chung L0 ở 60 và 120 giây, tổng 1.368 lượt dự báo, không đếm hai lần.

## Luồng dữ liệu và chống rò rỉ

Trong pipeline gốc, importer đọc OSIsoft PI hoặc PostgreSQL, cleaner chọn đoạn KP đơn điệu và constructor ghép khảo sát theo vị trí. Lượt mô phỏng đi từ simtwin.generate_campaign đến peak_definer, sau đó qua evaluation.build_X, Model.fit và Model.score. Pipeline.loop_cables phục vụ phân tích hệ số. Việc đánh giá ngoài mẫu thực hiện ở các vòng lặp thời gian riêng.

X0 so sánh đặc trưng trên tiền tố với toàn chuỗi. Đợt 2 còn thay đổi các tín hiệu và vị trí sau điểm cắt cho A0, A1, A4, B5 tại 15, 120, 300 giây. Các kiểm tra đã đạt ở những điểm thử. Chúng không bao quát mọi quỹ đạo hoặc mọi lỗi đo. Bản đồ địa chất được giả định sẵn có trước thi công.

---

# X1 · Độ nhạy của định nghĩa đỉnh

Bài báo mục IX-A nêu thiếu định nghĩa chuẩn và ngưỡng được chọn qua thử nghiệm. Giữ nguyên chuỗi tải, gọi lại peak_definer trên bản sao và tái huấn luyện. Nhãn là hợp của ba điều kiện tải vượt trung bình cục bộ cộng k lần độ lệch chuẩn. Hai cửa sổ dài có tâm, trừ L5. Cửa sổ ngắn nhìn lại 30 giây. Cột k ghi ngưỡng dài và ngắn.

| Luật | Cửa sổ dài (s) | k dài / ngắn | AUC A1, 60 s | AUC A4, 60 s | H2 âm | H4 dương |
|---|---|---|---:|---:|---:|---:|
| L0 gốc | 600 và 1.200 | 2,5 / 3 | 0,6954 | 0,8069 | 110/126 | 61/126 |
| L1 | 600 và 1.200 | 2 / 2,5 | 0,6419 | 0,7441 | 112/126 | 65/126 |
| L2 | 600 và 1.200 | 3 / 3,5 | 0,7365 | 0,8499 | 111/125 | 50/125 |
| L3 | 300 và 600 | 2,5 / 3 | 0,6245 | 0,7742 | 109/126 | 19/126 |
| L4 | 900 và 1.800 | 2,5 / 3 | 0,7077 | 0,8177 | 108/126 | 89/126 |
| L5 | 600 và 1.200, nhìn lại | 2,5 / 3 | 0,6736 | 0,7898 | 117/126 | 55/126 |

Nguồn: nhóm tự chạy trên Digital Twin, X1.csv và X1_signs.csv. AUC dùng hai chiến dịch. H2, H4 chỉ dùng Kaskasi.

![Độ nhạy của hệ số và tỷ lệ nhãn](../results/ext/x_paper/labels.png)

## Hai câu hỏi khác nhau

Để khảo sát Bảng III, x_signs.py khớp logistic chuẩn hóa từng cáp với nhãn tại t, dùng bốn biến gồm sai phân cao độ, phương sai tải trễ và hai biến tốc độ. Dùng 42 cáp × 3 seed. Loại duy nhất K08-K15, seed 12, L2 vì chỉ có một lớp. Đây là khảo sát dấu có điều kiện, không phải kiểm định nhân quả hoặc chạy lại toàn bộ meta-analysis E4.

Hệ số âm của sai phân cao độ (H2) phù hợp với rủi ro tăng khi đào sâu hơn ở 85,7–92,9% trường hợp. H4 dương thay đổi từ 15,1% đến 70,6%. Nhận định về phương sai nhạy với định nghĩa đỉnh. A4 vượt A1 về AUC trung bình ở cả 12 tổ hợp luật và horizon 60/120 s. Không chọn L2 chỉ vì AUC cao, vì thay nhãn cũng làm thay đổi bài toán.

---

# X2 · Dự báo trước từ 15 đến 300 giây

Ở mỗi mốc, giữ nguyên các thời điểm kiểm tra và dùng luật L0. AUC phản ánh khả năng xếp hạng mẫu. AP là độ chính xác trung bình theo đường precision–recall, hữu ích khi đỉnh hiếm. Cột A1 và A0 kiểm tra trực tiếp giá trị của tri thức chuyên gia. A4 và B5 kiểm tra phần mở rộng.

| Mốc (s) | AUC A0 | AUC A1 | AUC A4 | AUC B5 |
|---:|---:|---:|---:|---:|
| 15 | 0,7198 | 0,6577 | 0,8933 | 0,8942 |
| 30 | 0,6393 | 0,6782 | 0,8407 | 0,8427 |
| 60 | 0,5533 | 0,6954 | 0,8069 | 0,8086 |
| 90 | 0,5642 | 0,6334 | 0,7573 | 0,7595 |
| 120 | 0,6091 | 0,5326 | 0,7187 | 0,7202 |
| 150 | 0,6203 | 0,5286 | 0,7102 | 0,7130 |
| 180 | 0,6190 | 0,5330 | 0,6983 | 0,7002 |
| 240 | 0,6038 | 0,5319 | 0,6655 | 0,6676 |
| 300 | 0,5858 | 0,5335 | 0,6386 | 0,6397 |

Nguồn: nhóm tự chạy trên Digital Twin, X2.csv và paired_auc.csv. Số liệu làm tròn bốn chữ số.

![Đường AUC theo horizon và chênh lệch ghép cặp](../results/ext/x_paper/horizons.png)

Ở 60 s, FPR nội suy tại recall 0,8 giảm từ 0,7286 với A0 xuống 0,6180 với A1, tương đương giảm tương đối 15,2%. Ở 120 s, FPR tăng từ 0,6417 lên 0,7305. Kết quả không tái xác nhận mức giảm 50% của Bảng IV trên dữ liệu công nghiệp.

Ở 180 s, A4 có AP 0,0916 với tỷ lệ dương 0,0374. Sau lọc 6/10, A4 báo trước được 25,03% sự kiện, trong đó 8,53% tổng sự kiện được báo trước ít nhất 120 s. Mốc dự báo 180 s không đảm bảo mọi sự kiện có ba phút cảnh báo. Cửa sổ ghép rộng dần theo h nên không so riêng recall sự kiện để chọn horizon.

---

# R0, X0 và X3 · Độ tin cậy của kết quả

## Chạy lại và đối sánh mẫu

R0 tái lập 8 cấu hình Kaskasi của nhóm, seed 0, A0/A1/A4/A5 ở 60 và 120 giây. Tất cả khớp số dòng, sai lệch AUC tuyệt đối lớn nhất 0,00314, dưới dung sai kỹ thuật 0,005. Giao thức cũ có 433.820 mẫu A1 nhưng 417.860 mẫu A4 ở 60 s do A4 cần cửa sổ 600 giây. X0 kiểm tra chung cáp, chỉ số giây và nhãn sau khi khớp cả tập học, hiệu chỉnh và kiểm tra.

| Chiến dịch | Mốc (s) | Lượt/seed | A1 cũ | A1 khớp | A4 khớp | A4 − A1 khớp |
|---|---:|---:|---:|---:|---:|---:|
| Kaskasi | 60 | 40 | 0,6840 | 0,6832 | 0,8275 | +0,1443 |
| Kaskasi | 120 | 40 | 0,5459 | 0,5447 | 0,7147 | +0,1700 |
| Kaskasi | 180 | 40 | 0,5410 | 0,5428 | 0,7085 | +0,1658 |
| South Fork | 60 | 10 | 0,7294 | 0,7302 | 0,8140 | +0,0837 |
| South Fork | 120 | 10 | 0,5419 | 0,5465 | 0,6816 | +0,1351 |
| South Fork | 180 | 10 | 0,5378 | 0,5331 | 0,6733 | +0,1402 |

Nguồn: nhóm tự chạy trên Digital Twin, R0.csv và X0_full.csv. X0 dùng seed 0–2, toàn bộ 42 + 11 cáp làm lịch sử hoặc kiểm tra. South Fork nhận lịch sử Kaskasi và cập nhật dần. Cột cũ lấy từ kết quả nhóm trước.

## Kiểm định trên 10 seed, năm cáp đầu mỗi chiến dịch

| Chiến dịch | Mốc (s) | ΔAUC A4 − A1 | Khoảng tin cậy 95% | Số seed A4 thắng |
|---|---:|---:|---|---:|
| Kaskasi | 60 | 0,2555 | 0,2367 đến 0,2771 | 10/10 |
| Kaskasi | 120 | 0,1507 | 0,1275 đến 0,1721 | 10/10 |
| South Fork | 60 | 0,1297 | 0,1095 đến 0,1492 | 10/10 |
| South Fork | 120 | 0,1475 | 0,1292 đến 0,1662 | 10/10 |

Nguồn: nhóm tự chạy trên Digital Twin, X3.csv. Bootstrap ghép cặp 20.000 lần theo seed, khoảng percentile của trung bình, từng khoảng riêng.

Wilcoxon ghép cặp hai phía cho bốn hàng có p = 0,001953, p sau Holm = 0,046875 trên 24 phép so sánh. Kết quả gắn với bộ sinh và 5 cáp đầu. Các seed 0–2 đã tham gia phát triển nên đây là bằng chứng thăm dò. Không coi 10 seed là 10 chiến dịch công nghiệp độc lập.

---

# X4 và X6 · Đóng góp và cảnh báo

## Khi bỏ từng nhóm đặc trưng

X4 giữ cấu hình học như A4 và thay cả tám tổ hợp ba khối. B0 là nền đã đổi cấu hình học, B7 tương đương A4. AUC đầy đủ trừ AUC khi bỏ từng khối cho biết đóng góp có điều kiện. Các giá trị không cộng trực tiếp.

| Khối bị bỏ | Mô hình còn lại | ΔAUC 60 s | ΔAUC 120 s |
|---|---|---:|---:|
| Áp suất dụng cụ trước | B3 | +0,0857 | +0,0683 |
| Đa thang | B4 | +0,0219 | +0,0261 |
| Địa chất phía trước | B5 | −0,0048 | −0,0089 |

Nguồn: nhóm tự chạy trên Digital Twin, X4.csv, 5 cáp đầu và seed 0–2.

Khi chỉ thay cách biểu diễn thành phần đất ở 120 s, AUC là 0,6810 với ILR, 0,6874 với bốn tỷ phần, 0,6903 khi bỏ các tọa độ phía trước nhưng giữ biến đá và tương tác. ILR có FPR tại recall 0,8 thấp hơn hai biến thể. Chưa đủ cơ sở kết luận ILR cải thiện đồng thời các chỉ số.

Kiểm tra B5 trên seed 10–12, luật L0, chín mốc cho chênh lệch trung bình B5 − A4 là +0,001812. B5 thắng 95/162 cặp, có trường hợp thấp hơn 0,0411. Nhiều mốc cùng dùng một cáp nên không xem 162 cặp là độc lập. Chưa đo mức giảm bộ nhớ và độ trễ thực tế của B5.

## Bộ lọc k trên n giây

X6 đánh giá 1.728 hàng cấu hình từ 8 bộ lọc, 3 mục tiêu recall, 2 cách hiệu chỉnh, 3 mô hình, 2 chiến dịch, 2 mốc và 3 seed. Bảng dùng ngưỡng điểm thô hiệu chỉnh ở recall 0,8 trên cáp trước.

| A4 | Báo trước | Sớm ≥30 s | Đợt sai/giờ | Thời gian bật |
|---|---:|---:|---:|---:|
| Không lọc | 20,72% | 14,60% | 10,94 | 42,11% |
| 6/10 | 17,86% | 12,84% | 6,78 | 41,35% |
| 8/10 | 20,22% | 15,00% | 7,20 | 38,32% |
| 15/20 | 18,36% | 12,81% | 5,35 | 38,17% |

Nguồn: nhóm tự chạy trên Digital Twin, X6.csv, đợt 1. Kết quả tổng hợp đều theo 12 tổ hợp.

Gộp mẫu đỉnh cách nhau tối đa 30 s, mẫu báo tối đa 10 s. Ghép một lần bắt đầu cảnh báo với tối đa một sự kiện trong 1 đến h giây tiếp theo. Đợt không ghép được là báo sai. Quy tắc này nghiêm hơn phép đếm mọi giây đang bật của nhóm trước. Sự kiện ở biên có thể thiếu lịch sử. 8/10 và 15/20 là ứng viên có đánh đổi khác nhau, chưa được chọn bằng thử nghiệm ngoài mẫu độc lập.

---

# X5 và X7 · Chuyển giao và lỗi đo

## X5. South Fork, cáp thứ 3 đến 11

D1 học 41 cáp Kaskasi, hiệu chỉnh cáp thứ 42. D2 giữ nguyên mô hình, hiệu chỉnh bằng cáp South Fork gần nhất. D3 dùng cả 42 cáp Kaskasi và lịch sử South Fork trước cáp hiệu chỉnh. D4 chỉ dùng lịch sử South Fork. D2–D4 hiệu chỉnh trên cùng cáp k−1.

| Mô hình | Chế độ | AUC 60 s | AUC 120 s | Recall mẫu 60 s | Đợt sai/giờ 60 s |
|---|---|---:|---:|---:|---:|
| A1 | D1 | 0,7169 | 0,5340 | 77,91% | 13,64 |
| A1 | D3 | 0,7331 | 0,5495 | 79,86% | 22,81 |
| A4 | D1 | 0,7983 | 0,6581 | 51,95% | 2,66 |
| A4 | D2 | 0,7983 | 0,6581 | 80,33% | 6,12 |
| A4 | D3 | 0,8327 | 0,7091 | 80,65% | 8,95 |
| A4 | D4 | 0,8308 | 0,7035 | 79,64% | 8,66 |

Nguồn: nhóm tự chạy trên Digital Twin, X5.csv, 27 lượt mỗi ô. Recall theo giây trước lọc. Đợt sai sau lọc 6/10.

D2 chỉ thay ngưỡng nên AUC giữ nguyên, nhưng recall và số đợt sai tăng. D3 cải thiện xếp hạng so với D1 song chỉ nhỉnh hơn D4. Với D3, các chu kỳ bán rã 3, 5, 10 và 20 cáp không cho lợi thế AUC rõ rệt. Tại 120 s, thay đổi từ 0,7091 xuống 0,7026 với 3 cáp hoặc lên 0,7097 với 20 cáp.

![Chuyển giao và khả năng chịu lỗi](../results/ext/x_paper/transfer_faults.png)

## X7. Giữ nguyên mô hình và nhãn, chỉ làm suy giảm đầu vào kiểm tra

18 điều kiện bao gồm tín hiệu sạch, nhiễu Gaussian bằng 5/10/20% độ lệch chuẩn áp suất học, mất 1/5/10% mẫu, mất 5/15/30 s mỗi 300 s, trễ 5/10/20 s, sai lệch tốc độ ±5/10% hoặc áp suất kẹt ở số đo đầu. Điền bằng giá trị quá khứ. Đây là kịch bản giả định, không phải tỷ lệ lỗi đo tại DEME.

Trung bình hai mốc, AUC A4 giảm từ 0,7628 xuống 0,6585 khi kẹt áp suất. Riêng 120 s, báo sai tăng từ 7,22 lên 10,77 đợt/giờ. B5 cũng giảm từ 0,7644 xuống 0,6616. Cả hai phụ thuộc tín hiệu trước. Mất ngẫu nhiên 10% mẫu gây biến đổi nhỏ trong mô phỏng tự tương quan này.

---

# Thảo luận và hướng tái chạy

## Đóng góp có thể bảo vệ

Thứ nhất, khoảng dự báo và cách định nghĩa sự kiện có thể làm thay đổi kết luận khi kiểm chứng tri thức chuyên gia. Trên mô phỏng, hiệu ứng đào sâu bền hơn phương sai tải. Hiệu quả A1 so với A0 phụ thuộc mốc dự báo và không thể suy rộng từ một AUC duy nhất.

Thứ hai, tín hiệu dụng cụ trước có đóng góp lớn nhất trong ablation, đồng thời là điểm phụ thuộc của A4 và B5. Chênh lệch nhỏ giữa hai cấu hình trên seed mới cho thấy cần đo chi phí tính toán trước khi chọn mô hình rút gọn. Không nên xem những kết quả trên cùng bộ sinh là xác nhận độc lập cơ chế vật lý.

Thứ ba, chuyển mô hình và chuyển phương pháp là hai tình huống khác nhau. Hiệu chỉnh ngưỡng bằng dữ liệu địa phương có thể tăng recall mà không thay đổi AUC. Cần đánh giá báo sai, bỏ sót, thời gian phản ứng, tình trạng cảm biến và chi phí vận hành trên dữ liệu thật trước khi kiến nghị triển khai.

## Mã nguồn và tệp đối chiếu

| Nội dung | Tệp trong experiments/ | Đầu ra |
|---|---|---|
| Đợt 1 | x_run.sh, x_replay.py, x_control.py, x_full.py, x_soil.py, x_alarm.py, x_summary.py | results/ext/x_control/ |
| Phụ lục công khai | x_metadata.py | public_cables.csv, public_totals.csv |
| X1, X2 và dấu hệ số | x_paper.py, x_signs.py | X1.csv, X1_signs.csv, X2.csv |
| X5, X7 | x_transfer.py, x_stress.py | X5.csv, X7.csv |
| Kiểm tra, tổng hợp | x_checks.py, x_verify.py, x_tables.py, x_visuals.py | Study.xlsx, run_info.json, hình PNG |

Các tệp mới từ đợt 2 nằm trong results/ext/x_paper/. Bản nguồn kèm hướng dẫn tại HUONG_DAN.md. Python 3.12.14, NumPy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0. Đã kiểm tra 15 ca phần mềm. Thư viện cảnh báo tham số penalty trong một đường mã cũ. Các lượt dự báo mới dùng l1_ratio=1 và không ghi nhận cảnh báo không hội tụ.

## Tài liệu đối chiếu

[1] F. Scaramuzza và D. A. Tamburri. Tiny Machine-Learning Operations within Cyber-Physical Systems: a Field Study. arXiv:2606.20952v2, 24/10/2026. Mục III-E, VI, VII, IX–XI và Bảng III–IV. Phụ lục Zenodo, DOI 10.5281/zenodo.23614280, dùng bản supplement-v2.zip trong dự án.

[2] Kho justacat138/demoidea, nền 15e3743. Xem docs/RESULTS_SUMMARY.md, REPRODUCTION_SUMMARY.md, docs/CODEX_GUIDE_EXPERIMENT_EXTENSIONS.md và docs/CONTROLLED_EXPERIMENTS.md để phân biệt phần kế thừa và đợt kiểm chứng đầu tiên.
