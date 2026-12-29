/** Luiza Rasulova Short: har bir gap uchun alohida sahna. Motiv: kinolenta va oltin yulduz (14 yosh → «o‘z o‘rnini topadimi?»). */
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import world from './data/world.json';
import {Clip, GOLD, INK, Matte, Odo, PAPER, RED, Slam, Tag, camera, cl, ease, easeIn, f, pop} from './fx';

type P = {len: number};
const io = Easing.bezier(0.65, 0, 0.35, 1);
const TEAL = '#1FC7B6';
export const L = (x: number, a: number, b: number, c: number, d: number, e: (n: number) => number = ease) => interpolate(x, [a, b], [c, d], {...cl, easing: e});
export const starPath = (r: number, k = 0.42, cx = 0, cy = 0) => 'M' + Array.from({length: 10}, (_, i) => {const a = -Math.PI / 2 + (i * Math.PI) / 5; const q = i % 2 ? r * k : r; return `${(cx + Math.cos(a) * q).toFixed(1)} ${(cy + Math.sin(a) * q).toFixed(1)}`;}).join('L') + 'Z';
const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%', overflow: 'visible', ...style}}>{children}</svg>;
const Cut: React.FC<{n: string; x: number; y: number; w: number; tf?: string; s?: boolean; style?: React.CSSProperties}> = ({n, x, y, w, tf = '', s = true, style}) => <Img src={staticFile(`cut/${n}${s ? '_s' : ''}.png`)} style={{position: 'absolute', left: x - w / 2, top: y, width: w, transform: tf, ...style}} />;
const Rays: React.FC<{c?: string; y?: number; sp?: number}> = ({c = '#ffc83d55', y = 45, sp = 0.5}) => {const fr = useCurrentFrame(); const m = `radial-gradient(circle at 50% ${y}%, #000 8%, transparent 75%)`; return <AbsoluteFill style={{background: `repeating-conic-gradient(from ${fr * sp}deg at 50% ${y}%, ${c} 0deg 8deg, transparent 10deg 20deg)`, maskImage: m, WebkitMaskImage: m}} />;};
const Bokeh: React.FC<{n?: number; c?: string; o?: number; v?: number}> = ({n = 22, c = GOLD, o = 0.5, v = 1.6}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill>{Array.from({length: n}, (_, i) => {const z = random(`bz${i}`); const s = 6 + z ** 3 * 90; return <div key={i} style={{position: 'absolute', left: random(`bx${i}`) * 1080 + Math.sin(fr / 24 + i) * 24, top: (((random(`by${i}`) * 2100 - fr * v * (0.5 + z * 2.4)) % 2100) + 2100) % 2100 - 90, width: s, height: s, borderRadius: 99, background: `radial-gradient(circle, ${c}, transparent 72%)`, opacity: o * (0.35 + 0.65 * random(`bo${i}`))}} />;})}</AbsoluteFill>;
};
const sh = '0 34px 70px rgba(0,0,0,.55)';
const font = (s: number, c = PAPER): React.CSSProperties => ({fontFamily: 'Anton', fontSize: s, lineHeight: 1.05, color: c, whiteSpace: 'nowrap'});
const M9 = (s: number, c = INK): React.CSSProperties => ({fontFamily: 'Montserrat', fontWeight: 900, fontSize: s, color: c, whiteSpace: 'nowrap'});
const Plane: React.FC<{x: number; y: number; a?: number; s?: number}> = ({x, y, a = 0, s = 1}) => <g transform={`translate(${x} ${y}) rotate(${a}) scale(${s})`}><path d="M34 0 C34 -5 26 -6 18 -6 L6 -6 L-10 -32 L-17 -32 L-9 -6 L-24 -5 L-31 -14 L-36 -14 L-32 0 L-36 14 L-31 14 L-24 5 L-9 6 L-17 32 L-10 32 L6 6 L18 6 C26 6 34 5 34 0Z" fill="#fff" stroke="#0a1c3a" strokeWidth={2} /></g>;
const Holes: React.FC<{y: number; off: number; c?: string}> = ({y, off, c = '#f4ead6'}) => <div style={{position: 'absolute', left: -200, right: -200, top: y, height: 44, display: 'flex', gap: 40, transform: `translateX(${off % 100}px)`}}>{Array.from({length: 26}, (_, i) => <div key={i} style={{flex: 'none', width: 60, height: 44, borderRadius: 10, background: c}} />)}</div>;

/** So‘z odamning orqasida turadi (2.5D) */
export const Behind: React.FC<{id: string; word: string; size: number; y: number; color: string; drop: number; at?: number}> = ({id, word, size, y, color, drop, at = 0}) => {
  const fr = useCurrentFrame();
  const z = 1.3 - 0.22 * ease(Math.min(1, (fr + 3) / 14)) + fr * 0.0012;
  const mask = 'linear-gradient(to bottom, transparent 30%, #000 44%)';
  const tf = `translateY(${drop - fr * 0.05}%) scale(${z})`;
  return (
    <AbsoluteFill style={{background: INK}}>
      <Clip id={id} style={{transform: `scale(${1.5 + fr * 0.002})`, filter: 'blur(26px) brightness(.55) saturate(1.3)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center', fontFamily: 'Anton', fontSize: size, lineHeight: 1, color, whiteSpace: 'nowrap', transform: `scale(${at === 0 ? 1.4 - 0.4 * ease(Math.min(1, (fr + 5) / 13)) : interpolate(fr, [at, at + 9], [1.7, 1], {...cl, easing: ease})}, 1.12)`, opacity: fr < at ? 0 : 1, textShadow: `0 0 90px ${color}66`}}>{word}</div>
      <Clip id={id} style={{transform: tf, maskImage: mask, WebkitMaskImage: mask}} />
      <Matte id={id} style={{transform: tf}} />
    </AbsoluteFill>
  );
};

/** 0:00 Hook: chaqnash va yulduz halqalari */
export const HookFx: React.FC = () => {const fr = useCurrentFrame(); if (fr > 30) return null; return <Svg style={{mixBlendMode: 'screen'}}>{[0, 5, 10].map((d) => <path key={d} d={starPath(120 + (fr + 6 - d) * 62, 0.45, 540, 560)} fill="none" stroke={GOLD} strokeWidth={20} opacity={Math.max(0, 0.7 - (fr + 6 - d) / 24)} />)}{[[160, 1430, 5], [930, 1250, 11], [240, 700, 17], [880, 420, 23]].map(([x, y, t]) => {const q = fr - t; return q < 0 || q > 5 ? null : <g key={t} transform={`translate(${x} ${y})`}><circle r={210 * (1 - q / 6)} fill="#fff" opacity={0.7 - q * 0.12} style={{filter: 'blur(26px)'}} /><path d={starPath(190, 0.09)} fill="#fff" opacity={1 - q / 6} /></g>;})}</Svg>;};

