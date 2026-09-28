# 🖐️ AI Gesture Media Controller (YOLOv8 Desktop App)

Ứng dụng Desktop điều khiển máy tính và trình phát đa phương tiện không chạm bằng **Cử chỉ tay AI (Hand Gestures)** sử dụng mô hình học sâu **YOLOv8** đã huấn luyện (`weights/best.pt`), kết hợp **OpenCV** và giao diện đồ họa **Tkinter GUI**.

---

## 🌟 1. Danh Sách Cử Chỉ & Chức Năng (YOLOv8 Model)

Ứng dụng hỗ trợ các cấu hình linh hoạt (Presets): **YouTube**, **TikTok / Shorts** và **Custom tùy biến**.

### 🎥 Chế độ YouTube (Video Dài)
| Cử chỉ YOLOv8 | Hành động mô phỏng | Phím tắt hệ thống |
| :--- | :--- | :--- |
| ✋ **Xòe bàn tay (`OPEN_PALM`)** | Phát / Tạm dừng (Play / Pause) | `Space` |
| ✊ **Nắm đấm (`FIST`)** | Tắt tiếng / Bật tiếng (Mute / Unmute) | `M` |
| ✌️ **Chữ V / 2 ngón (`PEACE_SIGN`)** | Tua tới 10 giây | `Right Arrow` |
| 👌 **Dấu OK (`OK_PINCH`)** | Tua lùi 10 giây | `Left Arrow` |
| 👍 **Ngón cái lên (`THUMBS_UP`)** | Tăng âm lượng hệ thống | `Volume Up` |
| 👎 **Ngón cái xuống (`THUMBS_DOWN`)** | Giảm âm lượng hệ thống | `Volume Down` |

---

### 📱 Chế độ TikTok / YouTube Shorts (Video Dạng Cuộn)
| Cử chỉ YOLOv8 | Hành động mô phỏng | Phím tắt hệ thống |
| :--- | :--- | :--- |
| ✌️ **Chữ V (`PEACE_SIGN`)** | Lướt sang video kế tiếp (Cuộn xuống) | `Down Arrow` |
| 👌 **Dấu OK (`OK_PINCH`)** | Xem lại video trước đó (Cuộn lên) | `Up Arrow` |
| 👍 **Ngón cái lên (`THUMBS_UP`)** | Thả tim / Like video | `L` |
| ✋ **Xòe bàn tay (`OPEN_PALM`)** | Tạm dừng / Tiếp tục phát | `Space` |
| ✊ **Nắm đấm (`FIST`)** | Tắt tiếng / Bật tiếng video | `M` |
| 👎 **Ngón cái xuống (`THUMBS_DOWN`)** | Giảm âm lượng | `Volume Down` |

---

## 🛡️ 2. Chức Năng Hệ Thống & Trải Nghiệm Người Dùng (UX)

1. **Khóa / Mở khóa an toàn (Hold to Lock/Unlock)**:
   - Giữ cử chỉ chữ V (**✌️ PEACE_SIGN**) trong **1.5 giây** để khóa nhận diện (chống vô tình kích hoạt khi nói chuyện, uống nước). Giữ tiếp 1.5 giây để mở khóa lại.
2. **Cơ chế Chống Lặp Lệnh (Cooldown / Debounce)**:
   - Tự động giãn cách nhận lệnh (mặc định 0.8s) để không bị nhảy lệnh hoặc tua video liên tục.
3. **Cửa sổ Camera Mini Luôn Nổi (Mini Live Preview Overlay)**:
   - Cửa sổ nhỏ luôn nằm trên cùng (**Always on Top**), có thể kéo thả bất kỳ đâu trên màn hình để vừa xem phim vừa theo dõi cử chỉ.
4. **Thông Báo Trực Quan (HUD Toast)**:
   - Hiển thị Toast thông báo bán trong suốt bo góc khi nhận lệnh thành công và tự mờ dần sau 1.2s.

---

## 🚀 3. Hướng Dẫn Cài Đặt & Khởi Chạy (Khi Clone về máy mới)

Khi clone dự án về máy tính mới, chỉ cần thực hiện 2 bước đơn giản:

### 📦 Bước 1: Cài đặt môi trường
- **Cách 1 (Tự động 1-Click - Khuyên dùng trên Windows)**:
  - Nhấp đúp chuột vào file **`setup_env.bat`**.
  - Script sẽ tự động tạo thư mục môi trường ảo `venv` và cài đặt đầy đủ tất cả thư viện từ `requirements.txt`.
- **Cách 2 (Thủ công qua dòng lệnh)**:
  ```powershell
  python -m venv venv
  .\venv\Scripts\activate
  pip install -r requirements.txt
  ```

---

### ▶️ Bước 2: Khởi chạy ứng dụng
- **Cách 1**: Nhấp đúp chuột vào file **`run_app.bat`**.
- **Cách 2**: Chạy qua Terminal / PowerShell:
  ```powershell
  .\venv\Scripts\python.exe main.py
  ```

---

## 📁 4. Cấu Trúc Dự Án (Repository Structure)

```text
CuChiTay_AI/
├── weights/
│   └── best.pt               # Trọng số mô hình YOLOv8 đã huấn luyện sẵn
├── yolo_detector.py          # Module nhận diện cử chỉ bàn tay qua YOLOv8
├── app_gui.py                # Giao diện đồ họa Tkinter (Camera, Settings, HUD)
├── action_executor.py        # Module mô phỏng phím tắt và đa phương tiện (PyAutoGUI)
├── config.py                 # Quản lý cấu hình, độ nhạy và presets
├── gesture_config.json       # Tệp lưu trữ cấu hình người dùng
├── hud.py                    # Cửa sổ thông báo nổi (HUD Toast Notification)
├── overlay.py                # Cửa sổ xem trước Camera mini nổi (Always on Top)
├── main.py                   # Điểm khởi chạy ứng dụng chính
├── run_app.bat               # Script khởi chạy ứng dụng 1-click
├── setup_env.bat             # Script tự động tạo venv và cài thư viện 1-click
├── requirements.txt          # Danh sách thư viện Python cần thiết
├── capture_dataset.py        # Tool hỗ trợ thu thập dữ liệu ảnh cử chỉ
├── auto_annotate_yolo.py     # Tool tự động gán nhãn dữ liệu chuẩn format YOLO
└── README.md                 # Tài liệu hướng dẫn sử dụng
```
