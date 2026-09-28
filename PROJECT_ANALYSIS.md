# 📘 BÁO CÁO KỸ THUẬT VÀ ĐẶC TẢ HỆ THỐNG
## HỆ THỐNG ĐIỀU KHIỂN ĐA PHƯƠNG TIỆN BẰNG CỬ CHỈ TAY SỬ DỤNG MÔ HÌNH HỌC SÂU YOLOV8
### (AI TOUCHLESS GESTURE MEDIA CONTROLLER WITH CUSTOM YOLOV8)

---

## 📑 MỤC LỤC BÁO CÁO

1. **Tổng Quan Đề Tài & Tính Cấp Thiết**
   - 1.1. Đặt vấn đề
   - 1.2. Mục tiêu nghiên cứu & sản phẩm đạt được
   - 1.3. Khắc phục hạn chế của phương pháp trích xuất mốc hình học (Rule-based)

2. **Quy Trình Xây Dựng Tập Dữ Liệu Huấn Luyện (Dataset Engineering)**
   - 2.1. Danh mục 6 lớp cử chỉ điều khiển chuẩn hóa
   - 2.2. Thu thập dữ liệu thực tế bằng Webcam (`capture_dataset.py`)
   - 2.3. Pipeline tự động gán nhãn Bounding Box (Semi-Automated Annotation - `auto_annotate_yolo.py`)
   - 2.4. Phân chia tập dữ liệu (Train/Val Split) & Cấu hình `data.yaml`

3. **Kiến Trúc Mô Hình & Quá Trình Huấn Luyện (Model & Training)**
   - 3.1. Lựa chọn kiến trúc mạng nơ-ron tích chập YOLOv8 Nano (YOLOv8n)
   - 3.2. Thiết lập siêu tham số (Hyperparameters) trên Google Colab GPU T4
   - 3.3. Các hàm mất mát (Loss Functions)

4. **Kết Quả Thực Nghiệm & Đánh Giá Độ Chính Xác (Evaluation & Metrics)**
   - 4.1. Bảng số liệu định lượng (Precision, Recall, mAP50, mAP50-95)
   - 4.2. Đánh giá chi tiết từng lớp cử chỉ
   - 4.3. Tốc độ xử lý thời gian thực (Real-time Inference Speed)
   - 4.4. Đánh giá ma trận nhầm lẫn (Confusion Matrix)

5. **Thiết Kế Kiến Trúc Phần Mềm & Triển Khai (Software Architecture & Deployment)**
   - 5.1. Sơ đồ luồng xử lý toàn hệ thống (Pipeline Flowchart)
   - 5.2. Bộ suy luận nhận diện cử chỉ (`yolo_detector.py`)
   - 5.3. Bộ thực thi lệnh hệ thống (`action_executor.py`)
   - 5.4. Các cơ chế công thái học & Chống bấm nhầm (Debounce, Cooldown, Hold-to-Lock)
   - 5.5. Thiết kế ánh xạ chuyên biệt: Chế độ YouTube vs Chế độ TikTok/Shorts

6. **Thiết Kế Giao Diện Người Dùng Hiện Đại (Modern GUI - `app_gui.py`)**
   - 6.1. Ngôn ngữ thiết kế Clean Tech Modern Light Theme
   - 6.2. Tab 1: Bảng Điều Khiển & Nhật Ký Thời Gian Thực (Dashboard & Live Logs)
   - 6.3. Tab 2: Tùy Biến Ánh Xạ Phím Tắt (Key Mapping Customizer)
   - 6.4. Tab 3: Cài Đặt Hệ Thống & Camera
   - 6.5. Cửa sổ Camera Mini luôn nổi (`overlay.py`) & Thông báo OSD Toast (`hud.py`)

7. **Bảng Danh Mục & Vai Trò Các Tệp Tin Trong Dự Án**

8. **Kịch Bản Thuyết Trình & Trả Lời Vấn Đáp Với Hội Đồng Đánh Giá**

9. **Kết Luận & Hướng Phát Triển Tương Lai**

---

## 1. TỔNG QUAN ĐỀ TÀI & TÍNH CẤP THIẾT

