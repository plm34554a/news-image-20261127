#!/usr/bin/env python3
"""news-image-20261127 -- front page of Friday 27 November 2026.

Pure-stdlib Python 3.13 program. Draws a 1024x1024 PNG newspaper front
page ("THE WORLD TODAY") summing up 27 November 2026 world news and
writes it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).

No third-party imports, no network access, no wall-clock time, no
randomness: running it twice produces byte-identical output. Text is
drawn with a small 5x7 bitmap font defined below as data in this file.
PNG encoding is done with zlib + struct only.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 34, 34)
RULE = (180, 175, 160)
SKY_TOP = (168, 205, 235)
SKY_MID = (150, 195, 230)
SKY_LOW = (135, 185, 225)
SUN = (240, 200, 60)
CLOUD = (250, 250, 246)
SLATE = (52, 64, 84)
SEA = (28, 78, 128)
WAVE = (220, 235, 245)
WINDOW = (247, 243, 232)

# ---------------------------------------------------------------------------
# 5x7 bitmap font, authored here as data. Each glyph is 7 rows of 5 cells,
# '#' = ink, '.' = blank. Covers A-Z, 0-9 and common punctuation.
# All drawn text is upper-cased first, so no lowercase glyphs are needed.
# ---------------------------------------------------------------------------
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "*": (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
}

BLANK = (".....", ".....", ".....", ".....", ".....", ".....", ".....")


class Canvas:
    """An RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i] = colour[0]
            self.pixels[i + 1] = colour[1]
            self.pixels[i + 2] = colour[2]

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            base = (yy * self.width + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.pixels[i] = colour[0]
                self.pixels[i + 1] = colour[1]
                self.pixels[i + 2] = colour[2]

    def rect_outline(self, x, y, w, h, colour, thickness=1):
        self.fill_rect(x, y, w, thickness, colour)
        self.fill_rect(x, y + h - thickness, w, thickness, colour)
        self.fill_rect(x, y, thickness, h, colour)
        self.fill_rect(x + w - thickness, y, thickness, h, colour)

    def fill_circle(self, cx, cy, r, colour):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set_pixel(xx, yy, colour)

    def text_width(self, text, scale):
        return len(text) * 6 * scale

    def draw_text(self, text, x, y, scale, colour):
        """Draw upper-cased text; unknown glyphs render blank."""
        cx = x
        for ch in text.upper():
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            scale, scale, colour,
                        )
            cx += 6 * scale
        return cx

    def draw_text_centred(self, text, y, scale, colour):
        w = self.text_width(text.upper(), scale)
        self.draw_text(text, (self.width - w) // 2, y, scale, colour)

    def wrap_text(self, text, scale, max_width):
        """Greedy word wrap; returns a list of lines (already upper-cased)."""
        words = text.upper().split(" ")
        lines = []
        current = ""
        for word in words:
            trial = word if not current else current + " " + word
            if self.text_width(trial, scale) <= max_width or not current:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    def draw_wrapped(self, text, x, y, scale, max_width, line_height,
                     colour, max_lines=None):
        lines = self.wrap_text(text, scale, max_width)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, line in enumerate(lines):
            self.draw_text(line, x, y + i * line_height, scale, colour)
        return len(lines)


# ---------------------------------------------------------------------------
# Front-page content: Friday 27 November 2026.
# Every fact below is as supplied for this entry; nothing is invented.
# ---------------------------------------------------------------------------
MASTHEAD = "THE WORLD TODAY"
DATE_LINE = "Friday 27 November 2026"

LEAD_HEADLINE = (
    "Iranian drone strike kills two Italians in Kuwait; "
    "Iran denies responsibility"
)

# (headline, deck) pairs for the ten other stories, in reading order.
STORIES = [
    (
        "Israel kills 10 in Gaza as Hamas weighs response",
        "16 schoolchildren killed this month.",
    ),
    (
        "Macy's 100th Thanksgiving Day Parade postponed",
        "A huge storm batters the US; 500,000+ homes and "
        "businesses without power.",
    ),
    (
        "Trump unveils new tariffs",
        "Calls pre-election GDP figures \"fake\"; demands a "
        "Commerce probe as growth is revised to 4.3%.",
    ),
    (
        "World Chess Championship: Gukesh vs Sindarov draw a marathon Game 3",
        "Game 3 ends in a draw.",
    ),
    (
        "UK net migration falls to its lowest since 1997",
        "Net migration at its lowest since 1997.",
    ),
    (
        "Gerard Depardieu to stand trial",
        "Trial over the alleged rape of an actress in 2018.",
    ),
    (
        "Bangkok oil refinery fire",
        "Saudi Arabia intercepts two Houthi missiles aimed at Riyadh.",
    ),
    (
        "Jannik Sinner out of the Australian Open 2027",
        "A knee injury rules him out.",
    ),
    (
        "Spain's former central bank head to lead European Central Bank",
        "Chosen as the next ECB president.",
    ),
    (
        "Diesel tanker capsizes near Ibiza, killing one",
        "One person killed in the capsize.",
    ),
]

FOOTER = "THE WORLD TODAY - FRIDAY 27 NOVEMBER 2026"


def draw_illustration(canvas, x, y, w, h):
    """Simple drawn illustration for the lead story: a coastline
    skyline under a bright sky, with a small drone above the sea."""
    canvas.rect_outline(x, y, w, h, INK, 2)
    ix, iy = x + 2, y + 2
    iw, ih = w - 4, h - 4
    horizon = iy + 118  # sky above, sea below

    # Sky in three horizontal bands.
    canvas.fill_rect(ix, iy, iw, 40, SKY_TOP)
    canvas.fill_rect(ix, iy + 40, iw, 40, SKY_MID)
    canvas.fill_rect(ix, iy + 80, iw, horizon - (iy + 80), SKY_LOW)

    # Sun, top right.
    canvas.fill_circle(ix + iw - 80, iy + 34, 24, SUN)
    canvas.fill_circle(ix + iw - 80, iy + 34, 17, (245, 214, 90))

    # Clouds: clusters of white circles.
    for cx, cy, r in ((ix + 120, iy + 30, 16), (ix + 145, iy + 26, 20),
                      (ix + 172, iy + 32, 14), (ix + 430, iy + 22, 13),
                      (ix + 452, iy + 18, 17), (ix + 476, iy + 24, 12)):
        canvas.fill_circle(cx, cy, r, CLOUD)

    # Small drone silhouette in clear sky, right of centre.
    dx, dy = ix + 640, iy + 52
    canvas.fill_rect(dx - 18, dy - 4, 36, 9, INK)      # body
    canvas.fill_rect(dx - 44, dy - 9, 30, 3, INK)      # left rotor bar
    canvas.fill_rect(dx + 14, dy - 9, 30, 3, INK)      # right rotor bar
    canvas.fill_rect(dx - 12, dy + 5, 5, 10, INK)      # left leg
    canvas.fill_rect(dx + 7, dy + 5, 5, 10, INK)       # right leg
    canvas.fill_rect(dx + 18, dy - 2, 12, 4, INK)      # tail fin

    # Skyline: dark buildings of fixed heights along the horizon.
    buildings = [
        (0, 52, 46), (56, 68, 34), (94, 44, 58), (156, 78, 40),
        (200, 58, 30), (234, 88, 44), (282, 50, 36), (322, 70, 52),
        (378, 42, 30), (412, 84, 46), (462, 60, 34), (500, 92, 40),
        (544, 48, 38), (586, 74, 30), (620, 56, 44), (668, 86, 36),
        (708, 52, 30), (742, 66, 42), (788, 44, 34), (826, 78, 40),
        (870, 54, 32), (906, 62, 42),
    ]
    for bx, bh, bw in buildings:
        top = horizon - bh
        canvas.fill_rect(ix + bx, top, bw, bh, SLATE)
        # Two small lit windows per building, fixed positions.
        canvas.fill_rect(ix + bx + 7, top + 10, 6, 8, WINDOW)
        canvas.fill_rect(ix + bx + bw - 13, top + 24, 6, 8, WINDOW)

    # Sea with white wave strokes.
    canvas.fill_rect(ix, horizon, iw, iy + ih - horizon, SEA)
    for wy in (horizon + 14, horizon + 32, horizon + 50):
        wx = ix + 18
        while wx < ix + iw - 40:
            canvas.fill_rect(wx, wy, 26, 3, WAVE)
            wx += 52
        wx = ix + 44
        while wx < ix + iw - 40:
            canvas.fill_rect(wx, wy + 8, 18, 2, WAVE)
            wx += 60


def draw_front_page(canvas):
    # Page frame.
    canvas.rect_outline(12, 12, WIDTH - 24, HEIGHT - 24, INK, 3)

    # Masthead and date line.
    canvas.draw_text_centred(MASTHEAD, 30, 6, INK)
    canvas.draw_text_centred(DATE_LINE, 84, 3, INK)
    canvas.fill_rect(36, 114, WIDTH - 72, 4, INK)
    canvas.fill_rect(36, 122, WIDTH - 72, 2, INK)

    # Lead story.
    canvas.draw_text("TOP STORY", 36, 134, 2, RED)
    canvas.draw_wrapped(LEAD_HEADLINE, 36, 156, 4, WIDTH - 72, 34, INK,
                        max_lines=2)

    # Lead illustration.
    draw_illustration(canvas, 36, 234, WIDTH - 72, 200)
    canvas.fill_rect(36, 446, WIDTH - 72, 2, INK)

    # Story grid: 2 columns x 5 rows.
    grid_x, grid_y = 36, 460
    col_w, gutter_x = 464, 24
    row_h, gap_y = 98, 6
    for i, (headline, deck) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = grid_x + col * (col_w + gutter_x)
        y = grid_y + row * (row_h + gap_y)
        head_lines = canvas.draw_wrapped(headline, x, y, 3, col_w, 24,
                                         INK, max_lines=3)
        # Short headlines leave room for a longer deck; never truncate a
        # deck below what fits in the cell (the Trump deck's "4.3%"
        # was cut off when decks were capped at two lines).
        deck_lines = 4 - head_lines if head_lines < 3 else 1
        canvas.draw_wrapped(deck, x, y + head_lines * 24 + 5, 2, col_w,
                            16, INK, max_lines=deck_lines)

    # Column divider and row rules.
    canvas.fill_rect(grid_x + col_w + gutter_x // 2, grid_y, 1,
                     5 * row_h + 4 * gap_y, RULE)
    for row in range(1, 5):
        ry = grid_y + row * (row_h + gap_y) - 4
        canvas.fill_rect(grid_x, ry, 2 * col_w + gutter_x, 1, RULE)

    # Footer.
    canvas.fill_rect(36, 984, WIDTH - 72, 2, INK)
    canvas.draw_text_centred(FOOTER, 992, 2, INK)


def png_bytes(canvas):
    """Encode the RGB buffer as a PNG (filter 0 scanlines, zlib)."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        start = y * stride
        raw += canvas.pixels[start:start + stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    canvas = Canvas(WIDTH, HEIGHT, PAPER)
    draw_front_page(canvas)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(canvas))
    print("wrote " + path)


if __name__ == "__main__":
    main()
