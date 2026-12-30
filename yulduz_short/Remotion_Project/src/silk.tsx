/** Har bir gap uchun original sahnalar. Motiv — OLTIN IPAK IP va ATLAS: fabrikadagi ip oxirida tojga aylanadi. */
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {geoInterpolate, geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import world from './data/world.json';
import {Clip, GOLD, INK, Odo, PAPER, RED, Slam, Tag, cl, ease, easeIn, f, pop} from './fx';

const io = Easing.bezier(0.65, 0, 0.35, 1);
const lin = Easing.linear;
export const L = (x: number, a: number, b: number, c: number, d: number, e: (n: number) => number = ease) => interpolate(x, [a, b], [c, d], {...cl, easing: e});
export const starPath = (r: number, k = 0.42, cx = 0, cy = 0) => 'M' + Array.from({length: 10}, (_, i) => {const a = -Math.PI / 2 + (i * Math.PI) / 5; const q = i % 2 ? r * k : r; return `${(cx + Math.cos(a) * q).toFixed(1)} ${(cy + Math.sin(a) * q).toFixed(1)}`;}).join('L') + 'Z';
const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%', overflow: 'visible', ...style}}>{children}</svg>;
const Cut: React.FC<{n: string; x: number; y: number; w: number; tf?: string; style?: React.CSSProperties}> = ({n, x, y, w, tf = '', style}) => <Img src={staticFile(`cut/${n}.png`)} style={{position: 'absolute', left: x - w / 2, top: y, width: w, transform: tf, filter: 'drop-shadow(0 24px 40px rgba(0,0,0,.55))', ...style}} />;
const Bokeh: React.FC<{n?: number; c?: string; o?: number; v?: number}> = ({n = 24, c = GOLD, o = 0.5, v = 1.6}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill>{Array.from({length: n}, (_, i) => {const z = random(`bz${i}`); const s = 6 + z ** 3 * 90; return <div key={i} style={{position: 'absolute', left: random(`bx${i}`) * 1080 + Math.sin(fr / 24 + i) * 24, top: (((random(`by${i}`) * 2100 - fr * v * (0.5 + z * 2.4)) % 2100) + 2100) % 2100 - 90, width: s, height: s, borderRadius: 99, background: `radial-gradient(circle, ${c}, transparent 72%)`, opacity: o * (0.35 + 0.65 * random(`bo${i}`))}} />;})}</AbsoluteFill>;
};
const Rays: React.FC<{c?: string; y?: number; o?: number; sp?: number}> = ({c = '#ffc83d55', y = 45, o = 1, sp = 0.5}) => {const fr = useCurrentFrame(); const m = `radial-gradient(circle at 50% ${y}%, #000 8%, transparent 75%)`; return <AbsoluteFill style={{opacity: o, background: `repeating-conic-gradient(from ${fr * sp}deg at 50% ${y}%, ${c} 0deg 8deg, transparent 10deg 20deg)`, maskImage: m, WebkitMaskImage: m}} />;};

/** Hilpirayotgan atlas mato: vertikal tilimlar to‘lqini + yorug‘lik */
export const Cloth: React.FC<{tex?: string; n?: number; amp?: number; sp?: number; style?: React.CSSProperties; phase?: number}> = ({tex = 'atlas', n = 30, amp = 34, sp = 0.13, style, phase = 0}) => {
  const fr = useCurrentFrame(); const w = 1080 / n;
  return <div style={{position: 'absolute', inset: 0, overflow: 'hidden', ...style}}>{Array.from({length: n}, (_, i) => {
    const a = i * 0.42 - fr * sp + phase; const dy = Math.sin(a) * amp + Math.sin(a * 0.43 + 1) * amp * 0.6; const b = 0.78 + 0.34 * Math.cos(a + 0.6);
    return <div key={i} style={{position: 'absolute', left: i * w - 0.5, width: w + 1.5, top: -80, height: 2080, backgroundImage: `url(${staticFile(`tex/${tex}.jpg`)})`, backgroundSize: '1080px 1920px', backgroundPosition: `${-i * w}px ${dy}px`, filter: `brightness(${b.toFixed(3)})`}} />;
  })}</div>;
};
/** Mato bilan o‘tish: kadrni yopib o‘tadi, kesim matoning ostida bo‘ladi */
export const ClothWipe: React.FC<{at: number}> = ({at}) => {
  const fr = useCurrentFrame() - at; if (fr < -8 || fr > 9) return null;
  const x = interpolate(fr, [-8, -1, 1, 9], [115, 4, -4, -118], cl);
  const edge = Array.from({length: 13}, (_, i) => `${(3 + 3.4 * Math.sin(i * 1.1 + fr * 0.6)).toFixed(1)}% ${(i / 12 * 100).toFixed(1)}%`);
  const edgeR = Array.from({length: 13}, (_, i) => `${(97 + 3 * Math.sin(i * 1.3 + fr * 0.6)).toFixed(1)}% ${(100 - i / 12 * 100).toFixed(1)}%`);
  return <AbsoluteFill style={{transform: `translateX(${x}%) scaleX(1.16)`, clipPath: `polygon(${edge.join(',')},${edgeR.join(',')})`, filter: Math.abs(fr) > 2 ? 'url(#wb1)' : undefined}}><Cloth amp={60} sp={0.5} /></AbsoluteFill>;
};

const Crown: React.FC<{w: number; draw?: number; fill?: number; style?: React.CSSProperties}> = ({w, draw = 1, fill = 1, style}) => {
  const p = 'M20 190 L6 62 L70 118 L104 26 L150 104 L200 4 L250 104 L296 26 L330 118 L394 62 L380 190 Z';
  return <svg viewBox="-10 -14 420 240" width={w} style={{position: 'absolute', overflow: 'visible', ...style}}>
    <defs><linearGradient id="cg" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stopColor="#fff2b8" /><stop offset=".35" stopColor="#f5b622" /><stop offset=".62" stopColor="#c57a0e" /><stop offset="1" stopColor="#ffe08a" /></linearGradient></defs>
    <g opacity={fill}><path d={p} fill="url(#cg)" /><path d="M20 190 H380 V218 Q200 236 20 218 Z" fill="#a9640a" /><path d="M20 192 H380 V206 H20Z" fill="#ffe8a0" opacity=".6" />
      {[[6, 62], [104, 26], [200, 4], [296, 26], [394, 62]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={i === 2 ? 12 : 9} fill={i % 2 ? '#fff' : RED} stroke="#ffe8a0" strokeWidth={3} />)}
      {[70, 135, 200, 265, 330].map((x, i) => <path key={i} d={`M${x} 142 l16 20 l-16 20 l-16 -20z`} fill={['#0f8f86', RED, '#2b2a86', RED, '#0f8f86'][i]} stroke="#ffe8a0" strokeWidth={3} />)}</g>
    <path d={p} fill="none" stroke="#ffe9a8" strokeWidth={7} strokeLinejoin="round" pathLength={1} strokeDasharray={`${draw} 2`} style={{filter: 'drop-shadow(0 0 10px #ffc83d)'}} />
  </svg>;
};
const dark = 'radial-gradient(85% 65% at 50% 45%, #2b1648, #0c0718 75%)';

/** 0:03.2 Dastgoh iplari ikki tomonga ochiladi, ortidan qizi chiqadi */
export const Loom: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const N = 46;
  return <AbsoluteFill style={{background: dark}}>
    <Rays y={42} o={L(fr, 8, 26, 0, 0.9)} />
    <Cut n="gold" x={540} y={-40} w={L(fr, 6, 34, 1500, 1900) + fr * 2} style={{filter: `brightness(${L(fr, 4, 22, 0.15, 1.08, lin)}) drop-shadow(0 0 60px rgba(255,180,40,.4))`}} />
    <Svg>{Array.from({length: N}, (_, i) => {
      const x0 = (i / (N - 1)) * 1080; const s = x0 < 540 ? -1 : 1; const d = Math.abs(x0 - 540) / 540; const k = L(fr, 5 + (1 - d) * 5, 26 + (1 - d) * 6, 0, 1, io);
      const x = x0 + s * k * (620 - d * 340); const sway = Math.sin(fr / 5 + i) * 7 * k; const c = ['#ffd25e', '#d81f45', '#fff1cf', '#6a3bd1'][i % 4];
      return <path key={i} d={`M${x0 + s * k * 130} -20 Q${x + sway} 960 ${x0 + s * k * 260} 1940`} stroke={c} strokeWidth={i % 4 ? 9 : 13} fill="none" opacity={0.96} />;
    })}</Svg>
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: L(fr, 0, 30, 60, 400), overflow: 'hidden', boxShadow: '0 -20px 60px #000'}}><Cloth style={{height: 1920, top: -900}} amp={14} /></div>
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(8,4,16,.88) 16%, transparent 44%)'}} />
    <Slam t="QIZI ESA…" at={12} to={len + 6} y={1310} size={270} color={GOLD} />
  </AbsoluteFill>;
};

