// loader.to saytini brauzerda ishlatib YouTube videosini yuklaydi: node loader.js <out.mp4> <ytid> [format]
const {chromium}=require('playwright');const {execFileSync}=require('child_process');
(async()=>{const [out,id,fmt='1080']=process.argv.slice(2);
const b=await chromium.launch();const c=await b.newContext();const p=await c.newPage();
c.on('page',x=>{if(x!==p)x.close().catch(()=>{})});
let url=null,last='';
p.on('response',async r=>{if(/\/api\/(v2\/download|progress)/.test(r.url())){const t=await r.text().catch(()=> '');last=t;try{const j=JSON.parse(t);if(j.download_url)url=j.download_url}catch{}}});
await p.goto('https://en.loader.to/4/',{waitUntil:'domcontentloaded',timeout:30000});
await p.fill('#link','https://www.youtube.com/watch?v='+id);await p.selectOption('#format',fmt);
await p.evaluate(()=>document.getElementById('load').click());
const t0=Date.now();while(!url&&Date.now()-t0<100000)await p.waitForTimeout(500);
if(!url){console.log(id,'FAIL',last.slice(0,300));await p.screenshot({path:out+'.png'});await b.close();process.exit(1)}
await b.close();
execFileSync('curl',['-sSL','--fail','-m','900','-o',out,url]);
console.log(id,'OK',((Date.now()-t0)/1000|0)+'s',execFileSync('ffprobe',['-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate:format=duration,size','-of','csv=p=0',out]).toString().replace(/\n/g,' '));
})().catch(e=>{console.log('ERR',e.message.slice(0,300));process.exit(1)});
