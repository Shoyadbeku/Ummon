// node tools/frames.mjs <papka> <soniya> <soniya> ... -> tekshiruv kadrlari
import {bundle} from '@remotion/bundler'; import {renderStill, selectComposition, openBrowser} from '@remotion/renderer'; import fs from 'fs';
const [dir, ...ts] = process.argv.slice(2); fs.mkdirSync(dir, {recursive: true});
const serveUrl = await bundle({entryPoint: 'src/index.ts'});
const browserExecutable = process.env.CHROME; const b = await openBrowser('chrome', {browserExecutable, chromeMode: 'chrome-for-testing'});
const composition = await selectComposition({serveUrl, id: 'Durdona', puppeteerInstance: b});
let i = 0; await Promise.all([0, 1, 2].map(async () => { while (i < ts.length) { const t = ts[i++];
  try { await renderStill({serveUrl, composition, frame: Math.round(t * 30), output: `${dir}/${String(Math.round(t * 100)).padStart(5, '0')}.jpg`, imageFormat: 'jpeg', scale: 0.35, puppeteerInstance: b}); } catch (e) { console.log(t, String(e.message).slice(0, 200)); } } }));
await b.close({silent: true}); process.exit(0);
