// Samples Mixamo FBX motions (joint world positions, 30 fps) into web/mocap.json.
// usage (from engine/): node tools/mocap_extract.mjs <dir-with-fbx> [Name1,Name2,...]
// FBX source: HF dataset Linzhan/Mixamo-Animations-Characters, folder animation_motion/ (motions only, never the characters).
import { chromium } from 'playwright'; import http from 'http'; import fs from 'fs'; import path from 'path';
const [,, fbxDir, only] = process.argv;
const web = path.resolve('web');
const names = (only ? only.split(',') : fs.readdirSync(fbxDir).filter((f) => f.endsWith('.fbx')).map((f) => f.slice(0, -4)));
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const p = u.startsWith('/mixamo/') ? path.join(path.resolve(fbxDir), u.slice(8)) : path.join(web, u);
  if (!fs.existsSync(p)) { s.writeHead(404); return s.end(); }
  s.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : p.endsWith('.html') ? 'text/html' : 'application/octet-stream' });
  fs.createReadStream(p).pipe(s);
}).listen(0);
await new Promise((r) => srv.on('listening', r));
const b = await chromium.launch(); const pg = await b.newPage();
await pg.goto(`http://localhost:${srv.address().port}/mocap.html`); await pg.waitForFunction(() => window.ready);
const out = fs.existsSync('web/mocap.json') ? JSON.parse(fs.readFileSync('web/mocap.json', 'utf8')) : {};
for (const n of names) {
  const r = await pg.evaluate((n) => window.extract(n), n);
  if (r.err) { console.log('skip', n, r.err); continue; }
  out[n] = r; console.log('ok', n, r.frames.length, 'frames');
}
fs.writeFileSync('web/mocap.json', JSON.stringify(out));
await b.close(); srv.close();