/** 0:01.4 Kinolenta «leader»: sanoq 14 da to‘xtaydi */
export const Leader: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const n = [11, 12, 13, 14][Math.min(3, Math.floor(fr / 4))]; const on = n === 14; const h = pop(fr - 12, 8, 260);
  const a = ((fr % 12) / 12) * Math.PI * 2; const j = (random(`lj${fr >> 1}`) - 0.5) * 14;
  return <AbsoluteFill style={{background: on ? RED : '#d8cbb0'}}>
    <AbsoluteFill style={{transform: `translate(${j}px,${-j}px) scale(${1.02 + fr * 0.002})`}}>
      <Svg>
        {on ? null : <path d={`M540 860 L540 -900 A1760 1760 0 ${a > Math.PI ? 1 : 0} 1 ${540 + Math.sin(a) * 1760} ${860 - Math.cos(a) * 1760}Z`} fill="#0b0a1033" />}
        <path d="M0 860 H1080 M540 0 V1920" stroke={INK} strokeWidth={7} />
        {[470, 400].map((r) => <circle key={r} cx={540} cy={860} r={r * (on ? 0.92 + 0.08 * h : 1)} fill="none" stroke={on ? PAPER : INK} strokeWidth={16} />)}
        {on ? [0, 1, 2].map((i) => <circle key={i} cx={540} cy={860} r={L(fr, 12 + i * 3, 30 + i * 3, 380, 1300)} fill="none" stroke={GOLD} strokeWidth={26} opacity={L(fr, 12 + i * 3, 30 + i * 3, 0.9, 0)} />) : null}
      </Svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 860 - 340, textAlign: 'center', ...font(620, on ? PAPER : INK), transform: `scale(${on ? 1.7 - 0.7 * h : 1})`, textShadow: on ? '0 24px 0 #0005' : undefined}}>{n}</div>
      {[0, 1, 2, 3].map((i) => <div key={i} style={{position: 'absolute', left: random(`sc${i}${fr >> 1}`) * 1080, top: 0, bottom: 0, width: 3, background: '#fff8'}} />)}
    </AbsoluteFill>
    <Tag t="YOSHDA" at={14} to={len + 8} y={1440} size={100} bg={INK} color={GOLD} rot={-3} />
  </AbsoluteFill>;
};

/** 0:04.4 Xarita: butun O‘zbekiston bo‘ylab chiroqlar yonadi */
const land = feature(world as any, (world as any).objects.countries) as any;
const uz = land.features.find((g: any) => g.properties.name === 'Uzbekistan');
const CITY: [number, number, string][] = [[69.24, 41.3, 'Toshkent'], [66.96, 39.65, 'Samarqand'], [64.42, 39.77, 'Buxoro'], [59.6, 42.46, 'Nukus'], [60.63, 41.55, 'Urganch'], [71.78, 40.38, 'Farg‘ona'], [72.34, 40.78, 'Andijon'], [71.67, 41.0, 'Namangan'], [67.28, 37.22, 'Termiz'], [65.8, 38.86, 'Qarshi'], [65.38, 40.1, 'Navoiy'], [67.84, 40.12, 'Jizzax'], [68.78, 40.49, 'Guliston']];
export const Uz: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const pr = geoMercator().fitExtent([[50, 250], [1030, 830]], uz); const p = geoPath(pr); const t = pr([69.24, 41.3])!;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 36%, #12435a, #060b18)'}}>
    <Rays c="#1fc7b622" y={36} />
    <div style={{position: 'absolute', inset: 0, transform: `perspective(1500px) rotateX(${L(fr, 0, len, 40, 22, Easing.linear)}deg) scale(${L(fr, 0, 13, 1.9, 1.04) + fr * 0.0012})`, transformOrigin: '50% 36%'}}><Svg>
      <path d={p(uz) || ''} fill="#04202a" transform="translate(0 40)" /><path d={p(uz) || ''} fill={TEAL} transform="translate(0 20)" style={{filter: 'brightness(.55)'}} /><path d={p(uz) || ''} fill={TEAL} stroke={PAPER} strokeWidth={6} />
      {CITY.map(([a, b, n], i) => {const [x, y] = pr([a, b])!; const d = Math.hypot(x - t[0], y - t[1]) / 62; const k = pop(fr - 9 - d, 9, 240); return <g key={n}><line x1={t[0]} y1={t[1]} x2={t[0] + (x - t[0]) * Math.min(1, k)} y2={t[1] + (y - t[1]) * Math.min(1, k)} stroke="#fff" strokeWidth={5} opacity={0.7} /><circle cx={x} cy={y} r={90 * k} fill={GOLD} opacity={0.28} style={{filter: 'blur(14px)'}} /><path d={starPath(30 * k, 0.45, x, y)} fill={GOLD} stroke="#fff" strokeWidth={4} /><circle cx={x} cy={y} r={30 + ((fr * 3 + i * 17) % 60)} fill="none" stroke={GOLD} strokeWidth={4} opacity={k * (1 - ((fr * 3 + i * 17) % 60) / 60)} /></g>;})}
    </Svg></div>
    <Cut n="green" x={540} y={480 + L(fr, 6, 19, 1300, 0)} w={1080} tf={`rotate(${L(fr, 6, 22, 9, 0)}deg) scale(${1 + fr * 0.0014})`} />
    <AbsoluteFill style={{background: 'linear-gradient(to top, #060b18f2 12%, transparent 32%)'}} />
    <Slam t="BUTUN O‘ZBEKISTON" at={f(0.36)} to={len + 8} y={1490} size={190} color={PAPER} step={0.5} />
    <Tag t="TANIYDI" at={f(1.02)} to={len + 8} y={1680} size={72} />
  </AbsoluteFill>;
};

/** 0:07.5 1995 → 24-aprel */
export const Born: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const at = 40; const q = fr - at; const s = pop(q, 13, 150); const stop = 18; const cur = Math.min(23, Math.floor(L(q, 2, stop, 0, 23, Easing.out(Easing.quad)))); const hit = pop(q - stop, 8, 260);
  return <AbsoluteFill style={{background: INK}}>
    <Clip id="V_born" style={{transform: camera('in', fr, len, 'b'), filter: 'brightness(.92)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(#0b0a1000 36%, #0b0a10d9 68%)'}} />
    <Odo n="1995" at={3} to={len + 8} y={735} size={400} color={GOLD} />
    {q < 0 ? null : <div style={{position: 'absolute', left: 285, top: 1160, width: 510, height: 580, transformOrigin: '50% 0', transform: `scale(.8) translateY(${(1 - s) * 900}px) rotate(${-5 + 3 * hit}deg) scale(${1 + 0.1 * hit})`, filter: `drop-shadow(${sh})`}}>
      <div style={{position: 'absolute', inset: 0, background: PAPER, borderRadius: 26, textAlign: 'center', overflow: 'hidden'}}><div style={{background: RED, padding: '22px 0 20px', letterSpacing: 8, ...M9(66, '#fff')}}>APREL</div><div style={{...font(390, cur === 23 ? RED : INK), lineHeight: 1.12, filter: q < stop ? 'blur(3px)' : undefined}}>{cur + 1}</div></div>
      {[130, 380].map((x) => <div key={x} style={{position: 'absolute', left: x - 14, top: -34, width: 28, height: 74, borderRadius: 14, background: 'linear-gradient(90deg,#777,#eee,#777)'}} />)}
    </div>}
  </AbsoluteFill>;
};

/** 0:12.1 Xlopushka: «14 yosh, debyut» */
export const Clap: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const hitAt = f(1.36); const s = pop(fr - 1, 13, 130);
  const arm = fr < hitAt - 5 ? L(fr, 4, 18, 0, -34) : fr < hitAt ? L(fr, hitAt - 5, hitAt, -34, 0, easeIn) : -Math.sin((fr - hitAt) * 0.9) * 5 * Math.exp(-(fr - hitAt) / 5);
  const k = fr >= hitAt ? Math.exp(-(fr - hitAt) / 4) : 0;
  const Row = (l: string, v: string, at: number, c: string) => <div style={{display: 'flex', borderBottom: '6px solid #f7f1e5', alignItems: 'center', height: 190}}><div style={{width: 270, padding: '0 34px', ...M9(44, '#b8b2c4')}}>{l}</div><div style={{...font(150, c), clipPath: `inset(-10% ${L(fr, at, at + 9, 100, 0)}% -10% 0)`}}>{v}</div></div>;
  const stripes = 'repeating-linear-gradient(115deg, #f7f1e5 0 90px, #15131c 90px 180px)';
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #6a1b2c, #14060c)'}}>
    <Rays c="#ff3b5226" /><Bokeh c="#ffb52e" />
    <div style={{position: 'absolute', left: 90, top: 560, width: 900, transform: `translateY(${(1 - s) * 1300}px) rotate(${(1 - s) * 18 - 4}deg) scale(${1 + fr * 0.0012 + k * 0.06})`, filter: `drop-shadow(${sh})`}}>
      <div style={{height: 120, background: stripes, borderRadius: '18px 18px 0 0', transformOrigin: '20px 110px', transform: `rotate(${arm}deg)`, position: 'relative', zIndex: 2}} />
      <div style={{height: 110, background: 'repeating-linear-gradient(65deg, #f7f1e5 0 90px, #15131c 90px 180px)'}} />
      <div style={{background: '#1b1824', borderRadius: '0 0 26px 26px'}}>
        {Row('AKTRISA', 'LUIZA', 6, PAPER)}{Row('YOSH', '14', f(0.5), GOLD)}
        <div style={{height: 230, display: 'flex', alignItems: 'center', justifyContent: 'center', ...font(190, RED), transform: `scale(${1 + k * 0.25})`, opacity: fr >= hitAt - 1 ? 1 : 0.12}}>DEBYUT</div>
      </div>
      <div style={{position: 'absolute', left: 8, top: 96, width: 34, height: 34, borderRadius: 20, background: '#c9c4d2', zIndex: 3}} />
    </div>
    {k > 0.02 ? <Svg>{Array.from({length: 12}, (_, i) => {const a = (i / 12) * 6.283; const d = (1 - k) * 520 + 320; return <line key={i} x1={540 + Math.cos(a) * d} y1={680 + Math.sin(a) * d * 0.6} x2={540 + Math.cos(a) * (d + 130 * k)} y2={680 + Math.sin(a) * (d + 130 * k) * 0.6} stroke={GOLD} strokeWidth={14} strokeLinecap="round" opacity={k} />;})}</Svg> : null}
  </AbsoluteFill>;
};