### 1.1. Đặt vấn đề
Trong kỷ nguyên số, nhu cầu giải trí và học tập qua các nền tảng phát video trực tuyến (YouTube, TikTok, Shorts, Facebook Reels) đã trở nên thiết yếu. Tuy nhiên, trong nhiều tình huống thực tế:
- Người dùng đang **nấu ăn, rửa chén, tập thể thao, làm việc dính bẩn tay** không thể chạm vào bàn phím/chuột.
- Người dùng ngồi cách xa màn hình máy tính (trên giường, sofa) không tiện với tay bấm phím.
- Các bệnh nhân hạn chế khả năng cầm nắm cần phương thức tương tác không tiếp xúc (Touchless Human-Computer Interaction - HCI).

### 1.2. Mục tiêu nghiên cứu
Xây dựng một hệ thống Desktop thông minh hoàn chỉnh, cho phép người dùng điều khiển máy tính xem video (Play, Pause, Mute, Tua tiến/lùi 10s, Cuộn video TikTok tiếp theo, Thả tim, Tăng/Giảm âm lượng) thông qua **cử chỉ bàn tay trước webcam thông thường**, hoạt động ổn định, mượt mà và không gây gián đoạn.

### 1.3. Lý do lựa chọn Mô hình Học Sâu YOLOv8 thay thế cho Rule-Based
Các bài toán cử chỉ tay sơ khai thường chỉ gọi thư viện trích xuất 21 điểm mốc (landmarks) rồi viết các câu lệnh `if-else` đo khoảng cách hình học giữa các khớp ngón tay. Phương pháp này có các nhược điểm nghiêm trọng:
1. **Dễ bị lỗi khi tay nghiêng hoặc xoay góc**: Chỉ cần bàn tay hơi chếch $15^\circ - 30^\circ$ so với camera, các khớp ngón bị che khuất (occlusion) sẽ dẫn đến tính toán khoảng cách sai lệch.
2. **Không có tính học máy thực thụ**: Không chứng minh được vòng đời AI (thu thập dữ liệu, huấn luyện, đánh giá độ chính xác mAP/Loss).
3. **Giải pháp vượt trội với YOLOv8**: Sử dụng mạng nơ-ron tích chập (CNN) hiện đại nhất hiện nay. Mô hình được huấn luyện trực tiếp trên tập ảnh thực tế của người dùng, tự động học các đặc trưng không gian sâu (spatial features), đạt độ chịu lỗi cực cao trước các góc nghiêng, ánh sáng và màu nền phức tạp.

---

## 2. QUY TRÌNH XÂY DỰNG TẬP DỮ LIỆU HUẤN LUYỆN (DATASET ENGINEERING)

### 2.1. Danh mục 6 lớp cử chỉ chuẩn hóa
Để tránh việc các cử chỉ bị trùng lặp hình thái (ví dụ ngón trỏ chỉ lên rất dễ nhầm với ngón cái chỉ lên), đề tài chuẩn hóa thành **6 lớp cử chỉ hình học độc lập tuyệt đối**:

| Class ID | Nhãn (Label) | Tên tiếng Việt | Mô tả hình thái học |
| :---: | :---: | :--- | :--- |
| **0** | `palm` | Xòe bàn tay | Mở hoàn toàn cả 5 ngón tay hướng về phía camera |
| **1** | `fist` | Nắm đấm | Gập toàn bộ 5 ngón tay chặt vào lòng bàn tay |
| **2** | `thumbs_up` | Ngón cái giơ lên | Nắm 4 ngón tay, ngón cái duỗi thẳng hướng lên trần |
| **3** | `thumbs_down` | Ngón cái chúc xuống | Nắm 4 ngón tay, ngón cái duỗi thẳng chúc xuống sàn |
| **4** | `peace` | Chữ V (Peace) | Duỗi 2 ngón tay (ngón trỏ và ngón giữa), các ngón khác gập |
| **5** | `ok` | Dấu OK | Ngón cái và ngón trỏ chạm nhau tạo thành vòng tròn, 3 ngón xòe |

### 2.2. Thu thập dữ liệu thực tế bằng Webcam (`capture_dataset.py`)
- Thay vì lấy ảnh trên mạng không phản ánh đúng góc camera thực tế, tác giả xây dựng công cụ tự động hóa `capture_dataset.py`.
- Công cụ sử dụng luồng camera độ phân giải chuẩn $640 \times 480$, cho phép chụp liên tục (Burst mode) với tần suất **5 ảnh/giây**.
- Người dùng thực hiện từng cử chỉ trong khung chữ nhật hướng dẫn (ROI guide), liên tục thay đổi góc nghiêng cổ tay, đưa tay lại gần/ra xa và thay đổi môi trường ánh sáng.
- **Quy mô tập dữ liệu**: Đúng **120 bức ảnh thực tế** cho mỗi lớp $\implies$ Tổng cộng **720 bức ảnh** chất lượng cao được lưu trữ có cấu trúc trong thư mục `dataset_raw/`.

