import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import data from './data/timeline.json';
import type {Timeline} from './types';
import {loadFonts} from './theme';
import {ShotView, TRANS} from './components/ShotView';
import {SourceLabel} from './components/SourceLabel';
import {OverlayView} from './components/Overlays';
import {Captions} from './components/Captions';
import {FilmLook} from './components/FilmLook';

export const timeline = data as unknown as Timeline;
loadFonts();

export const Documentary: React.FC<{showSubtitles: boolean; withAudio: boolean}> = ({showSubtitles, withAudio}) => {
  const {fps, shots, overlays} = timeline;
  const F = (t: number) => Math.round(t * fps);
  return (
    <AbsoluteFill style={{backgroundColor: '#08060b'}}>
      {shots.map((s, i) => {
        const a = F(s.start), b = F(s.end); const next = shots[i + 1];
        // keep the outgoing shot underneath while the next one transitions in
        const hold = next && next.trans && !['cut', 'flash'].includes(next.trans) ? TRANS : 0;
        return <Sequence key={s.id} from={a} durationInFrames={b - a + hold} premountFor={15}><ShotView s={s} len={b - a} seed={i} /></Sequence>;
      })}
      <FilmLook letterbox={timeline.letterbox} flashes={timeline.flashes} />
      {overlays.map((o, i) => { const a = F(o.start), b = F(o.end);
        return <Sequence key={i} from={a} durationInFrames={b - a}><OverlayView o={o} len={b - a} /></Sequence>; })}
      {/* one label per continuous run of the same source, so it does not blink on every cut */}
      {runs(shots).map((r, i) => <Sequence key={i} from={F(r.start)} durationInFrames={F(r.end) - F(r.start)}><SourceLabel text={r.source} len={F(r.end) - F(r.start)} /></Sequence>)}
      {showSubtitles ? <Captions tl={timeline} /> : null}
      {withAudio ? <Audio src={staticFile('audio/mix.wav')} /> : null}
    </AbsoluteFill>
  );
};

const runs = (shots: Timeline['shots']) => {
  const r: {source: string; start: number; end: number}[] = [];
  for (const s of shots) { if (!s.source) continue; const l = r[r.length - 1];
    if (l && l.source === s.source && Math.abs(l.end - s.start) < 0.02) l.end = s.end; else r.push({source: s.source, start: s.start, end: s.end}); }
  return r;
};
