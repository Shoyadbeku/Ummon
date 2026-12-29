import React from 'react';
import {AbsoluteFill, Easing, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';
import tl from './data/tl.json';

/* ---------- palette & type ---------- */
export const INK = '#0d0a0c', WINE = '#5b1226', ROSE = '#d12f4b', GOLD = '#e0b768', IVORY = '#f6eee1', DIM = 'rgba(246,238,225,.66)';
export const SERIF = '"Playfair Display", Georgia, serif', SANS = 'Manrope, Arial, sans-serif';
const RANGE: Record<string, string> = {
  latin: 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215',
  'latin-ext': 'U+0100-02BA,U+02BD-02C5,U+1E00-1EFF', cyrillic: 'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116',
};
let done = false;
export const loadFonts = () => {
  if (done || typeof document === 'undefined') return;
  done = true;
  const h = delayRender('fonts'); const all: Promise<unknown>[] = [];
  for (const s of Object.keys(RANGE)) {
    for (const [w, st] of [['700', 'normal'], ['900', 'normal'], ['600', 'italic']])
      all.push(new FontFace('Playfair Display', `url(${staticFile(`f/playfair-display-${s}-${w}-${st}.woff2`)})`, {weight: w, style: st, unicodeRange: RANGE[s]}).load().then((f) => document.fonts.add(f)));
    for (const w of ['500', '700', '800'])
      all.push(new FontFace('Manrope', `url(${staticFile(`f/manrope-${s}-${w}-normal.woff2`)})`, {weight: w, unicodeRange: RANGE[s]}).load().then((f) => document.fonts.add(f)));
  }
  Promise.all(all).then(() => continueRender(h));
};

/* ---------- timing: everything is keyed to the narrator's words ---------- */
type Sent = {i: number; t: number; text: string; w: [string, number][]};
export const SENT = tl.sent as unknown as Sent[];
/** time (s) at which sentence i starts, or at which the first word containing `word` is spoken */
export const w = (i: number, word?: string, off = 0): number => {
  const s = SENT[i];
  if (!word) return s.t + off;
  const hit = s.w.find((x) => x[0].includes(word));
  if (!hit) throw new Error(`no word ${word} in ${i}`);
  return hit[1] + off;
};
export const useT = () => useCurrentFrame() / 30;
export const out = Easing.bezier(0.16, 1, 0.3, 1);
export const inout = Easing.bezier(0.65, 0, 0.35, 1);
export const back = Easing.bezier(0.34, 1.5, 0.64, 1);
const C = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
/** eased 0..1 progress from t0 over d seconds */
export const p = (t: number, t0: number, d = 0.6, e: (n: number) => number = out) => interpolate(t, [t0, t0 + d], [0, 1], {...C, easing: e});
export const lin = (t: number, a: number, b: number, x: number, y: number) => interpolate(t, [a, b], [x, y], C);
/** visibility envelope */
export const env = (t: number, a: number, b: number, fi = 0.35, fo = 0.3) => Math.min(p(t, a, fi), 1 - p(t, b - fo, fo, Easing.in(Easing.quad)));

/** renders children only within [a,b] */
export const At: React.FC<{a: number; b: number; children: (t: number, o: number) => React.ReactNode; fi?: number; fo?: number}> = ({a, b, children, fi, fo}) => {
  const t = useT();
  if (t < a || t > b) return null;
  return <AbsoluteFill>{children(t, env(t, a, b, fi, fo))}</AbsoluteFill>;
};
export const Box: React.FC<{x?: number; y?: number; s?: React.CSSProperties; children?: React.ReactNode}> = ({x = 0, y = 0, s, children}) => (
  <div style={{position: 'absolute', left: x, top: y, ...s}}>{children}</div>
);
/** masked line reveal */
export const Rise: React.FC<{t: number; at: number; d?: number; children: React.ReactNode; s?: React.CSSProperties}> = ({t, at, d = 0.7, children, s}) => (
  <div style={{overflow: 'hidden', padding: '16px 24px 46px 0', margin: '-16px -24px -46px 0', ...s}}>
    <div style={{transform: `translateY(calc(${(1 - p(t, at, d)) * 115}% + ${(1 - p(t, at, d)) * 64}px))`}}>{children}</div>
  </div>
);
export const shadow = '0 3px 26px rgba(0,0,0,.75), 0 1px 3px rgba(0,0,0,.6)';
export const Scrim: React.FC<{o: number; dir?: 'l' | 'r' | 'b' | 'all'; k?: number}> = ({o, dir = 'l', k = 0.85}) => (
  <AbsoluteFill style={{opacity: o, background: dir === 'all' ? `rgba(13,10,12,${k})` : `linear-gradient(${{l: 90, r: 270, b: 0}[dir]}deg, rgba(13,10,12,${k}) 0%, rgba(13,10,12,${k * 0.72}) 30%, transparent 66%)`}} />
);
/** dark velvet stage used behind every graphic scene */
export const Stage: React.FC<{t: number; hue?: string}> = ({t, hue = WINE}) => (
  <AbsoluteFill style={{background: INK}}>
    <AbsoluteFill style={{background: `radial-gradient(ellipse 62% 70% at ${50 + 7 * Math.sin(t * 0.5)}% ${44 + 5 * Math.cos(t * 0.4)}%, ${hue} 0%, transparent 72%)`, opacity: 0.85}} />
    <AbsoluteFill style={{background: 'repeating-linear-gradient(90deg, rgba(255,255,255,.018) 0 2px, transparent 2px 46px)'}} />
  </AbsoluteFill>
);
export const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0');
export {tl};
