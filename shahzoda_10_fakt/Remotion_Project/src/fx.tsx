import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/latin-ext-700.css';
import '@fontsource/montserrat/cyrillic-700.css';
import '@fontsource/montserrat/cyrillic-900.css';
import '@fontsource/playfair-display/cyrillic-900.css';
import '@fontsource/montserrat/500.css';
import '@fontsource/montserrat/700.css';
import '@fontsource/montserrat/900.css';
import '@fontsource/playfair-display/700.css';
import '@fontsource/playfair-display/900.css';
import '@fontsource/playfair-display/700-italic.css';
export const RED = '#e0446f', INK = '#130a12', CREAM = '#f7ece6', GOLD = '#eabf94', DIM = '#c3a9b0', PLUM = '#3b1430';
export const SERIF = "'Playfair Display',serif", SANS = "Montserrat,sans-serif";
export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ease = Easing.bezier(0.16, 1, 0.3, 1);
export const io = Easing.bezier(0.65, 0, 0.35, 1);
/** chegaralangan interpolatsiya */
export const L = (f: number, a: number, b: number, from = 0, to = 1, e: (n: number) => number = ease) => interpolate(f, [a, b], [from, to], {...cl, easing: e});
export const pop = (f: number, damping = 13) => spring({fps: 30, frame: f, config: {damping, stiffness: 190, mass: 0.7}});
export const cut = (n: string) => staticFile('cut/' + n);
export type P = {f: number; d: number; s: any};

