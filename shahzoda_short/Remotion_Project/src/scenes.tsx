/** Shahzoda Short: har bir gap uchun alohida sahna. Motiv: radio (yangilikni radiodan eshitadi → oxirida strelka HA / YO‘Q orasida). */
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import world from './data/world.json';
import {Clip, GOLD, INK, Matte, Odo, PAPER, RED, Shade, Slam, Tag, camera, cl, ease, easeIn, f, pop} from './fx';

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

const hand = (s: number, c = INK): React.CSSProperties => ({fontFamily: 'Caveat', fontWeight: 700, fontSize: s, lineHeight: 1, color: c, whiteSpace: 'nowrap'});
const ABS: React.CSSProperties = {position: 'absolute'};
const land = feature(world as any, (world as any).objects.countries) as any;
const by = (n: string) => land.features.find((g: any) => g.properties.name === n);
const uz = by('Uzbekistan');

/** Radio shkalasi: strelka suriladigan tasma */
export const Scale: React.FC<{k: number; w?: number; h?: number; glow?: number}> = ({k, w = 940, h = 210, glow = 1}) => (
  <svg viewBox="0 0 940 210" width={w} height={h} style={{display: 'block', overflow: 'visible'}}>
    <rect x={0} y={0} width={940} height={210} rx={26} fill="#1a0f06" stroke="#d9a04a" strokeWidth={8} />
    <rect x={10} y={10} width={920} height={190} rx={18} fill="#ffb52e" opacity={0.22 + 0.62 * glow} />
    {Array.from({length: 41}, (_, i) => <rect key={i} x={48 + i * 21} y={118 - (i % 4 ? 0 : 22)} width={4} height={i % 4 ? 34 : 56} fill="#2a1406" />)}
    {[88, 92, 96, 100, 104, 108].map((n, i) => <text key={n} x={50 + i * 168} y={82} textAnchor="middle" fontFamily="Anton" fontSize={48} fill="#2a1406">{n}</text>)}
    <rect x={44 + 840 * k} y={8} width={12} height={194} fill={RED} style={{filter: `drop-shadow(0 0 ${18 * glow}px ${RED})`}} />
  </svg>
);
/** Radiodan tarqaladigan to‘lqinlar */
const Rings: React.FC<{x: number; y: number; c?: string; n?: number; max?: number; sp?: number; w?: number}> = ({x, y, c = GOLD, n = 4, max = 1100, sp = 26, w = 14}) => {
  const fr = useCurrentFrame();
  return <>{Array.from({length: n}, (_, i) => {const q = ((fr * sp + (i * max) / n) % max) / max; return <circle key={i} cx={x} cy={y} r={60 + q * max} fill="none" stroke={c} strokeWidth={w * (1 - q * 0.6)} opacity={(1 - q) * 0.75} />;})}</>;
};
/** Retro radio korpusi; ichki oynada istalgan tasvir */
const Radio: React.FC<{k: number; children?: React.ReactNode}> = ({k, children}) => (
  <div style={{...ABS, left: 60, top: 330, width: 960, height: 1130, borderRadius: 70, background: 'linear-gradient(160deg,#8a4a1e,#5a2a0e 55%,#3a1706)', boxShadow: `${sh}, inset 0 6px 0 #c98a4a, inset 0 -14px 30px #0008`}}>
    <div style={{...ABS, left: 40, right: 40, top: 40, height: 730, borderRadius: 40, overflow: 'hidden', border: '10px solid #d9a04a', background: '#120a05'}}>{children}</div>
    <div style={{...ABS, left: 40, top: 800}}><Scale k={k} w={880} h={150} /></div>
    {[130, 830].map((x, i) => <div key={x} style={{...ABS, left: x - 62, top: 978, width: 124, height: 124, borderRadius: 99, background: 'radial-gradient(circle at 35% 30%,#6b6460,#17120f 70%)', border: '8px solid #d9a04a', transform: `rotate(${k * 300 * (i ? 1 : -1)}deg)`}}><div style={{...ABS, left: 50, top: 6, width: 8, height: 34, background: GOLD}} /></div>)}
    <div style={{...ABS, left: 230, right: 230, top: 992, height: 96, background: 'repeating-linear-gradient(90deg,#1b0c04 0 12px,transparent 12px 26px)', borderRadius: 16}} />
  </div>
);

/** 0:00 Hook: radio qulog‘i buraladi, strelka to‘xtaydi, efir yoqiladi */
export const Dial: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const k = L(fr, 0, 27, 0.02, 0.71, io) + (fr > 27 ? Math.sin((fr - 27) * 1.5) * 0.02 * Math.exp(-(fr - 27) / 5) : 0); const on = fr >= 27;
  const z = 1.75 - 0.6 * ease(Math.min(1, (fr + 2) / 16)) + (on ? 0.1 * ease(Math.min(1, (fr - 27) / 9)) : 0);
  return <AbsoluteFill style={{background: INK}}>
    <Clip id="V_dial" style={{transform: `scale(${z}) rotate(${-14 + k * 20}deg)`, transformOrigin: '52% 46%', filter: `brightness(${on ? 1.25 : 0.92}) contrast(1.12) saturate(1.2)`}} />
    <AbsoluteFill style={{background: on ? 'radial-gradient(70% 50% at 50% 46%, #ffb52e55, transparent 70%)' : 'linear-gradient(to bottom,#0008,transparent 35%,transparent 55%,#000b)'}} />
    <div style={{...ABS, left: 70, top: 300 + L(fr, 0, 9, -60, 0), transform: `scale(${on ? 1 + 0.06 * Math.exp(-(fr - 27) / 4) : 1}) rotate(-2deg)`, filter: 'drop-shadow(0 30px 50px #000a)'}}><Scale k={k} glow={on ? 1 : 0.25 + 0.2 * random(`gl${fr >> 1}`)} /></div>
    <Svg style={{mixBlendMode: 'screen'}}>{on ? [0, 4, 8].map((d) => <circle key={d} cx={560} cy={880} r={Math.max(0, fr - 27 - d) * 95 + 200} fill="none" stroke={GOLD} strokeWidth={22} opacity={L(fr, 27 + d, 42 + d, 0.9, 0)} />) : null}</Svg>
    <Cut n="hp" x={600} y={L(fr, -4, 9, 720, 500) - fr * 0.8} w={on ? 860 + 40 * ease(Math.min(1, (fr - 27) / 8)) : 860} tf={`rotate(${Math.sin(fr / 9) * 1.5 + (on ? -2 : 1)}deg)`} />
    <Shade at={-6} to={len + 8} a={0.85} />
    <Slam t="RADIO" at={-7} to={len + 2} y={1230} size={420} color={GOLD} from="big" step={0.5} />
  </AbsoluteFill>;
};

/** 0:03.6 Guruh surati o‘rtasidan yirtiladi */
const ZIG = Array.from({length: 13}, (_, i) => [540 + (random(`zz${i}`) - 0.5) * 120 + (i % 2 ? 34 : -34), i * 101.4]);
export const Tear: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t = L(fr, 15, 23, 0, 1, Easing.bezier(0.3, 0, 0, 1)); const d = L(fr, 23, 60, 0, 1, io); const s = pop(fr + 3, 13);
  const pl = `polygon(0 0,${ZIG.map(([x, y]) => `${x}px ${y}px`).join(',')},0 100%)`, pr = `polygon(100% 0,${ZIG.map(([x, y]) => `${x}px ${y}px`).join(',')},100% 100%)`;
  const Half = (c: string, sd: number) => <div style={{...ABS, inset: 0, filter: 'drop-shadow(0 26px 40px #000b)', transform: `translate(${sd * (t * 46 + d * 30)}px,${t * (sd < 0 ? 24 : 0) + d * (sd < 0 ? 190 : -6)}px) rotate(${sd * (t * 4 + d * (sd < 0 ? 9 : 1))}deg)`}}><div style={{...ABS, inset: 0, clipPath: c, background: '#f6ead2'}}><div style={{...ABS, inset: 22, overflow: 'hidden'}}><Clip id="w_duo" style={{filter: sd < 0 ? 'contrast(1.1) saturate(1.3) brightness(1.15)' : 'grayscale(.8) brightness(.9)'}} /></div></div></div>;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 40%, #a31224, #2a040b)'}}>
    <Rays c="#ff3b3b44" y={42} sp={0.7} />
    <div style={{...ABS, left: 0, top: 210, width: 1080, height: 1216, transform: `scale(${0.84 * s}) rotate(${(1 - s) * 12 - 2}deg)`}}>{Half(pr, 1)}{Half(pl, -1)}</div>
    {fr >= 15 ? <Svg>{Array.from({length: 16}, (_, i) => {const q = fr - 15; const a = random(`ta${i}`) * 6.28, v = 9 + random(`tv${i}`) * 26; return <rect key={i} x={540 + Math.cos(a) * v * q} y={820 + Math.sin(a) * v * q + q * q * 0.9} width={22} height={16} fill="#f6ead2" transform={`rotate(${q * 20 + i * 30} ${540 + Math.cos(a) * v * q} ${820 + Math.sin(a) * v * q})`} />;})}</Svg> : null}
    <Shade at={0} to={len + 8} />
    <Slam t="GURUHNI" at={14} to={len + 8} y={1270} size={230} step={0.5} /><Slam t="TARK ETGAN?!" at={30} to={len + 8} y={1535} size={250} color={GOLD} from="big" step={0.4} />
  </AbsoluteFill>;
};

