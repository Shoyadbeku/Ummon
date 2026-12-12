import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import {Background, Vignette} from './components/Background';
import {Grain} from './components/Grain';
import {SceneWrap, TR, Trans} from './components/SceneWrap';
import {IconShot} from './components/IconShot';
import {MapView} from './components/MapView';
import {Counter, Timeline, BigDate, Panels, ListShot} from './components/Data';
import {Statement, Split, TitleCard, ChapterTag, LowerThird, Flash, Spotlight, CTA} from './components/Extra';
import {HudFrame} from './components/Hud';
import {Subtitles} from './components/Subtitles';
import {loadFonts} from './fonts';
import timeline from './data/scene_timeline.json';
import subs from './data/subtitles.json';

loadFonts();

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Scene = any;

const Render: React.FC<{sc: Scene; dur: number}> = ({sc, dur}) => {
  const p = sc.props ?? {};
  switch (sc.kind) {
    case 'icon':
      return <IconShot dur={dur} {...p} />;
    case 'map':
      return <MapView {...p} />;
    case 'counter':
      return <Counter dur={dur} {...p} />;
    case 'timeline':
      return <Timeline dur={dur} {...p} />;
    case 'date':
      return <BigDate dur={dur} {...p} />;
    case 'panels':
      return <Panels dur={dur} {...p} />;
    case 'list':
      return <ListShot dur={dur} {...p} />;
    case 'statement':
      return <Statement dur={dur} {...p} />;
    case 'split':
      return <Split dur={dur} {...p} />;
    case 'title':
      return <TitleCard dur={dur} {...p} />;
    case 'cta':
      return <CTA dur={dur} {...p} />;
    case 'spot':
      return <Spotlight dur={dur} {...p} />;
    default:
      return null;
  }
};

export const Main: React.FC<{total: number}> = ({total}) => {
  const scenes: Scene[] = timeline.scenes;
  return (
    <AbsoluteFill style={{background: '#0b0f16'}}>
      <Background />
      {scenes.map((sc, i) => {
        const from = Math.round(sc.start * 30);
        const next = i < scenes.length - 1 ? Math.round(scenes[i + 1].start * 30) : total;
        const last = i === scenes.length - 1;
        const dur = Math.max(1, (last ? total : next + TR) - from);
        const tin: Trans = sc.tin ?? 'fade';
        const tout: Trans = last ? 'fade' : scenes[i + 1].tin === 'cut' ? 'cut' : (scenes[i + 1].tin as Trans) ?? 'fade';
        return (
          <Sequence key={i} from={from} durationInFrames={dur} name={`${sc.id} ${sc.kind}`}>
            <SceneWrap dur={dur} tin={i === 0 ? 'cut' : tin} tout={tout}>
              <Render sc={sc} dur={dur} />
              {sc.hud && <HudFrame label={sc.hud.label} right={sc.hud.right} />}
              {sc.lower && <LowerThird {...sc.lower} />}
            </SceneWrap>
            {sc.tin === 'flash' && <Flash />}
            {sc.chapter && <ChapterTag num={sc.chapter.num} text={sc.chapter.text} dur={Math.min(dur, 150)} />}
          </Sequence>
        );
      })}
      <Vignette />
      <Grain opacity={0.08} />
      {timeline.subtitles && <Subtitles subs={subs} />}
      <Audio src={staticFile('audio/mix.wav')} />
    </AbsoluteFill>
  );
};
