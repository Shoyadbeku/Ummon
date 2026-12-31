import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, random, staticFile, useCurrentFrame, getStaticFiles} from 'remotion';
import shots from './data/shots.json';
import {Clip, Credit, Defs, Flash, GOLD, INK, Layer, Odo, PAPER, RED, Shade, Slam, Tag, camera, cl, ease, f} from './fx';
import {Behind, Comment} from './scenes';
import {Age, Art, Ask, Birth, Boy, Cal, Dip, Env, Fan, Fly, Hook, Hotel, Jig, Lang, Law, Left, Looks, Mil, Queen, Radio, Receipt, Rew, Rich, Split, Team, Vs, Wallet, Yes} from './dash';

const G: Record<string, React.FC<{len: number}>> = {V_hook: Hook, V_jig: Jig, V_age: Age, V_mil: Mil, V_birth: Birth, V_radio: Fan, V_lang: Lang, V_law: Law, V_fly: Fly, V_dip: Dip, V_hotel: Hotel, V_rew: Rew, V_600: Env, V_150: Left, V_team: Team, V_split: Split, V_ask: Ask, V_art: Art, V_yes: Yes, V_bill: Receipt, V_wallet: Wallet, V_cal: Cal, V_boy: Boy, V_vs: Vs, V_looks: Looks, V_queen: Queen, V_rich: Rich};

const Shot: React.FC<{s: (typeof shots)[0]; len: number}> = ({s, len}) => {
  const fr = useCurrentFrame();
  const C = G[s.id];
  if (C) return <C len={len} />;
  if (s.id === 'k1') return <Behind id="k1" word="MUNISA" size={360} y={205} color={GOLD} drop={18} at={1} />;
  if (s.id === 'i2') return <Behind id="i2" word="25" size={780} y={130} color={GOLD} drop={18} at={1} />;
  return <AbsoluteFill style={{background: INK}}><Clip id={s.id} style={{transform: camera(s.mv, fr, len, s.id)}} /></AbsoluteFill>;
};

