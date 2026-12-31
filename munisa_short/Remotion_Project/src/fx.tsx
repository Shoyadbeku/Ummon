import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';

export const FPS = 30;
export const GOLD = '#FFC83D';
export const RED = '#FF3B52';
export const INK = '#0B0A10';
export const PAPER = '#FFF6E6';
export const f = (s: number) => Math.round(s * FPS);
export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ease = Easing.bezier(0.16, 1, 0.3, 1);
export const easeIn = Easing.bezier(0.7, 0, 0.84, 0);
export const pop = (fr: number, damping = 13, stiffness = 210) => spring({fps: FPS, frame: fr, config: {damping, stiffness, mass: 0.7}});

export const Clip: React.FC<{id: string; style?: React.CSSProperties; from?: number}> = ({id, style, from = 0}) => (
  <OffthreadVideo muted src={staticFile(`clips/${id}.mp4`)} startFrom={from} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);
export const Matte: React.FC<{id: string; style?: React.CSSProperties}> = ({id, style}) => (
  <OffthreadVideo muted transparent src={staticFile(`clips/${id}_m.webm`)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);

/** Kamera: har kadrda sokin harakat + boshida "punch" */
export const camera = (mv: string, fr: number, len: number, seed: string) => {
  const p = interpolate(fr, [0, len + 8], [0, 1], cl);
  const punch = interpolate(fr, [0, 9], [0.09, 0], {...cl, easing: ease});
  const side = random(seed) > 0.5 ? 1 : -1;
  if (mv === 'punch') return `scale(${1.32 - 0.22 * ease(Math.min(1, fr / 14)) + p * 0.05})`;
  if (mv === 'pan') return `scale(${1.13 + punch}) translateX(${interpolate(p, [0, 1], [3.6 * side, -3.6 * side])}%)`;
  if (mv === 'out') return `scale(${1.17 - 0.12 * p + punch})`;
  return `scale(${1.03 + 0.1 * p + punch}) translateY(${interpolate(p, [0, 1], [0.8, -0.8])}%)`;
};

const T = 7;
export const tlen = (tr?: string) => (tr === 'star' || tr === 'door' ? 13 : T);
const starClip = (k: number) => 'polygon(' + Array.from({length: 10}, (_, i) => {const a = -Math.PI / 2 + (i * Math.PI) / 5 + (1 - k) * 0.9; const r = (i % 2 ? 0.45 : 1) * 2700 * k * k; return `${540 + Math.cos(a) * r}px ${860 + Math.sin(a) * r}px`;}).join(',') + ')';
/** Kirish/chiqish o‘tishlari. k: 0→1 */
const trStyle = (tr: string, k: number, out: boolean): React.CSSProperties => {
  if (tr === 'whipL' || tr === 'whipR') {
    const d = tr === 'whipL' ? 1 : -1;
    const e = Easing.bezier(0.5, 0, 0.1, 1)(k);
    const b = Math.sin(Math.PI * k);
    return {transform: `translateX(${out ? -d * e * 100 : d * (1 - e) * 100}%)`, filter: b > 0.12 ? `url(#wb${Math.round(b * 4)})` : undefined};
  }
  if (tr === 'zoom') {
    return out
      ? {transform: `scale(${1 + 1.1 * k * k})`, filter: `blur(${k * 18}px)`, opacity: 1 - Math.max(0, k - 0.45) * 1.8}
      : {transform: `scale(${1.45 - 0.45 * ease(k)})`, filter: k < 0.75 ? `blur(${(1 - k) * 14}px)` : undefined, opacity: Math.min(1, k * 2.4)};
  }
  if (tr === 'star') return out ? {transform: `scale(${1 + 0.12 * k})`} : {clipPath: starClip(k)};
  if (tr === 'door') return out ? {} : {transform: `scale(${1.35 - 0.35 * ease(k)})`, clipPath: `inset(0 ${50 * (1 - Easing.bezier(0.6, 0, 0.2, 1)(k))}%)`};
  if (tr === 'dial') return out ? {filter: `blur(${k * 10}px)`} : {opacity: Math.min(1, k * 1.6), filter: k < 0.8 ? `blur(${(1 - k) * 22}px) brightness(${1 + (1 - k)})` : undefined, transform: `translateX(${(1 - ease(k)) * 9}%)`};
  if (tr === 'leak') return out ? {} : {opacity: Math.min(1, k * 1.25)};
  return {};
};

export const Defs = () => (
  <svg width={0} height={0} style={{position: 'absolute'}}>
    {[1, 2, 3, 4].map((i) => (
      <filter key={i} id={`wb${i}`} x="-20%" width="140%"><feGaussianBlur stdDeviation={`${i * 22} 0`} /></filter>
    ))}
  </svg>
);

export const Layer: React.FC<{tr: string; next?: string; len: number; children: React.ReactNode}> = ({tr, next, len, children}) => {
  const fr = useCurrentFrame();
  const kin = Math.min(1, (fr + 1) / tlen(tr));
  const kout = Math.max(0, Math.min(1, (fr - len + 1) / tlen(next)));
  if (next && fr >= len && ['flash', 'none', 'glitch', 'cloth'].includes(next)) return null;
  const a = tr !== 'none' && kin < 1 ? trStyle(tr, kin, false) : {};
  const b = next && kout > 0 ? trStyle(next, kout, true) : {};
  const g = tr === 'glitch' && fr < 7;
  return (
    <AbsoluteFill style={{...a, ...b, overflow: 'hidden'}}>
      {children}
      {g ? [0, 1, 2, 3].map((i) => {
        const y = random(`g${i}${fr >> 1}`) * 85;
        return <AbsoluteFill key={i} style={{clipPath: `inset(${y}% 0 ${100 - y - 5 - i * 2}% 0)`, transform: `translateX(${(random(`x${i}${fr >> 1}`) - 0.5) * 260}px)`, filter: `hue-rotate(${i * 70}deg) saturate(2.2)`}}>{children}</AbsoluteFill>;
      }) : null}
    </AbsoluteFill>
  );
};

export const Flash: React.FC<{at: number; kind: string}> = ({at, kind}) => {
  const fr = useCurrentFrame() - at;
  if (fr < -2 || fr > 16) return null;
  if (kind === 'leak') {
    const p = interpolate(fr, [-2, 16], [0, 1], cl);
    return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: Math.sin(Math.PI * p) * 0.95, background: `radial-gradient(60% 45% at ${-10 + p * 120}% ${35 + p * 20}%, #ffd58a 0%, #ff8a2a 35%, #c2261a66 62%, transparent 80%)`}} />;
  }
  return <AbsoluteFill style={{background: '#fff8ea', opacity: interpolate(fr, [-1, 0, 6], [0, 0.85, 0], cl)}} />;
};