/** 0:14.4 Kinolenta bo‘ylab: yillar o‘tadi */
export const Strip: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const x = L(fr, 0, len + 4, 420, -1890, Easing.bezier(0.45, 0.05, 0.35, 1));
  return <AbsoluteFill style={{background: 'linear-gradient(160deg,#2a0f3a,#0a0612)'}}><Bokeh />
    <div style={{position: 'absolute', left: 0, top: 380, width: 1080, height: 1080, transform: `perspective(1500px) rotateY(-16deg) rotateZ(-7deg) scale(1.16)`}}>
      <div style={{position: 'absolute', left: -400, right: -400, top: 0, bottom: 0, background: '#17131d', boxShadow: '0 60px 120px #000c'}} />
      <Holes y={30} off={x} /><Holes y={1006} off={x} />
      <div style={{position: 'absolute', top: 104, left: 0, display: 'flex', gap: 34, transform: `translateX(${x}px)`}}>
        {['x1', 'x2', 'x3', 'x4'].map((id, i) => <div key={id} style={{position: 'relative', width: 640, height: 872, borderRadius: 22, overflow: 'hidden', flex: 'none', filter: i === 0 ? 'sepia(.45)' : undefined}}><Clip id={id} style={{transform: `scale(${1.08 + fr * 0.001})`}} /></div>)}
      </div>
    </div>
    <Slam t="O‘SHANDAN BERI" at={2} to={len + 6} y={1500} size={200} color={GOLD} step={0.5} />
  </AbsoluteFill>;
};

/** 0:17.2 Yulduz ichida */
export const StarMask: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 1, 11, 120); const flash = [8, 17, 27, 38, 48].map((t) => fr - t).filter((q) => q >= 0 && q < 5)[0];
  const d = starPath(700 * s, 0.56, 540, 820);
  return <AbsoluteFill style={{background: 'radial-gradient(70% 55% at 50% 43%, #7a2b06, #170606)'}}>
    <Rays c="#ffc83d66" y={43} sp={0.9} /><Bokeh n={30} v={3} />
    <Svg style={{filter: 'drop-shadow(0 30px 60px #000a)'}}><path d={starPath(765 * s, 0.56, 540, 820)} fill={GOLD} stroke="#fff6d0" strokeWidth={10} /></Svg>
    <AbsoluteFill style={{clipPath: `path('${d}')`}}><Clip id="V_star" style={{transform: `translateY(${L(fr, 0, 40, 3, 8)}%) scale(${1.2 + fr * 0.0015})`}} /></AbsoluteFill>
    {flash !== undefined ? <AbsoluteFill style={{background: '#fff', opacity: 0.4 - flash * 0.09}} /> : null}
    <Slam t="YULDUZLARDAN" at={4} to={len + 8} y={1390} size={230} color={PAPER} step={0.5} /><Slam t="BIRI" at={f(0.72)} to={len + 8} y={1590} size={150} color={GOLD} />
  </AbsoluteFill>;
};

/** 0:23.3 Bitta ekran → butun mamlakat televizorlari */
export const Wall: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const z = L(fr, 2, 34, 3.05, 1, io) + fr * 0.0006;
  return <AbsoluteFill style={{background: 'radial-gradient(#1a2648, #05060f)'}}>
    <div style={{position: 'absolute', left: -60, top: 90, width: 1200, height: 1500, transform: `scale(${z}) rotate(${L(fr, 0, 34, -4, 0)}deg)`, transformOrigin: '50% 50%', display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 26}}>
      {Array.from({length: 15}, (_, i) => {const c = i % 3 - 1, r = Math.floor(i / 3) - 2; const d = Math.hypot(c, r); const on = i === 7 ? 1 : L(fr, 11 + d * 5, 15 + d * 5, 0, 1); return <div key={i} style={{position: 'relative', background: 'linear-gradient(160deg,#6d3d25,#371a0e)', borderRadius: 32, boxShadow: '0 18px 40px #000a'}}>
        <div style={{position: 'absolute', left: 20, right: 62, top: 20, bottom: 20, borderRadius: 34, overflow: 'hidden', background: '#080d16'}}>{on > 0 ? <div style={{position: 'absolute', inset: 0, transform: `scaleY(${on})`}}><Clip id="w1" from={(i * 5) % 12} style={{objectPosition: '50% 45%'}} /></div> : null}<div style={{position: 'absolute', inset: 0, background: 'linear-gradient(130deg,#fff3,transparent 40%)'}} /></div>
        {[34, 82].map((y) => <div key={y} style={{position: 'absolute', right: 15, top: y, width: 32, height: 32, borderRadius: 20, background: '#e4c28c'}} />)}
      </div>;})}
    </div>
    <AbsoluteFill style={{background: 'linear-gradient(to top, #05060ff5 16%, transparent 40%)'}} />
    <Slam t="HAMMA TANIDI" at={f(0.55)} to={len + 8} y={1440} size={225} color={GOLD} step={0.5} />
  </AbsoluteFill>;
};

/** Komediya: qo‘lda chizilgandek «XA-XA» */
export const Haha: React.FC<{at: number; to: number; pos: number[][]}> = ({at, to, pos}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null;
  return <>{pos.map(([x, y, s, r], i) => {const k = pop(fr - i * 4, 7, 260); return <div key={i} style={{position: 'absolute', left: x, top: y + Math.sin(fr * 0.8 + i) * 8, transform: `rotate(${r + Math.sin(fr * 0.6 + i * 2) * 4}deg) scale(${k})`, ...font(s, i % 2 ? PAPER : GOLD), WebkitTextStroke: `10px ${INK}`, paintOrder: 'stroke fill'}}>XA-XA!</div>;})}</>;
};
/** Kamera vidoiskateli */
export const Rec: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null; const s = L(fr, 0, 8, 1.25, 1);
  return <AbsoluteFill style={{transform: `scale(${s})`}}><Svg><path d="M90 470 V330 H230 M850 330 H990 V470 M990 1330 V1470 H850 M230 1470 H90 V1330" fill="none" stroke="#fff" strokeWidth={12} /><path d="M500 900 H580 M540 860 V940" stroke="#fff" strokeWidth={6} opacity={0.8} />{fr % 16 < 10 ? <circle cx={160} cy={410} r={20} fill={RED} /> : null}<text x={200} y={428} fontFamily="Montserrat" fontWeight={900} fontSize={52} fill="#fff">REC</text></Svg></AbsoluteFill>;
};
/** Qo‘shiq: ovoz to‘lqini va notalar */
export const Waves: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null; const o = L(fr, to - at - 4, to - at, 1, 0);
  return <Svg style={{opacity: o}}>{Array.from({length: 41}, (_, i) => {const e = Math.exp(-(((i - 20) / 11) ** 2)); const h = (40 + 330 * e * Math.abs(Math.sin(fr * 0.42 + i * 0.7) * 0.6 + random(`w${i}${fr >> 2}`) * 0.4)) * L(fr, 0, 8, 0, 1); return <rect key={i} x={70 + i * 23} y={1270 - h / 2} width={13} height={h} rx={7} fill={i % 3 ? GOLD : PAPER} />;})}{[0, 1, 2, 3, 4].map((i) => {const q = (fr * 6 + i * 150) % 760; return <g key={i} transform={`translate(${130 + i * 200 + Math.sin(fr / 7 + i) * 40} ${1130 - q}) scale(${1.3 + (i % 3) * 0.4})`} opacity={Math.min(1, q / 90) * (1 - q / 760)}><ellipse cx={0} cy={0} rx={24} ry={17} transform="rotate(-20)" fill={i % 2 ? PAPER : GOLD} /><path d="M21 -5 V-92 Q46 -76 48 -40" stroke={i % 2 ? PAPER : GOLD} strokeWidth={8} fill="none" /></g>;})}</Svg>;
};

