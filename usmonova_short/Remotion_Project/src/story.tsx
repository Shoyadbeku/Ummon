/** V2: har bir gap uchun alohida o‘ylangan sahnalar. Motiv — YULDUZ (ona) va uning soyasidagi qiz. */
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, staticFile, useCurrentFrame} from 'remotion';
import {geoMercator, geoPath} from 'd3-geo';
import {feature} from 'topojson-client';
import world from './data/world.json';
import {Clip, GOLD, INK, PAPER, RED, Slam, Tag, cl, ease, easeIn, f, pop} from './fx';

const io = Easing.bezier(0.65, 0, 0.35, 1);
export const L = (x: number, a: number, b: number, c: number, d: number, e: (n: number) => number = ease) => interpolate(x, [a, b], [c, d], {...cl, easing: e});
export const starPath = (r: number, k = 0.42, cx = 0, cy = 0) => 'M' + Array.from({length: 10}, (_, i) => {const a = -Math.PI / 2 + (i * Math.PI) / 5; const q = i % 2 ? r * k : r; return `${(cx + Math.cos(a) * q).toFixed(1)} ${(cy + Math.sin(a) * q).toFixed(1)}`;}).join('L') + 'Z';
const Svg: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%', overflow: 'visible', ...style}}>{children}</svg>;
const Cut: React.FC<{n: string; x: number; y: number; w: number; tf?: string; s?: boolean; style?: React.CSSProperties}> = ({n, x, y, w, tf = '', s = true, style}) => <Img src={staticFile(`cut/${n}${s ? '_s' : ''}.png`)} style={{position: 'absolute', left: x - w / 2, top: y, width: w, transform: tf, ...style}} />;
const Bokeh: React.FC<{n?: number; c?: string; o?: number; v?: number}> = ({n = 26, c = GOLD, o = 0.5, v = 1.6}) => {
  const fr = useCurrentFrame();
  return <AbsoluteFill>{Array.from({length: n}, (_, i) => {const z = random(`bz${i}`); const s = 6 + z ** 3 * 90; return <div key={i} style={{position: 'absolute', left: random(`bx${i}`) * 1080 + Math.sin(fr / 24 + i) * 24, top: (((random(`by${i}`) * 2100 - fr * v * (0.5 + z * 2.4)) % 2100) + 2100) % 2100 - 90, width: s, height: s, borderRadius: 99, background: `radial-gradient(circle, ${c}, transparent 72%)`, opacity: o * (0.35 + 0.65 * random(`bo${i}`))}} />;})}</AbsoluteFill>;
};
const Rays: React.FC<{c?: string; y?: number; o?: number; sp?: number}> = ({c = '#ffc83d55', y = 45, o = 1, sp = 0.5}) => {const fr = useCurrentFrame(); return <AbsoluteFill style={{opacity: o, background: `repeating-conic-gradient(from ${fr * sp}deg at 50% ${y}%, ${c} 0deg 8deg, transparent 10deg 20deg)`, maskImage: `radial-gradient(circle at 50% ${y}%, #000 8%, transparent 75%)`, WebkitMaskImage: `radial-gradient(circle at 50% ${y}%, #000 8%, transparent 75%)`}} />;};
const Paper: React.FC<{a?: string; b?: string}> = ({a = '#f7ecd6', b = '#e2cda5'}) => <AbsoluteFill style={{background: `radial-gradient(90% 70% at 50% 42%, ${a}, ${b})`}}><AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, #6b4a1e0d 0 2px, transparent 2px 9px), repeating-linear-gradient(90deg, #6b4a1e0a 0 2px, transparent 2px 13px)'}} /></AbsoluteFill>;
const sh = '0 34px 70px rgba(0,0,0,.55)';

/** 0:00.9 O‘rta Osiyo xaritasi bo‘ylab tarqaluvchi to‘lqin + ona kesimi */
const land = feature(world as any, (world as any).objects.countries) as any;
const CA = ['Uzbekistan', 'Kazakhstan', 'Turkmenistan', 'Tajikistan', 'Kyrgyzstan'];
export const Asia: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame();
  const pr = geoMercator().center([66, 44]).scale(1560).translate([540, 640]); const p = geoPath(pr);
  const t = pr([69.24, 41.3])!;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 35%, #2a1550, #0b0716)'}}>
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden', isolation: 'isolate', willChange: 'transform', transform: 'translateZ(0)'}}><div style={{position: 'absolute', inset: 0, transform: `perspective(1500px) rotateX(${L(fr, 0, len, 38, 26, Easing.linear)}deg) scale(${L(fr, 0, 12, 2.3, 1.12) + fr * 0.002})`, transformOrigin: '56% 36%'}}><Svg>
      {land.features.map((g: any, i: number) => {const k = CA.indexOf(g.properties.name); const o = k < 0 ? 0 : L(fr, 3 + k * 2.5, 9 + k * 2.5, 0, 1); return <g key={i}>{k >= 0 ? <path d={p(g) || ''} fill="#000" opacity={0.45 * o} transform={`translate(0 ${26 * o})`} /> : null}<path d={p(g) || ''} fill={k < 0 ? '#1e1238' : interpolateColor(o)} stroke={k < 0 ? '#3a2766' : '#fff3cf'} strokeWidth={k < 0 ? 2 : 4} transform={`translate(0 ${-18 * o})`} /></g>;})}
      {[0, 7, 14].map((d) => <circle key={d} cx={t[0]} cy={t[1]} r={L(fr, d, d + 22, 0, 900, Easing.out(Easing.quad))} fill="none" stroke={GOLD} strokeWidth={16} opacity={L(fr, d, d + 22, 0.9, 0, Easing.linear)} />)}
      <g transform={`translate(${t[0]} ${t[1] - 18}) rotate(${fr * 4}) scale(${pop(fr, 9)})`}><path d={starPath(62)} fill={RED} stroke="#fff" strokeWidth={6} /></g>
    </Svg></div></div>
    <Cut n="mom95" x={540} y={660 + L(fr, 0, 11, 900, 0)} w={1170} tf={`translateZ(400px) rotate(${L(fr, 0, 14, 9, -2)}deg) scale(${1 + fr * 0.002})`} />
    <Slam t="O‘RTA OSIYO" at={1} to={len + 8} y={205} size={235} from="left" step={0.5} />
  </AbsoluteFill>;
};
const interpolateColor = (o: number) => `rgb(${Math.round(30 + 225 * o)},${Math.round(18 + 172 * o)},${Math.round(56 + 5 * o)})`;

