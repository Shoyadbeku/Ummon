import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import sb from './storyboard.json';
import {FPS} from './theme';
import {Footage, Photo, Fx} from './components/Media';
import {GRAPHICS} from './components/Graphics';
import {Flash, Grain, LowerThird, SourceLabel} from './components/Overlays';

type Shot = {id: string; t0: number; t1: number; kind: 'video' | 'image' | 'graphic'; src: string; fx?: Fx; fit?: 'cover' | 'contain'; label: string; props?: Record<string, any>};

const IMG: Record<string, [string, string]> = (sb as any).images;
const f = (t: number) => Math.round(t * FPS);

// Name captions, timed to when the person is named in the voice.
const LOWER_THIRDS: {t0: number; t1: number; name: string; role?: string}[] = [
  {t0: 15.4, t1: 19.2, name: "SHERALI JO'RAYEV", role: "O'zbekiston xalq artisti · 1947–2023"},
  {t0: 178.0, t1: 181.5, name: 'ERKIN VOHIDOV', role: "Shoir · \"O'zbegim\" she'ri muallifi"},
  {t0: 220.6, t1: 227.0, name: 'YELIZAVETA II', role: 'Buyuk Britaniya qirolichasi'},
  {t0: 247.0, t1: 250.3, name: 'SEVARA NAZARXON', role: 'Xonanda · 2019-yilgi konsert kadri'},
  {t0: 278.1, t1: 279.3, name: 'HOFIZ SHEROZIY'},
  {t0: 284.85, t1: 285.85, name: 'ERKIN VOHIDOV'},
  {t0: 286.0, t1: 288.9, name: 'USMON AZIM'},
  {t0: 303.7, t1: 306.1, name: 'JALOLIDDIN RUMIY'},
  {t0: 349.0, t1: 352.5, name: '"SHERALI VA OYBARCHIN"', role: "Musiqiy drama · 1989"},
  {t0: 358.7, t1: 362.7, name: "O'ZBEKFILM · TOJIKFILM · OZARBAYJONFILM", role: 'Hamkorlikda suratga olingan'},
  {t0: 367.5, t1: 372.9, name: 'SSENARIY', role: "Sherali Jo'rayev va Farhod Musajonov"},
  {t0: 434.4, t1: 444.2, name: '12.04.2022', role: "75 yillik yubiley · Prezident farmoni"},
  {t0: 457.0, t1: 462.7, name: 'MUHRIDDIN HOLIQOV', role: 'Shogirdi · arxiv, 1991'},
  {t0: 463.0, t1: 468.7, name: "SHOHJAHON VA ZOHIRSHOH JO'RAYEVLAR", role: "Hofizning o'g'illari"},
  {t0: 164.0, t1: 166.8, name: '2017', role: "Yana davlat televideniyesida"},
];

export const Documentary: React.FC = () => {
  const shots = (sb as any).shots as Shot[];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {shots.map((s) => {
        const from = f(s.t0);
        const dur = Math.max(1, f(s.t1) - from);
        const clip = `clips/${s.id}.mp4`;
        let body: React.ReactNode = null;
        if (s.kind === 'video') body = <Footage src={clip} fx={s.fx ?? 'in'} fit={s.fit ?? 'cover'} />;
        else if (s.kind === 'image') body = <Photo src={IMG[s.src][0]} fx={s.fx ?? 'in'} />;
        else {
          const G = GRAPHICS[s.src];
          const hasBg = !!s.props?.bg;
          body = G ? <G {...(s.props || {})} bgClip={hasBg ? clip : undefined} /> : null;
        }
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur} name={`${s.id} ${s.kind}:${s.src}`}>
            {body}
            {s.label ? <SourceLabel text={s.label} /> : null}
            {s.kind === 'graphic' && s.src === 'FactCard' ? <Flash /> : null}
          </Sequence>
        );
      })}
      {LOWER_THIRDS.map((l, i) => (
        <Sequence key={`lt${i}`} from={f(l.t0)} durationInFrames={f(l.t1) - f(l.t0)} name={`LT ${l.name}`}>
          <LowerThird name={l.name} role={l.role} />
        </Sequence>
      ))}
      <Grain />
      <Audio src={staticFile('audio/mix.wav')} />
    </AbsoluteFill>
  );
};
