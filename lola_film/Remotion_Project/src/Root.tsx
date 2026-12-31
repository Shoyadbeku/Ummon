import React from 'react';
import {Composition, continueRender, delayRender, staticFile} from 'remotion';
import {Film} from './Film';
import data from './data/shots.json';
const h = delayRender('fonts');
const F: [string, string, string, string][] = [['Anton', 'anton', '400', 'normal'], ['Montserrat', 'montserrat', '600', 'normal'], ['Montserrat', 'montserrat', '800', 'normal'], ['Montserrat', 'montserrat', '900', 'normal'], ['Playfair', 'playfair-display', '800', 'italic']];
if (typeof document !== 'undefined') Promise.all(F.map(([n, file, w, st]) => {
  const ff = new FontFace(n, `url(${staticFile(`fonts/${file}-latin-${w}-${st}.woff2`)})`, {weight: w, style: st});
  (document.fonts as any).add(ff); return ff.load();
}).concat(['600', '800'].map((w) => {const ff = new FontFace('Montserrat', `url(${staticFile('fonts/montserrat-cyrillic-800-normal.woff2')})`, {weight: w, unicodeRange: 'U+0400-04FF'}); (document.fonts as any).add(ff); return ff.load();}))).then(() => continueRender(h));
export const Root = () => <Composition id="Film" component={Film} fps={30} width={1920} height={1080} durationInFrames={Math.round((data as any).end * 30)} />;