/** 0:03.35 Hamma narsa o‘chadi: ulkan yulduz soyasida kichkina qiz */
export const Alone: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const sw = Math.sin(fr / 9) * 9 * Math.exp(-fr / 60);
  return <AbsoluteFill style={{background: '#0c0b12'}}>
    <AbsoluteFill style={{background: 'linear-gradient(to bottom, #15141d 0 62%, #1f1c28 62%, #0a090e 100%)'}} />
    <Svg style={{transform: `scale(${1.25 - fr * 0.004})`, transformOrigin: '50% 60%'}}>
      <defs><linearGradient id="bm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe9b0" stopOpacity=".55" /><stop offset="1" stopColor="#ffe9b0" stopOpacity=".04" /></linearGradient></defs>
      <path d={starPath(470, 0.42, 540, 560)} fill="none" stroke="#2c2938" strokeWidth={10} /><path d={starPath(440, 0.42, 540, 560)} fill="#181721" />
      <g transform={`rotate(${sw} 540 -60)`}><line x1={540} y1={-60} x2={540} y2={330} stroke="#444" strokeWidth={7} /><path d="M450 400 L500 325 H580 L630 400 Z" fill="#3b3846" /><circle cx={540} cy={404} r={34} fill="#ffeab8" /><polygon points="455,410 625,410 930,1500 150,1500" fill="url(#bm)" opacity={fr % 23 === 5 || fr % 23 === 7 ? 0.35 : 1} /></g>
      <ellipse cx={540} cy={1440} rx={330} ry={62} fill="#ffe9b0" opacity={0.26} /><ellipse cx={540} cy={1430} rx={150} ry={26} fill="#000" opacity={0.75} />
    </Svg>
    <Cut n="kid10" s={false} x={530} y={690 - fr * 1.2} w={520 + fr * 1.4} style={{filter: 'grayscale(.45) contrast(1.12) brightness(1.12)', maskImage: 'linear-gradient(#000 60%, transparent 90%)', WebkitMaskImage: 'linear-gradient(#000 60%, transparent 90%)'}} />
    <Slam t="QIZI ESA…" at={5} to={len + 6} y={1480} size={210} color={PAPER} from="up" step={1.2} />
    <AbsoluteFill style={{background: '#fff', opacity: L(fr, 0, 4, 0.9, 0, Easing.linear)}} />
  </AbsoluteFill>;
};

/** 0:04.9 Bo‘m-bo‘sh likopcha, matn gardish bo‘ylab */
export const Plate: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const s = L(fr, 0, 14, 2.4, 1); const p = pop(fr - 2, 12, 160);
  return <AbsoluteFill style={{background: '#8b2a2a'}}>
    <AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, #0000 0 90px, #0003 90px 180px), repeating-linear-gradient(90deg, #fff2 0 90px, #0000 90px 180px)', transform: `scale(1.3) rotate(${-8 + fr * 0.2}deg)`}} />
    <Svg style={{transform: `scale(${s * 1.02}) rotate(${L(fr, 0, 30, -26, 5)}deg)`, transformOrigin: '50% 48%'}}>
      <ellipse cx={556} cy={970} rx={430} ry={430} fill="#000" opacity={0.38} /><circle cx={540} cy={920} r={420} fill="#fbf6ea" /><circle cx={540} cy={920} r={396} fill="none" stroke="#2f62a8" strokeWidth={12} /><circle cx={540} cy={920} r={262} fill="#efe7d4" stroke="#dccfb2" strokeWidth={5} />
      <path id="rim" d="M540 1262 A342 342 0 1 1 541 1262" fill="none" /><text fontFamily="Montserrat" fontWeight={900} fontSize={60} fill={RED} letterSpacing={9}><textPath href="#rim" startOffset={`${9 + fr * 0.35}%`}>OVQATLANISH UCHUN… OVQATLANISH UCHUN…</textPath></text>
      <path d="M540 860 q-70 -10 -62 40 q6 44 60 38 M600 960 l26 14" stroke="#cdbf9f" strokeWidth={6} fill="none" />
    </Svg>
    <Svg><g transform={`translate(${130 - (1 - p) * 400} 560) rotate(-6)`}><path d="M-34 0 V190 Q-34 240 0 250 V720 M34 0 V190 Q34 240 0 250 M0 0 V240" stroke="#e9e6e0" strokeWidth={22} strokeLinecap="round" fill="none" /></g><g transform={`translate(${955 + (1 - p) * 400} 560) rotate(7)`}><ellipse cx={0} cy={110} rx={62} ry={112} fill="#e9e6e0" /><path d="M0 200 V720" stroke="#e9e6e0" strokeWidth={24} strokeLinecap="round" /></g></Svg>
    <Tag t="BO‘SH" at={9} to={len + 8} y={862} size={92} rot={-6} bg={INK} color={PAPER} />
  </AbsoluteFill>;
};

/** 0:09.55 Xalq artisti: medal muhri */
export const Medal: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 13, 9, 230);
  return <AbsoluteFill style={{background: 'radial-gradient(70% 55% at 50% 42%, #c21f3a, #4a0616)'}}>
    <Rays c="#ffd35c66" y={42} sp={0.7} /><Bokeh n={22} />
    <Svg><g transform={`translate(540 800) rotate(${fr * 0.5}) scale(${L(fr, 0, 12, 0.2, 1)})`}><path d={starPath(640, 0.5)} fill={GOLD} /><path d={starPath(585, 0.5)} fill="none" stroke="#a86b00" strokeWidth={6} /></g></Svg>
    <Cut n="momk" x={560 + L(fr, 0, 11, 700, 0)} y={330 - fr} w={930} tf={`rotate(${L(fr, 0, 14, 10, 0)}deg) scale(${1 + fr * 0.0022})`} style={{filter: 'drop-shadow(0 26px 40px #0008)'}} />
    <AbsoluteFill style={{background: 'linear-gradient(to top, #2a040d 14%, transparent 45%)'}} />
    <Svg><g transform={`translate(190 1265) scale(${s * 0.82}) rotate(${(1 - s) * 60 - 8})`} style={{filter: 'drop-shadow(0 18px 26px #0009)'}}><path d="M-50 110 L-80 300 L-30 260 L0 310 L0 110Z M50 110 L80 300 L30 260 L0 310 L0 110Z" fill="#1c63c7" />{Array.from({length: 20}, (_, i) => <circle key={i} cx={Math.cos(i * 0.314) * 138} cy={Math.sin(i * 0.314) * 138} r={24} fill="#e0a21c" />)}<circle r={138} fill={GOLD} /><circle r={112} fill="none" stroke="#a86b00" strokeWidth={6} /><path d={starPath(78)} fill="#fff3cf" stroke="#a86b00" strokeWidth={5} /></g></Svg>
    <Slam t="O‘ZBEKISTON" at={5} to={len + 8} y={1345} size={125} x={150} step={0.5} />
    <Slam t="XALQ ARTISTI" at={17} to={len + 8} y={1475} size={170} color={GOLD} step={0.5} />
  </AbsoluteFill>;
};

