// 2:27 – 5:39  Hisoblar, LNG, xaridlar, hammaga kerak bo'lish, qamal
import React from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame} from 'remotion';
import {Abs, BG, BODY, Bleed, C, Flame, H, HEAD, Lock, PERSON, Pic, Ship, Small, Src, Svg, Vig, fmt, ioE, mix, pop, pr, rnd, serrPath, useT} from './kit';
import {Arc, At, Dot, G, GeoPath, Map, P, Tag, arcAt, useXY} from './Map';
const lin = (x: number) => x;

export const Frozen = () => {
  const T = useT(), fr = pr(T, 150.0, 0.8);
  return <BG v="ink">{[0, 1, 2].map((i) => <Abs key={i} x={210 + i * 510} y={mix(1150, 270 + (i % 2) * 40, pr(T, 147.7 + i * 0.25, 0.6))} w={470} h={300} s={{background: `linear-gradient(135deg, ${['#8a1538', '#2b3448', '#6b5524'][i]}, #15101a)`, borderRadius: 26, padding: 34, color: '#fff', fontFamily: HEAD, boxShadow: '0 30px 60px #000', transform: `rotate(${(i - 1) * 3}deg)`}}>
    <div style={{fontSize: 40, fontWeight: 700, letterSpacing: 3}}>XORIJIY HISOB</div><div style={{width: 74, height: 54, background: C.gold, borderRadius: 9, marginTop: 22}} /><div style={{fontSize: 46, fontWeight: 700, marginTop: 34, letterSpacing: 5}}>•••• •••• ••••</div></Abs>)}
    <Svg>{Array.from({length: 46}, (_, i) => { const x = 190 + rnd(i) * 1540, y = 250 + rnd(i + 60) * 390, r = (40 + rnd(i + 9) * 85) * Math.max(0, Math.min(1, fr * 1.7 - rnd(i + 30) * 0.7)); return <g key={i} transform={`translate(${x},${y}) rotate(${rnd(i + 4) * 60})`} opacity={0.85}>{[0, 60, 120].map((a) => <path key={a} d={`M${-r},0H${r}M${-r * 0.6},0l${-r * 0.25},${-r * 0.22}M${-r * 0.6},0l${-r * 0.25},${r * 0.22}M${r * 0.6},0l${r * 0.25},${-r * 0.22}M${r * 0.6},0l${r * 0.25},${r * 0.22}`} stroke="#d8f3ff" strokeWidth={4} strokeLinecap="round" transform={`rotate(${a})`} />)}</g>; })}</Svg>
    <AbsoluteFill style={{background: 'rgba(120,205,245,.16)', opacity: fr}} />
    <H T={T} a={147.9} size={84} y={90} color={C.sand}>O‘G‘IL ADVOKATLAR YO‘LLADI</H><H T={T} a={150.05} size={150} y={730} color={C.gas}>MUZLATILDI</H></BG>;
};
export const Billions = () => {
  const T = useT(), n = pr(T, 151.8, 1.6, lin);
  return <BG v="maroon"><Svg>{Array.from({length: 60}, (_, i) => { const c = i % 12, r = Math.floor(i / 12), k = pop(T, 151.5 + i * 0.03, 0.35); return <g key={i} transform={`translate(${380 + c * 105},${800 - r * 46}) scale(${k})`}><rect x={-48} y={-19} width={96} height={38} rx={4} fill="#3f7f57" stroke="#1d4630" strokeWidth={3} /><circle r={11} fill="#cfe8d2" /></g>; })}</Svg><H T={T} a={151.7} size={210} y={130} color={C.gold}>${'0 000 000 000'.replace(/0/g, () => '0').slice(0, 1 + Math.floor(12 * n)).replace(/^0/, '?')}</H><H T={T} a={153.3} size={84} y={360}>DAVLAT PULI — SOBIQ AMIR QO‘LIDA?</H><Small T={T} a={154.8} y={470} size={34}>Yangi hukumat da’vosi</Small></BG>;
};
export const Counter96 = () => {
  const T = useT(), bl = pr(T, 161.9, 0.35), ac = pr(T, 164.0, 0.5);
  return <Map T={T} cam={[[157.45, 50.5, 25.6, 17], [161, 51, 25.3, 8], [162.8, 51, 25.3, 8], [164.2, 50.8, 26.2, 20]]} hi={{Qatar: [C.gold, 1], 'Saudi Arabia': [C.red, ac * 0.7], Bahrain: [C.red, ac], 'United Arab Emirates': [C.red, ac * 0.7]}} svg={<>{([[49.6, 24.3], [50.0, 25.0]] as [number, number][]).map((a, i) => <Arc key={i} a={a} b={[51.25, 25.2]} k={pr(T, 159.6 + i * 0.3, 1.6) * (bl > 0 ? 0.74 : 0.74)} c={bl > 0.3 ? '#8b8b8b' : C.red} w={9} bend={0.1} o={1 - ac} />)}<At at={[50.95, 25.12]}><circle r={150 * pop(T, 161.9)} fill="none" stroke={C.gold} strokeWidth={10} opacity={1 - ac} /></At></>}>
    <H T={T} a={157.9} size={170} x={90} y={70} align="left">1996</H><H T={T} a={159.0} size={76} x={98} y={235} align="left" color={C.sand}>FEVRAL</H>
    <H T={T} a={160.0} size={92} x={0} y={770} out={162.6}>{bl > 0 ? 'URINISH BARBOD QILINDI' : 'TAXTNI QAYTARISHGA URINISH'}</H><H T={T} a={163.9} size={92} y={770} color={C.gold}>QATAR QO‘SHNILARNI AYBLADI</H><Src>Yo‘nalishlar sxematik</Src></Map>;
};
export const Giants = () => {
  const T = useT(), g = G as any;
  return <Map T={T} cam={[[168.2, 51.3, 25.4, 5], [170.0, 50.5, 27.5, 38], [171.9, 50.5, 27.5, 41]]} hi={{Qatar: [C.gold, 1], 'Saudi Arabia': [C.maroon, pr(T, 169.2, 0.4)], Iran: ['#3f8f63', pr(T, 169.5, 0.4)], Iraq: [C.sand, 0.3 * pr(T, 169.8, 0.4)]}} svg={<Dot at={P.doha} T={T} a={168.3} />}><Tag at={[45, 23.6]} T={T} a={169.3} size={76}>SAUDIYA ARABISTONI</Tag><Tag at={[54, 32.6]} T={T} a={169.6} size={90}>ERON</Tag><Tag at={P.doha} T={T} a={168.4} size={46} dx={90} dy={-14} c={C.gold}>QATAR</Tag><H T={T} a={170.3} size={110} y={800}>QANDAY OMON QOLADI?</H></Map>;
};
export const Freeze160 = () => {
  const T = useT(), f = useCurrentFrame(), k = pr(T, 180.5, 1.9, ioE), t = Math.round(mix(25, -160, k)), h = mix(500, 40, k), liq = pr(T, 183.0, 0.8);
  return <BG v="ink"><AbsoluteFill style={{background: `radial-gradient(1200px 900px at 60% 60%, rgba(88,199,243,${0.35 * k}), transparent)`}} /><Svg>
    <rect x={330} y={190} width={90} height={590} rx={45} fill="#1c1520" stroke={C.sand} strokeWidth={6} /><rect x={352} y={230 + 500 - h} width={46} height={h + 20} rx={20} fill={k > 0.5 ? C.gas : C.red} /><circle cx={375} cy={800} r={74} fill={k > 0.5 ? C.gas : C.red} stroke={C.sand} strokeWidth={6} />
    <rect x={1010} y={250} width={620} height={560} rx={20} fill="none" stroke={C.sand} strokeWidth={6} />
    {liq > 0 ? <path d={`M1016,${806 - 120 * liq}q78,${-16 * Math.sin(f / 7)} 152,0t152,0t152,0t152,0V806H1016Z`} fill={C.gas} opacity={0.85} /> : null}
    {Array.from({length: 70}, (_, i) => { const sp = mix(1, 0.06, k), x = 1050 + ((rnd(i) * 540 + Math.sin(f * 0.13 * sp + i) * 40 * sp + 540) % 540), y0 = 290 + ((rnd(i + 99) * 480 + Math.cos(f * 0.11 * sp + i * 2) * 40 * sp + 480) % 480); return <circle key={i} cx={x} cy={mix(y0, 690 + rnd(i + 7) * 100, liq)} r={11} fill="#dff5ff" opacity={0.9 - liq * 0.3} />; })}</Svg>
    <H T={T} a={180.4} size={230} x={480} y={330} w={500} align="left" color={k > 0.5 ? C.gas : C.white}>{t}°</H><H T={T} a={179.1} size={92} x={480} y={80} w={900} align="left">BU QANDAY ISHLAYDI?</H><H T={T} a={183.2} size={86} x={480} y={600} w={520} align="left" color={C.gas}>SUYUQLIK</H></BG>;
};
const cube = (s: number) => [`M0,${-s * 0.5}L${s * 0.87},0L0,${s * 0.5}L${-s * 0.87},0Z`, `M${-s * 0.87},0L0,${s * 0.5}V${s * 1.5}L${-s * 0.87},${s}Z`, `M${s * 0.87},0L0,${s * 0.5}V${s * 1.5}L${s * 0.87},${s}Z`];
export const Cube600 = () => {
  const T = useT(), k = pr(T, 184.95, 0.9, ioE), s = mix(300, 300 / 8.43, k); const [a, b, c] = cube(s), g = cube(300);
  return <BG v="ink"><Svg><g transform="translate(700,330)">{g.map((d, i) => <path key={i} d={d} fill="none" stroke={C.gas} strokeWidth={3} strokeDasharray="14 12" opacity={0.5 * k} />)}<g transform={`translate(0,${mix(0, 390, k)})`}><path d={a} fill="#bfeaff" /><path d={b} fill="#4aa9d4" /><path d={c} fill="#2a7ba3" /></g></g></Svg><H T={T} a={184.9} size={330} x={1080} y={270} w={800} align="left" color={C.gas}>600×</H><H T={T} a={185.4} size={94} x={1090} y={600} w={800} align="left">KICHRAYADI</H></BG>;
};
export const Routes = () => {
  const T = useT(); const D = [P.tokyo, P.beijing, P.delhi, P.london, [-5, 36], [103.8, 1.3], [126.9, 36.5]] as [number, number][];
  return <Map T={T} night cam={[[188.35, 53, 26, 20], [189.4, 62, 28, 150], [190.1, 62, 28, 156]]} hi={{Qatar: [C.gold, 1]}} svg={<>{D.map((d, i) => <Arc key={i} a={P.doha} b={d} k={pr(T, 188.5 + i * 0.07, 1.1)} c={C.gas} w={4} />)}<Dot at={P.doha} T={T} a={188.4} /></>}><H T={T} a={188.6} size={100} y={790}>DUNYONING ISTALGAN NUQTASIGA</H></Map>;
};
export const Growth77 = () => {
  const T = useT(), k = pr(T, 194.2, 2.0, ioE), n = 77 * k;
  return <BG v="sea"><Svg>{Array.from({length: 11}, (_, i) => { const on = pr(T, 194.2 + i * 0.17, 0.4), h = 26 + Math.pow(i / 10, 1.6) * 420; return <rect key={i} x={210 + i * 138} y={800 - h * on} width={100} height={h * on} fill={i === 10 ? C.gold : C.gas} opacity={i === 10 ? 1 : 0.35 + i * 0.05} />; })}<path d="M170,803H1760" stroke="#fff" strokeWidth={4} /><Ship x={mix(120, 1560, k)} y={870} s={0.9} /></Svg>
    <H T={T} a={194.9} size={290} x={190} y={90} align="left" color={C.gold}>{Math.round(n)}</H><H T={T} a={195.7} size={86} x={480 + 60} y={180} align="left">MILLION TONNA</H><H T={T} a={196.4} size={60} x={545} y={275} align="left" weight={700} color={C.sand}>YILLIK QUVVAT, 2011</H><Src>Oraliq yillar sxematik; 77 mln t — 2010–2011-yildagi quvvat</Src></BG>;
};
export const Influence = () => {
  const T = useT();
  return <Map T={T} night cam={[[202.15, 35, 34, 70], [205.3, 24, 40, 58]]} hi={{Qatar: [C.gold, 1], 'United Kingdom': [C.gold, pr(T, 203.4, 0.5) * 0.7], France: [C.gold, pr(T, 203.9, 0.5) * 0.6]}} svg={<>{[P.london, P.paris].map((c, i) => <Arc key={i} a={P.doha} b={c} k={pr(T, 202.6 + i * 0.3, 1.1)} w={8} bend={0.3 - i * 0.1} />)}<Dot at={P.doha} T={T} a={202.2} /></>}><Tag at={P.london} T={T} a={203.5} size={56} dy={-60}>LONDON</Tag><Tag at={P.paris} T={T} a={203.9} size={56} dy={50}>PARIJ</Tag><H T={T} a={203.3} size={130} x={90} y={760} align="left" color={C.gold}>TA’SIR SOTIB OLISH</H></Map>;
};
export const CrownVs = () => {
  const T = useT(), a = pr(T, 219.6, 0.9), b = pr(T, 221.7, 0.9);
  return <Bleed src="img/london.jpg" from={1.05} to={1.25} dur={230} filter="brightness(.36) saturate(.5) contrast(1.1)"><Vig />
    <Svg><g transform="translate(610,800)"><rect x={-150} y={-440 * a} width={300} height={440 * a} fill={C.maroon} /><path d={serrPath(0, 0)} fill="none" />{Array.from({length: 6}, (_, i) => <rect key={i} x={-110} y={-400 + i * 64} width={220} height={26} fill={C.gold} opacity={a * 0.35} />)}</g><g transform="translate(1310,800)"><rect x={-150} y={-300 * b} width={300} height={300 * b} fill="#3c4a63" />{Array.from({length: 4}, (_, i) => <rect key={i} x={-110} y={-260 + i * 64} width={220} height={26} fill="#fff" opacity={b * 0.2} />)}<g transform={`translate(0,${-345 * b - 20}) scale(1.3)`} opacity={b}><path d="M-70,30L-80,-40L-36,0L0,-56L36,0L80,-40L70,30Z" fill="url(#gold)" /></g></g></Svg>
    <H T={T} a={218.3} size={150} x={90} y={70} align="left" color={C.gold}>2017</H><H T={T} a={219.7} size={76} x={360} y={810} w={500}>QATAR</H><H T={T} a={221.9} size={76} x={1010} y={810} w={600}>BRITANIYA TOJI</H><H T={T} a={223.4} size={330} x={760} y={380} w={400} color={C.gold}>&gt;</H><H T={T} a={223.5} size={84} x={420} y={90} w={1400} align="left">LONDONDAGI MULK NAZORATI</H><Src>Ustunlar nisbati sxematik · Sentinel-2 (ESA)</Src></Bleed>;
};
export const Fund580 = () => {
  const T = useT(), n = mix(0, 580, pr(T, 227.6, 1.3, ioE));
  return <Bleed src="img/iss073e0134569.jpg" from={1.05} to={1.2} dur={150} filter="brightness(.5) contrast(1.2)"><Vig k={0.85} /><H T={T} a={226.0} size={84} y={190} color={C.sand}>QATAR DAVLAT JAMG‘ARMASI</H><H T={T} a={227.5} size={360} y={300} color={C.gold}>${Math.round(n)}</H><H T={T} a={228.8} size={130} y={680}>MILLIARD</H><Src>Fon: NASA, Xalqaro kosmik stansiya</Src></Bleed>;
};
export const Divide = () => {
  const T = useT(), f = useCurrentFrame(), c = pop(T, 234.2, 0.6), sw = Math.sin(f / 13) * 6;
  return <BG v="sand"><H T={T} a={230.4} size={120} y={90} color={C.deep}>$580 000 000 000</H><H T={T} a={231.3} size={92} y={220} color={C.maroon}>÷ 300 000 FUQARO</H>
    <Svg>{T < 235.4 ? Array.from({length: 40}, (_, i) => { const t = ((T - 230.6) * 0.75 + rnd(i)) % 1; return <circle key={i} cx={960 + (rnd(i + 20) - 0.5) * 1500 * t} cy={330 + t * 560} r={17} fill="url(#gold)" stroke="#7a5310" strokeWidth={3} opacity={1 - t * 0.6} />; }) : null}
      <g transform={`translate(560,690) scale(${c}) rotate(${sw})`}><path d="M-190,-40H190L150,90H-150Z" fill={C.maroon} /><path d="M-190,-40Q-180,-190 -40,-190L-20,-40Z" fill="#a51c46" /><circle cx={60} cy={-62} r={44} fill="#e8b48f" /><path d="M20,-84Q60,-130 102,-84" fill="#efe2c4" /><path d="M46,-58q5,6 10,0M68,-58q5,6 10,0M54,-42q8,6 16,0" stroke="#5a2f1c" strokeWidth={3.5} fill="none" /><path d="M-150,-40H-10Q30,-60 20,-36H150V20H-150Z" fill="#fff" /><path d="M-190,120Q0,170 190,120" stroke="#3a0818" strokeWidth={16} fill="none" strokeLinecap="round" /><path d="M-120,90V136M120,90V136" stroke="#3a0818" strokeWidth={14} /></g></Svg>
    <H T={T} a={235.7} size={210} x={860} y={490} w={1000} align="left" color={C.maroon}>$1,5 MLN+</H><H T={T} a={236.8} size={66} x={868} y={720} w={1000} align="left" color={C.deep}>HAR BIR KISHIGA</H></BG>;
};
export const ShieldQ = () => {
  const T = useT(), cr = pr(T, 240.2, 0.5);
  return <BG v="ink"><Svg><g transform="translate(960,470) scale(1.35)"><path d="M0,-270C90,-220 170,-205 230,-205C230,40 160,190 0,280C-160,190 -230,40 -230,-205C-170,-205 -90,-220 0,-270Z" fill="#1c1218" stroke="url(#gold)" strokeWidth={16} />{Array.from({length: 24}, (_, i) => { const c = i % 4, r = Math.floor(i / 4); const x = -120 + c * 80, y = -150 + r * 62; return Math.abs(x) < 190 - r * 22 ? <g key={i} transform={`translate(${x},${y}) scale(${pop(T, 238.5 + i * 0.03)})`}><circle r={30} fill="url(#gold)" /><text y={14} textAnchor="middle" fontFamily={HEAD} fontWeight={800} fontSize={40} fill="#6b4710">$</text></g> : null; })}
    <path d="M20,-262L-30,-120L40,-40L-40,80L20,170L-10,268" fill="none" stroke={C.red} strokeWidth={13} strokeDasharray={640} strokeDashoffset={640 * (1 - cr)} /></g></Svg><H T={T} a={239.5} size={104} y={820}>PUL HIMOYA QILA OLADIMI?</H></BG>;
};
const HN: [string, number, number, number][] = [['AQSH', 480, 280, 244.6], ['ERON', 1440, 280, 244.9], ['TOLIBON', 380, 610, 245.2], ['HAMAS', 1540, 610, 245.5], ['AL JAZIRA', 960, 190, 245.8]];
export const Hub = () => {
  const T = useT(), f = useCurrentFrame();
  return <BG v="maroon"><Svg>{HN.map(([n, x, y, a], i) => { const k = pr(T, a, 0.5), t = ((f * 0.022 + i * 0.3) % 1); return <g key={n}><path d={`M960,500L${mix(960, x, k)},${mix(500, y, k)}`} stroke={C.gold} strokeWidth={6} />{k >= 0.98 ? <circle cx={mix(960, x, t)} cy={mix(500, y, t)} r={10} fill="#fff" /> : null}</g>; })}<circle cx={960} cy={500} r={150 + Math.sin(f / 6) * 5} fill={C.ink} stroke={C.gold} strokeWidth={9} /></Svg>
    <H T={T} a={243.95} size={104} x={760} y={440} w={400}>QATAR</H>{HN.map(([n, x, y, a]) => <Abs key={n} x={x - 200} y={y - 48} w={400} s={{textAlign: 'center', opacity: pr(T, a + 0.2, 0.3)}}><span style={{background: C.sand, color: C.deep, fontFamily: HEAD, fontWeight: 800, fontSize: 60, padding: '6px 28px 12px', display: 'inline-block', lineHeight: 1}}>{n}</span></Abs>)}<H T={T} a={246.8} size={140} y={740} color={C.gold}>HAMMAGA KERAKLI BO‘LISH</H></BG>;
};
export const TwoFaces = () => {
  const T = useT(), k = pr(T, 267.8, 0.7, ioE), z = 1 + (T - 266.3) * 0.012;
  const Face: React.FC<{c: string; s: number}> = ({c, s}) => <path transform={`scale(${s},1)`} d="M0,-250C90,-250 170,-190 170,-90C170,-60 178,-40 200,0C208,16 196,26 176,30C182,52 176,64 164,70C172,86 162,98 156,104C166,140 140,160 80,154C70,190 74,230 90,260H0Z" fill={c} />;
  return <BG v="ink"><Svg><g transform={`translate(960,440) scale(${1.25 * z})`}><g transform={`translate(${-60 * k},0)`}><Face c={C.sand} s={-1} /></g><g transform={`translate(${60 * k},0)`}><Face c={C.maroon} s={1} /></g></g></Svg><H T={T} a={267.8} size={130} y={800} color={C.gold} out={269.9}>«IKKIYUZLAMACHILIK»</H><H T={T} a={270.0} size={100} y={815}>RADIKAL GURUHLARNI QO‘LLASH AYBLOVI</H><H T={T} a={266.6} size={64} x={90} y={80} align="left" color={C.sand}>TANQIDCHILAR</H></BG>;
};
export const Blockade = () => {
  const T = useT(), r = (a: number) => pr(T, a, 0.35), cut = pr(T, 289.9, 0.3);
  const N: [string, [number, number], number, string][] = [['SAUDIYA ARABISTONI', [45.6, 24.4], 283.95, 'Saudi Arabia'], ['BAA', [54.6, 23.7], 285.65, 'United Arab Emirates'], ['BAHRAYN', [50.55, 26.05], 287.3, 'Bahrain'], ['MISR', [30, 27], 287.85, 'Egypt']];
  return <Map T={T} cam={[[281.95, 51.2, 25.4, 9], [283.6, 50, 25.5, 17], [286.8, 50, 25.4, 16], [288.2, 43, 26, 39], [290.8, 43, 26, 36]]} hi={{Qatar: [C.gold, 1], ...Object.fromEntries(N.map(([, , a, k]) => [k, [C.red, r(a)] as [string, number]]))}} svg={<>{N.map(([n, c, a]) => <Arc key={n} a={c} b={P.doha} k={pr(T, a - 0.4, 0.5)} c={cut > 0.5 ? '#77706c' : C.sand} w={5} bend={0.15} head={false} o={1 - cut * 0.6} dash={cut > 0.4} />)}{N.map(([n, c, a]) => <Dot key={n} at={c} T={T} a={a} c={C.red} />)}{cut > 0 ? <At at={P.doha}><circle r={mix(20, 130, cut)} fill="none" stroke={C.red} strokeWidth={12} /></At> : null}</>}>
    {N.map(([n, c, a]) => <Tag key={n} at={c} T={T} a={a} size={58} dy={n === 'BAHRAYN' ? -62 : -48}>{n}</Tag>)}<H T={T} a={282.1} size={92} x={90} y={70} align="left" color={C.gold} out={283.8}>NARXI MA’LUM BO‘LDI</H><H T={T} a={289.3} size={130} y={790}>ALOQALAR UZILDI</H></Map>;
};
export const Food40 = () => {
  const T = useT(), k = pr(T, 294.1, 0.9), L = 2 * Math.PI * 190;
  return <Bleed src="img/salwa.jpg" from={1.1} to={1.35} fx={0.25} fy={0.65} dur={130} filter="brightness(.55) saturate(.8)"><Vig k={0.8} /><Svg><g transform="translate(1390,430)"><circle r={190} fill="rgba(10,6,10,.72)" stroke="rgba(255,255,255,.18)" strokeWidth={54} /><circle r={190} fill="none" stroke={C.gold} strokeWidth={54} strokeDasharray={L} strokeDashoffset={L * (1 - 0.4 * k)} transform="rotate(-90)" /></g><g transform="translate(480,700)"><circle r={90 + Math.sin(T * 6) * 6} fill="none" stroke={C.red} strokeWidth={8} /><path d="M-60,-60L60,60M60,-60L-60,60" stroke={C.red} strokeWidth={14} opacity={pr(T, 295.6, 0.3)} /></g></Svg><H T={T} a={294.1} size={150} x={1190} y={350} w={400} color={C.gold}>~{Math.round(40 * k)}%</H><H T={T} a={293.3} size={86} x={1010} y={690} w={780}>OZIQ-OVQAT IMPORTI</H><H T={T} a={295.4} size={62} x={90} y={90} align="left">QATAR–SAUDIYA CHEGARASI</H><Src>Salva / Abu Samra: Sentinel-2 (ESA)</Src></Bleed>;
};
export const Demands13 = () => {
  const T = useT();
  return <BG v="maroon"><Abs x={330} y={mix(1100, 60, pr(T, 299.8, 0.5))} w={820} h={870} s={{background: '#f5ecd8', transform: 'rotate(-1.6deg)', boxShadow: '0 40px 90px rgba(0,0,0,.55)', padding: '34px 48px'}}>{Array.from({length: 13}, (_, i) => { const hi = i === 5, k = pr(T, 300.2 + i * 0.085, 0.25), q = hi ? pr(T, 302.7, 0.35) : 0; return <div key={i} style={{display: 'flex', alignItems: 'center', height: 61, opacity: k, background: q ? `rgba(255,61,61,${q})` : undefined, marginLeft: -14, paddingLeft: 14, fontFamily: HEAD, fontWeight: 800, fontSize: 44, color: q > 0.5 ? '#fff' : C.deep}}><span style={{width: 74}}>{i + 1}</span>{q > 0.3 ? 'AL JAZIRANI YOPISH' : <span style={{height: 15, width: 330 + rnd(i) * 290, background: '#5a3a2a', opacity: 0.35}} />}</div>; })}</Abs>
    <H T={T} a={300.4} size={420} x={1200} y={200} w={640} color={C.gold}>13</H><H T={T} a={301.1} size={130} x={1200} y={610} w={640}>TALAB</H></BG>;
};
/** Eslab qoling → qaytamiz: bir xil doska ikki marta */
export const Pinned: React.FC<{ret: number}> = ({ret}) => {
  const T = useT(), f = useCurrentFrame(), a = ret ? 369.4 : 309.8, k = ret ? pr(T, a + 0.9, 1.1, ioE) : 1 - pr(T, a, 0.6);
  return <AbsoluteFill style={{background: 'radial-gradient(1300px 900px at 50% 45%,#8a5a34,#4b2c17)'}}><Svg><path d="M960,250L300,900M960,250L1700,860M960,250L1650,120" stroke={C.red} strokeWidth={5} /></Svg>
    <Abs x={mix(480, -10, k)} y={mix(140, -20, k)} w={mix(960, 1940, k)} h={mix(620, 1120, k)} s={{background: '#fbf5e8', padding: mix(22, 0, k), paddingBottom: mix(82, 0, k), transform: `rotate(${mix(-3, 0, k)}deg)`, boxShadow: '0 40px 80px rgba(0,0,0,.55)'}}><div style={{width: '100%', height: '100%', overflow: 'hidden', background: `url(${staticFile('cut/pin.jpg')}) center/cover`}} /></Abs>
    <Svg><g transform={`translate(960,${150}) scale(${k > 0.7 ? 0 : 1})`}><circle r={34} fill={C.red} /><circle cx={-10} cy={-12} r={10} fill="#fff" opacity={0.7} /></g></Svg>
    {ret ? <H T={T} a={369.7} size={130} y={830} out={370.9}>TRAMPGA QAYTAMIZ</H> : <Abs x={1180} y={620} s={{background: '#f4d35e', color: C.deep, fontFamily: HEAD, fontWeight: 800, fontSize: 92, lineHeight: 1, padding: '26px 40px 36px', transform: `rotate(5deg) scale(${pop(T, 310.4)})`, boxShadow: '0 20px 40px rgba(0,0,0,.4)'}}>ESLAB QOLING!</Abs>}<Src>Kadr: AP Archive / YouTube, 2017-yil 9-iyun</Src></AbsoluteFill>;
};
const SPOTS = Array.from({length: 150}, (_, i) => { const x = (i % 25) * 58 + rnd(i) * 40, y = Math.floor(i / 25) * 105 + rnd(i + 40) * 70, r = 15 + rnd(i + 80) * 24; return `M${x - r},${y}C${x - r},${y - r * 1.2} ${x + r * 0.4},${y - r * 1.1} ${x + r},${y - r * 0.2}C${x + r * 1.3},${y + r * 0.7} ${x - r * 0.4},${y + r * 1.2} ${x - r},${y}Z`; }).join('');
export const CowPlane = () => {
  const T = useT(), f = useCurrentFrame(), k = pr(T, 314.6, 3, lin), sp = pr(T, 315.5, 0.7);
  const m = `url(${staticFile('cut/plane.png')}) 0 0/1400px auto no-repeat`;
  return <AbsoluteFill style={{background: 'linear-gradient(180deg,#5aa7cf,#bfe0ea 60%,#e9d3a4)', overflow: 'hidden'}}><Svg>{Array.from({length: 9}, (_, i) => <ellipse key={i} cx={((rnd(i) * 2300 - f * (9 + i * 2)) % 2300 + 2300) % 2300 - 200} cy={130 + rnd(i + 5) * 780} rx={170} ry={36} fill="#fff" opacity={0.6} />)}</Svg>
    <Abs x={mix(120, 330, k)} y={mix(230, 120, k) + Math.sin(f / 9) * 9} w={1400} h={800}><Pic src="cut/plane.png" s={{width: 1400, filter: 'brightness(1.25)'}} /><div style={{position: 'absolute', left: 0, top: 0, width: 1400, height: 800, WebkitMask: m, mask: m, opacity: sp}}><svg width={1400} height={800}><path d={SPOTS} fill="#17120f" opacity={0.88} /></svg></div></Abs>
    <H T={T} a={315.5} size={130} y={790} color={C.deep}>SIGIRLAR — SAMOLYOTDA</H><Src>Grafik kollaj</Src></AbsoluteFill>;
};
export const CowRoutes = () => {
  const T = useT(); const O: [string, [number, number], number][] = [['YEVROPA', [9, 50.5], 320.35], ['AMERIKA', [-85, 40], 321.1]];
  const Pl = () => { const xy = useXY(); return <>{O.flatMap(([n, c, a], j) => [0, 0.35, 0.7].map((o) => { const t = Math.min(1, Math.max(0, (T - a - o * 0.9) / 1.4)); if (t <= 0 || t >= 1) return null; const [x, y, r] = arcAt(xy, c, P.doha, t); return <g key={n + o} transform={`translate(${x},${y}) rotate(${r}) scale(1.5)`}><path d="M34,0L18,-6H4L-12,-32H-20L-10,-6H-24L-32,-16H-38L-32,0L-38,16H-32L-24,6H-10L-20,32H-12L4,6H18Z" fill="#fff" /><circle cx={2} cy={-1} r={4} fill="#17120f" /><circle cx={-14} cy={2} r={4} fill="#17120f" /></g>; }))}</>; };
  return <Map T={T} cam={[[319.1, 50, 26, 20], [320.4, -20, 34, 196], [322.2, -20, 34, 192]]} hi={{Qatar: [C.gold, 1]}} svg={<>{O.map(([n, c, a]) => <Arc key={n} a={c} b={P.doha} k={pr(T, a - 0.2, 1.2)} c={C.gold} w={5} />)}<Dot at={P.doha} T={T} a={319.2} /><Pl /></>}>{O.map(([n, c, a]) => <Tag key={n} at={c} T={T} a={a} size={60} dy={50}>{n}</Tag>)}<H T={T} a={319.3} size={76} x={90} y={70} align="left" color={C.sand}>CHO‘L O‘RTASIDAGI DAVLATGA</H></Map>;
};
export const Reserve38 = () => {
  const T = useT(), k = pr(T, 327.1, 1.5, ioE), f = useCurrentFrame();
  return <BG v="ink"><Svg><rect x={300} y={210} width={520} height={600} rx={24} fill="#1b1219" stroke={C.gold} strokeWidth={14} /><rect x={322} y={232 + 200 * k} width={476} height={556 - 200 * k} fill="url(#gold)" opacity={0.9} /><circle cx={560} cy={510} r={118} fill="#1b1219" stroke={C.sand} strokeWidth={12} />{[0, 60, 120].map((a) => <path key={a} d="M-104,0H104" stroke={C.sand} strokeWidth={12} transform={`translate(560,510) rotate(${a + f * 1.6 * (k < 1 && k > 0 ? 1 : 0.1)})`} />)}{k > 0 && k < 1 ? Array.from({length: 26}, (_, i) => { const t = (f * 0.03 + rnd(i)) % 1; return <circle key={i} cx={830 + t * 420} cy={700 + t * t * 260 + rnd(i + 3) * 40} r={13} fill="url(#gold)" />; }) : null}</Svg><H T={T} a={325.0} size={76} x={930} y={210} align="left" color={C.sand}>IQTISODIYOTNI USHLASH UCHUN</H><H T={T} a={327.1} size={270} x={920} y={330} align="left" color={C.gold}>−${(38.5 * k).toFixed(1).replace('.', ',')}</H><H T={T} a={328.2} size={120} x={930} y={610} align="left">MILLIARD</H></BG>;
};
export const Siege = () => {
  const T = useT(), k = pr(T, 330.1, 1.6, ioE); const Y = ['2017', '2018', '2019', '2020', '2021'];
  return <BG v="maroon"><Svg><path d="M250,560H1670" stroke="#fff" opacity={0.25} strokeWidth={16} strokeLinecap="round" /><path d={`M${250 + 148},560H${mix(398, 1670 - 6, k)}`} stroke={C.gold} strokeWidth={16} strokeLinecap="round" />{Y.map((y, i) => <g key={y} transform={`translate(${250 + i * 355},560)`}><circle r={15} fill={C.white} /><text y={76} textAnchor="middle" fontFamily={HEAD} fontWeight={700} fontSize={54} fill="#fff">{y}</text></g>)}<g transform={`translate(${mix(398, 1664, k)},560)`}><Lock x={0} y={-90} s={1.5} /></g></Svg><H T={T} a={330.0} size={230} y={170} color={C.gold}>3,5 YIL</H><H T={T} a={331.3} size={76} y={740}>QAMAL DAVOM ETDI</H></BG>;
};
