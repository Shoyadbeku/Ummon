// node tools/stills.mjs out.jpg ustun soniya... — tez tekshiruv varaqasi
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition, openBrowser} from '@remotion/renderer';
import {execFileSync} from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os';
const [,, out, cols, ...ts] = process.argv;
const exe = '/opt/pw-browsers/chromium_headless_shell';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const b = await openBrowser('chrome', {browserExecutable: exe});
const composition = await selectComposition({serveUrl, id: 'Short', puppeteerInstance: b, browserExecutable: exe});
const d = fs.mkdtempSync(path.join(os.tmpdir(), 'st-')); let q = ts.map((t, i) => [i, Math.round(+t * 30)]);
await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) { const [i, frame] = q.shift();
  await renderStill({composition, serveUrl, frame, output: `${d}/${String(i).padStart(3, '0')}.jpeg`, imageFormat: 'jpeg', scale: 0.3, puppeteerInstance: b, browserExecutable: exe, timeoutInMilliseconds: 60000}); } }));
await b.close({silent: true});
execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', `${d}/%03d.jpeg`, '-vf', `tile=${cols}x${Math.ceil(ts.length / cols)}:padding=4`, '-frames:v', '1', out]);
