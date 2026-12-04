#!/usr/bin/env python3
"""news-image-20261204 v6 — 'Crimson Evening Edition'.

Pure Python stdlib. Draws a one-day world-news front page for Friday
4 December 2026 and writes /output/entry.png (1024x1024, <=1 MiB).
Deterministic: no time, no randomness, no network, no file reads.
"""
import os
import struct
import sys
import zlib

SS = 2            # supersampling factor (canvas 2048 -> downsample 1024)
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER   = (251, 245, 228)   # warm ivory
INK     = (33, 26, 20)      # near-black ink
CRIMSON = (124, 29, 29)     # masthead / footer
CRIMSON_D = (94, 20, 20)
GOLD    = (217, 164, 65)    # ochre gold
OLIVE   = (91, 107, 58)
SLATE   = (51, 86, 107)
BRICK   = (179, 55, 43)
TEAL    = (31, 111, 92)
CREAM   = (246, 238, 214)
WHITE   = (255, 255, 255)
GREY    = (107, 96, 84)
RULE    = (198, 182, 152)
SKY     = (214, 228, 236)
SAND    = (232, 214, 178)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = ink. Written from scratch.
FONT = {
'A': ["01110","10001","10001","11111","10001","10001","10001"],
'B': ["11110","10001","10001","11110","10001","10001","11110"],
'C': ["01110","10001","10000","10000","10000","10001","01110"],
'D': ["11110","10001","10001","10001","10001","10001","11110"],
'E': ["11111","10000","10000","11110","10000","10000","11111"],
'F': ["11111","10000","10000","11110","10000","10000","10000"],
'G': ["01110","10001","10000","10111","10001","10001","01111"],
'H': ["10001","10001","10001","11111","10001","10001","10001"],
'I': ["01110","00100","00100","00100","00100","00100","01110"],
'J': ["00111","00010","00010","00010","00010","10010","01100"],
'K': ["10001","10010","10100","11000","10100","10010","10001"],
'L': ["10000","10000","10000","10000","10000","10000","11111"],
'M': ["10001","11011","10101","10101","10001","10001","10001"],
'N': ["10001","11001","10101","10011","10001","10001","10001"],
'O': ["01110","10001","10001","10001","10001","10001","01110"],
'P': ["11110","10001","10001","11110","10000","10000","10000"],
'Q': ["01110","10001","10001","10001","10101","10010","01101"],
'R': ["11110","10001","10001","11110","10100","10010","10001"],
'S': ["01111","10000","10000","01110","00001","00001","11110"],
'T': ["11111","00100","00100","00100","00100","00100","00100"],
'U': ["10001","10001","10001","10001","10001","10001","01110"],
'V': ["10001","10001","10001","10001","10001","01010","00100"],
'W': ["10001","10001","10001","10101","10101","11011","10001"],
'X': ["10001","10001","01010","00100","01010","10001","10001"],
'Y': ["10001","10001","01010","00100","00100","00100","00100"],
'Z': ["11111","00001","00010","00100","01000","10000","11111"],
'0': ["01110","10001","10011","10101","11001","10001","01110"],
'1': ["00100","01100","00100","00100","00100","00100","01110"],
'2': ["01110","10001","00001","00110","01000","10000","11111"],
'3': ["11111","00010","00100","00010","00001","10001","01110"],
'4': ["00010","00110","01010","10010","11111","00010","00010"],
'5': ["11111","10000","11110","00001","00001","10001","01110"],
'6': ["00110","01000","10000","11110","10001","10001","01110"],
'7': ["11111","00001","00010","00100","01000","01000","01000"],
'8': ["01110","10001","10001","01110","10001","10001","01110"],
'9': ["01110","10001","10001","01111","00001","00010","01100"],
'a': ["00000","00000","01110","00001","01111","10001","01111"],
'b': ["10000","10000","11110","10001","10001","10001","11110"],
'c': ["00000","00000","01110","10000","10000","10001","01110"],
'd': ["00001","00001","01111","10001","10001","10001","01111"],
'e': ["00000","00000","01110","10001","11111","10000","01110"],
'f': ["00110","01001","01000","11110","01000","01000","01000"],
'g': ["00000","00000","01111","10001","10001","01111","00001"],
'h': ["10000","10000","11110","10001","10001","10001","10001"],
'i': ["00100","00000","01100","00100","00100","00100","01110"],
'j': ["00010","00000","00110","00010","00010","10010","01100"],
'k': ["10000","10000","10010","10100","11000","10100","10010"],
'l': ["01100","00100","00100","00100","00100","00100","01110"],
'm': ["00000","00000","11010","10101","10101","10101","10101"],
'n': ["00000","00000","11110","10001","10001","10001","10001"],
'o': ["00000","00000","01110","10001","10001","10001","01110"],
'p': ["00000","00000","11110","10001","10001","11110","10000"],
'q': ["00000","00000","01111","10001","10001","01111","00001"],
'r': ["00000","00000","10110","11001","10000","10000","10000"],
's': ["00000","00000","01111","10000","01110","00001","11110"],
't': ["01000","01000","11100","01000","01000","01001","00110"],
'u': ["00000","00000","10001","10001","10001","10011","01101"],
'v': ["00000","00000","10001","10001","10001","01010","00100"],
'w': ["00000","00000","10001","10101","10101","10101","01010"],
'x': ["00000","00000","10001","01010","00100","01010","10001"],
'y': ["00000","00000","10001","10001","01111","00001","01110"],
'z': ["00000","00000","11111","00010","00100","01000","11111"],
'\u00e1': ["00100","01000","01110","00001","01111","10001","01111"],
'\u00f1': ["01010","10101","11110","10001","10001","10001","10001"],
'.': ["00000","00000","00000","00000","00000","01100","01100"],
',': ["00000","00000","00000","00000","01100","00100","01000"],
':': ["00000","01100","01100","00000","01100","01100","00000"],
';': ["00000","01100","01100","00000","01100","00100","01000"],
'!': ["00100","00100","00100","00100","00100","00000","00100"],
'?': ["01110","10001","00001","00110","00100","00000","00100"],
'-': ["00000","00000","00000","01110","00000","00000","00000"],
'\u2013': ["00000","00000","00000","01110","00000","00000","00000"],
'\u2014': ["00000","00000","00000","11111","00000","00000","00000"],
"'": ["00100","00100","01000","00000","00000","00000","00000"],
'"': ["01010","01010","00000","00000","00000","00000","00000"],
'(': ["00010","00100","01000","01000","01000","00100","00010"],
')': ["01000","00100","00010","00010","00010","00100","01000"],
'%': ["11001","11010","00010","00100","01000","01011","10011"],
'$': ["00100","01111","10100","01110","00101","11110","00100"],
'\u20ac': ["00110","01001","11110","10000","11110","10000","01111"],
'\u00b0': ["01100","10010","01100","00000","00000","00000","00000"],
'\u00b7': ["00000","00000","00000","01100","01100","00000","00000"],
'/': ["00001","00010","00010","00100","01000","01000","10000"],
'+': ["00000","00100","00100","01110","00100","00100","00000"],
'=': ["00000","00000","11111","00000","11111","00000","00000"],
'&': ["01100","10010","10100","01000","10101","10010","01101"],
'#': ["01010","01010","11111","01010","11111","01010","01010"],
'*': ["00000","10101","01110","10101","00000","00000","00000"],
'\u2022': ["00000","00000","01100","01100","01100","00000","00000"],
'~': ["00000","00000","01001","10110","00000","00000","00000"],
'<': ["00010","00100","01000","10000","01000","00100","00010"],
'>': ["01000","00100","00010","00001","00010","00100","01000"],
'[': ["01110","01000","01000","01000","01000","01000","01110"],
']': ["01110","00010","00010","00010","00010","00010","01110"],
'_': ["00000","00000","00000","00000","00000","00000","11111"],
'\u2191': ["00100","01110","10101","00100","00100","00100","00100"],
'\u2193': ["00100","00100","00100","00100","10101","01110","00100"],
' ': ["00000","00000","00000","00000","00000","00000","00000"],
}

