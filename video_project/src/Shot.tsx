import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {clamp, inOut, outExpo, prog, rng} from './util';
import {C} from './theme';
import {GfxBackground} from './gfx/Backgrounds';

export type ShotT = {s: number; e: number; src: string; kind: 'video' | 'photo' | 'gfx'; warm: boolean; bw: boolean; cold: boolean; tr: string; mv: string; i: number};
const BW = 2112, BH = 1188; // oldindan 9:16 kesilgan manba (110%)

export const ShotView: React.FC<{shot: ShotT; dur: number}> = ({shot, dur}) => {
  const frame = useCurrentFrame();
  const t = clamp(frame / Math.max(1, dur));
  // --- kamera harakati (Remotion interpolatsiyasi)
  let sc = 1, px = 0, py = 0, pos = 50;
  const e = inOut(t);
  switch (shot.mv) {
    case 'in': sc = 1 + 0.12 * e; break;
    case 'out': sc = 1.13 - 0.12 * e; break;
    case 'panL': sc = 1.07; px = interpolate(e, [0, 1], [60, -60]); pos = interpolate(e, [0, 1], [58, 42]); break;
    case 'panR': sc = 1.07; px = interpolate(e, [0, 1], [-60, 60]); pos = interpolate(e, [0, 1], [42, 58]); break;
    case 'tiltUp': sc = 1.08; py = interpolate(e, [0, 1], [30, -30]); break;
    default: sc = 1.08; py = interpolate(e, [0, 1], [-30, 30]);
  }
  // --- kirish effekti
  const fi = frame;
  let tf = '', flt = '', flashOp = 0, dipOp = 0, glitch = false;
  if (shot.tr === 'zoom') { const p = prog(fi, 0, 10); tf = `scale(${1 + 0.28 * (1 - p)})`; flt = `blur(${(1 - p) * 16}px)`; }
  if (shot.tr === 'whip') { const p = prog(fi, 0, 9); tf = `translateX(${(1 - p) * 520}px) scale(${1 + 0.06 * (1 - p)})`; flt = `blur(${(1 - p) * 22}px)`; }
  if (shot.tr === 'flash') { const p = prog(fi, 0, 9); flashOp = (1 - p) * 0.95; tf = `scale(${1 + 0.1 * (1 - p)})`; }
  if (shot.tr === 'dip') { dipOp = 1 - prog(fi, 0, 8, inOut); }
  if (shot.tr === 'glitch' && fi < 9) { glitch = true; const r = rng(fi + shot.i * 13); tf = `translateX(${(r - 0.5) * 70}px) skewX(${(r - 0.5) * 8}deg)`; flt = `hue-rotate(${(r - 0.5) * 80}deg) saturate(1.6)`; }
  const grade = shot.bw
    ? 'grayscale(1) contrast(1.22) brightness(0.92) sepia(0.25)'
    : shot.warm ? 'contrast(1.1) saturate(0.95) brightness(0.9) sepia(0.12)'
    : 'contrast(1.14) saturate(0.78) brightness(0.88)';
  const tint = shot.bw ? 'rgba(40,28,10,0.18)' : shot.warm ? 'rgba(255,150,40,0.10)' : 'rgba(10,50,80,0.30)';

  let media: React.ReactNode;
  if (shot.kind === 'video') {
    media = <OffthreadVideo src={staticFile(shot.src)} muted style={{width: BW, height: BH, objectFit: 'cover'}} />;
  } else if (shot.kind === 'photo') {
    media = <Img src={staticFile(shot.src)} style={{width: BW, height: BH, objectFit: 'cover', objectPosition: `${pos}% 50%`}} />;
  } else {
    media = <GfxBackground kind={shot.src.split(':')[1]} frame={frame} />;
  }
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: tf, filter: flt}}>
        <div style={{position: 'absolute', left: (1920 - BW) / 2, top: (1080 - BH) / 2, width: BW, height: BH,
          transform: `translate(${px}px, ${py}px) scale(${sc})`, filter: shot.kind === 'gfx' ? undefined : grade, willChange: 'transform'}}>
          {media}
        </div>
        <AbsoluteFill style={{background: tint, mixBlendMode: 'soft-light'}} />
        {glitch && <AbsoluteFill style={{background: `linear-gradient(0deg, transparent ${(fi * 11) % 80}%, rgba(255,0,60,0.22) ${(fi * 11) % 80 + 3}%, transparent ${(fi * 11) % 80 + 6}%)`, mixBlendMode: 'screen'}} />}
      </AbsoluteFill>
      {flashOp > 0 && <AbsoluteFill style={{background: shot.warm ? '#ffe2b0' : '#e8f4ff', opacity: flashOp}} />}
      {dipOp > 0 && <AbsoluteFill style={{background: '#000', opacity: dipOp}} />}
    </AbsoluteFill>
  );
};
