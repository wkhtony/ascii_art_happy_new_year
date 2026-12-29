"""維多利亞港天際線、地標建築、海面波浪動畫。"""

import math
import random

from config import (
    BUILDING_COLORS,
    WINDOW_COLORS,
    WATER_COLORS,
    BRIGHT_WHITE,
    BRIGHT_YELLOW,
    BRIGHT_CYAN,
    BRIGHT_BLUE,
    BRIGHT_MAGENTA,
    GOLD,
    WARM_WHITE,
    DIM,
)

BODY_CHAR = "█"
WINDOW_LIT_CHAR = "░"
WINDOW_DARK_CHAR = "▒"

WAVE_CHARS = ["~", "≈", "∼", "~", "≈"]

# ---------------------------------------------------------------------------
# 香港維多利亞港地標建築 ASCII 輪廓
# ---------------------------------------------------------------------------

# 滙豐總行大廈（HSBC Main Building）：兩座同高塔樓、外露桁架與 X 形斜撐，
# 右塔頂部設有指向中銀大廈的「大炮」裝置
def _build_hsbc():
    """產生滙豐總行大廈的 ASCII 輪廓。

    兩座同高塔樓以水平桁架（====）與 X 形斜撐（/\\/\\、\\/\\/）交替構成，
    重現 Norman Foster 的外露鋼結構立面；右塔頂部加上炮台造型。
    """
    bay_pattern = [
        "====",
        "    ",
        "/\\/\\",
        "\\/\\/",
    ]
    tower_height = 16
    tower_top = 3
    total_rows = tower_top + tower_height
    width = 11
    grid = [[" "] * width for _ in range(total_rows)]

    # 兩座同高塔樓
    for bay_idx in range(2):
        left = 1 + bay_idx * 5  # 內部區域起始欄：1, 6
        for r in range(tower_height):
            y = tower_top + r
            pat = bay_pattern[r % len(bay_pattern)]
            for i, ch in enumerate(pat):
                grid[y][left + i] = ch

    # 垂直邊界柱
    for y in range(tower_top, total_rows):
        grid[y][0] = "|"
        grid[y][5] = "|"
        grid[y][10] = "|"

    # 右塔頂部的炮台（指向中銀大廈的「大炮」）
    cannon = [
        "  ___  ",
        " /   \\_",
        " \\___/►",
    ]
    cannon_left = 4  # 對齊右塔（欄 5-10），向左延伸 1 欄
    for dy, row in enumerate(cannon):
        for dx, ch in enumerate(row):
            if ch != " ":
                grid[dy][cannon_left + dx] = ch

    return ["".join(row) for row in grid]


HSBC_SHAPE = _build_hsbc()

# 中銀大廈（Bank of China Tower）：塔樓立面、X 形斜撐、階梯冠頂與雙天線
BOC_SHAPE = [
    "      ||     ",
    "      ||     ",
    "     /  \\    ",
    "    /    \\   ",
    "   /______\\  ",
    "   |/\\  /\\|  ",
    "   | \\/ \\/|  ",
    "   |/\\  /\\|  ",
    "   | \\/ \\/|  ",
    "   |/\\  /\\|  ",
    "   | \\/ \\/|  ",
    "   |/\\  /\\|  ",
    "   | \\/ \\/|  ",
    "   |/\\  /\\|  ",
    "   | \\/ \\/|  ",
    "   |/\\  /\\|  ",
    "   | \\/ \\/|  ",
    "   |______|  ",
]

# 國際金融中心二期（Two IFC）：高聳收分塔樓與冠頂
IFC_SHAPE = [
    "  /\\   ",
    " /  \\  ",
    "/    \\ ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
]

# 中環中心（The Center）：階梯式塔樓
CENTER_SHAPE = [
    "  ___  ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
    " |   | ",
]

# 中環廣場（Central Plaza）：金字塔尖頂與尖塔
CENTRAL_PLAZA_SHAPE = [
    "    ^    ",
    "   / \\   ",
    "  /   \\  ",
    " /     \\ ",
    "/       \\",
    "|       |",
    "|       |",
    "|       |",
    "|       |",
    "|       |",
    "|       |",
    "|       |",
    "|       |",
    "|       |",
]

