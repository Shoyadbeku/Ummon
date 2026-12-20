// Renders preview stills at given seconds: node tools/stills.mjs 1.5 12 ...
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import path from 'path';
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
const comp = await selectComposition({serveUrl, id: 'Documentary'});
for (const t of process.argv.slice(2)) {
  const frame = Math.round(parseFloat(t) * 30);
  await renderStill({composition: comp, serveUrl, frame, output: `out/stills/${String(t).padStart(6, '0')}.jpg`, imageFormat: 'jpeg', scale: 0.5});
  console.log('still', t);
}
