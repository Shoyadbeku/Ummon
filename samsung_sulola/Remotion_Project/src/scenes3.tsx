import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import data from './shots.json';
import {BG, BODY, C, Cam, Chip, Coin, Face, H, HEAD, OldPhone, Person, Small, Src, Stamp, Star, Svg, Tower, Tx, Vig, dec, fmt, geo, inE, ioE, lin, mix, pop, pr, rnd, starPath, useL, useT} from './kit';

/** 12 000 000 000 000 von */
export const Bill: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), G = ['12', '000', '000', '000', '000'], h = mix(120, 760, pr(l, 0.1, 1.6, ioE)), q = pr(T, b, 0.6);
  return <BG v="money"><Cam to={1.06} d={9}>
    <div style={{position: 'absolute', left: 240, top: 60, width: 1440, height: h, background: 'linear-gradient(180deg,#fbf6e9,#e9dfc8)', overflow: 'hidden', boxShadow: '0 30px 80px rgba(0,0,0,.55)', clipPath: `polygon(${['0 0', '100% 0', ...Array.from({length: 37}, (_, i) => `${100 - (i * 100) / 36}% ${i % 2 ? '97.5%' : '100%'}`)].join(',')})`}}>
      <div style={{position: 'absolute', top: 30, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 76, color: C.dark, letterSpacing: 6}}>MEROS SOLIG‘I</div><div style={{position: 'absolute', top: 126, width: '100%', textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 30, color: '#6b5a40'}}>Li Gon Xi merosi · hisob-varaq</div><div style={{position: 'absolute', top: 190, left: 60, right: 60, borderTop: '5px dashed #8a744a'}} />
      <div style={{position: 'absolute', top: 226, width: '100%', display: 'flex', justifyContent: 'center', gap: 30}}>{G.map((g, i) => <span key={i} style={{fontFamily: HEAD, fontWeight: 800, fontSize: 190, lineHeight: 1, color: '#9b1118', opacity: T > a - 1.3 + i * 0.3 ? 1 : 0.08, transform: `scale(${T > a - 1.3 + i * 0.3 ? 1 + 0.35 * (1 - pr(T, a - 1.3 + i * 0.3, 0.3)) : 1})`}}>{g}</span>)}</div>
      <div style={{position: 'absolute', top: 440, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 84, color: C.dark, opacity: pr(T, a, 0.4)}}>12 TRILLION VON</div>
    </div>
    <div style={{position: 'absolute', left: 440, top: 640, width: 1040, height: 180, background: C.gold, transform: `scale(${mix(1.6, 1, q)}) rotate(-2deg)`, opacity: q, textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 140, lineHeight: '172px', color: C.dark}}>≈ 8 MLRD DOLLAR</div>
  </Cam></BG>;
};

/** Taqqoslash va ekrandagi aniqlik */
export const TaxCompare: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), k1 = pr(l, 0.1, 0.8), k2 = pr(T, a - 0.2, 0.8);
  return <BG v="money"><Svg>{[[520, 12, k1, C.ember, 'SAMSUNG OILASI', '12 trln von'], [1030, 8.2, k2, '#5f92ff', 'BUTUN MAMLAKAT, 2024', '≈8,2 trln von']].map(([x, v, k, c, n, s]) => { const h = (v as number) * 40 * (k as number); return <g key={n as string} opacity={Math.min(1, (k as number) * 4)}><rect x={(x as number) - 160} y={760 - h} width={320} height={h} rx={6} fill={c as string} /><Tx x={x as number} y={740 - h} s={68} w={800}>{s}</Tx><Tx x={x as number} y={815} s={44} c="#dfe9ff">{n}</Tx></g>; })}<line x1={300} x2={1260} y1={760} y2={760} stroke="#dfe9ff" strokeWidth={4} /></Svg>
    <H T={l} a={0.1} size={66} x={80} y={50} align="left">MEROS SOLIG‘I: BIR OILA VA MAMLAKAT</H>
    <div style={{position: 'absolute', left: 1310, top: 250, width: 540, background: 'rgba(7,11,22,.85)', borderLeft: `10px solid ${C.gold}`, padding: '24px 28px 28px', opacity: pr(T, b - 0.6, 0.4), transform: `translateX(${(1 - pr(T, b - 0.6, 0.5)) * 80}px)`}}><div style={{fontFamily: HEAD, fontWeight: 800, fontSize: 62, color: C.gold, lineHeight: 1}}>ANIQLIK</div><div style={{fontFamily: BODY, fontWeight: 600, fontSize: 31, lineHeight: 1.4, color: C.white, marginTop: 14}}>Rasmiy statistikaga ko‘ra bu yarmi emas: 2024-yilgi yig‘im ≈8,2 trln von. Oila solig‘i undan qariyb 1,5 barobar ko‘p.</div></div>
  </BG>;
};