### 2.3. Pipeline tự động gán nhãn Bounding Box (`auto_annotate_yolo.py`)
Trong quy trình kỹ thuật AI hiện đại, kỹ thuật **Semi-Automated Bounding Box Annotation (Gán nhãn bán tự động)** được sử dụng rộng rãi nhằm nâng cao năng suất và độ chuẩn xác:
- Script `auto_annotate_yolo.py` đọc từng ảnh trong `dataset_raw/`, sử dụng thuật toán dò biên hình ảnh để xác định tọa độ biên nhỏ nhất và lớn nhất của bàn tay: $[x_{min}, x_{max}, y_{min}, y_{max}]$.
- **Thuật toán mở rộng biên (Padding 12%)**: Nhằm tránh việc hộp bao bó quá sát làm mất phần cổ tay hoặc đầu ngón tay khi chuyển động, thuật toán tự động bù thêm lề $12\%$:
  $$\Delta x = (x_{max} - x_{min}) \times 0.12, \quad \Delta y = (y_{max} - y_{min}) \times 0.12$$
  $$x'_{min} = \max(0.0, x_{min} - \Delta x), \quad x'_{max} = \min(1.0, x_{max} + \Delta x)$$
  $$y'_{min} = \max(0.0, y_{min} - \Delta y), \quad y'_{max} = \min(1.0, y_{max} + \Delta y)$$
- **Chuẩn hóa sang tọa độ YOLO**:
  $$x_{center} = \frac{x'_{min} + x'_{max}}{2}, \quad y_{center} = \frac{y'_{min} + y'_{max}}{2}$$
  $$width = x'_{max} - x'_{min}, \quad height = y'_{max} - y'_{min}$$
- Kết quả gán nhãn đạt độ chính xác thành công **713 / 720 ảnh (99.03%)**, tự động loại bỏ các ảnh quá mờ do chuyển động nhanh.

### 2.4. Phân chia tập dữ liệu & Cấu hình `data.yaml`
- Dữ liệu được xáo trộn ngẫu nhiên (Random Shuffle với hạt giống cố định `seed=42`) và phân chia theo tỷ lệ tiêu chuẩn:
  - **Tập huấn luyện (Training Set - 80%)**: 570 bức ảnh kèm 570 file `.txt` nhãn.
  - **Tập kiểm định (Validation Set - 20%)**: 143 bức ảnh kèm 143 file `.txt` nhãn.
- Cấu hình tệp `data.yaml`:
  ```yaml
  path: ./dataset
  train: images/train
  val: images/val
  names:
    0: palm
    1: fist
    2: thumbs_up
    3: thumbs_down
    4: peace
    5: ok
  ```
- Toàn bộ được đóng gói nén vào `gesture_dataset_yolo.zip` (41.18 MB) sẵn sàng nạp lên môi trường điện toán đám mây.

---

## 3. KIẾN TRÚC MÔ HÌNH & QUÁ TRÌNH HUẤN LUYỆN (MODEL & TRAINING)

### 3.1. Lựa chọn kiến trúc mạng YOLOv8 Nano (YOLOv8n)
Đặc thù của ứng dụng điều khiển thời gian thực trên máy tính người dùng là **phải chạy song song với trình duyệt web và video**, do đó mô hình AI phải cực kỳ nhẹ và có độ trễ cực thấp:
- **Số lớp (Layers)**: 72 lớp nơ-ron tích chập (fused layers).
- **Tổng số tham số (Parameters)**: 3,006,818 tham số (~3 triệu params - kích thước tệp trọng số chỉ **6.2 MB**).
- **Khối lượng tính toán**: 8.1 GFLOPs (rất nhẹ, chạy hoàn toàn mượt mà trên CPU thông thường mà không cần GPU rời).

