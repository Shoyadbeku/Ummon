import React from 'react';
import {Easing, interpolate, useCurrentFrame} from 'remotion';
import {COLORS, SANS} from '../theme';

/** Attribution shown for exactly as long as the credited footage is on screen. */
export const SourceLabel: React.FC<{text: string; len: number}> = ({text, len}) => {
  const f = useCurrentFrame();
  const k = interpolate(f, [0, 7], [0, 1], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const o = interpolate(f, [len - 5, len], [1, 0], {extrapolateLeft: 'clamp'});
  return (
    <div style={{position: 'absolute', right: 44, bottom: 38, opacity: k * o, transform: `translateX(${(1 - k) * 24}px)`,
      display: 'flex', alignItems: 'center', gap: 12, padding: '9px 16px 9px 14px', background: 'rgba(8,5,12,.66)', borderLeft: `3px solid ${COLORS.gold}`,
      fontFamily: SANS, fontWeight: 500, fontSize: 23, color: 'rgba(255,255,255,.92)'}}>
      {text}
    </div>
  );
};