/** Kesimlarda yo‘l chizig‘i yarqirab o‘tadi */
const Tick: React.FC<{at: number}> = ({at}) => {
  const fr = useCurrentFrame() - at; if (fr < -4 || fr > 6) return null;
  return <AbsoluteFill>{[260, 900, 1560].map((y, i) => <div key={i} style={{position: 'absolute', top: y, left: interpolate(fr, [-4, 6], [1200 + i * 90, -900]), width: 620, height: 14, background: '#fff3c4', transform: 'skewX(-35deg)', opacity: 0.75, filter: 'blur(3px)'}} />)}</AbsoluteFill>;
};
const Look: React.FC = () => {
  const fr = useCurrentFrame();
  return <><AbsoluteFill style={{background: 'radial-gradient(75% 62% at 50% 48%, transparent 62%, rgba(5,2,10,.34) 100%)'}} />
    <svg width="100%" height="100%" viewBox="0 0 540 960" preserveAspectRatio="none" style={{position: 'absolute', inset: 0, opacity: 0.1, mixBlendMode: 'soft-light'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves={1} seed={fr % 9} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#gr)" /></svg></>;
};

const shakeAt = [0.05, 2.18, 6.7, 24.32, 32.15, 46.1, 64.2, 73.5, 91.0, 99.3].map(f);
const SONGS: [number, string][] = [[f(14.5), 'KO‘ZLARIM YANA'], [f(16.12), 'AHA-OHO'], [f(17.15), 'HOLLYWOOD'], [f(18.15), 'SEKIN-ASTA'], [f(19.4), 'EY SAMO']];
export const Short: React.FC = () => {
  const fr = useCurrentFrame();
  let sx = 0, sy = 0;
  for (const a of shakeAt) if (fr >= a && fr < a + 10) {const d = (1 - (fr - a) / 10) ** 2 * 24; sx = (random(`sx${fr}`) - 0.5) * d; sy = (random(`sy${fr}`) - 0.5) * d;}
  const cur = shots.findIndex((s) => fr < s.e);
  const mix = getStaticFiles().some((x) => x.name === 'audio/mix.wav');
  const T = (p: {a: number; b: number; t: string; y?: number; size?: number; c?: string; from?: 'up' | 'down' | 'big' | 'left'}) => <Slam t={p.t} at={f(p.a)} to={f(p.b)} y={p.y ?? 1330} size={p.size ?? 270} color={p.c ?? PAPER} from={p.from ?? 'up'} step={0.5} />;
  return (
    <AbsoluteFill style={{background: INK, overflow: 'hidden'}}>
      <Defs />
      <AbsoluteFill style={{transform: `translate(${sx}px,${sy}px) scale(${sx ? 1.025 : 1})`}}>
        {shots.map((s, i) => Math.abs(i - cur) > 1 ? null : (
          <Sequence key={s.id} from={s.s} durationInFrames={s.e - s.s + (i < shots.length - 1 ? 14 : 0)}>
            <Layer tr={s.tr} next={shots[i + 1]?.tr} len={s.e - s.s}><Shot s={s} len={s.e - s.s} /></Layer>
          </Sequence>
        ))}
        <Shade at={f(1.32)} to={f(2.02)} a={0.45} /><T a={1.34} b={2.0} t="ODDIY" size={400} c={GOLD} y={1270} />
        <Shade at={f(7.3)} to={f(8.48)} /><T a={7.36} b={8.48} t="ISHLAB TOPDI" size={260} c={GOLD} />
        <Shade at={f(8.52)} to={f(9.82)} a={0.7} /><T a={9.05} b={9.82} t="RIZAYEVA" size={320} />
        <Shade at={f(13.02)} to={f(14.38)} /><T a={13.05} b={14.38} t="TOSHKENT" size={330} c={GOLD} y={1230} />
        <Shade at={f(14.4)} to={f(20.3)} a={0.5} /><Radio at={f(14.5)} to={f(20.4)} songs={SONGS} />
        <Shade at={f(25.1)} to={f(27.98)} /><T a={25.15} b={26.55} t="KO‘PCHILIK" size={270} /><T a={26.65} b={28} t="FAQAT" size={230} y={1040} /><T a={26.95} b={28} t="QO‘SHIQCHI?" size={270} c={GOLD} />
        <Shade at={f(30.02)} to={f(30.98)} /><T a={30.05} b={30.98} t="NUFUZLI" size={300} y={1190} /><T a={30.2} b={30.98} t="UNIVERSITET" size={260} y={1490} c={GOLD} />
        <Shade at={f(33.02)} to={f(35.9)} /><T a={33.02} b={34.18} t="MEHMONXONA" size={270} y={1200} /><T a={33.62} b={34.18} t="BIZNESI" size={270} y={1470} c={GOLD} /><T a={34.4} b={35.88} t="TURIZM" size={350} c={GOLD} />
        <Credit t="Illyustrativ kadr" at={f(33.1)} to={f(35.8)} />
        <Shade at={f(35.92)} to={f(37.28)} /><T a={35.95} b={37.28} t="BUGUN" size={400} />
        <Shade at={f(42.22)} to={f(43)} /><T a={42.35} b={42.98} t="TO‘YLARGA" size={300} />
        <Shade at={f(50.6)} to={f(51.93)} /><T a={50.65} b={51.93} t="YILLAR O‘TIB…" size={260} />
        <Shade at={f(56.3)} to={f(59.24)} a={0.7} /><T a={57.25} b={59.22} t="YOSHIMDA" size={300} />
        <Shade at={f(62.42)} to={f(63.98)} /><T a={62.8} b={63.98} t="ISHONCH BILAN" size={250} c={GOLD} />
        <Shade at={f(66.22)} to={f(67.85)} /><Odo n="2023" at={f(66.3)} to={f(67.84)} y={1120} size={380} dur={16} color={GOLD} />
        <Shade at={f(67.86)} to={f(71.33)} /><T a={68.0} b={69.58} t="1 000 000 $" size={300} c={GOLD} from="big" /><T a={69.7} b={71.33} t="“YIL TO‘YI”" size={320} />
        <Shade at={f(71.37)} to={f(72.7)} /><T a={71.42} b={72.68} t="BARCHA XARAJAT" size={240} />
        <Shade at={f(74.32)} to={f(77.8)} /><T a={74.34} b={76.18} t="KO‘YLAK" size={330} /><T a={76.3} b={77.78} t="PARDOZ" size={330} c={GOLD} />
        <Shade at={f(82.8)} to={f(84.65)} /><T a={82.95} b={84.63} t="ILK BOR ONA" size={280} />
        <Shade at={f(86.12)} to={f(88.03)} /><T a={86.4} b={88.02} t="O‘ZI HAQIDA" size={280} c={GOLD} />
        <Shade at={f(96.22)} to={f(98.3)} /><T a={96.25} b={98.28} t="SIZNINGCHA?" size={290} c={GOLD} />
        <Shade at={f(101.02)} to={f(102.4)} a={0.5} /><Comment at={f(101.03)} />
      </AbsoluteFill>
      {shots.map((s) => (s.tr === 'flash' || s.tr === 'leak') ? <Flash key={s.id} at={s.s} kind={s.tr} /> : null)}
      {shots.map((s) => s.tr === 'zoom' ? <Tick key={s.id} at={s.s} /> : null)}
      <Look />
      {mix ? <Audio src={staticFile('audio/mix.wav')} /> : null}
    </AbsoluteFill>
  );
};
