"""Builds build/mawkin.bin: draws the pictures, converts sounds/*.wav, assembles cart/mawkin.asm."""
import subprocess, sys
import numpy as np
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import resample_poly
from math import gcd
sys.path.insert(0, str(Path(__file__).parent))
import art

ROOT = Path(__file__).parent.parent
RATE, LOT = 7860, 131                    # samples a second, and in one TV frame
slices, inc = [], []


def put(data):
    """In a slice of its own, as the start of it."""
    assert len(data) <= 2048, len(data)
    slices.append(bytearray(data))
    return len(slices) - 1


def fit(data):
    """In the first slice with room for it."""
    slot = next((k for k, s in enumerate(slices) if len(s) + len(data) <= 2048), None)
    if slot is None: slot = put(b"")
    slices[slot] += data
    return slot, len(slices[slot]) - len(data)


# ---- packed pictures. Column in cart/mawkin.asm unpacks them, and says how they are kept
TIME = 4000                              # cycles a strip can take. Counted from the code, with every read a page away from the last


def piece(rows, byte):
    """32 rows, top row first, as runs and single bytes, the cheapest way if a byte is worth so many cycles."""
    best = [(0, 0, b"")] + [None] * 32
    for i in range(32):
        size, time, done = best[i]
        for j in range(i + 1, 33):
            ways = [(j - i + 1, 27 + 20 * (j - i), bytes([32 - j]) + rows[i:j])]
            if len(set(rows[i:j])) == 1: ways.append((2, 29 + 12 * (j - i), bytes([128 + 32 - j, rows[i]])))
            for s, t, b in ways:
                if best[j] is None or (size + s) * byte + time + t < best[j][0] * byte + best[j][1]: best[j] = (size + s, time + t, done + b)
    return best[32]


def pack(strip, drawn=False):
    """drawn: over what is there already, as the scarecrows are, which takes 22 cycles a row and not 15."""
    for byte in (1000, 40, 20, 10, 0):     # as small as it goes, unless that is too slow
        parts = [piece(strip[k:k + 32][::-1], byte) for k in (0, 32, 64)]
        time = 120 + sum(p[1] + 70 for p in parts) + 96 * (22 if drawn else 15)
        if time < TIME: return b"".join(p[2] for p in parts), time
    sys.exit(f"a strip would take {time} cycles to unpack, and there is only time for {TIME}")


def unpack(data):
    out, y = bytearray(), 0
    for _ in range(3):
        rows = bytearray()
        while len(rows) < 32:
            n = 32 - (data[y] & 127) - len(rows)
            if data[y] & 128: rows += bytes([data[y + 1]]) * n; y += 2
            else: rows += data[y + 1:y + 1 + n]; y += 1 + n
        out += rows[::-1]
    return bytes(out)


pictures = []                            # the list of pictures: strips of 96 rows, one after another
over = set()                             # the strips that are drawn over others


def picture(data):
    """Adds the strips of a picture to the list, and gives the place of the first."""
    at = len(pictures) * 2
    pictures.extend(bytes(data[i:i + 96]) for i in range(0, len(data), 96))
    return at


def levels(path):
    """16 levels, one every two TV lines, padded to whole TV frames."""
    rate, x = wavfile.read(path)
    x = x.astype(float) / (32768 if x.dtype == np.int16 else np.max(np.abs(x)) or 1)
    if x.ndim > 1: x = x.mean(1)
    g = gcd(rate, RATE); x = resample_poly(x, RATE // g, rate // g)
    n = -(-len(x) // LOT) * LOT; x = np.pad(x, (0, n - len(x)))
    middle = 7.5 * np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1]) / 90)   # in and out without a click
    owed, out = 0, bytearray()
    for v, m in zip(x, middle):
        want = m + max(-1, min(1, v)) * m - owed * .6
        got = max(0, min(15, round(want))); owed = max(-1, min(1, got - want)); out.append(got)
    return out


def table(name, values): inc.append(f"{name} .byte " + ",".join(str(int(v)) for v in values))


# colours, the nearest scarecrow's sprites and the stills come first, all in the first 256 bytes of the list
for name, data in (("SKY", art.INK + art.PAPER), ("SKYMIST", art.THICK_INK + art.THICK_PAPER), ("SKYCORN", art.CORN_INK + art.CORN_PAPER),
                   ("NEAREST", art.detail(1)), ("NEARER", art.detail(2))):
    inc.append(f"{name} = {picture(data)}")
stills = [art.title(), art.key(), art.face(), art.won(), art.corn_card(), art.won(followed=True), art.gate_card()]
inc.append(f"STILLS = {[picture(s) for s in stills][0]}")
assert len(pictures) * 2 <= 256
while len(pictures) % 6: pictures.append(bytes(96))