const Face: React.FC<{n: string; x: number; y: number; r: number; k: number; zoom: number; ox: number; oy: number; ring?: string}> = ({n, x, y, r, k, zoom, ox, oy, ring = GOLD}) => <div style={{position: 'absolute', left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: r, overflow: 'hidden', transform: `scale(${k})`, background: 'radial-gradient(circle at 40% 30%, #6a3fa0, #1d0f38)', border: `${r * 0.07}px solid ${ring}`, boxSizing: 'border-box', boxShadow: sh}}><Img src={staticFile(`cut/${n}.png`)} style={{position: 'absolute', width: 2 * r * zoom, left: -ox * 2 * r * zoom + r, top: -oy * 2 * r * zoom * 1.778 + r}} /></div>;

/** 0:12.2 Shajara: faqat bitta novda */
export const Tree1: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const k = L(fr, 9, 24, 0, 1, io); const X = [130, 312, 768, 950];
  const cam = L(fr, 22, 46, 0, 1, io);
  return <AbsoluteFill><Paper />
    <div style={{position: 'absolute', inset: 0, transform: `scale(${1 + cam * 0.32}) translateY(${-cam * 150}px)`, transformOrigin: '50% 60%'}}>
      <Svg><path d="M540 700 V860" stroke="#5b3a1a" strokeWidth={16} pathLength={1} strokeDasharray={`${L(fr, 5, 12, 0, 1)} 2`} fill="none" />
        {X.map((x, i) => {const x1 = L(fr, 20 + i * 3, 25 + i * 3, 0, 1); return <g key={x} opacity={1 - L(fr, 32, 44, 0, 0.72)}><path d={`M540 860 H${x} V1050`} fill="none" stroke="#a58a63" strokeWidth={9} strokeDasharray="18 16" opacity={k} /><circle cx={x} cy={1140} r={74 * k} fill="#e9d9b8" stroke="#a58a63" strokeWidth={7} strokeDasharray="18 14" /><path d={`M${x - 42} 1098 L${x + 42} 1182 M${x + 42} 1098 L${x - 42} 1182`} stroke={RED} strokeWidth={17} strokeLinecap="round" pathLength={1} strokeDasharray={`${x1} 2`} /></g>;})}
        <path d="M540 860 V1010" stroke={RED} strokeWidth={16} fill="none" opacity={k} />{[0, 14].map((d) => <circle key={d} cx={540} cy={1150} r={150 + ((fr + d) % 28) * 5} stroke={GOLD} strokeWidth={9} fill="none" opacity={fr > 24 ? 1 - ((fr + d) % 28) / 28 : 0} />)}
      </Svg>
      <Face n="mom" x={540} y={530} r={190} k={pop(fr, 12)} zoom={2.5} ox={0.49} oy={0.41} />
      <Face n="kid" x={540} y={1150} r={150} k={pop(fr - 22, 9)} zoom={1.45} ox={0.68} oy={0.36} ring={RED} />
      <Tag t="YULDUZ USMONOVA" at={3} to={len + 8} y={722} size={40} bg={INK} color={PAPER} />
    </div>
    <Slam t="YOLG‘IZ" at={3} to={len + 8} y={1330} size={230} color={RED} /><Slam t="FARZANDI" at={20} to={len + 8} y={1560} size={150} color={INK} shadow={false} />
  </AbsoluteFill>;
};

/** 1987 → 6-aprel: varaqlanadigan taqvim (lavha ustida) */
export const Calendar: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null;
  const s = pop(fr, 13, 150); const stop = f(1.0); const days = ['1', '2', '3', '4', '5', '6']; const st = stop / 6; const cur = Math.min(5, Math.floor(fr / st)); const q = cur < 5 ? (fr / st) % 1 : 1; const hit = pop(fr - stop + 3, 8, 260);
  const Page: React.FC<{d: string; red?: boolean}> = ({d, red}) => <div style={{position: 'absolute', inset: 0, background: PAPER, borderRadius: 26, textAlign: 'center', overflow: 'hidden'}}><div style={{background: RED, color: '#fff', fontFamily: 'Montserrat', fontWeight: 900, fontSize: 66, padding: '22px 0 20px', letterSpacing: 8}}>APREL</div><div style={{fontFamily: 'Anton', fontSize: 390, lineHeight: 1.12, color: red ? RED : INK}}>{d}</div></div>;
  return <div style={{position: 'absolute', left: 285, top: 1000, width: 510, height: 580, perspective: 1400, transform: `translateY(${(1 - s) * 900}px) rotate(${-4 + 2 * hit}deg) scale(${1 + 0.1 * hit * (cur === 5 ? 1 : 0)})`, filter: `drop-shadow(${sh})`}}>
    <Page d={days[Math.min(5, cur + (cur < 5 ? 1 : 0))]} red={cur >= 4} />
    {cur < 5 ? <div style={{position: 'absolute', inset: 0, transformOrigin: '50% 0', transform: `rotateX(${q * 115}deg)`, opacity: q > 0.92 ? 0 : 1}}><Page d={days[cur]} /></div> : null}
    {[130, 380].map((x) => <div key={x} style={{position: 'absolute', left: x - 14, top: -34, width: 28, height: 74, borderRadius: 14, background: 'linear-gradient(90deg,#777,#eee,#777)'}} />)}
  </div>;
};

/** 0:21 Tort: 8 ta sham birma-bir yonadi */
export const Cake: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const s = pop(fr - 2, 14, 120);
  return <AbsoluteFill style={{background: INK}}>
    <Clip id="e1" style={{transform: `scale(${1.05 + fr * 0.0016}) translateY(-3%)`}} /><AbsoluteFill style={{background: 'linear-gradient(to top, #14081ef2 22%, #14081e99 42%, transparent 62%)'}} />
    <Svg style={{transform: `translateY(${(1 - s) * 900}px) scale(${1 + fr * 0.0014})`, transformOrigin: '50% 80%'}}>
      <defs><radialGradient id="fl"><stop offset="0" stopColor="#ffd87a" stopOpacity=".9" /><stop offset="1" stopColor="#ff9a2a" stopOpacity="0" /></radialGradient></defs>
      <ellipse cx={540} cy={1700} rx={470} ry={56} fill="#e9e2f2" /><ellipse cx={540} cy={1690} rx={440} ry={44} fill="#cfc4df" />
      <path d="M150 1420 V1660 A390 60 0 0 0 930 1660 V1420Z" fill="#c9476b" /><path d="M150 1540 A390 60 0 0 0 930 1540 V1580 A390 60 0 0 1 150 1580Z" fill="#ffe3b0" />
      <ellipse cx={540} cy={1420} rx={390} ry={70} fill="#fff1dc" /><path d={'M150 1420 ' + Array.from({length: 10}, (_, i) => `q39 ${i % 2 ? 130 : 80} 78 0`).join(' ') + ' A390 70 0 0 1 150 1420Z'} fill="#fff1dc" />
      {Array.from({length: 8}, (_, i) => {const a = Math.PI * (0.06 + (i / 7) * 0.88); const x = 540 - Math.cos(a) * 320, y = 1415 + Math.sin(a) * 38; const l = pop(fr - 9 - i * 3.2, 9, 260); const w = Math.sin(fr * 0.9 + i * 2) * 5; return <g key={i}><rect x={x - 13} y={y - 150} width={26} height={150} rx={8} fill={i % 2 ? '#5ad1ff' : GOLD} /><path d={`M${x - 13} ${y - 110} l26 -18 v18 l-26 18z M${x - 13} ${y - 60} l26 -18 v18 l-26 18z`} fill="#fff" opacity={0.8} /><circle cx={x} cy={y - 190} r={120 * l} fill="url(#fl)" /><path d={`M${x} ${y - 158} q-30 -30 ${w} -84 q34 50 ${-w} 84z`} fill="#fff3b0" stroke="#ff9d2e" strokeWidth={6} transform={`translate(${x} ${y - 158}) scale(${l}) translate(${-x} ${158 - y})`} /></g>;})}
    </Svg>
    <div style={{position: 'absolute', left: 0, right: 0, top: 800, textAlign: 'center', fontFamily: 'Anton', fontSize: 380, lineHeight: 1, color: GOLD, opacity: fr < 9 ? 0 : 1, textShadow: '0 0 90px #ff9d2e, 0 16px 40px #000'}}>{Math.max(1, Math.min(8, Math.floor((fr - 9) / 3.2) + 1))}</div>
    <Tag t="YOSHDA" at={34} to={len + 8} y={1545} size={76} bg={INK} color={PAPER} />
  </AbsoluteFill>;
};

