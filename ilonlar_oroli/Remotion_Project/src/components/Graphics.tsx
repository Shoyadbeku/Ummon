import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';
import {CREDITS, FONT, FPS, GOLD, RED, Shot, clamp} from '../types';
import {Icon} from './Icon';
import {Picture, SourceLabel, Stamp, Vignette} from './Overlays';
import geo from '../data/geo.json';
import sea from '../data/sea.json';

type G = {shot: Shot};
const ease = {...clamp, easing: Easing.inOut(Easing.cubic)};
const useAt = (shot: Shot) => { const f = useCurrentFrame(); return {f, t: shot.s + f / FPS, fr: (s: number) => Math.round((s - shot.s) * FPS)}; };
const sp = (f: number, at: number, damping = 16, stiffness = 130) => (f < at ? 0 : spring({frame: f - at, fps: FPS, config: {damping, stiffness}}));
const Txt: React.FC<{size: number; w?: number; color?: string; style?: React.CSSProperties; children: React.ReactNode}> = ({size, w = 800, color = '#fff', style, children}) => (
  <div style={{fontFamily: FONT, fontSize: size, fontWeight: w, color, textShadow: '0 4px 26px rgba(0,0,0,0.85), 0 1px 4px rgba(0,0,0,0.8)', lineHeight: 1.1, ...style}}>{children}</div>
);
const Panel: React.FC<{style?: React.CSSProperties; children?: React.ReactNode}> = ({style, children}) => (
  <div style={{background: 'rgba(6,18,24,0.74)', border: '1px solid rgba(255,255,255,0.16)', borderRadius: 18, boxShadow: '0 26px 60px rgba(0,0,0,0.45)', ...style}}>{children}</div>
);
/** Picture (authentic photo/clip) or plain deep-sea backdrop behind a graphic. */
const Back: React.FC<{shot: Shot; dim?: number}> = ({shot, dim}) => (
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #0d3340 0%, #061820 55%, #030b10 100%)'}}>
    {shot.bg ? <Picture shot={shot} file={shot.bg} /> : null}
    {shot.bg ? <AbsoluteFill style={{background: `rgba(3,12,17,${dim ?? (shot.bgDark ? 0.7 : 0.18)})`}} /> : null}
    <Vignette />
  </AbsoluteFill>
);
const Letters: React.FC<{text: string; f: number; at?: number; size: number; color?: string; gap?: number; step?: number}> = ({text, f, at = 0, size, color = '#fff', gap = 0, step = 1.4}) => (
  <div style={{display: 'flex', justifyContent: 'center'}}>
    {text.split('').map((c, i) => { const s = sp(f, at + i * step, 15, 160); return <Txt key={i} size={size} w={900} color={color} style={{whiteSpace: 'pre', letterSpacing: gap, opacity: s, transform: `translateY(${(1 - s) * 70}px) scale(${1.35 - 0.35 * s})`}}>{c}</Txt>; })}
  </div>
);

