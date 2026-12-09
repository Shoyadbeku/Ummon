import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {letterboxAmount} from '../letterbox';

/**
 * Global finishing layer, applied over every frame:
 * - unified warm tone & highlight bloom (keeps all scenes in one visual world)
 * - professional vignette
 * - subtle film grain (4 pre-rendered plates, offset each 2 frames)
 * - 2.39:1 letterbox that animates in for the hook, title and finale
 */
export const FilmLook: React.FC<{letterbox: {start: number; end: number}[]; flashes: number[]}> = ({letterbox, flashes}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const g = Math.floor(frame / 2);
  const plate = g % 4;
  const ox = ((g * 37) % 200) - 100;
  const oy = ((g * 53) % 120) - 60;

  const bar = letterboxAmount(t, letterbox);
  const barH = 138 * bar;

  let flash = 0;
  for (const f of flashes) {
    if (t >= f - 0.05 && t < f + 0.5) flash = Math.max(flash, interpolate(t, [f - 0.05, f, f + 0.5], [0, 0.85, 0]));
  }

  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      {/* warm highlight bloom / unified tone */}
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse 80% 70% at 50% 40%, rgba(255,200,130,0.10), transparent 70%)',
          mixBlendMode: 'soft-light',
        }}
      />
      <AbsoluteFill style={{backgroundColor: 'rgba(28,40,52,0.10)', mixBlendMode: 'soft-light'}} />
      {/* vignette */}
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse 75% 70% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.38) 85%, rgba(0,0,0,0.62) 100%)',
        }}
      />
      {/* grain */}
      <AbsoluteFill style={{opacity: 0.07, mixBlendMode: 'overlay', overflow: 'hidden'}}>
        <Img
          src={staticFile(`grain/grain${plate}.png`)}
          style={{
            position: 'absolute',
            left: -100 + ox,
            top: -60 + oy,
            width: 2120,
            height: 1200,
            imageRendering: 'auto',
          }}
        />
      </AbsoluteFill>
      {flash > 0 ? <AbsoluteFill style={{backgroundColor: '#FFF3DE', opacity: flash, mixBlendMode: 'screen'}} /> : null}
      {barH > 0.5 ? (
        <>
          <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: barH, background: '#000'}} />
          <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: barH, background: '#000'}} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};
