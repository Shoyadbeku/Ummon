import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';

export const C = {maroon: '#8A1538', deep: '#2A0712', ink: '#0B0A10', sand: '#EADBB9', gas: '#58C7F3', gold: '#E9B44C', red: '#FF3D3D', white: '#FFF8EC', dim: '#9C8F86'};
export const HEAD = 'Barlow Condensed', BODY = 'Inter';

const fonts = `
@font-face{font-family:'Barlow Condensed';font-weight:500;src:url(${staticFile('fonts/barlow-condensed-latin-500-normal.woff2')})}
@font-face{font-family:'Barlow Condensed';font-weight:700;src:url(${staticFile('fonts/barlow-condensed-latin-700-normal.woff2')})}
@font-face{font-family:'Barlow Condensed';font-weight:800;src:url(${staticFile('fonts/barlow-condensed-latin-800-normal.woff2')})}
@font-face{font-family:'Inter';font-weight:400;src:url(${staticFile('fonts/inter-latin-400-normal.woff2')})}
@font-face{font-family:'Inter';font-weight:600;src:url(${staticFile('fonts/inter-latin-600-normal.woff2')})}
*{box-sizing:border-box}`;
export const Fonts = () => <style>{fonts}</style>;

/** Kadrning filmdagi mutlaq boshlanish vaqti (sekund) — sahnalar so'z vaqtiga bog'lanadi. */
export const ShotCtx = createContext(0);
export const useT = () => useContext(ShotCtx) + useCurrentFrame() / 30;

export const outE = Easing.bezier(0.16, 1, 0.3, 1), ioE = Easing.bezier(0.65, 0, 0.35, 1);
/** T vaqtida a dan boshlab d sekundlik 0..1 */
export const pr = (T: number, a: number, d = 0.5, e: (n: number) => number = outE) => e(Math.min(1, Math.max(0, (T - a) / d)));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const pop = (T: number, a: number, d = 0.5) => { const x = Math.min(1, Math.max(0, (T - a) / d)); return x === 0 ? 0 : 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2; };
export const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
export const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

export const Abs: React.FC<{x?: number; y?: number; w?: number | string; h?: number; s?: React.CSSProperties; children?: React.ReactNode}> = ({x = 0, y = 0, w, h, s, children}) => (
  <div style={{position: 'absolute', left: x, top: y, width: w, height: h, ...s}}>{children}</div>
);

/** Asosiy matn: quyidan niqob ostidan chiqadi */
export const H: React.FC<{T: number; a: number; size: number; x?: number; y: number; w?: number; color?: string; align?: 'left' | 'center' | 'right'; weight?: number; out?: number; ls?: number; children: React.ReactNode}> =
  ({T, a, size, x = 0, y, w = 1920, color = C.white, align = 'center', weight = 800, out, ls = 0, children}) => {
    const k = pr(T, a, 0.45), o = out ? 1 - pr(T, out, 0.25) : 1;
    if (T < a) return null;
    return (
      <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: align, overflow: 'hidden', padding: '0.06em 0 0.1em', opacity: o}}>
        <div style={{fontFamily: HEAD, fontWeight: weight, fontSize: size, lineHeight: 1, color, letterSpacing: ls, transform: `translateY(${(1 - k) * 105}%)`, whiteSpace: 'nowrap'}}>{children}</div>
      </div>
    );
  };
export const Small: React.FC<{T: number; a: number; x?: number; y: number; w?: number; size?: number; color?: string; align?: 'left' | 'center' | 'right'; children: React.ReactNode}> =
  ({T, a, x = 0, y, w = 1920, size = 28, color = C.sand, align = 'center', children}) => (
    <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: align, fontFamily: BODY, fontWeight: 600, fontSize: size, color, opacity: pr(T, a, 0.4), lineHeight: 1.35}}>{children}</div>
  );
/** Ma'lumot manbasi — yuqori o'ng burchakda, subtitrga tegmaydi */
export const Src: React.FC<{children: React.ReactNode}> = ({children}) => (
  <div style={{position: 'absolute', left: 48, bottom: 44, fontFamily: BODY, fontWeight: 400, fontSize: 21, color: '#f3e9da', background: 'rgba(12,6,10,.55)', padding: '5px 12px 6px', maxWidth: 470}}>{children}</div>
);

