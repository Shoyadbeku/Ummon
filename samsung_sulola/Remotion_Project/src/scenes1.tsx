import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {BG, BODY, C, Cam, Chip, Coin, Crown, Face, Factory, Flame, Gov, H, HEAD, Lines, OldPhone, Paper, Person, Small, Src, Stamp, Star, Svg, Tower, Tx, Vig, fmt, geo, inE, ioE, lin, mix, pop, pr, rnd, starPath, useL, useT} from './kit';

/** Sarlavha: uch yulduz iplar bilan Koreyani ko'tarib turibdi */
export const Title = () => {
  const l = useL(), k = pr(l, 0, 0.9), sway = Math.sin(l * 2.2) * 1.6, lift = mix(150, 0, k);
  const st = [[1180, 190], [1400, 140], [1620, 190]], to = [[1275, 440], [1400, 350], [1490, 470]];
  return <BG><Cam to={1.06} d={3}>
    <Svg>
      <g transform={`translate(0,${lift}) rotate(${sway} 1400 120)`}>
        <g transform="translate(1180,290) scale(.76)"><path d={geo.kr} fill="url(#glass)" stroke="#7db0ff" strokeWidth={4} filter="url(#sh)" /></g>
        {to.map(([x, y], i) => <line key={i} x1={st[i][0]} y1={st[i][1] - lift} x2={x} y2={y} stroke="#a9c4ff" strokeWidth={4} opacity={0.85} />)}
        {to.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={9} fill="#fff" />)}
      </g>
      {st.map(([x, y], i) => <Star key={i} x={x} y={y} r={54 * pop(l, 0.05 + i * 0.12, 0.45)} rot={l * 9 * (i - 1)} />)}
    </Svg></Cam>
    <H T={l} a={0.1} size={230} x={90} y={290} align="left" ls={-2}>SAMSUNG</H>
    <H T={l} a={0.3} size={150} x={96} y={505} align="left" color={C.ember} ls={2}>SULOLASI</H>
    <H T={l} a={0.75} size={54} x={100} y={690} align="left" weight={500} color={C.sky} ls={2}>BIR OILA VA BUTUN DAVLAT</H>
  </BG>;
};

/** 150 000 telefon uyumi */
export const Phones: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(); const P: [number, number, number][] = []; let i = 0;
  for (let r = 0; r < 11; r++) for (let c = 0; c < 17 - r * 1.5; c++) { P.push([960 + (c - (17 - r * 1.5) / 2 + 0.5) * 98 + (rnd(i) - 0.5) * 30, 940 - r * 52, i]); i++; }
  const n = fmt(Math.round((150000 * pr(T, a - 0.1, b - a + 0.1, lin)) / 500) * 500);
  return <BG v="ember"><Cam from={1.12} to={1} d={3}><Svg>{P.map(([x, y, j]) => { const t0 = 0.0 + (j / P.length) * 1.7, k = pr(l, t0, 0.42, inE); return k > 0 ? <OldPhone key={j} x={x} y={mix(-200, y, k)} s={0.92} r={(rnd(j + 3) - 0.5) * 130 + (1 - k) * 200} on={0} c={['#39435a', '#2b3346', '#4b566f'][j % 3]} /> : null; })}</Svg></Cam>
    <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(9,5,7,.85) 0%,rgba(9,5,7,.2) 40%,rgba(9,5,7,0) 55%)'}} />
    {T < a ? <H T={l} a={0.1} size={120} y={90}>YANGI TELEFONLAR</H> : null}
    {T >= a - 0.05 ? <div style={{position: 'absolute', width: 1920, top: 50, textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 290, lineHeight: 1, color: C.white, fontVariantNumeric: 'tabular-nums', transform: `scale(${0.8 + 0.2 * pr(T, a, 0.3)})`}}>{n}</div> : null}
    <H T={T} a={b - 0.35} size={70} y={330} weight={700} color={C.ember} ls={4}>NUQSONLI MAHSULOT</H>
  </BG>;
};

