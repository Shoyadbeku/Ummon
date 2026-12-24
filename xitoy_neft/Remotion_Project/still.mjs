import {bundle} from '@remotion/bundler'; import {renderStill, selectComposition} from '@remotion/renderer'; import path from 'path'; import fs from 'fs';
const [dir, ...ts] = process.argv.slice(2); fs.mkdirSync(dir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts'), symlinkPublicDir: true}); const browserExecutable = process.env.CHROME;
const o = {serveUrl, browserExecutable, chromeMode: 'chrome-for-testing'};
const composition = await selectComposition({...o, id: 'Film'});
await Promise.all([0, 1].map(async (w) => {for (let i = w; i < ts.length; i += 2) {try {await renderStill({...o, composition, frame: Math.round(+ts[i] * 30), output: `${dir}/${ts[i]}.jpg`, imageFormat: 'jpeg', scale: 0.5});} catch (e) {console.log(ts[i], String(e).slice(0, 300));}}}));
