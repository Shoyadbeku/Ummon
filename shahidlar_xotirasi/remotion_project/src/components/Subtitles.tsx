import React from 'react';
import {useCurrentFrame} from 'remotion';
import {BODY} from '../fonts';
import {prog} from '../anim';

export type Sub = {s: number; e: number; t: string};

export const Subtitles: React.FC<{subs: Sub[]}> = ({subs}) => {
  const f = useCurrentFrame();
  const t = f / 30;
  const cur = subs.find((s) => t >= s.s - 0.05 && t < s.e + 0.25);
  if (!cur) return null;
  const sf = Math.round(cur.s * 30);
  const ef = Math.round((cur.e + 0.25) * 30);
  const p = prog(f, sf - 2, 6) * (1 - prog(f, ef - 5, 5));
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 64, display: 'flex', justifyContent: 'center', opacity: p}}>
      <div
        style={{
          maxWidth: 1400,
          textAlign: 'center',
          fontFamily: BODY,
          fontWeight: 500,
          fontSize: 38,
          lineHeight: 1.3,
          color: '#f4f2ec',
          padding: '8px 22px',
          background: 'rgba(8,10,15,0.55)',
          borderRadius: 6,
          textShadow: '0 2px 6px rgba(0,0,0,0.6)',
        }}
      >
        {cur.t}
      </div>
    </div>
  );
};