const land = (feature(world as any, (world as any).objects.countries) as any).features as any[];
const CA = ['Uzbekistan', 'Kazakhstan', 'Turkmenistan', 'Tajikistan', 'Kyrgyzstan'];
const TextureDefs = () => <defs><pattern id="ik" width={360} height={640} patternUnits="userSpaceOnUse"><image href={staticFile('tex/atlas.jpg')} width={1080} height={1920} /></pattern><pattern id="ik2" width={180} height={320} patternUnits="userSpaceOnUse"><image href={staticFile('tex/atlas.jpg')} width={540} height={960} /></pattern></defs>;

/** 0:04.9 O‘rta Osiyo davlatlari atlasga aylanadi */
export const Asia: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const pr = geoMercator().center([66, 44]).scale(1560).translate([540, 640]); const p = geoPath(pr);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 35%, #2a1550, #0b0716)'}}>
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', isolation: 'isolate', willChange: 'transform', transform: 'translateZ(0)'}}><div style={{position: 'absolute', inset: 0, transform: `perspective(1500px) rotateX(${L(fr, 0, len, 38, 24, lin)}deg) scale(${L(fr, 0, 12, 2.3, 1.12) + fr * 0.002})`, transformOrigin: '56% 36%'}}><Svg><TextureDefs />
      {land.map((g, i) => {const k = CA.indexOf(g.properties.name); const o = k < 0 ? 0 : L(fr, 2 + k * 3, 9 + k * 3, 0, 1); const d = p(g) || ''; return <g key={i}><path d={d} fill="#1e1238" stroke="#3a2766" strokeWidth={2} />{k >= 0 ? <g opacity={o}><path d={d} fill="#000" opacity={0.5} transform={`translate(0 ${28 * o})`} /><path d={d} fill="url(#ik2)" stroke={GOLD} strokeWidth={6} transform={`translate(0 ${-22 * o})`} /></g> : null}</g>;})}
    </Svg></div></div>
    <Cut n="hat" x={560} y={690 + L(fr, 2, 14, 900, 0)} w={1120} tf={`translateZ(400px) rotate(${L(fr, 2, 16, 9, -1)}deg) scale(${1 + fr * 0.002})`} />
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(8,4,16,.8) 6%, transparent 30%)'}} />
    <Slam t="O‘RTA OSIYO" at={1} to={len + 8} y={225} size={235} from="left" step={0.5} />
  </AbsoluteFill>;
};

/** 0:06.5 Ip o‘zi toj chizadi va toj boshga qo‘nadi */
export const CrownScene: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const d = L(fr, 0, 26, 0, 1, io); const dn = L(fr, 28, 38, 0, 1, Easing.in(Easing.quad)); const hit = fr - 38; const b = hit > 0 ? Math.exp(-hit / 5) * Math.sin(hit * 1.1) * 16 : 0;
  return <AbsoluteFill style={{background: dark}}>
    <Rays y={46} o={0.5 + L(fr, 38, 46, 0, 0.5)} sp={0.9} /><Bokeh />
    <Svg><path d={`M-20 1500 C 200 1300 100 900 ${350} ${760 + fr * 2}`} stroke={GOLD} strokeWidth={6} fill="none" pathLength={1} strokeDasharray={`${L(fr, 0, 8, 0, 1)} 2`} opacity={L(fr, 24, 32, 1, 0)} /></Svg>
    <Cut n="park" x={497} y={905 + b * 0.6} w={1330} tf={`scale(${1 + fr * 0.0012})`} style={{transformOrigin: '53% 0%'}} />
    <Crown w={L(dn, 0, 1, 620, 400, lin)} draw={d} fill={L(fr, 14, 28, 0, 1)} style={{left: 540 - L(dn, 0, 1, 310, 200, lin), top: L(dn, 0, 1, 560, 802, lin) + b, transform: `rotate(${L(dn, 0, 1, -5, 0, lin) + b * 0.2}deg)`, filter: 'drop-shadow(0 16px 24px rgba(0,0,0,.5))'}} />
    {hit > 0 && hit < 22 ? <Svg>{Array.from({length: 18}, (_, i) => {const a = (i / 18) * 6.28; const r = ease(hit / 22) * 620; return <path key={i} d={starPath(26)} transform={`translate(${540 + Math.cos(a) * r} ${860 + Math.sin(a) * r}) rotate(${fr * 12})`} fill={GOLD} opacity={1 - hit / 22} />;})}</Svg> : null}
    <Slam t="SAN’AT" at={1} to={len + 6} y={215} size={190} step={0.6} />
    <Slam t="MALIKASI" at={6} to={len + 6} y={400} size={300} color={GOLD} step={0.7} />
  </AbsoluteFill>;
};

/** 0:09.8 1963: pilladan yulduz tug‘iladi */
export const Birth: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const op = L(fr, 64, 74, 0, 1, io); const sh = fr > 50 && fr < 66 ? Math.sin(fr * 2.2) * (fr - 50) * 0.6 : 0;
  const s = pop(fr - 65, 9, 160); const day = Math.min(12, Math.max(1, Math.round(L(fr, 36, 52, 1, 12, Easing.out(Easing.quad)))));
  const half = (up: boolean) => <g transform={`translate(${up ? -op * 230 : op * 230} ${up ? -op * 210 : op * 210}) rotate(${(up ? -38 : 38) * op})`} opacity={1 - op * 0.25}>
    <clipPath id={up ? 'cu' : 'cd'}><path d={up ? 'M-400 -400 H400 V-10 L200 26 L100 -22 L0 24 L-100 -20 L-200 22 L-400 -10Z' : 'M-400 400 H400 V-10 L200 26 L100 -22 L0 24 L-100 -20 L-200 22 L-400 -10Z'} /></clipPath>
    <g clipPath={`url(#${up ? 'cu' : 'cd'})`}><ellipse rx={205} ry={300} fill="#fbf2dc" /><ellipse rx={205} ry={300} fill="url(#cshade)" />{Array.from({length: 34}, (_, i) => <ellipse key={i} rx={202 - (i % 7) * 7} ry={90 + random(`c${i}`) * 205} fill="none" stroke={i % 3 ? '#d9c69b' : '#fff'} strokeWidth={2.4} opacity={0.65} transform={`rotate(${(random(`r${i}`) - 0.5) * 70})`} />)}</g></g>;
  return <AbsoluteFill style={{background: INK}}>
    <Cloth tex="atlas_dark" amp={26} sp={0.07} style={{opacity: 0.85, transform: `scale(${1.1 + fr * 0.001})`}} />
    <AbsoluteFill style={{background: 'radial-gradient(60% 42% at 50% 54%, rgba(255,190,70,.25), rgba(8,4,16,.72) 78%)'}} />
    <Rays y={54} o={s * 0.9} sp={0.8} />
    <Svg><defs><radialGradient id="cshade" cx=".36" cy=".3"><stop offset=".3" stopColor="#fff" stopOpacity="0" /><stop offset="1" stopColor="#7a5a26" stopOpacity=".62" /></radialGradient></defs>
      <path d="M540 -10 C 500 260 620 500 540 760" stroke={GOLD} strokeWidth={6} fill="none" opacity={1 - op} />
      <g transform={`translate(${540 + sh} 1040) rotate(${Math.sin(fr / 8) * 5}) scale(${L(fr, 0, 12, 0.3, 1)})`}>{half(false)}
        <g transform={`rotate(${fr * 1.4}) scale(${s})`}><path d={starPath(250, 0.45)} fill={GOLD} stroke="#fff6d8" strokeWidth={12} strokeLinejoin="round" style={{filter: 'drop-shadow(0 0 60px #ffb21e)'}} /></g>{half(true)}</g></Svg>
    <Odo n="1963" at={0} to={len + 8} y={200} size={430} dur={18} />
    {fr >= 36 ? <div style={{position: 'absolute', left: 0, right: 0, top: 1385, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 34, transform: `scale(${pop(fr - 36, 12)})`}}>
      <div style={{fontFamily: 'Anton', fontSize: 210, lineHeight: 1.12, color: INK, background: PAPER, borderRadius: 24, padding: '0 34px', borderTop: `30px solid ${RED}`}}>{day}</div><div style={{fontFamily: 'Anton', fontSize: 190, color: PAPER, textShadow: '0 10px 40px #000', opacity: L(fr, 60, 66, 0, 1), transform: `translateX(${L(fr, 60, 70, 90, 0)}px)`}}>DEKABR</div></div> : null}
  </AbsoluteFill>;
};

