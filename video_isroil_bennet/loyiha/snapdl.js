// usage: node snapdl.js <youtube_url> <out.mp4> [hd=1]
const { chromium } = require('playwright');
(async () => {
  const [url, out, hd='1'] = process.argv.slice(2);
  const b = await chromium.launch(); const ctx = await b.newContext({acceptDownloads:true}); const p = await ctx.newPage();
  await p.goto('https://www.snapyt.app/', {waitUntil:'domcontentloaded', timeout:60000});
  const inp = p.locator('input[type=url], input[type=text]').first();
  await inp.fill(url);
  await Promise.all([p.waitForURL(/video-preview/, {timeout:150000}), inp.press('Enter')]);
  await p.waitForTimeout(5000);
  const opts = await p.$$eval('select option', os => os.map(o => o.value + ' :: ' + o.textContent.trim()));
  console.log('OPTIONS', JSON.stringify(opts));
  if (hd === '1') {
    // pick best quality <=1080 in any select
    const sel = await p.$('select');
    if (sel) {
      const best = await sel.$$eval('option', os => { const c = os.map(o=>({v:o.value,t:o.textContent})).filter(o=>/1080/.test(o.t)); const d = os.map(o=>({v:o.value,t:o.textContent})).filter(o=>/720/.test(o.t)); return (c[0]||d[0]||{}).v; });
      if (best) { await sel.selectOption(best); console.log('selected', best); await p.waitForTimeout(1500); }
    }
    const hdBtn = p.getByText('Prepare HD Download');
    if (await hdBtn.count()) {
      const dlP = p.waitForEvent('download', {timeout:540000});
      await hdBtn.first().click();
      const dl = await dlP; await dl.saveAs(out); console.log('HD saved', out, dl.suggestedFilename()); await b.close(); return;
    }
  }
  const dlP = p.waitForEvent('download', {timeout:300000});
  await p.getByText('Download Video').first().click();
  const dl = await dlP; await dl.saveAs(out); console.log('saved', out, dl.suggestedFilename());
  await b.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
