import type {ReactNode} from 'react';
import {AbsoluteFill, Audio, Easing, interpolate, OffthreadVideo, random, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {MapScene, PLACES} from './Map';
import {DURATION, f, Shot, SHOTS} from './timeline';
import {Brothers, Bubble, C, Cctv, cl, Dots, Finish, Kinetic, Leak, Months, out, Tag, Ticket, Track, usePop} from './ui';

const Clip = ({name, z = [1, 1], shake = 0, origin = '50% 42%'}: {name: string; z?: [number, number]; shake?: number; origin?: string}) => {
  const fr = useCurrentFrame(); const s = z[0] + (z[1] - z[0]) * (1 - Math.exp(-fr / 34)) * 1.35; const k = shake * Math.exp(-fr / 5) * 30;
  return <AbsoluteFill style={{transform: `translate(${(random('a' + fr) - 0.5) * k}px,${(random('b' + fr) - 0.5) * k}px) scale(${s + (shake ? 0.03 : 0)})`, transformOrigin: origin}}><OffthreadVideo muted src={staticFile(`clips/${name}.mp4`)} style={{width: 1080, height: 1920}} /></AbsoluteFill>;
};
/** Shot entrance. Whips use a one-axis blur, so they read as real camera pans. */
const Enter = ({tr, id, children}: {tr: Shot['tr']; id: string; children: ReactNode}) => {
  const fr = useCurrentFrame(); const p = interpolate(fr, [0, 7], [0, 1], {...cl, easing: out}); const q = 1 - p; let t = '', blur: [number, number] = [0, 0], o = 1;
  if (tr === 'whip') {t = `translateX(${q * 620}px) scale(${1 + q * 0.25})`; blur = [q * 70, 0];}
  if (tr === 'whipL') {t = `translateX(${-q * 620}px) scale(${1 + q * 0.25})`; blur = [q * 70, 0];}
  if (tr === 'up') {t = `translateY(${q * 800}px) scale(${1 + q * 0.2})`; blur = [0, q * 70];}
  if (tr === 'zoom') {t = `scale(${1 + q * 0.75})`; blur = [q * 16, q * 16];}
  if (tr === 'punch') t = `scale(${1 + q * 0.07})`; // first frame stays sharp: it is the cover
  if (tr === 'flash') t = `scale(${1 + q * 0.18})`;
  if (tr === 'fade') o = interpolate(fr, [0, 9], [0, 1], cl);
  const on = blur[0] + blur[1] > 0.8;
  return <AbsoluteFill style={{background: tr === 'slide' || tr === 'fade' || tr?.startsWith('whip') || tr === 'up' ? undefined : '#070b13'}}>
    {on && <svg width={0} height={0} style={{position: 'absolute'}}><filter id={'b' + id} x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={blur.join(' ')} /></filter></svg>}
    <AbsoluteFill style={{transform: t, opacity: o, filter: on ? `url(#b${id})` : undefined}}>{children}</AbsoluteFill>
    {tr === 'flash' && fr < 6 && <AbsoluteFill style={{background: '#fff', opacity: interpolate(fr, [0, 6], [0.85, 0])}} />}
  </AbsoluteFill>;
};
const Shade = ({h = 1000, o = 0.72}: {h?: number; o?: number}) => <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: h, background: `linear-gradient(transparent,rgba(4,7,13,${o}) 60%)`}} />;
const Dim = ({o}: {o: number}) => <AbsoluteFill style={{background: `rgba(5,9,17,${o})`}} />;