const cw = (c: string) => (/[I‘’.!|]/.test(c) ? 0.25 : /[MW]/.test(c) ? 0.58 : c === ' ' ? 0.2 : 0.455);
export const fit = (t: string, size: number, max = 930) => Math.min(size, max / [...t].reduce((a, c) => a + cw(c), 0));

/** Harfma-harf uchib kiradigan katta so‘z */
export const Slam: React.FC<{t: string; at: number; to: number; y: number; size: number; color?: string; font?: string; from?: 'up' | 'down' | 'big' | 'left'; rot?: number; ls?: number; shadow?: boolean; x?: number; step?: number}> =
  ({t, at, to, y, size, color = PAPER, font = 'Anton', from = 'up', rot = 0, ls = 0, shadow = true, x = 0, step = 1.1}) => {
    const fr = useCurrentFrame();
    size = fit(t, size);
    if (fr < at || fr > to) return null;
    const o = interpolate(fr, [to - 5, to], [0, 1], {...cl, easing: easeIn});
    return (
      <div style={{position: 'absolute', left: x, right: -x, top: y, display: 'flex', justifyContent: 'center', transform: `rotate(${rot}deg) scale(${1 + (fr - at) * 0.0009}) translateY(${-o * 60}px)`, opacity: 1 - o, filter: o > 0.1 ? `blur(${o * 14}px)` : undefined, whiteSpace: 'pre'}}>
        {[...t].map((c, i) => {
          const s = pop(fr - at - i * step);
          const k = Math.min(1, s);
          const tf = from === 'big' ? `scale(${2.6 - 1.6 * s})` : from === 'left' ? `translateX(${(1 - s) * -240}px)` : `translateY(${(1 - s) * (from === 'up' ? 170 : -170)}px) rotate(${(1 - s) * (i % 2 ? 9 : -9)}deg)`;
          return <span key={i} style={{display: 'inline-block', fontFamily: font, fontSize: size, lineHeight: 1.08, letterSpacing: ls, color, transform: tf, opacity: Math.min(1, k * 1.6), filter: k < 0.8 ? `blur(${(1 - k) * 12}px)` : undefined, textShadow: shadow ? '0 8px 0 rgba(0,0,0,.28), 0 14px 50px rgba(0,0,0,.6)' : undefined}}>{c}</span>;
        })}
      </div>
    );
  };

