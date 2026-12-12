import React, {useMemo} from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {geoOrthographic, geoPath, geoGraticule10, geoInterpolate, geoCentroid, GeoPermissibleObjects} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import uzbRegions from '../data/uzb_regions.json';
import {C} from '../theme';
import {HEAD} from '../fonts';
import {prog, ease, easeInOut, lerp} from '../anim';

// eslint-disable-next-line @typescript-eslint/no-explicit-any
const countries = (feature(world as any, (world as any).objects.countries) as any).features as any[];
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const regions = (uzbRegions as any).features as any[];
const graticule = geoGraticule10();

export type Cam = {f: number; lon: number; lat: number; scale: number};
export type Marker = {lon: number; lat: number; label?: string; at: number; sub?: string; big?: boolean; side?: 'l' | 'r'};
export type Route = {from: [number, number]; to: [number, number]; at: number; len?: number};
export type Label = {lon: number; lat: number; text: string; at: number; size?: number; color?: string};

export type MapProps = {
  cams: Cam[];
  highlight?: {names: string[]; at: number; color?: string}[];
  dim?: boolean; // dim non-highlighted
  regions?: {at: number; seq?: boolean; every?: number};
  markers?: Marker[];
  routes?: Route[];
  labels?: Label[];
};

const camAt = (cams: Cam[], f: number) => {
  if (f <= cams[0].f) return cams[0];
  for (let i = 0; i < cams.length - 1; i++) {
    const a = cams[i];
    const b = cams[i + 1];
    if (f <= b.f) {
      const t = easeInOut((f - a.f) / (b.f - a.f));
      return {
        f,
        lon: lerp(a.lon, b.lon, t),
        lat: lerp(a.lat, b.lat, t),
        scale: Math.exp(lerp(Math.log(a.scale), Math.log(b.scale), t)),
      };
    }
  }
  return cams[cams.length - 1];
};

export const MapView: React.FC<MapProps> = ({cams, highlight = [], dim = false, regions: reg, markers = [], routes = [], labels = []}) => {
  const f = useCurrentFrame();
  const cam = camAt(cams, f);
  const proj = useMemo(() => geoOrthographic().clipAngle(90).translate([960, 540]).precision(0.4), []);
  proj.rotate([-cam.lon, -cam.lat, 0]).scale(cam.scale);
  const path = geoPath(proj);
  const globeR = cam.scale;
  const showAtmo = globeR < 1400;

  const hlAlpha = (name: string) => {
    let a = 0;
    let col: string = C.yellow;
    for (const h of highlight) {
      if (h.names.includes(name)) {
        const p = prog(f, h.at, 24);
        if (p > a) {
          a = p;
          col = h.color ?? C.yellow;
        }
      }
    }
    return {a, col};
  };
  const anyHl = highlight.length > 0 && highlight.some((h) => f > h.at);
  const dimP = dim && highlight.length ? prog(f, highlight[0].at, 24) : 0;

  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <defs>
          <radialGradient id="ocean" cx="45%" cy="40%" r="65%">
            <stop offset="0%" stopColor="#1b2a42" />
            <stop offset="100%" stopColor="#0d1522" />
          </radialGradient>
          <radialGradient id="atmo" cx="50%" cy="50%" r="50%">
            <stop offset="88%" stopColor="rgba(120,160,220,0)" />
            <stop offset="94%" stopColor="rgba(120,160,220,0.18)" />
            <stop offset="100%" stopColor="rgba(120,160,220,0)" />
          </radialGradient>
          <filter id="glowY" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="6" result="b" />
            <feMerge>
              <feMergeNode in="b" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
        </defs>
        {showAtmo && <circle cx={960} cy={540} r={globeR * 1.07} fill="url(#atmo)" />}
        <path d={path({type: 'Sphere'} as GeoPermissibleObjects) ?? ''} fill="url(#ocean)" />
        <path d={path(graticule) ?? ''} fill="none" stroke="#2a3a55" strokeWidth={0.7} strokeOpacity={0.55} />
        {countries.map((c, i) => {
          const d = path(c);
          if (!d) return null;
          const {a, col} = hlAlpha(c.properties.name);
          const base = dimP > 0 && a === 0 ? `rgba(28,38,54,${1 - dimP * 0.35})` : '#1f2a3b';
          return (
            <g key={i}>
              <path d={d} fill={base} stroke="#46546b" strokeWidth={0.8} strokeOpacity={0.9} />
              {a > 0 && <path d={d} fill={col} fillOpacity={0.16 * a} stroke="none" />}
              {a > 0 && <path d={d} fill="none" stroke={col} strokeWidth={2.4} strokeOpacity={a} filter="url(#glowY)" />}
            </g>
          );
        })}
        {reg &&
          regions.map((r, i) => {
            const d = path(r);
            if (!d) return null;
            const every = reg.every ?? 7;
            const p0 = prog(f, reg.at, 20);
            const pi = reg.seq ? prog(f, reg.at + 8 + i * every, 14) : 0;
            const pulse = reg.seq ? Math.max(0, 1 - Math.abs(f - (reg.at + 8 + i * every + 10)) / 22) : 0;
            return (
              <path
                key={`r${i}`}
                d={d}
                fill={C.red}
                fillOpacity={0.08 * pi + 0.32 * pulse}
                stroke={C.yellow}
                strokeOpacity={0.55 * p0}
                strokeWidth={1.2}
              />
            );
          })}
        {routes.map((r, i) => {
          const len = r.len ?? 30;
          const p = prog(f, r.at, len, easeInOut);
          if (p <= 0) return null;
          const interp = geoInterpolate(r.from, r.to);
          const pts: [number, number][] = [];
          const N = 40;
          for (let k = 0; k <= N * p; k++) {
            const ll = interp(k / N);
            const xy = proj(ll);
            if (xy) pts.push(xy as [number, number]);
          }
          if (pts.length < 2) return null;
          // lift the arc for a nicer curve
          const lifted = pts.map(([x, y], k) => {
            const tt = k / N;
            return [x, y - Math.sin(Math.PI * tt) * 60] as [number, number];
          });
          const d = 'M' + lifted.map((q) => q.join(',')).join('L');
          const end = lifted[lifted.length - 1];
          const prev = lifted[Math.max(0, lifted.length - 3)];
          const ang = (Math.atan2(end[1] - prev[1], end[0] - prev[0]) * 180) / Math.PI;
          return (
            <g key={`ro${i}`}>
              <path d={d} fill="none" stroke={C.red} strokeWidth={3} strokeDasharray="10 8" strokeDashoffset={-f * 1.2} />
              <path d={d} fill="none" stroke={C.red} strokeWidth={8} strokeOpacity={0.15} />
              <polygon points="0,-9 18,0 0,9" fill={C.red} transform={`translate(${end[0]},${end[1]}) rotate(${ang})`} />
            </g>
          );
        })}
        {labels.map((l, i) => {
          const xy = proj([l.lon, l.lat]);
          if (!xy) return null;
          const p = prog(f, l.at, 18);
          return (
            <text
              key={`l${i}`}
              x={xy[0]}
              y={xy[1] + (1 - p) * 10}
              textAnchor="middle"
              fontFamily={HEAD}
              fontSize={l.size ?? 26}
              letterSpacing="0.22em"
              fill={l.color ?? C.white}
              opacity={p * 0.9}
              style={{textTransform: 'uppercase'}}
            >
              {l.text}
            </text>
          );
        })}
      </svg>
      {markers.map((m, i) => (
        <MapMarker key={i} m={m} xy={proj([m.lon, m.lat]) as [number, number] | null} />
      ))}
    </AbsoluteFill>
  );
};

