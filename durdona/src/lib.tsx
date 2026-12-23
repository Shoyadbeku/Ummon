import React, {useMemo} from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, random} from 'remotion';
import '@fontsource/anton/400.css';
import '@fontsource/montserrat/600.css';
import '@fontsource/montserrat/800.css';

export const FPS = 30;
export const C = {ink: '#0B0A0D', ivory: '#F8F1E4', gold: '#FFC24A', red: '#FF3040', dim: 'rgba(248,241,228,.62)'};
export const DISPLAY = 'Anton, sans-serif';
export const BODY = 'Montserrat, sans-serif';
export const f = (s: number) => Math.round(s * FPS);
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const out = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.76, 0, 0.24, 1);
/** 0..1 progress between two times in seconds, relative to the sequence */
export const useP = (a: number, b: number, e: (n: number) => number = out) =>
  interpolate(useCurrentFrame(), [a * FPS, b * FPS], [0, 1], {...clamp, easing: e});
export const useSpring = (at: number, damping = 14, stiffness = 170, mass = 0.7) =>
  spring({frame: useCurrentFrame() - f(at), fps: FPS, config: {damping, stiffness, mass}});

export const Seg: React.FC<{a: number; b: number; tail?: number; children: React.ReactNode; name?: string}> = ({a, b, tail = 0, children, name}) => (
  <Sequence from={f(a)} durationInFrames={f(b) - f(a) + tail} name={name}>{children}</Sequence>
);

type Enter = 'cut' | 'left' | 'right' | 'up' | 'zoom' | 'flash';
/** Entrance with directional motion blur. The previous shot stays underneath for `tail` frames, so there is no gap. */
export const Enter: React.FC<{type?: Enter; children: React.ReactNode}> = ({type = 'cut', children}) => {
  const fr = useCurrentFrame();
  const p = interpolate(fr, [0, 9], [0, 1], {...clamp, easing: out});
  const id = `mb-${type}`;
  if (type === 'cut' || fr > 10) return <AbsoluteFill>{children}</AbsoluteFill>;
  if (type === 'flash')
    return (<AbsoluteFill>{children}<AbsoluteFill style={{background: '#fff', opacity: interpolate(fr, [0, 7], [0.85, 0], clamp)}} /></AbsoluteFill>);
  const v = (1 - p) * 70;
  const t = type === 'left' ? `translateX(${(1 - p) * 100}%)` : type === 'right' ? `translateX(${-(1 - p) * 100}%)`
    : type === 'up' ? `translateY(${(1 - p) * 100}%)` : `scale(${1 + (1 - p) * 0.9})`;
  const dev = type === 'zoom' ? `${v / 4} ${v / 4}` : type === 'up' ? `0 ${v}` : `${v} 0`;
  return (
    <AbsoluteFill style={{transform: t, filter: v > 1 ? `url(#${id})` : undefined, opacity: type === 'zoom' ? Math.min(1, p * 2) : 1}}>
      <svg width="0" height="0" style={{position: 'absolute'}}><filter id={id} x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={dev} /></filter></svg>
      {children}
    </AbsoluteFill>
  );
};

/** Moving camera over a clip or a still. */
export const Cam: React.FC<{src: string; dur: number; z?: [number, number]; x?: [number, number]; y?: [number, number]; r?: [number, number];
  punch?: number; shake?: number; origin?: string; filter?: string; from?: number; rate?: number; pos?: string}> = ({src, dur, z = [1.04, 1.12], x = [0, 0], y = [0, 0], r = [0, 0], punch = 0, shake = 0, origin = '50% 40%', filter, from = 0, rate = 1, pos = '50% 50%'}) => {
  const fr = useCurrentFrame();
  const p = interpolate(fr, [0, dur * FPS], [0, 1], {extrapolateLeft: 'clamp'});
  const pu = punch * Math.exp(-fr / 3.2);
  const sh = shake * Math.exp(-fr / 7);
  const sx = sh * Math.sin(fr * 2.7), sy = sh * Math.cos(fr * 3.3);
  const L = (a: [number, number]) => a[0] + (a[1] - a[0]) * p;
  const st: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transformOrigin: origin, filter,
    transform: `translate(${L(x) + sx}px,${L(y) + sy}px) scale(${L(z) + pu}) rotate(${L(r) + sh * 0.02}deg)`};
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: C.ink}}>
      {src.endsWith('.mp4') ? <OffthreadVideo muted src={staticFile(src)} trimBefore={f(from)} playbackRate={rate} style={st} /> : <Img src={staticFile(src)} style={st} />}
    </AbsoluteFill>
  );
};

