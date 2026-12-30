import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, random, staticFile, useCurrentFrame, getStaticFiles} from 'remotion';
import shots from './data/shots.json';
import {Clip, Credit, Defs, Flash, GOLD, INK, Layer, Odo, PAPER, RED, Shade, Slam, Tag, camera, cl, ease, f} from './fx';
import {Behind, Comment} from './scenes';
import {Album, Asia, Birth, Book, Candle, Chart, Clock, ClothWipe, CrownScene, Empty, Europe, Lang, Loom, MapUz, Mirror, Money, Notes, Podium, Price, Queen, Route, Shock, Songs, StudentCard, Timeline, Toys, TvWall} from './silk';

const G: Record<string, React.FC<{len: number}>> = {V_loom: Loom, V_asia: Asia, V_crown: CrownScene, V_birth: Birth, V_map: MapUz, V_id: StudentCard, V_notes: Notes, V_album: Album, V_route: Route, V_podium: Podium, V_shock: Shock, V_lang: Lang, V_tv: TvWall, V_europe: Europe, V_chart: Chart, V_time: Timeline, V_queen: Queen, V_price: Price, V_candle: Candle, V_empty: Empty, V_toy: Toys, V_money: Money, V_clock: Clock, V_book: Book, V_mirror: Mirror, V_songs: Songs};

const Shot: React.FC<{s: (typeof shots)[0]; len: number}> = ({s, len}) => {
  const fr = useCurrentFrame();
  const C = G[s.id];
  if (C) return <C len={len} />;
  if (s.id === 'h1') return <Behind id="h1" word="OTA-ONASI" size={262} y={225} color={GOLD} drop={25} />;
  if (s.id === 'k1') return <Behind id="k1" word="YULDUZ" size={350} y={200} color={RED} drop={20} at={1} />;
  if (s.id === 'i3') return <Behind id="i3" word="ENG KATTA" size={265} y={215} color={PAPER} drop={24} at={1} />;
  return <AbsoluteFill style={{background: INK}}><Clip id={s.id} style={{transform: camera(s.mv, fr, len, s.id)}} /></AbsoluteFill>;
};

