// snapyt.app orqali YouTube videoni 1080p MP4 qilib yuklaydi.
// Foydalanish: node snapyt_get.js <YouTubeID> <papka>   (Playwright + Chromium kerak)
// usage: node get.js <videoId> <outdir>
const { chromium } = require('playwright');
(async () => {
  const [id,out]=process.argv.slice(2);
  const b = await chromium.launch(); const ctx = await b.newContext({acceptDownloads:true}); const p = await ctx.newPage();
  p.on('popup', pp => pp.close().catch(()=>{}));
  p.on('response', async r => { const u=r.url(); if (/snapyt/.test(u) && /ajax/.test(u) && !/ping|force_download/.test(u)) { try{const t=(await r.text()); if(t.length<400) console.log('R', t);}catch(e){} } });
  await p.goto('https://www.snapyt.app/', {waitUntil:'domcontentloaded', timeout:60000});
  await p.fill('#video-url', 'https://www.youtube.com/watch?v='+id);
  await p.click('#submit-url');
  const a = await p.waitForSelector('a:has-text("Prepare HD Download")', {timeout:90000});
  await a.click({force:true});
  await p.waitForURL(/video-preview/, {timeout:60000});
  await p.waitForTimeout(8000);
  // choose quality on the HD select: prefer 1080p H.264 MP4, then 720p
  const sels = await p.$$('select');
  let chosen=null;
  for (const s of sels) {
    const opts = await s.$$eval('option', os=>os.map(o=>({v:o.value,t:o.innerText})));
    if (!opts.some(o=>/1080|720/.test(o.t))) continue;
    const pick = opts.find(o=>/^1080p\d* MP4 ·/.test(o.t)) || opts.find(o=>/^720p\d* MP4 ·/.test(o.t)) || opts.find(o=>/^1080p/.test(o.t));
    if (pick) { await s.selectOption(pick.v).catch(()=>{}); chosen=pick.t; }
  }
  console.log('chosen', chosen);
  const dl = p.waitForEvent('download', {timeout:900000});
  await p.click('a:has-text("Prepare HD Download")', {force:true});
  const d = await dl;
  await d.saveAs(out+'/'+id+'.mp4');
  console.log('SAVED', id, d.suggestedFilename());
  await b.close();
})().catch(e=>{console.log('FAIL', e.message.split('\n')[0]); process.exit(1);});
