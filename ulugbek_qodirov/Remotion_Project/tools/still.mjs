import {bundle} from '@remotion/bundler';import {renderStill,selectComposition,openBrowser} from '@remotion/renderer';import fs from 'fs';
const out=process.argv[2],ts=process.argv.slice(3).map(Number);fs.mkdirSync(out,{recursive:true});
const b=process.env.B||await bundle({entryPoint:'src/index.ts'});console.log(b);
const ex=process.env.CH;const br=await openBrowser('chrome',{browserExecutable:ex});
const c=await selectComposition({serveUrl:b,id:'Main',puppeteerInstance:br,browserExecutable:ex});
const q=[...ts];await Promise.all([0,1,2,3].map(async()=>{while(q.length){const t=q.shift();try{await renderStill({composition:c,serveUrl:b,frame:Math.round(t*30),output:`${out}/${t.toFixed(2).padStart(5,'0')}.jpg`,imageFormat:'jpeg',scale:.4,puppeteerInstance:br,browserExecutable:ex})}catch(e){console.log(t,e.message.slice(0,300))}}}));await br.close({silent:true});
