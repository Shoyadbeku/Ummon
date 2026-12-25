import React, {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Audio, Easing, Freeze, OffthreadVideo, Sequence, cancelRender, continueRender, delayRender, random, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, Finish, LightLeak, Pic, Tag, Words, inOut, lerp, out3, shake, useSpring, useT} from './lib';
import {Chalk, DONE, Roller, Sketch, WallCam, names} from './Wall';
import map from './data/map.json';

/* ================= Lavha (video) ================= */
const V: React.FC<{n: string; at: number; to: number; z?: [number, number]; o?: string; hits?: [number, number][]; dim?: number; half?: boolean; freeze?: number; filter?: string}> =
  ({n, at, to, z = [1.03, 1.12], o = '50% 42%', hits = [], dim = 0, half, freeze, filter}) => {
    const t = useT(); const {fps} = useVideoConfig(); const s = shake(t, hits); const k = lerp(t, at, to, z[0], z[1], Easing.out(Easing.quad));
    const punch = 1 + 0.07 * Math.exp(-(t - at) * 11);
    const vid = <OffthreadVideo muted src={staticFile(`clips/${n}.mp4`)} style={{width: 1080, height: half ? 960 : 1920, objectFit: 'cover'}} />;
    return <div style={{position: half ? 'relative' : 'absolute', inset: 0, width: 1080, height: half ? 960 : 1920, overflow: 'hidden'}}>
      <div style={{width: '100%', height: '100%', transformOrigin: o, transform: `translate(${s.x}px,${s.y}px) rotate(${s.r}deg) scale(${k * punch})`, filter}}>
        <Sequence from={Math.round(at * fps)} layout="none">{freeze ? <FreezeAfter f={Math.round(freeze * fps)}>{vid}</FreezeAfter> : vid}</Sequence>
      </div>
      {dim ? <AbsoluteFill style={{background: `linear-gradient(180deg, rgba(8,6,5,${dim * 0.55}) 0%, rgba(8,6,5,0) 32%, rgba(8,6,5,0) 46%, rgba(8,6,5,${dim}) 88%)`}} /> : null}
    </div>;
  };
const FreezeAfter: React.FC<{f: number; children: React.ReactNode}> = ({f, children}) => { const c = useCurrentFrame(); return <Freeze frame={Math.min(c, f)}>{children}</Freeze>; };

const Mono: React.FC<{at: number; children: React.ReactNode}> = ({at, children}) => { const t = useT(); const m = lerp(t, at, at + 0.12, 0, 1); return <AbsoluteFill style={{filter: m > 0 ? `grayscale(${m}) contrast(${1 + m * 0.25}) brightness(${1 + m * 0.1})` : undefined}}>{children}</AbsoluteFill>; };

/* ================= Sahnalar ================= */
const HOOK_W = names([[90, 91], [92, 93], [0.86, 3.35]]).slice(2).map((w) => ({...w, x: 165, y: 1060, size: 305}));
const HookWall: React.FC = () => { const t = useT();
  return <WallCam cam={[[0.86, 1.75, 235, 60], [1.42, 1.5, 200, 40], [2.3, 1.62, 60, 20], [3.2, 1.05, 0, 0], [3.6, 1.35, 0, -40]]} light={1.02}>
    <Chalk id="hk" items={HOOK_W} /><AbsoluteFill style={{background: 'rgba(5,10,16,1)', opacity: lerp(t, 3.3, 3.6, 0, 0.35)}} /></WallCam>; };

const Ring: React.FC = () => <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, filter: 'drop-shadow(0 6px 24px rgba(0,0,0,.45))'}}>
  <Sketch d="M470 420 a118 118 0 1 1 -0.1 0" a={6.0} b={6.7} w={20} /><Sketch d="M622 420 a118 118 0 1 1 -0.1 0" a={6.25} b={6.95} w={20} c={C.cream} /></svg>;