/** Letter-by-letter masked rise. */
export const Rise: React.FC<{t: string; at?: number; size: number; color?: string; font?: string; step?: number; style?: React.CSSProperties; ls?: number}> = ({t, at = 0, size, color = C.ivory, font = DISPLAY, step = 0.022, style, ls = 0}) => {
  const fr = useCurrentFrame();
  return (
    <div style={{display: 'flex', whiteSpace: 'pre', fontFamily: font, fontSize: size, lineHeight: 1.16, color, letterSpacing: ls, overflow: 'hidden', textTransform: 'uppercase', ...style}}>
      {[...t].map((c, i) => {
        const p = spring({frame: fr - (at + i * step) * FPS, fps: FPS, config: {damping: 16, stiffness: 190, mass: 0.6}});
        return <span key={i} style={{display: 'inline-block', transform: `translateY(${(1 - p) * 110}%) rotate(${(1 - p) * 9}deg)`}}>{c}</span>;
      })}
    </div>
  );
};

/** Whole-word slam from the camera. */
export const Slam: React.FC<{t: string; at?: number; size: number; color?: string; style?: React.CSSProperties; from?: number}> = ({t, at = 0, size, color = C.ivory, style, from = 3.2}) => {
  const fr = useCurrentFrame() - at * FPS;
  const p = interpolate(fr, [0, 6], [0, 1], {...clamp, easing: Easing.in(Easing.quad)});
  const j = fr > 6 ? 9 * Math.exp(-(fr - 6) / 3.5) : 0;
  if (fr < 0) return null;
  return (
    <div style={{fontFamily: DISPLAY, fontSize: size, lineHeight: 1.12, color, textTransform: 'uppercase', whiteSpace: 'pre', opacity: Math.min(1, p * 1.6),
      filter: p < 1 ? `blur(${(1 - p) * 16}px)` : undefined, transform: `translate(${j * Math.sin(fr * 3)}px,${j * Math.cos(fr * 4)}px) scale(${from + (1 - from) * p + Math.max(0, fr - 6) * 0.0011})`, ...style}}>{t}</div>
  );
};

export const Center: React.FC<{children: React.ReactNode; top?: number; style?: React.CSSProperties}> = ({children, top, style}) => (
  <div style={{position: 'absolute', left: 60, right: 60, top: top ?? 0, bottom: top === undefined ? 0 : undefined, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center', ...style}}>{children}</div>
);
export const Shade: React.FC<{o?: number; dir?: string}> = ({o = 0.75, dir = 'to top'}) => (
  <AbsoluteFill style={{background: `linear-gradient(${dir}, rgba(8,7,10,${o}) 0%, rgba(8,7,10,${o * 0.55}) 28%, transparent 58%)`}} />
);
export const Leak: React.FC<{color?: string; o?: number; seed?: number}> = ({color = '#ff7a2a', o = 0.45, seed = 1}) => {
  const fr = useCurrentFrame();
  const x = 50 + 60 * Math.sin(fr / 34 + seed * 2.1), y = 20 + 30 * Math.cos(fr / 27 + seed);
  return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: o, background: `radial-gradient(60% 45% at ${x}% ${y}%, ${color}, transparent 70%)`}} />;
};
export const Finish: React.FC = () => {
  const fr = useCurrentFrame();
  const g = Math.floor(fr / 2);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{background: 'radial-gradient(75% 65% at 50% 46%, transparent 55%, rgba(5,4,8,.5) 100%)'}} />
      <AbsoluteFill style={{opacity: 0.2, backgroundImage: `url(${staticFile('i/grain.png')})`, backgroundPosition: `${Math.floor(random(g) * 640)}px ${Math.floor(random(g + 9) * 640)}px`}} />
    </AbsoluteFill>
  );
};
/** Drifting dust for depth */
export const Dust: React.FC<{n?: number; color?: string}> = ({n = 26, color = C.gold}) => {
  const fr = useCurrentFrame();
  const d = useMemo(() => Array.from({length: n}, (_, i) => ({x: random('x' + i) * 1080, y: random('y' + i) * 1920, s: 3 + random('s' + i) ** 3 * 22, v: 0.6 + random('v' + i) * 2})), [n]);
  return <AbsoluteFill>{d.map((p, i) => <div key={i} style={{position: 'absolute', left: p.x + Math.sin(fr / 30 + i) * 20, top: ((p.y - fr * p.v) % 1920 + 1920) % 1920, width: p.s, height: p.s, borderRadius: '50%', background: color, opacity: 0.35, filter: `blur(${p.s / 5}px)`}} />)}</AbsoluteFill>;
};
