// node lt.js fmt id... : uses loader.to page UI, prints final download URLs
const {chromium}=require('playwright');
(async()=>{const [fmt,...ids]=process.argv.slice(2).filter(x=>x!=='--');
const b=await chromium.launch();
await Promise.all(ids.map(async id=>{
 const c=await b.newContext();const p=await c.newPage();let done=false;
 const T=Date.now(), lim=+(process.env.LIM||55)*1000;
 p.on('response',async r=>{const u=r.url();if(/api\/v2\/download|api\/progress/.test(u)){try{const j=await r.json();
   if(process.env.DBG)console.error(id,r.status(),JSON.stringify(j).slice(0,250));
   if(j.download_url&&!done){done=true;console.log(id+' '+fmt+' '+j.download_url)}}catch(e){}}});
 c.on('page',q=>{if(q!==p)q.close().catch(()=>{})});
 try{await p.goto('https://en.loader.to/4/',{waitUntil:'domcontentloaded',timeout:30000});await p.waitForTimeout(2500);
 await p.fill('#link','https://www.youtube.com/watch?v='+id);await p.selectOption('#format',fmt);
 await p.evaluate(()=>document.querySelector('#load').click());
 while(!done&&Date.now()-T<lim)await p.waitForTimeout(500);
 if(!done){console.log(id+' TIMEOUT');await p.screenshot({path:'dl/'+id+'.png'})}}catch(e){console.log(id+' ERR '+e.message.slice(0,200))}
 await c.close()}));
await b.close()})()