/** Qatar bayrog'idagi 9 uchli arra chizig'i — filmning asosiy motivi */
export const serrPath = (x: number, w = 90, n = 9, H = 1080) => {
  const s = H / n; let d = `M-200,0L${x},0`;
  for (let i = 0; i < n; i++) d += `L${x + w},${(i + 0.5) * s}L${x},${(i + 1) * s}`;
  return d + `L-200,${H}Z`;
};
export const BG: React.FC<{v?: 'ink' | 'maroon' | 'sand' | 'sea'; children?: React.ReactNode}> = ({v = 'ink', children}) => {
  const f = useCurrentFrame();
  const g = {ink: `radial-gradient(1300px 900px at 50% 42%, #2b1420 0%, #120b13 55%, #070609 100%)`, maroon: `radial-gradient(1400px 1000px at 45% 40%, #a51c46 0%, #7a1231 50%, #3a0818 100%)`,
    sand: `radial-gradient(1400px 1000px at 50% 40%, #f0e3c6 0%, #dcc79c 60%, #a98d5f 100%)`, sea: `linear-gradient(180deg,#0f4a63 0%,#082a40 45%,#030b16 100%)`}[v];
  return (
    <AbsoluteFill style={{background: g, overflow: 'hidden'}}>
      <svg width={1920} height={1080} style={{position: 'absolute', opacity: v === 'sand' ? 0.16 : 0.1}}>
        {Array.from({length: 7}, (_, i) => <path key={i} d={serrPath(-120 + i * 330 + (f * 0.35) % 330, 60).replace(/^M-200,0L/, 'M').replace(/L-200,1080Z$/, '')} fill="none" stroke={v === 'sand' ? '#8A1538' : '#EADBB9'} strokeWidth={2} />)}
      </svg>
      {children}
    </AbsoluteFill>
  );
};
export const Pic: React.FC<{src: string; s?: React.CSSProperties}> = ({src, s}) => <Img src={staticFile(src)} style={{position: 'absolute', ...s}} />;
/** To'liq kadr rasm, Ken Burns */
export const Bleed: React.FC<{src: string; from?: number; to?: number; fx?: number; fy?: number; dur?: number; filter?: string; children?: React.ReactNode}> = ({src, from = 1.05, to = 1.2, fx = 0.5, fy = 0.5, dur = 150, filter, children}) => {
  const f = useCurrentFrame(); const z = interpolate(f, [0, dur], [from, to], {extrapolateRight: 'extend'});
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`, transformOrigin: `${fx * 100}% ${fy * 100}%`, filter}} />
      {children}
    </AbsoluteFill>
  );
};
export const Vig: React.FC<{k?: number}> = ({k = 0.75}) => <AbsoluteFill style={{background: `radial-gradient(1250px 800px at 50% 48%, rgba(0,0,0,0) 40%, rgba(5,2,6,${k}) 100%)`}} />;

export const PERSON = 'M0,-46a13,13 0 1,1 0.01,0Z M-20,-14q0,-16 20,-16q20,0 20,16l-4,34h-6l-3,38h-14l-3,-38h-6Z';
export const Flame: React.FC<{x: number; y: number; s: number; seed?: number; c1?: string; c2?: string}> = ({x, y, s, seed = 0, c1 = '#2f9be0', c2 = '#d9f4ff'}) => {
  const f = useCurrentFrame(); const w = Math.sin(f / 4 + seed) * 5, q = 1 + Math.sin(f / 3.1 + seed * 2) * 0.06;
  return (
    <g transform={`translate(${x},${y}) scale(${s},${s * q})`}>
      <path d={`M0,0C-34,0 -40,-34 -20,-62C-14,-46 -8,-44 ${-4 + w},-100C${22 + w},-66 42,-40 34,-20C28,-4 16,0 0,0Z`} fill={c1} />
      <path d={`M0,-3C-16,-4 -20,-22 -8,-38C-4,-30 0,-30 ${2 + w * 0.6},-56C14,-38 20,-24 16,-12C12,-4 6,-3 0,-3Z`} fill={c2} />
    </g>
  );
};
export const Lock: React.FC<{x: number; y: number; s: number; c?: string}> = ({x, y, s, c = C.gold}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}><path d="M-22,-10v-22a22,22 0 0,1 44,0v22" fill="none" stroke={c} strokeWidth={9} /><rect x={-34} y={-12} width={68} height={52} rx={7} fill={c} /><circle cy={10} r={7} fill="#1a0d10" /><rect x={-3} y={10} width={6} height={16} fill="#1a0d10" /></g>
);
/** LNG tankeri (yon ko'rinish) */
export const Ship: React.FC<{x: number; y: number; s: number; c?: string}> = ({x, y, s, c = '#a8233f'}) => (
  <g transform={`translate(${x},${y}) scale(${s})`}><path d="M-130,0H128L104,34H-112Z" fill={c} /><rect x={-126} y={-6} width={250} height={7} fill="#2c6b4b" />{[-52, 0, 52].map((v) => <path key={v} d={`M${v - 24},-6a24,24 0 0,1 48,0Z`} fill="#f4efe2" />)}<rect x={-118} y={-48} width={34} height={43} fill="#f4efe2" /><rect x={-114} y={-40} width={26} height={7} fill="#25313c" /><rect x={-108} y={-64} width={10} height={16} fill="#e07b2d" /></g>
);
export const Pearl: React.FC<{x: number; y: number; r: number; o?: number}> = ({x, y, r, o = 1}) => (
  <g transform={`translate(${x},${y})`} opacity={o}><circle r={r * 1.7} fill="#fff" opacity={0.07} /><circle r={r} fill="url(#pearl)" /><ellipse cx={-r * 0.33} cy={-r * 0.38} rx={r * 0.26} ry={r * 0.17} fill="#fff" opacity={0.9} transform="rotate(-30)" /></g>
);
export const Defs = () => (
  <defs>
    <radialGradient id="pearl" cx="0.35" cy="0.3" r="0.8"><stop offset="0" stopColor="#fff" /><stop offset="0.45" stopColor="#f0e6df" /><stop offset="0.8" stopColor="#b9a9b6" /><stop offset="1" stopColor="#6f6478" /></radialGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe3a0" /><stop offset="1" stopColor="#b97a1c" /></linearGradient>
    <linearGradient id="seaG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1c7f9f" /><stop offset="1" stopColor="#04101f" /></linearGradient>
  </defs>
);
export const Svg: React.FC<{children: React.ReactNode; s?: React.CSSProperties}> = ({children, s}) => <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', ...s}}><Defs />{children}</svg>;
