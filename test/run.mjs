// Drives the cartridge in 6502.ts, from Picture Cart. Shared by the check and the pictures.
import fs from 'node:fs';
import zlib from 'node:zlib';
import { createRequire } from 'node:module';
import { play } from '../../picture-cart/tools/emulator.mjs';
const require = createRequire(new URL('../../picture-cart/package.json', import.meta.url)), un = (m) => m.default ?? m;
// It does not know a 3E cartridge over 32K when it sees one, so it is told
const Factory = un(require('6502.ts/lib/machine/stella/cartridge/CartridgeFactory')), Info = un(require('6502.ts/lib/machine/stella/cartridge/CartridgeInfo')), make = Factory.prototype.createCartridge;
Factory.prototype.createCartridge = function (rom) { return make.call(this, rom, Info.CartridgeType.bankswitch_3E); };
export const rom = fs.readFileSync(new URL('../build/mawkin.bin', import.meta.url));
export const at = Object.fromEntries(fs.readFileSync(new URL('../build/mawkin.sym', import.meta.url), 'utf8').split('\n').map((l) => l.trim().split(/\s+/)).filter((w) => w.length > 1).map(([n, v]) => [n, parseInt(v, 16)]));

export class Game {
  constructor(board) { this.board = board; this.bus = board.getBus(); this.joy = board.getJoystick0(); }
  peek(name, i = 0) { return this.bus.peek(at[name] + i); }
  poke(name, v, i = 0) { this.bus.write(at[name] + i, v); }
  fire(on) { this.joy.getFire().toggle(on); }
  // everyone in the place: the mawkin is number 0, and the scarecrows follow it
  folk() { return Array.from({ length: this.peek('last') + 1 }, (_, i) => [this.peek('figx', i), this.peek('figy', i)]); }
  put(all) { all.forEach(([x, y], i) => { this.poke('figx', x, i); this.poke('figy', y, i); }); }
  stick(way) { for (const [w, get] of [['up', 'getUp'], ['down', 'getDown'], ['left', 'getLeft'], ['right', 'getRight']]) this.joy[get]().toggle(w === way); }
}
// `each` can return 'stop'. `lines` is the length of each TV frame, measured in processor cycles from one VSYNC to the next. (The
// emulator's own `syncs` stays empty here: this cartridge writes the TV registers at their second address.)
export async function run(count, each, before) {
  let g, cycle = 0, last = null, on = 0; const lines = [];
  const stop = {};
  await play(rom, count, (board, n, pic) => { g.n = n; if (each(g, n, pic) === 'stop') throw stop; }, (board) => {
    g = new Game(board); g.cycle = () => cycle;
    board.cpuClock.addHandler((c) => { cycle += c; });
    g.bus.event.write.addHandler(() => { if ((g.bus.getLastAddresBusValue() & 0x10bf) !== 0) return; const v = g.bus.getLastDataBusValue() & 2; if (v && !on) { if (last !== null) lines.push(Math.round((cycle - last) / 7.6) / 10); last = cycle; } on = v; });
    before?.(board);
  }).catch((e) => { if (e !== stop) throw e; });
  return { lines };
}

export function png(file, pics, scale = [4, 2], across = 4) {        // a sheet of screens
  const w = pics[0].width, h = 200, [sx, sy] = scale, rows = Math.ceil(pics.length / across), W = across * (w * sx + 8), H = rows * (h * sy + 8), raw = Buffer.alloc((W * 3 + 1) * H, 60);
  for (let y = 0; y < H; y++) raw[y * (W * 3 + 1)] = 0;
  pics.forEach((p, k) => { const ox = (k % across) * (w * sx + 8), oy = Math.floor(k / across) * (h * sy + 8); for (let y = 0; y < h * sy; y++) for (let x = 0; x < w * sx; x++) { const c = p.pixels[Math.floor(y / sy) * w + Math.floor(x / sx)], o = (oy + y) * (W * 3 + 1) + 1 + (ox + x) * 3; raw[o] = c & 255; raw[o + 1] = (c >> 8) & 255; raw[o + 2] = (c >> 16) & 255; } });
  const crc = (b) => { let c = ~0; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (0xedb88320 & -(c & 1)); } return ~c >>> 0; };
  const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(b.length + 8); o.writeUInt32BE(d.length); b.copy(o, 4); o.writeUInt32BE(crc(b), b.length + 4); return o; };
  const head = Buffer.alloc(13); head.writeUInt32BE(W); head.writeUInt32BE(H, 4); head[8] = 8; head[9] = 2;
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]));
}
