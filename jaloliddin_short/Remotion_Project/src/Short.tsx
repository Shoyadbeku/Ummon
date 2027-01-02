import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, random, staticFile, useCurrentFrame, getStaticFiles} from 'remotion';
import shots from './data/shots.json';
import {Clip, Credit, Defs, Flash, GOLD, INK, Layer, Matte, PAPER, RED, Shade, Slam, Tag, camera, cl, ease, f, pop} from './fx';
import {Backs, BoardScene, Comment, Count, Deep, Diary, Diploma, Doodles, Fire, Haha, Journal, Marquee, Neck, Note, Notes, Peak, Planes, Poem, Receipt, Road, Sheet, Songs, Split, Strings, Studio, Talk, TvScene, Vote, Weight, Years} from './story';

const G: Record<string, React.FC<{len: number}>> = {V_board: BoardScene, V_diary: Diary, V_count: Count, V_tv: TvScene, V_journal: Journal, V_planes: Planes, V_receipt: Receipt, V_road: Road, V_split: Split, V_neck: Neck, V_backs: Backs, V_diploma: Diploma, V_talk: Talk, V_notes: Sheet, V_haha: Haha, V_weight: Weight, V_poem: Poem, V_deep: Deep, V_songs: Songs, V_marquee: Marquee, V_years: Years, V_peak: Peak, V_string: Strings, V_fire: Fire, V_studio: Studio, V_vote: Vote};

/** Ism bosh ortida, odam oldinda */
const NameBehind: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const cam = camera('in', fr, len, 'c1');
  return <AbsoluteFill style={{background: INK}}><Clip id="c1" style={{transform: cam, filter: 'brightness(.35) saturate(1.4) blur(6px)'}} /><AbsoluteFill style={{background: `conic-gradient(from ${fr * 1.5}deg at 50% 45%, ${Array.from({length: 24}, (_, i) => `${i % 2 ? '#ffc83d33' : 'transparent'} ${i * 15}deg ${i * 15 + 15}deg`).join(',')})`}} /><Matte id="c1" style={{transform: cam, filter: 'drop-shadow(0 0 5px #fff6e6) drop-shadow(0 0 40px #ffc83d88)'}} /><Shade at={0} to={999} /><Slam t="JALOLIDDIN" at={f(10.72) - f(10.45)} to={999} y={1260} size={350} color={GOLD} from="big" step={0.4} /></AbsoluteFill>;
};
const Shot: React.FC<{s: (typeof shots)[0]; len: number}> = ({s, len}) => {
  const fr = useCurrentFrame(); const C = G[s.id];
  if (C) return <C len={len} />;
  if (s.id === 'c1') return <NameBehind len={len} />;
  if (s.id === 'n2') return <AbsoluteFill style={{background: '#020202'}}><Clip id="n2" style={{transform: `translateY(${250 - fr * 0.6}px) scale(${1 + fr * 0.001})`}} /></AbsoluteFill>;
  return <AbsoluteFill style={{background: INK}}><Clip id={s.id} style={{transform: camera(s.mv, fr, len, s.id)}} /></AbsoluteFill>;
};

