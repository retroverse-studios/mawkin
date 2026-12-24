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
         "A": "010 101 111 101 101", "C": "111 100 100 100 111", "S": "111 100 111 001 111", "W": "101 101 111 111 101", "K": "101 101 110 101 101", "!": "010 010 010 000 010"}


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


def won(followed=False):
    """Inside, with the lamp lit and the door shut. Or a moment later: the lamp is out, and the door isn't shut."""
    im, d = canvas()
    d.rectangle([P(0, 80), P(160, 96)], fill=255)
    d.rectangle([P(20, 20), P(60, 80)], fill=255); d.rectangle([P(28, 26), P(52, 78)], fill=0); d.rectangle([P(48, 50), P(52, 53)], fill=255)
    d.rectangle([P(88, 62), P(148, 66)], fill=255); d.rectangle([P(92, 66), P(96, 80)], fill=255); d.rectangle([P(140, 66), P(144, 80)], fill=255)
    d.polygon([P(108, 40), P(128, 40), P(136, 52), P(100, 52)], fill=255); d.rectangle([P(116, 52), P(120, 62)], fill=255)
    if followed:
        d.rectangle([P(28, 26), P(52, 78)], fill=255)
        for x0, r0, x1, r1 in ((36, 30, 44, 37), (30, 37, 50, 39), (36, 39, 44, 48), (28, 47, 52, 62), (32, 62, 48, 80)):   # hat, head, coat
            d.rectangle([P(x0 + .3, r0), P(x1 - .3, r1 - .2)], fill=0)
        d.rectangle([P(0, 80), P(160, 96)], fill=255)
    bits = shrink(im, 40, .5)
    write(bits, "SO DID IT" if followed else "YOU GOT IN", 4, 2)
    if followed:
        return pf_bytes(bits) + rows([(0, 0x42), (18, 0x02), (80, 0x00)]) + rows([(0, 0)])
    return pf_bytes(bits) + rows([(0, 0x2C), (18, 0xF2)]) + rows([(0, 0xF0), (18, 0x22), (34, 0x24), (40, 0x28), (62, 0x24), (76, 0x22)])


# ---------------------------------------------------------------- the corn
# Here the ink is the corn and the paper behind it is black, so a scarecrow is a hole cut out of the
# corn. Only the top rows are sky, with the same marks as in the field, in black
SKYLINE = 13
CORN_INK = rows([(0, 0x00), (SKYLINE, 0xF0), (17, 0xF2), (24, 0xF4), (50, 0xF2), (72, 0xF0)])
CORN_PAPER = rows([(0, 0x90), (SKYLINE, 0x00)])


def stalks(bits, seed, top=SKYLINE, bottom=ROWS, every=4, left=0, right=40):
    """A thick stand of corn, with narrow dark gaps between the stalks. Thick, so that a scarecrow's shape shows."""
    rnd = random.Random(seed)
    tops = [top + rnd.choice((0, 0, 1, 3, 5, 8)) for _ in range(40)]
    for x in range(left, right):
        for r in range(max(tops[x], SKYLINE), bottom): bits[r][x] = True
    x = left + rnd.randrange(every)
    while x < right:
        r = top + 6 + rnd.randrange(8)
        while r < bottom:                                              # a gap, then a leaf across it
            long, way = rnd.randrange(6, 14), rnd.choice((-1, 1))
            for k in range(long):
                bend = way * ((k > long - 5) + (k > long - 3))          # leaves hang down and out
                if r + k < bottom and left <= x + bend < right: bits[r + k][x + bend] = False
            r += long + rnd.randrange(0, 5)
        x += every - 1 + rnd.randrange(3)


def mark(bits, facing):
    """What stands over the corn: a wind pump by the gate, the church, the farmhouse behind you, the dead tree."""
    im, d = canvas()
    if facing == 0:
        d.ellipse([P(70, 0), P(90, 9)], fill=255); d.polygon([P(78, 6), P(82, 6), P(88, 15), P(72, 15)], fill=255); d.rectangle([P(88, 4), P(100, 6)], fill=255)
    if facing == 1:
        d.polygon([P(108, 13), P(114, 1), P(120, 13)], fill=255); d.rectangle([P(120, 9), P(140, 13)], fill=255)
    if facing == 2:
        d.polygon([P(36, 13), P(52, 4), P(108, 4), P(124, 13)], fill=255); d.rectangle([P(92, 0), P(100, 5)], fill=255)
    if facing == 3:
        d.rectangle([P(48, 4), P(56, 13)], fill=255)
        for a, b, c, e in ((50, 10, 32, 3), (52, 8, 72, 1), (52, 5, 52, 0)):
            d.line([P(a, b), P(c, e)], fill=255, width=S * 2)
    m = shrink(im, 40, .45)
    for r in range(SKYLINE):
        for x in range(40): bits[r][x] = m[r][x]


