# Tài liệu liên quan: bài được tham chiếu và bài tham chiếu tới bài báo

Bài báo: F. Scaramuzza, D. A. Tamburri, *Tiny Machine-Learning Operations within Cyber-Physical Systems: a Field Study*, arXiv:2606.20952 (v1 18/06/2026, v2 24/10/2026), cs.SE, đã nộp IEEE TSE. Gói tái lập: Zenodo, DOI 10.5281/zenodo.23614280 (bản v2; v1 là 10.5281/zenodo.20596936).

Nguồn tra cứu (12/12/2026): trang arXiv HTML v2 và Semantic Scholar Graph API (`/citations`, `/references`). Google Scholar và DBLP chặn truy cập tự động, nên **lượng trích dẫn trên Google Scholar cần nhóm tự tra lại bằng trình duyệt** trước khi đưa vào báo cáo cuối kỳ.

## 1. Thông tin tác giả (cần tự xác nhận lại trên DBLP/Scopus/Google Scholar)

| Tác giả | Đơn vị (theo bài) | Semantic Scholar (12/12/2026) |
|---|---|---|
| Filippo Scaramuzza (tác giả 1) | Eindhoven University of Technology; Tilburg University | authorId 2308565404, 11 bài, 44 trích dẫn, h-index 3 |
| Damian A. Tamburri (tác giả cuối) | University of Sannio; JADS / NXP Semiconductors | authorId 144273542, 274 bài, 5.451 trích dẫn, h-index 37 |

Bài chỉ có hai tác giả nên không cần chọn tác giả 1, 2 và cuối. Số liệu DBLP/Scopus/Google Scholar chưa lấy được vì các trang này chặn bot. Nhóm cần mở ba trang đó, chụp màn hình và ghi ngày tra cứu.

## 2. Bài báo tham chiếu tới paper (citing papers)

| # | Bài | Ghi chú |
|---|---|---|
| 1 | S. Yagi, *When Good Control Hides Drift: Monitoring and Recovering Neural Motor-Control Fleets at the Extreme Edge*, IEEE CloudCom 2026, DOI 10.1109/CloudCom71355.2026.00078 | Semantic Scholar liệt kê đây là bài trích dẫn duy nhất. **Chưa xác minh được nội dung**: tìm kiếm web không ra bản toàn văn. Chủ đề (giám sát trôi phân phối cho mô hình nhỏ ở biên) gần với hướng *drift detection* mà paper đề xuất ở mục X, nên có thể là trích dẫn thật. Cần mở DOI để kiểm tra trước khi dùng. |

Paper mới công bố (6/2026) nên số trích dẫn rất ít. Khi trình bày, có thể bổ sung **các công trình cùng hướng nhưng không trích dẫn paper**, và ghi rõ là "công trình liên quan", không phải "bài trích dẫn":

- M. Leroux et al., *TinyMLOps: Operational Challenges for Widespread Edge AI Adoption*, arXiv:2203.10923, 2022. Bài đặt tên khái niệm TinyMLOps: quản lý phiên bản, giám sát và bảo vệ mô hình trên thiết bị nhỏ.
- H. Ren et al., *On-device Online Learning and Semantic Management of TinyML Systems*, arXiv:2405.07601, 2024. Bài cho thiết bị học tiếp trên chip để xử lý trôi phân phối, liên quan đến mở rộng E5 của nhóm.

## 3. Bài báo được paper tham chiếu: nhóm liên quan nhất

Danh sách đủ có 32 mục ([1]–[32]). Số trích dẫn lấy từ Semantic Scholar ngày 12/12/2026. Dưới đây là các mục liên quan trực tiếp tới phương pháp, chia theo vai trò.

