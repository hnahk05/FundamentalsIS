# Từ lực trên bộ dẫn cáp đến cảnh báo cho kíp tàu
*Tài liệu đọc hiểu và chuẩn bị thuyết trình cá nhân · Cơ sở hệ thống thông tin · 27/11/2026*

## Đọc nhanh trong 3–5 phút

Hãy hình dung một sợi cáp đã nằm trên đáy biển. Từ trên tàu, người vận hành điều khiển một máy dùng tia nước làm tơi đất để cáp chìm xuống. Một bộ dẫn ở đuôi máy ép cáp tới độ sâu yêu cầu. Nếu gặp sức cản lớn, bộ dẫn có thể phải thu lại để bảo vệ cáp. Lúc đó, một đoạn cáp có thể chưa được chôn đủ sâu và tàu phải quay lại. Câu hỏi có ích cho kíp tàu là **liệu lực trên bộ dẫn sắp tăng đột ngột, khi người vận hành vẫn còn thời gian điều chỉnh hay không?** [Bài báo v2, mục IV](https://arxiv.org/abs/2606.20952v2)

**Phương pháp.** Tác giả nối bốn nguồn thông tin vốn phục vụ những người khác nhau: nhật ký tiến độ, cài đặt thiết bị, tín hiệu cảm biến và khảo sát địa chất. Bốn chuyên gia nêu bảy giả thuyết về nguyên nhân tăng lực. Nhóm nghiên cứu chuyển từng giả thuyết thành đại lượng đo được, xem dấu hệ số có ổn định qua các cáp, rồi dùng những quan hệ được xác nhận để dự báo. Một mô hình nhỏ chạy gần thiết bị giúp kíp tàu có thông tin sớm hơn bảng giám sát ở văn phòng. Đây là một hệ thống thông tin có con người trong vòng quyết định. [Mục III–VII, Hình 5](https://arxiv.org/pdf/2606.20952v2)

**Điều tác giả tìm thấy.** Ở Kaskasi II, việc hạ bộ dẫn sâu hơn và phương sai tải gần đây có liên hệ với nguy cơ xuất hiện đỉnh. Tác động riêng của tăng tốc thiếu ổn định. Hai hiệu ứng đầu xuất hiện lại ở South Fork. Tác giả báo cáo khả năng phân biệt đỉnh qua diện tích dưới đường cong ROC (AUC) bằng **0,84**, cảnh báo trước **đến 3 phút**, giảm **khoảng một nửa tỷ lệ báo sai** ở cùng mức bắt đúng, và bộ nhớ mô hình **32 kB** trên ARM Cortex-M4. Mức giảm **11% thời gian không sản xuất** là ước tính khi phát lại lịch sử. Một thử nghiệm có đối chứng trên biển vẫn là công việc tương lai. [Mục VII–X, Bảng III–IV](https://arxiv.org/pdf/2606.20952v2)

**Điều sinh viên đã tự làm được.** Từ metadata chính thức, tính lại thời lượng theo giờ UTC cho 42 cáp Kaskasi và 11 cáp South Fork. Kaskasi khớp thời lượng khai báo ở 42/42 cáp, trung bình 3,2869 giờ. South Fork có 8/11 cáp có hai giá trị thời lượng khác nhau. Đã kiểm thử xử lý thời gian, chạy một vòng đánh giá bằng cáp nhân tạo và đối chiếu hàm suy luận trên máy cá nhân với scikit-learn. Các phép thử này trả lời những câu hỏi cụ thể về chất lượng thông tin và tính đúng của phần mềm. [Metadata lần chạy lại](results/rerun-20261127-175313/results/metadata/summary.json) · [Log kiểm thử](results/rerun-20261127-175313/tests.log) · [Phép đo desktop](results/rerun-20261127-175313/results/edge-desktop.json)

**Phạm vi bảo vệ được.** Theo quy ước kiểm kê ở mục 5, **1/20 kịch bản** đã được tính lại trên dữ liệu tương ứng với tác giả. Đó là phân tích mô tả trong tài liệu bổ sung. Các kết luận dự báo và nghiệp vụ chưa được tái hiện độc lập. Gói công khai có thời đoạn cáp, danh mục tầng đất và hình kết quả, còn chuỗi vận hành 1 Hz và địa chất chi tiết thuộc đối tác. Trên slide, dùng ba nhãn nguồn: **tác giả báo cáo**, **tôi tính từ metadata thật**, **tôi kiểm thử trên desktop**. [Gói công bố](https://doi.org/10.5281/zenodo.23614280) · [Bản lưu trong repo](supplement-v2.zip)

## 1. Tổng quan bài báo

Scaramuzza và Tamburri nghiên cứu một hệ thống vật lý–điện toán (cyber-physical system, CPS): hoạt động vật lý sinh dữ liệu, phần mềm xử lý dữ liệu và quyết định của người vận hành lại tác động lên thiết bị. Học máy (machine learning, ML) giúp ước lượng nguy cơ từ nhiều tín hiệu biến động đồng thời. Chuyên gia đóng góp hai loại tri thức: quan hệ vật lý có thể đưa ngay vào tính toán, như khoảng cách giữa hai dụng cụ, và kinh nghiệm cần kiểm tra, như niềm tin rằng tăng tốc làm tăng tải.

| Câu hỏi nghiên cứu | Đóng góp và cách đọc |
|---|---|
| RQ1. Làm sao vận hành mô hình dễ giải thích trên thiết bị nhỏ? | Tách dựng dữ liệu tốn kém khỏi suy luận nhẹ. Mô tả đặc trưng bằng cấu hình để chuyên gia và kỹ sư cùng kiểm tra. |
| RQ2. Kinh nghiệm nào đứng vững trước dữ liệu và có ích cho quyết định? | Kiểm tra hệ số từng cáp và tích lũy, so sánh mô hình có/bỏ tri thức, rồi phát lại khuyến nghị. |
| RQ3. Kiến thức có chuyển sang công trường khác? | Giữ cách mã hóa đã xác nhận và kiểm tra ở South Fork, nơi nền đất cứng, đa dạng hơn. |

**Bản đồ bài đọc.** I–II nêu vấn đề và nghiên cứu liên quan. III mô tả thiết kế nghiên cứu trường hợp. IV giới thiệu máy, công việc và bảy giả thuyết. V–VI trình bày dữ liệu và đường đi từ tri thức đến mô hình. VII trả lời bằng thực nghiệm. VIII–X bàn ý nghĩa, đe dọa đến tính hợp lệ và nghiên cứu tiếp. XI chỉ cách tiếp cận mã cùng tài liệu bổ sung. Kết luận quan trọng cho môn học là một lời cảnh báo chỉ hữu ích khi có thể truy lại nguồn dữ liệu, lý do và thời điểm nó còn giá trị đối với người quyết định. [Bản nghiên cứu](https://arxiv.org/pdf/2606.20952v2)

## 2. Công việc dưới biển và phát biểu bài toán

CBT1100 là phương tiện điều khiển từ xa (remotely operated vehicle, ROV). Hai cụm kiếm phun nước trước và sau (forward/aft jetting swords) làm tơi đất; xích cắt (cutting chain) phục vụ nền cứng. Kaskasi được thi công bằng phun nước. Bộ dẫn cáp phía sau (Aft Cable Guide, ACG) đưa cáp xuống độ sâu chôn yêu cầu (Depth of Lowering, DoL). Cảm biến đo lực, tốc độ xích di chuyển, áp suất, vị trí và độ sâu. Cơ cấu chấp hành thực hiện thay đổi áp suất, công suất, tốc độ hoặc vị trí dụng cụ. Kíp trên tàu cân bằng tiến độ với nguy cơ gây hại cáp. Thời gian phải dừng hoặc đào lại góp vào thời gian không sản xuất (non-productive time, NPT). [Mục IV, Hình 1–4](https://arxiv.org/pdf/2606.20952v2)

| Nguồn hỗ trợ quyết định | Khi nào, ai dùng? | Câu hỏi trả lời |
|---|---|---|
| Nghiên cứu đánh giá khả năng chôn cáp (Burial Assessment Study, BAS) | Kỹ sư địa kỹ thuật lập kế hoạch trước dự án bằng mô hình vật lý | Nên lấy tốc độ ban đầu bao nhiêu theo điều kiện thiết kế? |
| Grafana, bảng giám sát chuỗi thời gian | Kỹ sư xem số đo trong lúc thi công; bản văn phòng có thể trễ đến 15 phút | Thiết bị đã và đang biểu hiện thế nào? |
| Mô hình của tác giả | Suy luận tại thiết bị cung cấp thông tin sớm cho người vận hành | Với thông tin đến lúc này, đỉnh lực có khả năng xảy ra sắp tới không? |

**Phát biểu toán học.** Gọi x(t) là các tín hiệu sẵn có tới giây t, g là địa chất tại vị trí cáp và z(t)=φ(x(≤t),g) là các đặc trưng. Ví dụ φ tính thay đổi cao độ ACG và phương sai lực ở một cửa sổ quá khứ. Từ lực F(s), nhãn sự kiện y(s) bằng 1 nếu lực vượt ngưỡng cục bộ ở ít nhất một cửa sổ trong mục 4. Phát hiện đỉnh xác định y(s) sau khi đã quan sát lực; dự báo phải phát ra điểm nguy cơ ở t trước s. Dạng bài toán ở một chân trời h là ước lượng P(y(t+h)=1 | z(t)). Một biến thể khác là có ít nhất một đỉnh trong (t,t+h]; hai cách tạo nhãn có thể cho kết quả khác nhau. Bài nêu mức báo trước tối đa, chưa cho đặc tả đủ chi tiết để đồng nhất hai cách.

Hồi quy logistic cho điểm p=1/(1+exp(−β₀−βᵀz)). Mục tiêu huấn luyện là giảm mất mát log trung bình, với chính quy hóa L1 để hạn chế hệ số khi cấu hình yêu cầu. Đầu ra là xác suất sự kiện; đổi điểm thành cảnh báo cần ngưỡng. Đầu ra này khác đại lượng lực tính bằng tấn và chưa phải lệnh điều khiển tự động. Ràng buộc là suy luận kịp lúc, đủ nhỏ cho vi điều khiển và có lời giải thích chấp nhận được. Chỉ tiêu gồm khả năng xếp hạng, lỗi cảnh báo ở cùng độ nhạy, thời gian báo trước, bộ nhớ và tác động vận hành. [Mục III-E, VI-C/D và VII-C](https://arxiv.org/pdf/2606.20952v2)

## 3. Kiến trúc và cách tri thức đi vào phần mềm

~~~text
ROV → cảm biến → PLC → bộ kết nối trên tàu → kho lịch sử trên tàu
                                           └→ bản sao văn phòng → Grafana → kỹ sư
DPR + cài đặt + chuỗi cảm biến + địa chất → ghép theo cáp, thời gian và vị trí
Chuyên gia → giả thuyết → YAML → đặc trưng → học và xem hệ số qua từng cáp
                                          └→ tri thức được giữ → mô hình nhỏ
Số đo mới + mô hình tại thiết bị → nguy cơ đỉnh → kíp tàu cân nhắc điều chỉnh
~~~

PLC là bộ điều khiển logic lập trình được. Việc kết nối cảm biến, thiết bị và kho lịch sử để nhiều bộ phận cùng dùng dữ liệu thể hiện Internet vạn vật công nghiệp (Industrial IoT). Xử lý ngay gần nguồn đo gọi là điện toán biên (edge computing). TinyML đưa mô hình lên thiết bị hạn chế tài nguyên. MLOps bao gồm việc chuẩn bị, huấn luyện, triển khai và duy trì mô hình. TinyMLOps ở đây chia công việc theo năng lực: ghép khảo sát và huấn luyện trên máy lớn, thống kê trượt và chấm điểm bằng MicroPython ở biên. Hình 5 cho thấy chuyên gia có thể đổi cấu hình và diễn giải kết quả sau từng vòng. [Mục III-D, V–VI, VIII](https://arxiv.org/pdf/2606.20952v2)

**Ví dụ chuyển giao tri thức.** Một phỏng đoán của chuyên gia (speculation) là ACG đi sâu thêm thì nguy cơ đỉnh tăng. Kỹ sư biến nó thành giả thuyết kiểm được (hypothesis): lấy sai phân cao độ ACG, kỳ vọng hệ số âm vì cao độ giảm khi đi sâu. Bảng II ghi cột, phép tổng hợp, cửa sổ và cờ chuẩn hóa trong YAML. Dấu hệ số từng cáp và xu hướng tích lũy là bằng chứng. Nếu dấu thay đổi thất thường, đặc trưng vẫn có thể được khám phá nhưng chưa đủ sức làm quy tắc vận hành. Đây là học máy lấy tri thức làm trung tâm (knowledge-centered ML). [Bảng I–III, Hình 9](https://arxiv.org/pdf/2606.20952v2)

**Bốn yêu cầu thiết kế.** Độ trễ liên quan đến khoảng thời gian còn lại cho người quyết định. Bộ nhớ phải chứa phần tính toán cần tại biên. Khả năng giải thích (explainability) đòi hỏi nối mỗi hệ số với đại lượng và dấu vật lý. Khả năng bảo trì đến từ việc lưu cấu hình tách khỏi mã. Khi đất, thiết bị hay cách vận hành thay đổi, phân phối dữ liệu hoặc quan hệ với nhãn có thể đổi (data/concept drift). Kiểm lại trên cáp đến sau giúp thấy hiệu ứng suy yếu; tự động phát hiện drift và kích hoạt tái huấn luyện là hướng tương lai của tác giả. [Mục VIII–X](https://arxiv.org/pdf/2606.20952v2)

## 4. Thực nghiệm của tác giả

**Đơn vị và quy mô.** Một đơn vị là lượt đào đầu tiên của một cáp. Kaskasi II có 42 cáp, chủ yếu nền cát. South Fork Wind có 11 cáp ở điều kiện đất khác. Bốn nguồn gồm báo cáo tiến độ ngày (Daily Progress Reports, DPR), cài đặt, dữ liệu cảm biến và tầng đất, tổng 4,4 GB. Khoảng 650 tag là tên các luồng đo, lấy mẫu 1 Hz, tức một mẫu mỗi giây. Số dòng sạch cuối cùng, số đỉnh theo từng fold và danh sách đầy đủ cột đầu vào của mô hình đối chứng chưa được công bố đủ để tính lại. Không thể lấy 650 làm số đặc trưng cuối hoặc nhân thời lượng metadata với tần số để khẳng định số bản ghi thật. Phần mềm tác giả là gói Python trencher, truy vấn SQL, cấu hình YAML và suy luận MicroPython. [Mục III–VI, XI](https://arxiv.org/pdf/2606.20952v2) · [Mã và dữ liệu được phép công bố](https://doi.org/10.5281/zenodo.23614280)

**Từ dữ liệu đến nhãn.** Dấu thời gian UTC xác định khoảng lấy dữ liệu của mỗi cáp. DPR có thể bao gồm cả công đoạn chuẩn bị. Vị trí dọc tuyến (kilometre point, KP) giúp chọn đoạn di chuyển đơn điệu dài nhất. Pipeline bỏ 200 quan sát ở mỗi đầu theo mô tả VI-A. Độ sâu và cao độ được đưa về mốc mặt nước hoặc đáy biển thống nhất. Từ ranh giới địa tầng và độ sâu dụng cụ, tính tỷ phần dụng cụ nằm trong từng lớp. Hình 6–7 minh họa vì sao phần đất thực sự tiếp xúc mang nhiều thông tin hơn một tên lớp đất chung. [Mục V–VI, phương trình 2–3](https://arxiv.org/pdf/2606.20952v2)

Chuỗi thời gian là các mẫu có thứ tự thu nhận. Một cửa sổ trượt (rolling window) dịch theo từng giây. Trung bình μ mô tả nền lực tại chỗ, độ lệch chuẩn σ mô tả độ dao động quanh nền. Gán nhãn đỉnh nếu F>μ+kσ ở một trong ba cửa sổ: 600 hoặc 1.200 giây đặt giữa mẫu với k=2,5; hoặc 30 giây nhìn lại với k=3. Hình 8 minh họa trên K25–K33. Đây là nhãn đại diện cho hiện tượng có hại, chưa phải nhật ký hỏng cáp. Đặc trưng trễ (lagged feature) chỉ dùng phần lịch sử tương ứng. Khoảng cách dụng cụ 15 m ở tốc độ 250 m/h cho độ trễ vật lý 216 giây, là lý do thử cảnh báo phút trước. Nếu chuẩn hóa bằng Z-score, z=(x−μ)/σ, thống kê phải lấy từ cáp quá khứ. [Mục V-B, VI-B/C, VII-A](https://arxiv.org/pdf/2606.20952v2)

| Phỏng đoán của bốn chuyên gia | Cách kiểm tra và kết quả của tác giả |
|---|---|
| 1. Đổi hướng lái làm ACG cọ thành rãnh | Thiếu thao tác phù hợp ở Kaskasi để đánh giá. |
| 2. Tăng DoL làm tải tăng | Sai phân cao độ ACG có hệ số âm ổn định tại Kaskasi, tác động rõ ở South Fork. Hình 9, 12. |
| 3. Tăng tốc làm tải tăng | Trung bình sai phân tốc độ ở cửa sổ (−3,3) và (−60,24) không có dấu nhất quán. Hình 11, Bảng III. |
| 4. Độ ổn định tải phản ánh điều kiện đào | Phương sai lực ở (−100,30) thường có hệ số dương, một vài cáp chi phối ở Kaskasi; nhất quán hơn ở South Fork. Hình 10. |
| 5. Đất đặc hoặc kết dính làm tải tăng | Tỷ phần L00–L04 ở (−60,60) cho dấu chưa ổn định. Kiểm riêng từng lớp ở South Fork cho thấy quan hệ âm của L02 có thể gây hiểu sai. |
| 6. Giảm độ sâu kiếm làm tăng tải | Thiếu lần thu kiếm bảo vệ ở Kaskasi. |
| 7. Sự hiện diện của đá tảng làm tải tăng | Kaskasi thiếu biến thiên. Ở South Fork, riêng tỷ phần đá chưa cho quan hệ bền, nhưng tương tác xác suất đá × lớp L01 phù hợp hướng kỳ vọng. Hình 13. |

**Cách đọc kết quả.** Tác giả huấn luyện bằng các cáp đã thấy, đánh giá cáp kế tiếp, rồi mở rộng tập quá khứ (rolling temporal cross-validation). Mô hình có tri thức được so với mô hình cùng loại dùng tín hiệu thô (knowledge-free baseline). Đường ROC biểu diễn tỷ lệ bắt đúng (recall = TP/(TP+FN)) theo tỷ lệ dương giả (FPR = FP/(FP+TN)) khi thay ngưỡng. AUC 0,84 mô tả khả năng xếp mẫu đỉnh cao hơn mẫu thường. Hai mô hình cần cùng recall để mức giảm báo sai có nghĩa. Bảng IV chỉ cho biết AUC baseline thấp hơn; chưa có số chính xác để tự tính độ chênh. Lead time là thời điểm sự kiện trừ thời điểm cảnh báo gắn được với sự kiện đó. AUC một mình không suy ra lead time. [Mục VII-C, Bảng IV](https://arxiv.org/pdf/2606.20952v2)

South Fork là đánh giá ngoài mẫu (out-of-sample evaluation) theo chiến dịch. Tác giả kiểm lại các quan hệ đã xác nhận rồi mới khám phá địa chất mới; do đó việc chuyển giao được chứng minh rõ nhất ở phương pháp và dấu hiệu ứng. Số 32 kB là dấu chân bộ nhớ tác giả báo cáo cho mô hình trên Cortex-M4. Số 11% là kết quả replay lịch sử. Lợi ích như giảm giờ tàu chờ hoặc giảm nhiên liệu là hệ quả nghiệp vụ có thể kỳ vọng; bài chưa cung cấp thử nghiệm thực địa có đối chứng để đo tác động nhân quả. [Mục VII-D, VIII–X](https://arxiv.org/pdf/2606.20952v2)

## 5. Những gì thực sự có trong repository

**Nguồn gốc.** Repository có hai commit nền (0693e3b, ab928b2). Cây làm việc chứa bản sửa cleaner/pipeline, các script mới, log và kết quả chưa commit. Phần mềm gốc đối chiếu được với ZIP chính thức. Lịch sử hai commit không đủ để quy toàn bộ gói trencher cho sinh viên. Những gì có thể trình bày là phần *đã sửa, bổ sung và chạy trong dự án*. Không thấy notebook thực nghiệm hay checkpoint mô hình hiện trường. Các thư mục __MACOSX, __pycache__ và egg-info là dấu vết đóng gói hoặc thực thi, không chứng minh một thí nghiệm đã thành công. [Gói nguồn](supplement-v2.zip) · [Cấu hình dự án](pyproject.toml)

| Đường chạy | Dữ liệu và hành động thực tế | Dấu vết kiểm tra |
|---|---|---|
| Gói tác giả, phân tích ngoại tuyến | Nhập cảm biến và bảng đất → làm sạch KP → dựng tầng, tỷ phần và nhãn → tổng hợp → khớp hệ số → vẽ. CLI gọi cả bước ghi bảng tổng hợp; mô hình trong CLI đọc lại bảng đã dựng và tự tổng hợp theo YAML. Chưa có bộ EXPORT của hai chiến dịch để xác nhận đường chạy đầy đủ. | [CLI](src/trencher/scripts/run_pipeline.py), [nhập dữ liệu](src/trencher/data/importer.py), [ghép và dựng đặc trưng](src/trencher/data/constructor.py), [tổng hợp](src/trencher/data/aggregator.py), [mô hình](src/trencher/model/pipeline.py), [mô-đun phân tích](src/trencher/analysis) |
| Tái hiện công khai | Đọc hai CSV thời đoạn trong ZIP → đổi UTC → tính giờ kết thúc trừ bắt đầu → so cột khai báo → xuất CSV, JSON và hình Kaskasi. Hai CSV danh mục đất và các PNG tác giả trong ZIP là tài liệu tham khảo. | [Script](scripts/reproduce_metadata.py), [kết quả đầu](results/metadata/summary.json), [kết quả chạy lại](results/rerun-20261127-175313/results/metadata/summary.json) |
| Kiểm thử và sửa lỗi thời gian | Giữ điểm đổi chiều và mẫu cuối của KP, kiểm cửa sổ trên KP giảm, thay dữ liệu tương lai, thử một xung nhân tạo. Test chỉ bao phủ các tình huống có assertion. | [Cleaner](src/trencher/data/cleaner.py), [test thời gian](scripts/test_temporal.py), [log](results/rerun-20261127-175313/tests.log) |
| Đánh giá dự báo bổ sung | Bốn cáp nhân tạo A–D, mỗi cáp 40 mẫu 1 Hz, tín hiệu và nhãn tuần hoàn. Test gọi horizon 2 giây, recall hiệu chỉnh 0,5, kiểm C/D nhận dự báo và điểm baseline trong [0,1]. Dữ liệu ở thư mục tạm, không đại diện cho vật lý đáy biển. | [Trình đánh giá](scripts/evaluate_cables.py), [fixture và assertion](scripts/test_evaluation.py), [log](results/tests.log) |
| Suy luận desktop | Sinh 64 vector bốn chiều với seed 71; nhãn dựa trên so sánh hai tọa độ. Khớp logistic trên bộ thử, so hàm tính thủ công với scikit-learn trên cùng đầu vào. Việc dùng chung đầu vào thích hợp để kiểm tính tương đương số học. | [Phép đo](scripts/check_edge.py), [hàm suy luận](src/trencher/model/edge.py), [kết quả lần hai](results/rerun-20261127-175313/results/edge-desktop.json) |

**Bảng đối chiếu 20 kịch bản.** Mẫu số là quy ước của repo: có phân tích mô tả bổ sung, tách hai cách mã hóa tốc độ và sáu đầu ra hiệu năng/vận hành. Hình lặp lại kết quả và giả thuyết tác giả không đủ điều kiện kiểm tra ở Kaskasi không tăng mẫu số. COMPLETE là có bằng chứng tương ứng. BLOCKED áp dụng cho kết quả thực địa, dù một bước phần mềm bên trong có thể đã chạy. SIMULATED và DIFFERENT mô tả mức chứng minh của phép thử thay thế. [Nguồn cho từng dòng: mục V–VII](https://arxiv.org/pdf/2606.20952v2)

| Thực nghiệm trong paper | Phương pháp tác giả | Phương pháp của tôi | Trạng thái | Kết quả của tôi | Sai khác hoặc điều kiện thiếu | Bằng chứng |
|---|---|---|---|---|---|---|
| E01 Thời lượng Kaskasi | Khoảng UTC từng cáp | Tính lại từ metadata | COMPLETE | 42/42 khớp, 3,2869 giờ/cáp | Khác cách trình bày hình | [CSV](results/metadata/kaskasi.csv), [hình tự tính](results/metadata/kaskasi-duration.png) |
| E02 Vệt tải H.4 | Vẽ lực theo thời gian | Có hàm vẽ | BLOCKED | Chưa có vệt tự tạo | Thiếu tải | [Mã](src/trencher/analysis/descriptive.py) |
| E03 Nhãn H.8 và phụ lục | Hợp ba cửa sổ | Thử một xung | BLOCKED | SIMULATED, cả ba bắt xung | Thiếu tải K25–K33 | [Test](scripts/test_temporal.py) |
| E04 DoL Kaskasi | Dấu hệ số sai phân | Có phép diff | BLOCKED | Chưa có hệ số | Thiếu chuỗi cao độ, nhãn | [YAML](config.yaml) |
| E05 Biến động tải | Phương sai trễ | Có phép var | BLOCKED | Chưa có hệ số | Thiếu lực thật | [YAML](config.yaml) |
| E06 Tăng tốc ngắn | Trung bình sai phân 3 giây | Có phép avgdiff | BLOCKED | Chưa kiểm | Thiếu tốc độ | [Mô hình](src/trencher/model/pipeline.py) |
| E07 Tăng tốc trễ | Cửa sổ (−60,24) | Chưa khớp trên cáp | BLOCKED | Chưa kiểm | Thiếu tốc độ | [Mô hình](src/trencher/model/pipeline.py) |
| E08 Địa tầng Kaskasi | Hệ số L00–L04 | Đọc hình bổ sung | BLOCKED | Chưa tự dựng hệ số | Chỉ có danh mục và hình | [ZIP](supplement-v2.zip) |
| E09 AUC có tri thức | Học quá khứ, thử cáp sau | Chạy luồng trên fixture | BLOCKED | SIMULATED | Thiếu đầu vào xác nhận và nhãn | [Test](scripts/test_evaluation.py) |
| E10 AUC baseline | Tín hiệu thô, cùng bộ phân loại | Cùng mẫu với E09 trên fixture | BLOCKED | SIMULATED | Chưa có danh sách tag baseline và dữ liệu thật | [Mã](scripts/evaluate_cables.py) |
| E11 Báo sai | So ở cùng recall | Ngưỡng theo cáp hiệu chỉnh | BLOCKED | DIFFERENT | Recall thực tế trên test có thể lệch | [Mã](scripts/evaluate_cables.py) |
| E12 Báo trước | Đến 3 phút | Nhãn ở đúng t+h | BLOCKED | Test h=2 giây | Thiếu thời điểm cảnh báo và ghép sự kiện thật | [Test](scripts/test_evaluation.py) |
| E13 Bộ nhớ ở biên | Mô hình trên Cortex-M4 | Chấm điểm trên desktop | BLOCKED | Sai số tối đa 2,22 × 10⁻¹⁶ | Môi trường và đại lượng đo khác | [JSON](results/edge-desktop.json) |
| E14 NPT | Phát lại khuyến nghị | Chưa replay | BLOCKED | Chưa có ước tính | Thiếu nhật ký và chính sách replay | [Phạm vi gói](supplement-v2.zip) |
| E15 DoL South Fork | Kiểm lại hệ số | Có metadata cáp | BLOCKED | Chưa kiểm | Thiếu cao độ | [CSV](results/metadata/southfork.csv) |
| E16 Phương sai South Fork | So độ ổn định | Chưa khớp hệ số | BLOCKED | Chưa kiểm | Thiếu tải | [YAML](config.yaml) |
| E17 Đá riêng lẻ | Tỷ phần đá trễ | Có đặc trưng cấu hình | BLOCKED | Chưa kiểm | Thiếu bảng đá theo KP | [Constructor](src/trencher/data/constructor.py) |
| E18 Thẩm tra L02 | Thêm lớp riêng, xem lại pha | Có mã phân tích | BLOCKED | Chưa kiểm | Thiếu địa tầng và diễn tiến cáp | [Phân tích](src/trencher/analysis/southfork.py) |
| E19 Đá × L01 | Hệ số tương tác | Có khai triển tương tác | BLOCKED | Chưa kiểm | Thiếu đặc trưng thực địa | [YAML](config.yaml) |
| E20 Phân rã theo pha | Xem cáp có hiệu ứng mạnh | Chưa tái dựng | BLOCKED | Chưa có khuyến nghị | Thiếu nhật ký và vệt theo pha | [Phân tích](src/trencher/analysis/southfork.py) |

Có thể gọi các hàm phân tích tương quan và vẽ hộp RQ2 là IMPLEMENTED ở mức phần mềm. Chạy CLI với --help chỉ xác nhận điểm vào hoạt động. Không có bằng chứng cho thấy sinh viên đã kiểm chứng độc lập bất kỳ giả thuyết chuyên gia nào trên telemetry thật, hoặc đã đánh giá trên một dataset công nghiệp thay thế. [Phân tích tương quan](src/trencher/analysis/correlation.py) · [Phân tích RQ2](src/trencher/analysis/rq2.py) · [Log CLI](results/cli-help.log)

## 6. Đánh giá tính đúng đắn và quyền sử dụng kết quả

| Điều cần phân biệt | Bằng chứng trong repo | Hệ quả khi trình bày |
|---|---|---|
| Thời lượng khai báo và khoảng UTC | A14–A10 từ 23/08/2023 11:52 tới 24/08/2023 01:01 UTC, tức 13 giờ 09. Cột khai báo ghi 12 giờ 12, chênh 57 phút. [CSV](results/metadata/southfork.csv) | Chênh lệch 8/11 là phát hiện đã kiểm. Giải thích “đã trừ thời gian dừng” mới là giả thuyết. Cần từ điển dữ liệu hoặc nhật ký để xác nhận. |
| Nhìn trước trong đặc trưng | Mã nguồn phát hành dịch cửa sổ theo offset âm. Trong pandas điều này đưa số đo sau t về hàng t. Bản sửa dùng điểm cuối cửa sổ và giữ thứ tự thu nhận dù KP giảm. [Bản gốc](supplement-v2.zip), [bản sửa](src/trencher/model/pipeline.py), [test](scripts/test_temporal.py) | Test chứng minh tính bất biến trong trường hợp được thử. Chưa có cơ sở kết luận lần chạy của tác giả đã dùng đúng bản mã có lỗi, hoặc định lượng ảnh hưởng lên AUC. |
| Nhãn ngoại tuyến và biên mẫu | Hai cửa sổ đặt giữa dùng tương lai để xác nhận nhãn. Với lịch sử chưa đủ, phép so với trung bình/độ lệch chuẩn chưa xác định trong mã có thể trả về âm tính. [Bộ gán nhãn](src/trencher/model/peak_definer.py) | Cần kiểm tra vùng biên, giữ cửa sổ nhãn trong từng cáp, không cấp nhãn hay số đo tương lai vào đầu vào trực tuyến. |
| Chia thời gian và chuẩn hóa | CLI mặc định tích lũy hệ số, cấu hình đích là Is_Peak hiện tại. Trình đánh giá bổ sung giữ cáp trước để chọn ngưỡng, học trên phần trước đó, chỉ chấp nhận chuỗi 1 Hz liên tục. Chuẩn hóa đầu vào khi bật hiện bị chặn. [Pipeline](src/trencher/model/pipeline.py), [YAML](config.yaml), [đánh giá](scripts/evaluate_cables.py) | CLI mặc định chưa giải quyết bài toán báo trước. Config có cả đặc trưng khám phá đá và L01; phải chỉ rõ cấu hình riêng cho tri thức đã xác nhận. |
| Công bằng và mất cân bằng lớp | Hai mô hình dùng giao các hàng hợp lệ và cùng lớp mô hình. Fold thiếu hai lớp ở tập học/hiệu chỉnh bị bỏ. AUC được gộp theo mẫu, cáp dài có trọng số lớn hơn. [Mã tính](scripts/evaluate_cables.py) | Cần công bố số đỉnh, số fold bỏ, recall thật từng cáp, FPR và số cảnh báo trên đơn vị thời gian. Nhiều giây dương liền nhau có thể chỉ là một sự kiện. |
| Tương đương số học và bộ nhớ | Hai lần đo đều cho sai số 2,22 × 10⁻¹⁶. Thời gian trung vị 5,90 và 1,65 µs/lượt. 88 byte là 11 tham số float64. 208 byte là đỉnh cấp phát tạm được tracemalloc theo dõi trong một lượt gọi. [Lần đầu](results/edge-desktop.json), [lần hai](results/rerun-20261127-175313/results/edge-desktop.json), [phạm vi phép đo](scripts/check_edge.py) | Được dùng để minh họa tính điểm. Chênh thời gian qua hai lần cho thấy giới hạn của benchmark desktop. Không thể suy ra tổng RAM, độ trễ đầu-cuối hay khả năng đạt 32 kB trên thiết bị. |

**Đủ tin cậy cho slide cá nhân:** biểu đồ 42 cáp, ví dụ chênh 57 phút, 4/4 kiểm thử và kết quả đối chiếu số học có nhãn “desktop”. **Chỉ minh họa:** bốn cáp nhân tạo, xung lực thử và thời gian tính trên máy cá nhân. **Chỉ ghi dưới tên tác giả:** kết quả bảy giả thuyết, AUC, lead time, mức giảm báo sai, 32 kB và 11% NPT. Chưa có cặp kết quả dự báo thực địa tương đương để kết luận kết quả sinh viên tốt hơn, kém hơn hay xác nhận lợi ích của tri thức. [Log chạy lại](results/rerun-20261127-175313/tests.log) · [Bảng IV](https://arxiv.org/pdf/2606.20952v2)

## 7. Tài liệu liên quan và hướng mở rộng

**Chiều trích dẫn.** Bốn tài liệu dưới đây nằm trong danh mục tham khảo của bài gốc. Ngày 27/11/2026, tra cứu theo nguyên tiêu đề, mã arXiv 2606.20952 và cụm “cited by” chưa xác minh được bài độc lập nào có mục tài liệu tham khảo dẫn trực tiếp bài này. Các bản lưu, trang lập chỉ mục và gói Zenodo cùng công trình không phải trích dẫn xuôi. Giới hạn tra cứu này không xác lập số trích dẫn bằng không. [Hồ sơ bài gốc](https://arxiv.org/abs/2606.20952) · [Hồ sơ tác phẩm và trạng thái trích dẫn](https://www.researchgate.net/publication/407510642_Tiny_Machine-Learning_Operations_within_Cyber-Physical_Systems_a_Field_Study)

| Tài liệu tác giả tham chiếu | Ý tưởng chính | Dùng trong tiểu luận |
|---|---|---|
| [5] E. A. Lee, *Computing Foundations and Practice for Cyber-Physical Systems*, UC Berkeley, 2007 | Tính toán, thời gian và quá trình vật lý liên hệ qua vòng phản hồi. | Giải thích vì sao độ trễ văn phòng có ý nghĩa với kíp tàu dù hệ thống vẫn thu được dữ liệu. [Bản Berkeley](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2007/EECS-2007-72.html) |
| [1] D. Kreuzberger, N. Kühl, S. Hirschl, *Machine Learning Operations (MLOps): Overview, Definition, and Architecture*, IEEE Access, 2023 | Tổ chức vai trò, quy trình và thành phần để đưa ML vào vận hành. | Dùng sơ đồ phân trách nhiệm giữa kỹ sư địa chất, kỹ sư dữ liệu, hệ thống biên và kíp tàu. [Bản tác giả](https://arxiv.org/abs/2205.02302) |
| [12] L. von Rueden và cộng sự, *Informed Machine Learning*, IEEE Transactions on Knowledge and Data Engineering | Phân loại tri thức theo nguồn, biểu diễn và nơi đưa vào quá trình học. | Ghi riêng tri thức hình học có thể tính và niềm tin chuyên gia phải kiểm qua cáp. [Bản tác giả](https://arxiv.org/abs/1903.12394) |
| [13] K. Beckh và cộng sự, *Explainable Machine Learning with Prior Knowledge: An Overview*, 2021 | Tri thức có thể tham gia vào việc học, giải thích kết quả và rút ra hiểu biết mới. | Thiết kế phiếu giả thuyết liên kết ý kiến, đặc trưng, hệ số và quyết định giữ hoặc bác bỏ. [Bản tác giả](https://arxiv.org/abs/2105.10172) |

**Mở rộng đã làm** gồm đối soát thời lượng hai chiến dịch, kiểm tra đặc trưng khi thay đổi tương lai, trình đánh giá thời gian với dữ liệu thử và so suy luận desktop. Các phần còn thiếu như chạy ablation gốc trên telemetry thật, đo 32 kB và phát lại NPT là hoàn thiện nghiên cứu gốc. [Script metadata](scripts/reproduce_metadata.py) · [Các phép kiểm và đánh giá](scripts)

| Hướng đề xuất | Câu hỏi và giả thuyết | Phương pháp, dữ liệu và chỉ số | Chi phí, giá trị |
|---|---|---|---|
| **Ưu tiên 1. Kiểm soát chất lượng thông tin thời đoạn cáp** | Quy tắc kiểm nào giúp kỹ sư nhận ra hai đại lượng thời gian khác nhau trước khi dùng để tính năng suất? Giả thuyết: ghi rõ nguồn, định nghĩa và mức chênh giúp phát hiện các hàng cần xác minh. | Dùng 53 hàng thật. Lưu UTC bắt đầu/kết thúc, thời lượng khai báo, thời lượng tính, chênh lệch, trạng thái và người có thể xác nhận. Đo tỷ lệ được đối soát, số ngoại lệ theo chiến dịch và số ngoại lệ xác minh được nguyên nhân. Chưa có chuẩn độc lập để tính độ chính xác phát hiện lỗi. | Thấp, dùng lại hai CSV và script. Giá trị khoa học là kiểm chứng được sự không đồng nhất; giá trị nghiệp vụ là tránh lấy sai mẫu số năng suất. Gắn với quản trị dữ liệu ở mục V của paper. |
| 2. Sổ tri thức chuyên gia có truy xuất nguồn | Một người khác có truy được kết luận H2 hoặc H7 về đúng biến, cửa sổ, cáp và hình nguồn? Giả thuyết: lưu chuỗi bằng chứng làm giảm số kết luận thiếu căn cứ. | Tạo bảy phiếu từ Bảng I–III và H.9–13; có tác giả giả thuyết, trạng thái, phạm vi chiến dịch, nguồn và phiên bản. Kiểm tỷ lệ phiếu đủ trường và thời gian tìm lại bằng chứng so với tra thủ công. | Thấp với phiếu mẫu; cần người thứ hai nếu muốn đánh giá thời gian tra cứu công bằng. Phù hợp với [12], [13] và phục vụ bàn giao giữa đội vận hành và ML. |
| 3. Đo độ trễ của cả đường cảnh báo trong mô phỏng | Chi phí dựng cửa sổ có chiếm phần đáng kể so với riêng hàm logistic? | Phát lại luồng thử cố định, đo riêng nhận mẫu, tổng hợp, chấm điểm và ghi cảnh báo; báo trung vị, phân vị 95 và đỉnh bộ nhớ, công khai phần cứng và độ dài cửa sổ. | Trung bình, tận dụng hàm edge và bộ test. Cho một ngân sách độ trễ có thể kiểm lại; bằng chứng vẫn thuộc desktop. |

**Chọn hướng 1** vì đã có 53 bản ghi có nguồn gốc rõ, một ngoại lệ giải thích được bằng phép trừ cụ thể và một quyết định nghiệp vụ chịu ảnh hưởng. Ngay cả khi chưa được cấp cảm biến, sinh viên vẫn có thể chứng minh hệ thống đã phát hiện chỗ cần con người giải quyết và giữ nguyên dấu vết hai nguồn.

## 8. Đối chiếu yêu cầu môn học

| Yêu cầu | Mức đáp ứng hiện tại | Bằng chứng hoặc phần thiếu |
|---|---|---|
| Bài toán, đóng góp, bố cục, kiến trúc | Đủ để trình bày | Mục 1–3, sơ đồ luồng thông tin và các quyết định của người dùng. |
| Dataset, phần mềm, nơi công bố, công cụ | Đủ trong phạm vi công khai | Mục 4–5, ZIP và YAML. Ghi rõ số hàng telemetry sau làm sạch chưa biết. |
| Tự tiến hành, mô tả kịch bản và so sánh | Một phần | E01 có CSV và hình. Các phép thử bổ sung có log riêng. |
| Tái hiện toàn bộ thực nghiệm | Chưa đạt | E02–E20 thiếu đầu vào hiện trường, protocol chi tiết hoặc phần cứng. |
| Tài liệu hai chiều và liên hệ với đề tài | Một phần | Bốn tài liệu tham khảo có nguồn. Chưa xác minh được bài trích dẫn xuôi. |
| Mở rộng có cơ sở khoa học | Đã có kiểm toán metadata và phép thử kỹ thuật | Mục 7 phân biệt phần đã làm với đánh giá quản trị dữ liệu còn đề xuất. |
| Trình bày 15 phút, hỏi đáp 5 phút | Có khung chuẩn bị | Cần tự diễn tập theo mục 9. |
| Báo cáo cuối kỳ | Để giai đoạn sau | Khi nộp cần bìa, mục lục, danh mục bảng/hình, nội dung đủ, nguồn khoa học đáng tin, thống nhất font/cỡ chữ, căn đều hai lề và Việt hóa bảng/hình. |

## 9. Slide cho 15 phút và hỏi đáp 5 phút

| Slide | Nội dung chính | Hình hoặc bảng | Thời lượng |
|---|---|---|---:|
| 1. Vì sao phải quay tàu lại? | Chôn cáp, ACG thu lại, chi phí lượt đào thứ hai | Hình 2–3, đánh dấu ACG | 1:15 |
| 2. Thông tin đến quá muộn | BAS trước dự án, Grafana lúc vận hành, người quyết định | Bảng ba nguồn ở mục 2 | 1:00 |
| 3. Dự báo cái gì, vào lúc nào? | Trục thời gian hiện tại, cảnh báo, đỉnh lực và giới hạn 3 phút | Hình 4 và sơ đồ t → t+h | 1:15 |
| 4. Hệ thống thông tin trên tàu và ở bờ | Người, PLC, kho lịch sử, xử lý ở biên, phản hồi | Sơ đồ mục 3, đối chiếu Hình 5 | 1:45 |
| 5. Một giả thuyết đi qua hệ thống | Độ sâu → sai phân cao độ → dấu âm → quyết định giữ | Bảng II và Hình 9 | 1:30 |
| 6. Kiểm chứng thế nào? | Hai chiến dịch, ba cửa sổ nhãn, học cáp trước thử cáp sau | Hình 8 và một trục chia cáp | 1:30 |
| 7. Kết quả của tác giả | AUC, báo sai cùng recall, nguồn của con số NPT, hiệu ứng chuyển giao | Bảng IV và Hình 12 hoặc 13 | 1:45 |
| 8. Phần tôi tự tái hiện | Thời lượng từ timestamp, biểu đồ Kaskasi và một hàng South Fork | Hình tự tính, hàng A14–A10 | 2:00 |
| 9. Phần tôi kiểm thử | Lỗi cửa sổ nhìn trước, parity của hàm chấm điểm, giới hạn desktop | Một cửa sổ minh họa và log 4/4 | 1:15 |
| 10. Mở rộng và kết luận | Quy trình đối soát, giới hạn dữ liệu và ý nghĩa cho người dùng | Bảng nguồn → sai khác → xác minh | 1:45 |
| **Tổng trình bày** | | | **15:00** |

**12 câu phản biện để luyện trong phần hỏi đáp**

1. **Vì sao đây là đề tài hệ thống thông tin?** Dữ liệu cảm biến và địa chất đi qua các hệ thống, đổi thành tri thức kiểm chứng được, rồi hỗ trợ kíp tàu quyết định khi còn thời gian.
2. **Tại sao không dùng Grafana là đủ?** Grafana hiển thị số đo; bản văn phòng có thể trễ đến 15 phút. Phương pháp nghiên cứu ước lượng nguy cơ tương lai và đưa suy luận xuống thiết bị.
3. **Vì sao hệ số âm lại hàm ý rủi ro tăng?** Đại lượng là cao độ. ACG đi sâu làm cao độ giảm, nên hệ số âm nhân thay đổi âm làm log-odds tăng.
4. **Dùng cửa sổ giữa có phải rò rỉ dữ liệu?** Được phép khi gán nhãn sau sự kiện. Đặc trưng dùng để chấm điểm tại t chỉ được lấy dữ liệu sẵn có tới t.
5. **Tại sao không xáo ngẫu nhiên từng giây?** Các giây cạnh nhau chia sẻ điều kiện vật lý và thao tác. Kiểm tra trên cáp đến sau gần tình huống vận hành hơn.
6. **AUC 0,84 có nghĩa đúng 84% cảnh báo?** Không. Nó đo khả năng xếp hạng qua các ngưỡng. Tỷ lệ cảnh báo đúng còn phụ thuộc ngưỡng và tỷ lệ đỉnh trong dữ liệu.
7. **Tại sao cần so ở cùng recall?** Có thể giảm số báo sai bằng cách gần như không cảnh báo. Giữ khả năng bắt đỉnh tương đương làm phép so có ý nghĩa.
8. **Góc nhìn nào giải thích việc tốc độ không ổn định?** Kíp tàu có thể tăng tốc ở đoạn dễ hoặc điều chỉnh áp suất trước. Đây là cơ chế gây nhiễu hợp lý, chưa phải bằng chứng tăng tốc luôn an toàn.
9. **Sinh viên đã tự xác nhận dự báo trước ba phút hay giảm NPT chưa?** Chưa. Hai phép này cần timestamp sự kiện thật, khuyến nghị và lịch sử vận hành. Test hai giây chỉ xác minh đường chạy phần mềm.
10. **Phát hiện 8/11 có chứng minh nguồn sai?** Nó chứng minh chênh giữa thời lượng khai báo và độ dài khoảng UTC. Chưa biết hai trường có cùng định nghĩa nghiệp vụ.
11. **88 byte và 32 kB có mâu thuẫn?** 88 byte chỉ là 11 số float64 của bộ thử. 32 kB là footprint tác giả báo cáo trên Cortex-M4. Hai phép đo khác đối tượng và phạm vi.
12. **Tại sao nói 1/20 khi có nhiều test đạt?** Chỉ một kịch bản mô tả đã được tái tính trên dữ liệu tương ứng; bốn test xác minh hành vi phần mềm. Dấu hệ số và lợi ích nghiệp vụ vẫn cần đo trên dữ liệu thật.

## 10. Kết luận và công việc tiếp theo

**Sẵn sàng làm slide về kiến trúc, phương pháp và kiểm toán phần tự làm.** Phần đáp ứng tốt nhất là giải thích đường đi từ vật lý đến quyết định, tái tính thời lượng và chỉ ra giới hạn của phép đo. Phần chưa đáp ứng yêu cầu tái hiện toàn bộ là các giả thuyết và dự báo trên 53 cáp, kiểm tra tài nguyên trên thiết bị và ước tính NPT. Trong kiểm kê 20 mục chỉ E01 hoàn thành. Độ tin cậy của kết quả hiện có gắn với câu hỏi đã đo: thời lượng, hành vi mã và sai số số học. Mức cải thiện quyết định của kíp tàu do hệ thống sinh viên tạo ra vẫn chưa xác định.

| Ưu tiên | Việc tiếp theo | Hoàn thành khi |
|---|---|---|
| P0 · trước buổi trình bày | Chọn H.3, H.5, B.IV và **một hình tự tính**. Gắn nguồn cho từng số; luyện phân biệt phát hiện với dự báo, replay với đo thực địa. | Nói được ai đo gì, trên dữ liệu nào, trong 15 phút; mở được CSV gốc đầu ra và chỉ ra chênh 57 phút. |
| P1 · nâng chất lượng | Làm một phiếu đối soát A14–A10 với cả hai định nghĩa thời lượng. Xác định kênh xin dữ liệu, protocol ngưỡng/lead time, firmware và replay từ chủ sở hữu. | Phân biệt được điều đã biết, người có thể xác nhận và điều kiện để mở lại từng nhóm thực nghiệm. |
| P2 · nếu còn thời gian | Thực hiện hướng mở rộng 1 và đo độ bao phủ đối soát ở cả hai chiến dịch. | Có bảng truy vết 53 hàng, nêu riêng số ngoại lệ phát hiện và số đã xác minh nguyên nhân. |
| P3 · giai đoạn sau | Dàn trang báo cáo cuối kỳ; cân nhắc đo board hoặc thử nghiệm hiện trường khi có quyền truy cập thích hợp. | Có điều kiện thực hiện và tiêu chí đo rõ ràng. |