/** Raqib emas: o'q ichkariga qaytadi */
export const NotRival: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), x = pr(l, 0.75, 0.25), q = pr(T, a - 0.1, 0.6);
  return <BG v="ember"><Svg>
    <g opacity={1 - 0.55 * x}>{[0, 1, 2].map((i) => <g key={i} transform={`translate(${mix(-200, 190, pr(l, i * 0.08, 0.5))},${270 + i * 220})`}><rect x={-120} y={-70} width={330} height={140} rx={12} fill="#1a2b57" stroke="#5c83e6" strokeWidth={3} /><Person x={-60} y={10} s={1.2} /><Tx x={-15} y={18} s={52} a="start">RAQIB {i + 1}</Tx><line x1={225} y1={0} x2={mix(225, 620 - i * 0, pr(l, 0.25 + i * 0.08, 0.4))} y2={(1 - i) * 90 * pr(l, 0.25, 0.4)} stroke="#7db0ff" strokeWidth={9} strokeDasharray="26 16" /></g>)}</g>
    <g stroke={C.red} strokeWidth={34} strokeLinecap="round"><line x1={130} y1={190} x2={mix(130, 720, x)} y2={mix(190, 800, x)} opacity={x} /><line x1={720} y1={190} x2={mix(720, 130, pr(l, 0.95, 0.25))} y2={mix(190, 800, pr(l, 0.95, 0.25))} opacity={pr(l, 0.95, 0.1)} /></g>
    <Tower x={1350} y={880} w={300} h={560} label="SAMSUNG" />
    <path d="M1420,250C1900,160 1910,760 1530,700" fill="none" stroke={C.ember} strokeWidth={26} strokeDasharray={1100} strokeDashoffset={1100 * (1 - q)} strokeLinecap="round" />
    {q > 0.9 ? <path d="M1500,690l90,-52l-4,104Z" fill={C.ember} /> : null}
    {[0, 1, 2, 3].map((i) => <Flame key={i} x={1235 + i * 76} y={885} s={1.1 * pr(T, a + 0.35 + i * 0.05, 0.4)} seed={i * 2} />)}
  </Svg></BG>;
};

/** Prezidentlar almashadi — minora joyida */
const PRES = [['Ro Te U', '1988–1993'], ['Kim Yong Sam', '1993–1998'], ['Kim De Chjun', '1998–2003'], ['No Mu Xyon', '2003–2008'], ['Li Myon Bak', '2008–2013'], ['Pak Kin Xe', '2013–2017'], ['Mun Je In', '2017–2022'], ['Yun Sok Yol', '2022–2025'], ['Li Je Myon', '2025–']];
export const Presidents: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), off = l * 760, z = pr(T, a, 0.5);
  return <BG><Svg>
    <line x1={0} x2={1920} y1={800} y2={800} stroke="#5c83e6" strokeWidth={3} opacity={0.5} />
    <g opacity={1 - 0.75 * z}>{PRES.map(([n, y], i) => { const x = 620 + i * 400 - off; return <g key={i} transform={`translate(${x},0)`}><rect x={-165} y={360} width={330} height={440} rx={10} fill="#13224a" stroke="#45619f" strokeWidth={3} /><Person x={0} y={545} s={2.7} c="#8ea3d1" /><Tx x={0} y={722} s={46} w={800}>{n}</Tx><Tx x={0} y={768} s={30} c={C.sky} f={BODY} w={600}>{y}</Tx></g>; })}</g>
    <g transform={`translate(960,0) scale(${1 + 0.1 * z}) translate(-960,${-z * 30})`}><Tower x={960} y={860} w={330} h={640} label="SAMSUNG" lit={0.55 + 0.35 * z} /></g>
  </Svg>
    <H T={l} a={0.15} size={84} x={80} y={90} align="left">PREZIDENTLAR</H><H T={l} a={0.45} size={60} x={80} y={185} align="left" weight={500} color={C.sky}>KELADI VA KETADI</H>
    <H T={T} a={a} size={130} x={1180} y={330} w={700} align="left" color={C.ember}>QOLADI</H><Small T={T} a={a + 0.3} x={1186} y={480} w={560} align="left">1988-yildan beri 9 prezident.<br />Kompaniya — o‘sha-o‘sha.</Small>
  </BG>;
};

/** Afv muhrlari */
export const Stamps: React.FC<{a: number; two?: number}> = ({a, two}) => {
  const T = useT(), l = useL(), D = [['1997', 'Li Gon Xi', 'prezident Kim Yong Sam'], ['2009', 'Li Gon Xi', 'prezident Li Myon Bak'], ['2022', 'Li Je Yon', 'prezident Yun Sok Yol']].slice(0, two ? 2 : 3), n = D.length;
  return <BG v="red"><Cam to={1.05} d={2.5}>{D.map(([y, w, p], i) => { const x = 960 + (i - (n - 1) / 2) * 560 - 235, k = pr(l, i * 0.08, 0.4); return <React.Fragment key={i}><Paper x={x} y={mix(1100, 170, k)} w={470} h={620} r={(i - 1) * 3}><div style={{position: 'absolute', top: 34, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 130, lineHeight: 1, color: C.dark}}>{y}</div><div style={{position: 'absolute', top: 180, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 56, color: C.dark}}>{w}</div><div style={{position: 'absolute', top: 252, width: '100%', textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 25, color: '#6b5a40'}}>{p}</div><Lines x={50} y={320} w={370} n={7} /></Paper><Stamp T={T} a={a + 0.35 + i * (two ? 0.5 : 0.28)} x={x + 235} y={620} size={120}>AFV</Stamp></React.Fragment>; })}</Cam></BG>;
};