/** Olti to'lov */
export const SixPay: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL();
  return <BG v="money"><Svg><line x1={190} x2={1730} y1={600} y2={600} stroke="#5f8f9a" strokeWidth={8} /><line x1={190} x2={mix(190, 1730, pr(T, a - 0.6, 2, lin))} y1={600} y2={600} stroke={C.gold} strokeWidth={10} />{Array.from({length: 6}, (_, i) => { const x = 190 + i * 308, k = pop(T, a - 0.6 + i * 0.26, 0.4); return <g key={i}>{[0, 1, 2].map((j) => <g key={j} transform={`translate(${x},${540 - j * 44 - (1 - k) * 400}) scale(1,.42)`} opacity={k > 0 ? 1 : 0}><circle r={92} fill="url(#gold)" stroke="#6b430b" strokeWidth={6} /></g>)}<circle cx={x} cy={600} r={20} fill={k > 0.5 ? C.gold : '#5f8f9a'} /><Tx x={x} y={690} s={64} w={800} o={0.35 + 0.65 * Math.min(1, k)}>{2021 + i}</Tx><Tx x={x} y={380} s={54} w={800} c={C.gold} o={Math.min(1, k)}>{i + 1}/6</Tx></g>; })}</Svg><H T={l} a={0.1} size={100} y={130}>6 YIL · 6 TO‘LOV</H></BG>;
};

/** Oila boyligi */
export const Wealth: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), k = pr(T, b - 1.2, 1.4, ioE), v = mix(20.1, 45.5, k), pts = Array.from({length: 40}, (_, i) => [230 + i * 24, 720 - (i / 39) ** 2.4 * 430 - Math.sin(i * 1.3) * 10 - 60]), n = Math.max(2, Math.round(40 * pr(T, a + 0.3, b - a + 0.1, lin)));
  return <BG v="money"><Cam to={1.05} d={5}><Svg>{[0, 1, 2, 3].map((i) => <line key={i} x1={210} x2={1190} y1={320 + i * 130} y2={320 + i * 130} stroke="#5f8f9a" opacity={0.35} strokeWidth={2} />)}<path d={`M${pts.slice(0, n).map((p) => p.join(',')).join('L')}L${pts[n - 1][0]},720H230Z`} fill={C.gold} opacity={0.18} /><path d={'M' + pts.slice(0, n).map((p) => p.join(',')).join('L')} fill="none" stroke={C.gold} strokeWidth={11} strokeLinejoin="round" /><circle cx={pts[n - 1][0]} cy={pts[n - 1][1]} r={17} fill="#fff" /><Tx x={230} y={775} s={40} c="#dfe9ff" a="start">2025</Tx><Tx x={1170} y={775} s={40} c="#dfe9ff" a="end">2026, mart</Tx></Svg>
    <H T={T} a={a - 0.1} size={210} x={110} y={60} align="left" color={C.ember} w={800}>YO‘Q</H><div style={{position: 'absolute', left: 1240, top: 330, width: 640, fontFamily: HEAD, fontWeight: 800, fontSize: 200, lineHeight: 1, color: C.white, fontVariantNumeric: 'tabular-nums'}}>${dec(v)}</div><Small T={T} a={a + 0.5} x={1250} y={540} w={560} align="left" size={36}>mlrd — oila boyligi<br />20,1 dan 45,5 gacha</Small></Cam><Src>Bloomberg, 2026-yil mart. Oraliq chiziq sxematik</Src></BG>;
};

