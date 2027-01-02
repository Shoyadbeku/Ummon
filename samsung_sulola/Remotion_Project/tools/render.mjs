// 30 soniyalik bo'laklarda render (uzilsa davom etadi): node tools/render.mjs [bo'laklar...]
import {bundle} from '@remotion/bundler';import {renderMedia,selectComposition} from '@remotion/renderer';import fs from 'fs';
fs.mkdirSync('out/seg',{recursive:true});const serveUrl=await bundle({entryPoint:'src/index.ts'}),browserExecutable=process.env.CHROME||undefined;
const composition=await selectComposition({serveUrl,id:'Film',browserExecutable});const N=900,all=Math.ceil(composition.durationInFrames/N);
const list=process.argv.length>2?process.argv.slice(2).map(Number):[...Array(all).keys()];
for(const i of list){const o=`out/seg/${String(i).padStart(2,'0')}.mp4`;if(fs.existsSync(o))continue;const t=Date.now();
 await renderMedia({composition,serveUrl,codec:'h264',crf:15,x264Preset:'veryfast',pixelFormat:'yuv420p',imageFormat:'jpeg',jpegQuality:92,muted:true,concurrency:4,browserExecutable,frameRange:[i*N,Math.min(composition.durationInFrames,(i+1)*N)-1],outputLocation:o+'.part.mp4',overwrite:true});
 fs.renameSync(o+'.part.mp4',o);console.log(i,((Date.now()-t)/1000).toFixed(0)+'s');}