/** Kechikkan soat: strelkalar 8:00 dan o'tib ketadi */
const Clock: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr >= to - at) return null;
  const s = pop(fr, 12, 220); const k = interpolate(fr, [2, 24], [0, 1], {...cl, easing: ease}); const m = k * 150;
  return <svg viewBox="-110 -110 220 220" width={430} style={{position: 'absolute', left: 590, top: 230, transform: `scale(${s}) rotate(${Math.sin(fr * 1.6) * 3}deg)`, filter: 'drop-shadow(0 30px 50px rgba(0,0,0,.6))'}}><circle r={104} fill={RED} /><circle r={90} fill={PAPER} /><path d={`M0 0 L0 -84 A84 84 0 0 1 ${Math.sin(m * Math.PI / 180) * 84} ${-Math.cos(m * Math.PI / 180) * 84}Z`} fill={`${RED}55`} />{Array.from({length: 12}, (_, i) => <line key={i} y1={-82} y2={i % 3 ? -74 : -66} transform={`rotate(${i * 30})`} stroke={INK} strokeWidth={i % 3 ? 4 : 8} />)}<line y2={-46} transform={`rotate(${240 + m / 12})`} stroke={INK} strokeWidth={12} strokeLinecap="round" /><line y2={-72} transform={`rotate(${m})`} stroke={RED} strokeWidth={8} strokeLinecap="round" /><circle r={9} fill={INK} /></svg>;
};
/** JAZO muhri → chizib tashlanadi */
const Jazo: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame(); if (fr < at || fr > to) return null;
  const s = pop(fr - at, 10, 300); const k = interpolate(fr, [f(4.0), f(4.2)], [0, 1], {...cl, easing: ease});
  return <div style={{position: 'absolute', left: 130, top: 1230, width: 820, height: 360, border: `22px solid ${RED}`, borderRadius: 34, boxSizing: 'border-box', background: '#fff6e6ee', fontFamily: 'Anton', fontSize: 290, lineHeight: '312px', textAlign: 'center', color: RED, letterSpacing: 10, transform: `rotate(-7deg) scale(${(2.2 - 1.2 * s) * (1 - k * 0.08)})`, opacity: Math.min(1, s * 2)}}>JAZO<div style={{position: 'absolute', left: -60, top: 130, width: 900 * k, height: 44, background: INK, borderRadius: 10, transform: 'rotate(-5deg)'}} /></div>;
};
const Eq: React.FC<{at: number; to: number; y: number; h?: number; c?: string}> = ({at, to, y, h = 260, c = GOLD}) => {
  const fr = useCurrentFrame(); if (fr < at || fr > to) return null; const k = interpolate(fr, [at, at + 8, to - 5, to], [0, 1, 1, 0], cl);
  return <div style={{position: 'absolute', left: 70, right: 70, top: y, height: h, display: 'flex', alignItems: 'center', gap: 10}}>{Array.from({length: 34}, (_, i) => <div key={i} style={{flex: 1, height: h * k * (0.12 + 0.88 * Math.abs(Math.sin(fr / 2.7 + i * 0.9) * Math.sin(i * 0.37 + fr / 9))), background: c, borderRadius: 8}} />)}</div>;
};
const Quote: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null; const s = pop(fr, 11, 200);
  return <div style={{position: 'absolute', left: 80, top: 1010, fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 620, lineHeight: 1, height: 330, color: GOLD, transform: `scale(${s}) translateY(${Math.sin(fr / 8) * 8}px)`, transformOrigin: 'left top', textShadow: '0 20px 60px #000'}}>“</div>;
};
const Pin: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null;
  const d = interpolate(fr, [0, 8], [-900, 0], {...cl, easing: ease}); const w = interpolate(fr, [6, 15], [0, 1], {...cl, easing: ease});
  return <><svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, width: '100%', height: '100%'}}><ellipse cx={540} cy={800} rx={40 + (fr % 18) * 9} ry={14 + (fr % 18) * 3} fill="none" stroke={RED} strokeWidth={8} opacity={fr > 7 ? 1 - (fr % 18) / 18 : 0} /><g transform={`translate(540 ${800 + d})`}><path d="M0 0 C-30 -70 -110 -120 -110 -210 A110 110 0 0 1 110 -210 C110 -120 30 -70 0 0Z" fill={RED} stroke="#fff" strokeWidth={10} /><circle cy={-210} r={42} fill="#fff" /></g></svg>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1190, textAlign: 'center', clipPath: `inset(0 ${(1 - w) * 50}%)`}}><div style={{fontFamily: 'Anton', fontSize: 190, lineHeight: 1.12, color: '#fff', textShadow: '0 10px 40px #000'}}>XALQLAR<br />DO‘STLIGI</div><div style={{display: 'inline-block', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 48, background: GOLD, color: INK, padding: '10px 28px', borderRadius: 10, marginTop: 14}}>SAN’AT SAROYI · TOSHKENT</div></div></>;
};
/** Sham bilan birga o'chadigan so'z */
const Out: React.FC = () => {
  const fr = useCurrentFrame(); const a = f(86.95), o = f(88.22), to = f(88.85); if (fr < a || fr >= to) return null;
  const on = fr < o; const fl = on ? 0.86 + random(`c${fr >> 1}`) * 0.14 : 0.13;
  return <><div style={{position: 'absolute', left: 0, right: 0, top: 250, textAlign: 'center', fontFamily: 'Anton', fontSize: 300, lineHeight: 1.1, color: on ? '#ffd98a' : '#8b8b95', opacity: Math.min(1, (fr - a) / 8) * (on ? fl : 0.35), textShadow: on ? '0 0 90px #ff8a1e' : undefined}}>ISHTIYOQ</div><Slam t="YO‘Q" at={o} to={to + 10} y={1250} size={430} color={RED} from="big" step={0.2} /></>;
};
const Look: React.FC = () => {
  const fr = useCurrentFrame();
  return <><AbsoluteFill style={{background: 'radial-gradient(75% 62% at 50% 48%, transparent 62%, rgba(5,2,10,.34) 100%)'}} /><svg width="100%" height="100%" viewBox="0 0 540 960" preserveAspectRatio="none" style={{position: 'absolute', inset: 0, opacity: 0.1, mixBlendMode: 'soft-light'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves={1} seed={fr % 9} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#gr)" /></svg></>;
};

const shakeAt = [0.42, 2.74, 5.3, 26.72, 32.4, 40.14, 46.9 + 0.27, 47.62, 48.12, 81.78, 91.46].map(f);
export const Short: React.FC = () => {
  const fr = useCurrentFrame(); let sx = 0, sy = 0;
  for (const a of shakeAt) if (fr >= a && fr < a + 11) {const d = (1 - (fr - a) / 11) ** 2 * 26; sx = (random(`sx${fr}`) - 0.5) * d; sy = (random(`sy${fr}`) - 0.5) * d;}
  const cur = shots.findIndex((s) => fr < s.e); const mix = getStaticFiles().some((x) => x.name === 'audio/mix.wav');
  return (
    <AbsoluteFill style={{background: INK, overflow: 'hidden'}}>
      <Defs />
      <AbsoluteFill style={{transform: `translate(${sx}px,${sy}px) scale(${sx ? 1.025 : 1})`}}>
        {shots.map((s, i) => Math.abs(i - cur) > 1 ? null : (
          <Sequence key={s.id} from={s.s} durationInFrames={s.e - s.s + (i < shots.length - 1 ? 14 : 0)}><Layer tr={s.tr} next={shots[i + 1]?.tr} len={s.e - s.s}><Shot s={s} len={s.e - s.s} /></Layer></Sequence>
        ))}
        {/* MAKTAB */}
        <Shade at={f(1.5)} to={f(2.58)} /><Clock at={f(1.5)} to={f(2.58)} /><Slam t="KECHIKSA" at={f(1.9)} to={f(2.58)} y={1330} size={330} color={PAPER} step={0.4} />
        <Shade at={f(2.66)} to={f(4.42)} a={0.45} /><Jazo at={f(2.74)} to={f(4.4)} />
        {/* BUGUN */}
        <Shade at={f(6.34)} to={f(8.2)} a={0.7} /><Slam t="BUGUN ESA" at={f(6.38)} to={f(7.5)} y={1290} size={330} color={GOLD} from="big" step={0.4} /><Slam t="O‘SHA QO‘SHIQLAR" at={f(7.54)} to={f(8.2)} y={1330} size={210} step={0.3} />
        {/* SHO'X */}
        <Shade at={f(13.2)} to={f(15.6)} /><Doodles at={f(13.55)} to={f(15.58)} /><Slam t="SHO‘X O‘QUVCHI" at={f(13.84)} to={f(15.58)} y={1260} size={260} color={GOLD} /><Tag t="TAN OLDI" at={f(15.1)} to={f(15.58)} y={1560} size={64} bg={PAPER} />
        <Shade at={f(22.3)} to={f(24.3)} /><Eq at={f(22.35)} to={f(24.25)} y={1480} h={230} /><Slam t="QO‘SHIQ AYTISH —" at={f(22.35)} to={f(24.25)} y={1030} size={200} step={0.4} /><Slam t="TALAB!" at={f(23.36)} to={f(24.25)} y={1220} size={300} color={GOLD} from="big" step={0.4} />
        {/* YO'L */}
        <Shade at={f(24.4)} to={f(25.7)} a={0.5} /><Slam t="KATTA SAHNAGA" at={f(24.94)} to={f(25.72)} y={1340} size={240} step={0.4} />
        <Shade at={f(30.5)} to={f(31.75)} /><Slam t="ODDIY" at={f(30.58)} to={f(31.75)} y={1130} size={230} step={0.4} /><Slam t="ISHCHIDAN" at={f(31.0)} to={f(31.75)} y={1370} size={300} color={GOLD} step={0.3} />
        <Shade at={f(31.8)} to={f(33.6)} /><Notes at={f(32.4)} y={1250} n={14} /><Slam t="ESTRADA" at={f(32.32)} to={f(33.58)} y={1110} size={250} step={0.4} /><Slam t="YULDUZIGACHA" at={f(32.98)} to={f(33.58)} y={1370} size={270} color={GOLD} from="big" step={0.2} />
        {/* JAVOB */}
        <Shade at={f(48.9)} to={f(51.1)} a={0.5} /><Slam t="KUTILMAGAN" at={f(49.6)} to={f(51.08)} y={1160} size={250} step={0.5} /><Slam t="JAVOB" at={f(50.36)} to={f(51.08)} y={1380} size={380} color={GOLD} from="big" step={0.4} />
        <Shade at={f(51.2)} to={f(53.2)} a={0.75} /><Slam t="G‘AYRAT" at={f(51.3)} to={f(53.2)} y={1120} size={260} /><Slam t="SHERALIYEV" at={f(52.16)} to={f(53.2)} y={1400} size={270} color={GOLD} step={0.5} /><Tag t="SHOIR" at={f(51.5)} to={f(53.2)} y={1000} size={60} bg={PAPER} />
        <Slam t="SHE’R" at={f(57.28)} to={f(58.42)} y={330} size={460} color="#2b1606" shadow={false} step={0.6} /><Tag t="YOZIB BERDI" at={f(57.66)} to={f(58.42)} y={820} size={72} bg={RED} color="#fff" />
        <Shade at={f(58.5)} to={f(60.36)} /><Eq at={f(58.55)} to={f(60.34)} y={1500} h={200} c={PAPER} /><Credit t="Kun.uz suhbatidan" at={f(58.6)} to={f(60.3)} />
        {/* MASHHUR */}
        <Shade at={f(67.15)} to={f(68.25)} /><Slam t="MASHHUR" at={f(67.84)} to={f(69.28)} y={1330} size={360} color={GOLD} from="big" step={0.1} /><Notes at={f(67.2)} y={1400} n={10} />
        <Shade at={f(71.7)} to={f(73.1)} a={0.75} /><Pin at={f(71.66)} to={f(73.12)} />
        <Shade at={f(73.2)} to={f(75.1)} /><Slam t="YAKKAXON" at={f(73.2)} to={f(75.08)} y={1180} size={310} step={0.6} /><Slam t="KONSERT" at={f(73.82)} to={f(75.08)} y={1430} size={290} color={GOLD} from="big" step={0.4} />
        {/* BOSHQA NARSA */}
        <Slam t="BOSHQA NARSANI" at={f(77.34)} to={f(78.5)} y={190} size={200} step={0.7} /><Slam t="TUSHUNDI" at={f(78.1)} to={f(78.5)} y={390} size={250} color={GOLD} step={0.1} />
        <Shade at={f(78.55)} to={f(79.95)} /><Quote at={f(78.66)} to={f(79.94)} /><Slam t="UNING SO‘ZLARI" at={f(78.7)} to={f(79.94)} y={1440} size={210} step={0.4} />
        <Out />
        <Shade at={f(92.1)} to={f(94)} a={0.5} /><Comment at={f(92.1)} />
      </AbsoluteFill>
      {shots.map((s) => (s.tr === 'flash' || s.tr === 'leak') ? <Flash key={s.id} at={s.s} kind={s.tr} /> : null)}
      <Look />
      {mix ? <Audio src={staticFile('audio/mix.wav')} /> : null}
    </AbsoluteFill>
  );
};