/** 0:30.5 Kalit teshigi: siz bilmagan tomoni */
export const Key: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const z = L(fr, 0, 16, 0.35, 1) + fr * 0.0022; const y = 760 + Math.sin(fr / 14) * 12; const out = L(fr, len - 9, len + 2, 0, 1, easeIn); const k = z * (1 + out * 9);
  return <AbsoluteFill style={{background: '#0a0810'}}>
    <AbsoluteFill style={{background: 'repeating-linear-gradient(90deg,#20141a 0 150px,#170e13 150px 160px,#231720 160px 330px,#120a0f 330px 338px)'}} /><AbsoluteFill style={{background: 'radial-gradient(60% 40% at 50% 40%, transparent, #050308e8)'}} />
    <Svg><g transform={`translate(540 ${y}) scale(${k})`}><path d="M0 -330 A230 230 0 0 1 128 90 L210 520 H-210 L-128 90 A230 230 0 0 1 0 -330Z" fill="none" stroke="#c89b45" strokeWidth={56} /><path d="M0 -330 A230 230 0 0 1 128 90 L210 520 H-210 L-128 90 A230 230 0 0 1 0 -330Z" fill="none" stroke="#7b5a20" strokeWidth={10} /></g></Svg>
    <AbsoluteFill style={{clipPath: `path('M540 ${y - 330 * k} A${230 * k} ${230 * k} 0 0 1 ${540 + 128 * k} ${y + 90 * k} L${540 + 210 * k} ${y + 520 * k} H${540 - 210 * k} L${540 - 128 * k} ${y + 90 * k} A${230 * k} ${230 * k} 0 0 1 540 ${y - 330 * k}Z')`}}><Clip id="V_key" style={{transform: `translateY(-2%) scale(${1.05 + fr * 0.0015})`}} /></AbsoluteFill>
    <Slam t="KO‘PCHILIK" at={5} to={f(1.33)} y={1420} size={220} step={0.5} /><Slam t="BILMAYDI" at={f(0.72)} to={f(1.33)} y={1420 + 200} size={150} color={GOLD} step={0.5} /><Slam t="YANA BIR NARSA" at={f(1.36)} to={f(2.3)} y={1420} size={190} color={PAPER} step={0.4} />
  </AbsoluteFill>;
};

/** 0:34 Toshkent → Kiyev, 2013 → 2017 */
export const Route: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const pr = geoMercator().center([50, 46]).scale(1110).translate([540, 760]); const p = geoPath(pr);
  const A = pr([69.24, 41.3])!, B = pr([30.52, 50.45])!; const k = L(fr, 8, 52, 0, 1, io); const C = [(A[0] + B[0]) / 2, Math.min(A[1], B[1]) - 330];
  const q = (t: number) => [(1 - t) ** 2 * A[0] + 2 * t * (1 - t) * C[0] + t * t * B[0], (1 - t) ** 2 * A[1] + 2 * t * (1 - t) * C[1] + t * t * B[1]];
  const [x, y] = q(k), [x2, y2] = q(Math.min(1, k + 0.02)), [x0, y0] = q(Math.max(0, k - 0.02)); const yr = 2013 + Math.min(4, Math.floor(L(fr, 26, 74, 0, 4.01, Easing.linear)));
  const pts = Array.from({length: 40}, (_, i) => q((i / 39) * k).map((v) => v.toFixed(1)).join(',')).join(' ');
  const Pin = (pt: number[], t: string, at: number, an: 'start' | 'end') => {const s = pop(fr - at, 9); return <g><circle cx={pt[0]} cy={pt[1]} r={20 + ((fr * 3) % 54)} fill="none" stroke={RED} strokeWidth={6} opacity={s * (1 - ((fr * 3) % 54) / 54)} /><g transform={`translate(${pt[0]} ${pt[1]}) scale(${s})`}><path d="M0 0 C-50 -58 -38 -116 0 -116 C38 -116 50 -58 0 0Z" fill={RED} stroke="#fff" strokeWidth={6} /><circle cy={-73} r={16} fill="#fff" /><text x={an === 'end' ? 60 : -60} y={86} textAnchor={an} fontFamily="Anton" fontSize={92} fill={PAPER} stroke="#06243c" strokeWidth={14} paintOrder="stroke">{t}</text></g></g>;};
  return <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 40%, #1f7fae, #06243c)'}}>
    <AbsoluteFill style={{transform: `scale(${L(fr, 0, 14, 1.5, 1.06) + fr * 0.0008}) translateX(${L(fr, 0, 56, -4, 0, io)}%)`}}><Svg>
      <g transform="translate(0 14)">{land.features.map((g: any, i: number) => <path key={i} d={p(g) || ''} fill="#8b7440" />)}</g>{land.features.map((g: any, i: number) => <path key={i} d={p(g) || ''} fill="#ecd9a8" stroke="#ecd9a8" strokeWidth={2} />)}
      <polyline points={pts} fill="none" stroke="#0006" strokeWidth={16} transform="translate(0 34)" /><polyline points={pts} fill="none" stroke={RED} strokeWidth={13} strokeDasharray="26 18" />
      {Pin(A, 'TOSHKENT', 2, 'end')}{Pin(B, 'KIYEV', 50, 'start')}
      {k < 0.995 ? <Plane x={x} y={y} a={(Math.atan2(y2 - y0, x2 - x0) * 180) / Math.PI} s={2.6} /> : null}
    </Svg></AbsoluteFill>
    <AbsoluteFill style={{background: 'linear-gradient(to top, #04182af5 20%, transparent 46%)'}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 1130, textAlign: 'center', ...font(330, GOLD), transform: `scale(${1 + 0.12 * Math.max(0, 1 - ((fr - 26) % 12) / 5) * (fr > 26 && fr < 76 ? 1 : 0)})`, textShadow: '0 16px 50px #000'}}>{yr}</div>
    <div style={{position: 'absolute', left: 170, top: 1520, width: 740, height: 26, borderRadius: 13, background: '#fff3'}}><div style={{height: 26, borderRadius: 13, background: RED, width: `${L(fr, 26, 74, 4, 100, Easing.linear)}%`}} />{[0, 1, 2, 3, 4].map((i) => <div key={i} style={{position: 'absolute', left: `calc(${i * 25}% - 18px)`, top: -5, width: 36, height: 36, borderRadius: 20, background: 2013 + i <= yr ? GOLD : '#8fa6b8'}} />)}</div>
  </AbsoluteFill>;
};

