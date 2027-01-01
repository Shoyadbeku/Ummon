import React from 'react';
import {AbsoluteFill, Audio, Sequence, getStaticFiles, random, staticFile, useCurrentFrame} from 'remotion';
import shots from './data/shots.json';
import {Clip, Credit, Defs, Flash, GOLD, INK, Layer, RED, Shade, Slam, Tag, camera, f} from './fx';
import {Air, Asia, Award, Board, BookMic, Born, Cake, Comment, Curtain, Dial, Empty, Fergana, Gossip, Lang, Laugh, Leave, Mute, NameFlap, Neon, Phone, Pile, Player, Polar, Route, Says, Seven, Shock, StarMask, Static, Suitcase, Tape, Tear, Train, Veil, Vinyl, Waves, Y2005, Y2020, YesNo} from './scenes';

const G: Record<string, React.FC<{len: number}>> = {V_dial: Dial, V_tear: Tear, V_mute: Mute, V_flap: NameFlap, V_born: Born, V_ferg: Fergana, V_cake: Cake, V_suit: Suitcase, V_route: Route, V_seven: Seven, V_train: Train, V_lang: Lang, V_says: Says, V_board: Board, V_pile: Pile, V_mic: BookMic, V_polar: Polar, V_tape: Tape, V_static: Static, V_air: Air, V_leave: Leave, V_gossip: Gossip, V_shock: Shock, V_phone: Phone, V_laugh: Laugh, V_neon: Neon, V_curtain: Curtain, V_2005: Y2005, V_vinyl: Vinyl, V_award: Award, V_star: StarMask, V_asia: Asia, V_player: Player, V_2020: Y2020, V_veil: Veil, V_empty: Empty, V_yesno: YesNo};

const Shot: React.FC<{s: (typeof shots)[0]; len: number}> = ({s, len}) => {
  const fr = useCurrentFrame();
  const C = G[s.id];
  if (C) return <C len={len} />;
  return <AbsoluteFill style={{background: INK}}><Clip id={s.id} style={{transform: camera(s.mv, fr, len, s.id)}} /></AbsoluteFill>;
};

const Look: React.FC = () => {
  const fr = useCurrentFrame();
  return <>
    <AbsoluteFill style={{background: 'radial-gradient(75% 62% at 50% 48%, transparent 62%, rgba(5,2,10,.34) 100%)'}} />
    <svg width="100%" height="100%" viewBox="0 0 540 960" preserveAspectRatio="none" style={{position: 'absolute', inset: 0, opacity: 0.1, mixBlendMode: 'soft-light'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves={1} seed={fr % 9} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#gr)" /></svg>
  </>;
};

const shakeAt = [0, 0.9, 4.1, 8.1, 10.9, 20.72, 46.98, 55.97, 58.0, 69.4, 73.3, 90.3].map(f);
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
        <Shade at={f(1.6)} to={f(3.6)} />
        <Waves at={f(1.6)} to={f(3.6)} y={1130} />
        <Slam t="O‘ZI HAQIDA" at={f(1.62)} to={f(3.6)} y={1330} size={270} color={GOLD} from="big" step={0.4} />
        <Credit t="«Jonim» guruhi davri" at={f(2.0)} to={f(3.5)} />
        {/* BOLALIK */}
        <Shade at={f(27.16)} to={f(28.6)} />
        <Slam t="TOSHKENTGA" at={f(27.3)} to={f(28.6)} y={1340} size={270} step={0.4} />
        <Shade at={f(33.12)} to={f(34.3)} />
        <Slam t="OILASI" at={f(33.3)} to={f(34.3)} y={1330} size={330} color={GOLD} step={0.5} />
        <Shade at={f(36.7)} to={f(37.74)} />
        <Slam t="OTA-ONASI" at={f(36.72)} to={f(37.74)} y={1340} size={290} step={0.4} />
        <Shade at={f(44.2)} to={f(45.76)} />
        <Slam t="SAN’ATGA" at={f(44.24)} to={f(45.76)} y={1310} size={330} color={GOLD} from="big" step={0.4} />
        <Credit t="«Jonim» guruhi arxividan" at={f(44.4)} to={f(45.7)} />
        {/* VOQEA */}
        <Shade at={f(48.9)} to={f(50)} />
        <Slam t="RADIOGA" at={f(49.3)} to={f(50)} y={1340} size={320} step={0.4} />
        <Shade at={f(52.36)} to={f(53.94)} />
        <Slam t="YAKKAXON" at={f(52.36)} to={f(53.94)} y={1300} size={320} color={GOLD} from="big" step={0.4} />
        <Credit t="Konsert, 2001" at={f(52.6)} to={f(53.9)} />
        {/* KATTA SAHNA */}
        <Shade at={f(64.64)} to={f(66.2)} />
        <Slam t="KATTA" at={f(64.64)} to={f(66.2)} y={1120} size={300} step={0.5} />
        <Slam t="SAHNAGA" at={f(65.12)} to={f(66.2)} y={1460} size={280} color={GOLD} from="big" step={0.4} />
        <Credit t="Konsert, 2004" at={f(64.8)} to={f(66.1)} />
        <Credit t="«Tarona 2005» marosimi" at={f(69.5)} to={f(70.8)} />
        <Shade at={f(70.9)} to={f(72.02)} a={0.45} />
        <Tag t="SHUNDAN KEYIN..." at={f(71.0)} to={f(72.02)} y={1480} size={80} />
        <Shade at={f(73.68)} to={f(74.82)} />
        <Slam t="DAVRI BOSHLANDI" at={f(73.9)} to={f(74.82)} y={1380} size={240} step={0.3} />
        <Shade at={f(78.88)} to={f(79.94)} />
        <Slam t="MASHHUR!" at={f(78.9)} to={f(79.94)} y={1320} size={340} color={GOLD} from="big" step={0.4} />
        <Shade at={f(79.96)} to={f(81.28)} />
        <Tag t="ENG QIZIG‘I..." at={f(80.05)} to={f(81.28)} y={1440} size={96} bg={RED} color="#fff" rot={-2} />
        {/* SAVOL */}
        <Shade at={f(88.54)} to={f(89.74)} />
        <Slam t="SIZNINGCHA?" at={f(88.56)} to={f(89.74)} y={1330} size={280} color={GOLD} step={0.4} />
        <Shade at={f(91.18)} to={f(92.6)} a={0.5} />
        <Comment at={f(91.18)} />
      </AbsoluteFill>
      {shots.map((s) => (s.tr === 'flash' || s.tr === 'leak') ? <Flash key={s.id} at={s.s} kind={s.tr} /> : null)}
      <Look />
      {mix ? <Audio src={staticFile('audio/mix.wav')} /> : null}
    </AbsoluteFill>
  );
};
