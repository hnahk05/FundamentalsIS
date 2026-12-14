# Kiểm chứng đặc trưng và cảnh báo đỉnh tải trên Digital Twin

## Phạm vi và phương pháp

Nghiên cứu bổ sung cho Scaramuzza & Tamburri, *Tiny Machine-Learning Operations within Cyber-Physical Systems: a Field Study*, arXiv:2606.20952v2, mục III-E, VII, IX và X. Bảng IV của tác giả nêu AUC 0,84, giảm khoảng 50% cảnh báo sai tại cùng recall, báo trước tối đa 3 phút và giảm ước tính 11% thời gian không sản xuất qua phát lại. Dữ liệu 1 Hz của DEME không có trong kho. Không dùng các giá trị đó để tính phần trăm cải thiện của nghiên cứu này.

Toàn bộ số liệu dưới đây do nhóm chạy trên Digital Twin hiện có. Mã cáp và thời gian UTC lấy từ phụ lục. Tải, áp suất, địa chất theo vị trí và nhãn là mô phỏng. Thời lượng lấy theo chênh lệch UTC như `simtwin.read_intervals`, kể cả 8 hàng South Fork có thời lượng khai báo khác UTC. Giữ nguyên bộ sinh, luật nhãn và mô hình của nhóm. Câu hỏi đặt ra là lợi ích của đặc trưng có còn khi đối sánh mẫu, thành phần nào đóng góp và chất lượng xếp hạng có chuyển thành cảnh báo sớm hay không.

- R0 dùng giao thức cũ trên 42 cáp Kaskasi, seed 0, A0/A1/A4/A5 ở 60 và 120 s. Cả 8 lần khớp số dòng, sai lệch tuyệt đối AUC lớn nhất 0,00314, dưới dung sai kỹ thuật 0,005. Đây là tái lập kết quả mô phỏng của nhóm.
- X0 toàn chiến dịch dùng 42 cáp Kaskasi và 11 cáp South Fork, seed 0–2. South Fork kế thừa lịch sử Kaskasi và được cập nhật theo thời gian. Đánh giá 40 và 10 lượt tương ứng.
- X3 dùng 5 cáp đầu theo UTC của **mỗi chiến dịch riêng biệt**, seed 0–9, 60 và 120 s. X4, X6 và so sánh ba giao thức X0 dùng cùng thiết kế với seed 0–2. Chọn tập đầu để khảo sát giai đoạn ít lịch sử với chi phí phù hợp. Cáp thứ 3 đến 5 lần lượt là tập kiểm tra. Cáp ngay trước dùng hiệu chỉnh và các cáp còn lại trong quá khứ dùng học. Không suy rộng độ bất định của tập này cho toàn chiến dịch.
- Tại giây t, dự báo nhãn đúng giây t+h. Cửa sổ có tâm chỉ dùng khi tạo nhãn ngoại tuyến. Giữ các chỉ số từ 599 đến N−201 để mọi mô hình có cùng lịch sử 600 mẫu. Kiểm tra chỉ số hợp lệ, lấy mỗi mẫu thứ 5 khi học, giữ toàn bộ mẫu hiệu chỉnh và kiểm tra. Các đặc trưng chuẩn hóa dùng thống kê quá khứ. Ngưỡng lấy ở recall 0,8 trên cáp hiệu chỉnh trừ khi ghi khác.
- AUC và AP tính trên điểm quyết định gộp các lượt trong từng seed. Do thang điểm giữa các lượt có thể khác nhau, đây là chỉ số gộp, cáp dài có trọng lượng lớn. FPR tại recall 0,8 nội suy từ ROC kiểm tra là chỉ số so sánh hồi cứu. X6 dùng ngưỡng đã chốt từ quá khứ.

![Đối chiếu kiểm định, ablation và cảnh báo](../results/ext/x_control/comparison.png)

## X0 — Tính hợp lệ

Trên 5 cáp đầu, kiểm tra các tiền tố 601, 2.001 và nửa chiều dài cáp cho A4, đồng thời thay đổi vị trí tương lai +7 m và áp suất trước +30. So sánh với tính trên toàn chuỗi, với bản đồ khảo sát cố định. Toàn bộ điểm kiểm tra đạt dung sai tuyệt đối 1e−8 và tương đối 1e−7. Cũng kiểm tra nhịp 1 Hz và thứ tự thời gian. Chưa loại trừ mọi tình huống đảo chiều hoặc mất mẫu ngoài mô phỏng.

| h (s) | A1 gốc | Chỉ khớp kiểm tra | Khớp cả ba tập |
|---:|---:|---:|---:|
|60|0,6183|0,6186|0,6129|
|120|0,5156|0,5168|0,5161|
|180|0,5209|0,5227|0,5280|

