import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Subtitles} from './components/Subtitles';
import {Credits} from './Credits';
import {CUES} from './data/subtitles';
import {AUDIO_END, CREDITS_LEN, SCENES} from './data/timeline';

const FPS = 30;
const XF = 6; // crossfade frames

const Fade: React.FC<{children: React.ReactNode; first: boolean}> = ({children, first}) => {
  const f = useCurrentFrame();
  const o = first ? 1 : interpolate(f, [0, XF], [0, 1], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{opacity: o}}>{children}</AbsoluteFill>;
};

/** music level: ducked under speech, louder in pauses */
const speaking = (t: number) => CUES.some((c) => t >= c.s - 0.15 && t <= c.e + 0.2);
const musicVolume = (frame: number) => {
  const t = frame / FPS;
  if (t > AUDIO_END) return interpolate(t, [AUDIO_END, AUDIO_END + 1, AUDIO_END + CREDITS_LEN - 2, AUDIO_END + CREDITS_LEN], [0.12, 0.32, 0.32, 0], {extrapolateRight: 'clamp'});
  return speaking(t) ? 0.11 : 0.2;
};

export const Documentary: React.FC = () => {
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {SCENES.map((sc, i) => {
        const from = Math.round(sc.s * FPS);
        const dur = Math.round(sc.e * FPS) - from;
        return (
          <Sequence key={i} from={from} durationInFrames={dur + (i < SCENES.length - 1 ? XF : 0)} name={sc.name}>
            <Fade first={i === 0}>{sc.render(dur + XF, sc.s)}</Fade>
          </Sequence>
        );
      })}
      <Sequence from={Math.round(AUDIO_END * FPS)} durationInFrames={CREDITS_LEN * FPS} name="Credits">
        <Fade first={false}>
          <Credits dur={CREDITS_LEN * FPS} />
        </Fade>
      </Sequence>

      {/* original voice — never replaced */}
      <Audio src={staticFile('audio/voice.m4a')} volume={1} />
      <Audio src={staticFile('audio/score.m4a')} volume={musicVolume} />
      {SCENES.flatMap((sc) => sc.sfx ?? []).map((x, i) => (
        <Sequence key={`sfx${i}`} from={Math.round(x.at * FPS)} durationInFrames={4 * FPS} name={`sfx ${x.file}`}>
          <Audio src={staticFile(`audio/${x.file}.wav`)} volume={(x.vol ?? 0.5) * 0.45} />
        </Sequence>
      ))}

      <Subtitles />
    </AbsoluteFill>
  );
};
