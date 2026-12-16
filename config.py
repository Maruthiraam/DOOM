from pathlib import Path
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'
MODEL = ASSETS / 'hand_landmarker.task'
MODEL_URL = 'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
# Values in seconds or normalized hand-size units unless otherwise noted.
CROSS_HOLD = .12
FRAME_HOLD = .12
FIST_HOLD = .40
PINCH_HOLD = .18
RELEASE_HOLD = .24
OPEN_RATIO = 1.24
MIN_SCALE = .35
MAX_SCALE = 3.5
SMOOTHING = .065  # seconds; lower = faster
POSE_HOLD = .55   # seconds a single-hand pose (pinch = theme) must be held
CAPTURE_DIR = ROOT / 'captures'
# Horizontal palm separation as a fraction of the visible camera width.
FULLSCREEN_START = .48
FULLSCREEN_SPREAD = .72

# Small starting movie sheet and absolute hand-spread mapping.
SMALL_SPREAD = .12
SMALL_SHEET_WIDTH = .18