const MGL: [number, number] = [71.72, 40.47]; const TAS: [number, number] = [69.24, 41.3]; const ALA: [number, number] = [76.95, 43.25];
/** 0:12.9 Xarita Farg‘ona vodiysiga sho‘ng‘iydi */
export const MapUz: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const k = L(fr, 2, len + 6, 0, 1, Easing.bezier(0.6, 0, 0.3, 1)); const z = 2600 * Math.pow(6, k);
  const c: [number, number] = [64.5 + (MGL[0] - 64.5) * Math.min(1, k * 1.5), 41.6 + (MGL[1] - 41.6) * Math.min(1, k * 1.5)];
  const pr = geoMercator().center(c).scale(z).translate([540, 860]); const p = geoPath(pr); const m = pr(MGL)!;
  return <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 45%, #14305a, #070d1e)'}}>
    <div style={{position: 'absolute', inset: 0, transform: 'perspective(1500px) rotateX(24deg) scale(1.25)'}}><Svg><TextureDefs />
      {land.filter((g) => [...CA, 'Afghanistan', 'China'].includes(g.properties.name)).map((g, i) => {const u = g.properties.name === 'Uzbekistan'; return <path key={i} d={p(g) || ''} fill={u ? 'url(#ik2)' : '#16294a'} stroke={u ? GOLD : '#2c4674'} strokeWidth={u ? 9 : 3} />;})}
      {[0, 9, 18].map((d) => <circle key={d} cx={m[0]} cy={m[1]} r={((fr + d) % 27) * 12} fill="none" stroke="#fff" strokeWidth={9} opacity={1 - ((fr + d) % 27) / 27} />)}
      <g transform={`translate(${m[0]} ${m[1]}) scale(${pop(fr - 3, 9)}) rotate(${fr * 3})`}><path d={starPath(78)} fill={RED} stroke="#fff" strokeWidth={9} /></g></Svg></div>
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(5,8,20,.92) 18%, transparent 46%)'}} />
    <Slam t="FARG‘ONA" at={1} to={len + 6} y={1270} size={300} color={GOLD} step={0.6} /><Tag t="VILOYATI" at={12} to={len + 6} y={1610} size={60} />
  </AbsoluteFill>;
};

const Type: React.FC<{t: string; at: number; sp?: number}> = ({t, at, sp = 1.1}) => {const fr = useCurrentFrame(); return <>{t.slice(0, Math.max(0, Math.floor((fr - at) * sp)))}</>;};
/** 0:18.9 Talaba varaqasi (ramziy grafika) */
export const StudentCard: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 1, 13, 120); const st = pop(fr - 63, 10, 320);
  return <AbsoluteFill style={{background: 'radial-gradient(90% 70% at 50% 42%, #7b4a2a, #2f180c)'}}>
    <AbsoluteFill style={{background: 'repeating-linear-gradient(92deg, #0000 0 34px, #0003 34px 37px, #0000 37px 90px)'}} />
    <div style={{position: 'absolute', left: 700, top: -60, width: 330, height: 2100, overflow: 'hidden', transform: 'rotate(9deg)', boxShadow: '0 20px 50px #000a'}}><Cloth amp={10} sp={0.05} /></div>
    <div style={{position: 'absolute', left: 80, top: 420, width: 920, height: 1010, transformOrigin: '50% 60%', transform: `perspective(1800px) translateY(${(1 - s) * 1300}px) rotateX(${L(fr, 0, 40, 26, 6)}deg) rotateZ(${-4 + (1 - s) * 24 + fr * 0.03}deg) scale(${1 + fr * 0.0012})`, background: PAPER, borderRadius: 30, boxShadow: '0 60px 110px rgba(0,0,0,.65)', overflow: 'hidden'}}>
      <div style={{height: 150, background: '#8f1530', color: PAPER, fontFamily: 'Anton', fontSize: 92, letterSpacing: 6, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>TALABA</div>
      <div style={{position: 'absolute', left: 50, top: 200, width: 330, height: 430, background: 'linear-gradient(#9fb6c4,#6e8797)', overflow: 'hidden', border: '10px solid #fff', boxShadow: '0 8px 20px #0005'}}><Img src={staticFile('cut/park.png')} style={{position: 'absolute', width: 610, left: -160, top: 60, filter: 'grayscale(1) sepia(.35) contrast(1.1)'}} /></div>
      <div style={{position: 'absolute', left: 430, top: 205, right: 20, fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, color: INK, fontSize: 78, lineHeight: 1.16}}><Type t="Yulduz" at={4} /><br /><Type t="Usmonova" at={10} /></div>
      <div style={{position: 'absolute', left: 430, top: 430, right: 40, fontFamily: 'Montserrat', fontWeight: 900, fontSize: 54, color: RED}}><Type t="MARG‘ILON" at={21} /></div>
      <div style={{position: 'absolute', left: 50, top: 680, right: 30, fontFamily: 'Anton', fontSize: 128, lineHeight: 1.14, color: INK}}><Type t="PEDAGOGIKA" at={43} sp={0.8} /><br /><Type t="INSTITUTI" at={60} sp={0.7} /></div>
      <div style={{position: 'absolute', right: 40, bottom: 330, width: 270, height: 270, borderRadius: 200, border: `14px solid ${RED}`, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: Math.min(0.85, st), transform: `rotate(-14deg) scale(${2.4 - 1.4 * st})`, mixBlendMode: 'multiply'}}><svg viewBox="-110 -110 220 220" width={190}><path d={starPath(95)} fill={RED} /></svg></div>
    </div>
  </AbsoluteFill>;
};

/** 0:21.9 Beshta ipak ip — nota chizig‘i */
export const Notes: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const y = (x: number, i: number) => 620 + i * 86 + Math.sin(x / 210 + fr / 9) * 64 + Math.sin(x / 90 - fr / 6 + i) * 9;
  return <AbsoluteFill style={{background: INK}}><Clip id="x_piano" style={{transform: `scale(${1.1 + fr * 0.002})`, filter: 'brightness(.62) saturate(1.2)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(8,4,16,.9) 16%, transparent 60%)'}} />
    <Svg>{[0, 1, 2, 3, 4].map((i) => <path key={i} d={'M' + Array.from({length: 30}, (_, j) => `${-40 + j * 40} ${y(-40 + j * 40, i).toFixed(1)}`).join('L')} stroke={['#ffd25e', '#ff5470', '#fff1cf', '#5fe0d0', '#ffd25e'][i]} strokeWidth={9} fill="none" pathLength={1} strokeDasharray={`${L(fr, i * 2, 14 + i * 2, 0, 1)} 2`} style={{filter: 'drop-shadow(0 0 12px #ffb21e88)'}} />)}
      {[150, 330, 500, 690, 880].map((x, i) => {const s = pop(fr - 6 - i * 5, 8, 220); const l = [3, 1.5, 2.5, 0.5, 2][i]; return <g key={i} transform={`translate(${x} ${y(x, l)}) scale(${s * 1.15})`}><ellipse rx={50} ry={36} fill={PAPER} transform="rotate(-22)" /><path d="M42 -12 V-215" stroke={PAPER} strokeWidth={13} />{i % 2 ? <path d="M42 -215 q75 40 48 120" stroke={PAPER} strokeWidth={13} fill="none" /> : null}</g>;})}</Svg>
    <Slam t="MUSIQA" at={3} to={len + 6} y={1290} size={370} color={GOLD} step={0.8} />
  </AbsoluteFill>;
};

/** 0:25.9 Ilk albom: plastinka g‘ilofdan chiqadi */
export const Album: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr, 13, 130); const o = L(fr, 16, 36, 0, 1, io);
  return <AbsoluteFill style={{background: 'radial-gradient(90% 65% at 50% 45%, #c22b48, #4a0b22)'}}>
    <Rays c="#ffffff22" y={46} />
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transformOrigin: '50% 48%', transform: `scale(${s * (0.98 + fr * 0.0011)}) rotate(${-7 + (1 - s) * -40 + fr * 0.05}deg)`}}>
      <div style={{position: 'absolute', left: 170 + o * 215, top: 590 - o * 130, width: 720, height: 720, borderRadius: 720, transform: `rotate(${fr * 9}deg)`, background: 'repeating-radial-gradient(circle, #15131a 0 5px, #26232e 5px 8px)', boxShadow: '0 30px 60px #0009'}}>
        <div style={{position: 'absolute', inset: 0, borderRadius: 720, background: 'conic-gradient(from 20deg, transparent 0 30deg, #ffffff40 45deg, transparent 60deg 210deg, #ffffff40 225deg, transparent 240deg)'}} />
        <div style={{position: 'absolute', inset: 235, borderRadius: 300, background: GOLD, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><svg viewBox="-110 -110 220 220" width={150}><path d={starPath(95)} fill={RED} /><circle r={16} fill={INK} /></svg></div></div>
      <div style={{position: 'absolute', left: 110, top: 560, width: 780, height: 780, overflow: 'hidden', boxShadow: '0 40px 80px #000b', background: INK}}><Cloth amp={8} sp={0.04} /><div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 40%, #ffc83d00 20%, #2a0614cc 100%)'}} />
        <Img src={staticFile('cut/gold.png')} style={{position: 'absolute', width: 860, left: -40, top: -6}} /><div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 190, background: 'linear-gradient(transparent, #1a0410 60%)'}} /><div style={{position: 'absolute', left: 0, right: 0, bottom: 14, textAlign: 'center', fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 82, color: GOLD}}>Yulduz Usmonova</div></div>
    </div>
    <Slam t="ILK ALBOMI" at={5} to={len + 6} y={210} size={230} step={0.7} />
    <Slam t="«MAYDA»" at={f(1.02)} to={len + 6} y={1385} size={275} color={GOLD} from="big" step={0.5} />
  </AbsoluteFill>;
};

