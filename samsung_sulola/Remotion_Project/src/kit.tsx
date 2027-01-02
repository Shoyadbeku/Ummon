import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Easing, Img, staticFile, useCurrentFrame} from 'remotion';
import geo from './geo.json';
export {geo};

export const C = {ink: '#070b16', navy: '#0d1830', blue: '#2f6bff', sky: '#7db0ff', ember: '#ff7a2f', paper: '#efe6d2', red: '#e5383b', gold: '#e9b44c', white: '#f6f8ff', dim: '#8b96ad', green: '#35c48d', dark: '#1a1410'};
export const HEAD = "'Barlow Condensed','KR','HJ'", BODY = "'Inter','KR','HJ'";
const ff = (n: string, w: number, f: string) => `@font-face{font-family:'${n}';font-weight:${w};src:url(${staticFile('fonts/' + f + '.woff2')})}`;
const fonts = [500, 700, 800].map((w) => ff('Barlow Condensed', w, `barlow-condensed-latin-${w}-normal`)).join('') + [400, 600].map((w) => ff('Inter', w, `inter-latin-${w}-normal`)).join('') + ff('KR', 700, 'kr') + ff('HJ', 700, 'hanja') + '*{box-sizing:border-box}';
export const Fonts = () => <style>{fonts}</style>;

/** Kadrning filmdagi mutlaq boshlanish vaqti — sahnalar so'z vaqtiga bog'lanadi. */
export const ShotCtx = createContext(0);
export const useT = () => useContext(ShotCtx) + useCurrentFrame() / 30;
export const useL = () => useCurrentFrame() / 30;
export const outE = Easing.bezier(0.16, 1, 0.3, 1), ioE = Easing.bezier(0.65, 0, 0.35, 1), inE = Easing.bezier(0.5, 0, 0.9, 0.5), lin = (n: number) => n;
export const pr = (T: number, a: number, d = 0.5, e: (n: number) => number = outE) => e(Math.min(1, Math.max(0, (T - a) / d)));
export const mix = (a: number, b: number, k: number) => a + (b - a) * k;
export const pop = (T: number, a: number, d = 0.5) => { const x = Math.min(1, Math.max(0, (T - a) / d)); return x === 0 ? 0 : 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2; };
export const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
export const dec = (n: number, d = 1) => n.toFixed(d).replace('.', ',');
export const rnd = (i: number) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

type Al = 'left' | 'center' | 'right';
export const H: React.FC<{T: number; a: number; size: number; x?: number; y: number; w?: number; color?: string; align?: Al; weight?: number; out?: number; ls?: number; children: React.ReactNode}> =
  ({T, a, size, x = 0, y, w = 1920, color = C.white, align = 'center', weight = 800, out, ls = 0, children}) => {
    if (T < a) return null;
    const k = pr(T, a, 0.45), o = out ? 1 - pr(T, out, 0.25) : 1;
    return <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: align, overflow: 'hidden', padding: '0.06em 0 0.12em', opacity: o}}><div style={{fontFamily: HEAD, fontWeight: weight, fontSize: size, lineHeight: 1, color, letterSpacing: ls, transform: `translateY(${(1 - k) * 110}%)`, whiteSpace: 'nowrap'}}>{children}</div></div>;
  };
export const Small: React.FC<{T: number; a: number; x?: number; y: number; w?: number; size?: number; color?: string; align?: Al; out?: number; children: React.ReactNode}> =
  ({T, a, x = 0, y, w = 1920, size = 30, color = C.sky, align = 'center', out, children}) => <div style={{position: 'absolute', left: x, top: y, width: w, textAlign: align, fontFamily: BODY, fontWeight: 600, fontSize: size, color, opacity: pr(T, a, 0.4) * (out ? 1 - pr(T, out, 0.25) : 1), lineHeight: 1.35}}>{children}</div>;
