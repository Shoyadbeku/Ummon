// Tekshiruv kadrlari: node stills.mjs <papka> <soniya...>
import {bundle} from '@remotion/bundler'; import {selectComposition, renderStill, openBrowser} from '@remotion/renderer'; import path from 'path'; import fs from 'fs';
const [dir, ...t] = process.argv.slice(2); fs.mkdirSync(dir, {recursive: true});
const exe = '/opt/pw-browsers/chromium'; const browserExecutable = fs.existsSync(exe) ? exe : null;
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const o = {browserExecutable, chromeMode: 'chrome-for-testing'}; const b = await openBrowser('chrome', o);
const composition = await selectComposition({serveUrl, id: 'Main', puppeteerInstance: b, ...o});
let i = 0; await Promise.all([0, 1, 2, 3].map(async () => {while (i < t.length) {const s = t[i++]; await renderStill({composition, serveUrl, puppeteerInstance: b, ...o, frame: Math.min(2239, Math.round(s * 30)), output: `${dir}/${String(Math.round(s * 100)).padStart(5, '0')}.jpg`, imageFormat: 'jpeg', scale: 0.33});}}));
await b.close({silent: true}); process.exit(0);
