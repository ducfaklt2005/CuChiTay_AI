"""
Script Tự động Thu thập Dataset Cử chỉ tay qua Webcam (Auto Gesture Dataset Collector)
Hỗ trợ 6 cử chỉ cho YOLOv8:
1: palm        (Xòe bàn tay)
2: fist        (Nắm đấm)
3: thumbs_up   (Ngón cái lên)
4: thumbs_down (Ngón cái xuống)
5: peace       (Chữ V / 2 ngón)
6: ok          (Dấu OK)
"""

import os
import cv2
import time

# Danh sách 6 cử chỉ
GESTURES = {
    '1': 'palm',
    '2': 'fist',
    '3': 'thumbs_up',
    '4': 'thumbs_down',
    '5': 'peace',
    '6': 'ok'
}

GESTURE_NAMES_VI = {
    'palm': 'Xòe bàn tay',
    'fist': 'Nắm đấm',
    'thumbs_up': 'Ngón cái lên',
    'thumbs_down': 'Ngón cái xuống',
    'peace': 'Chữ V (Peace)',
    'ok': 'Dấu OK'
}

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset_raw")
TARGET_COUNT_PER_CLASS = 120  # Mục tiêu mỗi cử chỉ 120 ảnh
CAPTURE_INTERVAL = 0.18       # Khoảng cách giữa 2 lần chụp tự động (giây)

def init_directories():
    """Tạo thư mục lưu ảnh cho từng cử chỉ."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    for g in GESTURES.values():
        os.makedirs(os.path.join(OUTPUT_DIR, g), exist_ok=True)

def get_image_count(gesture_name):
    """Đếm số ảnh hiện có của cử chỉ."""
    folder = os.path.join(OUTPUT_DIR, gesture_name)
    if not os.path.exists(folder):
        return 0
    return len([f for f in os.listdir(folder) if f.lower().endswith(('.jpg', '.jpeg', '.png'))])

def main():
    init_directories()
    
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Lỗi: Không thể mở Webcam!")
        return

    # Thiết lập độ phân giải chuẩn 640x480
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    current_gesture_key = '1'
    is_auto_capturing = False
    last_capture_time = 0
    
    print("=" * 60)
    print(" BỘ THU THẬP DỮ LIỆU CỬ CHỈ TAY TỰ ĐỘNG CHO YOLO")
    print("=" * 60)
    print("Phím tắt điều khiển:")
    print(" [1] -> [6] : Chọn cử chỉ muốn chụp")
    print(" [SPACE]    : Bật/Tắt tự động chụp liên tục")
    print(" [C]        : Chụp thủ công 1 tấm")
    print(" [Q] / [ESC]: Thoát chương trình")
    print("=" * 60)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Lật gương để quan sát tự nhiên
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape

        curr_gesture = GESTURES[current_gesture_key]
        curr_count = get_image_count(curr_gesture)

        now = time.time()

        # Xử lý tự động chụp liên tục khi bật SPACE
        if is_auto_capturing:
            if curr_count >= TARGET_COUNT_PER_CLASS:
                is_auto_capturing = False
            elif now - last_capture_time >= CAPTURE_INTERVAL:
                # Lưu ảnh gốc (không có chữ vẽ đè)
                img_name = f"{curr_gesture}_{curr_count + 1:04d}.jpg"
                img_path = os.path.join(OUTPUT_DIR, curr_gesture, img_name)
                cv2.imwrite(img_path, frame)
                last_capture_time = now
                curr_count += 1
                
                # Nhấp nháy viền trắng báo hiệu vừa chụp
                cv2.rectangle(frame, (0, 0), (w, h), (255, 255, 255), 6)

        # ------------------ VẼ GIAO DIỆN TRỰC QUAN ------------------
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (w - 10, 85), (20, 20, 25), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

        # Tiêu đề cử chỉ đang chọn
        title_text = f"Dang chon: [{current_gesture_key}] {curr_gesture.upper()} ({GESTURE_NAMES_VI[curr_gesture]})"
        cv2.putText(frame, title_text, (20, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)

        # Tiến độ số lượng ảnh
        progress_text = f"Tien do: {curr_count} / {TARGET_COUNT_PER_CLASS} anh"
        status_color = (0, 255, 0) if curr_count >= TARGET_COUNT_PER_CLASS else (255, 200, 0)
        cv2.putText(frame, progress_text, (20, 68), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_color, 2)

        # Trạng thái chụp Auto
        if is_auto_capturing:
            auto_text = ">> DANG CHUP LIEN TUC... (Bam Space de dung) <<"
            cv2.putText(frame, auto_text, (20, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)
            cv2.circle(frame, (w - 30, 48), 12, (0, 0, 255), -1)
        else:
            auto_text = "Nhan [SPACE] de bat dau chup lien tuc | [C] chup 1 anh"
            cv2.putText(frame, auto_text, (20, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 220, 220), 1)

        # Khung viền vùng đặt bàn tay
        roi_box = (int(w * 0.25), int(h * 0.22), int(w * 0.75), int(h * 0.85))
        box_color = (0, 255, 0) if is_auto_capturing else (180, 180, 180)
        cv2.rectangle(frame, (roi_box[0], roi_box[1]), (roi_box[2], roi_box[3]), box_color, 2)
        cv2.putText(frame, "Dat tay vao trong khung nay", (roi_box[0] + 10, roi_box[1] - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, box_color, 1)

        cv2.imshow("Auto Gesture Dataset Collector", frame)

        key = cv2.waitKey(1) & 0xFF
        if key in [27, ord('q'), ord('Q')]:  # ESC hoặc Q
            break
        elif chr(key) in GESTURES:
            current_gesture_key = chr(key)
            is_auto_capturing = False
        elif key == 32:  # Phím Space
            is_auto_capturing = not is_auto_capturing
            last_capture_time = now
        elif key in [ord('c'), ord('C')]:  # Phím C chụp đơn
            img_name = f"{curr_gesture}_{curr_count + 1:04d}.jpg"
            img_path = os.path.join(OUTPUT_DIR, curr_gesture, img_name)
            cv2.imwrite(img_path, frame)
            curr_count += 1
            print(f"Đã chụp ảnh: {img_name}")

    cap.release()
    cv2.destroyAllWindows()
    print("\nQuá trình thu thập hoàn tất! Dữ liệu được lưu tại:")
    print(OUTPUT_DIR)

if __name__ == "__main__":
    main()
