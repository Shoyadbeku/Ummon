// Kadrlarni bo'lak-bo'lak render qiladi; tayyor bo'laklar qayta render qilinmaydi (o'zgargan sahnani qayta qilish uchun o'sha faylni o'chiring).
import {bundle} from '@remotion/bundler'; import {renderMedia, selectComposition} from '@remotion/renderer'; import fs from 'fs';
const dir = process.argv[2], only = process.argv[3]?.split(',').map(Number), CH = 160;
const serveUrl = await bundle({entryPoint: 'src/index.ts'});
const o = {browserExecutable: process.env.CHROME, chromeMode: 'chrome-for-testing'};
const composition = await selectComposition({serveUrl, id: 'Durdona', ...o});
for (let k = 0; k * CH < composition.durationInFrames; k++) {
  const out = `${dir}/${String(k).padStart(2, '0')}.mp4`;
  if (only && !only.includes(k)) continue;
  if (fs.existsSync(out)) continue;
  const t = Date.now();
  await renderMedia({serveUrl, composition, codec: 'h264', crf: 12, x264Preset: 'veryfast', imageFormat: 'jpeg', jpegQuality: 95, muted: true, concurrency: 4,
    frameRange: [k * CH, Math.min(composition.durationInFrames, (k + 1) * CH) - 1], outputLocation: out + '.tmp.mp4', offthreadVideoCacheSizeInBytes: 1.5e9, logLevel: 'error', ...o});
  fs.renameSync(out + '.tmp.mp4', out); console.log(out, Math.round((Date.now() - t) / 1000) + 's');
}
process.exit(0);