/** Baliq mozaikasi chipga aylanadi (back=1: yillar bilan yakun) */
const FISH: [number, number][] = [], CHIP: [number, number][] = [];
for (let y = -7; y <= 7; y++) for (let x = -17; x <= 17; x++) { const body = (x + 4) ** 2 / 169 + (y * y) / 36 < 1, tail = x > 7 && Math.abs(y) < (x - 7) * 0.72 + 0.6; if ((body || tail) && !(x === -12 && y === -1)) FISH.push([x, y]); }
const NC = Math.ceil(Math.sqrt(FISH.length)), NR = Math.floor(FISH.length / NC);
for (let i = 0; i < FISH.length; i++) { const j = i % (NC * NR); CHIP.push([(j % NC) - (NC - 1) / 2, Math.floor(j / NC) - (NR - 1) / 2]); }
export const FishChip: React.FC<{a: number; back?: number}> = ({a, back}) => {
  const T = useT(), l = useL(), f = useCurrentFrame();
  const wob = Math.sin(f / 7) * 3;
  return <BG><Svg>
    <line x1={960} x2={960} y1={0} y2={back ? 270 : 290} stroke="#cbb68a" strokeWidth={5} opacity={1 - pr(T, a, 0.3)} />
    {Array.from({length: 14}, (_, i) => { const k = pr(T, a + 0.5 + i * 0.02, 0.5), h = i < 7; const q = (i % 7 - 3) * 76; return <rect key={i} x={h ? 960 + q - 9 : 960 - 290} y={h ? 480 - 290 : 480 + q - 9} width={h ? 18 : 580} height={h ? 580 : 18} fill="#c9a24e" opacity={k * 0.9} />; })}
    {FISH.map(([x, y], i) => { const k = pr(T, a + rnd(i) * 0.35, 0.7, ioE), c = CHIP[i], sx = 960 + x * 30, sy = 480 + y * 30 + wob * (x / 10) * (1 - k), ex = 960 + c[0] * 30, ey = 480 + c[1] * 30, arc = Math.sin(k * Math.PI) * (rnd(i + 5) - 0.5) * 420, sz = mix(27, 29, k); return <rect key={i} x={mix(sx, ex, k) - sz / 2 + arc} y={mix(sy, ey, k) - sz / 2 + arc * 0.5} width={sz} height={sz} rx={4} fill={k > 0.5 ? ['#2f6bff', '#2456d4', '#4f84ff'][i % 3] : ['#d9b77a', '#c49c5b', '#e8cf9a'][(x + y + 60) % 3]} />; })}
  </Svg>
    {back ? <><H T={l} a={0.1} size={150} x={80} y={700} w={600} align="left" color={C.gold}>1938</H><Small T={l} a={0.3} x={86} y={862} w={560} align="left" size={30} color={C.paper}>quritilgan baliq do‘koni</Small><H T={T} a={a + 0.5} size={150} x={1240} y={700} w={600} align="right" color={C.sky}>2026</H><Small T={T} a={a + 0.7} x={1240} y={862} w={596} align="right" size={30}>xotira chiplari imperiyasi</Small></>
      : <><H T={T} a={T - l + 0.3} size={96} y={800} out={a} color={C.gold}>QURITILGAN BALIQ DO‘KONI</H><H T={T} a={a + 0.5} size={96} y={800} color={C.sky}>DAVLAT BILAN TENG KUCH</H></>}
  </BG>;
};

/** Butun mamlakat bitta chip ustida */
export const MapOnChip: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), t = Math.sin(l * 2.6) * mix(1.2, 3.6, pr(T, a, 1));
  return <BG><Cam to={1.06} d={5}><Svg>
    <ellipse cx={960} cy={900} rx={420} ry={34} fill="#000" opacity={0.5} />
    <g transform={`rotate(${t} 960 870)`}>
      <g transform={`translate(700,${mix(-900, -12, pr(l, 0.1, 0.7))}) scale(.9)`}><path d={geo.kr} fill="url(#glass)" stroke="#7db0ff" strokeWidth={4} /></g>
      <g transform="translate(960,760) scale(1.9,.9)"><Chip x={0} y={0} s={1} glow={1} label=" " /></g>
      <Tx x={960} y={778} s={62} w={800} ls={3}>SAMSUNG</Tx>
    </g></Svg></Cam>
    <H T={l} a={0.3} size={100} x={80} y={200} align="left">51 MILLION</H><H T={l} a={0.55} size={62} x={84} y={305} align="left" weight={500} color={C.sky}>AHOLI</H>
    <H T={T} a={a} size={100} x={1040} w={800} y={200} align="right" color={C.ember}>BITTA</H><H T={T} a={a + 0.2} size={100} x={1040} w={800} y={300} align="right" color={C.ember}>KOMPANIYA</H>
  </BG>;
};

