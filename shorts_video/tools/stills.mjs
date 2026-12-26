// Nazorat kadrlari: node tools/stills.mjs <bundle> <chiqish papkasi> t1 t2 ...
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
const [serveUrl, out, ...ts] = process.argv.slice(2);
const o = {browserExecutable: '/opt/pw-browsers/chromium', chromiumOptions: {gl: 'swangle'}};
const b = await openBrowser('chrome', o);
const composition = await selectComposition({serveUrl, id: 'Shorts', puppeteerInstance: b, ...o});
const q = [...ts]; await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) { const t = q.shift(); await renderStill({serveUrl, composition, frame: Math.round(t * 30), output: `${out}/${String(Math.round(t * 100)).padStart(5, '0')}.jpg`, imageFormat: 'jpeg', scale: 0.3, puppeteerInstance: b, ...o}); } }));
await b.close({silent: true});
