import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import data from './shots.json';
import {BODY, C, Fonts, H, HEAD, ShotCtx, fmt, lin, outE, pr, rnd, useT} from './kit';
import * as S1 from './scenes1'; import * as S2 from './scenes2'; import * as S3 from './scenes3';
const GFX = {...S1, ...S2, ...S3} as unknown as Record<string, React.FC<any>>;
type Shot = {i: number; s: number; e: number; kind: string; name: string; p: any; tr: string; file?: string; label?: string};
const shots = data.shots as unknown as Shot[];
const TR: Record<string, number> = {cut: 0, zoom: 9, whip: 8, flash: 6, dark: 12, ember: 12};

/** Pastki matn plashkasi: 1-qator ism, 2-qator kimligi */
const Lower: React.FC<{T: number; a: number; d: string[]; top?: boolean}> = ({T, a, d, top}) => {
  const k = pr(T, a, 0.45);
  return <div style={{position: 'absolute', right: 70, [top ? 'top' : 'bottom']: top ? 64 : 232, clipPath: `inset(0 0 0 ${(1 - k) * 100}%)`, borderRight: `8px solid ${C.blue}`, background: 'rgba(7,11,22,.84)', padding: '12px 26px 16px 30px', textAlign: 'right'}}>
    <div style={{fontFamily: HEAD, fontWeight: 800, fontSize: 60, lineHeight: 1, color: C.white}}>{d[0]}</div>
    <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 26, color: C.sky, marginTop: 8}}>{d[1]}</div>
  </div>;
};
const Clip: React.FC<{s: Shot}> = ({s}) => {
  const f = useCurrentFrame(), T = useT(), t0 = s.s / 30, n = s.e - s.s, p = s.p;
  const z = s.i % 2 ? interpolate(f, [0, n], [1.02, 1.07]) : interpolate(f, [0, n], [1.07, 1.02]);
  const lab = pr(T, t0 + 0.05, 0.2), bigDark = p.big ? 0.9 : 1;
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <OffthreadVideo muted src={staticFile(`clips/${s.file}.mp4`)} style={{width: '100%', height: '100%', transform: `scale(${z})`, filter: `contrast(1.06) saturate(1.04) ${p.sepia ? 'sepia(.5)' : ''} brightness(${p.dim ? 0.6 : bigDark})`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(4,7,15,.3) 0%, rgba(4,7,15,0) 22%, rgba(4,7,15,0) 60%, rgba(4,7,15,.74) 100%)'}} />
      {p.tag ? <div style={{position: 'absolute', left: 60, top: 56, overflow: 'hidden'}}><div style={{transform: `translateX(${(pr(T, t0 + 0.12, 0.4) - 1) * 105}%)`, background: C.blue, color: C.white, fontFamily: HEAD, fontWeight: 700, fontSize: 44, letterSpacing: 1.5, padding: '6px 26px 10px 22px', borderLeft: `10px solid ${C.white}`}}>{p.tag.replace(/'/g, '’')}</div></div> : null}
      {p.big ? <><H T={T} a={t0 + 0.15} size={p.big.length > 9 ? 170 : 210} x={60} w={1800} align="left" y={p.bigsub ? 560 : 620} color={C.white}>{p.big}</H>{p.bigsub ? <H T={T} a={t0 + 0.35} size={54} x={66} w={1800} align="left" y={795} weight={700} color={C.ember} ls={3}>{p.bigsub}</H> : null}</> : null}
      {p.count ? <div style={{position: 'absolute', left: 60, top: 600, fontFamily: HEAD, fontWeight: 800, fontSize: 210, lineHeight: 1, color: C.white, fontVariantNumeric: 'tabular-nums'}}>{fmt(Math.round((p.count[2] + (p.count[3] - p.count[2]) * pr(T, p.count[0], p.count[1] - p.count[0], lin)) / 1000) * 1000)}</div> : null}
      {p.lower ? <Lower T={T} a={t0 + 0.2} d={p.lower} top={p.lowtop} /> : null}
      {p.quote ? <><AbsoluteFill style={{background: 'linear-gradient(90deg,rgba(4,7,15,.9) 0%,rgba(4,7,15,.55) 45%,rgba(4,7,15,0) 75%)'}} /><div style={{position: 'absolute', left: 70, top: 60, fontFamily: HEAD, fontWeight: 800, fontSize: 300, lineHeight: 1, color: C.ember, opacity: 0.9}}>“</div>{p.quote.map((l: string[], i: number) => <H key={i} T={T} a={p.qt[i]} size={i === p.quote.length - 1 ? 170 : 110} x={80} w={1700} align="left" y={250 + i * 128} color={i === p.quote.length - 1 ? C.ember : C.white}>{l.join(' ').replace(/'/g, '’')}</H>)}</> : null}
      <div style={{position: 'absolute', left: 44, bottom: 40, opacity: lab, fontFamily: BODY, fontWeight: 600, fontSize: 21, lineHeight: 1.3, color: '#fff', background: 'rgba(7,11,22,.72)', borderLeft: `5px solid ${C.blue}`, padding: '7px 14px 8px 12px', whiteSpace: 'nowrap'}}>{s.label}</div>
    </AbsoluteFill>
  );
};
const Embers: React.FC<{k: number}> = ({k}) => <svg width={1920} height={1080} style={{position: 'absolute'}}>{Array.from({length: 46}, (_, i) => <circle key={i} cx={rnd(i) * 1920 + k * 260} cy={1120 - k * (500 + rnd(i + 7) * 1100)} r={3 + rnd(i + 3) * 11} fill={i % 3 ? '#ff8a3a' : '#ffd27a'} opacity={(1 - k) * 0.95} />)}</svg>;
const Wrap: React.FC<{s: Shot; next?: Shot}> = ({s, next}) => {
  const f = useCurrentFrame(), d = TR[s.tr], k = d ? outE(Math.min(1, (f + 1) / d)) : 1;
  let st: React.CSSProperties = {}, over: React.ReactNode = null;
  if (k < 1 && s.i > 0) {
    if (s.tr === 'zoom') st = {opacity: Math.min(1, k * 1.3), transform: `scale(${1.3 - 0.3 * k})`};
    if (s.tr === 'whip') st = {transform: `translateX(${(1 - k) * 100}%)`, filter: `blur(${(1 - k) * 14}px)`};
    if (s.tr === 'flash') over = <AbsoluteFill style={{background: '#dfe9ff', opacity: (1 - k) * 0.85}} />;
    if (s.tr === 'dark') over = <AbsoluteFill style={{background: '#02040a', opacity: 1 - k}} />;
    if (s.tr === 'ember') over = <><AbsoluteFill style={{background: '#ff6a1f', opacity: (1 - k) * 0.55, mixBlendMode: 'screen'}} /><Embers k={Math.min(1, (f + 1) / d)} /></>;
  }
  const n = s.e - s.s; if (next?.tr === 'zoom' && f > n - 5) st = {...st, transform: `scale(${1 + Math.max(0, f - n + 5) * 0.02})`};
  const G = GFX[s.name];
  return (
    <ShotCtx.Provider value={s.s / 30}>
      <AbsoluteFill style={st}>{s.kind === 'clip' ? <Clip s={s} /> : G ? <G {...s.p} /> : <AbsoluteFill style={{background: 'red', fontSize: 90}}>{s.name}</AbsoluteFill>}</AbsoluteFill>
      {over}
    </ShotCtx.Provider>
  );
};
const Grain = () => { const f = useCurrentFrame(); return <Img src={staticFile(`img/grain${Math.floor(f / 2) % 4}.png`)} style={{position: 'absolute', width: 1920, height: 1080, objectFit: 'cover', opacity: 0.06, mixBlendMode: 'overlay'}} />; };
const FadeOut = () => <AbsoluteFill style={{background: '#02040a', opacity: interpolate(useCurrentFrame(), [0, 14], [0, 1])}} />;

export const Film: React.FC = () => (
  <AbsoluteFill style={{background: '#02040a'}}>
    <Fonts />
    {/* Shriftlar birinchi kadrda tayyor bo'lishi uchun */}
    <div style={{position: 'absolute', opacity: 0.001, fontWeight: 700, fontFamily: HEAD}}>재三<span style={{fontFamily: BODY}}>재三a</span><b style={{fontWeight: 800}}>a</b></div>
    {shots.map((s, i) => { const nx = shots[i + 1], tail = nx && ['whip', 'zoom'].includes(nx.tr) ? TR[nx.tr] : 0; return <Sequence key={i} from={s.s} durationInFrames={s.e - s.s + tail} name={`${i} ${s.name}`}><Wrap s={s} next={nx} /></Sequence>; })}
    <Grain />
    <Sequence from={data.frames - 15}><FadeOut /></Sequence>
  </AbsoluteFill>
);
