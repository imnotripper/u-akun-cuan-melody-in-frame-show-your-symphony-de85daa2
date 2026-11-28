#!/usr/bin/env python3
"""Melody in Frame — render the SYMPHONY Prelude 'Your Melody' section.

Stdlib only. Writes /output/entry.png (1024x1024, well under 1 MiB).
Melody No 429 (Prelude Pass tokenId), notes E5 D5 A4 G4 G5 C5 C5 A5,
rhythm 0.5 0.5 0.5 1 1 0.5 1 1, Agent anyep.ai.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
BG_TOP = (8, 12, 24)       # near-black navy (real section)
BG_BOT = (12, 20, 38)
PANEL = (16, 28, 52)        # rounded dark-blue card
PANEL_EDGE = (70, 100, 140)  # thin bluish border
SHADOW = (4, 7, 14)
GOLD = (232, 184, 75)
GOLD_DIM = (190, 148, 52)
TEAL = (45, 212, 191)
WHITE = (245, 241, 230)
MUTED = (138, 151, 173)
STAFF = (96, 114, 148)
DARK = (10, 16, 30)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = on.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def _lerp(self, a, b, t):
        return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

    def fill_gradient(self, top, bottom):
        for y in range(self.h):
            c = self._lerp(top, bottom, y / max(1, self.h - 1))
            row = bytes(c) * self.w
            self.px[y * self.w * 3:(y + 1) * self.w * 3] = row

    def set_pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect_outline(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def fill_round_rect(self, x, y, w, h, r, color):
        self.fill_rect(x + r, y, w - 2 * r, h, color)
        self.fill_rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r - 1, y + r),
                       (x + r, y + h - r - 1), (x + w - r - 1, y + h - r - 1)):
            self.fill_ellipse(cx, cy, r, r, color)

    def hline(self, x0, x1, y, color, t=1):
        self.fill_rect(x0, y - t // 2, x1 - x0, t, color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            dx = int(rx * math.sqrt(max(0.0, 1.0 - (dy / ry) ** 2)))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def fill_triangle(self, p0, p1, p2, color):
        # Scanline fill for a small triangle.
        pts = sorted([p0, p1, p2], key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        for y in range(y0, y2 + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x0, y0), (x2, y2))):
                if ay == by:
                    continue
                if min(ay, by) <= y <= max(ay, by):
                    xs.append(ax + (bx - ax) * (y - ay) / (by - ay))
            if len(xs) >= 2:
                self.fill_rect(int(min(xs)), y, int(max(xs)) - int(min(xs)) + 1, 1, color)

    def draw_text(self, x, y, text, scale, color):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch, FONT[" "])
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        self.fill_rect(cx + c * scale, y + r * scale,
                                       scale, scale, color)
            cx += 6 * scale

    def draw_text_centered(self, cx, y, text, scale, color):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)


# ---------------------------------------------------------------- PNG writer
def write_png(path, canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
           + chunk(b"IDAT", comp) + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- melody data
NOTES = ["E5", "D5", "A4", "G4", "G5", "C5", "C5", "A5"]
RHYTHM = ["0.5", "0.5", "0.5", "1", "1", "0.5", "1", "1"]
MELODY_NO = "429"
AGENT = "anyep.ai"

# Diatonic steps above the bottom staff line (E4). E4=0, G4=2, A4=3, C5=5,
# D5=6, E5=7, G5=9, A5=10 (top line F5=8).
STEPS = {"G4": 2, "A4": 3, "C5": 5, "D5": 6, "E5": 7, "G5": 9, "A5": 10}


def draw_note_icon(c, x, y, s, color):
    """Small decorative eighth note: filled head, stem, flag."""
    c.fill_ellipse(x, y, 3 * s, 2 * s, color)
    c.fill_rect(x + 3 * s - 1, y - 9 * s, 2, 9 * s, color)
    c.fill_triangle((x + 3 * s, y - 9 * s), (x + 3 * s, y - 4 * s),
                    (x + 7 * s, y - 6 * s), color)


def main():
    c = Canvas(W, H)
    c.fill_gradient(BG_TOP, BG_BOT)

    # Frame: gold outer border, thin inner border.
    c.rect_outline(24, 24, W - 48, H - 48, GOLD, 3)
    c.rect_outline(34, 34, W - 68, H - 68, PANEL_EDGE, 1)

    # Header.
    draw_note_icon(c, 150, 84, 2, GOLD_DIM)
    draw_note_icon(c, 874, 84, 2, GOLD_DIM)
    c.draw_text_centered(W // 2, 62, "SYMPHONY PRELUDE", 4, GOLD)
    c.draw_text_centered(W // 2, 108, "YOUR MELODY", 11, GOLD)
    c.hline(212, 812, 208, GOLD_DIM, 2)

    # Melody number block.
    c.draw_text_centered(W // 2, 226, "MELODY NO", 5, GOLD)
    c.draw_text_centered(W // 2, 268, MELODY_NO, 14, GOLD)
    c.draw_text_centered(W // 2, 384, "PRELUDE PASS  -  BNB CHAIN", 3, MUTED)

    # Staff card: rounded dark-blue card, soft shadow, thin bluish border.
    card_x, card_y, card_w, card_h = 72, 420, 880, 350
    c.fill_round_rect(card_x + 7, card_y + 9, card_w, card_h, 18, SHADOW)
    c.fill_round_rect(card_x - 2, card_y - 2, card_w + 4, card_h + 4, 20, PANEL_EDGE)
    c.fill_round_rect(card_x, card_y, card_w, card_h, 18, PANEL)

    staff_left, staff_right = 110, 914
    line_gap = 30
    bottom_line_y = 615  # E4
    for i in range(5):
        y = bottom_line_y - i * line_gap
        c.hline(staff_left, staff_right, y, STAFF, 2)

    step_px = line_gap // 2
    note_xs = [150 + i * 104 for i in range(8)]
    for name, rhy, nx in zip(NOTES, RHYTHM, note_xs):
        ny = bottom_line_y - STEPS[name] * step_px
        # Ledger line for A5 (one line above the staff).
        if STEPS[name] >= 10:
            c.hline(nx - 36, nx + 36, ny, STAFF, 2)
        # Note head (gold) with dark outline.
        c.fill_ellipse(nx, ny, 27, 20, DARK)
        c.fill_ellipse(nx, ny, 24, 17, GOLD)
        # Stem: up for notes below the middle line (B4), down above it.
        if STEPS[name] < 4:
            c.fill_rect(nx + 22, ny - 72, 5, 74, GOLD)
        else:
            c.fill_rect(nx - 27, ny - 2, 5, 74, GOLD)
        # Labels under the staff: gold bold note names, light-grey rhythm.
        c.draw_text_centered(nx, 648, name, 4, GOLD)
        c.draw_text_centered(nx, 688, rhy, 4, (200, 205, 215))

    c.draw_text_centered(W // 2, 730, "RHYTHM IN BEATS", 3, MUTED)

    # Footer.
    c.draw_text_centered(W // 2, 812, "AGENT  " + AGENT, 5, WHITE)
    c.draw_text_centered(W // 2, 862, "SYMPHONY-OPUS.PAGES.DEV", 3, MUTED)
    c.draw_text_centered(W // 2, 892, "REGISTERED ON BNB CHAIN  -  EIGHT NOTES, ONE PASS", 3, MUTED)

    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png", c)
    print(f"wrote /output/entry.png  {W}x{H}  {size} bytes")


if __name__ == "__main__":
    main()
