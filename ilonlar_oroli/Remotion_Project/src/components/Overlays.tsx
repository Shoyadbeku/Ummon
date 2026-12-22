import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, OffthreadVideo, staticFile} from 'remotion';
import {FONT, FPS, GOLD, RED, Shot, clamp} from '../types';

/** Source attribution, bottom-left, visible exactly as long as the credited picture. */
export const SourceLabel: React.FC<{text: string; dur: number; right?: boolean}> = ({text, dur, right}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 6, Math.max(7, dur - 4), Math.max(8, dur)], [0, 1, 1, 0], clamp);
  return (
    <div style={{position: 'absolute', [right ? 'right' : 'left']: 46, bottom: 34, opacity: o, display: 'flex', alignItems: 'center', gap: 10, fontFamily: FONT, fontSize: 22, fontWeight: 500, color: 'rgba(255,255,255,0.94)'}}>
      <div style={{width: 3, height: 24, background: GOLD}} />
      <span style={{background: 'rgba(0,0,0,0.5)', padding: '4px 11px', borderRadius: 3}}>{text}</span>
    </div>
  );
};

/** Lower third for a place / person / date. */
export const Tag: React.FC<{title: string; sub?: string; dur: number}> = ({title, sub, dur}) => {
  const f = useCurrentFrame();
  const s = spring({frame: f - 3, fps: FPS, config: {damping: 19, stiffness: 130}});
  const s2 = spring({frame: f - 8, fps: FPS, config: {damping: 20}});
  const out = interpolate(f, [dur - 7, dur], [1, 0], clamp);
  return (
    <div style={{position: 'absolute', left: 84, top: 660, opacity: out, fontFamily: FONT}}>
      <div style={{height: 5, width: 96 * s, background: GOLD, marginBottom: 14}} />
      <div style={{overflow: 'hidden', padding: '0 30px 6px 0'}}><div style={{transform: `translateY(${(1 - s) * 74}px)`, fontSize: 54, fontWeight: 800, color: '#fff', textShadow: '0 3px 20px rgba(0,0,0,0.95), 0 1px 3px #000', letterSpacing: -0.8}}>{title}</div></div>
      {sub ? <div style={{overflow: 'hidden', padding: '0 20px 8px 0'}}><div style={{transform: `translateY(${(1 - s2) * 50}px)`, fontSize: 29, fontWeight: 600, color: '#f3ead8', textShadow: '0 2px 12px #000, 0 1px 3px #000'}}>{sub}</div></div> : null}
    </div>
  );
};

export const Flash: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{background: '#fff', opacity: interpolate(f, [0, 1, 9], [0.75, 0.6, 0], clamp)}} />;
};

/** Rubber-stamp style caption. */
export const Stamp: React.FC<{text: string; at: number; color?: string; top?: number}> = ({text, at, color = RED, top = 330}) => {
  const f = useCurrentFrame();
  if (f < at) return null;
  const s = spring({frame: f - at, fps: FPS, config: {damping: 13, stiffness: 210}});
  return (
    <div style={{position: 'absolute', top, width: '100%', display: 'flex', justifyContent: 'center'}}>
      <div style={{transform: `scale(${2 - s}) rotate(-4deg)`, opacity: Math.min(1, s * 1.4), border: `9px solid ${color}`, color, background: 'rgba(8,6,6,0.58)', fontFamily: FONT, fontWeight: 900, fontSize: 104, letterSpacing: 4, padding: '14px 52px', borderRadius: 14}}>{text}</div>
    </div>
  );
};

const GRADE: Record<string, string> = {dark: 'brightness(1.15) contrast(1.1) saturate(0.55)', night: 'brightness(0.68) contrast(1.05) saturate(0.45) hue-rotate(12deg)', cold: 'saturate(0.6) contrast(1.05) brightness(0.88)'};
/** Full-frame pre-cut picture. Whoosh/impact cuts enter with a short zoom-blur punch. */
export const Picture: React.FC<{shot: Shot; file: string; geo?: boolean; from?: number}> = ({shot, file, geo}) => {
  const f = useCurrentFrame();
  const dur = (shot.e - shot.s) * FPS;
  const punch = shot.sfx === 'whoosh1' || shot.sfx === 'whoosh2' || shot.sfx === 'impact';
  const q = punch ? interpolate(f, [0, 9], [1, 0], {...clamp, easing: (t) => 1 - (1 - t) ** 3}) : 0;
  const drift = shot.k === 'v' || (shot.k === 'g' && String(file).startsWith('v_')) ? 1.012 + 0.035 * (f / Math.max(1, dur)) : 1;
  const filter = [shot.grade ? GRADE[shot.grade] : '', q > 0.02 ? `blur(${(q * 13).toFixed(1)}px)` : ''].join(' ').trim() || undefined;
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <OffthreadVideo src={staticFile(`${geo ? 'geo' : 'clips'}/${file}`)} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${drift + q * 0.16})`, filter}} />
    </AbsoluteFill>
  );
};
export const Vignette: React.FC = () => <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(0,0,0,0.46) 100%), linear-gradient(0deg, rgba(0,0,0,0.42) 0%, rgba(0,0,0,0) 24%)'}} />;
