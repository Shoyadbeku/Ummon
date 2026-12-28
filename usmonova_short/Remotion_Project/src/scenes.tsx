import React from 'react';
import {AbsoluteFill, Easing, interpolate, random, useCurrentFrame} from 'remotion';
import {geoOrthographic, geoPath, geoInterpolate, geoGraticule10} from 'd3-geo';
import {feature} from 'topojson-client';
import world from './data/world.json';
import {Clip, GOLD, INK, Matte, PAPER, RED, Slam, Tag, cl, ease, f, pop} from './fx';

/** Bosh ortidagi ulkan yozuv: xira fon → matn → odam */
export const Behind: React.FC<{id: string; word: string; size: number; y: number; color: string; drop: number; at?: number}> = ({id, word, size, y, color, drop, at = 0}) => {
  const fr = useCurrentFrame();
  const z = 1.34 - 0.26 * ease(Math.min(1, fr / 12)) + fr * 0.0012;
  const mask = 'linear-gradient(to bottom, transparent 30%, #000 44%)';
  const tf = `translateY(${drop - fr * 0.05}%) scale(${z})`;
  return (
    <AbsoluteFill style={{background: INK}}>
      <Clip id={id} style={{transform: `scale(${1.5 + fr * 0.002})`, filter: 'blur(26px) brightness(.62) saturate(1.3)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center', fontFamily: 'Anton', fontSize: size, lineHeight: 1, color, whiteSpace: 'nowrap', transform: `scale(${at === 0 ? 1.5 - 0.5 * ease(Math.min(1, (fr + 5) / 13)) : interpolate(fr, [0, 9], [1.7, 1], {...cl, easing: ease})}, 1.12)`, textShadow: `0 0 90px ${color}66`}}>{word}</div>
      <Clip id={id} style={{transform: tf, maskImage: mask, WebkitMaskImage: mask}} />
      <Matte id={id} style={{transform: tf}} />
    </AbsoluteFill>
  );
};

const House: React.FC<{x: number; y: number; s: number; c: string; lit: number; i: number}> = ({x, y, s, c, lit, i}) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <polygon points="0,0 120,-60 120,60 0,120" fill={c} />
    <polygon points="0,0 -120,-60 -120,60 0,120" fill={c} style={{filter: 'brightness(.62)'}} />
    <polygon points="0,-120 120,-60 0,0 -120,-60" fill="#b4573c" />
    <polygon points="0,-120 120,-60 0,0" fill="#8f3f2c" />
    <polygon points="22,20 58,2 58,46 22,64" fill={lit > 0 ? '#ffd46b' : '#1a1830'} opacity={0.25 + 0.75 * lit} />
    <polygon points="74,-6 104,-21 104,58 74,73" fill="#3a2030" />
    <polygon points="-90,-22 -40,3 -40,46 -90,21" fill={lit > 0 ? '#ffc24d' : '#141226'} opacity={0.25 + 0.75 * lit} />
    {lit > 0 ? <circle cx={-10} cy={20} r={170} fill="url(#lamp)" opacity={lit * 0.75} /> : null}
  </g>
);