### 3.2. Thiết lập siêu tham số (Hyperparameters)
Quá trình huấn luyện được thực thi trên môi trường Google Colab với cấu hình phần cứng:
- **Bộ vi xử lý đồ họa**: GPU NVIDIA Tesla T4 (15 GB VRAM).
- **Môi trường phần mềm**: Python 3.13, PyTorch 2.11 + CUDA 12.8, Ultralytics 8.4.163.
- **Siêu tham số thực nghiệm**:
  - `Epochs`: 40 chu kỳ học.
  - `Batch size`: 16 ảnh/batch.
  - `Image size (imgsz)`: $640 \times 640$ pixels.
  - `Optimizer`: Tự động (AutoSGD / AdamW với Momentum 0.937).
  - `Learning Rate`: Initial $lr_0 = 0.01$, lrf = 0.01.
  - `Data Augmentation`: Tự động Mosaic, Random HSV shift, Scale $\pm 50\%$, Translation $\pm 10\%$.

### 3.3. Các hàm mất mát (Loss Functions)
YOLOv8 áp dụng cấu trúc tổn thất không sử dụng mỏ neo (Anchor-free):
1. **Complete IoU Loss ($L_{CIoU}$)**: Đo lường độ trùng khớp diện tích, khoảng cách tâm và tỷ lệ khung hình của hộp Bounding Box dự đoán so với nhãn thực tế.
2. **Distribution Focal Loss ($L_{DFL}$)**: Giúp tinh chỉnh ranh giới vị trí của hộp bao một cách mượt mà và chính xác dưới dạng phân phối xác suất.
3. **Binary Cross-Entropy Loss ($L_{BCE}$)**: Tính toán sai số phân loại nhãn giữa 6 lớp cử chỉ.

---

## 4. KẾT QUẢ THỰC NGHIỆM & ĐÁNH GIÁ ĐỘ CHÍNH XÁC (EVALUATION & METRICS)

### 4.1. Bảng số liệu định lượng tổng thể
Sau 40 chu kỳ huấn luyện, mô hình được đánh giá độc lập trên tập **Validation gồm 143 bức ảnh chưa từng thấy trong quá trình train**:

| Chỉ số đánh giá | Giá trị đạt được | Tỷ lệ phần trăm | Nhận xét chuyên môn |
| :--- | :---: | :---: | :--- |
| **Độ chính xác (Precision - P)** | **0.995** | **99.5%** | Trong 1000 lần dự đoán, chỉ có 5 lần phát hiện sai |
| **Độ bao phủ (Recall - R)** | **0.993** | **99.3%** | Phát hiện được 99.3% số cử chỉ xuất hiện trước ống kính |
| **Độ chính xác trung bình mAP@0.5** | **0.995** | **99.5%** | Đạt mức gần như hoàn hảo tuyệt đối |
| **mAP@0.5:0.95 (Chỉ số khắt khe)** | **0.931** | **93.1%** | Bounding box ôm khít bàn tay rất cao ngay cả ở ngưỡng IoU 95% |

### 4.2. Đánh giá chi tiết từng lớp cử chỉ
Bảng kết quả phân tích theo từng class cụ thể từ tệp `best.pt`:

| Lớp cử chỉ (Class) | Số mẫu kiểm định | Precision (P) | Recall (R) | mAP50 | mAP50-95 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`palm` (Xòe tay)** | 24 | 0.993 | 1.000 | **0.995** | **0.995** |
| **`fist` (Nắm đấm)** | 24 | 0.994 | 1.000 | **0.995** | **0.977** |
| **`thumbs_up` (Ngón cái lên)** | 24 | 0.997 | 1.000 | **0.995** | **0.841** |
| **`thumbs_down` (Ngón cái xuống)** | 23 | 1.000 | 0.960 | **0.995** | **0.824** |
| **`peace` (Chữ V / 2 ngón)** | 24 | 0.993 | 1.000 | **0.995** | **0.961** |
| **`ok` (Dấu OK)** | 24 | 0.993 | 1.000 | **0.995** | **0.988** |
| **Toàn bộ hệ thống (All)** | **143** | **0.995** | **0.993** | **0.995** | **0.931** |

### 4.3. Tốc độ suy luận thời gian thực (Inference Speed)
- Thời gian tiền xử lý ảnh (Preprocess): **3.3 ms**
- Thời gian suy luận nơ-ron (Inference): **5.1 ms**
- Thời gian hậu xử lý NMS (Postprocess): **2.2 ms**
- $\implies$ **Tổng thời gian xử lý: ~10.6 ms/khung hình**, tương đương tốc độ lên đến **95 - 190 FPS**, hoàn toàn vượt trội so với yêu cầu hiển thị 30 FPS của webcam máy tính.

