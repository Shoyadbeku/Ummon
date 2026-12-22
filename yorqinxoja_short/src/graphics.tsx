import React from 'react';
import {random} from 'remotion';
import {useT, ip, spr, out, inn, io, GOLD, RED, CREAM, INK, Img, Kin} from './util';
const abs: React.CSSProperties = {position: 'absolute'};

/** 2026 -> 1998 odometr */
export const YearRewind: React.FC<{a: number; land: number; b: number}> = ({a, land, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const v = ip(t, [a, land], [2026, 1998], (x) => 1 - Math.pow(1 - x, 2.6));
  const pop = t > land ? 1 + 0.16 * Math.exp(-(t - land) * 9) : 1, H = 400;
  const digit = (pos: number) => { const s = Math.pow(10, pos), q = v / s, fl = Math.floor(q), fr = pos === 0 ? q - fl : Math.max(0, (v % s) / s - (1 - 1 / s)) * s; return {fl: ((fl % 10) + 10) % 10, fr}; };
  const blur = ip(t, [a, land], [9, 0], out);
  return (
    <div style={{...abs, inset: 0, opacity: ip(t, [b - 0.15, b], [1, 0])}}>
      <div style={{...abs, top: 470, left: 0, right: 0, display: 'flex', justifyContent: 'center', transform: `scale(${pop})`}}>
        {[3, 2, 1, 0].map((p) => { const {fl, fr} = digit(p); return (
          <div key={p} style={{width: 212, height: H, margin: '0 7px', overflow: 'hidden', position: 'relative', background: 'linear-gradient(#050507,#25232a 50%,#050507)', borderRadius: 22, boxShadow: '0 26px 60px rgba(0,0,0,.6), inset 0 0 0 3px rgba(255,255,255,.1)'}}>
            {[-1, 0, 1].map((k) => <div key={k} style={{...abs, left: 0, right: 0, top: (-k + fr) * H - 6, textAlign: 'center', fontFamily: 'Anton', fontSize: 330, lineHeight: `${H}px`, color: t > land ? GOLD : CREAM, filter: blur > 0.6 && p < 2 ? `blur(${blur * 0.5}px)` : undefined}}>{(fl + k + 10) % 10}</div>)}
            <div style={{...abs, top: H / 2 - 2, left: 0, right: 0, height: 4, background: 'rgba(0,0,0,.6)'}} />
          </div>); })}
      </div>
      <div style={{...abs, top: 925, left: 120, right: 120, height: 8, background: 'rgba(255,255,255,.22)', borderRadius: 4}}>
        <div style={{...abs, right: 0, top: 0, bottom: 0, width: `${((2026 - v) / 28) * 100}%`, background: GOLD, borderRadius: 4}} />
        <div style={{...abs, right: `${((2026 - v) / 28) * 100}%`, top: -13, width: 34, height: 34, marginRight: -17, borderRadius: 17, background: GOLD, boxShadow: `0 0 34px ${GOLD}`}} />
      </div>
    </div>
  );
};

/** Yirtma taqvim: shamol yulib ketadi */
export const Calendar: React.FC<{a: number; tear: number; b: number}> = ({a, tear, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const s = spr(t, a, 14, 200), k = ip(t, [tear, b], [0, 1], inn), fl = ip(t, [tear - 0.55, tear], [0, 1]) * Math.sin(t * 38) * 3.2;
  const Page: React.FC<{d: string}> = ({d}) => (
    <div style={{...abs, inset: 0, background: '#fbf3df', borderRadius: '0 0 16px 16px', overflow: 'hidden', boxShadow: '0 30px 70px rgba(0,0,0,.55)'}}>
      <div style={{height: 142, background: RED, color: '#fff', fontFamily: 'Anton', fontSize: 92, textAlign: 'center', lineHeight: '140px', letterSpacing: 6}}>SENTABR</div>
      <div style={{fontFamily: 'Anton', fontSize: 470, lineHeight: '500px', textAlign: 'center', color: '#1a1612'}}>{d}</div>
      <div style={{fontFamily: 'Oswald', fontWeight: 700, fontSize: 62, textAlign: 'center', color: '#8c7a5c', letterSpacing: 8}}>1998</div>
    </div>);
  return (
    <div style={{...abs, left: 230, top: 460, width: 620, height: 780, perspective: 1500, transform: `translateY(${(1 - s) * 1300}px) rotate(${(1 - s) * 14 - 2}deg)`}}>
      <Page d="9" />
      <div style={{...abs, inset: 0, transformOrigin: '10% 0%', transform: `translate(${k * 1150}px,${-k * 620}px) rotateZ(${fl * 0.5 + k * 75}deg) rotateX(${fl * 3 + k * 60}deg) rotateY(${k * -50}deg)`}}><Page d="8" /></div>
      <div style={{...abs, top: -34, left: -14, right: -14, height: 54, background: 'linear-gradient(#5d4630,#33251a)', borderRadius: 12}} />
      {[120, 480].map((x) => <div key={x} style={{...abs, top: -64, left: x, width: 22, height: 74, borderRadius: 11, background: 'linear-gradient(90deg,#777,#eee,#777)'}} />)}
    </div>
  );
};

/** Tez aylanayotgan soat */
export const Clock: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const s = spr(t, a, 15, 180), m = ip(t, [a, b], [0, 560], io), h = 40 + m / 12;
  return (
    <svg width={1080} height={1920} style={{...abs, opacity: ip(t, [b - 0.12, b], [1, 0])}}>
      <g transform={`translate(540 1180) scale(${s * 0.92})`} strokeLinecap="round">
        <circle r={300} fill="rgba(8,9,14,.62)" stroke={CREAM} strokeWidth={8} />
        {Array.from({length: 60}).map((_, i) => <line key={i} x1={0} x2={0} y1={-278} y2={i % 5 ? -264 : -236} stroke={CREAM} strokeWidth={i % 5 ? 3 : 9} transform={`rotate(${i * 6})`} opacity={i % 5 ? 0.5 : 1} />)}
        {[0.75, 0.5, 0.25].map((o, i) => <line key={i} x1={0} y1={30} x2={0} y2={-226} stroke={CREAM} strokeWidth={13} opacity={o * 0.22} transform={`rotate(${m - (i + 1) * 9})`} />)}
        <line x1={0} y1={0} x2={0} y2={-150} stroke={CREAM} strokeWidth={20} transform={`rotate(${h})`} />
        <line x1={0} y1={30} x2={0} y2={-226} stroke={RED} strokeWidth={13} transform={`rotate(${m})`} /><circle r={22} fill={RED} />
      </g>
    </svg>
  );
};

/** Jiringlayotgan telefon to'lqinlari */
export const RingWaves: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  return (
    <svg width={1080} height={1920} style={abs}>
      {[0, 1, 2, 3].map((i) => { const k = (((t - a) * 1.7 + i / 4) % 1); return <circle key={i} cx={540} cy={1290} r={90 + k * 640} fill="none" stroke={RED} strokeWidth={12 * (1 - k)} opacity={(1 - k) * 0.8} />; })}
      <g transform={`translate(540 1290) rotate(${Math.sin(t * 70) * 11}) scale(${spr(t, a) * 1.25})`}>
        <circle r={96} fill={RED} />
        <path d="M-46 -30 C-52 28 -8 62 34 50 L46 28 L18 8 L4 20 C-10 14 -20 2 -24 -12 L-10 -24 L-26 -50Z" fill="#fff" transform="translate(2 -2)" />
      </g>
    </svg>
  );
};

