"""Draws every picture in the test as console data. No outside pictures are used.

A picture is 40 blocks by 96 rows (a row is two TV lines), with two colours for each row, and
two sprites that sharpen the nearest scarecrow. Rows are stored bottom first.
"""
from PIL import Image, ImageDraw
import random

ROWS, HORIZON = 96, 52
ACROSS, DOWN = 60, 44      # one square away: pixels to the side, rows below the horizon
S = 8                      # drawn this much bigger, then shrunk


def canvas():
    im = Image.new("L", (160 * S // 2, ROWS * S), 0)
    return im, ImageDraw.Draw(im)


def P(x, r):               # screen pixel and row, to the big drawing
    return (x * S / 2, r * S)


def shrink(im, wide, need=0.45):
    small = im.resize((wide, ROWS), Image.BOX)
    return [[small.getpixel((x, r)) >= 255 * need for x in range(wide)] for r in range(ROWS)]


def pf_bytes(bits):
    """40 blocks a row, to the six playfield bytes, bottom row first, one column after another."""
    cols = [bytearray(ROWS) for _ in range(6)]
    for r in range(ROWS):
        for half in range(2):
            b = bits[r][half * 20:half * 20 + 20]
            v0 = sum(1 << (4 + i) for i in range(4) if b[i])
            v1 = sum(1 << (7 - i) for i in range(8) if b[4 + i])
            v2 = sum(1 << i for i in range(8) if b[12 + i])
            for k, v in enumerate((v0, v1, v2)):
                cols[half * 3 + k][ROWS - 1 - r] = v
    return b"".join(bytes(c) for c in cols)


def scarecrow(d, cx, top, tall, arms_only=False, eyes=False, lean=False):
    """A hat, a sack head, a coat on a pole and two ragged sleeves. u: across, v: down, in heights.
    lean: for far ones in wide blocks, with less on the arms so that they still read as arms."""
    def p(u, v):
        return P(cx + u * tall * 2 / 1.71, top + v * tall)
    for side in (-1, 1):
        if lean:
            d.polygon([p(0, .25), p(side * .37, .23), p(side * .38, .36), p(side * .30, .285), p(0, .30)], fill=255)
        else:                                           # sleeves, hanging in rags
            d.polygon([p(side * .02, .25), p(side * .36, .225), p(side * .385, .26), p(side * .37, .40), p(side * .335, .30),
                       p(side * .30, .43), p(side * .26, .30), p(side * .21, .37), p(side * .16, .30), p(side * .02, .33)], fill=255)
    if arms_only:
        return
    if lean:                                            # whole blocks, or the thin parts vanish
        mid = int(cx // 4) * 4 + 2
        def post(blocks, v0, v1):
            d.rectangle([P(mid - blocks * 2 + .3, top + v0 * tall), P(mid + blocks * 2 - .3, top + v1 * tall)], fill=255)
        post(1, 0, 1.0)
        post(3, .085, .085 + 1.01 / tall)
        if tall > 30:
            post(3, .27, .55)
        return
    d.polygon([p(-.12, .095), p(.13, .08), p(.13, .10), p(-.12, .118)], fill=255)          # brim
    d.polygon([p(-.06, .10), p(-.045, .005), p(.02, -.01), p(.065, .095)], fill=255)       # crown
    d.ellipse([p(-.062, .08), p(.062, .205)], fill=255)                                    # head
    d.rectangle([p(-.02, .19), p(.02, .24)], fill=255)
    d.polygon([p(-.08, .23), p(.08, .23), p(.115, .56), p(.08, .63), p(.05, .57), p(.015, .66), p(-.03, .58), p(-.07, .65), p(-.115, .54)], fill=255)
    d.rectangle([p(-.018, .55), p(.018, 1.0)], fill=255)                                   # pole
    if eyes:
        for u in (-.03, .03):
            d.ellipse([p(u - .013, .125), p(u + .013, .15)], fill=0)


TALL = 84                  # rows, one square away: they stand over you


def base(d):
    return HORIZON + DOWN / d


def figure(depth, side, arms_only):
    im, d = canvas()
    tall = TALL / depth
    scarecrow(d, 80 + side * ACROSS / depth, base(depth) - tall, tall, arms_only, lean=not arms_only)
    bits = shrink(im, 40, 0.42 if depth < 3 else 0.36)
    return pf_bytes(bits)


def detail(depth):
    """The nearest scarecrow's head and coat: two sprites side by side, 16 dots across."""
    im, d = canvas()
    tall, dot = TALL / depth, 2 if depth == 1 else 1
    scarecrow(d, 80, base(depth) - tall, tall, eyes=depth == 1)
    box = im.crop((int((80 - 8 * dot) * S / 2), 0, int((80 + 8 * dot) * S / 2), ROWS * S)).resize((16, ROWS), Image.BOX)
    g = [bytearray(ROWS), bytearray(ROWS)]
    for r in range(ROWS):
        for x in range(16):
            if box.getpixel((x, r)) >= 112:
                g[x >> 3][ROWS - 1 - r] |= 128 >> (x & 7)
    return bytes(g[0]) + bytes(g[1])


def land(d, seed):
    """A low line of far trees, and stubble that gets coarser towards you."""
    rnd = random.Random(seed)
    x = 0
    while x < 160:
        w = rnd.choice((4, 8, 8, 12))
        d.rectangle([P(x, HORIZON - rnd.choice((0, 1, 1, 2))), P(x + w, HORIZON + 1)], fill=255)
        x += w
    for r in range(HORIZON + 5, ROWS, 1):
        step = (r - HORIZON) / DOWN
        if rnd.random() < .5:
            for _ in range(rnd.randint(1, 3)):
                x = rnd.randrange(40) * 4
                d.rectangle([P(x, r), P(x + (4 if step < .5 else 8), r + (1 if step < .6 else 2))], fill=255)


def fence(d, dist):
    for h, t in ((.42, .06), (.70, .06)):
        y = HORIZON + DOWN * h / dist
        d.rectangle([P(0, y), P(160, y + max(1, DOWN * t / dist))], fill=255)
    for k in range(-9, 9):
        x = 80 + (k + .5) * ACROSS / dist
        w = max(4, 9 / dist)
        d.rectangle([P(x - w / 2, HORIZON + DOWN * .30 / dist), P(x + w / 2, HORIZON + DOWN / dist)], fill=255)


def ground(facing, dist, across=3):
    im, d = canvas()
    land(d, facing)
    if facing == 0:                                    # north: the farmhouse
        k, x = 1 / dist, 80 + ACROSS * (3 - across) / dist
        up = HORIZON - DOWN * 1.55 * k
        floor = HORIZON + DOWN * k
        w = 78 * k
        d.rectangle([P(x - w, HORIZON - DOWN * .75 * k), P(x + w, floor)], fill=255)
        d.polygon([P(x - w * 1.12, HORIZON - DOWN * .72 * k), P(x - w * .7, up), P(x + w * .7, up), P(x + w * 1.12, HORIZON - DOWN * .72 * k)], fill=255)
        d.rectangle([P(x + w * .35, up - DOWN * .35 * k), P(x + w * .52, up + 1)], fill=255)
        for side in (-.62, .62):                       # two windows and a door, pale
            d.rectangle([P(x + (side - .15) * w, HORIZON - DOWN * .45 * k), P(x + (side + .15) * w, HORIZON - DOWN * .05 * k)], fill=0)
            d.rectangle([P(x + (side - .02) * w, HORIZON - DOWN * .45 * k), P(x + (side + .02) * w, HORIZON - DOWN * .05 * k)], fill=255)
        if dist < 5:
            d.rectangle([P(x - .17 * w, HORIZON - DOWN * .45 * k), P(x + .17 * w, floor)], fill=0)
            d.rectangle([P(x - .11 * w, HORIZON - DOWN * .36 * k), P(x + .11 * w, floor)], fill=255)
    else:
        fence(d, dist)
        if facing == 1:                                # east: a church
            d.rectangle([P(108, 40), P(124, HORIZON)], fill=255)
            d.polygon([P(108, 41), P(114, 24), P(120, 41)], fill=255)
            d.rectangle([P(120, 45), P(140, HORIZON)], fill=255)
        if facing == 2:                                # south: the road, with its poles
            for x, t in ((28, 26), (64, 34), (88, 39)):
                d.rectangle([P(x, t), P(x + 4, HORIZON)], fill=255)
                d.rectangle([P(x - 8, t + 2), P(x + 12, t + 3)], fill=255)
        if facing == 3:                                # west: a dead tree
            d.rectangle([P(48, 28), P(56, HORIZON)], fill=255)
            for a, b, c, e in ((50, 38, 32, 26), (52, 34, 72, 22), (34, 29, 24, 28), (66, 26, 80, 27), (52, 30, 52, 18)):
                d.line([P(a, b), P(c, e)], fill=255, width=S * 2)
    return pf_bytes(shrink(im, 40, .5))


def rows(stops):
    """Colours down the screen, as [first row, colour]; returned bottom first."""
    out, c = [], 0
    at = dict(stops)
    for r in range(ROWS):
        c = at.get(r, c)
        out.append(c)
    return bytes(out[::-1])


# Night mist: black overhead, a last blue, pale at the horizon, bare earth, black at your feet
PAPER = rows([(0, 0x00), (10, 0x90), (22, 0xA0), (30, 0x02), (38, 0x04), (45, 0x06), (55, 0x04), (61, 0x02), (70, 0xF0), (86, 0x00)])
INK = rows([(0, 0x00), (86, 0x02)])
# The same place when it is close and you can't see it
THICK_PAPER = rows([(0, 0x02), (10, 0x04), (36, 0x06), (60, 0x04), (80, 0x02)])
THICK_INK = rows([(0, 0x00), (30, 0x02), (80, 0x00)])

FONT = {
    "M": "10001 11011 10101 10001 10001 10001 10001", "A": "01110 10001 10001 11111 10001 10001 10001",
    "W": "10001 10001 10001 10001 10101 11011 10001", "K": "10001 10010 10100 11000 10100 10010 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111", "N": "10001 11001 10101 10101 10011 10001 10001"}
SMALL = {"H": "101 101 111 101 101", "O": "111 101 101 101 111", "L": "100 100 100 100 111", "D": "110 101 101 101 110",
         "F": "111 100 110 100 100", "I": "111 010 010 010 111", "R": "110 101 110 101 101", "E": "111 100 110 100 111", " ": "000 000 000 000 000",
         "Y": "101 101 010 010 010", "U": "101 101 101 101 111", "G": "111 100 101 101 111", "T": "111 010 010 010 010", "N": "110 101 101 101 101",
         "A": "010 101 111 101 101", "K": "101 101 110 101 101", "!": "010 010 010 000 010"}


def write(bits, words, row, tall, font=SMALL, wide=3):
    x = (40 - (len(words) * (wide + 1) - 1)) // 2
    for ch in words:
        for i, line in enumerate(font[ch].split()):
            for t in range(tall):
                for j, b in enumerate(line):
                    if b == "1":
                        bits[row + i * tall + t][x + j] = True
        x += wide + 1


def title():
    im, d = canvas()
    land(d, 5)
    for x, depth in ((20, 4), (48, 3), (80, 1.7), (116, 3), (140, 4)):
        tall = 74 / depth
        scarecrow(d, x, HORIZON + 4 + 36 / depth - tall, tall, lean=True)
    bits = shrink(im, 40, .4)
    for r in range(0, 30):
        bits[r] = [False] * 40
    for r in range(82, 96):
        bits[r] = [False] * 40
    write(bits, "MAWKIN", 6, 3, FONT, 5)
    write(bits, "HOLD FIRE", 84, 2)
    ink = rows([(0, 0x46), (15, 0x44), (21, 0x42), (28, 0x00), (82, 0x06)])
    paper = rows([(0, 0x00), (30, 0x90), (36, 0x02), (42, 0x04), (48, 0x06), (57, 0x04), (64, 0x02), (72, 0xF0), (81, 0x00)])
    return pf_bytes(bits) + ink + paper


def key():
    im, d = canvas()
    d.ellipse([P(26, 30), P(74, 62)], fill=255); d.ellipse([P(40, 39), P(60, 53)], fill=0)
    d.rectangle([P(72, 44), P(136, 48)], fill=255)
    for x in (112, 124):
        d.rectangle([P(x, 47), P(x + 8, 57)], fill=255)
    return pf_bytes(shrink(im, 40, .5)) + rows([(0, 0x24), (38, 0x26), (44, 0x28), (49, 0x24), (56, 0x22)]) + rows([(0, 0)])


def face():
    """What you see last: the sack, far too close. Two holes, not level, and a mouth sewn shut."""
    im, d = canvas()
    d.rectangle([P(0, 0), P(160, 96)], fill=255)
    d.polygon([P(0, 0), P(160, 0), P(160, 9), P(118, 14), P(60, 13), P(0, 19)], fill=0)        # the brim of its hat
    d.polygon([P(24, 34), P(44, 29), P(62, 34), P(66, 46), P(58, 56), P(36, 57), P(22, 48)], fill=0)
    d.polygon([P(98, 31), P(120, 28), P(138, 35), P(140, 48), P(126, 55), P(104, 53), P(94, 42)], fill=0)
    d.rectangle([P(48, 46), P(52, 48)], fill=255); d.rectangle([P(112, 43), P(116, 45)], fill=255)   # something in there
    d.polygon([P(34, 78), P(76, 73), P(130, 76), P(130, 78), P(76, 75.4), P(34, 80.4)], fill=0)       # the mouth, and its stitches
    for x, r in ((40, 75), (56, 73), (72, 70), (88, 71), (104, 71), (120, 73)):
        d.rectangle([P(x, r), P(x + 4, r + 9)], fill=0)
    for x, r in ((8, 26), (76, 22), (84, 60), (12, 66), (148, 64), (20, 88), (96, 90), (144, 22), (76, 44)):   # weave
        d.rectangle([P(x, r), P(x + 8, r + 1)], fill=0)
    ink = rows([(0, 0xF0), (24, 0xF2), (38, 0xF4), (52, 0xF2), (70, 0xF0), (88, 0x00)])
    return pf_bytes(shrink(im, 40, .5)) + ink + rows([(0, 0)])


def won():
    """Inside, with the lamp lit and the door shut."""
    im, d = canvas()
    d.rectangle([P(0, 80), P(160, 96)], fill=255)
    d.rectangle([P(20, 20), P(60, 80)], fill=255); d.rectangle([P(28, 26), P(52, 78)], fill=0); d.rectangle([P(48, 50), P(52, 53)], fill=255)
    d.rectangle([P(88, 62), P(148, 66)], fill=255); d.rectangle([P(92, 66), P(96, 80)], fill=255); d.rectangle([P(140, 66), P(144, 80)], fill=255)
    d.polygon([P(108, 40), P(128, 40), P(136, 52), P(100, 52)], fill=255); d.rectangle([P(116, 52), P(120, 62)], fill=255)
    bits = shrink(im, 40, .5)
    write(bits, "YOU GOT IN", 4, 2)
    return pf_bytes(bits) + rows([(0, 0x2C), (18, 0xF2)]) + rows([(0, 0xF0), (18, 0x22), (34, 0x24), (40, 0x28), (62, 0x24), (76, 0x22)])