/** AI xotira chiplarini yutadi */
export const AiNeeds: React.FC<{a: number}> = ({a}) => {
  const l = useL(), T = useT(), f = useCurrentFrame();
  return <BG><Cam to={1.08} d={3.3}><Svg>{Array.from({length: 48}, (_, i) => { const ang = i * 2.39996, k = (l * 0.75 + rnd(i)) % 1, r = mix(1150, 150, k ** 1.3); return <g key={i} transform={`translate(${960 + Math.cos(ang) * r},${480 + Math.sin(ang) * r * 0.75}) rotate(${(ang * 180) / Math.PI + 90}) scale(${mix(1.3, 0.4, k)})`} opacity={Math.min(1, k * 4) * (k > 0.9 ? (1 - k) * 10 : 1)}><rect x={-34} y={-22} width={68} height={44} rx={4} fill="#1d5c3c" stroke="#35c48d" strokeWidth={3} /><rect x={-24} y={-13} width={20} height={26} fill="#070b16" /><rect x={4} y={-13} width={20} height={26} fill="#070b16" /></g>; })}<circle cx={960} cy={480} r={260 + Math.sin(f / 4) * 10} fill="url(#starG)" /><Chip x={960} y={480} s={2.3 + Math.sin(f / 4) * 0.04} label="AI" glow={0.8} /></Svg></Cam><H T={T} a={a - 0.2} size={96} y={760} color={C.ember}>JUDA KO‘P XOTIRA CHIPI</H></BG>;
};

/** Uch ishlab chiqaruvchi */
export const ThreeMakers: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), D = [['SAMSUNG', 'Janubiy Koreya', 'url(#blueG)'], ['SK HYNIX', 'Janubiy Koreya', 'url(#red)'], ['MICRON', 'AQSh', 'url(#steel)']];
  return <BG><Svg>{D.map(([n, s, c], i) => { const k = pop(l, 0.15 + i * 0.22, 0.45); return <g key={n} transform={`translate(${420 + i * 540},${mix(900, 470, k)})`}><Chip x={0} y={0} s={2.5} label=" " c="#101b38" /><rect x={-195} y={-46} width={390} height={92} fill={c} rx={6} /><Tx x={0} y={28} s={78} w={800}>{n}</Tx><Tx x={0} y={250} s={38} c={C.sky} f={BODY} w={600}>{s}</Tx></g>; })}</Svg><H T={T} a={a - 0.2} size={92} y={90}>XOTIRA CHIPI: UCH YETAKCHI</H></BG>;
};

/** Chorak foydasi va kunlik foyda */
export const Profit: React.FC<{a: number; b: number; c: number; d: number}> = ({a, b, c, d}) => {
  const T = useT(), l = useL(), k = pr(T, a - 1.6, 2, ioE), q = pr(T, c - 0.1, 0.5), day = Math.floor((T - c) * 14);
  return <BG v="money"><Cam to={1.05} d={6}>
    <AbsoluteFill style={{opacity: 1 - q}}><Svg>{Array.from({length: 108}, (_, i) => { const on = i < 107.4 * k, part = i === 107 ? 0.4 : 1; return <rect key={i} x={120 + Math.floor(i / 4) * 62} y={800 - (i % 4) * 78} width={52 * part} height={68} rx={5} fill={on ? (i >= 100 ? C.ember : C.gold) : '#15464a'} />; })}</Svg><div style={{position: 'absolute', left: 110, top: 120, fontFamily: HEAD, fontWeight: 800, fontSize: 260, lineHeight: 1, color: C.white, fontVariantNumeric: 'tabular-nums'}}>{dec(107.4 * k)}</div><Small T={T} a={a - 0.3} x={124} y={385} align="left" size={42}>trillion von — bir chorakdagi operatsion foyda. 1 katak = 1 trln</Small></AbsoluteFill>
    <AbsoluteFill style={{opacity: q}}><Svg>{Array.from({length: 92}, (_, i) => { const on = i <= day; return <g key={i}><rect x={120 + (i % 23) * 73} y={430 + Math.floor(i / 23) * 98} width={62} height={84} rx={6} fill={on ? '#c9a24e' : '#15464a'} /><Tx x={151 + (i % 23) * 73} y={484 + Math.floor(i / 23) * 98} s={32} c={on ? '#3d240c' : '#5f8f9a'} w={800}>{i + 1}</Tx></g>; })}</Svg><H T={T} a={d - 0.4} size={210} y={80} color={C.gold}>1,17 TRLN VON</H><H T={T} a={d - 0.1} size={64} y={300} weight={700}>HAR KUNI, 92 KUN DAVOMIDA</H></AbsoluteFill>
  </Cam><Src>Samsung Electronics, 2026-yil III chorak</Src></BG>;
};

