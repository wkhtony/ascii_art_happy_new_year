#!/usr/bin/env python3
"""產生 New Year ASCII 動畫的 macOS Terminal 風格 GIF。

此工具僅用於產生 README 的示範 GIF，需要 Pillow 與 ffmpeg：

    python3 -m pip install pillow
    python3 tools/make_gif.py

專案本身執行時仍只使用 Python 標準庫。
"""

import argparse
import math
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

from main import Scene, build_status  # noqa: E402

# ---------------------------------------------------------------------------
# ANSI 顏色 -> RGB
# ---------------------------------------------------------------------------
# macOS Terminal.app 預設 ANSI 16 色（Basic / Pro 等內建描述檔共用）
STANDARD_16 = [
    (0, 0, 0),          # black
    (194, 54, 33),      # red
    (37, 188, 36),      # green
    (173, 173, 39),     # yellow
    (73, 46, 225),      # blue
    (211, 56, 211),     # magenta
    (51, 187, 200),     # cyan
    (203, 204, 205),    # white
    (129, 131, 131),    # bright black
    (255, 95, 86),      # bright red
    (90, 247, 142),     # bright green
    (243, 249, 157),    # bright yellow
    (87, 199, 255),     # bright blue
    (255, 106, 193),    # bright magenta
    (154, 237, 254),    # bright cyan
    (255, 255, 255),    # bright white
]

ANSI_RE = re.compile(r"\033\[([0-9;]*)m")


def xterm256_to_rgb(n):
    """將 xterm 256 色索引轉為 RGB。"""
    if n < 16:
        return STANDARD_16[n]
    if n < 232:
        n -= 16
        r, g, b = n // 36, (n % 36) // 6, n % 6

        def channel(v):
            return 0 if v == 0 else 55 + v * 40

        return (channel(r), channel(g), channel(b))
    v = 8 + (n - 232) * 10
    return (v, v, v)


# SGR 2（dim）在 macOS Terminal 中約以 55% 亮度呈現
DIM_FACTOR = 0.55
DEFAULT_FG = (203, 204, 205)


def _apply_sgr(state, parts):
    """套用一組 SGR 參數到 (color, bold, dim) 狀態。"""
    color, bold, dim = state
    i = 0
    while i < len(parts):
        p = parts[i]
        if p == 0:
            color, bold, dim = None, False, False
        elif p == 1:
            bold = True
        elif p == 2:
            dim = True
        elif p == 22:
            bold, dim = False, False
        elif p == 39:
            color = None
        elif p == 38 and i + 2 < len(parts) and parts[i + 1] == 5:
            color = xterm256_to_rgb(parts[i + 2])
            i += 2
        elif p == 38 and i + 4 < len(parts) and parts[i + 1] == 2:
            color = (parts[i + 2], parts[i + 3], parts[i + 4])
            i += 4
        elif 30 <= p <= 37:
            color = STANDARD_16[p - 30]
        elif 90 <= p <= 97:
            color = STANDARD_16[p - 90 + 8]
        i += 1
    return color, bold, dim


def _dim_rgb(rgb):
    return tuple(int(c * DIM_FACTOR) for c in rgb)


def ansi_to_rgb(code):
    """將 ANSI 顏色碼（可含多個 SGR，例如 DIM + 256 色）轉為 RGB。"""
    if not code:
        return None
    state = (None, False, False)
    for m in ANSI_RE.finditer(code):
        parts = [int(p) for p in m.group(1).split(";") if p]
        state = _apply_sgr(state, parts)
    color, _bold, dim = state
    if color is None:
        if dim:
            return _dim_rgb(DEFAULT_FG)
        return None
    if dim:
        color = _dim_rgb(color)
    return color


def parse_ansi_segments(text):
    """將含 ANSI 控制碼的字串拆成 (文字, RGB, 粗體) 片段。"""
    segments = []
    pos = 0
    state = (None, False, False)
    for m in ANSI_RE.finditer(text):
        if m.start() > pos:
            color, bold, dim = state
            rgb = color if color is not None else DEFAULT_FG
            if dim:
                rgb = _dim_rgb(rgb)
            segments.append((text[pos:m.start()], rgb, bold))
        parts = [int(p) for p in m.group(1).split(";") if p]
        state = _apply_sgr(state, parts)
        pos = m.end()
    if pos < len(text):
        color, bold, dim = state
        rgb = color if color is not None else DEFAULT_FG
        if dim:
            rgb = _dim_rgb(rgb)
        segments.append((text[pos:], rgb, bold))
    return segments


