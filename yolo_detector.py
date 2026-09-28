"""
Module Nhận diện Cử chỉ Tay bằng Mô hình YOLOv8 Tự Huấn Luyện (Custom YOLOv8 Gesture Detector)
Tích hợp trực tiếp vào ứng dụng Desktop GUI, tương thích hoàn toàn với ActionExecutor,
HUD Toast và Mini Overlay.
"""

import os
import sys
import time
import math
import cv2

try:
    if sys.stdout and hasattr(sys.stdout, 'reconfigure') and sys.stdout.encoding != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False

class YOLOGestureDetector:
    def __init__(self, config):
        self.config = config
        self.weights_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weights", "best.pt")
        
        self.model = None
        self.load_model()
        
        # Ngưỡng tin cậy (Confidence Threshold)
        self.conf_threshold = float(self.config.get("detection_confidence", 0.65))

        # Ánh xạ từ Class của YOLO sang định danh cử chỉ của hệ thống
        self.CLASS_TO_GESTURE = {
            "palm": "OPEN_PALM",
            "fist": "FIST",
            "thumbs_up": "THUMBS_UP",
            "thumbs_down": "THUMBS_DOWN",
            "peace": "PEACE_SIGN",
            "ok": "OK_PINCH"
        }

        self.GESTURE_DISPLAY_NAMES = {
            "OPEN_PALM": "Xòe Bàn Tay",
            "FIST": "Nắm Đấm",
            "THUMBS_UP": "Ngón Cái Lên",
            "THUMBS_DOWN": "Ngón Cái Xuống",
            "PEACE_SIGN": "Chữ V (Peace)",
            "OK_PINCH": "Dấu OK"
        }

        # Màu sắc Bounding Box theo từng cử chỉ (BGR)
        self.BOX_COLORS = {
            "OPEN_PALM": (37, 99, 235),     # Blue
            "FIST": (220, 38, 38),          # Red
            "THUMBS_UP": (22, 163, 74),     # Green
            "THUMBS_DOWN": (217, 119, 6),   # Amber
            "PEACE_SIGN": (168, 85, 247),   # Purple
            "OK_PINCH": (14, 165, 233)      # Cyan
        }

        # Trạng thái Khóa / Chờ (Safety Hold-to-Lock)
        self.is_locked = False
        self.hold_start_time = None
        self.hold_progress = 0.0
        self.last_lock_toggle_time = 0

        # Bộ lọc Debounce xác nhận cử chỉ ổn định
        self.candidate_gesture = None
        self.gesture_frame_count = 0
        self.CONFIRM_FRAMES = 2

        # Quản lý Cooldown
        self.last_action_time = 0
        self.last_executed_gesture = None
        self.last_executed_action = None

    def load_model(self):
        """Tải mô hình YOLOv8 weights/best.pt nếu có."""
        global YOLO_AVAILABLE, YOLO
        if not YOLO_AVAILABLE:
            try:
                from ultralytics import YOLO
                YOLO_AVAILABLE = True
            except ImportError:
                print("[YOLOv8] Thu vien 'ultralytics' chua duoc cai dat!")
                return False
            
        if os.path.exists(self.weights_path):
            try:
                self.model = YOLO(self.weights_path)
                print(f"[YOLOv8] Da tai thanh cong mo hinh: {self.weights_path}")
                return True
            except Exception as e:
                print(f"[YOLOv8] Loi khi tai model: {e}")
                return False
        else:
            print(f"[YOLOv8] Chua tim thay weights: {self.weights_path}")
            return False

    def update_settings(self, config):
        """Cập nhật cấu hình khi người dùng chỉnh trên GUI."""
        self.config = config
        self.conf_threshold = float(self.config.get("detection_confidence", 0.65))
        if self.model is None:
            self.load_model()

    def process_frame(self, frame):
        """
        Xử lý 1 khung hình từ Camera:
        - Lật gương (nếu config bật)
        - Suy luận qua mô hình YOLOv8
        - Vẽ Bounding Box và Tag cử chỉ trực tiếp lên khung hình
        - Xử lý Hold to Lock / Unlock
        - Khớp lệnh với Config Action
        - Trả về: (processed_frame, detected_gesture, action_info, is_locked)
        """
        if self.config.get("flip_mirror", True):
            frame = cv2.flip(frame, 1)

        h, w, _ = frame.shape
        now = time.time()

        raw_gesture = None
        detected_gesture = None
        action_triggered = None
        best_box = None
        best_conf = 0.0

        lock_gesture_target = self.config.get("lock_gesture", "PEACE_SIGN")
        lock_hold_time = float(self.config.get("lock_hold_time", 1.5))
        cooldown = float(self.config.get("cooldown", 0.8))

        # 1. Chạy suy luận qua YOLOv8
        if self.model is not None:
            try:
                results = self.model.predict(
                    source=frame,
                    conf=self.conf_threshold,
                    verbose=False,
                    device='cpu'
                )

                if results and len(results) > 0 and len(results[0].boxes) > 0:
                    # Lấy box có độ tin cậy cao nhất
                    boxes = results[0].boxes
                    best_idx = int(boxes.conf.argmax())
                    box = boxes[best_idx]
                    
                    cls_id = int(box.cls[0])
                    best_conf = float(box.conf[0])
                    cls_name = self.model.names.get(cls_id, "")
                    
                    if cls_name in self.CLASS_TO_GESTURE:
                        raw_gesture = self.CLASS_TO_GESTURE[cls_name]
                        best_box = box.xyxy[0].cpu().numpy()  # [x1, y1, x2, y2]
            except Exception as e:
                pass

        # 2. Lọc Debounce xác nhận cử chỉ ổn định
        if raw_gesture:
            if raw_gesture == self.candidate_gesture:
                self.gesture_frame_count += 1
            else:
                self.candidate_gesture = raw_gesture
                self.gesture_frame_count = 1

            if self.gesture_frame_count >= self.CONFIRM_FRAMES:
                detected_gesture = raw_gesture
        else:
            self.candidate_gesture = None
            self.gesture_frame_count = 0

        # 3. Vẽ Bounding Box hiện đại lên Frame
        if self.config.get("show_bbox", True) and best_box is not None and detected_gesture:
            x1, y1, x2, y2 = map(int, best_box)
            color = self.BOX_COLORS.get(detected_gesture, (0, 255, 0))
            
            # Vẽ 4 góc nhấn (Corner Accents) phong cách hiện đại
            corner_len = min(24, int((x2 - x1) * 0.2))
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 1)
            # Góc trên trái
            cv2.line(frame, (x1, y1), (x1 + corner_len, y1), color, 3)
            cv2.line(frame, (x1, y1), (x1, y1 + corner_len), color, 3)
            # Góc trên phải
            cv2.line(frame, (x2, y1), (x2 - corner_len, y1), color, 3)
            cv2.line(frame, (x2, y1), (x2, y1 + corner_len), color, 3)
            # Góc dưới trái
            cv2.line(frame, (x1, y2), (x1 + corner_len, y2), color, 3)
            cv2.line(frame, (x1, y2), (x1, y2 - corner_len), color, 3)
            # Góc dưới phải
            cv2.line(frame, (x2, y2), (x2 - corner_len, y2), color, 3)
            cv2.line(frame, (x2, y2), (x2, y2 - corner_len), color, 3)

            # Vẽ Banner nhãn cử chỉ và % Confidence
            disp_name = self.GESTURE_DISPLAY_NAMES.get(detected_gesture, detected_gesture)
            label_text = f"YOLOv8: {disp_name} ({int(best_conf * 100)}%)"
            
            (tw, th), _ = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
            cv2.rectangle(frame, (x1, max(0, y1 - th - 12)), (x1 + tw + 12, max(th + 12, y1)), color, -1)
            cv2.putText(frame, label_text, (x1 + 6, max(th + 2, y1 - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

        # 4. Xử lý Logic KHÓA / MỞ KHÓA (Hold to Lock/Unlock)
        if raw_gesture == lock_gesture_target:
            if self.hold_start_time is None:
                self.hold_start_time = now
            
            elapsed = now - self.hold_start_time
            self.hold_progress = min(1.0, elapsed / lock_hold_time)

            if best_box is not None:
                bx1, by1, bx2, by2 = map(int, best_box)
                cx = (bx1 + bx2) // 2
                cy = (by1 + by2) // 2
                radius = 35
                
                cv2.circle(frame, (cx, cy), radius, (80, 80, 80), 3)
                angle = int(self.hold_progress * 360)
                if angle > 0:
                    cv2.ellipse(frame, (cx, cy), (radius, radius), -90, 0, angle, (0, 255, 255), 4)
                percent_txt = f"{int(self.hold_progress * 100)}%"
                cv2.putText(frame, percent_txt, (cx - 16, cy + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)

            if elapsed >= lock_hold_time and (now - self.last_lock_toggle_time > 1.0):
                self.is_locked = not self.is_locked
                self.last_lock_toggle_time = now
                self.hold_start_time = None
                self.hold_progress = 0.0

                action_triggered = {
                    "action": "ĐÃ KHÓA CỬ CHỈ" if self.is_locked else "ĐÃ MỞ KHÓA CỬ CHỈ",
                    "key": None,
                    "icon": "🔒" if self.is_locked else "🔓",
                    "is_lock_event": True
                }
        else:
            self.hold_start_time = None
            self.hold_progress = 0.0

        # 5. Nếu KHÔNG bị khóa -> Khớp lệnh hành động (Media Controls)
        if not self.is_locked and detected_gesture and not action_triggered:
            preset_key = self.config.get("current_preset", "youtube")
            preset_data = self.config.get("presets", {}).get(preset_key, {})
            mappings = preset_data.get("mappings", {})

            if detected_gesture in mappings:
                candidate_action = mappings[detected_gesture]
                if now - self.last_action_time >= cooldown:
                    action_triggered = candidate_action
                    self.last_action_time = now
                    self.last_executed_gesture = detected_gesture
                    self.last_executed_action = candidate_action

        # 6. Vẽ OSD HUD trạng thái góc trên
        self._draw_hud(frame, detected_gesture, now, cooldown)

        return frame, detected_gesture, action_triggered, self.is_locked

    def _draw_hud(self, frame, detected_gesture, now, cooldown):
        """Vẽ thanh trạng thái OSD hiện đại ở góc trên khung hình camera."""
        h, w, _ = frame.shape
        
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (w - 10, 75), (20, 20, 25), -1)
        cv2.addWeighted(overlay, 0.75, frame, 0.25, 0, frame)

        if self.is_locked:
            status_text = "LOCK: DANG CHO (KHOA CU CHI)"
            status_color = (0, 0, 255)
            sub_text = "Giu cu chi Peace 1.5s de Mo khoa"
        elif self.model is None:
            status_text = "YOLOv8: CHUA CO FILE WEIGHTS/BEST.PT"
            status_color = (0, 165, 255)
            sub_text = "Hay chep file best.pt vao thu muc weights/"
        else:
            status_text = "YOLOv8 AI: DANG NHAN DIEN"
            status_color = (0, 255, 0)
            disp = self.GESTURE_DISPLAY_NAMES.get(detected_gesture, detected_gesture) if detected_gesture else "Dang cho tay..."
            sub_text = f"Cu chi: {disp}"

        cv2.circle(frame, (30, 32), 8, status_color, -1)
        cv2.putText(frame, status_text, (48, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.65, status_color, 2)
        cv2.putText(frame, sub_text, (48, 62), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 220, 220), 1)

        # Thanh Cooldown ở góc phải
        time_since_last = now - self.last_action_time
        if time_since_last < cooldown:
            cd_ratio = 1.0 - (time_since_last / cooldown)
            bar_w = 100
            bar_h = 10
            bar_x = w - 120
            bar_y = 30
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_w, bar_y + bar_h), (80, 80, 80), -1)
            fill_w = int(bar_w * cd_ratio)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + fill_w, bar_y + bar_h), (0, 165, 255), -1)
            cv2.putText(frame, "Cooldown", (bar_x, bar_y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 165, 255), 1)