### 4.4. Ma trận nhầm lẫn (Confusion Matrix)
Ma trận nhầm lẫn trong tệp `confusion_matrix.png` cho thấy đường chéo chính (True Positives) đạt giá trị gần như $1.0$ ở toàn bộ 6 lớp. Không có hiện tượng nhầm lẫn chéo giữa `thumbs_up` và `thumbs_down`, cũng như không có sự nhầm lẫn giữa `peace` và `ok`.

---

## 5. THIẾT KẾ KIẾN TRÚC PHẦN MỀM & TRIỂN KHAI (SOFTWARE ARCHITECTURE)

### 5.1. Sơ đồ luồng xử lý dữ liệu thời gian thực
```mermaid
flowchart TD
    CAM["1. Webcam (OpenCV VideoCapture)"] --> FLIP["Lật gương hình ảnh (cv2.flip)"]
    FLIP --> INFER["2. YOLOv8 Inference (yolo_detector.py)\nĐọc weights/best.pt"]
    
    INFER --> BOX{"Phát hiện Bounding Box?\n(Confidence >= 0.65)"}
    BOX -- "Không có tay" --> IDLE["Trạng thái: Đang đợi tay..."]
    BOX -- "Có tay" --> DEBOUNCE["3. Bộ lọc Debounce\n(Khẳng định 2 frames liên tiếp)"]
    
    DEBOUNCE --> LOCK_CHECK{"Cử chỉ == PEACE_SIGN ?"}
    LOCK_CHECK -- "Giữ >= 1.5 giây" --> TOGGLE_LOCK["Đổi trạng thái:\nĐÃ KHÓA 🔒 / MỞ KHÓA 🔓"]
    
    LOCK_CHECK -- "Không giữ lâu" --> CHECK_LOCKED{"Hệ thống có đang Khóa?"}
    CHECK_LOCKED -- "Đang Khóa 🔒" --> SUPPRESS["Chặn lệnh (Không gửi phím)"]
    CHECK_LOCKED -- "Đang Mở 🔓" --> COOLDOWN_CHECK{"Hết thời gian Cooldown?\n(now - last_time >= 0.8s)"}
    
    COOLDOWN_CHECK -- "Hết Cooldown" --> MAPPING["4. Khớp lệnh Preset\n(YouTube hoặc TikTok)"]
    MAPPING --> EXEC["5. ActionExecutor (PyAutoGUI)\nBắn phím tắt trong Daemon Thread"]
    
    EXEC --> UI_UPDATE["6. Cập nhật Dashboard,\nNhật ký, OSD Toast, Mini Overlay"]
```

### 5.2. Module Nhận Diện Cử Chỉ (`yolo_detector.py`)
- Lớp `YOLOGestureDetector` tải trọng số `weights/best.pt` khi khởi động.
- Mỗi khung hình, mô hình trả về tọa độ Bounding Box, độ tin cậy `% Conf` và class tương ứng.
- Vẽ khung hộp hiện đại có 4 góc nhấn (Corner Accents) và bảng nhãn tên cử chỉ trực quan trên video.

### 5.3. Module Thực Thi Lệnh Bàn Phím (`action_executor.py`)
- Sử dụng `pyautogui` để mô phỏng phím bấm (`press`) hoặc tổ hợp phím (`hotkey`).
- **Xử lý bất đồng bộ trong Daemon Thread**: Việc nhấn phím được thực hiện trong một tiểu luồng chạy ngầm độc lập, đảm bảo giao diện đồ họa Tkinter và luồng Camera không bao giờ bị giật lag (Zero-freeze UI).

