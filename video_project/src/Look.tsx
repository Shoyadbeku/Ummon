import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {FPS, rng} from './util';
import events from '../data/sfx_events.json';

const impacts: number[] = (events as any[]).filter((e) => e.shake).map((e) => e.t);
const leaks: number[] = [0, 69.4, 236.1, 290.9, 326.2, 409.7, 490.8, 595.5];

/** Barcha kadrlarga: kamera silkinishi (faqat zarba paytlarida) */
export const Shake: React.FC<{children: React.ReactNode}> = ({children}) => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  let a = 0;
  for (const it of impacts) { const d = t - it; if (d >= 0 && d < 0.5) a = Math.max(a, (1 - d / 0.5) ** 2); }
  const x = (rng(frame * 1.7) - 0.5) * 34 * a, y = (rng(frame * 2.9 + 4) - 0.5) * 34 * a, r = (rng(frame * 3.3) - 0.5) * 1.2 * a;
  return <AbsoluteFill style={{transform: `translate(${x}px, ${y}px) rotate(${r}deg) scale(${1 + 0.02 * a})`}}>{children}</AbsoluteFill>;
};

export const LookOverlay: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const gx = (frame * 97) % 512, gy = (frame * 53) % 512;
  // yengil nur sizishi (chapter chegaralarida)
  let leak = 0;
  for (const l of leaks) { const d = t - l; if (d >= 0 && d < 1.6) leak = Math.max(leak, Math.sin((d / 1.6) * Math.PI)); }
  const flick = 0.985 + rng(Math.floor(frame / 2) * 3.1) * 0.03;
  return (
    <>
      {/* plyonka donadorligi */}
      <AbsoluteFill style={{backgroundImage: `url(${staticFile(frame % 2 ? 'noise.png' : 'noise2.png')})`, backgroundSize: '512px 512px', backgroundPosition: `${gx}px ${gy}px`, mixBlendMode: 'overlay', opacity: 0.20}} />
      {/* vinyetka */}
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 85% 70% at 50% 48%, transparent 45%, rgba(0,0,0,0.62) 100%)'}} />
      {/* nur sizishi */}
      {leak > 0 && <AbsoluteFill style={{background: `radial-gradient(circle at ${20 + 60 * (t % 1.6)}% 30%, rgba(255,120,40,${0.55 * leak}), transparent 55%), radial-gradient(circle at 85% 75%, rgba(255,40,120,${0.35 * leak}), transparent 50%)`, mixBlendMode: 'screen'}} />}
      <AbsoluteFill style={{background: `rgba(0,0,0,${1 - flick})`}} />
    </>
  );
};
