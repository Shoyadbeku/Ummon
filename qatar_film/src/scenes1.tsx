// 0:00 – 2:27  Hook, taxt, marvarid, gaz koni
import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {Abs, BG, BODY, Bleed, C, Flame, H, HEAD, Lock, PERSON, Pearl, Pic, Small, Src, Svg, Vig, fmt, ioE, mix, pop, pr, rnd, serrPath, useT} from './kit';
import {Arc, At, Dot, G, GeoPath, K, Map, P, Tag, arcAt, useXY} from './Map';

const Vid: React.FC<{f: string; s?: React.CSSProperties}> = ({f, s}) => <OffthreadVideo muted src={staticFile(`clips/${f}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover', ...s}} />;

export const HookThrone = () => {
  const T = useT(), f = useCurrentFrame(), fall = pr(T, 0.95, 0.75, (x) => x * x), push = pr(T, 0, 2.6, (x) => x);
  return (
    <BG v="maroon">
      <Svg><path d={serrPath(1180 - push * 90, 130)} fill="#EADBB9" opacity={0.95} /></Svg>
      <Abs x={150} y={120} w={820} h={600} s={{transform: `rotate(${-5 + fall * 62}deg) translate(${fall * 120}px,${fall * 1100}px)`, transformOrigin: '10% 100%', border: '16px solid #f8f1e2', boxShadow: '0 40px 90px rgba(0,0,0,.6)', overflow: 'hidden'}}>
        <Vid f="c009" s={{filter: 'grayscale(1) contrast(1.15)'}} />
      </Abs>
      <Abs x={mix(1250, 860, pr(T, 0.05, 0.9)) - push * 40} y={70} w={1120} s={{transform: `scale(${1 + push * 0.07})`, transformOrigin: '50% 100%', filter: 'drop-shadow(-30px 20px 40px rgba(0,0,0,.65))'}}>
        <Pic src="cut/hamad.png" s={{width: 1120}} />
      </Abs>
      <Abs x={60} y={560} s={{background: C.ink, padding: '0 34px 14px', transform: `translateX(${(pr(T, 0, 0.35) - 1) * 700}px)`}}><div style={{fontFamily: HEAD, fontWeight: 800, fontSize: 190, lineHeight: 1, color: C.white}}>OTASINI</div></Abs>
      <Abs x={60} y={770} s={{background: C.maroon, padding: '2px 34px 16px', transform: `translateX(${(pr(T, 0.6, 0.35) - 1) * 1000}px)`}}><div style={{fontFamily: HEAD, fontWeight: 800, fontSize: 112, lineHeight: 1, color: C.gold}}>TAXTDAN AG‘DARGAN</div></Abs>
      {f < 4 ? <AbsoluteFill style={{background: '#fff', opacity: 0.5 - f * 0.12}} /> : null}
      <Src>Kadrlar: AP Archive / YouTube · Al Jazeera English / YouTube</Src>
    </BG>
  );
};
const CITIES: [string, [number, number]][] = [['LONDON', P.london], ['PARIJ', P.paris], ['VASHINGTON', P.wash], ['TEHRON', P.tehran], ['PEKIN', P.beijing], ['TOKIO', P.tokyo], ['QOHIRA', P.cairo], ['DEHLI', P.delhi], ['JENEVA', P.geneva]];
export const HookArcs = () => {
  const T = useT(), t = 2.7;
  return (
    <Map T={T} night cam={[[t, 51.2, 25.3, 7], [t + 1.5, 25, 27, 226], [t + 3, 25, 27, 238]]} hi={{Qatar: [C.gold, 1]}} tint={0.2}
      svg={<>{CITIES.map(([n, c], i) => <Arc key={n} a={P.doha} b={c} k={pr(T, t + 0.45 + i * 0.09, 0.9)} w={3.5} c={i % 3 ? C.gold : '#ff5c86'} />)}<Dot at={P.doha} T={T} a={t} c={C.maroon} r={14} /></>}>
      {CITIES.map(([n, c], i) => <Tag key={n} at={c} T={T} a={t + 1.1 + i * 0.08} size={34}>{n}</Tag>)}
      <H T={T} a={t + 0.15} size={190} x={90} y={620} align="left">QATAR</H><H T={T} a={4.2} size={64} x={96} y={810} align="left" color={C.gold} ls={3}>DUNYO QANDAY QARAM BO‘LDI?</H>
    </Map>
  );
};
export const DateCard: React.FC<{y: string; d: string; sub: string; red?: number}> = ({y, d, sub, red}) => {
  const T = useT(), f = useCurrentFrame(); const dg = y.split('');
  return (
    <BG v={red ? 'ink' : 'maroon'}>
      <Svg><path d={serrPath(300 + f * 1.2, 110)} fill={red ? '#3a0a12' : C.sand} opacity={red ? 1 : 0.93} /></Svg>
      <div style={{position: 'absolute', left: 0, width: 1920, top: 250, display: 'flex', justifyContent: 'center', gap: 16, transform: `scale(${1 + f * 0.0012})`}}>
        {dg.map((c, i) => { const n = Math.floor(f / 1.6 - i * 2.2), lock = f > 7 + i * 4; return <div key={i} style={{width: 230, height: 330, background: lock ? C.ink : '#241219', color: red ? C.red : C.white, fontFamily: HEAD, fontWeight: 800, fontSize: 330, lineHeight: '312px', textAlign: 'center', borderRadius: 10, overflow: 'hidden', position: 'relative', boxShadow: '0 25px 50px rgba(0,0,0,.45)'}}>{lock ? c : Math.abs((n * 7 + i * 3) % 10)}<div style={{position: 'absolute', left: 0, right: 0, top: 163, height: 4, background: 'rgba(0,0,0,.65)'}} /></div>; })}
      </div>
      <Abs x={0} y={620} w={1920} s={{textAlign: 'center'}}><span style={{display: 'inline-block', background: red ? C.red : C.gold, color: C.ink, fontFamily: HEAD, fontWeight: 800, fontSize: 128, lineHeight: 1, padding: '2px 46px 16px', transform: `scaleX(${pr(f, 14, 9)})`}}><span style={{opacity: pr(f, 19, 6)}}>{d}</span></span></Abs>
      {sub ? <Small T={f} a={24} y={800} size={40} color={C.white}><span style={{background: C.ink, padding: '8px 24px'}}>{sub}</span></Small> : null}
    </BG>
  );
};
export const SatZoom: React.FC<{img: string; label: string; sub: string; from: number; to: number; fx: number; fy: number}> = ({img, label, sub, from, to, fx, fy}) => {
  const f = useCurrentFrame(), k = pr(f, 4, 14), r = 330 - 110 * k;
  return (
    <Bleed src={`img/${img}.jpg`} from={from} to={to} fx={fx} fy={fy} dur={80} filter="saturate(.9) contrast(1.08) brightness(.82)"><Vig />
      <Svg><g opacity={k} transform={`translate(${fx * 1920},${fy * 1080})`}><circle r={r} fill="none" stroke={C.gold} strokeWidth={3} strokeDasharray="26 14" transform={`rotate(${f * 1.4})`} />{[0, 90, 180, 270].map((a) => <path key={a} d={`M${r - 26},0H${r + 40}`} stroke="#fff" strokeWidth={4} transform={`rotate(${a})`} />)}</g></Svg>
      <H T={f} a={5} size={170} x={90} y={90} align="left" w={1500}>{label}</H><Small T={f} a={12} x={96} y={272} align="left" size={36}>{sub}</Small>
      <Src>Sun’iy yo‘ldosh: Copernicus Sentinel-2 (ESA)</Src>
    </Bleed>
  );
};
export const Telegram = () => {
  const T = useT(), f = useCurrentFrame(); const L: [string, number, number][] = [['SIZ ENDI HUKMDOR EMASSIZ.', 17.0, 1.2], ['TAXTINGIZNI TORTIB OLISHDI.', 18.7, 1.15]];
  return (
    <BG v="ink">
      <Abs x={330} y={mix(1100, 120, pr(T, 15.2, 0.6))} w={1260} h={770} s={{background: '#efe2c4', transform: `rotate(${-2.4 + f * 0.012}deg) scale(${1 + f * 0.0007})`, boxShadow: '0 50px 120px #000', backgroundImage: 'repeating-linear-gradient(0deg,rgba(90,50,20,.10) 0 2px,transparent 2px 76px)'}}>
        <Abs x={0} y={0} w={1260} h={110} s={{background: C.maroon, color: C.white, fontFamily: HEAD, fontWeight: 800, fontSize: 62, padding: '18px 50px', letterSpacing: 12}}>TELEGRAMMA</Abs>
        <Abs x={50} y={150} s={{fontFamily: 'monospace', fontSize: 34, color: '#5a3a24', lineHeight: 1.6}}>DOHA → JENEVA<br />27.06.1995</Abs>
        {L.map(([s, a, d], i) => { const n = Math.floor(s.length * Math.min(1, Math.max(0, (T - a) / d))); return <Abs key={i} x={50} y={320 + i * 150} s={{fontFamily: 'monospace', fontWeight: 700, fontSize: 72, letterSpacing: -2, color: '#2a0e0a'}}>{s.slice(0, n)}{n > 0 && n < s.length ? '█' : ''}</Abs>; })}
        <Abs x={860} y={150} s={{border: `7px solid ${C.maroon}`, color: C.maroon, fontFamily: HEAD, fontWeight: 800, fontSize: 54, padding: '6px 24px 12px', transform: `rotate(-9deg) scale(${mix(2.4, 1, pr(T, 16.2, 0.25))})`, opacity: pr(T, 16.2, 0.15)}}>SHOSHILINCH</Abs>
      </Abs>
      <Src>Grafik tasvir — haqiqiy hujjat emas</Src>
    </BG>
  );
};
export const SonReveal = () => {
  const T = useT(), k = pr(T, 21.55, 0.35), z = 1 + (T - 20.2) * 0.05;
  return (
    <BG v="ink"><Svg><path d={serrPath(-200 + k * 1500, 140)} fill={C.maroon} opacity={k} /></Svg>
      <Abs x={400} y={70} w={1120} s={{transform: `scale(${z})`, transformOrigin: '50% 100%', filter: `brightness(${0.02 + k}) contrast(${1 + (1 - k) * 0.6}) drop-shadow(0 0 ${70 - 50 * k}px rgba(255,220,170,.55))`}}><Pic src="cut/hamad.png" s={{width: 1120}} /></Abs>
      {T < 21.55 ? <H T={T} a={20.35} size={150} y={420}>KIM DEYSIZMI?</H> : <Abs x={0} y={760} w={1920} s={{textAlign: 'center', transform: `scale(${mix(1.5, 1, pr(T, 21.55, 0.25))})`}}><span style={{display: 'inline-block', background: C.ink, color: C.gold, fontFamily: HEAD, fontWeight: 800, fontSize: 150, lineHeight: 1, padding: '6px 50px 26px'}}>O‘Z O‘G‘LINGIZ</span></Abs>}
      <Src>Portret: Al Jazeera English / YouTube</Src>
    </BG>
  );
};
export const ZeroBullet = () => {
  const T = useT(), x = mix(-500, 960, pr(T, 22.65, 0.55)), k = pr(T, 23.85, 0.25);
  return (
    <BG v="ink"><Svg>
      {[0, 1, 2, 3].map((i) => <path key={i} d={`M${x - 330 - i * 60},${480 + i * 40}h${-300 - i * 80}`} stroke={C.sand} strokeWidth={4} opacity={0.4 * (1 - k)} />)}
      <g transform={`translate(${x},540)`}><path d="M-300,-78H60C200,-74 290,-32 330,0C290,32 200,74 60,78H-300Z" fill="url(#gold)" /><path d="M-300,-78H-60V78H-300Z" fill="#8f5c18" /><path d="M-330,-88h40v176h-40Z" fill="#5c3a10" /><path d="M-280,-52H200" stroke="#fff" strokeWidth={12} opacity={0.35} /></g>
      {k > 0 && <path d={`M520,860L${520 + 880 * k},${860 - 640 * k}`} stroke={C.red} strokeWidth={34} strokeLinecap="round" />}</Svg>
      <H T={T} a={23.0} size={120} y={130}>BITTA HAM O‘Q UZILMADI</H>
    </BG>
  );
};
export const MainTitle = () => {
  const T = useT(), k = pr(T, 31.9, 0.6);
  return (
    <Bleed src="img/iss072e519924.jpg" from={1.1} to={1.25} dur={90} filter="brightness(.75) contrast(1.15)"><Vig k={0.9} />
      <Svg><path d={serrPath(-150 + k * 700, 150)} fill={C.maroon} /></Svg>
      <H T={T} a={32.0} size={430} x={760} y={270} w={1160} align="left" ls={6}>QATAR</H>
      <H T={T} a={32.5} size={62} x={772} y={722} w={1100} align="left" color={C.gold} ls={5} weight={700}>TORTIB OLINGAN TAXT HIKOYASI</H>
      <Src>Tungi Doha, Xalqaro kosmik stansiyadan: NASA</Src>
    </Bleed>
  );
};
export const Fingertip = () => {
  const T = useT();
  const Fin = () => { const [x, y] = useXY()(51.2, 25.3); const k = pr(T, 35.0, 0.5), up = pr(T, 36.45, 0.35); const yy = mix(900, 0, k) + up * 700; return <g transform={`translate(${x + yy * 0.5},${y + yy}) rotate(-22)`}><path d="M-105,40C-112,-70 -70,-130 0,-130C70,-130 112,-70 105,40V1100H-105Z" fill="#c98f6b" stroke="#5e3520" strokeWidth={5} /><path d="M-62,-30C-62,-86 -38,-112 0,-112C38,-112 62,-86 62,-30C62,14 40,26 0,26C-40,26 -62,14 -62,-30Z" fill="#f3d5c4" stroke="#8d5a42" strokeWidth={4} /><path d="M-70,150q70,26 140,0M-72,172q72,26 144,0" stroke="#7c4a33" strokeWidth={5} fill="none" /></g>; };
  return (
    <Map T={T} cam={[[34.1, 48, 27, 44], [37, 49.5, 26, 32]]} hi={{Qatar: [C.gold, 1], 'Saudi Arabia': [C.sand, 0.25], Iran: [C.sand, 0.25]}} svg={<><Dot at={P.doha} T={T} a={34.2} /><Fin /></>}>
      <Tag at={[46, 23.2]} T={T} a={34.3} size={54}>SAUDIYA ARABISTONI</Tag><Tag at={[55, 32]} T={T} a={34.4} size={60}>ERON</Tag><Tag at={[53.4, 25.9]} T={T} a={34.2} size={46} c={C.gold}>QATAR</Tag>
    </Map>
  );
};
export const AreaCompare = () => {
  const T = useT(), g = G as any, sc = 2.75, a = pr(T, 43.9, 0.9), b = pr(T, 47.4, 0.7), ov = pr(T, 48.35, 0.55, ioE);
  return (
    <BG v="sand">
      <H T={T} a={43.7} size={92} y={80} color={C.deep} out={46.2}>TASAVVUR QILING</H>
      <Svg>
        <g transform={`translate(${mix(1330, 1010, ov)},455) scale(${sc})`} opacity={b}><path d={g.kmTosh.d} fill="#b08a52" stroke="#4d3514" strokeWidth={1.3} pathLength={1} /></g>
        <g transform={`translate(${mix(540, 960, ov)},${455}) scale(${sc * a})`}><path d={g.kmQatar.d} fill={C.maroon} fillOpacity={0.92} stroke="#fff" strokeWidth={1.2} /></g>
      </Svg>
      <Abs x={mix(290, 180, ov)} y={800} w={500} s={{opacity: a, textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 60, color: C.maroon, lineHeight: 1}}>QATAR<div style={{fontSize: 44, fontWeight: 700}}>≈ 11 600 km²</div></Abs>
      <Abs x={mix(1080, 1240, ov)} y={800} w={520} s={{opacity: b, textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 60, color: '#4d3514', lineHeight: 1}}>TOSHKENT VILOYATI<div style={{fontSize: 44, fontWeight: 700}}>≈ 15 300 km²</div></Abs>
      <div style={{position: 'absolute', left: 48, bottom: 44, fontFamily: BODY, fontSize: 21, color: C.deep, opacity: 0.75}}>Konturlar bir xil masshtabda · Natural Earth</div>
    </BG>
  );
};
export const PeopleGrid = () => {
  const T = useT(), hi = pr(T, 52.9, 0.5);
  return (
    <BG v="ink"><Svg>
      {Array.from({length: 100}, (_, i) => { const c = i % 20, r = Math.floor(i / 20), q = i < 10, k = pop(T, 49.5 + i * 0.011, 0.4); return <g key={i} transform={`translate(${245 + c * 75},${385 + r * 108}) scale(${0.86 * k * (q ? 1 + hi * 0.14 : 1)})`} opacity={q ? 1 : 1 - hi * 0.62}><path d={PERSON} fill={q && hi > 0.1 ? C.gold : C.sand} /></g>; })}</Svg>
      <H T={T} a={49.7} size={130} y={105} out={51.5}>3 000 000 AHOLI</H><H T={T} a={52.0} size={130} y={105} color={C.gold}>FUQAROLAR — 300 000</H>
      <Src>1 belgi ≈ 30 000 kishi</Src>
    </BG>
  );
};
export const Pop27 = () => {
  const T = useT(), n = mix(0, 27000, pr(T, 64.6, 1.4));
  return (
    <Map T={T} cam={[[62.4, 51.2, 25.4, 6.2], [67, 51.2, 25.4, 4.6]]} hi={{Qatar: [C.sand, 0.8]}} dim={0.42} tint={0.5}
      svg={<g>{Array.from({length: 27}, (_, i) => <At key={i} at={[51.0 + rnd(i) * 0.5, 24.8 + rnd(i + 50) * 1.2]}><circle r={7 * pop(T, 64.7 + i * 0.05)} fill={C.gold} /></At>)}</g>}>
      <H T={T} a={62.6} size={64} x={110} y={210} align="left" color={C.sand} ls={4}>20-ASR BOSHI</H>
      <H T={T} a={64.6} size={250} x={100} y={300} align="left" color={C.gold}>{fmt(n)}</H><H T={T} a={65.9} size={74} x={110} y={560} align="left">KISHI — BUTUN QATARDA</H>
      <Src>1 nuqta ≈ 1 000 kishi</Src>
    </Map>
  );
};
const Dhow: React.FC<{x: number; y: number; s: number}> = ({x, y, s}) => <g transform={`translate(${x},${y}) scale(${s})`}><path d="M-190,0C-120,34 110,34 210,-28L190,26C120,74 -120,74 -170,40Z" fill="#4a2c18" /><path d="M-10,6V-250" stroke="#3a2312" strokeWidth={9} /><path d="M-120,-60L70,-290L96,-30Z" fill="#e8d9b8" /><path d="M-120,-60L70,-290" stroke="#6d4a2a" strokeWidth={6} /></g>;
export const PearlMen = () => {
  const T = useT(), f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg,#e9a35b 0%,#f3cd8e 42%,#d98f52 60%,#17647d 60.2%,#062031 100%)'}}>
      <Svg><circle cx={1420} cy={560} r={120} fill="#fff0cf" opacity={0.9} />
        {[0, 1, 2].map((i) => <Dhow key={i} x={420 + i * 520 + f * (0.7 + i * 0.25)} y={640 + i * 34 + Math.sin(f / 14 + i) * 7} s={0.85 + i * 0.25} />)}
        {Array.from({length: 10}, (_, i) => <g key={i} transform={`translate(${330 + i * 140},${900}) scale(${1.05 * pop(T, 67.2 + i * 0.06)})`}><path d={PERSON} fill={i < 9 ? '#0a1a24' : '#5f8797'} />{i < 9 ? <Pearl x={0} y={-92} r={13 * pop(T, 68.8 + i * 0.05)} /> : null}</g>)}
      </Svg>
      {T < 68.3 ? <Src>Sxematik tasvir</Src> : <AbsoluteFill style={{clipPath: `circle(${pr(T, 68.3, 0.55) * 75}% at 50% 60%)`}}><Bleed src="img/pearl.jpg" from={1.02} to={1.2} fx={0.55} fy={0.62} dur={105} filter="sepia(.35) contrast(1.05) brightness(.82)"><Vig k={0.75} /></Bleed><Src>Fors ko‘rfazidagi arab marvaridchilari, arxiv surati / Wikimedia Commons</Src></AbsoluteFill>}
      {T < 68.3 ? null : <Abs x={0} y={90} w={1920} s={{textAlign: 'center'}}><span style={{display: 'inline-block', background: C.maroon, color: C.white, fontFamily: HEAD, fontWeight: 800, fontSize: 100, lineHeight: 1, padding: '4px 40px 18px', opacity: pr(T, 68.4, 0.3)}}>HAMMASI BITTA ISH BILAN BAND</span></Abs>}
    </AbsoluteFill>
  );
};
export const PearlDive = () => {
  const T = useT(), f = useCurrentFrame(), d = pr(T, 70.4, 1.9, ioE), op = pr(T, 72.05, 0.5);
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg,#1f8fae ${-d * 60}%,#0b3c58 ${70 - d * 30}%,#030d18 100%)`}}><Svg>
      {[0, 1, 2, 3].map((i) => <path key={i} d={`M${600 + i * 210},-60L${480 + i * 250},1100H${640 + i * 250}Z`} fill="#fff" opacity={0.05 * (1 - d * 0.7)} />)}
      <path d={`M960,-20V${mix(40, 660, d)}`} stroke="#d9c69c" strokeWidth={5} />
      <g transform={`translate(960,${mix(90, 640, d)}) rotate(${172 + Math.sin(f / 5) * 5}) scale(2.1)`}><path d={PERSON} fill="#03121c" /><path d="M-18,-20L-48,-62M18,-20L44,-66" stroke="#03121c" strokeWidth={9} strokeLinecap="round" /></g>
      {Array.from({length: 16}, (_, i) => <circle key={i} cx={930 + rnd(i) * 90} cy={((640 - f * (3 + rnd(i) * 4) - i * 60) % 800 + 800) % 800} r={4 + rnd(i + 9) * 9} fill="none" stroke="#bfeaff" strokeWidth={2.5} opacity={0.6} />)}
      <path d="M0,960Q300,900 640,950T1300,940T1920,960V1080H0Z" fill="#2b2415" />
      <g transform="translate(960,900) scale(1.5)"><path d="M-110,0Q0,70 110,0Q60,40 0,40T-110,0Z" fill="#8d7a63" /><g transform={`rotate(${-38 * op},-105,0)`}><path d="M-110,0Q0,-78 110,0Z" fill="#a8937a" stroke="#5a4a38" strokeWidth={4} /></g><Pearl x={5} y={2} r={22 * op} /></g>
      <path d="M1500,120V800" stroke="#fff" strokeWidth={3} opacity={0.5} />{[0, 5, 10, 15].map((m) => <g key={m} opacity={0.8}><path d={`M1485,${120 + m * 45}h30`} stroke="#fff" strokeWidth={3} /><text x={1535} y={132 + m * 45} fill="#fff" fontFamily={HEAD} fontSize={38} fontWeight={700}>{m} m</text></g>)}<path d={`M1450,${mix(120, 795, d) - 14}l24,14l-24,14Z`} fill={C.gold} />
    </Svg><H T={T} a={71.9} size={190} x={110} y={210} align="left" w={900}>MARVARID</H><Src>Sxematik tasvir</Src></AbsoluteFill>
  );
};
export const JapanPearl = () => {
  const T = useT();
  return (
    <Map T={T} cam={[[73.35, 95, 28, 120], [74.6, 137, 35, 26], [77, 137, 35, 21]]} hi={{Japan: ['#ff6f91', 0.9], Qatar: [C.gold, 1]}} svg={<Dot at={P.toba} T={T} a={74.3} c="#ff6f91" />}>
      <Tag at={P.toba} T={T} a={74.3} size={78} dy={-90}>YAPONIYA</Tag>
      <Svg>{Array.from({length: 24}, (_, i) => <Pearl key={i} x={1230 + (i % 6) * 100} y={330 + Math.floor(i / 6) * 100} r={34 * pop(T, 75.2 + i * 0.035)} />)}</Svg>
      <H T={T} a={75.2} size={84} x={1160} y={740} w={680} color={C.gold}>SUN’IY MARVARID</H>
    </Map>
  );
};
export const Crash29 = () => {
  const T = useT(), pts = [0, 6, 3, 10, 7, 16, 12, 18, 14, 20, 60, 48, 74, 66, 92, 88, 108], k = pr(T, 77.1, 2.2, (x) => x), n = k * (pts.length - 1);
  const X = (i: number) => 220 + i * 95, Y = (v: number) => 300 + v * 5; let d = `M${X(0)},${Y(pts[0])}`; for (let i = 1; i <= Math.ceil(n); i++) { const u = Math.min(1, n - i + 1); d += `L${mix(X(i - 1), X(i), u)},${mix(Y(pts[i - 1]), Y(pts[i]), u)}`; }
  return (
    <BG v="ink"><Svg>{[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M200,${300 + i * 135}H1760`} stroke="#fff" opacity={0.12} strokeWidth={2} />)}<path d={d} fill="none" stroke={C.red} strokeWidth={14} strokeLinejoin="round" /></Svg>
      <H T={T} a={77.1} size={300} x={150} y={440} align="left" color="rgba(255,255,255,.13)">1929</H><H T={T} a={78.0} size={120} y={90}>JAHON IQTISODIY INQIROZI</H><Src>Sxematik grafik</Src></BG>
  );
};
export const PearlPrice = () => {
  const T = useT(), k = pr(T, 81.4, 1.6, (x) => x * x), cr = pr(T, 81.6, 0.5), f = useCurrentFrame();
  return (
    <BG v="ink"><Svg><g transform={`translate(960,${460}) rotate(${f * 0.25})`} style={{filter: `grayscale(${k}) brightness(${1 - k * 0.55})`}}><Pearl x={0} y={0} r={250} /></g>
      <path d="M960,212L925,300L985,380L930,470L1000,560L950,640L980,706" fill="none" stroke="#120a10" strokeWidth={13} strokeDasharray={620} strokeDashoffset={620 * (1 - cr)} />
      <path d="M985,380L1070,430L1120,410M930,470L840,520L800,600" fill="none" stroke="#120a10" strokeWidth={8} strokeDasharray={260} strokeDashoffset={260 * (1 - pr(T, 82, 0.4))} />
      <g transform={`translate(1450,${mix(300, 640, k)})`}><path d="M-60,0H60L0,90Z" fill={C.red} /></g></Svg>
      <H T={T} a={80.4} size={92} y={755} color={C.sand}>QATARNING YAGONA BOYLIGI</H><H T={T} a={82.3} size={100} x={1180} y={180} w={560} color={C.red}>QADRSIZ</H></BG>
  );
};
export const Exodus = () => {
  const T = useT(); const to: [number, number][] = [[48.2, 25.6], [47.9, 28.6], [50.6, 27.0], [54.6, 24.4], [52.6, 28.0], [49.2, 23.7]];
  const Ppl = () => { const xy = useXY(); return <>{to.flatMap((b, i) => [0, 1, 2].map((j) => { const t = ((T - 83.4) * 0.42 + j * 0.33) % 1; const [x, y] = arcAt(xy, [51.2, 25.3], b, Math.max(0, t), 0.12); return T > 83.6 + j * 0.3 ? <g key={`${i}${j}`} transform={`translate(${x},${y}) scale(.62)`} opacity={1 - Math.abs(t - 0.5) * 1.6}><path d={PERSON} fill={C.sand} /></g> : null; }))}</>; };
  return <Map T={T} cam={[[83.25, 51.2, 25.6, 9], [86.1, 51.2, 25.6, 12]]} hi={{Qatar: [C.gold, 1 - pr(T, 84, 2) * 0.6]}} dim={0.45} svg={<>{to.map((b, i) => <Arc key={i} a={[51.2, 25.3]} b={b} k={pr(T, 83.4 + i * 0.08, 0.9)} bend={0.12} c={C.sand} w={3} dash o={0.7} />)}<Ppl /></>}><H T={T} a={84.0} size={120} y={80}>YURTINI TASHLAB KETDI</H></Map>;
};
export const PopDrop = () => {
  const T = useT(), k = pr(T, 87.4, 1.3, ioE), n = mix(27000, 16000, k), h = (n / 27000) * 470;
  return (
    <BG v="ink"><Svg><rect x={420} y={800 - 470} width={330} height={470} fill={C.sand} opacity={0.25} /><rect x={420} y={800 - 470 * pr(T, 86.1, 0.5)} width={330} height={470 * pr(T, 86.1, 0.5)} fill={C.sand} /><rect x={1170} y={800 - h * pr(T, 86.4, 0.5)} width={330} height={h * pr(T, 86.4, 0.5)} fill={C.maroon} /><path d={`M770,340L1150,${800 - h + 8}`} stroke={C.red} strokeWidth={9} strokeDasharray="22 14" opacity={k} /></Svg>
      <H T={T} a={86.2} size={92} x={385} y={225} w={400} color={C.sand}>27 000</H><H T={T} a={86.6} size={130} x={1085} y={800 - h - 150} w={500} color={C.gold}>{fmt(n)}</H>
      <H T={T} a={86.3} size={48} x={385} y={820} w={400} weight={700} color={C.sand}>ASR BOSHI</H><H T={T} a={86.6} size={48} x={1035} y={820} w={600} weight={700}>1940-YILLAR O‘RTASI</H></BG>
  );
};
export const Vanish = () => {
  const T = useT(), k = pr(T, 90.3, 2.2, (x) => x);
  const Pts = () => { const xy = useXY(); return <>{Array.from({length: 130}, (_, i) => { const [x, y] = xy(50.85 + rnd(i) * 0.7, 24.6 + rnd(i + 200) * 1.45); const d = Math.max(0, k * 1.6 - rnd(i + 90)); return <rect key={i} x={x + d * 300 * (0.3 + rnd(i + 5))} y={y - d * 160 * rnd(i + 7)} width={11} height={11} fill={C.sand} opacity={k > 0 ? Math.max(0, 1 - d * 1.3) * Math.min(1, k * 6) : 0} transform={`rotate(${d * 200},${x},${y})`} />; })}</>; };
  return <Map T={T} cam={[[89.7, 51.2, 25.35, 4.4], [92.9, 51.2, 25.35, 3.7]]} hi={{Qatar: [C.gold, Math.max(0, 1 - k * 1.25)]}} dim={0.3} tint={0.6} svg={<Pts />}><H T={T} a={90.9} size={130} y={790}>YO‘QOLIB KETISH ARAFASIDA</H></Map>;
};
export const SeaGlow = () => {
  const T = useT(), k = pr(T, 95.3, 0.8), f = useCurrentFrame();
  return <Bleed src="img/s35-27-016.jpg" from={1.05} to={1.2} dur={90} fx={0.55} fy={0.5} filter="brightness(.62) contrast(1.15) saturate(.85)"><Vig k={0.9} /><Svg><g transform="translate(1120,430)" opacity={k}>{[1, 2, 3].map((i) => <ellipse key={i} rx={90 * i + (f % 30) * 3} ry={55 * i + (f % 30) * 2} fill="none" stroke={C.gas} strokeWidth={4} opacity={0.75 - i * 0.18} />)}<ellipse rx={130} ry={80} fill={C.gas} opacity={0.35} /></g></Svg><H T={T} a={95.3} size={130} x={90} y={700} align="left">HAQIQIY XAZINA</H><H T={T} a={96.0} size={70} x={96} y={840} align="left" color={C.gas}>HALI OLDINDA</H><Src>Fors ko‘rfazi kosmosdan: NASA</Src></Bleed>;
};
const NF: [number, number][] = [[51.42, 26.28], [51.45, 26.62], [51.62, 26.96], [51.95, 27.08], [52.35, 27.02], [52.7, 26.78], [52.82, 26.45], [52.66, 26.14], [52.4, 25.92], [52.05, 25.84], [51.68, 25.98]];
export const NorthField: React.FC<{mode: 'find' | 'idle'}> = ({mode}) => {
  const T = useT(), find = mode === 'find', a = find ? 101.3 : 112.0, k = pr(T, a, 0.9), yr = Math.min(1991, Math.floor(mix(1971, 1991, pr(T, 112.6, 3.4, (x) => x)))), idle = find ? 0 : 1;
  const Rig = () => { const [x, y] = useXY()(52.1, 26.68); const q = pop(T, a - 0.8); return <g transform={`translate(${x},${y}) scale(${1.5 * q})`}><path d="M-46,0H46V10H-46ZM-34,10V62M34,10V62M-34,10L34,62M34,10L-34,62M-14,0L0,-86L14,0M-9,-30H9M-6,-54H6" stroke="#fff" strokeWidth={5} fill="none" /></g>; };
  return (
    <Map T={T} cam={find ? [[97.45, 51, 27, 22], [100.2, 51.8, 26.1, 7], [102.7, 51.9, 26.2, 5.6]] : [[111.95, 52, 26.4, 5], [117, 52, 26.5, 4.2]]} hi={{Qatar: [C.gold, 0.8]}}
      svg={<><GeoPath pts={NF} close fill={C.gas} fo={0.45 * k * (1 - 0.35 * idle)} stroke={C.gas} sw={5} o={k} dash={idle ? '16 10' : undefined} />{find ? <Rig /> : null}</>}>
      <Tag at={[51.2, 25.1]} T={T} a={find ? 99.8 : 112} size={64}>QATAR</Tag><Tag at={[52.15, 26.95]} T={T} a={a + 0.3} size={56} c="#dff5ff" dy={find ? -110 : -20}>SHIMOLIY KON</Tag>
      {find ? <><H T={T} a={97.8} size={210} x={90} y={90} align="left">1971</H><H T={T} a={99.4} size={82} x={98} y={290} align="left" color={C.gold}>SHELL KOMPANIYASI</H></> : <><H T={T} a={112.3} size={300} x={90} y={90} align="left" color={C.gold}>{yr}</H><H T={T} a={115.2} size={74} x={100} y={390} align="left">DEYARLI TEGILMAGAN</H><H T={T} a={113.2} size={44} x={100} y={480} align="left" color={C.gas}>DUNYODAGI ENG KATTA GAZ KONI</H></>}
      <Src>Kon chegarasi taxminiy, sxematik</Src>
    </Map>
  );
};
export const OilNotGas = () => {
  const T = useT(), st = pr(T, 105.25, 0.25), g = pr(T, 105.95, 0.35);
  return (
    <BG v="ink"><Svg><g opacity={1 - g * 0.75}><path d="M600,250C700,400 760,500 760,590A160,160 0 0 1 440,590C440,500 500,400 600,250Z" fill="#17110c" stroke={C.gold} strokeWidth={7} /></g>{g > 0 ? <g opacity={g}><Flame x={1320} y={750} s={4.6 * pop(T, 105.95)} /></g> : null}<path d={`M330,300L${330 + 540 * st},${300 + 430 * st}`} stroke={C.red} strokeWidth={26} strokeLinecap="round" /></Svg>
      <H T={T} a={104.75} size={150} x={300} y={760} w={600} color={C.dim}>NEFT</H><H T={T} a={105.95} size={190} x={1020} y={740} w={600} color={C.gas}>GAZ</H></BG>
  );
};
export const GasBarrier = () => {
  const T = useT(), f = useCurrentFrame(), k = pr(T, 107.4, 1.6, ioE);
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg,#1a2230 0%,#40506a 55%,#0d5470 55.2%,#03131f 100%)'}}><Svg>
      <path d="M0,640L260,600L390,630L420,1080H0Z" fill="#c8a873" /><path d="M1920,640L1660,600L1530,630L1500,1080H1920Z" fill="#7d8b6b" />
      {[0, 1, 2].map((i) => <path key={i} d={`M400,${640 + i * 30}q60,-14 120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0`} fill="none" stroke="#fff" opacity={0.12} strokeWidth={4} transform={`translate(${Math.sin(f / 15 + i) * 12},0)`} />)}
      <path d="M200,560H330V600H200Z" fill="#7a1231" /><path d={`M330,580H${mix(330, 700, k)}`} stroke={C.gas} strokeWidth={30} strokeLinecap="round" />
      {T > 108.8 ? Array.from({length: 26}, (_, i) => { const t = (f * 0.02 + rnd(i)) % 1; return <circle key={i} cx={705 + t * 240 * (0.4 + rnd(i + 3))} cy={575 - t * 330 * (0.4 + rnd(i + 8))} r={12 + t * 38} fill={C.gas} opacity={0.4 * (1 - t)} />; }) : null}
      <g opacity={pr(T, 109.1, 0.3)}><path d="M820,470L920,570M920,470L820,570" stroke={C.red} strokeWidth={26} strokeLinecap="round" transform={`translate(80,60)`} /></g></Svg>
      <H T={T} a={106.9} size={90} y={90}>GAZNI DENGIZ ORTIGA SOTISH</H><H T={T} a={109.1} size={104} x={260} y={220} w={700} color={C.gold}>JUDA QIYIN</H><H T={T} a={110.0} size={104} x={960} y={220} w={700} color={C.red}>JUDA QIMMAT</H>
      <Small T={T} a={107.2} x={90} y={760} w={320} size={34} color={C.deep}>QATAR</Small><Small T={T} a={107.6} x={1530} y={760} w={380} size={34}>XARIDORLAR</Small><Src>Sxema</Src></AbsoluteFill>
  );
};
export const UnderFeet = () => {
  const T = useT(), f = useCurrentFrame(), y = -pr(T, 117.9, 0.9, ioE) * 260, l = pop(T, 120.75, 0.45);
  return (
    <AbsoluteFill style={{background: '#e8b878', overflow: 'hidden'}}><div style={{position: 'absolute', inset: 0, transform: `translateY(${y}px)`}}><Svg>
      <circle cx={1500} cy={210} r={110} fill="#fff3d2" /><path d="M0,520Q480,440 960,520T1920,500V1500H0Z" fill="#b57c3d" /><path d="M0,640Q500,600 960,640T1920,630V1500H0Z" fill="#6e4422" /><path d="M0,780Q500,750 960,785T1920,770V1500H0Z" fill="#3a2215" />
      <g transform="translate(960,480) scale(1.9)"><path d={PERSON} fill="#1d1109" /></g>
      <ellipse cx={960} cy={1070} rx={760} ry={190} fill="#0a2b3d" stroke={C.gas} strokeWidth={6} />{Array.from({length: 13}, (_, i) => <Flame key={i} x={360 + i * 100} y={1130 + Math.sin(i * 2) * 34} s={1.25} seed={i} />)}
      {l > 0 ? <Lock x={960} y={1050} s={3 * l} /> : null}</Svg></div>
      <Abs x={0} y={345} w={1920} s={{textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 170, lineHeight: 1, color: C.white, textShadow: '0 6px 30px rgba(0,0,0,.5)'}}>{'$1 000 000 000 000+'.slice(0, Math.floor(19 * pr(T, 118.7, 1.2, (x) => x)))}</Abs>
      <H T={T} a={121.0} size={84} y={515} color={C.gold}>LEKIN SOTA OLMAYSIZ</H><Src>Sxema — aniq summa emas</Src></AbsoluteFill>
  );
};
const Throne: React.FC<{x: number; y: number; s: number; c?: string}> = ({x, y, s, c = 'url(#gold)'}) => <g transform={`translate(${x},${y}) scale(${s})`}><path d="M-90,-250Q-90,-330 0,-370Q90,-330 90,-250V0H-90Z" fill={c} /><path d="M-62,-240Q-62,-296 0,-326Q62,-296 62,-240V-40H-62Z" fill="#7a1231" /><path d="M-120,-60H120V-20H-120ZM-130,-140H-90V-20H-130ZM90,-140H130V-20H90ZM-120,-20H-92V50H-120ZM92,-20H120V50H92Z" fill={c} /><circle cy={-352} r={16} fill={C.red} /></g>;
export const ThroneGame = () => { const T = useT(), k = pr(T, 122.4, 2.4, (x) => x); return <BG v="ink"><Svg><ellipse cx={960} cy={800} rx={560} ry={70} fill="#000" opacity={0.6} /><path d="M960,-100L420,820H1500Z" fill={C.gold} opacity={0.08} /><Throne x={960} y={750} s={1.45} />{[0, 1, 2, 3, 4, 5].map((i) => { const a = i * 60 + k * 70, x = 960 + Math.cos((a * Math.PI) / 180) * 620, z = Math.sin((a * Math.PI) / 180); return <g key={i} transform={`translate(${x},${800 + z * 90}) scale(${2 + z * 0.6})`} opacity={0.95}><path d={PERSON} fill={i % 2 ? '#1c1218' : '#3b202c'} stroke={C.gold} strokeOpacity={0.35} strokeWidth={1.5} /></g>; })}</Svg><H T={T} a={123.4} size={110} y={90}>TAXT ATROFIDAGI O‘YIN</H></BG>; };
export const Dynasty = () => {
  const T = useT(); const N: [string, string, number][] = [['AHMAD', '1960–1972', 127.4], ['XALIFA', '1972–1995', 128.2], ['HAMAD', '1995–2013', 128.9]];
  return <BG v="maroon"><Svg>{[0, 1].map((i) => <path key={i} d={`M${600 + i * 480},510h120l-20,-34l70,60l-70,60l20,-34h-120Z`} fill={C.gold} transform={`translate(${-10},0)`} opacity={pr(T, N[i + 1][2], 0.3)} />)}</Svg>{N.map(([n, y, a], i) => <Abs key={n} x={220 + i * 530} y={380 + (1 - pr(T, a, 0.4)) * 60} w={400} h={310} s={{opacity: pr(T, a, 0.3), background: C.ink, borderTop: `10px solid ${C.gold}`, textAlign: 'center', fontFamily: HEAD, fontWeight: 800, color: C.white, fontSize: 112, paddingTop: 56, lineHeight: 1}}>{n}<div style={{fontSize: 48, color: C.gold, fontWeight: 700, marginTop: 14}}>{y}</div></Abs>)}<H T={T} a={129.0} size={92} y={130}>HOKIMIYAT HAR DOIM HAM TINCH O‘TMAGAN</H></BG>;
};
export const Falcon72 = () => {
  const T = useT(), f = useCurrentFrame();
  const Fal = () => { const [x, y, r] = arcAt(useXY(), [49, 31.2], [57.5, 31.4], pr(T, 131.4, 3.4, (v) => v), 0.35); const w = 0.78 + Math.sin(f / 3) * 0.22; return <g transform={`translate(${x},${y}) rotate(${r * 0.6 + 8}) scale(1.5)`}>{[-1, 1].map((q) => <path key={q} d={`M22,${q * 6}C10,${q * 50 * w} -6,${q * 92 * w} -44,${q * 128 * w}C-40,${q * 92 * w} -34,${q * 40 * w} -22,${q * 6}Z`} fill="#1a0f14" stroke={C.sand} strokeWidth={2.5} />)}<path d="M56,0Q44,-12 24,-9Q-10,-12 -40,-5L-84,-18L-76,0L-84,18L-40,5Q-10,12 24,9Q44,12 56,0Z" fill="#1a0f14" stroke={C.sand} strokeWidth={2.5} /><circle cx={42} cy={-3} r={2.6} fill={C.gold} /></g>; };
  return <Map T={T} cam={[[130.25, 51.4, 27.4, 26], [131.6, 53, 30.5, 21], [134.7, 52, 29.2, 23]]} hi={{Iran: ['#6fbf8b', 0.8], Qatar: [C.gold, 1]}} svg={<><Dot at={[53, 30.6]} T={T} a={132.2} c="#6fbf8b" /><Dot at={P.doha} T={T} a={130.4} /><Fal /></>}><Tag at={[53, 30.6]} T={T} a={132.2} size={56} dy={80} sub="ov safarida">AMIR AHMAD</Tag><Tag at={P.doha} T={T} a={130.6} size={48} dx={-130} dy={0}>DOHA</Tag><H T={T} a={130.4} size={230} x={90} y={70} align="left">1972</H><H T={T} a={132.6} size={70} x={100} y={290} align="left" color={C.sand}>ERON</H></Map>;
};
export const Repeat23 = () => { const T = useT(), k = pr(T, 136.8, 1.5, ioE), L = 2 * Math.PI * 270; return <BG v="ink"><Svg><circle cx={960} cy={500} r={270} fill="none" stroke="#fff" opacity={0.12} strokeWidth={26} /><circle cx={960} cy={500} r={270} fill="none" stroke={C.maroon} strokeWidth={26} strokeDasharray={L} strokeDashoffset={L * (1 - k)} transform="rotate(-90 960 500)" strokeLinecap="round" /><g transform={`rotate(${k * 360} 960 500)`}><circle cx={960} cy={230} r={24} fill={C.gold} /></g></Svg><H T={T} a={136.75} size={210} y={375}>{Math.floor(mix(0, 23, k))} YIL</H><H T={T} a={136.7} size={150} x={130} y={420} w={420} align="left" color={C.sand}>1972</H><H T={T} a={138.0} size={150} x={1370} y={420} w={420} align="right" color={C.gold}>1995</H><H T={T} a={138.1} size={70} y={810}>TARIX TAKRORLANDI</H></BG>; };
export const WarOfWords = () => {
  const T = useT(), sh = T > 144.3 && T < 144.6 ? 8 : 0, f = useCurrentFrame();
  return <BG v="ink"><Abs x={0} y={0} w={960} h={1080} s={{overflow: 'hidden', borderRight: `10px solid ${C.gold}`}}><Vid f="c046" s={{filter: 'grayscale(1) brightness(.55)', transform: 'scale(1.15)'}} /></Abs><Abs x={970} y={0} w={950} h={1080} s={{overflow: 'hidden', background: C.maroon}}><Pic src="cut/hamad.png" s={{width: 1000, left: 20 + (f % 2 ? sh : -sh), top: 150}} /></Abs>
    <H T={T} a={143.05} size={70} x={60} y={70} w={840} align="left" color={C.gold}>OTA</H><H T={T} a={143.5} size={70} x={1010} y={70} w={840} align="right" color={C.gold}>O‘G‘IL</H>
    <Abs x={250} y={200} s={{transform: `translateX(${(1 - pr(T, 143.65, 0.3)) * -900}px) rotate(-3deg)`, background: C.red, color: '#fff', fontFamily: HEAD, fontWeight: 800, fontSize: 150, lineHeight: 1, padding: '4px 40px 18px'}}>«JOHIL ODAM»</Abs>
    <Abs x={60} y={720} s={{transform: `translateX(${(1 - pr(T, 145.2, 0.35)) * -1000}px)`, background: C.sand, color: C.deep, fontFamily: HEAD, fontWeight: 800, fontSize: 96, lineHeight: 1, padding: '4px 30px 14px'}}>«QONUNIY HUKMDOR — MEN»</Abs><Src>Kadrlar: AP Archive, Al Jazeera English / YouTube</Src></BG>;
};
export {Throne};