/** Mahalla xaritasi: uydan qo‘shnilarnikiga yo‘l */
export const Mahalla: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame();
  const P: [number, number][] = [[250, 1190], [560, 1030], [830, 800], [500, 640], [250, 800]];
  const path = 'M250 1330 C 330 1330 420 1240 560 1180 S 800 1010 830 950 S 640 850 500 790 S 300 860 250 950';
  const k = interpolate(fr, [6, 50], [0, 1], {...cl, easing: Easing.inOut(Easing.cubic)});
  const others: [number, number, number][] = [[930, 1180, 0.8], [90, 560, 0.75], [760, 480, 0.8], [1010, 620, 0.7], [90, 1010, 0.6], [660, 1400, 0.85], [350, 420, 0.65], [990, 1440, 0.8], [60, 1500, 0.8]];
  const pt = (t: number) => {const L = P.length - 1; const a = Math.min(L - 0.001, t * L); const i = Math.floor(a); const u = a - i; const b = Math.abs(Math.sin(a * Math.PI * 2.5)) * 26; return [P[i][0] + (P[i + 1][0] - P[i][0]) * u, P[i][1] + 148 + (P[i + 1][1] - P[i][1]) * u - b];};
  const [dx, dy] = pt(k);
  return (
    <AbsoluteFill style={{background: 'radial-gradient(90% 60% at 50% 45%, #3b2350 0%, #1b1230 55%, #0c0816 100%)'}}>
      <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%', transform: `perspective(1600px) rotateX(${14 - fr * 0.1}deg) scale(${1.22 - 0.0022 * fr}) translateY(${70 - fr}px)`}}>
        <defs><radialGradient id="lamp"><stop offset="0" stopColor="#ffcf66" stopOpacity=".55" /><stop offset="1" stopColor="#ffcf66" stopOpacity="0" /></radialGradient></defs>
        {Array.from({length: 16}, (_, i) => <line key={i} x1={-400 + i * 160} y1={0} x2={-1400 + i * 160 + 1920} y2={1920 * 0.96} stroke="#ffffff" strokeOpacity={0.04} strokeWidth={40} />)}
        {others.map(([x, y, s], i) => <House key={i} x={x} y={y} s={s} c="#5b4a78" lit={0} i={i} />)}
        <path d={path} pathLength={1} stroke="#000" strokeOpacity={0.35} strokeWidth={30} fill="none" strokeLinecap="round" />
        <path d={path} pathLength={1} stroke={GOLD} strokeWidth={13} fill="none" strokeLinecap="round" strokeDasharray={`${k} 2`} />
        {P.map(([x, y], i) => {
          const hit = 6 + i * 11;
          const s = i === 0 ? 1 : pop(fr - hit, 9);
          return <g key={i}><House x={x} y={y} s={0.95 + 0.12 * (i ? s : 0)} c={i ? '#c98d6a' : '#7d6d9c'} lit={i ? Math.min(1, s) : 0} i={i} />
            {i ? <g transform={`translate(${x} ${y - 178}) scale(${s})`}><circle r={58} fill="#fff" /><circle r={42} fill="#f2ead9" stroke="#2f6f8f" strokeWidth={6} /><ellipse rx={27} ry={20} fill="#e5a13b" /><circle cx={-8} cy={-6} r={6} fill="#c25a2b" /><circle cx={10} cy={3} r={6} fill="#c25a2b" /></g> : null}</g>;
        })}
        <g transform={`translate(${dx} ${dy})`}><ellipse cy={32} rx={30} ry={10} fill="#000" opacity={0.4} /><circle cy={-34} r={19} fill="#f3c9a5" /><path d="M-19 -38 Q0 -68 19 -38 Q12 -48 0 -47 Q-12 -48 -19 -38" fill="#2b1a1a" /><path d="M-20 30 L-12 -14 H12 L20 30 Z" fill={RED} /><circle r={62} fill="none" stroke={RED} strokeWidth={5} opacity={1 - ((fr % 14) / 14)} style={{transform: `scale(${0.5 + (fr % 14) / 14})`}} /></g>
      </svg>
      <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(8,5,16,.92) 10%, transparent 34%)'}} />
      <Slam t="QO‘SHNI" at={2} to={len + 4} y={1290} size={250} color={GOLD} />
      <Tag t="uyidan uyiga…" at={24} to={len + 4} y={1575} size={56} bg={RED} color="#fff" rot={-2} />
    </AbsoluteFill>
  );
};