/** Sharqiy Osiyo: yapon hukmronligi, so'ng Tegu */
export const MapEA: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), r = pr(T, a, 1.2, ioE), z = pr(T, b - 0.9, 1.1, ioE), s = mix(1, 2.5, z), [tx, ty] = geo.pt.tegu, [jx, jy] = geo.pt.tokio;
  return <BG v="paper"><Svg><g transform={`translate(${mix(0, 960 - tx * 2.5, z)},${mix(0, 500 - ty * 2.5, z)}) scale(${s})`}>
    <clipPath id="sp"><circle cx={jx} cy={jy} r={mix(120, 760, r)} /></clipPath>
    {[geo.ea.cn, geo.ea.ru].map((d, i) => <path key={i} d={d} fill="#c9b78f" stroke="#8a744a" strokeWidth={1.5} />)}
    {[geo.ea.kp, geo.ea.kr, geo.ea.jp].map((d, i) => <path key={i} d={d} fill="#efe3c4" stroke="#6b5631" strokeWidth={2} />)}
    <g clipPath="url(#sp)">{[geo.ea.kp, geo.ea.kr, geo.ea.jp].map((d, i) => <path key={i} d={d} fill="#b3232a" opacity={0.82} stroke="#5d0f14" strokeWidth={2} />)}</g>
    <circle cx={jx} cy={jy} r={mix(120, 760, r)} fill="none" stroke="#b3232a" strokeWidth={5} opacity={0.6 * (1 - r)} />
    <Tx x={jx + 10} y={jy - 60} s={46} c={C.dark} w={800} o={1 - z}>YAPONIYA</Tx><Tx x={815} y={430} s={46} c="#fff" w={800} o={1 - z}>KOREYA</Tx>
    <g transform={`translate(${tx},${ty}) scale(${pop(T, b - 0.35, 0.5) / s})`}><circle r={54 + 20 * Math.sin(l * 6)} fill="#2f6bff" opacity={0.25} /><path d="M0,0C-46,-60 -46,-120 0,-124C46,-120 46,-60 0,0Z" fill="#2f6bff" stroke="#fff" strokeWidth={5} /><path transform="translate(0,-78)" d={starPath(24)} fill="#fff" /></g>
  </g></Svg><Vig k={0.45} />
    <H T={T} a={T - l + 0.15} size={92} x={80} y={80} align="left" color="#7d1016" out={b - 0.9}>YAPON HUKMRONLIGI</H><H T={T} a={T - l + 0.45} size={56} x={84} y={182} align="left" weight={700} color={C.dark} out={b - 0.9}>1910–1945</H>
    <H T={T} a={b - 0.1} size={150} x={1060} y={330} align="left" w={800} color={C.dark}>TEGU</H><Small T={T} a={b + 0.15} x={1068} y={490} w={640} align="left" color="#4a3a22" size={34}>Janubiy Koreya janubi-sharqi</Small>
    <Src light>Xarita: Natural Earth</Src>
  </BG>;
};

/** Do'kon tokchasidagi uch mahsulot */
export const Goods: React.FC<{a: number; b: number; c: number}> = ({a, b, c}) => {
  const T = useT(), f = useCurrentFrame(), sw = (i: number) => Math.sin(f / 9 + i) * 3;
  const fish = <g>{[-110, -36, 38, 112].map((x, i) => <g key={i} transform={`translate(${x},0) rotate(${sw(i)} 0 -200)`}><line y1={-210} y2={-130} stroke="#6b5631" strokeWidth={4} /><path d="M0,-130C34,-90 34,20 6,90L30,140H-30L-6,90C-34,20 -34,-90 0,-130Z" fill={i % 2 ? '#a97d3e' : '#c0935050'.slice(0, 7)} stroke="#5f4117" strokeWidth={4} /><circle cx={-8} cy={-92} r={5} fill="#2a1c08" />{[0, 1, 2, 3].map((j) => <path key={j} d={`M-16,${-50 + j * 30}l16,12l16,-12`} fill="none" stroke="#5f4117" strokeWidth={3} />)}</g>)}</g>;
  const fruit = <g>{Array.from({length: 9}, (_, i) => { const r = i < 4 ? 0 : i < 7 ? 1 : 2, n = [4, 3, 2][r], j = i - [0, 4, 7][r]; return <g key={i} transform={`translate(${(j - (n - 1) / 2) * 92},${100 - r * 76})`}><circle r={48} fill={i % 3 ? '#c93b2e' : '#e0a23a'} stroke="#5c1610" strokeWidth={3} /><path d="M0,-44q6,-22 22,-26" stroke="#4a2f10" strokeWidth={6} fill="none" /><ellipse cx={-16} cy={-16} rx={12} ry={8} fill="#fff" opacity={0.35} /></g>; })}<path d="M-210,140H210L180,190H-180Z" fill="#8a6330" /></g>;
  const nood = <g>{Array.from({length: 11}, (_, i) => <path key={i} d={`M${-100 + i * 20},-150C${-130 + i * 24 + sw(i) * 3},-60 ${-60 + i * 14},0 ${-90 + i * 18},70`} fill="none" stroke="#f0d28c" strokeWidth={9} />)}<path d="M-170,50H170C160,160 80,190 0,190C-80,190 -160,160 -170,50Z" fill="#2c4f8f" stroke="#14284f" strokeWidth={5} /><path d="M-120,90l30,24l30,-24l30,24l30,-24l30,24l30,-24" fill="none" stroke="#dfe9ff" strokeWidth={6} /></g>;
  return <BG v="paper"><Svg>{([[a, 380, fish, 'BALIQ'], [b, 960, fruit, 'MEVA'], [c, 1540, nood, 'LAG‘MON']] as [number, number, React.ReactNode, string][]).map(([t, x, g, n], i) => <g key={i} transform={`translate(${x},${mix(-700, 430, pop(T, t - 0.05, 0.5))})`}><g transform="scale(1.35)">{g}</g><Tx x={0} y={400} s={110} w={800} c={C.dark}>{n}</Tx></g>)}<rect x={100} y={716} width={1720} height={22} fill="#6b4a1f" /></Svg><Vig k={0.4} /></BG>;
};

