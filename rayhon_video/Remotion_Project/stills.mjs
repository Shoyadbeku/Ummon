// node stills.mjs out.jpg t1 t2 ...  -> contact sheet of exact seconds
import {bundle} from '@remotion/bundler';import {selectComposition,renderStill,openBrowser} from '@remotion/renderer';import {execSync} from 'child_process';import fs from 'fs';
const [out,...ts]=process.argv.slice(2);const be='/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl=await bundle({entryPoint:'src/index.ts'});const b=await openBrowser('chrome',{browserExecutable:be});
const composition=await selectComposition({serveUrl,id:'Rayhon',puppeteerInstance:b});
const d='/tmp/claude-0/s/436656285782/scratchpad/st/'+out.split('/').pop().replace('.jpg','');fs.rmSync(d,{recursive:true,force:true});fs.mkdirSync(d,{recursive:true});
let i=0;const go=async()=>{while(i<ts.length){const k=i++;await renderStill({composition,serveUrl,puppeteerInstance:b,frame:Math.min(2519,Math.round(ts[k]*30)),output:`${d}/${String(k).padStart(3,'0')}.jpg`,imageFormat:'jpeg',scale:0.25,logLevel:'error'})}};
await Promise.all([go(),go(),go(),go()]);await b.close({silent:true});
execSync(`ffmpeg -v error -y -i ${d}/%03d.jpg -vf "scale=200:-2,tile=10x${Math.ceil(ts.length/10)}" -frames:v 1 ${out}`);fs.rmSync(serveUrl,{recursive:true,force:true});process.exit(0)
