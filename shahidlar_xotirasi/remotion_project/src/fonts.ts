import {continueRender, delayRender, staticFile} from 'remotion';

const faces: [string, string, string][] = [];
for (const w of ['400', '500', '600', '700']) {
  faces.push(['Oswald', w, 'normal']);
  faces.push(['Inter', w, 'normal']);
}
faces.push(['PlayfairDisplay', '600', 'normal']);
faces.push(['PlayfairDisplay', '500', 'italic']);

let loaded = false;
export const loadFonts = () => {
  if (loaded || typeof document === 'undefined') return;
  loaded = true;
  const handle = delayRender('fonts');
  const ps: Promise<unknown>[] = [];
  for (const [fam, w, st] of faces) {
    for (const sub of ['latin', 'latin-ext']) {
      const file = staticFile(`fonts/${fam}-${w}-${st}-${sub}.woff2`);
      const ff = new FontFace(fam === 'PlayfairDisplay' ? 'Playfair' : fam, `url(${file}) format('woff2')`, {
        weight: w,
        style: st,
        unicodeRange:
          sub === 'latin'
            ? 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD'
            : 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF',
      });
      ps.push(ff.load().then((f) => document.fonts.add(f)));
    }
  }
  Promise.all(ps)
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
};

export const HEAD = "'Oswald', 'Arial Narrow', sans-serif";
export const BODY = "'Inter', 'Helvetica Neue', Arial, sans-serif";
export const SERIF = "'Playfair', Georgia, serif";
