import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
const [out, ...frames] = process.argv.slice(2);
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const comp = await selectComposition({serveUrl, id: 'Main'});
for (const f of frames) {
  await renderStill({composition: comp, serveUrl, output: `${out}/f${String(f).padStart(5, '0')}.jpg`, frame: Number(f), scale: 0.5, imageFormat: 'jpeg', jpegQuality: 80});
}
console.log('ok');
