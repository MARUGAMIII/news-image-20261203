#!/usr/bin/env python3
"""The World Today -- one-page front page for Thursday 3 December 2026.

Draws a 1024x1024 front page using only the Python standard library and
writes a deterministic PNG to $MAKEFUN_OUTPUT_DIR/entry.png (or /output).
No network, no font files, no wall-clock time: every letter comes from a
small 5x7 bitmap table defined in this file, and the PNG is encoded by
hand with zlib, so two runs produce byte-identical output.

Layout (top to bottom): navy dateline bar naming the day, masthead, lead
story on the Russian strikes on Ukraine with a drawn Kyiv skyline, a UTC
timeline of the day, a 2x3 grid of sourced stories from four continents,
an "also today" strip and a sources line.

Every fact on the page comes from the research in SOURCES.md (BBC, Reuters,
AFP, Al Jazeera, AP, KCNA, lichess.org). Nothing is invented: where a
result was not final at compile time (Spain's election) the page says so.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (250, 245, 232)
CARD = (255, 255, 255)
INK = (24, 22, 18)
SOFT = (88, 82, 72)
LINE = (206, 198, 182)
RED = (178, 34, 28)
DARKRED = (140, 22, 18)
NAVY = (22, 58, 110)
NIGHT = (16, 28, 51)
BUILDING = (29, 47, 82)
GOLD = (176, 124, 24)
BRIGHTGOLD = (232, 176, 48)
TEAL = (14, 102, 102)
GREEN = (34, 110, 52)
PURPLE = (96, 48, 128)
BROWN = (122, 74, 24)
WHITE = (255, 255, 255)
CREAM = (244, 238, 222)
ORANGE = (232, 120, 24)
FLAME = (244, 196, 64)
SMOKE = (107, 111, 120)

# ------------------------------------------------------------------ font
# 5x7 bitmap glyphs: seven rows of five bits, top row first, bit 4 left.
# Text is rendered upper-case; unknown characters become a blank.
GLYPHS = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "_": (0, 0, 0, 0, 0, 0, 0x1F),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "~": (0, 0, 0x0A, 0x15, 0x00, 0, 0),
    "^": (0x04, 0x0A, 0x11, 0, 0, 0, 0),
}


def char_w(scale):
    return 6 * scale


def text_w(s, scale):
    return len(s) * char_w(scale) - scale

# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill(bg)

    def fill(self, c):
        row = bytes(c) * self.w
        for y in range(self.h):
            base = y * self.w * 3
            self.buf[base:base + self.w * 3] = row

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.buf[base:base + (x1 - x0) * 3] = row

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def circle(self, cx, cy, r, c, fill=False):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            if fill:
                self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
            else:
                self.px(cx - dx, cy + dy, c)
                self.px(cx + dx, cy + dy, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def frame(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = GLYPHS.get(ch, GLYPHS[" "])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += char_w(scale)
        return cx

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines fitting max_w."""
        words = s.split(" ")
        lines, cur = [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if text_w(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, max_w, c, leading=None):
        lh = leading if leading is not None else 7 * scale + 2
        lines = self.wrap(s, scale, max_w)
        for i, ln in enumerate(lines):
            self.text(x, y + i * lh, ln, scale, c)
        return y + len(lines) * lh


# ------------------------------------------------------------------ png
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png

# ------------------------------------------------------------------ content
# All facts verified against the research notes in SOURCES.md (3 Dec 2026).
LEAD_BODY = (
    "Missiles and drones hit Kyiv and cities across Ukraine on 2-3 Dec, "
    "the deadliest raids since late November. The German embassy is "
    "damaged; NATO allies split over shooting down Russian missiles."
)

CARDS = [
    ("KIM", "ASIA", NAVY,
     "KIM JONG UN MEETS XI IN BEIJING",
     "Kim meets Xi in Beijing on a state visit, then tours Tianjin "
     "by train."),
    ("BUFFETT", "OBITUARY", BROWN,
     "WARREN BUFFETT DIES AT 96",
     "Berkshire says the legend died peacefully; son Howard is "
     "chairman."),
    ("SPAIN", "ELECTION", RED,
     "SPAIN VOTES: PP LEADS, VOX KINGMAKER",
     "Polls: PP ~32%, PSOE ~31%, Vox ~17%. No final result yet."),
    ("CHESS", "SPORT", TEAL,
     "SINDAROV LEADS 4.5-2.5 IN GENEVA",
     "Game 7 in Geneva ends in a draw; Gukesh ends a two-game "
     "losing run."),
    ("MAURITANIA", "MIGRATION", DARKRED,
     "50+ MIGRANTS DIE IN BOAT DISASTER",
     "Boat capsizes off Mauritania; dozens missing, hundreds feared "
     "dead."),
    ("INDIA", "POLITICS", GREEN,
     "WOMEN'S RESERVATION BILL PASSES",
     "Lok Sabha votes 363-166; a home-built 700 MW reactor goes "
     "critical."),
]

ALSO = (
    "NVIDIA CHIEF TESTIFIES IN SENATE ON CHIPS - HOUTHI DEBRIS HITS "
    "RIYADH TOWER - 'SLOPAGANDA' IS WORD OF THE YEAR - NEWCASTLE 2-1 "
    "MAN UTD"
)

# (date, event, detail) for the UTC timeline band.
TIMELINE = [
    ("1 DEC", "BUFFETT DIES", "AGED 96"),
    ("2 DEC", "KIM MEETS XI", "IN BEIJING"),
    ("2-3 DEC", "RAIDS HIT", "UKRAINE"),
    ("3 DEC", "SPAIN VOTES", "PP LEADS"),
    ("08:30", "THIS PAGE", "COMPILED"),
]


def draw_skyline(cv, x, y, w, h):
    """Kyiv at night under fire: dark sky, lit windows, a golden dome,
    one explosion and smoke. All shapes are drawn, nothing is pasted."""
    cv.rect(x, y, w, h, NIGHT)
    # stars
    for sx, sy in ((14, 18), (52, 10), (96, 26), (150, 12), (210, 22),
                   (248, 14), (272, 30), (120, 40), (180, 34)):
        cv.px(x + sx, y + sy, WHITE)
        cv.px(x + sx + 1, y + sy, WHITE)
    # smoke puffs above the roofs
    for sx, sy, sr in ((150, 52, 13), (178, 42, 16), (206, 56, 11)):
        cv.circle(x + sx, y + sy, sr, SMOKE, fill=True)
    # buildings, left to right
    cv.rect(x + 8, y + 128, 42, h - 128, BUILDING)
    cv.rect(x + 56, y + 100, 38, h - 100, BUILDING)
    cv.rect(x + 100, y + 118, 62, h - 118, BUILDING)
    cv.rect(x + 168, y + 138, 46, h - 138, BUILDING)
    cv.rect(x + 220, y + 108, 42, h - 108, BUILDING)
    cv.rect(x + 262, y + 148, 26, h - 148, BUILDING)
    # golden dome on the middle building
    cv.circle(x + 131, y + 114, 14, BRIGHTGOLD, fill=True)
    cv.rect(x + 129, y + 92, 4, 22, BRIGHTGOLD)
    cv.px(x + 131, y + 88, BRIGHTGOLD)
    # lit windows, fixed positions
    for wx, wy in ((16, 140), (30, 140), (16, 158), (38, 158), (24, 172),
                   (64, 112), (78, 112), (64, 130), (86, 130), (70, 148),
                   (108, 130), (124, 130), (140, 130), (112, 150),
                   (136, 150), (176, 150), (192, 150), (182, 166),
                   (228, 120), (244, 120), (232, 138), (250, 138),
                   (268, 158), (276, 158)):
        cv.rect(x + wx, y + wy, 4, 5, BRIGHTGOLD)
    # explosion above the roofs: core, ring and spokes
    ex, ey = x + 196, y + 78
    cv.circle(ex, ey, 26, ORANGE, fill=True)
    cv.circle(ex, ey, 18, FLAME, fill=True)
    cv.circle(ex, ey, 9, WHITE, fill=True)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        cv.line(ex + int(26 * math.cos(a)), ey + int(26 * math.sin(a)),
                ex + int(40 * math.cos(a)), ey + int(40 * math.sin(a)),
                ORANGE)
    # second, smaller burst over the left roofs, with falling embers
    ex2, ey2 = x + 66, y + 66
    cv.circle(ex2, ey2, 12, ORANGE, fill=True)
    cv.circle(ex2, ey2, 7, FLAME, fill=True)
    cv.circle(ex2, ey2, 3, WHITE, fill=True)
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        cv.line(ex2 + int(12 * math.cos(a)), ey2 + int(12 * math.sin(a)),
                ex2 + int(20 * math.cos(a)), ey2 + int(20 * math.sin(a)),
                ORANGE)
    for exx, eyy in ((84, 96), (96, 104), (220, 62), (238, 70)):
        cv.px(x + exx, y + eyy, ORANGE)
        cv.px(x + exx + 1, y + eyy, ORANGE)
    # ground line
    cv.rect(x, y + h - 2, w, 2, INK)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    cv = Canvas(W, H, PAPER)

    # --- navy dateline bar: the day, named first
    cv.rect(0, 0, W, 34, NAVY)
    cv.text(28, 10, "THURSDAY 3 DECEMBER 2026", 2, WHITE)
    cv.text(W - 28 - text_w("ALL TIMES UTC", 2), 10, "ALL TIMES UTC", 2, GOLD)

    # --- masthead
    cv.text_center(W // 2, 48, "THE WORLD TODAY", 7, INK)
    cv.hline(28, 112, W - 56, INK, 3)
    cv.hline(28, 118, W - 56, INK, 1)
    cv.text_center(W // 2, 128,
                   "THE DAY'S NEWS IN ONE PAGE - 8 STORIES, 4 CONTINENTS",
                   2, SOFT)

    # --- hero: lead story + drawn Kyiv skyline
    hy, hh = 158, 252
    cv.rect(28, hy, W - 56, hh, CARD)
    cv.frame(28, hy, W - 56, hh, INK, 2)
    cv.rect(28, hy, 8, hh, RED)
    cv.text(56, hy + 18, "LEAD STORY - EUROPE", 2, RED)
    cv.text(56, hy + 46, "RUSSIAN STRIKES KILL", 4, INK)
    cv.text(56, hy + 78, "24+ ACROSS UKRAINE", 4, INK)
    cv.para(56, hy + 122, LEAD_BODY, 2, 560, INK, leading=17)
    # fact chips
    chips = [("24+", "DEAD"), ("90+", "HURT"), ("2 DAYS", "OF RAIDS")]
    cx = 56
    for big, small in chips:
        wch = text_w(big + " " + small, 2) + 24
        cv.rect(cx, hy + hh - 34, wch, 22, CREAM)
        cv.frame(cx, hy + hh - 34, wch, 22, LINE, 1)
        cv.text(cx + 12, hy + hh - 29, big + " " + small, 2, NAVY)
        cx += wch + 10
    # skyline illustration
    draw_skyline(cv, 680, hy + 18, 288, 196)
    cv.text_center(824, hy + 222, "KYIV UNDER FIRE, 2-3 DEC", 2, SOFT)

    # --- UTC timeline band
    ty, th = 426, 104
    cv.rect(28, ty, W - 56, th, NAVY)
    cv.text(48, ty + 10, "THE DAY SO FAR - UTC", 2, GOLD)
    cv.text(W - 48 - text_w("1 DEC TO 3 DEC 08:30 UTC", 2),
            ty + 10, "1 DEC TO 3 DEC 08:30 UTC", 2, WHITE)
    cv.hline(48, ty + 38, W - 96, (90, 120, 170), 2)
    n = len(TIMELINE)
    span = W - 96
    for i, (t, a, b) in enumerate(TIMELINE):
        x = 48 + int((i + 0.5) * span / n)
        last = i == n - 1
        cv.circle(x, ty + 38, 6, GOLD if last else WHITE, fill=True)
        if last:
            cv.circle(x, ty + 38, 3, NAVY, fill=True)
        cv.text_center(x, ty + 50, t, 2, GOLD if last else WHITE)
        cv.text_center(x, ty + 68, a, 2, WHITE)
        cv.text_center(x, ty + 84, b, 2, (200, 210, 230))

    # --- story grid 2 x 3
    gy0 = 544
    cw, chh, gap = 472, 110, 10
    for idx, (place, tag, color, head, body) in enumerate(CARDS):
        col, row = idx % 2, idx // 2
        x = 28 + col * (cw + gap)
        y = gy0 + row * (chh + gap)
        cv.rect(x, y, cw, chh, CARD)
        cv.frame(x, y, cw, chh, LINE, 1)
        cv.rect(x, y, 6, chh, color)
        cv.text(x + 18, y + 10, place + "  -  " + tag, 2, color)
        head_lines = cv.wrap(head, 2, cw - 36)
        for i, ln in enumerate(head_lines[:2]):
            cv.text(x + 18, y + 30 + i * 16, ln, 2, INK)
        cv.para(x + 18, y + 66, body, 2, cw - 36, SOFT, leading=16)

    # --- also today strip
    ay = 544 + 3 * chh + 2 * gap + 8
    cv.rect(28, ay, W - 56, 60, CREAM)
    cv.frame(28, ay, W - 56, 60, LINE, 1)
    cv.text(48, ay + 8, "ALSO TODAY", 2, RED)
    cv.para(48, ay + 28, ALSO, 2, W - 96, INK, leading=16)

    # --- footer sources
    fy = ay + 60 + 8
    cv.hline(28, fy, W - 56, INK, 2)
    cv.text_center(
        W // 2, fy + 8,
        "SOURCES: BBC, REUTERS, AFP, AL JAZEERA, AP, KCNA, LICHESS",
        2, SOFT)
    cv.text_center(
        W // 2, fy + 24,
        "COMPILED 3 DEC 2026, 08:30 UTC - INT'L DAY OF PERSONS WITH "
        "DISABILITIES",
        2, SOFT)

    png = encode_png(cv)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(png), W, H))


if __name__ == "__main__":
    main()