const Cards: React.FC<G> = ({shot}) => {
  const {f, fr} = useAt(shot);
  return <AbsoluteFill><Back shot={shot} dim={0.6} />
    <div style={{position: 'absolute', top: 270, width: '100%', display: 'flex', justifyContent: 'center', gap: 90}}>
      {shot.p!.items.map((it: any, i: number) => { const s = sp(f, fr(it.at) - 4), x = interpolate(f, [fr(it.strike), fr(it.strike) + 7], [0, 1], clamp);
        return <Panel key={i} style={{width: 470, height: 460, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 36, position: 'relative', opacity: s, transform: `translateY(${(1 - s) * 90}px)`}}>
          <Icon name={it.icon} size={190} color={x > 0.5 ? '#8d979c' : GOLD} /><Txt size={50}>{it.label}</Txt>
          <svg width={470} height={460} style={{position: 'absolute', inset: 0}}>{x > 0 ? <><line x1={70} y1={70} x2={70 + 330 * x} y2={70 + 320 * x} stroke={RED} strokeWidth={16} strokeLinecap="round" /><line x1={400} y1={70} x2={400 - 330 * x} y2={70 + 320 * x} stroke={RED} strokeWidth={16} strokeLinecap="round" /></> : null}</svg>
        </Panel>; })}
    </div></AbsoluteFill>;
};
const Title: React.FC<G> = ({shot}) => {
  const {f} = useAt(shot); const w = interpolate(f, [14, 34], [0, 560], ease);
  return <AbsoluteFill><Back shot={shot} dim={0.34} /><AbsoluteFill style={{justifyContent: 'center', transform: `scale(${1 + f * 0.0005})`, paddingBottom: 90}}>
    <Letters text={shot.p!.a} f={f} size={190} gap={10} /><Letters text={shot.p!.b} f={f} at={7} size={190} gap={10} color={GOLD} />
    <div style={{height: 5, width: w, background: GOLD, margin: '26px auto 22px'}} />
    <Txt size={44} w={600} style={{textAlign: 'center', letterSpacing: 16, opacity: interpolate(f, [22, 36], [0, 1], clamp)}}>{shot.p!.sub.toUpperCase()}</Txt></AbsoluteFill></AbsoluteFill>;
};
const Name: React.FC<G> = ({shot}) => {
  const {f, fr} = useAt(shot); const o = interpolate(f, [2, 14], [0, 1], clamp);
  return <AbsoluteFill><Back shot={shot} dim={0.3} /><AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', paddingBottom: 80}}>
    <Txt size={40} w={600} style={{opacity: o, letterSpacing: 10}}>ASL NOMI</Txt>
    <div style={{marginTop: 20}}><Letters text="Ilha da" f={f} at={fr(45.4)} size={120} color="#fff" /><Letters text="Queimada Grande" f={f} at={fr(45.95)} size={150} color={GOLD} step={1.2} /></div></AbsoluteFill></AbsoluteFill>;
};
const Pin: React.FC<{x: number; y: number; s: number; f: number; label: string; k: number; dx?: number; dy?: number; big?: boolean}> = ({x, y, s, f, label, k, dx = 24, dy = 12, big}) => (
  <g opacity={s}>{big ? <circle cx={x} cy={y} r={(12 + 46 * ((f % 40) / 40)) / k} fill="none" stroke={GOLD} strokeWidth={4 / k} opacity={1 - (f % 40) / 40} /> : null}
    <circle cx={x} cy={y} r={(big ? 12 : 8) / k} fill={big ? GOLD : '#fff'} stroke="#06222c" strokeWidth={3 / k} />
    <text x={x + dx / k} y={y + dy / k} fontFamily="Inter" fontWeight={800} fontSize={(big ? 46 : 34) / k} fill="#fff" stroke="#04151c" strokeWidth={8 / k} style={{paintOrder: 'stroke'}}>{label}</text></g>
);
const Map35: React.FC<G> = ({shot}) => {
  const {f, fr} = useAt(shot); const c = geo.coast as unknown as Record<string, [number, number]>; const A = c.itanhaem, B = c.island;
  const z = interpolate(f, [0, 175], [0.95, 1.72], ease); const q = interpolate(f, [0, 150], [0, 1], ease);
  const cx = 1152 + ((A[0] + B[0]) / 2 - 1152) * q, cy = 648 + ((A[1] + B[1]) / 2 - 648) * q;
  const l = interpolate(f, [fr(50.5), fr(52.0)], [0, 1], ease); const X = A[0] + (B[0] - A[0]) * l, Y = A[1] + (B[1] - A[1]) * l;
  return <AbsoluteFill style={{background: '#06222c'}}><div style={{position: 'absolute', width: 2304, height: 1296, transformOrigin: '0 0', transform: `translate(${960 - cx * z}px, ${535 - cy * z}px) scale(${z})`}}>
    <Img src={staticFile('geo/coast.jpg')} style={{width: 2304, height: 1296}} />
    <svg width={2304} height={1296} style={{position: 'absolute', inset: 0, overflow: 'visible'}}>
      {l > 0 ? <line x1={A[0]} y1={A[1]} x2={X} y2={Y} stroke={GOLD} strokeWidth={6 / z} strokeDasharray={`${16 / z} ${11 / z}`} /> : null}
      <Pin x={c.santos[0]} y={c.santos[1]} s={sp(f, 12)} f={f} label="Santos" k={z} /><Pin x={A[0]} y={A[1]} s={sp(f, 20)} f={f} label="Itanhaém" k={z} dy={-18} dx={-230} />
      <Pin x={B[0]} y={B[1]} s={sp(f, 34)} f={f} label="Queimada Grande" k={z} big dx={34} dy={16} /></svg></div><Vignette />
    <Txt size={34} w={700} style={{position: 'absolute', left: 84, top: 74, letterSpacing: 6, opacity: interpolate(f, [4, 16], [0, 1], clamp)}}>SAN-PAULU SHTATI SOHILI · BRAZILIYA</Txt>
    <div style={{position: 'absolute', right: 120, top: 420, textAlign: 'right', opacity: interpolate(f, [fr(50.5), fr(50.8)], [0, 1], clamp)}}><Txt size={170} w={900} color={GOLD} style={{fontVariantNumeric: 'tabular-nums'}}>≈{Math.round(35 * l)}<span style={{fontSize: 80}}> km</span></Txt><Txt size={36} w={600}>sohildan orolgacha</Txt></div>
  </AbsoluteFill>;
};
const isl = 1920 / 2304;
const Area: React.FC<G> = ({shot}) => {
  const {f, fr} = useAt(shot); const v = interpolate(f, [fr(54.2), fr(55.5)], [0, 43], ease); const b = sp(f, fr(56.1));
  const n = Math.floor(interpolate(f, [fr(56.2), fr(57.6)], [0, 60], clamp));
  return <AbsoluteFill style={{background: '#08304a', overflow: 'hidden'}}><Img src={staticFile('geo/island.jpg')} style={{position: 'absolute', width: 1920, left: -430, top: -30, transform: `scale(${1.12 + f * 0.0007})`, transformOrigin: '50% 50%'}} /><Vignette />
    <div style={{position: 'absolute', left: 1010, top: 150}}><Txt size={36} w={700} style={{letterSpacing: 8}}>OROL MAYDONI</Txt><Txt size={210} w={900} color={GOLD} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(v)}<span style={{fontSize: 84}}> gektar</span></Txt><Txt size={38} w={600}>0,43 km²</Txt>
      <div style={{opacity: b, transform: `translateY(${(1 - b) * 40}px)`, marginTop: 38}}><Txt size={36} w={700}>≈ 60 ta futbol maydoni</Txt><div style={{display: 'grid', gridTemplateColumns: 'repeat(15, 42px)', gap: 8, marginTop: 16}}>{Array.from({length: 60}, (_, i) => <div key={i} style={{width: 42, height: 27, borderRadius: 3, border: '2px solid rgba(255,255,255,0.85)', background: i < n ? '#3f9b55' : 'transparent', opacity: i < n ? 1 : 0.18}} />)}</div></div></div></AbsoluteFill>;
};
const Species: React.FC<G> = ({shot}) => { const {f} = useAt(shot);
  return <AbsoluteFill><Back shot={shot} dim={0.22} /><div style={{position: 'absolute', left: 84, bottom: 230}}><Txt size={34} w={700} style={{letterSpacing: 8, opacity: interpolate(f, [2, 12], [0, 1], clamp)}}>ILMIY NOMI</Txt>
    <div style={{overflow: 'hidden', paddingRight: 30}}><Txt size={132} w={800} color={GOLD} style={{fontStyle: 'italic', transform: `translateY(${(1 - sp(f, 20, 20)) * 160}px)`, padding: '6px 0 16px'}}>Bothrops insularis</Txt></div></div></AbsoluteFill>; };