/** Duet: ikki ovoz to‘lqini bitta bo‘lib qo‘shiladi */
export const Waves: React.FC<{at: number; mid: number; to: number}> = ({at, mid, to}) => {
  const fr = useCurrentFrame(); if (fr < at || fr > to) return null;
  const k = L(fr, mid - 14, mid + 2, 0, 1, io), d = L(fr, at, at + 24, 0, 1); const y0 = 1330;
  const W = (s: number) => 'M' + Array.from({length: 91}, (_, i) => {const x = i * 12; const e = Math.sin((i / 90) * Math.PI); return `${x} ${y0 + s * (170 * (1 - k)) + Math.sin(i * 0.32 + fr * 0.33 + (s > 0 ? 2.4 * (1 - k) + Math.PI * k : 0)) * (46 + 60 * k) * e}`;}).join('L');
  return <Svg>{[[-1, GOLD], [1, RED]].map(([s, c]) => <g key={String(s)}><path d={W(s as number)} fill="none" stroke={c as string} strokeWidth={44} opacity={0.22} /><path d={W(s as number)} fill="none" stroke={c as string} strokeWidth={15} strokeLinecap="round" pathLength={1} strokeDasharray={`${d} 2`} /></g>)}</Svg>;
};

/** 0:30.1 Ulkan yulduz qizni bosib turibdi */
export const Weight: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const hit = f(1.72); const dn = L(fr, hit - 9, hit, 0, 1, easeIn); const j = fr > hit ? Math.sin(fr * 2.6) * 14 * Math.exp(-(fr - hit) / 7) : 0;
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 25%, #5a2b0b, #120914 70%)'}}>
    <Clip id="o1" style={{opacity: 0.5, transform: `translateY(22%) scale(${1.1 + fr * 0.001})`, filter: 'saturate(.6)'}} /><Rays y={28} c="#ffc83d44" sp={0.35} /><Bokeh n={18} o={0.4} v={-2} />
    <div style={{position: 'absolute', inset: 0, transform: `translate(${j}px, ${-150 + L(fr, 0, 16, -900, 0) + dn * 150 + j}px) rotate(${Math.sin(fr / 16) * 1.6}deg)`}}>
      <Svg style={{filter: 'drop-shadow(0 0 70px #ffb52e88)'}}><path d={starPath(640, 0.5, 540, 540)} fill={GOLD} /><path d={starPath(585, 0.5, 540, 540)} fill="#e39a12" />{fr >= hit ? <path d="M540 1010 L520 880 L590 800 L550 690 M520 880 L420 840 M590 800 L690 770" stroke="#7a3f00" strokeWidth={10} fill="none" pathLength={1} strokeDasharray={`${L(fr, hit, hit + 5, 0, 1)} 2`} /> : null}</Svg>
      <Face n="mom95" x={540} y={560} r={235} k={1} zoom={1.25} ox={0.56} oy={0.35} ring="#fff3cf" />
    </div>
    <Svg><ellipse cx={540} cy={1500} rx={330 + dn * 90} ry={46} fill="#000" opacity={0.65} /></Svg>
    <Cut n="kid10" x={535} y={860 + dn * 60} w={430} tf={`scale(${1 + dn * 0.06}, ${1 - dn * 0.1}) rotate(${dn * -3}deg)`} style={{filter: 'brightness(1.05)', transformOrigin: '50% 90%'}} />
    <AbsoluteFill style={{background: 'linear-gradient(to top, #0d0610 13%, transparent 38%)'}} />
    <Slam t="MASHHUR ONANING QIZI" at={6} to={hit - 3} y={1540} size={120} step={0.5} />
    <Slam t="OSON EMASDI" at={hit} to={len + 8} y={1500} size={235} color={RED} from="big" step={0.7} />
  </AbsoluteFill>;
};

/** 0:39.75 Bilet */
export const Ticket: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const s = L(fr, 0, 13, 0, 1); const st = L(fr, 13, 18, 0, 1, easeIn);
  return <AbsoluteFill style={{background: INK, perspective: 1600}}><Clip id="b1" style={{transform: `scale(${1.25 + fr * 0.002})`, filter: 'blur(10px) brightness(.6)'}} />
    <div style={{position: 'absolute', left: 80, top: 520, width: 920, height: 900, transform: `translateY(${(1 - s) * 1300}px) rotateY(${-22 + fr * 0.6}deg) rotateX(${12 - fr * 0.2}deg) rotateZ(${-9 + fr * 0.12}deg)`, borderRadius: 44, background: PAPER, boxShadow: '0 60px 120px #000c', overflow: 'hidden', fontFamily: 'Montserrat', fontWeight: 900, color: INK}}>
      <div style={{background: '#1c63c7', color: '#fff', padding: '26px 48px', fontSize: 50, letterSpacing: 6}}>PARVOZ</div>
      <div style={{padding: '34px 48px 0', fontSize: 34, color: '#8a7a5c'}}>QAYERDAN</div><div style={{padding: '0 48px', fontFamily: 'Anton', fontSize: 128, lineHeight: 1.15}}>TOSHKENT</div>
      <div style={{padding: '18px 48px 0', fontSize: 34, color: '#8a7a5c'}}>QAYERGA</div><div style={{padding: '0 48px', fontFamily: 'Anton', fontSize: 128, lineHeight: 1.15, color: '#1c63c7', whiteSpace: 'nowrap', clipPath: `inset(0 ${L(fr, 16, 34, 100, 0)}% 0 0)`}}>BUYUK BRITANIYA</div>
      <div style={{position: 'absolute', left: 0, right: 0, bottom: 200, borderTop: '9px dashed #cbb891'}} /><div style={{position: 'absolute', left: 48, bottom: 44, display: 'flex', height: 112}}>{Array.from({length: 44}, (_, i) => <div key={i} style={{width: 3 + Math.floor(random(`bc${i}`) * 9), marginRight: 5, background: INK}} />)}</div>
    </div>
    <div style={{position: 'absolute', left: 500, top: 330, width: 480, height: 480, borderRadius: 300, border: `20px solid ${RED}`, boxSizing: 'border-box', color: RED, textAlign: 'center', fontFamily: 'Anton', background: '#fff6e6ee', transform: `scale(${3 - 2 * st}) rotate(${14 - 4 * st}deg)`, opacity: Math.min(1, st * 1.5), boxShadow: sh}}><div style={{fontSize: 290, lineHeight: 1.05}}>10</div><div style={{fontSize: 84, lineHeight: 0.9}}>YOSHDA</div></div>
  </AbsoluteFill>;
};

