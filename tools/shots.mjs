// The pictures on the web page and the box, taken from the running cartridge: site/img/*.png, 640 by 424.
import { run, at } from '../test/run.mjs';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const OUT = fileURLToPath(new URL('../site/img/', import.meta.url)); fs.mkdirSync(OUT, { recursive: true });
const save = (name, p) => {                                         // 160 by 212 of the picture, drawn 4 by 2
  const lines = Math.min(212, p.pixels.length / p.width), raw = Buffer.alloc(p.width * 212 * 3);
  for (let i = 0; i < p.width * lines; i++) { raw[i * 3] = p.pixels[i] & 255; raw[i * 3 + 1] = (p.pixels[i] >> 8) & 255; raw[i * 3 + 2] = (p.pixels[i] >> 16) & 255; }
  execFileSync('magick', ['-size', `${p.width}x212`, '-depth', '8', 'rgb:-', '-filter', 'point', '-resize', '640x424!', '-strip', OUT + name + '.png'], { input: raw });
};
// name, where you stand and look, where the five are, and whether the mist is up
const scenes = [
  ['far', 3, 6, 0, [[2, 4], [5, 4], [3, 2], [1, 2], [0, 0]]], ['nearer', 3, 5, 0, [[3, 3], [1, 1], [5, 2], [6, 5], [0, 0]]], ['beside', 3, 4, 0, [[3, 3], [1, 1], [5, 2], [6, 5], [0, 0]]],
  ['mist', 3, 6, 0, [[2, 4], [4, 5], [3, 2], [1, 2], [0, 0]], 192], ['house', 3, 1, 0, [[1, 0], [6, 0], [6, 3], [6, 5], [0, 6]]], ['church', 2, 3, 1, [[4, 3], [5, 1], [6, 5], [0, 0], [0, 6]]],
];
await run(60, (g, n, p) => { if (n === 55) save('title', p); });
for (const [name, x, y, f, figs, mist] of scenes) await run(260, (g, n, p) => {
  if (n >= 90 && n < 100) g.fire(true); if (n >= 100 && n < 140) g.fire(false);
  if (n >= 140) { g.fire(true); g.poke('px', x); g.poke('py', y); g.poke('facing', f); g.poke('thick', mist ?? 0); figs.forEach(([a, b], i) => { g.poke('figx', a, i); g.poke('figy', b, i); }); }
  if (n === 235) save(name, p);
});