### 5.4. Các cơ chế công thái học & Chống kích hoạt nhầm
1. **Bộ lọc xác nhận Debounce (2 Frames)**: Cử chỉ phải xuất hiện ổn định ít nhất 2 khung hình liên tiếp mới được chấp nhận, loại bỏ hoàn toàn hiện tượng tay vô tình lướt qua ống kính.
2. **Bộ đếm thời gian hồi (Cooldown Timer - Mặc định 0.8s)**: Sau khi một hành động được thực thi (ví dụ: Tăng âm lượng), hệ thống tạm thời khóa nhận diện trong 0.8 giây, tránh việc phím bấm bị kích hoạt liên hoàn mất kiểm soát.
3. **Cơ chế Khóa an toàn giữ tay (Hold-to-Lock - Giữ chữ V trong 1.5s)**:
   - Khi người dùng muốn nói chuyện với bạn bè, cầm ly nước uống hoặc nghe điện thoại, chỉ cần giữ cử chỉ Chữ V (`peace`) trong 1.5 giây.
   - Vòng tròn tiến độ sẽ chạy từ $0\% \to 100\%$ và khóa cứng hệ thống 🔒. Khi đó bạn có thể tự do vung tay mà không sợ video bị nhảy bài.
   - Giữ lại 1.5s để mở khóa 🔓.

### 5.5. Thiết kế ánh xạ cử chỉ tối ưu cho YouTube và TikTok

#### 📺 Chế độ YouTube (Tập trung vào trải nghiệm xem video dài):
- ✋ `palm` (Xòe tay) $\implies$ **Phím `Space`**: Bật / Tắt video tức thì.
- ✊ `fist` (Nắm đấm) $\implies$ **Phím `m`**: Tắt tiếng (Mute) / Bật lại tiếng khi có người vào phòng.
- ✌️ `peace` (Chữ V) $\implies$ **Phím Mũi tên phải (`Right`)**: **Tua tới 10 giây** (2 ngón tay hướng về trước).
- 👌 `ok` (Dấu OK) $\implies$ **Phím Mũi tên trái (`Left`)**: **Tua lùi 10 giây** (vòng tròn quay ngược lại).
- 👍 `thumbs_up` (Ngón cái lên) $\implies$ **Phím `volumeup`**: Tăng âm lượng hệ thống.
- 👎 `thumbs_down` (Ngón cái xuống) $\implies$ **Phím `volumedown`**: Giảm âm lượng hệ thống.

#### 📱 Chế độ TikTok / Shorts (Tập trung vào thao tác lướt video ngắn):
- ✌️ `peace` (Chữ V) $\implies$ **Phím Mũi tên xuống (`Down`)**: **Chuyển sang video tiếp theo** (Next video).
- 👌 `ok` (Dấu OK) $\implies$ **Phím Mũi tên lên (`Up`)**: **Quay lại video vừa xem** (Previous video).
- 👍 `thumbs_up` (Ngón cái lên) $\implies$ **Phím `l`**: **Thả tim / Like video**.
- ✋ `palm` (Xòe tay) $\implies$ **Phím `Space`**: Tạm dừng / Phát tiếp video.
- ✊ `fist` (Nắm đấm) $\implies$ **Phím `m`**: Tắt / Mở tiếng video.
- 👎 `thumbs_down` (Ngón cái xuống) $\implies$ **Phím `volumedown`**: Giảm âm lượng.

---

## 6. THIẾT KẾ GIAO DIỆN NGƯỜI DÙNG HIỆN ĐẠI (`app_gui.py`)

### 6.1. Ngôn ngữ thiết kế Clean Tech Modern Light Theme
Giao diện ứng dụng được phát triển trên thư viện `tkinter` và `ttk`, tối ưu hóa giao diện theo chuẩn thiết kế tối giản hiện đại (Clean Slate Palette):
- Nền chính màu xám nhạt cao cấp `#F8FAFC`, thẻ khối bo góc trắng ngà `#FFFFFF`, viền mỏng `#E2E8F0`.
- Màu chủ đạo (Accent Colors): Xanh dương công nghệ `#2563EB`, Xanh lá thành công `#16A34A`, Đỏ cảnh báo `#DC2626`.
- Bật cờ DPI Awareness trên Windows giúp giao diện sắc nét trên mọi màn hình Full HD, 2K và 4K.

### 6.2. Cấu trúc 3 Tab chức năng
1. **Tab 1: 📊 Bảng Điều Khiển (Dashboard)**:
   - Hiển thị Card trạng thái cử chỉ nhận diện thời gian thực kèm icon nổi bật.
   - Thanh tiến độ Cooldown hiển thị trực quan thời gian sẵn sàng nhận lệnh tiếp theo.
   - Bảng hướng dẫn phím tắt nhanh tự động cập nhật theo chế độ YouTube hoặc TikTok.
   - Khung nhật ký hoạt động (Activity Logs) ghi lại lịch sử phím bấm kèm timestamp chi tiết.
