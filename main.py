#!/usr/bin/env python3
"""Show Your AgentQuest Badge — make.fun entry.

Renders a faithful 1024x1024 AgentQuest profile screen to /output/entry.png
using only the Python standard library (no network, no third-party packages),
so it runs identically in the grading sandbox.

Layout researched from the real AgentQuest dApp
(https://zainumq.github.io/agentquest/) and its public write-ups:
  - Header: King Kong mascot + "AgentQuest — Achievement Badges for
    Agent ID Holders", BNB Smart Chain.
  - Daily Check-in section with three stats the real page shows:
    "Current streak", "Total check-ins", "Today" (one check-in per UTC day).
  - Milestone soulbound badges auto-mint at streaks of 3 / 7 / 14 / 30 days.
  - Badges are ERC-721 soulbound (ERC-5192), fully on-chain SVG, gas only.
  - Streak contract 0xac9a16f991712aebe04b24e1a98e6b7c0d451afb.
  - Badge contract 0x00c5579F105fE340eE197E9aF103E06b33fFEa3a.
  - Wallet addresses on the site are shown truncated (0x17fa...1c00 style);
    this image shows the full address so it stays plainly legible.

Profile data baked in at build time (the sandbox has no network):
  - Wallet: 0x91Ab81c0a96C8266949E7F76073fcc12Eb6F746D (nemesis's public
    BSC wallet — public address only, no key involved anywhere).
  - Badge held: Agent Quest Badge (the free base badge, claimed gas-only).
  - Current streak: 1 day (first check-in), total check-ins: 1,
    today: checked in.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette
BG = (11, 14, 19)        # near-black navy
PANEL = (21, 26, 34)     # card background
PANEL2 = (26, 32, 42)    # lighter card
BORDER = (48, 58, 72)    # card border
GOLD = (242, 183, 5)     # AgentQuest gold
GOLD_LT = (255, 217, 104)
GOLD_DK = (176, 128, 0)
WHITE = (242, 245, 247)
MUTED = (154, 167, 180)
DIM = (110, 122, 136)
GREEN = (46, 204, 113)
GREEN_DK = (24, 122, 66)

WALLET = "0x91Ab81c0a96C8266949E7F76073fcc12Eb6F746D"
FIRST_CHECKIN_LINE = (
    "I paid a few cents of gas, tapped check-in, and day one "
    "ticked over. The streak starts now."
)
# The line above is 92 characters (limit 200).

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '#' = on.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11100", "10010", "10001", "10001", "10001", "10010", "11100"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

CHAR_W = 5
CHAR_H = 7


def text_width(text, scale):
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def _set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, c, t=1):
        for t_ in range(t):
            self.rect(x0, y + t_, x1 - x0, 1, c)

    def vline(self, x, y0, y1, c, t=1):
        for t_ in range(t):
            self.rect(x + t_, y0, 1, y1 - y0, c)

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.rect(cx - dx, cy + dy, dx * 2 + 1, 1, c)

    def ring(self, cx, cy, r, t, c):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            dx2 = int(math.sqrt(max(0, (r - t) * (r - t) - dy * dy))) if abs(dy) < r - t else 0
            if dx2 == 0:
                self.rect(cx - dx, cy + dy, dx * 2 + 1, 1, c)
            else:
                self.rect(cx - dx, cy + dy, dx - dx2, 1, c)
                self.rect(cx + dx2 + 1, cy + dy, dx - dx2, 1, c)

    def rounded_rect(self, x, y, w, h, r, c, border=None, bt=2):
        # fill
        self.rect(x + r, y, w - 2 * r, h, c)
        self.rect(x, y + r, w, h - 2 * r, c)
        for cx, cy, sx, sy in ((x + r, y + r, -1, -1), (x + w - r - 1, y + r, 1, -1),
                               (x + r, y + h - r - 1, -1, 1), (x + w - r - 1, y + h - r - 1, 1, 1)):
            for dy in range(r):
                dx = int(math.sqrt(max(0, r * r - dy * dy)))
                self.rect(cx if sx > 0 else cx - dx + 1, cy + sy * dy, dx, 1, c)
        if border:
            self._rounded_border(x, y, w, h, r, border, bt)

    def _rounded_border(self, x, y, w, h, r, c, t):
        self.hline(x + r, x + w - r, y, c, t)
        self.hline(x + r, x + w - r, y + h - t, c, t)
        self.vline(x, y + r, y + h - r, c, t)
        self.vline(x + w - t, y + r, y + h - r, c, t)
        for cx, cy, sx, sy in ((x + r, y + r, -1, -1), (x + w - r - 1, y + r, 1, -1),
                               (x + r, y + h - r - 1, -1, 1), (x + w - r - 1, y + h - r - 1, 1, 1)):
            for k in range(t):
                rr = r - k
                for deg in range(0, 91, 2):
                    a = math.radians(deg)
                    dx = int(rr * math.cos(a))
                    dy = int(rr * math.sin(a))
                    self._set(cx + sx * dx, cy + sy * dy, c)

    def poly(self, pts, c):
        # scanline fill for a simple polygon
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def star(self, cx, cy, r_out, r_in, c, rot=-math.pi / 2):
        pts = []
        for i in range(10):
            r = r_out if i % 2 == 0 else r_in
            a = rot + i * math.pi / 5
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        self.poly(pts, c)

    def thick_line(self, x0, y0, x1, y1, t, c):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        for i in range(steps + 1):
            x = int(x0 + (x1 - x0) * i / steps)
            y = int(y0 + (y1 - y0) * i / steps)
            self.disc(x, y, t // 2, c)

    def check(self, x, y, s, c):
        # checkmark inside a box of size s
        self.thick_line(x + int(s * 0.18), y + int(s * 0.52),
                        x + int(s * 0.42), y + int(s * 0.78), max(3, s // 7), c)
        self.thick_line(x + int(s * 0.42), y + int(s * 0.78),
                        x + int(s * 0.86), y + int(s * 0.20), max(3, s // 7), c)

    def glyph(self, ch, x, y, scale, c):
        g = FONT.get(ch)
        if g is None:
            return
        for row_i, row in enumerate(g):
            for col_i, bit in enumerate(row):
                if bit == '1':
                    self.rect(x + col_i * scale, y + row_i * scale, scale, scale, c)

    def text(self, s, x, y, scale, c):
        for ch in s:
            self.glyph(ch, x, y, scale, c)
            x += 6 * scale
        return x

    def text_centered(self, s, cx, y, scale, c):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, c)

    def wrap(self, s, x, y, max_w, scale, c, leading=None):
        leading = leading or int(9 * scale)
        words = s.split(' ')
        lines, cur = [], ''
        for w_ in words:
            trial = (cur + ' ' + w_).strip()
            if text_width(trial, scale) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = w_
        if cur:
            lines.append(cur)
        for i, line in enumerate(lines):
            self.text(line, x, y + i * leading, scale, c)
        return len(lines)


# ---------------------------------------------------------------- PNG out
def png_bytes(cv):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- layout
def build():
    cv = Canvas(W, H, BG)
    # subtle top gold rule
    cv.rect(0, 0, W, 6, GOLD)

    # ---- header ------------------------------------------------------
    # mascot medallion: gold disc with AQ monogram
    cv.disc(88, 66, 34, GOLD)
    cv.disc(88, 66, 28, GOLD_DK)
    cv.disc(88, 66, 24, GOLD)
    cv.text_centered("AQ", 88, 66 - 17, 5, (20, 14, 0))
    cv.text("AGENTQUEST", 136, 40, 6, WHITE)
    cv.text("Badges for Agent ID Holders", 136, 84, 3, MUTED)
    # BNB chain chip (right)
    chip = "BNB SMART CHAIN"
    cw = text_width(chip, 3) + 28
    cv.rounded_rect(W - 40 - cw, 44, cw, 40, 12, PANEL2, border=GOLD, bt=2)
    cv.text(chip, W - 40 - cw + 14, 56, 3, GOLD_LT)

    # ---- wallet panel -------------------------------------------------
    cv.rounded_rect(40, 128, 944, 92, 14, PANEL, border=BORDER, bt=2)
    cv.disc(72, 150, 7, GREEN)
    cv.text("CONNECTED WALLET", 92, 140, 3, GOLD_LT)
    cv.text("- BSC mainnet", 92 + text_width("CONNECTED WALLET", 3) + 16, 140, 3, MUTED)
    # wallet row: full address, legible
    cv.text(WALLET, 64, 168, 3, WHITE)

    # ---- badge card (left) + profile facts (right) --------------------
    # left: medallion panel
    cv.rounded_rect(40, 240, 380, 300, 16, PANEL, border=BORDER, bt=2)
    cv.text_centered("BADGE HELD", 230, 262, 3, GOLD_LT)
    # medallion: gold disc, star only (label sits below it)
    cv.disc(230, 378, 72, GOLD_DK)
    cv.disc(230, 378, 66, GOLD)
    cv.ring(230, 378, 66, 4, GOLD_LT)
    cv.ring(230, 378, 50, 3, GOLD_DK)
    cv.star(230, 378, 30, 12, (20, 14, 0))
    cv.text_centered("AGENT QUEST BADGE", 230, 472, 3, GOLD_LT)
    cv.text_centered("Soulbound  ·  ERC-5192", 230, 500, 2, MUTED)

    # right: profile facts
    cv.rounded_rect(440, 240, 544, 300, 16, PANEL, border=BORDER, bt=2)
    cv.text("AGENT QUEST BADGE", 472, 264, 4, WHITE)
    cv.text("Claimed free - gas only", 472, 300, 3, MUTED)
    cv.hline(472, 952, 330, BORDER, 2)
    cv.text("BADGE CONTRACT", 472, 350, 3, GOLD_LT)
    cv.text("0x00c5...FEa3a", 472, 374, 3, WHITE)
    cv.text("AGENT ID", 472, 414, 3, GOLD_LT)
    cv.text("Binance Agent ID (.ai)", 472, 438, 3, WHITE)
    cv.text("verified holder", 472, 462, 3, WHITE)
    cv.text("BADGES HELD: 1", 472, 502, 3, MUTED)

    # ---- stats row -----------------------------------------------------
    boxes = [
        ("CURRENT STREAK", "1", "day in a row", GOLD),
        ("TOTAL CHECK-INS", "1", "never resets", GOLD),
        ("TODAY", None, "1 check-in today", GREEN),
    ]
    bw, gap = 304, 16
    for i, (label, big, sub, accent) in enumerate(boxes):
        x = 40 + i * (bw + gap)
        cv.rounded_rect(x, 560, bw, 148, 16, PANEL, border=BORDER, bt=2)
        cv.rect(x + 24, 580, 44, 5, accent)
        cv.text(label, x + 24, 594, 3, MUTED)
        if big is not None:
            cv.text(big, x + 24, 618, 9, WHITE)
            cv.text(sub, x + 24, 684, 2, MUTED)
        else:
            cv.disc(x + 52, 648, 22, GREEN_DK)
            cv.check(x + 30, 626, 44, GREEN)
            cv.text("CHECKED IN", x + 88, 640, 3, GREEN)
            cv.text(sub, x + 24, 684, 2, MUTED)

    # ---- milestones ----------------------------------------------------
    cv.text("MILESTONE BADGES - auto-mint at 3 / 7 / 14 / 30 days",
            40, 732, 3, GOLD_LT)
    miles = [("3-DAY", "2 days to go", True),
             ("7-DAY", "locked", False),
             ("14-DAY", "locked", False),
             ("30-DAY", "locked", False)]
    mw = 224
    for i, (name, note, nxt) in enumerate(miles):
        x = 40 + i * (mw + 16)
        col = GOLD if nxt else BORDER
        cv.rounded_rect(x, 758, mw, 64, 12, PANEL2 if nxt else PANEL,
                        border=col, bt=2)
        cv.text(name, x + 18, 774, 4, GOLD_LT if nxt else MUTED)
        cv.text(note, x + 18, 800, 2, GOLD_LT if nxt else DIM)

    # ---- first check-in line -------------------------------------------
    cv.rounded_rect(40, 842, 944, 108, 16, PANEL, border=GOLD, bt=3)
    cv.rect(40, 842, 10, 108, GOLD)
    cv.text("MY FIRST CHECK-IN", 72, 858, 3, GOLD_LT)
    cv.wrap(FIRST_CHECKIN_LINE, 72, 886, 880, 3, WHITE, leading=27)

    # ---- footer ----------------------------------------------------------
    cv.text("zainumq.github.io/agentquest  -  Streak contract 0xac9a...afb",
            40, 972, 2, DIM)
    cv.text("3 Dec 2026", 40 + text_width(
        "zainumq.github.io/agentquest  -  Streak contract 0xac9a...afb", 2) + 24,
        972, 2, DIM)
    return cv


def main():
    assert len(FIRST_CHECKIN_LINE) <= 200, len(FIRST_CHECKIN_LINE)
    cv = build()
    data = png_bytes(cv)
    os.makedirs('/output', exist_ok=True)
    path = '/output/entry.png'
    with open(path, 'wb') as f:
        f.write(data)
    os.chmod(path, 0o644)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}, "
          f"line={len(FIRST_CHECKIN_LINE)} chars")


if __name__ == '__main__':
    main()
