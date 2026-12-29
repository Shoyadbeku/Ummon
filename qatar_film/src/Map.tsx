import React, {createContext, useContext} from 'react';
import {AbsoluteFill, staticFile} from 'remotion';
import geo from './geo.json';
import {BODY, C, HEAD, ioE, mix, pr} from './kit';
export const G = geo as unknown as Record<string, string>;
export const K = Math.cos((25 * Math.PI) / 180);
type Cam = {x: number; y: number; w: number};
const Ctx = createContext<Cam>({x: 0, y: 0, w: 10});
const BASES: Record<string, [string, number, number, number, number][]> = {
  day: [['bm_wide', -130, -20, 155, 75], ['bm_world', -30, -15, 150, 75], ['bm_gulf', 42, 18, 66, 34]],
  night: [['night_wide', -130, -20, 155, 75], ['night_world', -30, -15, 150, 75], ['night_gulf', 42, 18, 66, 34]],
};
/** cam: [vaqt, lon, lat, kenglik(gradus)] kalit kadrlari */
export const Map: React.FC<{T: number; cam: [number, number, number, number][]; night?: boolean; hi?: Record<string, [string, number]>; dim?: number; tint?: number; svg?: React.ReactNode; children?: React.ReactNode}> =
  ({T, cam, night, hi = {}, dim = 0.62, tint = 0.32, svg, children}) => {
    let i = 0; while (i < cam.length - 2 && T >= cam[i + 1][0]) i++;
    const a = cam[i], b = cam[Math.min(i + 1, cam.length - 1)], k = a === b ? 0 : pr(T, a[0], b[0] - a[0], ioE);
    const w = Math.exp(mix(Math.log(a[3]), Math.log(b[3]), k)) * K;
    // kattalashtirishda markaz nishonga bir tekis yaqinlashsin
    const wa = a[3] * K, wb = b[3] * K, kk = Math.abs(wa - wb) < 1e-6 ? k : (wa - w) / (wa - wb);
    const c: Cam = {x: mix(a[1], b[1], kk) * K, y: -mix(a[2], b[2], kk), w};
    const h = (w * 9) / 16, mw = b[3] < 24 ? 3 : a[3] > 90 && b[3] > 60 ? 2 : 3;
    return (
      <Ctx.Provider value={c}>
        <AbsoluteFill style={{background: '#060912', overflow: 'hidden'}}>
          <svg width={1920} height={1080} viewBox={`${c.x - w / 2} ${c.y - h / 2} ${w} ${h}`} preserveAspectRatio="none">
            <g style={{filter: `brightness(${night ? dim + 0.45 : dim}) saturate(.72) contrast(1.12)`}}>
              {BASES[night ? 'night' : 'day'].slice(0, mw).map(([n, l, bt, r, t]) => <image key={n} href={staticFile(`img/${n}.jpg`)} x={l * K} y={-t} width={(r - l) * K} height={t - bt} preserveAspectRatio="none" />)}
            </g>
            <rect x={c.x - w} y={c.y - h} width={2 * w} height={2 * h} fill="#5a0c26" opacity={tint} style={{mixBlendMode: 'color'}} />
            <path d={G.borders} fill="none" stroke="#EADBB9" strokeWidth={1.3} opacity={0.42} vectorEffect="non-scaling-stroke" />
            {Object.entries(hi).map(([n, [col, o]]) => o > 0 && G[n] ? <path key={n} d={G[n]} fill={col} fillOpacity={0.5 * o} stroke={col} strokeOpacity={o} strokeWidth={3.5} strokeLinejoin="round" vectorEffect="non-scaling-stroke" /> : null)}
          </svg>
          <AbsoluteFill style={{background: 'radial-gradient(1250px 800px at 50% 48%, rgba(0,0,0,0) 45%, rgba(4,2,8,.78) 100%)'}} />
          {svg ? <svg width={1920} height={1080} style={{position: 'absolute', overflow: 'visible'}}>{svg}</svg> : null}
          {children}
        </AbsoluteFill>
      </Ctx.Provider>
    );
  };
