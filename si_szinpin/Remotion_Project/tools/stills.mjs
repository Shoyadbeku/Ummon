// QC: node tools/stills.mjs <papka> all | kadr,kadr  — har sahnadan ikki kadr (varaq uchun)
import {bundle} from '@remotion/bundler';import {selectComposition,renderStill,openBrowser} from '@remotion/renderer';import fs from 'fs';
const [,,out,arg='all',half='0/1']=process.argv;fs.mkdirSync(out,{recursive:true});
const sh=JSON.parse(fs.readFileSync('src/data/shots.json'));
let F=arg==='all'?sh.flatMap(s=>[s.f+Math.round(s.d*.45),s.f+Math.max(2,s.d-4)]):arg.split(',').map(Number);
const serveUrl=fs.existsSync('out/bundle/index.html')&&process.env.REUSE?'out/bundle':await bundle({entryPoint:'src/index.ts',outDir:process.cwd()+'/out/bundle'});
const o={browserExecutable:'/opt/pw-browsers/chromium_headless_shell',logLevel:'error'};const b=await openBrowser('chrome',o);
const composition=await selectComposition({serveUrl,id:'Doc',puppeteerInstance:b,...o});
await Promise.all([0,1,2,3].map(async()=>{let f;while((f=F.shift())!==undefined){try{await renderStill({composition,serveUrl,frame:f,output:`${out}/f${String(f).padStart(5,'0')}.jpg`,imageFormat:'jpeg',scale:+(process.env.SC||.3334),puppeteerInstance:b,...o})}catch(e){console.log('XATO',f,String(e).slice(0,300))}}}));
await b.close({silent:true});
