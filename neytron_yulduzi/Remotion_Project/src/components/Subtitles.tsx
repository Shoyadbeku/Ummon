import React from 'react';
import {interpolate} from 'remotion';
import {CUES} from '../data/subtitles';
import {C, FONT, useT} from './core';

/** Burned-in subtitles synced to the original voice. Long cues are split into two halves. */
const split = (t: string): string[] => {
  if (t.length <= 62) return [t];
  const words = t.split(' ');
  let best = 1;
  let bestDiff = 1e9;
  for (let i = 1; i < words.length; i++) {
    const a = words.slice(0, i).join(' ').length;
    const d = Math.abs(a - t.length / 2);
    if (d < bestDiff) {
      bestDiff = d;
      best = i;
    }
  }
  return [words.slice(0, best).join(' '), words.slice(best).join(' ')];
};

export const Subtitles: React.FC = () => {
  const {t} = useT();
  const cue = CUES.find((c) => t >= c.s - 0.05 && t < c.e + 0.25);
  if (!cue) return null;
  const lines = split(cue.t);
  const a = interpolate(t, [cue.s - 0.05, cue.s + 0.08, cue.e + 0.1, cue.e + 0.25], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  // karaoke-style progress highlight across the cue
  const prog = interpolate(t, [cue.s, cue.e], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        bottom: 88,
        display: 'flex',
        justifyContent: 'center',
        opacity: a,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          maxWidth: 1380,
          padding: '10px 26px 12px',
          background: 'rgba(5,6,9,0.66)',
          borderRadius: 10,
          fontFamily: FONT,
          fontSize: 40,
          fontWeight: 600,
          lineHeight: 1.25,
          color: C.ink,
          textAlign: 'center',
          textShadow: '0 2px 6px rgba(0,0,0,0.8)',
          position: 'relative',
          overflow: 'hidden',
        }}
      >
        {lines.map((l, i) => (
          <div key={i}>{l}</div>
        ))}
        <div
          style={{
            position: 'absolute',
            left: 0,
            bottom: 0,
            height: 3,
            width: `${prog * 100}%`,
            background: C.gold,
            opacity: 0.85,
          }}
        />
      </div>
    </div>
  );
};
