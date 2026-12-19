import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, random} from 'remotion';
import {colors, fonts} from '../theme';
import subs from '../subs.json';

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
      <svg width="16" height="16" viewBox="0 0 24 24" fill={colors.gold}><path d="M10 15l5.2-3L10 9v6zm11.6-7.8c.4 1.6.4 4.8.4 4.8s0 3.2-.4 4.8c-.2.9-.9 1.5-1.8 1.8C18.2 19 12 19 12 19s-6.2 0-7.8-.4c-.9-.3-1.6-.9-1.8-1.8C2 15.2 2 12 2 12s0-3.2.4-4.8c.2-.9.9-1.6 1.8-1.8C5.8 5 12 5 12 5s6.2 0 7.8.4c.9.2 1.6.9 1.8 1.8z" /></svg>
      {text}
    </div>
  );
};

export const Subtitles: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const cue = (subs as {s: number; e: number; text: string}[]).find((c) => t >= c.s && t < c.e);
  if (!cue) return null;
  const local = (t - cue.s) * fps;
  const o = interpolate(local, [0, 4], [0, 1], {extrapolateRight: 'clamp'});
  const y = interpolate(local, [0, 6], [8, 0], {extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 104, pointerEvents: 'none'}}>
      <div
        style={{
          opacity: o, transform: `translateY(${y}px)`, maxWidth: 1400, textAlign: 'center', whiteSpace: 'pre-line',
          fontFamily: fonts.body, fontWeight: 600, fontSize: 44, lineHeight: 1.25, color: '#fff',
          textShadow: '0 2px 4px rgba(0,0,0,0.9), 0 0 22px rgba(0,0,0,0.75)',
          padding: '6px 18px', background: 'rgba(0,0,0,0.28)', borderRadius: 8,
        }}
      >
        {cue.text}
      </div>
    </AbsoluteFill>
  );
};

export const LowerThird: React.FC<{name: string; role?: string}> = ({name, role}) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const s = spring({frame, fps, config: {damping: 200}});
  const out = interpolate(frame, [durationInFrames - 10, durationInFrames], [1, 0], {extrapolateLeft: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 90, top: 640, opacity: out}}>
      <div style={{width: interpolate(s, [0, 1], [0, 90]), height: 4, background: colors.gold, marginBottom: 14}} />
      <div style={{overflow: 'hidden'}}>
        <div style={{transform: `translateY(${(1 - s) * 100}%)`, fontFamily: fonts.title, fontWeight: 800, fontSize: 58, color: '#fff', letterSpacing: 1.5, textShadow: '0 4px 24px rgba(0,0,0,0.7)'}}>{name}</div>
      </div>
      {role ? (
        <div style={{overflow: 'hidden'}}>
          <div style={{transform: `translateY(${(1 - spring({frame: frame - 6, fps, config: {damping: 200}})) * 110}%)`, fontFamily: fonts.body, fontWeight: 500, fontSize: 28, color: colors.paper, opacity: 0.92, marginTop: 6, textShadow: '0 2px 12px rgba(0,0,0,0.8)'}}>{role}</div>
        </div>
      ) : null}
    </div>
  );
};

export const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  const seed = Math.floor(frame / 2);
  const x = Math.floor(random(`gx${seed}`) * 200);
  const y = Math.floor(random(`gy${seed}`) * 200);
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <AbsoluteFill
        style={{
          opacity: 0.07, mixBlendMode: 'overlay',
          backgroundImage:
            "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='240' height='240'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>\")",
          backgroundPosition: `${x}px ${y}px`,
        }}
      />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}} />
    </AbsoluteFill>
  );
};

export const Flash: React.FC = () => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 2, 9], [0, 0.55, 0], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{backgroundColor: '#fff', opacity: o, mixBlendMode: 'screen'}} />;
};