Nguồn: nhóm tự chạy trên Digital Twin, X0.csv. Trung bình đều hai chiến dịch và ba seed. Số mẫu kiểm tra trung bình giảm từ 92.970 xuống 91.773. A4 đã có cửa sổ dài nhất, nên giữ sẵn đúng các chỉ số chung. Sai khác chọn mẫu có thật nhưng nhỏ so với chênh lệch giữa các mô hình trong thiết kế này.

## Đối sánh trên toàn chiến dịch

| Chiến dịch | h (s) | Lượt | AUC A1 | AUC A4 | Chênh lệch |
|---|---:|---:|---:|---:|---:|
|kaskasi|60|40|0,6832|0,8275|0,1443|
|kaskasi|120|40|0,5447|0,7147|0,1700|
|kaskasi|180|40|0,5428|0,7085|0,1658|
|southfork|60|10|0,7302|0,8140|0,0837|
|southfork|120|10|0,5465|0,6816|0,1351|
|southfork|180|10|0,5331|0,6733|0,1402|

Nguồn: nhóm tự chạy trên Digital Twin, X0_full.csv. Đã chạy lại cả hai mô hình và kiểm tra bằng nhau từng bộ (cáp, giây, nhãn). A4 giữ lợi thế trên cả sáu trung bình sau khi khớp mẫu. Chênh lệch gồm cả đặc trưng lẫn cấu hình huấn luyện. X4 bên dưới cô lập các khối đặc trưng trong một thiết kế riêng.

## X3 — Kiểm định theo seed trên 5 cáp đầu

| Chiến dịch | h (s) | AUC A0 | AUC A1 | AUC A4 | Δ A4−A1 [KTC 95%] | AP A1 → A4 |
|---|---:|---:|---:|---:|---:|---:|
|Kaskasi|60|0,5174|0,5596|0,8151|0,2555 [0,2367, 0,2771]|0,0588 → 0,3237|
|Kaskasi|120|0,5700|0,5414|0,6921|0,1507 [0,1275, 0,1721]|0,0430 → 0,0841|
|South Fork|60|0,5178|0,6722|0,8019|0,1297 [0,1095, 0,1492]|0,1712 → 0,3450|
|South Fork|120|0,5303|0,5181|0,6656|0,1475 [0,1292, 0,1662]|0,0372 → 0,0799|

Nguồn: nhóm tự chạy trên Digital Twin, X3.csv và X3_means.csv. AP phản ánh khả năng tìm lớp đỉnh hiếm. AP còn thấp tại 120 s dù AUC tăng. A4 vượt A1 về AUC ở 10/10 seed trong từng hàng. Wilcoxon ghép cặp chính xác hai phía cho từng hàng có p = 0,001953 và p Holm = 0,046875 sau hiệu chỉnh 24 phép so sánh (2 đối chứng × 3 chỉ số × 2 chiến dịch × 2 horizon). KTC percentile của trung bình chênh lệch từ 20.000 lần bootstrap ghép cặp theo seed, chưa hiệu chỉnh đồng thời. Cùng metadata và cơ chế sinh nên kết quả phản ánh bất định mô phỏng có điều kiện. Các seed 0–2 đã được dùng khi phát triển phương pháp, vì vậy đây là phân tích tiếp nối mang tính thăm dò.

## X4 — Đóng góp của từng khối

Tám cấu hình B0–B7 giữ đặc trưng nền, chuẩn hóa, C=0,1, logistic L1 không tương tác đa thức. Bit 1 là đa thang, bit 2 là địa chất phía trước, bit 4 là áp suất dụng cụ trước. B7 trùng A4. B0 khác A1 ở cấu hình huấn luyện. Bảng ghi AUC trung bình hai chiến dịch, ba seed.

| Cấu hình | 60 s | 120 s |
|---|---:|---:|
|B0 nền|0,7084|0,5257|
|B1 đa thang|0,7262|0,6106|
|B2 địa chất|0,7089|0,5362|
|B3 đa thang + địa chất|0,7261|0,6127|
|B4 dụng cụ trước|0,7900|0,6549|
|B5 đa thang + dụng cụ trước|**0,8167**|**0,6899**|
|B6 địa chất + dụng cụ trước|0,7864|0,6434|
|B7 đầy đủ|0,8119|0,6810|

Nguồn: nhóm tự chạy trên Digital Twin, X4.csv. Bỏ tín hiệu trước làm AUC giảm mạnh nhất, 0,0857 và 0,0683. Bỏ đa thang làm giảm 0,0219 và 0,0261. Bỏ địa chất phía trước làm tăng nhẹ 0,0048 và 0,0089. Các hiệu ứng có điều kiện, không cộng trực tiếp. B5 là ứng viên kiểm chứng tiếp, chưa được xác nhận trên tập độc lập.

