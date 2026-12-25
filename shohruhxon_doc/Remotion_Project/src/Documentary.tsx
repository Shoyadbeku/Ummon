import React from 'react';
import {AbsoluteFill, Easing, Sequence, interpolate, useCurrentFrame} from 'remotion';
import sb from './storyboard.json';
import {FPS} from './theme';
import {Footage, Fx} from './components/Media';
import {GRAPHICS, OVERLAYS} from './components/Graphics';
import {Flash, LowerThird, SourceLabel, Vignette} from './components/Overlays';

type Shot = {id: string; t0: number; t1: number; kind: 'video' | 'graphic'; src: string; fx: Fx; label: string; tr?: string; bg?: string; props?: Record<string, any>};
type Over = {t0: number; t1: number; comp: string; props: Record<string, any>};
const f = (t: number) => Math.round(t * FPS);

const Whip: React.FC<{on: boolean; children: React.ReactNode}> = ({on, children}) => {
  const frame = useCurrentFrame();
  const x = on ? interpolate(frame, [0, 9], [100, 0], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)}) : 0;
  return <AbsoluteFill style={{transform: x ? `translateX(${x}%)` : undefined, boxShadow: x ? '0 0 80px #000' : undefined}}>{children}</AbsoluteFill>;
};

export const Documentary: React.FC = () => {
  const shots = (sb as any).shots as Shot[];
  const overlays = (sb as any).overlays as Over[];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {shots.map((s, i) => {
        const from = f(s.t0);
        const hold = shots[i + 1]?.tr === 'whip' ? 9 : 0; // keep the outgoing shot under a whip
        const clip = `clips/${s.id}.mp4`;
        const G = GRAPHICS[s.src];
        return (
          <Sequence key={s.id} from={from} durationInFrames={Math.max(1, f(s.t1) - from + hold)} name={`${s.id} ${s.src}`}>
            <Whip on={s.tr === 'whip'}>
              {s.kind === 'video' ? <Footage src={clip} fx={s.fx} /> : <G {...(s.props || {})} bgClip={s.bg ? clip : undefined} />}
              <Vignette />
              {s.label ? <SourceLabel text={s.label} /> : null}
              {s.tr === 'flash' ? <Flash /> : null}
            </Whip>
          </Sequence>
        );
      })}
      {overlays.map((o, i) => {
        const O = o.comp === 'LT' ? null : OVERLAYS[o.comp];
        return (
          <Sequence key={`o${i}`} from={f(o.t0)} durationInFrames={f(o.t1) - f(o.t0)} name={`${o.comp}`}>
            {O ? <O {...o.props} /> : <LowerThird name={o.props.name} role={o.props.role} top={o.props.top} />}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