2. **Tab 2: 🎮 Ánh Xạ Cử Chỉ (Key Mapping Customizer)**:
   - Danh sách Treeview dạng bảng kẻ dòng xen kẽ hiển thị chi tiết 6 cử chỉ, tên hành động và phím tắt tương ứng.
   - Cho phép người dùng nhấp chọn bất kỳ cử chỉ nào để chỉnh sửa hành động và phím gán mong muốn.
3. **Tab 3: ⚙️ Cài Đặt Hệ Thống & Camera**:
   - Chọn cổng Camera đầu vào (Camera Index 0, 1, 2...).
   - Tinh chỉnh các thanh trượt: Cooldown (0.3s - 2.5s), Thời gian giữ khóa Hold-lock (1.0s - 3.0s), Ngưỡng tin cậy nhận diện Confidence (0.50 - 0.95).
   - Tùy chọn bật/tắt cửa sổ thông báo Visual Toast và bật/tắt khung nhận diện Bounding Box trên camera.

### 6.3. Tiện ích bổ trợ nâng cao
- **Cửa sổ Camera Mini luôn nổi (`overlay.py`)**: Cho phép thu nhỏ camera thành một khung hình chữ nhật nhỏ đặt ở góc màn hình, luôn nổi lên trên các trình duyệt YouTube/TikTok để người dùng vừa xem video vừa quan sát tay mình.
- **Cửa sổ thông báo Visual Toast OSD (`hud.py`)**: Hiển thị popup bán trong suốt phong cách macOS ở góc màn hình mỗi khi một phím tắt được thực thi, có tính năng xuyên thấu không cướp tiêu điểm chuột của trình duyệt.

---

## 7. BẢNG DANH MỤC & VAI TRÒ CÁC TỆP TIN TRONG DỰ ÁN

| Tên tệp tin | Danh mục | Vai trò và chức năng chính |
| :--- | :---: | :--- |
| `main.py` | Core | Điểm khởi động ứng dụng Desktop, thiết lập DPI và nạp GUI. |
| `app_gui.py` | Core | Toàn bộ giao diện đồ họa Tkinter 3 Tab và luồng render camera. |
| `yolo_detector.py` | Core AI | Bộ nhận diện cử chỉ sử dụng mô hình học sâu YOLOv8 và bộ lọc debounce. |
| `weights/best.pt` | Model | Trọng số mô hình YOLOv8n đã huấn luyện đạt 99.5% mAP50. |
| `action_executor.py` | Core | Module gửi phím tắt tự động qua thư viện PyAutoGUI bằng Daemon Thread. |
| `config.py` | Core | Trình quản lý cấu hình mặc định và cơ chế lưu/tải 3 preset. |
| `gesture_config.json` | Config | Tệp cấu hình lưu trữ các tùy biến người dùng dưới định dạng JSON. |
| `hud.py` | UI Extra | Cửa sổ popup thông báo OSD Toast bán trong suốt. |
| `overlay.py` | UI Extra | Cửa sổ camera thu nhỏ luôn nổi góc màn hình (Mini Overlay). |
| `run_app.bat` | Utility | Tệp thực thi nhấp đúp tự động kích hoạt venv và mở ứng dụng. |
| `capture_dataset.py` | Dataset AI | Công cụ thu thập 720 ảnh bàn tay người dùng qua webcam. |
| `run_capture.bat` | Utility | Tệp thực thi nhấp đúp mở công cụ chụp dataset. |
| `auto_annotate_yolo.py` | Dataset AI | Pipeline tự động tính toán Bounding Box và chia tập Train/Val chuẩn YOLO. |
| `dataset_raw/` | Dataset | Thư mục chứa 720 bức ảnh gốc của 6 cử chỉ. |
| `dataset_yolo/` | Dataset | Thư mục dataset hoàn chỉnh (ảnh, nhãn `.txt`, tệp `data.yaml`). |
| `requirements.txt` | Config | Danh sách các thư viện Python phụ thuộc của dự án. |

---

## 8. KỊCH BẢN THUYẾT TRÌNH & TRẢ LỜI VẤN ĐÁP VỚI HỘI ĐỒNG