/** Britaniya mini-xaritasi: Vinehall → Sherborne */
export const UkMini: React.FC<{at: number; mid: number; to: number}> = ({at, mid, to}) => {
  const fr = useCurrentFrame(); if (fr < at || fr > to) return null; const s = pop(fr - at, 13), k = L(fr, mid - 5, mid + 12, 0, 1, io);
  const pr = geoMercator().center([-2.6, 53.2]).scale(1500).translate([170, 190]); const p = geoPath(pr); const uk = land.features.find((x: any) => x.properties.name === 'United Kingdom');
  const A = pr([0.5, 50.96])!, B = pr([-2.52, 50.95])!; const x = A[0] + (B[0] - A[0]) * k;
  return <div style={{position: 'absolute', left: 56, top: 240, width: 340, height: 400, borderRadius: 34, overflow: 'hidden', background: '#0e3a66', border: `7px solid ${PAPER}`, transform: `scale(${s}) rotate(${-3 * s}deg)`, boxShadow: sh}}><svg viewBox="0 0 340 400" width="100%" height="100%"><path d={p(uk) || ''} fill="#e8d3a2" stroke="#fff" strokeWidth={3} /><path d={`M${A[0]} ${A[1]} H${x}`} stroke={RED} strokeWidth={7} strokeDasharray="10 8" /><circle cx={x} cy={A[1]} r={12 + (fr % 16) * 2} fill="none" stroke={RED} strokeWidth={4} opacity={1 - (fr % 16) / 16} /><g transform={`translate(${x} ${A[1]}) scale(.62)`}><path d="M0 0 C-60 -70 -46 -140 0 -140 C46 -140 60 -70 0 0Z" fill={RED} stroke="#fff" strokeWidth={8} /><circle cy={-88} r={20} fill="#fff" /></g></svg></div>;
};

/** Aeroport tablosi */
export const Flap: React.FC<{at: number; to: number}> = ({at, to}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null; const s = L(fr, 0, 10, 0, 1); const A = 'ABDEFGHIKLMNOPQRSTUVXYZ0123456789';
  const Row = (t: string, y: number, w: number, d: number, c: string) => <div style={{display: 'flex', justifyContent: 'center', gap: 10, marginTop: y}}>{[...t].map((ch, i) => {const e = d + i * 2.2; const done = fr >= e; const q = done ? pop(fr - e, 14) : (fr * 0.5) % 1; const g = done ? ch : A[Math.floor(random(`${t}${i}${Math.floor(fr / 2)}`) * A.length)]; return <div key={i} style={{width: w, height: w * 1.45, borderRadius: 12, background: 'linear-gradient(#26262e 49%, #000 49% 51%, #1b1b22 51%)', color: done ? c : '#cfcab8', fontFamily: 'Anton', fontSize: w * 1.12, lineHeight: `${w * 1.45}px`, textAlign: 'center', boxShadow: 'inset 0 0 0 2px #0008', overflow: 'hidden'}}><div style={{transform: `scaleY(${done ? 0.4 + 0.6 * q : 0.65 + 0.35 * q})`}}>{g}</div></div>;})}</div>;
  return <div style={{position: 'absolute', left: 60, right: 60, top: 1000, padding: '34px 0 44px', background: '#0c0c11', borderRadius: 34, border: '8px solid #35343f', transform: `translateY(${(1 - s) * 900}px) perspective(1400px) rotateX(${(1 - s) * -50}deg)`, boxShadow: '0 50px 100px #000b'}}>{Row('2001', 0, 196, 16, GOLD)}{Row('TOSHKENT', 22, 104, 12, PAPER)}</div>;
};

/** Oyna yorilishi */
export const Cracks: React.FC<{at: number; to: number; x?: number; y?: number}> = ({at, to, x = 560, y = 760}) => {
  const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null; const k = L(fr, 0, 4, 0, 1);
  return <><Svg>{Array.from({length: 15}, (_, i) => {const a = (i / 15) * 6.283 + random(`c${i}`) * 0.3; let px = x, py = y; const pts = [`${x},${y}`]; for (let n = 1; n < 7; n++) {const r = n * (150 + random(`r${i}`) * 90) * k; const aa = a + (random(`k${i}${n}`) - 0.5) * 0.3; px = x + Math.cos(aa) * r; py = y + Math.sin(aa) * r; pts.push(`${px},${py}`);} return <g key={i}><polyline points={pts.join(' ')} fill="none" stroke="#000" strokeWidth={9} opacity={0.35} transform="translate(4 5)" /><polyline points={pts.join(' ')} fill="none" stroke="#fff" strokeWidth={4 + random(`w${i}`) * 4} opacity={0.85} /></g>;})}{[90, 210, 380].map((r, n) => <polygon key={r} points={Array.from({length: 15}, (_, i) => {const a = (i / 15) * 6.283 + 0.1; const q = r * k * (0.8 + random(`p${n}${i}`) * 0.45); return `${x + Math.cos(a) * q},${y + Math.sin(a) * q}`;}).join(' ')} fill="#ffffff0c" stroke="#fff" strokeWidth={3} opacity={0.6} />)}</Svg><AbsoluteFill style={{background: '#fff', opacity: L(fr, 0, 5, 0.75, 0, Easing.linear)}} /></>;
};

/** Qo‘shtirnoq: uning aytishicha */
export const Quote: React.FC<{at: number; to: number}> = ({at, to}) => {const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null; const s = pop(fr, 10), o = L(fr, to - at - 5, to - at, 1, 0); return <div style={{position: 'absolute', left: 70, top: 1130, opacity: o}}><div style={{fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 520, lineHeight: 0.9, height: 260, color: GOLD, transform: `scale(${s}) rotate(${(1 - s) * -30}deg)`, transformOrigin: '20% 30%'}}>“</div><div style={{fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, fontSize: 104, color: PAPER, clipPath: `inset(-10% ${L(fr, 5, 20, 100, 0)}% -20% 0)`, textShadow: '0 6px 30px #000'}}>Nilufar aytadi:</div></div>;};

