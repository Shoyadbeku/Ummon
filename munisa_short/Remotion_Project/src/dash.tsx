/** Original sahnalar. Motiv — JIGULI SPIDOMETRI: strelka 0 dan 1 000 000 $ gacha, 150 $ da pastga, oxirida savolda titraydi. */
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {geoInterpolate, geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import world from './data/world.json';
import {Clip, GOLD, INK, Odo, PAPER, RED, Slam, Tag, cl, ease, easeIn, f, pop} from './fx';

const io = Easing.bezier(0.65, 0, 0.35, 1);
const lin = Easing.linear;
const GREEN = '#1FC77E';
const PINK = '#FF3D8B';
type S = {len: number};
const L = (x: number, a: number, b: number, c: number, d: number, e: (n: number) => number = ease) => interpolate(x, [a, b], [c, d], {...cl, easing: e});
const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => <svg viewBox="0 0 1080 1920" style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, overflow: 'visible', ...style}}>{children}</svg>;
const Cut: React.FC<{n: string; x: number; y: number; w: number; tf?: string; style?: React.CSSProperties}> = ({n, x, y, w, tf = '', style}) => <Img src={staticFile(`cut/${n}.png`)} style={{position: 'absolute', left: x - w / 2, top: y, width: w, transform: tf, filter: 'drop-shadow(0 24px 40px rgba(0,0,0,.55))', ...style}} />;
const night = 'radial-gradient(85% 60% at 50% 42%, #0f4a36, #051812 78%)';
const wine = 'radial-gradient(85% 60% at 50% 42%, #5a1238, #14040e 78%)';
const sun = 'radial-gradient(80% 60% at 50% 40%, #ffd84f, #ef9a12 70%, #b85c06)';
const T: React.FC<{x?: number; y: number; s: number; c?: string; font?: string; w?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({x = 0, y, s, c = PAPER, font = 'Anton', w = 1080, children, style}) => <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: 'center', fontFamily: font, fontWeight: font === 'Montserrat' ? 900 : 400, fontSize: s, lineHeight: 1.08, color: c, whiteSpace: 'nowrap', ...style}}>{children}</div>;
const Rays: React.FC<{c?: string; y?: number; o?: number; sp?: number}> = ({c = '#ffc83d44', y = 45, o = 1, sp = 0.5}) => {const fr = useCurrentFrame(); const m = `radial-gradient(circle at 50% ${y}%, #000 8%, transparent 75%)`; return <AbsoluteFill style={{opacity: o, background: `repeating-conic-gradient(from ${fr * sp}deg at 50% ${y}%, ${c} 0deg 8deg, transparent 10deg 20deg)`, maskImage: m, WebkitMaskImage: m}} />;};
const Dust: React.FC<{c?: string; n?: number}> = ({c = GOLD, n = 22}) => {const fr = useCurrentFrame(); return <AbsoluteFill>{Array.from({length: n}, (_, i) => {const s = 5 + random(`dz${i}`) ** 3 * 70; return <div key={i} style={{position: 'absolute', left: random(`dx${i}`) * 1080, top: ((random(`dy${i}`) * 2000 - fr * (1 + s * 0.06)) % 2000 + 2000) % 2000 - 60, width: s, height: s, borderRadius: 99, background: `radial-gradient(circle, ${c}, transparent 70%)`, opacity: 0.5 * random(`do${i}`) + 0.1}} />;})}</AbsoluteFill>;};

/** Umumiy dollar qog‘ozi (haqiqiy pulning nusxasi emas) */
const Bill: React.FC<{x: number; y: number; w?: number; tf?: string; o?: number; t?: string}> = ({x, y, w = 330, tf = '', o = 1, t = '100'}) => <svg viewBox="0 0 330 146" width={w} style={{position: 'absolute', left: x - w / 2, top: y, transform: tf, opacity: o, overflow: 'visible', filter: 'drop-shadow(0 12px 14px rgba(0,0,0,.45))'}}><rect width={330} height={146} rx={8} fill="#cfe9cd" /><rect x={10} y={10} width={310} height={126} rx={5} fill="none" stroke="#2f7d50" strokeWidth={5} /><circle cx={165} cy={73} r={45} fill="#2f7d50" /><text x={165} y={96} textAnchor="middle" fontFamily="Anton" fontSize={64} fill="#e8f7e2">$</text>{[[48, 88], [282, 88]].map(([a, b], i) => <text key={i} x={a} y={b} textAnchor="middle" fontFamily="Anton" fontSize={44} fill="#2f7d50">{t}</text>)}</svg>;
const Coin: React.FC<{x: number; y: number; r: number; sx?: number; o?: number}> = ({x, y, r, sx = 1, o = 1}) => <g transform={`translate(${x} ${y}) scale(${Math.max(0.08, Math.abs(sx))} 1)`} opacity={o}><circle r={r} fill="#b87208" /><circle r={r * 0.92} fill="#ffcf45" /><circle r={r * 0.7} fill="#f0ab1c" /><text y={r * 0.42} textAnchor="middle" fontFamily="Anton" fontSize={r * 1.15} fill="#fff3bf">$</text></g>;
const Rain: React.FC<{n?: number; sp?: number; at?: number; w?: number}> = ({n = 26, sp = 20, at = 0, w = 260}) => {const fr = useCurrentFrame() - at; if (fr < 0) return null; return <AbsoluteFill>{Array.from({length: n}, (_, i) => {const y = -260 - random(`ry${i}`) * 1500 + fr * sp * (0.7 + random(`rs${i}`) * 0.7); return y > 2000 ? null : <Bill key={i} x={random(`rx${i}`) * 1080} y={y} w={w * (0.6 + random(`rw${i}`) * 0.7)} tf={`rotate(${random(`rr${i}`) * 360 + fr * (random(`rq${i}`) - 0.5) * 9}deg) rotateX(${fr * 7 + i * 40}deg)`} />;})}</AbsoluteFill>;};

