// Ishlatish:  npm run preview -- <sahna-id> [soniya1 soniya2 ...]
// Sahnaning `previewAt` kadrlarini (yoki berilgan soniyalarni) out/preview/ ga PNG qiladi.
// MP4 render QILMAYDI.
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [id, ...times] = process.argv.slice(2);
if (!id) {
  console.error('Foydalanish: npm run preview -- <sahna-id> [soniyalar...]');
  process.exit(1);
}

const outDir = path.join(root, 'out', 'preview');
fs.mkdirSync(outDir, {recursive: true});

console.log('⏳ Loyiha yig\'ilmoqda (bundle)...');
const serveUrl = await bundle({
  entryPoint: path.join(root, 'src', 'index.ts'),
  publicDir: path.join(root, 'assets'),
});

const gl = process.env.REMOTION_GL ?? 'angle';
const browserExecutable = process.env.REMOTION_BROWSER ?? null;
const chromiumOptions = {gl};

const composition = await selectComposition({serveUrl, id, chromiumOptions, browserExecutable});
const fps = composition.fps;
const seconds = times.length ? times.map(Number) : composition.props.scene.previewAt;

for (const sec of seconds) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(sec * fps));
  const output = path.join(outDir, `${id}_${String(sec).replace('.', '_')}s.png`);
  await renderStill({composition, serveUrl, frame, output, imageFormat: 'png', chromiumOptions, browserExecutable});
  console.log(`✅ ${path.relative(root, output)}  (kadr ${frame})`);
}
console.log('Preview tayyor. Tasdiqlang, keyin: npm run render -- ' + id);
