// node ov.js out_prefix t1 t2 ... — stills at given seconds
const R=process.cwd()+'/node_modules/';const {renderStill,selectComposition,openBrowser}=require(R+'@remotion/renderer');
const exe='/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
(async()=>{const [pre,...ts]=process.argv.slice(2);const b=await openBrowser('chrome',{browserExecutable:exe});const serveUrl=process.cwd()+'/build';
const composition=await selectComposition({serveUrl,id:'Documentary',puppeteerInstance:b,browserExecutable:exe});const q=[...ts];
await Promise.all([0,1,2,3].map(async()=>{while(q.length){const t=q.shift();await renderStill({composition,serveUrl,frame:Math.round(t*30),output:`../qc/${pre}_${String(Math.round(t*100)).padStart(6,'0')}.jpeg`,imageFormat:'jpeg',scale:.3334,puppeteerInstance:b,browserExecutable:exe,overwrite:true,logLevel:'error'}).catch(e=>console.log(t,e.message.slice(0,200)))}}));await b.close({silent:true});process.exit(0)})()
