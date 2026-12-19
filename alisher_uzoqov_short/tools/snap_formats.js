// usage: node snap_formats.js ID1 ID2 ... -> writes ../media/formats/ID.json
const {chromium}=require('playwright'); const fs=require('fs');
(async()=>{
 const b=await chromium.launch(); fs.mkdirSync('../media/formats',{recursive:true});
 for(const id of process.argv.slice(2)){
  const out='../media/formats/'+id+'.json'; if(fs.existsSync(out)) {console.log('skip',id); continue;}
  for(let attempt=0;attempt<2;attempt++){
   const p=await b.newPage();
   try{
    await p.goto('https://www.snapyt.app/',{waitUntil:'domcontentloaded',timeout:60000});
    await p.fill('#video-url-form input','https://www.youtube.com/watch?v='+id);
    await p.press('#video-url-form input','Enter');
    await p.waitForURL(u=>/video-preview/.test(u.toString()),{timeout:120000});
    await p.waitForSelector('#fmt-select option[data-kind]',{timeout:60000,state:'attached'});
    const opts=await p.$$eval('#fmt-select option',os=>os.map(o=>({...o.dataset,text:o.textContent.trim()})));
    const title=await p.title(); const html=await p.content(); const mh=html.match(/VD_HOSTS = (\{.*?\});/); const hosts=mh?JSON.parse(mh[1]):null;
    fs.writeFileSync(out,JSON.stringify({id,title,hosts,opts},null,1)); console.log('ok',id,title,opts.filter(o=>o.kind==='video-only').map(o=>o.label).join(','));
    await p.close(); break;
   }catch(e){console.log('fail',id,e.message.slice(0,120)); await p.close();}
  }
 }
 await b.close();
})();
