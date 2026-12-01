// usage: node snap_dl.js <youtube_url> <out.mp4> [listonly]
const { chromium } = require('playwright');
(async () => {
  const [url, out, listonly] = process.argv.slice(2);
  const b = await chromium.launch(); const ctx = await b.newContext({acceptDownloads:true}); const p = await ctx.newPage();
  await p.route(/chagnougroalry|sharethis|liadm|doubleclick|googlesyndication/, r => r.abort());
  await p.goto('https://www.snapyt.app/', {waitUntil:'domcontentloaded', timeout:60000});
  const inp = await p.$('input[type=text], input[type=url], input[name=q], input[type=search]');
  await inp.fill(url); await inp.press('Enter');
  try { await p.waitForSelector('a[href*="snapyt_force_download"]', {timeout:60000}); } catch(e) { console.log('NOLINKS'); await b.close(); process.exit(2); }
  await p.waitForTimeout(3000);
  const opts = await p.$$eval('#fmt-select option', els => els.map(e => ({label:e.dataset.label, kind:e.dataset.kind, href:e.dataset.force, bytes:+(e.dataset.bytes||0)})));
  opts.forEach((o,i)=>console.log('OPT', i, o.label, o.kind, o.bytes));
  const rank = o => { const m=(o.label||'').match(/(\d+)p/); let h=m?+m[1]:0; if(h>1080) h=-1; return h*10 + (o.kind==='video+audio'?1:0); };
  const best = opts.filter(o=>/mp4/i.test(o.label||'')).sort((a,b)=>rank(b)-rank(a))[0];
  const rows = await p.$$eval('a[href*="snapyt_force_download"]', els => els.map(e => {
     const tr = e.closest('tr,li,.vdpv-row,div'); return {txt:(tr? tr.innerText: e.innerText).replace(/\s+/g,' ').trim().slice(0,120), href:e.href}; }));
  const title = await p.title();
  console.log('TITLE', title);
  rows.forEach((r,i)=>console.log('FMT', i, r.txt, '|', (r.href.match(/fmt=\d+/)||[''])[0], (r.href.match(/tg=\d+/)||[''])[0]));
  if (listonly) { await b.close(); return; }
  // choose: prefer highest tg among video+audio mp4 itags 22/18, else first
  const pref = ['tg=22','tg=18'];
  let pick = rows.find(r=>r.href.includes(pref[0])) || rows.find(r=>r.href.includes(pref[1])) || rows[0];
  if (best && !process.env.LOWQ) pick = {txt:best.label+' '+best.kind, href:best.href};
  console.log('PICK', pick.txt);
  const [dl] = await Promise.all([p.waitForEvent('download', {timeout:300000}), p.evaluate(h => { const a=document.createElement('a'); a.href=h; document.body.appendChild(a); a.click(); }, pick.href)]);
  await dl.saveAs(out); console.log('SAVED', out);
  await b.close();
})().catch(e=>{console.error('ERR', e.message); process.exit(1)});
