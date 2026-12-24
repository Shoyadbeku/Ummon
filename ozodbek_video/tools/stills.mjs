// Nazorat kadrlari: node tools/stills.mjs <papka> t1 t2 ...
import {bundle} from '@remotion/bundler'; import {selectComposition,renderStill,openBrowser} from '@remotion/renderer'; import path from 'path';
const [out,...ts]=process.argv.slice(2);
const exe=process.env.CHROME||undefined;
const serveUrl=await bundle({entryPoint:path.resolve('src/index.ts')});
const b=await openBrowser('chrome',{browserExecutable:exe});
const c=await selectComposition({serveUrl,id:'Ozodbek',puppeteerInstance:b,browserExecutable:exe});
const q=[...ts];await Promise.all([0,1,2,3].map(async()=>{while(q.length){const t=q.shift();await renderStill({composition:c,serveUrl,output:`${out}/${String(Math.round(t*100)).padStart(5,'0')}.jpg`,frame:Math.round(t*30),imageFormat:'jpeg',scale:.4,puppeteerInstance:b,browserExecutable:exe}).catch(e=>console.log(t,e.message.slice(0,300)))}}));
await b.close({silent:true});process.exit(0);