/** 0:30.0 Toshkentdan Olmaotaga ip tortiladi */
export const Route: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const pr = geoMercator().center([72.2, 41.7]).scale(3700).translate([540, 860]); const p = geoPath(pr); const k = L(fr, 3, 24, 0, 1, io);
  const it = geoInterpolate(TAS, ALA); const q = (t: number) => {const a = pr(it(t))!; return [a[0], a[1] - Math.sin(Math.PI * t) * 190] as const;}; const P = Array.from({length: 40}, (_, i) => q((i / 39) * k)); const a = pr(TAS)!, b = pr(ALA)!; const h = P[39];
  return <AbsoluteFill style={{background: '#eadcbd'}}><AbsoluteFill style={{background: 'repeating-linear-gradient(0deg,#6b4a1e12 0 3px,transparent 3px 10px),repeating-linear-gradient(90deg,#6b4a1e10 0 3px,transparent 3px 14px)'}} />
    <div style={{position: 'absolute', inset: 0, transformOrigin: '60% 40%', transform: `perspective(1500px) rotateX(${L(fr, 0, len, 32, 20, lin)}deg) scale(${1.18 + fr * 0.004}) translateX(${L(fr, 0, len, 40, -50, io)}px)`}}><Svg><TextureDefs />
      {land.filter((g) => [...CA, 'China'].includes(g.properties.name)).map((g, i) => {const n = g.properties.name; return <path key={i} d={p(g) || ''} fill={n === 'Kazakhstan' ? '#53b8c4' : n === 'Uzbekistan' ? 'url(#ik2)' : '#d3bd8e'} stroke="#5d3b17" strokeWidth={6} strokeDasharray="18 12" />;})}
      <path d={'M' + P.map((v) => v.join(' ')).join('L')} stroke="#7d0f26" strokeWidth={20} fill="none" strokeLinecap="round" transform="translate(6 12)" opacity={0.3} /><path d={'M' + P.map((v) => v.join(' ')).join('L')} stroke={RED} strokeWidth={17} fill="none" strokeLinecap="round" strokeDasharray="42 16" />
      <circle cx={a[0]} cy={a[1]} r={26} fill={INK} stroke="#fff" strokeWidth={9} />{k > 0.97 ? <g transform={`translate(${b[0]} ${b[1]}) scale(${pop(fr - 23, 8)})`}><path d={starPath(82)} fill={GOLD} stroke={INK} strokeWidth={9} /></g> : <g transform={`translate(${h[0]} ${h[1]}) rotate(40)`}><path d="M0 -70 L9 40 L0 56 L-9 40Z" fill="#8a919c" stroke={INK} strokeWidth={3} /></g>}
      <text x={a[0] - 60} y={a[1] + 82} textAnchor="start" fontFamily="Montserrat" fontWeight={900} fontSize={46} fill={INK}>TOSHKENT</text></Svg></div>
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(40,16,8,.85) 14%, transparent 42%)'}} /><Slam t="OLMAOTA" at={f(0.3)} to={len + 6} y={1300} size={340} color={GOLD} step={0.6} />
  </AbsoluteFill>;
};

/** 0:33.7 Shohsupa: 2-o‘rin */
export const Podium: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const up = (d: number) => pop(fr - d, 13, 120); const lit = L(fr, 4, 12, 0, 1);
  const Box = ({x, h, n, d, on}: {x: number; h: number; n: string; d: number; on?: boolean}) => {const y = 1920 - h * up(d); return <g><polygon points={`${x},${y} ${x + 330},${y} ${x + 290},${y - 70} ${x + 40},${y - 70}`} fill={on ? '#fff' : '#4b3a78'} /><rect x={x} y={y} width={330} height={h + 80} fill={on ? 'url(#sil)' : '#2c1e50'} /><text x={x + 165} y={y + 265} textAnchor="middle" fontFamily="Anton" fontSize={250} fill={on ? INK : '#57458a'}>{n}</text></g>;};
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 40% 40%, #4b2a9a, #0d0722)'}}><Rays c="#ffffff2a" y={40} o={lit} /><Bokeh c="#cfd8ff" />
    <Svg><defs><linearGradient id="sil" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stopColor="#fff" /><stop offset=".45" stopColor="#b9c2d3" /><stop offset="1" stopColor="#eef2fb" /></linearGradient></defs>
      <Box x={735} h={360} n="3" d={0} /><Box x={400} h={720} n="1" d={2} /></Svg>
    <Cut n="hat" x={330} y={455 + (1 - up(6)) * 1300} w={760} />
    <Svg><Box x={65} h={530} n="2" d={5} on /></Svg>
    <Svg>{Array.from({length: 46}, (_, i) => {const t = fr - 14 - random(`t${i}`) * 8; if (t < 0) return null; const x = 330 + (random(`x${i}`) - 0.5) * 60 + (random(`v${i}`) - 0.5) * 46 * t; const y = 900 - 48 * t * (0.6 + random(`u${i}`) * 0.6) + 1.15 * t * t; return <rect key={i} x={x} y={y} width={22} height={34} fill={[GOLD, RED, '#fff', '#36d6c8'][i % 4]} transform={`rotate(${t * 14 + i * 40} ${x} ${y})`} />;})}</Svg>
    <Slam t="IKKINCHI O‘RIN" at={1} to={len + 6} y={205} size={215} color={PAPER} step={0.5} />
  </AbsoluteFill>;
};

/** 0:36.4 Sokin ip birdan portlaydi */
export const Shock: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const hit = fr - f(0.92); const A = hit < 0 ? 5 : 430 * Math.exp(-hit / 20);
  const line = (o: number) => 'M' + Array.from({length: 73}, (_, j) => {const x = j * 15; const e = Math.exp(-(((x - 540) / 300) ** 2)); return `${x} ${(960 + Math.sin(x / 23 + fr * 1.9 + o) * A * e + (hit > 0 ? (random(`z${j}${fr}${o}`) - 0.5) * A * 0.5 * e : 0)).toFixed(1)}`;}).join('L');
  return <AbsoluteFill style={{background: hit < 0 ? '#050308' : 'radial-gradient(70% 50% at 50% 50%, #ff3b52, #3a0618 70%)'}}>
    {hit >= 0 ? <><Rays c="#ffd25e66" y={50} sp={2} /><Cloth amp={90} sp={0.4} style={{clipPath: `circle(${L(hit, 0, 16, 0, 78)}% at 50% 50%)`, opacity: L(hit, 10, 26, 0.95, 0.42, lin)}} /></> : null}
    <Svg>{(hit < 0 ? [0] : [0, 2, 4]).map((o) => <path key={o} d={line(o)} stroke={hit < 0 ? GOLD : ['#fff', GOLD, INK][o / 2]} strokeWidth={hit < 0 ? 7 : 13} fill="none" style={{filter: 'drop-shadow(0 0 18px #ffb21e)'}} />)}</Svg>
    <Slam t="HECH KIM" at={1} to={f(0.9)} y={600} size={250} step={0.5} /><Slam t="KUTMAGAN" at={f(0.46)} to={f(0.92)} y={1060} size={250} color={GOLD} step={0.4} />
    <Slam t="VOQEA!" at={f(0.94)} to={len + 6} y={430} size={420} from="big" step={0.4} /><Slam t="YUZ BERDI" at={f(1.4)} to={len + 6} y={1230} size={270} color={GOLD} step={0.5} />
    <AbsoluteFill style={{background: '#fff', opacity: L(hit, 0, 5, hit >= 0 ? 0.9 : 0, 0, lin)}} />
  </AbsoluteFill>;
};

/** 0:38.6 Ikki til — ikki ip, bitta qo‘shiq */
export const Lang: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const e = L(fr, 0, 12, 0, 1); const m = L(fr, 34, 50, 0, 1, io);
  const w = (y0: number, o: number) => 'M' + Array.from({length: 55}, (_, j) => {const x = j * 20; return `${x} ${(960 + (y0 - 960) * (1 - m) + Math.sin(x / 48 + fr / 2.4 + o) * (46 + 34 * Math.sin(x / 170 + fr / 7))).toFixed(1)}`;}).join('L');
  return <AbsoluteFill style={{background: INK}}>
    <AbsoluteFill style={{clipPath: 'polygon(0 0,100% 0,100% 45%,0 55%)', transform: `translateX(${(1 - e) * -100}%)`}}><Clip id="x_wish2" style={{transform: `translateY(-14%) scale(${1.12 + fr * 0.0015})`, filter: 'hue-rotate(-12deg) contrast(1.05)'}} /></AbsoluteFill>
    <AbsoluteFill style={{clipPath: 'polygon(0 55.5%,100% 45.5%,100% 100%,0 100%)', transform: `translateX(${(1 - e) * 100}%)`}}><Clip id="x_wish" style={{transform: `translateY(24%) scale(${1.12 + fr * 0.0015})`}} /></AbsoluteFill>
    <Svg><path d={w(800, 0)} stroke="#fff" strokeWidth={15} fill="none" style={{filter: 'drop-shadow(0 4px 10px #000)'}} /><path d={w(1120, 2)} stroke={GOLD} strokeWidth={15} fill="none" style={{filter: 'drop-shadow(0 4px 10px #000)'}} /></Svg>
    <Tag t="INGLIZ TILIDA" at={f(0.36)} to={len + 6} y={250} size={84} bg="#1d3fae" color="#fff" rot={-5} x={-130} /><Tag t="O‘ZBEK TILIDA" at={f(1.02)} to={len + 6} y={1490} size={84} rot={-5} x={110} />
  </AbsoluteFill>;
};

