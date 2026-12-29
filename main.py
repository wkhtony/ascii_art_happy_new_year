#!/usr/bin/env python3
"""香港維多利亞港新年 ASCII 動畫 - 程式進入點。"""

import argparse
import random
import sys
import time

from config import (
    DEFAULT_FPS,
    DEFAULT_MESSAGE,
    DEFAULT_YEAR,
    get_terminal_size,
    BRIGHT_YELLOW,
    BRIGHT_CYAN,
    GOLD,
    DIM_GRAY,
    BOLD,
    RESET,
)
from animation import Frame, Terminal, FrameClock
from ascii_art import (
    text_to_banner,
    draw_banner,
    StarField,
)
from buildings import Skyline, Water
from fireworks import FireworksManager

WATER_HEIGHT = 8


class Scene:
    """整合所有視覺圖層的場景。"""

    def __init__(self, width, height, message, year, fps):
        self.width = width
        self.height = height
        self.message = message
        self.year = year
        self.fps = fps

        self.frame = Frame(width, height)
        self.stars = StarField(width, height)
        self.skyline = Skyline(width, height, WATER_HEIGHT)
        self.water = Water(width, height, WATER_HEIGHT)
        self.fireworks = FireworksManager(width, height, fps=fps)

        self.message_banner = text_to_banner(message)
        self.year_banner = text_to_banner(year)

    def update(self, dt, t):
        self.stars.update(t)
        self.skyline.update()
        self.fireworks.update(dt)

    def draw(self, t):
        frame = self.frame
        frame.clear()

        # 1. 星空
        self.stars.draw(frame, max_y=self.skyline.bottom_y)

        # 2. 天際線建築
        self.skyline.draw(frame)
        # 擷取天際線畫面，供海面產生建築倒影
        reflection = [row[:] for row in frame.cells]

        # 3. 煙火
        self.fireworks.draw(frame)

        # 4. 海面波浪、建築倒影與煙火倒影
        self.water.draw(frame, t, self.fireworks.lights(), reflection)

        # 5. 新年橫幅
        self._draw_banners(frame)

        return frame

    def _draw_banners(self, frame):
        top = 1
        if self.message_banner:
            draw_banner(frame, self.message_banner, top)
            top += len(self.message_banner) + 1
        else:
            # 非 ASCII 訊息（例如中文）：直接置中顯示
            text = self.message
            x = max(0, (frame.width - len(text)) // 2)
            frame.draw_text(x, top, text, BRIGHT_YELLOW, bold=True)
            top += 2

        if self.year_banner:
            draw_banner(frame, self.year_banner, top, color=BRIGHT_CYAN)


def build_status(elapsed, fps, message, duration):
    parts = [
        f"{BOLD}{BRIGHT_CYAN}新年 ASCII 動畫{RESET}",
        f"{DIM_GRAY}Ctrl+C 結束{RESET}",
        f"{GOLD}時間 {elapsed:5.1f}s{RESET}",
        f"{GOLD}FPS {fps}{RESET}",
    ]
    if duration:
        parts.append(f"{GOLD}剩餘 {max(0.0, duration - elapsed):4.1f}s{RESET}")
    parts.append(f"{DIM_GRAY}訊息: {message}{RESET}")
    return "  ".join(parts)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="香港維多利亞港新年 ASCII 動畫（彩色終端機版）"
    )
    parser.add_argument(
        "--message",
        default=DEFAULT_MESSAGE,
        help=f"新年祝福文字（預設：{DEFAULT_MESSAGE}）",
    )
    parser.add_argument(
        "--year",
        default=DEFAULT_YEAR,
        help=f"年份文字（預設：{DEFAULT_YEAR}）",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="動畫持續秒數（預設：無限運行）",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=DEFAULT_FPS,
        help=f"幀率（預設：{DEFAULT_FPS}）",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="隨機種子（用於重現相同動畫）",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.seed is not None:
        random.seed(args.seed)

    fps = max(1, args.fps)
    term_width, term_height = get_terminal_size()
    # 保留最底一行給狀態列
    width = term_width
    height = max(10, term_height - 1)

    scene = Scene(width, height, args.message, args.year, fps)
    clock = FrameClock(fps)
    start = time.perf_counter()
    elapsed = 0.0

    terminal = Terminal()
    try:
        with terminal:
            while True:
                dt = clock.tick()
                elapsed = time.perf_counter() - start
                t = elapsed

                scene.update(dt, t)
                frame = scene.draw(t)
                status = build_status(elapsed, fps, args.message, args.duration)
                terminal.draw(frame, status)

                if args.duration is not None and elapsed >= args.duration:
                    break
    except KeyboardInterrupt:
        pass
    finally:
        terminal.exit()

    print(f"{BRIGHT_YELLOW}新年快樂！{RESET} 動畫已結束（播放 {elapsed:.1f} 秒）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
