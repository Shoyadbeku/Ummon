import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, random} from 'remotion';
import type {Fx} from '../types';

type Props = {fx: Fx[]; frame: number; life: number; seed: number; width: number};

/** Light sweeps, floating dust, god rays, drifting fog and embers. */
export const Atmosphere: React.FC<Props> = ({fx, frame, life, seed}) => {
  const dust = useMemo(
    () =>
      new Array(34).fill(0).map((_, i) => ({
        x: random(`dx${seed}-${i}`) * 100,
        y: random(`dy${seed}-${i}`) * 100,
        r: 1.5 + random(`dr${seed}-${i}`) * 3.5,
        sp: 0.02 + random(`ds${seed}-${i}`) * 0.05,
        ph: random(`dp${seed}-${i}`) * Math.PI * 2,
        o: 0.25 + random(`do${seed}-${i}`) * 0.5,
      })),
    [seed],
  );
  if (!fx.length) return null;
  const t = frame / 30;
  return (
    <>
      {fx.includes('godRays') ? (
        <AbsoluteFill
          style={{
            background:
              'repeating-linear-gradient(115deg, rgba(255,214,150,0) 0px, rgba(255,214,150,0.10) 40px, rgba(255,214,150,0) 120px, rgba(255,214,150,0) 220px)',
            maskImage: 'radial-gradient(ellipse at 20% 0%, black 0%, transparent 70%)',
            WebkitMaskImage: 'radial-gradient(ellipse at 20% 0%, black 0%, transparent 70%)',
            transform: `translateX(${Math.sin(t * 0.25) * 30}px)`,
            mixBlendMode: 'screen',
            opacity: 0.8,
          }}
        />
      ) : null}
      {fx.includes('fog') ? (
        <AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.32}}>
          <AbsoluteFill
            style={{
              background:
                'radial-gradient(ellipse 60% 30% at 30% 75%, rgba(230,215,190,0.55), transparent 70%), radial-gradient(ellipse 50% 25% at 75% 80%, rgba(230,215,190,0.45), transparent 70%)',
              transform: `translateX(${-60 + (frame / life) * 120}px)`,
            }}
          />
        </AbsoluteFill>
      ) : null}
      {fx.includes('lightSweep') ? (
        <AbsoluteFill
          style={{
            background:
              'linear-gradient(105deg, transparent 0%, rgba(255,226,170,0) 38%, rgba(255,226,170,0.22) 48%, rgba(255,240,210,0.30) 50%, rgba(255,226,170,0.22) 52%, rgba(255,226,170,0) 62%, transparent 100%)',
            transform: `translateX(${interpolate(frame, [0, life], [-90, 90])}%)`,
            mixBlendMode: 'screen',
          }}
        />
      ) : null}
      {fx.includes('dust') || fx.includes('embers')
        ? dust.map((d, i) => {
            const ember = fx.includes('embers');
            const y = ember ? (d.y - t * d.sp * 160 + 200) % 110 : d.y + Math.sin(t * 0.4 + d.ph) * 2;
            const x = d.x + Math.sin(t * 0.3 + d.ph) * 2 + t * d.sp * (ember ? 10 : 25);
            return (
              <div
                key={i}
                style={{
                  position: 'absolute',
                  left: `${x % 102}%`,
                  top: `${y}%`,
                  width: d.r * 2,
                  height: d.r * 2,
                  borderRadius: '50%',
                  background: ember ? 'rgba(255,160,80,0.95)' : 'rgba(255,236,200,0.9)',
                  boxShadow: ember ? '0 0 10px 3px rgba(255,120,40,0.6)' : '0 0 6px 2px rgba(255,230,190,0.35)',
                  opacity: d.o * (0.6 + 0.4 * Math.sin(t * 1.3 + d.ph)),
                }}
              />
            );
          })
        : null}
    </>
  );
};
