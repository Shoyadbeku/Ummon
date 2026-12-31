// node tools/stills.mjs <outdir> <scale> [id|sec ...]  — har sahnadan sinov kadr
import {bundle} from '@remotion/bundler';import {selectComposition,renderStill,openBrowser} from '@remotion/renderer';
import fs from 'fs';import path from 'path';
const [,,out,sc,...ids]=process.argv;const D=JSON.parse(fs.readFileSync('src/data/shots.json')).shots;fs.mkdirSync(out,{recursive:true});
const J=[];const all=ids.length?ids:D.map(s=>s.id);
for(const i of all){const [n,p]=i.split(':');const s=D.find(x=>x.id===n);if(s)J.push([n+(p?'_'+p:''),Math.round((s.t+(s.e-s.t)*(p?+p:.78))*30)]);else J.push(['t'+i,Math.round(+i*30)])}
const ex='/opt/pw-browsers/chromium_headless_shell';const serveUrl=await bundle({entryPoint:path.resolve('src/index.ts'),onProgress:()=>{}});
const b=await openBrowser('chrome',{browserExecutable:ex});const c=await selectComposition({serveUrl,id:'Film',browserExecutable:ex,puppeteerInstance:b});
const w=async()=>{while(J.length){const [n,fr]=J.shift();try{await renderStill({composition:c,serveUrl,frame:Math.min(fr,c.durationInFrames-1),output:`${out}/${n}.jpg`,imageFormat:'jpeg',jpegQuality:85,scale:+sc,puppeteerInstance:b,browserExecutable:ex,overwrite:true})}catch(e){console.log(n,String(e).slice(0,400))}}};
await Promise.all([w(),w(),w(),w()]);await b.close({silent:true});process.exit(0)
