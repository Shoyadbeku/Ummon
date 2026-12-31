import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';

export const FPS = 30;
export const GOLD = '#FFC83D', RED = '#FF2E58', INK = '#0B0A12', PAPER = '#FFF6E6', NIGHT = '#141226';
export const f = (s: number) => Math.round(s * FPS);
export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ease = Easing.bezier(0.16, 1, 0.3, 1);
export const easeIn = Easing.bezier(0.7, 0, 0.84, 0);
export const io = Easing.bezier(0.65, 0, 0.35, 1);
export const pop = (fr: number, damping = 13, stiffness = 200) => spring({fps: FPS, frame: fr, config: {damping, stiffness, mass: 0.7}});
export const tw = (fr: number, a: number, b: number, x = 0, y = 1, e: (n: number) => number = ease) => interpolate(fr, [a, Math.max(a + 1, b)], [x, y], {...cl, easing: e});

export const Clip: React.FC<{id: string; style?: React.CSSProperties; rate?: number}> = ({id, style, rate}) => (
  <OffthreadVideo muted playbackRate={rate} src={staticFile(`clips/${id}.mp4`)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);
export const Pic: React.FC<{src: string; style?: React.CSSProperties}> = ({src, style}) => <Img src={staticFile(src)} style={{position: 'absolute', ...style}} />;

export const camera = (mv: string, fr: number, len: number, seed: string) => {
  const p = interpolate(fr, [0, len + 8], [0, 1], cl);
  const punch = interpolate(fr, [0, 10], [0.08, 0], {...cl, easing: ease});
  const side = random(seed) > 0.5 ? 1 : -1;
  if (mv === 'punch') return `scale(${1.24 - 0.17 * ease(Math.min(1, fr / 14)) + p * 0.05})`;
  if (mv === 'pan') return `scale(${1.1 + punch}) translateX(${interpolate(p, [0, 1], [2.8 * side, -2.8 * side])}%)`;
  if (mv === 'out') return `scale(${1.13 - 0.1 * p + punch})`;
  return `scale(${1.02 + 0.09 * p + punch}) translateY(${interpolate(p, [0, 1], [0.6, -0.6])}%)`;
};

export const TR = 7;
export const tlen = (tr?: string) => (tr === 'star' || tr === 'door' ? 13 : TR);
const starClip = (k: number) => 'polygon(' + Array.from({length: 10}, (_, i) => {const a = -Math.PI / 2 + (i * Math.PI) / 5 + (1 - k) * 0.9; const r = (i % 2 ? 0.45 : 1) * 2900 * k * k; return `${960 + Math.cos(a) * r}px ${520 + Math.sin(a) * r}px`;}).join(',') + ')';
const trStyle = (tr: string, k: number, out: boolean): React.CSSProperties => {
  if (tr === 'whipL' || tr === 'whipR') {
    const d = tr === 'whipL' ? 1 : -1, e = Easing.bezier(0.5, 0, 0.1, 1)(k), b = Math.sin(Math.PI * k);
    return {transform: `translateX(${out ? -d * e * 100 : d * (1 - e) * 100}%)`, filter: b > 0.12 ? `url(#wb${Math.max(1, Math.round(b * 4))})` : undefined};
  }
  if (tr === 'zoom') return out
    ? {transform: `scale(${1 + 1.1 * k * k})`, filter: `blur(${k * 16}px)`, opacity: 1 - Math.max(0, k - 0.45) * 1.8}
    : {transform: `scale(${1.4 - 0.4 * ease(k)})`, filter: k < 0.75 ? `blur(${(1 - k) * 12}px)` : undefined, opacity: Math.min(1, k * 2.4)};
  if (tr === 'star') return out ? {transform: `scale(${1 + 0.1 * k})`} : {clipPath: starClip(k)};
  if (tr === 'door') return out ? {} : {transform: `scale(${1.25 - 0.25 * ease(k)})`, clipPath: `inset(0 ${50 * (1 - Easing.bezier(0.6, 0, 0.2, 1)(k))}%)`};
  if (tr === 'leak') return out ? {} : {opacity: Math.min(1, k * 1.25)};
  return {};
};
export const Defs = () => <svg width={0} height={0} style={{position: 'absolute'}}>{[1, 2, 3, 4].map((i) => <filter key={i} id={`wb${i}`} x="-20%" width="140%"><feGaussianBlur stdDeviation={`${i * 26} 0`} /></filter>)}</svg>;

export const Layer: React.FC<{tr: string; next?: string; len: number; children: React.ReactNode}> = ({tr, next, len, children}) => {
  const fr = useCurrentFrame();
  const kin = Math.min(1, (fr + 1) / tlen(tr)), kout = Math.max(0, Math.min(1, (fr - len + 1) / tlen(next)));
  if (next && fr >= len && ['flash', 'none', 'glitch'].includes(next)) return null;
  const a = tr !== 'none' && kin < 1 ? trStyle(tr, kin, false) : {}, b = next && kout > 0 ? trStyle(next, kout, true) : {};
  const g = tr === 'glitch' && fr < 6;
  return (
    <AbsoluteFill style={{...a, ...b, overflow: 'hidden'}}>
      {children}
      {g ? [0, 1, 2].map((i) => {
        const y = random(`g${i}${fr >> 1}`) * 85;
        return <AbsoluteFill key={i} style={{clipPath: `inset(${y}% 0 ${100 - y - 6 - i * 3}% 0)`, transform: `translateX(${(random(`x${i}${fr >> 1}`) - 0.5) * 300}px)`, filter: `hue-rotate(${i * 90}deg) saturate(2.2)`}}>{children}</AbsoluteFill>;
      }) : null}
    </AbsoluteFill>
  );
};
export const Flash: React.FC<{at: number; kind: string}> = ({at, kind}) => {
  const fr = useCurrentFrame() - at;
  if (fr < -2 || fr > 16) return null;
  if (kind === 'leak') {
    const p = interpolate(fr, [-2, 16], [0, 1], cl);
    return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: Math.sin(Math.PI * p) * 0.9, background: `radial-gradient(45% 70% at ${-10 + p * 120}% ${35 + p * 20}%, #ffd58a 0%, #ff8a2a 35%, #c2261a66 62%, transparent 80%)`}} />;
  }
  return <AbsoluteFill style={{background: '#fff8ea', opacity: interpolate(fr, [-1, 0, 6], [0, 0.8, 0], cl)}} />;
};

