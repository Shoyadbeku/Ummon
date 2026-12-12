import { continueRender, delayRender, staticFile } from 'remotion';

// Inter (SIL Open Font License) loyiha ichida — render tarmoqqa bog'liq emas
const OGIRLIKLAR: Record<string, string> = {
  '500': 'Inter-Medium.otf',
  '600': 'Inter-SemiBold.otf',
  '700': 'Inter-Bold.otf',
  '800': 'Inter-ExtraBold.otf',
  '900': 'Inter-Black.otf',
};

let yuklandi = false;

export const shriftlarniYukla = () => {
  if (yuklandi || typeof document === 'undefined') return;
  yuklandi = true;
  const h = delayRender('Shriftlar yuklanmoqda');
  Promise.all(
    Object.entries(OGIRLIKLAR).map(([w, f]) => {
      const ff = new FontFace('Inter', `url(${staticFile(`fonts/${f}`)})`, { weight: w });
      return ff.load().then((x) => (document.fonts as unknown as { add: (f: FontFace) => void }).add(x));
    }),
  )
    .then(() => continueRender(h))
    .catch((e) => {
      console.error('Shrift yuklanmadi', e);
      continueRender(h);
    });
};