export const Bg: React.FC<{hue?: string; x?: number; y?: number; k?: number}> = ({hue = '#5a1a42', x = 50, y = 40, k = 1}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: INK}}>
      <AbsoluteFill style={{background: `radial-gradient(60% 75% at ${x + Math.sin(f / 60) * 4}% ${y}%, ${hue} 0%, transparent 100%)`, opacity: k}} />
      <svg width={1920} height={1080} style={{position: 'absolute', opacity: 0.13}}>
        {Array.from({length: 9}, (_, i) => {const y = 120 + i * 120; const w = Math.sin(f / 50 + i) * 46; return <path key={i} d={`M-40 ${y} C 480 ${y - 150 + w}, 960 ${y + 150 - w}, 1960 ${y - 40 + w}`} fill="none" stroke={GOLD} strokeWidth={1.4} />;})}
      </svg>
    </AbsoluteFill>
  );
};
export const Dust: React.FC<{n?: number; c?: string; seed?: string}> = ({n = 26, c = GOLD, seed = 'd'}) => {
  const f = useCurrentFrame();
  return <svg width={1920} height={1080} style={{position: 'absolute'}}>{Array.from({length: n}, (_, i) => {
    const r = (k: string) => random(seed + k + i); const y = (r('y') * 1080 - f * (0.4 + r('v') * 1.2)) % 1080;
    return <circle key={i} cx={r('x') * 1920 + Math.sin(f / 40 + i) * 24} cy={y < 0 ? y + 1080 : y} r={1 + r('r') * 3.4} fill={c} opacity={0.12 + r('o') * 0.4} />;
  })}</svg>;
};
/** So‘zma-so‘z chiqadigan sarlavha */
export const Words: React.FC<{t: string; f: number; at?: number; step?: number; style?: React.CSSProperties; hi?: string[]}> = ({t, f, at = 0, step = 3, style, hi = []}) => (
  <div style={{fontFamily: SERIF, fontWeight: 900, color: CREAM, lineHeight: 1.08, ...style}}>
    {t.split(' ').map((w, i) => {const k = L(f, at + i * step, at + i * step + 12); return (
      <span key={i} style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'bottom', marginRight: '0.26em', paddingBottom: '0.12em', marginBottom: '-0.12em'}}>
        <span style={{display: 'inline-block', transform: `translateY(${(1 - k) * 110}%)`, color: hi.includes(w) ? RED : undefined}}>{w}</span></span>);})}
  </div>
);
export const Stamp: React.FC<{t: string; f: number; at: number; style?: React.CSSProperties; size?: number; rot?: number; c?: string}> = ({t, f, at, style, size = 80, rot = -9, c = RED}) => {
  if (f < at) return null; const k = L(f, at, at + 6, 0, 1, Easing.in(Easing.quad));
  return <div style={{position: 'absolute', transform: `rotate(${rot}deg) scale(${2.4 - 1.4 * k})`, opacity: Math.min(1, k * 1.6), border: `${size * 0.09}px solid ${c}`, borderRadius: size * 0.16, padding: `${size * 0.1}px ${size * 0.34}px`, color: c, fontFamily: SANS, fontWeight: 900, fontSize: size, letterSpacing: '0.04em', whiteSpace: 'nowrap', ...style}}>{t}</div>;
};
export const Num: React.FC<{f: number; at: number; dur: number; to: number; dec?: number; suf?: string; style?: React.CSSProperties}> = ({f, at, dur, to, dec = 0, suf = '', style}) => {
  const v = L(f, at, at + dur, 0, to); return <span style={{fontFamily: SERIF, fontWeight: 900, fontVariantNumeric: 'tabular-nums lining-nums', color: CREAM, ...style}}>{v.toFixed(dec).replace('.', ',')}{suf}</span>;
};
export const Abs: React.FC<{x?: number; y?: number; w?: number; style?: React.CSSProperties; children?: React.ReactNode}> = ({x, y, w, style, children}) => <div style={{position: 'absolute', left: x, top: y, width: w, ...style}}>{children}</div>;
export const Small: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 30, letterSpacing: '0.08em', color: DIM, ...style}}>{children}</div>;
export const Polaroid: React.FC<{src: string; name?: string; w?: number; style?: React.CSSProperties; dead?: number; children?: React.ReactNode}> = ({src, name, w = 270, style, dead = 0, children}) => (
  <div style={{position: 'absolute', width: w, background: '#f6ebe4', padding: w * 0.045, boxShadow: '0 22px 46px rgba(0,0,0,.6)', ...style}}>
    <Img src={cut(src)} style={{width: '100%', height: w * 1.02, objectFit: 'cover', display: 'block', filter: `grayscale(${dead}) brightness(${1 - dead * 0.35})`}} />
    {name ? <div style={{fontFamily: SANS, fontWeight: 700, fontSize: w * 0.098, color: '#1b1a18', textAlign: 'center', paddingTop: w * 0.05, whiteSpace: 'nowrap'}}>{name}</div> : null}
    {dead > 0 ? <svg viewBox="0 0 100 100" style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}} preserveAspectRatio="none"><path d="M10 12 L90 84" stroke={RED} strokeWidth={5} strokeDasharray={110} strokeDashoffset={110 * (1 - Math.min(1, dead * 2))} /><path d="M90 12 L10 84" stroke={RED} strokeWidth={5} strokeDasharray={110} strokeDashoffset={110 * (1 - Math.max(0, dead * 2 - 1))} /></svg> : null}
    {children}
  </div>
);
/** Oddiy odam silueti (0..100 x 0..200) */
export const Man: React.FC<{x: number; y: number; s?: number; c?: string; o?: number; kid?: boolean}> = ({x, y, s = 1, c = '#000', o = 1, kid}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} fill={c} opacity={o}>
    <circle cx={50} cy={kid ? 34 : 24} r={kid ? 21 : 18} /><path d={kid ? 'M26 62 Q50 50 74 62 L78 128 L68 128 L66 196 L52 196 L50 140 L48 196 L34 196 L32 128 L22 128 Z' : 'M16 58 Q50 38 84 58 L90 126 L78 128 L74 200 L54 200 L50 136 L46 200 L26 200 L22 128 L10 126 Z'} />
  </g>
);
export const shake = (f: number, at: number, a = 14, n = 12) => {const k = f < at || f > at + n ? 0 : 1 - (f - at) / n; return `translate(${Math.sin(f * 2.7) * a * k}px,${Math.cos(f * 3.3) * a * k}px)`;};

