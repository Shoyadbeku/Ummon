import React from 'react';
import {AbsoluteFill, Audio, Sequence, getStaticFiles, random, staticFile, useCurrentFrame} from 'remotion';
import shots from './data/shots.json';
import {Clip, Credit, Defs, Flash, GOLD, INK, Layer, Odo, PAPER, RED, Shade, Slam, Tag, camera, f} from './fx';
import {Behind, Born, Bubbles, Callout, Clap, Comment, Dip, Haha, Heart, Holly, HookFx, Key, Leader, Mics, Rec, Route, Scales, Slot, StarMask, Strip, Tv, Uz, Village, Walk, Wall, Waves} from './scenes';

const G: Record<string, React.FC<{len: number}>> = {V_leader: Leader, V_uz: Uz, V_born: Born, V_clap: Clap, V_strip: Strip, V_star: StarMask, V_wall: Wall, V_key: Key, V_route: Route, V_dip: Dip, V_tv: Tv, V_slot: Slot, V_holly: Holly, V_heart: Heart, V_village: Village, V_scales: Scales, V_walk: Walk};

const Shot: React.FC<{s: (typeof shots)[0]; len: number}> = ({s, len}) => {
  const fr = useCurrentFrame();
  const C = G[s.id];
  if (C) return <C len={len} />;
  if (s.id === 'n1') return <Behind id="n1" word="LUIZA" size={450} y={130} color={RED} drop={18} at={1} />;
  return <AbsoluteFill style={{background: INK}}><Clip id={s.id} style={{transform: camera(s.mv, fr, len, s.id)}} /></AbsoluteFill>;
};