Kiểm tra riêng ILR giữ nguyên biến đá và tương tác đá × L01. Ở 120 s, AUC của ILR là 0,6810, bốn tỷ phần bỏ tầng cuối là 0,6874 và bỏ bốn tọa độ phía trước là 0,6903 (SOIL_MEANS.csv). FPR tại recall 0,8 tương ứng 0,5488, 0,5574 và 0,5600. Tiêu chí xếp hạng và FPR cho thứ tự khác nhau. Chưa đủ bằng chứng ILR cải thiện AUC hay làm hệ số ổn định hơn. Bộ sinh dùng cùng sức cản địa chất cho áp suất và nguy cơ đỉnh, nên lợi ích của tín hiệu trước có thể phụ thuộc mạnh vào giả định này.

## X6 — Cảnh báo trong vận hành

Từ điểm dự báo lưu theo cáp, khảo sát 8 bộ lọc × 3 mục tiêu recall mẫu (0,7/0,8/0,9) × 2 cách hiệu chỉnh × 3 mô hình × 2 chiến dịch × 2 horizon × 3 seed = 1.728 hàng. Chế độ fixed chọn ngưỡng từ điểm thô trên cáp hiệu chỉnh. Refit dùng điểm lớn thứ k trong n giây gần nhất của cáp hiệu chỉnh, tương đương ít nhất k lần vượt ngưỡng. Cả hai áp dụng ngưỡng lên cáp tiếp theo. Không chọn tham số trên tập kiểm tra để tuyên bố hiệu quả triển khai.

Các mẫu đỉnh cách nhau tối đa 30 giây thuộc cùng sự kiện, các mẫu báo động cách nhau tối đa 10 giây thuộc cùng đợt. Ghép theo thời gian, một đợt với tối đa một sự kiện, dùng thời điểm bắt đầu đợt sớm nhất còn khả dụng trong [t−h, t) với t là lúc khởi phát sự kiện. Đợt không ghép được tính là báo sai. Đây là chỉ số nghiêm ngặt về khởi phát cảnh báo. Hàm gốc chấp nhận bất kỳ giây đang báo nào trong [t−h−60, t], do đó không so trực tiếp hai loại recall. Tính cả sự kiện và cảnh báo ở biên đoạn quan sát có thể làm giảm recall và tăng FA/h. Khi h=60 s, tỷ lệ báo sớm ít nhất 120 s không có ý nghĩa theo định nghĩa này.

| Mô hình, bộ lọc | Báo trước (%) | Báo trước ≥30 s (%) | Báo sai/giờ | Thời gian bật (%) |
|---|---:|---:|---:|---:|
| A1, 6/10 |17,22|12,17|8,50|68,79|
| A4, 1/1 |20,72|14,60|10,94|42,11|
| A4, 6/10 |17,86|12,84|6,78|41,35|
| A4, 8/10 |20,22|15,00|7,20|38,32|
| A4, 15/20 |18,36|12,81|5,35|38,17|
| A5, 6/10 |18,18|13,17|6,76|41,37|

Nguồn: nhóm tự chạy trên Digital Twin, X6.csv. Trung bình đều 12 tổ hợp chiến dịch, seed và horizon, fixed tại 0,8. Trên A4, lọc 6/10 giảm khoảng 38% số đợt sai so với 1/1 nhưng mất 2,86 điểm phần trăm phát hiện. 8/10 đáng thử tiếp khi cần báo trước 30 giây. 15/20 ưu tiên giảm số đợt sai. Cần lưu ý số đợt phụ thuộc vào cách gộp, cảnh báo kéo dài có thể làm giảm số đợt mà vẫn gây phiền. Chưa có chi phí bỏ sót hoặc tiêu chuẩn chấp nhận từ người vận hành để chọn cấu hình tối ưu. A5 chỉ khác A4 về trọng số ở lượt có nhiều hơn một cáp huấn luyện, nên chưa đủ lịch sử để kết luận về trôi khái niệm.

## Tái chạy và kiểm tra

Từ thư mục FundamentalsIS-main, kích hoạt môi trường đã cài Trencher và chạy lệnh dưới đây trong bản sao dùng cho tái lập nếu muốn giữ nguyên các tệp kết quả mới.

```bash
source .venv/bin/activate
JOBS=4 bash experiments/x_run.sh
```

Lệnh tái tạo kết quả tại results/ext/x_control và ghi lại các tệp cùng tên trong thư mục này. Không ghi vào kết quả gốc. Các tệp NPZ là bộ nhớ đệm cục bộ, được tạo lại từ x_control.py. Phiên bản phần mềm và tham số nằm trong run_info.json. Kiểm tra chống rò rỉ nằm trong x_control.audit, kiểm tra bộ lọc và ghép sự kiện trong x_checks.py. Các tệp metrics, raw, soil, bridge, replay và alarm lưu chi tiết theo thiết kế. X3.csv chứa chênh lệch, độ lệch chuẩn, trung vị, số seed thắng, khoảng tin cậy và p. Bộ giải liblinear có thể gây chênh lệch nhỏ giữa các môi trường.
