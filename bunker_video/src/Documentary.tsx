import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {FPS, SCENES, SOURCES, TOTAL_FRAMES, Scene} from './data/timeline';
import {Clip} from './components/Clip';
import {Graphic} from './components/Graphics';
import {Flash, Grain, SourceLabel, Tag, Vignette} from './components/Overlays';

const fr = (s: number) => Math.round(s * FPS);
const FADE = 8;

const SceneView: React.FC<{scene: Scene; dur: number}> = ({scene, dur}) => {
  const f = useCurrentFrame();
  const o = scene.fx === 'fade' ? interpolate(f, [0, FADE], [0, 1], {extrapolateRight: 'clamp'}) : 1;
  return <AbsoluteFill style={{opacity: o}}>{scene.k === 'clip' ? <Clip scene={scene} dur={dur} /> : <Graphic scene={scene} />}</AbsoluteFill>;
};

/** Consecutive clip scenes from the same source share one label (no re-animation). */
const labelRuns = () => {
  const runs: {from: number; to: number; text: string}[] = [];
  for (const s of SCENES) {
    if (s.k !== 'clip' || !s.src) continue;
    const text = SOURCES[s.src].label;
    const last = runs[runs.length - 1];
    if (last && last.text === text && Math.abs(last.to - s.s) < 0.05) last.to = s.e;
    else runs.push({from: s.s, to: s.e, text});
  }
  return runs;
};

export const Documentary: React.FC = () => {
  const runs = labelRuns();
  const musicVol = (f: number) => {
    const t = f / FPS;
    if (t > 585) return interpolate(t, [585, 587, 593, 594.2], [0.12, 0.3, 0.3, 0]);
    if (t < 4) return 0.22;
    return 0.11;
  };
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {SCENES.map((s, idx) => {
        const from = fr(s.s);
        const dur = Math.max(1, fr(s.e) - from) + (SCENES[idx + 1]?.fx === 'fade' ? FADE : 0);
        return (
          <Sequence key={s.i} from={from} durationInFrames={dur} name={`${s.i} ${s.k === 'clip' ? s.src : s.g}`}>
            <SceneView scene={s} dur={dur} />
            {s.tag ? <Tag title={s.tag} sub={s.sub} durationInFrames={dur} /> : null}
            {s.fx === 'flash' ? <Flash /> : null}
          </Sequence>
        );
      })}
      {runs.map((r, i) => (
        <Sequence key={'l' + i} from={fr(r.from)} durationInFrames={Math.max(1, fr(r.to) - fr(r.from))} name={'src ' + r.text}>
          <SourceLabel text={r.text} durationInFrames={Math.max(1, fr(r.to) - fr(r.from))} />
        </Sequence>
      ))}
      <Vignette />
      <Grain />
      {/* original narration (enhanced) */}
      <Audio src={staticFile('audio/voice.m4a')} />
      {/* original synthesized score */}
      <Audio src={staticFile('audio/music.m4a')} volume={musicVol} />
      {SCENES.filter((s) => s.sfx).map((s) => (
        <Sequence key={'x' + s.i} from={Math.max(0, fr(s.s) - (s.sfx === 'riser' ? 80 : s.sfx!.startsWith('whoosh') ? 9 : 0))} durationInFrames={100}>
          <Audio src={staticFile(`audio/${s.sfx}.wav`)} volume={s.sfx === 'impact' ? 0.55 : s.sfx === 'tick' ? 0.25 : 0.32} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
export const DURATION = TOTAL_FRAMES;
