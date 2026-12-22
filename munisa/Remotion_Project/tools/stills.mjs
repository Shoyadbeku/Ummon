import {bundle} from '@remotion/bundler';import {selectComposition,renderStill,openBrowser} from '@remotion/renderer';import fs from 'fs';
const out=process.argv[2];const ts=process.argv.slice(3).map(Number);
const serveUrl=await bundle({entryPoint:'./src/index.ts'});const br=await openBrowser('chrome',{browserExecutable:process.env.CH});
const inputProps={showSubtitles:false,withAudio:false};
const c=await selectComposition({serveUrl,id:'Documentary',inputProps,puppeteerInstance:br});
let i=0;const w=async()=>{while(i<ts.length){const t=ts[i++];await renderStill({serveUrl,composition:c,inputProps,frame:Math.min(c.durationInFrames-1,Math.round(t*30)),output:`${out}/${String(t).padStart(6,'0')}.jpg`,imageFormat:'jpeg',jpegQuality:75,scale:.334,puppeteerInstance:br}).catch(e=>console.log(t,e.message.slice(0,200)))}};
await Promise.all([w(),w(),w()]);await br.close({silent:true});process.exit(0)
