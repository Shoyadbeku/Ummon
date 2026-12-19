import React from 'react';
import {AbsoluteFill, interpolate, random, useCurrentFrame, Easing} from 'remotion';

/** Animated film grain (SVG turbulence re-seeded every frame). */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.13}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{mixBlendMode: 'overlay', opacity, pointerEvents: 'none'}}>
      <svg width="1080" height="1920">
        <filter id={`g${frame % 8}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={frame % 8} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${frame % 8})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.75}) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, rgba(0,0,0,${strength}) 100%)`,
      pointerEvents: 'none',
    }}
  />
);

/** Teal/orange-ish cinematic grade overlay. */
export const Grade: React.FC<{warm?: boolean}> = ({warm = true}) => (
  <>
    <AbsoluteFill style={{background: warm ? 'linear-gradient(180deg, rgba(0,60,80,0.18), rgba(255,140,40,0.10))' : 'rgba(0,30,60,0.15)', mixBlendMode: 'soft-light'}} />
    <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.75) 100%)'}} />
  </>
);

/** Moving light leak. */
export const LightLeak: React.FC<{at?: number; dur?: number; color?: string}> = ({at = 0, dur = 24, color = '255,150,60'}) => {
  const frame = useCurrentFrame() - at;
  if (frame < 0 || frame > dur) return null;
  const p = frame / dur;
  const o = Math.sin(p * Math.PI) * 0.75;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at ${-20 + p * 140}% ${30 + p * 20}%, rgba(${color},${o}) 0%, rgba(${color},0) 45%)`,
        mixBlendMode: 'screen',
        pointerEvents: 'none',
      }}
    />
  );
};

/** White (or colored) flash frame at a cut. */
export const Flash: React.FC<{at: number; dur?: number; color?: string; max?: number}> = ({at, dur = 8, color = '#fff', max = 0.9}) => {
  const frame = useCurrentFrame() - at;
  if (frame < 0 || frame > dur) return null;
  const o = interpolate(frame, [0, 1, dur], [max, max, 0], {easing: Easing.out(Easing.quad)});
  return <AbsoluteFill style={{background: color, opacity: o, mixBlendMode: 'screen'}} />;
};

/** Wraps children with an RGB-split glitch for a few frames after `at`. */
export const Glitch: React.FC<{at: number[]; dur?: number; children: React.ReactNode}> = ({at, dur = 6, children}) => {
  const frame = useCurrentFrame();
  const hit = at.find((a) => frame >= a && frame < a + dur);
  if (hit === undefined) return <AbsoluteFill>{children}</AbsoluteFill>;
  const k = 1 - (frame - hit) / dur;
  const dx = (random(`gx${frame}`) - 0.5) * 60 * k;
  const sliceY = random(`gy${frame}`) * 1600;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: `translateX(${dx}px)`, filter: 'url(#none)'}}>{children}</AbsoluteFill>
      <AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.7 * k, transform: `translateX(${-dx * 0.6 + 14}px)`, filter: 'sepia(1) saturate(8) hue-rotate(-50deg)'}}>
        {children}
      </AbsoluteFill>
      <AbsoluteFill style={{mixBlendMode: 'screen', opacity: 0.6 * k, transform: `translateX(${dx * 0.6 - 14}px)`, filter: 'sepia(1) saturate(8) hue-rotate(150deg)'}}>
        {children}
      </AbsoluteFill>
      <div style={{position: 'absolute', left: 0, top: sliceY, width: '100%', height: 90 * k + 10, background: 'rgba(255,255,255,0.12)', transform: `translateX(${dx * 2}px)`}} />
    </AbsoluteFill>
  );
};

/** Punch-in transition: scene starts zoomed & blurred, snaps into place. */
export const PunchIn: React.FC<{children: React.ReactNode; dur?: number; from?: number}> = ({children, dur = 9, from = 1.35}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, dur], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const sc = from + (1 - from) * p;
  const blur = (1 - p) * 18;
  return <AbsoluteFill style={{transform: `scale(${sc})`, filter: blur > 0.3 ? `blur(${blur}px)` : undefined}}>{children}</AbsoluteFill>;
};

/** Whip pan in from a side with motion blur. */
export const WhipIn: React.FC<{children: React.ReactNode; dur?: number; dir?: 1 | -1}> = ({children, dur = 8, dir = 1}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, dur], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.exp)});
  const x = (1 - p) * 1080 * dir;
  const blur = (1 - p) * 30;
  return <AbsoluteFill style={{transform: `translateX(${x}px)`, filter: blur > 0.3 ? `blur(${blur}px)` : undefined}}>{children}</AbsoluteFill>;
};

/** Small camera shake for impact moments. */
export const Shake: React.FC<{at: number[]; dur?: number; amp?: number; children: React.ReactNode}> = ({at, dur = 10, amp = 18, children}) => {
  const frame = useCurrentFrame();
  const hit = at.find((a) => frame >= a && frame < a + dur);
  let t = '';
  if (hit !== undefined) {
    const k = 1 - (frame - hit) / dur;
    t = `translate(${(random(`sx${frame}`) - 0.5) * amp * 2 * k}px, ${(random(`sy${frame}`) - 0.5) * amp * 2 * k}px) rotate(${(random(`sr${frame}`) - 0.5) * 1.2 * k}deg)`;
  }
  return <AbsoluteFill style={{transform: t}}>{children}</AbsoluteFill>;
};

/** VHS scanlines + tracking noise. */
export const VHS: React.FC<{intensity?: number}> = ({intensity = 1}) => {
  const frame = useCurrentFrame();
  const band = (frame * 23) % 1920;
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill style={{backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.28) 0px, rgba(0,0,0,0.28) 2px, transparent 2px, transparent 5px)', opacity: intensity}} />
      <div style={{position: 'absolute', top: band, left: 0, width: '100%', height: 60, background: 'linear-gradient(180deg, transparent, rgba(255,255,255,0.18), transparent)', opacity: intensity}} />
    </AbsoluteFill>
  );
};