def corn(facing, odd):
    """North and south you look along a row, with a path between two walls. East and west you look into a wall."""
    bits = [[False] * 40 for _ in range(ROWS)]
    seed = 40 + facing * 2 + odd
    if facing & 1:
        stalks(bits, seed)
    else:
        stalks(bits, seed, SKYLINE, 60, 3)                             # the far end of the row
        rnd = random.Random(seed)
        for r in range(56, ROWS):                                     # the path, and the wall on each side of it
            wide = 3 + (r - 56) * 13 // 40
            for x in range(40):
                out = 19 - x if x < 20 else x - 20
                if out < wide: bits[r][x] = rnd.random() < .04
                else: bits[r][x] = (out * 3 - (r - 56) * 2 // 3) % 5 > 0 and rnd.random() < .93
    mark(bits, facing)
    return pf_bytes(bits)


def edge(facing, gate=None):
    """The end of the corn: a rail fence and nothing past it. gate: how many squares across the gate is."""
    im, d = canvas()
    for h in (.12, .42, .72):
        y = HORIZON + DOWN * h
        d.rectangle([P(0, y), P(160, y + 3)], fill=255)
    for k in range(-2, 3):
        x = 80 + (k + .5) * 48
        d.rectangle([P(x - 4, HORIZON - 4), P(x + 4, 96)], fill=255)
    if gate is not None:
        x = 80 + gate * ACROSS
        d.rectangle([P(x - 34, HORIZON - 14), P(x + 34, 96)], fill=0)
        for side in (-1, 1):
            d.rectangle([P(x + side * 32 - 4, HORIZON - 24), P(x + side * 32 + 4, 96)], fill=255)
        for y in (46, 56, 66, 76, 86):
            d.rectangle([P(x - 26, y), P(x + 26, y + 2)], fill=255)
        d.line([P(x - 26, 87), P(x + 26, 46)], fill=255, width=S * 2)
    bits = shrink(im, 40, .45)
    mark(bits, facing)
    return pf_bytes(bits)


def corn_pictures():
    return [corn(f, o) for f in range(4) for o in (0, 1)] + [edge(0), edge(0, -1), edge(0, 0), edge(0, 1)] + [edge(f) for f in (1, 2, 3)]


def corn_card():
    """What you see before you start in the corn: one of them, over the top of it."""
    bits = [[False] * 40 for _ in range(ROWS)]
    stalks(bits, 7, 26, 82, 4)
    im, d = canvas(); scarecrow(d, 80, 27, 66)
    m = shrink(im, 40, .4)
    for r in range(ROWS):
        for x in range(40):
            if m[r][x]: bits[r][x] = False
    for r in list(range(0, 26)) + list(range(80, 96)): bits[r] = [False] * 40
    write(bits, "THE CORN", 6, 3)
    write(bits, "HOLD FIRE", 84, 2)
    return pf_bytes(bits) + rows([(0, 0x18), (24, 0xF2), (34, 0xF4), (48, 0xF6), (60, 0xF4), (70, 0xF2), (81, 0x06)]) + rows([(0, 0)])


def gate_card():
    """Out of the corn: the road, going away from you."""
    im, d = canvas()
    d.rectangle([P(0, 56), P(160, 96)], fill=255)
    d.polygon([P(76, 56), P(84, 56), P(132, 96), P(28, 96)], fill=0)
    for x, t in ((20, 24), (48, 38), (64, 46)):
        d.rectangle([P(x, t), P(x + 4, 56)], fill=255); d.rectangle([P(x - 8, t + 2), P(x + 12, t + 4)], fill=255)
    bits = shrink(im, 40, .5)
    write(bits, "GOT AWAY", 4, 2)
    return pf_bytes(bits) + rows([(0, 0x18), (16, 0x00)]) + rows([(0, 0x00), (18, 0x90), (28, 0x92), (38, 0x94), (47, 0x26), (56, 0x04), (70, 0x06)])
