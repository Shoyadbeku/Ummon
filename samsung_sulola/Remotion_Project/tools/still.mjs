// node tools/still.mjs t1 t2 ...  -> out/st/T.jpg (tekshiruv kadrlari)
import {bundle} from '@remotion/bundler';import {renderStill,selectComposition,openBrowser} from '@remotion/renderer';import fs from 'fs';
const ts=process.argv.slice(2).map(Number);fs.mkdirSync('out/st',{recursive:true});
const serveUrl=await bundle({entryPoint:'src/index.ts'});const bin=process.env.CHROME||undefined;
const b=await openBrowser('chrome',{browserExecutable:bin});const composition=await selectComposition({serveUrl,id:'Film',puppeteerInstance:b,browserExecutable:bin});
let q=[...ts];await Promise.all([0,1,2].map(async()=>{while(q.length){const t=q.shift();try{await renderStill({composition,serveUrl,frame:Math.round(t*30),output:`out/st/${t.toFixed(2).padStart(6,'0')}.jpg`,imageFormat:'jpeg',jpegQuality:80,scale:.35,puppeteerInstance:b,browserExecutable:bin})}catch(e){console.log(t,e.message.slice(0,300))}}}));await b.close({silent:true});console.log(bin);