const Photo: React.FC<{src: string; at: number; to: number; w: number; h: number; rot?: number}> = ({src, at, to, w, h, rot = -4}) => {
  const t = useT(); const s = useSpring(at, 13, 120, 0.8); const d = lerp(t, at, to, 0, 1, (n) => n);
  return <AbsoluteFill style={{perspective: 1600}}>
    <AbsoluteFill style={{overflow: 'hidden'}}><Pic src={src} style={{position: 'absolute', width: '135%', height: '135%', left: '-17%', top: '-17%', objectFit: 'cover', filter: 'blur(34px) brightness(.42) saturate(.7)', transform: `scale(${1.1 + d * 0.1})`}} /></AbsoluteFill>
    <div style={{position: 'absolute', left: (1080 - w) / 2 - 26, top: 880 - h / 2, padding: '26px 26px 96px', background: '#F4EEE1', boxShadow: '0 40px 90px rgba(0,0,0,.6), 0 8px 20px rgba(0,0,0,.4)',
      transform: `translateY(${(1 - s) * 900}px) rotateY(${(1 - s) * 40 - 9 + d * 15}deg) rotateX(${5 - d * 7}deg) rotate(${rot + (1 - s) * 14}deg) scale(${0.98 + d * 0.09})`}}>
      <div style={{width: w, height: h, overflow: 'hidden'}}><Pic src={src} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.12 - d * 0.08})`, filter: 'contrast(1.05) sepia(.12)'}} /></div>
      <div style={{position: 'absolute', inset: 0, background: `linear-gradient(${115}deg, transparent ${d * 90 - 10}%, rgba(255,255,255,.28) ${d * 90 + 8}%, transparent ${d * 90 + 26}%)`}} />
    </div></AbsoluteFill>;
};

const W3 = names([[9.66, 10.74], [10.8, 11.1], [11.12, 11.92]]);
const NamesWall: React.FC = () => { const t = useT(); return <WallCam cam={[[9.35, 1.7, 230, 230], [10.6, 1.4, 60, 150], [11.1, 1.4, 60, 20], [11.95, 1.4, -60, -130], [12.7, 1.0, 0, 0], [13.7, 1.09, 0, 0]]}><Chalk id="w3" items={W3} glow={lerp(t, 12.2, 12.9, 0, 0.75)} /></WallCam>; };

const Question: React.FC = () => { const t = useT(); return <AbsoluteFill>{[[150, 380, 260, 13.8, -14], [790, 300, 340, 14.05, 12], [840, 900, 200, 14.3, 20], [90, 860, 180, 14.5, -8]].map(([x, y, s, at, r], i) => { if (t < at) return null; const p = lerp(t, at, at + 0.35, 0, 1, Easing.out(Easing.back(2.4)));
  return <div key={i} style={{position: 'absolute', left: x, top: y, fontFamily: 'Anton', fontSize: s, lineHeight: 1, color: i % 2 ? C.gold : C.cream, transform: `scale(${p}) rotate(${r + Math.sin(t * 3 + i) * 5}deg) translateY(${-(t - at) * 26}px)`, textShadow: '0 10px 40px rgba(0,0,0,.6)'}}>?</div>; })}</AbsoluteFill>; };

const GuardWall: React.FC = () => { const t = useT(); return <WallCam cam={[[16.6, 1.22, 0, 0], [19.4, 1.04, 0, 0]]} light={0.9}>
  <Chalk id="w4" items={DONE} tip={false} glow={lerp(t, 17.1, 17.6, 0, 1)} />
  <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
    <Sketch d="M60 560 C300 500 800 480 1010 545 C1050 800 1045 1150 1015 1385 C760 1450 300 1455 70 1405 C30 1120 25 820 62 552" a={17.1} b={17.95} w={13} />
    <Sketch d="M48 575 C320 520 790 505 1024 560 C1036 820 1030 1130 1000 1400 C740 1432 310 1436 58 1390 C46 1110 40 810 50 570" a={17.4} b={18.25} w={7} o={0.7} /></svg></WallCam>; };

const Tally: React.FC = () => { const t = useT(); const p = Math.max(0, t - 19.2); const day = 0.5 + 0.5 * Math.sin(p * 11); const sx = ((p * 1250) % 2400) - 1000;
  const marks = Array.from({length: 25}); return <WallCam cam={[[19.2, 1.05, 0, 0], [21.2, 1.13, 0, 20]]} light={0.62 + day * 0.42}
    over={<AbsoluteFill style={{background: `linear-gradient(180deg, rgba(20,40,90,${0.42 * (1 - day)}), rgba(255,150,60,${0.2 * day}))`}} />}>
    <Chalk id="w5" items={DONE} tip={false} opacity={lerp(t, 19.2, 21, 1, 0.62)} />
    <div style={{position: 'absolute', left: sx, top: -200, width: 720, height: 2300, transform: 'skewX(-24deg)', opacity: 0.55 * day, filter: 'blur(9px)', background: 'linear-gradient(90deg, transparent, rgba(255,226,160,.75) 6%, rgba(255,226,160,.75) 46%, rgba(20,20,20,.35) 47%, rgba(20,20,20,.35) 53%, rgba(255,226,160,.75) 54%, rgba(255,226,160,.75) 94%, transparent)', mixBlendMode: 'soft-light'}} />
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>{marks.map((_, i) => { const g = Math.floor(i / 5), k = i % 5; const x = 130 + g * 172 + k * 30, y = 1510; const at = 19.35 + i * 0.062; return k < 4 ? <Sketch key={i} d={`M${x + random(`a${i}`) * 6} ${y + random(`b${i}`) * 12} L${x + random(`c${i}`) * 8 - 4} ${y + 150}`} a={at} b={at + 0.08} w={11} c="#FBF8F0" o={0.9} /> : <Sketch key={i} d={`M${x - 136} ${y + 120} L${x - 8} ${y + 22}`} a={at} b={at + 0.08} w={11} c={C.gold} />; })}</svg></WallCam>; };

const PASSES = [{a: 25.0, b: 25.75, y: 700, dir: 1 as const}, {a: 25.98, b: 26.6, y: 1010, dir: -1 as const}, {a: 26.78, b: 27.42, y: 1310, dir: 1 as const}];
const RollWall: React.FC = () => { const t = useT(); const s = shake(t, [[25.0, 9], [25.98, 9], [26.78, 12]]); return <WallCam cam={[[24.85, 1.18, 0, 60], [26.7, 1.05, 0, 0], [27.7, 1.0, 0, 0]]}>
  <AbsoluteFill style={{transform: `translate(${s.x}px,${s.y}px)`}}><Chalk id="w6" items={DONE} tip={false} /><Roller passes={PASSES} /></AbsoluteFill></WallCam>; };

const Stamp: React.FC = () => { const t = useT(); const at = 29.62; if (t < at) return null; const p = lerp(t, at, at + 0.13, 2.7, 1, Easing.in(Easing.cubic));
  return <div style={{position: 'absolute', left: 70, top: 1330, width: 940, textAlign: 'center', transform: `rotate(-9deg) scale(${p})`, opacity: lerp(t, at, at + 0.08, 0, 1)}}>
    <div style={{display: 'inline-block', border: `15px solid ${C.red}`, borderRadius: 24, padding: '18px 46px 26px', fontFamily: 'Anton', color: C.red, fontSize: 178, lineHeight: 1.05, background: 'rgba(12,8,6,.62)', WebkitMaskImage: `url(${staticFile('img/chalk.png')})`, WebkitMaskSize: '1200px', maskMode: 'luminance' as never}}>
      <div style={{fontSize: 108}}>OXIRGI</div>ISH KUNI</div></div>; };

/* Bo'yoq ko'chib, tagidan ismlar chiqadi */
const SH = (() => { const P: {p: number[][]; cx: number; cy: number; i: number}[] = []; const nx = 9, ny = 15; const v = (i: number, j: number) => [(-60 + (i * 1200) / nx) + (random(`px${i}-${j}`) - 0.5) * 100, (-60 + (j * 2040) / ny) + (random(`py${i}-${j}`) - 0.5) * 100];
  for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) { const a = v(i, j), b = v(i + 1, j), c = v(i + 1, j + 1), d = v(i, j + 1); const f = random(`f${i}${j}`) > 0.5; for (const tr of f ? [[a, b, c], [a, c, d]] : [[a, b, d], [b, c, d]]) P.push({p: tr, cx: tr.reduce((s, q) => s + q[0], 0) / 3, cy: tr.reduce((s, q) => s + q[1], 0) / 3, i: P.length}); } return P; })();
/* Parchalar canvas'da chiziladi: SVG pattern + aylantirish Chrome xotirasini to'ldirib yuborgan edi */
const PAD = 200;
let paint: HTMLCanvasElement | null = null;
const Shards: React.FC<{t: number; T0: number}> = ({t, T0}) => {
  const ref = useRef<HTMLCanvasElement>(null); const [h] = useState(() => delayRender('paint.jpg')); const [ok, setOk] = useState(!!paint);
  useEffect(() => { if (paint) { continueRender(h); return; } const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = 1080 + 2 * PAD; c.height = 1920 + 2 * PAD; const x = c.getContext('2d')!; x.filter = 'brightness(1.12)'; const k = Math.max(c.width / im.width, c.height / im.height); x.drawImage(im, (c.width - im.width * k) / 2, (c.height - im.height * k) / 2, im.width * k, im.height * k); paint = c; setOk(true); continueRender(h); }; im.onerror = () => cancelRender(new Error('paint.jpg yuklanmadi')); im.src = staticFile('img/paint.jpg'); }, [h]);
  useLayoutEffect(() => { const x = ref.current?.getContext('2d'); if (!x || !ok || !paint) return; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, 1080 + 2 * PAD, 1920 + 2 * PAD); x.lineJoin = 'round';
    for (const s of SH) { const d = Math.hypot(s.cx - 540, s.cy - 1000); const at = T0 + d / 1500 + random(`t${s.i}`) * 0.28; const q = Math.max(0, t - at); if (q > 1.3) continue; const vx = (s.cx - 540) * 0.5 + (random(`vx${s.i}`) - 0.5) * 240; const dy = -150 * q + 2300 * q * q; if (s.cy + dy > 2250) continue; const crack = t > T0 - 0.12 + d / 2600;
      x.setTransform(1, 0, 0, 1, PAD + s.cx + vx * q, PAD + s.cy + dy); x.rotate(((random(`ro${s.i}`) - 0.5) * 520 * q * Math.PI) / 180); x.translate(-s.cx, -s.cy); x.globalAlpha = Math.max(0, 1 - Math.max(0, q - 0.9) * 2);
      x.beginPath(); s.p.forEach((q2, k) => (k ? x.lineTo(q2[0], q2[1]) : x.moveTo(q2[0], q2[1]))); x.closePath(); x.save(); x.clip(); x.drawImage(paint, -PAD, -PAD); x.restore(); x.strokeStyle = crack ? 'rgba(40,26,14,.85)' : 'rgba(207,196,176,.9)'; x.lineWidth = crack ? 2.6 : 1.2; x.stroke(); } }, [t, T0, ok]);
  return <canvas ref={ref} width={1080 + 2 * PAD} height={1920 + 2 * PAD} style={{position: 'absolute', left: -PAD, top: -PAD}} />;
};
const PeelWall: React.FC = () => { const t = useT(); const T0 = 32.42; const thread = 'M870 715 C1010 760 1000 930 860 960 C700 992 760 860 640 890 C500 925 560 1035 420 1045 C250 1057 100 1010 130 1120 C145 1175 185 1180 220 1165'; const tie = lerp(t, 33.75, 34.72, 0, 1); const pl = t > 34.72 ? Math.exp(-(t - 34.72) * 4) : 0;
  return <WallCam cam={[[32.2, 1.16, 0, 0], [34.6, 1.03, 0, 0], [35.6, 1.12, 0, 0]]} light={1.05}>
    <Chalk id="w7" items={DONE} tip={false} glow={lerp(t, 33.2, 34.2, 0, 0.7) + pl * 0.7} />
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, overflow: 'visible', filter: `drop-shadow(0 8px 10px rgba(0,0,0,.45))`}}>
      <g transform="rotate(-4 540 960)"><Sketch d={thread} a={33.7} b={34.7} w={13 + pl * 9} c={C.red} />
      {tie > 0.98 ? <g transform={`translate(640 893) scale(${1 + pl * 0.8})`}><circle r={26} fill={C.red} /><path d="M0 0 C-70 -80 -120 -20 0 0 C70 -80 120 -20 0 0" fill="none" stroke={C.red} strokeWidth={13} /></g> : null}</g></svg>
    {t < 35 ? <Shards t={t} T0={T0} /> : null}</WallCam>; };

const Fan: React.FC = () => { const s = useSpring(37.3, 10, 160, 0.8); const t = useT(); if (t < 37.25) return null; return <div style={{position: 'absolute', left: 70, top: 285, width: 270, height: 270, borderRadius: 140, background: C.red, transform: `scale(${s}) rotate(${-12 + (1 - s) * 160}deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', color: C.cream, fontSize: 142, boxShadow: '0 20px 60px rgba(0,0,0,.5)', outline: `6px solid ${C.cream}`, outlineOffset: -20}}>№1</div>; };

const Wave: React.FC = () => { const t = useT(); const a = lerp(t, 42.35, 42.8, 0, 1, out3); return <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
  {Array.from({length: 41}).map((_, i) => { const x = 60 + i * 24; const env = Math.sin((Math.PI * i) / 40) ** 0.8; const h = 14 + 170 * env * Math.abs(Math.sin(t * 9 + i * 0.55) * Math.cos(t * 5.3 + i * 0.31)) * a; return <rect key={i} x={x} y={1180 - h / 2} width={13} height={h} rx={6.5} fill={C.gold} opacity={0.95 * a} />; })}</svg>; };

const Path: React.FC = () => { const t = useT(); return <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, filter: 'drop-shadow(0 4px 14px rgba(0,0,0,.5))'}}>
  <circle cx={170} cy={210} r={lerp(t, 49.2, 49.7, 0, 175, out3)} fill="none" stroke={C.gold} strokeWidth={9} strokeDasharray="34 20" transform={`rotate(${t * 40} 170 210)`} /></svg>; };

