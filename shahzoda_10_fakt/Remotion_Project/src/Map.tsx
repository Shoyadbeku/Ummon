import React from 'react';
import {AbsoluteFill} from 'remotion';
import {geoConicConformal, geoEqualEarth, geoInterpolate, geoOrthographic, geoPath, geoGraticule10, geoDistance} from 'd3-geo';
import {feature} from 'topojson-client';
import w50 from 'world-atlas/countries-50m.json';
import {Abs, CREAM, Dust, GOLD, INK, L, P, RED, SANS, SERIF, Small, Vig, Words, at, io, pop} from './fx';
const all = (feature(w50 as any, (w50 as any).objects.countries) as any).features;
const pc = geoConicConformal().parallels([38, 58]).rotate([-52, 0]).center([0, 49]).scale(1750).translate([960, 540]);
const gp = geoPath(pc);
const near = all.filter((c: any) => ['860', '398', '417', '762', '795', '643', '112', '051', '031', '498', '804', '792', '364', '004', '156', '586', '268', '642', '616', '100', '348', '703', '440', '428', '233', '246', '300', '688', '760', '368', '356', '752', '578', '276', '203', '040'].includes(c.id)).map((c: any) => ({id: c.id, d: gp(c), c: gp.centroid(c)}));
const C: Record<string, [number, number]> = {far: [71.78, 40.38], tas: [69.24, 41.3], mos: [37.6, 55.75], kyi: [30.5, 50.45], buc: [26.1, 44.4], par: [2.35, 48.85], ny: [-74, 40.7]};
const Pin: React.FC<{p: number[]; k: number; t: string; c?: string; z: number; dy?: number; anchor?: 'start' | 'middle' | 'end'; dx?: number; size?: number}> = ({p, k, t, c = RED, z, dy = -34, anchor = 'middle', dx = 0, size = 44}) => (
  <g transform={`translate(${p[0]} ${p[1]}) scale(${k / z})`}><circle r={13} fill={c} stroke="#fff" strokeWidth={4} /><circle r={30} fill="none" stroke={c} strokeWidth={3} opacity={0.6} />
    <text x={dx} y={dy} textAnchor={anchor} fontFamily={SANS} fontWeight={900} fontSize={size} fill={CREAM} stroke={INK} strokeWidth={9} paintOrder="stroke">{t}</text></g>
);
const MDH = [['860', 'O‘zbekiston'], ['398', 'Qozog‘iston'], ['417', 'Qirg‘iziston'], ['762', 'Tojikiston'], ['795', 'Turkmaniston'], ['031', 'Ozarbayjon'], ['051', 'Armaniston'], ['643', 'Rossiya'], ['112', 'Belarus'], ['498', 'Moldova']];
export const MapStars: React.FC<P> = ({f, d}) => {
  const z = L(f, 0, d, 1.9, 0.92, io); const foc = pc([64, 42])!; const p = L(f, 0, d, 0, 1, io); const mx = foc[0] + (960 - foc[0]) * p, my = foc[1] + (520 - foc[1]) * p;
  return <AbsoluteFill style={{background: '#150b16'}}><svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}><g transform={`translate(960 540) scale(${z}) translate(${-mx} ${-my})`}>
    {near.map((c: any) => {const i = MDH.findIndex((m) => m[0] === c.id); const k = i < 0 ? 0 : L(f, 6 + (i < 5 ? i * 5 : 42 + (i - 5) * 7), 18 + (i < 5 ? i * 5 : 42 + (i - 5) * 7)); return <path key={c.id} d={c.d} fill={i < 0 ? '#22141f' : i === 0 ? RED : i < 5 ? '#b0537a' : '#7c3a63'} fillOpacity={i < 0 ? 1 : 0.15 + 0.85 * k} stroke={i < 0 ? '#38212f' : GOLD} strokeWidth={(i < 0 ? 1 : 2.2) / z} />;})}
    {[C.tas, [66, 48], [74.5, 41.6], [70, 38.6], [59, 39], [47.5, 40.3], [60, 57], [28, 53.5]].map((q: any, i) => {const s = pc(q)!; const k = pop(f - 10 - i * 8); return <path key={i} transform={`translate(${s[0]} ${s[1]}) scale(${(k * (i ? 0.8 : 1.5)) / z}) rotate(${f})`} d="M0 -26 L7 -7 L26 0 L7 7 L0 26 L-7 7 L-26 0 L-7 -7 Z" fill="#fff6ea" />;})}
  </g></svg><Vig /><Dust n={18} /><Abs x={110} y={96}><Words t="Eng yorqin yulduz" f={f} at={2} style={{fontSize: 104}} hi={['yulduz']} /><Small style={{fontSize: 34, color: GOLD, opacity: L(f, 18, 30)}}>MARKAZIY OSIYO VA MDH</Small></Abs></AbsoluteFill>;
};
const RT: any = {mos: [['tas', 'Toshkent'], ['mos', 'Moskva'], '1980', 'OTASINING ISHI SABABLI'], back: [['mos', 'Moskva'], ['tas', 'Toshkent'], '1987', 'VATANGA QAYTISH'], kyiv: [['tas', 'Toshkent'], ['kyi', 'Kiyev'], '1999', 'XORIJIY UNIVERSITET'], kback: [['kyi', 'Kiyev'], ['tas', 'Toshkent'], '', 'O‘QISHNI TASHLADI']};
export const Route: React.FC<P> = ({f, d, s}) => {
  const [[a, ta], [b, tb], yr, sub] = RT[s.v]; const A = pc(C[a])!, B = pc(C[b])!; const k = L(f, 10, Math.max(40, d - 18), 0, 1, io);
  const c = [(A[0] + B[0]) / 2 + 30, Math.min(A[1], B[1]) - 130]; const q = (i: number, u = k) => (1 - u) * (1 - u) * A[i] + 2 * u * (1 - u) * c[i] + u * u * B[i];
  const z = L(f, 0, d, 1.28, 1.5, io); const mx = (A[0] + B[0]) / 2 * 0.6 + q(0) * 0.4, my = (A[1] + B[1]) / 2 * 0.6 + q(1) * 0.4 - 30; const pth = `M${A[0]} ${A[1]} Q${c[0]} ${c[1]} ${B[0]} ${B[1]}`; const red = s.v === 'kback';
  const ang = Math.atan2(q(1, Math.min(1, k + 0.02)) - q(1, k - 0.01), q(0, Math.min(1, k + 0.02)) - q(0, k - 0.01)) * 57.3;
  return <AbsoluteFill style={{background: '#150b16'}}><svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}><g transform={`translate(960 560) scale(${z}) translate(${-mx} ${-my})`}>
    {near.map((n: any) => <path key={n.id} d={n.d} fill={n.id === '860' ? '#a83a62' : (n.id === '643' && a + b !== 'taskyi' && a + b !== 'kyitas') || (n.id === '804' && (a === 'kyi' || b === 'kyi')) ? '#6a3052' : '#241520'} stroke={n.id === '860' ? GOLD : '#4a2c3d'} strokeWidth={(n.id === '860' ? 2.4 : 1.2) / z} />)}
    <path d={pth} fill="none" stroke={GOLD} strokeWidth={5 / z} strokeDasharray={`${13 / z} ${12 / z}`} opacity={0.4} /><path d={pth} fill="none" stroke={red ? RED : GOLD} strokeWidth={9 / z} pathLength={100} strokeDasharray={`${k * 100} 200`} strokeLinecap="round" />
    <Pin p={A} k={pop(f - 2)} t={ta} z={z} dy={72} /><Pin p={B} k={pop(f - Math.max(20, d * 0.45))} t={tb} z={z} c={GOLD} dy={72} />
    <g transform={`translate(${q(0)} ${q(1)}) rotate(${ang}) scale(${1.5 / z})`}><path d="M34 0 L-6 -7 L-22 -34 L-32 -34 L-22 -5 L-36 -4 L-44 -16 L-52 -16 L-46 0 L-52 16 L-44 16 L-36 4 L-22 5 L-32 34 L-22 34 L-6 7 Z" fill="#fff6ea" /></g>
  </g></svg><Vig k={0.85} /><Abs x={110} y={s.v === 'back' || s.v === 'kback' ? 610 : 90}>{yr ? <Words t={yr} f={f} at={3} style={{fontSize: 190, fontVariantNumeric: 'lining-nums'}} /> : <Words t="Ortga — Toshkentga" f={f} at={3} style={{fontSize: 104}} hi={['Toshkentga']} />}<Small style={{fontSize: 36, color: GOLD, opacity: L(f, 12, 24)}}>{sub}</Small></Abs></AbsoluteFill>;
};
const pw = geoEqualEarth().rotate([-20, 0]).scale(330).translate([960, 610]); const wp = geoPath(pw);
const world = all.filter((c: any) => c.id !== '010').map((c: any, i: number) => ({i, id: c.id, d: wp(c)}));
const arc = (a: number[], b: number[]) => {const g = geoInterpolate(a as any, b as any); return 'M' + Array.from({length: 40}, (_, i) => pw(g(i / 39))!.map((v) => v.toFixed(1)).join(' ')).join('L');};
const ARC = [['mos', 'Moskva'], ['buc', 'Buxarest'], ['par', 'Parij'], ['ny', 'Nyu-York']].map(([k, t]) => ({k, t, p: pw(C[k])!, d: arc(C.tas, C[k])}));
export const World: React.FC<P> = ({f, d, s}) => {
  const A = s.v ? ARC : ARC.slice(0, 3); const T0 = pw(C.tas)!; const z = s.v ? L(f, 0, d, 1.5, 1.0, io) : L(f, 0, d, 2.5, 2.1, io); const mx = s.v ? 960 - 40 : (T0[0] + pw(C.par)![0]) / 2, my = s.v ? 520 : 430;
  return <AbsoluteFill style={{background: '#150b16'}}><svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}><g transform={`translate(960 560) scale(${z}) translate(${-mx} ${-my})`}>
    {world.map((c: any) => <path key={c.i} d={c.d} fill={c.id === '860' ? RED : '#4a2b43'} stroke="#7a4c66" strokeWidth={0.9 / z} />)}
    {A.map((a, i) => {const q = s.v ? 7 : 16; const k = L(f, 6 + i * q, (s.v ? 30 : 46) + i * q, 0, 1, io); return <g key={a.k}><path d={a.d} fill="none" stroke={GOLD} strokeWidth={(s.v ? 7 : 8) / z} pathLength={100} strokeDasharray={`${k * 100} 200`} strokeLinecap="round" /><Pin p={a.p} k={pop(f - (s.v ? 26 : 40) - i * q)} t={a.t} z={z} c={GOLD} dy={a.k === 'buc' ? 74 : -40} anchor={s.v && a.k !== 'mos' ? 'end' : 'middle'} /></g>;})}
    {s.v ? Array.from({length: 4}, (_, i) => {const r = ((f * 2.2 + i * 60) % 240); return <circle key={i} cx={T0[0]} cy={T0[1]} r={r} fill="none" stroke={RED} strokeWidth={3} opacity={0.7 * (1 - r / 240)} />;}) : null}
    <Pin p={T0} k={pop(f - 2)} t="Toshkent" z={z} dy={76} anchor={s.v ? 'start' : 'middle'} />
  </g></svg><Vig k={0.8} /><Dust n={16} /><Abs x={110} y={700}><Words t={s.v ? 'O‘zbek san’ati dunyoda' : 'Yangi bozorlar sari'} f={f} at={3} style={{fontSize: 100}} hi={['dunyoda', 'sari']} /><Small style={{fontSize: 34, color: GOLD, opacity: L(f, 14, 26)}}>{s.v ? 'HAMKORLIK YO‘LLARI' : 'YEVROPA VA ROSSIYA'}</Small></Abs></AbsoluteFill>;
};
export const GlobeNY: React.FC<P> = ({f, d}) => {
  const k = L(f, 8, d - 40, 0, 1, io); const g = geoInterpolate(C.tas, C.ny); const c = g(k); const r = geoOrthographic().rotate([-c[0], -c[1] + 8]).scale(L(f, 0, d, 400, 620, io)).translate([1180, 520]).clipAngle(90); const p = geoPath(r);
  const line = {type: 'LineString', coordinates: Array.from({length: 50}, (_, i) => g((i / 49) * Math.max(0.01, k)))} as any; const vis = (q: any) => geoDistance(q, c as any) < 1.5; const a = r(C.tas as any)!, b = r(C.ny as any)!;
  return <AbsoluteFill style={{background: 'radial-gradient(60% 80% at 62% 48%, #4a1c3c, #130a12)'}}><Dust n={50} c="#fff" seed="st" /><svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
    <circle cx={1180} cy={520} r={r.scale() + 14} fill={GOLD} opacity={0.18} /><circle cx={1180} cy={520} r={r.scale()} fill="#1d1020" /><path d={p(geoGraticule10())!} fill="none" stroke="#5c3850" strokeWidth={1} />
    {all.map((x: any, i: number) => {const q = p(x); return q ? <path key={i} d={q} fill={x.id === '860' ? RED : x.id === '840' ? '#a85a7c' : '#5d3350'} stroke="#21111d" strokeWidth={0.8} /> : null;})}
    <path d={p(line)!} fill="none" stroke={GOLD} strokeWidth={9} strokeLinecap="round" />{vis(C.tas) ? <Pin p={a} k={pop(f - 2)} t="Toshkent" z={1} /> : null}{vis(C.ny) ? <Pin p={b} k={pop(f - d + 62)} t="Nyu-York" z={1} c={GOLD} size={56} /> : null}
  </svg><Vig /><Abs x={110} y={300}><Words t="2010" f={f} at={4} style={{fontSize: 230, color: GOLD, fontVariantNumeric: 'lining-nums'}} /><Small style={{fontSize: 36, color: CREAM, opacity: L(f, 20, 34)}}>HAYOTIDAGI ENG YORQIN</Small><Small style={{fontSize: 36, color: CREAM, opacity: L(f, 26, 40)}}>VOQEALARDAN BIRI</Small></Abs></AbsoluteFill>;
};
const uz = all.find((c: any) => c.id === '860'); const pu = geoConicConformal().parallels([38, 44]).rotate([-64.5, 0]).fitExtent([[260, 210], [1660, 860]], uz); const UZ = geoPath(pu)(uz)!; 
export const Waves: React.FC<P> = ({f, d}) => {
  const T0 = pu(C.tas)!; const ct = [[69.2, 41.3], [66.97, 39.65], [64.4, 39.77], [60.6, 41.55], [59.6, 42.46], [71.78, 40.38], [67.3, 37.2], [65.4, 40.1], [72.3, 40.8]].map((q: any) => pu(q)!);
  return <AbsoluteFill style={{background: '#170c17'}}><svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}><defs><clipPath id="uzc"><path d={UZ} /></clipPath></defs><path d={UZ} fill="#4b1d3c" stroke={GOLD} strokeWidth={4} /><g clipPath="url(#uzc)">{Array.from({length: 7}, (_, i) => {const r = f * 24 - i * 130; return r > 0 ? <circle key={i} cx={T0[0]} cy={T0[1]} r={r} fill="none" stroke={RED} strokeWidth={34} opacity={0.55 * Math.max(0, 1 - r / 1500)} /> : null;})}</g>
    {ct.map((q, i) => {const k = pop(f - Math.hypot(q[0] - T0[0], q[1] - T0[1]) / 24 - 3); return <g key={i} transform={`translate(${q[0]} ${q[1]}) scale(${k})`}><circle r={20} fill="#fff4e6" /><path d="M-6 8 V-12 L9 -16 V4" stroke={RED} strokeWidth={4.5} fill="none" /><circle cx={-9} cy={8} r={5} fill={RED} /><circle cx={6} cy={4} r={5} fill={RED} /></g>;})}</svg>
    <Abs x={110} y={80}><Words t="Butun mamlakat kuyladi" f={f} at={2} style={{fontSize: 96}} hi={['kuyladi']} /></Abs><div style={{position: 'absolute', right: 150, top: 620, transform: `rotate(-8deg) scale(${pop(f - 26)})`, background: RED, color: '#fff', fontFamily: SERIF, fontWeight: 900, fontSize: 130, padding: '4px 50px', borderRadius: 18}}>XIT</div></AbsoluteFill>;
};
export {UZ};
