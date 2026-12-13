// Ishlatish:  npm run render -- <sahna-id>
// Faqat preview tasdiqlangandan KEYIN ishlating. Natija: out/<sahna-id>.mp4
import {bundle} from '@remotion/bundler';
import {renderMedia, selectComposition} from '@remotion/renderer';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const id = process.argv[2];
if (!id) {
  console.error('Foydalanish: npm run render -- <sahna-id>');
  process.exit(1);
}
const serveUrl = await bundle({entryPoint: path.join(root, 'src', 'index.ts'), publicDir: path.join(root, 'assets')});
const chromiumOptions = {gl: process.env.REMOTION_GL ?? 'angle'};
const browserExecutable = process.env.REMOTION_BROWSER ?? null;
const composition = await selectComposition({serveUrl, id, chromiumOptions, browserExecutable});
const outputLocation = path.join(root, 'out', `${id}.mp4`);
let last = -1;
await renderMedia({
  composition,
  serveUrl,
  codec: 'h264',
  crf: 18,
  outputLocation,
  chromiumOptions,
  browserExecutable,
  onProgress: ({progress}) => {
    const p = Math.floor(progress * 100);
    if (p % 10 === 0 && p !== last) {
      last = p;
      console.log(`⏳ ${p}%`);
    }
  },
});
console.log(`✅ Tayyor: ${path.relative(root, outputLocation)}`);