const MapScene: React.FC = () => { const t = useT(); const A = map.pts.chortoq, B = map.pts.toshkent; const p = lerp(t, 53.55, 54.45, 0, 1); const z = lerp(t, 52.6, 53.5, 0.62, 1.18, out3) + lerp(t, 53.5, 55.1, 0, 0.12); const ctl = [(A[0] + B[0]) / 2 + 10, A[1] - 330];
  const q = (k: number) => [(1 - k) ** 2 * A[0] + 2 * k * (1 - k) * ctl[0] + k * k * B[0], (1 - k) ** 2 * A[1] + 2 * k * (1 - k) * ctl[1] + k * k * B[1]]; const h = q(p); const arc = `M${A} Q${ctl} ${B}`;
  const pin = (P: number[], at: number, l: string, dy: number, c: string, dx = 0) => { if (t < at) return null; const s = lerp(t, at, at + 0.35, 0, 1, Easing.out(Easing.back(2))); const r = (t - at) % 1.1; return <g transform={`translate(${P[0]} ${P[1]})`}><circle r={16 + r * 80} fill="none" stroke={c} strokeWidth={5} opacity={1 - r / 1.1} /><circle r={19 * s} fill={c} stroke={C.cream} strokeWidth={6} /><text x={dx} y={dy} textAnchor="middle" fontFamily="Anton" fontSize={70 * s} fill={C.cream} stroke="#0b1a22" strokeWidth={13} paintOrder="stroke">{l}</text></g>; };
  return <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, #1d4356, #0a161e 78%)', perspective: 1700, overflow: 'hidden'}}>
    <AbsoluteFill style={{transform: `rotateX(${lerp(t, 52.6, 54, 34, 17)}deg) rotateZ(${lerp(t, 52.6, 55.1, -5, 1.5)}deg) scale(${z}) translate(${lerp(t, 53.4, 54.6, 0, 40)}px, 40px)`}}>
      <svg width={1080} height={1920} style={{overflow: 'visible', position: 'absolute'}}>
        {map.other.map((d, i) => <path key={i} d={d.d} fill="#1b3c4d" stroke="#33657b" strokeWidth={1.6} />)}
        <g transform="translate(0 16)">{map.uz.map((d, i) => <path key={i} d={d.d} fill="#071018" stroke="#071018" strokeWidth={8} />)}</g>
        {map.uz.map((d, i) => <path key={i} d={d.d} fill={d.n === 'Namangan' ? '#b9582c' : d.n === 'Tashkent' ? '#c98f2b' : '#2f6b80'} stroke="#8fc3d1" strokeWidth={2.4} />)}
        <path d={arc} fill="none" stroke="rgba(0,0,0,.35)" strokeWidth={14} strokeDasharray="2 26" strokeLinecap="round" transform="translate(6 20)" />
        <path d={arc} fill="none" stroke={C.cream} strokeWidth={12} strokeLinecap="round" pathLength={1} strokeDasharray={`${p} 2`} />
        {pin(A, 52.95, 'CHORTOQ', 105, C.red, 0)}{pin(B, 54.35, 'TOSHKENT', 105, C.gold, 40)}
        {p > 0 && p < 1 ? <circle cx={h[0]} cy={h[1]} r={24} fill={C.gold} stroke="#fff" strokeWidth={7} /> : null}
      </svg></AbsoluteFill>
    <Age /></AbsoluteFill>; };
