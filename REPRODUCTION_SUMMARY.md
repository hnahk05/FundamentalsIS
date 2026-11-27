# Tái hiện nghiên cứu TinyMLOps trên thiết bị đào rãnh dưới biển

## 1. Tiến độ và kế hoạch

**1/20 phép kiểm chứng đã hoàn thành (5%).** Phần khả thi với dữ liệu công khai là 1/1. Phần đánh giá dự báo trên dữ liệu vận hành là 0. Mẫu số 20 là quy ước kiểm kê của dự án, gồm cả phân tích mô tả trong phụ lục. Tách hai mô hình và hai cách mã hóa tốc độ vì chúng cần đầu vào và kết quả riêng. Không cộng các hình minh họa, kiểm thử phần mềm hay giả thuyết tác giả không thể kiểm tra.

Nguồn chính là bản [arXiv v2](https://arxiv.org/abs/2606.20952v2), ngày 24/10/2026, và [gói Zenodo đúng phiên bản](https://doi.org/10.5281/zenodo.23614280). PDF có 12 trang, 4 bảng và 13 hình. [Bản lưu của gói](supplement-v2.zip) chứa mã, metadata và hình tĩnh. Bản ghi SHA-256 nằm trong [kết quả chạy](results/metadata/summary.json).

| ID | Công việc và vị trí | Trạng thái | Bằng chứng, kết quả đích hoặc điều kiện còn thiếu |
|---|---|---|---|
| E01 | Thời lượng Kaskasi, phụ lục mục V | [x] COMPLETED · FAITHFUL | [42 kết quả](results/metadata/kaskasi.csv), [hình tính lại](results/metadata/kaskasi-duration.png). Tính chênh UTC, sắp theo ngày, đối chiếu cả 42 thời lượng và hình nguồn. |
| E02 | Vệt tải theo thời gian, V-B, H.4 | [ ] BLOCKED | Cần tải ACG và thời điểm. Tác giả quan sát bước tăng đột ngột. |
| E03 | Nhãn đỉnh, VII-A, H.8 và hình phụ lục | [ ] BLOCKED | [Bộ tạo nhãn](src/trencher/model/peak_definer.py) cần chuỗi tải K25–K33 và từng cáp để đối chiếu. |
| E04 | Kaskasi, tăng độ sâu, VII-B, H.9 | [ ] BLOCKED | Cần cao độ ACG, nhãn. Kỳ vọng hệ số sai phân âm. |
| E05 | Kaskasi, biến động tải, H.10 | [ ] BLOCKED | Cần tải và nhãn. Phương sai cửa sổ (−100,30) có hệ số dương yếu hơn. |
| E06 | Kaskasi, tăng tốc trực tiếp, H.11 | [ ] BLOCKED | Cần tốc độ, nhãn. Trung bình sai phân (−3,3) không có dấu ổn định. |
| E07 | Kaskasi, tăng tốc trễ, B.III | [ ] BLOCKED | Cùng đầu vào E06, cửa sổ (−60,24). Hệ số tiến về 0. |
| E08 | Kaskasi, tầng đất L00–L04, B.III | [ ] BLOCKED | Cần ranh giới tầng theo vị trí và độ sâu dụng cụ. Trung bình (−60,60), dấu không nhất quán. |
| E09 | Mô hình có tri thức, VII-C, B.IV | [ ] BLOCKED | Cần các cáp có nhãn và dự báo ngoài mẫu. ROC-AUC gốc 0,84. |
| E10 | Mô hình dùng tín hiệu thô, B.IV | [ ] BLOCKED | Cần cùng mẫu, cùng fold và danh sách tín hiệu thô. Paper chỉ ghi AUC thấp hơn. |
| E11 | Cảnh báo sai ở cùng độ nhạy, B.IV | [ ] BLOCKED | Phụ thuộc E09–10, cần xác suất, ngưỡng và recall mục tiêu. Đích giảm tương đối khoảng 50%. |
| E12 | Cảnh báo trước, B.IV | [ ] BLOCKED | Cần timestamp cảnh báo, sự kiện và quy tắc ghép. Đích tối đa 3 phút. |
| E13 | Bộ nhớ, VI-A và B.IV | [ ] BLOCKED | Cần model đã huấn luyện, firmware và Cortex-M4, phạm vi đo bộ nhớ. Đích 32 kB cho cả hai. |
| E14 | Phát lại khuyến nghị, VII-C | [ ] BLOCKED | Cần lịch sử thao tác, thời gian dừng, luật khuyến nghị và mô hình phát lại. Đích giảm NPT 11%. |
| E15 | South Fork, kiểm lại độ sâu, VII-D, H.12 | [ ] BLOCKED | Cần dữ liệu cáp chiến dịch thứ hai, mã hóa giữ nguyên. Hiệu ứng độ sâu bền vững hơn. |
| E16 | South Fork, kiểm lại phương sai, VII-D | [ ] BLOCKED | Cần tải, nhãn. Hiệu ứng nhất quán hơn Kaskasi. |
| E17 | South Fork, đá tảng riêng lẻ, VII-D | [ ] BLOCKED | Cần xác suất gặp đá theo vị trí. Hiệu ứng riêng suy giảm. |
| E18 | South Fork, thẩm tra L02, VII-D | [ ] BLOCKED | Cần tỷ phần lớp đất và pha đào. Hệ số âm biểu kiến mất ý nghĩa khi xem lại cáp. |
| E19 | South Fork, đá × L01, H.13 | [ ] BLOCKED | Cần tỷ phần L01, đá, nhãn và hệ số tích tương tác. Dấu phù hợp khi hai yếu tố cùng cao. |
| E20 | Phân rã cáp theo pha, VII-D | [ ] BLOCKED | Cần vệt vận hành của cáp hiệu ứng mạnh. Đối chiếu độ phức tạp, năng suất và các khuyến nghị tốc độ. |

**Cách đọc trạng thái.** 19 mục BLOCKED chưa có kết quả độc lập nên chưa gán mức độ trung thực cho kết quả. 0 PARTIAL, 0 FAILED, 0 IMPLEMENTED và 0 NOT STARTED theo trạng thái chính của từng phép. Có mã cho một số bước trong mục BLOCKED. Một phép đúng phương pháp và tương đồng với nguồn ở mức thời lượng cáp. Phân tích metadata South Fork và các kiểm thử dưới đây là việc bổ sung.

| Ưu tiên / ID | Việc cần có trước | Ước tính code / máy / kiểm chứng còn lại |
|---|---|---|
| P0 · E02–08 | Export cảm biến UTC 1 Hz, bảng tầng, quy ước cao độ, định danh cáp | Chưa ước tính được từng mục, độ tin cậy LOW. Chưa biết chất lượng tag, số mẫu hợp lệ và kích thước sau join. |
| P1 · E09–12 | E03, đặc trưng, quy tắc nhãn tương lai, baseline, ngưỡng | Chưa có benchmark huấn luyện trên dữ liệu thật. Phải đo một cáp, rồi đo một fold tích lũy trước khi ngoại suy. |
| P1 · E15–20 | Cùng schema và lịch sử địa chất South Fork | Chưa rõ số pha cần đối chiếu thủ công và dữ liệu định vị đá. |
| P2 · E13 | Binary, board và cấu hình MicroPython | Chưa biết thời gian truy cập phần cứng, thiết lập phép đo và thời gian người vận hành. |
| P2 · E14 | Nhật ký và protocol replay | Chưa thể ước tính công sức tái dựng chính sách vận hành. |
| E01 · phần khả thi hiện tại | Hoàn thành | Code, máy và kiểm chứng còn lại đều bằng 0. Lần chạy metadata cho cả hai chiến dịch mất khoảng 0,29 giây sau khi nạp thư viện. |

Không thể cộng thành thời gian lịch đáng tin cho 19 mục. Số giây của metadata không đại diện cho huấn luyện trên 4,4 GB. Mốc tiếp theo phụ thuộc chủ sở hữu cấp bản xuất dữ liệu và mô tả protocol.

## 2. Tổng quan bài báo

CBT1100 là phương tiện điều khiển từ xa (remotely operated vehicle, ROV) do kíp trên tàu vận hành. Tia nước làm đất tơi để cáp chìm xuống. Bộ dẫn cáp phía sau (AFT Cable Guide, ACG) ép cáp đến độ sâu yêu cầu. Khi lực tăng quá mức, bộ dẫn có thể thu lại để bảo vệ cáp. Đoạn cáp chôn chưa đủ sâu có thể cần đào lại. Thời gian dừng hoặc làm lại góp vào thời gian không sản xuất (non-productive time, NPT).

Mục III–IV nêu ba câu hỏi. RQ1 hỏi cách xây dựng mô hình có thể giải thích và chạy tại thiết bị. RQ2 hỏi niềm tin nào của chuyên gia phù hợp dữ liệu và giúp quyết định vận hành. RQ3 hỏi phương pháp còn hữu ích khi chuyển từ nền cát Kaskasi sang South Fork có địa chất khác hay không. Đơn vị phân tích là lượt đào đầu tiên trên từng cáp. So sánh lịch sử vượt 56% năng suất dự báo BAS ở độ sâu 1,5 m là bối cảnh ở IV-D, không phải hiệu quả do ML tạo ra.

## 3. Kiến thức nền

Hệ thống vật lý–điện toán (cyber-physical system, CPS) liên kết thiết bị vật lý, cảm biến, tính toán và hành động. TinyML là suy luận máy học trên thiết bị nhỏ. MLOps quản lý luồng từ dữ liệu đến vận hành mô hình. TinyMLOps ở đây đưa khâu suy luận nhẹ xuống thiết bị, giữ công việc ghép dữ liệu và huấn luyện trên máy lớn. Người vận hành vẫn quyết định tốc độ hoặc chỉnh thiết bị.

Độ sâu chôn (Depth of Lowering, DoL) đo từ đáy biển tham chiếu tới đỉnh cáp. Khi ACG đi sâu hơn, **cao độ** ACG giảm. Vì vậy hệ số âm của thay đổi cao độ phù hợp với rủi ro tăng khi đào sâu. Trộn dấu của độ sâu và cao độ có thể đảo kết luận vật lý.

## 4. Kiến trúc và phương pháp

**Luồng hiện trường (III-D, IV-D, H.5).** Cảm biến → PLC trên ROV → bộ kết nối trên tàu → kho lịch sử trên tàu → đồng bộ bản sao văn phòng → Grafana và kỹ sư. Bảng điều khiển có thể trễ tới 15 phút. Trước thi công, nghiên cứu đánh giá khả năng chôn cáp (BAS) đưa ra tốc độ ban đầu. Tại thiết bị, tác giả dùng MicroPython tính xác suất để hỗ trợ quyết định trong khoảng ngắn hơn.

**Luồng phần mềm.** [Importer](src/trencher/data/importer.py) và [SQL](src/trencher/sql/kaskasi_cable_interval_importer.sql) lấy dữ liệu → [cleaner](src/trencher/data/cleaner.py) giữ đoạn vị trí dọc cáp (kilometre point, KP) đơn điệu → [constructor](src/trencher/data/constructor.py) ghép đất và nhãn → [pipeline](src/trencher/model/pipeline.py) tổng hợp đặc trưng, khớp mô hình và xuất hệ số. Mã Python này phục vụ phân tích ngoại tuyến.

Bốn chuyên gia cung cấp bảy giả thuyết (Bảng I). Mỗi giả thuyết được dịch thành cột, phép toán, cửa sổ và lựa chọn chuẩn hóa trong YAML (Bảng II). Chế độ khám phá thử các giả thuyết. Chế độ xác nhận giữ các hiệu ứng có hướng phù hợp và ổn định qua cáp. Hồi quy logistic chuyển tổng có trọng số thành xác suất qua sigmoid. Chính quy hóa L1 có thể đưa hệ số yếu về 0. Dấu hệ số, kết hợp với phương sai đặc trưng từng cáp, cho phép truy lại nguồn của kết luận.

## 5. Dataset và xử lý

Nguồn gồm báo cáo tiến độ ngày (DPR), cài đặt, cảm biến và khảo sát tầng đất. Khoảng 650 tag ở 1 Hz, tổng bốn nguồn 4,4 GB. Phụ lục công khai cung cấp thời đoạn và danh mục tầng cho cả hai chiến dịch, kèm các hình. Thiếu mẫu lực, tốc độ, độ sâu, bảng địa chất theo KP và nhật ký chi tiết. Không thể suy ra các chuỗi này từ độ dài thanh trong hình.

DPR bao gồm cả lúc chuẩn bị. Sau khi xác định đoạn đào bằng KP, pipeline loại 200 quan sát đầu và cuối theo mô tả VI-A. Quy đổi đơn vị và mốc độ cao trước khi tính phần dụng cụ nằm trong từng tầng (PT. 2–3, H.6–7). Tại 250 m/h, quãng cách 15 m giữa công cụ phía trước và ACG tương ứng 216 giây. Khoảng trễ vật lý giải thích vì sao cần đặc trưng trễ. Việc xác nhận dự báo trước ba phút vẫn cần timestamp sự kiện.

## 6. Thực nghiệm đã chạy và kiểm toán

E01 đọc trực tiếp CSV trong ZIP, kiểm tra mã cáp duy nhất, thời đoạn dương, tính giờ từ UTC và sắp thứ tự thời gian. Kaskasi có 42/42 giá trị khớp cột thời lượng, trung bình **3,2869 giờ/cáp**. Cáp K11–K10 kéo dài 8 giờ 53 phút. Có thể đối chiếu [hình tác giả thu nhỏ](results/metadata/reference-preview.png) với hình tính lại trong E01.

South Fork có 11 cáp, trung bình **10,0561 giờ/cáp** tính từ UTC. Có 8 hàng khác cột thời lượng. Ví dụ A14–A10 có khoảng UTC 13 giờ 09 phút và thời lượng khai báo 12 giờ 12 phút. Có thể có quy ước trừ thời gian, nhưng metadata không giải thích. Giữ nguyên cả hai đại lượng trong [kết quả từng cáp](results/metadata/southfork.csv).

E03 dùng hợp ba điều kiện vượt trung bình cục bộ: cửa sổ giữa 600 và 1.200 giây, ngưỡng 2,5 độ lệch chuẩn; cửa sổ nhìn lại 30 giây, ngưỡng 3. Nhãn giữa cửa sổ chỉ tính ngoại tuyến sau khi có dữ liệu tương lai. Kiểm thử một xung đơn xác nhận cả ba phát hiện xung. Chưa tái tạo H.8 vì thiếu tải K25–K33.

**Các giả thuyết chưa kiểm được ở Kaskasi.** H1 (lái) thiếu thao tác lái tránh vật. H6 (giảm độ sâu kiếm) thiếu lần thu kiếm bảo vệ. H7 (đá tảng) thiếu biến thiên đá; South Fork cho phép kiểm H7 tại E17. H2, H3, H4, H5 lần lượt ứng với E04, E06–07, E05, E08. Bảng III tổng hợp các hệ số, không phải kiểm định thống kê có p-value.

Bốn kiểm thử chạy trên CPython 3.11.9: giữ đúng điểm quay đầu và mẫu cuối của KP; kiểm tra cửa sổ trên KP giảm và thử sửa mẫu tương lai; phát hiện xung đơn; chạy toàn bộ vòng huấn luyện/hiệu chỉnh/kiểm tra trên bốn cáp nhân tạo trong thư mục tạm. Kết quả 4/4 đạt, xem [log](results/tests.log) và [smoke test CLI](results/cli-help.log). Các số đo dự báo trên dữ liệu nhân tạo không được đưa vào kết quả nghiên cứu.

**Suy luận trên desktop (DEMONSTRATION).** [Hàm chấm điểm](src/trencher/model/edge.py) dùng phép nhân và hàm mũ, nhận vector đặc trưng đã dựng, các chỉ số tương tác, hệ số và hệ số chặn. [Phép kiểm tra](scripts/check_edge.py) so với xác suất scikit-learn trên 64 vector kiểm thử xác định. Sai số tuyệt đối lớn nhất 2,22 × 10⁻¹⁶. Với 4 đầu vào và 10 hệ số, dữ liệu số của hệ số và intercept ở float64 chiếm 88 byte. Một lần gọi cấp phát tạm cực đại 208 byte theo tracemalloc; trung vị 5 lần đo 10.000 lượt là 5,90 µs/lượt trên desktop. Các số này loại trừ interpreter, lịch sử cảm biến và chi phí dựng đặc trưng. Chưa kiểm tra runtime MicroPython hoặc thiết bị thật. [Kết quả đo](results/edge-desktop.json).

## 7. So sánh kết quả và sai khác protocol

| Kết quả tác giả | Kết quả độc lập | Diễn giải |
|---|---|---|
| Phụ lục có phân bố thời lượng Kaskasi | 42/42 đối chiếu được | Tái hiện mô tả từ timestamp thật. |
| Bảng III, hai nhóm hiệu ứng được giữ | Chưa có hệ số thực địa | H.9–11 và phụ lục là bằng chứng tác giả. |
| AUC 0,84, báo trước đến 3 phút | Chưa có xác suất ngoài mẫu | AUC đo khả năng xếp hạng mẫu dương cao hơn mẫu âm, không cho biết số phút cảnh báo. |
| Giảm khoảng 50% cảnh báo sai | Chưa có ngưỡng và dự báo thực | Cần so ở cùng tỷ lệ bắt đúng đỉnh (recall). Giảm từ 10% xuống 5% là giảm tương đối 50%, ví dụ minh họa. |
| 32 kB, NPT −11% | Chưa đo | Bộ nhớ cần phạm vi đo. NPT là ước tính từ phát lại. |
| South Fork xác nhận độ sâu và phương sai; đá × L01 có hiệu ứng | Chỉ kiểm được metadata | Thiếu đầu vào tái tạo H.12–13. |

**Điểm cần biết trước khi chạy ML.** CLI gốc ghép bốn fold vào dữ liệu để ước lượng hệ số, không xuất AUC ngoài mẫu. Cấu hình công khai có đích Is_Peak tại thời điểm hiện tại và chứa đặc trưng phục vụ khám phá South Fork. Không được dùng nguyên cấu hình để tuyên bố kết quả mô hình chỉ dùng tri thức đã xác nhận. Mã gốc dịch đặc trưng bằng shift âm dẫn tới dùng mẫu tương lai, chuẩn hóa trên toàn cáp khi bật và outer merge có thể đổi thứ tự KP. Phiên này sửa cửa sổ và bảo toàn thứ tự thu nhận; chế độ chuẩn hóa đặc trưng yêu cầu thống kê quá khứ và hiện bị chặn khi bật. Quy ước rời rạc chọn đúng b mẫu kết thúc tại t−a+b. Ở 1 Hz, (−100,30) lấy t−99 đến t−70.

[Trình đánh giá bổ sung](scripts/evaluate_cables.py) dùng cáp quá khứ để học, cáp ngay trước để hiệu chỉnh ngưỡng và cáp sau để kiểm tra. Hai mô hình có cùng mẫu và bộ phân loại. Người dùng chỉ rõ cột thô, horizon và recall; xác suất cùng ngưỡng được xuất theo timestamp. Đây là **APPROXIMATE**: nhãn ở đúng t+h, ngưỡng đạt recall trên tập hiệu chỉnh, recall ngoài mẫu có thể khác nhau. Chỉ diễn giải FPR như so sánh ở cùng recall khi kiểm chứng recall thực tế tương ứng. Ngưỡng recall số, danh sách cột baseline hoàn chỉnh và quy tắc ghép nhiều cảnh báo thành một sự kiện: **Not specified in paper.** Cần kiểm tra nguồn gốc của mọi cột đầu vào trước khi chạy dữ liệu thật.

## 8. Hướng dẫn chạy lại

Tại thư mục gốc, dùng PowerShell với môi trường sẵn có. [Dependencies](requirements.txt) định nghĩa các thư viện; lần chạy dùng pandas 3.1.1, scikit-learn 1.9.1 và CPU Intel x64. Thư viện có cảnh báo chuyển đổi API penalty. Không cần GPU cho phép tính metadata.

~~~powershell
$env:PYTHONPATH = 'src'
.venv/Scripts/python.exe scripts/reproduce_metadata.py
.venv/Scripts/python.exe -m unittest discover -s scripts -v
.venv/Scripts/python.exe scripts/check_edge.py
.venv/Scripts/python.exe scripts/evaluate_cables.py --help
~~~

Lệnh đầu ghi lại các đầu ra dẫn xuất dưới results/metadata. [Script metadata](scripts/reproduce_metadata.py) cần ZIP đúng tên ở thư mục gốc. Khi có dữ liệu vận hành, đối chiếu UTC, tag, mốc cao độ, khoảng trống, chu kỳ một giây và phiên bản YAML trước khi dựng cáp. Trình đánh giá yêu cầu đường dẫn cấu hình, danh sách cột cảm biến, horizon theo giây, recall và thư mục kết quả mới. Ghi nhận lựa chọn protocol trước khi mở tập kiểm tra. Không chuyển log thử nghiệm nhân tạo thành chỉ số Bảng IV.

## 9. Hạn chế và hướng mở rộng

Hình 1–3 mô tả thiết bị và mục tiêu chôn cáp; H.5 mô tả kiến trúc; H.6–7 minh họa địa tầng và hình học. Các hình này không làm tăng số thực nghiệm. H.4 và H.8–13 được gắn vào checklist. Bảng I–II là đặc tả, Bảng III–IV chứa kết quả. Thời gian suy luận riêng mỗi mẫu và phép thử NPT trực tiếp trên biển: **Not specified in paper.**

Người vận hành có thể chỉ tăng tốc ở đoạn dễ, làm mờ quan hệ giữa tốc độ và nguy cơ. Tỷ phần tầng đất cộng thành một nên các biến có thể đồng tuyến. Cửa sổ gán nhãn và hệ số sigma được hiệu chỉnh thực nghiệm; thay đổi chúng có thể thay đổi chính đối tượng dự báo. Kết quả từ một ROV và hai chiến dịch chưa đủ để suy rộng hệ số sang thiết bị khác. Ba mở rộng có thể kiểm riêng khi có dữ liệu là phân tích độ nhạy nhãn, đánh giá theo địa tầng và thử nghiệm vận hành có đối chứng. Theo dõi trôi phân phối, độ trễ và bộ nhớ cực đại trên firmware sẽ bổ sung bằng chứng cho RQ1.

## 10. Dàn ý 13 slide

| Slide | Nội dung, hình gợi ý | Thông điệp và điểm cần nói |
|---|---|---|
| 1 | Câu hỏi nghiên cứu, ảnh ROV H.3 | Dự báo lực tăng đủ sớm để kíp tàu có thời gian phản ứng. |
| 2 | Chôn cáp, H.1–2 | Phân biệt cáp nối tua-bin và tuyến xuất điện. |
| 3 | Rủi ro ACG, H.4 | Thu ACG có thể buộc tàu quay lại đào lần hai. |
| 4 | BAS và Grafana | Phân biệt lập kế hoạch trước dự án với giám sát có độ trễ. |
| 5 | Luồng thông tin, H.5 | Chỉ rõ dữ liệu nào ở tàu, văn phòng, thiết bị. |
| 6 | Hai chiến dịch, biểu đồ E01 | Trình bày phần tự tính và chênh thời lượng South Fork. |
| 7 | Bảy giả thuyết, B.I | Giải thích vì sao thiếu biến thiên khiến một số giả thuyết chưa kiểm được. |
| 8 | Từ đất và lực đến đặc trưng, H.6–8 | Minh họa tỷ phần tầng, ba cửa sổ nhãn và trễ hình học. |
| 9 | Mô hình và cách chia cáp | Vẽ trục thời gian train → hiệu chỉnh → test. |
| 10 | Hệ số, H.9–11 | Giải thích dấu của cao độ và tác động điều khiển của con người. |
| 11 | B.IV, đối chiếu mục 7 | Đọc đúng AUC, mức giảm tương đối và replay. |
| 12 | Chuyển giao, H.12–13 | Tại sao đá đơn lẻ và tương tác đá × đất cho kết luận khác nhau. |
| 13 | Bằng chứng tự chạy, hạn chế | Đưa CSV, log, lỗi nhìn trước và điều kiện để tái hiện phần còn lại. |

## 11. Câu hỏi bảo vệ

1. **Hệ thống hỗ trợ quyết định gì?** Cảnh báo nguy cơ lực ACG tăng để kíp tàu cân nhắc tốc độ và cài đặt trước khi phải thu bộ dẫn.
2. **Vì sao lực ổn định cao chưa đủ để gọi là đỉnh?** Nhãn so từng quan sát với mức và biến động cục bộ; đột biến sau giai đoạn ổn định cũng đáng chú ý.
3. **Vì sao tính theo cáp?** Cáp là đơn vị vận hành có thứ tự thời gian, địa chất và chính sách điều khiển riêng.
4. **Vì sao cần KP?** Nó gắn cảm biến với vị trí địa chất và cho biết khi thiết bị thật sự tiến dọc tuyến.
5. **Cảm biến chạy ở đâu?** PLC trên ROV thu tín hiệu, kho lịch sử trên tàu ghi nhận và đồng bộ lên văn phòng.
6. **Vì sao TinyML?** Chấm điểm bằng thống kê trượt và tổng tuyến tính có thể thực hiện gần nguồn đo trong ngân sách bộ nhớ nhỏ.
7. **YAML mang tri thức gì?** Cột vật lý, loại phép tổng hợp, khoảng thời gian và cờ chuẩn hóa của mỗi đặc trưng.
8. **Vì sao chuyên gia vẫn cần được kiểm chứng?** Tốc độ tưởng như làm tăng lực, nhưng hệ số tốc độ thiếu nhất quán qua các cáp.
9. **Hệ số âm của cao độ có trái vật lý?** ACG đi sâu thì cao độ giảm. Hệ số âm làm log-odds tăng khi cao độ giảm.
10. **Vì sao ba cửa sổ nhãn?** Hai cửa sổ dài biểu diễn nền dài hạn; cửa sổ 30 giây phát hiện sự thay đổi sau đoạn ổn định.
11. **Dùng tương lai trong gán nhãn có hợp lệ?** Có đối với nhãn ngoại tuyến. Dữ liệu tương lai không được đi vào đặc trưng hoặc vượt biên chia dữ liệu học và kiểm tra.
12. **Vì sao dự báo trước 3 phút hợp lý về cơ học?** Đi 15 m ở 250 m/h mất 3,6 phút. Phải đánh giá dữ liệu thật để chứng minh khả năng dự báo.
13. **Lỗi mã nào ảnh hưởng trực tiếp kết quả?** Shift âm ở đầu vào đưa giá trị tương lai vào đặc trưng. Test sửa mẫu tương lai kiểm tra giá trị quá khứ bất biến.
14. **Vì sao không xáo hàng ngẫu nhiên?** Các giây liền nhau cùng địa tầng và thao tác, dễ làm mẫu kiểm tra gần như trùng hoàn cảnh huấn luyện.
15. **AUC 0,84 có nghĩa dự đoán đúng 84%?** AUC đo xếp hạng xác suất trên cặp dương–âm. Độ chính xác phân lớp phụ thuộc ngưỡng.
16. **Vì sao so ở cùng recall?** Tăng ngưỡng có thể giảm cảnh báo sai đơn thuần vì bỏ sót nhiều đỉnh hơn.
17. **Đã xác nhận tỷ lệ 11% chưa?** Chưa. Tác giả ước tính qua replay. Repository thiếu nhật ký và quy tắc phát lại.
18. **Có thể dùng kích thước file Python để xác nhận 32 kB?** Cần biết phần bộ nhớ được tính, binary triển khai và phép đo tương ứng trên Cortex-M4.
19. **Đã tự tính được gì?** Thời lượng từng cáp từ UTC, biểu đồ 42 cáp Kaskasi và bảng so hai nguồn thời lượng South Fork.
20. **Chênh 8/11 chứng minh CSV sai?** Nó chứng minh hai đại lượng khác nhau. Cần định nghĩa thời lượng của chủ dữ liệu để giải thích.
21. **Vì sao L02 dễ gây nhầm?** Tỷ phần tầng phụ thuộc lẫn nhau, và thay đổi pha đào có thể trùng với thay đổi địa chất.
22. **Điều gì thật sự chuyển giao?** Cách mã hóa và kiểm tra giả thuyết giữ được giá trị ở chiến dịch mới. Hệ số vẫn phải được đối chiếu tại địa điểm mới.
23. **Tại sao vẫn báo 5% khi đã có hình tác giả?** Chỉ E01 được tính lại từ dữ liệu được cung cấp. Hình hệ số và đỉnh do tác giả xuất không cho phép tái huấn luyện hoặc tái tạo nhãn.
24. **Bằng chứng bổ sung nào có giá trị nhất?** Bản xuất cảm biến đồng bộ và bảng địa chất theo KP cho hai chiến dịch mở được nhiều phép kiểm nhất; firmware và nhật ký replay giải quyết hai nhóm bằng chứng riêng.