/** 1995-yilgi duet: ikki kadr + aylanayotgan kasseta */
export const Kaseta: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame();
  const s = pop(fr - 3, 12, 150);
  const reel = (cx: number) => <g transform={`translate(${cx} 150) rotate(${fr * 9})`}><circle r={54} fill="#f4ead6" /><circle r={30} fill="#1b1622" />{[0, 60, 120, 180, 240, 300].map((a) => <rect key={a} x={-6} y={-54} width={12} height={24} fill="#1b1622" transform={`rotate(${a})`} />)}</g>;
  return (
    <AbsoluteFill style={{background: INK, transformOrigin: '50% 50%', transform: `scale(${interpolate(fr, [0, 20, 52, 66, len + 6], [2.3, 1, 1.02, 1.11, 1.13], {...cl, easing: Easing.inOut(Easing.cubic)})}) rotate(${interpolate(fr, [0, 20, 52, 66], [-9, 0, 0, 1.5], {...cl, easing: Easing.inOut(Easing.cubic)})}deg)`}}>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 960, overflow: 'hidden', transform: `translateX(${(1 - ease(Math.min(1, fr / 12))) * -100}%)`}}><Clip id="G_kaset" style={{height: 1920, top: -190, transform: `scale(${1.02 + fr * 0.0012})`}} /></div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 960, height: 960, overflow: 'hidden', transform: `translateX(${(1 - ease(Math.min(1, fr / 12))) * 100}%)`}}><Clip id="x_kas2" style={{height: 1920, top: -420, transform: `scale(${1.02 + fr * 0.0012})`}} /></div>
      <svg viewBox="0 0 900 560" style={{position: 'absolute', left: 90, top: 680, width: 900, transform: `scale(${s}) rotate(${(1 - s) * -30 - 3 + Math.sin(fr / 9) * 0.8}deg)`, filter: 'drop-shadow(0 30px 50px rgba(0,0,0,.65))'}}>
        <rect width={900} height={560} rx={36} fill="#241c2e" /><rect x={14} y={14} width={872} height={532} rx={28} fill="none" stroke="#4a3b5c" strokeWidth={4} />
        <rect x={50} y={44} width={800} height={390} rx={18} fill="#f4ead6" /><rect x={50} y={44} width={800} height={26} fill={RED} /><rect x={50} y={70} width={800} height={14} fill={GOLD} />
        <text x={450} y={164} textAnchor="middle" fontFamily="Playfair" fontStyle="italic" fontWeight={800} fontSize={72} fill={INK}>Shaytonga</text>
        <text x={450} y={236} textAnchor="middle" fontFamily="Playfair" fontStyle="italic" fontWeight={800} fontSize={66} fill={INK}>bo‘ysungan yuraklar</text>
        <g transform="translate(200 262)"><rect width={500} height={150} rx={75} fill="#3a2d48" transform="translate(0 0)" /><g transform="translate(0 -75)">{reel(90)}{reel(410)}</g>
          {Array.from({length: 13}, (_, i) => {const h = 14 + 74 * Math.abs(Math.sin(fr * 0.42 + i * 1.3) * random(`w${i}`) + 0.2); return <rect key={i} x={170 + i * 13} y={75 - h / 2} width={7} height={h} rx={3} fill={GOLD} />;})}</g>
        <path d="M200 560 L240 460 H660 L700 560 Z" fill="#17111f" /><circle cx={330} cy={515} r={15} fill="#4a3b5c" /><circle cx={570} cy={515} r={15} fill="#4a3b5c" />
      </svg>
      <Tag t="ONASI" at={12} to={len + 4} y={560} size={46} x={-330} />
      <Tag t="8 YOSHLI QIZI" at={16} to={len + 4} y={1270} size={46} x={260} bg={RED} color="#fff" />
    </AbsoluteFill>
  );
};

