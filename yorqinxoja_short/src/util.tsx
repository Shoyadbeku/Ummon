import React from 'react';
import {interpolate, spring, useCurrentFrame, Easing, random, staticFile} from 'remotion';
export const FPS = 30;
export const GOLD = '#F7B733', RED = '#E5322D', CREAM = '#FFF4DC', INK = '#0B0B0E';
export const useT = () => useCurrentFrame() / FPS;
export const ip = (t: number, a: number[], b: number[], e?: (x: number) => number) =>
  interpolate(t, a, b, {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e});
export const out = Easing.out(Easing.cubic), inn = Easing.in(Easing.cubic), io = Easing.inOut(Easing.cubic);
export const spr = (t: number, at: number, damping = 13, stiffness = 190) =>
  t < at ? 0 : spring({frame: (t - at) * FPS, fps: FPS, config: {damping, stiffness, mass: 0.7}});
/** [a,b] oralig'ida ko'rsatadi */
export const At: React.FC<{a: number; b: number; children: React.ReactNode}> = ({a, b, children}) => {
  const f = useCurrentFrame();
  return f >= Math.round(a * FPS) && f < Math.round(b * FPS) ? <>{children}</> : null;
};
/** Harfma-harf kinetik matn */
export const Kin: React.FC<{text: string; at: number; end: number; y: number; size: number; color?: string; font?: string; step?: number; x?: number; rot?: number; stroke?: boolean; mode?: 'up' | 'slam'; out?: 'wind' | 'fade' | 'cut'}> = (p) => {
  const t = useT();
  const {text, at, end, y, size, color = CREAM, font = 'Anton', step = 0.018, x = 0, rot = 0, mode = 'up', out: o = 'fade'} = p;
  if (t < at || t >= end) return null;
  const s = mode === 'slam' ? spr(t, at, 15, 260) : 1;
  const ex = ip(t, [end - 0.16, end], [0, 1], inn);
  return (
    <div style={{position: 'absolute', left: x, right: 0, top: y, textAlign: 'center', fontFamily: font, fontSize: size, lineHeight: 1.04, color, whiteSpace: 'nowrap',
      transform: `rotate(${rot}deg) scale(${mode === 'slam' ? 2.1 - 1.1 * s : 1 + 0.03 * (t - at)})`, opacity: (mode === 'slam' ? Math.min(1, (t - at) * 12) : 1) * (o === 'fade' ? 1 - ex : 1),
      textShadow: p.stroke ? undefined : '0 8px 34px rgba(0,0,0,.75), 0 2px 5px rgba(0,0,0,.6)', WebkitTextStroke: p.stroke ? `3px ${color}` : undefined}}>
      {[...text].map((c, i) => {
        const k = mode === 'slam' ? 1 : spr(t, at + i * step, 14, 210);
        const w = o === 'wind' ? ip(t, [end - 0.42 + i * 0.012, end - 0.02 + i * 0.004], [0, 1], inn) : 0;
        return (
          <span key={i} style={{display: 'inline-block', whiteSpace: 'pre', color: p.stroke ? 'transparent' : undefined, opacity: Math.min(1, k * 1.4) * (1 - w),
            transform: `translate(${w * (700 + random(i) * 500)}px, ${(1 - k) * size * 0.75 - w * 300 * (random('y' + i) - 0.3)}px) rotate(${w * 200 * (random('r' + i) - 0.4)}deg)`}}>{c}</span>
        );
      })}
    </div>
  );
};
/** Shamolda uchayotgan barg / qog'ozlar */
export const Debris: React.FC<{a: number; b: number; n: number; power?: number; paper?: boolean}> = ({a, b, n, power = 1, paper}) => {
  const t = useT();
  if (t < a || t > b) return null;
  return (
    <svg width={1080} height={1920} style={{position: 'absolute', opacity: ip(t, [a, a + 0.25, b - 0.2, b], [0, 1, 1, 0])}}>
      {Array.from({length: n}).map((_, i) => {
        const r = (k: string) => random(`${k}${i}${n}`), z = 0.4 + r('z') * 1.8, sp = (650 + r('s') * 900) * z * power;
        const x = ((r('x') * 1700 + (t - a) * sp) % 1700) - 300, y = r('y') * 1950 + Math.sin(t * 5 * power + i) * 70 * z + (t - a) * 60;
        const s = (paper ? 46 : 20) * z, rx = Math.abs(Math.cos(t * (5 + r('f') * 9) + i));
        return paper ? (
          <rect key={i} x={-s / 2} y={-s * 0.65} width={s} height={s * 1.3} fill={i % 3 ? '#efe6cf' : '#d9cba6'} opacity={0.92} transform={`translate(${x} ${y}) rotate(${t * 260 * (r('q') - 0.3) + i * 50}) scale(${0.25 + rx} 1)`} />
        ) : (
          <path key={i} d="M0 -1 C.7 -.5 .6 .5 0 1 C-.6 .5 -.7 -.5 0 -1Z" fill={['#8a6a2c', '#5d5a26', '#a3772f', '#3e3b20'][i % 4]} opacity={0.9} transform={`translate(${x} ${y}) rotate(${t * 330 * (r('q') - 0.3) + i * 50}) scale(${s * (0.3 + rx)} ${s})`} />
        );
      })}
    </svg>
  );
};
export const Img: React.FC<{src: string; style?: React.CSSProperties}> = ({src, style}) => (
  <div style={{position: 'absolute', inset: 0, backgroundImage: `url(${staticFile(src)})`, backgroundSize: 'cover', ...style}} />
);
