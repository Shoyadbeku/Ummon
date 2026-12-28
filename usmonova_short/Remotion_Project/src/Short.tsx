import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, random, spring, staticFile, useCurrentFrame, getStaticFiles} from 'remotion';
import shots from './data/shots.json';
import {Clip, Credit, Defs, Flash, GOLD, INK, Layer, Odo, PAPER, RED, Shade, Slam, Tag, camera, cl, ease, f, pop} from './fx';
import {Behind, Comment, Globe, Kaseta, Mahalla, Phone, Tv} from './scenes';
import {Alone, Asia, Cake, Calendar, Cracks, Dresses, Duel, Flap, HookFx, Loop, Medal, Plate, Quote, Scales, Sign, Steps, Ticket, Tree1, Tree5, UkMini, Waves, Weight} from './story';

const G: Record<string, React.FC<{len: number}>> = {G_mahalla: Mahalla, G_kaset: Kaseta, G_tv: Tv, G_map: Globe, G_phone: Phone, V_asia: Asia, V_alone: Alone, V_plate: Plate, V_medal: Medal, V_tree1: Tree1, V_cake: Cake, V_weight: Weight, V_ticket: Ticket, V_loop: Loop, V_scales: Scales, V_steps: Steps, V_tree5: Tree5, V_dresses: Dresses, V_duel: Duel};

const Shot: React.FC<{s: (typeof shots)[0]; len: number}> = ({s, len}) => {
  const fr = useCurrentFrame();
  const C = G[s.id];
  if (C) return <C len={len} />;
  if (s.id === 'h1') return <Behind id="h1" word="ONASI" size={455} y={120} color={GOLD} drop={17} />;
  if (s.id === 'k1') return <Behind id="k1" word="NILUFAR" size={330} y={150} color={RED} drop={19} at={1} />;
  return <AbsoluteFill style={{background: INK}}><Clip id={s.id} style={{transform: camera(s.mv, fr, len, s.id)}} /></AbsoluteFill>;
};

/** Tasdiqlangan ism kartasi (original dizayn, hujjat nusxasi emas) */
const NameCard: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at;
  if (fr < 0 || fr > to - at) return null;
  const s = pop(fr, 14, 150);
  const o = interpolate(fr, [to - at - 5, to - at], [1, 0], cl);
  const a = 'Nilufar'.slice(0, Math.max(0, Math.floor((fr - f(0.62)) * 0.55)));
  const b = 'Hakimova'.slice(0, Math.max(0, Math.floor((fr - f(1.4)) * 0.7)));
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1100, opacity: o, transform: `translateY(${(1 - s) * 500}px) rotate(${-2 + (1 - s) * 8}deg)`, background: PAPER, borderRadius: 34, padding: '44px 54px 52px', boxShadow: '0 40px 90px rgba(0,0,0,.6)'}}>
      <div style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: 36, letterSpacing: 2, color: RED}}>TUG‘ILGANDAGI ISMI</div>
      <div style={{height: 5, background: INK, margin: '18px 0 20px', transform: `scaleX(${Math.min(1, s)})`, transformOrigin: 'left'}} />
      <div style={{fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 104, lineHeight: 1.12, color: INK, minHeight: 116}}>{a}</div>
      <div style={{fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 138, lineHeight: 1.12, color: INK, minHeight: 154}}><span style={{background: `linear-gradient(${GOLD},${GOLD}) no-repeat 0 82%/${interpolate(fr, [f(1.95), f(2.25)], [0, 100], cl)}% 34%`}}>{b}</span></div>
    </div>
  );
};

/** Xatolar → chizib tashlash */
const Strike: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame();
  const k = interpolate(fr, [at + 18, at + 27], [0, 1], {...cl, easing: ease});
  if (fr < at || fr > to) return null;
  return <><Slam t="XATOLARI" at={at} to={to} y={1180} size={250} from="left" /><div style={{position: 'absolute', left: 110, top: 1305, width: 860 * k, height: 30, background: RED, transform: 'rotate(-4deg)', borderRadius: 8, boxShadow: `0 0 40px ${RED}`, opacity: fr > to - 4 ? 0 : 1}} /></>;
};

