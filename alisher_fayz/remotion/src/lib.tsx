import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {noise2D} from '@remotion/noise';

export const C = {cream: '#F6ECDA', gold: '#FFC24A', red: '#E8402A', ink: '#0D0B0A', blue: '#1E3A4C'};
export const out3 = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);
export const useT = () => { const f = useCurrentFrame(); const {fps} = useVideoConfig(); return f / fps; };
export const lerp = (t: number, a: number, b: number, x: number, y: number, e = inOut) =>
  b <= a ? (t >= a ? y : x) : interpolate(t, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
export const useSpring = (at: number, damping = 14, stiffness = 190, mass = 0.7) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  return spring({frame: f - at * fps, fps, config: {damping, stiffness, mass}});
};
/** Zarbadan keyin so'nuvchi kamera silkinishi */
export const shake = (t: number, hits: [number, number][]) => {
  let a = 0; for (const [h, p] of hits) if (t >= h) a += p * Math.exp(-(t - h) * 9);
  return a < 0.2 ? {x: 0, y: 0, r: 0} : {x: noise2D('x', t * 22, 0) * a, y: noise2D('y', t * 22, 5) * a, r: noise2D('r', t * 18, 9) * a * 0.04};
};

/** So'zlar zarba bilan kiradi: pastdan + blur (motion blur taassuroti) */
export const Words: React.FC<{lines: {w: string; at: number; c?: string; s?: number}[][]; size: number; y: number; align?: 'left' | 'center'; outAt?: number; x?: number; lh?: number}> =
  ({lines, size, y, align = 'left', outAt = 1e9, x = 70, lh = 1.04}) => {
    const t = useT(); const o = lerp(t, outAt, outAt + 0.16, 0, 1, Easing.in(Easing.cubic));
    return (
      <div style={{position: 'absolute', left: x, right: x, top: y, textAlign: align, fontFamily: 'Anton', textTransform: 'uppercase', opacity: 1 - o, transform: `translateY(${-60 * o}px)`, filter: o > 0 ? `blur(${o * 14}px)` : undefined}}>
        {lines.map((l, i) => (
          <div key={i} style={{lineHeight: lh, whiteSpace: 'nowrap'}}>
            {l.map((w, k) => <Word key={k} {...w} size={size * (w.s ?? 1)} last={k === l.length - 1} />)}
          </div>
        ))}
      </div>
    );
  };
const Word: React.FC<{w: string; at: number; c?: string; size: number; last: boolean}> = ({w, at, c = C.cream, size, last}) => {
  const t = useT(); const s = useSpring(at, 15, 230, 0.6); const v = Math.max(0, 1 - (t - at) / 0.16);
  if (t < at) return <span style={{fontSize: size, opacity: 0, marginRight: last ? 0 : size * 0.22}}>{w}</span>;
  return <span style={{display: 'inline-block', fontSize: size, color: c, marginRight: last ? 0 : size * 0.22, letterSpacing: '0.005em',
    transform: `translateY(${(1 - s) * size * 0.75}px) scale(${1 + (1 - s) * 0.35}) rotate(${(1 - s) * -4}deg)`, filter: v > 0.02 ? `blur(${v * 12}px)` : undefined,
    textShadow: '0 5px 0 rgba(0,0,0,.28), 0 12px 46px rgba(0,0,0,.6)'}}>{w}</span>;
};

/** Yorliq: chiziq + matn, niqobdan chiqadi */
export const Tag: React.FC<{text: string; sub?: string; at: number; outAt?: number; x: number; y: number}> = ({text, sub, at, outAt = 1e9, x, y}) => {
  const t = useT(); const a = lerp(t, at, at + 0.45, 0, 1, out3) * (1 - lerp(t, outAt, outAt + 0.2, 0, 1));
  return <div style={{position: 'absolute', left: x, top: y, display: 'flex', gap: 22, clipPath: `inset(-20px ${(1 - a) * 100}% -20px 0)`}}>
    <div style={{width: 9, background: C.red, transform: `scaleY(${a})`, transformOrigin: 'top'}} />
    <div style={{transform: `translateX(${(1 - a) * -50}px)`, textShadow: '0 4px 26px rgba(0,0,0,.75)'}}>
      <div style={{fontFamily: 'Anton', fontSize: 72, lineHeight: 1.1, color: C.cream, letterSpacing: '.01em'}}>{text}</div>
      {sub ? <div style={{fontFamily: 'Inter Variable', fontWeight: 650, fontSize: 36, color: C.gold, marginTop: 4}}>{sub}</div> : null}
    </div></div>;
};

export const Finish: React.FC = () => {
  const f = useCurrentFrame(); const k = Math.floor(f / 2);
  return <>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 78% 66% at 50% 47%, transparent 52%, rgba(6,4,3,.62) 118%)'}} />
    <AbsoluteFill style={{opacity: 0.13, mixBlendMode: 'overlay', backgroundImage: `url(${staticFile('img/grain.png')})`, backgroundSize: '640px', backgroundPosition: `${(k * 197) % 640}px ${(k * 331) % 640}px`}} />
  </>;
};
export const LightLeak: React.FC<{at: number; d?: number; side?: 1 | -1}> = ({at, d = 0.55, side = 1}) => {
  const t = useT(); if (t < at - d * 0.35 || t > at + d) return null; const p = (t - at + d * 0.35) / (d * 1.35); const a = Math.sin(Math.PI * p) ** 1.4;
  return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: a * 0.7, background: `radial-gradient(ellipse 55% 150% at ${side > 0 ? -10 + p * 120 : 110 - p * 120}% 40%, rgba(255,196,110,1), rgba(240,96,30,.75) 38%, rgba(120,20,5,0) 72%)`}} />;
};
export const Pic: React.FC<{src: string; style?: React.CSSProperties}> = ({src, style}) => <Img src={staticFile(src)} style={style} />;
