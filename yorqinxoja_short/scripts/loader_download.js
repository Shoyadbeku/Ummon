require('fs').mkdirSync('raw',{recursive:true});
const {chromium}=require('playwright');const {spawnSync,spawn}=require('child_process');const fs=require('fs');
const ids=process.argv.slice(2);(async()=>{const b=await chromium.launch();
async function one(id){ if(fs.existsSync(`raw/${id}.mp4`))return; const c=await b.newContext();const p=await c.newPage();let url='',ti='';
p.on('response',r=>{if(/api\/(v2\/download|progress)/.test(r.url()))r.json().then(j=>{ti=(j.info&&j.info.title)||ti;if(j.download_url)url=j.download_url}).catch(()=>{})});
try{await p.goto('https://loader.to/en/',{waitUntil:'domcontentloaded',timeout:45000});await p.fill('#link','https://www.youtube.com/watch?v='+id);await p.selectOption('#format','1080');await p.click('#load',{timeout:8000});
for(let i=0;i<150&&!url;i++)await p.waitForTimeout(1000);
if(!url){console.log(id,'havola chiqmadi',ti);return}
await new Promise(r=>spawn('curl',['-sfL','-m','200','-o',`raw/${id}.mp4`,url]).on('close',k=>{console.log(id,'curl',k,ti);r()}));}catch(e){console.log(id,'ERR',e.message.slice(0,150))}finally{await c.close()}}
const q=[...ids];await Promise.all([0,1,2].map(async()=>{while(q.length)await one(q.shift())}));await b.close()})()