/** Pilladan tortilgan oltin ip uchta fabrika kadrini bog‘lab o‘tadi */
const Thread: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null;
  const k = interpolate(fr, [0, to - at - 8], [0, 1], cl); const w = Math.sin(fr / 6) * 26;
  return <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%'}}><path d={`M-30 1240 C 220 ${1000 + w} 380 ${1420 - w} 560 1160 S 860 ${860 + w} 1120 ${1010 - w}`} stroke={GOLD} strokeWidth={11} fill="none" pathLength={1} strokeDasharray={`${k * 1.15} 2`} style={{filter: 'drop-shadow(0 0 16px #ffb21e)'}} /></svg>;
};
const Look: React.FC = () => {
  const fr = useCurrentFrame();
  return <><AbsoluteFill style={{background: 'radial-gradient(75% 62% at 50% 48%, transparent 62%, rgba(5,2,10,.34) 100%)'}} />
    <svg width="100%" height="100%" viewBox="0 0 540 960" preserveAspectRatio="none" style={{position: 'absolute', inset: 0, opacity: 0.1, mixBlendMode: 'soft-light'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves={1} seed={fr % 9} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#gr)" /></svg></>;
};

const shakeAt = [0, 7.82, 12.02, 21.05, 26.95, 37.31, 42.25, 51.47, 65.72].map(f);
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
        {/* HOOK */}
        <Shade at={f(1.24)} to={f(3.2)} />
        <T a={1.24} b={2.1} t="IPAK" size={430} c={GOLD} from="big" y={1210} />
        <T a={2.12} b={3.2} t="FABRIKASI" size={300} />
        <Credit t="Marg‘ilon, 1990-yil arxivi" at={f(2.14)} to={f(3.18)} />
        {/* KIM */}
        <Shade at={f(9.0)} to={f(9.85)} /><T a={9.26} b={9.85} t="USMONOVA" size={290} y={1300} />
        <Shade at={f(14.1)} to={f(15.9)} /><T a={14.1} b={15.9} t="MARG‘ILON" size={300} y={1190} c={GOLD} />
        <Tag t="SHAHRIDA TUG‘ILGAN" at={f(14.98)} to={f(15.9)} y={1540} size={64} />
        <Shade at={f(16)} to={f(18.86)} a={0.7} /><Thread at={f(16.05)} to={f(18.9)} />
        <T a={16.28} b={17.18} t="OTA-ONASI" size={290} /><T a={17.24} b={18.03} t="IPAK" size={330} c={GOLD} /><T a={18.08} b={18.87} t="ISHLAGAN" size={290} />
        {/* YO‘L */}
        <Shade at={f(23.7)} to={f(25.9)} /><Odo n="1980" at={f(23.8)} to={f(25.9)} y={1130} size={330} dur={16} color={GOLD} />
        <Tag t="YILLAR OXIRI" at={f(24.75)} to={f(25.9)} y={1530} size={72} />
        <Shade at={f(28.4)} to={f(30)} pos="all" a={0.28} /><Odo n="1990" at={f(28.45)} to={f(30)} y={690} size={430} dur={20} />
        <Credit t="Olmaota, arxiv" at={f(28.5)} to={f(29.95)} />
        <Shade at={f(31.3)} to={f(33.7)} /><T a={31.3} b={32.28} t="OSIYO OVOZI" size={260} c={GOLD} />
        <Credit t="«Osiyo ovozi» arxiv yozuvi" at={f(31.4)} to={f(33.6)} />
        <T a={32.36} b={33.7} t="XALQARO" size={290} y={1190} /><T a={32.78} b={33.7} t="TANLOV" size={290} y={1470} c={GOLD} />
        <Shade at={f(35.6)} to={f(36.4)} /><T a={35.62} b={36.38} t="KEYIN ESA…" size={270} />
        {/* YEVROPA */}
        <Shade at={f(43.2)} to={f(44.3)} /><Credit t="Germaniya, 1993" at={f(43.25)} to={f(44.25)} /><T a={43.22} b={44.26} t="YEVROPADA" size={280} />
        <Shade at={f(49.2)} to={f(50.4)} /><T a={49.4} b={50.38} t="O‘RTA OSIYO" size={270} />
        {/* NARXI */}
        <Shade at={f(55.45)} to={f(56.9)} a={0.75} /><Credit t="1991-yil, arxiv" at={f(55.5)} to={f(56.85)} />
        <Shade at={f(60.9)} to={f(61.85)} /><T a={60.9} b={61.84} t="O‘SHA KUNI" size={280} /><Credit t="To‘y, 1989" at={f(60.95)} to={f(61.8)} />
        <Shade at={f(67.2)} to={f(68.45)} /><T a={67.44} b={68.45} t="HAYOTIDAGI" size={270} />
        <Shade at={f(68.5)} to={f(70.5)} /><T a={68.8} b={70.5} t="PUSHAYMON" size={290} y={1330} c={GOLD} from="big" />
        <Shade at={f(75)} to={f(76.2)} /><T a={75.05} b={76.22} t="SO‘ZLARIGA KO‘RA" size={240} />
        {/* TAQDIR */}
        <Shade at={f(78.95)} to={f(80.18)} a={0.5} /><T a={79.1} b={80.18} t="HAMMASI" size={262} y={1400} />
        <Shade at={f(80.25)} to={f(82.3)} a={0.45} pos="t" /><T a={80.25} b={82.2} t="ALLOH" size={380} y={230} c={GOLD} /><T a={80.75} b={82.2} t="AYTGANIDEK" size={250} y={610} />
        {/* CTA */}
        <Shade at={f(82.35)} to={f(83.07)} /><T a={82.4} b={83.06} t="SIZNINGCHA?" size={290} />
        <Shade at={f(86.05)} to={f(87.1)} a={0.5} /><Comment at={f(86.06)} />
      </AbsoluteFill>
      {shots.map((s) => (s.tr === 'flash' || s.tr === 'leak') ? <Flash key={s.id} at={s.s} kind={s.tr} /> : null)}
      {shots.map((s) => s.tr === 'cloth' ? <ClothWipe key={s.id} at={s.s} /> : null)}
      <Look />
      {mix ? <Audio src={staticFile('audio/mix.wav')} /> : null}
    </AbsoluteFill>
  );
};