export const useXY = () => { const c = useContext(Ctx); return (lon: number, lat: number): [number, number] => [((lon * K - c.x) / c.w + 0.5) * 1920, ((-lat - c.y) / c.w) * 1920 + 540]; };
export const Arc: React.FC<{a: [number, number]; b: [number, number]; k: number; c?: string; w?: number; bend?: number; dash?: boolean; o?: number; head?: boolean}> = ({a, b, k, c = C.gold, w = 4, bend = 0.22, dash, o = 1, head = true}) => {
  const xy = useXY(); const [x0, y0] = xy(...a), [x1, y1] = xy(...b); const mx = (x0 + x1) / 2 + (y1 - y0) * bend * (x1 < x0 ? -1 : 1) * -1, my = (y0 + y1) / 2 - Math.abs(x1 - x0) * bend - 10;
  if (k <= 0) return null; const q = (t: number, p0: number, p1: number, p2: number) => (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2;
  const N = 40, m = Math.max(1, Math.ceil(N * k)); let d = `M${x0},${y0}`; for (let i = 1; i <= m; i++) { const t = Math.min(k, i / N); d += `L${q(t, x0, mx, x1)},${q(t, y0, my, y1)}`; }
  return <g opacity={o}><path d={d} fill="none" stroke={c} strokeWidth={w * 3.2} opacity={0.16} strokeLinecap="round" /><path d={d} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeDasharray={dash ? '4 14' : undefined} />{head ? <circle cx={q(k, x0, mx, x1)} cy={q(k, y0, my, y1)} r={w * 1.9} fill="#fff" /> : null}</g>;
};
export const arcAt = (xy: (a: number, b: number) => [number, number], a: [number, number], b: [number, number], t: number, bend = 0.22): [number, number, number] => {
  const f = (u: number): [number, number] => { const [x0, y0] = xy(...a), [x1, y1] = xy(...b); const mx = (x0 + x1) / 2 + (y1 - y0) * bend * (x1 < x0 ? -1 : 1) * -1, my = (y0 + y1) / 2 - Math.abs(x1 - x0) * bend - 10; const q = (p0: number, p1: number, p2: number) => (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u * u * p2; return [q(x0, mx, x1), q(y0, my, y1)]; };
  const [x, y] = f(t), [x2, y2] = f(Math.min(1, t + 0.01)), [x3, y3] = f(Math.max(0, t - 0.01)); return [x, y, (Math.atan2(y2 - y3, x2 - x3) * 180) / Math.PI];
};
export const Dot: React.FC<{at: [number, number]; T: number; a: number; c?: string; r?: number}> = ({at, T, a, c = C.gold, r = 11}) => {
  const [x, y] = useXY()(...at); if (T < a) return null; const k = pr(T, a, 0.4), z = ((T - a) * 0.8) % 1;
  return <g transform={`translate(${x},${y})`}><circle r={r + z * 46} fill="none" stroke={c} strokeWidth={3} opacity={(1 - z) * 0.8} /><circle r={r * k} fill={c} stroke="#fff" strokeWidth={3} /></g>;
};
export const Tag: React.FC<{at: [number, number]; T: number; a: number; dx?: number; dy?: number; size?: number; c?: string; bg?: string; sub?: string; children: React.ReactNode}> = ({at, T, a, dx = 0, dy = -34, size = 40, c = C.white, bg, sub, children}) => {
  const [x, y] = useXY()(...at); const k = pr(T, a, 0.4);
  return <div style={{position: 'absolute', left: x + dx, top: y + dy, transform: `translate(-50%,-50%) translateY(${(1 - k) * 18}px)`, opacity: k, fontFamily: HEAD, fontWeight: 700, fontSize: size, color: c, background: bg, padding: bg ? '4px 18px 6px' : 0, whiteSpace: 'nowrap', textAlign: 'center', letterSpacing: 1.5, textShadow: bg ? 'none' : '0 2px 14px #000, 0 0 4px #000', lineHeight: 1.05}}>{children}{sub ? <div style={{fontFamily: BODY, fontWeight: 400, fontSize: size * 0.5, letterSpacing: 0, opacity: 0.85}}>{sub}</div> : null}</div>;
};
/** xarita ustidagi nuqtaga bog'langan svg guruhi */
export const At: React.FC<{at: [number, number]; children: React.ReactNode}> = ({at, children}) => { const [x, y] = useXY()(...at); return <g transform={`translate(${x},${y})`}>{children}</g>; };
/** gradusdagi yo'l (chiziq/hudud) */
export const GeoPath: React.FC<{pts: [number, number][]; close?: boolean; fill?: string; fo?: number; stroke?: string; sw?: number; dash?: string; o?: number}> = ({pts, close, fill = 'none', fo = 1, stroke = C.gold, sw = 3, dash, o = 1}) => { const xy = useXY(); return <path d={'M' + pts.map((p) => xy(...p).join(',')).join('L') + (close ? 'Z' : '')} fill={fill} fillOpacity={fo} stroke={stroke} strokeWidth={sw} strokeDasharray={dash} strokeLinejoin="round" opacity={o} />; };
export const P = {doha: [51.53, 25.29], london: [-0.12, 51.5], paris: [2.35, 48.86], wash: [-77.04, 38.9], tehran: [51.4, 35.7], tokyo: [139.7, 35.7], toba: [136.85, 34.45], geneva: [6.14, 46.2], riyadh: [46.7, 24.7], abudhabi: [54.4, 24.0], manama: [50.55, 26.1], cairo: [31.2, 30.0], jeru: [35.2, 31.8], ras: [51.55, 25.9], field: [52.1, 26.75], hormuz: [56.5, 26.55], beijing: [116.4, 39.9], delhi: [77.2, 28.6], kuwait: [47.98, 29.37]} as Record<string, [number, number]>;
