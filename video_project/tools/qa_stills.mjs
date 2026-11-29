// Ishlatilishi: node tools/qa_stills.mjs <bundleDir> <outDir> t1 t2 t3 ...   (soniyalarda)
import {selectComposition, renderStill} from '@remotion/renderer';
import path from 'path';
const [bundle, outDir, ...times] = process.argv.slice(2);
const browserExecutable = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
const comp = await selectComposition({serveUrl: bundle, id: 'Main', browserExecutable, logLevel: 'error'});
let i = 0;
const worker = async () => {
  while (i < times.length) {
    const t = times[i++];
    const frame = Math.min(comp.durationInFrames - 1, Math.round(parseFloat(t) * 30));
    await renderStill({composition: comp, serveUrl: bundle, output: path.join(outDir, `s_${String(Math.round(parseFloat(t) * 10)).padStart(5, '0')}.jpg`), frame, imageFormat: 'jpeg', jpegQuality: 80, browserExecutable, logLevel: 'error', timeoutInMilliseconds: 120000});
  }
};
await Promise.all([worker(), worker(), worker()]);
console.log('done', times.length);