const Age: React.FC = () => { const t = useT(); const n = Math.round(lerp(t, 52.75, 53.3, 1, 10, Easing.out(Easing.quad))); const s = 1 + 0.25 * Math.exp(-Math.max(0, t - 53.3) * 9) * (t > 53.3 ? 1 : 0);
  return <div style={{position: 'absolute', left: 70, top: 270, display: 'flex', alignItems: 'flex-end', gap: 26, fontFamily: 'Anton', color: C.cream, textShadow: '0 12px 50px rgba(0,0,0,.6)'}}><div style={{fontSize: 400, lineHeight: 0.95, color: C.gold, transform: `scale(${s})`, transformOrigin: '0 100%', fontVariantNumeric: 'tabular-nums'}}>{n}</div><div style={{fontSize: 130, lineHeight: 1.15}}>YOSHIDA</div></div>; };

const Split: React.FC = () => { const t = useT(); const a = lerp(t, 58.3, 58.65, -960, 0, out3), b = lerp(t, 59.72, 60.05, 960, 0, out3); const m = lerp(t, 59.72, 60.05, 1, 0, out3); const s = shake(t, [[60.0, 16]]);
  return <AbsoluteFill style={{background: C.ink, transform: `translate(${s.x}px,${s.y}px)`}}>
    <AbsoluteFill style={{opacity: m > 0.01 ? 1 : 0, transform: 'scale(1.1)'}}><V n="s12_ali" at={58.3} to={61.5} filter="blur(38px) brightness(.45)" /></AbsoluteFill>
    <div style={{position: 'absolute', left: 0, top: a + m * 480, width: 1080, height: 960, overflow: 'hidden'}}><V n="s12_ali" at={58.3} to={61.5} half z={[1.04, 1.14]} o="50% 40%" /></div>
    <div style={{position: 'absolute', left: 0, top: 960 + b, width: 1080, height: 960, overflow: 'hidden'}}><V n="s12_ozo" at={58.6} to={61.5} half z={[1.12, 1.03]} o="50% 40%" /></div>
    <div style={{position: 'absolute', left: 0, top: 952, height: 16, width: 1080, background: C.red, transform: `scaleX(${lerp(t, 59.9, 60.3, 0, 1, out3)})`}} />
    <Tag text="ALISHER FAYZ" at={58.65} x={70} y={(690 + m * 480)} /><Tag text="OZODBEK NAZARBEKOV" at={60.15} x={70} y={1400} sub="ustozi" /></AbsoluteFill>; };