def run(name, pics):                     # pictures that are found by number
    inc.append(f"{name} = {len(pictures) // 6}")
    for p in pics: assert len(p) == 576; picture(p)


# grounds: 49 to the north, then 7 each to the east, south and west
run("GROUND", [art.ground(0, y + 1, x) for y in range(7) for x in range(7)] + [art.ground(f, d + 1) for f in (1, 2, 3) for d in range(7)])
# the corn: two each way, the fence and the gate to the north, and the fence on the other sides
run("CORN", art.corn_pictures())
# scarecrows: 24 places you can see one, then 8 with only the arms, for the nearest
run("FIGS", [art.figure(d, s, False) for d in (1, 2, 3, 4) for s in range(-d, d + 1)] + [art.figure(d, s, True) for d in (1, 2) for s in range(-d, d + 1)])
over.update(pictures[-32 * 6:])
table("DetailX", [80 + s * 60 // d - (16 if d == 1 else 8) for d in (1, 2) for s in range(-d, d + 1)])

# the empty strip is at place 0. The rest go in once the sound is in, wherever there is room
put(pack(bytes(96))[0])

names = ["step-near", "step-mid", "step-far", "breath", "rustle", "key", "clink-1", "clink-2", "clink-3", "clink-4", "corn-near", "corn-mid", "corn-far"]
packed = []
for name in names:
    s = levels(ROOT / "sounds" / f"{name}.wav"); frames = len(s) // LOT
    packed.append((name, s, frames))
cs, cl, ch, cf = [], [], [], []
for name, s, frames in packed:
    frames = min(frames, 93)
    chunks = [s[i * LOT:(i + 31) * LOT] for i in range(0, frames, 31)]
    data = [bytes((c + b"\0")[i] << 4 | (c + b"\0\0")[i + 1] for i in range(0, len(c), 2)) for c in chunks]
    if len(data) == 1:
        slot, off = fit(data[0])
    else:                                # each slice of a long one has to follow the last, and start at its beginning
        slot, off = put(data[0]), 0
        for d in data[1:]: put(d)
    cs.append(slot); cl.append(off & 255); ch.append(0xF0 + (off >> 8)); cf.append(frames)
    print(f"  {name}: {frames / 60:.2f} s")
for n, v in (("ClipSlice", cs), ("ClipLo", cl), ("ClipHi", ch), ("ClipFrames", cf)): table(n, v)

LIST = put(bytes(len(pictures) * 2)); inc.append(f"LIST = {LIST}")
packed, places = {s: pack(s, s in over) for s in pictures}, {bytes(96): 0}
for s, (data, time) in packed.items(): assert unpack(data) == s
for s in sorted((s for s in packed if any(s)), key=lambda s: (-len(packed[s][0]), s)):
    slot, off = fit(packed[s][0]); assert slot < 32, "a strip's slice has to be under 32"
    places[s] = slot << 11 | off
slices[LIST][:len(pictures) * 2] = b"".join(places[s].to_bytes(2, "little") for s in pictures)
print(f"  pictures: {len(pictures)} strips, {len(packed)} of them different, {len(pictures) * 96} bytes packed to "
      f"{sum(len(d) for d, _ in packed.values()) + len(pictures) * 2}, the slowest {max(t for _, t in packed.values())} cycles")
RULES = put(bytes(2048)); inc.append(f"RULESLICE = {RULES}")
(ROOT / "build").mkdir(exist_ok=True)
for name, lines in (("slices", [l for l in inc if "=" in l]), ("tables", [l for l in inc if "=" not in l])):
    (ROOT / f"build/{name}.inc").write_text("\n".join(lines) + "\n")
r = subprocess.run(["dasm", "cart/mawkin.asm", "-f3", "-obuild/fixed.bin", "-Ibuild", "-lbuild/mawkin.lst", "-sbuild/mawkin.sym"], cwd=ROOT, capture_output=True, text=True)
if "-v" in sys.argv: print(r.stdout)
if r.returncode or "error" in r.stdout.lower(): sys.exit(r.stdout + r.stderr)
fixed = (ROOT / "build/fixed.bin").read_bytes(); assert len(fixed) == 4096, len(fixed)
slices[RULES], fixed = fixed[:2048], fixed[2048:]
size = next(k for k in (32, 64, 128, 256, 512) if k // 2 > len(slices))
rom = b"".join(bytes(s).ljust(2048, b"\0") for s in slices).ljust(size * 1024 - 2048, b"\0") + fixed
(ROOT / "build/mawkin.bin").write_bytes(rom)
print(f"build/mawkin.bin: {size}K, {len(slices)} slices used, {size // 2 - 1 - len(slices)} empty, and {sum(2048 - len(s) for s in slices)} bytes in the others")
