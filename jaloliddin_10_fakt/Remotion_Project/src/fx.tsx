import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';
import '@fontsource/montserrat/latin-ext-700.css';
import '@fontsource/montserrat/cyrillic-700.css';
import '@fontsource/montserrat/cyrillic-900.css';
import '@fontsource/oswald/600.css';
import '@fontsource/oswald/700.css';
import '@fontsource/oswald/latin-ext-700.css';
import '@fontsource/montserrat/500.css';
import '@fontsource/montserrat/700.css';
import '@fontsource/montserrat/900.css';
export const RED = '#18b4c8', INK = '#06141a', CREAM = '#f3f1ea', GOLD = '#e59a5c', DIM = '#9db6bb', PLUM = '#0e3a45', HOT = '#f0532d';
export const SERIF = "Oswald,sans-serif", SANS = "Montserrat,sans-serif";
export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ease = Easing.bezier(0.16, 1, 0.3, 1);
export const io = Easing.bezier(0.65, 0, 0.35, 1);
/** chegaralangan interpolatsiya */
export const L = (f: number, a: number, b: number, from = 0, to = 1, e: (n: number) => number = ease) => interpolate(f, [a, b], [from, to], {...cl, easing: e});
export const pop = (f: number, damping = 13) => spring({fps: 30, frame: f, config: {damping, stiffness: 190, mass: 0.7}});
export const cut = (n: string) => staticFile('cut/' + n);
export type P = {f: number; d: number; s: any};

export const Bg: React.FC<{hue?: string; x?: number; y?: number; k?: number}> = ({hue = '#0f4a57', x = 50, y = 40, k = 1}) => {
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
  <div style={{fontFamily: SERIF, fontWeight: 700, color: CREAM, lineHeight: 1.12, letterSpacing: '-0.005em', ...style}}>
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
/** Takrorlanuvchi motiv: 10 jo‘mrakli mis quvur; n tasi ochiq, suv oqadi */
export const Pipe: React.FC<{f: number; n: number; y?: number; x?: number; w?: number; k?: number; fresh?: boolean}> = ({f, n, y = 110, x = 110, w = 1080, k = 1, fresh = true}) => {
  const st = w / 10; const fill = fresh ? (n - 1 + L(f, 6, 26, 0, 1, io)) * st : n * st;
  return <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', opacity: k}}>
    <defs><linearGradient id="cu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6e3b1f" /><stop offset=".28" stopColor="#f7c79c" /><stop offset=".5" stopColor="#d98a4c" /><stop offset="1" stopColor="#5a2d16" /></linearGradient></defs>
    <rect x={x - 130} y={y - 20} width={w + 170} height={40} fill="url(#cu)" /><rect x={x - 130} y={y - 9} width={w + 170} height={18} rx={9} fill="#071a20" />
    <rect x={x - 130} y={y - 9} width={130 + fill} height={18} rx={9} fill={RED} /><path d={`M${x - 130} ${y} ${Array.from({length: Math.max(1, Math.floor((130 + fill) / 12))}, (_, i) => `L${x - 130 + i * 12} ${y + Math.sin(i * 0.8 - f * 0.45) * 4}`).join(' ')}`} stroke="#c9f7ff" strokeWidth={3} fill="none" opacity={0.8} />
    {Array.from({length: 10}, (_, i) => {const on = i < n; const last = i === n - 1 && fresh; const r = last ? L(f, 4, 24, 0, 1, io) * 360 : on ? 45 : 0; const cx = x + st * (i + 0.5); return <g key={i} transform={`translate(${cx} ${y})`}>
      <rect x={-17} y={-29} width={34} height={58} rx={6} fill="url(#cu)" stroke="#3c1e0f" strokeWidth={2} /><rect x={-5} y={-52} width={10} height={26} fill="#8b5a36" />
      <g transform={`translate(0 -58) rotate(${r}) scale(${last ? 1.25 : 1})`}><circle r={21} fill="none" stroke={on ? HOT : '#3d5a62'} strokeWidth={8} /><path d="M-20 0 H20 M0 -20 V20" stroke={on ? HOT : '#3d5a62'} strokeWidth={6} /></g>
      {last ? Array.from({length: 6}, (_, j) => {const t = (f * 1.0 + j * 7) % 42; return f > 18 ? <ellipse key={j} cx={Math.sin(j * 9) * 5} cy={32 + t * t * 0.11} rx={4.5} ry={8} fill={RED} opacity={1 - t / 42} /> : null;}) : null}</g>;})}
  </svg>;
};
/** Ovoz to‘lqini */
export const Wave: React.FC<{f: number; y: number; a?: number; c?: string; w?: number; o?: number; sp?: number}> = ({f, y, a = 60, c = RED, w = 6, o = 1, sp = 1}) => <path d={'M' + Array.from({length: 161}, (_, i) => {const x = i * 12; const e = Math.sin((i / 160) * Math.PI); return `${x} ${(y + Math.sin(i * 0.33 - f * 0.22 * sp) * a * e * (0.55 + 0.45 * Math.sin(i * 0.11 + f * 0.07))).toFixed(1)}`;}).join('L')} fill="none" stroke={c} strokeWidth={w} opacity={o} strokeLinecap="round" />;
export const Pic: React.FC<{src: string; x: number; y: number; w: number; h: number; style?: React.CSSProperties; pos?: string; z?: number}> = ({src, x, y, w, h, style, pos = '50% 25%', z = 1}) => <div style={{position: 'absolute', left: x, top: y, width: w, height: h, overflow: 'hidden', borderRadius: 14, boxShadow: '0 30px 70px rgba(0,0,0,.55)', ...style}}><Img src={cut(src)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transform: `scale(${z})`}} /></div>;
export const Vig: React.FC<{k?: number}> = ({k = 0.7}) => <AbsoluteFill style={{background: `radial-gradient(72% 78% at 50% 46%, transparent 45%, rgba(10,4,9,${k}))`}} />;
