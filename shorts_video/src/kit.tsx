import React from 'react';
import {AbsoluteFill, Easing, OffthreadVideo, Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export const C = {amber: '#FFC233', red: '#FF2F4E', ink: '#0B0A10', white: '#FFFFFF', blue: '#38C6FF', green: '#2EE58A'};
export const DISPLAY = 'Anton', BODY = 'Manrope';
export const out = Easing.bezier(0.16, 1, 0.3, 1);
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Sahna ichidagi soniya */
export const useT = () => useCurrentFrame() / useVideoConfig().fps;
/** a..b soniyalar orasida 0→1 */
export const ramp = (t: number, a: number, b: number, e = out) => interpolate(t, [a, b], [0, 1], {...cl, easing: e});
/** at soniyada boshlanadigan prujina */
export const usePop = (at: number, damping = 12, stiffness = 170) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  return spring({frame: f - at * fps, fps, config: {damping, stiffness, mass: 0.7}});
};

type ClipP = {id: string; from?: number; zoom?: [number, number]; pan?: [number, number]; origin?: string; filter?: string; shake?: number; hit?: number; style?: React.CSSProperties};
/** Video lavha: sekin kamera harakati + ixtiyoriy zarba (hit soniyasida zoom-punch) */
export const Clip: React.FC<ClipP> = ({id, zoom = [1.04, 1.16], pan = [0, 0], origin = '50% 40%', filter, shake = 0, hit, style}) => {
  const f = useCurrentFrame(); const {durationInFrames, fps} = useVideoConfig();
  const p = Math.min(1, f / Math.min(durationInFrames, 150));
  const h = hit === undefined ? 0 : f >= hit * fps ? Math.exp(-(f - hit * fps) / 5) : 0;
  const s = zoom[0] + (zoom[1] - zoom[0]) * p + h * 0.14;
  const a = shake + h * 26;
  return (
    <AbsoluteFill style={{overflow: 'hidden', ...style}}>
      <OffthreadVideo muted src={staticFile(`clips/${id}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover', transformOrigin: origin, filter,
        transform: `translate(${pan[0] + (pan[1] - pan[0]) * p + (random('x' + f) - 0.5) * a}px, ${(random('y' + f) - 0.5) * a}px) scale(${s})`}} />
    </AbsoluteFill>
  );
};

export const Shade: React.FC<{from?: string; to?: string; dir?: string}> = ({from = 'rgba(6,5,12,0)', to = 'rgba(6,5,12,.88)', dir = '180deg'}) => (
  <AbsoluteFill style={{background: `linear-gradient(${dir}, ${from} 45%, ${to} 100%)`}} />
);

/** Katta kinetik so'z: harflar pastdan niqob ortidan chiqadi */
export const Big: React.FC<{text: string; at?: number; size?: number; color?: string; stagger?: number; style?: React.CSSProperties; stroke?: boolean}> = ({text, at = 0, size = 190, color = C.white, stagger = 0.022, style, stroke}) => {
  const t = useT();
  return (
    <div style={{fontFamily: DISPLAY, fontSize: size, lineHeight: 1.16, color: stroke ? 'transparent' : color, WebkitTextStroke: stroke ? `4px ${color}` : undefined, textTransform: 'uppercase', letterSpacing: 1,
      whiteSpace: 'pre', textShadow: stroke ? undefined : '0 10px 44px rgba(0,0,0,.6)', ...style}}>
      {[...text].map((c, i) => {
        const p = ramp(t, at + i * stagger, at + i * stagger + 0.34);
        return (
          <span key={i} style={{display: 'inline-block', opacity: p > 0 ? 1 : 0, clipPath: p < 1 ? 'inset(-20% -20% 0% -20%)' : undefined}}>
            <span style={{display: 'inline-block', transform: `translateY(${(1 - p) * 110}%) rotate(${(1 - p) * 9}deg)`, filter: p < 0.9 && p > 0 ? `blur(${(1 - p) * 9}px)` : undefined}}>{c === ' ' ? '\u00A0' : c}</span>
          </span>
        );
      })}
    </div>
  );
};

/** Ism yorlig'i */
export const Tag: React.FC<{name: string; role: string; at?: number; color?: string; style?: React.CSSProperties; size?: number}> = ({name, role, at = 0, color = C.amber, style, size = 84}) => {
  const t = useT(); const p = ramp(t, at, at + 0.45), q = ramp(t, at + 0.14, at + 0.6);
  return (
    <div style={{position: 'absolute', left: 70, ...style}}>
      <div style={{clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`, background: color, color: C.ink, fontFamily: DISPLAY, fontSize: size, lineHeight: 1.12, padding: '8px 28px 12px', display: 'inline-block', textTransform: 'uppercase'}}>{name}</div>
      <br />
      <div style={{clipPath: `inset(0 ${(1 - q) * 100}% 0 0)`, background: 'rgba(11,10,16,.92)', color: C.white, fontFamily: BODY, fontWeight: 800, fontSize: 40, padding: '10px 28px 14px', display: 'inline-block'}}>{role}</div>
    </div>
  );
};

