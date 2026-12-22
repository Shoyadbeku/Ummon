import {continueRender, delayRender, staticFile} from 'remotion';

export const COLORS = {
  gold: '#E9C27A',
  goldDeep: '#C9963F',
  ivory: '#F5EBDD',
  ink: '#0B0906',
  ember: '#E07A3F',
  shadow: 'rgba(8,6,4,0.85)',
};

export const SERIF = '"Cormorant Garamond", Georgia, serif';
export const DISPLAY = 'Cinzel, "Cormorant Garamond", serif';
export const SANS = 'Inter, "Helvetica Neue", Arial, sans-serif';

const faces: [string, string, string, string][] = [
  ['Cormorant Garamond', 'cormorant-garamond-latin-500-normal.woff2', '500', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-600-normal.woff2', '600', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-700-normal.woff2', '700', 'normal'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-500-italic.woff2', '500', 'italic'],
  ['Cormorant Garamond', 'cormorant-garamond-latin-600-italic.woff2', '600', 'italic'],
  ['Inter', 'inter-latin-400-normal.woff2', '400', 'normal'],
  ['Inter', 'inter-latin-500-normal.woff2', '500', 'normal'],
  ['Inter', 'inter-latin-600-normal.woff2', '600', 'normal'],
  ['Inter', 'inter-latin-700-normal.woff2', '700', 'normal'],
  ['Inter', 'inter-latin-800-normal.woff2', '800', 'normal'],
  ['Cinzel', 'cinzel-latin-500-normal.woff2', '500', 'normal'],
  ['Cinzel', 'cinzel-latin-600-normal.woff2', '600', 'normal'],
  ['Cinzel', 'cinzel-latin-700-normal.woff2', '700', 'normal'],
];

let loaded = false;
export const loadFonts = () => {
  if (loaded || typeof document === 'undefined') return;
  loaded = true;
  const handle = delayRender('fonts');
  Promise.all(
    faces.map(([family, file, weight, style]) => {
      const f = new FontFace(family, `url(${staticFile('fonts/' + file)}) format('woff2')`, {
        weight,
        style,
      });
      return f.load().then((ff) => document.fonts.add(ff));
    }),
  )
    .then(() => continueRender(handle))
    .catch((e) => {
      console.error(e);
      continueRender(handle);
    });
};