# ---------------------------------------------------------------------------
# macOS Terminal 風格渲染器
# ---------------------------------------------------------------------------
class TerminalRenderer:
    """將 Frame 繪製成 macOS Terminal 視窗風格的圖片。"""

    def __init__(self, cols, rows, font_size=13, title=None):
        self.cols = cols
        self.rows = rows
        self.font_size = font_size
        self.title = title or "ascii_happy_new_year — python3 main.py"

        menlo = "/System/Library/Fonts/Menlo.ttc"
        hira = "/System/Library/Fonts/Hiragino Sans GB.ttc"
        self.font = ImageFont.truetype(menlo, font_size, index=0)
        self.font_bold = ImageFont.truetype(menlo, font_size, index=1)
        self.cjk_font = ImageFont.truetype(hira, font_size, index=0)
        self.cjk_font_bold = ImageFont.truetype(hira, font_size, index=2)
        self.title_font = ImageFont.truetype(
            "/System/Library/Fonts/SFNS.ttf", 13
        )

        self.cell_w = math.ceil(self.font.getlength("M"))
        self.ascent, self.descent = self.font.getmetrics()
        self.line_h = self.ascent + self.descent + 1

        self.content_w = cols * self.cell_w
        self.content_h = rows * self.line_h

        # 預設 180 欄 × 58 列、字型 11
        self.pad_x = 12
        self.pad_y = 8
        self.title_h = 28
        self.outer = 20
        self.radius = 10

        self.win_w = self.content_w + 2 * self.pad_x
        self.win_h = self.title_h + self.content_h + 2 * self.pad_y
        self.img_w = self.win_w + 2 * self.outer
        self.img_h = self.win_h + 2 * self.outer

        self.content_x = self.outer + self.pad_x
        self.content_y = self.outer + self.title_h + self.pad_y

        self.base = self._build_chrome()

    def _build_chrome(self):
        """預先繪製視窗外框、標題列與內容背景（每幀重用）。"""
        img = Image.new("RGB", (self.img_w, self.img_h), (24, 24, 28))
        draw = ImageDraw.Draw(img)
        for y in range(self.img_h):
            t = y / max(1, self.img_h - 1)
            draw.line(
                [(0, y), (self.img_w, y)],
                fill=(int(28 + 10 * t), int(30 + 10 * t), int(38 + 12 * t)),
            )

        # 視窗陰影
        shadow = Image.new("RGBA", (self.img_w, self.img_h), (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(shadow)
        sdraw.rounded_rectangle(
            [
                self.outer,
                self.outer + 6,
                self.outer + self.win_w,
                self.outer + self.win_h + 6,
            ],
            radius=self.radius,
            fill=(0, 0, 0, 160),
        )
        shadow = shadow.filter(ImageFilter.GaussianBlur(10))
        img = Image.alpha_composite(img.convert("RGBA"), shadow).convert("RGB")
        draw = ImageDraw.Draw(img)

        # 視窗本體
        draw.rounded_rectangle(
            [
                self.outer,
                self.outer,
                self.outer + self.win_w,
                self.outer + self.win_h,
            ],
            radius=self.radius,
            fill=(30, 30, 34),
            outline=(70, 70, 78),
            width=1,
        )

        # 標題列
        draw.rounded_rectangle(
            [
                self.outer,
                self.outer,
                self.outer + self.win_w,
                self.outer + self.title_h + self.radius,
            ],
            radius=self.radius,
            fill=(48, 48, 54),
        )
        draw.rectangle(
            [
                self.outer,
                self.outer + self.title_h,
                self.outer + self.win_w,
                self.outer + self.title_h + self.radius,
            ],
            fill=(48, 48, 54),
        )
        draw.line(
            [
                (self.outer, self.outer + self.title_h),
                (self.outer + self.win_w, self.outer + self.title_h),
            ],
            fill=(70, 70, 78),
        )

        # 紅黃綠交通燈
        cy = self.outer + self.title_h // 2
        for i, color in enumerate(
            [(255, 95, 86), (255, 189, 46), (39, 201, 63)]
        ):
            cx = self.outer + 18 + i * 20
            r = 6
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)

        # 標題文字
        draw.text(
            (self.outer + self.win_w / 2, self.outer + self.title_h / 2),
            self.title,
            font=self.title_font,
            fill=(200, 200, 205),
            anchor="mm",
        )

        # 內容背景（夜空深藍）
        draw.rectangle(
            [
                self.content_x,
                self.content_y,
                self.content_x + self.content_w,
                self.content_y + self.content_h,
            ],
            fill=(8, 12, 28),
        )
        return img

    def _draw_status(self, draw, status, y0):
        """以 Menlo（ASCII）與 Hiragino（CJK）混合字型繪製狀態列。"""
        x = self.content_x
        limit = self.content_x + self.content_w
        baseline = y0 + self.ascent
        for text, color, bold in parse_ansi_segments(status):
            rgb = color or (200, 200, 200)
            for ch in text:
                if ord(ch) > 0x2E80:
                    font = self.cjk_font_bold if bold else self.cjk_font
                    w = font.getlength(ch)
                else:
                    font = self.font_bold if bold else self.font
                    w = self.cell_w
                if x + w > limit:
                    return
                draw.text(
                    (x, baseline), ch, font=font, fill=rgb, anchor="ls"
                )
                x += w

    def render(self, frame, status):
        img = self.base.copy()
        draw = ImageDraw.Draw(img)

        # 繪製 Frame 內的每個 cell
        for y, row in enumerate(frame.cells):
            baseline = self.content_y + y * self.line_h + self.ascent
            for x, (ch, color, bold) in enumerate(row):
                if ch == " ":
                    continue
                rgb = ansi_to_rgb(color) or (220, 220, 220)
                font = self.font_bold if bold else self.font
                draw.text(
                    (self.content_x + x * self.cell_w, baseline),
                    ch,
                    font=font,
                    fill=rgb,
                    anchor="ls",
                )

        # 狀態列（最後一行）
        status_y = self.content_y + (self.rows - 1) * self.line_h
        self._draw_status(draw, status, status_y)
        return img


# ---------------------------------------------------------------------------
# 主程式
# ---------------------------------------------------------------------------
def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="產生 New Year ASCII 動畫的 macOS Terminal 風格 GIF"
    )
    parser.add_argument(
        "--output",
        default=str(ROOT / "demo.gif"),
        help="輸出 GIF 路徑（預設：ascii_happy_new_year/demo.gif）",
    )
    parser.add_argument(
        "--width", type=int, default=180, help="終端機欄數（預設 180）"
    )
    parser.add_argument(
        "--height", type=int, default=58, help="終端機列數（預設 58）"
    )
    parser.add_argument("--font-size", type=int, default=11, help="字型大小")
    parser.add_argument("--fps", type=int, default=20, help="模擬幀率")
    parser.add_argument(
        "--duration", type=float, default=30.0, help="擷取秒數（預設 30）"
    )
    parser.add_argument(
        "--warmup", type=float, default=2.0, help="擷取前的暖機秒數"
    )
    parser.add_argument(
        "--speed", type=float, default=2.5, help="GIF 快轉倍率"
    )
    parser.add_argument("--seed", type=int, default=42, help="隨機種子")
    parser.add_argument(
        "--message", default="HAPPY NEW YEAR", help="新年祝福文字"
    )
    parser.add_argument("--year", default="2027", help="年份文字")
    parser.add_argument(
        "--frame-ms", type=int, default=75, help="每幀延遲毫秒數"
    )
    parser.add_argument(
        "--keep-frames", action="store_true", help="保留暫存 PNG 幀"
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    if shutil.which("ffmpeg") is None:
        print("找不到 ffmpeg，請先安裝 ffmpeg。", file=sys.stderr)
        return 1

    random.seed(args.seed)
    scene = Scene(
        width=args.width,
        height=args.height - 1,
        message=args.message,
        year=args.year,
        fps=args.fps,
    )
    renderer = TerminalRenderer(args.width, args.height, args.font_size)

    dt = 1.0 / args.fps
    t = 0.0

    # 暖機：讓煙火進入畫面
    for _ in range(int(round(args.warmup * args.fps))):
        t += dt
        scene.update(dt, t)

    frames_dir = Path(tempfile.mkdtemp(prefix="newyear_frames_"))
    total = int(round(args.duration * args.fps))
    print(f"擷取 {total} 幀（{args.duration:.1f}s @ {args.fps}fps）...")
    for i in range(total):
        t += dt
        scene.update(dt, t)
        frame = scene.draw(t)
        status = build_status(t, args.fps, args.message, None)
        img = renderer.render(frame, status)
        img.save(frames_dir / f"frame_{i:04d}.png")

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    # 以「擷取幀率 × 快轉倍率」重新解讀影格時間，達到快轉效果
    playback_fps = args.fps * args.speed
    vf = (
        "split[s0][s1];"
        "[s0]palettegen=max_colors=256:stats_mode=diff[p];"
        "[s1][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-framerate",
        f"{playback_fps:.3f}",
        "-i",
        str(frames_dir / "frame_%04d.png"),
        "-vf",
        vf,
        "-loop",
        "0",
        str(out),
    ]
    print("以 ffmpeg 編碼 GIF...")
    subprocess.run(cmd, check=True)

    if not args.keep_frames:
        shutil.rmtree(frames_dir, ignore_errors=True)
    else:
        print(f"暫存幀保留於：{frames_dir}")

    size_kb = out.stat().st_size / 1024
    print(f"完成：{out}（{size_kb:.1f} KB）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
