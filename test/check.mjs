// Plays the cartridge with no window and checks what can be checked without eyes and ears.
//   node test/check.mjs          every part, six at a time, in about a minute
//   node test/check.mjs plays:3   one of them, in the field. plays:3:1 is the same in the corn
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { run, at } from './run.mjs';

let seed = 1; const rnd = (n) => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return (seed >> 8) % n; };
const cells = (g) => g.folk(), PLACE = ['the field', 'the corn'];
const go = (g, n, place) => { if (n < 20) g.poke('place', place); };         // straight to a place, before you press fire
const WAYS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
function inView(px, py, f, [x, y], limit) {
  const [ax, ay] = WAYS[f], [rx, ry] = WAYS[(f + 1) & 3], dx = x - px, dy = y - py, d = dx * ax + dy * ay, s = dx * rx + dy * ry;
  return d >= 1 && d <= limit && Math.abs(s) <= d;
}
const frameOk = (r, what) => { const bad = r.lines.slice(3).map((v, i) => [i + 3, v]).filter(([, v]) => Math.abs(v - 262) > 0.3); assert.ok(r.lines.length > 100, 'frames were counted'); assert.equal(bad.slice(0, 12).map((b) => b.join(':')).join(' '), '', `${what}: ${bad.length} frames of the wrong length`); return r.lines.length; };


// Any old play: every TV frame is 262 lines, and it never moves in plain sight
async function plays(k, place) {
  seed = 77 + k * 1313; let was = null, hold = 0, way = null, wait = 0, moves = 0;
  const r = await run(5000, (g, n) => {
    go(g, n, place); if (n < 60) return;
    if (hold-- <= 0) { const on = rnd(5) > 0; g.fire(on); hold = on ? 40 + rnd(420) : 20 + rnd(130); }
    if (wait-- <= 0) { way = [null, 'up', 'up', 'left', 'right', 'down'][rnd(6)]; g.stick(way); wait = rnd(50); }
    const now = { m: cells(g)[0], px: g.peek('px'), py: g.peek('py'), f: g.peek('facing'), limit: g.peek('limit'), sting: g.peek('sting') };
    if (was && now.sting > was.sting && now.sting > 4 && String(was.m) !== String(now.m)) {      // eyes open for both
      moves++; assert.ok(!inView(was.px, was.py, was.f, was.m, was.limit), `it moved in plain sight, frame ${n}`);
    }
    was = now;
  });
  return `${frameOk(r, `play ${k}`)} TV frames of 262 lines; it crept ${moves} times with your eyes open, never in sight`;
}

// The same, set up to happen: you and it are put down anywhere, over and over, and you stand and look about
async function sneaks(k, place) {
  seed = 5 + k * 911; let was = null, moves = 0, looks = 0; const stings = [];
  const r = await run(5000, (g, n) => {
    go(g, n, place); if (n < 80) return; if (n < 90) return g.fire(true);
    const t = (n - 90) % 330, all = place ? 7 : 5; g.fire(t > 60);
    if (t === 58) { const spots = [...Array(49).keys()].sort(() => rnd(3) - 1), c = spots.splice(rnd(20), all + 1); c.forEach((v, i) => { const x = v % 7, y = Math.floor(v / 7); if (i < all) { g.poke('figx', x, i); g.poke('figy', y, i); } else { g.poke('px', x); g.poke('py', y); } }); g.poke('facing', rnd(4)); g.poke('sting', 0); g.poke('beat', 90); looks++; }
    g.stick(t > 160 && t < 164 ? ['left', 'right'][rnd(2)] : null);
    const now = { m: cells(g)[0], px: g.peek('px'), py: g.peek('py'), f: g.peek('facing'), limit: g.peek('limit'), t };
    stings.push(g.peek('sting'));                               // it goes up only while your eyes are open, every other frame
    if (t > 75 && was?.t === t - 1 && stings.at(-1) > stings.at(-3) && stings.at(-2) >= stings.at(-3)) {
      const near = Math.abs(was.m[0] - was.px) + Math.abs(was.m[1] - was.py);
      if (String(was.m) !== String(now.m)) { moves++; assert.ok(!inView(was.px, was.py, was.f, was.m, was.limit), `frame ${n}: it moved in plain sight`); assert.ok(!inView(now.px, now.py, now.f, now.m, now.limit), `frame ${n}: it stepped into sight: you faced ${was.f} then ${now.f}, at ${was.px},${was.py} then ${now.px},${now.py}; it went ${was.m} to ${now.m}`); assert.ok(near > 1, `frame ${n}: it took you with your eyes open`); }
    }
    was = now;
  });
  frameOk(r, `sneaks ${k}`); assert.ok(moves > 5, `only ${moves} moves`);
  return `${looks} looks about, it crept ${moves} times behind you, never into or out of sight`;
}