/** 16:9 lavha ramka ichida */
export const Wide: React.FC<{id: string; at?: number; top: number; from?: 'l' | 'r' | 'b'; rot?: number; w?: number; h?: number; border?: string; children?: React.ReactNode}> = ({id, at = 0, top, from = 'b', rot = 0, w = 1000, h, border = C.white, children}) => {
  const p = usePop(at, 15, 130); const t = useT(); const H = h ?? w * 9 / 16;
  const dx = from === 'l' ? -1200 : from === 'r' ? 1200 : 0, dy = from === 'b' ? 1300 : 0;
  return (
    <div style={{position: 'absolute', left: (1080 - w) / 2, top, width: w, height: H, transform: `perspective(1600px) translate(${dx * (1 - p)}px, ${dy * (1 - p)}px) rotateZ(${rot * p + (1 - p) * 14}deg) rotateY(${Math.sin(t * 1.4) * 4}deg)`,
      borderRadius: 26, overflow: 'hidden', border: `7px solid ${border}`, boxShadow: '0 40px 90px rgba(0,0,0,.65)', opacity: t >= at ? 1 : 0}}>
      <Clip id={id} zoom={[1.02, 1.12]} />
      {children}
    </div>
  );
};

/** Aylanuvchi raqam (yil) */
export const Roll: React.FC<{from: number; to: number; at: number; dur?: number; size?: number; color?: string}> = ({from, to, at, dur = 0.55, size = 380, color = C.white}) => {
  const t = useT(); const p = ramp(t, at, at + dur, Easing.out(Easing.cubic)); const s = usePop(at + dur - 0.05, 8, 220);
  return <div style={{fontFamily: DISPLAY, fontSize: size, lineHeight: 1.1, color, fontVariantNumeric: 'tabular-nums', transform: `scale(${0.92 + 0.08 * s})`, filter: p > 0.02 && p < 0.85 ? `blur(${(1 - p) * 7}px)` : undefined, textShadow: '0 16px 60px rgba(0,0,0,.65)'}}>{Math.round(from + (to - from) * p)}</div>;
};

export const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (<>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 75% at 50% 46%, transparent 55%, rgba(4,3,10,.55) 100%)'}} />
    <AbsoluteFill style={{backgroundImage: `url(${staticFile('grain.png')})`, backgroundPosition: `${Math.floor(random('gx' + f) * 540)}px ${Math.floor(random('gy' + f) * 540)}px`, mixBlendMode: 'overlay', opacity: 0.2}} />
  </>);
};
/** Yorug'lik oqimi */
export const Leak: React.FC<{at: number; color?: string}> = ({at, color = '255,150,40'}) => {
  const t = useT(); const p = interpolate(t, [at - 0.12, at + 0.05, at + 0.6], [0, 1, 0], cl); if (p <= 0) return null;
  const x = interpolate(t, [at - 0.12, at + 0.6], [-20, 120], cl);
  return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: p * 0.75, background: `radial-gradient(ellipse 60% 90% at ${x}% 35%, rgba(${color},.95), rgba(${color},.25) 45%, transparent 72%)`}} />;
};
export {AbsoluteFill, Img, cl};
