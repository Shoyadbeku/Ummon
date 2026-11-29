import {continueRender, delayRender, staticFile} from 'remotion';
const LAT = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD';
const EXT = 'U+0100-02AF,U+0304,U+0308,U+0329,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20CF,U+2113,U+2C60-2C7F,U+A720-A7FF';
const defs: [string, string, string, string][] = [
  ['Anton', '400', 'anton-latin-400-normal', LAT], ['Anton', '400', 'anton-latin-ext-400-normal', EXT],
  ['Montserrat', '600', 'montserrat-latin-600-normal', LAT], ['Montserrat', '600', 'montserrat-latin-ext-600-normal', EXT],
  ['Montserrat', '800', 'montserrat-latin-800-normal', LAT], ['Montserrat', '800', 'montserrat-latin-ext-800-normal', EXT],
  ['Oswald', '500', 'oswald-latin-500-normal', LAT], ['Oswald', '700', 'oswald-latin-700-normal', LAT],
];
let started = false;
export const loadFonts = () => {
  if (started || typeof document === 'undefined') return;
  started = true;
  const h = delayRender('fonts');
  Promise.all(defs.map(([fam, w, file, range]) => {
    const ff = new FontFace(fam, `url(${staticFile(`fonts/${file}.woff2`)}) format('woff2')`, {weight: w, unicodeRange: range});
    return ff.load().then((f) => { document.fonts.add(f); });
  })).then(() => continueRender(h)).catch(() => continueRender(h));
};