// The mist tells you nothing: it is up when the mawkin is far off, and down when it is beside you
async function mist() {
  seed = 41; const n4 = [0, 0, 0, 0];                       // close and clear, close and misty, far and clear, far and misty
  const r = await run(5000, (g, n) => {
    if (n < 80) return; if (n < 90) return g.fire(true);
    const t = (n - 90) % 80; g.fire(t > 40);
    if (t === 38) { g.poke('sting', 0); g.poke('gloom', 90); g.poke('px', 3); g.poke('py', 3); g.poke('facing', 0); const close = rnd(2); g.put([close ? [3, 5] : [0, 6], [0, 0], [6, 0], [6, 6], [0, 3]]); }
    if (t === 75 && g.peek('sting') > 0) n4[(far(cells(g)[0], [3, 3]) < 3 ? 0 : 2) + (g.peek('thick') ? 1 : 0)]++;
  });
  frameOk(r, 'mist'); const [a, b, c, d] = n4, near = b / (a + b), off = d / (c + d);
  assert.ok(a + b > 15 && c + d > 15, `looks: ${n4}`); assert.ok(near > 0.1 && near < 0.6 && off > 0.1 && off < 0.6, `misty looks: ${n4}`);
  return `misty in ${b} of ${a + b} looks with it close, ${d} of ${c + d} with it far off`;
}
const far = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]);

// Laying out: five of them, or seven in the corn, each with a clear square round it, and it starts in the far half
async function fields(part, place) {
  const seen = new Set(), keys = new Set(); let games = 0, slow = 0;
  for (let k = part * 14; k < part * 14 + 14; k++) { let done = false; await run(160 + k, (g, n) => {
    go(g, n, place); g.fire(n >= 70 + k && n < 90 + k);
    if (done || n < 70 + k || g.peek('py') !== 6 || !g.peek('shutT')) return;
    done = true;
    const c = cells(g); seen.add(String(c)); games++; slow = Math.max(slow, n - 70 - k); assert.equal(c.length, place ? 7 : 5);
    assert.ok(c.every(([x, y]) => x < 7 && y >= 1 && y < 6), `on the field: ${c}`); assert.ok(c[0][1] < 3, 'it starts far off'); const key = g.peek('keyfig'); keys.add(key); assert.ok(key > 0 && key < c.length, `the key is on a scarecrow, not ${key}`);
    c.forEach((a, i) => c.slice(i + 1).forEach((b) => assert.ok(Math.max(Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1])) > 1, `side by side: ${c}`)));
  }); }
  assert.equal(games, 14);
  return `${PLACE[place]} laid out ${games} times, ${seen.size} different, all fair; the key in ${keys.size} pockets; ${slow} frames at most`;
}

