// Usage: node snapyt.js <youtube_url> <out.mp4>
// Downloads via https://www.snapyt.app, choosing best H.264 MP4 (1080p > 720p > 480p > 360p combined).
const { chromium } = require('playwright');
const [url, out, qarg] = process.argv.slice(2);
const QUALS = (qarg || '1080p,720p,480p').split(',');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ acceptDownloads: true }); const p = await ctx.newPage();
  ctx.on('page', np => { if (np !== p) np.close().catch(()=>{}); });
  await p.goto('https://www.snapyt.app/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.fill('#video-url', url); await p.press('#video-url', 'Enter');
  await p.waitForURL(/video-preview/, { timeout: 90000 });
  await p.waitForSelector('#fmt-select', { timeout: 60000 }); await p.waitForTimeout(2500);
  const opts = await p.$$eval('#fmt-select option', os => os.map(o => ({ v: o.value, t: o.textContent.trim(), kind: o.dataset.kind })));
  const pick = QUALS.map(q => opts.find(o => o.kind === 'video-only' && o.t.startsWith(q) && / MP4 · /.test(o.t) && !/AV1/.test(o.t))).find(Boolean)
            || opts.find(o => o.kind === 'video+audio');
  if (!pick) throw new Error('no format; options=' + JSON.stringify(opts.slice(0,5)));
  console.log('PICK', pick.t);
  await p.selectOption('#fmt-select', pick.v);
  const dlP = p.waitForEvent('download', { timeout: 400000 });
  await p.click('#download-link');
  const dl = await dlP; await dl.saveAs(out); console.log('SAVED', out, dl.suggestedFilename());
  await b.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
