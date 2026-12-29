import {bundle} from '@remotion/bundler'; import {selectComposition, renderStill, openBrowser} from '@remotion/renderer';
const [,, dir, ...ts] = process.argv; const url = await bundle({entryPoint: new URL('./src/index.ts', import.meta.url).pathname});
const ex='/opt/pw-browsers/chromium'; const br = await openBrowser('chrome', {browserExecutable: ex}).catch((e)=>{console.log(e.message);return null});
const comp = await selectComposition({serveUrl: url, id: 'Rayhon', puppeteerInstance: br ?? undefined, browserExecutable: ex});
let i=0; await Promise.all([0,1,2].map(async()=>{ while(i<ts.length){ const t=ts[i++]; try{await renderStill({composition: comp, serveUrl: url, frame: Math.round(t*30), output: `${dir}/${String(t).padStart(6,'0')}.jpg`, imageFormat:'jpeg', jpegQuality:80, scale:.5, puppeteerInstance: br ?? undefined, browserExecutable: ex});}catch(e){console.log(t,e.message.slice(0,300))} } })); await br?.close({silent:true}); process.exit(0);
