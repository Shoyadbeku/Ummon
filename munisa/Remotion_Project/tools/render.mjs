// Chunked, resumable render (silent). node tools/render.mjs <outDir> [chunkSeconds=30] [only chunk numbers...]; delete a chunk file to re-render just that part.
import {bundle} from '@remotion/bundler';import {selectComposition,renderMedia} from '@remotion/renderer';import fs from 'fs';
const [,,out,sec='30',...only]=process.argv;const browserExecutable=process.env.CH||null;
const serveUrl=await bundle({entryPoint:'./src/index.ts',symlinkPublicDir:true});const inputProps={showSubtitles:false,withAudio:false};
const c=await selectComposition({serveUrl,id:'Documentary',inputProps,browserExecutable});const n=Math.ceil(c.durationInFrames/(sec*30));
for(let i=0;i<n;i++){const f=`${out}/c${String(i).padStart(2,'0')}.mp4`;if(only.length&&!only.includes(String(i)))continue;if(!only.length&&fs.existsSync(f))continue;const t=Date.now();
 await renderMedia({serveUrl,composition:c,inputProps,browserExecutable,codec:'h264',crf:17,x264Preset:'veryfast',pixelFormat:'yuv420p',imageFormat:'jpeg',jpegQuality:88,muted:true,concurrency:4,frameRange:[i*sec*30,Math.min(c.durationInFrames,(i+1)*sec*30)-1],outputLocation:f+'.tmp.mp4'});
 fs.renameSync(f+'.tmp.mp4',f);console.log('chunk',i,'/',n-1,((Date.now()-t)/1000).toFixed(0)+'s')}
console.log('RENDER DONE');process.exit(0)