const Endemic: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const z = interpolate(f, [0, 110], [1.05, 1.5], ease);
  const k = 8192, rx = (l: number) => (l + 180) / 360, ry = (l: number) => 0.5 - Math.log(Math.tan(Math.PI / 4 + (l * Math.PI) / 360)) / (2 * Math.PI);
  const x = 1152 + (rx(-46.675) - rx(-48)) * k, y = 648 + (ry(-24.487) - ry(-20)) * k; const s = sp(f, 16);
  return <AbsoluteFill style={{background: '#06222c'}}><div style={{position: 'absolute', width: 2304, height: 1296, transformOrigin: '0 0', transform: `translate(${900 - x * z}px, ${520 - y * z}px) scale(${z})`}}><Img src={staticFile('geo/brazil.jpg')} style={{width: 2304, filter: `saturate(${1 - 0.55 * s}) brightness(${1 - 0.3 * s})`}} />
    <svg width={2304} height={1296} style={{position: 'absolute', inset: 0, overflow: 'visible'}}><Pin x={x} y={y} s={s} f={f} k={z} big label="Ilonlar oroli" dx={40} dy={16} /></svg></div><Vignette />
    <div style={{position: 'absolute', left: 84, top: 84}}><Txt size={34} w={700} style={{letterSpacing: 6}}>TABIIY YASHASH JOYI</Txt><Txt size={92} w={900} color={GOLD} style={{opacity: sp(f, fr(85.4)), marginTop: 8}}>Butun dunyoda — 1 ta</Txt></div></AbsoluteFill>; };
const Years: React.FC<G> = ({shot}) => { const {f} = useAt(shot); const v = interpolate(f, [2, 48], [0, 11000], ease);
  return <AbsoluteFill><Back shot={shot} dim={0.45} /><AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 80}}><Txt size={210} w={900} color={GOLD} style={{fontVariantNumeric: 'tabular-nums'}}>≈{String(Math.round(v / 100) * 100).replace(/\B(?=(\d{3})+$)/g, ' ')}</Txt><Txt size={60}>yil oldin</Txt></AbsoluteFill></AbsoluteFill>; };
