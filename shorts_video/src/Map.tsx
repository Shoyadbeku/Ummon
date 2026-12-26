import React from 'react';
import {geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import {AbsoluteFill, Easing, interpolate} from 'remotion';
import {C, DISPLAY, cl, ramp, useT} from './kit';

const W = world as any;
const all = (feature(W, W.objects.countries) as any).features as any[];
const uz = all.find((c) => c.properties.name === 'Uzbekistan');
const near = all.filter((c) => ['Kazakhstan', 'Turkmenistan', 'Kyrgyzstan', 'Tajikistan', 'Afghanistan', 'Iran', 'Russia', 'China'].includes(c.properties.name));
const proj = geoMercator().fitExtent([[70, 640], [1010, 1240]], uz); const path = geoPath(proj);
const uzD = path(uz)!, nearD = near.map((c) => path(c)!);
const cities: [number, number][] = [[69.24, 41.3], [66.96, 39.65], [64.42, 39.77], [71.78, 40.38], [59.6, 42.46], [60.63, 41.55], [67.28, 37.22], [65.79, 38.86], [71.67, 41.0], [65.37, 40.08], [67.84, 40.12], [72.34, 40.78]];
const pts = cities.map((c) => proj(c)!);

/** Butun O'zbekiston bo'ylab tarqalayotgan to'lqin (Toshkentdan) */
export const FameMap: React.FC = () => {
  const t = useT(); const z = interpolate(t, [0, 2.4], [1.9, 1], {...cl, easing: Easing.bezier(0.2, 0.9, 0.3, 1)}); const [tx, ty] = pts[0];
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 48%, #1d1836 0%, #0a0915 75%)'}}>
      <svg viewBox="0 0 1080 1920" style={{position: 'absolute', inset: 0, transformOrigin: `${tx}px ${ty}px`, transform: `perspective(1500px) rotateX(${22 - t * 4}deg) scale(${z})`}}>
        <defs>
          <clipPath id="uz"><path d={uzD} /></clipPath>
          <radialGradient id="g"><stop offset="0" stopColor={C.amber} stopOpacity=".95" /><stop offset=".75" stopColor="#ff7a2e" stopOpacity=".85" /><stop offset="1" stopColor={C.red} stopOpacity=".15" /></radialGradient>
        </defs>
        {nearD.map((d, i) => <path key={i} d={d} fill="#17142a" stroke="#39325e" strokeWidth={2} />)}
        <path d={uzD} fill="#2b2350" stroke={C.amber} strokeWidth={5} style={{filter: 'drop-shadow(0 0 22px rgba(255,194,51,.7))'}} />
        <g clipPath="url(#uz)"><circle cx={tx} cy={ty} r={ramp(t, 0.35, 1.5, Easing.inOut(Easing.cubic)) * 1050} fill="url(#g)" /></g>
        {[0, 0.35, 0.7].map((d) => { const p = ((t - 0.3 - d) % 1.1) / 1.1; return t > 0.3 + d ? <circle key={d} cx={tx} cy={ty} r={p * 520} fill="none" stroke="#fff" strokeWidth={5} opacity={(1 - p) * 0.55} /> : null; })}
        {pts.map(([x, y], i) => { const p = ramp(t, 0.35 + Math.hypot(x - tx, y - ty) / 1000, 0.75 + Math.hypot(x - tx, y - ty) / 1000); return <circle key={i} cx={x} cy={y} r={11 * p} fill="#fff" style={{filter: 'drop-shadow(0 0 12px #fff)'}} />; })}
      </svg>
      <div style={{position: 'absolute', top: 1290, width: '100%', textAlign: 'center', fontFamily: DISPLAY, fontSize: 150, color: '#fff', opacity: ramp(t, 0.45, 0.8), letterSpacing: interpolate(t, [0.4, 2.2], [26, 4], cl), textShadow: '0 10px 50px rgba(0,0,0,.7)'}}>O‘ZBEKISTON</div>
    </AbsoluteFill>
  );
};
