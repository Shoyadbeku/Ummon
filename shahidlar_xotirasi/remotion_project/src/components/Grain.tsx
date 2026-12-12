import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {rand} from '../anim';

export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.07}) => {
  const f = useCurrentFrame();
  const i = Math.floor(f / 2) % 4;
  const ox = Math.floor(rand(f) * 512);
  const oy = Math.floor(rand(f + 7) * 512);
  return (
    <AbsoluteFill style={{pointerEvents: 'none', opacity, mixBlendMode: 'overlay'}}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: `url(${staticFile(`fx/grain${i}.png`)})`,
          backgroundPosition: `${ox}px ${oy}px`,
        }}
      />
      {/* preload all frames */}
      <div style={{display: 'none'}}>
        {[0, 1, 2, 3].map((k) => (
          <Img key={k} src={staticFile(`fx/grain${k}.png`)} />
        ))}
      </div>
    </AbsoluteFill>
  );
};