/** Eksport rekordi */
export const Exports: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), k = pr(T, a - 1, 1.4, ioE), box = (x: number, v: number, kk: number, c: string[]) => { const n = Math.round((v / 1193.1) * 42 * kk); return Array.from({length: n}, (_, i) => <g key={i}><rect x={x + (i % 3) * 142} y={790 - Math.floor(i / 3) * 42} width={138} height={38} fill={c[i % 3]} /><path d={`M${x + (i % 3) * 142 + 20},${794 - Math.floor(i / 3) * 42}v30m24,-30v30m24,-30v30m24,-30v30m24,-30v30`} stroke="#000" strokeOpacity={0.25} strokeWidth={4} /></g>); };
  return <BG><Cam to={1.05} d={6}><Svg>{box(330, 709.7, pr(l, 0.1, 0.9), ['#45619f', '#3a5288', '#5c76b3'])}{box(1040, 1193.1, k, ['#ff7a2f', '#e2631c', '#ff9a4d'])}<line x1={200} x2={1720} y1={832} y2={832} stroke="#9fb4e0" strokeWidth={5} /><Tx x={543} y={890} s={50} w={800}>2025</Tx><Tx x={1253} y={890} s={50} w={800}>2026</Tx></Svg>
    <H T={l} a={0.5} size={84} x={330} y={360} w={420} color="#c3cde2">$710 MLRD</H><H T={T} a={a - 0.3} size={130} x={960} y={75} w={590} color={C.ember}>$1,19 TRLN</H></Cam><Stamp T={T} a={b} x={1690} y={430} size={92} c={C.gold} r={-12}>REKORD</Stamp><H T={l} a={0.1} size={64} x={80} y={70} align="left" w={800}>JANUBIY KOREYA EKSPORTI</H></BG>;
};

/** Har 100 dollardan 45 tasi */
export const Hundred: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), n = Math.round(45 * pr(T, a, b - a + 0.5, lin));
  return <BG v="money"><Cam to={1.05} d={5.4}><Svg>{Array.from({length: 100}, (_, i) => { const x = 100 + (i % 20) * 62 * 1, y = 190 + Math.floor(i / 20) * 128, on = i % 20 * 5 + Math.floor(i / 20) < n, k = pr(l, 0.006 * i, 0.25); return <g key={i} transform={`translate(${x + 26},${y + 52})`} opacity={k}>{on ? <g><rect x={-26} y={-52} width={54} height={104} rx={4} fill="#1740ae" stroke="#7db0ff" strokeWidth={3} /><rect x={-14} y={-20} width={30} height={40} fill="#070b16" />{[-34, 34].map((v) => <rect key={v} x={-12} y={v - 5} width={26} height={9} fill="#c9a24e" />)}</g> : <g><rect x={-26} y={-52} width={54} height={104} rx={4} fill="#2f7d55" stroke="#8fd6ae" strokeWidth={2} /><circle r={18} fill="#8fd6ae" opacity={0.5} /><Tx x={1} y={12} s={34} w={800}>$1</Tx></g>}</g>; })}</Svg></Cam>
    <H T={T} a={a} size={300} x={1350} w={520} y={260} color={C.sky}>${n}</H><Small T={T} a={b} x={1370} w={480} y={575} size={40}>har $100 dan —<br />chiplar hissasi</Small><H T={l} a={0.1} size={70} x={100} y={70} align="left">HAR YUZ DOLLARDAN</H><Src>2026-yil: chip eksporti $534 mlrd, ulushi 44,8 %</Src></BG>;
};

