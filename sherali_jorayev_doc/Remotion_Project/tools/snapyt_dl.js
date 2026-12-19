// Usage: node dl.js <youtube_url> <out_file.mp4> [maxHeight]
// Opens snapyt.app, pastes the YouTube link, picks the best H.264 MP4 <= maxHeight, clicks Download.
// If snapyt fails on that format, tries the next lower one.
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [url, out, maxH='1080'] = process.argv.slice(2);
  const b = await chromium.launch();
  const ctx = await b.newContext({acceptDownloads:true});
  const p = await ctx.newPage();
  ctx.on('page', pp => { if (pp !== p) pp.close().catch(()=>{}); });
  await p.goto('https://www.snapyt.app/', {waitUntil:'domcontentloaded', timeout:60000});
  await p.waitForSelector('#video-url');
  await p.fill('#video-url', url);
  await p.click('#submit-url');
  await p.waitForURL(/video-preview/, {timeout:90000});
  const previewUrl = p.url();
  await p.waitForSelector('#fmt-select', {timeout:60000});
  await p.waitForTimeout(3000);
  const opts = await p.$$eval('#fmt-select option', os => os.map(o=>({v:o.value, t:o.textContent.trim()})));
  const cand = opts.map(o => { const m=o.t.match(/(\d+)p MP4 ·/); return m && !/AV1/.test(o.t) ? {...o, h:+m[1]} : null; })
                   .filter(o => o && o.h <= +maxH).sort((a,b)=>b.h-a.h);
  for (const [i, c] of cand.slice(0,3).entries()) {
    if (i > 0) { await p.goto(previewUrl, {waitUntil:'domcontentloaded', timeout:90000}); await p.waitForSelector('#fmt-select'); await p.waitForTimeout(3000); }
    console.log('PICK', c.t);
    await p.selectOption('#fmt-select', c.v);
    await p.waitForTimeout(800);
    const dlP = p.waitForEvent('download', {timeout:100000}).catch(()=>null);
    await p.click('#download-link');
    const d = await dlP;
    if (!d) { console.log('FAIL_FMT', c.t); continue; }
    console.log('DLURL', d.url().slice(0,160));
    await d.saveAs(out);
    if (fs.statSync(out).size < 100000) { console.log('TINY'); continue; }
    console.log('SAVED', out, fs.statSync(out).size, c.t);
    await b.close(); return;
  }
  await b.close(); process.exit(3);
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