export const SeaOverlay: React.FC = () => { const f = useCurrentFrame(); const t = f / 269; let k = t < 0.42 ? 0 : Math.min(1, (t - 0.42) / 0.51); k = k * k * (3 - 2 * k); const m = Math.round(sea.lo * (1 - k)); const c = 1 + 0.05 * t; const A = sea.island, B = sea.coast; const p = (q: number[]) => [A[0] + (q[0] - A[0]) * c, A[1] + (q[1] - A[1]) * c]; const [bx, by] = p(B);
  return <AbsoluteFill><svg width={1920} height={1080}><Pin x={A[0]} y={A[1]} s={sp(f, 8)} f={f} k={1} big label="Queimada Grande" dx={34} dy={-44} /><Pin x={bx} y={by} s={sp(f, 16)} f={f} k={1} label="Materik (Itanhaém)" />
    {k < 0.25 ? <line x1={bx} y1={by} x2={bx + (A[0] - bx) * interpolate(f, [55, 95], [0, 1], ease)} y2={by + (A[1] - by) * interpolate(f, [55, 95], [0, 1], ease)} stroke="#fff" strokeWidth={5} strokeDasharray="4 14" strokeLinecap="round" opacity={1 - k * 4} /> : null}</svg>
    <Panel style={{position: 'absolute', right: 80, top: 80, padding: '24px 38px', width: 480}}><Txt size={30} w={700} style={{letterSpacing: 4}}>DENGIZ SATHI</Txt><Txt size={120} w={900} color={k < 0.5 ? GOLD : '#7fd0ea'} style={{fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap'}}>{m < 0 ? '−' + Math.abs(m) : '0'} m</Txt><Txt size={27} w={600}>{k < 0.02 ? 'Quruqlik orqali bog‘langan' : k < 1 ? 'Suv ko‘tarilmoqda…' : 'Orol ajralib qolgan'}</Txt><Txt size={20} w={500} color="#b9c9cf" style={{marginTop: 12}}>Hozirgi dengiz tubi relyefi asosidagi model</Txt></Panel></AbsoluteFill>; };
const Prey: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const s = sp(f, fr(121.9) - 10), x = interpolate(f, [fr(123.4), fr(123.4) + 8], [0, 1], clamp);
  return <AbsoluteFill><Back shot={shot} dim={0.58} /><div style={{position: 'absolute', top: 210, width: '100%', display: 'flex', justifyContent: 'center'}}><Panel style={{width: 860, height: 520, opacity: s, transform: `scale(${0.85 + 0.15 * s})`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 26, position: 'relative'}}><Icon name="mouse" size={260} color={x > 0.5 ? '#8d979c' : GOLD} /><Txt size={52}>Mayda sutemizuvchilar</Txt><Txt size={46} w={900} color={RED} style={{opacity: x}}>JUDA KAM</Txt></Panel></div></AbsoluteFill>; };
const Lancehead: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot);
  return <AbsoluteFill><Back shot={shot} dim={0.2} /><div style={{position: 'absolute', width: '100%', top: 560}}><Letters text="OLTIN NAYZABOSH" f={f} at={fr(149.0) - 3} size={150} color={GOLD} gap={2} step={1} /></div></AbsoluteFill>; };
const Venom: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot);
  const it = [['tissue', 'To‘qimalar', 'shikastlanishi', 164.5], ['clot', 'Qon ivishi', 'buzilishi', 166.5], ['bleed', 'Ichki qon', 'ketishi', 168.5]] as const;
  return <AbsoluteFill><Back shot={shot} dim={0.66} /><Txt size={40} w={700} style={{position: 'absolute', top: 120, width: '100%', textAlign: 'center', letterSpacing: 10}}>ZAHARNING TA’SIRI</Txt><div style={{position: 'absolute', top: 240, width: '100%', display: 'flex', justifyContent: 'center', gap: 50}}>
    {it.map(([ic, a, b, at], i) => { const s = sp(f, fr(at)); const on = f >= fr(at) && (i === 2 || f < fr(it[i + 1][3])); return <Panel key={i} style={{width: 480, height: 490, opacity: s, transform: `translateY(${(1 - s) * 90}px) scale(${on ? 1.03 : 0.97})`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 24, borderColor: on ? RED : undefined}}><Icon name={ic} size={190} color={on ? '#ff6a63' : '#d9b0ad'} /><div style={{textAlign: 'center'}}><Txt size={52}>{a}</Txt><Txt size={40} w={600} color="#e9d9d5">{b}</Txt></div></Panel>; })}</div></AbsoluteFill>; };
