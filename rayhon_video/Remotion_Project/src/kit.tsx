import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export const GOLD = '#F4B942';
export const RED = '#E23A2E';
export const PAPER = '#F5EFE3';
export const f = (s: number) => Math.round(s * 30);
export const out = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.76, 0, 0.24, 1);
export const lerp = (fr: number, a: number, b: number, x: number, y: number, e: (n: number) => number = out) =>
  interpolate(fr, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});

/** Time-ranged layer in seconds, frame counter restarts at 0 inside. */
export const T: React.FC<{s: number; e: number; children: React.ReactNode}> = ({s, e, children}) => (
  <Sequence from={f(s)} durationInFrames={Math.max(1, f(e) - f(s))} layout="none">{children}</Sequence>
);

type Enter = 'cut' | 'punch' | 'whipL' | 'whipR' | 'whipU' | 'whipD' | 'flash' | 'iris';
/** Camera wrapper: enter transition + continuous drift. */
export const Cam: React.FC<{enter?: Enter; z?: [number, number]; x?: [number, number]; y?: [number, number]; r?: [number, number]; dur: number; filter?: string; children: React.ReactNode}> = ({
  enter = 'cut', z = [1.04, 1.12], x = [0, 0], y = [0, 0], r = [0, 0], dur, filter = '', children,
}) => {
  const fr = useCurrentFrame();
  const n = f(dur);
  const t = fr / n;
  const k = lerp(fr, 0, 9, 1, 0);
  const mix = (a: [number, number]) => a[0] + (a[1] - a[0]) * t;
  let sc = mix(z), tx = mix(x), ty = mix(y), rot = mix(r), bl = 0, clip: string | undefined;
  if (enter === 'punch') { sc *= 1 + k * 0.45; bl = k * 14; rot += k * 2.5; }
  if (enter === 'whipL') { tx += k * 1080; bl = k * 22; }
  if (enter === 'whipR') { tx -= k * 1080; bl = k * 22; }
  if (enter === 'whipU') { ty += k * 1920; bl = k * 22; }
  if (enter === 'whipD') { ty -= k * 1920; bl = k * 22; }
  if (enter === 'iris') clip = `circle(${lerp(fr, 0, 14, 0, 115, inOut)}% at 50% 45%)`;
  return (
    <AbsoluteFill style={{clipPath: clip, overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `translate(${tx}px,${ty}px) scale(${sc}) rotate(${rot}deg)`, filter: `${filter} ${bl > 0.4 ? `blur(${bl}px)` : ''}`.trim() || undefined}}>{children}</AbsoluteFill>
      {enter === 'flash' && fr < 8 ? <AbsoluteFill style={{background: '#fff', opacity: lerp(fr, 0, 8, 0.95, 0)}} /> : null}
    </AbsoluteFill>
  );
};
export const V: React.FC<{src: string; style?: React.CSSProperties; trim?: number}> = ({src, style, trim = 0}) => (
  <OffthreadVideo muted src={staticFile(`c/${src}.mp4`)} trimBefore={trim} style={{width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);
export const P: React.FC<{src: string; style?: React.CSSProperties}> = ({src, style}) => (
  <Img src={staticFile(`p/${src}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', ...style}} />
);
/** Full-frame footage shot. Stays 6 frames under the next one so there is never a black gap. */
export const Shot: React.FC<{s: number; e: number; src: string; trim?: number; children?: React.ReactNode} & Partial<Omit<React.ComponentProps<typeof Cam>, 'dur' | 'children'>>> = ({s, e, src, trim, children, ...c}) => (
  <T s={s} e={e + 0.2}><Cam dur={e - s} {...c}><V src={src} trim={trim} /></Cam>{children}</T>
);

/** Kinetic headline: letters rise from a mask with stagger, leave upwards. t = local seconds. */
export const Big: React.FC<{text: string; s: number; e: number; y: number; size: number; color?: string; stroke?: boolean; x?: number; align?: 'left' | 'center'; font?: string; step?: number}> = ({
  text, s, e, y, size, color = PAPER, x = 70, align = 'left', font = 'Anton', step = 1, stroke,
}) => (
  <T s={s} e={e}><BigIn {...{text, y, size, color, x, align, font, step, stroke}} n={f(e) - f(s)} /></T>
);
const BigIn: React.FC<any> = ({text, y, size, color, x, align, font, step, stroke, n}) => {
  const fr = useCurrentFrame();
  const {fps} = useVideoConfig();
  let i = 0;
  return (
    <div style={{position: 'absolute', left: x, right: x, top: y, fontFamily: font, fontSize: size, lineHeight: 1.16, color, textAlign: align, whiteSpace: 'nowrap', letterSpacing: font === 'Anton' ? 1 : 0, filter: 'drop-shadow(0 6px 26px rgba(0,0,0,.65))', transform: `scale(${1 + fr * 0.0007})`, transformOrigin: align === 'left' ? '0 50%' : '50% 50%'}}>
      {text.split('').map((c: string, j: number) => {
        const d = i++ * step;
        const p = spring({frame: fr - d, fps, config: {damping: 15, stiffness: 190, mass: 0.6}});
        const q = lerp(fr, n - 7 + j * 0.12, n, 0, 1, Easing.in(Easing.cubic));
        return (
          <span key={j} style={{display: 'inline-block', overflow: 'hidden', verticalAlign: 'top', padding: '0.02em 0 0.05em'}}>
            <span style={{display: 'inline-block', whiteSpace: 'pre', transform: `translateY(${(1 - p) * 115 - q * 115}%) rotate(${(1 - p) * 9}deg)`, WebkitTextStroke: stroke ? `3px ${color}` : undefined, color: stroke ? 'transparent' : color}}>{c}</span>
          </span>
        );
      })}
    </div>
  );
};

/** Name plate: gold rule draws, name rises, role slides under it. */
export const Plate: React.FC<{s: number; e: number; role: string; a: string; b: string; y?: number}> = ({s, e, role, a, b, y = 1130}) => (
  <T s={s} e={e}><PlateIn role={role} y={y} n={f(e) - f(s)} />
    <Sequence from={3} layout="none"><BigIn text={a} y={y} size={150} color={PAPER} x={70} align="left" font="Anton" step={0.8} n={f(e) - f(s) - 3} /></Sequence>
    <Sequence from={9} layout="none"><BigIn text={b} y={y + 165} size={150} color={GOLD} x={70} align="left" font="Anton" step={0.8} n={f(e) - f(s) - 9} /></Sequence>
  </T>
);
const PlateIn: React.FC<{role: string; y: number; n: number}> = ({role, y, n}) => {
  const fr = useCurrentFrame();
  const w = lerp(fr, 0, 14, 0, 1) * lerp(fr, n - 8, n, 1, 0, Easing.in(Easing.cubic));
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: y - 420, bottom: 0, background: 'linear-gradient(180deg,transparent,rgba(5,6,10,.86) 62%)', opacity: w}} />
      <div style={{position: 'absolute', left: 70, top: y - 74, fontFamily: 'Playfair', fontSize: 64, color: PAPER, opacity: w, transform: `translateX(${(1 - w) * -60}px)`, textShadow: '0 3px 18px #000'}}>{role}</div>
      <div style={{position: 'absolute', left: 36, top: y - 60, width: 9, height: 400 * w, background: RED}} />
    </>
  );
};

/** Odometer year. */
export const Year: React.FC<{to: number; from?: number; s: number; e: number; y: number; size?: number; color?: string; roll?: number}> = ({to, from = 1900, s, e, y, size = 430, color = PAPER, roll = 22}) => (
  <T s={s} e={e}><YearIn {...{to, from, y, size, color, roll}} n={f(e) - f(s)} /></T>
);
const YearIn: React.FC<{to: number; from: number; y: number; size: number; color: string; roll: number; n: number}> = ({to, y, size, color, roll, n}) => {
  const fr = useCurrentFrame();
  const o = lerp(fr, n - 7, n, 1, 0, Easing.in(Easing.cubic));
  const h = size * 1.2;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', opacity: o, transform: `scale(${lerp(fr, 0, 12, 1.35, 1) + fr * 0.001})`, filter: 'drop-shadow(0 10px 40px rgba(0,0,0,.7))'}}>
      {String(to).split('').map((d, i) => {
        const spins = 10 * (i + 1);
        const v = lerp(fr, i * 1.5, roll + i * 4, 0, spins + Number(d));
        const vel = Math.abs(v - lerp(fr - 1, i * 1.5, roll + i * 4, 0, spins + Number(d)));
        const base = Math.floor(v);
        return (
          <div key={i} style={{height: h, width: size * 0.5, overflow: 'hidden', position: 'relative', fontFamily: 'Anton', fontSize: size, lineHeight: `${h}px`, color, textAlign: 'center', filter: vel > 0.25 ? `blur(${Math.min(9, vel * 6)}px)` : undefined}}>
            {[0, 1].map((k) => <div key={k} style={{position: 'absolute', left: 0, right: 0, top: (k - (v - base)) * h}}>{(base + k) % 10}</div>)}
          </div>
        );
      })}
    </div>
  );
};

/** Black film frame with moving perforations; holds the 4:5 panel of low-resolution archive film. */
export const Strip: React.FC<{children: React.ReactNode; speed?: number}> = ({children, speed = 9}) => {
  const fr = useCurrentFrame();
  const holes = (top: number) => Array.from({length: 12}, (_, i) => (
    <div key={i} style={{position: 'absolute', top, left: ((i * 104 - fr * speed) % 1248 + 1248) % 1248 - 104, width: 62, height: 84, borderRadius: 14, background: '#d8c9a8', opacity: 0.85}} />
  ));
  const j = random(`j${Math.floor(fr / 2)}`) * 5;
  return (
    <AbsoluteFill style={{background: '#0b0906'}}>
      {holes(170)}{holes(1666)}
      <div style={{position: 'absolute', left: 0, top: 285 + j, width: 1080, height: 1350, overflow: 'hidden', filter: 'sepia(.28) contrast(1.08)'}}>{children}</div>
    </AbsoluteFill>
  );
};
export const shake = (fr: number, amp: number, seed = 's') => ({x: (random(seed + fr) - 0.5) * amp, y: (random(seed + 'y' + fr) - 0.5) * amp});

export const Finish: React.FC<{leaks: number[]}> = ({leaks}) => {
  const fr = useCurrentFrame();
  return (
    <>
      {leaks.map((t) => {
        const k = fr - f(t);
        if (k < -5 || k > 12) return null;
        const o = interpolate(k, [-5, 0, 12], [0, 0.85, 0]);
        return <AbsoluteFill key={t} style={{mixBlendMode: 'screen', opacity: o, background: `radial-gradient(900px 1300px at ${interpolate(k, [-5, 12], [-10, 110])}% 35%, #ffb347, #e2461e 40%, transparent 72%)`}} />;
      })}
      <AbsoluteFill style={{background: 'radial-gradient(1000px 1500px at 50% 47%, transparent 45%, rgba(0,0,0,.5) 100%)'}} />
      <AbsoluteFill style={{backgroundImage: `url(${staticFile('p/grain.png')})`, backgroundPosition: `${random('gx' + fr) * 540}px ${random('gy' + fr) * 540}px`, opacity: 0.13, mixBlendMode: 'overlay'}} />
    </>
  );
};
