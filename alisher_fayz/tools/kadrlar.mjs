// node kadrlar.mjs <remotion_dir> <chiqish> t1,t2,...  : bitta brauzerda bir nechta kadr
import {createRequire} from 'module'; import path from 'path'; const root=path.resolve(process.argv[2]); const req=createRequire(root+'/package.json');
const {bundle}=req('@remotion/bundler'); const R=req('@remotion/renderer'); const out=path.resolve(process.argv[3]); const ts=process.argv[4].split(',').map(Number);
const serveUrl=await bundle({entryPoint:root+'/src/index.ts',publicDir:root+'/public'}); const browserExecutable='/opt/pw-browsers/chromium_headless_shell';
const b=await R.openBrowser('chrome',{browserExecutable,chromeMode:'headless-shell'}); const composition=await R.selectComposition({serveUrl,id:'Main',puppeteerInstance:b,browserExecutable});
let i=0; await Promise.all([0,1,2,3].map(async()=>{while(i<ts.length){const k=i++;await R.renderStill({composition,serveUrl,output:`${out}/${String(k).padStart(3,'0')}.jpg`,frame:Math.round(ts[k]*30),imageFormat:'jpeg',jpegQuality:85,scale:.5,puppeteerInstance:b,browserExecutable,chromeMode:'headless-shell'})}})); await b.close({silent:true}); process.exit(0)