/** 三星 */
export const ThreeStars: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), m = pr(T, b - 0.3, 0.6, ioE);
  return <BG><Cam to={1.07} d={4.5}>
    {['三', '星'].map((g, i) => <div key={g} style={{position: 'absolute', left: 550 + i * 420, width: 400, textAlign: 'center', top: mix(210, 330, m), fontFamily: 'HJ', fontSize: mix(380, 200, m), lineHeight: 1, color: C.white, opacity: pr(l, 0.05 + i * 0.25, 0.35), transform: `scale(${1.25 - 0.25 * pr(l, 0.05 + i * 0.25, 0.35)})`, fontWeight: 700}}>{g}</div>)}
    {[['SAM', 'uch'], ['SUNG', 'yulduz']].map(([p, q], i) => <React.Fragment key={p}><H T={T} a={a - 0.1 + i * 0.25} size={110} x={550 + i * 420} w={400} y={mix(600, 545, m)} color={C.sky}>{p}</H><H T={T} a={b - 0.2 + i * 0.2} size={70} x={550 + i * 420} w={400} y={665} weight={500}>{q}</H></React.Fragment>)}
    <Svg>{[-1, 0, 1].map((v, i) => <Star key={i} x={960 + v * 330} y={190 + (v ? 40 : 0)} r={84 * pop(T, b - 0.2 + i * 0.14, 0.5)} rot={v * l * 8} />)}</Svg>
  </Cam></BG>;
};

/** Davlat krediti -> oila -> zavod */
export const Deal: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL();
  return <BG v="money"><Cam to={1.04} d={4}><Svg>
    <line x1={420} x2={1500} y1={600} y2={600} stroke="#5f8f9a" strokeWidth={6} strokeDasharray="4 18" strokeLinecap="round" />
    <Gov x={340} y={520} s={1.5 * pop(l, 0.05, 0.4)} /><Tx x={340} y={720} s={70} w={800}>DAVLAT</Tx>
    {Array.from({length: 7}, (_, i) => { const k = ((l * 0.8 + i / 7) % 1), on = pr(T, a - 0.5, 0.3); return <Coin key={i} x={mix(540, 800, k)} y={520 - Math.sin(k * Math.PI) * 130} r={34} o={on * (k < 0.9 ? 1 : (1 - k) * 10)} />; })}
    <g transform={`translate(960,520) scale(${pop(l, 0.35, 0.4)})`}><path d="M-150,0L0,-130L150,0V110H-150Z" fill="#e7c98a" /><Person x={-60} y={40} s={1.35} c="#3a2a12" /><Person x={0} y={28} s={1.6} c="#3a2a12" /><Person x={60} y={40} s={1.35} c="#3a2a12" /></g><Tx x={960} y={720} s={70} w={800} o={pr(l, 0.45, 0.3)}>TANLANGAN OILA</Tx>
    {[0, 1, 2].map((i) => <Factory key={i} x={1380 + i * 185} y={565 - (i % 2) * 20} s={0.95 * pop(T, b + i * 0.13, 0.4)} c={['#8fa6d6', '#6f8ac4', '#a5b9e2'][i]} />)}<Tx x={1565} y={720} s={70} w={800} o={pr(T, b + 0.15, 0.3)}>ZAVOD</Tx>
    <Tx x={670} y={350} s={58} c={C.gold} w={800} o={pr(T, a - 0.3, 0.3)}>ARZON KREDIT</Tx>
  </Svg></Cam></BG>;
};

/** 재벌 */
export const Chaebol: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), B = ['ELEKTRONIKA', 'SUG‘URTA', 'QURILISH', 'KEMASOZLIK', 'SAVDO', 'MEHMONXONA'];
  return <BG>
    <Svg><g opacity={pr(l, 0.2, 0.4)}><Person x={960} y={180} s={2} c={C.gold} />{B.map((n, i) => { const x = 210 + i * 300, k = pr(l, 0.35 + i * 0.1, 0.45); return <g key={n}><path d={`M960,256V290H${x}V${290 + 50 * k}`} fill="none" stroke="#7db0ff" strokeWidth={4} opacity={k} /><g transform={`translate(${x},${400}) scale(${k})`}><rect x={-132} y={-56} width={264} height={112} rx={8} fill="url(#blueG)" /><Tx x={0} y={15} s={42} w={800}>{n}</Tx></g></g>; })}</g></Svg>
    <H T={T} a={a - 0.1} size={210} y={510} x={120} w={620} color={C.gold}>CHEBOL</H>
    {[['재', 'boylik'], ['벌', 'oila, klan']].map(([g, n], i) => <div key={g} style={{position: 'absolute', left: 850 + i * 440, top: 500, width: 400, textAlign: 'center', opacity: pr(T, a + 0.1 + i * 0.25, 0.3)}}><div style={{fontFamily: 'KR', fontWeight: 700, fontSize: 210, lineHeight: 1.1, color: C.white}}>{g}</div><div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 58, color: C.sky}}>{n}</div></div>)}
  </BG>;
};