/** Retro spidometr. v: 0..1 */
export const Gauge: React.FC<{x?: number; y: number; r: number; v: number; labels: string[]; unit: string; shake?: number}> = ({x = 540, y, r, v, labels, unit, shake = 0}) => {
  const fr = useCurrentFrame(); const a = -125 + 250 * v + (random(`gs${fr}`) - 0.5) * shake; const P = (deg: number, q: number) => [Math.sin((deg * Math.PI) / 180) * q, -Math.cos((deg * Math.PI) / 180) * q];
  const [ax, ay] = P(-125, r * 0.84); const [bx, by] = P(-125 + 250 * Math.max(0.002, v), r * 0.84);
  return <Svg><defs><linearGradient id="chr" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stopColor="#fff" /><stop offset=".4" stopColor="#8b949b" /><stop offset=".55" stopColor="#f3f6f8" /><stop offset="1" stopColor="#5b6469" /></linearGradient><radialGradient id="fac"><stop offset="0" stopColor="#21302b" /><stop offset="1" stopColor="#0a1210" /></radialGradient></defs>
    <g transform={`translate(${x} ${y})`} style={{filter: 'drop-shadow(0 34px 50px rgba(0,0,0,.6))'}}><circle r={r * 1.09} fill="url(#chr)" /><circle r={r} fill="url(#fac)" />
      <path d={`M${ax} ${ay} A${r * 0.84} ${r * 0.84} 0 ${v > 0.72 ? 1 : 0} 1 ${bx} ${by}`} stroke={v > 0.75 ? GOLD : GREEN} strokeWidth={r * 0.055} fill="none" strokeLinecap="round" />
      {Array.from({length: 41}, (_, i) => {const d = -125 + (250 * i) / 40; const big = i % 5 === 0; const [x1, y1] = P(d, r * 0.93); const [x2, y2] = P(d, r * (big ? 0.76 : 0.87)); return <line key={i} x1={x1} y1={y1} x2={x2} y2={y2} stroke={i > 32 ? RED : '#f4efe0'} strokeWidth={big ? r * 0.022 : r * 0.009} />;})}
      {labels.map((t, i) => {const [tx, ty] = P(-125 + (250 * i) / (labels.length - 1), r * 0.6); return <text key={i} x={tx} y={ty + r * 0.05} textAnchor="middle" fontFamily="Anton" fontSize={r * 0.15} fill="#f4efe0">{t}</text>;})}
      <text y={r * 0.42} textAnchor="middle" fontFamily="Montserrat" fontWeight={900} fontSize={r * 0.09} fill="#8fa39b">{unit}</text>
      <g transform={`rotate(${a})`}><path d={`M${-r * 0.03} ${r * 0.16} L${-r * 0.008} ${-r * 0.8} L${r * 0.008} ${-r * 0.8} L${r * 0.03} ${r * 0.16}Z`} fill={RED} /></g><circle r={r * 0.095} fill="url(#chr)" /></g></Svg>;
};
const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+$)/g, ' ');
const Road: React.FC<{sp?: number; y?: number}> = ({sp = 40, y = 1330}) => {const fr = useCurrentFrame(); return <div style={{position: 'absolute', left: 0, right: 0, top: y, bottom: 0, background: 'linear-gradient(#3b3d42, #15171b)'}}>{Array.from({length: 7}, (_, i) => <div key={i} style={{position: 'absolute', left: ((i * 260 - fr * sp) % 1820 + 1820) % 1820 - 260, top: 210, width: 150, height: 20, background: '#f7e7b0', transform: 'skewX(-35deg)'}} />)}</div>;};

/** 0:00 */
export const Hook: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const k = ease(Math.min(1, (fr + 5) / 17));
  return <AbsoluteFill style={{background: sun, overflow: 'hidden'}}><Rays c="#fff3b088" y={40} sp={1.2} />
    <T y={215} s={330} c="#1a0d02" style={{transform: `scale(${1.5 - 0.5 * k}, ${1.62 - 0.5 * k})`}}>BIRINCHI</T>
    <Cut n="glam" x={540} y={470} w={900} tf={`translateY(${(1 - k) * 140 - fr}px) scale(${1.25 - 0.22 * k + fr * 0.002})`} />
    <div style={{position: 'absolute', inset: 0, transform: `translateX(${L(fr, 0, 12, 330, 0)}px) rotate(${L(fr, 8, 20, -4, 0)}deg) scale(${1 + fr * 0.002})`}}><Cut n="car2" x={550} y={1140} w={1010} /><Plate x={74} y={1388} w={236} /></div>
    <T y={1600} s={186} c="#fff" style={{WebkitTextStroke: '3px #1a0d02', textShadow: '0 12px 0 #1a0d02', transform: `translateY(${L(fr, 6, 16, 300, 0)}px)`}}>MASHINASI?</T>
  </AbsoluteFill>;
};
const Plate: React.FC<{x: number; y: number; w: number}> = ({x, y, w}) => <div style={{position: 'absolute', left: x, top: y, width: w, height: w * 0.36, background: '#fff', border: '4px solid #222', borderRadius: 8, textAlign: 'center', fontFamily: 'Anton', fontSize: w * 0.25, lineHeight: `${w * 0.32}px`, color: '#111', boxSizing: 'border-box', transform: 'rotate(1.5deg)'}}>JIGULI</div>;

/** 0:02 */
export const Jig: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const hit = 5; const b = fr > hit ? Math.exp(-(fr - hit) / 6) * Math.cos((fr - hit) * 0.9) : 0;
  return <AbsoluteFill style={{background: sun, overflow: 'hidden'}}><Rays c="#fff3b077" y={52} sp={0.8} />
    <T y={300} s={440} c="#1a0d02" style={{transform: `translateY(${L(fr, 0, 6, -500, 0, easeIn)}px) scale(1, ${1.35 - b * 0.12})`}}>JIGULI</T>
    <Road sp={0} y={1290} />
    <Cut n="car" x={540} y={L(fr, 0, hit, -300, 890, easeIn) + b * 26} w={1060} tf={`scale(${1 + b * 0.03}, ${1 - b * 0.08})`} />
    <Svg>{fr > hit ? Array.from({length: 26}, (_, i) => {const s = i % 2 ? 1 : -1; const q = fr - hit; const v = 8 + random(`p${i}`) * 22; return <circle key={i} cx={540 + s * (330 + q * v * Math.exp(-q / 26))} cy={1330 - random(`q${i}`) * q * 9} r={20 + q * 2.6} fill="#f7dfa8" opacity={Math.max(0, 0.55 - q / 34)} />;}) : null}</Svg>
    <Tag t="ENG ODDIY MASHINA" at={9} to={len + 6} y={1560} size={66} bg="#1a0d02" color={GOLD} rot={-2} />
  </AbsoluteFill>;
};
/** 0:03.3 */
export const Age: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const v = L(fr, 4, 26, 0, 25, Easing.bezier(0.4, 0, 0.2, 1));
  return <AbsoluteFill style={{background: night}}><Dust /><div style={{position: 'absolute', inset: 0, transform: `scale(${L(fr, 0, 14, 1.5, 1) + fr * 0.002})`}}><Gauge y={860} r={470} v={v / 40} labels={['0', '10', '20', '30', '40']} unit="YOSH" shake={fr > 24 ? 1.6 : 0} /></div>
    <T y={1010} s={150} c={GOLD}>{Math.round(v)}</T><Slam t="25 YOSHIDA" at={9} to={len + 6} y={1440} size={300} color={GOLD} step={0.6} /></AbsoluteFill>;
};
/** 0:05.1 */
export const Mil: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const p = L(fr, 5, 48, 0, 1, Easing.bezier(0.5, 0, 0.15, 1)); const n = p * 1e6; const x = L(fr, 0, len, -200, 620, io);
  return <AbsoluteFill style={{background: night, overflow: 'hidden'}}><Rays c="#1fc77e44" y={34} o={p} /><Rain n={34} sp={26} at={16} />
    <T y={330} s={250} c={GOLD} style={{transform: `scale(${1 + (fr > 46 ? 0.12 * Math.exp(-(fr - 46) / 7) : 0)}, 1.25)`, textShadow: '0 14px 40px rgba(0,0,0,.6)'}}>{fmt(n)}</T>
    <Slam t="DOLLAR" at={34} to={len + 6} y={690} size={250} step={0.5} />
    <Road sp={52} y={1390} /><Cut n="car" x={x} y={1000 + Math.sin(fr * 1.3) * 4} w={900} tf={`rotate(${L(fr, 0, 12, -3, 0)}deg)`} />
    <Svg>{Array.from({length: 9}, (_, i) => <line key={i} x1={-60} x2={x - 420 - random(`l${i}`) * 90} y1={1040 + i * 44} y2={1040 + i * 44} stroke="#fff" strokeWidth={5} opacity={0.35 * random(`lo${i}${fr >> 1}`)} />)}</Svg>
  </AbsoluteFill>;
};
/** 0:09.8 odometr sana */
export const Birth: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const a1 = f(1.65), a2 = f(2.1);
  const Win: React.FC<{y: number; h: number; children: React.ReactNode; at: number}> = ({y, h, children, at}) => <div style={{position: 'absolute', left: 110, top: y, width: 860, height: h, borderRadius: 34, background: 'linear-gradient(#050807,#1b2723 50%,#050807)', border: '12px solid #a7b0b4', boxSizing: 'border-box', transform: `perspective(1200px) rotateX(${L(fr, at - 7, at + 5, 80, 0)}deg)`, opacity: L(fr, at - 7, at - 2, 0, 1), boxShadow: '0 30px 60px rgba(0,0,0,.6)'}}>{children}</div>;
  return <AbsoluteFill style={{background: wine}}><Dust c={PINK} /><div style={{position: 'absolute', inset: 0, transform: `scale(${1 + fr * 0.0008})`}}>
    <Win y={280} h={420} at={2}>{null}</Win><Win y={760} h={300} at={a1}>{null}</Win><Win y={1120} h={250} at={a2}>{null}</Win>
    <Odo n="1986" at={0} to={len + 9} y={300} size={330} dur={20} color={GOLD} /><Odo n="21" at={a1} to={len + 9} y={775} size={235} dur={12} />
    <Slam t="OKTABR" at={a2} to={len + 9} y={1137} size={190} color={GOLD} step={0.5} /></div>
    <Tag t="TUG‘ILGAN KUNI" at={f(2.4)} to={len + 6} y={1470} size={64} bg={PINK} color="#fff" />
  </AbsoluteFill>;
};