const cw = (c: string) => (/[«»]/.test(c) ? 0.43 : /[I‘’.!|:,·]/.test(c) ? 0.25 : /[MW]/.test(c) ? 0.58 : c === ' ' ? 0.2 : 0.455);
export const fit = (t: string, size: number, max = 1660) => Math.min(size, max / [...t].reduce((a, c) => a + cw(c), 0));

/** Harfma-harf kiradigan katta so‘z. x,y – markaz */
export const Slam: React.FC<{t: string; at: number; to?: number; x?: number; y: number; size: number; color?: string; font?: string; from?: 'up' | 'down' | 'big' | 'left'; rot?: number; max?: number; step?: number}> =
  ({t, at, to = 1e6, x = 960, y, size, color = PAPER, font = 'Anton', from = 'up', rot = 0, max = 1660, step = 1}) => {
    const fr = useCurrentFrame();
    size = fit(t, size, max);
    if (fr < at || fr > to) return null;
    const o = interpolate(fr, [to - 5, to], [0, 1], {...cl, easing: easeIn});
    return (
      <div style={{position: 'absolute', left: x - 960, width: 1920, top: y - size * 0.55, display: 'flex', justifyContent: 'center', transform: `rotate(${rot}deg) scale(${1 + (fr - at) * 0.0007}) translateY(${-o * 60}px)`, opacity: 1 - o, whiteSpace: 'pre'}}>
        {[...t].map((c, i) => {
          const s = pop(fr - at - i * step), k = Math.min(1, s);
          const tf = from === 'big' ? `scale(${2.6 - 1.6 * s})` : from === 'left' ? `translateX(${(1 - s) * -240}px)` : `translateY(${(1 - s) * (from === 'up' ? 150 : -150)}px) rotate(${(1 - s) * (i % 2 ? 9 : -9)}deg)`;
          return <span key={i} style={{display: 'inline-block', fontFamily: font, fontSize: size, lineHeight: 1.1, color, transform: tf, opacity: Math.min(1, k * 1.6), filter: k < 0.8 ? `blur(${(1 - k) * 12}px)` : undefined, textShadow: '0 6px 0 rgba(0,0,0,.28), 0 12px 46px rgba(0,0,0,.65)'}}>{c}</span>;
        })}
      </div>
    );
  };

