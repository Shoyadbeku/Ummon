import React from 'react';
import {AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';
import type {Scene} from '../data/timeline';

/** A short pre-cut footage segment with a slow documentary camera move. */
export const Clip: React.FC<{scene: Scene; dur: number}> = ({scene, dur}) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, dur], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)});
  const z = scene.z ?? (scene.i % 4 === 0 ? 'out' : scene.i % 4 === 1 ? 'in' : scene.i % 4 === 2 ? 'l' : 'r');
  let scale = 1.06, tx = 0;
  if (z === 'in') scale = 1.02 + 0.08 * t;
  else if (z === 'out') scale = 1.1 - 0.08 * t;
  else if (z === 'l') { scale = 1.09; tx = 30 - 60 * t; }
  else if (z === 'r') { scale = 1.09; tx = -30 + 60 * t; }
  else scale = 1.0;
  const filter = scene.grade === 'dark' ? 'brightness(0.62) contrast(1.15) saturate(0.6)' : scene.grade === 'cold' ? 'saturate(0.85) hue-rotate(-8deg) contrast(1.05)' : undefined;
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <AbsoluteFill style={{transform: `scale(${scale}) translateX(${tx}px)`, filter}}>
        <OffthreadVideo src={staticFile(`clips/${scene.file}`)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