/** 0:07.2 O‘zi bexabar: ovoz yo‘qoladi, atrofda savollar */
export const Mute: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: INK}}>
    <Clip id="V_mute" style={{transform: `scale(${1.08 + fr * 0.0022})`, filter: `saturate(${L(fr, 0, 20, 1, 0.15)}) brightness(${L(fr, 0, 24, 1, 0.72)})`}} />
    <AbsoluteFill style={{background: 'radial-gradient(52% 40% at 46% 36%, transparent 40%, #06040dcc 100%)'}} />
    {Array.from({length: 11}, (_, i) => {const a = (i / 11) * 6.28 + fr * 0.016; const s = pop(fr - 4 - i * 2.4, 10); const z = Math.sin(a); return <div key={i} style={{...ABS, left: 500 + Math.cos(a) * 455 - 50, top: 690 + Math.sin(a) * 560 - 90, ...font(130 + 60 * (z + 1)), color: i % 3 ? PAPER : RED, opacity: 0.9 * Math.min(1, s), transform: `scale(${s}) rotate(${Math.sin(fr / 9 + i) * 16}deg)`, textShadow: '0 0 40px #000'}}>?</div>;})}
    <Shade at={0} to={len + 8} /><Slam t="O‘ZI ESA" at={2} to={len + 8} y={1290} size={150} step={0.6} /><Slam t="BEXABAR" at={f(0.9)} to={len + 8} y={1450} size={320} color={RED} from="big" step={0.5} />
  </AbsoluteFill>;
};

/** 0:09.5 Taxtacha harflari aylanib, sahna ismi asl ismga almashadi */
const AB = 'ABDEFGHIJKLMNOPQRSTUVXYZ';
const Flap: React.FC<{t: string; old?: string; at: number; y: number; s: number; c?: string}> = ({t, old = '', at, y, s, c = PAPER}) => {
  const fr = useCurrentFrame(); const n = Math.max(t.length, old.length); const W = s * 0.62;
  return <div style={{...ABS, left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', gap: s * 0.055}}>{Array.from({length: n}, (_, i) => {
    const st = at + 8 + i * 1.7; const run = fr >= at && fr < st; const ch = fr < at ? old[i] || '' : run ? AB[Math.floor(random(`fl${i}${fr >> 1}${t}`) * 24)] : t[i] || ''; const fl = run ? Math.abs(((fr % 2) - 0.5) * 2) : 1;
    if (!ch && !run) return null;
    return <div key={i} style={{width: W, height: s * 1.18, borderRadius: 12, background: 'linear-gradient(#24222c 49%,#050508 49% 51%,#17151d 51%)', boxShadow: '0 16px 30px #000a, inset 0 2px 0 #fff3', display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden'}}><span style={{...font(s * 0.92, c), transform: `scaleY(${run ? 0.55 + 0.4 * fl : 1})`}}>{ch}</span></div>;
  })}</div>;
};
export const NameFlap: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const B = f(1.36);
  return <AbsoluteFill style={{background: INK}}>
    <Clip id="V_flap" style={{transform: `scale(${1.06 + fr * 0.0016 + 0.07 * Math.exp(-Math.max(0, fr - B) / 6) * (fr >= B ? 1 : 0)}) translateY(-4%)`, filter: 'brightness(1.12)'}} />
    <Shade at={0} to={len + 8} a={0.85} />
    <Flap t="ZILOLA" old="SHAHZODA" at={B} y={1180} s={172} c={fr >= B ? GOLD : PAPER} />
    <div style={{opacity: fr >= f(1.62) ? 1 : 0}}><Flap t="MUSAYEVA" at={f(1.62)} y={1405} s={156} /></div>
    <Tag t="SAHNADAGI ISMI" at={3} to={B} y={1440} size={54} /><Tag t="ASL ISMI" at={B + 2} to={len + 8} y={1066} size={54} bg={RED} color="#fff" />
  </AbsoluteFill>;
};

/** 0:12.3 1979 odometri va taqvim 28-iyulgacha */
export const Born: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const t0 = f(2.05); const d = Math.min(28, Math.max(1, Math.floor(L(fr, t0, t0 + 17, 1, 28.2, Easing.linear)))); const fl = fr >= t0 && d < 28; const s = pop(fr - f(1.75), 12, 170); const hit = pop(fr - t0 - 17, 7, 260);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 35%, #1fa99b, #06333a 75%)'}}>
    <Rays c="#fff6e62e" y={30} sp={0.35} /><Bokeh n={16} v={2} />
    <div style={{...ABS, left: 90, top: 470, width: 900, height: 420, opacity: 0.25}}>{[0, 1, 2].map((i) => <div key={i} style={{...ABS, left: 300 * i + (150 - 130), top: 40, width: 260, height: 260, borderRadius: 200, border: '4px dashed #fff', transform: `rotate(${fr * (i % 2 ? 2 : -2)}deg)`}} />)}</div>
    <Odo n="1979" at={f(0.42)} to={len + 8} y={250} size={470} color={GOLD} dur={24} />
    <div style={{...ABS, left: 210, top: 880 + (1 - s) * 900, width: 660, height: 720, transform: `rotate(${-3 + (1 - s) * 16}deg) scale(${fr > t0 + 17 ? 0.94 + 0.06 * hit : 1})`}}>
      {[3, 2, 1].map((i) => <div key={i} style={{...ABS, inset: 0, transform: `translate(${i * 7}px,${i * 9}px)`, background: '#e6d8bd', borderRadius: 34, boxShadow: i === 3 ? sh : undefined}} />)}
      <div style={{...ABS, inset: 0, background: PAPER, borderRadius: 34, overflow: 'hidden'}}><div style={{height: 180, background: RED, display: 'flex', alignItems: 'center', justifyContent: 'center', ...font(136, '#fff')}}>IYUL</div><div style={{textAlign: 'center', ...font(470, INK), transform: `scale(${d === 28 ? 1.25 - 0.25 * hit : 1})`, color: d === 28 ? RED : INK}}>{d}</div></div>
      {fl ? <div style={{...ABS, left: 0, right: 0, top: 180, height: 540, background: PAPER, borderRadius: '0 0 34px 34px', transformOrigin: 'top', transform: `perspective(900px) rotateX(${((fr * 60) % 120) + 20}deg)`, opacity: 0.85, boxShadow: '0 20px 40px #0006'}} /> : null}
      {[150, 490].map((x) => <div key={x} style={{...ABS, left: x, top: -36, width: 26, height: 88, borderRadius: 14, background: 'linear-gradient(#fff,#8c8c96)'}} />)}
    </div>
  </AbsoluteFill>;
};

const PinT: React.FC<{p: number[]; t: string; at: number; an?: 'start' | 'end' | 'middle'; z?: number; dx?: number; dy?: number}> = ({p, t, at, an = 'middle', z = 1, dx = 0, dy = 96}) => {const fr = useCurrentFrame(); const s = pop(fr - at, 9); const q = (fr * 3) % 54; return fr < at ? null : <g transform={`translate(${p[0]} ${p[1]}) scale(${(t ? 1 : 1.9) / z})`}><circle r={20 + q} fill="none" stroke={RED} strokeWidth={6} opacity={1 - q / 54} /><g transform={`scale(${s})`}><path d="M0 0 C-50 -58 -38 -116 0 -116 C38 -116 50 -58 0 0Z" fill={RED} stroke="#fff" strokeWidth={6} /><circle cy={-73} r={16} fill="#fff" /><text x={dx} y={dy} textAnchor={an} fontFamily="Anton" fontSize={92} fill={PAPER} stroke="#06243c" strokeWidth={14} paintOrder="stroke">{t}</text></g></g>;};

/** 0:15.9 O‘zbekiston xaritasidan Farg‘onaga sho‘ng‘ish */
export const Fergana: React.FC<P> = () => {
  const fr = useCurrentFrame(); const pr = geoMercator().fitExtent([[40, 480], [1040, 1180]], uz); const p = geoPath(pr); const A = pr([71.78, 40.38])!; const k = L(fr, 3, 27, 0, 1, io); const z = 1 + 1.9 * k;
  return <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 45%, #1f7f8e, #062b38)'}}>
    <Svg style={{transform: `perspective(1600px) rotateX(${18 * k}deg)`}}><g transform={`translate(${540 * k + A[0] * (1 - k)} ${860 * k + A[1] * (1 - k)}) scale(${z}) translate(${-A[0]} ${-A[1]})`}>
      {land.features.filter((g: any) => ['Kazakhstan', 'Kyrgyzstan', 'Tajikistan', 'Turkmenistan', 'Afghanistan'].includes(g.properties.name)).map((g: any) => <path key={g.properties.name} d={p(g) || ''} fill="#0d4a58" stroke="#2f8fa0" strokeWidth={2} />)}
      <path d={p(uz) || ''} fill="#000" opacity={0.35} transform="translate(0 16)" /><path d={p(uz) || ''} fill={GOLD} stroke="#fff3cf" strokeWidth={4} />
      {[0, 1, 2].map((i) => <circle key={i} cx={A[0]} cy={A[1]} r={L(fr, 14 + i * 4, 34 + i * 4, 0, 120)} fill="none" stroke="#fff" strokeWidth={4} opacity={L(fr, 14 + i * 4, 34 + i * 4, 0.9, 0)} />)}
      <PinT p={A} t="" at={12} z={z} />
    </g></Svg>
    <Slam t="FARG‘ONA" at={14} to={60} y={1260} size={320} color={PAPER} from="big" step={0.5} />
  </AbsoluteFill>;
};

