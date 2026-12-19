import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {geoMercator, geoPath, geoInterpolate} from 'd3-geo';
import {feature} from 'topojson-client';
// @ts-ignore json import
import world from 'world-atlas/countries-50m.json';
import {BODY, C, HEAD} from './theme';

const countries: any[] = (feature(world as any, (world as any).objects.countries) as any).features;
const byId = (id: string) => countries.find((f) => String(f.id) === id);
const UZ = byId('860');
const TR = byId('792');
const NEIGH = ['398', '795', '762', '417', '004', '364', '792', '268', '051', '031', '643', '156', '586', '368', '760'].map(byId).filter(Boolean);

const TASHKENT: [number, number] = [69.24, 41.31];
const ISTANBUL: [number, number] = [28.98, 41.01];

const Pin: React.FC<{x: number; y: number; at: number; label: string; color?: string}> = ({x, y, at, label, color = C.red}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: frame - at, fps, config: {damping: 10, stiffness: 200}});
  const pulse = ((frame - at) % 30) / 30;
  if (frame < at) return null;
  return (
    <g transform={`translate(${x},${y})`}>
      <circle r={20 + pulse * 70} fill="none" stroke={color} strokeWidth={4} opacity={1 - pulse} />
      <circle r={16 * sp} fill={color} stroke="#fff" strokeWidth={5} />
      <g transform={`translate(0,${-40 - 20 * sp})`} opacity={sp}>
        <rect x={-label.length * 17 - 24} y={-58} width={label.length * 34 + 48} height={72} rx={12} fill="#fff" />
        <text x={0} y={-8} textAnchor="middle" fontFamily={HEAD} fontSize={60} fill="#111" letterSpacing={3}>
          {label}
        </text>
      </g>
    </g>
  );
};

/** Uzbekistan map with Tashkent pin. */
export const UzbekMap: React.FC<{at?: number}> = ({at = 0}) => {
  const frame = useCurrentFrame() - at;
  const {projection, path} = useMemo(() => {
    const projection = geoMercator().fitExtent([[90, 560], [990, 1260]], UZ);
    return {projection, path: geoPath(projection)};
  }, []);
  const draw = interpolate(frame, [0, 34], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const fill = interpolate(frame, [24, 44], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const cam = interpolate(frame, [0, 120], [1.18, 1.0], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const [tx, ty] = projection(TASHKENT) as [number, number];
  return (
    <AbsoluteFill style={{transform: `scale(${cam})`, transformOrigin: `${tx}px ${ty}px`}}>
      <svg width={1080} height={1920}>
        <defs>
          <filter id="glow"><feGaussianBlur stdDeviation="8" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
          <linearGradient id="uzfill" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#1EB5E5" stopOpacity="0.55" />
            <stop offset="1" stopColor="#1FAF5A" stopOpacity="0.55" />
          </linearGradient>
        </defs>
        {NEIGH.map((f: any, i: number) => (
          <path key={i} d={path(f) || ''} fill="rgba(255,255,255,0.04)" stroke="rgba(255,255,255,0.22)" strokeWidth={1.5} opacity={draw} />
        ))}
        <path d={path(UZ) || ''} fill="url(#uzfill)" opacity={fill} />
        <path d={path(UZ) || ''} fill="none" stroke="#fff" strokeWidth={5} pathLength={1} strokeDasharray="1" strokeDashoffset={1 - draw} filter="url(#glow)" />
        <Pin x={tx} y={ty} at={at + 36} label="TOSHKENT" />
      </svg>
    </AbsoluteFill>
  );
};

/** Flight arc Tashkent -> Istanbul. */
export const FlightMap: React.FC<{at?: number}> = ({at = 0}) => {
  const frame = useCurrentFrame() - at;
  const {projection, path} = useMemo(() => {
    const projection = geoMercator().fitExtent([[60, 640], [1020, 1180]], {type: 'FeatureCollection', features: [UZ, TR]} as any);
    return {projection, path: geoPath(projection)};
  }, []);
  const prog = interpolate(frame, [10, 50], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)});
  const a = projection(TASHKENT) as [number, number];
  const b = projection(ISTANBUL) as [number, number];
  const mx = (a[0] + b[0]) / 2;
  const my = Math.min(a[1], b[1]) - 260;
  const arc = `M${a[0]},${a[1]} Q${mx},${my} ${b[0]},${b[1]}`;
  const t = prog;
  const px = (1 - t) * (1 - t) * a[0] + 2 * (1 - t) * t * mx + t * t * b[0];
  const py = (1 - t) * (1 - t) * a[1] + 2 * (1 - t) * t * my + t * t * b[1];
  const dx = 2 * (1 - t) * (mx - a[0]) + 2 * t * (b[0] - mx);
  const dy = 2 * (1 - t) * (my - a[1]) + 2 * t * (b[1] - my);
  const ang = (Math.atan2(dy, dx) * 180) / Math.PI;
  void geoInterpolate;
  return (
    <AbsoluteFill>
      <svg width={1080} height={1920}>
        {NEIGH.map((f: any, i: number) => (
          <path key={i} d={path(f) || ''} fill="rgba(255,255,255,0.05)" stroke="rgba(255,255,255,0.25)" strokeWidth={1.5} />
        ))}
        <path d={path(UZ) || ''} fill="rgba(30,181,229,0.5)" stroke="#fff" strokeWidth={3} />
        <path d={path(TR) || ''} fill="rgba(227,10,23,0.5)" stroke="#fff" strokeWidth={3} />
        <path d={arc} fill="none" stroke={C.gold} strokeWidth={7} strokeDasharray="1" pathLength={1} strokeDashoffset={1 - prog} strokeLinecap="round" />
        <path d={arc} fill="none" stroke={C.gold} strokeWidth={22} strokeDasharray="1" pathLength={1} strokeDashoffset={1 - prog} opacity={0.18} />
        <g transform={`translate(${px},${py}) rotate(${ang})`} opacity={prog > 0 && prog < 1 ? 1 : prog >= 1 ? 0 : 0}>
          <path d="M28 0 L-18 -20 L-10 0 L-18 20 Z" fill="#fff" />
        </g>
        <Pin x={a[0]} y={a[1]} at={at} label="TOSHKENT" color={C.cyan} />
        <Pin x={b[0]} y={b[1]} at={at + 48} label="TURKIYA" />
      </svg>
      <div style={{position: 'absolute', top: 1260, width: '100%', textAlign: 'center', fontFamily: BODY, fontWeight: 800, fontSize: 46, color: '#fff', opacity: interpolate(frame, [50, 60], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}), letterSpacing: 2}}>
        SINOVDAN O‘TDI
      </div>
    </AbsoluteFill>
  );
};