const HEAD = ['HAR QADAMDA ILON!', '1 m² DA 5 TA ILON!', 'O‘LIM OROLI', 'HECH KIM TIRIK QAYTMAGAN!', 'ENG XAVFLI JOY!', 'ILONLAR HUJUMI!'];
const Rumors: React.FC<G & {wrong?: boolean}> = ({shot, wrong}) => { const {f, fr} = useAt(shot);
  return <AbsoluteFill><Back shot={shot} /><div style={{position: 'absolute', top: 120, left: 150, width: 1620, display: 'grid', gridTemplateColumns: 'repeat(3, 500px)', gap: 60, transform: `scale(${1 + f * 0.0004})`}}>
    {HEAD.map((h, i) => { const s = sp(f, i * (wrong ? 5 : 9)); if (s < 0.02) return <div key={i} />; const r = (random('r' + i) - 0.5) * 7; const w = wrong ? sp(f, fr(320.6) + i * 7, 13, 220) : 0;
      return <div key={i} style={{opacity: s, transform: `rotate(${r}deg) scale(${1.2 - 0.2 * Math.min(1, s)})`, position: 'relative'}}><div style={{height: 285, borderRadius: 16, background: `linear-gradient(135deg, hsl(${[2, 28, 350, 14, 40, 0][i]} 62% 30%), #1a0c0c)`, border: '3px solid rgba(255,255,255,0.25)', padding: 28, display: 'flex', flexDirection: 'column', justifyContent: 'space-between', boxShadow: '0 20px 50px rgba(0,0,0,0.6)'}}><div style={{display: 'flex', justifyContent: 'space-between'}}><Icon name="snake" size={84} color="#ffd9a0" /><Icon name="play" size={64} color="#fff" /></div><Txt size={44} w={900} color="#ffe04d">{h}</Txt></div>
        {w > 0 ? <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><div style={{transform: `rotate(-10deg) scale(${1.4 - 0.4 * Math.min(1, w)})`, opacity: w, border: `7px solid ${RED}`, color: '#fff', background: 'rgba(190,30,36,0.92)', fontFamily: FONT, fontWeight: 900, fontSize: 46, padding: '6px 22px', borderRadius: 10}}>NOTO‘G‘RI</div></div> : null}</div>; })}</div>
    <Txt size={24} w={500} color="#c9d4d8" style={{position: 'absolute', right: 60, top: 40}}>Namunaviy sarlavhalar (aniq video yoki kanal emas)</Txt></AbsoluteFill>; };