/** Grafikdagi ma'lumot manbasi (pastki chap) */
export const Src: React.FC<{children: React.ReactNode; light?: boolean}> = ({children, light}) => <div style={{position: 'absolute', left: 44, bottom: 40, fontFamily: BODY, fontWeight: 400, fontSize: 20, lineHeight: 1.3, color: light ? '#3a2c1c' : '#c3cde2', background: light ? 'rgba(255,255,255,.5)' : 'rgba(7,11,22,.6)', borderLeft: `4px solid ${light ? '#8a6a3a' : C.blue}`, padding: '6px 12px 7px', maxWidth: 440}}>{children}</div>;
export const Tx: React.FC<{x: number; y: number; s: number; c?: string; w?: number; a?: 'start' | 'middle' | 'end'; o?: number; f?: string; ls?: number; children: React.ReactNode}> = ({x, y, s, c = C.white, w = 700, a = 'middle', o = 1, f = HEAD, ls = 0, children}) => <text x={x} y={y} fontSize={s} fill={c} fontWeight={w} textAnchor={a} opacity={o} fontFamily={f} letterSpacing={ls}>{children}</text>;

export const starPath = (r: number, q = 0.42) => Array.from({length: 10}, (_, i) => { const a = -Math.PI / 2 + (i * Math.PI) / 5, R = i % 2 ? r * q : r; return `${i ? 'L' : 'M'}${(Math.cos(a) * R).toFixed(1)},${(Math.sin(a) * R).toFixed(1)}`; }).join('') + 'Z';
/** Uch yulduz — filmning asosiy motivi (Samsung = «uch yulduz» = uch avlod) */
export const Star: React.FC<{x: number; y: number; r: number; o?: number; c?: string; rot?: number; glow?: number}> = ({x, y, r, o = 1, c = '#dfe9ff', rot = 0, glow = 1}) => (
  <g transform={`translate(${x},${y}) rotate(${rot})`} opacity={o}><circle r={r * 2.6} fill="url(#starG)" opacity={0.55 * glow} /><path d={starPath(r)} fill={c} /><path d={starPath(r * 0.55)} fill="#fff" opacity={0.6} /></g>
);
export const Defs = () => (
  <defs>
    <radialGradient id="starG"><stop offset="0" stopColor="#6c9bff" stopOpacity=".9" /><stop offset="1" stopColor="#2f6bff" stopOpacity="0" /></radialGradient>
    <radialGradient id="emberG"><stop offset="0" stopColor="#ffb36b" stopOpacity=".9" /><stop offset="1" stopColor="#ff5a1f" stopOpacity="0" /></radialGradient>
    <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe3a0" /><stop offset="1" stopColor="#b97a1c" /></linearGradient>
    <linearGradient id="blueG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#5f92ff" /><stop offset="1" stopColor="#1740ae" /></linearGradient>
    <linearGradient id="steel" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#25345a" /><stop offset=".5" stopColor="#5b73ab" /><stop offset="1" stopColor="#1b2747" /></linearGradient>
    <linearGradient id="glass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#3a63c8" /><stop offset=".5" stopColor="#14254f" /><stop offset="1" stopColor="#0a1430" /></linearGradient>
    <linearGradient id="red" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ff6a5f" /><stop offset="1" stopColor="#a5161c" /></linearGradient>
    <filter id="sh" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="14" stdDeviation="14" floodColor="#000" floodOpacity=".5" /></filter>
  </defs>
);
export const Svg: React.FC<{children: React.ReactNode; s?: React.CSSProperties}> = ({children, s}) => <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{position: 'absolute', left: 0, top: 0, overflow: 'visible', ...s}}><Defs />{children}</svg>;
export const BG: React.FC<{v?: 'ink' | 'paper' | 'ember' | 'red' | 'money'; stars?: boolean; children?: React.ReactNode}> = ({v = 'ink', stars = true, children}) => {
  const f = useCurrentFrame();
  const g = {ink: 'radial-gradient(1400px 950px at 50% 42%, #18305f 0%, #0b1630 52%, #04070f 100%)', paper: 'radial-gradient(1500px 1000px at 50% 40%, #f6eedc 0%, #e4d6b8 62%, #b29a6e 100%)', ember: 'radial-gradient(1300px 900px at 50% 78%, #7a2a0c 0%, #2b1210 48%, #090507 100%)', red: 'radial-gradient(1400px 950px at 50% 45%, #5a1420 0%, #260a14 55%, #09040a 100%)', money: 'radial-gradient(1400px 950px at 50% 42%, #10484a 0%, #0a2230 52%, #04080f 100%)'}[v];
  return (
    <AbsoluteFill style={{background: g, overflow: 'hidden'}}>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {v === 'paper' ? Array.from({length: 26}, (_, i) => <line key={i} x1={0} x2={1920} y1={i * 44 + 12} y2={i * 44 + 12} stroke="#8a6a3a" strokeOpacity={0.1} strokeWidth={1.5} />)
          : stars ? Array.from({length: 60}, (_, i) => { const y = v === 'ember' ? 1100 - ((rnd(i) * 1100 + f * (1.5 + rnd(i + 9) * 3)) % 1120) : rnd(i) * 1080; return <circle key={i} cx={(rnd(i + 50) * 1920 + f * (0.15 + rnd(i) * 0.3) * (v === 'ember' ? 1.5 : 1)) % 1920} cy={y} r={0.8 + rnd(i + 20) * (v === 'ember' ? 3 : 1.6)} fill={v === 'ember' ? '#ff9a4d' : '#a9c4ff'} opacity={0.15 + 0.4 * Math.abs(Math.sin(f / 22 + i))} />; }) : null}
      </svg>
      {children}
    </AbsoluteFill>
  );
};
/** Sekin kamera harakati: butun sahna ichida doimiy siljish */
export const Cam: React.FC<{from?: number; to?: number; d?: number; x?: number; y?: number; children: React.ReactNode}> = ({from = 1, to = 1.05, d = 5, x = 0, y = 0, children}) => { const k = Math.min(1.4, useL() / d); return <AbsoluteFill style={{transform: `scale(${mix(from, to, k)}) translate(${x * k}px,${y * k}px)`}}>{children}</AbsoluteFill>; };

