// node stills.js <pos 0..1> <prefix> [ids...]
const R=process.cwd()+'/node_modules/';const {renderStill,selectComposition,openBrowser}=require(R+'@remotion/renderer');const fs=require('fs');
const exe='/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
(async()=>{const [pos,pre,...ids]=process.argv.slice(2);const sb=JSON.parse(fs.readFileSync('src/storyboard.json'));
let S=sb.shots.filter(s=>!ids.length||ids.includes(s.id)||ids.includes(s.src));
const b=await openBrowser('chrome',{browserExecutable:exe});const serveUrl=process.cwd()+'/build';
const composition=await selectComposition({serveUrl,id:'Documentary',puppeteerInstance:b,browserExecutable:exe});
const q=[...S];await Promise.all([0,1,2,3].map(async()=>{while(q.length){const s=q.shift();const fr=Math.min(14699,Math.round((s.t0+(s.t1-s.t0)*pos)*30));
try{await renderStill({composition,serveUrl,frame:fr,output:`../qc/${pre}_${s.id}.jpeg`,imageFormat:'jpeg',scale:0.3334,puppeteerInstance:b,browserExecutable:exe,overwrite:true,logLevel:'error'})}catch(e){console.log(s.id,s.src,e.message.slice(0,200))}}}));
await b.close({silent:true});process.exit(0)})()
