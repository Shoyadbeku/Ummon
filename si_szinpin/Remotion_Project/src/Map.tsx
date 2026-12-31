import React from 'react';
import {AbsoluteFill} from 'remotion';
import {geoMercator, geoEqualEarth, geoPath, geoInterpolate} from 'd3-geo';
import {feature} from 'topojson-client';
import w50 from 'world-atlas/countries-50m.json';
import {Abs, Bg, CREAM, DIM, GOLD, INK, L, P, RED, SANS, SERIF, Small, Words, io, pop} from './fx';
const all = (feature(w50 as any, (w50 as any).objects.countries) as any).features;
const pc = geoMercator().center([104, 35]).scale(1080).translate([960, 540]);
const gp = geoPath(pc);
const near = all.filter((c: any) => {const [[a, b], [x, y]] = gp.bounds(c); return x > -400 && a < 2300 && y > -400 && b < 1500 && x - a < 6000;}).map((c: any) => ({id: c.id, d: gp(c)}));
export const CN: string = near.find((c: any) => c.id === '156').d;
const pw = geoEqualEarth().rotate([-150, 0]).scale(345).translate([960, 600]); const wp = geoPath(pw);
const world = all.filter((c: any) => c.id !== '010').map((c: any) => ({id: c.id, d: wp(c)}));
const BJ = pc([116.4, 39.9])!, LJ = pc([109.98, 36.8])!;
const Pin: React.FC<{p: number[]; k: number; t: string; c?: string; z: number; dy?: number; right?: boolean}> = ({p, k, t, c = RED, z, dy = -24, right}) => (
  <g transform={`translate(${p[0]} ${p[1]}) scale(${k / z})`}><circle r={13} fill={c} /><circle r={28} fill="none" stroke={c} strokeWidth={3} opacity={0.6} />
    <text x={right ? 44 : 0} y={right ? 12 : dy - 20} textAnchor={right ? 'start' : 'middle'} fontFamily={SANS} fontWeight={900} fontSize={42} fill={CREAM} stroke={INK} strokeWidth={8} paintOrder="stroke">{t}</text></g>
);
export const MapVillage: React.FC<P> = ({f, d, s}) => {
  const v = s.v; const go = L(f, v === 2 ? 4 : 12, v === 0 ? 62 : v === 1 ? 95 : 60, 0, 1, io); const back = v === 2 ? L(f, 76, 118, 0, 1, io) : 0;
  const z = v === 0 ? L(f, 0, d, 1.5, 2.5, io) : v === 1 ? L(f, 0, 110, 1.15, 3, io) : 2.9;
  const mx = (BJ[0] + LJ[0]) / 2 - (v === 0 ? 10 : 0), my = (BJ[1] + LJ[1]) / 2;
  const cx = (LJ[0] + BJ[0]) / 2 - 24, cy = Math.min(LJ[1], BJ[1]) - 34;
  const A = v === 2 ? LJ : BJ, B = v === 2 ? BJ : LJ; const path = `M${A[0]} ${A[1]} Q${cx} ${cy} ${B[0]} ${B[1]}`;
  const k = v === 2 ? go * (1 - back) : go; const q = (a: number, b: number, c: number) => (1 - k) * (1 - k) * a + 2 * k * (1 - k) * b + k * k * c;
  return (
    <AbsoluteFill style={{background: '#101418'}}>
      <svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}>
        <g transform={`translate(960 ${v ? 560 : 540}) scale(${z}) translate(${-mx} ${-my})`}>
          {near.map((c: any) => <path key={c.id + c.d.length} d={c.d} fill={c.id === '156' ? '#4a1c20' : '#1c2126'} stroke={c.id === '156' ? RED : '#343b42'} strokeWidth={(c.id === '156' ? 2.4 : 1) / z} />)}
          <path d={path} fill="none" stroke={GOLD} strokeWidth={7 / z} strokeDasharray={`${14 / z} ${11 / z}`} pathLength={undefined} opacity={0.35} />
          <path d={path} fill="none" stroke={v === 2 && back > 0 ? RED : GOLD} strokeWidth={9 / z} pathLength={100} strokeDasharray={`${k * 100} 200`} />
          <circle cx={q(A[0], cx, B[0])} cy={q(A[1], cy, B[1])} r={17 / z} fill={CREAM} stroke={INK} strokeWidth={4 / z} />
          <Pin p={BJ} k={pop(f - 2)} t="Pekin" z={z} right /><Pin p={LJ} k={v === 0 ? pop(f - 40) : v === 1 ? pop(f - 70) : 1} t="Lyantszyaxe" z={z} dy={96} c={GOLD} />
        </g>
      </svg>
      <AbsoluteFill style={{background: 'radial-gradient(75% 80% at 50% 50%, transparent 40%, rgba(8,9,11,.85) 100%)'}} />
      {v === 0 ? <Abs x={110} y={120}><Words t="15 yosh" f={f} at={4} style={{fontSize: 150}} hi={['15']} /><Small style={{fontSize: 38, color: CREAM}}>OLIS QISHLOQQA JO‘NATILDI</Small></Abs> : null}
      {v === 1 ? <><Abs x={110} y={110}><Words t="1969" f={f} at={4} style={{fontSize: 210, color: RED}} /></Abs><Abs x={116} y={360} style={{opacity: L(f, 26, 40)}}><Small style={{fontSize: 34, color: CREAM}}>15 YOSH · SHENSI VILOYATI</Small><Small style={{fontSize: 24, marginTop: 8, letterSpacing: 0}}>Manbalarda 1968–1969-yillar ko‘rsatiladi</Small></Abs></> : null}
      {v === 2 ? <><Abs x={110} y={110}><Words t="Pekinga qochdi" f={f} at={2} style={{fontSize: 104, opacity: 1 - back * 0.6}} />{back > 0 ? <Words t="Ortga qaytarishdi" f={f} at={78} style={{fontSize: 104, color: RED, marginTop: 14}} /> : null}</Abs></> : null}
    </AbsoluteFill>
  );
};
export const YearMap: React.FC<P> = ({f, d}) => {
  const y = Math.round(L(f, 0, 34, 2026, 1953, io)); const z = L(f, 20, d + 10, 1, 3.4, io);
  return (
    <AbsoluteFill style={{background: '#101418'}}>
      <svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0, opacity: 0.85}}><g transform={`translate(${L(f, 20, 90, 960, 1290, io)} 540) scale(${z}) translate(${-BJ[0] + L(f, 0, 60, 120, 0)} ${-BJ[1]})`}>
        {near.map((c: any) => <path key={c.id + c.d.length} d={c.d} fill={c.id === '156' ? '#4a1c20' : '#1c2126'} stroke={c.id === '156' ? RED : '#343b42'} strokeWidth={2 / z} />)}
        {f > 34 ? [0, 1, 2].map((i) => {const k = ((f - 34 + i * 14) % 42) / 42; return <circle key={i} cx={BJ[0]} cy={BJ[1]} r={(k * 130) / z} fill="none" stroke={GOLD} strokeWidth={4 / z} opacity={1 - k} />;}) : null}
        <Pin p={BJ} k={pop(f - 34)} t="Pekin" z={z} right />
      </g></svg>
      <AbsoluteFill style={{background: 'linear-gradient(90deg, rgba(12,13,16,.95) 25%, transparent 75%)'}} />
      <Abs x={110} y={330}><div style={{fontFamily: SERIF, fontWeight: 900, fontSize: 290, color: CREAM, lineHeight: 1, fontVariantNumeric: 'lining-nums tabular-nums', transform: `scale(${1 + 0.05 * (1 - L(f, 34, 46))})`, transformOrigin: 'left'}}>{y}</div>
        <Small style={{fontSize: 38, color: GOLD, opacity: L(f, 40, 52), marginTop: 20}}>SI SZINPIN TUG‘ILDI</Small></Abs>
    </AbsoluteFill>
  );
};
export const MapIowa: React.FC<P> = ({f, d}) => {
  const a: [number, number] = [116.4, 39.9], b: [number, number] = [-91.05, 41.42]; const ip = geoInterpolate(a, b); const k = L(f, 14, 92, 0, 1, io);
  const pts = Array.from({length: 61}, (_, i) => pw(ip(i / 60))!); const pt = pw(ip(k))!; const z = L(f, 60, d, 1, 1.35, io); const B = pw(b)!, A = pw(a)!;
  return (
    <AbsoluteFill style={{background: '#0f1518'}}>
      <svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}><g transform={`translate(960 540) scale(${z}) translate(${-960 - L(f, 60, d, 0, 180, io)} -540)`}>
        {world.map((c: any) => <path key={c.id + c.d.length} d={c.d} fill={c.id === '156' ? '#4a1c20' : c.id === '840' ? '#1d3346' : '#1d2327'} stroke="#39424a" strokeWidth={1} />)}
        <path d={'M' + pts.slice(0, Math.max(1, Math.round(k * 60) + 1)).map((p) => p.join(' ')).join('L')} fill="none" stroke={GOLD} strokeWidth={6} strokeDasharray="16 10" />
        <circle cx={pt[0]} cy={pt[1]} r={14} fill={CREAM} />
        <Pin p={A} k={pop(f - 6)} t="Pekin" z={z} dy={90} /><Pin p={B} k={pop(f - 88)} t="Ayova" z={z} c={GOLD} dy={90} />
      </g></svg>
      <Abs x={110} y={560}><Words t="1985" f={f} at={3} style={{fontSize: 210, color: RED}} /><Small style={{fontSize: 36, color: CREAM, opacity: L(f, 30, 44), marginTop: 6}}>KICHIK AMALDOR. BIRINCHI AMERIKA.</Small></Abs>
    </AbsoluteFill>
  );
};
export {near, BJ, pc, Bg, DIM};