/** Rangli taxtacha: chapdan ochiladi */
export const Tag: React.FC<{t: string; at: number; to: number; y: number; size?: number; bg?: string; color?: string; x?: number; rot?: number}> = ({t, at, to, y, size = 54, bg = GOLD, color = INK, x = 0, rot = 0}) => {
  const fr = useCurrentFrame();
  if (fr < at || fr > to) return null;
  const k = interpolate(fr - at, [0, 9], [0, 1], {...cl, easing: ease});
  const tx = interpolate(fr - at, [3, 13], [70, 0], {...cl, easing: ease});
  const o = interpolate(fr, [to - 6, to], [0, 1], {...cl, easing: easeIn});
  return (
    <div style={{position: 'absolute', left: x, right: -x, top: y, display: 'flex', justifyContent: 'center', transform: `rotate(${rot}deg)`}}>
      <div style={{background: bg, padding: '14px 34px 16px', clipPath: `inset(0 ${(1 - k) * 100}% 0 ${o * 100}%)`, overflow: 'hidden', borderRadius: 10}}>
        <div style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: size, color, letterSpacing: 0.5, transform: `translateY(${tx}%)`, whiteSpace: 'nowrap'}}>{t}</div>
      </div>
    </div>
  );
};

/** Aylanadigan raqamlar (odometr) */
export const Odo: React.FC<{n: string; at: number; to: number; y: number; size: number; color?: string; dur?: number}> = ({n, at, to, y, size, color = PAPER, dur = 22}) => {
  const fr = useCurrentFrame();
  if (fr < at || fr > to) return null;
  const h = size * 1.12;
  const o = interpolate(fr, [to - 5, to], [0, 1], {...cl, easing: easeIn});
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: 1 - o, transform: `scale(${1 + o * 0.25})`}}>
      {[...n].map((c, i) => {
        const p = interpolate(fr - at, [i * 3, dur + i * 3], [0, 1], {...cl, easing: Easing.bezier(0.2, 0.9, 0.2, 1)});
        const total = 10 + Number(c);
        const pos = p * total;
        const v = p < 0.7 ? (1 - p) * 9 : 0;
        return (
          <div key={i} style={{height: h, overflow: 'hidden', width: size * 0.53}}>
            <div style={{transform: `translateY(${-pos * h}px)`, filter: v > 1 ? `blur(${v}px)` : undefined}}>
              {Array.from({length: 20}, (_, d) => <div key={d} style={{height: h, lineHeight: `${h}px`, textAlign: 'center', fontFamily: 'Anton', fontSize: size, color, textShadow: '0 12px 40px rgba(0,0,0,.6)'}}>{d % 10}</div>)}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const Credit: React.FC<{t: string; at: number; to: number}> = ({t, at, to}) => {
  const fr = useCurrentFrame();
  if (fr < at || fr > to) return null;
  return <div style={{position: 'absolute', left: 56, top: 236, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 34, color: '#fff', opacity: interpolate(fr, [at, at + 6, to - 4, to], [0, 0.9, 0.9, 0], cl), borderLeft: `5px solid ${GOLD}`, paddingLeft: 14, textShadow: '0 2px 12px #000'}}>{t}</div>;
};

/** Matn o‘qilishi uchun yumshoq qoraytirish */
export const Shade: React.FC<{at: number; to: number; pos?: 'b' | 't' | 'all'; a?: number}> = ({at, to, pos = 'b', a = 0.6}) => {
  const fr = useCurrentFrame();
  if (fr < at || fr > to) return null;
  const bg = pos === 'all' ? `rgba(8,6,14,${a})` : pos === 'b' ? `linear-gradient(to top, rgba(8,6,14,${a}) 12%, rgba(8,6,14,${a * 0.55}) 34%, transparent 56%)` : `linear-gradient(to bottom, rgba(8,6,14,${a}) 8%, transparent 48%)`;
  return <AbsoluteFill style={{background: bg, opacity: interpolate(fr, [at, at + 6], [0, 1], cl)}} />;
};