// Eyes shut and left shut: footsteps, its breath, and then it has you. Samples are two lines apart
async function shut(k, place) {
  const heard = []; let on = false, caught = 0;
  const r = await run(1500, (g, n) => {
    go(g, n, place);
    if (!on) { on = true; g.bus.event.write.addHandler(() => { if ((g.bus.getLastAddresBusValue() & 0x10bf) === 0x19) heard.push([g.cycle(), g.bus.getLastDataBusValue()]); });
      g.bus.event.read.addHandler(() => { if ((g.bus.getLastAddresBusValue() & 0x1fff) === (at.Caught & 0x1fff)) caught ||= g.n; }); }
    g.fire(n >= 80 && n < 90);
  });
  frameOk(r, 'eyes shut'); assert.ok(caught, 'it never came');
  // runs of samples 152 cycles apart
  const runs = []; for (let i = 1, len = 1; i < heard.length; i++) { const gap = heard[i][0] - heard[i - 1][0]; if (Math.abs(gap - 152) <= 1) len++; else { if (len > 100) runs.push(len); len = 1; } }
  assert.ok(runs.length >= 3, `sounds heard: ${runs}`); assert.ok(runs.every((l) => (l + 1) % 131 < 2 && l >= (place ? 12 : 30) * 131 - 1), `sounds cut short: ${runs}`);
  return `left in the dark, ${runs.length} recordings play (${runs.map((l) => (l / 7860).toFixed(1)).join(', ')} s), every sample two lines after the last`;
}

// A player who can see everything: finds the key and gets in, blinking when their eyes sting
async function wins(k, place) {
  const what = []; let on = false, open = false, press = 0;
  const r = await run(5200, (g, n) => {
    if (!on) { on = true; const names = ['Won', 'Caught', 'Search']; g.bus.event.read.addHandler(() => { const a = g.bus.getLastAddresBusValue() & 0x1fff; for (const w of names) if (a === (at[w] & 0x1fff) && what.at(-1)?.[0] !== w) what.push([w, g.n]); }); }
    go(g, n, place); if (n < 80 + k * 7) return;
    if (n < 95 + k * 7) return g.fire(true);
    const end = what.find(([w]) => w !== 'Search'); if (end) { g.fire(false); return n > end[1] + 120 ? 'stop' : null; }
    const sting = g.peek('sting'); if (open && sting > 150) open = false; if (!open && sting < 40) open = true;
    if (g.peek('needrel')) open = false; g.fire(open);
    if (!open || g.peek('lid') > 20 || g.peek('moveT') || press) { press = Math.max(0, press - 1); return g.stick(null); }
    const me = [g.peek('px'), g.peek('py')], c = cells(g), goal = g.peek('haskey') ? [3, -1] : c[g.peek('keyfig')];
    const stop = new Set(c.map(String)), from = { [String(me)]: null }, q = [me]; let there = null;
    while (q.length && !there) { const a = q.shift(); for (const [x, y] of WAYS) { const b = [a[0] + x, a[1] + y]; if (String(b) === String(goal)) { from[b] = a; there = b; break; } if (b[0] < 0 || b[0] > 6 || b[1] < 0 || b[1] > 6 || stop.has(String(b)) || String(b) in from) continue; from[b] = a; q.push(b); } }
    if (!there) return g.stick(null);
    let s = there; while (String(from[s]) !== String(me)) s = from[s];
    const f = WAYS.findIndex(([x, y]) => me[0] + x === s[0] && me[1] + y === s[1]), turn = (f - g.peek('facing')) & 3;
    g.stick(turn === 0 ? 'up' : turn === 3 ? 'left' : 'right'); press = 2;
  });
  frameOk(r, `win ${k}`); const last = what.find(([w]) => w !== 'Search');
  return `${last?.[0] === 'Won' ? 'got through' : last ? 'was caught' : 'did neither'}${last ? ` after ${((last[1] - 80) / 60).toFixed(0)} s` : ''}`;
}

