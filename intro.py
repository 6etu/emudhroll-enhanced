"""Launch animation: a braille lotus, a turning halo and the credits.

The animation is purely decorative: it must never stop the tool from working.
On a non-interactive terminal (pipes, log files, CI) it falls back to a single
plain credit line, and any keypress skips straight to the last frame.
"""

from __future__ import annotations

import math
import os
import re
import shutil
import sys
import time

# -- artwork -----------------------------------------------------------------

LOTUS = [
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⡀",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⠤⠤⣄⠀⢀⠔⠱⢦⡀⢠⡞⠤⠽⢦⠀⢀⣤⣤",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⡸⠒⣄⡈⣷⠞⠀⠀⠀⣹⠏⠀⠐⠈⣼⠗⢩⣤⣾⢹⡄⣠⣖⠇",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣇⡯⠂⢙⢿⠀⠀⠀⡰⡍⠀⠀⠠⣡⡎⡌⣭⠃⡇⣷⠟⠁⣟⡇",
    "⠀⠀⠀⢰⡩⠐⣤⡀⡾⣡⢃⢧⠀⡰⣴⡀⢀⣶⣹⠟⣶⢆⣴⣷⢠⣼⢿⡖⢱⠃⢠⠔⣟⡇",
    "⠀⢀⠤⡤⣗⡃⣴⣯⣿⡕⣺⡞⣾⡧⠛⠫⣯⡿⠛⢙⢿⠿⣼⡿⠋⢹⡚⡠⢸⣄⠚⠴⣼",
    "⠀⠈⡞⠄⠉⡣⣿⣾⢿⡂⠉⢷⢪⣰⠆⠀⠉⠑⡴⠉⠀⠀⢈⢣⡀⡾⣎⠀⢨⡏⠠⢁⠃⠀⣀⣠⢤⣦⡄⠤⠤⣤",
    "⡖⠖⠼⢦⣀⠀⠫⡱⢬⣻⣆⠙⢣⣊⣴⡈⢀⢸⠔⠠⠀⠀⠀⠘⣹⠏⠄⣤⣔⡷⣡⠞⣺⠽⢒⣪⣟⡟⠀⢀⣷⠋",
    "⠘⢅⡢⠈⢗⠀⠘⢻⣶⡨⡰⢦⣄⠠⠶⠈⠠⠘⠀⠀⠀⠀⢐⢺⠁⠀⠈⡆⡛⡵⠟⣊⠔⡪⢞⣥⡾⡀⣴⠟⠁",
    "⠀⠀⠙⠷⣄⡓⢄⠘⣿⣿⣦⡠⢀⠑⢤⣰⠔⠊⠉⠑⠤⢀⢈⢇⠀⠀⠀⣨⠮⠒⣉⠔⠛⣢⣞⣡⠴⠊",
    "⠀⠀⠀⣀⣀⡙⠳⢿⣞⣿⣿⣿⣮⣵⣂⢗⠀⢄⠀⠀⠀⠀⠹⠀⢀⠄⠪⠐⡒⢈⣠⠴⠾⠚⠋",
    "⠀⠀⠻⣿⣿⣿⣿⣿⡉⢍⠉⠉⢟⠫⢭⡿⡶⠄⢀⣀⠀⣠⠾⢒⠁⠵⣆⠷⢿⡟⡛⠛⠱⠲⠶⢠⣤⣄⣀⣀",
    "⠀⠀⠀⠀⠉⠛⠛⢛⣻⣾⣦⣦⣤⣁⣂⣑⣿⣿⣿⣿⣷⣾⣶⣿⣿⠟⠁⠀⠀⠀⠉⠒⠫⠄⡀⠀⠀⠉⣉⡿⠛",
    "⠀⠀⢀⣠⡤⠶⣿⣿⣿⣿⣿⡿⣿⡿⠿⣟⣝⠾⠿⢿⣿⠿⢿⢻⣿⠳⣶⣤⣀⡀⠀⠀⠀⠀⠀⠙⠛⠥⡀",
    "⠀⠸⠯⠄⣀⠀⠠⠤⠔⠒⠛⠉⠁⠀⠐⡟⠈⠁⠀⠀⠀⠀⠎⣺⠏⠀⠀⠉⠙⠛⠳⠶⠶⢄⣤⣠⡤⠞⠃",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⣄⠀⠀⠀⢀⡠⠞⠁",
    "⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⠒⠚⠁",
]

# Braille blanks (U+2800) are silent fillers: turn them into plain spaces so
# the renderer skips them and the art keeps its original 42-column layout.
LOTUS = [line.replace("\u2800", " ").rstrip() for line in LOTUS]
ART_W = max(len(line) for line in LOTUS)
ART_H = len(LOTUS)
CANVAS_W = ART_W + 12
CANVAS_H = ART_H + 2
BLOOM_X = 28.0
BLOOM_Y = 4.5
X0 = (CANVAS_W - ART_W) // 2
Y0 = 1

