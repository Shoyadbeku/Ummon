// node ld.js <youtubeId> <out> [height]: downloads through the loader.to web form
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [id,out,h='1080']=process.argv.slice(2);const b=await chromium.launch();const c=await b.newContext({acceptDownloads:true});const p=await c.newPage();
c.on('page',q=>{if(q!==p)q.close().catch(()=>{})});
let url=null,dl=null;p.on('download',d=>{dl=d});
p.on('response',async r=>{if(/progress|download\.php|ajax/.test(r.url())){try{const j=await r.json();if(process.env.V)console.log(r.url().slice(0,140),JSON.stringify(j).slice(0,250));if(j.download_url)url=j.download_url;if(j.text&&j.text!==p._t){p._t=j.text;console.log(j.text,j.progress)}}catch(e){}}});
await p.goto('https://en.loader.to/4/',{waitUntil:'domcontentloaded',timeout:40000});await p.waitForTimeout(2500);
await p.fill('#link','https://www.youtube.com/watch?v='+id);
await p.selectOption('#format',{label:`MP4 (${h}p)`});
await p.evaluate(()=>document.querySelector('#load').click());
for(let i=0;i<(+process.env.W||300)&&!url&&!dl;i++)await p.waitForTimeout(1000);
if(process.env.V){await p.screenshot({path:'ld.png'})}
if(dl){await dl.saveAs(out);console.log('SAVED',fs.statSync(out).size)}
else console.log(url?'URL '+url:'NO_URL');
await b.close()})().catch(e=>{console.log('ERR',e.message.slice(0,300));process.exit(1)})