# 怡和大廈（Jardine House）：圓形窗戶
JARDINE_SHAPE = [
    "_______",
    "|o|o|o|",
    "|o|o|o|",
    "|o|o|o|",
    "|o|o|o|",
    "|o|o|o|",
    "|o|o|o|",
    "|o|o|o|",
    "|o|o|o|",
    "|o|o|o|",
]

# 環球貿易廣場（ICC）：全港最高，收分塔樓
ICC_SHAPE = [
    "  /\\   ",
    " /  \\  ",
    "/    \\ ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
    "|    | ",
]

# (名稱, 形狀, 顏色, 水平位置比例)
LANDMARK_DEFS = [
    ("HSBC", HSBC_SHAPE, BRIGHT_WHITE, 0.08),
    ("BOC", BOC_SHAPE, BRIGHT_CYAN, 0.22),
    ("IFC", IFC_SHAPE, BRIGHT_BLUE, 0.36),
    ("CENTER", CENTER_SHAPE, BRIGHT_MAGENTA, 0.50),
    ("CENTRAL_PLAZA", CENTRAL_PLAZA_SHAPE, GOLD, 0.64),
    ("JARDINE", JARDINE_SHAPE, WARM_WHITE, 0.77),
    ("ICC", ICC_SHAPE, BRIGHT_CYAN, 0.90),
]

WINDOW_CHARS = {"o", "░"}


class Landmark:
    """地標建築：以固定 ASCII 輪廓繪製。"""

    def __init__(self, name, shape, color, x):
        self.name = name
        self.shape = shape
        self.color = color
        self.x = x
        self.width = max(len(r) for r in shape)
        self.height = len(shape)

    def draw(self, frame, bottom_y):
        top_y = bottom_y - self.height + 1
        for dy, row in enumerate(self.shape):
            y = top_y + dy
            if y < 0 or y >= frame.height:
                continue
            for dx, ch in enumerate(row):
                if ch == " ":
                    continue
                x = self.x + dx
                if 0 <= x < frame.width:
                    color = BRIGHT_YELLOW if ch in WINDOW_CHARS else self.color
                    frame.set(x, y, ch, color, bold=True)


class Building:
    """單棟建築：矩形本體 + 隨機閃爍的黃色窗戶。"""

    def __init__(self, x, width, height, color):
        self.x = x
        self.width = width
        self.height = height
        self.color = color
        self.window_color = random.choice(WINDOW_COLORS)
        # 窗戶位置（相對於建築左上角）
        self.windows = []
        for dy in range(1, height - 1, 2):
            for dx in range(1, width - 1, 2):
                self.windows.append({
                    "dx": dx,
                    "dy": dy,
                    "lit": random.random() < 0.55,
                    "color": random.choice(WINDOW_COLORS),
                })

    def update(self):
        # 非地標建築的窗戶燈光保持靜態，不閃爍
        pass

    def draw(self, frame, bottom_y):
        top_y = bottom_y - self.height + 1
        lit_map = {(w["dx"], w["dy"]): w for w in self.windows}
        for dy in range(self.height):
            y = top_y + dy
            if y < 0 or y >= frame.height:
                continue
            for dx in range(self.width):
                x = self.x + dx
                if x < 0 or x >= frame.width:
                    continue
                w = lit_map.get((dx, dy))
                if w is not None and w["lit"]:
                    frame.set(x, y, WINDOW_LIT_CHAR, w["color"])
                elif w is not None:
                    frame.set(x, y, WINDOW_DARK_CHAR, self.color)
                else:
                    frame.set(x, y, BODY_CHAR, self.color)


