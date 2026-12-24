// node render.mjs [segment raqamlari...]  -> out/seg_XX.mp4 (ovozsiz), so'ng edit/yakunla.sh
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import fs from 'fs'; import path from 'path';
// chrome-headless-shell to'liq Chrome'dan ~2 marta tez
const MODE = (process.env.CHROME ?? '').includes('headless-shell') ? 'headless-shell' : 'chrome-for-testing';
const SEG = 1800; const C = +(process.env.CONC ?? 4);
fs.mkdirSync('out', {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true});
const browserExecutable = process.env.CHROME || undefined;
const comp = await selectComposition({serveUrl, id: 'Film', browserExecutable, chromeMode: MODE});
const n = Math.ceil(comp.durationInFrames / SEG);
const want = process.argv.slice(2).length ? process.argv.slice(2).map(Number) : [...Array(n).keys()];
for (const i of want) {
  const out = `out/seg_${String(i).padStart(2, '0')}.mp4`; if (fs.existsSync(out)) continue;
  const t = Date.now();
  await renderMedia({composition: comp, serveUrl, codec: 'h264', outputLocation: out + '.part.mp4', muted: true, crf: 18, x264Preset: 'veryfast', pixelFormat: 'yuv420p', colorSpace: 'bt709', imageFormat: 'jpeg', jpegQuality: 92, concurrency: C, browserExecutable, chromeMode: MODE, offthreadVideoCacheSizeInBytes: 6e8,
    frameRange: [i * SEG, Math.min((i + 1) * SEG, comp.durationInFrames) - 1], timeoutInMilliseconds: 120000, logLevel: 'error', onProgress: ({renderedFrames: r}) => {if (r % 200 === 0) fs.writeFileSync(`out/p_${i}.txt`, `${r} ${((Date.now() - t) / 1000).toFixed(0)}s`);}});
  fs.renameSync(out + '.part.mp4', out); console.log(out, ((Date.now() - t) / 1000).toFixed(0) + 's');
}
