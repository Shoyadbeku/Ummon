import React from 'react';
import {AbsoluteFill, Audio, Easing, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Clip, Grain, Leak, cl, Shade} from './kit';
import {FameMap} from './Map';
import * as S from './scenes';

const h = delayRender('shriftlar');
Promise.all([['Anton', 'anton-latin-400-normal', '400', 'U+0-24F,U+2000-206F'], ['Manrope', 'manrope-latin-700-normal', '700'], ['Manrope', 'manrope-latin-800-normal', '800']].map(async ([n, f, w]) => {
  const x = new FontFace(n, `url(${staticFile(`fonts/${f}.woff2`)})`, {weight: w}); await x.load(); (document.fonts as any).add(x);
})).then(() => continueRender(h));

type Tr = 'cut' | 'whipL' | 'whipR' | 'whipU' | 'zoom' | 'flash' | 'slice';
const D: Record<Tr, number> = {cut: 0, whipL: 9, whipR: 9, whipU: 9, zoom: 8, flash: 7, slice: 10};
const Enter: React.FC<{tr: Tr; children: React.ReactNode}> = ({tr, children}) => {
  const f = useCurrentFrame(); const p = D[tr] ? interpolate(f, [0, D[tr]], [0, 1], {...cl, easing: Easing.bezier(0.2, 0.9, 0.25, 1)}) : 1; const q = 1 - p;
  const st: React.CSSProperties = q < 0.004 ? {} : tr === 'whipL' ? {transform: `translateX(${q * 1080}px) scaleX(${1 + q * 0.3})`, filter: `blur(${q * 24}px)`}
    : tr === 'whipR' ? {transform: `translateX(${-q * 1080}px) scaleX(${1 + q * 0.3})`, filter: `blur(${q * 24}px)`}
    : tr === 'whipU' ? {transform: `translateY(${q * 1920}px) scaleY(${1 + q * 0.2})`, filter: `blur(${q * 24}px)`}
    : tr === 'zoom' ? {transform: `scale(${1 + q * 0.9})`, filter: `blur(${q * 18}px)`, opacity: Math.min(1, 0.35 + p * 1.2)}
    : tr === 'slice' ? {clipPath: `polygon(0 ${q * 50}%,100% ${q * 50 - 6 * q}%,100% ${100 - q * 50 - 6 * q}%,0 ${100 - q * 50}%)`} : {};
  return <AbsoluteFill style={st}>{children}{tr === 'flash' && q > 0 ? <AbsoluteFill style={{background: '#fff', opacity: q * 0.85}} /> : null}</AbsoluteFill>;
};

const shot = (id: string, zoom: [number, number] = [1.05, 1.18], extra: object = {}) => <Clip id={id} zoom={zoom} {...extra} />;
/** [boshlanish, sahna, o'tish] — vaqtlar ovozdagi so'zlarga bog'langan (soniya) */
const T: [number, React.ReactNode, Tr][] = [
  [0, shot('h1', [1.75, 1.05], {hit: 0, origin: '50% 45%'}), 'cut'],
  [0.95, shot('h2', [1.05, 1.25]), 'zoom'], [1.8, shot('h3', [1.35, 1.08]), 'zoom'],
  [3.05, <>{shot('g1', [1.02, 1.16])}<Shade /></>, 'whipL'], [4.3, <S.WhoIs />, 'flash'], [7.0, <S.Crossed />, 'whipU'],
  [9.5, <S.RealName />, 'whipL'], [12.95, <S.Born />, 'zoom'], [16.2, <S.Tashkent />, 'zoom'], [17.25, <S.Parents />, 'whipR'], [22.4, <S.Blood />, 'slice'],
  [25.55, <S.Year id="r4" from={1985} to={2006} />, 'whipU'], [26.85, <S.Romeo />, 'flash'], [28.35, shot('r2', [1.02, 1.12]), 'whipL'], [29.2, <FameMap />, 'zoom'],
  [31.5, <S.Films07 />, 'whipR'], [35.65, shot('f1', [1.1, 1.3]), 'zoom'], [36.65, <S.Fame />, 'flash'],
  [37.75, <S.Funny />, 'cut'], [40.5, <S.Yunetta />, 'whipL'], [42.85, <S.Phone />, 'zoom'], [45.35, <S.DuetSplit />, 'cut'],
  [48.65, <S.Think />, 'whipU'], [50.75, <S.Friends />, 'whipL'], [54.4, <S.Axror />, 'whipR'], [56.6, <S.Zorsan />, 'cut'],
  ...['m1', 'm2', 'm3', 'm4', 'm5', 'm6'].map((id, i) => [59.4 + i * 0.35, shot(id, [1.25, 1.05]), 'flash'] as [number, React.ReactNode, Tr]),
  [61.5, <S.Aha />, 'zoom'], [63.4, shot('t1', [1.04, 1.12]), 'whipL'], [65.1, <S.TvOff />, 'zoom'],
  [68.05, shot('c1', [1.05, 1.18]), 'whipR'], [69.4, shot('c2', [1.25, 1.08]), 'zoom'], [70.5, shot('c3', [1.04, 1.16]), 'whipL'],
  [73.0, shot('e1', [1.02, 1.1], {filter: 'saturate(.85)'}), 'slice'], [74.2, shot('e2', [1.02, 1.1], {filter: 'saturate(.65)'}), 'whipL'], [75.5, shot('e3', [1.05, 1.18], {filter: 'saturate(.3) brightness(1.1)', hit: 0.05}), 'cut'],
  [76.9, <S.You />, 'whipU'], [78.4, <S.Poll />, 'zoom'], [81.45, <S.Comment />, 'whipU'],
];
const END = 82.6667, F = (s: number) => Math.round(s * 30);

export const Main: React.FC = () => (
  <AbsoluteFill style={{background: '#0B0A10'}}>
    {T.map(([a, el, tr], i) => { const b = T[i + 1]?.[0] ?? END; const tail = T[i + 1] ? D[T[i + 1][2]] + 1 : 0;
      return <Sequence key={i} from={F(a)} durationInFrames={F(b) - F(a) + tail}><Enter tr={tr}>{el}</Enter></Sequence>; })}
    <Sequence durationInFrames={F(3.05) + 3}><S.HookText /></Sequence>
    {[9.55, 36.7, 61.55, 76.95].map((a) => <Sequence key={a} from={F(a) - 4} durationInFrames={30}><Leak at={0.13} /></Sequence>)}
    <Grain />
    <Audio src={staticFile('mix.wav')} />
  </AbsoluteFill>
);
