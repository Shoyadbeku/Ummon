import {continueRender, delayRender} from 'remotion';
export const loadFont = (family: string, url: string, weight: string) => {
  const h = delayRender('font ' + family);
  new FontFace(family, `url(${url})`, {weight}).load().then((f) => {(document.fonts as unknown as {add: (f: FontFace) => void}).add(f); continueRender(h);});
};