/** Birja doirasi, so'ng ikki ustunda turgan bozor */
export const Kospi: React.FC<{a: number; b: number; c: number; d: number}> = ({a, b, c, d}) => {
  const T = useT(), l = useL(), s1 = 0.3 * pr(T, a - 1.5, 1.6, ioE), s2 = 0.2 * pr(T, c - 1.2, 1.2, ioE), R = 290, L = 2 * Math.PI * R, q = pr(T, d - 0.1, 0.6, ioE), sh = Math.sin(l * 3) * 2;
  const arc = (o: number, v: number, c0: string, w = 130) => <circle r={R} fill="none" stroke={c0} strokeWidth={w} strokeDasharray={`${v * L} ${L}`} transform={`rotate(${-90 + o * 360})`} />;
  return <BG><Cam to={1.08} d={14}><AbsoluteFill style={{opacity: 1 - q, transform: `scale(${1 - q * 0.3})`}}><Svg><g transform={`translate(560,480) scale(${pr(l, 0, 0.6)})`}><circle r={R} fill="none" stroke="#1d3266" strokeWidth={130} />{Array.from({length: 40}, (_, i) => <line key={i} y1={-R - 65} y2={-R + 65} stroke="#070b16" strokeWidth={3} transform={`rotate(${i * 9})`} />)}{arc(0, s1, C.blue, 150)}{arc(0.3, s2, C.red, 150)}<Tx x={0} y={-6} s={96} w={800}>KOSPI</Tx><Tx x={0} y={48} s={32} c={C.sky} f={BODY} w={600}>asosiy indeks</Tx></g></Svg>
      <H T={T} a={a - 1.4} size={110} x={1010} y={190} align="left" w={860} color={C.sky}>SAMSUNG · ~30 %</H><Small T={T} a={a - 0.8} x={1016} y={315} w={760} align="left" size={30} color="#c3cde2">oktabr, hikoyachi keltirgan raqam</Small><H T={T} a={b} size={110} x={1010} y={420} align="left" w={860} color="#ff8f87">+ SK HYNIX</H><H T={T} a={c} size={170} x={1010} y={560} align="left" w={860}>≈ YARMI</H></AbsoluteFill>
    <AbsoluteFill style={{opacity: q}}><Svg><g transform={`rotate(${sh} 960 860)`}><Tower x={700} y={870} w={190} h={430 * pr(T, d, 0.7)} star={false} lit={0.8} /><Tower x={1220} y={870} w={190} h={430 * pr(T, d + 0.2, 0.7)} star={false} lit={0.8} /><g transform={`translate(0,${mix(-420, 0, pr(T, d + 0.4, 0.7))})`}><rect x={380} y={400} width={1160} height={36} fill="url(#steel)" />{Array.from({length: 26}, (_, i) => { const hh = 50 + rnd(i) * 170; return <rect key={i} x={395 + i * 44} y={400 - hh} width={36} height={hh} fill={i % 2 ? '#45619f' : '#5c76b3'} />; })}<Tx x={960} y={155} s={88} w={800} o={pr(T, d + 0.9, 0.4)}>BUTUN BOZOR</Tx></g></g>{[[700, 'SAMSUNG'], [1220, 'SK HYNIX']].map(([x, n]) => <g key={n}><rect x={(x as number) - 115} y={610} width={230} height={74} fill="#0a1430" stroke="#7db0ff" strokeWidth={3} /><Tx x={x as number} y={664} s={54} w={800}>{n}</Tx></g>)}</Svg></AbsoluteFill></Cam>
    <Src>KOSPI kapitallashuvidagi ulush kun sayin o‘zgaradi; 2026-yilda ikkalasi 44–57 % atrofida</Src></BG>;
};

/** Bitta ustunga tayangan minora yiqiladi */
export const TowerFall: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), cr = pr(T, a - 0.6, 0.6), fl = pr(T, a, 1.1, inE), sh = T > a + 1 ? Math.sin(T * 80) * 12 * (1 - pr(T, a + 1, 0.5)) : 0;
  return <BG v="red"><Svg><g transform={`translate(${sh},${Math.abs(sh) * 0.5})`}><rect y={870} width={1920} height={210} fill="#0b0508" /><g opacity={1 - fl}><Chip x={960} y={800} s={1.05} label="CHIP" /><path d="M900,760L950,800L920,830L990,860" stroke="#ffb36b" strokeWidth={7} fill="none" strokeDasharray={200} strokeDashoffset={200 * (1 - cr)} /></g>
    <g transform={`rotate(${mix(Math.sin(l * 4) * 1.5, 84, fl)} 1040 850)`}><g transform="translate(740,10) scale(.72,.93)"><path d={geo.kr} fill="url(#glass)" stroke="#ff8f87" strokeWidth={5} /></g></g>
    {fl > 0.95 ? Array.from({length: 24}, (_, i) => { const k = pr(T, a + 1.05, 1); return <circle key={i} cx={1040 + i * 34 + (rnd(i) - 0.5) * 200 * k} cy={860 - rnd(i + 3) * 200 * k} r={16 + rnd(i + 8) * 60 * k} fill="#c9a08f" opacity={0.3 * (1 - k)} />; }) : null}</g></Svg>
    <H T={l} a={0.15} size={92} x={80} y={110} align="left" w={800}>BITTA TOVAR</H><H T={T} a={b} size={120} x={80} y={220} align="left" w={900} color={C.red}>OG‘IR YIQILADI</H></BG>;
};