/** Bino ko‘rsatkichi */
export const Callout: React.FC<{at: number; to: number; x: number; y: number}> = ({at, to, x, y}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null; const k = L(fr, 0, 9, 0, 1), w = L(fr, 5, 14, 0, 1);
  return <><Svg><circle cx={x} cy={y} r={18} fill={GOLD} /><circle cx={x} cy={y} r={18 + (fr % 18) * 4} stroke={GOLD} strokeWidth={6} fill="none" opacity={1 - (fr % 18) / 18} /><polyline points={`${x},${y} ${x - 90},700 110,700`} fill="none" stroke={GOLD} strokeWidth={7} pathLength={1} strokeDasharray={`${k} 2`} /></Svg>
    <div style={{position: 'absolute', left: 90, top: 440, clipPath: `inset(-20% ${(1 - w) * 100}% -20% 0)`}}><div style={{...font(170), textShadow: '0 10px 40px #000b'}}>SHEVCHENKO</div><div style={{display: 'inline-block', background: GOLD, padding: '8px 24px 10px', borderRadius: 8, ...M9(48)}}>NOMIDAGI UNIVERSITET</div></div></>;
};

/** 0:39.3 Bitiruv: qalpoq va o‘ram (ramziy, hujjat nusxasi emas) */
export const Dip: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 2, 12, 120); const cap = L(fr, 4, 20, -900, 0, Easing.bounce); const st = L(fr, 30, 36, 0, 1, easeIn);
  return <AbsoluteFill style={{background: INK}}><Clip id="V_dip" style={{transform: `scale(${1.2 + fr * 0.002})`, filter: 'blur(9px) brightness(.55)'}} /><Rays c="#ffc83d33" y={42} />
    <Svg style={{filter: 'drop-shadow(0 40px 50px #000a)'}}>
      <g transform={`translate(540 ${1010 + (1 - s) * 1200}) rotate(${-9 + fr * 0.08})`}><rect x={-420} y={-120} width={840} height={240} rx={40} fill="#f7ecd3" /><ellipse cx={420} cy={0} rx={46} ry={120} fill="#e0cfa6" /><ellipse cx={420} cy={0} rx={22} ry={62} fill="#c7b283" /><ellipse cx={-420} cy={0} rx={46} ry={120} fill="#efe0ba" /><rect x={-70} y={-126} width={140} height={252} fill={RED} /><path d="M-60 110 L-130 330 L-60 290 L-20 350 L0 110Z M60 110 L130 330 L60 290 L20 350 L0 110Z" fill="#d42843" /><circle r={76} fill={GOLD} stroke="#fff1c4" strokeWidth={9} /><path d={starPath(44)} fill="#fff" /></g>
      <g transform={`translate(540 ${650 + cap}) rotate(${L(fr, 4, 20, -30, -5)}) scale(1.18)`}><path d="M-190 40 V150 Q0 250 190 150 V40Z" fill="#141322" /><path d="M0 -130 L400 20 L0 170 L-400 20Z" fill="#26243d" stroke="#3d3a5e" strokeWidth={6} /><path d={`M0 20 L300 70 Q${322 + Math.sin(fr / 4) * 16} 160 ${306 + Math.sin(fr / 4) * 26} 250`} fill="none" stroke={GOLD} strokeWidth={12} /><rect x={286 + Math.sin(fr / 4) * 26} y={245} width={40} height={80} rx={10} fill={GOLD} /></g>
    </Svg>
    <Slam t="MILLIY UNIVERSITET" at={3} to={len + 8} y={1400} size={185} step={0.4} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 1570, display: 'flex', justifyContent: 'center', opacity: Math.min(1, st * 1.4), transform: `scale(${2.4 - 1.4 * st}) rotate(-3deg)`}}><div style={{border: `10px solid ${GOLD}`, borderRadius: 16, padding: '4px 30px', ...font(92, GOLD)}}>2013–2017</div></div>
  </AbsoluteFill>;
};

/** 0:43.2 Zo‘r TV: retro televizor, ichida haqiqiy efir */
export const Tv: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 1, 13, 140); const on = L(fr, 5, 11, 0, 1);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #7a2bd0, #12062a)', transformOrigin: '43% 46%', transform: `scale(${1 + 1.9 * L(fr, len - 11, len + 1, 0, 1, Easing.in(Easing.cubic))})`}}><Rays c="#ffc83d2e" y={45} /><Bokeh />
    <div style={{position: 'absolute', left: 60, top: 520, width: 960, height: 820, transform: `translateY(${(1 - s) * 900}px) rotate(${(1 - s) * 14 - 2}deg)`}}>
      <svg viewBox="0 0 960 90" style={{position: 'absolute', top: -118, width: 960, overflow: 'visible'}}><path d="M480 130 L290 -60 M480 130 L690 -80" stroke="#c9c4d8" strokeWidth={11} strokeLinecap="round" /><circle cx={290} cy={-60} r={16} fill={GOLD} /><circle cx={690} cy={-80} r={16} fill={GOLD} /></svg>
      <div style={{position: 'absolute', inset: 0, borderRadius: 64, background: 'linear-gradient(160deg,#a4552f,#4d2615)', boxShadow: '0 50px 110px rgba(0,0,0,.7), inset 0 4px 0 #d08a5c'}} />
      <div style={{position: 'absolute', left: 46, top: 46, width: 720, height: 728, borderRadius: 66, overflow: 'hidden', background: '#0a1420'}}><div style={{position: 'absolute', inset: 0, transform: `scaleY(${Math.max(0.01, on)})`, filter: `brightness(${1 + (1 - on) * 3})`}}><Clip id="V_tv" style={{transform: 'scale(1.02)', objectPosition: '50% 30%'}} /></div><div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.14) 0 3px, transparent 3px 7px)'}} /><div style={{position: 'absolute', inset: 0, background: 'linear-gradient(130deg, rgba(255,255,255,.2), transparent 38%)'}} /></div>
      {[120, 260].map((y) => <div key={y} style={{position: 'absolute', right: 44, top: y, width: 110, height: 110, borderRadius: 60, background: 'radial-gradient(circle at 35% 30%, #f0d9b0, #7a5530)', transform: `rotate(${fr * 3}deg)`}}><div style={{position: 'absolute', left: 50, top: 8, width: 10, height: 42, background: '#3a200f'}} /></div>)}
      {[480, 516, 552, 588, 624].map((y) => <div key={y} style={{position: 'absolute', right: 44, top: y, width: 110, height: 12, borderRadius: 5, background: '#2c150a'}} />)}
    </div>
    <Slam t="ZO‘R TV" at={f(0.3)} to={len + 8} y={1420} size={260} color={GOLD} from="big" step={0.6} />
  </AbsoluteFill>;
};

/** Javob pufakchalari */
export const Bubbles: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null;
  return <>{[[70, 300, 380, 0], [610, 960, 400, 7], [90, 560, 300, 14]].map(([x, y, w, d], i) => {const k = pop(fr - d, 9, 230); return <div key={i} style={{position: 'absolute', left: x, top: y, width: w, height: 150, borderRadius: 60, background: i % 2 ? GOLD : '#fff', transform: `scale(${k}) translateY(${Math.sin(fr / 5 + i * 2) * 8}px)`, transformOrigin: i % 2 ? '20% 110%' : '70% 110%', boxShadow: sh, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22}}>{[0, 1, 2].map((j) => <div key={j} style={{width: 30, height: 30, borderRadius: 20, background: INK, transform: `translateY(${Math.sin(fr / 2.2 - j) * 13}px)`}} />)}<svg viewBox="0 0 60 50" width={70} style={{position: 'absolute', bottom: -44, [i % 2 ? 'left' : 'right']: 60}}><path d={i % 2 ? 'M0 0 H50 L8 50Z' : 'M10 0 H60 L52 50Z'} fill={i % 2 ? GOLD : '#fff'} /></svg></div>;})}</>;
};

