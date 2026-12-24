import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import scenesJson from './scenes.json';
import type {Scene} from './types';
import {FPS} from './theme';
import * as S from './scenes';

const View: React.FC<{s: Scene}> = ({s}) => {
  switch (s.k) {
    case 'clip': return <S.ClipScene s={s} />;
    case 'headline': return <S.HeadlineScene s={s} />;
    case 'ledger': return <S.LedgerScene s={s} />;
    case 'map': return <S.MapScene s={s} />;
    case 'chart': return <S.ChartScene s={s} />;
    case 'bars': return <S.BarsScene s={s} />;
    case 'big': return <S.BigScene s={s} />;
    case 'list': return <S.ListScene s={s} />;
    case 'flow': return <S.FlowScene s={s} />;
    case 'title': return <S.TitleScene s={s} />;
    case 'caves': return <S.CavesScene s={s} />;
    case 'credits': return <S.CreditsScene />;
  }
};
/** Grafikdan kadrga o'tishda qisqa yorug'lik; kadrdan kadrga toza kesim */
const Enter: React.FC<{soft: boolean; children: React.ReactNode}> = ({soft, children}) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={soft ? {filter: f < 7 ? `brightness(${interpolate(f, [0, 7], [1.9, 1])}) blur(${interpolate(f, [0, 7], [9, 0])}px)` : undefined} : undefined}>{children}</AbsoluteFill>;
};
export const Film: React.FC = () => {
  const all = scenesJson as unknown as Scene[];
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {all.map((s, i) => {
        const a = Math.round(s.t * FPS), b = Math.round(s.e * FPS); const prev = all[i - 1];
        return <Sequence key={i} from={a} durationInFrames={b - a} premountFor={0} name={`${s.k} ${s.note ?? ''}`}><Enter soft={!!prev && (prev.k === 'clip') !== (s.k === 'clip')}><View s={s} /></Enter></Sequence>;
      })}
      <Audio src={staticFile('mix.m4a')} />
    </AbsoluteFill>
  );
};