/** 0:53.85 Xato halqasi aylanadi va uziladi */
export const Loop: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const br = f(1.45); const k = fr < br ? 0 : ease(Math.min(1, (fr - br) / 14)); const a = fr < br ? fr * (3 + fr * 0.09) : 0;
  const w = 'XATO  ↻  XATO  ↻  XATO  ↻  XATO  ↻  ';
  return <AbsoluteFill style={{background: 'radial-gradient(70% 55% at 50% 44%, #57202c, #14070d)'}}>
    {Array.from({length: 9}, (_, i) => <div key={i} style={{position: 'absolute', top: i * 215 - 20, left: -500, whiteSpace: 'pre', fontFamily: 'Anton', fontSize: 190, lineHeight: 1.1, color: '#fff', opacity: 0.05 * (1 - k), transform: `translateX(${(i % 2 ? 1 : -1) * (fr * 7) - (i % 2 ? 300 : 0)}px)`}}>XATO XATO XATO XATO XATO</div>)}
    <Bokeh n={16} c={RED} o={0.35} />
    <Cut n="nilt" x={560} y={300 - fr * 0.6} w={840} tf={`scale(${1 + k * 0.08})`} style={{filter: 'drop-shadow(0 30px 60px #000a)'}} />
    <Svg><defs><path id="lp" d="M540 420 A440 440 0 1 1 539.9 420" /></defs>
      {[0, 1].map((h) => <g key={h} clipPath={`url(#hf${h})`} transform={`translate(${(h ? 1 : -1) * k * 520} ${k * k * 260}) rotate(${(h ? 1 : -1) * k * 38} 540 860)`} opacity={1 - k * 0.55}><g transform={`rotate(${a} 540 860)`}><circle cx={540} cy={860} r={440} fill="none" stroke={RED} strokeWidth={118} /><text fontFamily="Anton" fontSize={92} fill="#fff" dy={33}><textPath href="#lp" textLength={2750}>{w}</textPath></text></g></g>)}
      <clipPath id="hf0"><rect x={-600} y={0} width={1140} height={1900} /></clipPath><clipPath id="hf1"><rect x={540} y={0} width={1140} height={1900} /></clipPath>
      {fr > br - 4 ? <path d="M600 250 L510 700 L580 860 L490 1480" stroke={GOLD} strokeWidth={18} fill="none" pathLength={1} strokeDasharray={`${L(fr, br - 4, br + 1, 0, 1)} 2`} opacity={1 - k} /> : null}
    </Svg>
    <AbsoluteFill style={{background: 'linear-gradient(to top, #0d0408 12%, transparent 34%)'}} />
    <Slam t="TAKRORLAMASLIK" at={br - 1} to={len + 8} y={1460} size={185} color={GOLD} from="big" step={0.35} />
  </AbsoluteFill>;
};

/** Imzo chizig‘i: so‘z bergan */
export const Sign: React.FC<{at: number; to: number}> = ({at, to}) => {const fr = useCurrentFrame() - at; if (fr < 0 || fr > to - at) return null; return <Svg><path d="M150 1500 C260 1380 300 1380 290 1490 C280 1590 200 1560 260 1480 C330 1390 420 1400 400 1500 C470 1390 520 1420 505 1500 C570 1400 640 1430 620 1510 C720 1420 800 1440 930 1370" fill="none" stroke={GOLD} strokeWidth={17} strokeLinecap="round" pathLength={1} strokeDasharray={`${L(fr, 0, 24, 0, 1, io)} 2`} style={{filter: 'drop-shadow(0 8px 16px #000a)'}} /></Svg>;};

/** 1:00.25 Tarozi: qonun va mikrofon */
export const Scales: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const k = pop(fr - 16, 7, 90); const a = L(fr, 0, 12, 0, -13) + k * 28; const r = (a * Math.PI) / 180; const lx = 540 - Math.cos(r) * 330, ly = 660 - Math.sin(r) * 330, rx = 540 + Math.cos(r) * 330, ry = 660 + Math.sin(r) * 330;
  const Pan = (x: number, y: number, c: React.ReactNode, col: string) => <g transform={`translate(${x} ${y})`}><path d="M0 0 L-135 330 M0 0 L135 330" stroke="#e8c777" strokeWidth={6} /><g transform="translate(0 330)">{c}</g><path d="M-170 330 A170 74 0 0 0 170 330Z" fill={col} stroke="#fff4" strokeWidth={4} /></g>;
  return <AbsoluteFill><Paper a="#24406b" b="#0a1426" /><Rays c="#8fc1ff22" y={38} sp={0.2} />
    <Cut n="nill" s={false} x={560} y={260} w={1080} style={{opacity: 0.42, filter: 'blur(3px)'}} />
    <Svg style={{transform: `scale(${1.12 - fr * 0.002})`, filter: 'drop-shadow(0 26px 40px #000a)'}}>
      <path d="M528 640 H552 L566 1430 H514Z" fill="#d8a63a" /><path d="M330 1470 Q540 1370 750 1470 V1500 H330Z" fill="#d8a63a" /><g transform={`rotate(${a} 540 660)`}><rect x={200} y={646} width={680} height={28} rx={14} fill="#f0c65a" /></g><circle cx={540} cy={660} r={42} fill="#fff1c9" stroke="#b57f12" strokeWidth={8} />
      {Pan(lx, ly, <g><path d="M-105 -10 H95 V-150 Q95 -170 75 -170 H-85 Q-105 -170 -105 -150Z" fill="#7a1f2b" /><path d="M-105 -10 H95 V-36 H-90 Q-105 -36 -105 -22Z" fill="#fff6e6" /><text x={-5} y={-82} textAnchor="middle" fontFamily="Anton" fontSize={62} fill={GOLD}>QONUN</text></g>, '#b57f12')}
      {Pan(rx, ry, <g transform="rotate(24) translate(0 -40)"><rect x={-24} y={-120} width={48} height={170} rx={16} fill="#8f94a3" /><circle cy={-165} r={66} fill="#b9bcc6" /><path d="M-62 -185 H62 M-66 -160 H66 M-56 -135 H56 M-30 -222 V-108 M0 -230 V-100 M30 -222 V-108" stroke="#5e626e" strokeWidth={5} /><rect x={-34} y={-112} width={68} height={18} fill={GOLD} /></g>, '#b57f12')}
    </Svg>
    <Slam t="LEKIN BARIBIR…" at={3} to={len + 8} y={1540} size={150} step={0.4} />
  </AbsoluteFill>;
};

