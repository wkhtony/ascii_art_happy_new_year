"""ASCII 藝術資源：新年橫幅字型、裝飾元素。"""

import random

from config import BANNER_COLORS, BRIGHT_WHITE, GOLD, BRIGHT_YELLOW

# 5 行高的方塊字型（每個字元寬度 5）
FONT = {
    "A": [" ███ ", "█   █", "█████", "█   █", "█   █"],
    "B": ["████ ", "█   █", "████ ", "█   █", "████ "],
    "C": [" ████", "█    ", "█    ", "█    ", " ████"],
    "D": ["████ ", "█   █", "█   █", "█   █", "████ "],
    "E": ["█████", "█    ", "████ ", "█    ", "█████"],
    "F": ["█████", "█    ", "████ ", "█    ", "█    "],
    "G": [" ████", "█    ", "█  ██", "█   █", " ████"],
    "H": ["█   █", "█   █", "█████", "█   █", "█   █"],
    "I": ["█████", "  █  ", "  █  ", "  █  ", "█████"],
    "J": ["  ███", "   █ ", "   █ ", "█  █ ", " ██  "],
    "K": ["█   █", "█  █ ", "███  ", "█  █ ", "█   █"],
    "L": ["█    ", "█    ", "█    ", "█    ", "█████"],
    "M": ["█   █", "██ ██", "█ █ █", "█   █", "█   █"],
    "N": ["█   █", "██  █", "█ █ █", "█  ██", "█   █"],
    "O": [" ███ ", "█   █", "█   █", "█   █", " ███ "],
    "P": ["████ ", "█   █", "████ ", "█    ", "█    "],
    "Q": [" ███ ", "█   █", "█   █", "█  ██", " ████"],
    "R": ["████ ", "█   █", "████ ", "█  █ ", "█   █"],
    "S": [" ████", "█    ", " ███ ", "    █", "████ "],
    "T": ["█████", "  █  ", "  █  ", "  █  ", "  █  "],
    "U": ["█   █", "█   █", "█   █", "█   █", " ███ "],
    "V": ["█   █", "█   █", "█   █", " █ █ ", "  █  "],
    "W": ["█   █", "█   █", "█ █ █", "██ ██", "█   █"],
    "X": ["█   █", " █ █ ", "  █  ", " █ █ ", "█   █"],
    "Y": ["█   █", " █ █ ", "  █  ", "  █  ", "  █  "],
    "Z": ["█████", "   █ ", "  █  ", " █   ", "█████"],
    "0": [" ███ ", "█  ██", "█ █ █", "██  █", " ███ "],
    "1": ["  █  ", " ██  ", "  █  ", "  █  ", "█████"],
    "2": [" ███ ", "█   █", "  ██ ", " █   ", "█████"],
    "3": ["████ ", "    █", " ███ ", "    █", "████ "],
    "4": ["█   █", "█   █", "█████", "    █", "    █"],
    "5": ["█████", "█    ", "████ ", "    █", "████ "],
    "6": [" ███ ", "█    ", "████ ", "█   █", " ███ "],
    "7": ["█████", "   █ ", "  █  ", " █   ", " █   "],
    "8": [" ███ ", "█   █", " ███ ", "█   █", " ███ "],
    "9": [" ███ ", "█   █", " ████", "    █", " ███ "],
    " ": ["     ", "     ", "     ", "     ", "     "],
    "!": ["  █  ", "  █  ", "  █  ", "     ", "  █  "],
    "-": ["     ", "     ", "█████", "     ", "     "],
    ".": ["     ", "     ", "     ", "     ", "  █  "],
}

FONT_HEIGHT = 5
FONT_WIDTH = 5
CHAR_GAP = 1


def text_to_banner(text):
    """將文字轉為 5 行高的 ASCII 橫幅（僅支援 A-Z、0-9 與部分符號）。

    不支援的字元（例如中文）會被忽略；若全部都不支援則回傳空列表。
    """
    upper = text.upper()
    rows = [""] * FONT_HEIGHT
    has_glyph = False
    for ch in upper:
        glyph = FONT.get(ch)
        if glyph is None:
            continue
        has_glyph = True
        for i in range(FONT_HEIGHT):
            rows[i] += glyph[i] + " " * CHAR_GAP
    if not has_glyph:
        return []
    return rows


def banner_width(rows):
    return max((len(r) for r in rows), default=0)


def draw_banner(frame, rows, top, color=None, bold=True):
    """將橫幅置中繪製到 frame 上。回傳實際繪製的 (x, y, width, height)。"""
    if not rows:
        return None
    width = banner_width(rows)
    x0 = max(0, (frame.width - width) // 2)
    y0 = max(0, top)
    for dy, row in enumerate(rows):
        y = y0 + dy
        if y >= frame.height:
            break
        for dx, ch in enumerate(row):
            if ch == " ":
                continue
            x = x0 + dx
            if x >= frame.width:
                break
            c = color if color else BANNER_COLORS[(dx // 5 + dy) % len(BANNER_COLORS)]
            frame.set(x, y, ch, c, bold=bold)
    return x0, y0, width, len(rows)


# ---------------------------------------------------------------------------
# 裝飾元素
# ---------------------------------------------------------------------------
STAR_CHARS = ["*", "+", "·", "✦", "✧", "⋆"]


class StarField:
    """夜空中的閃爍星星。"""

    def __init__(self, width, height, count=None):
        self.width = width
        self.height = height
        if count is None:
            count = max(10, (width * height) // 120)
        self.stars = []
        for _ in range(count):
            self.stars.append({
                "x": random.randrange(width),
                "y": random.randrange(max(1, height)),
                "char": random.choice(STAR_CHARS),
                "color": random.choice([BRIGHT_WHITE, GOLD, BRIGHT_YELLOW, "\033[38;5;250m"]),
                "phase": random.random() * 6.28,
                "speed": random.uniform(0.05, 0.18),
            })

    def update(self, t):
        for s in self.stars:
            s["phase"] += s["speed"]

    def draw(self, frame, max_y=None):
        limit = frame.height if max_y is None else min(max_y, frame.height)
        for s in self.stars:
            if s["y"] >= limit:
                continue
            # 用正弦波模擬閃爍：暗的時候不畫
            if (s["phase"] % 6.28) < 1.2:
                continue
            frame.set(s["x"], s["y"], s["char"], s["color"])


