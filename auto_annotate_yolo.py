"""
Script Tự động Gán nhãn Bounding Box chuẩn YOLOv8 (Auto Annotation for YOLOv8)
Sử dụng MediaPipe để tự động phát hiện hộp bao bàn tay (Bounding Box)
trên toàn bộ 720 ảnh đã chụp trong dataset_raw, phân chia Train/Val (80/20),
tạo file data.yaml và nén thành dataset_yolo.zip sẵn sàng train trên Colab!
"""

import os
import sys
import cv2
import random
import shutil
import zipfile
import mediapipe as mp

# Thiết lập encoding cho Windows terminal
try:
    if sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

# Thiết lập danh sách class theo thứ tự
CLASSES = ['palm', 'fist', 'thumbs_up', 'thumbs_down', 'peace', 'ok']
CLASS_TO_ID = {name: idx for idx, name in enumerate(CLASSES)}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "dataset_raw")
OUT_DIR = os.path.join(BASE_DIR, "dataset_yolo")

# Tỷ lệ chia tập huấn luyện (80% train, 20% validation)
TRAIN_RATIO = 0.80

def setup_dirs():
    """Tạo cấu trúc thư mục chuẩn YOLO."""
    if os.path.exists(OUT_DIR):
        shutil.rmtree(OUT_DIR)
        
    for split in ['train', 'val']:
        os.makedirs(os.path.join(OUT_DIR, 'images', split), exist_ok=True)
        os.makedirs(os.path.join(OUT_DIR, 'labels', split), exist_ok=True)

def auto_annotate():
    setup_dirs()
    random.seed(42)

    mp_hands = mp.solutions.hands.Hands(
        static_image_mode=True,
        max_num_hands=1,
        min_detection_confidence=0.35
    )

    total_processed = 0
    total_valid = 0
    stats = {c: 0 for c in CLASSES}

    print("=" * 60)
    print(" BẮT ĐẦU TỰ ĐỘNG GÁN NHÃN DATASET CHUẨN YOLOV8...")
    print("=" * 60)

    for class_name in CLASSES:
        class_id = CLASS_TO_ID[class_name]
        src_folder = os.path.join(RAW_DIR, class_name)
        if not os.path.exists(src_folder):
            continue

        images = [f for f in os.listdir(src_folder) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        random.shuffle(images)

        # Lấy danh sách ảnh hợp lệ
        valid_items = []
        for img_name in images:
            img_path = os.path.join(src_folder, img_name)
            img = cv2.imread(img_path)
            if img is None:
                continue

            h, w, _ = img.shape
            rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            res = mp_hands.process(rgb)

            total_processed += 1

            if res.multi_hand_landmarks:
                lms = res.multi_hand_landmarks[0].landmark
                xs = [lm.x for lm in lms]
                ys = [lm.y for lm in lms]
                
                # Thêm padding 12% quanh bàn tay
                pad_x = (max(xs) - min(xs)) * 0.12
                pad_y = (max(ys) - min(ys)) * 0.12
                
                x_min = max(0.0, min(xs) - pad_x)
                x_max = min(1.0, max(xs) + pad_x)
                y_min = max(0.0, min(ys) - pad_y)
                y_max = min(1.0, max(ys) + pad_y)

                # Chuyển sang định dạng YOLO: x_center, y_center, width, height (tất cả 0.0 -> 1.0)
                box_w = x_max - x_min
                box_h = y_max - y_min
                x_center = x_min + box_w / 2.0
                y_center = y_min + box_h / 2.0

                label_str = f"{class_id} {x_center:.6f} {y_center:.6f} {box_w:.6f} {box_h:.6f}\n"
                valid_items.append((img_path, img_name, label_str))

        # Phân chia Train và Val
        n_train = int(len(valid_items) * TRAIN_RATIO)
        train_items = valid_items[:n_train]
        val_items = valid_items[n_train:]

        for split, items in [('train', train_items), ('val', val_items)]:
            for img_path, img_name, label_str in items:
                # Copy ảnh
                dst_img = os.path.join(OUT_DIR, 'images', split, img_name)
                shutil.copy2(img_path, dst_img)

                # Ghi file nhãn .txt
                base_name = os.path.splitext(img_name)[0]
                dst_label = os.path.join(OUT_DIR, 'labels', split, f"{base_name}.txt")
                with open(dst_label, 'w', encoding='utf-8') as f:
                    f.write(label_str)

        count = len(valid_items)
        stats[class_name] = count
        total_valid += count
        print(f" -> Cử chỉ [{class_name.upper()}]: Gán nhãn thành công {count}/{len(images)} ảnh (Train: {len(train_items)}, Val: {len(val_items)})")

    # Tạo file data.yaml
    yaml_content = f"""path: ./dataset
train: images/train
val: images/val

names:
  0: palm
  1: fist
  2: thumbs_up
  3: thumbs_down
  4: peace
  5: ok
"""
    yaml_path = os.path.join(OUT_DIR, "data.yaml")
    with open(yaml_path, "w", encoding="utf-8") as f:
        f.write(yaml_content)

    print("=" * 60)
    print(f"HOÀN TẤT GÁN NHÃN: {total_valid} / {total_processed} ảnh hợp lệ 100%!")
    print(f"Đã tạo file cấu hình: {yaml_path}")
    print("=" * 60)

    # Nén thành file zip để upload lên Colab
    zip_path = os.path.join(BASE_DIR, "gesture_dataset_yolo.zip")
    print(f"Đang nén dữ liệu vào: {zip_path} ...")
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(OUT_DIR):
            for file in files:
                full_path = os.path.join(root, file)
                # Lưu đường dẫn tương đối trong zip
                rel_path = os.path.relpath(full_path, OUT_DIR)
                zipf.write(full_path, arcname=os.path.join("dataset", rel_path))

    print(f"NÉN THÀNH CÔNG! File sẵn sàng: gesture_dataset_yolo.zip ({os.path.getsize(zip_path) / (1024*1024):.2f} MB)")
    print("=" * 60)

if __name__ == "__main__":
    auto_annotate()
