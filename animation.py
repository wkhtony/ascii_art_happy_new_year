"""動畫協調器：Frame buffer、終端機輸出與幀率控制。"""

import sys
import time

from config import RESET, BOLD

# 終端機控制序列
HIDE_CURSOR = "\033[?25l"
SHOW_CURSOR = "\033[?25h"
ENTER_ALT_SCREEN = "\033[?1049h"
EXIT_ALT_SCREEN = "\033[?1049l"
CLEAR_SCREEN = "\033[2J"
CURSOR_HOME = "\033[H"


class Frame:
    """二維字元緩衝區，每個 cell 儲存 (字元, 顏色, 粗體)。"""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.cells = [[(" ", "", False) for _ in range(width)] for _ in range(height)]

    def clear(self):
        for row in self.cells:
            for x in range(self.width):
                row[x] = (" ", "", False)

    def set(self, x, y, ch, color="", bold=False):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.cells[y][x] = (ch, color, bold)

    def draw_text(self, x, y, text, color="", bold=False):
        for i, ch in enumerate(text):
            self.set(x + i, y, ch, color, bold)

    def render(self):
        """轉為含 ANSI 顏色碼的字串。"""
        lines = []
        for row in self.cells:
            parts = []
            current = None
            for ch, color, bold in row:
                code = (BOLD + color) if (bold and color) else color
                if code != current:
                    if code:
                        parts.append(code)
                    else:
                        parts.append(RESET)
                    current = code
                parts.append(ch)
            parts.append(RESET)
            lines.append("".join(parts))
        return "\n".join(lines)


class Terminal:
    """終端機輸出管理：進入/離開全螢幕模式、繪製幀。"""

    def __init__(self, stream=None):
        self.stream = stream or sys.stdout
        self._entered = False

    def enter(self):
        if self._entered:
            return
        self.stream.write(ENTER_ALT_SCREEN + HIDE_CURSOR + CLEAR_SCREEN + CURSOR_HOME)
        self.stream.flush()
        self._entered = True

    def exit(self):
        if not self._entered:
            return
        self.stream.write(RESET + SHOW_CURSOR + EXIT_ALT_SCREEN)
        self.stream.flush()
        self._entered = False

    def draw(self, frame, status=""):
        output = CURSOR_HOME + frame.render() + RESET
        if status:
            output += "\n" + status + RESET
        self.stream.write(output)
        self.stream.flush()

    def __enter__(self):
        self.enter()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.exit()
        return False


class FrameClock:
    """固定幀率時鐘，回傳每幀實際經過的秒數。"""

    def __init__(self, fps):
        self.fps = max(1, fps)
        self.frame_time = 1.0 / self.fps
        self.last = time.perf_counter()

    def tick(self):
        now = time.perf_counter()
        elapsed = now - self.last
        remaining = self.frame_time - elapsed
        if remaining > 0:
            time.sleep(remaining)
            now = time.perf_counter()
        dt = now - self.last
        self.last = now
        return dt
