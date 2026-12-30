import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {Clip, GOLD, INK, Matte, RED, cl, ease, pop} from './fx';

/** Bosh ortidagi ulkan yozuv: xira fon → matn → odam */
export const Behind: React.FC<{id: string; word: string; size: number; y: number; color: string; drop: number; at?: number}> = ({id, word, size, y, color, drop, at = 0}) => {
  const fr = useCurrentFrame();
  const z = 1.34 - 0.26 * ease(Math.min(1, fr / 12)) + fr * 0.0012;
  const mask = 'linear-gradient(to bottom, transparent 30%, #000 44%)';
  const tf = `translateY(${drop - fr * 0.05}%) scale(${z})`;
  return (
    <AbsoluteFill style={{background: INK}}>
      <Clip id={id} style={{transform: `scale(${1.5 + fr * 0.002})`, filter: 'blur(26px) brightness(.62) saturate(1.3)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center', fontFamily: 'Anton', fontSize: size, lineHeight: 1, color, whiteSpace: 'nowrap', transform: `scale(${at === 0 ? 1.5 - 0.5 * ease(Math.min(1, (fr + 5) / 13)) : interpolate(fr, [0, 9], [1.7, 1], {...cl, easing: ease})}, 1.12)`, textShadow: `0 0 90px ${color}66`}}>{word}</div>
      <Clip id={id} style={{transform: tf, maskImage: mask, WebkitMaskImage: mask}} />
      <Matte id={id} style={{transform: tf}} />
    </AbsoluteFill>
  );
};

/** Yakuniy chaqiriq */
export const Comment: React.FC<{at: number}> = ({at}) => {
  const fr = useCurrentFrame() - at;
  if (fr < 0) return null;
  const s = pop(fr, 12, 200);
  const txt = 'Izohlarda yozing!';
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1120, transform: `translateY(${(1 - s) * 260}px) scale(${0.7 + 0.3 * s})`, opacity: Math.min(1, s)}}>
      <div style={{background: '#fff', borderRadius: 60, padding: '40px 46px', display: 'flex', alignItems: 'center', gap: 30, boxShadow: '0 30px 80px rgba(0,0,0,.55)'}}>
        <div style={{width: 96, height: 96, borderRadius: 60, background: GOLD, display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none'}}><svg viewBox="0 0 24 24" width={58}><circle cx={12} cy={8} r={4.6} fill={INK} /><path d="M2.5 22 C3 14.5 21 14.5 21.5 22Z" fill={INK} /></svg></div>
        <div style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: 66, color: INK, whiteSpace: 'nowrap'}}>{txt.slice(0, Math.max(0, Math.floor((fr - 3) * 1.1)))}<span style={{opacity: fr % 10 < 6 ? 1 : 0, color: RED}}>|</span></div>
      </div>
      <svg viewBox="0 0 100 130" width={130} style={{display: 'block', margin: '26px auto 0', transform: `translateY(${Math.sin(fr / 2.6) * 18}px)`}}><path d="M50 8 V104 M14 70 L50 110 L86 70" stroke={GOLD} strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
    </div>
  );
};
