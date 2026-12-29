"""設定參數：ANSI 顏色、終端機尺寸、幀率、煙火 palette 與物理參數。"""

import shutil

# ---------------------------------------------------------------------------
# ANSI escape sequences
# ---------------------------------------------------------------------------
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
BLINK = "\033[5m"

# 基本 8 色
BLACK = "\033[30m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
MAGENTA = "\033[35m"
CYAN = "\033[36m"
WHITE = "\033[37m"

# 亮色（高對比，適合夜景）
BRIGHT_RED = "\033[91m"
BRIGHT_GREEN = "\033[92m"
BRIGHT_YELLOW = "\033[93m"
BRIGHT_BLUE = "\033[94m"
BRIGHT_MAGENTA = "\033[95m"
BRIGHT_CYAN = "\033[96m"
BRIGHT_WHITE = "\033[97m"

# 256 色（macOS Terminal / iTerm2 支援）
ORANGE = "\033[38;5;208m"
GOLD = "\033[38;5;220m"
PINK = "\033[38;5;213m"
SKY = "\033[38;5;117m"
DEEP_BLUE = "\033[38;5;25m"
DIM_BLUE = "\033[38;5;24m"
DIM_GRAY = "\033[38;5;240m"
WARM_WHITE = "\033[38;5;230m"

# ---------------------------------------------------------------------------
# 動畫設定
# ---------------------------------------------------------------------------
DEFAULT_FPS = 30
DEFAULT_MESSAGE = "HAPPY NEW YEAR"
DEFAULT_YEAR = "2027"

# 終端機尺寸（自動偵測，保留邊界）
MIN_WIDTH = 60
MIN_HEIGHT = 24


def get_terminal_size():
    """回傳 (width, height)，自動偵測終端機大小並套用最小值。"""
    size = shutil.get_terminal_size(fallback=(100, 30))
    width = max(size.columns, MIN_WIDTH)
    height = max(size.lines, MIN_HEIGHT)
    return width, height


# ---------------------------------------------------------------------------
# 顏色 palette
# ---------------------------------------------------------------------------
FIREWORK_PALETTES = [
    [BRIGHT_RED, ORANGE, GOLD, BRIGHT_YELLOW],
    [BRIGHT_CYAN, SKY, BRIGHT_WHITE, BRIGHT_BLUE],
    [BRIGHT_MAGENTA, PINK, BRIGHT_RED, BRIGHT_WHITE],
    [BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_CYAN, BRIGHT_WHITE],
    [GOLD, ORANGE, BRIGHT_RED, PINK],
    [BRIGHT_BLUE, BRIGHT_MAGENTA, BRIGHT_CYAN, BRIGHT_WHITE],
]

# 大型煙火專用的高亮度配色
BRIGHT_FIREWORK_PALETTES = [
    [BRIGHT_RED, BRIGHT_YELLOW, BRIGHT_WHITE, GOLD],
    [BRIGHT_CYAN, BRIGHT_WHITE, SKY, BRIGHT_BLUE],
    [BRIGHT_MAGENTA, PINK, BRIGHT_WHITE, BRIGHT_RED],
    [BRIGHT_GREEN, BRIGHT_YELLOW, BRIGHT_WHITE, BRIGHT_CYAN],
]

BUILDING_COLORS = [
    "\033[38;5;17m",   # 極深藍
    "\033[38;5;18m",   # 深藍
    "\033[38;5;235m",  # 深灰
    "\033[38;5;236m",  # 深灰
    "\033[38;5;237m",  # 深灰
    "\033[38;5;24m",   # 暗藍
]

WINDOW_COLORS = [
    BRIGHT_YELLOW,
    GOLD,
    WARM_WHITE,
    YELLOW,
]

WATER_COLORS = [
    DEEP_BLUE,
    BLUE,
    SKY,
    BRIGHT_BLUE,
]

BANNER_COLORS = [
    BRIGHT_YELLOW,
    GOLD,
    BRIGHT_RED,
    BRIGHT_MAGENTA,
    BRIGHT_CYAN,
    BRIGHT_GREEN,
]

# ---------------------------------------------------------------------------
# 煙火物理參數
# ---------------------------------------------------------------------------
GRAVITY = 0.045          # 每幀向下加速度
DRAG = 0.985             # 每幀速度衰減
RISE_SPEED_MIN = 0.55
RISE_SPEED_MAX = 0.95
EXPLODE_PARTICLES_MIN = 28
EXPLODE_PARTICLES_MAX = 60
PARTICLE_LIFE_MIN = 28
PARTICLE_LIFE_MAX = 55
SPAWN_INTERVAL_MIN = 0.35   # 秒
SPAWN_INTERVAL_MAX = 1.1    # 秒

# 煙火粒子字符（由亮到暗）
PARTICLE_CHARS = ["*", "+", "x", "·", "."]