const Sqm: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const n = interpolate(f, [fr(179.8), fr(182.6)], [0, 40], clamp); const q = sp(f, fr(181.6));
  return <AbsoluteFill><Back shot={shot} /><div style={{position: 'absolute', left: 150, top: 150, display: 'grid', gridTemplateColumns: 'repeat(8, 112px)', gap: 10, transform: 'perspective(1500px) rotateX(24deg)', transformOrigin: '50% 0%'}}>{Array.from({length: 40}, (_, i) => { const on = i < n; return <div key={i} style={{width: 112, height: 112, border: '2px solid rgba(255,255,255,0.4)', background: 'rgba(64,120,80,0.30)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{on ? <Icon name="snake" size={78} color={GOLD} stroke={1.8} /> : null}</div>; })}</div>
    <div style={{position: 'absolute', left: 1210, top: 170, width: 640, opacity: q}}><Txt size={38} w={700} color="#cfdadd">Mashhur da’vo:</Txt><Txt size={96} w={900}>1 m² = 1 ilon<span style={{color: GOLD}}>?</span></Txt><div style={{height: 3, background: 'rgba(255,255,255,0.3)', margin: '34px 0'}} /><Txt size={38} w={600} color="#cfdadd">Unda butun orolda</Txt><Txt size={92} w={900} color={GOLD}>430 000 ta</Txt><Txt size={38} w={600} color="#cfdadd">ilon bo‘lishi kerak edi</Txt></div>
    <Stamp text="TASDIQLANMAGAN" at={fr(184.7)} top={620} /></AbsoluteFill>; };
const Pop: React.FC<G> = ({shot}) => { const {f} = useAt(shot); const w = interpolate(f, [12, 45], [0, 1], ease); const X = (v: number) => 160 + (v / 6000) * 1600;
  return <AbsoluteFill><Back shot={shot} dim={0.66} /><Txt size={40} w={700} style={{position: 'absolute', top: 190, width: '100%', textAlign: 'center', letterSpacing: 6}}>ILMIY MANBALARDAGI TAXMINIY BAHOLAR</Txt><Txt size={130} w={900} color={GOLD} style={{position: 'absolute', top: 270, width: '100%', textAlign: 'center', opacity: interpolate(f, [8, 20], [0, 1], clamp)}}>≈ 2 000 – 4 000 ilon</Txt>
    <svg width={1920} height={1080} style={{position: 'absolute'}}><line x1={160} x2={1760} y1={580} y2={580} stroke="rgba(255,255,255,0.5)" strokeWidth={4} /><rect x={X(2000)} y={558} width={(X(4000) - X(2000)) * w} height={44} rx={22} fill={GOLD} />{[0, 1000, 2000, 3000, 4000, 5000, 6000].map((v) => <g key={v}><line x1={X(v)} x2={X(v)} y1={612} y2={630} stroke="#fff" strokeWidth={3} /><text x={X(v)} y={672} fill="#fff" fontFamily="Inter" fontWeight={600} fontSize={30} textAnchor="middle">{String(v).replace(/\B(?=(\d{3})+$)/g, ' ')}</text></g>)}</svg>
    <Txt size={40} w={700} style={{position: 'absolute', top: 730, width: '100%', textAlign: 'center', opacity: interpolate(f, [40, 52], [0, 1], clamp)}}>Aniq son — noma’lum</Txt></AbsoluteFill>; };
const Timeline: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const it = [['1909', 'Mayoq qurildi', 'light', 247.95], ['1920-yillar', 'Avtomatlashtirildi', 'gear', 248.9], ['So‘ng', 'Doimiy aholi yo‘q', 'leave', 250.3]] as const; const w = interpolate(f, [0, fr(250.6)], [0, 1400], ease);
  return <AbsoluteFill><Back shot={shot} dim={0.68} /><div style={{position: 'absolute', left: 260, top: 498, height: 6, width: w, background: GOLD}} />{it.map(([a, b, ic, at], i) => { const s = sp(f, fr(at)); return <div key={i} style={{position: 'absolute', left: 260 + i * 690 - 300, top: 210, width: 600, textAlign: 'center', opacity: s, transform: `translateY(${(1 - s) * 40}px)`}}><div style={{height: 200}}><Icon name={ic} size={170} color="#fff" /></div><div style={{width: 34, height: 34, borderRadius: 17, background: GOLD, border: '6px solid #06222c', margin: '62px auto 28px'}} /><Txt size={64} w={900} color={GOLD}>{a}</Txt><Txt size={40} w={600} style={{marginTop: 10}}>{b}</Txt></div>; })}</AbsoluteFill>; };
const Proof: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot);
  return <AbsoluteFill><Back shot={shot} dim={0.5} /><AbsoluteFill style={{alignItems: 'center', paddingTop: 210}}><Txt size={96} w={900} style={{opacity: sp(f, 4)}}>Ishonchli dalil</Txt></AbsoluteFill><Stamp text="YETARLI EMAS" at={fr(261.4)} top={400} /></AbsoluteFill>; };
const Split: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const s = sp(f, fr(279.1), 20, 120); const a = 960 + 954 * (1 - s); const dur = (shot.e - shot.s) * FPS;
  return <AbsoluteFill style={{background: '#000'}}><div style={{position: 'absolute', left: 0, top: 0, width: a - 5, height: 1080, overflow: 'hidden'}}><div style={{position: 'absolute', width: 1920, height: 1080, left: (a - 1920) / 2}}><Picture shot={{...shot, sfx: undefined}} file={shot.left!} /></div><AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.7), rgba(0,0,0,0) 45%)'}} /><div style={{position: 'absolute', left: 60, top: 660}}><Txt size={34} w={700} color={GOLD}>1-TUR</Txt><Txt size={56}>Oltin nayzabosh</Txt><Txt size={30} w={600}>zaharli</Txt></div></div>
    <div style={{position: 'absolute', left: a + 5, top: 0, width: 955, height: 1080, overflow: 'hidden'}}><div style={{position: 'absolute', width: 1920, height: 1080, left: -480}}><Picture shot={{...shot, sfx: undefined}} file={shot.right!} /></div><AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(0,0,0,0.7), rgba(0,0,0,0) 45%)'}} /><div style={{position: 'absolute', left: 60, top: 660}}><Txt size={34} w={700} color="#8fd3a8">2-TUR</Txt><Txt size={56} style={{fontStyle: 'italic'}}>Dipsas albifrons</Txt><Txt size={30} w={600}>zaharsiz, salyangozxo‘r</Txt></div></div>
    <div style={{position: 'absolute', left: a - 5, top: 0, width: 10, height: 1080, background: GOLD}} /><SourceLabel text={shot.labelL!} dur={dur} />{s > 0.6 ? <SourceLabel text={shot.labelR!} dur={dur} right /> : null}</AbsoluteFill>; };
