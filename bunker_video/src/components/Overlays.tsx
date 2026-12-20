import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, random} from 'remotion';

export const FONT = 'Inter, "Inter Display", "DejaVu Sans", sans-serif';

export const Grain: React.FC = () => {
  const f = useCurrentFrame();
  const seed = Math.floor(f / 2) % 8;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'overlay', opacity: 0.22}}>
      <svg width="1920" height="1080">
        <filter id={`g${seed}`}><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={seed} stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter>
        <rect width="1920" height="1080" filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC = () => (
  <AbsoluteFill style={{pointerEvents: 'none', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />
);

/** Documentary source attribution, bottom-left. Appears with the footage it credits. */
export const SourceLabel: React.FC<{text: string; durationInFrames: number}> = ({text, durationInFrames}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inn = spring({frame: f, fps, config: {damping: 200}, durationInFrames: 12});
  const out = interpolate(f, [durationInFrames - 8, durationInFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 54, bottom: 46, opacity: inn * out, transform: `translateX(${(1 - inn) * -20}px)`, display: 'flex', alignItems: 'center', gap: 12,
      fontFamily: FONT, fontSize: 23, color: 'rgba(255,255,255,0.92)', letterSpacing: 0.3, textShadow: '0 1px 6px rgba(0,0,0,0.9)'}}>
      <div style={{width: 3, height: 26, background: '#e8b04a'}} />
      <span style={{background: 'rgba(0,0,0,0.38)', padding: '5px 12px', borderRadius: 3, backdropFilter: 'blur(4px)'}}>{text}</span>
    </div>
  );
};

/** Lower-third for a place / person / date. */
export const Tag: React.FC<{title: string; sub?: string; durationInFrames: number}> = ({title, sub, durationInFrames}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f - 4, fps, config: {damping: 18, stiffness: 120}});
  const out = interpolate(f, [durationInFrames - 10, durationInFrames], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const w = interpolate(s, [0, 1], [0, 1]);
  return (
    <div style={{position: 'absolute', left: 80, top: 760, opacity: out, fontFamily: FONT}}>
      <div style={{height: 4, width: 90 * w, background: '#e8b04a', marginBottom: 14}} />
      <div style={{overflow: 'hidden'}}>
        <div style={{transform: `translateY(${(1 - s) * 70}px)`, fontSize: 50, fontWeight: 800, color: '#fff', textShadow: '0 3px 18px rgba(0,0,0,0.85)', letterSpacing: -0.5}}>{title}</div>
      </div>
      {sub ? <div style={{overflow: 'hidden'}}><div style={{transform: `translateY(${(1 - spring({frame: f - 10, fps, config: {damping: 20}})) * 50}px)`, fontSize: 27, fontWeight: 500, color: 'rgba(255,255,255,0.85)', marginTop: 6, textShadow: '0 2px 12px rgba(0,0,0,0.9)'}}>{sub}</div></div> : null}
    </div>
  );
};

export const Flash: React.FC = () => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 2, 9], [0, 0.85, 0], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: '#fff', opacity: o, pointerEvents: 'none'}} />;
};

export const rnd = (s: string) => random(s);
