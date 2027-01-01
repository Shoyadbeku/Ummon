import React from 'react';
import {Composition, continueRender, delayRender, staticFile} from 'remotion';
import {Short} from './Short';
import shots from './data/shots.json';
const h = delayRender('fonts');
const F: [string, string, string, string][] = [['Anton', 'anton', '400', 'normal'], ['Montserrat', 'montserrat', '800', 'normal'], ['Montserrat', 'montserrat', '900', 'normal'], ['Playfair', 'playfair-display', '800', 'italic'], ['Caveat', 'caveat', '700', 'normal']];
const CY: [string, string, string][] = [['Montserrat', 'montserrat-cyrillic-900-normal', '900'], ['Caveat', 'caveat-cyrillic-700-normal', '700']];
if (typeof document !== 'undefined') Promise.all([...CY.map(([n, file, w]) => {const ff = new FontFace(n, `url(${staticFile(`fonts/${file}.woff2`)})`, {weight: w, unicodeRange: 'U+0400-04FF'}); (document.fonts as any).add(ff); return ff.load();}), ...F.map(([n, file, w, st]) => {
  const ff = new FontFace(n, `url(${staticFile(`fonts/${file}-latin-${w}-${st}.woff2`)})`, {weight: w, style: st});
  (document.fonts as any).add(ff); return ff.load();
})]).then(() => continueRender(h));
export const Root = () => <Composition id="Short" component={Short} fps={30} width={1080} height={1920} durationInFrames={shots[shots.length - 1].e} />;