class Skyline:
    """維多利亞港天際線：地標建築 + 隨機樓宇。"""

    def __init__(self, width, height, water_height=4):
        self.width = width
        self.height = height
        self.water_height = water_height
        self.bottom_y = height - water_height - 1
        self.landmarks = self._place_landmarks()
        occupied = sorted((lm.x, lm.x + lm.width) for lm in self.landmarks)
        self.buildings = self._generate(occupied)

    def _place_landmarks(self):
        landmarks = []
        occupied = []
        for name, shape, color, frac in LANDMARK_DEFS:
            w = max(len(r) for r in shape)
            if w > self.width:
                continue
            x = int(self.width * frac) - w // 2
            x = max(0, min(x, self.width - w))
            if any(not (x + w <= s or x >= e) for s, e in occupied):
                continue
            landmarks.append(Landmark(name, shape, color, x))
            occupied.append((x, x + w))
        return landmarks

    def _generate(self, occupied):
        buildings = []
        cursor = 0
        for s, e in occupied:
            if s > cursor:
                self._fill_gap(buildings, cursor, s)
            cursor = max(cursor, e)
        if cursor < self.width:
            self._fill_gap(buildings, cursor, self.width)
        return buildings

    def _fill_gap(self, buildings, start, end):
        max_h = max(4, self.bottom_y)
        x = start
        while x < end:
            w = random.randint(3, 7)
            if x + w > end:
                w = end - x
            if w < 2:
                break
            # 非地標建築維持低矮，讓上方留出更多空間給煙火
            if random.random() < 0.1:
                h = random.randint(int(max_h * 0.32), int(max_h * 0.42))
            else:
                h = random.randint(int(max_h * 0.12), int(max_h * 0.28))
            h = max(3, min(h, max_h))
            color = random.choice(BUILDING_COLORS)
            buildings.append(Building(x, w, h, color))
            x += w + random.randint(0, 1)

    def update(self):
        for b in self.buildings:
            b.update()

    def draw(self, frame):
        for b in self.buildings:
            b.draw(frame, self.bottom_y)
        for lm in self.landmarks:
            lm.draw(frame, self.bottom_y)


# 星星字元（不納入海面倒影，避免星空被反射到水面）
_STAR_CHARS = {"*", "+", "·", "✦", "✧", "⋆"}


class Water:
    """靜態海面波浪，並反射建築與煙火的光線。"""

    def __init__(self, width, height, water_height=4):
        self.width = width
        self.height = height
        self.water_height = water_height
        self.top_y = height - water_height

    def _column_lights(self, lights):
        """將煙火光源依水平位置聚合，回傳每欄最強的光源 (強度, 顏色)。"""
        columns = {}
        if not lights:
            return columns
        for lx, ly, color, strength in lights:
            cx = int(round(lx))
            for dx in range(-3, 4):
                x = cx + dx
                if 0 <= x < self.width:
                    falloff = max(0.0, 1.0 - abs(dx) / 4.0)
                    s = strength * falloff
                    if s <= 0:
                        continue
                    current = columns.get(x)
                    if current is None or s > current[0]:
                        columns[x] = (s, color)
        return columns

    def draw(self, frame, t, lights=None, reflection=None):
        column_lights = self._column_lights(lights)
        for row in range(self.water_height):
            y = self.top_y + row
            if y < 0 or y >= frame.height:
                continue
            # 越靠近海面頂端（岸邊）反射越強
            depth_fade = 1.0 - row / (self.water_height + 1)
            # 建築倒影：以海面為鏡面，取上方對稱位置
            src_y = self.top_y - 1 - row
            for x in range(self.width):
                # 靜態波浪：不隨時間流動
                phase = x * 0.28 + row * 0.9
                idx = int((math.sin(phase) + 1) * 0.5 * (len(WAVE_CHARS) - 1))
                ch = WAVE_CHARS[idx % len(WAVE_CHARS)]
                # 越靠近岸邊越亮
                color = WATER_COLORS[(row + int(math.sin(phase) * 0.5 + 0.5)) % len(WATER_COLORS)]

                # 建築倒影（較暗、較深的水面以波浪字元呈現）
                if reflection is not None and 0 <= src_y < len(reflection):
                    rch, rcolor, _ = reflection[src_y][x]
                    if rch != " " and rch not in _STAR_CHARS:
                        if row < self.water_height // 2:
                            ch = rch
                        else:
                            ch = WAVE_CHARS[(idx + row) % len(WAVE_CHARS)]
                        color = (DIM + rcolor) if rcolor else DIM

                light = column_lights.get(x)
                if light is not None:
                    strength, light_color = light
                    # 波光閃爍：隨時間與位置閃動，模擬水面反射
                    shimmer = 0.5 + 0.5 * math.sin(t * 3.2 + x * 0.7 + row * 1.3)
                    intensity = strength * depth_fade * (0.55 + 0.45 * shimmer)
                    if intensity > 0.22:
                        color = light_color
                        # 反射處使用較亮的波浪字元
                        ch = WAVE_CHARS[(idx + 1) % len(WAVE_CHARS)]

                frame.set(x, y, ch, color)
