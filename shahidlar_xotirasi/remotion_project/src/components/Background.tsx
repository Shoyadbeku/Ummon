import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C} from '../theme';
import {rand} from '../anim';

// Persistent backdrop: deep navy gradient, slow light sweep, drifting dust motes.
export const Background: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  const gx = 50 + Math.sin(t / 9) * 18;
  const gy = 42 + Math.cos(t / 11) * 10;
  const motes = Array.from({length: 46}, (_, i) => {
    const sp = 0.15 + rand(i) * 0.5;
    const x = (rand(i + 100) * 1920 + t * sp * 14) % 1960 - 20;
    const y = (rand(i + 200) * 1080 - t * sp * 9 + 2160) % 1100 - 10;
    const s = 1 + rand(i + 300) * 2.6;
    const o = 0.05 + rand(i + 400) * 0.18 * (0.6 + 0.4 * Math.sin(t * (0.5 + rand(i)) + i));
    return {x, y, s, o};
  });
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 70% 60% at ${gx}% ${gy}%, rgba(42,58,88,0.55) 0%, rgba(20,25,34,0) 70%)`,
        }}
      />
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 45% 40% at ${100 - gx}% ${100 - gy}%, rgba(242,194,48,0.035) 0%, rgba(0,0,0,0) 70%)`,
        }}
      />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {motes.map((m, i) => (
          <circle key={i} cx={m.x} cy={m.y} r={m.s} fill="#e9dcb4" opacity={m.o} />
        ))}
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      pointerEvents: 'none',
      background: 'radial-gradient(ellipse 85% 80% at 50% 50%, rgba(0,0,0,0) 55%, rgba(5,7,11,0.78) 100%)',
    }}
  />
);
