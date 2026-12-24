"""Makes stand-in sounds, by arithmetic, until there are real recordings.

Run it only to put the stand-ins back: it writes over sounds/*.wav. The build plays whatever .wav
files are in sounds/, so a recording of the same name takes a stand-in's place.
"""
import numpy as np
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

RATE = 22050
rng = np.random.default_rng(31)
out = Path(__file__).parent.parent / "sounds"


def noise(sec): return rng.standard_normal(int(sec * RATE))
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "band", fs=RATE, output="sos"), x)
def low(x, hi): return sosfilt(butter(2, hi, "low", fs=RATE, output="sos"), x)
def t(sec): return np.arange(int(sec * RATE)) / RATE
def norm(x, k=1.0): return k * x / np.max(np.abs(x))


def add(a, b, at):
    i = int(at * RATE); n = min(len(b), len(a) - i); a[i:i + n] += b[:n]


def step():
    x = np.zeros(int(.5 * RATE))
    thud = np.sin(2 * np.pi * 70 * t(.16)) * np.exp(-t(.16) * 26)
    add(x, thud * 1.1, 0)
    for _ in range(26):                                 # stubble breaking under it
        at = rng.uniform(0, .3); n = .02
        add(x, band(noise(n), 700, 3200) * np.exp(-t(n) * 160) * rng.uniform(.1, .5) * (1 - at * 2), at)
    add(x, band(noise(.22), 300, 1500) * np.sin(np.pi * t(.22) / .22) * .22, .24)   # and a foot dragged after
    return norm(x)


def breath():
    n = 1.5; x = np.zeros(int(n * RATE))
    for at, d, lo, hi, g in ((0, .62, 500, 1700, .8), (.74, .74, 250, 1000, 1.0)):
        rasp = .65 + .35 * np.sign(np.sin(2 * np.pi * 31 * t(d) + 2 * np.sin(2 * np.pi * 3 * t(d))))
        add(x, band(noise(d), lo, hi) * np.sin(np.pi * t(d) / d) ** 1.4 * rasp * g, at)
    return norm(x)


def rustle():
    x = np.zeros(int(1.0 * RATE))
    for at in (0, .17, .3, .52, .7):
        d = rng.uniform(.12, .24); add(x, band(noise(d), 900, 3600) * np.sin(np.pi * t(d) / d) * rng.uniform(.5, 1), at)
    return norm(x)


def jingle():
    x = np.zeros(int(.8 * RATE))
    for at, f in ((0, 2300), (.09, 2750), (.17, 2050), (.32, 2600)):
        d = .4; add(x, sum(np.sin(2 * np.pi * f * r * t(d)) for r in (1, 1.31)) * np.exp(-t(d) * 13), at)
    return norm(x)


def clink():
    """Two keys on a ring, moved by the wind."""
    x = np.zeros(int(.5 * RATE))
    for at, f, g in ((0, 2450, 1), (.13, 2900, .8), (.19, 2300, .5)):
        d = .3; add(x, g * sum(a * np.sin(2 * np.pi * f * r * t(d)) for r, a in ((1, 1), (1.27, .7), (.5, .3))) * np.exp(-t(d) * 17), at)
    return norm(x)


def corn(sec, leaves):
    """Something pushing through dry corn: leaves dragged past, and a stalk that snaps."""
    x = np.zeros(int(sec * RATE))
    for k in range(leaves):
        d = rng.uniform(.06, .16); at = k / leaves * (sec - .16)
        add(x, band(noise(d), 1100, 3700) * np.sin(np.pi * t(d) / d) ** 1.5 * rng.uniform(.4, 1), at)
    add(x, band(noise(.03), 500, 3000) * np.exp(-t(.03) * 120) * 1.6, sec * .55)
    return norm(x)


s, c = step(), clink()
sounds = {"step-near": s, "step-mid": norm(low(s, 900), .6), "step-far": norm(low(s, 350), .35), "breath": breath(), "rustle": rustle(), "key": jingle(),
          "clink-1": c, "clink-2": norm(c, .55), "clink-3": norm(low(c, 2600), .3), "clink-4": norm(low(c, 2000), .16)}
sounds |= {"corn-near": corn(.5, 9), "corn-mid": norm(low(corn(.28, 5), 1500), .6), "corn-far": norm(low(corn(.2, 3), 800), .35)}
for name, x in sounds.items():
    wavfile.write(out / f"{name}.wav", RATE, (x * 32000).astype(np.int16))
print("wrote", ", ".join(sounds))