TEXT_LEFT = "made by "
TEXT_NAME = "SPIRAME Team"
TEXT_SEMI = " ;"
TEXT_LOVE_A = "patched by "
TEXT_LOVE_B = "etu"
TEXT_LOVE_C = " with love "
TEXT_HEART = "<3"
TEXT_W = max(
    len(TEXT_LEFT + TEXT_NAME + TEXT_SEMI),
    len(TEXT_LOVE_A + TEXT_LOVE_B + TEXT_LOVE_C + TEXT_HEART),
)

FRAMES = 40
FRAME_DELAY = 0.07
REVEAL_START = 10
TYPING_FRAMES = 16

# -- ansi --------------------------------------------------------------------

RESET = "\x1b[0m"
BOLD = "\x1b[1m"
HOME = "\x1b[H"
CLEAR = "\x1b[2J"
CLR_EOL = "\x1b[K"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"

PETAL = (53, 89, 125, 132, 169, 175, 181, 212, 218, 225)
LEAF = (28, 34, 41, 47, 71, 78, 84, 120)
WATER = (24, 31, 38, 45, 51, 87)
SPARK = (147, 183, 219, 225, 231)
GOLD = (94, 136, 178, 214, 220)
HEART = (160, 162, 197, 199, 204)
TITLE = 213
NAME = 219


def _fg(n: int) -> str:
    return f"\x1b[38;5;{n}m"


def _enable_ansi() -> None:
    """Turn on virtual-terminal processing for the Windows console."""
    if os.name == "nt":
        os.system("")


def _color_enabled() -> bool:
    return (
        sys.stdout.isatty()
        and os.environ.get("NO_COLOR") is None
        and os.environ.get("TERM") != "dumb"
    )


def _key_pressed() -> bool:
    if not sys.stdin or not sys.stdin.isatty():
        return False
    if os.name == "nt":
        import msvcrt

        if msvcrt.kbhit():
            msvcrt.getwch()
            return True
        return False

    import select

    ready, _, _ = select.select([sys.stdin], [], [], 0)
    if ready:
        sys.stdin.read(1)
        return True
    return False


# -- frame composition -------------------------------------------------------


class Frame:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.chars = [[" "] * width for _ in range(height)]
        self.colors = [[""] * width for _ in range(height)]

    def put(self, row: int, col: int, char: str, color: str = "",
            overwrite: bool = True) -> None:
        if 0 <= row < self.height and 0 <= col < self.width:
            if not overwrite and self.chars[row][col] != " ":
                return
            self.chars[row][col] = char
            self.colors[row][col] = color

    def lines(self) -> list[str]:
        out = []
        for row in range(self.height):
            last = -1
            for col in range(self.width):
                if self.chars[row][col] != " ":
                    last = col
            if last < 0:
                out.append("")
                continue
            parts = []
            current = ""
            for col in range(last + 1):
                color = self.colors[row][col]
                if color != current:
                    parts.append(RESET)
                    if color:
                        parts.append(color)
                    current = color
                parts.append(self.chars[row][col])
            if current:
                parts.append(RESET)
            out.append("".join(parts))
        return out


def _shade(values: tuple[int, ...], level: float) -> int:
    index = int(max(0.0, min(0.999, level)) * len(values))
    return values[index]


def _art_color(row: int, col: int, sweep: float) -> str:
    dx = col - BLOOM_X
    dy = (row - BLOOM_Y) * 1.7
    distance = math.hypot(dx, dy)
    angle = math.atan2(-dy, dx)
    light = 0.5 + 0.5 * math.cos(angle - sweep)

    if row <= 8:
        # Blossom: a golden heart fading into violet then bright pink petals.
        if distance < 3.5:
            return _fg(_shade(GOLD, 0.55 + 0.45 * light))
        level = 0.2 + 0.55 * light + 0.25 * max(0.0, 1.0 - distance / 30.0)
        if distance < 7.5:
            level = max(level, 0.68 + 0.32 * light)
        return _fg(_shade(PETAL, level))

    if row <= 10:
        # Sepals and the top of the foliage: green with a travelling highlight.
        level = 0.35 + 0.6 * (0.5 + 0.5 * math.cos(sweep - col * 0.22))
        return _fg(_shade(LEAF, level))

    if row >= 15:
        # The base sits in water: teal shimmer instead of petals.
        level = 0.3 + 0.55 * (0.5 + 0.5 * math.cos(sweep - col * 0.18))
        return _fg(_shade(WATER, level))

    # Lower leaves: a slow diagonal wave of light across the blade.
    level = 0.3 + 0.5 * (0.5 + 0.5 * math.cos(sweep - col * 0.12 + row * 0.25))
    level += 0.12 * (0.5 + 0.5 * math.cos(sweep + angle))
    return _fg(_shade(LEAF, level))


def _draw_art(frame: Frame, visible_rows: int, sweep: float, edge: int) -> None:
    for row in range(min(visible_rows, ART_H)):
        line = LOTUS[row]
        for col, char in enumerate(line):
            if char == " ":
                continue
            if row == edge and visible_rows < ART_H:
                frame.put(Y0 + row, X0 + col, char, _fg(231))
                continue
            frame.put(Y0 + row, X0 + col, char, _art_color(row, col, sweep))


