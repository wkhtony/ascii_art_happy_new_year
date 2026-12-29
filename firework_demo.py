#!/usr/bin/env python3
"""獨立煙火動畫示範：只有彩色煙火，無建築與橫幅。"""

import argparse
import random
import sys
import time

from config import (
    DEFAULT_FPS,
    get_terminal_size,
    BRIGHT_CYAN,
    GOLD,
    DIM_GRAY,
    BOLD,
    RESET,
)
from animation import Frame, Terminal, FrameClock
from fireworks import FireworksManager


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="彩色 ASCII 煙火示範")
    parser.add_argument("--duration", type=float, default=None, help="持續秒數（預設無限）")
    parser.add_argument("--fps", type=int, default=DEFAULT_FPS, help=f"幀率（預設 {DEFAULT_FPS}）")
    parser.add_argument("--seed", type=int, default=None, help="隨機種子")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if args.seed is not None:
        random.seed(args.seed)

    fps = max(1, args.fps)
    term_width, term_height = get_terminal_size()
    width = term_width
    height = max(10, term_height - 1)

    frame = Frame(width, height)
    manager = FireworksManager(width, height, fps=fps, max_fireworks=8, spawn_scale=1.6)
    clock = FrameClock(fps)
    start = time.perf_counter()
    elapsed = 0.0

    terminal = Terminal()
    try:
        with terminal:
            while True:
                dt = clock.tick()
                elapsed = time.perf_counter() - start

                manager.update(dt)
                frame.clear()
                manager.draw(frame)

                status = "  ".join([
                    f"{BOLD}{BRIGHT_CYAN}煙火示範{RESET}",
                    f"{DIM_GRAY}Ctrl+C 結束{RESET}",
                    f"{GOLD}時間 {elapsed:5.1f}s{RESET}",
                    f"{GOLD}FPS {fps}{RESET}",
                ])
                terminal.draw(frame, status)

                if args.duration is not None and elapsed >= args.duration:
                    break
    except KeyboardInterrupt:
        pass
    finally:
        terminal.exit()

    print(f"{BRIGHT_CYAN}煙火示範結束（播放 {elapsed:.1f} 秒）。{RESET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