/** 0:17.4 Bitta shamli tort: «bir yoshga to‘lar-to‘lmas» */
export const Cake: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr + 2, 11, 150); const fx = Math.sin(fr * 0.9) * 7 + (random(`fk${fr >> 1}`) - 0.5) * 10; const bl = L(fr, f(1.55), f(2.1), 0, 1); const o = 1 - L(fr, f(1.95), f(2.15), 0, 1);
  return <AbsoluteFill style={{background: 'radial-gradient(70% 50% at 50% 38%, #ff9c7a, #b8324f 60%, #4a0f2e)'}}>
    <Bokeh n={22} v={2.4} c="#ffe2a0aa" />
    <Svg style={{transform: `scale(${0.7 + 0.3 * s}) translateY(${(1 - s) * 300}px)`, transformOrigin: '50% 60%'}}>
      <ellipse cx={540} cy={1215} rx={440} ry={54} fill="#0004" /><ellipse cx={540} cy={1180} rx={420} ry={50} fill="#fff6e6" />
      <path d="M200 900 V1150 Q540 1230 880 1150 V900Z" fill="#fff1da" /><path d="M200 1010 Q540 1085 880 1010 V1060 Q540 1135 200 1060Z" fill={RED} />
      <ellipse cx={540} cy={900} rx={340} ry={70} fill="#ff7f9c" /><path d="M200 900 Q210 1010 250 960 Q280 920 310 985 Q345 1050 380 975 Q410 930 450 1005 Q490 1060 530 985 Q570 930 610 1005 Q650 1050 690 975 Q730 920 770 985 Q810 1030 840 950 Q870 960 880 900Z" fill="#ff7f9c" />
      {[270, 380, 700, 810].map((x, i) => <circle key={x} cx={x} cy={885 + (i % 3) * 14} r={24} fill={i % 2 ? GOLD : '#fff'} />)}
      <g transform="translate(540 870)"><path d="M-58 0 V-250 L-96 -222 V-292 L-34 -340 H34 V0Z" fill={GOLD} stroke="#fff3cf" strokeWidth={10} /><path d="M-58 -60 L34 -110 M-58 -140 L34 -190 M-58 -220 L34 -270" stroke="#e2702a" strokeWidth={16} /><path d="M0 -340 V-372" stroke="#3a1706" strokeWidth={8} />
        <g transform={`translate(0 -370) scale(${o}) skewX(${-bl * 46 + fx})`} opacity={o}><circle cy={-70} r={170} fill="#ffd36a" opacity={0.28} style={{filter: 'blur(20px)'}} /><path d="M0 8 C-58 -30 -34 -96 0 -160 C34 -96 58 -30 0 8Z" fill="#ff8a1f" /><path d="M0 2 C-28 -20 -18 -56 0 -92 C18 -56 28 -20 0 2Z" fill="#fff3b0" /></g></g>
    </Svg>
    <Slam t="1 YOSH" at={f(0.72)} to={len + 8} y={1290} size={260} step={0.6} /><Tag t="TO‘LAR-TO‘LMAS" at={f(1.45)} to={len + 8} y={1590} size={66} rot={-2} />
  </AbsoluteFill>;
};

/** 0:19.7 Chamadon yig‘iladi: otasining ishi */
export const Suitcase: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const lid = L(fr, 24, 31, 0, 1, easeIn); const jump = fr > 31 ? Math.exp(-(fr - 31) / 4) * 26 : 0;
  const it: [number, number, React.ReactNode][] = [[330, 0, <g key="a"><rect x={-100} y={-70} width={200} height={140} rx={12} fill="#2f6fdb" /><rect x={-84} y={-54} width={168} height={108} fill="#fff" opacity={0.25} /><text textAnchor="middle" y={28} fontFamily="Anton" fontSize={84} fill="#fff">ISH</text></g>], [560, 5, <g key="b"><path d="M-110 30 Q0 62 110 30 L66 14 Q60 -70 0 -70 Q-60 -70 -66 14Z" fill="#4a3324" /><path d="M-66 14 Q0 34 66 14 L64 -8 Q0 12 -64 -8Z" fill={RED} /></g>], [770, 10, <g key="c"><rect x={-44} y={-60} width={88} height={140} rx={30} fill="#fff" opacity={0.95} /><rect x={-44} y={0} width={88} height={80} rx={26} fill="#ffe9c0" /><rect x={-34} y={-92} width={68} height={36} rx={10} fill={RED} /><path d="M-20 -92 Q0 -150 20 -92Z" fill="#ffc28a" /></g>]];
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 42%, #f2c26b, #b5651d 78%)'}}><Rays c="#fff6e640" y={50} sp={0.5} />
    <Svg style={{transform: `translateY(${-jump}px) scale(${1 + fr * 0.001})`}}>
      <ellipse cx={540} cy={1220} rx={430} ry={40} fill="#0004" />
      <g transform={`translate(0 ${lid * 0})`}><path d={`M150 820 L${190} ${820 - 420 * (1 - lid)} H${890} L930 820Z`} fill="#6b2f16" stroke="#3a1706" strokeWidth={10} opacity={lid < 0.98 ? 1 : 0} /></g>
      {it.map(([x, d, n], i) => {const y = L(fr, d, d + 11, -200, 790, Easing.bezier(0.5, 0, 0.9, 0.6)); return fr < 31 ? <g key={i} transform={`translate(${x} ${y}) rotate(${(1 - L(fr, d, d + 11, 0, 1)) * 120 - 8 + i * 8}) scale(1.25)`}>{n}</g> : null;})}
      <rect x={140} y={lid > 0.98 ? 700 : 820} width={800} height={lid > 0.98 ? 510 : 390} rx={44} fill="#8a3f1d" stroke="#3a1706" strokeWidth={12} />
      {[250, 760].map((x) => <rect key={x} x={x} y={lid > 0.98 ? 700 : 820} width={70} height={lid > 0.98 ? 510 : 390} fill="#5a2a0e" />)}{[285, 795].map((x) => <rect key={x} x={x - 48} y={900} width={96} height={76} rx={12} fill={GOLD} stroke="#3a1706" strokeWidth={8} />)}
      <path d={`M430 ${lid > 0.98 ? 700 : 826} V${lid > 0.98 ? 640 : 880} H650 V${lid > 0.98 ? 700 : 826}`} fill="none" stroke="#3a1706" strokeWidth={34} strokeLinejoin="round" />
    </Svg>
    <Slam t="OTASINING ISHI" at={2} to={len + 8} y={1330} size={230} color={INK} shadow={false} step={0.4} />
  </AbsoluteFill>;
};

/** 0:21 Parvoz: Farg‘ona → Moskva */
export const Route: React.FC<P> = () => {
  const fr = useCurrentFrame(); const pr = geoMercator().center([55, 49]).scale(1180).translate([540, 800]); const p = geoPath(pr);
  const A = pr([71.78, 40.38])!, B = pr([37.62, 55.75])!; const k = L(fr, 5, 36, 0, 1, io); const C = [(A[0] + B[0]) / 2 + 60, Math.min(A[1], B[1]) - 150];
  const q = (t: number) => [(1 - t) ** 2 * A[0] + 2 * t * (1 - t) * C[0] + t * t * B[0], (1 - t) ** 2 * A[1] + 2 * t * (1 - t) * C[1] + t * t * B[1]]; const [x, y] = q(k), [x2, y2] = q(Math.min(1, k + 0.02)), [x0, y0] = q(Math.max(0, k - 0.02));
  const pts = Array.from({length: 40}, (_, i) => q((i / 39) * k).map((v) => v.toFixed(1)).join(',')).join(' ');
  return <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 40%, #1f7fae, #06243c)'}}>
    <AbsoluteFill style={{transform: `scale(${L(fr, 0, 14, 1.45, 1.05) + fr * 0.001})`}}><Svg>
      <g transform="translate(0 14)">{land.features.map((g: any, i: number) => <path key={i} d={p(g) || ''} fill="#8b7440" />)}</g>{land.features.map((g: any, i: number) => <path key={i} d={p(g) || ''} fill={g === uz ? GOLD : '#ecd9a8'} stroke="#c9b27a" strokeWidth={2} />)}
      <polyline points={pts} fill="none" stroke="#0005" strokeWidth={16} transform="translate(0 30)" /><polyline points={pts} fill="none" stroke={RED} strokeWidth={13} strokeDasharray="26 18" />
      <PinT p={A} t="FARG‘ONA" at={0} an="end" dx={70} /><PinT p={B} t="MOSKVA" at={33} an="start" dx={-70} dy={104} />
      {k < 0.995 ? <Plane x={x} y={y} a={(Math.atan2(y2 - y0, x2 - x0) * 180) / Math.PI} s={2.6} /> : null}
    </Svg></AbsoluteFill>
    <Slam t="MOSKVAGA" at={f(0.55)} to={80} y={1330} size={300} color={GOLD} from="big" step={0.4} />
  </AbsoluteFill>;
};

/** 0:22.9 Yetti yil: qor va to‘ladigan halqa */
export const Seven: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const n = Math.min(7, Math.max(1, Math.floor(L(fr, 8, 40, 1, 7.02, Easing.linear)))); const lp = pop(fr - 8 - ((n - 1) * 32) / 6, 9, 300);
  return <AbsoluteFill style={{background: INK}}><Clip id="V_seven" style={{transform: `scale(${1.05 + fr * 0.0014})`, filter: 'sepia(.35) contrast(1.05)'}} /><AbsoluteFill style={{background: 'linear-gradient(#08142a55,#08142a11 35%,#08142add 85%)'}} />
    {Array.from({length: 60}, (_, i) => {const z = random(`qz${i}`); return <div key={i} style={{...ABS, left: random(`qx${i}`) * 1080 + Math.sin(fr / 18 + i) * 30, top: (random(`qy${i}`) * 2000 + fr * (5 + z * 13)) % 2000 - 40, width: 6 + z * 16, height: 6 + z * 16, borderRadius: 20, background: '#fff', opacity: 0.45 + z * 0.5, filter: z > 0.75 ? 'blur(3px)' : undefined}} />;})}
    <Svg><g transform="translate(540 1240)">{Array.from({length: 7}, (_, i) => {const a0 = -90 + i * (360 / 7) + 4, a1 = a0 + 360 / 7 - 8, r = 290; const P2 = (a: number) => `${Math.cos((a * Math.PI) / 180) * r} ${Math.sin((a * Math.PI) / 180) * r}`; return <path key={i} d={`M${P2(a0)} A${r} ${r} 0 0 1 ${P2(a1)}`} fill="none" stroke={i < n ? GOLD : '#ffffff44'} strokeWidth={34} strokeLinecap="round" />;})}<circle r={255} fill="#0b1630cc" /></g></Svg>
    <div style={{...ABS, left: 0, right: 0, top: 1000, textAlign: 'center', ...font(390, PAPER), transform: `scale(${1.3 - 0.3 * lp})`}}>{n}</div><Slam t="YIL" at={f(1.2)} to={len + 8} y={1545} size={190} color={GOLD} />
  </AbsoluteFill>;
};

