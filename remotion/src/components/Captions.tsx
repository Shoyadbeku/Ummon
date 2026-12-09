import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {CaptionLine} from '../types';
import {COLORS, SANS} from '../theme';
import {letterboxAmount} from '../letterbox';

/** Dynamic subtitles: one line at a time, the spoken word lit in gold. */
export const Captions: React.FC<{
  lines: CaptionLine[];
  hidden: {start: number; end: number}[];
  letterbox: {start: number; end: number}[];
}> = ({lines, hidden, letterbox}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  if (hidden.some((h) => t >= h.start && t < h.end)) return null;
  // binary search for the active line
  let lo = 0;
  let hi = lines.length - 1;
  let idx = -1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (lines[mid].start <= t) {
      idx = mid;
      lo = mid + 1;
    } else hi = mid - 1;
  }
  if (idx < 0) return null;
  const line = lines[idx];
  // inside the letterbox the subtitle sits in the lower bar, like a cinema release
  const bar = letterboxAmount(t, letterbox);
  if (t > line.end + 0.25) return null;
  const inP = interpolate(t, [line.start - 0.05, line.start + 0.22], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });
  const outP = interpolate(t, [line.end, line.end + 0.25], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 78 - 40 * bar}}>
      <div
        style={{
          fontFamily: SANS,
          fontWeight: 600,
          fontSize: 46,
          lineHeight: 1.25,
          letterSpacing: 0.2,
          color: COLORS.ivory,
          textAlign: 'center',
          maxWidth: 1500,
          opacity: inP * outP,
          transform: `translateY(${(1 - inP) * 14}px)`,
          textShadow: '0 2px 4px rgba(0,0,0,0.9), 0 0 24px rgba(0,0,0,0.75)',
          padding: '6px 26px',
          borderRadius: 10,
          background: 'linear-gradient(180deg, rgba(0,0,0,0) 0%, rgba(0,0,0,0.30) 50%, rgba(0,0,0,0) 100%)',
        }}
      >
        {line.words.map((w, i) => {
          const active = t >= w.s - 0.03 && t < w.e + 0.05;
          const past = t >= w.e + 0.05;
          return (
            <span
              key={i}
              style={{
                color: active ? COLORS.gold : past ? COLORS.ivory : 'rgba(245,235,221,0.78)',
                display: 'inline-block',
                transform: active ? 'translateY(-2px)' : undefined,
                marginRight: 12,
              }}
            >
              {w.w}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