/** 0:40.5 Bitta televizordan butun devorga: qo‘shiq tarqaladi */
export const TvWall: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const z = L(fr, 14, 52, 2.55, 1, io) + fr * 0.0006;
  const tv = (c: number, r: number, on: number) => <div key={`${c}${r}`} style={{position: 'absolute', left: 540 + c * 400 - 185, top: 900 + r * 400 - 175, width: 370, height: 350, borderRadius: 34, background: 'linear-gradient(160deg,#7c452a,#3f2012)', boxShadow: 'inset 0 4px 0 #b87650, 0 16px 24px #0009'}}>
    <div style={{position: 'absolute', left: 22, top: 22, width: 326, height: 262, borderRadius: 40, overflow: 'hidden', background: '#0c1016'}}><div style={{position: 'absolute', inset: 0, opacity: on}}><Clip id={(c + r) % 2 ? 'x_tv2' : 'x_tv1'} style={{transform: `scale(${1.03 + fr * 0.0006})`}} /></div><div style={{position: 'absolute', inset: 0, background: `repeating-linear-gradient(0deg, rgba(0,0,0,.22) 0 2px, transparent 2px 5px), linear-gradient(130deg, rgba(255,255,255,.28), transparent 36%)`}} /></div>
    <div style={{position: 'absolute', left: 30, bottom: 18, width: 190, height: 26, background: 'repeating-linear-gradient(90deg,#1e0d06 0 6px,#6b3a22 6px 12px)'}} />{[250, 305].map((x) => <div key={x} style={{position: 'absolute', left: x, bottom: 12, width: 38, height: 38, borderRadius: 40, background: 'radial-gradient(circle at 35% 30%,#f2dcb4,#76512e)'}} />)}</div>;
  return <AbsoluteFill style={{background: '#160a08'}}><div style={{position: 'absolute', inset: 0, transformOrigin: '50% 46.9%', transform: `scale(${z}) rotate(${L(fr, 0, 50, -5, 0, io)}deg)`}}>{[-2, -1, 0, 1, 2].flatMap((r) => [-1, 0, 1].map((c) => tv(c, r, c || r ? L(fr, 18 + (Math.abs(c) + Math.abs(r)) * 5, 21 + (Math.abs(c) + Math.abs(r)) * 5, 0, 1, lin) : 1)))}</div>
    <AbsoluteFill style={{background: 'radial-gradient(60% 45% at 50% 47%, transparent 40%, rgba(10,3,4,.6))'}} />
    {fr > 26 ? <AbsoluteFill style={{background: 'rgba(12,4,8,.42)', opacity: L(fr, 28, 34, 0, 1)}} /> : null}
    <Slam t="I WISH" at={f(0.96)} to={len + 6} y={500} size={330} from="left" step={0.5} /><Slam t="YOU WERE" at={f(1.3)} to={len + 6} y={840} size={300} from="left" step={0.4} /><Slam t="HERE" at={f(1.72)} to={len + 6} y={1150} size={430} color={GOLD} from="big" step={0.6} />
  </AbsoluteFill>;
};

const EU: [number, number][] = [[-0.12, 51.5], [2.35, 48.85], [13.4, 52.5], [4.9, 52.4], [12.5, 41.9], [18.07, 59.3], [-3.7, 40.4], [16.4, 48.2]];
/** 0:44.3 Yevropaga cho‘zilgan iplar */
export const Europe: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const pr = geoMercator().center([14, 50]).scale(1050).translate([540, 830]); const p = geoPath(pr); const o: [number, number] = [1300, 1230];
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 45% 42%, #1c3f9c, #070c24)'}}><div style={{position: 'absolute', inset: 0, transform: `perspective(1500px) rotateX(24deg) scale(${1.2 + fr * 0.004})`}}><Svg>
    {land.map((g, i) => <path key={i} d={p(g) || ''} fill="#24489f" stroke="#6c92ea" strokeWidth={2.5} />)}
    {EU.map((c, i) => {const q = pr(c)!; const k = L(fr, 1 + i * 2, 12 + i * 2, 0, 1); return <g key={i}><path d={`M${o[0]} ${o[1]} Q${(o[0] + q[0]) / 2} ${Math.min(o[1], q[1]) - 260} ${q[0]} ${q[1]}`} stroke={i % 2 ? GOLD : '#ff5470'} strokeWidth={8} fill="none" pathLength={1} strokeDasharray={`${k} 2`} /><circle cx={q[0]} cy={q[1]} r={k > 0.98 ? 22 + (fr % 12) * 4 : 0} fill="none" stroke="#fff" strokeWidth={6} opacity={1 - (fr % 12) / 12} /><path d={starPath(42)} transform={`translate(${q[0]} ${q[1]}) scale(${pop(fr - 11 - i * 2, 8)})`} fill={GOLD} stroke="#fff" strokeWidth={5} /></g>;})}</Svg></div>
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(5,8,26,.9) 14%, transparent 42%)'}} /><Slam t="YEVROPA" at={1} to={len + 6} y={1300} size={360} color={PAPER} step={0.5} />
  </AbsoluteFill>;
};

/** 0:45.5 Chart: qo‘shiq yuqoriga ko‘tariladi (aniq o‘rin aytilmagan, raqam yozilmaydi) */
export const Chart: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const pos = L(fr, 14, 46, 6, 0.0, io); const H = 132;
  return <AbsoluteFill style={{background: 'linear-gradient(160deg,#3a0f5e,#0e0620)'}}><Rays c="#ff3b5222" y={20} />
    <Slam t="POP-CHART" at={0} to={len + 6} y={205} size={230} step={0.4} />
    <div style={{position: 'absolute', left: 80, right: 80, top: 520, height: 8 * H, transform: `perspective(1600px) rotateY(${L(fr, 0, 60, -14, 4, lin)}deg)`}}>
      {Array.from({length: 6}, (_, i) => {const y = (i + (pos <= i + 0.5 ? 1 : 0)) * H; const sm = L(pos, i, i + 1, (i + 1) * H, i * H, lin); return <div key={i} style={{position: 'absolute', left: 0, right: 0, top: sm + (y - y), height: H - 18, borderRadius: 22, background: '#ffffff14', display: 'flex', alignItems: 'center', gap: 30, padding: '0 34px'}}><div style={{width: 78, height: 78, borderRadius: 14, background: `hsl(${200 + i * 24} 45% 45%)`}} /><div style={{height: 26, width: 330 + random(`w${i}`) * 260, borderRadius: 14, background: '#ffffff33'}} /></div>;})}
      <div style={{position: 'absolute', left: -26, right: -26, top: pos * H - 12, height: H + 6, borderRadius: 26, background: `linear-gradient(90deg, ${GOLD}, #ff9d2e)`, boxShadow: '0 20px 60px rgba(255,180,40,.5)', display: 'flex', alignItems: 'center', gap: 26, padding: '0 30px'}}><div style={{position: 'relative', width: 116, height: 116, borderRadius: 18, overflow: 'hidden', background: RED, flex: 'none'}}><Img src={staticFile('cut/wish.png')} style={{width: 150, position: 'absolute', left: -16, top: 0}} /></div><div style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: 52, color: INK, whiteSpace: 'nowrap'}}>I Wish You Were Here</div><svg viewBox="0 0 40 40" width={72} style={{marginLeft: 'auto', transform: `translateY(${Math.sin(fr / 1.8) * 9}px)`}}><path d="M20 4 L38 30 H2Z" fill={RED} /></svg></div>
    </div>
    <Slam t="YUQORIDA!" at={f(1.45)} to={len + 6} y={1450} size={240} color={GOLD} from="big" step={0.4} />
  </AbsoluteFill>;
};

/** 0:47.6 Ip bo‘ylab yillar: 1963 → 1990 → 2002 */
export const Timeline: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const X = [540, 1640, 2900]; const cx = interpolate(fr, [0, 5, 13, 16, 28], [540, 560, 1640, 1690, 2900], {...cl, easing: io}); const v = Math.abs(fr - 9) < 4 || Math.abs(fr - 22) < 5;
  const y = (x: number) => 960 + Math.sin(x / 330) * 120;
  return <AbsoluteFill style={{background: '#1c0b2e'}}><Cloth tex="atlas_dark" amp={20} style={{opacity: 0.7}} /><AbsoluteFill style={{background: 'radial-gradient(70% 45% at 50% 50%, transparent, #0b0416 90%)'}} />
    <div style={{position: 'absolute', inset: 0, transform: `translateX(${540 - cx}px)`, filter: v ? 'url(#wb1)' : undefined}}><Svg><path d={'M' + Array.from({length: 120}, (_, i) => `${-100 + i * 30} ${y(-100 + i * 30).toFixed(1)}`).join('L')} stroke={GOLD} strokeWidth={14} fill="none" style={{filter: 'drop-shadow(0 0 18px #ffb21e)'}} />
      {X.map((x, i) => <g key={i} transform={`translate(${x} ${y(x)})`}><path d={starPath(i === 2 ? 120 * (1 + 0.5 * pop(fr - 27, 7)) : 90)} fill={i === 2 ? GOLD : RED} stroke="#fff" strokeWidth={10} strokeLinejoin="round" /></g>)}</Svg>
      {['1963', '1990', '2002'].map((t, i) => <div key={t} style={{position: 'absolute', left: X[i] - 540, width: 1080, top: y(X[i]) - (i === 2 ? 690 : 520), textAlign: 'center', fontFamily: 'Anton', fontSize: i === 2 ? 430 : 320, color: i === 2 ? GOLD : PAPER, lineHeight: 1.1, textShadow: '0 14px 50px #000'}}>{t}</div>)}</div>
  </AbsoluteFill>;
};

