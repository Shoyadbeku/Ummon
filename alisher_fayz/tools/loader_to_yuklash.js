// Usage: node lt.js id:fmt ...   -> dl/<id>.mp4 via loader.to page
const {chromium}=require('playwright');const {execFile}=require('child_process');const fs=require('fs');
const q=process.argv.slice(2).filter(a=>!fs.existsSync(`dl/${a.split(':')[0]}.mp4`));
const sh=(...a)=>new Promise(r=>execFile(a[0],a.slice(1),e=>r(!e)));
(async()=>{const b=await chromium.launch();
async function one(a,t){const [id,f='1080']=a.split(':');const p=await b.newPage();try{let u=null,err='';
p.on('response',async r=>{if(/api\/progress|v2\/download/.test(r.url())){try{const j=await r.json();if(j.download_url)u=j.download_url;else if(j.success===false||/error|fail/i.test(j.text||''))err=j.text||j.message}catch{}}});
await p.goto('https://loader.to/en/',{waitUntil:'domcontentloaded',timeout:40000});await p.waitForTimeout(2000);
await p.fill('#link','https://www.youtube.com/watch?v='+id);await p.selectOption('#format',f);await p.click('#load',{force:true});
for(let i=0;i<150&&!u;i++)await p.waitForTimeout(1000);
if(!u){console.log('FAIL',id,err);return false}
const ok=await sh('curl','-sL','-f','-m','400','-o',`dl/${id}.part`,u);if(ok){fs.renameSync(`dl/${id}.part`,`dl/${id}.mp4`);console.log('OK',id,fs.statSync(`dl/${id}.mp4`).size>>20,'MB')}else console.log('CURLFAIL',id);return ok
}catch(e){console.log('ERR',id,e.message.split('\n')[0])}finally{await p.close()}}
await Promise.all([0,1,2].map(async()=>{while(q.length){const a=q.shift();if(!await one(a))await one(a)}}));await b.close()})()