/** Televizor: "Navo TV" ko‘rsatuvidagi iqror */
export const Tv: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame();
  const s = pop(fr - 1, 13, 140);
  const on = interpolate(fr, [6, 13], [0, 1], {...cl, easing: ease});
  return (
    <AbsoluteFill style={{background: INK, transformOrigin: '40% 68%', transform: `scale(${1 + 2.6 * interpolate(fr, [len - 13, len + 1], [0, 1], {...cl, easing: Easing.in(Easing.cubic)})})`}}>
      <Clip id="G_tv" style={{transform: `scale(${1.08 + fr * 0.0014})`, filter: 'brightness(.8)'}} />
      <AbsoluteFill style={{background: 'linear-gradient(to top, rgba(10,6,20,.96) 30%, rgba(10,6,20,.25) 62%, transparent)'}} />
      <div style={{position: 'absolute', left: 130, top: 1010, width: 820, height: 600, transform: `translateY(${(1 - s) * 700}px) rotate(${(1 - s) * 14 - 1.5}deg)`}}>
        <svg viewBox="0 0 820 90" style={{position: 'absolute', top: -118, width: 820, overflow: 'visible'}}><path d="M410 130 L250 -40 M410 130 L590 -60" stroke="#8d8797" strokeWidth={9} strokeLinecap="round" /><circle cx={250} cy={-40} r={13} fill={GOLD} /><circle cx={590} cy={-60} r={13} fill={GOLD} /></svg>
        <div style={{position: 'absolute', inset: 0, borderRadius: 54, background: 'linear-gradient(160deg,#8a4b2c,#4d2615)', boxShadow: '0 40px 90px rgba(0,0,0,.7), inset 0 4px 0 #c07a50'}} />
        <div style={{position: 'absolute', left: 44, top: 44, width: 600, height: 512, borderRadius: 60, overflow: 'hidden', background: '#0a1420', boxShadow: 'inset 0 0 60px #000'}}>
          <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(circle at 50% 45%, #2a6df0, #0a1c6b 70%)', transform: `scaleY(${Math.max(0.01, on)})`}}>
            <div style={{position: 'absolute', width: '100%', top: 70, textAlign: 'center', fontFamily: 'Anton', fontSize: 178, color: '#fff', lineHeight: 1}}>NAVO TV</div>
            <div style={{position: 'absolute', left: 60, right: 60, top: 320, height: 110, display: 'flex', alignItems: 'center', justifyContent: 'space-between'}}>{Array.from({length: 23}, (_, i) => <div key={i} style={{width: 11, borderRadius: 6, background: GOLD, height: 16 + 92 * Math.abs(Math.sin(fr * 0.5 + i * 0.9) * random(`t${i}`))}} />)}</div>
          </div>
          <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.22) 0 3px, transparent 3px 7px)'}} />
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(130deg, rgba(255,255,255,.22), transparent 38%)'}} />
        </div>
        {[110, 230].map((y) => <div key={y} style={{position: 'absolute', right: 42, top: y, width: 92, height: 92, borderRadius: 50, background: 'radial-gradient(circle at 35% 30%, #f0d9b0, #7a5530)', transform: `rotate(${fr * 3}deg)`}}><div style={{position: 'absolute', left: 42, top: 6, width: 8, height: 36, background: '#3a200f'}} /></div>)}
        {[380, 410, 440, 470, 500].map((y) => <div key={y} style={{position: 'absolute', right: 42, top: y, width: 92, height: 10, borderRadius: 5, background: '#2c150a'}} />)}
      </div>
    </AbsoluteFill>
  );
};