/** sahna ichidagi kadr: s.at (soniya) -> nisbiy kadr */
export const at = (s: any, i: number) => Math.round((s.at?.[i] ?? 0) * 30) - s.f;
/** Takrorlanuvchi motiv: 10 donali marjon; n tasi yongan */
export const Pearls: React.FC<{f: number; n: number; y?: number; w?: number; r?: number; sag?: number; step?: number; x?: number; dim?: number}> = ({f, n, y = 120, w = 1100, r = 26, sag = 90, step = 2, x = 960, dim}) => (
  <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
    <defs><radialGradient id="pl" cx="35%" cy="30%"><stop offset="0" stopColor="#fff" /><stop offset=".55" stopColor="#f6dfd6" /><stop offset="1" stopColor="#c98fa0" /></radialGradient><radialGradient id="pd" cx="35%" cy="30%"><stop offset="0" stopColor="#6c4a5e" /><stop offset="1" stopColor="#2b1526" /></radialGradient></defs>
    <path d={`M${x - w / 2 - 120} ${y - sag * 0.55} Q${x} ${y + sag * 2.1} ${x + w / 2 + 120} ${y - sag * 0.55}`} fill="none" stroke={GOLD} strokeWidth={2.5} opacity={0.6} />
    {Array.from({length: 10}, (_, i) => {const u = (i + 0.5) / 10; const px = x - w / 2 + u * w; const t = (px - (x - w / 2 - 120)) / (w + 240); const py = (1 - t) * (1 - t) * (y - sag * 0.55) + 2 * t * (1 - t) * (y + sag * 2.1) + t * t * (y - sag * 0.55); const on = i < n && i !== dim; const last = i === n - 1; const k = on ? (last ? pop(f - 12) : pop(f - i * step)) : 1; return <g key={i} transform={`translate(${px} ${py}) scale(${on ? k : 0.8})`}>{on && last ? <circle r={r * (1.5 + 0.25 * Math.sin(f / 6))} fill={RED} opacity={0.45} /> : null}<circle r={r} fill={on ? 'url(#pl)' : 'url(#pd)'} stroke={on ? '#fff' : '#57364a'} strokeWidth={1.5} /></g>;})}
  </svg>
);
export const Pic: React.FC<{src: string; x: number; y: number; w: number; h: number; style?: React.CSSProperties; pos?: string; z?: number}> = ({src, x, y, w, h, style, pos = '50% 25%', z = 1}) => <div style={{position: 'absolute', left: x, top: y, width: w, height: h, overflow: 'hidden', borderRadius: 14, boxShadow: '0 30px 70px rgba(0,0,0,.55)', ...style}}><Img src={cut(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transform: `scale(${z})`}} /></div>;
export const Vig: React.FC<{k?: number}> = ({k = 0.7}) => <AbsoluteFill style={{background: `radial-gradient(72% 78% at 50% 46%, transparent 45%, rgba(10,4,9,${k}))`}} />;
export const Crown: React.FC<{x: number; y: number; s: number; k?: number}> = ({x, y, s, k = 1}) => <g transform={`translate(${x} ${y}) scale(${s * k})`}><path d="M-60 30 L-74 -30 L-36 0 L0 -52 L36 0 L74 -30 L60 30 Z" fill={GOLD} stroke="#fff3e2" strokeWidth={4} strokeLinejoin="round" /><circle cx={0} cy={-56} r={9} fill="#fff" /><circle cx={-76} cy={-34} r={7} fill="#fff" /><circle cx={76} cy={-34} r={7} fill="#fff" /><rect x={-60} y={34} width={120} height={12} rx={5} fill={GOLD} /></g>;
