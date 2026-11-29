import React from 'react';
import {useCurrentFrame, interpolate} from 'remotion';
import {C, FONT_B} from './theme';
import {FPS, prog, outExpo} from './util';
import chunks from './generated/captions.json';

type Chunk = {s: number; e: number; w: {t: string; k: boolean}[]};
const list = chunks as Chunk[];

export const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  // binar emas, chiziqli qidiruv (512 ta) — arzon
  const c = list.find((x) => t >= x.s && t < x.e + 0.04);
  if (!c) return null;
  const lf = (t - c.s) * FPS;
  const p = interpolate(lf, [0, 5], [0, 1], {extrapolateRight: 'clamp'});
  const pop = 0.88 + 0.12 * outExpo(p);
  const n = c.w.length;
  return (
    <div style={{position: 'absolute', left: 160, right: 160, top: 850, height: 170, display: 'flex', justifyContent: 'center', alignItems: 'center'}}>
      <div style={{textAlign: 'center', transform: `scale(${pop})`, opacity: p, fontFamily: FONT_B, fontWeight: 800, fontSize: n === 1 ? 74 : 62, lineHeight: 1.12, textTransform: 'uppercase', letterSpacing: 1}}>
        {c.w.map((w, i) => (
          <span key={i} style={{color: w.k ? C.amber : '#fff', marginRight: 18, display: 'inline-block',
            WebkitTextStroke: '8px rgba(0,0,0,0.92)', paintOrder: 'stroke fill', textShadow: '0 8px 24px rgba(0,0,0,0.9)'}}>{w.t}</span>
        ))}
      </div>
    </div>
  );
};