/** 1:01.3 Onasining izidan: oltin izlar yulduz tomon */
export const Steps: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const foot = 'M0 0 C-34 -14 -40 -90 -26 -124 C-14 -152 24 -152 30 -120 C38 -80 34 -14 0 0Z M-22 18 C-24 56 24 60 26 20 C20 6 -14 4 -22 18Z';
  return <AbsoluteFill style={{background: 'linear-gradient(#1a0c33 0 40%, #3b1b52 48%, #150a26 100%)'}}>
    <Rays y={27} c="#ffc83d55" /><Svg style={{transform: `scale(${1 + fr * 0.0035})`, transformOrigin: '50% 30%'}}>
      <path d={starPath(330 * L(fr, 0, 12, 0.3, 1), 0.45, 540, 520)} fill={GOLD} style={{filter: 'drop-shadow(0 0 60px #ffb52e)'}} /><path d="M470 830 L610 830 L1180 1920 L-100 1920Z" fill="#ffc83d22" />
      {Array.from({length: 9}, (_, i) => {const z = 1 / (1 + i * 0.42); const y = 860 + 880 * z ** 1.05 - 60, x = 540 + (i % 2 ? 1 : -1) * 170 * z; const g = pop(fr - i * 1.4, 12, 260), q = pop(fr - 12 - i * 2.6, 9, 260); return <g key={i} transform={`translate(${x} ${y}) scale(${z * 1.25} ${z * 0.95})`}><path d={foot} fill={GOLD} transform={`scale(${g * 1.18})`} opacity={0.95} /><path d={foot} fill={RED} transform={`translate(0 -6) scale(${q * 0.8})`} /></g>;})}
    </Svg>
    <Face n="mom95" x={540} y={535} r={128} k={pop(fr - 4, 11)} zoom={1.25} ox={0.56} oy={0.35} ring="#fff3cf" />
    <Tag t="ONASINING IZIDAN" at={6} to={len + 8} y={1130} size={78} rot={-4} bg={INK} color={GOLD} />
  </AbsoluteFill>;
};

/** 1:04.2 Shajara davomi: 1 → 5 */
export const Tree5: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const P: [number, number][] = [[185, 1090], [395, 1250], [540, 1040], [685, 1250], [895, 1090]]; const t0 = f(0.95); const n = Math.max(0, Math.min(5, Math.floor((fr - t0) / 4) + 1)); const z = 1.45 - 0.45 * L(fr, 14, 36, 0, 1, io);
  return <AbsoluteFill><Paper /><div style={{position: 'absolute', inset: 0, transform: `scale(${z}) translateY(${(z - 1) * 520}px)`, transformOrigin: '50% 45%'}}>
      <Svg>{P.map(([x, y], i) => <path key={i} d={`M540 700 C540 ${880} ${x} 820 ${x} ${y - 90}`} fill="none" stroke="#5b3a1a" strokeWidth={14} pathLength={1} strokeDasharray={`${L(fr, t0 - 12 + i * 4, t0 + i * 4, 0, 1)} 2`} />)}
        {P.map(([x, y], i) => {const s = pop(fr - t0 - i * 4, 8, 240); return <g key={i} transform={`translate(${x} ${y}) scale(${s})`} style={{filter: 'drop-shadow(0 14px 18px #0005)'}}><circle r={100} fill={i % 2 ? RED : '#1c63c7'} stroke={PAPER} strokeWidth={11} /><circle cy={-22} r={31} fill={PAPER} /><path d="M-56 62 C-52 2 52 2 56 62Z" fill={PAPER} /></g>;})}</Svg>
      <div style={{position: 'absolute', left: 310, top: 270, width: 460, height: 460, borderRadius: 300, overflow: 'hidden', border: `18px solid ${GOLD}`, boxShadow: sh, transform: `scale(${pop(fr, 13)})`}}><Clip id="f1" style={{width: 640, height: 1138, left: -108, top: -390}} /></div>
      <Tag t="NILUFAR" at={4} to={len + 8} y={735} size={52} bg={INK} color={PAPER} />
    </div>
    <Slam t="BUGUN" at={2} to={t0} y={1320} size={300} color={RED} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 1370, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 34, opacity: n ? 1 : 0}}><span style={{fontFamily: 'Anton', fontSize: 330, lineHeight: 1, color: RED, display: 'inline-block', transform: `scale(${1 + 0.25 * Math.exp(-Math.max(0, (fr - t0) % 4) / 1.2) * (n < 5 ? 1 : 0)})`}}>{n}</span><span style={{fontFamily: 'Anton', fontSize: 122, lineHeight: 1.08, color: INK}}>FARZAND<br />ONASI</span></div>
  </AbsoluteFill>;
};

/** 1:11.85 Liboslar ilgichdan qutiga */
const Dress: React.FC<{c: string; d: string}> = ({c, d}) => <g><path d="M0 -60 q0 -34 26 -34 M-70 0 L0 -50 L70 0" stroke="#555" strokeWidth={9} fill="none" strokeLinecap="round" /><path d="M-62 -6 L-34 0 Q0 40 34 0 L62 -6 L78 110 L52 116 L58 190 L150 520 Q0 580 -150 520 L-58 190 L-52 116 L-78 110Z" fill={c} /><path d="M-58 190 H58 V212 H-62Z" fill={d} /><path d="M-30 212 L-78 535 M30 212 L78 535 M0 212 V548" stroke="#0003" strokeWidth={7} />{[0, 1, 2, 3, 4].map((i) => <path key={i} d={starPath(13, 0.42, -96 + i * 48, 480 + (i % 2) * 18)} fill={d} />)}</g>;
export const Dresses: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const g = f(1.08); const c: [string, string][] = [['#c2183c', GOLD], ['#1d6fb8', '#fff'], ['#118a62', GOLD], ['#7b2fa8', '#ffd1ec']]; const lid = L(fr, g - 4, g + 3, 0, 1, easeIn), bow = pop(fr - g - 3, 8, 260);
  return <AbsoluteFill style={{background: 'radial-gradient(80% 60% at 50% 35%, #ffd9c2, #e88f8f)'}}><Rays c="#ffffff44" y={62} /><Svg>
      <rect x={-20} y={330} width={1120} height={24} rx={12} fill="#7d5a3a" />
      {c.map(([a, b], i) => {const x0 = 165 + i * 250; const q = L(fr, 15 + i * 3, 26 + i * 3, 0, 1, Easing.inOut(Easing.quad)); const e = L(fr, 0, 12 + i * 2, 900, 0); const x = x0 + (540 - x0) * q + e, y = 440 + q * 880 - Math.sin(q * Math.PI) * 210; return q > 0.99 ? null : <g key={i} transform={`translate(${x} ${y}) rotate(${Math.sin(fr / 5 + i) * 5 + e * 0.02 + q * (i % 2 ? 40 : -40)}) scale(${1.22 - q * 0.8})`}><Dress c={a} d={b} /></g>;})}
      <g transform={`translate(540 1390) scale(${L(fr, 0, 12, 0.3, 1) * (1 + 0.05 * bow)})`} style={{filter: 'drop-shadow(0 30px 40px #0006)'}}><rect x={-290} y={-110} width={580} height={370} rx={16} fill="#b81f43" /><rect x={-44} y={-110} width={88} height={370} fill={GOLD} /><g opacity={fr < g - 5 ? 0 : 1} transform={`translate(0 ${-200 - (1 - lid) * 520}) rotate(${(1 - lid) * 24})`}><rect x={-320} y={0} width={640} height={104} rx={14} fill="#d92c55" /><rect x={-44} y={0} width={88} height={104} fill={GOLD} /></g><g transform={`translate(0 -200) scale(${bow})`}><path d="M0 0 C-60 -150 -220 -140 -190 -50 C-170 10 -60 10 0 0 C60 10 170 10 190 -50 C220 -140 60 -150 0 0Z" fill={GOLD} stroke="#b57f12" strokeWidth={7} /><circle r={32} fill="#ffe08a" /></g></g>
      {fr > g ? Array.from({length: 34}, (_, i) => {const t = fr - g, an = -Math.PI * random(`da${i}`), v = 16 + random(`dv${i}`) * 26; return <rect key={i} x={540 + Math.cos(an) * v * t} y={1200 + Math.sin(an) * v * t + 0.8 * t * t} width={22} height={13} fill={[GOLD, RED, '#1d6fb8', '#fff'][i % 4]} transform={`rotate(${t * 20 + i * 40} ${540 + Math.cos(an) * v * t} ${1200 + Math.sin(an) * v * t + 0.8 * t * t})`} />;}) : null}
    </Svg>
    <Tag t="O‘Z LIBOSLARINI" at={2} to={g - 1} y={1075} size={74} bg={INK} color={PAPER} rot={-3} />
    <Slam t="SOVG‘A QILGAN" at={g} to={len + 8} y={560} size={225} color="#b81f43" from="big" step={0.3} />
  </AbsoluteFill>;
};