/** 0:50.4 Malika: atlas pardalar ochiladi, toj qo‘nadi */
export const Queen: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const o = L(fr, 2, 24, 0, 1, io); const d = L(fr, 20, 32, 0, 1, Easing.in(Easing.quad)); const hit = fr - 32; const b = hit > 0 ? Math.exp(-hit / 5) * Math.sin(hit) * 10 : 0; const z = 1 + L(fr, 0, len + 6, 0, 0.1, lin);
  return <AbsoluteFill style={{background: 'radial-gradient(70% 55% at 50% 42%, #ffcf5c, #a63a14 45%, #2a0716 85%)'}}><Rays c="#fff3c066" y={42} sp={0.8} /><Bokeh c="#fff2b8" o={0.8} />
    <div style={{position: 'absolute', inset: 0, transformOrigin: '50% 45%', transform: `scale(${z})`}}>
      <Svg>{[0, 1, 2].map((i) => <ellipse key={i} cx={540} cy={1660 + i * 60} rx={380 + i * 130} ry={70 + i * 16} fill={['#ffe9a8', '#c4281f', '#7c1122'][i]} />).reverse()}</Svg>
      <Cut n="queen" x={490} y={610} w={490} /><Crown w={158} style={{left: 543 - 79, top: L(d, 0, 1, 250, 534, lin) + b, transform: `rotate(${b * 0.6}deg)`, opacity: L(fr, 12, 18, 0, 1), filter: 'drop-shadow(0 0 26px #ffd25e)'}} />
      {hit > 0 && hit < 24 ? <Svg>{Array.from({length: 20}, (_, i) => {const a = (i / 20) * 6.28; const r = ease(hit / 24) * 560; return <path key={i} d={starPath(24)} transform={`translate(${540 + Math.cos(a) * r} ${600 + Math.sin(a) * r}) rotate(${fr * 10})`} fill="#fff" opacity={1 - hit / 24} />;})}</Svg> : null}</div>
    {[-1, 1].map((s) => <div key={s} style={{position: 'absolute', top: 0, bottom: 0, width: 560, left: s < 0 ? 0 : 520, transform: `translateX(${s * o * 415}px)`, overflow: 'hidden', boxShadow: '0 0 60px #000c'}}><Cloth amp={18} sp={0.2} phase={s} /></div>)}
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(30,5,14,.92) 14%, transparent 36%)'}} />
    <Slam t="UNVONI BERILDI" at={f(1.08)} to={len + 6} y={225} size={168} step={0.4} /><Slam t="SAN’AT MALIKASI" at={f(0.3)} to={len + 6} y={1400} size={270} color={GOLD} step={0.6} />
  </AbsoluteFill>;
};

/** 0:52.9 Shuhratning narx yorlig‘i */
export const Price: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const sw = Math.sin((fr - 6) / 8) * 26 * Math.exp(-fr / 45); const t = f(1.14); const flip = L(fr, t - 6, t + 6, 0, 180, io); const back = flip > 90;
  return <AbsoluteFill style={{background: '#08060c'}}><AbsoluteFill style={{background: 'radial-gradient(55% 34% at 50% 32%, #57406e, transparent)', opacity: fr % 29 === 9 || fr % 29 === 11 ? 0.4 : 1}} />
    <Svg><polygon points="470,-20 610,-20 900,1000 180,1000" fill="#ffe9b0" opacity={0.1} /></Svg>
    <Crown w={600} style={{left: 240, top: 500 + Math.sin(fr / 14) * 8, filter: `brightness(${L(fr, 0, 50, 1.05, 0.6, lin)}) drop-shadow(0 30px 40px #000)`}} />
    <div style={{position: 'absolute', left: 540, top: 800, transformOrigin: '0 0', transform: `rotate(${sw}deg)`}}><div style={{position: 'absolute', left: -3, top: 0, width: 6, height: 190, background: GOLD}} />
      <div style={{position: 'absolute', left: -290, top: 170, width: 580, height: 330, transform: `perspective(1400px) rotateY(${flip}deg)`}}><div style={{position: 'absolute', inset: 0, background: back ? RED : PAPER, borderRadius: 34, boxShadow: '0 40px 80px #000', display: 'flex', alignItems: 'center', justifyContent: 'center', transform: back ? 'scaleX(-1)' : undefined}}><div style={{position: 'absolute', left: 272, top: 20, width: 36, height: 36, borderRadius: 40, background: '#08060c'}} /><div style={{fontFamily: 'Anton', fontSize: back ? 200 : 168, color: back ? '#fff' : INK, marginTop: 34}}>{back ? 'NARXI' : 'SHUHRAT'}</div></div></div></div>
    <Slam t="AMMO…" at={1} to={f(0.75)} y={225} size={250} />
  </AbsoluteFill>;
};

/** 0:56.9 Sham o‘chadi */
export const Candle: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const out = L(fr, 9, 14, 1, 0, lin); const fl = 1 + Math.sin(fr * 1.7) * 0.07;
  return <AbsoluteFill style={{background: '#070508'}}><AbsoluteFill style={{opacity: out * fl, background: 'radial-gradient(60% 38% at 50% 44%, #b8641a99, transparent)'}} />
    <Svg style={{transformOrigin: '50% 48%', transform: `scale(${1.35 - fr * 0.007})`}}><rect x={450} y={960} width={180} height={960} rx={20} fill={`rgb(${70 + 150 * out},${64 + 130 * out},${62 + 90 * out})`} /><ellipse cx={540} cy={962} rx={90} ry={22} fill={`rgb(${90 + 165 * out},${84 + 140 * out},${80 + 90 * out})`} /><path d="M540 962 V905" stroke="#1b1210" strokeWidth={10} />
      <g transform={`translate(540 915) scale(${fl * out} ${out * (2 - fl)}) skewX(${Math.sin(fr) * 5 + (1 - out) * 30})`}><path d="M0 0 C-80 -70 -40 -170 0 -270 C40 -170 80 -70 0 0Z" fill="#ff9d2e" /><path d="M0 0 C-42 -40 -22 -100 0 -160 C22 -100 42 -40 0 0Z" fill="#fff3c0" /></g>
      {fr > 12 ? [0, 1].map((i) => <path key={i} d={`M540 900 C ${500 + i * 60} ${780 - fr * 4} ${600 - i * 90} ${640 - fr * 5} ${540 + Math.sin(fr / 4 + i) * 110} ${520 - fr * 9}`} stroke="#cfc9d6" strokeWidth={14 + i * 12} fill="none" strokeLinecap="round" opacity={L(fr, 12, 18, 0, 0.7) * L(fr, 30, 50, 1, 0.45, lin)} style={{filter: 'blur(9px)'}} />) : null}</Svg>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1290, textAlign: 'center', fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 122, lineHeight: 1.1, color: PAPER, opacity: L(fr, 8, 18, 0, 1), transform: `scale(${1 + fr * 0.0025})`, textShadow: '0 6px 40px #000'}}>akasi<br />vafot etdi</div>
  </AbsoluteFill>;
};