/** 0:29.9 Rus tilida gaplashadi: suhbat pufakchalari */
export const Lang: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const B = (t: string, at: number, x: number, y: number, s: number, bg: string, c: string, l: boolean) => {const k = pop(fr - at, 10); return fr < at ? null : <div style={{...ABS, left: l ? x : undefined, right: l ? undefined : x, top: y, transform: `scale(${k}) rotate(${Math.sin((fr + at) / 12) * 1.6}deg)`, transformOrigin: l ? '10% 100%' : '90% 100%', background: bg, borderRadius: 54, borderBottomLeftRadius: l ? 8 : 54, borderBottomRightRadius: l ? 54 : 8, padding: '20px 44px 26px', boxShadow: sh, ...M9(s, c)}}>{t}</div>;};
  return <AbsoluteFill style={{background: INK}}><Clip id="V_lang" style={{transform: `scale(${1.1 + fr * 0.0014})`}} /><Shade at={0} to={len + 8} />
    {B('Привет!', 1, 50, 200, 104, RED, '#fff', true)}{B('Как дела?', 13, 50, 890, 88, '#fff', INK, false)}{B('Очень хорошо!', 27, 50, 1130, 76, GOLD, INK, true)}
    <Slam t="RUS TILIDA" at={f(0.62)} to={len + 8} y={1390} size={290} step={0.45} />
  </AbsoluteFill>;
};
export const Says: React.FC<P> = ({len}) => {const fr = useCurrentFrame(); const s = pop(fr, 9); return <AbsoluteFill style={{background: INK}}><Clip id="V_says" style={{transform: `scale(${1.5 + fr * 0.003})`, transformOrigin: '60% 28%'}} /><Shade at={0} to={len + 8} /><div style={{...ABS, left: 60, top: 190, fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 520, lineHeight: 1, color: GOLD, transform: `scale(${s})`, textShadow: '0 20px 50px #0008'}}>“</div><Tag t="UNING AYTISHICHA" at={2} to={len + 8} y={1400} size={74} /></AbsoluteFill>;};

/** 0:34.3 Maktab doskasi: bo‘r bilan rus alifbosi */
export const Board: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const W = (t: string, at: number, x: number, y: number, s: number, c = '#fdfdf4', sp = 2) => {const n = Math.max(0, Math.floor((fr - at) / sp)); return <div style={{...ABS, left: x, top: y, ...hand(s, c), textShadow: '0 0 5px #fff8', opacity: 0.95}}>{t.slice(0, n)}</div>;};
  const ch = Math.max(0, Math.min(1, (fr - 4) / 30)); const hx = 130 + (((fr - 4) / 2) % 12) * 62;
  return <AbsoluteFill style={{background: '#7a4a22'}}>
    <AbsoluteFill style={{transform: `scale(${1.02 + fr * 0.0013}) rotate(-1.2deg)`}}>
      <div style={{...ABS, left: 30, right: 30, top: 170, height: 1060, borderRadius: 22, border: '30px solid #a8692f', background: 'radial-gradient(80% 70% at 45% 40%, #2c6b52, #17402f)', boxShadow: `${sh}, inset 0 0 90px #000a`}} />
      <div style={{...ABS, left: 90, top: 760, width: 620, height: 240, background: 'radial-gradient(closest-side,#ffffff14,transparent)'}} />
      {W('Аа Бб Вв Гг', 2, 115, 260, 190, '#fdfdf4', 1.6)}{W('Мама мыла раму', 20, 115, 540, 118, '#ffe08a', 1.5)}{W('5 + 2 = 7', 42, 115, 760, 180, '#9fe6ff', 1.6)}
      <div style={{...ABS, left: hx, top: 400 + (fr > 20 ? 230 : 0) + (fr > 42 ? 240 : 0) + Math.sin(fr * 1.7) * 14, width: 34, height: 96, borderRadius: 12, background: '#fff', transform: 'rotate(32deg)', opacity: ch < 1 || fr < 62 ? 1 : 0, boxShadow: '0 10px 20px #0007'}} />
    </AbsoluteFill>
    <Svg>{[[190, 1540], [540, 1500], [890, 1540]].map(([x, y], i) => <g key={i} transform={`translate(${x} ${y + Math.sin(fr / 10 + i * 2) * 8}) scale(1.25)`}><circle cy={-70} r={78} fill={['#3a2215', '#1d120c', '#4a2c1a'][i]} />{i === 1 ? <g><circle cx={-84} cy={-60} r={34} fill="#1d120c" /><circle cx={84} cy={-60} r={34} fill="#1d120c" /><path d="M-84 -94 l-34 -24 v46Z M-84 -94 l34 -24 v46Z M84 -94 l-34 -24 v46Z M84 -94 l34 -24 v46Z" fill="#fff" /></g> : null}<path d="M-120 260 Q-120 20 0 20 Q120 20 120 260Z" fill={['#2f6fdb', '#5b2338', '#2b8a6a'][i]} /></g>)}</Svg>
    <Tag t="MAKTABDAGI TA’LIM" at={3} to={len + 8} y={1640} size={70} />
  </AbsoluteFill>;
};

