// Downloads one YouTube video through https://www.snapyt.app (browser automation with Playwright).
// Usage: node tools/snapyt_download.js <youtube_url> <out.mp4>
// Usage: node snapdl.js <youtube_url> <out.mp4>  — downloads via snapyt.app UI
const {chromium}=require('playwright');
(async()=>{const [url,out]=process.argv.slice(2);const b=await chromium.launch();const ctx=await b.newContext({acceptDownloads:true});const p=await ctx.newPage();
ctx.on('page',np=>{if(np!==p) np.close().catch(()=>{})});
try{
await p.goto('https://www.snapyt.app/v2/',{waitUntil:'domcontentloaded',timeout:60000});
await p.waitForTimeout(2500);
await p.fill('#video-url',url);await p.click('#submit-url');
await p.waitForURL(/video-preview/,{timeout:90000});await p.waitForTimeout(5000);
const opts=await p.$$eval('#fmt-select option',o=>o.map(x=>({v:x.value,t:x.textContent.trim(),k:x.dataset.kind})));
const pref=[/^1080p MP4 ·/,/^720p MP4 ·/,/1080p/,/720p/,/^480p MP4 ·/,/360p MP4/];let chosen=null;
const mb=t=>{const m=t.match(/([\d.]+)\s*(MB|GB|KB)/);if(!m)return 0;return +m[1]*(m[2]=='GB'?1024:m[2]=='KB'?1/1024:1)};
for(const r of pref){chosen=opts.find(x=>r.test(x.t.replace(/^★\s*/,''))&&!/AV1|WEBM/.test(x.t)&&x.k!=='audio'&&(mb(x.t)<70||/360p/.test(x.t)));if(chosen)break}
if(chosen) await p.selectOption('#fmt-select',chosen.v);
console.log('chosen',chosen&&chosen.t);await p.waitForTimeout(800);
let ok=false;
try{const [dl]=await Promise.all([p.waitForEvent('download',{timeout:150000}),p.click('#download-link')]);
await dl.saveAs(out);console.log('saved',out,dl.suggestedFilename());ok=true;}catch(e){console.log('ui download failed, trying snapyt force link:',e.message.slice(0,80))}
if(!ok){const force=await p.$eval('#fmt-select',s=>s.selectedOptions[0].dataset.force||'');
 if(!force) throw new Error('no force url');
 const r=await ctx.request.get(force,{timeout:300000,headers:{referer:p.url()}});
 const b=await r.body();if(r.status()!==200||b.length<100000) throw new Error('force status '+r.status()+' len '+b.length);
 require('fs').writeFileSync(out,b);console.log('saved(force)',out,b.length);}
}catch(e){console.log('FAIL',e.message.slice(0,300));await p.screenshot({path:out+'.fail.png'});process.exitCode=1}
await b.close();})();