const Kids: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame();
  if (fr < at || fr > to) return null;
  return <div style={{position: 'absolute', left: 0, right: 0, top: 1545, display: 'flex', justifyContent: 'center', gap: 22}}>{[0, 1, 2, 3, 4].map((i) => {const s = pop(fr - at - i * 4, 9); return <svg key={i} viewBox="0 0 40 60" width={104} style={{transform: `translateY(${(1 - s) * 120}px) scale(${s})`}}><circle cx={20} cy={13} r={11} fill={i % 2 ? GOLD : '#fff'} /><path d="M4 58 C4 22 36 22 36 58Z" fill={i % 2 ? GOLD : '#fff'} /></svg>;})}</div>;
};

const Star: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame();
  if (fr < at || fr > to) return null;
  return <AbsoluteFill>{Array.from({length: 16}, (_, i) => {const a = (i / 16) * 6.283 + random(`a${i}`); const t = Math.min(1, (fr - at) / 26); const d = ease(t) * (420 + random(`d${i}`) * 420); return <svg key={i} viewBox="-10 -10 20 20" width={34 + random(`q${i}`) * 60} style={{position: 'absolute', left: 540 + Math.cos(a) * d - 30, top: 1380 + Math.sin(a) * d * 0.8 - 30, opacity: 1 - t, transform: `rotate(${fr * 9}deg)`}}><path d="M0 -10 L2.4 -3 L10 -3 L4 1.6 L6.2 9 L0 4.6 L-6.2 9 L-4 1.6 L-10 -3 L-2.4 -3Z" fill={GOLD} /></svg>;})}</AbsoluteFill>;
};

const Pin: React.FC<{t: string; sub: string; at: number; to: number; x: number; y: number}> = ({t, sub, at, to, x, y}) => {
  const fr = useCurrentFrame() - at;
  if (fr < 0 || fr > to - at) return null;
  const k = interpolate(fr, [0, 8], [0, 1], {...cl, easing: ease});
  const w = interpolate(fr, [5, 15], [0, 1], {...cl, easing: ease});
  return (
    <>
      <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%'}}><circle cx={x} cy={y} r={16} fill={GOLD} /><circle cx={x} cy={y} r={16 + (fr % 18) * 3.4} stroke={GOLD} strokeWidth={5} fill="none" opacity={1 - (fr % 18) / 18} /><polyline points={`${x},${y} ${x - 90},1290 120,1290`} fill="none" stroke={GOLD} strokeWidth={6} pathLength={1} strokeDasharray={`${k} 2`} /></svg>
      <div style={{position: 'absolute', left: 90, top: 1310, clipPath: `inset(0 ${(1 - w) * 100}% 0 0)`}}>
        <div style={{fontFamily: 'Anton', fontSize: 172, lineHeight: 1.05, color: '#fff', textShadow: '0 10px 40px rgba(0,0,0,.7)'}}>{t}</div>
        <div style={{display: 'inline-block', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 46, background: GOLD, color: INK, padding: '8px 24px 10px', borderRadius: 8, marginTop: 8}}>{sub}</div>
      </div>
    </>
  );
};

const Look: React.FC = () => {
  const fr = useCurrentFrame();
  return (
    <>
      <AbsoluteFill style={{background: 'radial-gradient(75% 62% at 50% 48%, transparent 62%, rgba(5,2,10,.34) 100%)'}} />
      <svg width="100%" height="100%" viewBox="0 0 540 960" preserveAspectRatio="none" style={{position: 'absolute', inset: 0, opacity: 0.1, mixBlendMode: 'soft-light'}}><filter id="gr"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves={1} seed={fr % 9} /><feColorMatrix type="saturate" values="0" /></filter><rect width="100%" height="100%" filter="url(#gr)" /></svg>
    </>
  );
};

