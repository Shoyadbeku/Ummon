import React from 'react';
import {AbsoluteFill, Sequence, useCurrentFrame} from 'remotion';
import data from './data/shots.json';
import {Defs, Flash, INK, Layer, Slam, f, tlen, tw} from './fx';
import {KINDS, Shot} from './scenes';
const S = (data as any).shots as Shot[];
const Lbl: React.FC<{t: string}> = ({t}) => <div style={{position: 'absolute', left: 48, bottom: 32, fontFamily: 'Montserrat', fontWeight: 600, fontSize: 23, color: '#fff', background: 'rgba(8,6,14,.55)', padding: '6px 14px 7px', borderRadius: 7, maxWidth: 1500, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{t}</div>;
export const Film: React.FC = () => {
  const fr = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: INK}}>
      <Defs />
      {S.map((s, i) => {
        const a = f(s.t), len = f(s.e) - a, nx = S[i + 1], ov = nx ? tlen(nx.tr) : 0, K = KINDS[s.kind], T = (t: number) => f(t) - a;
        return <Sequence key={s.id} from={a} durationInFrames={len + ov} name={s.id + ' ' + s.kind} style={{zIndex: i}}><Layer tr={s.tr} next={nx?.tr} len={len}><K s={s} len={len} T={T} />{s.x.map((x, j) => <Slam key={j} t={x[0]} at={Math.max(2, T(x[1]))} x={x[2]} y={x[3]} size={x[4]} color={x[5]} from={j % 2 ? 'big' : 'up'} step={0.7} />)}</Layer></Sequence>;
      })}
      <AbsoluteFill style={{zIndex: 999}}>
        {S.map((s) => ['flash', 'leak'].includes(s.tr) ? <Flash key={s.id} at={f(s.t)} kind={s.tr} /> : null)}
        {S.map((s) => (s.label && fr >= f(s.t) + 2 && fr < f(s.e) + 2 ? <Lbl key={s.id} t={s.label} /> : null))}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
