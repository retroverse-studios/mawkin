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
    assert len(data) <= 2048, len(data)
    slices.append(data.ljust(2048, b"\0"))
    return len(slices) - 1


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


# grounds: 49 to the north, then 7 each to the east, south and west. Three to a slice
grounds = [art.ground(0, y + 1, x) for y in range(7) for x in range(7)] + [art.ground(f, d + 1) for f in (1, 2, 3) for d in range(7)]
first = len(slices)
for i in range(0, len(grounds), 3): put(b"".join(grounds[i:i + 3]))
inc.append(f"GROUND = {first}")

# the corn: two each way, the fence and the gate to the north, and the fence on the other sides
corn = art.corn_pictures()
first = len(slices)
for i in range(0, len(corn), 3): put(b"".join(corn[i:i + 3]))
inc.append(f"CORN = {first}")

# scarecrows: 24 places you can see one, then 8 with only the arms, for the nearest
figs = [art.figure(d, s, False) for d in (1, 2, 3, 4) for s in range(-d, d + 1)] + [art.figure(d, s, True) for d in (1, 2) for s in range(-d, d + 1)]
first = len(slices)
for i in range(0, len(figs), 3): put(b"".join(figs[i:i + 3]))
inc.append(f"FIGS = {first}")
table("FigMask", [sum(1 << k for k in range(6) if any(f[k * 96:k * 96 + 96])) for f in figs])
table("DetailX", [80 + s * 60 // d - (16 if d == 1 else 8) for d in (1, 2) for s in range(-d, d + 1)])

inc.append(f"SKY = {put(art.INK + art.PAPER + art.THICK_INK + art.THICK_PAPER + art.detail(1) + art.detail(2) + art.CORN_INK + art.CORN_PAPER)}")
inc.append(f"STILLS = {put(art.title() + art.key())}")
put(art.face() + art.won())
put(art.corn_card() + art.won(followed=True))
put(art.gate_card())

names, room, at = ["step-near", "step-mid", "step-far", "breath", "rustle", "key", "clink-1", "clink-2", "clink-3", "clink-4", "corn-near", "corn-mid", "corn-far"], bytearray(), []
packed = []
for name in names:
    s = levels(ROOT / "sounds" / f"{name}.wav"); frames = len(s) // LOT
    packed.append((name, s, frames))
cs, cl, ch, cf = [], [], [], []
for name, s, frames in packed:
    frames = min(frames, 93)
    chunks = [s[i * LOT:(i + 31) * LOT] for i in range(0, frames, 31)]
    data = [bytes((c + b"\0")[i] << 4 | (c + b"\0\0")[i + 1] for i in range(0, len(c), 2)) for c in chunks]
    if len(data) == 1 and len(room) + len(data[0]) <= 2048 and at:
        slot, off = at[-1], len(room); room += data[0]; slices[slot] = bytes(room).ljust(2048, b"\0")
    elif len(data) == 1:
        slot, off = put(data[0]), 0; at.append(slot); room = bytearray(data[0])
    else:
        slot, off = put(data[0]), 0
        for d in data[1:]: put(d)
    cs.append(slot); cl.append(off & 255); ch.append(0xF0 + (off >> 8)); cf.append(frames)
    print(f"  {name}: {frames / 60:.2f} s")
for n, v in (("ClipSlice", cs), ("ClipLo", cl), ("ClipHi", ch), ("ClipFrames", cf)): table(n, v)

RULES = put(b""); inc.append(f"RULESLICE = {RULES}")
(ROOT / "build").mkdir(exist_ok=True)
for name, lines in (("slices", [l for l in inc if "=" in l]), ("tables", [l for l in inc if "=" not in l])):
    (ROOT / f"build/{name}.inc").write_text("\n".join(lines) + "\n")
r = subprocess.run(["dasm", "cart/mawkin.asm", "-f3", "-obuild/fixed.bin", "-Ibuild", "-lbuild/mawkin.lst", "-sbuild/mawkin.sym"], cwd=ROOT, capture_output=True, text=True)
if "-v" in sys.argv: print(r.stdout)
if r.returncode or "error" in r.stdout.lower(): sys.exit(r.stdout + r.stderr)
fixed = (ROOT / "build/fixed.bin").read_bytes(); assert len(fixed) == 4096, len(fixed)
slices[RULES], fixed = fixed[:2048], fixed[2048:]
size = next(k for k in (32, 64, 128, 256, 512) if k // 2 > len(slices))
rom = b"".join(slices).ljust(size * 1024 - 2048, b"\0") + fixed
(ROOT / "build/mawkin.bin").write_bytes(rom)
print(f"build/mawkin.bin: {size}K, {len(slices)} slices used")