/** 0:37.7 Kitoblar uyumi ko‘tarilib boradi */
const BK: [string, string][] = [['ALGEBRA', '#2f6fdb'], ['FIZIKA', '#d23b3b'], ['KIMYO', '#1f9d78'], ['TARIX', '#8a5a2b'], ['GEOMETRIYA', '#6a3fb5'], ['ADABIYOT', '#e0922f'], ['BIOLOGIYA', '#2b8a9a']];
export const Pile: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 35%, #ffe0a3, #e79a3c 70%, #a85716)'}}><Rays c="#ffffff55" y={32} sp={0.6} />
    <Cut n="gz" x={560} y={290 + Math.sin(fr / 6) * 6} w={700} tf={`rotate(${Math.sin(fr / 9) * 2}deg)`} />
    {BK.map(([t, c], i) => {const at = 1 + i * 5.2; const y = L(fr, at, at + 8, -260, 1560 - i * 124, Easing.bezier(0.5, 0, 0.9, 0.7)); const j = fr > at + 8 ? Math.exp(-(fr - at - 8) / 3) * 12 : 0; const w = 860 - (i % 3) * 70; return fr < at ? null : <div key={t} style={{...ABS, left: 540 - w / 2 + (i % 2 ? 26 : -22), top: y + j, width: w, height: 122, borderRadius: '12px 26px 26px 12px', background: `linear-gradient(${c}, ${c} 60%, #0003)`, backgroundColor: c, boxShadow: '0 14px 26px #0007, inset 0 5px 0 #fff4', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotate(${(random(`bk${i}`) - 0.5) * 3}deg)`}}><div style={{...ABS, left: 40, width: 14, top: 0, bottom: 0, background: '#ffe9a8'}} /><div style={{...ABS, right: 40, width: 14, top: 0, bottom: 0, background: '#ffe9a8'}} /><span style={font(84, '#fff')}>{t}</span></div>;})}
    <Slam t="ILM, ILM, ILM!" at={f(1.1)} to={len + 8} y={110} size={230} color={RED} from="down" step={0.5} />
  </AbsoluteFill>;
};

/** 0:39.9 Darslik ochiladi, ichidan mikrofon chiqadi */
const Note: React.FC<{x: number; y: number; s: number; c: string; o: number}> = ({x, y, s, c, o}) => <g transform={`translate(${x} ${y}) scale(${s})`} opacity={o}><ellipse rx={24} ry={17} transform="rotate(-20)" fill={c} /><path d="M21 -5 V-92 Q46 -76 48 -40" stroke={c} strokeWidth={8} fill="none" /></g>;
export const MicG: React.FC<{s?: number}> = ({s = 1}) => <g transform={`scale(${s})`}><path d="M-42 20 L-26 420 H26 L42 20Z" fill="#26242d" /><path d="M-30 40 L-18 400 H-4 L-10 40Z" fill="#fff" opacity={0.18} /><rect x={-58} y={-14} width={116} height={46} rx={14} fill={GOLD} /><ellipse cy={-92} rx={104} ry={112} fill="#c9ccd6" /><path d="M-100 -120 H100 M-104 -90 H104 M-98 -58 H98 M-60 -184 V0 M-20 -202 V12 M20 -202 V12 M60 -184 V0" stroke="#6d7180" strokeWidth={7} /><ellipse cx={-36} cy={-136} rx={30} ry={38} fill="#fff" opacity={0.55} /></g>;
export const BookMic: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const o = L(fr, 2, 15, 0, 1, io); const m = pop(fr - 14, 11, 110); const w = 400 * o + 30;
  return <AbsoluteFill style={{background: 'radial-gradient(70% 50% at 50% 42%, #7b3fd0, #24103f 75%)'}}>
    {fr > 12 ? <Rays c="#ffb52e66" y={55} sp={1.2} /> : null}
    <Svg style={{transform: `scale(${1 + fr * 0.0012})`}}>
      <defs><clipPath id="mk"><rect x={0} y={-200} width={1080} height={1330} /></clipPath></defs>
      <path d={`M540 1180 L${540 - w} 1120 V880 Q${540 - w / 2} 840 540 920 Q${540 + w / 2} 840 ${540 + w} 880 V1120Z`} fill="#8a2432" transform="translate(0 36)" />
      <g clipPath="url(#mk)"><g transform={`translate(540 ${1260 - 600 * m}) rotate(${Math.sin(fr / 7) * 5})`}><MicG s={1.35} /></g></g>
      <path d={`M540 1190 Q${540 - w / 2} 1070 ${540 - w} 1120 V900 Q${540 - w / 2} 850 540 970Z`} fill={PAPER} opacity={0.97} /><path d={`M540 1190 Q${540 + w / 2} 1070 ${540 + w} 1120 V900 Q${540 + w / 2} 850 540 970Z`} fill="#f1e3c6" opacity={0.97} />
      {[0, 1, 2].map((i) => <g key={i} stroke="#b59b6a" strokeWidth={9} opacity={o}><path d={`M${540 - w * 0.86} ${955 + i * 46} Q${540 - w / 2} ${915 + i * 46} ${540 - w * 0.12} ${1000 + i * 46}`} fill="none" /><path d={`M${540 + w * 0.86} ${955 + i * 46} Q${540 + w / 2} ${915 + i * 46} ${540 + w * 0.12} ${1000 + i * 46}`} fill="none" /></g>)}
      {Array.from({length: 9}, (_, i) => {const q = fr - 15 - i * 2; if (q < 0) return null; const a = -1.57 + (i - 4) * 0.26; return <Note key={i} x={540 + Math.cos(a) * q * 17} y={860 + Math.sin(a) * q * 17} s={1.1 + (i % 3) * 0.5} c={i % 2 ? GOLD : PAPER} o={L(q, 0, 36, 1, 0)} />;})}
    </Svg>
    <Tag t="YUQORI SINFDA..." at={f(0.7)} to={len + 8} y={1420} size={82} rot={-2} />
  </AbsoluteFill>;
};

/** 0:42 Ikki dugona: haqiqiy surat va (dugonasining aniq surati yo‘qligi uchun) siluet */
export const Polar: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const a = pop(fr, 12, 130), b = pop(fr - f(0.38), 12, 130);
  const Card: React.FC<{k: number; x: number; y: number; r: number; t: string; children: React.ReactNode}> = ({k, x, y, r, t, children}) => <div style={{...ABS, left: x, top: y + (1 - k) * 1200, width: 620, height: 760, background: '#fffaf0', boxShadow: sh, transform: `rotate(${r + (1 - k) * 30 + Math.sin(fr / 14 + x) * 0.8}deg)`}}><div style={{...ABS, left: 34, right: 34, top: 34, height: 560, overflow: 'hidden', background: '#333'}}>{children}</div><div style={{...ABS, left: 0, right: 0, top: 618, textAlign: 'center', ...hand(126, INK)}}>{t}</div><div style={{...ABS, left: 230, top: -34, width: 170, height: 58, background: '#ffe08acc', transform: 'rotate(-3deg)'}} /></div>;
  return <AbsoluteFill style={{background: 'repeating-linear-gradient(45deg,#c98a52 0 22px,#c4834a 22px 44px)'}}><AbsoluteFill style={{background: 'radial-gradient(70% 60% at 50% 45%, transparent, #3a170699)'}} />
    <AbsoluteFill style={{transform: 'scale(.9)', transformOrigin: '50% 16%'}}><Card k={a} x={30} y={190} r={-6} t="Zilola"><Clip id="zil" style={{objectPosition: '50% 22%'}} /></Card>
    <Card k={b} x={430} y={945} r={5} t="Natella"><AbsoluteFill style={{background: 'linear-gradient(#ff8f6b,#c13f6a)'}}><svg viewBox="0 0 552 560" width="100%" height="100%"><path d="M276 90 C170 90 160 210 166 330 C168 400 150 430 130 450 H422 C402 430 384 400 386 330 C392 210 382 90 276 90Z" fill="#2a0f2c" /><ellipse cx={276} cy={220} rx={74} ry={96} fill="#4a1d48" /><path d="M90 560 Q100 400 276 400 Q452 400 462 560Z" fill="#4a1d48" /><g transform={`translate(390 ${360 + Math.sin(fr / 5) * 8}) rotate(-28) scale(.45)`}><MicG /></g></svg></AbsoluteFill></Card></AbsoluteFill>
    <Svg>{fr > 24 ? [0, 1, 2].map((i) => <Note key={i} x={830 + i * 70} y={700 - ((fr * 5 + i * 90) % 300)} s={1.6} c={i % 2 ? GOLD : '#fff'} o={1 - ((fr * 5 + i * 90) % 300) / 300} />) : null}</Svg>
    <Tag t="DUGONASI" at={f(1.35)} to={len + 8} y={1640} size={60} x={150} bg={RED} color="#fff" />
  </AbsoluteFill>;
};

/** 0:45.8 Kasseta orqaga o‘raladi */
export const Tape: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const r = -fr * 34; const s = pop(fr + 3, 12); const j = (random(`tj${fr}`) - 0.5) * 9;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #35506b, #0a111b)'}}>
    {Array.from({length: 7}, (_, i) => <div key={i} style={{...ABS, left: 0, right: 0, top: (random(`tl${i}${fr >> 1}`)) * 1920, height: 4 + random(`th${i}${fr >> 1}`) * 16, background: '#fff', opacity: 0.16}} />)}
    <Svg style={{transform: `translate(${j}px,0) scale(${0.75 + 0.25 * s}) rotate(${-5 + fr * 0.08}deg)`}}>
      <rect x={70} y={560} width={940} height={620} rx={44} fill="#16141b" stroke="#3b3844" strokeWidth={10} /><rect x={130} y={610} width={820} height={370} rx={24} fill={PAPER} /><rect x={130} y={610} width={820} height={90} rx={24} fill={RED} /><text x={540} y={678} textAnchor="middle" fontFamily="Anton" fontSize={66} fill="#fff">JONIM</text>
      <rect x={270} y={745} width={540} height={180} rx={90} fill="#26232d" />
      {[370, 710].map((x, i) => <g key={x} transform={`translate(${x} 835)`}><circle r={i ? 62 + fr * 0.9 : 120 - fr * 0.9} fill="#5a3520" /><g transform={`rotate(${r})`}><circle r={54} fill="#fff" />{[0, 60, 120, 180, 240, 300].map((a) => <rect key={a} x={-8} y={-54} width={16} height={24} fill="#26232d" transform={`rotate(${a})`} />)}<circle r={22} fill="#26232d" /></g></g>)}
      <path d="M260 1180 L310 1030 H770 L820 1180Z" fill="#2b2833" stroke="#3b3844" strokeWidth={8} />
      <g transform="translate(540 1400)" opacity={fr % 10 < 7 ? 1 : 0.25}>{[-90, 60].map((x) => <path key={x} d={`M${x + 90} -80 L${x - 50} 0 L${x + 90} 80Z`} fill={GOLD} />)}</g>
    </Svg>
    <Tag t="KEYIN ESA..." at={2} to={len + 8} y={330} size={90} rot={-2} />
  </AbsoluteFill>;
};
/** 0:47 TV shovqini */
export const Static: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const n = Math.max(L(fr, 0, 9, 1, 0.22), fr > 20 && fr < 25 ? 0.7 : 0);
  return <AbsoluteFill style={{background: '#000'}}><Clip id="V_static" style={{transform: `scale(${1.25 + fr * 0.003}) translateX(${fr % 13 < 2 ? 5 : 0}%) rotate(${-4 + fr * 0.1}deg)`, filter: 'contrast(1.25) brightness(1.5)'}} />
    <svg width="100%" height="100%" viewBox="0 0 270 480" preserveAspectRatio="none" style={{...ABS, inset: 0, opacity: n, mixBlendMode: 'screen'}}><filter id="tvn"><feTurbulence type="fractalNoise" baseFrequency=".7 .9" numOctaves={1} seed={fr} /><feColorMatrix values="0 0 0 0 .8  0 0 0 0 .85  0 0 0 0 1  2.6 0 0 0 -.9" /></filter><rect width="100%" height="100%" filter="url(#tvn)" /></svg>
    <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg,#0006 0 4px,transparent 4px 9px)'}} /><Shade at={0} to={len + 8} />
    {[[RED, -9], ['#35e0ff', 9], [PAPER, 0]].map(([c, d]) => <div key={c as string} style={{...ABS, inset: 0, mixBlendMode: d ? 'screen' : undefined, transform: `translateX(${(d as number) * (fr % 9 < 3 ? 2.4 : 0.8)}px)`}}><Slam t="G‘ALATI" at={3} to={len + 8} y={1180} size={330} color={c as string} shadow={!d} step={0.4} /><Slam t="VOQEA" at={f(0.55)} to={len + 8} y={1500} size={230} color={c as string} shadow={!d} step={0.4} /></div>)}
  </AbsoluteFill>;
};

/** 0:50 Radio ichida «Jonim»ning haqiqiy intervyusi */
export const Air: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr + 2, 13, 160);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 55% at 50% 45%, #c4502a, #3a0f0a 78%)'}}><Svg><Rings x={540} y={760} c="#ffb52e" max={1300} sp={34} /></Svg>
    <AbsoluteFill style={{transform: `scale(${(0.8 + 0.2 * s) * (1 + Math.abs(Math.sin(fr * 0.55)) * 0.012)}) rotate(${Math.sin(fr / 8) * 0.8}deg)`}}><Radio k={0.71 + Math.sin(fr / 3) * 0.006}><Clip id="w_air" style={{transform: `scale(${1.12 + fr * 0.002})`, filter: 'brightness(1.2)'}} /></Radio></AbsoluteFill>
    <div style={{...ABS, right: 90, top: 250, background: fr % 14 < 10 ? RED : '#5a1010', borderRadius: 16, padding: '8px 30px 12px', ...font(64, '#fff'), boxShadow: fr % 14 < 10 ? `0 0 60px ${RED}` : 'none'}}>EFIRDA</div>
    <Tag t="GURUHDOSHLARI RADIODA" at={2} to={len + 8} y={1520} size={62} />
  </AbsoluteFill>;
};
/** 0:51.2 Duetdan bittasi chiqib ketadi, o‘rnida kontur qoladi */
export const Leave: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const k = L(fr, 9, 27, 0, 1, io);
  return <AbsoluteFill style={{background: 'radial-gradient(60% 45% at 50% 42%, #35506b, #0a0d16)'}}>
    <AbsoluteFill style={{background: 'linear-gradient(100deg,transparent 30%,#fff2 42%,transparent 52%), linear-gradient(80deg,transparent 48%,#fff2 58%,transparent 70%)'}} />
    <Cut n="ot2" x={270} y={600} w={760} tf="scaleX(1)" />
    <Cut n="zi3" x={790} y={560} w={780} s={false} style={{filter: 'brightness(0) invert(1)', opacity: k * 0.2}} />
    <Cut n="zi3" x={790} y={560} w={780} tf={`translate(${k * 720}px,${-k * 40}px) rotate(${k * 14}deg)`} style={{filter: k > 0.1 ? `blur(${k * 9}px)` : undefined}} />
    <Shade at={0} to={len + 8} /><Slam t="TARK ETIB..." at={10} to={len + 8} y={1380} size={260} step={0.4} />
  </AbsoluteFill>;
};

/** 0:54 Intervyu ovozi qulog‘iga yetib boradi */
export const Gossip: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: INK}}><Clip id="eye2" style={{transform: `scale(${1.1 + fr * 0.004})`, filter: 'hue-rotate(-62deg) saturate(.9) brightness(1.25)'}} /><AbsoluteFill style={{background: 'linear-gradient(transparent 40%,#000c 88%)'}} />
    <Svg style={{mixBlendMode: 'screen'}}><Rings x={110} y={1290} c={GOLD} max={1000} sp={30} w={18} /></Svg>
    <Svg>{[[150, 1700, 24, 0], [420, 1760, 2, 4], [700, 1740, -16, 8], [950, 1700, -32, 12]].map(([x, y, r, d]) => {const s = pop(fr - d, 10); return <g key={x} transform={`translate(${x} ${y + (1 - s) * 600 + Math.sin(fr / 6 + d) * 12}) rotate(${r})`}><g transform="translate(0 -330)"><MicG s={1.05} /></g></g>;})}</Svg>
    <Slam t="INTERVYU" at={f(0.25)} to={len + 8} y={880} size={300} from="left" step={0.5} />
  </AbsoluteFill>;
};

/** 0:55.7 SHOK: kadr oynadek darz ketadi */
const CR = Array.from({length: 15}, (_, i) => {const a = (i / 15) * 6.283 + random(`ca${i}`) * 0.3; let r = 0, x = 410, y = 820, d = `M${x} ${y}`; for (let j = 0; j < 7; j++) {r += 90 + random(`cr${i}${j}`) * 190; const b = a + (random(`cb${i}${j}`) - 0.5) * 0.3; x = 410 + Math.cos(b) * r; y = 820 + Math.sin(b) * r; d += ` L${x.toFixed(0)} ${y.toFixed(0)}`;} return d;});
export const Shock: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const H = 7; const h = fr >= H; const q = fr - H; const inv = fr >= H && fr < H + 4;
  return <AbsoluteFill style={{background: '#000'}}><AbsoluteFill style={{filter: inv ? 'invert(1)' : undefined}}><Clip id="V_shock" style={{transform: `scale(${1.02 + (h ? 0.16 * ease(Math.min(1, q / 8)) : 0) + fr * 0.002})`, transformOrigin: '25% 50%'}} /></AbsoluteFill>
    <AbsoluteFill style={{background: RED, mixBlendMode: 'multiply', opacity: h ? 0.75 : 0}} />
    {h ? <Svg>{CR.map((d, i) => <g key={i}><path d={d} fill="none" stroke="#fff" strokeWidth={9 - (i % 3) * 2} strokeDasharray={2400} strokeDashoffset={L(q, 0, 6, 2400, 0)} /><path d={d} fill="none" stroke="#000" strokeWidth={4} transform="translate(5 6)" strokeDasharray={2400} strokeDashoffset={L(q, 0, 6, 2400, 0)} /></g>)}{[250, 420, 640].map((r, j) => <polygon key={r} points={Array.from({length: 15}, (_, i) => {const a = (i / 15) * 6.283; const e = r * (0.85 + random(`cp${i}${r}`) * 0.3); return `${410 + Math.cos(a) * e},${820 + Math.sin(a) * e}`;}).join(' ')} fill="none" stroke="#fff" strokeWidth={6} opacity={L(q, j * 2, j * 2 + 3, 0, 0.9)} />)}</Svg> : null}
    <Shade at={H} to={len + 8} /><Slam t="SHOK!" at={H} to={len + 8} y={1190} size={480} from="big" step={0.3} />
  </AbsoluteFill>;
};
/** 0:57.4 Telefon jiringlaydi: nega? */
export const Phone: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const r = fr % 16 < 10 ? Math.sin(fr * 2.6) * 7 : 0;
  return <AbsoluteFill style={{background: '#05050a'}}><div style={{...ABS, left: 0, top: 250, width: 1080, height: 1216, transform: `translateX(${r}px) scale(${1.16 + fr * 0.003})`}}><Clip id="V_phone" /></div><AbsoluteFill style={{background: 'linear-gradient(#05050a 10%,transparent 22%,transparent 62%,#05050a 76%)'}} /><AbsoluteFill style={{background: '#7ab6ff', mixBlendMode: 'multiply', opacity: 0.55}} />
    <Svg>{r ? [0, 1, 2].map((i) => <g key={i} fill="none" stroke={RED} strokeWidth={18} strokeLinecap="round" opacity={0.9 - i * 0.2}><path d={`M${300 - i * 70} ${640 - i * 50} Q${230 - i * 80} ${740} ${300 - i * 70} ${850 + i * 50}`} /><path d={`M${780 + i * 70} ${640 - i * 50} Q${850 + i * 80} ${740} ${780 + i * 70} ${850 + i * 50}`} /></g>) : null}</Svg>
    <Slam t="NEGA?" at={f(0.62)} to={len + 8} y={1290} size={420} color={GOLD} from="big" step={0.5} />
  </AbsoluteFill>;
};
/** 0:59 Kulgi: ikki panel */
export const Laugh: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const a = L(fr, 0, 7, -100, 0), b = L(fr, 4, 11, 100, 0);
  return <AbsoluteFill style={{background: GOLD}}>
    <div style={{...ABS, inset: 0, overflow: 'hidden', clipPath: 'polygon(0 0,100% 0,100% 46%,0 54%)', transform: `translateX(${a}%)`}}><Clip id="kl1" style={{height: '64%', objectPosition: '50% 30%'}} /></div>
    <div style={{...ABS, inset: 0, overflow: 'hidden', clipPath: 'polygon(0 55%,100% 47%,100% 100%,0 100%)', transform: `translateX(${b}%)`}}><Clip id="kl2" style={{top: '44%', height: '60%', objectPosition: '50% 35%'}} /></div>
    {[[70, 700, 210, -12, 5], [50, 1090, 190, 7, 10], [400, 1560, 210, -6, 15]].map(([x, y, s, r, d]) => {const k = pop(fr - d, 7, 260); return fr < d ? null : <div key={y} style={{...ABS, left: x, top: y + Math.sin(fr * 0.9 + x) * 12, ...font(s, PAPER), transform: `rotate(${r}deg) scale(${k})`, WebkitTextStroke: `16px ${INK}`, paintOrder: 'stroke'}}>XA-XA!</div>;})}
  </AbsoluteFill>;
};
/** 0:59.9 Neon yozuv: «Bu hayot» */
export const Neon: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const on = fr < 3 ? 0 : fr < 20 ? (random(`ne${fr >> 1}`) > 0.42 ? 1 : 0.16) : fr === 46 || fr === 49 ? 0.3 : 1; const g = (c: string) => `0 0 12px #fff, 0 0 34px ${c}, 0 0 90px ${c}, 0 0 170px ${c}`;
  return <AbsoluteFill style={{background: '#160c16'}}>
    <AbsoluteFill style={{transform: `scale(${1.02 + fr * 0.0016})`}}>
      <Svg>{Array.from({length: 26}, (_, r) => Array.from({length: 7}, (_, c) => <rect key={`${r}${c}`} x={c * 190 - (r % 2 ? 95 : 0)} y={r * 78} width={178} height={66} rx={5} fill={`hsl(${340 + random(`h${r}${c}`) * 24},28%,${10 + random(`l${r}${c}`) * 7}%)`} />))}</Svg>
      <AbsoluteFill style={{background: `radial-gradient(62% 38% at 50% 44%, #ff3b6b${on > 0.5 ? '66' : '12'}, transparent 75%)`}} />
      <div style={{...ABS, left: 0, right: 0, top: 560, textAlign: 'center', fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 250, lineHeight: 1.05, color: on > 0.5 ? '#fff' : '#6a4450', opacity: 0.35 + 0.65 * on, textShadow: on > 0.5 ? g('#ff2e68') : 'none'}}>“Bu<br />hayot”</div>
      <Svg><rect x={110} y={500} width={860} height={680} rx={90} fill="none" stroke={on > 0.5 ? '#fff2c0' : '#55432a'} strokeWidth={12} style={{filter: on > 0.5 ? `drop-shadow(0 0 16px ${GOLD}) drop-shadow(0 0 50px ${GOLD})` : undefined}} strokeDasharray={2900} strokeDashoffset={L(fr, 6, 30, 2900, 0)} /><path d="M360 0 V500 M720 0 V500" stroke="#0a060a" strokeWidth={9} /></Svg>
    </AbsoluteFill>
  </AbsoluteFill>;
};

/** 1:02.4 Qorong‘ulik → parda ochiladi → katta sahna */
export const Curtain: React.FC<P> = () => {
  const fr = useCurrentFrame(); const k = L(fr, 9, 44, 0, 1, io); const W = 560 * (1 - k); const Fold = (l: boolean) => <div style={{...ABS, top: -20, bottom: -20, width: 620, [l ? 'left' : 'right']: -k * 640, background: 'repeating-linear-gradient(90deg,#5a0610 0 18px,#a3121f 40px,#d8263a 56px,#8a0c18 78px,#5a0610 96px)', boxShadow: '0 0 90px #000', transform: `scaleX(${1 - k * 0.45}) skewX(${(l ? -1 : 1) * k * 5}deg)`, transformOrigin: l ? 'left' : 'right'}} />;
  return <AbsoluteFill style={{background: '#000'}}>
    <Clip id="V_curtain" style={{transform: `scale(${L(fr, 0, 66, 1.3, 1.02)})`, filter: `brightness(${L(fr, 6, 46, 0.3, 1.25)})`}} />
    <AbsoluteFill style={{background: `radial-gradient(50% 40% at 50% 45%, #fff8e0${fr > 9 && fr < 30 ? 'aa' : '00'}, transparent)`, opacity: L(fr, 9, 30, 1, 0)}} />
    {W > 0 ? <>{Fold(true)}{Fold(false)}</> : null}
    <div style={{...ABS, left: -20, right: -20, top: -30, height: 230, background: 'repeating-linear-gradient(90deg,#5a0610 0 20px,#b3152a 48px,#5a0610 96px)', borderBottom: `14px solid ${GOLD}`, boxShadow: '0 20px 50px #000a'}} />
    <AbsoluteFill style={{background: '#000', opacity: L(fr, 0, 12, 0.72, 0)}} />
    <Tag t="AYNAN SHU VOQEA" at={f(0.5)} to={f(1.7)} y={1500} size={76} />
  </AbsoluteFill>;
};
/** 1:06.2 Tarona 2005 */
export const Y2005: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill style={{background: INK}}><Clip id="V_2005" style={{transform: 'scale(1.5)', filter: 'blur(30px) brightness(.5)'}} />
    <div style={{...ABS, left: 0, top: 190, width: 1080, height: 1010, overflow: 'hidden', borderTop: `10px solid ${GOLD}`, borderBottom: `10px solid ${GOLD}`}}><Clip id="V_2005" style={{transform: `scale(${1.02 + fr * 0.0022})`, filter: 'brightness(1.15)'}} /></div>
    <Odo n="2005" at={0} to={len + 8} y={1215} size={430} color={GOLD} dur={18} />
  </AbsoluteFill>;
};
/** 1:08 Plastinka */
export const Vinyl: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr + 2, 13, 140); const arm = L(fr, 2, 14, -24, 0, io);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 42%, #e0362f, #5c0a12 80%)'}}><Rays c="#ffb52e3a" y={40} sp={0.9} />
    <div style={{...ABS, left: 60, top: 270, width: 960, height: 960, transform: `scale(${s}) rotate(${fr * 7}deg)`, borderRadius: 999, background: 'repeating-radial-gradient(circle,#0c0c10 0 5px,#1d1d25 6px 8px)', boxShadow: '0 50px 90px #000b'}}>
      <div style={{...ABS, inset: 0, borderRadius: 999, background: 'conic-gradient(from 20deg,transparent 0 8%,#fff4 13%,transparent 18% 56%,#fff3 62%,transparent 68%)'}} />
      <div style={{...ABS, left: 270, top: 270, width: 420, height: 420, borderRadius: 999, overflow: 'hidden', background: GOLD, border: `14px solid ${GOLD}`}}><Img src={staticFile('cut/k05.png')} style={{...ABS, left: -115, top: -60, width: 500}} /></div>
    </div>
    <Svg><g transform={`rotate(${arm} 960 330)`}><circle cx={960} cy={330} r={62} fill="#d9d9e2" stroke="#555" strokeWidth={8} /><path d="M960 330 L930 760 L820 900" fill="none" stroke="#e9e9f2" strokeWidth={24} strokeLinejoin="round" strokeLinecap="round" /><rect x={776} y={880} width={70} height={110} rx={12} fill="#22222a" transform="rotate(38 811 930)" /></g></Svg>
    <Slam t="“KERAGIMSAN”" at={0} to={len + 8} y={1330} size={280} step={0.45} />
  </AbsoluteFill>;
};
const Confetti: React.FC<{at?: number; n?: number}> = ({at = 0, n = 70}) => {const fr = useCurrentFrame() - at; return fr < 0 ? null : <AbsoluteFill>{Array.from({length: n}, (_, i) => {const a = -1.57 + (random(`cfa${i}`) - 0.5) * 1.9, v = 34 + random(`cfv${i}`) * 46; const x = (i % 2 ? 1120 : -40) + Math.cos(a + (i % 2 ? -0.5 : 0.5)) * v * fr * 0.55, y = 1500 + Math.sin(a) * v * fr * 0.72 + fr * fr * 0.62; return <div key={i} style={{...ABS, left: x, top: y, width: 18 + (i % 3) * 8, height: 30, background: [GOLD, RED, '#fff', '#1fc7b6'][i % 4], transform: `rotate(${fr * (8 + (i % 7) * 3) + i * 40}deg) scaleY(${Math.cos(fr / 3 + i)})`}} />;})}</AbsoluteFill>;};
/** 1:09.3 Yil qo‘shig‘i */
export const Award: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 3, 8, 240);
  return <AbsoluteFill style={{background: INK}}><Clip id="V_award" style={{transform: `scale(${1.06 + fr * 0.0024})`}} /><Shade at={0} to={len + 8} a={0.75} /><Confetti at={2} />
    <Svg><g transform={`translate(540 1395) scale(${s}) rotate(${-4 + Math.sin(fr / 9) * 1.5})`} style={{filter: 'drop-shadow(0 24px 40px #000a)'}}>{[-1, 1].map((d) => Array.from({length: 8}, (_, i) => {const a = (i / 7) * 2.3 + 0.35; return <ellipse key={`${d}${i}`} cx={d * Math.sin(a) * 440} cy={Math.cos(a) * 250} rx={62} ry={23} fill={GOLD} stroke="#8a5a10" strokeWidth={4} transform={`rotate(${d * (60 - i * 24)} ${d * Math.sin(a) * 440} ${Math.cos(a) * 250})`} />;}))}</g></Svg>
    <Slam t="YIL" at={2} to={len + 8} y={1185} size={190} color={GOLD} from="big" /><Slam t="QO‘SHIG‘I" at={f(0.55)} to={len + 8} y={1390} size={230} from="big" step={0.4} />
  </AbsoluteFill>;
};
/** 1:12 Yulduz ichida */
export const StarMask: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 1, 11, 120); const flash = [8, 17, 27, 38].map((t) => fr - t).filter((q) => q >= 0 && q < 5)[0];
  return <AbsoluteFill style={{background: 'radial-gradient(70% 55% at 50% 43%, #7a2b06, #170606)'}}><Rays c="#ffc83d66" y={43} sp={0.9} /><Bokeh n={30} v={3} />
    <Svg style={{filter: 'drop-shadow(0 30px 60px #000a)'}}><path d={starPath(600 * s, 0.56, 540, 760)} fill={GOLD} stroke="#fff6d0" strokeWidth={10} /></Svg>
    <AbsoluteFill style={{clipPath: `path('${starPath(548 * s, 0.56, 540, 760)}')`}}><Clip id="V_star" style={{transform: `translate(-8%,9%) scale(${1.24 + fr * 0.0015})`}} /></AbsoluteFill>
    {flash !== undefined ? <AbsoluteFill style={{background: '#fff', opacity: 0.4 - flash * 0.09}} /> : null}
    <Tag t="HAQIQIY" at={f(0.7)} to={len + 8} y={1350} size={70} bg={RED} color="#fff" /><Slam t="YULDUZLIK" at={f(1.28)} to={len + 8} y={1460} size={290} color={GOLD} from="big" step={0.4} />
  </AbsoluteFill>;
};
/** 1:14.8 Markaziy Osiyo birma-bir yonadi */
const CA: [string, string, number, number, number][] = [['Kazakhstan', 'QOZOG‘ISTON', 67, 48.3, 0], ['Kyrgyzstan', 'QIRG‘IZISTON', 74.9, 42.2, 5], ['Tajikistan', 'TOJIKISTON', 71.4, 38.2, 10], ['Turkmenistan', 'TURKMANISTON', 58.8, 39.3, 15]];
export const Asia: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const T = f(1.75); const z = L(fr, T - 12, T + 20, 1.75, 1, io); const pr = geoMercator().center([66.5, 45.5]).scale(1250).translate([540, 800]); const p = geoPath(pr); const C = pr([64.5, 41.2])!; const s0 = pop(fr - 2, 12);
  return <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 42%, #123f5c, #040d18)'}}>
    <Svg><g transform={`translate(540 ${820}) scale(${z}) translate(${-C[0] + (1 - (z - 1) / 0.75) * (C[0] - 540)} ${-C[1] + (1 - (z - 1) / 0.75) * (C[1] - 820)})`}>
      {land.features.map((g: any, i: number) => <path key={i} d={p(g) || ''} fill="#16344a" stroke="#28536f" strokeWidth={2} />)}
      {CA.map(([n, , , , d]) => {const k = L(fr, T + d, T + d + 9, 0, 1); return <path key={n} d={p(by(n)) || ''} fill={RED} stroke="#ffd0c0" strokeWidth={4} opacity={k} style={{filter: k > 0 && k < 1 ? 'brightness(1.8)' : undefined}} />;})}
      {[0, 1, 2].map((i) => <circle key={i} cx={C[0]} cy={C[1]} r={L(fr, T + i * 7, T + 26 + i * 7, 0, 900)} fill="none" stroke={GOLD} strokeWidth={12} opacity={L(fr, T + i * 7, T + 26 + i * 7, 0.9, 0)} />)}
      <path d={p(uz) || ''} fill={GOLD} stroke="#fff6d0" strokeWidth={5} opacity={Math.min(1, s0)} style={{filter: 'drop-shadow(0 0 30px #ffb52e)'}} />
      {CA.map(([n, t, x, y, d]) => {const c = pr([x, y])!; const k = pop(fr - T - d - 3, 10); return fr < T + d + 3 ? null : <text key={n} x={c[0]} y={c[1]} textAnchor="middle" fontFamily="Anton" fontSize={n === 'Kazakhstan' ? 74 : 40} fill="#fff" stroke="#3a0508" strokeWidth={9} paintOrder="stroke" transform={`translate(${c[0] * (1 - k)} ${c[1] * (1 - k)}) scale(${k})`}>{t}</text>;})}
    </g></Svg>
    <Shade at={0} to={len + 8} />
    <Slam t="O‘ZBEKISTON" at={f(0.95)} to={T} y={1330} size={260} color={GOLD} step={0.4} /><Slam t="MARKAZIY" at={f(2.95)} to={len + 8} y={1230} size={260} step={0.4} /><Slam t="OSIYO" at={f(3.4)} to={len + 8} y={1480} size={260} color={GOLD} step={0.5} />
  </AbsoluteFill>;
};
/** 1:21.3 Pleyer: oxirgi qo‘shiq tugaydi */
export const Player: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const k = L(fr, 0, 34, 0.55, 1, Easing.linear); const end = fr >= 34; const s = pop(fr + 3, 13);
  return <AbsoluteFill style={{background: 'linear-gradient(160deg,#3a1d5c,#0d0a1a)'}}><Bokeh n={14} v={1.5} c="#b58cff66" />
    <div style={{...ABS, left: 110, top: 210, width: 860, height: 1130, borderRadius: 70, background: '#17131fee', border: '3px solid #ffffff2a', boxShadow: sh, transform: `scale(${0.8 + 0.2 * s})`}}>
      <div style={{...ABS, left: 70, top: 70, width: 720, height: 640, borderRadius: 40, overflow: 'hidden', background: 'linear-gradient(#c98a52,#5a2a3a)', filter: end ? 'grayscale(1) brightness(.7)' : undefined}}><Img src={staticFile('cut/k20.png')} style={{...ABS, left: 20, top: 30, width: 680}} /></div>
      <div style={{...ABS, left: 70, top: 745, ...font(84)}}>SHAHZODA</div>
      <svg viewBox="0 0 720 40" width={720} style={{...ABS, left: 70, top: 880}}><rect y={14} width={720} height={12} rx={6} fill="#ffffff33" /><rect y={14} width={720 * k} height={12} rx={6} fill={end ? RED : GOLD} /><circle cx={720 * k} cy={20} r={20} fill={end ? RED : GOLD} /></svg>
      <svg viewBox="0 0 720 150" width={720} style={{...ABS, left: 70, top: 950}}><g fill="#fff"><path d="M180 40 L120 75 L180 110Z M116 40 h-14 v70 h14Z" opacity={0.6} /><path d="M540 40 L600 75 L540 110Z M604 40 h14 v70 h-14Z" opacity={0.25} /><circle cx={360} cy={75} r={70} fill={end ? RED : GOLD} />{end ? <rect x={334} y={49} width={52} height={52} rx={6} fill="#fff" /> : <path d="M336 42 h16 v66 h-16Z M368 42 h16 v66 h-16Z" fill={INK} />}</g></svg>
    </div>
    <Slam t="OXIRGI" at={2} to={len + 8} y={1370} size={240} color={GOLD} step={0.5} /><Tag t="RASMIY QO‘SHIG‘I" at={f(0.65)} to={len + 8} y={1640} size={74} />
  </AbsoluteFill>;
};
/** 1:24.6 Chodra ortida g‘oyib bo‘lish */
export const Veil: React.FC<P> = ({len}) => {const fr = useCurrentFrame(); return <AbsoluteFill style={{background: '#000'}}><Clip id="V_veil" style={{transform: `scale(${1.05 + fr * 0.002})`, filter: `saturate(${L(fr, 0, 40, 1, 0.1)}) brightness(${L(fr, 20, 50, 1.25, 0.45)})`}} /><Shade at={0} to={len + 8} /><Tag t="SHUNDAN BERI..." at={3} to={len + 8} y={1430} size={86} bg={PAPER} /></AbsoluteFill>;};
/** 1:26.2 Bo‘sh sahna: siluet zarralarga aylanadi */
export const Empty: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const k = L(fr, 6, 34, 0, 1, io);
  return <AbsoluteFill style={{background: '#000'}}><Clip id="V_empty" style={{transform: `scale(${1.12 - fr * 0.001})`, filter: `brightness(${L(fr, 10, 50, 1.05, 0.62)})`}} />
    <div style={{...ABS, inset: 0, maskImage: `linear-gradient(to top, #000 ${100 - k * 115}%, transparent ${112 - k * 115}%)`, WebkitMaskImage: `linear-gradient(to top, #000 ${100 - k * 115}%, transparent ${112 - k * 115}%)`}}><Cut n="a1" x={560} y={330} w={640} s={false} style={{filter: `brightness(${1 - k * 0.5})`}} /></div>
    <AbsoluteFill>{Array.from({length: 110}, (_, i) => {const y0 = random(`py${i}`); const st = 6 + y0 * 26; const q = fr - st; if (q < 0) return null; const x = 560 + (random(`px${i}`) - 0.5) * 430 + q * (2 + random(`pv${i}`) * 9), y = 420 + y0 * 950 - q * (2 + random(`pw${i}`) * 8); const z = 6 + random(`ps${i}`) * 14; return <div key={i} style={{...ABS, left: x, top: y, width: z, height: z, borderRadius: 9, background: i % 3 ? '#dfe6ff' : GOLD, opacity: L(q, 0, 30, 0.95, 0)}} />;})}</AbsoluteFill>
    <Svg><g opacity={L(fr, 20, 36, 0, 1)} transform="translate(560 800)"><path d="M0 40 V640" stroke="#111" strokeWidth={16} /><path d="M0 40 V640" stroke="#8a8a96" strokeWidth={6} /><ellipse cy={648} rx={110} ry={22} fill="#15151c" /><g transform="rotate(-28) translate(0 -20)"><MicG s={0.42} /></g></g></Svg>
    <Shade at={0} to={len + 8} /><Slam t="KO‘RINMAYAPTI" at={f(1.0)} to={len + 8} y={1500} size={230} step={0.5} />
  </AbsoluteFill>;
};
/** 1:29.7 Radio strelkasi HA va YO‘Q orasida */
export const YesNo: React.FC<P> = ({len}) => {
  const fr = useCurrentFrame(); const a = Math.sin(fr * 0.36) * 46 * L(fr, 0, 40, 1, 0.55); const ha = a > 0; const s = pop(fr + 2, 13);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 45%, #b5651d, #2a0f06 80%)'}}>
    <Svg style={{transform: `scale(${0.85 + 0.15 * s})`}}>
      <rect x={50} y={330} width={980} height={950} rx={80} fill="#6b3314" stroke="#d9a04a" strokeWidth={14} /><path d="M110 1010 A430 430 0 0 1 970 1010Z" fill="#ffcf73" stroke="#d9a04a" strokeWidth={12} transform="translate(0 20)" />
      <path d="M140 1030 A400 400 0 0 1 540 630 V1030Z" fill={RED} opacity={ha ? 0.35 : 0.95} /><path d="M540 630 A400 400 0 0 1 940 1030 H540Z" fill="#1f9d78" opacity={ha ? 0.95 : 0.35} />
      {Array.from({length: 21}, (_, i) => <rect key={i} x={536} y={590} width={8} height={i % 5 ? 34 : 60} fill="#3a1706" transform={`rotate(${-80 + i * 8} 540 1030)`} />)}
      <text x={330} y={920} textAnchor="middle" fontFamily="Anton" fontSize={ha ? 120 : 160} fill="#fff">YO‘Q</text><text x={750} y={920} textAnchor="middle" fontFamily="Anton" fontSize={ha ? 190 : 140} fill="#fff">HA</text>
      <g transform={`rotate(${a} 540 1030)`}><path d="M526 1030 L540 610 L554 1030Z" fill={INK} /><circle cx={540} cy={1030} r={54} fill={INK} stroke={GOLD} strokeWidth={12} /></g>
      {[200, 880].map((x) => <circle key={x} cx={x} cy={1170} r={54} fill="#17120f" stroke="#d9a04a" strokeWidth={9} />)}<path d="M320 1130 H760 M320 1165 H760 M320 1200 H760" stroke="#2a1206" strokeWidth={14} strokeLinecap="round" />
    </Svg>
    <Slam t="QAYTADIMI?" at={f(0.55)} to={len + 8} y={1370} size={300} color={GOLD} from="big" step={0.4} />
  </AbsoluteFill>;
};
export const Train: React.FC<P> = ({len}) => {const fr = useCurrentFrame(); return <AbsoluteFill style={{background: INK}}><Clip id="V_train" style={{transform: `scale(${1.06 + fr * 0.0018})`, filter: 'sepia(.3)'}} /><Shade at={0} to={len + 8} /><Odo n="1987" at={1} to={len + 8} y={1180} size={440} color={GOLD} dur={20} /></AbsoluteFill>;};
export const Y2020: React.FC<P> = ({len}) => {const fr = useCurrentFrame(); return <AbsoluteFill style={{background: INK}}><Clip id="V_2020" style={{transform: `scale(${1.06 + fr * 0.0018})`}} /><Shade at={0} to={len + 8} /><Odo n="2020" at={0} to={len + 8} y={1240} size={430} color={GOLD} dur={18} /></AbsoluteFill>;};
/** Ovoz to‘lqini chiziqlari */
export const Waves: React.FC<{at: number; to: number; y?: number}> = ({at, to, y = 1270}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null;
  return <Svg style={{opacity: L(fr, to - at - 4, to - at, 1, 0)}}>{Array.from({length: 41}, (_, i) => {const e = Math.exp(-(((i - 20) / 11) ** 2)); const h = (40 + 330 * e * Math.abs(Math.sin(fr * 0.42 + i * 0.7) * 0.6 + random(`w${i}${fr >> 2}`) * 0.4)) * L(fr, 0, 8, 0, 1); return <rect key={i} x={70 + i * 23} y={y - h / 2} width={13} height={h} rx={7} fill={i % 3 ? GOLD : PAPER} />;})}</Svg>;
};