/** Jiguli magnitolasi: 5 ta qo‘shiq bo‘ylab yuradi */
export const Radio: React.FC<{at: number; to: number; songs: [number, string][]}> = ({at, to, songs}) => {
  const g = useCurrentFrame(); const fr = g - at; if (fr < 0 || g > to) return null;
  const i = Math.max(0, songs.filter(([s]) => g >= s).length - 1); const [s0, t] = songs[i]; const q = g - s0;
  const nx = 130 + 800 * ((i + ease(Math.min(1, q / 8))) / songs.length); const y = L(fr, 0, 12, 700, 0) + L(g, to - 7, to, 0, 700, easeIn);
  return <div style={{position: 'absolute', left: 40, top: 1210, width: 1000, height: 400, transform: `translateY(${y}px)`, borderRadius: 40, background: 'linear-gradient(#e9edf0,#808a90 12%,#d5dbde 50%,#6d767b)', boxShadow: '0 30px 70px rgba(0,0,0,.65)'}}>
    <div style={{position: 'absolute', left: 24, top: 24, right: 24, height: 210, borderRadius: 20, background: '#170a02', overflow: 'hidden', boxShadow: 'inset 0 0 40px #000'}}><div style={{position: 'absolute', width: '100%', textAlign: 'center', top: 22, fontFamily: 'Anton', fontSize: t.length > 13 ? 120 : 140, lineHeight: 1.15, color: '#ffb02e', textShadow: '0 0 26px #ff8a00', transform: `translateX(${L(q, 0, 7, 500, 0)}px)`}}>{t}</div></div>
    <svg viewBox="0 0 1000 150" style={{position: 'absolute', left: 0, top: 244, width: 1000, height: 150}}><rect x={130} y={14} width={740} height={104} rx={12} fill="#f7efd8" />{Array.from({length: 38}, (_, k) => <line key={k} x1={148 + k * 19} x2={148 + k * 19} y1={26} y2={k % 5 ? 52 : 74} stroke="#222" strokeWidth={4} />)}<rect x={Math.min(850, nx)} y={14} width={9} height={104} fill={RED} />{[66, 934].map((x, k) => <g key={k} transform={`translate(${x} 66) rotate(${(i + ease(Math.min(1, q / 8))) * 70})`}><circle r={50} fill="#23282b" /><circle r={36} fill="#aeb7bb" /><rect x={-4} y={-46} width={8} height={26} fill="#fff" /></g>)}</svg>
  </div>;
};
/** 0:20.3 */
export const Fan: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const ids = ['s1', 's3', 's4', 's5', 's2'];
  return <AbsoluteFill style={{background: wine}}><Rays c="#ff3d8b33" y={48} />{ids.map((id, i) => {const s = pop(fr - i * 2, 14, 190); const a = (i - 2) * 13 * s; return <div key={id} style={{position: 'absolute', left: 290, top: 520 - (1 - s) * -900, width: 500, height: 820, transformOrigin: '50% 150%', transform: `rotate(${a}deg)`, borderRadius: 34, overflow: 'hidden', border: '9px solid #fff6e6', boxShadow: '0 20px 50px #000a', background: '#222'}}><Clip id={id} style={{top: -30, height: 900}} /></div>;})}
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(12,3,8,.95) 18%, transparent 42%)'}} /><Slam t="XIT QO‘SHIQLAR" at={5} to={len + 6} y={225} size={230} color={GOLD} step={0.5} /><Slam t="TANILGAN" at={f(0.8)} to={len + 6} y={1430} size={290} step={0.5} /></AbsoluteFill>;
};
/** 0:21.9 — tillar: daryo.uz, 2021 */
export const Lang: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const W: [string, string, string, number, number][] = [['SALOM', 'o‘zbek', GREEN, 60, 330], ['ПРИВЕТ', 'rus', '#3a7bff', 500, 520], ['HELLO', 'ingliz', RED, 90, 790], ['BONJOUR', 'fransuz', '#8a4bff', 450, 1010], ['HOLA', 'ispan', '#ff8a1f', 150, 1240]];
  return <AbsoluteFill style={{background: night}}><T y={250} s={1250} c="#ffffff14" style={{transform: `scale(${1 + fr * 0.003})`}}>5</T>{W.map(([t, l, c, x, y], i) => {const s = pop(fr - 5 - i * 4, 11, 230); return <div key={t} style={{position: 'absolute', left: x, top: y, transform: `scale(${Math.max(0, s)}) rotate(${(i % 2 ? 3 : -3)}deg)`, transformOrigin: i % 2 ? '100% 100%' : '0% 100%', background: c, borderRadius: i % 2 ? '50px 50px 6px 50px' : '50px 50px 50px 6px', padding: '14px 40px 20px', boxShadow: '0 20px 40px rgba(0,0,0,.45)', color: '#fff'}}><div style={{fontFamily: t === 'ПРИВЕТ' ? 'Montserrat, DejaVu Sans, sans-serif' : 'Anton', fontWeight: 900, fontSize: t === 'ПРИВЕТ' ? 104 : 140, lineHeight: 1.15}}>{t}</div><div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 36, opacity: 0.85}}>{l}</div></div>;})}
    <Slam t="5 TA TIL" at={f(0.45)} to={len + 6} y={1480} size={260} color={GOLD} step={0.5} /></AbsoluteFill>;
};
/** 0:23.6 tarozi */
export const Law: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const a = Math.sin(fr / 5) * 11 * Math.exp(-fr / 26); const gold = 'url(#lg)'; const st = pop(fr - f(0.72), 12, 300);
  const Pan = ({x}: {x: number}) => {const y = 560 + Math.sin((a * Math.PI) / 180) * (x > 540 ? 330 : -330); return <g><path d={`M${x} ${y} L${x - 130} ${y + 330} M${x} ${y} L${x + 130} ${y + 330}`} stroke="#ffe08a" strokeWidth={7} /><path d={`M${x - 160} ${y + 330} H${x + 160} Q${x} ${y + 480} ${x - 160} ${y + 330}Z`} fill={gold} /></g>;};
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 40%, #6b3a17, #1a0b04 80%)'}}><Rays c="#ffc83d33" y={30} /><Svg><defs><linearGradient id="lg" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stopColor="#fff0b0" /><stop offset=".5" stopColor="#e5a21a" /><stop offset="1" stopColor="#8a5205" /></linearGradient></defs>
    <rect x={522} y={470} width={36} height={740} fill={gold} /><path d="M330 1240 H750 L700 1190 H380Z" fill={gold} /><g transform={`rotate(${a} 540 560)`}><rect x={200} y={545} width={680} height={30} rx={15} fill={gold} /></g><circle cx={540} cy={560} r={46} fill={gold} /><Pan x={210} /><Pan x={870} /></Svg>
    <Slam t="PROKUROR" at={5} to={len + 6} y={215} size={270} step={0.5} />
    <div style={{position: 'absolute', left: 130, top: 1330, width: 820, textAlign: 'center', border: `14px solid ${RED}`, borderRadius: 24, color: RED, background: '#fff6e6', fontFamily: 'Anton', fontSize: 210, lineHeight: 1.2, opacity: fr >= f(0.72) ? 1 : 0, transform: `rotate(-6deg) scale(${2.4 - 1.4 * st})`}}>NEVARASI</div></AbsoluteFill>;
};
const land = (feature(world as any, (world as any).objects.countries) as any).features as any[];
/** 0:28 Toshkent → London */
export const Fly: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const A: [number, number] = [69.24, 41.3], B: [number, number] = [-0.12, 51.5]; const it = geoInterpolate(A, B);
  const k = L(fr, 18, 50, 0, 1, io); const c = it(k); const sc = interpolate(k, [0, 0.5, 1], [1500, 760, 1700]);
  const pr = geoMercator().center(c as any).scale(sc).translate([540, 860]); const p = geoPath(pr); const [px, py] = pr(c as any)!; const [qx, qy] = pr(it(Math.min(1, k + 0.01)) as any)!; const ang = (Math.atan2(qy - py, qx - px) * 180) / Math.PI;
  const line = Array.from({length: 40}, (_, i) => pr(it((i / 39) * k) as any)!); const Pin = ({g, t, o}: {g: [number, number]; t: string; o: number}) => {const [x, y] = pr(g)!; return <g opacity={o}><circle cx={x} cy={y} r={20 + (fr % 16) * 3} fill="none" stroke={GOLD} strokeWidth={5} opacity={1 - (fr % 16) / 16} /><circle cx={x} cy={y} r={17} fill={GOLD} /><text x={x} y={y - 60} textAnchor="middle" fontFamily="Anton" fontSize={100} fill="#fff" stroke="#062" strokeWidth={0}>{t}</text></g>;};
  return <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 42%, #0e5a7a, #04151f)', overflow: 'hidden'}}><Svg>{land.map((g, i) => {const n = g.properties.name; const on = n === 'Uzbekistan' || n === 'United Kingdom'; const d = p(g); return d ? <path key={i} d={d} fill={on ? GREEN : '#e9dcb8'} opacity={on ? 1 : 0.88} stroke="#0b3040" strokeWidth={2} /> : null;})}
    <path d={'M' + line.map((q) => q.join(' ')).join('L')} stroke={RED} strokeWidth={11} strokeDasharray="28 18" fill="none" /><Pin g={A} t="TOSHKENT" o={1 - k * 2 < 0 ? 0 : 1 - k * 2} /><Pin g={B} t="LONDON" o={L(fr, 42, 50, 0, 1)} />
    {k > 0 && k < 1 ? <g transform={`translate(${px} ${py}) rotate(${ang}) scale(2.1)`} style={{filter: 'drop-shadow(0 20px 8px rgba(0,0,0,.4))'}}><path d="M46 0 C46 -7 34 -9 24 -9 L4 -9 L-14 -44 L-26 -44 L-15 -9 L-34 -8 L-44 -22 L-52 -22 L-46 0 L-52 22 L-44 22 L-34 8 L-15 9 L-26 44 L-14 44 L4 9 L24 9 C34 9 46 7 46 0Z" fill="#fff" /></g> : null}</Svg>
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(2,12,18,.92) 14%, transparent 40%)'}} /><Slam t="LEKIN…" at={1} to={25} y={1380} size={330} color={RED} from="big" /><Slam t="ANGLIYA" at={f(0.94)} to={len + 6} y={1380} size={330} color={GOLD} step={0.6} /></AbsoluteFill>;
};
/** 0:31 diplom */
export const Dip: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const w = (t: string, at: number) => t.slice(0, Math.max(0, Math.floor((fr - at) * 1.3))); const st = pop(fr - 34, 12, 300);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #7c4a22, #1c0d05)'}}><div style={{position: 'absolute', left: 80, top: 430, width: 920, height: 860, background: 'linear-gradient(135deg,#fffaf0,#efe0bd)', boxShadow: '0 50px 90px rgba(0,0,0,.6)', borderRadius: 14, transform: `perspective(1600px) rotateX(${L(fr, 0, 18, 55, 8)}deg) rotateZ(${L(fr, 0, len, -5, -1, lin)}deg) scale(${L(fr, 0, 14, 0.7, 1)})`}}>
      <div style={{position: 'absolute', inset: 26, border: '6px double #a7731c'}} /><T w={920} y={80} s={150} c="#5b2c0a">DIPLOM</T><T w={920} y={300} s={50} c="#7a5a34" font="Montserrat">{w('Mehmonxona biznesi', 8)}</T><T w={920} y={380} s={50} c="#7a5a34" font="Montserrat">{w('va turizm', 24)}</T>
      <svg viewBox="0 0 920 860" style={{position: 'absolute', inset: 0}}><path d="M130 690 C200 600 220 760 300 670 S390 640 430 690" stroke="#1d3c8f" strokeWidth={7} fill="none" pathLength={1} strokeDasharray={`${L(fr, 20, 36, 0, 1)} 2`} /><line x1={120} x2={460} y1={730} y2={730} stroke="#a7731c" strokeWidth={4} /><g transform={`translate(710 650) scale(${fr >= 34 ? 2 - st : 0})`}><path d="M-60 60 L-80 190 L-30 160 L0 200 L30 160 L80 190 L60 60Z" fill="#b01f3a" /><circle r={105} fill={RED} /><circle r={78} fill="none" stroke="#fff" strokeWidth={6} /><text y={36} textAnchor="middle" fontFamily="Anton" fontSize={104} fill="#fff">2</text></g></svg></div>
    <Slam t="IKKINCHI" at={2} to={len + 6} y={205} size={250} color={GOLD} step={0.5} /><Slam t="MUTAXASSISLIK" at={f(0.6)} to={len + 6} y={1410} size={240} step={0.5} /></AbsoluteFill>;
};
/** 0:37.3 mehmonxona yonadi */
export const Hotel: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const cols = 6, rows = 9; const kx = pop(fr - f(1.15), 12, 150);
  return <AbsoluteFill style={{background: 'linear-gradient(#0a1440, #43206b 55%, #e0713c)', overflow: 'hidden'}}><Svg>{Array.from({length: 11}, (_, i) => <rect key={i} x={i * 110 - 40 - fr * 0.6} y={900 + random(`b${i}`) * 260} width={96} height={900} fill="#1a1238" />)}</Svg>
    <div style={{position: 'absolute', inset: 0, transformOrigin: '50% 90%', transform: `perspective(1800px) rotateX(${L(fr, 0, 24, 16, 0)}deg) scale(${L(fr, 0, 24, 1.12, 1) + fr * 0.0012})`}}><Svg><rect x={215} y={L(fr, 0, 13, 1700, 520)} width={650} height={1400} fill="#20284f" /><g transform={`translate(0 ${L(fr, 0, 13, 1180, 0)})`}>{Array.from({length: cols * rows}, (_, i) => {const c = i % cols, r = (i / cols) | 0; const on = fr > 10 + (rows - r) * 2.4 + random(`w${i}`) * 9; return <rect key={i} x={250 + c * 100} y={570 + r * 92} width={78} height={62} rx={5} fill={on ? '#ffd667' : '#121836'} style={on ? {filter: 'drop-shadow(0 0 12px #ffb02e)'} : undefined} />;})}<rect x={430} y={1420} width={220} height={260} fill="#ffe9a8" /><rect x={400} y={1395} width={280} height={34} fill={RED} /></g></Svg>
      <T y={432 + L(fr, 0, 13, 1180, 0)} s={84} c={fr % 23 === 0 ? '#ffffff55' : '#ff5fa2'} style={{textShadow: '0 0 40px #ff2e88', letterSpacing: 18}}>HOTEL</T></div>
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(8,4,20,.9) 14%, transparent 36%)'}} />
    <svg viewBox="0 0 400 190" width={620} style={{position: 'absolute', left: 230, top: 1050, transform: `translateY(${(1 - kx) * -900}px) rotate(${Math.sin(fr / 6) * 10 * Math.exp(-Math.max(0, fr - 35) / 20) - 14}deg)`, opacity: fr > f(1.1) ? 1 : 0, filter: 'drop-shadow(0 0 5px #2a1500) drop-shadow(0 0 5px #2a1500) drop-shadow(0 30px 40px #000)'}}><circle cx={75} cy={95} r={62} fill="none" stroke={GOLD} strokeWidth={30} /><rect x={130} y={80} width={240} height={30} fill={GOLD} /><rect x={300} y={105} width={26} height={52} fill={GOLD} /><rect x={345} y={105} width={26} height={66} fill={GOLD} /></svg>
    <Slam t="O‘Z MEHMONXONASI" at={3} to={len + 6} y={185} size={220} step={0.4} /><Slam t="EGASI" at={f(1.2)} to={len + 6} y={1470} size={300} color={GOLD} step={0.6} /></AbsoluteFill>;
};
/** 0:39.8 orqaga o‘rash */
export const Rew: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const v = L(fr, 4, 46, 1, 0.03, io);
  return <AbsoluteFill style={{background: INK, overflow: 'hidden'}}><Clip id="x_closet" style={{filter: `grayscale(${L(fr, 0, 40, 0.2, 1)}) contrast(1.15) brightness(.55)`, transform: `scale(${1.25 - fr * 0.003}) translateX(${(random(`v${fr}`) - 0.5) * 14}px)`}} />
    {[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 0, right: 0, top: ((fr * (31 + i * 17) + i * 700) % 2200) - 150, height: 60 + i * 34, background: 'rgba(255,255,255,.17)', backdropFilter: 'blur(3px) hue-rotate(60deg)'}} />)}
    <Gauge y={790} r={390} v={v} labels={['0', '250K', '500K', '750K', '1M']} unit="DOLLAR" shake={5} />
    <T y={225} s={120} c="#fff" font="Montserrat" style={{letterSpacing: 6, opacity: fr % 14 < 9 ? 1 : 0.25}}>◀◀ REW</T><Slam t="AVVAL HAMMASI" at={6} to={len + 6} y={1290} size={250} step={0.5} /><Slam t="BOSHQACHA EDI" at={f(1.15)} to={len + 6} y={1540} size={250} color={GOLD} step={0.5} /></AbsoluteFill>;
};
/** 0:43 konvert */
export const Env: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: wine}}><Rays c="#ff3d8b33" y={50} /><div style={{position: 'absolute', inset: 0, transform: `scale(${L(fr, 0, 12, 1.3, 1) + fr * 0.0015})`}}>
    {Array.from({length: 6}, (_, i) => {const k = pop(fr - 4 - i * 1.6, 13, 200); return <Bill key={i} x={540 + (i - 2.5) * 72 * k} y={1010 - k * 330} w={520} tf={`rotate(${(-90 + (i - 2.5) * 11) * Math.min(1, k)}deg)`} />;})}
    <Svg><path d="M160 960 H920 V1400 H160Z" fill="#fff6e6" /><path d="M160 960 L540 1230 L920 960 V1400 H160Z" fill="#f1dfc0" /><path d="M160 1400 L470 1180 L540 1230 L610 1180 L920 1400Z" fill="#fffaf0" /><circle cx={540} cy={1225} r={62} fill={PINK} /><path d="M540 1262 C490 1222 500 1186 526 1190 Q538 1194 540 1206 Q542 1194 554 1190 C580 1186 590 1222 540 1262Z" fill="#fff" /></Svg></div>
    <Slam t="BIR TO‘Y UCHUN" at={1} to={len + 6} y={215} size={220} step={0.4} /><Slam t="600 $" at={3} to={len + 6} y={1450} size={360} color={GOLD} from="big" step={0.7} /></AbsoluteFill>;
};
/** 0:44.7 600 → 150 */
export const Left: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const h = f(1.4); const n = L(fr, 10, h, 600, 150, io); const st = pop(fr - h, 11, 220);
  return <AbsoluteFill style={{background: `radial-gradient(85% 60% at 50% 45%, ${fr < h ? '#5a1238' : '#3b3f45'}, #08090b 78%)`}}>
    {Array.from({length: 6}, (_, i) => {const go = fr - 12 - (5 - i) * 6; const fly = i > 1 && go > 0 ? go : 0; const half = i === 1 && fr > h - 5; return <Bill key={i} x={540 + (i % 2 ? 1 : -1) * fly * fly * 1.8} y={1130 - i * 62 - fly * 24} w={560} t="100" o={half ? 0 : 1} tf={`rotate(${fly * (i % 2 ? 5 : -5)}deg)`} />;})}
    {fr > h - 5 ? <Bill x={540} y={1068} w={560} t="50" /> : null}
    <T y={330} s={430} c={fr >= h ? RED : PAPER} style={{transform: `scale(${1 + (fr >= h ? 0.22 * Math.exp(-(fr - h) / 6) : 0)})`, textShadow: '0 14px 50px #000'}}>{Math.round(n / 10) * 10} $</T>
    <Tag t="O‘ZIGA BOR-YO‘G‘I" at={12} to={len + 6} y={245} size={62} bg="#fff" /><Gauge x={540} y={1560} r={150} v={n / 1200} labels={['', '', '']} unit="" shake={fr > h ? 3 : 0} />
    <Slam t="QOLGAN" at={f(2.6)} to={len + 6} y={840} size={200} color={GOLD} step={0.5} /></AbsoluteFill>;
};
/** 0:48 jamoa */
const Man: React.FC<{x: number; y: number; k: number; c: string; i: number}> = ({x, y, k, c, i}) => <g transform={`translate(${x} ${y + (1 - k) * 300}) scale(${0.3 + 0.7 * k})`} opacity={Math.min(1, k)}><circle cy={-112} r={40} fill={c} /><path d="M-62 60 C-62 -90 62 -90 62 60Z" fill={c} />
  {i % 5 === 0 ? <g stroke="#fff" strokeWidth={9} fill="none"><ellipse cx={-10} cy={20} rx={26} ry={20} fill="#c4552a" stroke="none" /><path d="M10 6 L70 -40" /></g> : i % 5 === 1 ? <g><rect x={-52} y={0} width={104} height={26} rx={5} fill="#fff" />{[0, 1, 2, 3, 4].map((q) => <rect key={q} x={-42 + q * 20} y={0} width={9} height={15} fill="#111" />)}</g> : i % 5 === 2 ? <g><ellipse cy={26} rx={52} ry={14} fill="#fff" /><path d="M-52 26 V56 Q0 78 52 56 V26" fill={RED} /></g> : i % 5 === 3 ? <g><rect x={-5} y={-40} width={11} height={60} fill="#fff" /><circle cy={-46} r={16} fill="#bbb" /></g> : <path d="M-44 10 L44 -14 L58 -38 L66 20Z" fill={GOLD} />}</g>;