/** Sulola: uchinchi yulduzdan keyin */
export const Dynasty: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), P = [['p_lbc', 'LI BYONG CHXOL', '1938–1987'], ['p_lkh', 'LI GON XI', '1987–2020'], ['p_ljy', 'LI JE YON', '2020 – ?']];
  return <BG><Cam to={1.06} d={5}>{P.map(([s, n, y], i) => <Face key={s} src={s} x={330 + i * 420} y={480} w={290} h={350} name={n} sub={y} o={pr(l, i * 0.18, 0.4)} glow={i === 2 ? 0.7 : 0} gray={i < 2 ? 0.5 : 0} />)}<div style={{opacity: pr(T, a, 0.4) * (1 - 0.75 * pr(T, b - 0.3, 0.6))}}><Face x={1590} y={480} w={290} h={350} name="4-AVLOD" sub="va’da: meros qilinmaydi" /></div><Svg>{[0, 1, 2, 3].map((i) => i < 3 ? <Star key={i} x={330 + i * 420} y={200} r={62 * pop(l, 0.1 + i * 0.18, 0.5)} rot={l * 8} /> : <path key={i} transform={`translate(1590,200)`} d={starPath(62)} fill="none" stroke="#7db0ff" strokeWidth={5} strokeDasharray="12 10" opacity={pr(T, a, 0.4)} />)}<g stroke={C.red} strokeWidth={16} strokeLinecap="round" opacity={pr(T, b - 0.3, 0.3)}><line x1={1470} y1={330} x2={1710} y2={630} /><line x1={1710} y1={330} x2={1470} y2={630} /></g></Svg></Cam></BG>;
};

/** Telefon qatlamlari */
export const PhoneLayers: React.FC<{a: number; b: number; c: number}> = ({a, b, c}) => {
  const T = useT(), l = useL(), f = useCurrentFrame(), e = pr(T, b - 0.5, 1, ioE);
  const lay = (i: number, kids: React.ReactNode) => <g transform={`translate(${(i - 1) * 380 * e},${(i - 1) * -36 * e}) `}>{kids}</g>, body = (fill: string, st: string) => <rect x={-165} y={-340} width={330} height={680} rx={44} fill={fill} stroke={st} strokeWidth={8} />;
  return <BG><Cam to={1.07} d={7}><Svg><g transform={`translate(960,${mix(1200, 490, pr(l, 0, 0.6))}) scale(.85) rotate(${Math.sin(l * 1.5) * 2}) skewY(${-7 * e})`}>
    {lay(0, body('#232d45', '#5c76b3'))}{lay(1, <>{body('#123f2c', '#35c48d')}<g opacity={e}><Chip x={0} y={-120} s={1.15 + 0.06 * Math.sin(f / 6)} label="DRAM" glow={pr(T, c, 0.4)} /><Chip x={0} y={110} s={0.9} label="NAND" glow={pr(T, c, 0.4)} /></g></>)}
    {lay(2, <>{body(e < 0.5 ? '#0a1430' : '#16306e', '#dfe9ff')}<rect x={-145} y={-318} width={290} height={636} rx={30} fill={`hsl(${215 + 25 * Math.sin(f / 20)} 75% 45%)`} opacity={0.9} /><path transform="translate(0,-40)" d={starPath(64)} fill="#fff" opacity={0.9} /><path d="M-145,-200L60,-318H145L-145,40Z" fill="#fff" opacity={0.12} /></>)}
  </g></Svg></Cam>
    <H T={T} a={a - 0.3} size={92} y={40} out={b - 0.3}>CHO‘NTAGINGIZDAGI TELEFON</H><H T={T} a={b} size={92} x={1000} w={620} y={785} align="center" color={C.sky}>EKRAN</H><H T={T} a={c} size={92} x={650} w={620} y={815} align="center" color={C.green}>XOTIRA</H></BG>;
};