/** Tezlik chiziqlari va qarshidan kelayotgan faralar */
export const Headlights: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const k = ip(t, [a, b], [0, 1], (x) => Math.pow(x, 3.2)), r = 8 + k * 760, d = 30 + k * 330;
  return (
    <svg width={1080} height={1920} style={{...abs, mixBlendMode: 'screen'}}>
      <defs><radialGradient id="hl"><stop offset="0" stopColor="#fff" /><stop offset=".25" stopColor="#fff6d8" stopOpacity=".85" /><stop offset="1" stopColor="#ffdf9a" stopOpacity="0" /></radialGradient></defs>
      {Array.from({length: 26}).map((_, i) => { const an = random('a' + i) * 6.283, q = (random('q' + i) + (t - a) * 2.2) % 1, r0 = 160 + q * 1100; return <line key={i} x1={540 + Math.cos(an) * r0} y1={980 + Math.sin(an) * r0} x2={540 + Math.cos(an) * (r0 + 60 + q * 260)} y2={980 + Math.sin(an) * (r0 + 60 + q * 260)} stroke="#dfe9ff" strokeWidth={2 + q * 4} opacity={0.5 * q * ip(t, [a, a + 0.5], [0, 1])} />; })}
      <circle cx={540 - d} cy={980 + k * 120} r={r} fill="url(#hl)" /><circle cx={540 + d} cy={980 + k * 120} r={r} fill="url(#hl)" />
    </svg>
  );
};

