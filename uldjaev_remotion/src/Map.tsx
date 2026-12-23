import {geoGraticule, geoMercator, geoPath, geoInterpolate} from 'd3-geo';
import {feature} from 'topojson-client';
import atlas from 'world-atlas/countries-50m.json';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {C} from './ui';
const proj = geoMercator().center([54, 48]).scale(1500).translate([540, 960]);
const path = geoPath(proj);
const all = (feature(atlas as never, (atlas as never as {objects: {countries: never}}).objects.countries) as never as {features: {id: string; properties: {name: string}}[]}).features;
const LAND = path(feature(atlas as never, (atlas as never as {objects: {land: never}}).objects.land) as never) || '';
const BORDERS = all.filter((c) => ['Kazakhstan', 'Uzbekistan', 'Turkmenistan', 'Kyrgyzstan', 'Tajikistan', 'Finland', 'Belarus', 'Latvia', 'Estonia', 'Lithuania', 'China', 'Afghanistan', 'Iran'].includes(c.properties.name)).map((c) => path(c as never) || '').join('');
const GRID = path(geoGraticule().step([5, 5])()) || '';
const UZ = path(all.find((c) => c.properties.name === 'Uzbekistan') as never) || '';
const P = {msk: [37.6, 55.75] as [number, number], tas: [69.25, 41.3] as [number, number], psk: [69.35, 40.9] as [number, number]};
const route = Array.from({length: 61}, (_, i) => {const [x, y] = proj(geoInterpolate(P.msk, P.tas)(i / 60))!; return [x, y - Math.sin((i / 60) * Math.PI) * 130];});
const D = 'M' + route.map((p) => p.join(',')).join('L');
const at = (t: number) => {const k = Math.max(0, Math.min(59.999, t * 60)), i = Math.floor(k), r = k - i; return [route[i][0] + (route[i + 1][0] - route[i][0]) * r, route[i][1] + (route[i + 1][1] - route[i][1]) * r];};
type Cam = {t: number; c: [number, number]; s: number};
const Pin = ({at: ll, label, s, delay, color, side = 1}: {at: [number, number]; label: string; s: number; delay: number; color: string; side?: number}) => {
  const fr = useCurrentFrame(); const {fps} = useVideoConfig();
  const [x, y] = proj(ll)!; const p = spring({frame: fr - delay, fps, config: {damping: 12, stiffness: 170}});
  const pulse = (Math.max(0, fr - delay) % 26) / 26;
  return <g transform={`translate(${x},${y}) scale(${Math.max(0, p) / s})`} opacity={fr >= delay ? 1 : 0}>
    <circle r={20 + pulse * 90} fill="none" stroke={color} strokeWidth={5} opacity={1 - pulse} />
    <circle r={20} fill={color} /><circle r={8} fill="#fff" />
    <text x={side > 0 ? 46 : 40} y={side > 0 ? 28 : 130} textAnchor={side > 0 ? 'start' : 'end'} fontFamily="Anton" fontSize={96} fill="#fff" stroke="#060a12" strokeWidth={14} paintOrder="stroke">{label}</text>
  </g>;
};
export const MapScene = ({cams, mode}: {cams: Cam[]; mode: 'moscow' | 'route' | 'flow' | 'piskent'}) => {
  const fr = useCurrentFrame(); const ts = cams.map((c) => c.t);
  const ip = (v: number[]) => ts.length > 1 ? interpolate(fr, ts, v, {easing: Easing.bezier(0.3, 0, 0.1, 1), extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : v[0];
  const pts = cams.map((c) => proj(c.c)!); const s = Math.exp(ip(cams.map((c) => Math.log(c.s)))); const cx = ip(pts.map((p) => p[0])), cy = ip(pts.map((p) => p[1]));
  const warm = mode === 'flow' || mode === 'piskent'; const col = warm ? C.green : C.amber;
  const draw = interpolate(fr, [4, 24], [0, 1], {easing: Easing.inOut(Easing.cubic), extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const head = at(draw), prev = at(Math.max(0, draw - 0.02));
  return <AbsoluteFill style={{background: warm ? 'radial-gradient(circle at 50% 45%,#0b2a20,#03100b 75%)' : 'radial-gradient(circle at 50% 45%,#0c1a30,#04070d 75%)', perspective: 1500}}>
    <AbsoluteFill style={{transform: `rotateX(${interpolate(fr, [0, 50], [30, 18], {extrapolateRight: 'clamp'})}deg) scale(1.28)`}}>
      <svg width={1080} height={1920} style={{overflow: 'visible'}}>
        <defs><radialGradient id="lc" gradientUnits="userSpaceOnUse" cx={cx} cy={cy} r={900 / s}><stop offset="0" stopColor="#4a6ea6" /><stop offset="1" stopColor="#1d2f4d" /></radialGradient><radialGradient id="lw" gradientUnits="userSpaceOnUse" cx={cx} cy={cy} r={900 / s}><stop offset="0" stopColor="#2f7d60" /><stop offset="1" stopColor="#143a2c" /></radialGradient></defs>
        <g transform={`translate(540,900) scale(${s}) translate(${-cx},${-cy})`}>
          <path d={LAND} transform={`translate(0,${9 / s})`} fill="#000" opacity={0.55} />
          <path d={LAND} fill={`url(#${warm ? 'lw' : 'lc'})`} stroke={warm ? '#8fe0bd' : '#9cc0f2'} strokeWidth={2.6 / s} />
          <path d={GRID} fill="none" stroke="#fff" opacity={0.09} strokeWidth={1.5 / s} />
          <path d={BORDERS} fill="none" stroke={warm ? '#6fc4a0' : '#7fa3d6'} strokeWidth={2 / s} />
          {mode !== 'moscow' && <path d={UZ} fill={col} opacity={mode === 'route' ? interpolate(fr, [14, 24], [0.15, 0.9], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 0.8} stroke="#fff" strokeWidth={3 / s} />}
          {(mode === 'route' || mode === 'flow') && <><path d={D} fill="none" stroke="#fff" opacity={0.25} strokeWidth={6 / s} strokeDasharray={`${14 / s} ${12 / s}`} />
            <path d={D} pathLength={1} fill="none" stroke={mode === 'flow' ? '#c8ffd9' : '#fff'} strokeWidth={9 / s} strokeLinecap="round" strokeDasharray={`${draw} 2`} /></>}
          {mode === 'route' && <g transform={`translate(${head[0]},${head[1]}) scale(${1.5 / s}) rotate(${(Math.atan2(head[1] - prev[1], head[0] - prev[0]) * 180) / Math.PI + 90})`}><path d="M0-46C7-46 9-34 9-26V-10L46 14V24L9 12V32L20 42V48L0 42-20 48V42L-9 32V12L-46 24V14L-9-10V-26C-9-34-7-46 0-46Z" fill="#fff" stroke="#060a12" strokeWidth={3} /></g>}
          {mode === 'flow' && Array.from({length: 9}, (_, i) => {const t = (fr - 8 - i * 5) / 26; if (t < 0 || t > 1) return null; const [x, y] = at(Easing.inOut(Easing.quad)(t)); const so = t > 0.5; return <g key={i} transform={`translate(${x},${y}) scale(${(1 + 0.35 * Math.sin(t * Math.PI)) / s})`}><circle r={40} fill={so ? C.green : C.amber} stroke="#fff" strokeWidth={5} /><text y={15} textAnchor="middle" fontFamily="Manrope" fontWeight={800} fontSize={so ? 28 : 44} fill={so ? '#fff' : '#1a1000'}>{so ? 'so‘m' : '₽'}</text></g>;})}
          {mode !== 'piskent' && <Pin at={P.msk} label="MOSKVA" s={s} delay={mode === 'moscow' ? 9 : 0} color={C.amber} side={mode === 'moscow' ? 1 : 1} />}
          {(mode === 'route' || mode === 'flow') && <Pin at={P.tas} label={mode === 'flow' ? 'O‘ZBEKISTON' : 'TOSHKENT'} s={s} delay={mode === 'route' ? 18 : 3} color={col} side={-1} />}
          {mode === 'piskent' && <Pin at={P.psk} label="PISKENT" s={s} delay={7} color={C.amber} />}
        </g>
      </svg>
    </AbsoluteFill>
  </AbsoluteFill>;
};
export const PLACES = P;