const Article: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const k = 2560 / 1100; const q = interpolate(f, [fr(300.6), fr(302.0)], [0, 1], ease); const z = 0.62 + 0.24 * q + f * 0.00012; const cx = 550 * k + (660 - 550) * k * q, cy = 360 * k + (735 - 360) * k * q;
  const hl = (x: number, y: number, w: number, at: number) => <div style={{position: 'absolute', left: x * k, top: (y - 12) * k, width: w * k * interpolate(f, [fr(at), fr(at) + 14], [0, 1], ease), height: 24 * k, background: 'rgba(255,205,40,0.55)', mixBlendMode: 'multiply', borderRadius: 6}} />;
  return <AbsoluteFill style={{background: '#efeeec', overflow: 'hidden'}}><div style={{position: 'absolute', width: 2560, height: 2820, transformOrigin: '0 0', transform: `translate(${960 - cx * z}px, ${470 - cy * z}px) scale(${z})`}}><Img src={staticFile('img/article.jpg')} style={{width: 2560}} />{hl(300, 221, 240, 298.3)}{hl(740, 738, 190, 303.2)}{hl(344, 763, 60, 303.6)}</div>
    <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(4,14,20,0.97) 0%, rgba(4,14,20,0.93) 21%, rgba(4,14,20,0) 34%)'}} />
    <Panel style={{position: 'absolute', right: 70, top: 70, padding: '20px 34px', opacity: sp(f, fr(303.2)), background: 'rgba(6,18,24,0.92)'}}><Txt size={96} w={900} color={GOLD}>{Math.round(interpolate(f, [fr(303.2), fr(304.4)], [0, 230], ease))}</Txt><Txt size={32} w={700}>ta manba tahlil qilingan</Txt></Panel></AbsoluteFill>; };
const Dots: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const p = interpolate(f, [fr(306.7), fr(309.2)], [0, 1], ease); const n = Math.round(217 * p);
  return <AbsoluteFill><Back shot={shot} /><div style={{position: 'absolute', left: 120, top: 130, display: 'grid', gridTemplateColumns: 'repeat(23, 34px)', gap: 11}}>{Array.from({length: 230}, (_, i) => <div key={i} style={{width: 34, height: 56, borderRadius: 6, background: i < n ? RED : 'rgba(190,220,228,0.55)', opacity: sp(f, i * 0.05), transform: `scale(${i < n && i > n - 14 ? 1.18 : 1})`}} />)}</div>
    <div style={{position: 'absolute', left: 1240, top: 230, width: 620}}><Txt size={230} w={900} color={RED} style={{fontVariantNumeric: 'tabular-nums'}}>{Math.round(94 * p)}%</Txt><Txt size={46} w={700} style={{opacity: interpolate(f, [fr(309.5), fr(309.9)], [0, 1], clamp)}}>noto‘g‘ri ma’lumot bor</Txt><Txt size={32} w={600} color="#c9d4d8" style={{marginTop: 18}}>230 manbadan 217 tasi</Txt></div>
    <SourceLabel text="Manba: Borges, Banci, Marques — An. Acad. Bras. Ciênc., 2026" dur={(shot.e - shot.s) * FPS} /></AbsoluteFill>; };
const CR: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const L = [['LC', '#4d9a57'], ['NT', '#9db14a'], ['VU', '#d6b23c'], ['EN', '#dd8437'], ['CR', '#d63a3a'], ['EW', '#5c4a58'], ['EX', '#2b2b2e']]; const s = sp(f, fr(335.7) - 6, 12, 170);
  return <AbsoluteFill><Back shot={shot} dim={0.42} /><div style={{position: 'absolute', top: 210, width: '100%', display: 'flex', justifyContent: 'center', gap: 22}}>{L.map(([a, c], i) => { const e = sp(f, 4 + i * 4); const on = a === 'CR'; return <div key={a} style={{width: 150, height: 150, borderRadius: 75, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: e * (on ? 1 : 1 - 0.55 * s), transform: `scale(${on ? 1 + 0.38 * s : e})`, margin: on ? `0 ${30 * s}px` : 0, border: on ? '6px solid #fff' : '3px solid rgba(255,255,255,0.4)'}}><Txt size={58} w={900}>{a}</Txt></div>; })}</div>
    <Txt size={74} w={900} color="#ff7a72" style={{position: 'absolute', top: 480, width: '100%', textAlign: 'center', opacity: s}}>Yo‘qolib ketish xavfi ostida</Txt><Txt size={34} w={600} style={{position: 'absolute', top: 580, width: '100%', textAlign: 'center', opacity: s}}>CR — “Critically Endangered”, IUCN tasnifi</Txt></AbsoluteFill>; };
