// Plays the game on its web page, in a Chrome with no window: node test/page.mjs [address] [folder for pictures]
// Uses the Chrome driver in ../trailerwright. With no address it serves site/ itself.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { chrome } from '../../trailerwright/tools/chrome.mjs';
const site = fileURLToPath(new URL('../site/', import.meta.url)), [address, shots] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.jpg': 'image/jpeg', '.png': 'image/png', '.mp3': 'audio/mpeg', '.mp4': 'video/mp4', '.vtt': 'text/vtt', '.woff2': 'font/woff2', '.pdf': 'application/pdf' };
const server = http.createServer((q, r) => { let f = path.join(site, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, b) => { r.writeHead(e ? 404 : 200, { 'content-type': TYPES[path.extname(f)] ?? 'application/octet-stream' }); r.end(b); }); });
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const url = address || `http://127.0.0.1:${server.address().port}/`; let bad = 0;
const is = (ok, what) => { if (!ok) bad++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`); };
// How bright the middle of the screen element is, from a picture of the page
const bright = async (c) => { const r = JSON.parse(await c.js(`(() => { const b = document.getElementById('screen').getBoundingClientRect(); return JSON.stringify({ x: b.x + scrollX, y: b.y + scrollY, width: b.width, height: b.height, scale: .25 }); })()`));
  const { data } = await c.send('Page.captureScreenshot', { format: 'png', clip: r });
  return c.js(`(async () => { const i = new Image(); i.src = 'data:image/png;base64,${data}'; await i.decode(); const k = document.createElement('canvas'); k.width = i.width; k.height = i.height; const g = k.getContext('2d'); g.drawImage(i, 0, 0); const d = g.getImageData(4, 4, i.width - 8, i.height - 8).data; let s = 0; for (let j = 0; j < d.length; j += 4) s += d[j] + d[j + 1] + d[j + 2]; return s / (d.length / 4) / 3; })()`); };
const until = async (c, test, ms) => { let v; for (const end = Date.now() + ms; Date.now() < end; await c.wait(120)) { v = await bright(c); if (test(v)) return v; } return -v; };
const space = (c, down) => c.send('Input.dispatchKeyEvent', { type: down ? 'keyDown' : 'keyUp', key: ' ', code: 'Space', windowsVirtualKeyCode: 32 });

for (const [kind, size] of [['desktop', { width: 1440, height: 900 }], ['phone', { width: 390, height: 844, mobile: true }]]) {
  const c = await chrome(url, size);
  is(await c.js('document.documentElement.scrollWidth <= innerWidth'), `${kind}: no sideways scrolling`);
  await c.js(`document.querySelectorAll('img').forEach((i) => { i.loading = 'eager'; })`);
  is(await c.until(`[...document.images].every((i) => i.complete && i.naturalWidth)`, 15000), `${kind}: every picture loads`);
  is(await c.js(`document.fonts.load('20px Fell').then((f) => f.length > 0)`), `${kind}: the type loads`);
  if (shots) await c.shot(`${shots}/${kind}.png`, true);
  if (kind === 'desktop') {
    // Listen to what the emulator sends to the speakers
    await c.js(`(() => { const go = AudioNode.prototype.connect; window.loud = () => 0; AudioNode.prototype.connect = function (to, ...x) { if (to === this.context.destination && !this.tapped) { this.tapped = true; const a = this.context.createAnalyser(); a.fftSize = 2048; go.call(this, a); const b = new Float32Array(2048); window.loud = () => { a.getFloatTimeDomainData(b); const m = b.reduce((p, v) => p + v, 0) / b.length; return Math.sqrt(b.reduce((p, v) => p + (v - m) ** 2, 0) / b.length); }; } return go.call(this, to, ...x); }; })()`);
    await c.js(`document.getElementById('screen').scrollIntoView({ block: 'center' }); document.getElementById('power').click()`);
    is(await c.until(`document.getElementById('cover').hidden`, 30000), 'the game starts');
    await until(c, (v) => v > 8, 8000); await c.wait(600);
    await space(c, true); await c.wait(200); await space(c, false);
    is(await until(c, (v) => v >= 0 && v < 4, 8000) >= 0, 'fire starts it, and it is dark');
    let most = 0; for (let k = 0; k < 40; k++) { most = Math.max(most, await c.js('window.loud()')); await c.wait(100); }
    is(most > .003, `there is something to hear in the dark (${most.toFixed(4)})`);
    await space(c, true); is(await until(c, (v) => v > 25, 8000) > 0, 'hold fire, and there is the field');
    if (shots) await c.shot(`${shots}/playing.png`);
    await space(c, false); is(await until(c, (v) => v < 4, 5000) >= 0, 'let go, and it is dark again');
    await c.js(`document.getElementById('lights').click()`); await c.wait(300);
    is(await c.js(`(() => { const b = document.getElementById('screen').getBoundingClientRect(); return b.top >= 0 && b.bottom <= innerHeight && b.width > 700 && document.activeElement.id === 'screen'; })()`), 'lights off: only the game, whole and big');
    await space(c, true); await c.wait(900); if (shots) await c.shot(`${shots}/lights-off.png`); await space(c, false);
    await c.key('Escape', 'Escape', 27); is(!(await c.js(`document.body.classList.contains('lights-off')`)), 'Escape puts the lights on');
  }
  is(!c.errors.length, `${kind}: no errors ${c.errors.join(' | ').slice(0, 300)}`); await c.close();
}
server.close(); console.log(bad ? `${bad} failed` : 'all ok'); process.exit(bad ? 1 : 0);
