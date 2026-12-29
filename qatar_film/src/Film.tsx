import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import data from './shots.json';
import {BODY, C, Fonts, H, HEAD, ShotCtx, outE, pr, serrPath, useT} from './kit';
import * as S1 from './scenes1'; import * as S2 from './scenes2'; import * as S3 from './scenes3';
const GFX = {...S1, ...S2, ...S3} as unknown as Record<string, React.FC<any>>;
type Shot = {i: number; s: number; e: number; kind: string; name: string; p: any; tr: string; file?: string; label?: string};
const shots = data.shots as unknown as Shot[];
const TR: Record<string, number> = {cut: 0, serr: 13, zoom: 9, whip: 8, flash: 7, dark: 14};

const Clip: React.FC<{s: Shot}> = ({s}) => {
  const f = useCurrentFrame(), T = useT(), t0 = s.s / 30, n = s.e - s.s, p = s.p;
  const z = p.push ? interpolate(f, [0, n], [1.02, p.push + 0.02]) : s.i % 2 ? interpolate(f, [0, n], [1.02, 1.07]) : interpolate(f, [0, n], [1.07, 1.02]);
  const lab = pr(T, t0 + 0.1, 0.3) * (1 - pr(T, s.e / 30 - 0.2, 0.2));
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <OffthreadVideo muted src={staticFile(`clips/${s.file}.mp4`)} style={{width: '100%', height: '100%', transform: `scale(${z})`, filter: `${p.bw ? 'grayscale(1) contrast(1.12)' : 'contrast(1.06) saturate(1.05)'} ${p.sepia ? 'sepia(.55)' : ''} brightness(${p.dim ? 0.62 : p.big ? (p.low ? 0.92 : 0.72) : 1})`}} />
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(8,4,10,.25) 0%, rgba(8,4,10,0) 22%, rgba(8,4,10,0) 62%, rgba(8,4,10,.72) 100%)'}} />
      {p.tag ? <div style={{position: 'absolute', left: 60, top: 56, overflow: 'hidden'}}><div style={{transform: `translateX(${(pr(T, t0 + 0.15, 0.45) - 1) * 105}%)`, background: C.maroon, color: C.white, fontFamily: HEAD, fontWeight: 700, fontSize: 42, letterSpacing: 1.5, padding: '6px 44px 9px 22px', clipPath: 'polygon(0 0,calc(100% - 18px) 0,100% 25%,calc(100% - 18px) 50%,100% 75%,calc(100% - 18px) 100%,0 100%)'}}>{p.tag}</div></div> : null}
      {p.big ? (() => { const y0 = p.low ? 590 : 300, sz = p.big.length > 9 ? 170 : p.low ? 200 : 270; return <><H T={T} a={t0 + 0.25} size={sz} y={y0}>{p.big}</H><H T={T} a={t0 + 0.5} size={52} y={y0 + sz * 1.12} weight={700} color={C.sand} ls={3}>{p.bigsub}</H></>; })() : null}
      {p.quote ? <><AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(20,4,10,.88) 0%,rgba(20,4,10,.7) 28%,rgba(20,4,10,0) 48%)'}} /><H T={T} a={t0 + 0.15} size={104} y={90}>{p.quote}</H></> : null}
      <div style={{position: 'absolute', left: 44, bottom: 40, opacity: lab, fontFamily: BODY, fontWeight: 600, fontSize: 22, color: '#fff', background: 'rgba(12,6,10,.66)', borderLeft: `5px solid ${C.maroon}`, padding: '7px 14px 8px 12px', maxWidth: 440}}>{s.label}</div>
    </AbsoluteFill>
  );
};

const Wrap: React.FC<{s: Shot; next?: Shot}> = ({s, next}) => {
  const f = useCurrentFrame(), d = TR[s.tr], k = d ? outE(Math.min(1, (f + 1) / d)) : 1;
  let st: React.CSSProperties = {}, over: React.ReactNode = null;
  if (k < 1) {
    if (s.tr === 'serr') { const x = -120 + k * 2160; st = {clipPath: `path('${serrPath(x)}')`}; over = <svg width={1920} height={1080} style={{position: 'absolute'}}><path d={serrPath(x + 70) + serrPath(x)} fillRule="evenodd" fill={C.maroon} /></svg>; }
    if (s.tr === 'zoom') st = {opacity: Math.min(1, k * 1.3), transform: `scale(${1.35 - 0.35 * k})`};
    if (s.tr === 'whip') st = {transform: `translateX(${(1 - k) * 100}%)`};
    if (s.tr === 'flash') over = <AbsoluteFill style={{background: '#fff1dc', opacity: (1 - k) * 0.9}} />;
    if (s.tr === 'dark') over = <AbsoluteFill style={{background: '#050307', opacity: 1 - k}} />;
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
const Grain = () => { const f = useCurrentFrame(); return <Img src={staticFile(`img/grain${Math.floor(f / 2) % 4}.png`)} style={{position: 'absolute', width: 1920, height: 1080, objectFit: 'cover', opacity: 0.07, mixBlendMode: 'overlay'}} />; };

export const Film: React.FC = () => (
  <AbsoluteFill style={{background: '#050307'}}>
    <Fonts />
    {shots.map((s, i) => { const nx = shots[i + 1]; const tail = nx ? TR[nx.tr] : 0; return <Sequence key={i} from={s.s} durationInFrames={s.e - s.s + (nx && ['serr', 'whip', 'zoom'].includes(nx.tr) ? tail : 0)} name={`${i} ${s.name}`}><Wrap s={s} next={nx} /></Sequence>; })}
    <Grain />
    {/* Yakunda ovoz tugaguncha silliq qorayish */}
    <Sequence from={data.frames - 12}><FadeOut /></Sequence>
  </AbsoluteFill>
);
const FadeOut = () => <AbsoluteFill style={{background: '#050307', opacity: interpolate(useCurrentFrame(), [0, 11], [0, 1])}} />;