const Look: React.FC = () => {
  const fr = useCurrentFrame();
  return <>
    <AbsoluteFill style={{background: 'radial-gradient(75% 62% at 50% 48%, transparent 62%, rgba(5,2,10,.34) 100%)'}} />
    <svg width="100%" height="100%" viewBox="0 0 540 960" preserveAspectRatio="none" style={{position: 'absolute', inset: 0, opacity: 0.1, mixBlendMode: 'soft-light'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves={1} seed={fr % 9} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#gr)" /></svg>
  </>;
};

const shakeAt = [0, 1.78, 6.3, 13.46, 21.24, 45.52, 48.2, 56.86, 66.1].map(f);
export const Short: React.FC = () => {
  const fr = useCurrentFrame();
  let sx = 0, sy = 0;
  for (const a of shakeAt) if (fr >= a && fr < a + 11) {const d = (1 - (fr - a) / 11) ** 2 * 26; sx = (random(`sx${fr}`) - 0.5) * d; sy = (random(`sy${fr}`) - 0.5) * d;}
  const cur = shots.findIndex((s) => fr < s.e);
  const mix = getStaticFiles().some((x) => x.name === 'audio/mix.wav');
  return (
    <AbsoluteFill style={{background: INK, overflow: 'hidden'}}>
      <Defs />
      <AbsoluteFill style={{transform: `translate(${sx}px,${sy}px) scale(${sx ? 1.025 : 1})`}}>
        {shots.map((s, i) => Math.abs(i - cur) > 1 ? null : (
          <Sequence key={s.id} from={s.s} durationInFrames={s.e - s.s + (i < shots.length - 1 ? 14 : 0)}>
            <Layer tr={s.tr} next={shots[i + 1]?.tr} len={s.e - s.s}><Shot s={s} len={s.e - s.s} /></Layer>
          </Sequence>
        ))}
        {/* HOOK */}
        <HookFx />
        <Shade at={0} to={f(1.38)} />
        <Slam t="KINOGA" at={-7} to={f(1.38)} y={1250} size={400} color={GOLD} from="big" step={0.5} />
        <Credit t="«Xazina» filmidan" at={f(2.5)} to={f(3.24)} />
        <Shade at={f(2.36)} to={f(3.24)} />
        <Slam t="KIRIB KELDI" at={f(2.4)} to={f(3.24)} y={1330} size={260} step={0.5} />
        <Shade at={f(3.3)} to={f(4.36)} />
        <Slam t="BUGUN" at={f(3.32)} to={f(4.36)} y={1290} size={360} color={GOLD} from="big" step={0.6} />
        {/* KIM */}
        <Shade at={f(6.32)} to={f(7.52)} />
        <Slam t="RASULOVA" at={f(6.82)} to={f(7.5)} y={1350} size={300} step={0.6} />
        <Shade at={f(10.86)} to={f(12.1)} />
        <Slam t="TOSHKENT" at={f(10.9)} to={f(12.1)} y={1290} size={290} step={0.6} />
        <Tag t="TUG‘ILGAN SHAHRI" at={f(11.3)} to={f(12.1)} y={1590} size={58} />
        <Shade at={f(16.38)} to={f(17.24)} />
        <Slam t="SHOU-BIZNES" at={f(16.36)} to={f(17.24)} y={1370} size={250} step={0.4} />
        {/* O MARYAM */}
        <Shade at={f(19.28)} to={f(21.24)} a={0.5} />
        <Odo n="2012" at={f(19.9)} to={f(21.24)} y={1180} size={430} color={GOLD} dur={18} />
        <Credit t="«O Maryam, Maryam», 2012" at={f(19.4)} to={f(23.2)} />
        <Shade at={f(21.26)} to={f(23.28)} />
        <Slam t="O, MARYAM," at={f(21.28)} to={f(23.28)} y={1240} size={270} step={0.5} />
        <Slam t="MARYAM" at={f(22.14)} to={f(23.28)} y={1480} size={210} color={RED} step={0.6} />
        {/* KOMEDIYA */}
        <Shade at={f(25.2)} to={f(28.7)} a={0.45} />
        <Slam t="KOMEDIYA" at={f(26.86)} to={f(27.8)} y={1330} size={300} color={GOLD} from="big" step={0.4} />
        <Haha at={f(26.5)} to={f(27.8)} pos={[[50, 1130, 170, -10], [640, 1090, 160, 8]]} />
        <Rec at={f(27.8)} to={f(28.7)} />
        <Credit t="«Qaysarginam 2» filmidan" at={f(25.3)} to={f(26.4)} />
        {/* QO‘SHIQ */}
        <Shade at={f(28.72)} to={f(30.52)} />
        <Waves at={f(28.74)} to={f(30.52)} />
        <Slam t="QO‘SHIQLAR HAM" at={f(29.02)} to={f(30.52)} y={1470} size={190} step={0.4} />
        {/* KIYEV */}
        <Shade at={f(37.02)} to={f(38.14)} />
        <Slam t="KIYEV" at={f(37.1)} to={f(38.14)} y={1290} size={380} color={GOLD} from="big" step={0.6} />
        <Shade at={f(38.16)} to={f(39.26)} pos="t" a={0.7} />
        <Callout at={f(38.2)} to={f(39.26)} x={520} y={1250} />
        <Credit t="Video: aerozond.com, CC BY" at={f(37.2)} to={f(39.2)} />
        {/* INDIGO */}
        <Shade at={f(41.24)} to={f(43.24)} />
        <Odo n="2017" at={f(41.24)} to={f(43.24)} y={1220} size={390} color={GOLD} dur={16} />
        <Shade at={f(45.54)} to={f(46.9)} />
        <Slam t="BOSHLOVCHI" at={f(45.56)} to={f(46.9)} y={1300} size={280} from="big" step={0.4} />
        <Tag t="«INDIGO»" at={f(45.6)} to={f(46.9)} y={1550} size={66} bg="#ff6a2a" color="#fff" />
        {/* JAVOBLAR */}
        <Bubbles at={f(46.96)} to={f(48.16)} />
        <Shade at={f(46.92)} to={f(50.02)} />
        <Slam t="JAVOBLARI" at={f(47.3)} to={f(48.16)} y={1340} size={270} step={0.4} />
        <Slam t="HAYRATDA!" at={f(48.72)} to={f(50.02)} y={1300} size={300} color={GOLD} from="big" step={0.5} />
        <Mics at={f(50.02)} to={f(51.6)} />
        {/* GOLLIVUD */}
        <Shade at={f(54.94)} to={f(56.24)} a={0.45} />
        <Haha at={f(55.4)} to={f(56.24)} pos={[[50, 780, 190, -12], [70, 1080, 150, 6], [430, 1330, 200, -7]]} />
        <Shade at={f(58.14)} to={f(59.32)} a={0.5} />
        {/* TURMUSH */}
        <Shade at={f(63.6)} to={f(65.12)} />
        <Slam t="TURMUSHGA" at={f(63.64)} to={f(65.12)} y={1270} size={270} step={0.5} />
        <Tag t="CHIQISHI MUMKIN" at={f(64.0)} to={f(65.12)} y={1530} size={64} />
        {/* SAVOL */}
        <Shade at={f(67.64)} to={f(68.84)} />
        <Slam t="SIZNINGCHA?" at={f(67.72)} to={f(68.84)} y={1330} size={260} color={GOLD} step={0.5} />
        <Shade at={f(72.1)} to={f(73.5)} a={0.5} />
        <Comment at={f(72.14)} />
      </AbsoluteFill>
      {shots.map((s) => (s.tr === 'flash' || s.tr === 'leak') ? <Flash key={s.id} at={s.s} kind={s.tr} /> : null)}
      <Look />
      {mix ? <Audio src={staticFile('audio/mix.wav')} /> : null}
    </AbsoluteFill>
  );
};