/** Oyna sinishi */
export const Cracks: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const g = ip(t, [a, a + 0.12], [0, 1], out), N = 17, cx = 560, cy = 900;
  const an = Array.from({length: N}).map((_, i) => (i / N) * 6.283 + (random('c' + i) - 0.5) * 0.28);
  const pt = (i: number, r: number, j: number) => { const w = an[i % N] + (random(`w${i % N}-${j}`) - 0.5) * 0.12; return `${cx + Math.cos(w) * r * g} ${cy + Math.sin(w) * r * g}`; };
  const R = [0, 95, 230, 430, 720, 1300];
  return (
    <svg width={1080} height={1920} style={{...abs, opacity: ip(t, [b - 0.2, b], [1, 0])}}>
      {an.map((_, i) => <polyline key={i} points={R.map((r, j) => pt(i, r, j)).join(' ').replace(/ /g, ',').replace(/([^,]+),([^,]+),?/g, '$1,$2 ')} fill="none" stroke="#fff" strokeWidth={i % 3 ? 2.5 : 5} opacity={0.9} />)}
      {[1, 2, 3].map((j) => an.map((_, i) => random(`s${i}${j}`) > 0.22 ? <path key={`${i}${j}`} d={`M${pt(i, R[j], j)} L${pt(i + 1, R[j], j)}`} stroke="#fff" strokeWidth={2} opacity={0.75} /> : null))}
      {an.map((_, i) => i % 3 === 0 ? <path key={'f' + i} d={`M${pt(i, R[1], 1)} L${pt(i, R[3], 3)} L${pt(i + 1, R[3], 3)} L${pt(i + 1, R[1], 1)}Z`} fill="#fff" opacity={0.13} /> : null)}
    </svg>
  );
};

