import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'node:path';
const times = process.argv.slice(3).map(Number);
const out = process.argv[2];
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const comp = await selectComposition({serveUrl, id: 'Documentary'});
for (const t of times) {
  await renderStill({serveUrl, composition: comp, frame: Math.round(t * 30), output: `${out}/t${String(t).padStart(6, '0')}.jpg`, imageFormat: 'jpeg', jpegQuality: 70, scale: 0.5});
  console.log('still', t);
}