const land = feature(world as any, (world as any).objects.countries) as any;
const TAS: [number, number] = [69.24, 41.3];
const LON: [number, number] = [-0.12, 51.5];
export const Globe: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame();
  const k = interpolate(fr, [10, 58], [0, 1], {...cl, easing: Easing.inOut(Easing.cubic)});
  const at = geoInterpolate(TAS, LON);
  const c = at(interpolate(fr, [4, 62], [0, 1], {...cl, easing: Easing.inOut(Easing.cubic)}));
  const z = interpolate(fr, [0, 14, 40, 78], [620, 1050, 1080, 1950], {...cl, easing: Easing.inOut(Easing.quad)});
  const proj = geoOrthographic().scale(z).translate([540, 900]).rotate([-c[0], -c[1] + 6, 0]).clipAngle(90).precision(0.4);
  const p = geoPath(proj);
  const line = {type: 'LineString', coordinates: Array.from({length: 50}, (_, i) => at((i / 49) * Math.max(0.001, k)))} as any;
  const pl = proj(at(k)) || [0, 0];
  const nx = proj(at(Math.min(1, k + 0.01))) || pl, pv = proj(at(Math.max(0, k - 0.01))) || pl;
  const ang = (Math.atan2(nx[1] - pv[1], nx[0] - pv[0]) * 180) / Math.PI;
  const a = proj(TAS) || [0, 0], b = proj(LON) || [0, 0];
  const bp = pop(fr - 52, 9);
  const vis = (q: [number, number]) => Math.hypot(q[0] - 540, q[1] - 900) < z * 0.97 && q[0] < 1120;
  return (
    <AbsoluteFill style={{background: 'radial-gradient(80% 55% at 50% 47%, #16456f 0%, #0a1c3a 55%, #050a18 100%)'}}>
      {Array.from({length: 60}, (_, i) => <div key={i} style={{position: 'absolute', left: `${random(`sx${i}`) * 100}%`, top: `${random(`sy${i}`) * 100}%`, width: 4, height: 4, borderRadius: 4, background: '#fff', opacity: random(`so${i}`) * 0.7}} />)}
      <svg viewBox="0 0 1080 1920" style={{position: 'absolute', width: '100%', height: '100%'}}>
        <defs><radialGradient id="sea" cx="38%" cy="32%"><stop offset="0" stopColor="#2f86b8" /><stop offset="1" stopColor="#0c2f57" /></radialGradient><radialGradient id="sh" cx="38%" cy="32%"><stop offset=".55" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity=".6" /></radialGradient></defs>
        <circle cx={540} cy={900} r={z + 26} fill="#6fd0ff" opacity={0.16} /><circle cx={540} cy={900} r={z} fill="url(#sea)" />
        <path d={p(geoGraticule10()) || ''} fill="none" stroke="#fff" strokeOpacity={0.09} strokeWidth={2} />
        {land.features.map((g: any, i: number) => {const n = g.properties.name; const uk = n === 'United Kingdom', uz = n === 'Uzbekistan'; return <path key={i} d={p(g) || ''} fill={uz ? '#23b06b' : uk ? (fr > 50 ? RED : '#e8d3a2') : '#e3cf9f'} stroke="#8a7346" strokeWidth={1.6} />;})}
        <circle cx={540} cy={900} r={z} fill="url(#sh)" />
        <path d={p(line) || ''} fill="none" stroke="#000" strokeOpacity={0.3} strokeWidth={18} strokeLinecap="round" /><path d={p(line) || ''} fill="none" stroke={GOLD} strokeWidth={9} strokeDasharray="4 20" strokeLinecap="round" />
        {vis(a) ? <g transform={`translate(${a[0]} ${a[1]})`}><circle r={15} fill="#fff" /><circle r={9} fill="#23b06b" /></g> : null}
        {fr > 48 ? <g transform={`translate(${b[0]} ${b[1]})`}><circle r={30 + ((fr * 3) % 60)} fill="none" stroke={RED} strokeWidth={6} opacity={1 - ((fr * 3) % 60) / 60} /><g transform={`scale(${bp})`}><path d="M0 0 C-60 -70 -46 -140 0 -140 C46 -140 60 -70 0 0Z" fill={RED} stroke="#fff" strokeWidth={7} /><circle cy={-88} r={20} fill="#fff" /></g></g> : null}
        <g transform={`translate(${pl[0]} ${pl[1] - 14}) rotate(${ang}) scale(${2.6 * (1 - 0.9 * interpolate(fr, [54, 62], [0, 1], cl))})`}><path d="M34 0 C34 -5 26 -6 18 -6 L6 -6 L-10 -32 L-17 -32 L-9 -6 L-24 -5 L-31 -14 L-36 -14 L-32 0 L-36 14 L-31 14 L-24 5 L-9 6 L-17 32 L-10 32 L6 6 L18 6 C26 6 34 5 34 0Z" fill="#fff" stroke="#0a1c3a" strokeWidth={2} /></g>
      </svg>
      <Tag t="TOSHKENT" at={2} to={34} y={1240} size={62} bg="#23b06b" color="#fff" />
      <Slam t="BUYUK" at={28} to={len + 4} y={1300} size={170} />
      <Slam t="BRITANIYA" at={33} to={len + 4} y={1470} size={200} color={GOLD} />
    </AbsoluteFill>
  );
};

