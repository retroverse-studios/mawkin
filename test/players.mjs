// Two pretend players, to see whether listening pays. Both remember where the scarecrows stood and
// keep away from the mawkin. Neither knows whose pocket the key is in.
//   blinker   never listens: opens their eyes again as soon as they can, and tries the nearest pocket
//   listener  stands in the dark until the key clinks, and rules out scarecrows by how loud it was
// In the corn they know only what they have seen, one square at a time, and can't tell which one is the mawkin unless it stands
// where there was nobody before. The blinker tries everyone they meet. The listener goes where the clinks say the key could be.
// node test/players.mjs [games each] [corn]. 14 each takes about 20 seconds
import { spawn } from 'node:child_process';
import { run, at } from './run.mjs';
const WAYS = [[0, -1], [1, 0], [0, 1], [-1, 0]], LIMIT = 4500, LONG = 9000;
const far = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]), loud = (d) => (d < 2 ? 6 : d < 4 ? 7 : d < 6 ? 8 : 9);

export async function game(kind, k) {
  let on = false, begun = 0, end = null, open = false, press = 0, heard = false, breath = false, maybe = [1, 2, 3, 4], searches = 0, going = null;
  await run(LIMIT, (g, n) => {
    if (!on) { on = true; const cpu = g.board.getCpu(); g.bus.event.read.addHandler(() => {
      const a = g.bus.getLastAddresBusValue() & 0x1fff;
      if (a === (at.Won & 0x1fff)) end ??= ['in', g.n]; else if (a === (at.Caught & 0x1fff)) end ??= ['caught', g.n]; else if (a === (at.Begin & 0x1fff)) begun ||= g.n;
      else if (a === (at.Clip & 0x1fff)) { const x = cpu.state.x; if (x === 3) breath = true; if (x === 4) { searches++; maybe = maybe.filter((i) => i !== going); } if (x >= 6) { heard = true; const me = [g.peek('px'), g.peek('py')]; maybe = maybe.filter((i) => loud(far(me, [g.peek('figx', i), g.peek('figy', i)])) === x); } }
    }); }
    if (end) return 'stop';
    if (n < 70 + k * 5) return null;
    if (!begun) return g.fire(true);
    const me = [g.peek('px'), g.peek('py')], c = g.folk(), has = g.peek('haskey'), sting = g.peek('sting');
    if (open && (sting > 150 || g.peek('needrel'))) { open = false; heard = false; breath = false; }
    else if (!open && !g.peek('needrel') && sting < 95 && g.peek('shutT') >= 22) { if (kind === 'blinker' || heard || breath || has || maybe.length < 2) open = true; }
    g.fire(open);
    if (!open || g.peek('lid') > 20 || g.peek('moveT') || press) { press = Math.max(0, press - 1); return g.stick(null); }
    if (kind === 'listener' && !has && maybe.length > 1 && !heard && far(me, c[0]) > 2) { open = false; g.fire(false); return g.stick(null); }
    if (!maybe.length) maybe = [1, 2, 3, 4];
    going = maybe.toSorted((a, b) => far(me, c[a]) - far(me, c[b]))[0];
    const goal = has ? [3, -1] : c[going];
    let path = null;
    for (const shy of [true, false]) { const stop = new Set(c.map(String)), from = { [me]: null }, q = [me]; if (shy) for (const [x, y] of WAYS) stop.add(String([c[0][0] + x, c[0][1] + y]));
      while (q.length && !path) { const a = q.shift(); for (const [x, y] of WAYS) { const b = [a[0] + x, a[1] + y]; if (String(b) === String(goal)) { from[b] = a; path = b; while (String(from[path]) !== String(me)) path = from[path]; break; } if (b[0] < 0 || b[0] > 6 || b[1] < 0 || b[1] > 6 || stop.has(String(b)) || String(b) in from) continue; from[b] = a; q.push(b); } }
      if (path) break; }
    if (!path) return g.stick(null);
    const f = WAYS.findIndex(([x, y]) => me[0] + x === path[0] && me[1] + y === path[1]), turn = (f - g.peek('facing')) & 3;
    g.stick(turn === 0 ? 'up' : turn === 3 ? 'left' : 'right'); press = 2;
  });
  return { kind, k, end: end?.[0] ?? 'time', secs: Math.round(((end?.[1] ?? LIMIT) - begun) / 60), searches };
}