/** Yakuniy savol */
export const Question: React.FC<{a: number; b: number; c: number; d: number}> = ({a, b, c, d}) => {
  const T = useT(), l = useL(), ang = T < b ? mix(-3, -11, pr(T, a, 1.4, ioE)) : mix(-11, 11, pr(T, b, 1.2, ioE)) * (1 - 0.95 * pr(T, d - 0.6, 1.2, ioE)), rad = (ang * Math.PI) / 180, D = 560;
  const pan = (s: number, n: string, ic: React.ReactNode) => { const x = 960 + s * D * Math.cos(rad), y = 190 + s * D * Math.sin(rad); return <g><path d={`M${x},${y}L${x - 130},${y + 210}H${x + 130}Z`} fill="none" stroke="#c9a24e" strokeWidth={4} /><path d={`M${x - 160},${y + 210}H${x + 160}Q${x + 100},${y + 268} ${x},${y + 268}T${x - 160},${y + 210}Z`} fill="url(#gold)" /><g transform={`translate(${x},${y + 205})`}>{ic}</g><Tx x={x} y={y + 332} s={58} w={800}>{n}</Tx></g>; };
  return <BG><Cam from={1.06} to={1} d={9}><Svg><Star x={960} y={120} r={56} rot={l * 6} /><rect x={950} y={180} width={20} height={330} fill="url(#gold)" /><g transform={`rotate(${ang} 960 190)`}><rect x={960 - D} y={180} width={D * 2} height={18} rx={9} fill="url(#gold)" /></g>{pan(-1, 'QONUN', <g transform="translate(0,-46)"><rect x={-70} y={-20} width={96} height={46} rx={7} fill="#8a5a2b" stroke="#3d240c" strokeWidth={4} transform="rotate(-20)" /><rect x={14} y={-8} width={104} height={15} rx={7} fill="#b98046" transform="rotate(-20)" /><rect x={-80} y={34} width={120} height={14} fill="#8a5a2b" /></g>)}{pan(1, 'BOYLIK', <g>{[[-60, -28], [0, -28], [60, -28], [-30, -76], [30, -76], [0, -122]].map(([x, y], i) => <Coin key={i} x={x} y={y} r={29} />)}</g>)}</Svg>
    <H T={T} a={a - 0.1} size={94} y={705} out={b - 0.1}>QONUN OLDIDA JAVOB SO‘RASHMI?</H><H T={T} a={b} size={94} y={705} out={d - 0.3} color={C.gold}>YOKI BOYLIKNING NARXI SHUMI?</H><H T={T} a={d - 0.25} size={270} y={600} color={C.ember}>?</H></Cam><Vig k={0.5} /></BG>;
};

/** Manbalar ro'yxati */
export const Credits = () => {
  const l = useL(), L = (data as any).credits as string[], col = 4, n = Math.ceil(L.length / col);
  return <BG><H T={l} a={0.1} size={76} y={56}>VIDEO MANBALARI</H><Small T={l} a={0.35} y={148} size={28}>FOOTAGE SOURCES · barcha havolalar video tavsifida</Small>
    {L.map((s, i) => <div key={s} style={{position: 'absolute', left: 110 + Math.floor(i / n) * 435, top: 225 + (i % n) * 58, width: 420, fontFamily: BODY, fontWeight: 600, fontSize: 27, color: '#dfe9ff', opacity: pr(l, 0.4 + i * 0.03, 0.4), whiteSpace: 'nowrap'}}><span style={{color: C.blue}}>★ </span>{s}</div>)}
    <div style={{position: 'absolute', left: 110, right: 110, top: 225 + n * 58 + 20, borderTop: '2px solid rgba(125,176,255,.4)', paddingTop: 18, fontFamily: BODY, fontWeight: 400, fontSize: 23, lineHeight: 1.5, color: '#c3cde2', opacity: pr(l, 1.6, 0.5)}}>Videoparchalar huquqi — o‘z egalariniki. Ular sharh va tahlil maqsadida qisqa ko‘rinishda ishlatildi. Grafikalar, xaritalar (Natural Earth ma’lumotlari) va musiqa shu film uchun yaratilgan. Grafik siluetlar ramziy, aniq shaxs tasviri emas.</div>
    <Svg>{[-1, 0, 1].map((v) => <Star key={v} x={960 + v * 90} y={920} r={28 * pop(l, 2 + (v + 1) * 0.15, 0.5)} rot={l * 10} />)}</Svg></BG>;
};