/** Diagonal split: ona izidan */
export const Split: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame();
  const e = ease(Math.min(1, fr / 13));
  return (
    <AbsoluteFill style={{background: INK}}>
      <AbsoluteFill style={{clipPath: 'polygon(0 0,100% 0,100% 40%,0 58%)', transform: `translateY(${(1 - e) * -60}%)`}}><Clip id="x_sp_mom" style={{transform: `translateY(-6%) scale(${1.06 + fr * 0.0014})`, filter: 'sepia(.35) saturate(.85)'}} /></AbsoluteFill>
      <AbsoluteFill style={{clipPath: 'polygon(0 58.6%,100% 40.6%,100% 100%,0 100%)', transform: `translateY(${(1 - e) * 60}%)`}}><Clip id="x_sp_nil" style={{transform: `translateY(38%) scale(${1.06 + fr * 0.0014})`}} /></AbsoluteFill>
      <div style={{position: 'absolute', left: -100, width: 1280, top: 938, height: 16, background: GOLD, transform: `rotate(-17.75deg) scaleX(${e})`, boxShadow: `0 0 50px ${GOLD}`}} />
      <Tag t="ONASI" at={6} to={len + 4} y={300} size={58} x={-310} rot={-4} />
      <Tag t="QIZI" at={10} to={len + 4} y={1240} size={58} x={-370} rot={-4} bg={RED} color="#fff" />
      <Slam t="IZIDAN" at={f(1.45)} to={len + 4} y={800} size={250} rot={-10} from="big" />
    </AbsoluteFill>
  );
};

/** Telefon va muxlislar yuraklari */
export const Phone: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame();
  const s = pop(fr - 1, 14, 120);
  const likes = Math.round(interpolate(fr, [10, 75], [0, 1], {...cl, easing: ease}) * 100);
  return (
    <AbsoluteFill style={{background: INK, perspective: 1800}}>
      <Clip id="G_phone" style={{transform: 'scale(1.35)', filter: 'blur(34px) brightness(.55) saturate(1.5)'}} />
      <div style={{position: 'absolute', left: 215, top: 250, width: 650, height: 1300, borderRadius: 92, background: '#0b0b0f', padding: 18, boxSizing: 'border-box', boxShadow: '0 60px 120px rgba(0,0,0,.7), 0 0 0 4px #55525e', transform: `translateY(${(1 - s) * 1500}px) rotateY(${-16 + fr * 0.32}deg) rotateZ(${-3 + fr * 0.05}deg)`}}>
        <div style={{position: 'relative', width: '100%', height: '100%', borderRadius: 76, overflow: 'hidden', background: '#000'}}>
          <Clip id="G_phone" style={{transform: 'scale(1.16) translateY(4%)'}} />
          <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(to top, rgba(0,0,0,.85) 9%, transparent 38%)'}} />
          <div style={{position: 'absolute', left: 215, top: 18, width: 184, height: 46, borderRadius: 30, background: '#000'}} />
          <div style={{position: 'absolute', left: 34, bottom: 62, fontFamily: 'Montserrat', color: '#fff'}}><div style={{fontWeight: 900, fontSize: 40}}>Nilufar Usmonova</div></div>
          <div style={{position: 'absolute', left: 34, right: 34, bottom: 34, height: 7, borderRadius: 5, background: '#ffffff44'}}><div style={{width: `${likes}%`, height: 7, borderRadius: 5, background: '#fff'}} /></div>
        </div>
      </div>
      {Array.from({length: 22}, (_, i) => {
        const st = 10 + i * 3; const t = (fr - st) / 42; if (t < 0 || t > 1) return null;
        const sz = 60 + random(`hs${i}`) * 90;
        return <svg key={i} viewBox="0 0 32 30" style={{position: 'absolute', width: sz, left: 760 + Math.sin(t * 5 + i) * 70 + random(`hx${i}`) * 130, top: 1330 - t * 1050, opacity: 1 - t * t, transform: `scale(${pop(fr - st, 9)}) rotate(${(random(`hr${i}`) - 0.5) * 50}deg)`}}><path d="M16 29 C-8 13 3 -3 16 7 C29 -3 40 13 16 29Z" fill={i % 3 ? RED : '#ff7aa2'} /></svg>;
      })}
      <Slam t="INSTAGRAM" at={f(0.6)} to={f(1.7)} y={1545} size={150} />
      <Slam t="MUXLISLARIGA" at={f(1.72)} to={len + 4} y={1545} size={150} color={GOLD} />
    </AbsoluteFill>
  );
};