const MapMarker: React.FC<{m: Marker; xy: [number, number] | null}> = ({m, xy}) => {
  const f = useCurrentFrame();
  if (!xy) return null;
  const p = prog(f, m.at, 18, ease);
  if (p <= 0) return null;
  const pulse = ((f - m.at) % 45) / 45;
  const r = m.big ? 14 : 9;
  const side = m.side ?? 'r';
  return (
    <div style={{position: 'absolute', left: xy[0], top: xy[1]}}>
      <svg width={300} height={300} style={{position: 'absolute', left: -150, top: -150, overflow: 'visible'}}>
        <circle cx={150} cy={150} r={r + pulse * 46} fill="none" stroke={C.yellow} strokeWidth={2} opacity={(1 - pulse) * p} />
        <circle cx={150} cy={150} r={r * 2.2 * p} fill={C.yellow} opacity={0.18} />
        <circle cx={150} cy={150} r={r * p} fill={C.yellow} stroke="#111" strokeWidth={2} />
      </svg>
      {m.label && (
        <div
          style={{
            position: 'absolute',
            [side === 'r' ? 'left' : 'right']: 34,
            top: -30,
            whiteSpace: 'nowrap',
            opacity: p,
            transform: `translateX(${(1 - p) * (side === 'r' ? -20 : 20)}px)`,
            textAlign: side === 'r' ? 'left' : 'right',
          }}
        >
          <div
            style={{
              display: 'inline-block',
              background: 'rgba(12,16,24,0.82)',
              borderLeft: side === 'r' ? `4px solid ${C.yellow}` : undefined,
              borderRight: side === 'l' ? `4px solid ${C.yellow}` : undefined,
              padding: '8px 18px',
            }}
          >
            <div style={{fontFamily: HEAD, fontWeight: 600, fontSize: m.big ? 40 : 30, color: C.white, letterSpacing: '0.08em', textTransform: 'uppercase'}}>
              {m.label}
            </div>
            {m.sub && <div style={{fontFamily: HEAD, fontSize: 20, color: C.yellow, letterSpacing: '0.2em', marginTop: 2}}>{m.sub}</div>}
          </div>
        </div>
      )}
    </div>
  );
};

export const centroidOf = (name: string) => {
  const c = countries.find((x) => x.properties.name === name);
  return c ? geoCentroid(c) : [0, 0];
};