/** Saxarin kontrabandasi: rentgen nuri qoplarni ochadi */
export const Saccharin: React.FC<{a: number; b: number; d: number}> = ({a, b, d}) => {
  const T = useT(), l = useL(), sx = mix(300, 1700, pr(T, a - 0.2, b - a + 0.5, ioE));
  return <BG v="paper"><Cam to={1.05} d={6.5}><Svg>
    <clipPath id="xr"><rect x={0} y={0} width={sx} height={1080} /></clipPath>
    <path d="M150,700H1770L1660,850H270Z" fill="#3b4a63" /><rect x={1500} y={500} width={150} height={200} fill="#56688a" /><rect x={1540} y={420} width={50} height={80} fill="#8c2a2a" />
    {[0, 1].map((m) => <g key={m} clipPath={m ? 'url(#xr)' : undefined}>{Array.from({length: 24}, (_, i) => { const r = Math.floor(i / 9), n = i % 9, x = 330 + n * 124 + r * 50 + (r === 2 ? 60 : 0), y = 650 - r * 104, k = pr(l, i * 0.025, 0.4); return r === 2 && n > 5 ? null : <g key={i} transform={`translate(${x},${mix(-200, y, k)})`}><path d="M-54,-38C-60,-56 -40,-52 -30,-50H34C50,-54 60,-50 54,-34C62,0 60,30 54,48H-54C-62,30 -60,0 -54,-38Z" fill={m ? '#16305e' : '#b89a63'} stroke={m ? '#7db0ff' : '#6b5228'} strokeWidth={4} />{m ? Array.from({length: 9}, (_, j) => <rect key={j} x={-36 + (j % 3) * 28} y={-28 + Math.floor(j / 3) * 22} width={13} height={13} fill="#fff" transform={`rotate(45 ${-30 + (j % 3) * 28} ${-22 + Math.floor(j / 3) * 22})`} />) : <Tx x={0} y={12} s={28} c="#4a3613" w={700}>QURILISH</Tx>}</g>; })}</g>)}
    <rect x={sx - 6} y={180} width={12} height={640} fill="#7db0ff" opacity={T > a - 0.2 && T < b + 0.5 ? 1 : 0} /><path d="M0,850q60,-22 120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0t120,0V1080H0Z" fill="#274a6e" />
  </Svg></Cam><Vig k={0.45} />
    <H T={T} a={T - l + 0.3} size={72} x={80} y={60} align="left" color={C.dark} out={a}>PORTDAGI QOPLAR</H>
    <H T={T} a={a} size={120} x={80} y={50} align="left" color="#7d1016">{dec55(T, a, b)} TONNA SAXARIN</H><Small T={T} a={a + 0.4} x={86} y={185} w={900} align="left" color="#4a3a22" size={32}>Hujjatda — qurilish materiali. Ichida — shirinlik kukuni.</Small>
    <Stamp T={T} a={d} x={1380} y={350} size={130} c="#b3161e">KONTRABANDA</Stamp><Src light>Koreya matbuoti: ~55 t, 1966-yil</Src>
  </BG>;
};
const dec55 = (T: number, a: number, b: number) => Math.round(55 * pr(T, a, b - a, lin));