export const Comment: React.FC<{at: number}> = ({at}) => {
  const fr = useCurrentFrame() - at; if (fr < 0) return null; const s = pop(fr + 2, 12, 200); const txt = 'Izohlarda yozing!';
  return <div style={{position: 'absolute', left: 90, right: 90, top: 1160, transform: `translateY(${(1 - s) * 260}px) scale(${0.7 + 0.3 * s})`, opacity: Math.min(1, s)}}>
    <div style={{background: '#fff', borderRadius: 60, padding: '40px 46px', display: 'flex', alignItems: 'center', gap: 30, boxShadow: '0 30px 80px rgba(0,0,0,.55)'}}><div style={{width: 96, height: 96, borderRadius: 60, background: GOLD, display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none'}}><svg viewBox="0 0 24 24" width={58}><circle cx={12} cy={8} r={4.6} fill={INK} /><path d="M2.5 22 C3 14.5 21 14.5 21.5 22Z" fill={INK} /></svg></div><div style={M9(66)}>{txt.slice(0, Math.max(0, Math.floor((fr + 1) * 1.1)))}<span style={{opacity: fr % 10 < 6 ? 1 : 0, color: RED}}>|</span></div></div>
    <svg viewBox="0 0 100 130" width={130} style={{display: 'block', margin: '26px auto 0', transform: `translateY(${Math.sin(fr / 2.6) * 18}px)`}}><path d="M50 8 V104 M14 70 L50 110 L86 70" stroke={GOLD} strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
  </div>;
};
