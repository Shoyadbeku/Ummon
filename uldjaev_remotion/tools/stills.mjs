// node tools/stills.mjs OUTDIR sec sec ... : half-size check frames
import {bundle} from '@remotion/bundler'; import {selectComposition, renderStill, openBrowser} from '@remotion/renderer'; import path from 'path';
const [,, out, ...secs] = process.argv; const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/' + 'chrome-headless-shell-linux64/chrome-headless-shell';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const b = await openBrowser('chrome', {browserExecutable}); const composition = await selectComposition({serveUrl, id: 'Main', puppeteerInstance: b, browserExecutable});
const q = secs.map(Number); await Promise.all([0, 1, 2].map(async () => {while (q.length) {const s = q.shift(); await renderStill({serveUrl, composition, frame: Math.min(1981, Math.round(s * 30)), output: `${out}/${s.toFixed(2).padStart(5, '0')}.jpeg`, imageFormat: 'jpeg', scale: 0.4, puppeteerInstance: b, browserExecutable});}})); await b.close({silent: true});
