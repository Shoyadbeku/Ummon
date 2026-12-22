import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {letterboxAmount} from '../letterbox';

/**
 * Global finishing layer, applied over every frame:
 * - professional vignette
 * - 2.39:1 letterbox that animates in for the hook, title and finale
 */
export const FilmLook: React.FC<{letterbox: {start: number; end: number}[]; flashes: number[]}> = ({letterbox, flashes}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  const bar = letterboxAmount(t, letterbox);
  const barH = 138 * bar;

  let flash = 0;
  for (const f of flashes) {
    if (t >= f - 0.05 && t < f + 0.5) flash = Math.max(flash, interpolate(t, [f - 0.05, f, f + 0.5], [0, 0.85, 0]));
  }

  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {/* vignette */}
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse 75% 70% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.38) 85%, rgba(0,0,0,0.62) 100%)',
        }}
      />
      {/* film grain is added in the ffmpeg master (finish.sh): identical look, ~3x faster render */}
      {flash > 0 ? <AbsoluteFill style={{backgroundColor: '#FFF3DE', opacity: flash}} /> : null}
      {barH > 0.5 ? (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: barH, background: '#000'}} />
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: barH, background: '#000'}} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};