const Split = () => {
  const fr = useCurrentFrame(); const open = interpolate(fr, [10, 24], [100, 50], {...cl, easing: Easing.bezier(0.7, 0, 0.1, 1)}); const end = interpolate(fr, [68, 88], [0, 50], {...cl, easing: Easing.bezier(0.7, 0, 0.1, 1)}); const x = open - end; const k = 9;
  return <AbsoluteFill><AbsoluteFill style={{transform: `translateX(${-(100 - open) * 5}px)`}}><Clip name="s2a" z={[1.05, 1.12]} /></AbsoluteFill>
    <AbsoluteFill style={{clipPath: `polygon(${x + k}% 0,100% 0,100% 100%,${x - k}% 100%)`}}><AbsoluteFill style={{transform: `translateX(${x * 5}px)`}}><Clip name="s2b" z={[1.05, 1.1]} /></AbsoluteFill></AbsoluteFill>
    <svg width={1080} height={1920} style={{position: 'absolute'}}><line x1={(x + k) * 10.8} y1={0} x2={(x - k) * 10.8} y2={1920} stroke={C.amber} strokeWidth={10} opacity={x > 2 && x < 98 ? 1 : 0} /></svg>
    <Shade /><Kinetic words={[['Akmal'], ['Uldjayev']]} at={[f(0.7), f(1.2)]} size={210} y={1010} accent={{1: C.amber}} lh={1.08} /></AbsoluteFill>;
};
const Bricks = () => {const p = usePop(0, 18, 140); return <AbsoluteFill>
  <div style={{position: 'absolute', top: 0, left: 0, width: 1080, height: 952, overflow: 'hidden', transform: `translateX(${(1 - p) * -1080}px)`}}><div style={{position: 'absolute', top: -520, width: 1080, height: 1920}}><Clip name="s13b" z={[1.0, 1.08]} /></div></div>
  <div style={{position: 'absolute', top: 968, left: 0, width: 1080, height: 952, overflow: 'hidden', transform: `translateX(${(1 - p) * 1080}px)`}}><div style={{position: 'absolute', top: -330, width: 1080, height: 1920}}><Clip name="s13c" z={[1.0, 1.08]} /></div></div>
  <Kinetic words={[['2 ta'], ['g‘isht zavodi']]} at={[1, 9, 10]} size={170} y={780} accent={{0: 'box:' + C.red, 1: C.white}} slam /></AbsoluteFill>;};
const Years = () => {const fr = useCurrentFrame(); const w = interpolate(fr, [6, 46], [0, 1], {...cl, easing: Easing.inOut(Easing.cubic)}); return <div style={{position: 'absolute', left: 110, right: 110, top: 1420, height: 60}}><div style={{position: 'absolute', top: 26, height: 8, borderRadius: 4, width: '100%', background: 'rgba(255,255,255,.22)'}} /><div style={{position: 'absolute', top: 26, height: 8, borderRadius: 4, width: `${w * 100}%`, background: C.amber}} />{[0, 1, 2, 3, 4, 5].map((i) => <div key={i} style={{position: 'absolute', left: `${i * 20}%`, top: 12, width: 36, height: 36, marginLeft: -18, borderRadius: 18, background: w >= i / 5 - 0.01 ? C.amber : '#3b3f49', transform: `scale(${w >= i / 5 - 0.01 ? 1.15 : 0.8})`}} />)}</div>;};
const Comment = () => {
  const fr = useCurrentFrame(); const p = usePop(f(2.45), 14, 170); const d = fr - f(2.45); const txt = 'Menga shu gap ta’sir qilgan: “'; const n = Math.max(0, Math.floor((d - 5) * 1.6));
  return <div style={{position: 'absolute', left: 60, right: 60, top: 1400, transform: `translateY(${(1 - p) * 500}px)`, opacity: Math.min(1, p * 2), display: 'flex', gap: 22, alignItems: 'center', background: '#fff', borderRadius: 70, padding: '24px 28px', boxShadow: '0 30px 80px rgba(0,0,0,.6)'}}><div style={{width: 92, height: 92, borderRadius: 46, background: C.amber, flex: 'none'}} /><div style={{flex: 1, fontFamily: 'Manrope', fontWeight: 600, fontSize: 42, color: '#1b2230', whiteSpace: 'nowrap', overflow: 'hidden'}}>{txt.slice(0, n)}<span style={{opacity: fr % 14 < 8 ? 1 : 0, color: '#1465e8'}}>|</span></div><svg width={92} height={92} viewBox="0 0 92 92"><circle cx={46} cy={46} r={46} fill="#1465e8" /><path d="M46 68V28M28 45L46 27L64 45" stroke="#fff" strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg></div>;
};