/** So'nayotgan sham */
export const Candle: React.FC<{a: number; off: number; b: number}> = ({a, off, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const f = ip(t, [a, off - 0.12, off], [1, 0.8, 0], io), w = Math.sin(t * 31) * 8 + ip(t, [off - 0.25, off], [0, 46]);
  return (
    <div style={{...abs, inset: 0, background: `radial-gradient(circle at 50% 44%, rgba(255,150,40,${0.36 * f}) 0%, #050505 46%)`, backgroundColor: '#050505'}}>
      <svg width={1080} height={1920}>
        <defs><linearGradient id="wx" x1="0" x2="1"><stop offset="0" stopColor="#4d4436" /><stop offset=".45" stopColor="#d9c9a6" /><stop offset="1" stopColor="#3a3328" /></linearGradient>
          <radialGradient id="fl" cy=".68"><stop offset="0" stopColor="#fff" /><stop offset=".45" stopColor="#ffd66b" /><stop offset="1" stopColor="#ff7a18" /></radialGradient></defs>
        <g opacity={0.35 + 0.65 * f}><rect x={478} y={1010} width={124} height={420} rx={14} fill="url(#wx)" /><ellipse cx={540} cy={1012} rx={62} ry={15} fill="#efe0bd" /></g>
        <path d="M540 1010 Q544 985 538 962" stroke="#2b2119" strokeWidth={7} fill="none" />
        <g transform={`translate(540 975) scale(${0.5 + 0.5 * f} ${f})`}><path d={`M0 0 C-62 -44 -40 -140 ${w} -250 C48 -140 62 -44 0 0Z`} fill="url(#fl)" /></g>
        {t > off - 0.05 && [0, 1].map((i) => { const k = ip(t, [off - 0.05, b + 0.15], [0, 1], out); return <path key={i} d={`M540 960 C${500 + i * 70} ${900 - k * 60} ${590 - i * 60} ${800 - k * 120} ${530 + i * 24} ${930 - k * 520}`} stroke="#b9b9c2" strokeWidth={16 - i * 6} fill="none" strokeLinecap="round" opacity={0.42 * (1 - k * 0.4)} style={{filter: 'blur(7px)'}} />; })}
      </svg>
    </div>
  );
};

/** Bola chizgan oila rasmi: otasi o'chib ketadi */
export const Drawing: React.FC<{a: number; erase: number; b: number}> = ({a, erase, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const P: React.FC<{d: string; c: string; at: number; w?: number}> = ({d, c, at, w = 13}) => <path d={d} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ip(t, [at, at + 0.38], [0, 1], io)} stroke={c} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
  const man = (x: number, y: number, h: number, c: string, at: number, dress?: boolean) => {
    const r = h * 0.15, by = y - h + r * 2;
    return <g><P at={at} c={c} d={`M${x + r} ${y - h + r} a${r} ${r} 0 1 0 -.1 .1`} /><P at={at + 0.08} c={c} d={dress ? `M${x} ${by} L${x - h * 0.2} ${y - h * 0.22} L${x + h * 0.2} ${y - h * 0.22} Z` : `M${x} ${by} L${x} ${y - h * 0.33}`} /><P at={at + 0.14} c={c} d={`M${x - h * 0.23} ${by + h * 0.26} L${x} ${by + h * 0.09} L${x + h * 0.23} ${by + h * 0.26}`} /><P at={at + 0.18} c={c} d={dress ? `M${x - h * 0.08} ${y - h * 0.22} V${y} M${x + h * 0.08} ${y - h * 0.22} V${y}` : `M${x - h * 0.14} ${y} L${x} ${y - h * 0.33} L${x + h * 0.14} ${y}`} />
      <P at={at + 0.2} c={c} w={8} d={`M${x - r * 0.45} ${y - h + r * 1.2} q${r * 0.45} ${r * 0.5} ${r * 0.9} 0`} /></g>; };
  const e = ip(t, [erase, erase + 0.42], [0, 1], io), z = 1.02 + 0.07 * ip(t, [a, b], [0, 1]) + ip(t, [erase, b], [0, 0.12], io);
  return (
    <div style={{...abs, inset: 0, transform: `scale(${z}) rotate(${-1.6 + (t - a) * 0.8}deg)`, transformOrigin: '30% 60%'}}>
      <Img src="paper.jpg" style={{inset: -90}} />
      <svg width={1080} height={1920} style={abs}>
        <P at={a - 0.25} c="#f0a51e" d="M900 420 a74 74 0 1 0 .1 .1 M900 300 v-54 M985 360 l44 -34 M812 360 l-46 -36 M1000 430 h40" w={15} />
        <P at={a - 0.2} c="#b4452c" d="M330 800 L540 600 L750 800 Z M370 800 V1000 M710 800 V1000" w={15} /><P at={a + 0.1} c="#4c9a3a" d="M60 1425 q40 -46 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0" />
        <g opacity={1 - e} style={{filter: e > 0 ? `blur(${e * 16}px)` : undefined}}>{man(280, 1410, 470, '#2456a8', a - 0.08)}</g>
        {e > 0 && <g opacity={e * 0.4}><path d="M190 960 q90 -40 180 20 q-110 60 -190 90 q120 0 210 60 q-130 40 -210 110 q110 -10 200 60" stroke="#8b8172" strokeWidth={34} fill="none" strokeLinecap="round" style={{filter: 'blur(9px)'}} /></g>}
        {man(780, 1410, 420, '#c23a78', a + 0.16, true)}{man(540, 1410, 290, '#e0731d', a + 0.24)}
      </svg>
      {(['OTAM', 'MEN', 'ONAM'] as const).map((w, i) => <div key={w} style={{...abs, top: 1450, left: [150, 440, 660][i], width: [260, 200, 250][i], textAlign: 'center', fontFamily: 'Caveat', fontWeight: 700, fontSize: 92, color: ['#2456a8', '#e0731d', '#c23a78'][i], opacity: ip(t, [a + 0.3 + i * 0.08, a + 0.4 + i * 0.08], [0, 1]) * (i ? 1 : 1 - e)}}>{w}</div>)}
      <div style={{...abs, inset: 0, background: `rgba(20,22,40,${0.32 * e})`}} />
    </div>
  );
};

/** Uy: ustun yo'q, bola tayanch bo'ladi */
export const House: React.FC<{a: number; push: number; b: number}> = ({a, push, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const up = spr(t, push, 10, 150), tilt = 13 * (1 - up) + (t < push ? Math.sin(t * 17) * 0.9 : 0), walk = ip(t, [a + 0.75, push - 0.1], [1, 0], out);
  const drop = ip(t, [a + 0.25, a + 0.75], [0, 1], inn), y0 = 1330;
  const fig = (x: number, h: number, c: string, arms: boolean, step = 0) => { const r = h * 0.15; return <g stroke={c} strokeWidth={h * 0.085} strokeLinecap="round" fill="none" transform={`translate(${x} ${y0})`}><circle cy={-h + r} r={r} fill={c} stroke="none" /><path d={`M0 ${-h + r * 2.4} V${-h * 0.36}`} /><path d={arms ? `M0 ${-h * 0.62} L${-h * 0.2} ${-h * 1.04} M0 ${-h * 0.62} L${h * 0.2} ${-h * 1.04}` : `M${-h * 0.2} ${-h * 0.42} L0 ${-h * 0.62} L${h * 0.2} ${-h * 0.42}`} /><path d={`M${-h * 0.13 - step} 0 L0 ${-h * 0.36} L${h * 0.13 + step} 0`} /></g>; };
  return (
    <div style={{...abs, inset: 0, background: 'radial-gradient(circle at 50% 52%, #3b2c1c 0%, #14100c 62%, #0a0807 100%)'}}>
      <svg width={1080} height={1920} style={{transform: `scale(${1 + 0.05 * (t - a)})`}}>
        <ellipse cx={540} cy={1350} rx={470} ry={34} fill="#000" opacity={0.55} /><rect x={90} y={y0} width={900} height={16} rx={8} fill="#8d7350" />
        <g transform={`rotate(${tilt} 260 930)`}><path d="M150 930 L540 610 L930 930 Z" fill="#b5502f" /><path d="M150 930 L540 610 L560 627 L200 930Z" fill="#d86a42" /><rect x={130} y={922} width={820} height={40} rx={8} fill="#7a3520" /><circle cx={540} cy={820} r={50} fill={GOLD} opacity={0.35 + 0.65 * up} style={{filter: up > 0.2 ? `drop-shadow(0 0 ${30 * up}px ${GOLD})` : undefined}} /></g>
        <rect x={230} y={955} width={66} height={375} rx={8} fill="#cdb58a" />
        <g transform={`translate(${drop * 240} ${drop * 260}) rotate(${drop * 86} 815 1320)`} opacity={1 - ip(t, [a + 0.65, a + 0.9], [0, 1])}><rect x={782} y={955} width={66} height={375} rx={8} fill="#7d8899" /></g>
        {fig(420, 300, '#c98aa6', false)}
        {t > a + 0.7 && fig(815 + walk * 420, 352, GOLD, t > push - 0.12, walk > 0.02 ? Math.sin(t * 26) * 26 : 0)}
      </svg>
      <Kin text="TAYANCH" at={push + 0.02} end={b} y={330} size={215} color={GOLD} mode="slam" />
    </div>
  );
};

/** Devorga yopishtirilayotgan e'lonlar */
export const Posters: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const pos = [[90, 300, -5], [560, 250, 4], [300, 640, -2], [650, 760, 6], [40, 930, 3], [380, 1080, -4], [690, 1240, 2], [90, 1330, -3]];
  return (
    <div style={{...abs, inset: 0, transform: `scale(${1.12 - 0.1 * ip(t, [a, b], [0, 1], out)})`}}>
      <Img src="wall.jpg" /><div style={{...abs, left: 0, right: 0, top: 1000, bottom: 0, background: 'rgba(38,98,84,.86)'}} /><div style={{...abs, left: 0, right: 0, top: 994, height: 12, background: '#1c4a40'}} />
      {pos.map(([x, y, r], i) => { const at = a + 0.02 + i * 0.125; if (t < at) return null; const s = spr(t, at, 16, 320);
        return <div key={i} style={{...abs, left: x, top: y, width: 330, height: 430, background: ['#fffdf4', '#fdf0a8', '#fffdf4', '#cfe6f7', '#fdf0a8', '#fffdf4', '#f9cfc4', '#fffdf4'][i], transform: `rotate(${r}deg) scale(${1.7 - 0.7 * s})`, opacity: Math.min(1, s * 3), boxShadow: `0 ${40 - 28 * s}px ${60 - 38 * s}px rgba(0,0,0,.45)`}}>
          <div style={{fontFamily: 'Anton', fontSize: 104, textAlign: 'center', color: i % 2 ? '#1c2a4a' : RED, lineHeight: '140px'}}>E’LON</div>
          {[0.86, 0.7, 0.8, 0.55].map((w, k) => <div key={k} style={{height: 13, width: `${w * 100}%`, margin: '0 auto 19px', background: 'rgba(20,20,30,.38)', borderRadius: 4}} />)}
          <div style={{...abs, bottom: 0, left: 0, right: 0, height: 100, display: 'flex', borderTop: '2px dashed rgba(0,0,0,.35)'}}>{Array.from({length: 7}).map((_, k) => <div key={k} style={{flex: 1, borderRight: '2px solid rgba(0,0,0,.28)', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotate(${Math.sin(i * 3 + k) * 3}deg)`}}><div style={{width: 7, height: 70, background: 'rgba(0,0,0,.4)'}} /></div>)}</div>
          <div style={{...abs, top: -14, left: 120, width: 90, height: 34, background: 'rgba(230,220,180,.75)', transform: 'rotate(-3deg)'}} />
        </div>; })}
    </div>
  );
};

/** Tushayotgan tangalar */
export const Coins: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  return (
    <div style={{...abs, inset: 0, background: 'radial-gradient(circle at 50% 60%, #3a2a12, #0d0a07 75%)'}}>
      <svg width={1080} height={1920}>
        <defs><linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#ffe9a6" /><stop offset=".5" stopColor="#e0a22a" /><stop offset="1" stopColor="#8d5d12" /></linearGradient></defs>
        {Array.from({length: 27}).map((_, i) => { const c = i % 3, lv = Math.floor(i / 3), at = a - 0.3 + i * 0.03, k = ip(t, [at, at + 0.2], [0, 1], inn), y = 1370 - lv * 52 * (c === 1 ? 1.25 : 1), b2 = t > at + 0.2 ? Math.exp(-(t - at - 0.2) * 20) * 14 : 0;
          return k > 0 && <g key={i} transform={`translate(${240 + c * 300 + (random('n' + i) - 0.5) * 16} ${-200 + (y + 200) * k - b2})`}><ellipse cy={26} rx={128} ry={42} fill="#7a4f10" /><rect x={-128} width={256} height={26} fill="#a56f1a" /><ellipse rx={128} ry={42} fill="url(#cg)" stroke="#fff0b8" strokeWidth={3} /><ellipse rx={92} ry={28} fill="none" stroke="#8d5d12" strokeWidth={4} /></g>; })}
      </svg>
    </div>
  );
};

/** Xizmat guvohnomasi */
export const Badge: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const s = spr(t, a + 0.05, 14, 170), st = spr(t, a + 0.72, 16, 300), swap = ip(t, [44.78, 45.0], [0, 1], io);
  return (
    <div style={{...abs, left: 90, right: 90, top: 1000 + swap * 60, height: 440, borderRadius: 34, background: 'linear-gradient(135deg,#17315f,#0c1a38)', boxShadow: '0 40px 90px rgba(0,0,0,.6), inset 0 0 0 4px rgba(255,255,255,.16)', transform: `translateY(${(1 - s) * 900}px) rotate(${-3 + 2 * Math.sin(t * 1.6)}deg)`, opacity: ip(t, [b - 0.15, b], [1, 0])}}>
      <svg width={290} height={330} style={{...abs, left: 36, top: 54}} viewBox="-145 -165 290 330"><path d="M0 -150 C50 -122 96 -116 128 -116 C132 20 96 104 0 152 C-96 104 -132 20 -128 -116 C-96 -116 -50 -122 0 -150Z" fill={GOLD} /><path d="M0 -122 C42 -98 78 -94 104 -92 C106 16 78 84 0 124 C-78 84 -106 16 -104 -92 C-78 -94 -42 -98 0 -122Z" fill="#17315f" /><path d="M0 -76 L21 -22 L79 -20 L34 15 L50 71 L0 38 L-50 71 L-34 15 L-79 -20 L-21 -22Z" fill={GOLD} /></svg>
      <div style={{...abs, left: 340, top: 72, fontFamily: 'Anton', fontSize: 108, lineHeight: '122px', color: CREAM}}>ICHKI ISHLAR<br /><span style={{color: GOLD}}>XODIMI</span></div>
      <div style={{...abs, left: 344, top: 344, width: 420, height: 12, background: 'rgba(255,255,255,.25)', borderRadius: 6}} />
      <div style={{...abs, right: 30, bottom: 22, width: 170, height: 170, borderRadius: 85, border: `9px solid ${RED}`, color: RED, fontFamily: 'Anton', fontSize: 50, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotate(-16deg) scale(${2.4 - 1.4 * st})`, opacity: Math.min(1, st * 2) * 0.95}}>ORZU?</div>
    </div>
  );
};

/** Tarozi: forma yoki sahna */
export const Scale: React.FC<{a: number; tip: number; b: number}> = ({a, tip, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const s = spr(t, a + 0.05, 14, 160), an = Math.sin((t - a) * 5) * 5 * (1 - ip(t, [tip - 0.3, tip], [0, 1])) - 13 * spr(t, tip, 9, 120), rad = (an * Math.PI) / 180, L = 330;
  const pan = (sg: number, c: string, lb: string, ic: React.ReactNode) => <g transform={`translate(${540 + sg * L * Math.cos(rad)} ${930 + sg * L * Math.sin(rad)})`}><path d="M0 0 L-120 210 M0 0 L120 210" stroke={CREAM} strokeWidth={5} /><path d="M-150 210 H150 C140 290 -140 290 -150 210Z" fill={c} /><g transform="translate(0 118)">{ic}</g><text y={352} textAnchor="middle" fontFamily="Anton" fontSize={84} fill={CREAM} style={{filter: 'drop-shadow(0 4px 8px #000)'}}>{lb}</text></g>;
  return (
    <svg width={1080} height={1920} style={{...abs, opacity: s * ip(t, [b - 0.15, b], [1, 0]), transform: `translateY(${(1 - s) * 200}px)`}}>
      <rect x={530} y={910} width={20} height={520} fill={CREAM} /><path d="M410 1450 H670 L620 1410 H460Z" fill={CREAM} />
      <g transform={`rotate(${an} 540 930)`}><rect x={540 - L - 14} y={920} width={L * 2 + 28} height={20} rx={10} fill={GOLD} /></g><circle cx={540} cy={930} r={30} fill={GOLD} />
      {pan(-1, '#2a55a8', 'FORMA', <path d="M0 -84 C30 -68 56 -64 74 -64 C76 14 56 62 0 90 C-56 62 -76 14 -74 -64 C-56 -64 -30 -68 0 -84Z" fill={GOLD} stroke="#17315f" strokeWidth={8} />)}
      {pan(1, RED, 'SAHNA', <g transform="rotate(28)"><rect x={-17} y={-22} width={34} height={112} rx={12} fill="#cfcfd6" /><circle cy={-46} r={42} fill="#8b8b95" /><path d="M-38 -58 H38 M-42 -42 H42 M-36 -26 H36 M-16 -84 V-8 M0 -88 V-4 M16 -84 V-8" stroke="#45454d" strokeWidth={4} /></g>)}
    </svg>
  );
};

/** Yurak urishi -> qo'shiq to'lqini */
export const Pulse: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const m = ip(t, [a + 0.75, a + 1.15], [0, 1], io), pr = ip(t, [a, a + 0.55], [0, 1], out);
  const ecg = (u: number) => { const q = (u * 3) % 1; return q > 0.42 && q < 0.46 ? -40 : q >= 0.46 && q < 0.5 ? 210 : q >= 0.5 && q < 0.54 ? -130 : q > 0.66 && q < 0.76 ? 34 * Math.sin(((q - 0.66) / 0.1) * 3.14) : 0; };
  const pts = Array.from({length: 181}).map((_, i) => { const u = i / 180; const w = Math.sin(u * 60 + t * 16) * Math.sin(u * 13 - t * 6) * 150 * Math.sin(u * 3.1416); return `${u * 1080},${1330 - (ecg(u) * (1 - m) + w * m)}`; });
  return <svg width={1080} height={1920} style={{...abs, opacity: ip(t, [b - 0.12, b], [1, 0])}}>{[26, 9].map((w) => <polyline key={w} points={pts.slice(0, Math.ceil(pr * 181)).join(' ')} fill="none" stroke={m > 0.5 ? GOLD : RED} strokeWidth={w} strokeLinejoin="round" opacity={w > 10 ? 0.28 : 1} />)}</svg>;
};

/** Izoh chaqirig'i */
export const CommentCard: React.FC<{a: number; b: number}> = ({a, b}) => {
  const t = useT();
  if (t < a - 1 / 60 || t >= b - 1 / 60) return null;
  const s = spr(t, a + 0.06, 13, 210), tx = 'IZOHLARDA YOZING', n = Math.floor(ip(t, [a + 0.3, a + 0.95], [0, tx.length])), hit = spr(t, a + 1.28, 10, 260);
  return (
    <div style={{...abs, inset: 0}}>
      <div style={{...abs, left: 80, right: 80, top: 1010, height: 190, borderRadius: 95, background: 'rgba(255,255,255,.97)', transform: `scale(${s})`, boxShadow: '0 30px 80px rgba(0,0,0,.6)', display: 'flex', alignItems: 'center'}}>
        <div style={{width: 118, height: 118, borderRadius: 59, background: INK, marginLeft: 36, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><svg width={66} height={62} viewBox="0 0 66 62"><path d="M8 4 H58 Q64 4 64 10 V40 Q64 46 58 46 H32 L16 60 V46 H8 Q2 46 2 40 V10 Q2 4 8 4Z" fill={GOLD} /></svg></div>
        <div style={{fontFamily: 'Anton', fontSize: 82, color: INK, marginLeft: 30, whiteSpace: 'nowrap'}}>{tx.slice(0, n)}<span style={{opacity: Math.sin(t * 20) > 0 ? 1 : 0, color: RED}}>|</span></div>
      </div>
      {['TAQDIR', 'IRODA'].map((w, i) => { const k = spr(t, a + 0.24 + i * 0.1, 12, 200); return <div key={w} style={{...abs, top: 1250, left: i ? 560 : 80, width: 440, height: 150, borderRadius: 34, background: i ? RED : '#24408e', color: '#fff', fontFamily: 'Anton', fontSize: 90, lineHeight: '146px', textAlign: 'center', transform: `scale(${k * (1 + 0.07 * Math.sin(hit * 3.14))})`, boxShadow: '0 20px 50px rgba(0,0,0,.5)'}}>{w}</div>; })}
    </div>
  );
};