/** Mikrofonlar pastdan ko‘tariladi */
export const Mics: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null;
  const C = [RED, '#2f7bff', GOLD, TEAL, '#8a4bff'];
  return <><Svg style={{filter: 'drop-shadow(0 20px 30px #0009)'}}>{[[130, 1500, 26, 1.15], [350, 1390, 11, 1.3], [570, 1330, 0, 1.45], [780, 1400, -12, 1.3], [980, 1510, -27, 1.15]].map(([x, y, r, s], i) => {const k = pop(fr - i * 2.4, 11, 170); return <g key={i} transform={`translate(${x} ${y + (1 - k) * 900 + Math.sin(fr / 4 + i) * 10}) rotate(${r}) scale(${s})`}><rect x={-30} y={60} width={60} height={620} rx={20} fill="#1b1a22" /><rect x={-62} y={30} width={124} height={104} rx={18} fill={C[i]} /><circle cy={98 - 14} r={24} fill="#fff" /><path d="M-66 34 V-50 A66 66 0 0 1 66 -50 V34Z" fill="#3a3945" /><path d="M-64 -40 H64 M-66 -12 H66 M-66 14 H66 M-34 -104 V32 M0 -114 V32 M34 -104 V32" stroke="#5d5c6b" strokeWidth={6} /></g>;})}</Svg>
    {[6, 15, 25, 34].map((t, i) => {const q = fr - t; return q < 0 || q > 5 ? null : <AbsoluteFill key={t} style={{background: `radial-gradient(45% 28% at ${i % 2 ? 12 : 88}% ${30 + i * 9}%, #fff, transparent)`, opacity: 0.85 - q * 0.15}} />;})}</>;
};

/** 0:51.4 Kinoafisha: kim bilan? Siluetlar «slot» kabi aylanadi */
const MAN = ['M-150 480 C-160 190 -90 150 -52 130 V80 C-96 40 -96 -90 0 -96 C96 -90 96 40 52 80 V130 C90 150 160 190 150 480Z', 'M-170 480 C-170 210 -90 160 -50 140 V90 C-90 40 -84 -70 -60 -86 L-120 -92 L-60 -120 L-46 -190 H50 L62 -120 L122 -92 L60 -86 C84 -70 90 40 50 90 V140 C90 160 170 210 170 480Z', 'M-150 480 C-160 190 -90 150 -52 130 V80 C-110 30 -120 -120 -40 -140 C-10 -170 90 -160 100 -70 C104 0 92 50 52 80 V130 C90 150 160 190 150 480Z'];
export const Slot: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = L(fr, 0, 13, 0, 1); const sp = 7; const q = (fr / sp) % 1, n = Math.floor(fr / sp);
  const C = ['#ff3b52', '#2f7bff', '#1fc7b6', '#8a4bff', '#ff8a2a'];
  const Card = (i: number, y: number) => <g key={i} transform={`translate(790 ${830 + y})`}><rect x={-240} y={-400} width={480} height={800} fill={C[i % 5]} /><path d={MAN[i % 3]} fill="#0b0a10" transform="translate(0 -60) scale(1.15)" /><text y={130} textAnchor="middle" fontFamily="Anton" fontSize={330} fill="#fff">?</text></g>;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 42%, #3a1030, #0a0410)'}}><Rays c="#ff3b5222" y={42} />
    <div style={{position: 'absolute', inset: 0, transform: `perspective(1600px) translateY(${(1 - s) * 1100}px) rotateY(${L(fr, 0, len, 9, -7, Easing.linear)}deg) rotateZ(${(1 - s) * 8 - 1}deg) scale(${1 + fr * 0.0007})`}}>
      <div style={{position: 'absolute', left: 40, top: 330, width: 1000, height: 1120, background: '#fff6e6', boxShadow: '0 50px 110px #000b'}} />
      <Svg><defs><clipPath id="slot"><rect x={550} y={430} width={450} height={800} /></clipPath></defs><rect x={80} y={430} width={450} height={800} fill={GOLD} /><g clipPath="url(#slot)" style={{filter: q < 0.75 ? 'url(#sv)' : undefined}}>{Card(n, L(q, 0, 0.8, 0, 800, io))}{Card(n + 1, L(q, 0, 0.8, -800, 0, io))}</g><filter id="sv"><feGaussianBlur stdDeviation="0 7" /></filter></Svg>
      <div style={{position: 'absolute', left: 80, top: 430, width: 450, height: 800, overflow: 'hidden'}}><Cut n="green" s={false} x={225} y={-110} w={900} /></div>
      <div style={{position: 'absolute', left: 40, width: 1000, top: 1262, textAlign: 'center', ...font(150, INK)}}>LUIZA <span style={{color: RED}}>+</span> KIM?</div>
      <div style={{position: 'absolute', left: 40, width: 1000, top: 352, textAlign: 'center', letterSpacing: 8, ...M9(44, INK)}}>YANGI FILM</div>
    </div>
    <Tag t="QAYSI AKTYOR BILAN?" at={f(1.35)} to={len + 8} y={1520} size={62} bg={RED} color="#fff" rot={-2} />
  </AbsoluteFill>;
};

/** 0:56.2 Gollivudga parvoz */
export const Holly: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const k = L(fr, 6, len, 0, 1, Easing.linear); const x = -160 + k * 1450, y = 620 - Math.sin(k * 2.4) * 330;
  return <AbsoluteFill style={{background: INK}}><Clip id="V_holly" style={{transform: 'scale(1.3)', filter: 'blur(50px)'}} /><div style={{position: 'absolute', left: 0, top: 210, width: 1080, height: 1216, transform: `scale(${1.12 - 0.1 * ease(Math.min(1, fr / 50))})`, maskImage: 'linear-gradient(transparent, #000 22%, #000 80%, transparent)', WebkitMaskImage: 'linear-gradient(transparent, #000 22%, #000 80%, transparent)'}}><Clip id="V_holly" /></div><AbsoluteFill style={{background: 'linear-gradient(to top, #14060ae0 16%, transparent 48%)'}} />
    <Svg><polyline points={Array.from({length: 30}, (_, i) => {const t = (k * i) / 29; return `${-160 + t * 1450},${620 - Math.sin(t * 2.4) * 330}`;}).join(' ')} fill="none" stroke="#fff" strokeWidth={16} strokeLinecap="round" opacity={0.75} strokeDasharray="2 34" /><Plane x={x} y={y} a={-Math.cos(k * 2.4) * 27} s={4.4} /></Svg>
    <Tag t="“INDAMAY...”" at={2} to={f(0.72)} y={1330} size={100} bg={PAPER} rot={-3} />
    <Slam t="GOLLIVUD!" at={f(0.62)} to={len + 8} y={1290} size={340} color={GOLD} from="big" step={0.6} />
  </AbsoluteFill>;
};