export const Team: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const n = Math.min(10, Math.max(0, Math.floor((fr - 6) / 3) + 1));
  return <AbsoluteFill style={{background: night}}><Rays c="#1fc77e2a" y={50} /><Svg>{Array.from({length: 10}, (_, i) => {const k = pop(fr - 6 - i * 3, 13, 220); return <Man key={i} i={i} x={160 + (i % 4) * 253 + (i > 7 ? 253 : 0)} y={690 + ((i / 4) | 0) * 270} k={Math.max(0, k)} c={['#ff7a59', '#4bb3fd', '#c58bff', '#ffd166', '#5ee0a0'][i % 5]} />;})}
    {Array.from({length: 10}, (_, i) => {const k = L(fr, 38 + i, 52 + i, 0, 1, io); const x = 160 + (i % 4) * 253 + (i > 7 ? 253 : 0), y = 690 + ((i / 4) | 0) * 270; return k > 0 && k < 1 ? <Coin key={i} x={540 + (x - 540) * k} y={1640 + (y - 1640) * k - Math.sin(k * 3.14) * 160} r={36} sx={Math.cos(fr / 3 + i)} /> : null;})}</Svg>
    <T y={215} s={230}>JAMOADA</T><T y={1390} s={300} c={GOLD} style={{transform: `scale(${1 + 0.1 * Math.exp(-((fr - 6) % 3) / 1.5) * (n < 10 ? 1 : 0)})`}}>{n} KISHI</T></AbsoluteFill>;
};
/** 0:52 savol-javob split-screen */
export const Split: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const k = L(fr, 0, 12, 0, 1);
  return <AbsoluteFill style={{background: GOLD}}><div style={{position: 'absolute', inset: 0, clipPath: 'polygon(0 0,100% 0,100% 44%,0 53%)', transform: `translateX(${(1 - k) * 100}%)`}}><Clip id="x_int" style={{transform: `translateY(-14%) scale(${1.35 + fr * 0.0015})`}} /></div>
    <div style={{position: 'absolute', inset: 0, clipPath: 'polygon(0 54.2%,100% 45.2%,100% 100%,0 100%)', transform: `translateX(${(k - 1) * 100}%)`}}><Clip id="x_her" style={{transform: `translateY(18%) scale(${1.35 + fr * 0.0015})`}} /></div>
    <Slam t="BIRINCHI" at={6} to={len + 6} y={615} size={200} step={0.5} rot={-5} /><Slam t="MILLION" at={f(0.85)} to={len + 6} y={790} size={270} color={GOLD} from="big" rot={-5} step={0.5} /></AbsoluteFill>;
};
/** 0:54.3 mikrofonlar */
export const Ask: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 40%, #234bb0, #050a22)'}}><T y={330} s={980} c={GOLD} style={{transform: `scale(${pop(fr, 9, 170)}) rotate(${Math.sin(fr / 9) * 5}deg)`, textShadow: '0 0 120px #ffc83d88'}}>?</T>
    <Svg>{[[150, 24, '#d8304a'], [400, 7, '#1fa866'], [680, -8, '#e07a18'], [930, -24, '#7b4be0']].map(([x, r, c], i) => {const k = pop(fr - i * 3, 12, 160); return <g key={i} transform={`translate(${x} ${1990 - k * 430 + Math.sin(fr / 5 + i) * 10}) rotate(${r})`}><rect x={-34} y={0} width={68} height={700} rx={30} fill="#15181c" /><rect x={-62} y={-30} width={124} height={100} rx={12} fill={c as string} /><rect x={-66} y={-230} width={132} height={210} rx={64} fill="#4a5158" />{Array.from({length: 6}, (_, q) => <line key={q} x1={-60} x2={60} y1={-190 + q * 28} y2={-190 + q * 28} stroke="#23282d" strokeWidth={6} />)}</g>;})}</Svg>
    <Slam t="NECHI YOSHDA?" at={0} to={len + 6} y={225} size={250} step={0.4} /></AbsoluteFill>;
};
/** 0:59.3 notalar tangaga aylanadi */
export const Art: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const N = 16;
  return <AbsoluteFill style={{background: wine, overflow: 'hidden'}}><Dust c={PINK} /><Svg>{[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M-20 ${760 + i * 62} C300 ${640 + i * 62 + Math.sin(fr / 10) * 40} 700 ${900 + i * 62 - Math.sin(fr / 9) * 40} 1100 ${740 + i * 62}`} stroke="#ffffff66" strokeWidth={5} fill="none" />)}
    {Array.from({length: N}, (_, i) => {const u = ((i / N) * 1500 + fr * 11) % 1500 - 200; const y = 780 + (i * 5 % 7) * 40 + Math.sin(u / 170) * 60; const m = L(u, 420, 600, 0, 1, io); return <g key={i}>{m < 0.5 ? <g transform={`translate(${u} ${y}) scale(${(1 - m * 2) * 1.5 + 0.02} 1.5)`} fill={PAPER}><ellipse rx={28} ry={20} transform="rotate(-20)" /><rect x={20} y={-120} width={8} height={120} /><path d="M28 -120 Q74 -92 58 -44 Q56 -78 28 -84Z" /></g> : <Coin x={u} y={y} r={56} sx={(m - 0.5) * 2 * (0.65 + 0.35 * Math.cos(fr / 5 + i))} />}</g>;})}
    <rect x={532} y={560} width={16} height={620} fill={GOLD} style={{filter: 'drop-shadow(0 0 30px #ffc83d)'}} /></Svg>
    <Slam t="SAN’ATKOR" at={2} to={len + 6} y={250} size={260} step={0.5} /><Slam t="MILLIONER" at={f(1)} to={len + 6} y={1240} size={280} color={GOLD} step={0.5} /><Slam t="BO‘LISHI MUMKINMI?" at={f(1.6)} to={len + 6} y={1540} size={200} step={0.4} /></AbsoluteFill>;
};
/** 1:04 */
export const Yes: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const h = 6; const k = pop(fr - h, 12, 260); const q = fr - h;
  return <AbsoluteFill style={{background: fr < h ? '#3a0d18' : 'radial-gradient(80% 60% at 50% 42%, #25d98a, #05603c)', overflow: 'hidden'}}><Rays c="#ffffff22" y={42} o={fr < h ? 0 : 1} sp={1.4} />
    <Svg>{q >= 0 ? [0, 1, 2].map((i) => <circle key={i} cx={540} cy={800} r={200 + Math.max(0, q - i * 5) * 40} fill="none" stroke="#fff" strokeWidth={26 / (1 + q / 6)} opacity={Math.max(0, 0.7 - (q - i * 5) / 26)} />) : null}</Svg>
    <T y={430} s={760} style={{transform: `scale(${fr < h ? 0 : 1.9 - 0.9 * k}) rotate(-4deg)`, textShadow: '0 24px 0 #033d26, 0 40px 80px #0008'}}>HA!</T>
    <Slam t="ALBATTA" at={f(0.55)} to={len + 6} y={1330} size={330} color={GOLD} step={0.6} /><Rain n={20} sp={22} at={16} w={220} /></AbsoluteFill>;
};
/** 1:12.7 chek */
export const Receipt: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const st = pop(fr - 24, 12, 300); const rows = ['Zal', 'Bezaklar', 'Musiqa', 'Dasturxon', 'Gullar'];
  return <AbsoluteFill style={{background: night}}><div style={{position: 'absolute', left: 170, top: L(fr, 0, 20, -1500, 190), width: 740, height: 1370, background: '#fffdf6', clipPath: 'polygon(0 0,100% 0,100% 97%,95% 100%,90% 97%,85% 100%,80% 97%,75% 100%,70% 97%,65% 100%,60% 97%,55% 100%,50% 97%,45% 100%,40% 97%,35% 100%,30% 97%,25% 100%,20% 97%,15% 100%,10% 97%,5% 100%,0 97%)'}}>
    <T w={740} y={50} s={130} c="#111">TO‘Y CHEKI</T>{rows.map((r, i) => <div key={r} style={{position: 'absolute', left: 60, right: 60, top: 270 + i * 110, display: 'flex', justifyContent: 'space-between', borderBottom: '5px dotted #bbb', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 54, color: '#333'}}><span>{r}</span><span style={{color: GREEN}}>✓</span></div>)}<T w={740} y={850} s={66} c="#111">JAMI</T><T w={740} y={930} s={150} c="#111">1 000 000 $</T></div>
    <div style={{position: 'absolute', left: 90, top: 1290, width: 900, textAlign: 'center', border: `15px solid ${RED}`, borderRadius: 26, background: '#fff6e6ee', color: RED, fontFamily: 'Anton', fontSize: 158, whiteSpace: 'nowrap', lineHeight: 1.3, opacity: fr >= 24 ? 1 : 0, transform: `rotate(-8deg) scale(${2.5 - 1.5 * st})`}}>KUYOV TO‘LADI</div></AbsoluteFill>;
};
/** 1:17.8 bo‘sh sarf */
export const Wallet: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const o = L(fr, 0, 12, 0, 1);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #ff7db3, #a3134f)'}}><Rays c="#ffffff22" y={50} /><Svg><g transform={`translate(540 960) scale(${0.8 + 0.2 * o})`}><path d="M-330 -60 Q-330 -130 -260 -130 H260 Q330 -130 330 -60 V230 Q330 300 260 300 H-260 Q-330 300 -330 230Z" fill="#7a0b3a" /><path d={`M-330 -60 Q0 ${-60 - 330 * o} 330 -60 L330 30 Q0 ${120 - 60 * o} -330 30Z`} fill="#d31f6d" /><path d="M-250 -330 Q0 -560 250 -330" stroke={GOLD} strokeWidth={20} fill="none" strokeDasharray="34 12" transform="translate(0 120)" /><g transform={`translate(0 60) rotate(${L(fr, 6, 14, 0, 8)})`}><rect x={-70} y={-48} width={140} height={96} rx={20} fill={GOLD} /><circle r={18} fill="#7a4a05" /></g></g></Svg>
    <Slam t="CHO‘NTAGIDAN" at={1} to={len + 6} y={225} size={240} step={0.4} /><Slam t="0 $" at={9} to={len + 6} y={1290} size={480} color="#fff" from="big" /></AbsoluteFill>;
};
/** 1:19.2 taqvim */
export const Cal: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const h = f(2.0); const z = L(fr, h - 4, h + 12, 1, 1.5, io); const k = L(fr, h, h + 10, 0, 1);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #78c4ff, #135a9c)', overflow: 'hidden'}}><Dust c="#fff" /><div style={{position: 'absolute', left: 90, top: 440, width: 900, height: 960, transformOrigin: '92% 72%', transform: `perspective(1800px) rotateY(${L(fr, 0, 40, -24, 0)}deg) scale(${z * L(fr, 0, 12, 0.8, 1)})`, background: '#fffdf8', borderRadius: 40, boxShadow: '0 50px 90px rgba(0,20,60,.5)', overflow: 'hidden'}}><div style={{height: 210, background: RED}} /><T w={900} y={30} s={135}>NOYABR 2024</T>
    {['D', 'S', 'C', 'P', 'J', 'S', 'Y'].map((d, i) => <T key={i} x={30 + i * 120} w={120} y={228} s={44} c="#9aa" font="Montserrat">{d}</T>)}{Array.from({length: 30}, (_, i) => {const c = (i + 4) % 7, r = ((i + 4) / 7) | 0; const on = i === 23; return <T key={i} x={30 + c * 120} w={120} y={308 + r * 122} s={74} c={on && k > 0.5 ? '#fff' : i < 23 && fr > 14 + i * 1.6 ? '#c3ccd4' : '#223'} style={on ? {zIndex: 2} : undefined}>{on ? <span style={{position: 'absolute', left: 60 - 62 * k, top: 40 - 62 * k, width: 124 * k, height: 124 * k, borderRadius: 99, background: PINK, zIndex: -1}} /> : null}{i + 1}</T>;})}</div>
    <Slam t="2024-YIL" at={3} to={h} y={178} size={220} step={0.5} /><Slam t="24-NOYABR" at={h} to={len + 6} y={1480} size={280} color={GOLD} step={0.5} /></AbsoluteFill>;
};
/** 1:24.7 */
export const Boy: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 2, 11, 150); const wh = (x: number) => <g transform={`translate(${x} 1250) rotate(${fr * 7})`}><circle r={74} fill="none" stroke="#fff" strokeWidth={18} />{[0, 60, 120].map((a) => <rect key={a} x={-70} y={-4} width={140} height={8} fill="#fff" transform={`rotate(${a})`} />)}</g>;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #9edbff, #1c6fc0)'}}><Rays c="#ffffff33" y={48} /><Svg>{Array.from({length: 9}, (_, i) => {const x = 90 + i * 113; const y = 2000 - fr * (24 + random(`bb${i}`) * 16) - random(`bc${i}`) * 500; return <g key={i} transform={`translate(${x + Math.sin(fr / 8 + i) * 14} ${y})`}><path d="M0 70 Q14 200 0 330" stroke="#fff" strokeWidth={3} fill="none" /><ellipse rx={58} ry={72} fill={i % 2 ? '#2d8fff' : '#ffffffcc'} /></g>;})}
    <g transform={`translate(${(1 - s) * -700} ${Math.sin(fr / 4) * 5})`}><path d="M250 860 H800 Q800 1160 525 1160 Q250 1160 250 860Z" fill="#0d4f96" /><path d="M530 850 V590 Q250 600 250 850Z" fill="#ffd166" /><path d="M530 850 L345 650 M530 850 L262 760" stroke="#e0a72e" strokeWidth={8} /><path d="M800 870 L930 740" stroke="#fff" strokeWidth={22} strokeLinecap="round" />{wh(380)}{wh(670)}</g></Svg>
    <Slam t="O‘G‘IL!" at={3} to={len + 6} y={225} size={360} from="big" /></AbsoluteFill>;
};
/** 1:28 taqqoslash */
export const Vs: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const x = f(2.95); const xs = pop(fr - x, 11, 260);
  const Card: React.FC<{t1: string; t2: string; y: number; at: number; bg: string; d: number; hair: string}> = ({t1, t2, y, at, bg, d, hair}) => {const k = pop(fr - at, 14, 170); const gone = L(fr, x + 8, x + 26, 0, 1, easeIn); return <div style={{position: 'absolute', left: 60, top: y, width: 960, height: 560, borderRadius: 46, background: bg, overflow: 'hidden', transform: `translateX(${(1 - k) * d * 1200}px) rotate(${d * 2 + gone * d * 9}deg) translateY(${gone * 160}px)`, filter: `grayscale(${xs > 0.4 ? 0.9 : 0})`, boxShadow: '0 30px 70px rgba(0,0,0,.5)'}}>
    <svg viewBox="0 0 400 560" style={{position: 'absolute', [d > 0 ? 'right' : 'left']: 0, top: 0, height: 560}}><path d={hair} fill="#1a0a12" /><ellipse cx={200} cy={210} rx={74} ry={96} fill="#3a1a28" /><path d="M40 560 C50 380 140 350 200 350 C260 350 350 380 360 560Z" fill="#3a1a28" /></svg>
    <div style={{position: 'absolute', [d > 0 ? 'left' : 'right']: 50, top: t2 ? 130 : 190, fontFamily: 'Anton', color: '#fff', lineHeight: 1.12, textAlign: d > 0 ? 'left' : 'right'}}><div style={{fontSize: 150}}>{t1}</div>{t2 ? <div style={{fontSize: 150}}>{t2}</div> : null}</div></div>;};
  return <AbsoluteFill style={{background: INK}}><AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #33204d, #0a0614)'}} />
    <Card t1="JENNIFER" t2="LOPEZ" y={300} at={f(1.2)} bg="linear-gradient(120deg,#ffb347,#d4551d)" d={-1} hair="M80 240 C60 60 340 60 320 240 C340 360 330 420 300 440 L290 200 L110 200 L100 440 C70 420 60 360 80 240Z" />
    <Card t1="SHAKIRA" t2="" y={900} at={f(2.55)} bg="linear-gradient(120deg,#8a4bff,#e02a86)" d={1} hair="M70 230 C40 40 360 40 330 230 Q380 300 340 350 Q390 420 320 500 L290 200 L110 200 L80 500 Q10 420 60 350 Q20 300 70 230Z" />
    {fr < f(1.25) ? <><AbsoluteFill style={{background: RED}} /><Slam t="ILTIMOS…" at={0} to={f(1.25)} y={740} size={340} from="big" /></> : null}
    {fr >= x ? <Svg><g transform={`translate(540 880) scale(${2 - xs})`} stroke={RED} strokeWidth={64} strokeLinecap="round" style={{filter: 'drop-shadow(0 14px 0 #5a0713)'}}><path d="M-330 -330 L330 330 M330 -330 L-330 330" /></g></Svg> : null}
    <Slam t="SOLISHTIRMANGLAR!" at={x + 4} to={len + 6} y={1480} size={230} color={GOLD} step={0.3} /></AbsoluteFill>;
};
/** 1:32.5 to‘rt obraz */
export const Looks: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const ids = ['x_l1', 'x_l2', 'x_l3', 'x_l4'];
  return <AbsoluteFill style={{background: GOLD}}>{ids.map((id, i) => {const s = pop(fr - i * 4, 15, 220); const c = i % 2, r = i >> 1; return <div key={id} style={{position: 'absolute', left: c * 546, top: r * 966, width: 534, height: 954, overflow: 'hidden', transform: `translate(${(1 - s) * (c ? 600 : -600)}px, 0)`}}><Clip id={id} style={{transform: `scale(${1.08 + fr * 0.002})`}} /></div>;})}
    <div style={{position: 'absolute', left: 0, right: 0, top: 730, height: 460, background: 'linear-gradient(transparent, rgba(8,5,12,.85) 20%, rgba(8,5,12,.85) 80%, transparent)'}} /><Slam t="HECH KIMGA" at={5} to={len + 6} y={745} size={230} step={0.4} /><Slam t="O‘XSHAMAYMAN" at={f(0.85)} to={len + 6} y={970} size={220} color={GOLD} step={0.4} /></AbsoluteFill>;
};
/** 1:34 */
export const Queen: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 40%, #147a55, #03150e)', overflow: 'hidden'}}><Rays c="#ffc83d55" y={32} /><Dust n={34} /><T y={215} s={335} c={GOLD} style={{transform: `scale(${L(fr, 0, 12, 1.6, 1)}, 1.35)`}}>MUNISA</T><Cut n="crown" x={540} y={430} w={1010} tf={`translateY(${L(fr, 0, 16, 260, 0)}px) scale(${1 + fr * 0.0016})`} /><AbsoluteFill style={{background: 'linear-gradient(to top, rgba(2,14,9,.95) 14%, transparent 40%)'}} /><Slam t="RIZAYEVA" at={f(0.55)} to={len + 6} y={1290} size={310} step={0.5} /><Tag t="BO‘LIB QOLAMAN" at={f(1.2)} to={len + 6} y={1640} size={64} /></AbsoluteFill>;
};
/** 1:38.3 */
export const Rich: React.FC<S> = ({len}) => {
  const fr = useCurrentFrame(); const v = L(fr, 4, 40, 0.05, 0.93, Easing.bezier(0.5, 0, 0.2, 1)) + (fr > 40 ? Math.sin(fr * 1.1) * 0.022 : 0);
  return <AbsoluteFill style={{background: night, overflow: 'hidden'}}><Rays c="#ffc83d3a" y={42} o={L(fr, 20, 45, 0, 1)} /><Rain n={26} sp={17} at={28} w={230} /><div style={{position: 'absolute', inset: 0, transform: `scale(${1 + fr * 0.0012})`}}><Gauge y={900} r={450} v={v} labels={['$', '$$', '$$$', '$$$$', 'MAX']} unit="ENG BOY?" shake={fr > 38 ? 5 : 0} /></div>
    <Slam t="O‘ZBEK ESTRADASINING" at={1} to={len + 6} y={230} size={180} step={0.3} /><Slam t="ENG BOY" at={f(1)} to={len + 6} y={1290} size={330} color={GOLD} from="big" step={0.6} /><Slam t="XONANDASIMI?" at={f(1.75)} to={len + 6} y={1610} size={210} step={0.4} /></AbsoluteFill>;
};