export async function corn(kind, k) {
  let on = false, begun = 0, end = null, open = false, press = 0, heard = false, breath = false, searches = 0, going = null;
  const maybe = new Set(), empty = new Set(), folk = new Set(), key = (a) => String(a), un = (s) => s.split(',').map(Number);
  for (let x = 0; x < 7; x++) for (let y = 1; y < 6; y++) maybe.add(key([x, y]));
  await run(LONG, (g, n) => {
    if (!on) { on = true; const cpu = g.board.getCpu(); g.bus.event.read.addHandler(() => {
      const a = g.bus.getLastAddresBusValue() & 0x1fff;
      if (a === (at.Won & 0x1fff)) end ??= ['in', g.n]; else if (a === (at.Caught & 0x1fff)) end ??= ['caught', g.n]; else if (a === (at.Begin & 0x1fff)) begun ||= g.n;
      else if (a === (at.Clip & 0x1fff)) { const x = cpu.state.x; if (x === 3) breath = true; if (x === 4) { searches++; maybe.delete(key(going)); }
        if (x >= 6 && x < 10) { heard = true; const me = [g.peek('px'), g.peek('py')]; if (kind === 'listener') for (const c of [...maybe]) if (loud(far(me, un(c))) !== x) maybe.delete(c); } }
    }); }
    if (n < 20) g.poke('place', 1); if (end) return 'stop';
    if (n < 70 + k * 5) return null;
    if (!begun) return g.fire(true);
    const me = [g.peek('px'), g.peek('py')], f = g.peek('facing'), has = g.peek('haskey'), sting = g.peek('sting');
    if (open && (sting > 150 || g.peek('needrel'))) { open = false; heard = false; breath = false; }
    else if (!open && !g.peek('needrel') && sting < 95 && g.peek('shutT') >= 22) { if (kind === 'blinker' || heard || breath || has) open = true; }
    g.fire(open);
    if (!open || g.peek('lid') > 20 || g.peek('moveT') || press) { press = Math.max(0, press - 1); return g.stick(null); }
    const all = g.folk().map(key), [ax, ay] = WAYS[f], [rx, ry] = WAYS[(f + 1) & 3];                 // what is in front of them
    for (const s of [-1, 0, 1]) { const c = key([me[0] + ax + s * rx, me[1] + ay + s * ry]);
      if (all.includes(c)) { if (empty.has(c)) maybe.delete(c); folk.add(c); } else { empty.add(c); maybe.delete(c); folk.delete(c); } }
    let path = null; const bfs = (goal) => { const from = { [me]: null }, q = [me]; while (q.length) { const a = q.shift(); for (const [x, y] of WAYS) { const b = [a[0] + x, a[1] + y]; if (key(b) === key(goal)) { from[b] = a; let p = b, len = 1; while (key(from[p]) !== key(me)) { p = from[p]; len++; } return [p, len]; } if (b[0] < 0 || b[0] > 6 || b[1] < 0 || b[1] > 6 || folk.has(key(b)) || key(b) in from) continue; from[b] = a; q.push(b); } } return null; };
    if (has) { path = bfs([3, -1]); going = null; } else { const ways = [...maybe].map((c) => [c, bfs(un(c))]).filter(([, w]) => w).sort((a, b) => a[1][1] - b[1][1]); if (ways.length) { going = un(ways[0][0]); path = ways[0][1]; } }
    if (!path) return g.stick(null);
    const p = path[0], turn = (WAYS.findIndex(([x, y]) => me[0] + x === p[0] && me[1] + y === p[1]) - f) & 3;
    g.stick(turn === 0 ? 'up' : turn === 3 ? 'left' : 'right'); press = 2;
  });
  return { kind, k, end: end?.[0] ?? 'time', secs: Math.round(((end?.[1] ?? LONG) - begun) / 60), searches };
}

if (process.argv[1].endsWith('players.mjs')) {
  if (/er$/.test(process.argv[2])) console.log(JSON.stringify(await (process.argv[4] ? corn : game)(process.argv[2], +process.argv[3])));
  else {
    const where = process.argv[3] ? ['corn'] : [], count = +(process.argv[2] ?? 14), jobs = Array.from({ length: count * 2 }, (_, i) => [i % 2 ? 'listener' : 'blinker', String(1 + (i >> 1) * 7 % 53), ...where]), got = [];
    const one = () => new Promise((done) => { const j = jobs.shift(); if (!j) return done(); let out = ''; const c = spawn(process.execPath, [process.argv[1], ...j]); c.stdout.on('data', (d) => { out += d; }); c.stderr.on('data', (d) => process.stderr.write(d)); c.on('close', () => { try { got.push(JSON.parse(out)); } catch { console.log('no result', j); } one().then(done); }); });
    await Promise.all(Array.from({ length: 5 }, one));
    for (const kind of ['blinker', 'listener']) { const g = got.filter((x) => x.kind === kind), w = g.filter((x) => x.end === 'in'), mean = (v) => (v.reduce((a, b) => a + b, 0) / (v.length || 1)).toFixed(1); console.log(`${kind}: got in ${w.length} of ${g.length}, caught ${g.filter((x) => x.end === 'caught').length}, out of time ${g.filter((x) => x.end === 'time').length}; ${mean(w.map((x) => x.secs))} s to win, ${mean(g.map((x) => x.searches))} pockets each`); }
  }
}