/** 0:59.3 Yurak ichida: shaxsiy hayot, qulf */
const HEART = 'M0 250 C-330 40 -300 -210 -140 -210 C-50 -210 0 -140 0 -100 C0 -140 50 -210 140 -210 C300 -210 330 40 0 250Z';
export const Heart: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const b = 1 + 0.05 * Math.exp(-(fr % 22) / 4); const s = 2.0 * pop(fr - 1, 11, 130) * b; const op = L(fr, f(1.35), f(1.6), 0, 1);
  const P2 = (k: number) => `M540 ${800 + 250 * k} C${540 - 330 * k} ${800 + 40 * k} ${540 - 300 * k} ${800 - 210 * k} ${540 - 140 * k} ${800 - 210 * k} C${540 - 50 * k} ${800 - 210 * k} 540 ${800 - 140 * k} 540 ${800 - 100 * k} C540 ${800 - 140 * k} ${540 + 50 * k} ${800 - 210 * k} ${540 + 140 * k} ${800 - 210 * k} C${540 + 300 * k} ${800 - 210 * k} ${540 + 330 * k} ${800 + 40 * k} 540 ${800 + 250 * k}Z`;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 42%, #c21f4e, #2b0416)'}}><Rays c="#ffffff14" y={42} />
    {Array.from({length: 12}, (_, i) => <svg key={i} viewBox="-330 -260 660 560" width={50 + random(`hs${i}`) * 90} style={{position: 'absolute', left: random(`hx${i}`) * 1000, top: ((random(`hy${i}`) * 2000 - fr * (4 + i % 4 * 2)) % 2000 + 2000) % 2000 - 60, opacity: 0.4}}><path d={HEART} fill="#ff7c9c" /></svg>)}
    <Svg style={{filter: 'drop-shadow(0 40px 60px #0009)'}}><path d={P2(s * 1.1)} fill={PAPER} /></Svg>
    <AbsoluteFill style={{clipPath: `path('${P2(s)}')`}}><Clip id="V_heart" style={{transform: `translateY(-3%) scale(${1.08 + fr * 0.0015})`}} /></AbsoluteFill>
    <Svg style={{filter: 'drop-shadow(0 20px 30px #0009)'}}><g transform={`translate(540 1330) scale(${1.25 * pop(fr - 12, 9, 200)}) rotate(${fr > 24 && fr < 40 ? Math.sin(fr * 1.8) * 7 : 0})`}><path d="M-62 -30 V-90 A62 62 0 0 1 62 -90 V-30" fill="none" stroke="#e9e4f0" strokeWidth={28} transform={`rotate(${op * 28} 62 -30) translate(0 ${-op * 26})`} /><rect x={-110} y={-40} width={220} height={180} rx={30} fill={GOLD} stroke="#b57f12" strokeWidth={8} /><circle cy={38} r={24} fill={INK} /><rect x={-10} y={42} width={20} height={56} rx={8} fill={INK} /></g></Svg>
    <Tag t="SHAXSIY HAYOT" at={5} to={len + 8} y={1560} size={76} bg={PAPER} color={RED} rot={-2} />
  </AbsoluteFill>;
};

/** 1:01.7 Oddiy qishloq yigiti: chizilgan qishloq, do‘ppili yigit, gul */
export const Village: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 3, 13, 130); const bob = Math.sin(fr / 5) * 8; const gul = pop(fr - f(0.85), 8, 200);
  const Hill = (y: number, c: string, sp: number, a: number) => <path d={`M-200 1920 V${y} ` + Array.from({length: 8}, (_, i) => `q100 ${i % 2 ? a : -a} 200 0`).join(' ') + ' V1920Z'} fill={c} transform={`translate(${-fr * sp} 0)`} />;
  const Home = (x: number, y: number, k: number) => <g transform={`translate(${x} ${y}) scale(${k})`}><rect x={-120} y={-110} width={240} height={150} fill="#d9a66b" /><path d="M-150 -106 L0 -200 L150 -106Z" fill="#8a4a2c" /><rect x={-24} y={-52} width={52} height={92} fill="#5b3220" /><rect x={-96} y={-66} width={48} height={48} fill="#ffe7a0" /><rect x={54} y={-66} width={48} height={48} fill="#ffe7a0" /></g>;
  return <AbsoluteFill style={{background: 'linear-gradient(#ff9d5c, #ffd98a 46%)'}}><Rays c="#fff4c044" y={34} sp={0.2} />
    <Svg style={{transform: `scale(${1.05 + fr * 0.0014})`}}><circle cx={760} cy={620 - fr * 0.7} r={190} fill="#fff3c4" />
      <path d="M-50 960 L220 640 L420 850 L660 560 L900 830 L1130 660 V1100 H-50Z" fill="#a86a8c" /><path d="M220 640 L290 715 L205 740 L160 710Z M660 560 L735 645 L650 680 L596 640Z" fill="#fff" />
      {Hill(1010, '#6d9b52', 0.8, 60)}{Home(190, 1050, 1)}{Home(900, 1085, 1.15)}{Home(560, 1010, 0.7)}
      {[60, 340, 720, 1030].map((x, i) => <g key={i} transform={`translate(${x} ${1080 + (i % 2) * 30}) rotate(${Math.sin(fr / 9 + i) * 2})`}><rect x={-7} y={-60} width={14} height={70} fill="#5a3a22" /><ellipse cy={-190} rx={36} ry={150} fill="#3f7a3c" /></g>)}
      {Hill(1210, '#4d8441', 2, 40)}
      <g transform={`translate(540 ${1130 + (1 - s) * 1000 + bob})`}>
        <path d="M-290 800 C-300 330 -190 250 -90 215 H90 C190 250 300 330 290 800Z" fill="#f4efe4" /><path d="M-60 210 L0 330 L60 210Z" fill="#d79a6b" /><path d="M0 330 V800" stroke="#cfc7b6" strokeWidth={8} /><path d="M-60 205 L-8 340 L-60 420 L-110 230Z M60 205 L8 340 L60 420 L110 230Z" fill="#e3dccb" />
        <rect x={-62} y={120} width={124} height={130} rx={50} fill="#d79a6b" /><ellipse cx={0} cy={10} rx={142} ry={172} fill="#e9b185" /><ellipse cx={-144} cy={22} rx={26} ry={40} fill="#e0a276" /><ellipse cx={144} cy={22} rx={26} ry={40} fill="#e0a276" />
        <path d="M-146 -20 C-152 -130 -100 -150 0 -150 C100 -150 152 -130 146 -20 C126 -76 -126 -76 -146 -20Z" fill="#231712" />
        <path d="M-150 -84 L-128 -214 Q0 -262 128 -214 L150 -84 Q0 -132 -150 -84Z" fill="#17161f" /><path d="M-150 -84 Q0 -132 150 -84 L146 -110 Q0 -156 -146 -110Z" fill="#fff" />{[-84, 0, 84].map((x) => <path key={x} d={`M${x} ${-150 - (x ? 0 : 8)} q-26 -28 -6 -56 q34 12 6 56z`} fill="#fff" />)}
        {fr % 44 > 40 ? <path d="M-74 4 H-34 M34 4 H74" stroke="#231712" strokeWidth={9} /> : <><ellipse cx={-54} cy={4} rx={14} ry={19} fill="#231712" /><ellipse cx={54} cy={4} rx={14} ry={19} fill="#231712" /><circle cx={-49} cy={-3} r={5} fill="#fff" /><circle cx={59} cy={-3} r={5} fill="#fff" /></>}
        <path d="M-84 -38 q30 -18 58 -4 M84 -38 q-30 -18 -58 -4" stroke="#231712" strokeWidth={13} fill="none" strokeLinecap="round" /><path d="M0 14 q-16 40 6 46" stroke="#b97b50" strokeWidth={8} fill="none" strokeLinecap="round" /><path d="M-58 88 Q0 146 58 88 Q0 108 -58 88Z" fill="#fff" stroke="#8b3c2c" strokeWidth={6} />
        <g transform={`translate(250 250) scale(${gul}) rotate(12)`}><path d="M0 230 V20 M0 230 L-60 40 M0 230 L62 40" stroke="#2d6b33" strokeWidth={13} />{[[0, 0], [-66, 20], [68, 22], [-34, -52], [38, -54]].map(([x, y], i) => <g key={i}><circle cx={x} cy={y} r={42} fill={RED} /><path d={`M${x - 18} ${y} a18 18 0 1 1 18 18`} fill="none" stroke="#9d1530" strokeWidth={8} /></g>)}</g>
      </g>
    </Svg>
    <Slam t="QISHLOQ YIGITI" at={f(0.3)} to={len + 8} y={330} size={230} color={INK} shadow={false} step={0.5} />
    <Tag t="HAM BO‘LADI" at={f(1.15)} to={len + 8} y={590} size={70} bg={RED} color="#fff" rot={-2} />
  </AbsoluteFill>;
};

