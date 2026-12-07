#!/usr/bin/env python3
"""News Image — 6 December 2026.

Draws a dense 25-panel news collage (1024x1024 PNG) with the Python
standard library only: a hand-written 5x7 bitmap font, a small raster
canvas, and a pure-stdlib PNG encoder. No network, no randomness, no
time dependence: two runs write byte-identical files.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font, written fresh for this entry. Each glyph is 7 rows
# of 5 characters ('#' = ink, '.' = empty).
FONT = {
    'A': ("#####", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '*': (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    '=': (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '·': (".....", ".....", ".....", ".##..", ".....", ".....", "....."),
    '|': ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
}

# ------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:(y1 and (yy * self.w + x1) * 3)] = c * (x1 - x0)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(thick):
                for b in range(thick):
                    self.set(x0 + a, y0 + b, c)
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
                if fill and d <= r * r:
                    self.set(xx, yy, c)
                elif not fill and r * r - 2 * r <= d <= r * r:
                    self.set(xx, yy, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    t = (yy - ay) / (by - ay)
                    xs.append(ax + t * (bx - ax))
            if len(xs) >= 2:
                a, b = int(min(xs)), int(max(xs))
                self.rect(a, yy, b - a + 1, 1, c)

    def burst(self, cx, cy, r, c, spikes=10):
        import math
        pts = []
        for i in range(spikes * 2):
            ang = math.pi * i / spikes
            rr = r if i % 2 == 0 else r * 0.45
            pts.append((cx + int(rr * math.cos(ang)),
                        cy + int(rr * math.sin(ang))))
        for i in range(len(pts)):
            a = pts[i]
            b = pts[(i + 1) % len(pts)]
            self.triangle([(cx, cy), a, b], c)

    # ---------------------------------------------------------- text
    def glyph(self, x, y, ch, scale, c):
        g = FONT.get(ch.upper(), FONT['?'])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '#':
                    self.rect(x + col * scale, y + r * scale,
                              scale, scale, c)

    def text_w(self, s, scale):
        return len(s) * (6 * scale - 1)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            if ch == ' ':
                cx += 6 * scale - 1
                continue
            self.glyph(cx, y, ch, scale, c)
            cx += 6 * scale - 1
        return cx

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns list of lines."""
        per = max(1, max_w // (6 * scale - 1))
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            if not cur:
                cur = wd
            elif len(cur) + 1 + len(wd) <= per:
                cur += ' ' + wd
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# -------------------------------------------------------------- colors
PAPER = bytes((247, 243, 234))
INK = bytes((26, 26, 26))
NAVY = bytes((18, 38, 63))
WHITE = bytes((255, 255, 255))
RED = bytes((179, 38, 30))
GOLD = bytes((201, 162, 39))
GREY = bytes((90, 90, 90))
LIGHT = bytes((233, 228, 218))

CAT = {
    'MIDDLE EAST': bytes((142, 47, 47)),
    'GAZA': bytes((142, 47, 47)),
    'SAUDI ARABIA': bytes((30, 90, 60)),
    'HORMUZ': bytes((18, 70, 110)),
    'ELECTION': bytes((31, 78, 121)),
    'ISRAEL': bytes((31, 78, 121)),
    'USA': bytes((31, 78, 121)),
    'PAKISTAN': bytes((120, 60, 20)),
    'UKRAINE': bytes((60, 90, 140)),
    'ECUADOR': bytes((20, 110, 90)),
    'UK': bytes((90, 40, 90)),
    'AUSTRALIA': bytes((180, 110, 20)),
    'FRANCE': bytes((40, 60, 140)),
    'LEBANON': bytes((140, 40, 60)),
    'VENEZUELA': bytes((160, 90, 20)),
    'CONGO': bytes((70, 100, 40)),
    'TECH': bytes((14, 107, 107)),
    'SPORT': bytes((107, 79, 161)),
    'SENEGAL': bytes((40, 120, 80)),
    'IRAN': bytes((120, 40, 80)),
    'TRADE': bytes((90, 90, 40)),
    'UAE': bytes((30, 90, 60)),
    'NEW ZEALAND': bytes((20, 90, 120)),
}


def cat_color(cat):
    for k, v in CAT.items():
        if k in cat:
            return v
    return bytes((80, 80, 80))


# ------------------------------------------------------------- stories
# (category, title, body, icon)
HERO = [
    ("GAZA · MIDDLE EAST",
     "HAMAS MILITARY CHIEF KILLED",
     "Nafez Sabih killed in an overnight Israeli strike on Gaza City.",
     "burst"),
    ("RIYADH · SAUDI ARABIA",
     "HOUTHI DRONE HITS FAISALIAH TOWER",
     "Drone hits Faisaliah Tower in Riyadh. No injuries. Houthis "
     "claim it.",
     "tower"),
    ("STRAIT OF HORMUZ",
     "F-16 DOWNED BY OWN SIDE, US SAYS",
     "Another US aircraft downed the F-16 near Hormuz. Pilot rescued.",
     "jet"),
]

WIDE = [
    ("GAMBIA · ELECTION",
     "BARROW WINS THIRD TERM",
     "Barrow re-elected with 309,774 votes (39.25%), beating Darboe "
     "(34.50%). Darboe concedes. Turnout 68.8%.",
     "ballot"),
    ("ISRAEL · POLITICS",
     "EISENKOT SAYS HE HAS FORMED A GOVERNMENT",
     "Eisenkot tells Herzog he has built a coalition, hours before "
     "the midnight deadline. A Knesset vote comes next.",
     "flag"),
]

SMALL = [
    ("USA · POLITICS", "SCHUMER TO RETIRE IN 2028",
     "Schumer will not run in 2028, ending a 50-year career.",
     "capitol"),
    ("PAKISTAN · MINING", "REKO DIQ MINE SHUT",
     "Barrick halts Reko Diq work after eight hostages killed.",
     "mine"),
    ("UKRAINE · WAR", "12 DEAD, KANIV DAM HIT",
     "Strikes kill 12 in Ukraine; Kyiv and the Kaniv dam hit.",
     "burst"),
    ("ECUADOR · WEATHER", "FLOODS KILL 1, 3 MISSING",
     "Floods hit Ecuador's coast: one dead, three missing.",
     "wave"),
    ("UK · MIGRATION", "CHANNEL: 2 ARRESTED",
     "Two held over a girl's death in a Channel crossing.",
     "wave"),
    ("AUSTRALIA · NATURE", "SHARK KILLS SURFER",
     "A surfer in his 20s dies in a shark attack in NSW.",
     "fin"),
    ("AUSTRALIA · TECH", "1.5M ACCOUNTS AXED",
     "Meta deleted 1.5m accounts in year one of the under-16 ban.",
     "phone"),
    ("FRANCE · EUROPE", "VISAS FOR RUSSIANS HALVED",
     "Paris to halve Russian visas in 2027.",
     "card"),
    ("LEBANON · POLITICS", "HEZBOLLAH DEFENDS ITSELF",
     "Hezbollah launches a campaign to defend its existence.",
     "mega"),
    ("VENEZUELA", "MACHADO CONVOY STONED",
     "Machado's convoy is stoned in Venezuela. No one is hurt.",
     "car"),
    ("CONGO · CONFLICT", "FIGHTING NEARS UVIRA",
     "Fighting nears Uvira; families flee to Burundi.",
     "mount"),
    ("TECH · MARKETS", "NVIDIA DELAYS FILING",
     "Nvidia delays its filing as it probes Taiwan deliveries.",
     "chip"),
    ("SPORT · FORMULA 1", "VERSTAPPEN WINS FINALE",
     "Verstappen wins the Abu Dhabi GP finale.",
     "flag"),
    ("SENEGAL · MOURNING", "FAYE VISITS BARGNY",
     "Faye visits Bargny families after the boat disaster.",
     "heart"),
    ("IRAN · SOCIETY", "WOMEN GET BIKE LICENCES",
     "Iran lets women get motorcycle licences, with hijab rules.",
     "bike"),
    ("FRANCE · BUDGET", "BUDGET SHOWDOWN MONDAY",
     "Budget presser Monday as the RN weighs censure.",
     "doc"),
    ("TRADE · AMERICAS", "MERCOSUR WARNS THE EU",
     "Mercosur warns the EU over restrictive trade measures.",
     "globe"),
    ("USA · VISAS", "H-1B AND PERM AUDIT",
     "US to audit H-1B and PERM visas for fraud.",
     "doc"),
    ("UAE · UK", "BRITON FREED IN DUBAI",
     "Cornelius, 72, freed after 18 years detained in Dubai.",
     "sun"),
    ("NEW ZEALAND · VOTE", "LABOUR WINS RECOUNT",
     "Labour wins a second recount after last month's election.",
     "ballot"),
]

TICKER = [
    "MARKETS - CLOSE 6 DEC: S&P 500 7,297 -1.5% | NASDAQ 24,187 -2.4% | NIKKEI 59,945 -2.7%",
    "DAX 25,917 +0.4% | FTSE 10,976 +0.5% | CAC 8,347 -0.2% | ETH 1,393 -1.6% | SOL 58.93 +1.8%",
    "HANG SENG 22,273 -1.2% | BRENT $91.63 -1.4% | GOLD $3,783 +0.3% | BTC $43,793 -2.9%",
]


# -------------------------------------------------------------- icons
def draw_icon(cv, kind, x, y, s, c):
    """Tiny white glyph inside a category-coloured box, s = box size."""
    if kind == 'burst':
        cv.burst(x + s // 2, y + s // 2, s // 2 - 1, c, 8)
    elif kind == 'tower':
        cv.rect(x + s // 2 - 2, y + 2, 4, s - 4, c)
        cv.circle(x + s // 2, y + 3, 3, c)
        cv.rect(x + 2, y + s - 4, s - 4, 2, c)
    elif kind == 'jet':
        cv.triangle([(x + 2, y + s // 2), (x + s - 2, y + 3),
                     (x + s - 2, y + s - 4)], c)
        cv.rect(x + 2, y + s // 2 - 1, s // 2, 2, c)
    elif kind == 'ballot':
        cv.rect(x + 2, y + 4, s - 4, s - 6, c)
        cv.line(x + 4, y + s // 2, x + s // 2 - 1, y + s - 4, c, 2)
        cv.line(x + s // 2 - 1, y + s - 4, x + s - 4, y + 4, c, 2)
    elif kind == 'flag':
        cv.vline(x + 4, y + 2, s - 4, c)
        cv.triangle([(x + 4, y + 2), (x + s - 3, y + 5),
                     (x + 4, y + 9)], c)
    elif kind == 'capitol':
        cv.rect(x + 2, y + s - 5, s - 4, 3, c)
        cv.triangle([(x + 1, y + 5), (x + s // 2, y + 1),
                     (x + s - 1, y + 5)], c)
        for i in range(3):
            cv.vline(x + 4 + i * 6, y + 6, s - 11, c)
    elif kind == 'mine':
        cv.triangle([(x + 2, y + s - 3), (x + s // 2, y + 3),
                     (x + s - 2, y + s - 3)], c)
        cv.circle(x + s // 2, y + s // 2 + 2, 2, PAPER)
    elif kind == 'wave':
        for k in range(3):
            yy = y + 4 + k * 6
            cv.line(x + 2, yy, x + s // 2, yy + 3, c, 2)
            cv.line(x + s // 2, yy + 3, x + s - 2, yy, c, 2)
    elif kind == 'fin':
        cv.triangle([(x + 2, y + s - 3), (x + s // 2, y + 2),
                     (x + s - 4, y + s - 3)], c)
        cv.rect(x + 2, y + s - 3, s - 4, 2, c)
    elif kind == 'phone':
        cv.rect(x + 5, y + 2, s - 10, s - 4, c)
        cv.rect(x + 7, y + 4, s - 14, s - 10, PAPER)
        cv.rect(x + s // 2 - 1, y + s - 4, 2, 2, PAPER)
    elif kind == 'card':
        cv.rect(x + 2, y + 4, s - 4, s - 8, c)
        cv.rect(x + 2, y + 7, s - 4, 3, PAPER)
    elif kind == 'mega':
        cv.triangle([(x + 2, y + 4), (x + s - 2, y + s // 2),
                     (x + 2, y + s - 6)], c)
        cv.rect(x + 2, y + s - 5, s - 4, 2, c)
    elif kind == 'car':
        cv.rect(x + 2, y + s // 2, s - 4, s // 3, c)
        cv.rect(x + 5, y + 4, s - 10, s // 2 - 2, c)
        cv.circle(x + 6, y + s - 4, 2, c)
        cv.circle(x + s - 6, y + s - 4, 2, c)
    elif kind == 'mount':
        cv.triangle([(x + 1, y + s - 3), (x + s // 3, y + 4),
                     (x + s * 2 // 3, y + s - 3)], c)
        cv.triangle([(x + s // 3, y + s - 3), (x + s * 2 // 3, y + 2),
                     (x + s - 1, y + s - 3)], c)
    elif kind == 'chip':
        cv.rect(x + 5, y + 5, s - 10, s - 10, c)
        cv.rect(x + 8, y + 8, s - 16, s - 16, PAPER)
        for i in range(3):
            cv.hline(x + 2, y + 7 + i * 4, 3, c)
            cv.hline(x + s - 5, y + 7 + i * 4, 3, c)
    elif kind == 'heart':
        cv.circle(x + 6, y + 6, 4, c)
        cv.circle(x + s - 6, y + 6, 4, c)
        cv.triangle([(x + 2, y + 7), (x + s - 2, y + 7),
                     (x + s // 2, y + s - 3)], c)
    elif kind == 'bike':
        cv.circle(x + 5, y + s - 6, 4, c)
        cv.circle(x + s - 5, y + s - 6, 4, c)
        cv.line(x + 5, y + s - 6, x + s // 2, y + 4, c, 2)
        cv.line(x + s - 5, y + s - 6, x + s // 2, y + 4, c, 2)
    elif kind == 'doc':
        cv.rect(x + 4, y + 2, s - 8, s - 4, c)
        for k in range(3):
            cv.hline(x + 7, y + 6 + k * 4, s - 14, PAPER)
    elif kind == 'globe':
        cv.circle(x + s // 2, y + s // 2, s // 2 - 2, c)
        cv.hline(x + 3, y + s // 2, s - 6, PAPER)
        cv.vline(x + s // 2, y + 3, s - 6, PAPER)
    elif kind == 'sun':
        cv.circle(x + s // 2, y + s // 2, 5, c)
        for a in range(8):
            import math
            ang = math.pi * a / 4
            x0 = x + s // 2 + int(7 * math.cos(ang))
            y0 = y + s // 2 + int(7 * math.sin(ang))
            x1 = x + s // 2 + int(9 * math.cos(ang))
            y1 = y + s // 2 + int(9 * math.sin(ang))
            cv.line(x0, y0, x1, y1, c, 1)
    else:
        cv.circle(x + s // 2, y + s // 2, s // 2 - 2, c)


# -------------------------------------------------------------- panels
def panel(cv, x, y, w, h, cat, title, body, icon, hero=False, wide=False):
    cc = cat_color(cat)
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 2, cc)
    cv.rect(x, y, 2, h, cc)
    cv.rect(x + w - 2, y, 2, h, cc)
    cv.rect(x, y + h - 2, w, 2, cc)
    band = 26 if hero else 22
    cv.rect(x + 2, y + 2, w - 4, band, cc)
    # icon box at right of the band
    isz = band - 6
    draw_icon(cv, icon, x + w - isz - 5, y + 5, isz, WHITE)
    cv.text(x + 10, y + 2 + (band - 14) // 2, cat, 2, WHITE)
    ty = y + band + 6
    tscale = 3 if hero else 2
    tpitch = 7 * tscale + (3 if hero else 1)
    maxw = w - 20
    tlines = cv.wrap(title, tscale, maxw)[:2]
    for i, ln in enumerate(tlines):
        cv.text(x + 10, ty + i * tpitch, ln, tscale, INK)
    by = ty + len(tlines) * tpitch + 3
    blines = cv.wrap(body, 2, maxw)
    # body lines that fit inside the panel: last glyph row must end
    # at least 2px above the panel's bottom border
    room = (y + h - 2) - by
    max_body = (room - 14) // 15 + 1 if room >= 14 else 0
    max_body = max(0, max_body)
    for i, ln in enumerate(blines[:max_body]):
        cv.text(x + 10, by + i * 15, ln, 2, bytes((60, 60, 60)))
    return by + len(blines[:max_body]) * 15


def hero_scene(cv, x, y, w, h, icon):
    """Simple geometric scene strip at the bottom of a hero panel."""
    cv.rect(x, y, w, h, bytes((232, 226, 212)))
    if icon == 'burst':
        cv.rect(x, y + h - 14, w, 14, bytes((60, 60, 66)))
        for bx in range(6):
            bw = w // 6
            bh = 8 + ((bx * 37) % 12)
            cv.rect(x + bx * bw + 3, y + h - 14 - bh + 4, bw - 6, bh,
                    bytes((40, 40, 46)))
        cv.burst(x + w // 2, y + h // 2 - 2, 15, bytes((220, 120, 30)), 10)
        cv.burst(x + w // 2, y + h // 2 - 2, 8, bytes((240, 200, 60)), 8)
    elif icon == 'tower':
        cv.rect(x + w // 2 - 10, y + 6, 20, h - 6, bytes((40, 60, 90)))
        cv.circle(x + w // 2, y + 6, 8, bytes((40, 60, 90)))
        cv.triangle([(x + w // 2 - 6, y + h - 12),
                     (x + w // 2 + 6, y + h - 12),
                     (x + w // 2, y + h - 24)], bytes((240, 170, 40)))
        for bx in (x + 14, x + w - 46):
            cv.rect(bx, y + h - 18, 32, 18, bytes((90, 100, 115)))
    else:  # jet
        cv.rect(x, y + h - 12, w, 12, bytes((70, 120, 160)))
        for k in range(2):
            yy = y + h - 10 + k * 5
            cv.line(x + 6, yy, x + w // 3, yy + 2, WHITE, 2)
            cv.line(x + w // 3, yy + 2, x + w // 2, yy, WHITE, 2)
        cv.triangle([(x + 20, y + h // 2 + 2), (x + w - 30, y + 6),
                     (x + w - 30, y + h - 16)], bytes((60, 70, 85)))
        cv.triangle([(x + w // 2, y + h // 2 - 2), (x + w - 60, y + 10),
                     (x + w - 60, y + h // 2 - 2)], bytes((90, 100, 115)))


# --------------------------------------------------------------- build
def build():
    cv = Canvas(W, H, PAPER)
    # header
    cv.rect(0, 0, W, 68, NAVY)
    cv.rect(0, 68, W, 4, RED)
    cv.text(16, 14, "THE WORLD TODAY", 4, WHITE)
    cv.text(16, 46, "SUNDAY  -  6 DECEMBER 2026", 2, GOLD)
    cv.text(W - 16 - cv.text_w("25 STORIES, ONE DAY", 2), 14,
            "25 STORIES, ONE DAY", 2, WHITE)
    cv.text(W - 16 - cv.text_w("EVERY STORY VERIFIED", 2), 46,
            "EVERY STORY VERIFIED", 2, GOLD)
    # hero row: 3 panels
    hx, hy, hw, hh = 8, 76, 326, 180
    for i, (cat, title, body, icon) in enumerate(HERO):
        x = hx + i * (hw + 8)
        end = panel(cv, x, hy, hw, hh, cat, title, body, icon, hero=True)
        scene_h = 40
        hero_scene(cv, x + 6, hy + hh - scene_h - 6, hw - 12, scene_h, icon)
    # wide row: 2 panels
    wy, wh = 264, 96
    for i, (cat, title, body, icon) in enumerate(WIDE):
        x = 8 + i * (498 + 8)
        panel(cv, x, wy, 498, wh, cat, title, body, icon, wide=True)
    # small rows: 5 rows x 4 panels
    sw, sh = 244, 108
    sy = 368
    for r in range(5):
        for c in range(4):
            idx = r * 4 + c
            cat, title, body, icon = SMALL[idx]
            x = 8 + c * (sw + 8)
            y = sy + r * (sh + 8)
            panel(cv, x, y, sw, sh, cat, title, body, icon)
    # ticker
    ty = 948
    cv.rect(0, ty, W, H - ty, NAVY)
    cv.rect(0, ty, W, 3, RED)
    for i, line in enumerate(TICKER):
        cv.text(10, ty + 10 + i * 17, line, 2, WHITE)
    return cv


# ------------------------------------------------------------ png out
def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


def check_fit():
    """Warn (stderr) if any text would overflow its panel or the ticker."""
    import sys
    cv = Canvas(1, 1, PAPER)
    problems = []
    for cat, title, body, _ in HERO:
        if len(cv.wrap(title, 3, 306)) > 2:
            problems.append(f"hero title too long: {title}")
        if len(cv.wrap(body, 2, 306)) > 3:
            problems.append(f"hero body too long: {body}")
    for cat, title, body, _ in WIDE:
        if len(cv.wrap(title, 2, 478)) > 2:
            problems.append(f"wide title too long: {title}")
        if len(cv.wrap(body, 2, 478)) > 3:
            problems.append(f"wide body too long: {body}")
    for cat, title, body, _ in SMALL:
        if len(cv.wrap(title, 2, 224)) > 2:
            problems.append(f"small title too long: {title}")
        if len(cv.wrap(body, 2, 224)) > 3:
            problems.append(f"small body too long: {body}")
    for line in TICKER:
        if cv.text_w(line, 2) > 1004:
            problems.append(f"ticker too wide: {line}")
    for p in problems:
        print("FIT WARNING:", p, file=sys.stderr)
    return problems


def main():
    check_fit()
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    cv = build()
    n = write_png(cv, os.path.join(out, 'entry.png'))
    print(f"wrote entry.png ({n} bytes)")


if __name__ == '__main__':
    main()