const shakeAt = [0, 3.35, 52.64, 59.3, 64.86, 74.82].map(f);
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
        <Shade at={f(1.88)} to={f(3.33)} />
        <Tag t="MASHHUR" at={f(1.9)} to={f(3.33)} y={1130} size={70} rot={-3} />
        <Slam t="YULDUZ" at={f(2.34)} to={f(3.33)} y={1240} size={340} color={GOLD} from="big" step={0.8} />
        <Star at={f(2.44)} to={f(3.33)} />
        {/* KIM */}
        <Shade at={f(8.1)} to={f(9.6)} />
        <Slam t="USMONOVA" at={f(8.72)} to={f(9.55)} y={1330} size={250} step={0.7} />
        <Shade at={f(11.1)} to={f(12.2)} />
        <Slam t="YULDUZ USMONOVA" at={f(11.08)} to={f(12.2)} y={1400} size={170} step={0.5} />
        {/* 1987 */}
        <Shade at={f(14.15)} to={f(16.95)} pos="all" a={0.3} />
        <Odo n="1987" at={f(14.2)} to={f(16.95)} y={420} size={470} />
        <Calendar at={f(15.0)} to={f(16.98)} />
        <Slam t="TUG‘ILGAN" at={f(17.02)} to={f(17.74)} y={1330} size={250} step={0.5} />
        <NameCard at={f(18.55)} to={f(20.98)} />
        {/* DUET */}
        <Shade at={f(23.25)} to={f(27.1)} />
        <Waves at={f(23.35)} mid={f(25.1)} to={f(25.72)} />
        <Slam t="DUET" at={f(25.14)} to={f(25.72)} y={1130} size={400} from="big" step={0.5} />
        <Slam t="ILK QO‘SHIG‘I" at={f(26.2)} to={f(27.1)} y={1330} size={215} step={0.5} />
        <Credit t="Asl duet klipidan" at={f(23.4)} to={f(27.0)} />
        <Shade at={f(35.5)} to={f(38.6)} a={0.5} />
        <Slam t="BOLALIGIDA" at={f(35.55)} to={f(37.05)} y={1360} size={215} color={GOLD} step={0.7} />
        <Slam t="QO‘SHNILARNIKIDA" at={f(37.45)} to={f(38.52)} y={1400} size={165} step={0.4} />
        <Credit t="«Onam» klipidan sahna" at={f(37.45)} to={f(38.5)} />
        {/* BRITANIYA */}
        <Shade at={f(43.8)} to={f(47.7)} a={0.55} />
        <UkMini at={f(43.95)} mid={f(45.7)} to={f(47.7)} />
        <Pin t="VINEHALL" sub="MAKTABI" at={f(43.95)} to={f(45.68)} x={620} y={940} />
        <Pin t="SHERBORNE" sub="XALQARO KOLLEJI" at={f(45.74)} to={f(47.7)} x={640} y={900} />
        <Flap at={f(47.72)} to={f(49.2)} />
        <Shade at={f(49.2)} to={f(50.33)} />
        <Slam t="QAYTDI" at={f(49.84)} to={f(50.35)} y={1330} size={330} color={GOLD} from="big" step={0.3} />
        {/* QATTIQQO‘L */}
        <Shade at={f(50.4)} to={f(53.85)} />
        <Quote at={f(50.42)} to={f(51.72)} />
        <Cracks at={f(52.64)} to={f(53.95)} y={1330} />
        <Slam t="QATTIQQO‘L" at={f(52.6)} to={f(53.85)} y={1200} size={270} color={RED} from="big" step={0.25} />
        <Shade at={f(56.1)} to={f(57.58)} />
        <Slam t="SO‘Z BERGAN" at={f(56.42)} to={f(57.58)} y={1130} size={240} />
        <Sign at={f(56.5)} to={f(57.58)} />
        {/* HUQUQ */}
        <Shade at={f(57.65)} to={f(60.25)} />
        <Slam t="HUQUQSHUNOS" at={f(59.28)} to={f(60.24)} y={1290} size={245} from="big" step={0.3} />
        <Shade at={f(62.6)} to={f(64.2)} />
        <Star at={f(62.68)} to={f(63.8)} />
        <Slam t="SAN’AT" at={f(62.66)} to={f(64.18)} y={1130} size={380} color={GOLD} from="big" step={0.6} />
        <Shade at={f(70)} to={f(71.85)} />
        <Slam t="YOSH XONANDALARGA" at={f(70.6)} to={f(71.84)} y={1400} size={150} step={0.5} />
        {/* CTA */}
        <Shade at={f(77.6)} to={f(79)} a={0.5} />
        <Comment at={f(77.62)} />
      </AbsoluteFill>
      {shots.map((s) => (s.tr === 'flash' || s.tr === 'leak') ? <Flash key={s.id} at={s.s} kind={s.tr} /> : null)}
      <Look />
      {mix ? <Audio src={staticFile('audio/mix.wav')} /> : null}
    </AbsoluteFill>
  );
};