export const PERSON = 'M0,-46a13,13 0 1,1 0.01,0Z M-20,-14q0,-16 20,-16q20,0 20,16l-4,34h-6l-3,38h-14l-3,-38h-6Z';
export const Person: React.FC<{x: number; y: number; s: number; c?: string; o?: number}> = ({x, y, s, c = '#c9d6f2', o = 1}) => <path transform={`translate(${x},${y}) scale(${s})`} d={PERSON} fill={c} opacity={o} />;
/** 1990-yillar tugmali telefoni / smartfon */
export const OldPhone: React.FC<{x: number; y: number; s: number; r?: number; on?: number; c?: string}> = ({x, y, s, r = 0, on = 1, c = '#39435a'}) => (
  <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`}><rect x={17} y={-96} width={9} height={42} rx={4} fill="#242b3b" /><rect x={-32} y={-62} width={64} height={130} rx={12} fill={c} stroke="#6c7895" strokeWidth={2} /><rect x={-23} y={-46} width={46} height={32} rx={3} fill={on > 0.5 ? '#a7d98f' : '#141a14'} />{Array.from({length: 12}, (_, i) => <rect key={i} x={-23 + (i % 3) * 17} y={-4 + Math.floor(i / 3) * 16} width={12} height={9} rx={3} fill="#aab5cc" />)}</g>
);
/** Umumiy baland bino (aniq bino emas — ramz) */
export const Tower: React.FC<{x: number; y: number; w: number; h: number; lit?: number; label?: string; star?: boolean}> = ({x, y, w, h, lit = 0.55, label, star = true}) => {
  const f = useCurrentFrame(), nx = Math.max(3, Math.round(w / 34)), ny = Math.round(h / 40), cw = (w - 16) / nx;
  return <g transform={`translate(${x - w / 2},${y - h})`}><rect width={w} height={h} fill="url(#glass)" stroke="#5c83e6" strokeWidth={2} />{Array.from({length: nx * ny}, (_, i) => { const on = rnd(i + Math.floor((f + i * 7) / 70)) < lit; return <rect key={i} x={8 + (i % nx) * cw + 4} y={14 + Math.floor(i / nx) * 40} width={cw - 8} height={24} fill={on ? '#ffe2a0' : '#1d3266'} opacity={on ? 0.9 : 0.8} />; })}{star ? [-1, 0, 1].map((v) => <g key={v}><Star x={w / 2 + v * Math.min(44, w / 4)} y={-34 - (v ? 0 : 14)} r={15} /></g>) : null}{label ? <g><rect x={w / 2 - label.length * 13 - 14} y={h * 0.34} width={label.length * 26 + 28} height={62} fill="#0a1430" stroke="#7db0ff" strokeWidth={2} /><Tx x={w / 2} y={h * 0.34 + 46} s={46} w={800} ls={2}>{label}</Tx></g> : null}</g>;
};
export const Chip: React.FC<{x: number; y: number; s: number; c?: string; label?: string; glow?: number; o?: number}> = ({x, y, s, c = '#101b38', label, glow = 0, o = 1}) => (
  <g transform={`translate(${x},${y}) scale(${s})`} opacity={o}>{glow ? <circle r={120} fill="url(#starG)" opacity={glow} /> : null}{Array.from({length: 8}, (_, i) => <g key={i}><rect x={-50 + i * 13.2} y={-70} width={6} height={140} fill="#c9a24e" /><rect y={-50 + i * 13.2} x={-70} height={6} width={140} fill="#c9a24e" /></g>)}<rect x={-58} y={-58} width={116} height={116} rx={6} fill={c} stroke="#5c83e6" strokeWidth={2.5} /><circle cx={-44} cy={-44} r={4} fill="#5c83e6" />{label ? <Tx x={0} y={12} s={34} w={800}>{label}</Tx> : <path d={starPath(20)} fill="#7db0ff" />}</g>
);
/** Davlat binosi ramzi */
export const Gov: React.FC<{x: number; y: number; s: number; c?: string}> = ({x, y, s, c = '#dfe6f5'}) => <g transform={`translate(${x},${y}) scale(${s})`} fill={c}><path d="M-110,-70L0,-130L110,-70Z" /><rect x={-104} y={-64} width={208} height={14} />{[-84, -42, 0, 42, 84].map((v) => <rect key={v} x={v - 10} y={-46} width={20} height={84} />)}<rect x={-112} y={42} width={224} height={14} /><rect x={-122} y={60} width={244} height={14} /></g>;
export const Factory: React.FC<{x: number; y: number; s: number; c?: string; smoke?: number}> = ({x, y, s, c = '#8fa6d6', smoke = 1}) => { const f = useCurrentFrame(); return <g transform={`translate(${x},${y}) scale(${s})`}>{smoke ? [0, 1, 2].map((i) => { const k = ((f / 45 + i / 3) % 1); return <circle key={i} cx={-62 + k * 34} cy={-130 - k * 70} r={10 + k * 22} fill="#b9c6e2" opacity={0.4 * (1 - k) * smoke} />; }) : null}<path d={`M-110,50V-30L-60,-64V-30L-10,-64V-30L40,-64V-30H110V50Z M-76,-60V-124H-50V-76Z`} fill={c} />{[-84, -40, 4, 48].map((v) => <rect key={v} x={v} y={-8} width={26} height={22} fill="#ffe2a0" />)}</g>; };
export const Coin: React.FC<{x: number; y: number; r: number; o?: number; t?: string}> = ({x, y, r, o = 1, t = '₩'}) => <g transform={`translate(${x},${y})`} opacity={o}><circle r={r} fill="url(#gold)" stroke="#7a4f10" strokeWidth={r * 0.07} /><circle r={r * 0.78} fill="none" stroke="#7a4f10" strokeWidth={r * 0.05} opacity={0.6} /><Tx x={0} y={r * 0.38} s={r * 1.1} c="#6b430b" w={800} f="Inter,'WenQuanYi Zen Hei',sans-serif">{t}</Tx></g>;
export const Crown: React.FC<{x: number; y: number; s: number; r?: number}> = ({x, y, s, r = 0}) => <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`}><circle cy={-22} r={90} fill="url(#emberG)" opacity={0.28} /><path d="M-50,0L-60,-54L-28,-26L0,-70L28,-26L60,-54L50,0Z" fill="url(#gold)" stroke="#7a4f10" strokeWidth={2.5} /><rect x={-50} y={2} width={100} height={12} rx={3} fill="url(#gold)" stroke="#7a4f10" strokeWidth={2} />{[-60, 0, 60].map((v) => <circle key={v} cx={v} cy={v ? -58 : -75} r={7} fill="#7db0ff" />)}</g>;
/** Muhr: kattadan kichikka urilib tushadi */
export const Stamp: React.FC<{T: number; a: number; x: number; y: number; r?: number; size?: number; c?: string; children: React.ReactNode}> = ({T, a, x, y, r = -9, size = 96, c = C.red, children}) => { if (T < a) return null; const k = pr(T, a, 0.18, inE); return <div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${r}deg) scale(${mix(2.6, 1, k)})`, opacity: Math.min(1, k * 1.5), border: `7px solid ${c}`, outline: `2px solid ${c}`, outlineOffset: 6, borderRadius: 10, color: c, fontFamily: HEAD, fontWeight: 800, fontSize: size, lineHeight: 1, padding: '10px 28px 14px', letterSpacing: 4, whiteSpace: 'nowrap'}}>{children}</div>; };
export const Paper: React.FC<{x: number; y: number; w: number; h: number; r?: number; o?: number; children?: React.ReactNode}> = ({x, y, w, h, r = 0, o = 1, children}) => <div style={{position: 'absolute', left: x, top: y, width: w, height: h, transform: `rotate(${r}deg)`, background: 'linear-gradient(160deg,#fbf6e9,#e9dfc8)', boxShadow: '0 30px 70px rgba(0,0,0,.5)', opacity: o, overflow: 'hidden'}}>{children}</div>;
export const Lines: React.FC<{x: number; y: number; w: number; n: number; gap?: number}> = ({x, y, w, n, gap = 34}) => <>{Array.from({length: n}, (_, i) => <div key={i} style={{position: 'absolute', left: x, top: y + i * gap, width: w * (0.7 + rnd(i + w) * 0.3), height: 9, background: '#2a2a33', opacity: 0.22}} />)}</>;
/** Arxiv kadridan olingan portret (aynan shu shaxs) */
export const Face: React.FC<{src?: string; x: number; y: number; w: number; h: number; name?: string; sub?: string; o?: number; gray?: number; glow?: number; pos?: string}> = ({src, x, y, w, h, name, sub, o = 1, gray = 0, glow = 0, pos = '50% 20%'}) => (
  <div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, opacity: o}}>
    <div style={{width: w, height: h, border: `4px solid ${glow ? C.gold : '#9fb4e0'}`, boxShadow: glow ? `0 0 ${60 * glow}px ${20 * glow}px rgba(233,180,76,.45)` : '0 16px 40px rgba(0,0,0,.55)', overflow: 'hidden', background: 'linear-gradient(180deg,#22345f,#101a33)'}}>
      {src ? <Img src={staticFile(`img/${src}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, filter: `grayscale(${gray}) contrast(1.05) brightness(${1 - gray * 0.35})`}} /> : <svg viewBox="-60 -70 120 130" style={{width: '100%', height: '100%'}}><circle cy={-22} r={22} fill="#6c80ad" /><path d="M-46,62q0,-56 46,-56q46,0 46,56Z" fill="#6c80ad" /></svg>}
    </div>
    {name ? <div style={{textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: w * 0.17, color: C.white, lineHeight: 1, marginTop: 14, whiteSpace: 'nowrap', marginLeft: -60, marginRight: -60}}>{name}</div> : null}
    {sub ? <div style={{textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: w * 0.092, color: C.sky, marginTop: 8, whiteSpace: 'nowrap', marginLeft: -80, marginRight: -80}}>{sub}</div> : null}
  </div>
);
export const Vig: React.FC<{k?: number}> = ({k = 0.7}) => <AbsoluteFill style={{background: `radial-gradient(1250px 800px at 50% 48%, rgba(0,0,0,0) 40%, rgba(2,4,9,${k}) 100%)`}} />;
export const Flame: React.FC<{x: number; y: number; s: number; seed?: number}> = ({x, y, s, seed = 0}) => { const f = useCurrentFrame(), w = Math.sin(f / 4 + seed) * 6, q = 1 + Math.sin(f / 3.1 + seed * 2) * 0.08; return <g transform={`translate(${x},${y}) scale(${s},${s * q})`}><path d={`M0,0C-34,0 -40,-34 -20,-62C-14,-46 -8,-44 ${-4 + w},-100C${22 + w},-66 42,-40 34,-20C28,-4 16,0 0,0Z`} fill="#ff6a1f" opacity={0.9} /><path d={`M0,-3C-16,-4 -20,-22 -8,-38C-4,-30 0,-30 ${2 + w * 0.6},-56C14,-38 20,-24 16,-12C12,-4 6,-3 0,-3Z`} fill="#ffd27a" /></g>; };