/** 1:05.1 Tarozi: pul yengil, yurak og‘ir */
export const Scales: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const k = pop(fr - f(0.95), 7, 90); const a = L(fr, 0, 12, 0, -14) + k * 30; const r = (a * Math.PI) / 180; const lx = 540 - Math.cos(r) * 330, ly = 690 - Math.sin(r) * 330, rx = 540 + Math.cos(r) * 330, ry = 690 + Math.sin(r) * 330;
  const Pan = (x: number, y: number, c: React.ReactNode) => <g transform={`translate(${x} ${y})`}><path d="M0 0 L-135 330 M0 0 L135 330" stroke="#e8c777" strokeWidth={7} /><g transform="translate(0 330)">{c}</g><path d="M-170 330 A170 74 0 0 0 170 330Z" fill="#b57f12" stroke="#ffe6a0" strokeWidth={5} /></g>;
  return <AbsoluteFill style={{background: INK}}><Clip id="V_scales" style={{filter: 'blur(7px) brightness(.5)', transform: `scale(${1.15 + fr * 0.001})`}} /><AbsoluteFill style={{background: 'linear-gradient(#0f3a2a99,#071410e6)'}} />
    {Array.from({length: 14}, (_, i) => {const y = ((random(`my${i}`) * 2100 + fr * (13 + (i % 5) * 4)) % 2200) - 150; return <div key={i} style={{position: 'absolute', left: random(`mx${i}`) * 1060 - 60, top: y, width: 190, height: 88, background: '#7fbf86', border: '6px solid #2f7a45', borderRadius: 8, transform: `rotate(${i * 47 + fr * 5}deg) rotateX(${fr * 9 + i * 40}deg)`, opacity: L(fr, f(0.9), f(1.3), 0.85, 0.15), textAlign: 'center', ...font(62, '#1f5c33')}}>$</div>;})}
    <Svg style={{transform: `scale(${1.08 - fr * 0.0008})`, filter: 'drop-shadow(0 26px 40px #000a)'}}><path d="M526 670 H554 L568 1430 H512Z" fill="#d8a63a" /><path d="M330 1470 Q540 1370 750 1470 V1500 H330Z" fill="#d8a63a" /><g transform={`rotate(${a} 540 690)`}><rect x={200} y={676} width={680} height={28} rx={14} fill="#f0c65a" /></g><circle cx={540} cy={690} r={42} fill="#fff1c9" stroke="#b57f12" strokeWidth={8} />
      {Pan(lx, ly, <g>{[0, 1, 2, 3].map((i) => <g key={i} transform={`translate(${(i % 2) * 14 - 8} ${-36 - i * 46})`}><rect x={-105} width={210} height={42} rx={6} fill="#6fb87a" stroke="#2f7a45" strokeWidth={5} /><rect x={-22} width={44} height={42} fill="#f2e6c0" /></g>)}</g>)}
      {Pan(rx, ry, <g transform={`translate(0 -120) scale(${0.52 + 0.04 * Math.sin(fr / 3)})`}><path d={HEART} fill={RED} stroke="#fff" strokeWidth={14} /></g>)}
    </Svg>
    <Slam t="GAP FAQAT" at={2} to={len + 8} y={300} size={170} step={0.4} /><Slam t="PULDA EMAS" at={f(0.85)} to={len + 8} y={1530} size={240} color={GOLD} from="big" step={0.4} />
  </AbsoluteFill>;
};

/** 1:08.8 Shon-shuhrat xiyoboni: bo‘sh yulduz uning ismini kutmoqda */
export const Walk: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const nm = 'LUIZA RASULOVA'; const t0 = f(0.62); const q = pop(fr - f(2.0), 8, 210);
  const tile = 'repeating-linear-gradient(0deg,#0000 0 296px,#0008 296px 304px),repeating-linear-gradient(90deg,#0000 0 296px,#0008 296px 304px)';
  return <AbsoluteFill style={{background: '#17161d'}}>
    <div style={{position: 'absolute', inset: -500, background: `${tile}, radial-gradient(#3b3946,#1d1c24)`, transform: `perspective(1300px) rotateX(${L(fr, 0, 26, 52, 20)}deg) translateY(${L(fr, 0, 26, 260, 0)}px)`}}>
      {Array.from({length: 240}, (_, i) => <div key={i} style={{position: 'absolute', left: `${random(`gx${i}`) * 100}%`, top: `${random(`gy${i}`) * 100}%`, width: 5, height: 5, borderRadius: 3, background: '#d9d4e6', opacity: 0.2 + 0.5 * Math.abs(Math.sin(fr / 6 + i))}} />)}
      <svg viewBox="-540 -960 1080 1920" style={{position: 'absolute', left: 500, top: 500, width: 1080, height: 1920, overflow: 'visible'}}>
        <g transform={`translate(0 -90) rotate(${L(fr, 0, 24, -24, 0)}) scale(${L(fr, 0, 20, 0.75, 1) + fr * 0.0007})`} style={{filter: 'drop-shadow(0 0 40px #ffb52e88)'}}>
          <path d={starPath(590, 0.5)} fill="#c98a1b" /><path d={starPath(552, 0.5)} fill="#e4576d" /><path d={starPath(552, 0.5)} fill="none" stroke="#ffe39a" strokeWidth={9} />
          <text y={-44} textAnchor="middle" fontFamily="Montserrat" fontWeight={900} fontSize={64} letterSpacing={1} fill="#fff1c4">{nm.slice(0, Math.max(0, Math.floor((fr - t0 + 8) * 0.8)))}</text>
          <g transform="translate(0 110)"><circle r={92} fill="none" stroke="#ffe39a" strokeWidth={12} /><rect x={-46} y={-30} width={64} height={60} rx={8} fill="#ffe39a" /><path d="M22 -12 L52 -32 V32 L22 12Z" fill="#ffe39a" /><circle cx={-30} cy={-46} r={16} fill="#ffe39a" /><circle cx={4} cy={-46} r={16} fill="#ffe39a" /></g>
        </g>
      </svg>
    </div>
    <AbsoluteFill style={{background: `radial-gradient(52% 34% at ${50 + Math.sin(fr / 11) * 12}% 44%, transparent, #07060ca0)`}} />
    <Slam t="O‘Z O‘RNINI TOPADIMI?" at={f(1.95)} to={len + 8} y={250} size={170} color={PAPER} step={0.35} />
    <div style={{position: 'absolute', left: 90, right: 90, top: 1440, display: 'flex', gap: 40, transform: `translateY(${(1 - q) * 800}px)`}}>{[['HA', '#23b06b'], ['YO‘Q', RED]].map(([t, c], i) => <div key={t} style={{flex: 1, height: 200, borderRadius: 50, background: c, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: sh, transform: `scale(${1 + 0.05 * Math.sin(fr / 3 + i * 3.1)})`, ...font(140)}}>{t}</div>)}</div>
  </AbsoluteFill>;
};

export const Comment: React.FC<{at: number}> = ({at}) => {
  const fr = useCurrentFrame() - at; if (fr < 0) return null; const s = pop(fr + 2, 12, 200); const txt = 'Izohlarda yozing!';
  return <div style={{position: 'absolute', left: 90, right: 90, top: 1160, transform: `translateY(${(1 - s) * 260}px) scale(${0.7 + 0.3 * s})`, opacity: Math.min(1, s)}}>
    <div style={{background: '#fff', borderRadius: 60, padding: '40px 46px', display: 'flex', alignItems: 'center', gap: 30, boxShadow: '0 30px 80px rgba(0,0,0,.55)'}}><div style={{width: 96, height: 96, borderRadius: 60, background: GOLD, display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none'}}><svg viewBox="0 0 24 24" width={58}><circle cx={12} cy={8} r={4.6} fill={INK} /><path d="M2.5 22 C3 14.5 21 14.5 21.5 22Z" fill={INK} /></svg></div><div style={M9(66)}>{txt.slice(0, Math.max(0, Math.floor((fr + 1) * 1.1)))}<span style={{opacity: fr % 10 < 6 ? 1 : 0, color: RED}}>|</span></div></div>
    <svg viewBox="0 0 100 130" width={130} style={{display: 'block', margin: '26px auto 0', transform: `translateY(${Math.sin(fr / 2.6) * 18}px)`}}><path d="M50 8 V104 M14 70 L50 110 L86 70" stroke={GOLD} strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
  </div>;
};