/* O'lchamlar taqqoslash infografikasi (raqam ovozda aytilmagan, shuning uchun faqat "=") */
const Same: React.FC = () => { const t = useT(); const row = (y: number, at: number, label: string, icon: React.ReactNode) => { const p = lerp(t, at, at + 0.4, 0, 1, out3), g = lerp(t, at + 0.12, at + 0.75, 0, 1), eq = lerp(t, 65.95, 66.2, 0, 1, Easing.out(Easing.back(2.6)));
  return <div style={{position: 'absolute', left: 60, right: 60, top: y, height: 480, opacity: p, transform: `translateY(${(1 - p) * 120}px)`}}>
    <div style={{fontFamily: 'Anton', fontSize: 92, color: C.cream, textAlign: 'center', letterSpacing: '.03em'}}>{label}</div>
    {[0, 1].map((k) => <div key={k} style={{position: 'absolute', top: 128, [k ? 'right' : 'left']: 0, width: 400, height: 350}}>
      <svg viewBox="0 0 400 270" width={400} height={270} style={{transform: k ? 'scaleX(-1)' : undefined}}><g fill={k ? C.gold : C.cream}>{icon}</g></svg>
      <svg width={400} height={60} style={{position: 'absolute', left: 0, top: 286}}><path d={`M${200 - 170 * g} 30 H${200 + 170 * g} M${200 - 170 * g} 8 v44 M${200 + 170 * g} 8 v44`} stroke={C.red} strokeWidth={9} strokeLinecap="round" />{Array.from({length: 11}).map((_, i) => Math.abs(i - 5) / 5 < g ? <path key={i} d={`M${30 + i * 34} 30 v-13`} stroke={C.red} strokeWidth={5} /> : null)}</svg></div>)}
    <div style={{position: 'absolute', left: 390, width: 180, top: 175, textAlign: 'center', fontFamily: 'Anton', fontSize: 230, lineHeight: 0.8, color: C.red, transform: `scale(${eq})`}}>=</div></div>; };
  const d = lerp(t, 64.2, 67.1, 0, 1, (n) => n);
  return <AbsoluteFill style={{background: C.blue}}><Pic src="img/ikkisi.jpg" style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', objectPosition: '40% 50%', filter: 'blur(22px) brightness(.3) saturate(.8)', transform: `scale(${1.2 + d * 0.12})`}} />
    <div style={{position: 'absolute', left: 60, right: 60, top: 268, display: 'flex', justifyContent: 'space-between', fontFamily: 'Inter Variable', fontWeight: 800, fontSize: 46, letterSpacing: '.02em'}}><span style={{width: 400, textAlign: 'center', color: C.cream}}>ALISHER</span><span style={{width: 400, textAlign: 'center', color: C.gold}}>USTOZI</span></div>
    {row(370, 64.3, 'OYOQ', <path d="M22 78 C22 58 40 52 60 54 L128 60 C150 62 158 74 170 88 C196 120 232 132 286 140 C348 150 380 168 382 204 L382 212 L150 212 L140 196 L132 232 L30 232 L30 200 C24 160 20 120 22 78 Z M382 222 L382 236 L156 236 L160 222 Z M176 84 l34 -20 M200 104 l34 -20 M226 120 l32 -20" stroke="currentColor" />)}
    {row(910, 64.92, 'KIYIM', <path d="M140 8 L172 0 L200 34 L228 0 L260 8 L330 40 C346 48 352 62 356 80 L386 236 L332 246 L306 130 L304 268 L208 268 L208 100 L200 60 L192 100 L192 268 L96 268 L94 130 L68 246 L14 236 L44 80 C48 62 54 48 70 40 Z" />)}
    {t > 65.85 ? <Words y={1470} size={150} align="center" lines={[[{w: 'BIR XIL', at: 65.95, c: C.gold}]]} /> : null}</AbsoluteFill>; };

const Film: React.FC<{children: React.ReactNode}> = ({children}) => { const t = useT(); const p = lerp(t, 67.0, 67.45, 0, 1, out3); return <AbsoluteFill>{children}
  <AbsoluteFill style={{pointerEvents: 'none', border: `solid rgba(9,7,6,.96)`, borderWidth: `${150 * p}px 0 ${150 * p}px 0`}} />{[0, 1].map((k) => <div key={k} style={{position: 'absolute', left: 0, width: 1080, height: 46, [k ? 'bottom' : 'top']: 48 * p - 20 * (1 - p) - 60 * (1 - p), backgroundImage: 'repeating-linear-gradient(90deg, transparent 0 26px, rgba(246,236,218,.85) 26px 78px, transparent 78px 104px)', backgroundPositionX: -t * 260, borderRadius: 8}} />)}</AbsoluteFill>; };
const Callout: React.FC = () => { const t = useT(); const a = lerp(t, 68.35, 68.75, 0, 1, out3); return <><svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}><path d="M420 1230 L560 1390 H980" fill="none" stroke={C.gold} strokeWidth={7} pathLength={1} strokeDasharray={`${a} 2`} /><circle cx={420} cy={1230} r={18 * a} fill={C.gold} /><circle cx={420} cy={1230} r={42 * a} fill="none" stroke={C.gold} strokeWidth={5} /></svg>
  <div style={{position: 'absolute', right: 95, top: 1404, clipPath: `inset(0 0 ${(1 - a) * 100}% 0)`, fontFamily: 'Anton', fontSize: 66, lineHeight: 1.15, color: C.cream, textAlign: 'right', textShadow: '0 6px 30px rgba(0,0,0,.85)'}}>USTOZINING<br />KIYIMIDA</div></>; };

const Twelve: React.FC = () => { const t = useT(); const n = Math.min(12, Math.floor(lerp(t, 72.62, 73.45, 0, 12.4, Easing.out(Easing.quad)))); const s = useSpring(72.6, 12, 170); const hit = t > 73.4 ? Math.exp(-(t - 73.4) * 8) : 0; if (t < 72.6) return null;
  return <div style={{position: 'absolute', left: 60, top: 990, display: 'flex', alignItems: 'flex-end', gap: 30, fontFamily: 'Anton', transform: `translateY(${(1 - s) * 300}px) scale(${1 + hit * 0.14})`, transformOrigin: '0 100%', textShadow: '0 14px 60px rgba(0,0,0,.75)'}}><span style={{fontSize: 520, lineHeight: 0.95, color: C.gold}}>{n}</span><span style={{fontSize: 210, lineHeight: 1.1, color: C.cream}}>YIL</span></div>; };
const PhoneOff: React.FC = () => { const t = useT(); const off = t > 75.02; const p = lerp(t, 74.2, 74.6, 0, 1, out3); const fl = off ? lerp(t, 75.02, 75.16, 1, 0) : 1; const x = lerp(t, 75.02, 75.25, 0, 1, out3), y = lerp(t, 75.16, 75.38, 0, 1, out3); const s = shake(t, [[75.05, 18]]);
  return <AbsoluteFill style={{perspective: 1500, transform: `translate(${s.x}px,${s.y}px)`}}><div style={{position: 'absolute', left: 285, top: 400, width: 510, height: 1010, borderRadius: 74, background: '#0b0c0e', border: '7px solid #6d747a', boxShadow: '0 60px 140px rgba(0,0,0,.75)', transform: `translateY(${(1 - p) * 1500}px) rotateY(${lerp(t, 74.2, 75.8, -30, 10)}deg) rotateZ(${lerp(t, 74.2, 75.8, 7, -3)}deg)`, overflow: 'hidden'}}>
    <div style={{position: 'absolute', inset: 16, borderRadius: 58, overflow: 'hidden', background: '#050506'}}><div style={{position: 'absolute', inset: 0, transform: `scaleY(${off ? Math.max(0.004, fl) : 1})`, opacity: off && fl <= 0 ? 0 : 1, filter: off ? 'brightness(2.4)' : undefined, background: 'linear-gradient(165deg,#3e7f96,#142c3a 60%,#0a141b)'}}>
      <div style={{textAlign: 'center', marginTop: 130, color: '#fff', fontFamily: 'Inter Variable', fontWeight: 600, fontSize: 40, opacity: 0.85}}>Kiruvchi qo‘ng‘iroq</div>
      <div style={{position: 'absolute', left: 145, top: 300, width: 180, height: 180, borderRadius: 100, background: C.cream}}><svg viewBox="0 0 24 24" width={110} style={{margin: 35}}><path fill="#142c3a" d="M12 12a4.6 4.6 0 1 0 0-9.2 4.6 4.6 0 0 0 0 9.2Zm0 2.2c-5 0-9 2.6-9 5.9V22h18v-1.9c0-3.300-4-5.900-9-5.900Z" /></svg></div>
      {[['#E8402A', 70], ['#3DBB62', 270]].map(([c, l], i) => <div key={i} style={{position: 'absolute', left: l as number, bottom: 110, width: 130, height: 130, borderRadius: 70, background: c as string, transform: i ? `rotate(${Math.sin(t * 40) * 12}deg)` : undefined}}><svg viewBox="0 0 24 24" width={70} style={{margin: 30, transform: i ? undefined : 'rotate(135deg)'}}><path fill="#fff" d="M6.600 10.800a15 15 0 0 0 6.600 6.600l2.200-2.200a1 1 0 0 1 1-.250 11.400 11.400 0 0 0 3.600.570 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.500a1 1 0 0 1 1 1c0 1.250.200 2.450.570 3.570a1 1 0 0 1-.250 1.020Z" /></svg></div>)}</div></div></div>
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, filter: 'drop-shadow(0 12px 30px rgba(0,0,0,.6))'}}>{x > 0 ? <path d={`M200 470 L${200 + 680 * x} ${470 + 870 * x}`} stroke={C.red} strokeWidth={54} strokeLinecap="round" /> : null}{y > 0 ? <path d={`M880 470 L${880 - 680 * y} ${470 + 870 * y}`} stroke={C.red} strokeWidth={54} strokeLinecap="round" /> : null}</svg></AbsoluteFill>; };

