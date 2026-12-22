import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {colors, fonts} from '../theme';

// On-screen source attribution: appears with the footage, bottom-left, documentary style.
export const SourceLabel: React.FC<{text: string}> = ({text}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const o = interpolate(frame, [0, 8, durationInFrames - 6, durationInFrames], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const x = interpolate(frame, [0, 10], [-14, 0], {extrapolateRight: 'clamp'});
  if (!text) return null;
  return (
    <div
      style={{
        position: 'absolute', left: 40, bottom: 34, opacity: o, transform: `translateX(${x}px)`,
        display: 'flex', alignItems: 'center', gap: 10, padding: '7px 14px 7px 10px',
        background: 'rgba(8,10,14,0.62)', borderLeft: `3px solid ${colors.gold}`, borderRadius: 3,
        fontFamily: fonts.body, fontSize: 19, fontWeight: 500, color: 'rgba(255,255,255,0.92)', letterSpacing: 0.2,
      }}
    >
      <div style={{width: 7, height: 7, borderRadius: 4, background: colors.gold}} />
      {text}
    </div>
  );
};

export const LowerThird: React.FC<{name: string; role?: string; top?: number}> = ({name, role, top = 700}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 200}});
  const out = interpolate(frame, [durationInFrames - 10, durationInFrames], [1, 0], {extrapolateLeft: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 70, top, opacity: out, padding: '18px 60px 22px 24px', background: 'linear-gradient(90deg, rgba(6,8,12,0.78), rgba(6,8,12,0.5) 70%, rgba(6,8,12,0))'}}>
      <div style={{width: interpolate(s, [0, 1], [0, 90]), height: 4, background: colors.gold, marginBottom: 10}} />
      <div style={{overflow: 'hidden'}}>
        <div style={{transform: `translateY(${(1 - s) * 100}%)`, fontFamily: fonts.title, fontWeight: 800, fontSize: 50, color: '#fff', letterSpacing: 1.5, textShadow: '0 4px 24px rgba(0,0,0,0.7)'}}>{name}</div>
      </div>
      {role ? (
        <div style={{overflow: 'hidden'}}>
          <div style={{transform: `translateY(${(1 - spring({frame: frame - 6, fps, config: {damping: 200}})) * 110}%)`, fontFamily: fonts.body, fontWeight: 500, fontSize: 28, color: colors.paper, opacity: 0.92, marginTop: 6, textShadow: '0 2px 12px rgba(0,0,0,0.8)'}}>{role}</div>
        </div>
      ) : null}
    </div>
  );
};

export const Vignette: React.FC = () => (
  <AbsoluteFill style={{pointerEvents: 'none', background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 58%, rgba(0,0,0,0.5) 100%)'}} />
);

export const Flash: React.FC = () => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 2, 9], [0, 0.55, 0], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{backgroundColor: '#fff', opacity: o, mixBlendMode: 'screen'}} />;
};
