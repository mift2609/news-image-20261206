#!/usr/bin/env python3
"""news-image-20261206 -- one image summing up the world's news of
Sunday 6 December 2026.

A newspaper front page, "THE WORLD IN ONE DAY", drawn entirely by this
program: six panels, one per verified story of the day (lead: the Fort
Hood execution; then Reko Diq, the China tunnel fire, Mike Waltz, the
F-16 off Hormuz, and Ukraine).

Stdlib only (struct, zlib, os). No Pillow, no external fonts, no network.
Deterministic: two runs write byte-identical PNG files. The image is
written to /output/entry.png (created if missing) and also to entry.png
next to this script for inspection.

Layout: 1024 x 1024, newsprint palette (off-white paper, black ink,
one red accent, muted blue/grey).
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ---------------------------------------------------------
PAPER = (245, 240, 230)
INK = (22, 22, 22)
RED = (163, 30, 30)
BLUE = (46, 74, 107)
GREY = (122, 118, 110)
LGREY = (208, 203, 192)
SKY = (210, 226, 235)
SKY2 = (178, 205, 222)
SAND = (224, 198, 152)
SAND2 = (198, 168, 118)
SEA = (64, 110, 138)
SEA2 = (38, 82, 110)
GREEN = (96, 120, 84)
WHITE = (250, 250, 248)
SMOKE = (150, 148, 142)
ORANGE = (214, 110, 40)
GOLD = (196, 158, 74)


# ---- PNG encoder (stdlib only, deterministic) ------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, width, height, rgb):
    """rgb: bytes of width*height*3 RGB pixels, row-major."""
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: none
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---- canvas ----------------------------------------------------------
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.clip = None
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set_clip(self, x, y, w, h):
        self.clip = (x, y, w, h)

    def clear_clip(self):
        self.clip = None

    def set(self, x, y, c):
        if self.clip:
            cx, cy, cw, ch = self.clip
            if not (cx <= x < cx + cw and cy <= y < cy + ch):
                return
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        if self.clip:
            cx, cy, cw, ch = self.clip
            x0, y0 = max(x0, cx), max(y0, cy)
            x1, y1 = min(x1, cx + cw), min(y1, cy + ch)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def rect(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, yy, 2 * dx + 1, c)

    def circle(self, cx, cy, r, c, t=1):
        for a in range(360):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            self.fill_rect(x - t // 2, y - t // 2, t, t, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                     (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                self.hline(int(min(xs)), yy, int(max(xs)) - int(min(xs)) + 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            dy = (yy - cy) / ry
            dx = int(rx * (1 - dy * dy) ** 0.5)
            self.hline(cx - dx, yy, 2 * dx + 1, c)


# ---- 5x7 bitmap font (rows as 5-bit ints, bit 4 = leftmost pixel) ----
def _g(*rows):
    return rows


FONT = {
    "A": _g(0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "B": _g(0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    "C": _g(0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "D": _g(0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    "E": _g(0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "F": _g(0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    "G": _g(0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    "H": _g(0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "I": _g(0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "J": _g(0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    "K": _g(0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    "L": _g(0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "M": _g(0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    "N": _g(0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "O": _g(0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "P": _g(0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    "Q": _g(0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    "R": _g(0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "S": _g(0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "T": _g(0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "U": _g(0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "V": _g(0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    "W": _g(0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001),
    "X": _g(0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    "Y": _g(0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    "Z": _g(0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    "0": _g(0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": _g(0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": _g(0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    "3": _g(0b11110, 0b00001, 0b00001, 0b01110, 0b00001, 0b00001, 0b11110),
    "4": _g(0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": _g(0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    "6": _g(0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": _g(0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": _g(0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": _g(0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    " ": _g(0, 0, 0, 0, 0, 0, 0),
    ".": _g(0, 0, 0, 0, 0, 0b01100, 0b01100),
    ",": _g(0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    ":": _g(0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    ";": _g(0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000),
    "-": _g(0, 0, 0, 0b01110, 0, 0, 0),
    "!": _g(0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    "?": _g(0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100),
    "'": _g(0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
    "(": _g(0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ")": _g(0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    "/": _g(0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    "&": _g(0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
    "+": _g(0, 0b00100, 0b00100, 0b11111, 0b00100, 0b00100, 0),
    "%": _g(0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    "=": _g(0, 0, 0b11111, 0, 0b11111, 0, 0),
    "*": _g(0, 0b10101, 0b01110, 0b11111, 0b01110, 0b10101, 0),
    "\u00b7": _g(0, 0, 0b01100, 0b01100, 0, 0, 0),
    "\u2014": _g(0, 0, 0, 0b11111, 0, 0, 0),
    "\u2019": _g(0b00100, 0b00100, 0b01000, 0, 0, 0, 0),
}

BLANK = (0, 0, 0, 0, 0, 0, 0)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    """Draw uppercase text; unknown chars render as blank."""
    s = s.upper()
    for ch in s:
        glyph = FONT.get(ch, BLANK)
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if (row >> (4 - c)) & 1:
                    cv.fill_rect(x + c * scale, y + r * scale, scale, scale, color)
        x += 6 * scale


def wrap_text(s, max_w, scale):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in s.upper().split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_w, lh=None):
    lh = lh or (7 * scale + 4)
    for line in wrap_text(s, max_w, scale):
        draw_text(cv, x, y, line, scale, color)
        y += lh
    return y


# ---- scenes ----------------------------------------------------------
# Each scene draws inside the box (x, y, w, h). All symbolic and
# respectful: flags, gates, skylines, sea and sky -- no gore, no people
# in distress.

def scene_flag(cv, x, y, w, h):
    """US flag on a pole beside a base gate -- Fort Hood."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.disc(x + int(w * 0.82), y + int(h * 0.20), max(6, h // 6), GOLD)
    # clouds
    cv.ellipse(x + int(w * 0.20), y + int(h * 0.16), 26, 9, WHITE)
    cv.ellipse(x + int(w * 0.34), y + int(h * 0.12), 20, 7, WHITE)
    # ground
    cv.fill_rect(x, y + int(h * 0.72), w, h - int(h * 0.72), GREEN)
    cv.fill_rect(x, y + int(h * 0.72), w, 3, INK)
    # flag pole
    px = x + int(w * 0.30)
    cv.fill_rect(px, y + int(h * 0.10), 4, int(h * 0.66), INK)
    cv.disc(px + 2, y + int(h * 0.10), 4, GOLD)
    # flag: 13 stripes, blue canton
    fx, fy = px + 4, y + int(h * 0.12)
    fw, fh = int(w * 0.44), int(h * 0.30)
    stripe = max(2, fh // 13)
    for i in range(13):
        c = RED if i % 2 == 0 else WHITE
        cv.fill_rect(fx, fy + i * stripe, fw, stripe, c)
    cw, ch = fw // 2, stripe * 7
    cv.fill_rect(fx, fy, cw, ch, BLUE)
    for r in range(3):
        for cc in range(4):
            cv.disc(fx + 6 + cc * (cw // 4), fy + 5 + r * (ch // 3), 1, WHITE)
    cv.rect(fx, fy, fw, stripe * 13, INK, 1)
    # base gate: two pillars, arch, sign
    gx, gy = x + int(w * 0.58), y + int(h * 0.42)
    gw, gh = int(w * 0.36), int(h * 0.34)
    cv.fill_rect(gx, gy, 8, gh, INK)
    cv.fill_rect(gx + gw - 8, gy, 8, gh, INK)
    cv.fill_rect(gx, gy, gw, 8, INK)
    cv.fill_rect(gx + 8, gy + 8, gw - 16, gh - 8, SAND)
    draw_text(cv, gx + 12, gy + gh // 2 - 4, "FORT HOOD", 1, INK)
    # road
    cv.fill_rect(x, y + int(h * 0.86), w, int(h * 0.14), GREY)
    cv.hline(x + 10, y + int(h * 0.92), w - 20, WHITE, 2)


def scene_mine(cv, x, y, w, h):
    """Desert mine headframe under mountains -- Reko Diq, Pakistan."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.disc(x + int(w * 0.84), y + int(h * 0.18), max(6, h // 7), GOLD)
    # mountains
    cv.triangle(x, y + int(h * 0.55), x + int(w * 0.30), y + int(h * 0.18),
                x + int(w * 0.62), y + int(h * 0.55), SAND2)
    cv.triangle(x + int(w * 0.45), y + int(h * 0.55), x + int(w * 0.72),
                y + int(h * 0.24), x + w, y + int(h * 0.55), BLUE)
    cv.fill_rect(x, y + int(h * 0.55), w, int(h * 0.17), SAND)
    # mine headframe tower
    tx, ty = x + int(w * 0.38), y + int(h * 0.22)
    tw, th = int(w * 0.22), int(h * 0.50)
    cv.line(tx, ty + th, tx + tw // 2, ty, INK, 3)
    cv.line(tx + tw, ty + th, tx + tw // 2, ty, INK, 3)
    cv.line(tx + 4, ty + th // 2, tx + tw - 4, ty + th // 2, INK, 2)
    cv.line(tx, ty + th, tx + tw, ty + th, INK, 3)
    cv.disc(tx + tw // 2, ty, max(4, tw // 6), INK)
    cv.fill_rect(tx + tw // 2 - 2, ty - 8, 4, 8, INK)
    # pit / terraces
    for i in range(3):
        cv.fill_rect(x + int(w * 0.08) + i * 8, y + int(h * 0.74) + i * 8,
                     w - int(w * 0.16) - i * 16, 6, SAND2)
    cv.fill_rect(x, y + int(h * 0.72), w, 3, INK)


def scene_tunnel(cv, x, y, w, h):
    """Expressway tunnel portal with smoke -- China tunnel fire."""
    cv.fill_rect(x, y, w, h, SKY2)
    # hills
    cv.ellipse(x + int(w * 0.15), y + int(h * 0.55), int(w * 0.30), int(h * 0.30), GREEN)
    cv.ellipse(x + int(w * 0.85), y + int(h * 0.55), int(w * 0.30), int(h * 0.30), GREEN)
    # tunnel portal: concrete face + dark arch
    px, py = x + int(w * 0.18), y + int(h * 0.18)
    pw, ph = int(w * 0.64), int(h * 0.62)
    cv.fill_rect(px, py, pw, ph, LGREY)
    cv.rect(px, py, pw, ph, INK, 2)
    # dark opening: rectangle with an arched top
    ox, ow = px + 16, pw - 32
    ax = px + pw // 2
    cv.ellipse(ax, py + 26, ow // 2, 16, INK)
    cv.fill_rect(ox, py + 26, ow, ph - 26, INK)
    # fire glow inside the arch
    cv.ellipse(ax, py + ph - 10, 14, 8, ORANGE)
    cv.ellipse(ax, py + ph - 8, 8, 5, GOLD)
    # smoke rising from the portal
    for i, (sx, sy, sr) in enumerate(((0.30, 0.30, 9), (0.38, 0.18, 12),
                                      (0.48, 0.10, 14), (0.58, 0.05, 12))):
        cv.disc(x + int(w * sx), y + int(h * sy), sr, SMOKE)
    # road
    cv.fill_rect(x, y + int(h * 0.80), w, int(h * 0.20), GREY)
    cv.hline(x + 8, y + int(h * 0.89), w - 16, WHITE, 2)
    # warning triangle sign
    sx, sy = x + int(w * 0.06), y + int(h * 0.62)
    cv.triangle(sx, sy + 18, sx + 9, sy, sx + 18, sy + 18, ORANGE)
    cv.fill_rect(sx + 8, sy + 6, 2, 7, INK)
    cv.fill_rect(sx + 8, sy + 14, 2, 2, INK)


def scene_whitehouse(cv, x, y, w, h):
    """White House with columns and a podium -- press secretary."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.disc(x + int(w * 0.85), y + int(h * 0.18), max(6, h // 7), GOLD)
    cv.ellipse(x + int(w * 0.18), y + int(h * 0.14), 24, 8, WHITE)
    cv.fill_rect(x, y + int(h * 0.78), w, h - int(h * 0.78), GREEN)
    # main block
    bx, by = x + int(w * 0.16), y + int(h * 0.30)
    bw, bh = int(w * 0.68), int(h * 0.48)
    cv.fill_rect(bx, by, bw, bh, WHITE)
    cv.rect(bx, by, bw, bh, INK, 2)
    # pediment + dome
    cv.triangle(bx + bw // 2 - 30, by, bx + bw // 2, by - 18,
                bx + bw // 2 + 30, by, WHITE)
    cv.line(bx + bw // 2 - 30, by, bx + bw // 2 + 30, by, INK, 2)
    cv.ellipse(bx + bw // 2, by - 16, 12, 8, WHITE)
    # columns
    for i in range(5):
        cx = bx + 12 + i * ((bw - 24) // 4)
        cv.fill_rect(cx, by + 8, 6, bh - 8, LGREY)
        cv.vline(cx - 1, by + 8, bh - 8, INK, 1)
    # door
    cv.fill_rect(bx + bw // 2 - 10, by + bh - 22, 20, 22, INK)
    # podium with microphones, foreground
    px, py = x + int(w * 0.42), y + int(h * 0.72)
    cv.fill_rect(px, py, 34, 22, BLUE)
    cv.rect(px, py, 34, 22, INK, 1)
    cv.disc(px + 17, py + 11, 7, WHITE)
    cv.line(px + 12, py, px + 8, py - 12, INK, 2)
    cv.line(px + 22, py, px + 26, py - 12, INK, 2)
    cv.disc(px + 8, py - 13, 3, INK)
    cv.disc(px + 26, py - 13, 3, INK)
    # small flag beside podium
    fx = x + int(w * 0.72)
    cv.fill_rect(fx, y + int(h * 0.42), 3, int(h * 0.40), INK)
    for i in range(7):
        cv.fill_rect(fx + 3, y + int(h * 0.42) + i * 3, 22, 3,
                     RED if i % 2 == 0 else WHITE)


def scene_hormuz(cv, x, y, w, h):
    """Jet over the sea, rescue boat below -- Strait of Hormuz."""
    cv.fill_rect(x, y, w, h, SKY)
    cv.disc(x + int(w * 0.80), y + int(h * 0.20), max(6, h // 7), GOLD)
    cv.ellipse(x + int(w * 0.22), y + int(h * 0.16), 26, 8, WHITE)
    # sea
    cv.fill_rect(x, y + int(h * 0.55), w, h - int(h * 0.55), SEA)
    cv.fill_rect(x, y + int(h * 0.55), w, 3, SEA2)
    for i in range(4):
        wy = y + int(h * (0.62 + i * 0.09))
        cv.hline(x + 8 + i * 14, wy, w - 30 - i * 10, WHITE, 2)
    # jet silhouette
    jx, jy = x + int(w * 0.30), y + int(h * 0.34)
    cv.ellipse(jx, jy, 34, 7, INK)                    # fuselage
    cv.triangle(jx + 22, jy - 2, jx + 44, jy - 2, jx + 26, jy + 6, INK)  # nose
    cv.triangle(jx - 6, jy - 2, jx + 6, jy - 2, jx - 2, jy - 16, INK)    # wing up
    cv.triangle(jx - 10, jy + 2, jx + 2, jy + 2, jx - 4, jy + 12, INK)   # tail
    cv.triangle(jx - 34, jy - 2, jx - 20, jy - 2, jx - 30, jy + 4, INK)  # tail fin
    # contrail
    cv.hline(x + 6, jy - 1, int(w * 0.22), WHITE, 2)
    # rescue boat
    bx, by = x + int(w * 0.58), y + int(h * 0.74)
    cv.triangle(bx, by, bx + 64, by, bx + 52, by + 14, ORANGE)
    cv.fill_rect(bx + 10, by - 12, 26, 12, WHITE)
    cv.rect(bx + 10, by - 12, 26, 12, INK, 1)
    cv.fill_rect(bx + 36, by - 20, 3, 20, INK)
    cv.fill_rect(bx + 39, by - 20, 16, 10, RED)
    # life ring
    cv.circle(bx + 76, by + 4, 7, WHITE, 2)
    cv.circle(bx + 76, by + 4, 3, RED, 1)


def scene_kyiv(cv, x, y, w, h):
    """Kyiv skyline with domes, missile trails in the sky -- Ukraine."""
    cv.fill_rect(x, y, w, h, (44, 52, 70))  # dusk sky
    # stars
    for sx, sy in ((0.12, 0.12), (0.30, 0.08), (0.55, 0.14), (0.78, 0.07),
                   (0.90, 0.18), (0.45, 0.05), (0.66, 0.20)):
        cv.disc(x + int(w * sx), y + int(h * sy), 1, WHITE)
    # missile trails (arcs)
    cv.line(x + int(w * 0.10), y + int(h * 0.28), x + int(w * 0.30),
            y + int(h * 0.10), ORANGE, 2)
    cv.line(x + int(w * 0.42), y + int(h * 0.30), x + int(w * 0.62),
            y + int(h * 0.12), GOLD, 2)
    cv.disc(x + int(w * 0.30), y + int(h * 0.10), 3, ORANGE)
    cv.disc(x + int(w * 0.62), y + int(h * 0.12), 3, GOLD)
    # skyline
    base = y + int(h * 0.78)
    cv.fill_rect(x, base, w, h - int(h * 0.78), (24, 26, 34))
    buildings = ((0.02, 0.42, 0.12), (0.16, 0.30, 0.14), (0.32, 0.48, 0.12),
                 (0.46, 0.34, 0.14), (0.62, 0.44, 0.12), (0.76, 0.30, 0.13),
                 (0.90, 0.46, 0.10))
    for bx, bh, bw in buildings:
        cv.fill_rect(x + int(w * bx), base - int(h * bh), int(w * bw),
                     int(h * bh), (30, 34, 46))
    # golden-domed church
    cx = x + int(w * 0.50)
    cv.fill_rect(cx - 14, base - int(h * 0.52), 28, int(h * 0.52), WHITE)
    cv.disc(cx, base - int(h * 0.52), 10, GOLD)
    cv.fill_rect(cx - 1, base - int(h * 0.52) - 14, 2, 8, GOLD)
    # lit windows
    for wx, wy in ((0.05, 0.60), (0.20, 0.55), (0.35, 0.62), (0.66, 0.58),
                   (0.80, 0.55), (0.93, 0.60)):
        cv.fill_rect(x + int(w * wx), y + int(h * wy), 4, 5, GOLD)
    # smoke column
    for i, (sx, sy, sr) in enumerate(((0.86, 0.44, 8), (0.88, 0.36, 11),
                                      (0.85, 0.28, 13))):
        cv.disc(x + int(w * sx), y + int(h * sy), sr, SMOKE)


# ---- layout ----------------------------------------------------------
def panel(cv, x, y, w, h, kicker, headline, scene_fn, caption, scene_h):
    cv.rect(x, y, w, h, INK, 2)
    draw_text(cv, x + 12, y + 10, kicker, 2, RED)
    hy = y + 32
    for line in wrap_text(headline, w - 24, 3)[:2]:
        draw_text(cv, x + 12, hy, line, 3, INK)
        hy += 25
    sy = y + 88
    cv.rect(x + 12, sy, w - 24, scene_h, INK, 1)
    cv.set_clip(x + 13, sy + 1, w - 26, scene_h - 2)
    scene_fn(cv, x + 13, sy + 1, w - 26, scene_h - 2)
    cv.clear_clip()
    cy = sy + scene_h + 8
    draw_para(cv, x + 12, cy, caption, 2, INK, w - 24, 18)


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead ----
    title = "THE WORLD IN ONE DAY"
    draw_text(cv, (W - text_w(title, 6)) // 2, 28, title, 6, INK)
    cv.hline(24, 78, 976, INK, 3)
    cv.hline(24, 84, 976, INK, 1)
    draw_text(cv, 24, 92, "SUNDAY 6 DECEMBER 2026", 2, INK)
    right = "SIX STORIES \u00b7 ONE PAGE"
    draw_text(cv, 1000 - text_w(right, 2), 92, right, 2, RED)
    cv.hline(24, 112, 976, INK, 2)

    # ---- lead panel: Fort Hood ----
    lx, ly, lw, lh = 24, 124, 976, 344
    cv.rect(lx, ly, lw, lh, INK, 2)
    draw_text(cv, lx + 20, ly + 16, "JUSTICE AT FORT HOOD", 4, INK)
    cv.hline(lx + 20, ly + 52, lw - 40, RED, 2)
    draw_para(cv, lx + 20, ly + 60,
              "NIDAL HASAN EXECUTED BY FIRING SQUAD AFTER THE SUPREME "
              "COURT DENIED A FINAL HALT",
              2, INK, lw - 40, 18)
    cv.rect(lx + 20, ly + 108, 540, 220, INK, 1)
    cv.set_clip(lx + 21, ly + 109, 538, 218)
    scene_flag(cv, lx + 21, ly + 109, 538, 218)
    cv.clear_clip()
    bx = lx + 584
    draw_text(cv, bx, ly + 108, "THE LEAD STORY", 2, RED)
    draw_para(cv, bx, ly + 132,
              "FORMER US ARMY MAJOR NIDAL HASAN, WHO FATALLY SHOT 13 "
              "PEOPLE AT FORT HOOD IN 2009, WAS EXECUTED BY FIRING SQUAD "
              "ON SATURDAY AT FORT HOOD, TEXAS.",
              2, INK, 372, 18)
    draw_para(cv, bx, ly + 258,
              "THE SUPREME COURT DENIED A FINAL HALT.",
              2, INK, 372, 18)

    # ---- row A: three panels ----
    panel(cv, 24, 482, 317, 266, "PAKISTAN",
          "ATTACK AT REKO DIQ MINE", scene_mine,
          "EIGHT HOSTAGES KILLED, INCLUDING AUSTRALIAN AND SOUTH "
          "AFRICAN NATIONALS; ALL GUNMEN KILLED.", 96)
    panel(cv, 353, 482, 317, 266, "CHINA",
          "TUNNEL FIRE KILLS 26", scene_tunnel,
          "A TRUCK CAUGHT FIRE IN A TUNNEL ON THE SHENYANG-HAIKOU "
          "EXPRESSWAY.", 96)
    panel(cv, 682, 482, 317, 266, "WHITE HOUSE",
          "WALTZ NAMED PRESS SECRETARY", scene_whitehouse,
          "TRUMP NAMES UN AMBASSADOR MIKE WALTZ AS PRESS SECRETARY, "
          "EFFECTIVE 1 JANUARY.", 96)

    # ---- row B: two panels ----
    panel(cv, 24, 760, 482, 230, "STRAIT OF HORMUZ",
          "F-16 DOWN NEAR HORMUZ", scene_hormuz,
          "A US F-16 WENT DOWN NEAR THE STRAIT; THE PILOT WAS RESCUED "
          "BY A US DRONE BOAT OFF OMAN.", 80)
    panel(cv, 518, 760, 482, 230, "UKRAINE",
          "KYIV UNDER FIRE", scene_kyiv,
          "MI6 SAYS OVER 600,000 RUSSIAN TROOPS KILLED; RUSSIAN STRIKES "
          "KILL 25 AND DAMAGE THE GERMAN EMBASSY IN KYIV.", 80)

    # ---- footer ----
    foot = ("SOURCES: SIMPLELIFE, ARGUS, BAH JOM, THE AIR MEDIA, "
            "JABULANI RADIO, WH NEWS, THE TRUE STORY")
    draw_text(cv, (W - text_w(foot, 1)) // 2, 998, foot, 1, GREY)
    return cv


def main():
    cv = build()
    outdir = "/output"
    os.makedirs(outdir, exist_ok=True)
    size = write_png(os.path.join(outdir, "entry.png"), W, H, bytes(cv.px))
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "entry.png")
    write_png(local, W, H, bytes(cv.px))
    print(f"wrote /output/entry.png ({W}x{H}, {size} bytes)")


if __name__ == "__main__":
    main()
