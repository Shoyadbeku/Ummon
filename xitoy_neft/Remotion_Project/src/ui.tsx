import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame} from 'remotion';
import {BODY, C, FPS, HEAD} from './theme';

export const ease = Easing.bezier(0.16, 1, 0.3, 1);
export const ramp = (f: number, a: number, b: number, x = 0, y = 1) =>
  interpolate(f, [a, b], [x, y], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
export const pop = (f: number, d = 0) => spring({frame: f - d, fps: FPS, config: {damping: 18, stiffness: 120}});

export const Rise: React.FC<{d?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({d = 0, children, style}) => {
  const p = ramp(useCurrentFrame(), d, d + 16);
  return <div style={{opacity: p, transform: `translateY(${(1 - p) * 34}px)`, ...style}}>{children}</div>;
};

/** Grafik sahnalar foni: chuqur qora, neft tusidagi yorug'lik */
export const Stage: React.FC<{children: React.ReactNode; title?: string; src?: string}> = ({children, title, src}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: C.bg, color: C.ink, fontFamily: BODY}}>
      <AbsoluteFill style={{background: `radial-gradient(1100px 700px at ${70 + f * 0.02}% 18%, rgba(224,160,43,.13), transparent 70%)`}} />
      {title ? (
        <Rise style={{position: 'absolute', left: 120, top: 84, right: 120, fontFamily: HEAD, fontWeight: 500, fontSize: 58, lineHeight: 1.15}}>{title}</Rise>
      ) : null}
      {children}
      {src ? <SourceLabel text={src} /> : null}
    </AbsoluteFill>
  );
};

/** SOURCE ATTRIBUTION: har bir kadr manbasi, faqat shu kadr ekranda turganda */
export const SourceLabel: React.FC<{text: string; date?: string}> = ({text, date}) => {
  const p = ramp(useCurrentFrame(), 0, 8);
  return (
    <div style={{position: 'absolute', right: 48, bottom: 40, opacity: p, display: 'flex', alignItems: 'center', gap: 12, background: 'rgba(8,10,12,.78)', padding: '9px 16px', fontFamily: BODY, fontWeight: 600, fontSize: 23, color: C.ink}}>
      <span style={{width: 9, height: 9, borderRadius: 9, background: C.oil}} />
      <span>{text}</span>
      {date ? <span style={{color: C.oil}}>{date}</span> : null}
    </div>
  );
};

export const LowerThird: React.FC<{name: string; role: string}> = ({name, role}) => {
  const f = useCurrentFrame();
  const p = ramp(f, 6, 24);
  return (
    <div style={{position: 'absolute', left: 90, bottom: 110, clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`}}>
      <div style={{background: C.oil, color: '#14100a', fontFamily: HEAD, fontWeight: 700, fontSize: 58, padding: '4px 26px 8px', display: 'inline-block'}}>{name}</div>
      <br />
      <div style={{background: 'rgba(8,10,12,.86)', color: C.ink, fontFamily: BODY, fontWeight: 600, fontSize: 28, padding: '10px 26px', display: 'inline-block'}}>{role}</div>
    </div>
  );
};

export const fmt = (v: number, d = 0) => v.toFixed(d).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