/** 1:13.95 Ikki yulduz arg‘imchoqda: kim zo‘r? */
export const Duel: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame(); const a1 = L(fr, f(1.62), f(1.85), 0, 1), a2 = L(fr, f(2.72), f(2.95), 0, 1); const m = a1 * (1 - a2), n = a2; const e = L(fr, 0, 13, 0, 1);
  const tilt = Math.sin(fr / 11) * 4 * (1 - a1) - m * 9 + n * 9; const r = (tilt * Math.PI) / 180; const Y = (s: number) => Math.sin(r) * 270 * s;
  return <AbsoluteFill style={{background: INK}}>
    <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 20% 45%, #d98a0b, #5a2c02)', clipPath: 'polygon(0 0,62% 0,38% 100%,0 100%)', transform: `translateX(${(e - 1) * 100}%)`, filter: `brightness(${1 + m * 0.35 - n * 0.4})`}} /><AbsoluteFill style={{background: 'radial-gradient(90% 60% at 80% 45%, #d3204c, #4a0420)', clipPath: 'polygon(62% 0,100% 0,100% 100%,38% 100%)', transform: `translateX(${(1 - e) * 100}%)`, filter: `brightness(${1 + n * 0.35 - m * 0.4})`}} />
    <Rays c="#ffffff22" y={46} sp={0.4} /><Bokeh n={24} o={0.45} />
    <Svg><g transform={`rotate(${tilt} 540 1350)`}><rect x={40} y={1332} width={1000} height={36} rx={18} fill={PAPER} /></g><path d="M540 1355 L660 1560 H420Z" fill={PAPER} />
      <path d={starPath(330 * e * (1 + m * 0.18), 0.52, 285, 860 + Y(-1))} fill={GOLD} transform={`rotate(${fr * 0.4} 285 ${860 + Y(-1)})`} /><path d={starPath(330 * e * (1 + n * 0.18), 0.52, 795, 860 + Y(1))} fill={RED} stroke="#ffb3c0" strokeWidth={5} transform={`rotate(${-fr * 0.4} 795 ${860 + Y(1)})`} /></Svg>
    <div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, clipPath: `polygon(0 0,100% 0,100% ${((1345 + Y(1) * 1.7) / 1920) * 100}%,0 ${((1345 + Y(-1) * 1.7) / 1920) * 100}%)`}}>
      <Cut n="mom" x={305 - (1 - e) * 800} y={150 + Y(-1)} w={1130} tf={`scale(${1 + m * 0.13})`} style={{transformOrigin: '45% 60%', filter: `brightness(${1.12 - n * 0.45})`}} /><Cut n="nilv" x={760 + (1 - e) * 800} y={490 + Y(1)} w={620} tf={`scale(${1 + n * 0.13})`} style={{transformOrigin: '50% 60%', filter: `brightness(${1.12 - m * 0.45})`}} /></div>
    <div style={{position: 'absolute', left: 20, width: 500, top: 1365 + Y(-1), textAlign: 'center', transform: `rotate(${tilt}deg) scale(${1 + m * 0.3})`}}><span style={{fontFamily: 'Anton', fontSize: 120, color: INK, background: GOLD, padding: '0 28px 6px', borderRadius: 14}}>ONASI</span></div><div style={{position: 'absolute', left: 560, width: 500, top: 1365 + Y(1), textAlign: 'center', transform: `rotate(${tilt}deg) scale(${1 + n * 0.3})`}}><span style={{fontFamily: 'Anton', fontSize: 120, color: '#fff', background: RED, padding: '0 28px 6px', borderRadius: 14}}>QIZI</span></div>
    <Slam t="KIM ZO‘R?" at={f(0.8)} to={len + 8} y={225} size={265} from="big" />
  </AbsoluteFill>;
};

/** Hook ustidagi yulduz konturi va kamera chaqnashlari */
export const HookFx: React.FC = () => {const fr = useCurrentFrame(); if (fr > 27) return null; return <><Svg style={{mixBlendMode: 'screen'}}>{[0, 5, 10].map((d) => <path key={d} d={starPath(120 + (fr + 8 - d) * 62, 0.45, 540, 640)} fill="none" stroke={GOLD} strokeWidth={22} opacity={Math.max(0, 0.75 - (fr + 8 - d) / 24)} />)}{[[160, 1330, 4], [930, 1150, 9], [240, 700, 14], [880, 420, 18]].map(([x, y, t]) => {const q = fr - t; return q < 0 || q > 5 ? null : <g key={t} transform={`translate(${x} ${y})`}><circle r={210 * (1 - q / 6)} fill="#fff" opacity={0.75 - q * 0.12} style={{filter: 'blur(26px)'}} /><path d={starPath(190, 0.09)} fill="#fff" opacity={1 - q / 6} /></g>;})}</Svg></>;};
