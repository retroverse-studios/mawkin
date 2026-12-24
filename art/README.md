# The art

Every painting here was put together from parts by [`tools/compose_art.py`](../tools/compose_art.py). An image model can paint an empty field, and it can paint a scarecrow as a flat black shape. Asked for both at once it painted pumpkin heads, a man in a blue raincoat and, once, a row of crucifixions, and it never painted five of anything. So the parts were painted one at a time, and a program set the five into the mist. It also blacked out the one face that showed.

| File | What it is |
| --- | --- |
| `box.png` | The box and the labels |
| `field.png` | The top of the web page, and the first picture in the trailer |
| `key.png` | The trailer. The key is drawn by the program, because the image model could not paint one |
| `near.png` | The trailer |

Four of the five are on poles. In `box.png` and `field.png`, one is standing on its own feet.

`python3 tools/compose_art.py` makes them again. `python3 tools/compose_print.py site/print` makes the box and the labels, and sets all the lettering, because image models cannot spell. The lettering is [IM Fell English](https://fonts.google.com/specimen/IM+Fell+English) by Igino Marini, under the licence in `tools/fonts/OFL.txt`.

## The parts

Painted by `juggernautXL_v9` through [`limn`](https://github.com/michael-borck/limn).

| File in `parts/` | Size | Seed | Words |
| --- | --- | --- | --- |
| `pole-1`, `pole-2`, `pole-4`, `pole-5` | 896 by 1152 | 1, 2, 4, 5 | Solid flat black silhouette of a scarecrow, arms stretched straight out to the sides, ragged torn sleeves hanging, battered wide-brimmed hat, long tattered coat with a torn hem, standing on one thin wooden pole, whole figure from hat to the foot of the pole, centred on a plain white background, black paper cut-out, no details inside the shape. |
| `feet` | 896 by 1152 | 1 | Solid flat black silhouette of a tall thin man in a battered wide-brimmed hat and a long tattered coat with torn hem and ragged sleeves, arms held out stiffly to the sides like a scarecrow, standing on two legs, whole figure from hat to boots, front view, centred on a plain white background, black paper cut-out, no details inside the shape. |
| `field-tall` | 896 by 1152 | 3 | An empty ploughed field at night, furrows running away from the viewer, thick pale mist lying on the ground, a small dark farmhouse with one lit window far away on the horizon, heavy dark sky, cold moonlight, nobody there. Painted 1980s video game box art, gouache on board, dramatic cinematic light, nearly dark, muted grey and blue, tall view, no people, no text, no letters, no logos. |
| `field-wide` | 1344 by 768 | 1 | Five scarecrows in battered hats and long ragged coats stand far apart in a wide misty field at night, a dark farmhouse with one small lit window on the horizon, pale blue mist lying low over ploughed furrows, cold moonlight. Painted 1980s video game box art, gouache on board, dramatic cinematic light, rich colour, wide view, no text, no letters, no logos. |

The words for `field-wide` asked for five scarecrows. That one came back with none, which was what was needed.

The pictures of the screen are taken from the running cartridge by [`tools/shots.mjs`](../tools/shots.mjs).
