#!/usr/bin/env python3
"""Set the painted scarecrows into the painted fields: art/box.png, art/field.png, art/key.png and art/near.png.

    python3 tools/compose_art.py

An image model paints an empty field well, and a scarecrow as a flat black shape, but asked for both at once it
paints people, and never the number asked for. So the parts are painted one at a time (art/parts, with the words in
art/README.md) and put together here: five in each field, fading into the mist the farther off they stand. Four are on
poles. One is standing on its own feet.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ART = Path(__file__).resolve().parent.parent / "art"
PARTS = ART / "parts"


def part(name):
    return Image.open(PARTS / f"{name}.png").convert("RGB")


def shape(name, keep=1.0):
    """A black figure cut from its pale paper: its own shading, and how solid it is. keep: how far down to use."""
    im = part(name)
    im = im.crop((22, 0, im.width - 22, round(im.height * keep)))
    grey = np.asarray(im.convert("L"), float)
    paper = np.median(grey[:, :40])
    solid = np.clip((paper * .62 - grey) / (paper * .22), 0, 1)
    # Along the edges the paper shows through and would leave a pale line, so the shading there comes from just inside
    inside = np.asarray(Image.fromarray(grey.astype("uint8")).filter(ImageFilter.MinFilter(13)), float)
    sure = np.asarray(Image.fromarray((solid * 255).astype("uint8")).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(2)), float) / 255
    grey = grey * sure + inside * (1 - sure)
    ys, xs = np.where(solid > .5)
    box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
    return Image.fromarray((np.clip(grey / paper, 0, 1) * 255).astype("uint8")).crop(box), Image.fromarray((solid * 255).astype("uint8")).crop(box)


def stand(field, name, x, foot, tall, mist, keep=1.0, flip=False, light=(120, 140, 160), sink=.10, head=None):
    """Put one in the field: x and foot are where it stands and tall is its height, as parts of the picture.
    head: from where to where, down the figure, there is only black: no face.
    mist: 0 is black and near, 1 is gone. sink: how much of its foot the ground mist hides."""
    shade, solid = shape(name, keep)
    h = round(field.height * tall)
    w = round(shade.width * h / shade.height)
    shade, solid = shade.resize((w, h), Image.LANCZOS), solid.resize((w, h), Image.LANCZOS)
    if flip:
        shade, solid = shade.transpose(Image.FLIP_LEFT_RIGHT), solid.transpose(Image.FLIP_LEFT_RIGHT)
    if mist > .15:
        solid = solid.filter(ImageFilter.GaussianBlur(mist * 1.6))
    x0, y0 = round(field.width * x - w / 2), round(field.height * foot) - h
    back = np.asarray(field, float)
    top, left = max(0, y0), max(0, x0)
    bottom, right = min(field.height, y0 + h), min(field.width, x0 + w)
    cut = (slice(top - y0, bottom - y0), slice(left - x0, right - x0))
    a = np.asarray(solid, float)[cut] / 255
    s = np.asarray(shade, float)[cut] / 255
    if head:
        y = np.arange(h)[cut[0]][:, None] / h
        s = s * np.clip(np.maximum((head[0] - y) / .008, (y - head[1]) / .02), 0, 1)
    fade = np.clip((h - np.arange(h)) / max(1, h * sink), 0, 1)[cut[0]][:, None] if sink else 1
    a = a * fade * (1 - mist * .55)
    here = back[top:bottom, left:right]
    ink = np.array([7, 9, 13]) + s[..., None] * np.array(light) * (1 - mist)          # its own folds, in moonlight
    ink = ink * (1 - mist * .6) + here * mist * .6
    back[top:bottom, left:right] = here * (1 - a[..., None]) + ink * a[..., None]
    return Image.fromarray(np.clip(back, 0, 255).astype("uint8"))


def mist(im, line, thick, much, colour=(128, 148, 168), seed=3):
    """Pale mist along the skyline. line and thick: where, and how deep, as parts of the picture."""
    rng, w, h = np.random.default_rng(seed), im.width, im.height
    cloud = np.asarray(Image.fromarray(rng.integers(0, 256, (7, 9), "uint8")).resize((w, h), Image.BICUBIC), float) / 255
    y = np.arange(h)[:, None] / h - line
    band = np.exp(-(y / np.where(y < 0, thick, thick * .75)) ** 2) * (.72 + .5 * cloud) * much
    band = np.clip(band, 0, 1)[..., None]
    return Image.fromarray((np.asarray(im, float) * (1 - band) + np.array(colour) * band).astype("uint8"))


def without_moon(im, x, y, r):
    """Leave the moon's glow and take away its disc, which would show beside someone's neck."""
    px, py = round(im.width * x), round(im.height * y)
    box = (px - 3 * r, py - 3 * r, px + 3 * r, py + 3 * r)
    patch = im.crop(box)
    edge = np.asarray(patch, float)
    edge = np.concatenate([edge[0], edge[-1], edge[:, 0], edge[:, -1]]).mean(0)          # the sky just round it
    yy, xx = np.mgrid[:patch.height, :patch.width]
    a = np.clip((r * 1.7 - np.hypot(xx - 3 * r, yy - 3 * r)) / (r * .8), 0, 1)[..., None]
    out = im.copy()
    out.paste(Image.fromarray((np.asarray(patch, float) * (1 - a) + edge * 1.12 * a).clip(0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(2)), box[:2])
    return out


def lamp(im, x, y, size):
    """One lit window in the farmhouse."""
    glow = Image.new("L", im.size)
    px, py = round(im.width * x), round(im.height * y)
    glow.paste(255, (px, py, px + size, py + round(size * 1.35)))
    for blur, much in ((size * 1.6, 1.6), (.7, 1)):
        a = np.clip(np.asarray(glow.filter(ImageFilter.GaussianBlur(blur)), float) / 255 * much, 0, 1)[..., None]
        im = Image.fromarray((np.asarray(im, float) * (1 - a) + np.array([255, 196, 104]) * a).astype("uint8"))
    return im


def key(im, x, y, size, string=.2):
    """An iron key on a string. The image model could not paint one, so this is worked out: round iron, lit from the
    right. x and y are the top of its ring in dots, size the length of the key, string how far up the string goes."""
    k = 3                                               # drawn bigger, then shrunk
    w, h = round(size * .7) * k, round(size * (1 + string) + 12) * k
    yy, xx = np.mgrid[:h, :w].astype(float)
    s, cx, top = size * k, w / 2, size * string * k
    high = np.full((h, w), -1.0)                        # how far each dot of iron stands out

    def rod(d, r):
        np.maximum(high, np.where(np.abs(d) < r, np.sqrt(np.maximum(r * r - d * d, 0)), -1), out=high)
    ring, thick = s * .125, s * .034
    rod(np.hypot((xx - cx) * 1.0, (yy - top - ring - thick) * 1.12) - ring, thick)
    start = top + 2 * ring + thick
    shaft = np.where((yy > start) & (yy < top + s), xx - cx, 1e6)
    rod(shaft, s * .026)
    for a in (.0, .035, .985):                          # collars, and the end
        rod(np.where(np.abs(yy - start - a * (top + s - start)) < s * .012, xx - cx, 1e6), s * .038)
    teeth = ((xx > cx) & (xx < cx + s * .17) & (yy > top + s * .80) & (yy < top + s * .95)
             & ~((xx > cx + s * .07) & (xx < cx + s * .17) & (np.abs(yy - top - s * .875) < s * .017))
             & ~((np.abs(xx - cx - s * .085) < s * .014) & (yy > top + s * .905)))
    high = np.maximum(high, np.where(teeth, s * .012, -1))
    solid = high >= 0
    rough = np.asarray(Image.fromarray(np.random.default_rng(8).integers(0, 256, (h // 9, w // 9), "uint8")).resize((w, h), Image.BICUBIC), float) / 255
    bump = np.where(solid, high + rough * s * .0016, 0)
    gy, gx = np.gradient(bump)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    lit = np.clip(n @ (np.array([.80, -.42, .42]) / np.linalg.norm([.80, -.42, .42])), 0, 1)
    colour = np.array([8, 10, 13]) + (lit ** 2.2)[..., None] * np.array([74, 86, 98]) + (lit ** 26)[..., None] * np.array([120, 124, 124])
    cord = (np.abs(xx - cx - np.sin(yy / s * 9) * s * .004) < s * .008) & (yy < top + thick * 1.6)
    twist = .85 + .15 * np.sin((yy + (xx - cx) * 1.2) / (s * .008))
    colour = np.where(cord[..., None], np.array([30, 30, 31]) * twist[..., None], colour)
    a = Image.fromarray(((solid | cord) * 255).astype("uint8")).resize((w // k, h // k), Image.LANCZOS)
    c = Image.fromarray(np.clip(colour * (solid | cord)[..., None], 0, 255).astype("uint8")).resize((w // k, h // k), Image.LANCZOS)
    aa = np.asarray(a, float)[..., None] / 255
    x0, y0 = round(x - w / k / 2), round(y - size * string)
    back = np.asarray(im, float)
    part_ = back[max(0, y0):y0 + h // k, x0:x0 + w // k]
    cutt = slice(max(0, -y0), max(0, -y0) + part_.shape[0])
    part_[:] = part_ * (1 - aa[cutt]) + np.asarray(c, float)[cutt]
    return Image.fromarray(np.clip(back, 0, 255).astype("uint8"))


def grain(im, seed=1, much=3.0):
    """The same fine grain over everything, so that the parts sit in one painting."""
    n = np.random.default_rng(seed).normal(0, much, (im.height, im.width, 1))
    return Image.fromarray(np.clip(np.asarray(im, float) + n, 0, 255).astype("uint8"))


def main():
    f = mist(part("field-wide"), .42, .16, .55)
    f = stand(f, "pole-2", .68, .50, .20, .50)
    f = stand(f, "pole-4", .30, .53, .25, .40)
    f = stand(f, "feet", .49, .57, .29, .28, keep=.965)
    f = stand(f, "pole-5", .86, .74, .54, .10, flip=True)
    f = stand(f, "pole-1", .12, .97, .86, .0, keep=.93)
    grain(f).save(ART / "field.png")

    b = lamp(mist(without_moon(part("field-tall"), .592, .312, 22), .42, .15, .62), .335, .383, 8)
    b = stand(b, "pole-4", .80, .515, .17, .46)
    b = stand(b, "pole-2", .115, .55, .20, .38)
    b = stand(b, "feet", .285, .60, .235, .22, keep=.965)
    b = stand(b, "pole-5", .905, .70, .33, .12)
    b = stand(b, "pole-1", .575, 1.0, .82, .0, keep=.93, light=(150, 170, 190), sink=.05)
    grain(b).save(ART / "box.png")

    k = mist(without_moon(part("field-wide"), .672, .322, 12), .45, .3, .5).filter(ImageFilter.GaussianBlur(7))
    k = key(k, 652, 372, 250, .7)
    k = stand(k, "pole-1", .13, 1.40, 2.2, .0, keep=.93, light=(130, 150, 170), sink=0)
    grain(k).save(ART / "key.png")

    n = mist(without_moon(part("field-wide"), .672, .322, 12), .45, .3, .6).resize((2016, 1152), Image.LANCZOS).crop((500, 100, 1844, 868))
    n = stand(n, "feet", .50, 2.02, 1.96, .0, light=(120, 140, 160), sink=0, head=(.085, .205))
    grain(n).save(ART / "near.png")
    print("art/box.png, art/field.png, art/key.png and art/near.png")


main()
