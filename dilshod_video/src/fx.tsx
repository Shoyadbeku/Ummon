import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';
export const FPS = 30;
export const f = (s: number) => Math.round(s * FPS);
export const C = {gold: '#FFC23A', red: '#E8352B', cyan: '#28B7E0', ink: '#0B0B10', paper: '#FFF6E3'};
export const EX = Easing.bezier(0.16, 1, 0.3, 1);
export const EIO = Easing.bezier(0.76, 0, 0.24, 1);
export const lerp = (x: number, a: number, b: number, c: number, d: number, e: (n: number) => number = EX) =>
  interpolate(x, [a, b], [c, d], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
export const sp = (fr: number, at: number, damping = 12, stiffness = 170, mass = 0.7) =>
  spring({frame: fr - at, fps: FPS, config: {damping, stiffness, mass}});
export const shake = (fr: number, at: number, amp = 18, len = 12) => {
  const k = fr - at; if (k < 0 || k > len) return {x: 0, y: 0};
  const a = amp * (1 - k / len) ** 2; return {x: (random(`x${fr}`) - 0.5) * 2 * a, y: (random(`y${fr}`) - 0.5) * 2 * a};
};

type T = 'zoom' | 'left' | 'up' | 'flash' | 'iris' | 'cut';
/** Sahna: absolyut soniyalarda [a,b], kirish/chiqish o'tishlari bilan */
export const Scene: React.FC<{a: number; b: number; tin?: T; tout?: T; children: React.ReactNode; name?: string}> = ({a, b, tin = 'cut', tout = 'cut', children, name}) => (
  <Sequence from={f(a)} durationInFrames={f(b) - f(a)} name={name}><Inner d={f(b) - f(a)} tin={tin} tout={tout}>{children}</Inner></Sequence>
);
const Inner: React.FC<{d: number; tin: T; tout: T; children: React.ReactNode}> = ({d, tin, tout, children}) => {
  const fr = useCurrentFrame(); const st: React.CSSProperties = {overflow: 'hidden'};
  const i = lerp(fr, 0, 9, 1, 0), o = lerp(fr, d - 5, d, 0, 1, Easing.in(Easing.quad));
  let s = 1, x = 0, y = 0, bl = 0, wh = 0;
  if (tin === 'zoom') {s += i * 0.45; bl += i * 16;} if (tin === 'left') {x += i * 420; bl += i * 14; s += i * 0.1;} if (tin === 'up') {y += i * 640; bl += i * 14;}
  if (tin === 'flash') {wh = Math.max(wh, i * 0.9); s += i * 0.12;}
  if (tout === 'zoom') {s += o * 0.6; bl += o * 14;} if (tout === 'left') {x -= o * 360; bl += o * 14; s += o * 0.1;} if (tout === 'up') {y -= o * 480; bl += o * 14;}
  if (tin === 'iris' && fr < 14) st.clipPath = `circle(${lerp(fr, 0, 13, 4, 120)}% at 50% 48%)`;
  return <AbsoluteFill style={st}><AbsoluteFill style={{transform: `translate(${x}px,${y}px) scale(${s})`, filter: bl > 0.3 ? `blur(${bl}px)` : undefined}}>{children}</AbsoluteFill>
    {wh > 0.01 && <AbsoluteFill style={{background: '#fff3d6', opacity: wh}} />}</AbsoluteFill>;
};

/** Footage: doimiy kamera harakati bilan */
export const Vid: React.FC<{id: number; from?: number; z?: [number, number]; px?: number; py?: number; dim?: number; len?: number; blur?: number}> = ({id, from = 0, z = [1.04, 1.18], px = 0, py = 0, dim = 0, len = 90, blur = 0}) => {
  const fr = useCurrentFrame(); const k = Math.min(1, fr / len);
  return <AbsoluteFill><AbsoluteFill style={{transform: `scale(${z[0] + (z[1] - z[0]) * k}) translate(${px * k}px,${py * k}px)`, filter: blur ? `blur(${blur}px)` : undefined}}>
    <OffthreadVideo muted src={staticFile(`v/${id}.mp4`)} startFrom={from} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></AbsoluteFill>
    {dim > 0 && <AbsoluteFill style={{background: C.ink, opacity: dim}} />}</AbsoluteFill>;
};
/** Rasmiy surat: 9:16 kadrda pan/zoom. cx,cy – diqqat nuqtasi (0..1), h – rasm balandligi px */
export const Photo: React.FC<{src: string; ar?: number; h: [number, number]; cx: [number, number]; cy?: number; len: number; oy?: number; blur?: number; style?: React.CSSProperties; box?: [number, number]}> = ({src, ar = 1.5, h, cx, cy = 0.5, len, oy = 0, blur, style, box = [1080, 1920]}) => {
  const fr = useCurrentFrame(); const k = lerp(fr, 0, len, 0, 1, Easing.out(Easing.quad));
  const H = h[0] + (h[1] - h[0]) * k, W = H * ar, c = cx[0] + (cx[1] - cx[0]) * k;
  return <Img src={staticFile(`img/${src}`)} style={{position: 'absolute', height: H, width: W, maxWidth: 'none', left: box[0] / 2 - W * c, top: box[1] / 2 - H * cy + oy, filter: blur ? `blur(${blur}px)` : undefined, ...style}} />;
};
let cv: CanvasRenderingContext2D | null = null;
/** Matn kengligi maxW dan oshmasligi uchun o'lchamni moslaydi */
export const fitSize = (t: string, size: number, maxW: number) => {
  cv = cv ?? document.createElement('canvas').getContext('2d')!; cv.font = '700 100px Oswald';
  return Math.min(size, (maxW / cv.measureText(t).width) * 100);
};
/** Kinetik matn: har harf prujina bilan */
export const Kin: React.FC<{t: string; at: number; size: number; color?: string; stagger?: number; style?: React.CSSProperties; weight?: number; mode?: 'slam' | 'rise'; out?: number; maxW?: number}> = ({t, at, size: want, maxW = 950, color = '#fff', stagger = 0.9, style, weight = 700, mode = 'rise', out}) => {
  const fr = useCurrentFrame(); if (fr < at) return null;
  const size = fitSize(t, want, maxW);
  const o = out === undefined ? 0 : lerp(fr, out, out + 6, 0, 1);
  if (mode === 'slam') {const p = sp(fr, at, 13, 230, 0.6), s = 2.6 - 1.6 * p;
    return <div style={{fontFamily: 'Oswald', fontWeight: weight, fontSize: size, lineHeight: 1.05, color, textAlign: 'center', transform: `scale(${s * (1 + (fr - at) * 0.0007)})`, opacity: Math.min(1, (fr - at + 1) / 3) * (1 - o), filter: s > 1.06 ? `blur(${(s - 1) * 8}px)` : undefined, textShadow: '0 10px 50px rgba(0,0,0,.65), 0 3px 8px rgba(0,0,0,.5)', ...style}}>{t}</div>;}
  return <div style={{fontFamily: 'Oswald', fontWeight: weight, fontSize: size, lineHeight: 1.05, color, textAlign: 'center', whiteSpace: 'pre', opacity: 1 - o, transform: `translateY(${-o * 60}px)`, textShadow: '0 10px 50px rgba(0,0,0,.65), 0 3px 8px rgba(0,0,0,.5)', ...style}}>
    {[...t].map((ch, i) => {const p = sp(fr, at + i * stagger, 14, 200, 0.6);
      return <span key={i} style={{display: 'inline-block', transform: `translateY(${(1 - p) * size * 0.8}px) rotate(${(1 - p) * 10}deg)`, opacity: Math.min(1, p * 1.4), filter: p < 0.85 ? `blur(${(1 - p) * 9}px)` : undefined}}>{ch}</span>;})}</div>;
};
export const At: React.FC<{y: number; x?: number; rot?: number; children: React.ReactNode; w?: number}> = ({y, x = 0, rot = 0, children, w = 1080}) =>
  <div style={{position: 'absolute', top: y, left: x, width: w, transform: `rotate(${rot}deg)`}}>{children}</div>;
export const Tag: React.FC<{t: string; at: number; bg?: string; color?: string; size?: number}> = ({t, at, bg = C.gold, color = C.ink, size = 38}) => {
  const fr = useCurrentFrame(); const p = lerp(fr, at, at + 10, 0, 1);
  return <div style={{display: 'inline-block', clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`, background: bg, color, padding: '10px 24px 12px', fontFamily: 'Inter', fontWeight: 600, fontSize: size}}>{t}</div>;
};
export const Shade: React.FC<{top?: number; bottom?: number}> = ({top = 0.5, bottom = 0.75}) =>
  <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(8,8,14,${top}) 0%, rgba(8,8,14,0) 32%, rgba(8,8,14,0) 52%, rgba(8,8,14,${bottom}) 100%)`}} />;
export const Rays: React.FC<{color?: string; op?: number; y?: string; speed?: number}> = ({color = 'rgba(255,194,58,.55)', op = 1, y = '45%', speed = 0.5}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{opacity: op, background: `repeating-conic-gradient(from ${fr * speed}deg at 50% ${y}, ${color} 0deg 7deg, transparent 9deg 18deg)`, maskImage: `radial-gradient(circle at 50% ${y}, #000 5%, transparent 72%)`, WebkitMaskImage: `radial-gradient(circle at 50% ${y}, #000 5%, transparent 72%)`}} />;
};
/** Film donasi, yorug'lik oqishi va vinyetka */
export const Look: React.FC = () => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{pointerEvents: 'none'}}>
    <AbsoluteFill style={{background: `radial-gradient(circle at ${20 + 60 * Math.sin(fr / 70)}% ${8 + 6 * Math.cos(fr / 40)}%, rgba(255,150,50,.20), transparent 42%)`, mixBlendMode: 'screen'}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 48%, transparent 55%, rgba(0,0,0,.5) 105%)'}} />
    <Img src={staticFile(`img/grain${Math.floor(fr / 2) % 4}.jpg`)} style={{width: '100%', height: '100%', opacity: 0.1, mixBlendMode: 'overlay', transform: fr % 4 < 2 ? 'scaleX(-1)' : undefined}} />
  </AbsoluteFill>;
};
