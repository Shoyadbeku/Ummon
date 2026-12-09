import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import timelineJson from './data/timeline.json';
import type {Timeline} from './types';
import {Shot} from './components/Shot';
import {KineticText} from './components/KineticText';
import {ChapterCard, EndCard, LowerThirdView, TitleCard} from './components/Titles';
import {FilmLook} from './components/FilmLook';
import {loadFonts} from './theme';

export const timeline = timelineJson as unknown as Timeline;

loadFonts();

const f = (sec: number, fps: number) => Math.round(sec * fps);

export const Documentary: React.FC = () => {
  const {fps} = useVideoConfig();
  const tl = timeline;
  const shots = tl.shots;

  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {/* ---------- picture: shots with transitions ---------- */}
      {shots.map((s, i) => {
        const tdIn = s.trans === 'cut' ? 0 : s.transDur ?? 0.8;
        const next = shots[i + 1];
        const tdOut = next ? (next.trans === 'cut' ? 0 : next.transDur ?? 0.8) : 0;
        const from = f(s.start - tdIn / 2, fps);
        const to = f(s.end + tdOut / 2, fps);
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} name={`shot ${i} ${s.img}`}>
            <Shot
              shot={s}
              index={i}
              lifeFrames={to - from}
              inFrames={f(tdIn, fps)}
              outFrames={f(tdOut, fps)}
              nextTrans={next ? next.trans : null}
            />
          </Sequence>
        );
      })}

      {/* ---------- graphics ---------- */}
      {tl.chapters.map((c, i) => (
        <Sequence key={`c${i}`} from={f(c.start, fps)} durationInFrames={f(c.end - c.start, fps)} name={`chapter ${c.num}`}>
          <ChapterCard c={c} />
        </Sequence>
      ))}
      {tl.lowerThirds.map((l, i) => (
        <Sequence key={`l${i}`} from={f(l.start, fps)} durationInFrames={f(l.end - l.start, fps)} name={`lower third ${i}`}>
          <LowerThirdView l={l} />
        </Sequence>
      ))}
      {tl.kinetic.map((k, i) => (
        <Sequence key={`k${i}`} from={f(k.start, fps)} durationInFrames={f(k.end - k.start, fps)} name={`text ${k.text}`}>
          <KineticText k={k} />
        </Sequence>
      ))}
      <Sequence from={f(tl.title.start, fps)} durationInFrames={f(tl.title.end - tl.title.start, fps)} name="title">
        <TitleCard text={tl.title.text} sub={tl.title.sub} kicker={tl.title.kicker} dur={tl.title.end - tl.title.start} />
      </Sequence>
      <Sequence from={f(tl.ending.start, fps)} durationInFrames={f(tl.ending.end - tl.ending.start, fps)} name="ending">
        <EndCard text={tl.ending.text} sub={tl.ending.sub} dur={tl.ending.end - tl.ending.start} />
      </Sequence>

      <FilmLook letterbox={tl.letterbox} flashes={tl.flashes} />



      {/* ---------- sound: pre-mixed (voice + ducked score + sfx), see audio/mix.py ---------- */}
      <Audio src={staticFile(tl.audio)} />
    </AbsoluteFill>
  );
};
