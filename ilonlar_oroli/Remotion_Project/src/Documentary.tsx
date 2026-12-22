import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import {FPS, SHOTS, fr} from './types';
import {Flash, Picture, SourceLabel, Stamp, Tag, Vignette} from './components/Overlays';
import {Graphic, SeaOverlay} from './components/Graphics';

/** Neighbouring shots with the same credit share one steady label. */
const labelRuns = () => {
  const r: {s: number; e: number; t: string}[] = [];
  for (const s of SHOTS) {
    if (!s.label || s.g === 'credits') continue;
    const l = r[r.length - 1];
    if (l && l.t === s.label && Math.abs(l.e - s.s) < 0.05) l.e = s.e; else r.push({s: s.s, e: s.e, t: s.label});
  }
  return r;
};
export const Documentary: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    {SHOTS.map((s) => {
      const from = fr(s.s), dur = fr(s.e) - from;
      return (
        <Sequence key={s.i} from={from} durationInFrames={dur} name={`${s.i} ${s.g ?? s.src ?? s.file}`}>
          {s.k === 'g' ? <Graphic shot={s} /> : <><Picture shot={s} file={s.k === 'm' ? s.file + '.mp4' : s.file!} geo={s.k === 'm'} /><Vignette /></>}
          {s.overlay === 'sea' ? <SeaOverlay /> : null}
          {s.tag ? <Tag title={s.tag} sub={s.sub} dur={dur} /> : null}
          {s.stamp ? <Stamp text={s.stamp} at={Math.round((s.stampAt! - s.s) * FPS)} /> : null}
          {s.fx === 'flash' ? <Flash /> : null}
        </Sequence>
      );
    })}
    {labelRuns().map((r, i) => <Sequence key={'l' + i} from={fr(r.s)} durationInFrames={fr(r.e) - fr(r.s)} name={r.t}><SourceLabel text={r.t} dur={fr(r.e) - fr(r.s)} /></Sequence>)}
    {/* cleaned original narration + original score + SFX, pre-mixed by tools/audio.py */}
    <Audio src={staticFile('audio/mix.m4a')} />
  </AbsoluteFill>
);