/** Oila daraxti: toj qo'ldan qo'lga o'tadi */
export const FamilyTree: React.FC<{a: number; b: number; c: number; d: number; f: number; h: number; j: number; k: number}> = ({a, b, c, d, f, h, j, k}) => {
  const T = useT(), X = [430, 960, 1490], Y = 640;
  // toj yo'li: ota -> to'ng'ich -> ota -> uchinchi
  const seg: [number, number, number][] = [[a - 1, 960, 128], [c, X[0], Y - 215], [h, 960, 128], [k, X[2], Y - 215]];
  let cx = 960, cy = 128, up = 0; seg.forEach(([t, x, y], i) => { if (i && T >= t) { const q = pr(T, t, 0.75, ioE), p0 = seg[i - 1]; cx = mix(p0[1], x, q); cy = mix(p0[2], y, q) - Math.sin(q * Math.PI) * 90; up = Math.sin(q * Math.PI); } });
  const cams: [number, number, number, number][] = [[a - 2, 1, 960, 470], [b - 0.2, 1.13, 880, 480], [c - 0.1, 1.15, 740, 480], [d, 1, 960, 470], [f - 0.1, 1.15, 720, 480], [h, 1.04, 900, 470], [j, 1.12, 860, 470], [k - 0.1, 1.12, 980, 480]];
  let z = 1, px = 960, py = 470; cams.forEach(([t, s, x, y], i) => { if (i && T >= t) { const q = pr(T, t, 0.9, ioE), p = cams[i - 1]; z = mix(p[1], s, q); px = mix(p[2], x, q); py = mix(p[3], y, q); } });
  const jail = pr(T, b + 0.15, 0.4), rej = pr(T, h, 0.5), third = pr(T, k, 0.5), line = (i: number) => pr(T, a + 0.1 + i * 0.1, 0.5);
  return <BG><AbsoluteFill style={{transform: `translate(${960 - px * z}px,${470 - py * z}px) scale(${z})`}}>
    <Svg>{X.map((x, i) => <path key={i} d={`M960,394V440H${x}V${440 + 50 * line(i)}`} fill="none" stroke={i === 2 && third > 0.5 ? C.gold : '#7db0ff'} strokeWidth={i === 2 ? 5 + 4 * third : 5} opacity={line(i)} />)}</Svg>
    <Face src="p_lbc" x={960} y={285} w={200} h={210} glow={T < c || (T >= h && T < k) ? 0.5 : 0} gray={T >= c && T < h ? 0.7 : 0} />
    <Face x={X[0]} y={Y - 10} w={210} h={240} name="LI MEN XI" sub="to‘ng‘ich o‘g‘il" gray={0} glow={T >= c + 0.5 && T < h ? 0.6 : 0} o={1 - 0.6 * rej} />
    <Face x={X[1]} y={Y - 10} w={210} h={240} name="LI CHANG XI" sub="ikkinchi o‘g‘il" o={T > d ? 0.6 : 1} />
    <Face src={T >= k - 0.05 ? 'p_lkh87' : undefined} x={X[2]} y={Y - 10} w={210} h={240} name={T >= k - 0.05 ? 'LI GON XI' : '?'} sub="uchinchi o‘g‘il" glow={third} />
    <Svg>
      <Tx x={1085} y={275} s={44} w={800} a="start">LI BYONG CHXOL</Tx><Tx x={1085} y={315} s={24} c={C.sky} a="start" f={BODY} w={600}>asoschi</Tx>
      <g opacity={jail}>{[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={X[1] - 105 + i * 40} y={Y - 130 - (1 - jail) * 260} width={11} height={240} fill="#0a0f1c" stroke="#6c7da3" strokeWidth={2} />)}</g>
      <g opacity={pr(T, h + 0.5, 0.3)} stroke={C.red} strokeWidth={14} strokeLinecap="round"><line x1={X[0] - 80} y1={Y - 105} x2={X[0] + 80} y2={Y + 85} /><line x1={X[0] + 80} y1={Y - 105} x2={X[0] - 80} y2={Y + 85} /></g>
      <Crown x={cx} y={cy} s={0.95 + up * 0.35} r={Math.sin(T * 3) * 3} />
    </Svg>
  </AbsoluteFill>
    <AbsoluteFill style={{background: 'linear-gradient(180deg,rgba(4,7,15,0) 82%,rgba(4,7,15,.85) 96%)'}} />
    <H T={T} a={a + 0.2} size={60} x={60} y={50} align="left" out={b - 0.2}>1966: ASOSCHI KETADI</H>
    <H T={T} a={b} size={60} x={60} y={50} align="left" color={C.red} out={c - 0.1}>IKKINCHI O‘G‘IL QAMALDI</H>
    <H T={T} a={c} size={60} x={60} y={50} align="left" color={C.gold} out={d - 0.05}>TAXT TO‘NG‘ICH O‘G‘ILDA</H>
    <H T={T} a={d + 0.15} size={60} x={60} y={50} align="left" out={f - 0.1}>KOREYS AN’ANASI</H>
    <H T={T} a={f} size={60} x={60} y={50} align="left" color={C.gold} out={h - 0.05}>TAXT — TO‘NG‘ICHNIKI</H>
    <H T={T} a={h + 0.2} size={60} x={60} y={50} align="left" color={C.red} out={j - 0.1}>OTA TOJNI QAYTARIB OLDI</H>
    <H T={T} a={j} size={60} x={60} y={50} align="left" out={k - 0.05}>HECH KIM KUTMAGAN QAROR</H>
    <H T={T} a={k + 0.1} size={60} x={60} y={50} align="left" color={C.gold}>VORIS — UCHINCHI O‘G‘IL</H>
  </BG>;
};