const Habitat: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const r = interpolate(f, [8, 40], [900, 400], ease); const o = interpolate(f, [8, 20], [0, 1], clamp);
  return <AbsoluteFill style={{background: '#08304a'}}><Img src={staticFile('geo/island.jpg')} style={{position: 'absolute', width: 1920, top: -10, transform: `scale(${1 + f * 0.0006})`}} /><svg width={1920} height={1080} style={{position: 'absolute'}}><defs><mask id="m"><rect width={1920} height={1080} fill="#fff" /><circle cx={952} cy={490} r={r} fill="#000" /></mask></defs><rect width={1920} height={1080} fill="rgba(2,10,16,0.6)" mask="url(#m)" /><circle cx={952} cy={490} r={r} fill="none" stroke={GOLD} strokeWidth={5} strokeDasharray="18 12" opacity={o} transform={`rotate(${f * 0.25} 952 490)`} />
    <g opacity={sp(f, 30)}><line x1={1470} x2={1470 + 500 / 2.868 * isl} y1={800} y2={800} stroke="#fff" strokeWidth={5} /><text x={1470} y={784} fill="#fff" fontFamily="Inter" fontWeight={700} fontSize={26}>500 m</text></g></svg>
    <div style={{position: 'absolute', left: 84, top: 90, opacity: sp(f, fr(338.4))}}><Txt size={34} w={700} style={{letterSpacing: 6}}>BUTUN YASHASH HUDUDI</Txt><Txt size={110} w={900} color={GOLD}>0,43 km²</Txt></div></AbsoluteFill>; };
const CTA: React.FC<G> = ({shot}) => { const {f, fr} = useAt(shot); const a = sp(f, 3), b = sp(f, fr(410.4), 12, 170); const click = f > fr(411.0) ? interpolate(f, [fr(411.0), fr(411.0) + 4, fr(411.0) + 10], [1, 0.92, 1], clamp) : 1; const gone = interpolate(f, [fr(408.9), fr(409.4)], [1, 0], clamp);
  return <AbsoluteFill><Back shot={shot} dim={0.28} /><div style={{position: 'absolute', top: 300, width: '100%', display: 'flex', justifyContent: 'center', opacity: gone}}><Panel style={{padding: '40px 64px', display: 'flex', alignItems: 'center', gap: 36, opacity: a, transform: `translateY(${(1 - a) * 80}px)`}}><Icon name="chat" size={130} color={GOLD} /><Txt size={64}>Fikringizni yozing</Txt></Panel></div>
    <div style={{position: 'absolute', top: 310, width: '100%', display: 'flex', justifyContent: 'center', gap: 34, alignItems: 'center', opacity: b, transform: `scale(${(0.7 + 0.3 * b) * click})`}}><div style={{background: f > fr(411.1) ? '#5a6469' : '#e11d24', borderRadius: 60, padding: '30px 72px', boxShadow: '0 20px 50px rgba(0,0,0,0.5)'}}><Txt size={70} w={900}>{f > fr(411.1) ? 'OBUNA BO‘LINDI' : 'OBUNA BO‘LING'}</Txt></div><div style={{transform: `rotate(${f > fr(411.1) ? Math.sin(f * 0.9) * 14 : 0}deg)`}}><Icon name="bell" size={130} color={GOLD} /></div></div></AbsoluteFill>; };
const Credits: React.FC<G> = () => { const f = useCurrentFrame(); const h = Math.ceil(CREDITS.length / 2);
  return <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 30%, #0d3340 0%, #030b10 90%)', opacity: interpolate(f, [0, 10, 250, 266], [0, 1, 1, 0], clamp)}}><Txt size={60} w={900} color={GOLD} style={{position: 'absolute', top: 70, width: '100%', textAlign: 'center', letterSpacing: 8}}>VIDEO MANBALARI</Txt><Txt size={26} w={500} color="#b9c9cf" style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center'}}>Footage sources · barcha havolalar va litsenziyalar video tavsifida</Txt>
    {[CREDITS.slice(0, h), CREDITS.slice(h)].map((c, j) => <div key={j} style={{position: 'absolute', top: 230, left: j ? 1000 : 120, width: 830}}>{c.map((l, i) => <div key={i} style={{fontFamily: FONT, fontSize: 27, fontWeight: 500, color: '#fff', lineHeight: '46px', whiteSpace: 'nowrap', opacity: interpolate(f, [6 + i * 1.5, 16 + i * 1.5], [0, 1], clamp)}}>{l}</div>)}</div>)}
    <Txt size={24} w={500} color="#b9c9cf" style={{position: 'absolute', bottom: 60, width: '100%', textAlign: 'center'}}>Musiqa va tovush effektlari shu video uchun maxsus yaratilgan · Xarita va infografikalar ochiq ma’lumotlar asosida</Txt></AbsoluteFill>; };
const MAP: Record<string, React.FC<G>> = {cards: Cards, title: Title, name: Name, map35: Map35, area: Area, species: Species, endemic: Endemic, years: Years, prey: Prey, lancehead: Lancehead, venom: Venom, rumors: Rumors, rumors2: (p) => <Rumors {...p} wrong />, sqm: Sqm, pop: Pop, timeline: Timeline, proof: Proof, split: Split, article: Article, dots: Dots, cr: CR, habitat: Habitat, cta: CTA, credits: Credits};
export const Graphic: React.FC<G> = ({shot}) => { const C = MAP[shot.g!]; return <C shot={shot} />; };
