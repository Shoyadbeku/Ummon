import React from 'react';
import {AbsoluteFill, Easing, Sequence, interpolate, useCurrentFrame} from 'remotion';
import sb from './storyboard.json';
import {FPS} from './theme';
import {Footage, Photo, Fx} from './components/Media';
import {GRAPHICS} from './components/Graphics';
import {Flash, LowerThird, SourceLabel, Vignette} from './components/Overlays';

type Shot = {id: string; t0: number; t1: number; kind: 'video' | 'image' | 'graphic'; src: string; fx: Fx; fit?: 'cover' | 'contain' | 'blur'; label: string; tr?: string; bg?: string; props?: Record<string, any>};
const f = (t: number) => Math.round(t * FPS);

// Name captions appear exactly when the voice introduces the person.
const LOWER_THIRDS: {t0: number; t1: number; name: string; role?: string; top?: number}[] = [
  {t0: 44.9, t1: 47.0, name: 'ADOLF «ADI» DASSLER', role: 'Kenja uka · 1900–1978'},
  {t0: 97.8, t1: 100.5, name: 'JESSI OUENS', role: 'AQSH · Berlin, 1936'},
  {t0: 130.6, t1: 132.3, name: 'KÄTHE VA ADI DASSLER'},
  {t0: 270.9, t1: 272.8, name: 'GERMANIYA 3:2 VENGRIYA', role: 'Final · 1954-yil 4-iyul'},
  {t0: 296.0, t1: 298.2, name: 'PELE', role: 'Braziliya terma jamoasi'},
  {t0: 308.3, t1: 310.9, name: 'BRAZILIYA — PERU', role: 'Chorak final · 1970', top: 90},
  {t0: 342.7, t1: 344.7, name: 'FIL NAYT', role: "Bo'lajak Nike asoschisi · talabalik yillari"},
  {t0: 344.9, t1: 346.7, name: 'FIL NAYT', role: "O'ngdan ikkinchi · 1958"},
  {t0: 393.2, t1: 395.7, name: 'ADIDAS VA PUMA RAHBARLARI', role: 'Hersogenaurax · 2009'},
];

const Whip: React.FC<{on: boolean; children: React.ReactNode}> = ({on, children}) => {
  const frame = useCurrentFrame();
  const x = on ? interpolate(frame, [0, 9], [100, 0], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}) : 0;
  return <AbsoluteFill style={{transform: x ? `translateX(${x}%)` : undefined, boxShadow: x ? '0 0 80px #000' : undefined}}>{children}</AbsoluteFill>;
};

export const Documentary: React.FC = () => {
  const shots = (sb as any).shots as Shot[];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {shots.map((s, i) => {
        const from = f(s.t0);
        // hold the outgoing shot under a whip transition
        const hold = shots[i + 1]?.tr === 'whip' ? 9 : 0;
        const dur = Math.max(1, f(s.t1) - from + hold);
        const clip = `clips/${s.id}.mp4`;
        const G = GRAPHICS[s.src];
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur} name={`${s.id} ${s.kind}:${s.src}`}>
            <Whip on={s.tr === 'whip'}>
              {s.kind === 'video' ? <Footage src={clip} fx={s.fx} /> : null}
              {s.kind === 'image' ? <Photo name={s.src} fx={s.fx} fit={s.fit === 'cover' ? 'cover' : 'contain'} /> : null}
              {s.kind === 'graphic' ? <G {...(s.props || {})} bgClip={s.bg ? clip : undefined} /> : null}
              <Vignette />
              {s.label ? <SourceLabel text={s.label} /> : null}
              {s.src === 'YearCard' ? <Flash /> : null}
            </Whip>
          </Sequence>
        );
      })}
      {LOWER_THIRDS.map((l, i) => (
        <Sequence key={`lt${i}`} from={f(l.t0)} durationInFrames={f(l.t1) - f(l.t0)} name={`LT ${l.name}`}>
          <LowerThird name={l.name} role={l.role} top={l.top} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