/** Kim zo‘r? */
export const Versus: React.FC<{len: number}> = ({len}) => {
  const fr = useCurrentFrame();
  const e = ease(Math.min(1, fr / 12));
  const a = interpolate(fr, [f(1.68), f(1.85), f(2.3), f(2.45)], [0, 1, 1, 0.25], cl);
  const b = interpolate(fr, [f(2.75), f(2.95)], [0, 1], cl);
  const vs = pop(fr - 9, 8, 260);
  const Side = (p: {id: string; left: boolean; w: number; name: string; bg: string; col: string}) => (
    <div style={{position: 'absolute', top: 0, bottom: 0, left: p.left ? 0 : 545, width: 535, overflow: 'hidden', transform: `translateY(${(1 - e) * (p.left ? -100 : 100)}%)`}}>
      <Clip id={p.id} style={{width: 1080, left: p.left ? -272 : -400, transform: `scale(${1.02 + fr * 0.0006 + p.w * 0.1})`, filter: `brightness(${0.72 + p.w * 0.4}) saturate(${0.75 + p.w * 0.4})`}} />
      <div style={{position: 'absolute', inset: 0, boxShadow: `inset 0 0 0 ${p.w * 16}px ${p.bg}`}} />
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(to top, rgba(6,4,12,.9) 14%, transparent 46%)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 1330, textAlign: 'center', transform: `scale(${1 + p.w * 0.28})`}}><span style={{display: 'inline-block', fontFamily: 'Anton', fontSize: 128, lineHeight: 1.1, color: p.col, background: p.bg, padding: '4px 30px 10px', borderRadius: 14}}>{p.name}</span></div>
    </div>
  );
  return (
    <AbsoluteFill style={{background: GOLD}}>
      {Side({id: 'x_vs_mom', left: true, w: a, name: 'ONASI', bg: GOLD, col: INK})}
      {Side({id: 'x_vs_nil', left: false, w: b, name: 'QIZI', bg: RED, col: '#fff'})}
      <div style={{position: 'absolute', left: 540 - 125, top: 870, width: 250, height: 250, borderRadius: 200, background: INK, border: `12px solid ${PAPER}`, boxSizing: 'border-box', transform: `scale(${vs * (1 + 0.04 * Math.sin(fr / 3))}) rotate(${(1 - vs) * -120 - 6}deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 124, color: PAPER, boxShadow: '0 20px 60px rgba(0,0,0,.6)'}}>VS</div>
      <Slam t="KIM ZO‘R?" at={f(0.82)} to={len + 4} y={205} size={250} from="big" />
    </AbsoluteFill>
  );
};

/** Yakuniy chaqiriq: izoh yozish */
export const Comment: React.FC<{at: number}> = ({at}) => {
  const fr = useCurrentFrame() - at;
  if (fr < 0) return null;
  const s = pop(fr, 12, 200);
  const txt = 'Izohlarda yozing!';
  return (
    <div style={{position: 'absolute', left: 90, right: 90, top: 1120, transform: `translateY(${(1 - s) * 260}px) scale(${0.7 + 0.3 * s})`, opacity: Math.min(1, s)}}>
      <div style={{background: '#fff', borderRadius: 60, padding: '40px 46px', display: 'flex', alignItems: 'center', gap: 30, boxShadow: '0 30px 80px rgba(0,0,0,.55)'}}>
        <div style={{width: 96, height: 96, borderRadius: 60, background: GOLD, display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none'}}><svg viewBox="0 0 24 24" width={58}><circle cx={12} cy={8} r={4.6} fill={INK} /><path d="M2.5 22 C3 14.5 21 14.5 21.5 22Z" fill={INK} /></svg></div>
        <div style={{fontFamily: 'Montserrat', fontWeight: 900, fontSize: 66, color: INK, whiteSpace: 'nowrap'}}>{txt.slice(0, Math.max(0, Math.floor((fr - 3) * 1.1)))}<span style={{opacity: fr % 10 < 6 ? 1 : 0, color: RED}}>|</span></div>
      </div>
      <svg viewBox="0 0 100 130" width={130} style={{display: 'block', margin: '26px auto 0', transform: `translateY(${Math.sin(fr / 2.6) * 18}px)`}}><path d="M50 8 V104 M14 70 L50 110 L86 70" stroke={GOLD} strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
    </div>
  );
};
