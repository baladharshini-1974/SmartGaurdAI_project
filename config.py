# ==========================================
# VisionGuard AI
# Configuration File
# ==========================================


# ==========================================
# CCTV CAMERA
# ==========================================

# Replace this with your CCTV RTSP URL.

CAMERA_SOURCE = 0


# ==========================================
# RT-DETR MODEL
# ==========================================

MODEL_PATH = "models/rtdetr-l.pt"

# COCO class ID:
# 0 = person

PERSON_CLASS_ID = 0

# Detection confidence

CONFIDENCE = 0.40


# ==========================================
# DISPLAY
# ==========================================

WINDOW_NAME = "VisionGuard AI"


# ==========================================
# VIRTUAL LINE
# ==========================================

LINE_COLOR = (0, 255, 255)

LINE_THICKNESS = 3


# ==========================================
# ALARM
# ==========================================

BUZZER_FREQUENCY = 1000


# ==========================================
# EVENT LOGGING
# ==========================================

SCREENSHOT_FOLDER = "events/screenshots"

LOG_FILE = "events/events.csv"