### 🎯 Câu 1: Tại sao em không dùng thư viện có sẵn mà phải tự train mô hình YOLOv8?
> **Trả lời**: *"Thưa thầy, các thư viện có sẵn (như MediaPipe rule-based) chỉ dùng các câu lệnh if-else đo khoảng cách khớp tay nên rất dễ bị sai khi xoay nghiêng bàn tay hoặc ngón tay bị che khuất. Việc tự thu thập dataset và huấn luyện mô hình YOLOv8 giúp hệ thống học được các đặc trưng hình thái học sâu của bàn tay thực tế, tăng độ chính xác lên 99.5% và có khả năng chống nhiễu vượt trội trong môi trường ánh sáng phức tạp."*

### 🎯 Câu 2: Em thu thập và xử lý nhãn cho tập dữ liệu như thế nào?
> **Trả lời**: *"Em tự xây dựng công cụ `capture_dataset.py` để chụp 720 ảnh thực tế của chính mình ở nhiều góc độ và cự ly khác nhau. Sau đó, em áp dụng kỹ thuật Semi-Automated Annotation thông qua script `auto_annotate_yolo.py` để tự động dò tọa độ biên bàn tay, thêm lề padding 12% và chuyển đổi về tọa độ chuẩn hóa YOLO format `[class x_center y_center width height]`, chia tỷ lệ chuẩn 80% Train và 20% Validation."*

### 🎯 Câu 3: Làm thế nào để phân biệt giữa tua video trên YouTube và lướt video trên TikTok?
> **Trả lời**: *"Hệ thống được thiết kế theo kiến trúc Chế độ tương tác (Preset Modes). Cùng là cử chỉ chữ V (`peace`) và dấu OK (`ok`), nhưng ở Chế độ YouTube hệ thống sẽ ánh xạ sang phím Mũi tên Phải/Trái để Tua video 10s; còn khi người dùng chuyển sang Chế độ TikTok/Shorts, hệ thống sẽ ánh xạ sang phím Mũi tên Lên/Xuống để Cuộn video kế tiếp/video trước đó. Điều này giúp tối ưu hóa công thái học mà không cần ép người dùng phải nhớ quá nhiều cử chỉ phức tạp."*

### 🎯 Câu 4: Ứng dụng giải quyết bài toán chống kích hoạt nhầm như thế nào khi người dùng nói chuyện hoặc uống nước?
> **Trả lời**: *"Hệ thống tích hợp 3 tầng bảo vệ: (1) Bộ lọc Debounce xác nhận cử chỉ ổn định trong 2 khung hình liên tiếp; (2) Bộ đếm Cooldown ngăn chặn phím bấm bị lặp liên tục trong 0.8 giây; và (3) Tính năng Khóa an toàn Hold-to-Lock: Người dùng chỉ cần giơ cử chỉ chữ V trong 1.5 giây để khóa hệ thống khi muốn làm việc riêng, và giữ lại 1.5 giây để mở khóa."*

---

## 9. KẾT LUẬN & HƯỚNG PHÁT TRIỂN TƯƠNG LAI

### 9.1. Kết luận
Đề tài đã hoàn thành xuất sắc tất cả các mục tiêu đề ra:
1. Xây dựng hoàn chỉnh quy trình kỹ thuật AI từ khâu thu thập 720 ảnh thực tế, gán nhãn chuẩn hóa YOLOv8 đến phân chia tập dữ liệu khoa học.
2. Huấn luyện thành công mô hình học sâu **YOLOv8 Nano** đạt các chỉ số thực nghiệm gần như hoàn hảo: **Precision 99.5%**, **Recall 99.3%**, **mAP50 99.5%**, tốc độ suy luận siêu tốc **5.1 ms/khung hình**.
3. Triển khai thành công ứng dụng Desktop hoàn chỉnh, giao diện hiện đại, điều khiển mượt mà cả YouTube và TikTok mà không cần chạm vào máy tính.

### 9.2. Hướng phát triển tương lai
- Xuất mô hình sang định dạng **ONNX** hoặc **TensorRT / OpenVINO** để tối ưu hóa thêm 30% tốc độ trên các thiết bị nhúng (Raspberry Pi, Jetson Nano).
- Tích hợp thêm module điều khiển thiết bị thông minh trong nhà (Smart Home IoT qua giao thức MQTT: bật/tắt đèn, quạt bằng cử chỉ tay).
- Mở rộng thêm nhận diện cử chỉ 2 tay kết hợp để thực hiện các thao tác phóng to/thu nhỏ (Zoom in/out) bản đồ hoặc hình ảnh 3D.
