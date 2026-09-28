"""
Module Quản lý Cấu hình & Ánh xạ Cử chỉ (Config Manager)
Hỗ trợ lưu/tải cài đặt JSON và các Preset định sẵn cho YouTube và TikTok/Shorts
với mô hình YOLOv8 (6 cử chỉ chuẩn).
"""

import os
import json

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gesture_config.json")

DEFAULT_CONFIG = {
    "current_preset": "youtube",
    "camera_index": 0,
    "flip_mirror": True,
    "detection_confidence": 0.65,
    "cooldown": 0.8,
    "lock_hold_time": 1.5,
    "lock_gesture": "PEACE_SIGN",
    "show_bbox": True,
    "enable_toast": True,
    "enable_sound_beep": False,
    "presets": {
        "youtube": {
            "name": "YouTube (Xem Video)",
            "mappings": {
                "OPEN_PALM": {"action": "Play / Pause", "key": "space", "icon": "⏯️", "desc": "Xòe bàn tay: Bật / Tắt video"},
                "FIST": {"action": "Tắt / Mở Tiếng", "key": "m", "icon": "🔇", "desc": "Nắm đấm: Mute / Bật tiếng"},
                "PEACE_SIGN": {"action": "Tua Tới (+10s)", "key": "right", "icon": "⏩", "desc": "Chữ V (2 ngón): Tua tới 10s"},
                "OK_PINCH": {"action": "Tua Lùi (-10s)", "key": "left", "icon": "⏪", "desc": "Dấu OK: Tua lùi 10s"},
                "THUMBS_UP": {"action": "Tăng Âm Lượng", "key": "volumeup", "icon": "🔊", "desc": "Ngón cái lên: Tăng âm"},
                "THUMBS_DOWN": {"action": "Giảm Âm Lượng", "key": "volumedown", "icon": "🔉", "desc": "Ngón cái xuống: Giảm âm"}
            }
        },
        "tiktok": {
            "name": "TikTok / Shorts (Lướt Video)",
            "mappings": {
                "PEACE_SIGN": {"action": "Video Tiếp Theo", "key": "down", "icon": "⬇️", "desc": "Chữ V (2 ngón): Video kế tiếp"},
                "OK_PINCH": {"action": "Video Trước Đó", "key": "up", "icon": "⬆️", "desc": "Dấu OK: Video trước đó"},
                "THUMBS_UP": {"action": "Thả Tim / Like", "key": "l", "icon": "💖", "desc": "Ngón cái lên: Thả tim video"},
                "OPEN_PALM": {"action": "Play / Pause", "key": "space", "icon": "⏯️", "desc": "Xòe bàn tay: Bật / Tắt video"},
                "FIST": {"action": "Tắt / Mở Tiếng", "key": "m", "icon": "🔇", "desc": "Nắm đấm: Mute tiếng"},
                "THUMBS_DOWN": {"action": "Giảm Âm Lượng", "key": "volumedown", "icon": "🔉", "desc": "Ngón cái xuống: Giảm âm"}
            }
        },
        "custom": {
            "name": "Tùy biến (Custom)",
            "mappings": {
                "OPEN_PALM": {"action": "Play / Pause", "key": "space", "icon": "⏯️", "desc": "Xòe bàn tay: Play/Pause"},
                "FIST": {"action": "Tắt / Mở Tiếng", "key": "m", "icon": "🔇", "desc": "Nắm đấm: Mute"},
                "PEACE_SIGN": {"action": "Tua Tới / Next", "key": "right", "icon": "⏩", "desc": "Chữ V: Tua tới / Tiếp theo"},
                "OK_PINCH": {"action": "Toàn Màn Hình", "key": "f", "icon": "⛶", "desc": "Dấu OK: Bật/Tắt Fullscreen"},
                "THUMBS_UP": {"action": "Tăng Âm Lượng", "key": "volumeup", "icon": "🔊", "desc": "Ngón cái lên: Tăng âm"},
                "THUMBS_DOWN": {"action": "Giảm Âm Lượng", "key": "volumedown", "icon": "🔉", "desc": "Ngón cái xuống: Giảm âm"}
            }
        }
    }
}

GESTURE_NAMES_VI = {
    "OPEN_PALM": "Xòe bàn tay (palm)",
    "FIST": "Nắm đấm (fist)",
    "THUMBS_UP": "Ngón cái giơ lên (thumbs_up)",
    "THUMBS_DOWN": "Ngón cái chúc xuống (thumbs_down)",
    "PEACE_SIGN": "Chữ V (peace)",
    "OK_PINCH": "Dấu OK (ok)"
}

AVAILABLE_KEYS = [
    ("space", "Phím Space (Play / Pause)"),
    ("volumeup", "Tăng âm lượng hệ thống (Volume Up)"),
    ("volumedown", "Giảm âm lượng hệ thống (Volume Down)"),
    ("right", "Mũi tên phải (Tua tới 5s / Next)"),
    ("left", "Mũi tên trái (Tua lùi 5s / Prev)"),
    ("down", "Mũi tên xuống (TikTok Video tiếp theo)"),
    ("up", "Mũi tên lên (TikTok Video trước đó)"),
    ("f", "Phím F (Toàn màn hình)"),
    ("m", "Phím M (Tắt / Mở tiếng)"),
    ("l", "Phím L (Thả tim TikTok / Tua 10s)"),
    ("j", "Phím J (Tua lùi 10s YouTube)"),
    ("k", "Phím K (Play / Pause YouTube)"),
    ("shift+n", "Shift + N (Video tiếp theo YouTube)"),
    ("pagedown", "Page Down (Cuộn trang xuống)"),
    ("pageup", "Page Up (Cuộn trang lên)")
]

def load_config():
    """Đọc file cấu hình hoặc tạo mới cấu hình mặc định."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Đảm bảo cấu trúc presets khớp với YOLOv8 6 cử chỉ
                if "presets" not in data or "youtube" not in data["presets"] or len(data["presets"]["youtube"].get("mappings", {})) != 6:
                    data["presets"] = DEFAULT_CONFIG["presets"]
                for k, v in DEFAULT_CONFIG.items():
                    if k not in data:
                        data[k] = v
                return data
        except Exception as e:
            print(f"Lỗi khi tải config: {e}. Dùng cấu hình mặc định.")
    return json.loads(json.dumps(DEFAULT_CONFIG))

def save_config(config_data):
    """Lưu cấu hình ra file JSON."""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(config_data, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Lỗi khi lưu config: {e}")
        return False