const Choice: React.FC = () => { const t = useT(); const a = lerp(t, 76.95, 77.3, 0, 1, out3), b = lerp(t, 78.45, 78.8, 0, 1, out3); const s = shake(t, [[77.56, 14], [78.86, 18]]); const div = 960 + lerp(t, 78.45, 78.8, 960, 0, out3);
  return <AbsoluteFill style={{overflow: 'hidden', background: C.ink, transform: `translate(${s.x}px,${s.y}px)`}}>
    <AbsoluteFill style={{transform: `scale(${1.2 - 0.12 * a})`}}><div style={{position: 'absolute', inset: 0, backgroundImage: `url(${staticFile('img/wall.jpg')})`, backgroundSize: 'cover', filter: 'brightness(.5)'}} /></AbsoluteFill>
    <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>{[[395, 400, 0, 5], [625, 470, 1, 3]].map(([x, y, k, n]) => { const r = lerp(t, 77.0 + k * 0.08, 77.75 + k * 0.1, 0, 1, out3); const rot = (1 - r) * 620 * (k ? -1 : 1) + (k ? 13 : -11) + Math.sin(t * 2 + k) * 2; const pips = n === 5 ? [[-50, -50], [50, 50], [-50, 50], [50, -50], [0, 0]] : [[-50, -50], [0, 0], [50, 50]]; return <g key={k} transform={`translate(${x + (1 - r) * (k ? 700 : -700)} ${y - Math.abs(Math.sin(r * Math.PI * 2)) * 190 * (1 - r)}) rotate(${rot})`}><rect x={-98} y={-98} width={196} height={196} rx={36} fill={C.cream} stroke="#0b1a22" strokeWidth={6} />{pips.map((p, i) => <circle key={i} cx={p[0]} cy={p[1]} r={17} fill={C.red} />)}</g>; })}</svg>
    <Words y={640} size={236} align="center" lines={[[{w: 'TASODIF', at: 77.54}]]} />
    <div style={{position: 'absolute', left: 0, top: div, width: 1080, height: 960, background: 'linear-gradient(160deg,#B92A17,#5d0f07)', overflow: 'hidden', boxShadow: '0 -20px 80px rgba(0,0,0,.6)'}}>
      <svg width={1080} height={960}><Sketch d="M-40 210 C160 120 300 300 450 210 C590 120 480 60 420 150 C370 240 640 260 660 160 C680 60 560 80 610 200 C680 320 900 110 1130 200" a={78.6} b={79.25} w={13} c={C.cream} /></svg></div>
    {t > 78.45 ? <Words y={1230} size={262} align="center" lines={[[{w: 'TAQDIR?', at: 78.84, c: C.gold}]]} /> : null}
    <div style={{position: 'absolute', left: 540 - 75, top: 885, width: 150, height: 150, borderRadius: 80, background: C.cream, color: C.ink, fontFamily: 'Inter Variable', fontWeight: 850, fontSize: 50, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${lerp(t, 78.6, 78.9, 0, 1, Easing.out(Easing.back(2)))})`, boxShadow: '0 12px 50px rgba(0,0,0,.6)'}}>yoki</div></AbsoluteFill>; };

const End: React.FC = () => { const t = useT(); return <WallCam cam={[[79.4, 1.14, 0, 0], [81.4, 1.03, 0, 0]]}>
  <AbsoluteFill style={{transform: 'translateY(-150px)'}}><Chalk id="w9" items={DONE} tip={false} glow={0.35} /></AbsoluteFill>
  <svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}><Sketch d="M130 1330 C400 1300 700 1302 930 1322 C985 1330 990 1370 985 1440 C980 1530 985 1560 920 1568 C740 1580 520 1580 420 1578 C380 1610 330 1655 250 1680 C290 1640 300 1610 300 1575 C220 1572 140 1575 112 1540 C85 1490 90 1410 100 1360 C105 1340 115 1332 135 1330" a={79.55} b={80.2} w={13} />
    {[0, 1, 2].map((k) => <circle key={k} cx={0} cy={0} r={0} />)}</svg>
  <Words y={1350} size={150} align="center" lines={[[{w: 'IZOHDA', at: 79.95}, {w: 'YOZING', at: 80.36, c: C.gold}]]} /></WallCam>; };

/* ================= Montaj jadvali ================= */
type Enter = 'cut' | 'whipL' | 'whipR' | 'whipU' | 'zoom' | 'brush';
const D: Record<Enter, number> = {cut: 0, whipL: 0.27, whipR: 0.27, whipU: 0.3, zoom: 0.3, brush: 0.4};
const v = (n: string, at: number, to: number, p: Partial<React.ComponentProps<typeof V>> = {}) => <V n={n} at={at} to={to} {...p} />;
export const EDL: {at: number; e: Enter; el: React.ReactNode}[] = [
  {at: 0, e: 'cut', el: <>{v('h_boy', 0, 0.95, {z: [1.42, 1.04], dim: 0.75, hits: [[0, 20]], o: '50% 38%'})}<Words y={1130} size={236} lines={[[{w: 'BOLALIGIDA', at: -0.13, s: 0.97}]]} /></>},
  {at: 0.88, e: 'whipL', el: <HookWall />},
  {at: 1.42, e: 'cut', el: <>{v('h_girl', 1.42, 2.35, {z: [1.22, 1.04], dim: 0.8, hits: [[1.42, 13]]})}<Words y={1050} size={190} lines={[[{w: 'BIR QIZNING', at: 1.42}], [{w: 'ISMI', at: 1.98, c: C.gold, s: 1.5}]]} /></>},
  {at: 2.32, e: 'zoom', el: <HookWall />},
  {at: 3.55, e: 'zoom', el: <>{v('s2_kids', 3.55, 4.5, {dim: 0.55})}<Words y={300} size={170} lines={[[{w: 'YILLAR', at: 3.62}, {w: 'O‘TIB', at: 3.92, c: C.gold}]]} /></>},
  {at: 4.42, e: 'cut', el: <>{v('s2_sil', 4.42, 5.95, {z: [1.12, 1.02]})}<Words y={300} size={196} lines={[[{w: 'AYNAN', at: 4.42}], [{w: 'SHU QIZ', at: 4.86, c: C.gold}]]} /></>},
  {at: 5.8, e: 'zoom', el: <>{v('s2_wed', 5.8, 7.6, {dim: 0.35, z: [1.0, 1.1]})}<Ring /><Words y={1290} size={150} lines={[[{w: 'TURMUSH', at: 5.86}], [{w: 'O‘RTOG‘I', at: 6.26, c: C.gold}]]} /></>},
  {at: 7.36, e: 'whipU', el: <><Photo src="img/bola.jpg" at={7.36} to={8.6} w={700} h={970} /><Tag text="ALISHER FAYZ" sub="bolaligi" at={7.62} x={80} y={1420} /></>},
  {at: 8.38, e: 'whipL', el: v('s3_run', 8.38, 9.7, {z: [1.12, 1.02], filter: 'sepia(.35) saturate(1.25) brightness(1.12)'})},
  {at: 9.4, e: 'whipR', el: <NamesWall />},
  {at: 13.6, e: 'whipU', el: <>{v('s4_int', 13.6, 15.7, {z: [1.02, 1.16], dim: 0.35})}<Question /></>},
  {at: 15.46, e: 'cut', el: <>{v('s4_buvi', 15.46, 17, {z: [1.12, 1.02], dim: 0.5})}<Tag text="BUVISI" at={15.86} x={80} y={1330} /></>},
  {at: 16.7, e: 'zoom', el: <><GuardWall /><Words y={270} size={205} align="center" lines={[[{w: 'O‘CHMASIN!', at: 17.24, c: C.gold}]]} outAt={19.1} /></>},
  {at: 19.25, e: 'cut', el: <Tally />},
  {at: 21.1, e: 'whipL', el: <>{v('s5_house', 21.1, 22.4, {dim: 0.55})}<Words y={1180} size={186} lines={[[{w: 'TO‘Y', at: 21.14, c: C.gold}], [{w: 'OLDIDAN', at: 21.4}]]} /></>},
  {at: 22.18, e: 'whipU', el: <>{v('s5_usta', 22.18, 23.7, {z: [1.16, 1.02]})}<Words y={1130} size={330} align="center" lines={[[{w: 'USTA', at: 22.24}]]} /></>},
  {at: 23.46, e: 'whipL', el: <>{v('s6_roll', 23.46, 25.3, {z: [1.02, 1.2], dim: 0.5})}<Words y={1200} size={184} lines={[[{w: 'BILMASDAN...', at: 24.24}]]} /></>},
  {at: 24.88, e: 'zoom', el: <RollWall />},
  {at: 27.62, e: 'whipU', el: v('s6_bobo', 27.62, 28.8, {z: [1.02, 1.14]})},
  {at: 28.62, e: 'cut', el: <><Mono at={29.66}>{v('s6_buvi', 28.62, 31.1, {z: [1.0, 1.24], freeze: 1.04, hits: [[29.74, 26]], o: '62% 45%'})}</Mono><Stamp /></>},
  {at: 31.0, e: 'cut', el: <>{v('s7_conc', 31.0, 32.5, {z: [1.18, 1.02], dim: 0.6, hits: [[31, 14]]})}<Words y={1210} size={200} lines={[[{w: 'ENG', at: 31.0}, {w: 'QIZIG‘I', at: 31.24, c: C.gold}]]} /></>},
  {at: 32.24, e: 'cut', el: <PeelWall />},
  {at: 35.5, e: 'zoom', el: v('s8_clap', 35.5, 37.1, {z: [1.12, 1.03]})},
  {at: 36.92, e: 'whipL', el: <>{v('s8_crowd', 36.92, 38.7, {dim: 0.75, z: [1.02, 1.12]})}<Fan /><Words y={1120} size={190} lines={[[{w: 'ENG KATTA', at: 36.95}], [{w: 'MUXLISI', at: 37.36, c: C.gold, s: 1.25}]]} /></>},
  {at: 38.46, e: 'whipR', el: v('s9_mus', 38.46, 40.8, {z: [1.02, 1.12]})},
  {at: 40.52, e: 'whipL', el: <>{v('s9_buvi', 40.52, 42.5, {dim: 0.85, z: [1.08, 1.0], o: '50% 30%'})}<div style={{position: 'absolute', left: 60, top: 930, fontFamily: 'Anton', fontSize: 330, lineHeight: 1, color: C.red}}>“</div><Words y={1110} size={138} lines={[[{w: 'NABIRAMGA HAM', at: 40.62}], [{w: 'NAVBAT', at: 41.3, c: C.gold}, {w: 'BERINGLAR', at: 41.68}]]} /></>},
  {at: 42.28, e: 'zoom', el: <>{v('s9_sing', 42.28, 45.2, {dim: 0.85, z: [1.02, 1.14], o: '50% 35%'})}<Wave /><Words y={1300} size={160} align="center" lines={[[{w: 'OVOZI', at: 42.36}, {w: 'JUDA', at: 42.94}], [{w: 'SHIRALI', at: 43.34, c: C.gold, s: 1.2}]]} /></>},
  {at: 44.9, e: 'whipL', el: <>{v('s10_gas', 44.9, 47.1, {dim: 0.6})}<Tag text="GASHTAKKA" at={46.06} x={80} y={1360} /></>},
  {at: 46.95, e: 'zoom', el: <>{v('s10_san', 46.95, 49.1, {dim: 0.6, z: [1.16, 1.02]})}<Tag text="HATTO SANATORIYGA" at={47.36} x={80} y={1360} /></>},
  {at: 48.88, e: 'whipR', el: <>{v('s10_hand', 48.88, 51.3, {dim: 0.55, z: [1.02, 1.1]})}<Path /><Words y={1270} size={158} lines={[[{w: 'QO‘LIDAN', at: 49.26}], [{w: 'YETAKLAB', at: 49.7, c: C.gold}]]} /></>},
  {at: 51.0, e: 'cut', el: v('s10_ali', 51.0, 52.9, {z: [1.03, 1.12]})},
  {at: 52.62, e: 'zoom', el: <MapScene />},
  {at: 54.98, e: 'whipU', el: v('s11_gli', 54.98, 56.8, {z: [1.12, 1.02]})},
  {at: 56.56, e: 'cut', el: <>{v('s11_lone', 56.56, 58.6, {dim: 0.6, z: [1.02, 1.1]})}<Words y={1240} size={178} lines={[[{w: 'MUSTAQIL', at: 56.6}], [{w: 'HAYOT', at: 57.16, c: C.gold, s: 1.25}]]} /></>},
  {at: 58.3, e: 'cut', el: <Split />},
  {at: 61.42, e: 'zoom', el: v('s12_both', 61.42, 62.8, {z: [1.02, 1.3], o: '46% 50%'})},
  {at: 62.55, e: 'whipU', el: <Photo src="img/ikkisi.jpg" at={62.55} to={64.4} w={880} h={740} rot={3} />},
  {at: 64.2, e: 'whipL', el: <Same />},
  {at: 67.0, e: 'zoom', el: <Film>{v('s14_c', 67.0, 68.4, {dim: 0.6})}<Words y={1200} size={196} align="center" lines={[[{w: '“MENI', at: 67.52}, {w: 'KECHIR”', at: 67.92, c: C.gold}]]} /></Film>},
  {at: 68.25, e: 'cut', el: <Film>{v('s14_a', 68.25, 69.4, {z: [1.12, 1.03], dim: 0.4})}<Callout /></Film>},
  {at: 69.28, e: 'cut', el: <Film>{v('s14_b', 69.28, 70.4, {z: [1.02, 1.1]})}</Film>},
  {at: 70.2, e: 'cut', el: <>{v('s15_dark', 70.2, 71.8, {z: [1.0, 1.22], dim: 0.4})}<Words y={1050} size={210} align="center" lines={[[{w: 'YANA', at: 70.6}, {w: 'BIR', at: 70.86}], [{w: 'SIR', at: 71.06, c: C.gold, s: 1.9}]]} /></>},
  {at: 71.68, e: 'zoom', el: v('s16_ali', 71.68, 72.8, {z: [1.12, 1.03]})},
  {at: 72.6, e: 'cut', el: <>{v('s16_ppl', 72.6, 74.5, {dim: 0.8, filter: 'grayscale(.75) brightness(.72)'})}<Twelve /></>},
  {at: 74.15, e: 'whipL', el: <>{v('s16_ph', 74.15, 76, {filter: 'blur(9px) brightness(.45)'})}<PhoneOff /></>},
  {at: 75.8, e: 'zoom', el: v('s17_look', 75.8, 77.2, {z: [1.02, 1.12]})},
  {at: 76.95, e: 'whipL', el: <Choice />},
  {at: 79.4, e: 'whipU', el: <End />},
];

const io = inOut;
const enter = (e: Enter, p: number): React.CSSProperties => { const q = 1 - out3(p), b = Math.sin(Math.PI * Math.min(1, p * 1.1)) ;
  switch (e) {
    case 'whipL': return {transform: `translateX(${q * 1080}px)`, filter: q > 0.02 ? `url(#mbx)` : undefined};
    case 'whipR': return {transform: `translateX(${-q * 1080}px)`, filter: q > 0.02 ? `url(#mbx)` : undefined};
    case 'whipU': return {transform: `translateY(${q * 1920}px)`, filter: q > 0.02 ? `url(#mby)` : undefined};
    case 'zoom': return {transform: `scale(${1 + q * 0.7})`, opacity: Math.min(1, p * 2.6), filter: b > 0.05 && q > 0.02 ? `blur(${q * 20}px)` : undefined};
    default: return {}; } };
const exit = (e: Enter, p: number): React.CSSProperties => { const q = out3(p);
  switch (e) {
    case 'whipL': return {transform: `translateX(${-q * 1080}px)`, filter: 'url(#mbx)'};
    case 'whipR': return {transform: `translateX(${q * 1080}px)`, filter: 'url(#mbx)'};
    case 'whipU': return {transform: `translateY(${-q * 1920}px)`, filter: 'url(#mby)'};
    case 'zoom': return {transform: `scale(${1 + io(p) * 0.9})`, filter: `blur(${p * 16}px)`};
    default: return {}; } };

export const Main: React.FC = () => { const t = useT();
  const L = [0.88, 7.36, 15.46, 31.0, 36.92, 51.0, 58.3, 61.42, 70.2 - 9, 75.8];
  return <AbsoluteFill style={{background: C.ink, overflow: 'hidden'}}>
    <svg width={0} height={0} style={{position: 'absolute'}}><filter id="mbx" x="-10%" width="120%" y="0" height="100%"><feGaussianBlur stdDeviation="42 0" /></filter><filter id="mby" y="-10%" height="120%" x="0" width="100%"><feGaussianBlur stdDeviation="0 60" /></filter></svg>
    {EDL.map((s, i) => { const nx = EDL[i + 1]; const end = nx ? nx.at + D[nx.e] : 1e9; if (t < s.at - 1e-4 || t >= end - 1e-4) return null; const T = D[s.e]; const p = T ? Math.min(1, (t - s.at) / T) : 1; let st: React.CSSProperties = p < 1 ? enter(s.e, p) : {};
      if (nx && D[nx.e] && t >= nx.at) st = exit(nx.e, (t - nx.at) / D[nx.e]);
      return <AbsoluteFill key={i} style={st}>{s.el}</AbsoluteFill>; })}
    {L.map((a, i) => <LightLeak key={i} at={a} side={i % 2 ? -1 : 1} />)}
    <Finish />
    <Audio src={staticFile('mix.wav')} />
  </AbsoluteFill>; };
