import React from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame, random, delayRender, continueRender} from 'remotion';
import raw from './shots.json';
import {useT, ip, spr, out, inn, io, At, Kin, Debris, Img, FPS, GOLD, RED, CREAM} from './util';
import {YearRewind, Calendar, Clock, RingWaves, Headlights, Cracks, Candle, Drawing, House, Posters, Coins, Badge, Scale, Pulse, CommentCard} from './graphics';

type Shot = {id: string; t0: number; t1: number; tr: string; mode?: string};
const shots = raw as unknown as Shot[];
const F = (x: number) => Math.round(x * FPS);
if (typeof document !== 'undefined') {
  const h = delayRender('shriftlar');
  Promise.all(([['Anton', 'anton-latin-400-normal', '400'], ['Caveat', 'caveat-latin-700-normal', '700'], ['Oswald', 'oswald-latin-700-normal', '700'], ['Playfair', 'playfair-display-latin-900-italic', '900']] as const).map(async ([f, s, w]) => {
    const ff = new FontFace(f, `url(${staticFile(`fonts/${s}.woff2`)})`, {weight: w}); await ff.load(); document.fonts.add(ff);
  })).then(() => continueRender(h));
}
/** zarbalar: [vaqt, kuch] — kamera silkinishi */
const HITS: [number, number][] = [[0, 26], [1.14, 30], [4.8, 16], [8.86, 22], [15.52, 16], [20.5, 60], [37.1, 18], [39.08, 14], [44.45, 14], [47.76, 12], [55.18, 34], [58, 16], [62.3, 14]];
const shake = (t: number) => { let a = t > 7.6 && t < 9.4 ? 7 : t > 18.5 && t < 20.5 ? ip(t, [18.5, 20.5], [2, 16]) : 0; for (const [h, p] of HITS) if (t >= h) a += p * Math.exp(-(t - h) * 9); return a; };
/** kadr ichidagi kamera: [boshlanish, oxiri] masshtab */
const ZOOM: Record<string, [number, number]> = {hook: [1.55, 1.06], name: [1.04, 1.2], cliff: [1, 1.14], wind3: [1.25, 1.02], ona1: [1, 1.1], ona2: [1.02, 1.14], oyna: [1.02, 1.12], mash1: [1, 1.18], mash3: [1.02, 1.3], zarba: [1.22, 1.08], besh: [1, 1.28], dengiz: [1.16, 1], ketish: [1, 1.05], zina: [1.18, 1], orzu: [1, 1.14], ahd: [1.18, 1.02], sahna: [1.2, 1], taqdir: [1.02, 1.16], oxir: [1.02, 1.12]};
const ORIGIN: Record<string, string> = {besh: '36% 62%', name: '50% 35%', hook: '48% 32%'};