/** Chapdan ochiladigan taxtacha. x – chap chet yoki (c) markaz */
export const Tag: React.FC<{t: string; at: number; to?: number; x?: number; y: number; size?: number; bg?: string; color?: string; rot?: number; center?: boolean}> = ({t, at, to = 1e6, x = 960, y, size = 40, bg = GOLD, color = INK, rot = 0, center = true}) => {
  const fr = useCurrentFrame();
  if (fr < at || fr > to) return null;
  const k = tw(fr, at, at + 10), ty = tw(fr, at + 3, at + 14, 70, 0), o = interpolate(fr, [to - 6, to], [0, 1], {...cl, easing: easeIn});
  return (
    <div style={{position: 'absolute', left: x, top: y, transform: `${center ? 'translateX(-50%) ' : ''}rotate(${rot}deg)`}}>
      <div style={{background: bg, padding: `${size * 0.26}px ${size * 0.6}px ${size * 0.3}px`, clipPath: `inset(0 ${(1 - k) * 100}% 0 ${o * 100}%)`, overflow: 'hidden', borderRadius: 8}}>
        <div style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: size, color, transform: `translateY(${ty}%)`, whiteSpace: 'nowrap'}}>{t}</div>
      </div>
    </div>
  );
};
export const Txt: React.FC<{t: string; at?: number; x?: number; y: number; size?: number; color?: string; w?: number; font?: string; center?: boolean; style?: React.CSSProperties}> = ({t, at = 0, x = 960, y, size = 34, color = PAPER, w = 800, font = 'Montserrat', center = true, style}) => {
  const fr = useCurrentFrame();
  const k = tw(fr, at, at + 12);
  return <div style={{position: 'absolute', left: x, top: y, transform: `${center ? 'translateX(-50%) ' : ''}translateY(${(1 - k) * 24}px)`, opacity: k, fontFamily: font, fontWeight: w, fontStyle: font === 'Playfair' ? 'italic' : undefined, fontSize: size, color, whiteSpace: 'pre', textAlign: center ? 'center' : 'left', ...style}}>{t}</div>;
};
/** Odometr */
export const Odo: React.FC<{n: string; at: number; x?: number; y: number; size: number; color?: string; dur?: number}> = ({n, at, x = 960, y, size, color = PAPER, dur = 22}) => {
  const fr = useCurrentFrame();
  if (fr < at) return null;
  const h = size * 1.12;
  return (
    <div style={{position: 'absolute', left: x - 960, width: 1920, top: y - h / 2, display: 'flex', justifyContent: 'center'}}>
      {[...n].map((c, i) => {
        if (!/\d/.test(c)) return <div key={i} style={{height: h, lineHeight: `${h}px`, fontFamily: 'Anton', fontSize: size, color, whiteSpace: 'pre'}}>{c}</div>;
        const p = tw(fr, at + i * 3, at + dur + i * 3, 0, 1, Easing.bezier(0.2, 0.9, 0.2, 1)), v = p < 0.7 ? (1 - p) * 8 : 0;
        return <div key={i} style={{height: h, overflow: 'hidden', width: size * 0.53}}><div style={{transform: `translateY(${-p * (10 + Number(c)) * h}px)`, filter: v > 1 ? `blur(${v}px)` : undefined}}>{Array.from({length: 20}, (_, d) => <div key={d} style={{height: h, lineHeight: `${h}px`, textAlign: 'center', fontFamily: 'Anton', fontSize: size, color, textShadow: '0 10px 40px rgba(0,0,0,.6)'}}>{d % 10}</div>)}</div></div>;
      })}
    </div>
  );
};
export const Shade: React.FC<{pos?: 'b' | 't' | 'all'; a?: number}> = ({pos = 'b', a = 0.6}) => (
  <AbsoluteFill style={{background: pos === 'all' ? `rgba(8,6,14,${a})` : pos === 'b' ? `linear-gradient(to top, rgba(8,6,14,${a}) 6%, rgba(8,6,14,${a * 0.6}) 26%, transparent 55%)` : `linear-gradient(to bottom, rgba(8,6,14,${a}) 4%, transparent 40%)`}} />
);
/** Grafik sahnalar foni: harakatlanuvchi nur + nuqtalar */
export const Bg: React.FC<{c?: string; b?: string; light?: boolean}> = ({c = '#3a2a7a', b = NIGHT, light}) => {
  const fr = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: light ? '#F3E7CF' : b}}>
      <AbsoluteFill style={{background: `radial-gradient(48% 70% at ${30 + Math.sin(fr / 50) * 14}% ${38 + Math.cos(fr / 60) * 10}%, ${c}${light ? '55' : 'cc'} 0%, transparent 70%), radial-gradient(40% 60% at ${76 - Math.sin(fr / 60) * 12}% 74%, ${light ? '#ff8a3d44' : '#7a1f4a99'} 0%, transparent 70%)`}} />
      <AbsoluteFill style={{opacity: light ? 0.16 : 0.13, backgroundImage: `radial-gradient(${light ? '#7a4a1a' : '#fff'} 1.6px, transparent 1.8px)`, backgroundSize: '30px 30px', backgroundPosition: `${fr * 0.4}px ${fr * 0.25}px`}} />
      <AbsoluteFill style={{background: 'radial-gradient(75% 75% at 50% 48%, transparent 55%, rgba(0,0,0,.5) 100%)', opacity: light ? 0.45 : 1}} />
    </AbsoluteFill>
  );
};
export const Card: React.FC<{x: number; y: number; w: number; h: number; at?: number; rot?: number; r?: number; bg?: string; children?: React.ReactNode; style?: React.CSSProperties; dy?: number; border?: string}> = ({x, y, w, h, at = 0, rot = 0, r = 18, bg = '#1d1a33', children, style, dy = 160, border}) => {
  const fr = useCurrentFrame(), s = pop(fr - at, 14, 150);
  return <div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, borderRadius: r, overflow: 'hidden', background: bg, transform: `translateY(${(1 - s) * dy}px) rotate(${rot + (1 - s) * 6}deg) scale(${0.8 + 0.2 * s})`, opacity: Math.min(1, s * 1.8), boxShadow: '0 26px 70px rgba(0,0,0,.55)', border, boxSizing: 'border-box', ...style}}>{children}</div>;
};