def _draw_ripple(frame: Frame, sweep: float) -> None:
    """A faint secondary wave just below the surface, to give the water depth."""
    row = Y0 + ART_H
    width = ART_W - 10
    start = X0 + (ART_W - width) // 2
    for i in range(width):
        level = 0.2 + 0.35 * (0.5 + 0.5 * math.cos(sweep - i * 0.35))
        frame.put(row, start + i, "-", _fg(_shade(WATER, level)))


def _draw_orbit(frame: Frame, cx: float, cy: float, angle: float, speed: float,
                rx: float, ry: float, trail: int) -> None:
    for k in range(trail):
        a = angle * speed - k * 0.13
        col = round(cx + rx * math.cos(a))
        row = round(cy + ry * math.sin(a))
        level = 1.0 - k / (trail + 1)
        char = "*" if k == 0 else ("+" if k == 1 else ("." if k < 4 else ":"))
        frame.put(row, col, char, _fg(_shade(SPARK, level)), overwrite=False)


FIRST = TEXT_LEFT + TEXT_NAME + TEXT_SEMI
SECOND = TEXT_LOVE_A + TEXT_LOVE_B + TEXT_LOVE_C + TEXT_HEART
FIRST_PARTS = (
    (TEXT_LEFT, _fg(245)),
    (TEXT_NAME, BOLD + _fg(TITLE)),
    (TEXT_SEMI, _fg(245)),
)


def _second_parts(heart_on: bool) -> tuple[tuple[str, str], ...]:
    return (
        (TEXT_LOVE_A, _fg(245)),
        (TEXT_LOVE_B, BOLD + _fg(NAME)),
        (TEXT_LOVE_C, _fg(245)),
        (TEXT_HEART, BOLD + _fg(231 if heart_on else HEART[-1])),
    )


def _slice(parts: tuple[tuple[str, str], ...], count: int) -> list[tuple[str, str]]:
    out = []
    budget = count
    for text, color in parts:
        if budget <= 0:
            break
        take = min(len(text), budget)
        out.append((text[:take], color))
        budget -= take
    return out


def _paint(parts: list[tuple[str, str]]) -> str:
    return "".join(color + text + RESET for text, color in parts)


def compose(index: int, cols: int) -> list[str]:
    t = index / (FRAMES - 1)
    sweep = 2 * math.pi * 1.25 * t
    revealed = int(min(1.0, (index + 1) / 10) * ART_H)
    frame = Frame(CANVAS_W, CANVAS_H)

    _draw_art(frame, revealed, sweep, revealed - 1 if revealed < ART_H else -1)
    _draw_ripple(frame, sweep)

    cx = X0 + BLOOM_X
    cy = Y0 + BLOOM_Y
    _draw_orbit(frame, cx, cy, sweep, 1.0, 19.0, 5.0, 8)

    typed = max(0.0, min(1.0, (index - REVEAL_START) / TYPING_FRAMES))
    count = int(typed * (len(FIRST) + len(SECOND)))
    heart_on = index >= REVEAL_START + TYPING_FRAMES and (index // 4) % 2 == 0

    pad = " " * max(0, (cols - CANVAS_W) // 2)
    out = [pad + line for line in frame.lines()]
    text_left = max(0, (cols - TEXT_W) // 2)

    if count:
        out.append("")
        shown = min(count, len(FIRST))
        offset = " " * ((TEXT_W - len(FIRST)) // 2)
        out.append(" " * text_left + offset + _paint(_slice(FIRST_PARTS, shown)))
    if count > len(FIRST):
        shown = min(len(SECOND), count - len(FIRST))
        out.append("")
        out.append(" " * text_left + _paint(_slice(_second_parts(heart_on), shown)))

    return out


def _fallback() -> None:
    print(f"{TEXT_LEFT}{TEXT_NAME} ; {TEXT_LOVE_A}{TEXT_LOVE_B}{TEXT_LOVE_C}{TEXT_HEART}")


def _emit(lines: list[str], colors: bool) -> str:
    if colors:
        body = "\n".join(line + CLR_EOL for line in lines)
    else:
        body = "\n".join(_strip_ansi(line) + CLR_EOL for line in lines)
    return HOME + body + "\n"


def _strip_ansi(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", text)


def play() -> None:
    cols, rows = shutil.get_terminal_size((80, 24))
    if not sys.stdout.isatty() or cols < CANVAS_W or rows < CANVAS_H + 5:
        _fallback()
        return

    colors = _color_enabled()
    if colors:
        _enable_ansi()

    out = sys.stdout
    try:
        out.write(HIDE_CURSOR + CLEAR + HOME)
        for index in range(FRAMES):
            out.write(_emit(compose(index, cols), colors))
            out.flush()

            if index == FRAMES - 1:
                break
            if _key_pressed():
                out.write(_emit(compose(FRAMES - 1, cols), colors))
                out.flush()
                break
            time.sleep(FRAME_DELAY)
    finally:
        out.write(SHOW_CURSOR + RESET + "\n\n")
        out.flush()


if __name__ == "__main__":
    play()
