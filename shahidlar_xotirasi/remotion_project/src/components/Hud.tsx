import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C} from '../theme';
import {HEAD} from '../fonts';
import {prog} from '../anim';

// Documentary corner brackets + small tag (e.g. a date or place code).
export const HudFrame: React.FC<{label?: string; right?: string}> = ({label, right}) => {
  const f = useCurrentFrame();
  const p = prog(f, 2, 22);
  const L = 46 * p;
  const m = 56;
  const corner = (x: number, y: number, sx: number, sy: number) => (
    <path d={`M ${x} ${y + sy * L} L ${x} ${y} L ${x + sx * L} ${y}`} stroke={C.white} strokeOpacity={0.5} strokeWidth={2} fill="none" />
  );
  return (
    <AbsoluteFill style={{pointerEvents: 'none'}}>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {corner(m, m, 1, 1)}
        {corner(1920 - m, m, -1, 1)}
        {corner(m, 1080 - m, 1, -1)}
        {corner(1920 - m, 1080 - m, -1, -1)}
      </svg>
      {label && (
        <div
          style={{
            position: 'absolute',
            left: m + 28,
            top: m + 14,
            fontFamily: HEAD,
            fontSize: 22,
            letterSpacing: '0.3em',
            color: C.white,
            opacity: 0.65 * p,
            display: 'flex',
            alignItems: 'center',
            gap: 12,
          }}
        >
          <span style={{width: 10, height: 10, borderRadius: 5, background: C.red, opacity: Math.floor(f / 15) % 2 ? 1 : 0.35}} />
          {label}
        </div>
      )}
      {right && (
        <div
          style={{
            position: 'absolute',
            right: m + 28,
            top: m + 14,
            fontFamily: HEAD,
            fontSize: 22,
            letterSpacing: '0.3em',
            color: C.yellow,
            opacity: 0.8 * p,
          }}
        >
          {right}
        </div>
      )}
    </AbsoluteFill>
  );
};