/** 0:58.1 Safdagi bitta bo‘sh joy */
export const Empty: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const z = L(fr, 0, len + 8, 1, 1.32, io);
  const man = (x: number, s: number, i: number, c: string) => <g key={i} transform={`translate(${x} 1180) scale(${s}) translate(0 ${Math.sin(fr / 22 + i) * 3})`}><path d="M-120 520 C-132 130 -92 70 -34 52 V10 H34 V52 C92 70 132 130 120 520Z" fill={c} /><ellipse cy={-30} rx={56} ry={68} fill={c} /><path d="M-60 -48 Q-52 -112 0 -116 Q52 -112 60 -48 Q0 -64 -60 -48Z" fill="#050407" /><path d="M-59 -52 Q0 -68 59 -52" stroke="#8b8494" strokeWidth={5} fill="none" /></g>;
  return <AbsoluteFill style={{background: 'linear-gradient(#5a6472,#8d929b 48%,#2c2a30 72%,#121015)'}}><AbsoluteFill style={{transformOrigin: '54% 62%', transform: `scale(${z})`}}>
    <Svg style={{filter: 'blur(3px)'}}>{Array.from({length: 8}, (_, i) => man(20 + i * 150, 0.72, i + 10, '#3b3b46'))}</Svg>
    <Svg><defs><linearGradient id="gap" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#ffe9b0" stopOpacity="0" /><stop offset="1" stopColor="#ffe9b0" stopOpacity=".62" /></linearGradient></defs>
      {[60, 285, 805, 1030].map((x, i) => man(x, 1.02, i, '#15131a'))}
      <polygon points="500,300 600,300 690,1720 410,1720" fill="url(#gap)" opacity={L(fr, 14, 34, 0, 1)} /><ellipse cx={548} cy={1720} rx={140} ry={28} fill="#ffe9b0" opacity={L(fr, 14, 34, 0, 0.55)} />
      <path d={`M548 -20 C 520 300 580 600 ${548 + Math.sin(fr / 10) * 16} 940`} stroke={GOLD} strokeWidth={6} fill="none" /><path d={`M${548 + Math.sin(fr / 10) * 16} 940 l-16 44 m16 -44 l4 52 m-4 -52 l22 40`} stroke={GOLD} strokeWidth={3} /></Svg></AbsoluteFill>
    {Array.from({length: 60}, (_, i) => <div key={i} style={{position: 'absolute', width: 3, height: 70, background: '#ffffff30', left: random(`ra${i}`) * 1100, top: ((random(`rb${i}`) * 2000 + fr * 62) % 2000) - 60, transform: 'rotate(6deg)'}} />)}
    <AbsoluteFill style={{background: 'linear-gradient(to bottom, rgba(12,10,16,.62) 8%, transparent 34%)'}} />
    <Slam t="DAFN MAROSIMI" at={2} to={f(0.96)} y={290} size={200} step={0.5} /><Slam t="BOROLMAGAN" at={f(1.0)} to={len + 6} y={270} size={250} color={GOLD} step={0.5} />
  </AbsoluteFill>;
};

/** 1:01.8 5–6 ta taklifnoma */
export const Toys: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const n = Math.min(6, Math.max(0, Math.floor((fr + 1) / 4)));
  return <AbsoluteFill style={{background: INK}}><Clip id="x_toy" style={{transform: `scale(${1.15 + fr * 0.002})`, filter: 'blur(5px) brightness(.8) saturate(1.3)'}} /><AbsoluteFill style={{background: 'rgba(70,6,28,.42)'}} />
    {[0, 1, 2, 3, 4, 5].map((i) => {const s = pop(fr - 2 - i * 4, 12, 210); if (s <= 0) return null; const a = -30 + i * 12; return <div key={i} style={{position: 'absolute', left: 300, top: 560, width: 480, height: 690, transformOrigin: '50% 150%', transform: `rotate(${a * L(fr, 4, 30, 0.35, 1)}deg) translateY(${(1 - s) * -1500}px)`, background: PAPER, borderRadius: 20, boxShadow: '0 20px 50px #000a', overflow: 'hidden', opacity: i === 5 ? 1 : 1}}><div style={{position: 'absolute', inset: 0, opacity: 0.95}}><Cloth n={10} amp={0} /></div><div style={{position: 'absolute', inset: 44, background: PAPER, border: `5px solid ${GOLD}`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}><svg viewBox="0 0 120 70" width={210}><circle cx={44} cy={38} r={26} fill="none" stroke="#d79a16" strokeWidth={8} /><circle cx={78} cy={38} r={26} fill="none" stroke="#d79a16" strokeWidth={8} /></svg><div style={{fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 92, color: '#8f1530'}}>To‘y</div><div style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: 56, color: INK}}>№{i + 1}</div></div></div>;})}
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(20,3,10,.92) 14%, transparent 40%)'}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 185, textAlign: 'center', fontFamily: 'Anton', fontSize: 330, lineHeight: 1.05, color: PAPER, textShadow: '0 14px 50px #000', transform: `scale(${1 + 0.12 * Math.max(0, 1 - ((fr + 1) % 4) / 3) * (n < 6 ? 1 : 0)})`}}>{n >= 6 ? '5–6 TA' : Math.max(1, n)}</div>
    <Slam t="TO‘Y BIR KUNDA" at={f(0.6)} to={len + 6} y={1400} size={230} color={GOLD} step={0.4} />
  </AbsoluteFill>;
};

const Note: React.FC<{x: number; y: number; r: number; c: string}> = ({x, y, r, c}) => <g transform={`translate(${x} ${y}) rotate(${r})`}><rect x={-230} y={-105} width={460} height={210} rx={10} fill="#0005" transform="translate(6 14)" /><rect x={-230} y={-105} width={460} height={210} rx={10} fill={c} stroke="#ffffff88" strokeWidth={4} /><rect x={-206} y={-82} width={412} height={164} fill="none" stroke="#ffffff66" strokeWidth={3} /><circle r={56} fill="#ffffff33" stroke="#fff8" strokeWidth={4} /><path d={starPath(38)} fill="#fff9" /></g>;
/** 1:03.7 Buyurtmachilar pulni oldindan to‘lab qo‘ygan */
export const Money: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const B = f(1.12); const st = fr - f(2.02); const s = pop(st, 10, 340); const shake = fr < B ? Math.sin(fr * 2.6) * 7 : 0;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 48%, #1c6b57, #06211b)'}}><AbsoluteFill style={{background: 'repeating-linear-gradient(45deg,#ffffff07 0 4px,transparent 4px 16px)'}} />
    {fr < B + 6 ? <div style={{position: 'absolute', inset: 0, transform: `translateY(${L(fr, B - 4, B + 6, 0, 1700, easeIn)}px)`}}>
      <Svg><g transform={`translate(540 960) scale(${pop(fr, 12) * 1.5}) rotate(${shake})`}><path d="M-190 120 Q-200 10 -110 -10 H110 Q200 10 190 120 V190 H-190Z" fill="#b5122f" /><circle cy={95} r={78} fill={PAPER} />{Array.from({length: 10}, (_, i) => <circle key={i} cx={Math.cos(i * 0.6 - 1.2) * 54} cy={95 + Math.sin(i * 0.6 - 1.2) * 54} r={11} fill={INK} />)}<g transform={`translate(0 ${-Math.abs(Math.sin(fr * 1.3)) * 22}) rotate(${shake * 0.7})`}><path d="M-230 -30 Q-240 -120 -120 -110 H120 Q240 -120 230 -30 Q190 -6 130 -34 V-58 H-130 V-34 Q-190 -6 -230 -30Z" fill="#d91c40" /></g></g>
        {[0, 1, 2].map((i) => {const r = ((fr * 14 + i * 150) % 450) + 330; return <circle key={i} cx={540} cy={960} r={r} fill="none" stroke="#fff" strokeWidth={8} opacity={(1 - (r - 330) / 450) * 0.55} />;})}</Svg>
      <Slam t="BUYURTMACHILAR" at={1} to={B + 4} y={330} size={215} step={0.4} /></div> : null}
    <Svg style={{transformOrigin: '50% 55%', transform: `scale(${1 + Math.max(0, fr - B) * 0.0014 + (st > 0 ? 0.05 * Math.exp(-st / 4) : 0)})`}}>{Array.from({length: 26}, (_, i) => {const t = L(fr, B + i * 0.9, B + 9 + i * 0.9, 0, 1, Easing.in(Easing.quad)); if (t <= 0) return null; const r = (random(`nr${i}`) - 0.5) * 50; return <Note key={i} x={540 + (random(`nx${i}`) - 0.5) * 520} y={1060 + (random(`ny${i}`) - 0.5) * 560 - (1 - t) * 1500} r={r + (1 - t) * 120} c={['#2f8f6f', '#3a7fb0', '#b0713a', '#7a4fae'][i % 4]} />;})}</Svg>
    <Slam t="PULNI OLDINDAN" at={B + 2} to={len + 6} y={270} size={215} step={0.5} />
    {st >= 0 ? <div style={{position: 'absolute', left: 70, right: 70, top: 900, transform: `rotate(-11deg) scale(${2.2 - 1.2 * s})`, opacity: Math.min(1, s * 2)}}><div style={{border: `20px solid ${RED}`, borderRadius: 34, padding: '4px 0 20px', textAlign: 'center', fontFamily: 'Anton', fontSize: 205, lineHeight: 1.12, color: RED, background: 'rgba(255,246,230,.94)', boxShadow: '0 30px 70px #0009'}}>TO‘LANGAN</div></div> : null}
  </AbsoluteFill>;
};