| Vai trò trong paper | Tài liệu | Trích dẫn (S2) | Liên hệ với phần mở rộng của nhóm |
|---|---|---|---|
| Nền MLOps | [1] Kreuzberger, Kühl, Hirschl, *MLOps: Overview, Definition, and Architecture*, IEEE Access 2023 | 853 | Khung vòng đời mô hình. Mở rộng E5 và T2 thuộc khâu huấn luyện lại liên tục. |
| MLOps bền vững | [2] Tamburri, *Sustainable MLOps: Trends and Challenges*, SYNASC 2020 | 122 | Bài trước của tác giả cuối. |
| TinyML trên MCU | [3] Osman et al., *TinyML Platforms Benchmarking*, ApplePies 2021 | 31 | Cơ sở cho đánh giá bộ nhớ 32 kB. Liên hệ với T1 và T3. |
| MLOps công nghiệp | [4] Faubel, Schmid, Eichelberger, *MLOps Challenges in Industry 4.0*, SN Comp. Sci. 2023 | 39 | Thách thức dữ liệu dị thể ở nhà máy. |
| **Học máy có tri thức** | [12] von Rueden et al., *Informed Machine Learning – A Taxonomy and Survey*, IEEE TKDE 2021 | 997 | Lý thuyết nền cho việc đưa tri thức vào đặc trưng. Các mở rộng E2 và E3 là "tri thức khoa học" (hình học dụng cụ, dữ liệu thành phần) nhúng ở khâu biểu diễn. |
| **Giải thích có tri thức** | [13] Beckh et al., *Explainable ML with Prior Knowledge: An Overview*, arXiv 2021 | 35 | Ủng hộ mô hình tuyến tính có thể giải thích. Mở rộng E6 (GAM-lite) vẫn giữ tính giải thích theo từng biến. |
| **ML lai vật lý** | [14] Karniadakis et al., *Physics-informed Machine Learning*, Nat. Rev. Phys. 2021 | 10.547 | E2b mã hóa độ trễ vật lý 15 m/v thay cho cửa sổ thời gian cố định. |
| ML an toàn cho CPS | [10] Gu & Easwaran, ICCPS 2019; [11] Gharib et al., DSN-W 2018; [24] Pereira & Thomas, MAKE 2020 | 33 / 26 / 87 | Yêu cầu bất định và an toàn. Liên hệ với kiểm định thống kê E4. |
| Quy trình ML | [21] Kolltveit & Li, SE4RAI 2022; [22] Studer et al., *CRISP-ML(Q)*, MAKE 2021 | 45 / 298 | Khâu đánh giá chất lượng và giám sát sau triển khai. |
| CI/CD cho CPS | [23] Zampetti, Tamburri et al., ACM TOSEM 2022 | 38 | Bài trước của tác giả cuối. |
| Miền ứng dụng | [25] Warringa et al., *Modelling the waterjet cable trenching process on sand dunes*, WODCON 2019; [30] Atangana Njock et al., *Perspective Review on Subsea Jet Trenching*, JMSE 2020; [31] Pyrah, MTS J. 2010 | 2 / 23 / 7 | Cơ học đào bằng tia nước. Đây là cơ sở cho mô hình lực trong *digital twin* của nhóm. |

Các mục còn lại ([5]–[9], [15]–[20], [26]–[29], [32]) là bối cảnh: CPS, thị trường, điều khiển dự báo, điện gió ngoài khơi và phương pháp nghiên cứu tình huống.

## 4. Tài liệu ngoài bài dùng cho phần mở rộng phương pháp (nguồn chuẩn, tiếng Anh)

| Mở rộng | Nguồn |
|---|---|
| E3 – biến đổi log-ratio đẳng cự (ILR) cho tỷ phần tầng đất | J. J. Egozcue, V. Pawlowsky-Glahn, G. Mateu-Figueras, C. Barceló-Vidal, "Isometric logratio transformations for compositional data analysis," *Mathematical Geology* 35(3):279–300, 2003. J. Aitchison, *The Statistical Analysis of Compositional Data*, Chapman & Hall, 1986. |
| E4 – meta-analysis hiệu ứng ngẫu nhiên giữa các cáp | R. DerSimonian, N. Laird, "Meta-analysis in clinical trials," *Controlled Clinical Trials* 7(3):177–188, 1986. J. P. T. Higgins, S. G. Thompson, "Quantifying heterogeneity in a meta-analysis," *Stat. Med.* 21:1539–1558, 2002 (I²). |
| E4 – kiểm soát FDR | Y. Benjamini, Y. Hochberg, "Controlling the false discovery rate," *J. R. Stat. Soc. B* 57(1):289–300, 1995. |
| E4 – bootstrap khối cho chuỗi tự tương quan | H. R. Künsch, "The jackknife and the bootstrap for general stationary observations," *Ann. Statist.* 17(3):1217–1241, 1989. |
| E5 – trôi khái niệm, quên theo thời gian | J. Gama, I. Žliobaitė, A. Bifet, M. Pechenizkiy, A. Bouchachia, "A survey on concept drift adaptation," *ACM Computing Surveys* 46(4):44, 2014. |
| E6 – mô hình cộng tính có thể giải thích | T. Hastie, R. Tibshirani, *Generalized Additive Models*, Chapman & Hall, 1990. Y. Lou, R. Caruana, J. Gehrke, "Intelligible models for classification and regression," KDD 2012. |
| E1 – đánh giá theo sự kiện, cảnh báo sớm | N. Laptev, S. Amizadeh, I. Flint, "Generic and scalable framework for automated time-series anomaly detection," KDD 2015. A. Lavin, S. Ahmad, "Evaluating real-time anomaly detection algorithms – the Numenta Anomaly Benchmark," IEEE ICMLA 2015. |
| T1 – thống kê trượt O(1) | B. P. Welford, "Note on a method for calculating corrected sums of squares and products," *Technometrics* 4(3):419–420, 1962. |
| T3 – lượng tử hóa | B. Jacob et al., "Quantization and training of neural networks for efficient integer-arithmetic-only inference," CVPR 2018. |

**Lưu ý dùng nguồn.** Chỉ dùng nguồn tiếng Anh chuẩn ở trên. Trước khi nộp, đối chiếu năm, tập và trang trên DOI hoặc Google Scholar.