const Clip: React.FC<{s: Shot; style?: React.CSSProperties}> = ({s, style}) => {
  const f = useCurrentFrame(), d = F(s.t1) - F(s.t0), p = f / d, [z0, z1] = ZOOM[s.id] ?? [1.03, 1.1];
  let z = z0 + (z1 - z0) * (z0 > 1.1 ? out(p) : p), x = 0, bl = 0, op = 1;
  if (s.tr === 'zoom' && f < 6) { const k = 1 - out(f / 6); z *= 1 + 0.42 * k; bl = 14 * k; }
  if (s.tr === 'whip' && f < 6) { const k = 1 - out(f / 6); x = k * 330 * (F(s.t0) % 2 ? 1 : -1); bl = 26 * k; z *= 1 + 0.75 * k; }
  return <AbsoluteFill style={{overflow: 'hidden', ...style}}><OffthreadVideo muted src={staticFile(`yt/${s.id}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover', opacity: op, transformOrigin: ORIGIN[s.id] ?? '50% 45%', transform: `translateX(${x}px) scale(${z})`, filter: bl > 0.5 ? `blur(${bl}px)` : undefined}} /></AbsoluteFill>;
};
const SPECIAL = new Set(['tv', 'ona_s', 'ogil_s', 'taqdir', 'iroda']);
const get = (id: string) => shots.find((s) => s.id === id)!;
const Seq: React.FC<{id: string; children: React.ReactNode}> = ({id, children}) => { const s = get(id); return <Sequence from={F(s.t0)} durationInFrames={F(s.t1) - F(s.t0)}>{children}</Sequence>; };

const Shade: React.FC<{a: number; b: number; from?: string}> = ({a, b, from = '0deg'}) => <At a={a} b={b}><AbsoluteFill style={{background: `linear-gradient(${from}, rgba(0,0,0,.82) 0%, rgba(0,0,0,.35) 40%, rgba(0,0,0,0) 62%)`}} /></At>;

const TV: React.FC = () => { const f = useCurrentFrame(), s = spr(f / FPS, 0, 16, 120), z = 1.62 - 0.5 * s + f * 0.004; return (
  <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 46%, #6b4a26 0%, #23160c 55%, #0b0705 100%)'}}>
    <div style={{position: 'absolute', left: -110, top: 520, width: 1300, height: 731, transform: `scale(${z * 0.94})`, transformOrigin: '42% 50%', borderRadius: 26, overflow: 'hidden', boxShadow: '0 60px 120px rgba(0,0,0,.8), 0 0 170px rgba(255,205,120,.28)'}}><OffthreadVideo muted src={staticFile('yt/tv.mp4')} style={{width: '100%', height: '100%'}} /></div>
  </AbsoluteFill>); };

const Split: React.FC = () => { const f = useCurrentFrame(), t = f / FPS, k = spr(t, 0, 15, 170), L = (u: number) => ip(t, [1.45, 1.8], [0, u * 1100], inn); return (
  <AbsoluteFill>
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 960, overflow: 'hidden', transform: `translateX(${(1 - k) * -1080}px) translateY(${-L(1)}px)`}}><Clip s={{...get('ona_s'), tr: 'cut'}} style={{height: 960}} /></div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 960, height: 960, overflow: 'hidden', transform: `translateX(${(1 - k) * 1080}px) translateY(${L(1)}px)`}}><Clip s={{...get('ogil_s'), tr: 'cut'}} style={{height: 960}} /></div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 953, height: 14, background: GOLD, boxShadow: `0 0 50px ${GOLD}`, transform: `scaleX(${k * (1 - ip(t, [1.45, 1.6], [0, 1]))})`}} />
  </AbsoluteFill>); };

const Fate: React.FC = () => { const t = useT(), k = spr(t, 61.6, 16, 170); return (
  <AbsoluteFill style={{background: '#04060f'}}>
    <Seq id="taqdir"><div style={{position: 'absolute', inset: 0, transform: `translateY(${-k * 330}px)`}}><Clip s={get('taqdir')} /></div></Seq>
    <svg width={1080} height={1920} style={{position: 'absolute', mixBlendMode: 'screen'}}>{Array.from({length: 90}).map((_, i) => <circle key={i} cx={(random('sx' + i) * 1200 + (t - 59.5) * 22 * (1 + random('sd' + i))) % 1080} cy={random('sy' + i) * 1050} r={1 + random('sr' + i) * 3.4} fill="#dfe8ff" opacity={0.35 + 0.6 * Math.abs(Math.sin(t * 2.4 + i))} />)}</svg>
    <AbsoluteFill style={{clipPath: `polygon(0 ${1920 - 940 * k}px, 100% ${1920 - 1060 * k}px, 100% 100%, 0 100%)`}}><Seq id="iroda"><div style={{position: 'absolute', inset: 0, top: 640}}><Clip s={get('iroda')} style={{height: 1920}} /></div></Seq><AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(60,0,0,.65), rgba(0,0,0,0) 60%)'}} /></AbsoluteFill>
    <svg width={1080} height={1920} style={{position: 'absolute'}}><line x1={0} y1={1920 - 940 * k} x2={1080} y2={1920 - 1060 * k} stroke={GOLD} strokeWidth={k > 0.01 ? 12 : 0} /></svg>
  </AbsoluteFill>); };

/** televizor o'chishi */
const TvOff: React.FC = () => { const t = useT(); const k = ip(t, [34.0, 34.1], [0, 1], inn), m = ip(t, [34.1, 34.22], [0, 1], inn); return <AbsoluteFill style={{background: '#000'}}><div style={{position: 'absolute', left: 540 - 540 * (1 - m), width: 1080 * (1 - m), top: 960 - 960 * (1 - k) - 4, height: 1920 * (1 - k) + 8, background: '#eef6ff', boxShadow: '0 0 90px #cfe4ff'}} /></AbsoluteFill>; };

const Crt: React.FC<{a: number; b: number}> = ({a, b}) => { const f = useCurrentFrame(); return <At a={a} b={b}><AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.20) 0 3px, rgba(0,0,0,0) 3px 7px)'}} /><div style={{position: 'absolute', left: 0, right: 0, height: 190, top: ((f * 23) % 2300) - 200, background: 'linear-gradient(rgba(255,255,255,0),rgba(255,255,255,.09),rgba(255,255,255,0))'}} /></At>; };

const Finish: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS; let fl = 0;
  for (const s of shots) if (s.tr === 'flash' && t >= s.t0) fl = Math.max(fl, 0.62 * Math.exp(-(t - s.t0) * 17));
  if (t >= 20.5) fl = Math.max(fl, Math.exp(-(t - 20.5) * 13));
  if (t > 8.84 && t < 9.2) fl = Math.max(fl, 0.65 * Math.exp(-(t - 8.86) * 14) * (f % 3 ? 1 : 0.4));
  const leak = [[1.14, 1], [26.45, 1.2], [36.52, 0.8], [48.9, 1], [55.18, 1.5]].reduce((m, [a, d]) => Math.max(m, t >= a && t < a + d ? Math.sin(((t - a) / d) * 3.1416) : 0), 0);
  return (<>
    {leak > 0 && <AbsoluteFill style={{mixBlendMode: 'screen', opacity: leak * 0.5, background: `radial-gradient(ellipse at ${105 - leak * 40}% ${22 + leak * 10}%, #ff8a2a 0%, rgba(255,80,20,.45) 26%, rgba(0,0,0,0) 56%)`}} />}
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 47%, rgba(0,0,0,0) 52%, rgba(0,0,0,.55) 100%)'}} />
    <Img src="grain.png" style={{mixBlendMode: 'overlay', opacity: t > 3 && t < 38 ? 0.2 : 0.12, transform: `translate(${random('gx' + f) * 60 - 30}px, ${random('gy' + f) * 60 - 30}px) scale(1.09)`}} />
    {fl > 0.02 && <AbsoluteFill style={{background: '#fff', opacity: fl}} />}
  </>);
};

export const Main: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS, a = shake(t);
  const sx = a * (random('x' + f) - 0.5) * 2, sy = a * (random('y' + f) - 0.5) * 2;
  const police = t >= 44.8 && t < 46.2, side = Math.floor((t - 44.8) * 6) % 2;
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <Audio src={staticFile('audio/mix.wav')} />
      <AbsoluteFill style={{transform: `translate(${sx}px,${sy}px) scale(${1 + a / 900}) rotate(${sx * 0.03}deg)`}}>
        {shots.filter((s) => !SPECIAL.has(s.id)).map((s) => <Sequence key={s.id} from={F(s.t0)} durationInFrames={F(s.t1) - F(s.t0)}><Clip s={s} /></Sequence>)}
        <Seq id="tv"><TV /></Seq><Seq id="ona_s"><Split /></Seq><At a={59.48} b={63.34}><Fate /></At>
        {/* 1998 */}
        <At a={3} b={6.72}><AbsoluteFill style={{background: 'rgba(24,14,4,.45)'}} /></At>
        <YearRewind a={3.02} land={4.78} b={5.36} /><Calendar a={5.28} tear={6.36} b={6.74} />
        <Debris a={6.1} b={7.75} n={22} /><Debris a={7.6} b={9.6} n={60} power={1.9} /><Debris a={8.3} b={9.6} n={12} power={1.7} paper /><Debris a={11.0} b={14.2} n={12} power={0.8} />
        <Clock a={14.16} b={15.5} /><RingWaves a={15.5} b={16.5} />
        <Headlights a={18.7} b={20.5} /><Cracks a={20.5} b={21.24} /><Candle a={21.24} off={21.72} b={22.0} />
        <Drawing a={24.66} erase={25.72} b={26.45} /><Crt a={27.5} b={34.02} />
        <At a={34.0} b={34.24}><TvOff /></At>
        <House a={34.88} push={37.08} b={38.24} /><Posters a={40.44} b={41.5} /><Coins a={41.5} b={42.46} />
        {police && <AbsoluteFill style={{mixBlendMode: 'multiply', background: side ? 'linear-gradient(90deg,#ff2a2a,#40508a 70%)' : 'linear-gradient(270deg,#2a55ff,#7a3040 70%)', opacity: 0.85}} />}
        <Badge a={43.72} b={46.2} /><At a={46.2} b={48.9}><AbsoluteFill style={{background: 'rgba(4,6,14,.45)'}} /></At><Scale a={46.2} tip={47.76} b={48.9} />
        <Pulse a={48.9} b={50.62} />
      </AbsoluteFill>
      {/* Kinetik tipografika: faqat urg'u so'zlari */}
      <Shade a={1.14} b={3} /><Kin text="YORQINXO‘JA" at={1.14} end={3} y={1150} size={182} color={GOLD} /><Kin text="UMAROV" at={1.84} end={3} y={1345} size={182} step={0.025} />
      <Kin text="KUCHLI" at={8.28} end={9.46} y={620} size={270} mode="slam" out="wind" /><Kin text="SHAMOL" at={8.68} end={9.5} y={900} size={270} color={GOLD} mode="slam" out="wind" />
      <Shade a={11.04} b={12.86} /><Kin text="SENTABRDA" at={11.14} end={12.84} y={1130} size={190} color={GOLD} /><Kin text="SHAMOL?" at={12.44} end={12.86} y={1330} size={190} mode="slam" />
      <Kin text="DAHSHATLI" at={15.52} end={17.08} y={500} size={215} color={RED} mode="slam" /><Kin text="XABAR" at={16.3} end={17.08} y={735} size={215} mode="slam" />
      <Kin text="OTASI" at={19.42} end={20.5} y={420} size={260} mode="slam" out="cut" />
      <Shade a={22} b={24.66} from="180deg" />
      <At a={23.62} b={24.66}><div style={{position: 'absolute', left: 0, right: 0, top: 215, textAlign: 'center', fontFamily: 'Anton', color: GOLD, transform: `scale(${2 - spr(t, 23.62, 14, 240)})`, textShadow: '0 10px 40px rgba(0,0,0,.8)'}}><span style={{fontSize: 420, lineHeight: '430px'}}>5</span><span style={{fontSize: 190, color: CREAM, marginLeft: 30}}>YOSH</span></div></At>
      <Shade a={27.5} b={29.12} /><Kin text="Zohida" at={27.56} end={29.12} y={1120} size={210} font="Playfair" color={GOLD} /><Kin text="Umarova" at={28.2} end={29.12} y={1320} size={210} font="Playfair" />
      <Shade a={29.12} b={30.96} /><Kin text="MASHHUR XONANDA" at={29.7} end={30.94} y={1300} size={122} />
      <At a={33.3} b={34.0}><Kin text="SAN’AT" at={33.32} end={34.0} y={820} size={290} mode="slam" out="cut" /><div style={{position: 'absolute', left: 130, top: 985, height: 20, width: 820 * ip(t, [33.7, 33.95], [0, 1], io), background: RED, transform: 'rotate(-4deg)', transformOrigin: '0 50%'}} /></At>
      <Shade a={38.24} b={39.92} from="180deg" />
      <At a={38.7} b={39.92}><div style={{position: 'absolute', left: 0, right: 0, top: 215, textAlign: 'center', fontFamily: 'Anton', color: GOLD, transform: `scale(${1 + 0.22 * (t > 39.08 ? Math.exp(-(t - 39.08) * 9) : 0)})`, textShadow: '0 10px 40px rgba(0,0,0,.8)'}}><span style={{fontSize: 420, lineHeight: '430px'}}>{Math.round(ip(t, [38.7, 39.06], [5, 10]))}</span><span style={{fontSize: 190, color: CREAM, marginLeft: 30}}>YOSH</span></div></At>
      <Shade a={42.46} b={43.72} /><Kin text="ONASINING ORZUSI" at={42.5} end={43.72} y={1300} size={122} color={GOLD} />
      <Kin text="YURAGIDAGI" at={49.6} end={50.6} y={330} size={150} /><Kin text="ORZU" at={50.1} end={51.66} y={500} size={330} color={GOLD} mode="slam" />
      <Shade a={52.0} b={53.94} /><Kin text="ONASINING ARMONI" at={52.0} end={53.92} y={1310} size={122} />
      <Kin text="AHD QILDI" at={54.52} end={55.18} y={1210} size={230} color={RED} mode="slam" out="cut" />
      <At a={56.14} b={57.62}><Kin text="ONASI" at={56.2} end={57.6} y={650} size={170} color={CREAM} /><Kin text="O‘G‘LI" at={56.6} end={57.6} y={1590} size={170} color={CREAM} /><div style={{position: 'absolute', left: 0, right: 0, top: 870, display: 'flex', justifyContent: 'center'}}><div style={{background: GOLD, color: '#120c02', fontFamily: 'Anton', fontSize: 116, lineHeight: '160px', padding: '6px 54px', borderRadius: 24, transform: `scale(${spr(t, 57.0, 12, 260)}) rotate(-3deg)`, boxShadow: '0 20px 60px rgba(0,0,0,.6)'}}>BIR SAHNA</div></div></At>
      <Kin text="TAQDIRMI?" at={60.82} end={63.34} y={610} size={225} color="#BFD2FF" mode="slam" /><Kin text="IRODAMI?" at={62.28} end={63.34} y={1400} size={225} color={GOLD} mode="slam" />
      <Shade a={63.34} b={65} /><CommentCard a={63.36} b={65} />
      <Finish />
    </AbsoluteFill>
  );
};