const Overlay = ({s}: {s: Shot}) => {
  const L = (sec: number) => f(sec) - f(s.t0); // voice time -> local frame
  switch (s.id) {
    case 'h1': return <><Shade h={900} o={0.55} /><Bubble mine y={1080} delay={-20} size={72}>Aka, o‘xshamayapti…</Bubble></>;
    case 'h2': return <><Dim o={0.25} /><Bubble mine y={600} delay={L(1.72)} size={82}>Biletga pul bering</Bubble><Ticket delay={L(1.9)} /></>;
    case 'h3': return <><Shade /><Kinetic words={[['Demaysanmi'], ['keyin?']]} at={[L(3.06), L(3.75)]} size={178} y={1000} accent={{1: 'box:' + C.red}} slam lh={1.2} /></>;
    case 'map1': return <Kinetic words={[['Rossiya']]} at={[L(8.75)]} size={190} y={1240} />;
    case 's3': return <><Shade h={800} /><Kinetic words={[['Kuryer']]} at={[L(9.42)]} size={260} y={1110} accent={{0: C.amber}} slam /></>;
    case 's4a': return <><Dim o={0.32} /><Brothers /></>;
    case 's4b': return <><Dim o={0.45} /><Kinetic words={[['Oylikdan'], ['oylikka']]} at={[L(12.31), L(12.72)]} size={180} y={480} accent={{1: C.amber}} /><Months /></>;
    case 's5b': return <Track label="YUK TO‘LA" keys={[[0, 0.6, 0.66, 0.74, 0.56], [18, 0.56, 0.5, 0.68, 0.46], [36, 0.55, 0.55, 0.54, 0.38], [60, 0.55, 0.56, 0.5, 0.36]]} />;
    case 's5c': return <Kinetic words={[['Metro']]} at={[L(16.1)]} size={230} y={1150} />;
    case 's5d': return <><Cctv /><Kinetic words={[['To‘xtatib']]} at={[L(17.27)]} size={220} y={1120} accent={{0: 'box:' + C.red}} slam /></>;
    case 's5e': return <><Cctv /><Track label="HUJJAT" color="#8fe3ff" keys={[[0, 0.6, 0.55, 0.5, 0.2], [20, 0.55, 0.53, 0.5, 0.2], [45, 0.6, 0.53, 0.52, 0.22]]} /></>;
    case 's6': return <><Cctv /><Dim o={0.35} /><Kinetic words={[['Hech qanday'], ['sababsiz']]} at={[L(19.57), L(20.06)]} size={200} y={780} accent={{1: C.red}} slam /></>;
    case 's7': return <><Shade h={700} o={0.5} /><Kinetic words={[['Bir kuni…']]} at={[L(21.12)]} size={150} y={330} /></>;
    case 's8b': return <><Dim o={0.35} /><Kinetic words={[['Rossiya'], ['meniki emas']]} at={[L(25.43), L(25.9), L(26.12)]} size={190} y={760} accent={{1: C.amber}} /></>;
    case 's9': return <><Dim o={0.55} /><Bubble y={800} delay={L(27.1)} name="Akasi" scale={1.35}><Dots /></Bubble></>;
    case 's9b': return <><Dim o={0.5} /><Bubble y={640} delay={L(28.76)} name="Akasi" size={84}>Bir-ikki oydan keyin pul so‘rab qolmaysanmi?</Bubble></>;
    case 's10': return <><Shade /><Kinetic words={[['Yo‘q.'], ['So‘ramayman']]} at={[L(32.52), L(33.08)]} size={172} y={990} accent={{0: 'box:' + C.red}} slam lh={1.22} /></>;
    case 's10b': return <><Shade /><Kinetic words={[['Katta gapirib'], ['qo‘ydi']]} at={[L(34.5), L(35.1)]} size={170} y={1080} accent={{1: C.amber}} /></>;
    case 's11a': return <Kinetic words={[['Tong otguncha']]} at={[L(36.75)]} size={140} y={420} />;
    case 's11c': return <><Shade h={800} o={0.6} /><Kinetic words={[['Yo‘limni och']]} at={[L(39.42)]} size={190} y={1180} accent={{0: '#ffe0a3'}} /></>;
    case 's11d': return <><Shade h={800} o={0.6} /><Kinetic words={[['Sharmanda'], ['bo‘lib qolmay']]} at={[L(41.36), L(41.87)]} size={140} y={1140} color="#e8e3d8" /></>;
    case 's12a': return <><Leak seed="1" /><Shade /><Kinetic words={[['Bugun']]} at={[L(43.18)]} size={300} y={1080} accent={{0: C.white}} slam /></>;
    case 's13a': return <><Shade h={600} o={0.6} /><Tag y={1240} delay={L(48.75)} style={{fontSize: 48}}>O‘zining aytishicha</Tag></>;
    case 's14a': return <><Shade h={800} /><Kinetic words={[['Amerika']]} at={[L(52.1)]} size={250} y={1120} accent={{0: C.white}} slam /></>;
    case 's14b': return <><Shade h={800} /><Kinetic words={[['Yuk mashinalari']]} at={[L(52.97)]} size={150} y={1200} accent={{0: C.amber}} /></>;
    case 's15a': return <><Kinetic words={[['Yillar o‘tib…']]} at={[L(54.72)]} size={150} y={1200} /><Years /></>;
    case 's15b': return <><Leak seed="4" /><Shade /><Kinetic words={[['Gapni'], ['kim aytgan?']]} at={[L(57.75), L(58.12)]} size={180} y={1060} accent={{1: C.amber}} /></>;
    case 's16b': return <><Shade /><Kinetic words={[['Akamning'], ['o‘sha gapi']]} at={[L(61.11), L(61.5)]} size={210} y={1010} accent={{1: 'box:' + C.red}} slam lh={1.2} /></>;
    case 's17': return <><Dim o={0.3} /><Shade /><Kinetic words={[['Sizni'], ['qaysi gap'], ['o‘zgartirgan?']]} at={[L(62.91), L(63.35), L(63.95)]} size={166} y={800} accent={{1: C.amber}} /><Comment /></>;
    default: return null;
  }
};
const Body = ({s}: {s: Shot}) => {
  if (s.id === 'split') return <Split />;
  if (s.id === 'bricks') return <Bricks />;
  if (s.id === 'map1') return <MapScene mode="moscow" cams={[{t: 0, c: [62, 52], s: 0.62}, {t: 26, c: [38.5, 54.5], s: 1.9}, {t: 45, c: [38.5, 54.5], s: 2.05}]} />;
  if (s.id === 'map2') return <MapScene mode="route" cams={[{t: 0, c: [44, 54], s: 1.15}, {t: 24, c: [53.5, 48], s: 0.74}, {t: 45, c: [54, 47.5], s: 0.78}]} />;
  if (s.id === 'map3') return <MapScene mode="flow" cams={[{t: 0, c: [53, 48.5], s: 0.66}, {t: 60, c: [53.5, 48], s: 0.78}]} />;
  if (s.id === 'map4') return <MapScene mode="piskent" cams={[{t: 0, c: [66, 43], s: 1.2}, {t: 20, c: [PLACES.psk[0] + 0.6, PLACES.psk[1]], s: 5}, {t: 34, c: [PLACES.psk[0] + 0.6, PLACES.psk[1]], s: 5.6}]} />;
  return <Clip name={s.clip!} z={s.z} shake={s.shake} />;
};
export const Main = () => <AbsoluteFill style={{background: '#070b13'}}>
  {SHOTS.map((s, i) => {
    const next = SHOTS[i + 1]; const over = next && ['fade', 'whip', 'whipL', 'up', 'slide'].includes(next.tr!) ? 9 : 0; const from = f(s.t0); // stay under the incoming shot
    return <Sequence key={s.id} from={from} durationInFrames={Math.min(DURATION, f(s.t1) + over) - from}><Enter tr={s.tr} id={s.id}><Body s={s} /><Overlay s={s} /></Enter></Sequence>;
  })}
  <Finish />
  {[['s13b', 50.75, 52.0], ['s14', 52.0, 54.45]].map(([id, a, b]) => <Sequence key={id} from={f(a as number)} durationInFrames={f(b as number) - f(a as number)}><Tag y={250} style={{fontSize: 26, opacity: 0.8}}>illyustrativ kadr</Tag></Sequence>)}
  <Audio src={staticFile('audio/mix.wav')} />
</AbsoluteFill>;