/** 30 daqiqa o'tmay yangi rahbar */
export const Clock: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), m = pr(T, a - 0.2, b - a + 0.5, ioE) * 165, rad = ((m - 90) * Math.PI) / 180, big = m > 180 ? 1 : 0;
  return <BG><Cam to={1.06} d={4}><Svg>
    <g transform="translate(560,470)"><circle r={330} fill="#0a1430" stroke="#9fb4e0" strokeWidth={14} /><path d={`M0,0L0,-300A300,300 0 ${big} 1 ${Math.cos(rad) * 300},${Math.sin(rad) * 300}Z`} fill={C.blue} opacity={0.55} />{Array.from({length: 60}, (_, i) => <line key={i} y1={-316} y2={i % 5 ? -300 : -280} stroke="#dfe9ff" strokeWidth={i % 5 ? 3 : 9} transform={`rotate(${i * 6})`} />)}<line y2={-190} stroke="#fff" strokeWidth={18} strokeLinecap="round" transform={`rotate(${120 + m / 12})`} /><line y2={-280} stroke={C.ember} strokeWidth={11} strokeLinecap="round" transform={`rotate(${m})`} /><circle r={18} fill="#fff" /></g>
  </Svg>
    <H T={l} a={0.2} size={170} x={990} y={130} align="left" w={900}>{'< 30'}</H><H T={l} a={0.4} size={84} x={996} y={305} align="left" w={900} color={C.sky}>DAQIQA</H>
    <Face src="p_lbc" x={1130} y={600} w={230} h={270} gray={pr(T, a, 0.6)} o={1 - 0.35 * pr(T, b, 0.4)} /><Face src="p_lkh87" x={1590} y={600} w={mix(200, 270, pr(T, b, 0.5))} h={mix(235, 310, pr(T, b, 0.5))} gray={1 - pr(T, b, 0.4)} glow={pr(T, b, 0.5) * 0.8} /><Svg><path d="M1275,600H1420" stroke="#7db0ff" strokeWidth={10} strokeDasharray={150} strokeDashoffset={150 * (1 - pr(T, a + 0.3, 0.8))} /><path d="M1410,570l44,30l-44,30Z" fill="#7db0ff" opacity={pr(T, b - 0.2, 0.2)} /></Svg>
  </Cam></BG>;
};

/** Kino g'altagi va bo'laklarga ajratilgan televizor */
export const Explode: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), f = useCurrentFrame(), e = pr(T, b - 0.1, 0.9);
  const part = (dx: number, dy: number, r: number, n: React.ReactNode) => <g transform={`translate(${1370 + dx * e},${470 + dy * e}) rotate(${r * e})`}>{n}</g>;
  return <BG><Svg>
    <g opacity={pr(l, 0.05, 0.3)}><path d="M420,420L1020,180V820L420,560Z" fill="#ffe2a0" opacity={0.1 + 0.05 * Math.sin(f / 2)} /><g transform={`translate(420,490) rotate(${f * 3})`}><circle r={170} fill="#25345a" stroke="#9fb4e0" strokeWidth={8} />{[0, 1, 2, 3, 4].map((i) => <circle key={i} cx={Math.cos(i * 1.257) * 98} cy={Math.sin(i * 1.257) * 98} r={42} fill="#070b16" />)}<circle r={18} fill="#070b16" /></g>{Array.from({length: 9}, (_, i) => <g key={i} transform={`translate(${-60 + ((i * 130 + f * 5) % 1170)},735)`}><rect width={120} height={86} fill="#0a0f1c" stroke="#9fb4e0" strokeWidth={3} /><rect x={14} y={17} width={92} height={52} fill="#31508f" /></g>)}</g>
    <g opacity={pr(T, a - 0.1, 0.3)}>
      {part(-250, -240, -18, <rect x={-170} y={-130} width={340} height={260} rx={20} fill="#3a4767" stroke="#9fb4e0" strokeWidth={5} />)}
      {part(170, -260, 22, <g><path d="M-90,-70H90L50,70H-50Z" fill="#8e9cbd" /><rect x={-24} y={70} width={48} height={60} fill="#c9a24e" /></g>)}
      {part(290, 30, 12, <g><rect x={-110} y={-80} width={220} height={160} fill="#1d5c3c" stroke="#35c48d" strokeWidth={4} />{[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={-90 + (i % 3) * 64} y={-56 + Math.floor(i / 3) * 66} width={42} height={36} fill="#0b1a12" />)}</g>)}
      {part(160, 270, -24, <g><circle r={64} fill="#232d45" stroke="#9fb4e0" strokeWidth={5} /><circle r={26} fill="#0a0f1c" /></g>)}
      {part(-200, 230, 30, <g>{[0, 1, 2].map((i) => <circle key={i} cx={-70 + i * 70} r={26} fill="url(#gold)" />)}</g>)}
      {part(0, 0, 0, <g><rect x={-135} y={-100} width={270} height={200} rx={26} fill={`hsl(${210 + 20 * Math.sin(f / 5)} 80% ${52 + 10 * Math.sin(f / 3)}%)`} stroke="#dfe9ff" strokeWidth={6} /><rect x={-110} y={-80} width={70} height={60} rx={14} fill="#fff" opacity={0.25} /></g>)}
    </g></Svg>
    <H T={l} a={0.15} size={84} x={120} y={150} align="left" w={800}>KINO</H><H T={T} a={a} size={84} x={1020} y={60} align="left" w={800} color={C.ember} out={b}>TEXNIKA</H><H T={T} a={b} size={72} x={840} w={1060} y={830} color={C.ember}>BO‘LAKLARGA AJRATARDI</H>
  </BG>;
};