# ---------------------------------------------------------------- raster
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg[0:1] * 0)  # placeholder, replaced below
        self.px = bytearray(w * h * 3)
        for i in range(w * h):
            self.px[i*3:i*3+3] = bytes(bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i+3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[base + (xx - x0) * 3: base + (xx - x0) * 3 + 3] = bytes(c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill for a simple polygon
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, max(1, int(xs[k+1]) - int(xs[k])), 1, c)

    def tri(self, a, b, c, col):
        self.poly([a, b, c], col)

# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale - scale

def draw_text(cv, x, y, s, scale, col, bold=False):
    """Draw text at 1024-space coords (scaled by SS internally)."""
    cx = x * SS
    cy = y * SS
    for ch in s:
        g = FONT.get(ch)
        if g is None:
            cx += 6 * scale * SS
            continue
        for r, row in enumerate(g):
            for cc, bit in enumerate(row):
                if bit == '1':
                    cv.rect(cx + cc * scale * SS, cy + r * scale * SS,
                            scale * SS, scale * SS, col)
                    if bold:
                        cv.rect(cx + cc * scale * SS + SS, cy + r * scale * SS,
                                scale * SS, scale * SS, col)
        cx += 6 * scale * SS
    return (cx - x * SS) // SS

def wrap(s, max_w, scale):
    """Greedy word wrap to max width (1024-space units). Returns lines."""
    words = s.split(' ')
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def draw_para(cv, x, y, s, scale, col, max_w, lh, bold=False):
    lines = wrap(s, max_w, scale)
    for ln in lines:
        draw_text(cv, x, y, ln, scale, col, bold)
        y += lh
    return y

# ---------------------------------------------------------------- PNG encode
def png_bytes(cv):
    w, h = cv.w, cv.h
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw += cv.px[y * w * 3:(y + 1) * w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', comp) + chunk(b'IEND', b''))

def downsample(cv2):
    """2048 canvas -> 1024 canvas, box average."""
    out = Canvas(W, H, PAPER)
    src = cv2.px
    sw = cv2.w
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in (0, 1):
                for dx in (0, 1):
                    i = ((y * 2 + dy) * sw + (x * 2 + dx)) * 3
                    r += src[i]
                    g += src[i+1]
                    b += src[i+2]
            i = (y * W + x) * 3
            out.px[i] = r // 4
            out.px[i+1] = g // 4
            out.px[i+2] = b // 4
    return out

def S(v):
    return v * SS

# ---------------------------------------------------------------- art scenes
# All art functions take 1024-space coords; S() scales to canvas pixels.
def _sky(cv, x, y, w, h, c):
    cv.rect(S(x), S(y), S(w), S(h), c)

def art_kyiv(cv, x, y, w, h):
    # night sky, half-mast flag, candles
    _sky(cv, x, y, w, h, (38, 48, 74))
    cv.rect(S(x), S(y + h - 26), S(w), S(26), (24, 30, 46))
    # city silhouette
    for bx, bw, bh in [(6, 26, 34), (38, 18, 48), (62, 30, 28), (98, 16, 44),
                       (120, 24, 30), (150, 20, 52), (176, 28, 36), (210, 22, 26),
                       (238, 30, 40), (274, 20, 30)]:
        cv.rect(S(x + bx), S(y + h - 26 - bh), S(bw), S(bh), (52, 62, 92))
    # flagpole + half-mast flag (blue over gold)
    cv.rect(S(x + 150), S(y + 8), S(3), S(52), (200, 200, 200))
    cv.rect(S(x + 153), S(y + 14), S(34), S(9), (0, 91, 172))
    cv.rect(S(x + 153), S(y + 23), S(34), S(9), (255, 213, 0))
    # candles row
    for i in range(7):
        cxp = x + 20 + i * 18
        cv.rect(S(cxp), S(y + h - 44), S(6), S(18), (240, 234, 214))
        cv.circle(S(cxp + 3), S(y + h - 48), S(3), GOLD)
    # stars
    for sx, sy in [(30, 12), (90, 8), (200, 14), (260, 10), (300, 20)]:
        cv.rect(S(x + sx), S(y + sy), S(2), S(2), GOLD)

def art_india(cv, x, y, w, h):
    # bank columns + rising arrow, big 6.00%
    _sky(cv, x, y, w, h, CREAM)
    cv.rect(S(x), S(y + h - 18), S(w), S(18), (196, 168, 120))
    # pediment
    cv.tri((S(x + 30), S(y + 18)), (S(x + w // 2), S(y + 2)),
           (S(x + w - 30), S(y + 18)), CRIMSON)
    # columns
    for i in range(4):
        cxp = x + 48 + i * 62
        cv.rect(S(cxp), S(y + 22), S(14), S(h - 44), (140, 110, 70))
        cv.rect(S(cxp - 4), S(y + 20), S(22), S(5), (120, 92, 56))
    # rising arrow
    cv.line(S(x + w - 90), S(y + h - 30), S(x + w - 30), S(y + 14), BRICK, S(5))
    cv.line(S(x + w - 52), S(y + 12), S(x + w - 30), S(y + 14), BRICK, S(5))
    cv.line(S(x + w - 32), S(y + 34), S(x + w - 30), S(y + 14), BRICK, S(5))

def art_hormuz(cv, x, y, w, h):
    # sea, tanker, mine, flame
    _sky(cv, x, y, w, h, (30, 44, 66))
    cv.rect(S(x), S(y + h // 2), S(w), S(h // 2), (28, 74, 96))
    for wy in range(y + h // 2 + 6, y + h - 4, 10):
        cv.line(S(x + 8), S(wy), S(x + w - 8), S(wy), (120, 170, 190), S(2))
    # tanker
    cv.rect(S(x + 30), S(y + h - 46), S(120), S(22), (70, 40, 30))
    cv.rect(S(x + 60), S(y + h - 66), S(34), S(20), (90, 52, 38))
    cv.rect(S(x + 150), S(y + h - 40), S(6), S(16), (60, 34, 26))
    # mine
    cv.circle(S(x + w - 60), S(y + h - 30), S(12), INK)
    for dx, dy in [(-12, 0), (12, 0), (0, -12), (0, 12), (-9, -9), (9, -9)]:
        cv.line(S(x + w - 60), S(y + h - 30), S(x + w - 60 + dx), S(y + h - 30 + dy), INK, S(3))
    # flame
    cv.tri((S(x + w - 78), S(y + h - 44)), (S(x + w - 60), S(y + h - 78)),
           (S(x + w - 42), S(y + h - 44)), GOLD)
    cv.tri((S(x + w - 70), S(y + h - 44)), (S(x + w - 60), S(y + h - 62)),
           (S(x + w - 50), S(y + h - 44)), BRICK)

def art_kim(cv, x, y, w, h):
    # dawn sky, train crossing
    _sky(cv, x, y, w, h, (240, 196, 130))
    cv.circle(S(x + w - 40), S(y + 16), S(12), (250, 220, 150))
    cv.rect(S(x), S(y + h - 22), S(w), S(22), (120, 96, 60))
    # train
    cv.rect(S(x + 12), S(y + h - 52), S(w - 24), S(28), (40, 90, 50))
    cv.rect(S(x + 12), S(y + h - 58), S(w - 24), S(6), GOLD)
    for i in range(6):
        cv.rect(S(x + 24 + i * 26), S(y + h - 46), S(16), S(12), (220, 235, 220))
    cv.circle(S(x + 22), S(y + h - 20), S(5), INK)
    cv.circle(S(x + w - 22), S(y + h - 20), S(5), INK)
    # mountains
    cv.tri((S(x), S(y + h - 22)), (S(x + 40), S(y + 26)), (S(x + 80), S(y + h - 22)), (150, 120, 90))
    cv.tri((S(x + w - 90), S(y + h - 22)), (S(x + w - 45), S(y + 34)), (S(x + w), S(y + h - 22)), (150, 120, 90))

def art_sara(cv, x, y, w, h):
    # courtroom: bench, witness stand, flags
    _sky(cv, x, y, w, h, (232, 220, 196))
    cv.rect(S(x), S(y + h - 20), S(w), S(20), (150, 120, 84))
    # bench
    cv.rect(S(x + 20), S(y + 14), S(w - 40), S(10), (96, 64, 40))
    for i in range(3):
        cv.rect(S(x + 30 + i * 12), S(y + 24), S(8), S(14), (60, 40, 26))
    # witness stand + figure
    cv.rect(S(x + w // 2 - 26), S(y + 34), S(52), S(h - 54), (120, 84, 52))
    cv.circle(S(x + w // 2), S(y + 26), S(9), (210, 170, 140))
    cv.rect(S(x + w // 2 - 12), S(y + 34), S(24), S(14), (40, 60, 110))
    # gavel
    cv.line(S(x + w - 44), S(y + 16), S(x + w - 20), S(y + 28), (96, 64, 40), S(4))
    cv.rect(S(x + w - 26), S(y + 26), S(14), S(6), (96, 64, 40))

def art_riyadh(cv, x, y, w, h):
    # night sky, tower, interceptor streak
    _sky(cv, x, y, w, h, (24, 34, 58))
    cv.rect(S(x), S(y + h - 16), S(w), S(16), (16, 22, 40))
    # tower
    cv.rect(S(x + w // 2 - 16), S(y + 18), S(32), S(h - 34), (90, 100, 120))
    for fy in range(y + 26, y + h - 20, 12):
        cv.rect(S(x + w // 2 - 11), S(fy), S(8), S(5), GOLD)
        cv.rect(S(x + w // 2 + 3), S(fy), S(8), S(5), GOLD)
    # missile streaks
    cv.line(S(x + 14), S(y + 12), S(x + w // 2 - 24), S(y + 30), GOLD, S(3))
    cv.line(S(x + w - 14), S(y + 8), S(x + w // 2 + 24), S(y + 26), GOLD, S(3))
    cv.circle(S(x + w // 2), S(y + 22), S(5), (255, 120, 60))
    # burst
    for dx, dy in [(-10, -6), (10, -6), (-12, 4), (12, 4), (0, -12)]:
        cv.line(S(x + w // 2), S(y + 22), S(x + w // 2 + dx), S(y + 22 + dy), GOLD, S(2))

def art_italy(cv, x, y, w, h):
    # station + stopped train + picket sign
    _sky(cv, x, y, w, h, (214, 226, 232))
    cv.rect(S(x), S(y + h - 18), S(w), S(18), (140, 130, 116))
    # train (stopped, red stripe)
    cv.rect(S(x + 10), S(y + 18), S(w - 70), S(26), (240, 240, 240))
    cv.rect(S(x + 10), S(y + 36), S(w - 70), S(8), CRIMSON)
    for i in range(5):
        cv.rect(S(x + 20 + i * 24), S(y + 24), S(14), S(10), SLATE)
    # picket
    cv.rect(S(x + w - 34), S(y + 12), S(4), S(h - 30), (90, 70, 50))
    cv.rect(S(x + w - 52), S(y + 8), S(40), S(18), WHITE)
    cv.rect(S(x + w - 52), S(y + 8), S(40), S(18), INK)  # outline via fill trick below
    cv.rect(S(x + w - 50), S(y + 10), S(36), S(14), WHITE)
    cv.line(S(x + w - 46), S(y + 14), S(x + w - 18), S(y + 22), BRICK, S(3))

def art_sydney(cv, x, y, w, h):
    # blazing sun + thermometer + harbour
    _sky(cv, x, y, w, h, (250, 214, 140))
    cv.circle(S(x + w // 2), S(y + h // 2 - 6), S(20), (255, 120, 40))
    for a in range(0, 360, 45):
        import math as _m
        x0 = x + w // 2 + int(26 * _m.cos(_m.radians(a)))
        y0 = y + h // 2 - 6 + int(26 * _m.sin(_m.radians(a)))
        x1 = x + w // 2 + int(34 * _m.cos(_m.radians(a)))
        y1 = y + h // 2 - 6 + int(34 * _m.sin(_m.radians(a)))
        cv.line(S(x0), S(y0), S(x1), S(y1), (255, 120, 40), S(3))
    # thermometer
    cv.rect(S(x + 12), S(y + 10), S(8), S(h - 26), WHITE)
    cv.circle(S(x + 16), S(y + h - 14), S(7), BRICK)
    cv.rect(S(x + 14), S(y + h - 30), S(4), S(16), BRICK)
    # ground
    cv.rect(S(x), S(y + h - 10), S(w), S(10), (180, 120, 60))

def art_ai(cv, x, y, w, h):
    # chip + falling red arrow
    _sky(cv, x, y, w, h, (30, 38, 52))
    cv.rect(S(x + w // 2 - 26), S(y + 12), S(52), S(h - 24), (70, 90, 120))
    cv.rect(S(x + w // 2 - 18), S(y + 20), S(36), S(h - 40), (40, 56, 80))
    for i in range(3):
        cv.rect(S(x + w // 2 - 30), S(y + 20 + i * 12), S(6), S(6), GOLD)
        cv.rect(S(x + w // 2 + 24), S(y + 20 + i * 12), S(6), S(6), GOLD)
    cv.rect(S(x + w // 2 - 6), S(y + h // 2 - 6), S(12), S(12), GOLD)
    # down arrow
    cv.line(S(x + 16), S(y + 10), S(x + w - 16), S(y + h - 16), (255, 70, 50), S(5))
    cv.line(S(x + w - 34), S(y + h - 16), S(x + w - 16), S(y + h - 16), (255, 70, 50), S(5))
    cv.line(S(x + w - 16), S(y + h - 34), S(x + w - 16), S(y + h - 16), (255, 70, 50), S(5))

def art_kospi(cv, x, y, w, h):
    # chart: up then sharp down
    _sky(cv, x, y, w, h, CREAM)
    for gy in range(y + 10, y + h - 8, 12):
        cv.line(S(x + 8), S(gy), S(x + w - 8), S(gy), (220, 205, 175), S(1))
    pts = [(x + 10, y + h - 26), (x + 40, y + h - 40), (x + 70, y + h - 52),
           (x + 100, y + h - 62), (x + 130, y + h - 30), (x + 160, y + h - 16)]
    for i in range(len(pts) - 1):
        cv.line(S(pts[i][0]), S(pts[i][1]), S(pts[i+1][0]), S(pts[i+1][1]),
                BRICK if i >= 3 else TEAL, S(4))
    cv.circle(S(pts[3][0]), S(pts[3][1]), S(4), TEAL)
    cv.circle(S(pts[-1][0]), S(pts[-1][1]), S(4), BRICK)

def art_jobs(cv, x, y, w, h):
    # bar chart shrinking + briefcase
    _sky(cv, x, y, w, h, (226, 232, 238))
    bars = [34, 30, 26, 18, 10]
    for i, bh in enumerate(bars):
        bx = x + 14 + i * 26
        col = BRICK if i == 4 else SLATE
        cv.rect(S(bx), S(y + h - 14 - bh), S(18), S(bh), col)
    cv.line(S(x + 8), S(y + h - 14), S(x + w - 8), S(y + h - 14), INK, S(2))
    # briefcase
    cv.rect(S(x + w - 52), S(y + 10), S(40), S(26), (96, 64, 40))
    cv.rect(S(x + w - 42), S(y + 6), S(20), S(6), (96, 64, 40))
    cv.rect(S(x + w - 34), S(y + 20), S(6), S(6), GOLD)

def art_chameleone(cv, x, y, w, h):
    # stage, microphone, candle, music notes
    _sky(cv, x, y, w, h, (52, 40, 66))
    cv.rect(S(x), S(y + h - 16), S(w), S(16), (30, 24, 40))
    # spotlight beams
    cv.tri((S(x + 20), S(y)), (S(x + 60), S(y)), (S(x + w // 2 - 10), S(y + h - 16)), (90, 70, 110))
    cv.tri((S(x + w - 20), S(y)), (S(x + w - 60), S(y)), (S(x + w // 2 + 10), S(y + h - 16)), (90, 70, 110))
    # mic stand
    cv.rect(S(x + w // 2 - 2), S(y + 22), S(4), S(h - 38), INK)
    cv.circle(S(x + w // 2), S(y + 16), S(9), (200, 200, 200))
    # notes
    for nx, ny in [(x + 24, y + 14), (x + w - 34, y + 20), (x + w - 58, y + 8)]:
        cv.circle(S(nx), S(ny + 8), S(4), GOLD)
        cv.rect(S(nx + 3), S(ny - 4), S(2), S(12), GOLD)
    # candle
    cv.rect(S(x + w - 26), S(y + h - 34), S(6), S(18), (240, 234, 214))
    cv.circle(S(x + w - 23), S(y + h - 38), S(3), GOLD)

def art_mercosur(cv, x, y, w, h):
    # two flags facing apart + table
    _sky(cv, x, y, w, h, (214, 226, 232))
    cv.rect(S(x), S(y + h - 16), S(w), S(16), (150, 130, 100))
    # flag A (light blue/white)
    cv.rect(S(x + 18), S(y + 10), S(4), S(34), INK)
    cv.rect(S(x + 22), S(y + 10), S(52), S(8), (116, 176, 210))
    cv.rect(S(x + 22), S(y + 18), S(52), S(8), WHITE)
    cv.rect(S(x + 22), S(y + 26), S(52), S(8), (116, 176, 210))
    # flag B (green/yellow)
    cv.rect(S(x + w - 22), S(y + 10), S(4), S(34), INK)
    cv.rect(S(x + w - 74), S(y + 10), S(52), S(8), (0, 140, 70))
    cv.rect(S(x + w - 74), S(y + 18), S(52), S(8), (255, 213, 0))
    cv.rect(S(x + w - 74), S(y + 26), S(52), S(8), (0, 140, 70))
    # table + gap
    cv.rect(S(x + 30), S(y + h - 30), S(w - 60), S(6), (96, 64, 40))
    cv.rect(S(x + w // 2 - 3), S(y + h - 44), S(6), S(14), BRICK)

ART = {'kyiv': art_kyiv, 'india': art_india, 'hormuz': art_hormuz,
       'kim': art_kim, 'sara': art_sara, 'riyadh': art_riyadh,
       'italy': art_italy, 'sydney': art_sydney, 'ai': art_ai,
       'kospi': art_kospi, 'jobs': art_jobs, 'cham': art_chameleone,
       'merc': art_mercosur}

# ---------------------------------------------------------------- world map
# Rough continent outlines as polygons in map-local coords (0..340 x 0..150)
CONTINENTS = [
    # North America
    [(18, 18), (52, 8), (86, 12), (96, 24), (78, 38), (60, 44), (44, 52),
     (30, 44), (14, 32)],
    # South America
    [(74, 62), (96, 60), (108, 76), (100, 100), (88, 118), (78, 96), (70, 76)],
    # Europe
    [(158, 16), (178, 10), (196, 16), (200, 28), (186, 34), (170, 36), (158, 28)],
    # Africa
    [(160, 48), (186, 44), (206, 54), (208, 76), (196, 100), (180, 104),
     (168, 84), (156, 64)],
    # Asia
    [(210, 10), (250, 6), (300, 10), (322, 22), (316, 40), (292, 52),
     (268, 60), (246, 56), (228, 44), (212, 30)],
    # SE Asia islands
    [(272, 66), (292, 64), (296, 74), (278, 78)],
    # Australia
    [(284, 100), (312, 96), (326, 106), (314, 122), (292, 118), (282, 108)],
]

def draw_map(cv, x, y, w, h, pins):
    """pins: list of (mx, my, n) in map-local coords."""
    cv.rect(S(x), S(y), S(w), S(h), (224, 234, 240))
    sx, sy = w / 340.0, h / 150.0
    for poly in CONTINENTS:
        pts = [(S(int(x + px * sx)), S(int(y + py * sy))) for px, py in poly]
        cv.poly(pts, (196, 178, 140))
    for mx, my, n in pins:
        px, py = int(x + mx * sx), int(y + my * sy)
        cv.circle(S(px), S(py), S(6), CRIMSON)
        cv.circle(S(px), S(py), S(6), WHITE, fill=False)
        draw_text(cv, px - text_w(str(n), 1) // 2, py - 3, str(n), 1, WHITE, bold=True)

# ---------------------------------------------------------------- content
NUMBERS = [
    ("13", "KYIV DEAD"),
    ("6.00%", "INDIA REPO"),
    ("-6K", "US PAYROLLS"),
    ("-5.01%", "KOSPI CLOSE"),
    ("41.7\u00b0C", "SYDNEY PEAK"),
    ("5-3", "SINDAROV G9"),
]

FEATURES = [
    dict(art='kyiv', pin=1, kicker='UKRAINE \u00b7 WAR', badge='13 DEAD',
         head='Kyiv holds a day of mourning for 13 killed',
         body='Flags at half-mast, entertainment cancelled, after Russian strikes on 2-3 Dec hit homes and an Obolon shopping centre.',
         why='13 civilians killed in two days of strikes on the capital.',
         src='KYIV CITY ADMIN \u00b7 REUTERS', tag='CONFIRMED'),
    dict(art='india', pin=2, kicker='INDIA \u00b7 ECONOMY', badge='6.00%',
         head='India surprises with a half-point rate hike',
         body='The Reserve Bank lifted its repo rate to 6%, double the rise most forecast, with inflation above its 6% ceiling.',
         why='Loans cost more for 1.4bn people; growth outlook raised to 7.5%.',
         src='RBI \u00b7 REUTERS', tag='OFFICIAL'),
    dict(art='hormuz', pin=3, kicker='IRAN \u00b7 STRAIT OF HORMUZ', badge='CLAIM',
         head='Iran says more tankers hit sea mines',
         body="Comes amid a US naval blockade of Iran's ports; no ship named, not independently verified.",
         why="About a fifth of the world's oil sails through this strait.",
         src='IRGC VIA AL JAZEERA \u00b7 CBS', tag='CLAIM'),
]

MEDIUM = [
    dict(art='kim', pin=4, kicker='N. KOREA \u00b7 CHINA',
         head='Kim home by train at dawn',
         body='Returns from his first state visit to China.',
         src='KCNA \u00b7 REUTERS', tag='OFFICIAL'),
    dict(art='sara', pin=5, kicker='PHILIPPINES \u00b7 POLITICS',
         head='Sara Duterte takes stand',
         body='VP testifies; defence rests, vote set for 17 Dec.',
         src='PHILSTAR \u00b7 NIKKEI', tag='CONFIRMED'),
    dict(art='riyadh', pin=6, kicker='SAUDI ARABIA \u00b7 YEMEN',
         head='Saudis down Houthi missile',
         body='Second night in a row; debris hurt four.',
         src='SPA \u00b7 GULF NEWS', tag='OFFICIAL'),
    dict(art='italy', pin=7, kicker='ITALY \u00b7 LABOUR',
         head='General strike stops trains',
         body='Grassroots unions walk out; flights hit.',
         src='TRANSPORT MINISTRY', tag='OFFICIAL'),
    dict(art='sydney', pin=8, kicker='AUSTRALIA \u00b7 WEATHER',
         head="Sydney's first big heatwave",
         body='Total fire bans; 41.7\u00b0C at Sydney Airport.',
         src='BOM \u00b7 REUTERS', tag='CONFIRMED'),
    dict(art='ai', pin=9, kicker='UNITED STATES \u00b7 TECH',
         head='AI stocks fall',
         body='WSJ: OpenAI revenue ~20% below goal; Nasdaq down 2%.',
         src='WSJ \u00b7 REUTERS', tag='CONFIRMED'),
    dict(art='kospi', pin=10, kicker='S. KOREA \u00b7 MARKETS',
         head='Kospi soars, then tumbles',
         body='Up 3% at the open, then closes down 5.01%.',
         src='YONHAP', tag='CONFIRMED'),
    dict(art='jobs', pin=11, kicker='UNITED STATES \u00b7 JOBS',
         head='US payrolls shrink 6,000',
         body='Forecast was +90,000; jobless rate 4.0%.',
         src='BLS \u00b7 CNBC', tag='OFFICIAL'),
    dict(art='cham', pin=12, kicker='UGANDA \u00b7 CULTURE',
         head='Farewell to Chameleone',
         body='Requiem mass and a free tribute concert.',
         src='MONITOR \u00b7 NTV', tag='TODAY'),
    dict(art='merc', pin=13, kicker='URUGUAY \u00b7 MERCOSUR',
         head='Mercosur in Montevideo',
         body='Milei and Lula meet amid a feud.',
         src='REUTERS \u00b7 MERCOPRESS', tag='TODAY'),
]

ALSO_ON = [
    ('PAPUA', '62 dead in Papua unrest; police blame hoax'),
    ('CHESS', 'World title Game 9; Sindarov leads 5-3'),
    ('US', 'John Bolton faces sentencing, Maryland'),
    ('S. KOREA', "Yoon's drone-case term cut to 23 yrs"),
    ('GAMBIA', 'Vote eve: Barrow seeks a 3rd term'),
    ('AUSTRALIA', 'Court: Woolworths discounts misled'),
    ('GAZA', 'UN chief alarmed as floods swamp Gaza tents'),
    ('NIGERIA', 'Suspected Boko Haram attack kills nine'),
    ('EUROPE', 'EU & France widen checks on ~670 shadow ships'),
    ('AUSTRALIA', 'Monash IVF hacked; health & bank data stolen'),
]

PINS = [
    (160, 18, 1),    # Kyiv
    (246, 54, 2),    # New Delhi
    (226, 52, 3),    # Hormuz
    (288, 24, 4),    # Pyongyang
    (290, 64, 5),    # Manila
    (208, 46, 6),    # Riyadh
    (174, 32, 7),    # Rome
    (308, 112, 8),   # Sydney
    (44, 26, 9),     # New York
    (298, 38, 10),   # Seoul
    (60, 40, 11),    # Washington
    (182, 84, 12),   # Kampala
    (84, 102, 13),   # Montevideo
]

DATE_CHECK = ("NOT 4 DECEMBER, LEFT OUT: Bitcoin's 14% plunge (3 Dec) \u00b7 Darfur drone "
              "strike (3 Dec) \u00b7 England's flu figures (3 Dec) \u00b7 Riyadh tower debris "
              "(3 Dec) \u00b7 Gaza force announced (3 Dec) \u00b7 Gonz\u00e1lez lands in Caracas "
              "(3 Dec) \u00b7 WMO El Ni\u00f1o update (3 Dec) \u00b7 Buffett dies (1 Dec) \u00b7 "
              "Villa 6-0 Fenerbahce (14 Oct)")
CREDIT = ("CONFIRMED 2+ outlets \u00b7 OFFICIAL government or court record \u00b7 CLAIM one side, "
          "unverified \u00b7 TODAY scheduled for 4 Dec \u00b7 drawings are illustrations, not photos")

TAG_COL = {'CONFIRMED': TEAL, 'OFFICIAL': SLATE, 'CLAIM': BRICK,
           'TODAY': (140, 100, 20)}

# ---------------------------------------------------------------- layout
def badge(cv, x, y, tag):
    w = text_w(tag, 1) + 10
    cv.rect(S(x), S(y), S(w), S(13), TAG_COL[tag])
    draw_text(cv, x + 5, y + 3, tag, 1, WHITE, bold=True)
    return w

def card_border(cv, x, y, w, h):
    cv.rect(S(x), S(y), S(w), S(h), WHITE)
    cv.rect(S(x), S(y), S(w), S(2), INK)
    cv.rect(S(x), S(y), S(2), S(h), INK)
    cv.rect(S(x + w - 2), S(y), S(2), S(h), INK)
    cv.rect(S(x), S(y + h - 2), S(w), S(2), INK)

def draw_feature(cv, x, y, w, h, f):
    card_border(cv, x, y, w, h)
    ART[f['art']](cv, x + 2, y + 2, w - 4, 104)
    yy = y + 112
    draw_text(cv, x + 10, yy, f['kicker'], 1, CRIMSON, bold=True)
    yy += 12
    yy = draw_para(cv, x + 10, yy, f['head'], 2, INK, w - 20, 15, bold=True)
    yy += 2
    yy = draw_para(cv, x + 10, yy, f['body'], 1, INK, w - 20, 10)
    yy += 4
    # WHY IT MATTERS box (cream fill, hairline border — no edge stripe)
    why_h = 34
    cv.rect(S(x + 8), S(yy), S(w - 16), S(why_h), CREAM)
    cv.rect(S(x + 8), S(yy), S(w - 16), S(1), RULE)
    cv.rect(S(x + 8), S(yy + why_h - 1), S(w - 16), S(1), RULE)
    cv.rect(S(x + 8), S(yy), S(1), S(why_h), RULE)
    cv.rect(S(x + w - 9), S(yy), S(1), S(why_h), RULE)
    draw_text(cv, x + 16, yy + 4, 'WHY IT MATTERS', 1, CRIMSON, bold=True)
    draw_para(cv, x + 16, yy + 15, f['why'], 1, INK, w - 32, 9)
    # source + badge
    sy = y + h - 18
    draw_text(cv, x + 10, sy, f['src'], 1, GREY)
    bw = badge(cv, x + w - 10 - (text_w(f['tag'], 1) + 10), sy - 3, f['tag'])
    return yy

def draw_medium(cv, x, y, w, h, m):
    card_border(cv, x, y, w, h)
    ART[m['art']](cv, x + 2, y + 2, w - 4, 58)
    yy = y + 66
    draw_text(cv, x + 8, yy, m['kicker'], 1, CRIMSON, bold=True)
    yy += 11
    yy = draw_para(cv, x + 8, yy, m['head'], 2, INK, w - 16, 14, bold=True)
    yy += 1
    yy = draw_para(cv, x + 8, yy, m['body'], 1, INK, w - 16, 9)
    sy = y + h - 15
    draw_text(cv, x + 8, sy, m['src'], 1, GREY)
    badge(cv, x + w - 8 - (text_w(m['tag'], 1) + 10), sy - 3, m['tag'])

def render():
    cv = Canvas(W * SS, H * SS, PAPER)
    # ---- masthead (crimson, full bleed)
    cv.rect(0, 0, W * SS, S(148), CRIMSON)
    cv.rect(0, S(146), W * SS, S(2), GOLD)
    draw_text(cv, 20, 12, 'THE WORLD IN ONE DAY', 1, GOLD, bold=True)
    draw_text(cv, W - 20 - text_w('23 STORIES \u00b7 6 CONTINENTS \u00b7 TIMES UTC', 1),
              12, '23 STORIES \u00b7 6 CONTINENTS \u00b7 TIMES UTC', 1, GOLD, bold=True)
    date = 'Friday 4 December 2026'
    draw_text(cv, (W - text_w(date, 6)) // 2, 32, date, 6, WHITE, bold=True)
    cv.rect(S(120), S(92), S(W - 240), S(2), GOLD)
    sub = 'Kyiv mourns 13 \u00b7 India hikes to 6.00% \u00b7 Hormuz mine claim \u00b7 Sara takes the stand'
    draw_text(cv, (W - text_w(sub, 1)) // 2, 104, sub, 1, WHITE)
    draw_text(cv, (W - text_w('EVERY STORY HAPPENED, WAS FIRST REPORTED, OR WAS LIVE ON FRIDAY 4 DECEMBER 2026', 1)) // 2,
              122, 'EVERY STORY HAPPENED, WAS FIRST REPORTED, OR WAS LIVE ON FRIDAY 4 DECEMBER 2026',
              1, GOLD)
    # ---- numbers strip
    ny, nh = 156, 56
    cw = (W - 40) // 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = 20 + i * cw
        cv.rect(S(x), S(ny), S(cw - 4), S(nh), WHITE)
        cv.rect(S(x), S(ny), S(cw - 4), S(1), RULE)
        cv.rect(S(x), S(ny + nh - 1), S(cw - 4), S(1), RULE)
        cv.rect(S(x), S(ny), S(1), S(nh), RULE)
        cv.rect(S(x + cw - 5), S(ny), S(1), S(nh), RULE)
        draw_text(cv, x + (cw - 4 - text_w(num, 3)) // 2, ny + 6, num, 3, CRIMSON, bold=True)
        draw_text(cv, x + (cw - 4 - text_w(lab, 1)) // 2, ny + 38, lab, 1, GREY, bold=True)
    # ---- features
    fy, fh, fw = 220, 248, 320
    for i, f in enumerate(FEATURES):
        draw_feature(cv, 20 + i * (fw + 12), fy, fw, fh, f)
    # ---- medium rows
    my, mh, mw = 476, 148, 190
    for r in range(2):
        for c in range(5):
            m = MEDIUM[r * 5 + c]
            draw_medium(cv, 20 + c * (mw + 8), my + r * (mh + 8), mw, mh, m)
    # ---- bottom: ALSO-ON (left) + map (right)
    by, bh = 788, 158
    ax, aw = 20, 620
    cv.rect(S(ax), S(by), S(aw), S(bh), WHITE)
    cv.rect(S(ax), S(by), S(aw), S(2), INK)
    draw_text(cv, ax + 10, by + 8, 'ALSO ON FRIDAY 4 DECEMBER \u00b7 10 MORE', 1, CRIMSON, bold=True)
    for i, (kick, head) in enumerate(ALSO_ON):
        col, row = i // 5, i % 5
        ix = ax + 10 + col * 305
        iy = by + 28 + row * 25
        draw_text(cv, ix, iy, kick, 1, CRIMSON, bold=True)
        draw_text(cv, ix, iy + 11, head, 1, INK)
    mx, mw2 = 652, 352
    cv.rect(S(mx), S(by), S(mw2), S(bh), WHITE)
    cv.rect(S(mx), S(by), S(mw2), S(2), INK)
    draw_text(cv, mx + 10, by + 8, 'WHERE IT HAPPENED \u00b7 PINS 1-13', 1, CRIMSON, bold=True)
    draw_map(cv, mx + 6, by + 26, mw2 - 12, bh - 32, PINS)
    # ---- footer DATE CHECK
    fy2 = 954
    cv.rect(0, S(fy2), W * SS, S(46), CRIMSON)
    draw_text(cv, 20, fy2 + 5, 'DATE CHECK', 1, GOLD, bold=True)
    draw_para(cv, 20, fy2 + 18, DATE_CHECK, 1, WHITE, W - 40, 10)
    draw_text(cv, 20, 1006, CREDIT, 1, GREY)
    return cv

def main():
    big = render()
    small = downsample(big)
    data = png_bytes(small)
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    os.chmod(path, 0o644)
    print('wrote %s (%d bytes)' % (path, len(data)))

if __name__ == '__main__':
    main()