/** 1:10.5 Ortga aylanayotgan vaqt */
export const Clock: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const a = -L(fr, 0, len + 8, 0, 900, Easing.bezier(0.3, 0, 0.6, 1));
  return <AbsoluteFill style={{background: '#100a1c'}}><Cloth tex="atlas_dark" amp={14} style={{opacity: 0.5}} /><AbsoluteFill style={{background: 'radial-gradient(60% 40% at 50% 46%, #6a4a1a88, #0a0612 80%)'}} />
    <Svg style={{transformOrigin: '50% 46%', transform: `scale(${L(fr, 0, 14, 1.9, 1.05) + fr * 0.003}) rotate(${-8 + fr * 0.2}deg)`}}><circle cx={540} cy={880} r={440} fill="#1b1230" stroke={GOLD} strokeWidth={22} /><circle cx={540} cy={880} r={400} fill={PAPER} />
      {Array.from({length: 60}, (_, i) => <rect key={i} x={i % 5 ? 537 : 531} y={500} width={i % 5 ? 6 : 18} height={i % 5 ? 24 : 60} fill={INK} transform={`rotate(${i * 6} 540 880)`} />)}
      {[1, 2, 3, 4, 5].map((g) => <rect key={g} x={530} y={545} width={20} height={335} fill={RED} opacity={0.13} transform={`rotate(${a + g * 6} 540 880)`} />)}
      <rect x={526} y={660} width={28} height={250} rx={14} fill={INK} transform={`rotate(${a / 12 - 40} 540 880)`} /><rect x={530} y={545} width={20} height={370} rx={10} fill={RED} transform={`rotate(${a} 540 880)`} /><circle cx={540} cy={880} r={34} fill={GOLD} stroke={INK} strokeWidth={8} /></Svg>
    <Slam t="O‘Z VAQTIDA" at={f(0.3)} to={len + 6} y={1420} size={250} color={GOLD} step={0.5} />
  </AbsoluteFill>;
};

/** 1:12.0 Ochilib, yana yopilgan kitob */
export const Book: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const o = L(fr, 1, 14, 0, 1, io) * L(fr, 40, 54, 1, 0, io); const du = L(fr, 50, 80, 0, 1, lin);
  return <AbsoluteFill style={{background: `radial-gradient(75% 50% at 50% 55%, rgb(${40 + 110 * o},${26 + 70 * o},${30 + 6 * o}), #0a0610)`}}><Rays o={o} y={56} c="#ffe08a77" sp={0.8} /><Bokeh o={0.25 + o * 0.6} />
    <div style={{position: 'absolute', left: 540, top: 780, width: 0, height: 0, perspective: 2200, transform: `scale(${1.02 + fr * 0.0012}) translateX(${(1 - o) * -190}px)`}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 420, height: 600, background: 'linear-gradient(90deg,#d9c79c,#fff7e2 30%)', borderRadius: '0 14px 14px 0', boxShadow: `14px 18px 0 -2px #7a1026, 0 50px 80px #000c`}}>{Array.from({length: 11}, (_, i) => <div key={i} style={{position: 'absolute', left: 60, top: 70 + i * 44, width: i % 4 === 3 ? 170 : 300, height: 9, background: '#6b5836', opacity: 0.45}} />)}</div>
      <div style={{position: 'absolute', left: 0, top: 0, width: 420, height: 600, transformOrigin: '0 50%', transformStyle: 'preserve-3d', transform: `rotateY(${-178 * o}deg)`}}>
        <div style={{position: 'absolute', inset: '-8px -10px -18px 0', background: 'linear-gradient(120deg,#a8152f,#5e0a1c)', borderRadius: '0 18px 18px 0', backfaceVisibility: 'hidden', border: `6px solid ${GOLD}`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 190, color: GOLD}}>ILM</div>
        <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(90deg,#fff7e2 70%,#d9c79c)', borderRadius: '0 14px 14px 0', transform: 'rotateY(180deg)', backfaceVisibility: 'hidden'}}>{Array.from({length: 11}, (_, i) => <div key={i} style={{position: 'absolute', left: 60, top: 70 + i * 44, width: i % 4 === 2 ? 190 : 300, height: 9, background: '#6b5836', opacity: 0.45}} />)}</div></div></div>
    {Array.from({length: 40}, (_, i) => <div key={i} style={{position: 'absolute', left: 260 + random(`da${i}`) * 560, top: 700 + random(`db${i}`) * 700 + fr * 1.2 * random(`dc${i}`), width: 7, height: 7, borderRadius: 9, background: '#cbbda0', opacity: du * 0.65}} />)}
    <Slam t="ILM OLISHGA" at={0} to={f(1.3)} y={300} size={265} color={GOLD} step={0.5} /><Slam t="E’TIBOR" at={f(0.98) + 10} to={len + 6} y={240} size={270} step={0.5} /><Slam t="BERMAGAN" at={f(1.5)} to={len + 6} y={1500} size={250} color={RED} step={0.5} />
  </AbsoluteFill>;
};

/** 1:16.2 Oynadagi 20 yoshli Yulduz */
export const Mirror: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 1, 14, 120); const g = L(fr, 8, 20, 0, 1); const sl = ((fr * 26) % 1700) - 300; const nb = fr - f(1.05); const gone = fr >= f(1.95);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 60% 40%, #3f2a63, #0c0717)'}}><Bokeh o={0.35} />
    <div style={{position: 'absolute', left: 350, top: 430, width: 650, height: 900, borderRadius: '330px 330px 40px 40px', background: 'linear-gradient(150deg,#ffe08a,#a8660c 50%,#ffe9ae)', padding: 30, boxSizing: 'border-box', boxShadow: '0 40px 90px #000b', transform: `perspective(1600px) rotateY(${-13 + fr * 0.06}deg) scale(${s})`}}><div style={{position: 'relative', width: '100%', height: '100%', overflow: 'hidden', borderRadius: '300px 300px 20px 20px', background: 'linear-gradient(#cfd9e6,#75859c)'}}>
      <Img src={staticFile('cut/park.png')} style={{position: 'absolute', width: 900, left: -200, top: 150, opacity: g, filter: `sepia(.3) saturate(.9) blur(${(1 - g) * 14}px)`}} /><div style={{position: 'absolute', left: sl, top: -100, width: 150, height: 1300, background: 'linear-gradient(90deg,transparent,#ffffff66,transparent)', transform: 'rotate(18deg)'}} /></div></div>
    <Cut n="now" x={390} y={930 + (1 - pop(fr - 3, 14, 110)) * 900} w={900} style={{filter: 'brightness(1.35) saturate(.85) drop-shadow(0 20px 40px #000)'}} />
    <Tag t="20 YOSHLI YULDUZ" at={1} to={len + 6} y={345} size={66} x={90} />
    {nb >= 0 ? <div style={{position: 'absolute', left: 60, top: 700, transformOrigin: '40% 120%', transform: `scale(${gone ? L(fr, f(1.95), f(1.95) + 5, 1, 0, easeIn) : pop(nb, 11)})`}}><svg viewBox="0 0 330 250" width={400}><path d="M40 10 H290 Q320 10 320 40 V150 Q320 180 290 180 H180 L130 240 L128 180 H40 Q10 180 10 150 V40 Q10 10 40 10Z" fill="#fff" />{[0, 1, 2].map((i) => <circle key={i} cx={95 + i * 70} cy={96 - Math.max(0, Math.sin(fr / 2.4 - i)) * 18} r={19} fill={INK} />)}</svg></div> : null}
    <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(8,4,16,.9) 10%, transparent 34%)'}} /><Slam t="GAPI YO‘Q" at={f(1.72)} to={len + 6} y={1420} size={310} color={GOLD} step={0.4} />
  </AbsoluteFill>;
};

const SONGS: [string, string][] = [['x_wish', 'I Wish You Were Here'], ['x_hamroz', 'Hamroz'], ['x_sevgi', 'Sevgijon'], ['x_layli', 'Layli']];
/** 1:23.1 Qo‘shiqlar karuseli */
export const Songs: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const p = interpolate(fr, [0, 8, 20, 26, 38, 44, 56, 62, 76], [0, 0, 1, 1, 2, 2, 3, 3, 3], {...cl, easing: io});
  return <AbsoluteFill style={{background: INK}}><Cloth amp={24} sp={0.08} style={{opacity: 0.55, transform: 'scale(1.1)'}} /><AbsoluteFill style={{background: 'radial-gradient(75% 55% at 50% 50%, rgba(60,8,30,.35), rgba(12,5,20,.94))'}} />
    {SONGS.map(([id, t], i) => {const d = i - p; if (Math.abs(d) > 1.7) return null; const on = Math.max(0, 1 - Math.abs(d)); return <div key={id} style={{position: 'absolute', left: 190, top: 500, width: 700, height: 900, zIndex: Math.round(10 - Math.abs(d) * 4), transform: `perspective(1700px) translateX(${d * 610}px) translateZ(${-Math.abs(d) * 420}px) rotateY(${-d * 42}deg)`, borderRadius: 48, overflow: 'hidden', boxShadow: `0 40px 90px #000c, 0 0 0 ${8 * on}px ${GOLD}`, background: '#222'}}><Clip id={id} style={{height: 1244, top: -150, filter: `brightness(${0.5 + on * 0.5})`}} /><div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 330, background: 'linear-gradient(transparent, rgba(8,4,16,.95) 60%)'}} /><div style={{position: 'absolute', left: 30, right: 30, bottom: 46, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 900, fontSize: t.length > 12 ? 56 : 92, color: '#fff'}}>{t}</div></div>;})}
    <Slam t="ENG ZO‘R" at={f(0.9)} to={len + 6} y={195} size={250} color={GOLD} step={0.6} /><Slam t="QO‘SHIG‘I QAYSI?" at={f(1.45)} to={len + 6} y={1470} size={215} step={0.5} />
  </AbsoluteFill>;
};
