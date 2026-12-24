#!/usr/bin/env python3
"""The web page's copies of the paintings, and the picture shown when someone shares the link."""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
art, out = os.path.join(ROOT, "art"), os.path.join(ROOT, "site", "assets")
field = Image.open(os.path.join(art, "field.png")).convert("RGB")
field = field.crop((14, 14, field.width - 14, field.height - 14))
field.save(os.path.join(out, "field.jpg"), quality=86, optimize=True)
card = field.resize((1200, round(field.height * 1200 / field.width)), Image.LANCZOS).crop((0, 20, 1200, 650))
d = ImageDraw.Draw(card)
f = lambda s, i="rm": ImageFont.truetype(os.path.join(ROOT, "tools", "fonts", f"IMFeEN{i}28P.ttf"), s)
d.text((1140, 470), "Mawkin", font=f(150), fill=(230, 228, 218), anchor="rs")
d.text((1140, 545), "One of them isn't a scarecrow.", font=f(46, "it"), fill=(217, 179, 106), anchor="rs")
card.save(os.path.join(out, "card.jpg"), quality=86, optimize=True)
print(field.size, card.size)