// Caught in the field, back to the field; in at the door, on to the corn; caught there, back to the corn; out by the gate, and
// back to the title
async function again() {
  const what = []; let on = false;
  const r = await run(7000, (g, n) => {
    if (!on) { on = true; g.bus.event.read.addHandler(() => { const a = g.bus.getLastAddresBusValue() & 0x1fff; for (const w of ['Begin', 'Caught', 'Won']) if (a === (at[w] & 0x1fff) && what.at(-1)?.[0] !== w) what.push([w, g.n, g.peek('place')]); }); }
    const [w, from] = what.at(-1) ?? ['', 0], games = what.filter(([x]) => x === 'Begin').length, t = n - from; g.stick(null);
    if (w !== 'Begin') return g.fire(n > 70 && t > (w ? 1100 : 0));
    if (games === 5) return t > 10 ? 'stop' : null;
    if (games % 2) return g.fire(false);                                    // the first time in each, left in the dark
    if (t > 10 && t < 60) { g.poke('px', 3); g.poke('py', 0); g.poke('facing', 0); g.poke('haskey', 1); }
    g.fire(t > 60); if (t > 100) g.stick('up');
  });
  frameOk(r, 'again'); const order = what.map(([w, , p]) => w + p).join(' ');
  assert.equal(order, 'Begin0 Caught0 Begin0 Won0 Begin1 Caught1 Begin1 Won1 Begin0');
  return 'caught and back to the same place, in and on to the corn, caught there and back to it, out, and the title again';
}

// On the title, left, right and SELECT change the place once for each push. RESET goes back to the title and the field
async function choose() {
  const got = [];
  const r = await run(900, (g, n) => {
    const sel = g.board.getControlPanel().getSelectSwitch(), res = g.board.getControlPanel().getResetButton();
    if (n >= 60 && n < 360) { const t = n - 60, k = Math.floor(t / 60); if (k === 0 || k === 3) g.stick(t % 60 < 45 ? 'right' : null); if (k === 1 || k === 4) g.stick(t % 60 < 45 ? 'left' : null); if (k === 2) { g.stick(null); sel.toggle(t % 60 < 45); } if (t % 60 === 58) got.push(g.peek('place')); }
    if (n === 360) g.stick(null); if (n === 430) g.stick('right'); if (n === 440) g.stick(null);        // the corn or the field, whichever it is, then the other
    if (n === 500) got.push(g.peek('place')); if (n === 501) g.poke('place', 1); if (n > 500 && n < 520) g.fire(true); if (n === 520) g.fire(false);
    if (n === 640) got.push(g.peek('place'), g.peek('last')); res.toggle(n >= 641 && n < 650); if (n === 800) got.push(g.peek('place'));
  });
  frameOk(r, 'choose'); assert.equal(got.join(' '), '1 0 1 0 1 0 1 6 0');
  return 'left, right and SELECT change the place once a push, and RESET goes back to the field';
}

const PARTS = { again, choose, mist, plays, sneaks, fields, shut, wins };
const each = (name, count) => [0, 1].flatMap((place) => Array.from({ length: count }, (_, k) => `${name}:${k}:${place}`));
const all = [...each('plays', 9), 'again:0:0', ...each('sneaks', 3), ...each('fields', 3), ...each('shut', 1), 'mist:0:0', 'choose:0:0', ...each('wins', 6)];
if (process.argv[2]) { const [name, k, place] = process.argv[2].split(':'); try { console.log(`${process.argv[2]}: ${await PARTS[name](+k || 0, +place || 0)}`); } catch (e) { console.log(e.code === 'ERR_ASSERTION' ? `${e.message.split('\n')[0]} (${String(e.actual).slice(0, 80)})` : e.stack); process.exitCode = 1; } }
else {
  const queue = [...all], start = Date.now(); let bad = 0; const got = [0, 0];
  const one = () => new Promise((done) => { const p = queue.shift(); if (!p) return done(); const c = spawn(process.execPath, [process.argv[1], p]); let out = ''; c.stdout.on('data', (d) => { out += d; }); c.stderr.on('data', (d) => { out += d; }); c.on('close', (code) => { if (code) bad++; if (/got through/.test(out)) got[+p.split(':')[2]]++; console.log(code ? `${p} FAILED\n${out}` : out.trim()); one().then(done); }); });
  await Promise.all(Array.from({ length: 6 }, one));
  got.forEach((v, i) => { if (!v) { bad++; console.log(`nobody got through ${PLACE[i]}: can it be won?`); } });
  console.log(`${all.length} parts, ${bad} failed, ${((Date.now() - start) / 1000).toFixed(0)} s`); process.exitCode = bad ? 1 : 0;
}
