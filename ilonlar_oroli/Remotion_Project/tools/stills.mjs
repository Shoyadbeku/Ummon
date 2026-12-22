// node tools_stills.mjs <part> <parts> t1 t2 ...   -> preview stills
import {bundle} from '@remotion/bundler';import {renderStill,selectComposition,openBrowser} from '@remotion/renderer';import path from 'path';import fs from 'fs';
const [p,n,...ts]=process.argv.slice(2);
const dir=path.resolve('../bundle');
if(p==='bundle'){await bundle({entryPoint:path.resolve('src/index.ts'),outDir:dir,symlinkPublicDir:true});process.exit(0)}
const b=await openBrowser('chrome',{browserExecutable:process.env.CHR||undefined,chromiumOptions:{gl:process.env.GL||null}});
const comp=await selectComposition({serveUrl:dir,id:'Documentary',puppeteerInstance:b});
fs.mkdirSync('../stills',{recursive:true});
for(let i=+p;i<ts.length;i+=+n){const t=ts[i];await renderStill({composition:comp,serveUrl:dir,frame:Math.round(+t*30),output:`../stills/${String(t).padStart(6,'0')}.jpg`,imageFormat:'jpeg',scale:.4,puppeteerInstance:b})}
await b.close({silent:true});process.exit(0)
