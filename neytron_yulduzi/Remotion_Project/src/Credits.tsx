import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame} from 'remotion';
import {C, FONT, GraphicBG} from './components/core';
import {SOURCES} from './data/sources';
import {SCENES} from './data/timeline';

const used = Array.from(new Set(SCENES.flatMap((s) => s.media ?? [])));

export const Credits: React.FC<{dur: number}> = ({dur}) => {
  const f = useCurrentFrame();
  const films = Array.from(new Map(used.map((id) => SOURCES[id]).filter((s) => s.type === 'video').map((s) => [s.title, s])).values());
  const photos = used.map((id) => SOURCES[id]).filter((s) => s.type === 'photo');
  const y = interpolate(f, [20, dur - 10], [0, -1500], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const row = (a: string, b: string) => (
    <div style={{marginBottom: 18}}>
      <div style={{fontSize: 30, fontWeight: 800, color: C.ink}}>{a}</div>
      <div style={{fontSize: 22, color: C.dim}}>{b}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <GraphicBG tint="#12203a" />
      <div style={{position: 'absolute', left: 260, right: 260, top: 160, transform: `translateY(${y}px)`, fontFamily: FONT, textAlign: 'center'}}>
        <div style={{fontSize: 34, color: C.gold, letterSpacing: 6, fontWeight: 800}}>VIDEO MANBALARI · FOOTAGE SOURCES</div>
        <div style={{height: 50}} />
        {films.map((s) => row(s.title, `${s.author} · ${s.date} · ${s.platform} · ${s.license.split('(')[0].trim()}`))}
        <div style={{height: 40}} />
        <div style={{fontSize: 34, color: C.gold, letterSpacing: 6, fontWeight: 800}}>FOTOSURATLAR</div>
        <div style={{height: 30}} />
        {photos.map((s) => row(s.title, `${s.author} · ${s.license} · ${s.platform}`))}
        <div style={{height: 40}} />
        <div style={{fontSize: 34, color: C.gold, letterSpacing: 6, fontWeight: 800}}>ILMIY MANBALAR</div>
        <div style={{height: 30}} />
        {row('Clark L. va boshq. (2009)', 'Gambling near-misses enhance motivation to gamble and recruit win-related brain circuitry. Neuron 61(3):481–490')}
        {row('Dixon M. J. va boshq. (2010)', 'Losses disguised as wins in modern multi-line video slot machines. Addiction 105(10):1819–1824')}
        {row('Fiorillo C. D., Tobler P. N., Schultz W. (2003)', 'Discrete coding of reward probability and uncertainty by dopamine neurons. Science 299:1898–1902')}
        {row('Skinner B. F. (1957)', 'Schedules of Reinforcement (Ferster & Skinner)')}
        <div style={{height: 40}} />
        <div style={{fontSize: 26, color: C.dim}}>Grafikalar, animatsiyalar va musiqa — ushbu video uchun original holda yaratilgan.</div>
        <div style={{fontSize: 26, color: C.dim, marginTop: 8}}>Ovoz — muallifning original ovozi.</div>
      </div>
    </AbsoluteFill>
  );
};
