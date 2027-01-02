import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {BG, BODY, C, Cam, Chip, Coin, Face, Factory, Gov, H, HEAD, Lines, OldPhone, Paper, Person, Small, Src, Stamp, Star, Svg, Tower, Tx, Vig, dec, fmt, ioE, lin, mix, pop, pr, rnd, starPath, useL, useT} from './kit';

/** Narx yorliqlari — kadrdagi haqiqiy yorliqlardan */
export const Prices: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), D: [string, number, string][] = [['SONY', 438, '#22345f'], ['PHILIPS', 418, '#22345f'], ['SAMSUNG', 348, '#1740ae']];
  return <BG v="paper">{D.map(([n, p, c], i) => { const k = pop(l, i * 0.14, 0.5), last = i === 2, dr = last ? pr(T, a - 0.1, 0.5) : 0; return <div key={n} style={{position: 'absolute', left: 150 + i * 560, top: mix(-500, 150 + dr * 90, k), width: 500, height: 430, transform: `rotate(${Math.sin(l * 2.4 + i) * 3 + dr * 5}deg)`, transformOrigin: '50% -120px'}}>
    <div style={{position: 'absolute', left: 246, top: -260, width: 6, height: 300, background: '#6b5631'}} /><div style={{position: 'absolute', inset: 0, background: '#fffdf6', boxShadow: '0 24px 50px rgba(60,40,10,.35)', clipPath: 'polygon(14% 0,86% 0,100% 20%,100% 100%,0 100%,0 20%)'}} /><div style={{position: 'absolute', left: 232, top: 24, width: 36, height: 36, borderRadius: 20, background: '#b29a6e'}} />
    <div style={{position: 'absolute', top: 84, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 96, lineHeight: 1, color: c}}>{n}</div><div style={{position: 'absolute', top: 196, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 190, lineHeight: 1, color: last ? C.red : C.dark}}>${p}</div></div>; })}
    <Stamp T={T} a={a + 0.25} x={1510} y={760} size={92} c="#b3161e">ARZON · SIFATSIZ</Stamp><Src light>Narxlar: 1993–94-yilgi ichki film kadridagi yorliqlar (Osiyodagi do‘kon)</Src><Vig k={0.35} />
  </BG>;
};

/** Yangi yil sovg'asi — jim telefon */
export const DeadPhone: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), o = pr(l, 0.9, 0.7), dead = pr(T, b - 0.3, 0.25), fl = T > a - 0.3 && T < b - 0.2 ? (Math.floor(T * 14) % 3 ? 1 : 0.2) : 1;
  return <BG v={dead > 0.5 ? 'red' : 'ink'}><Cam to={1.07} d={5}><Svg>
    {Array.from({length: 26}, (_, i) => <circle key={i} cx={960 + (rnd(i) - 0.5) * 1500 * pr(l, 0.9, 1.4)} cy={620 - rnd(i + 4) * 700 * pr(l, 0.9, 1) + l * l * 16} r={9} fill={[C.gold, C.red, C.sky][i % 3]} opacity={(1 - pr(l, 2, 1)) * o} />)}
    <g transform={`translate(960,${mix(680, 400, o)})`}><OldPhone x={0} y={0} s={mix(1.5, 4, o)} on={dead ? 0 : fl} c="#4b566f" /></g>
    <rect x={640} y={650} width={640} height={250} fill="#b3232a" /><rect x={920} y={650} width={80} height={250} fill="url(#gold)" />
    <g transform={`translate(${mix(0, 420, o)},${mix(0, -60, o)}) rotate(${o * 34} 1290 640)`} opacity={1 - 0.2 * o}><rect x={610} y={570} width={700} height={90} fill="#c93b2e" /><rect x={920} y={570} width={80} height={90} fill="url(#gold)" /><path d="M960,570C860,480 800,500 820,550C840,580 900,576 960,570C1020,576 1080,580 1100,550C1120,500 1060,480 960,570Z" fill="url(#gold)" /></g>
  </Svg></Cam>
    <H T={l} a={0.15} size={80} x={80} y={100} align="left">YANGI YIL SOVG‘ASI</H><H T={T} a={b - 0.2} size={120} x={1060} w={800} align="right" y={720} color={C.red}>ISHLAMAYDI</H>
  </BG>;
};

/** Uch poyga: televizor, telefon, xotira */
export const Race: React.FC<{a: number; b: number; c: number}> = ({a, b, c}) => {
  const T = useT(), l = useL(), L: [number, string, string, string][] = [[a, 'SONY', 'TELEVIZOR', '2006'], [b, 'NOKIA', 'TELEFON', '2012'], [c, 'BARCHA RAQIBLAR', 'XOTIRA CHIPI', '1992']];
  return <BG><Svg>{Array.from({length: 18}, (_, i) => <rect key={i} x={((i * 120 - l * 900) % 2160 + 2160) % 2160 - 120} y={120 + (i % 3) * 245 + 112} width={70} height={6} fill="#5c83e6" opacity={0.3} />)}
    {L.map(([t, n, s], i) => { const y = 200 + i * 245, k = pr(T, t, 0.75, ioE), on = pr(T, t - 0.25, 0.25); return <g key={n} opacity={0.3 + 0.7 * on}><line x1={60} x2={1860} y1={y + 92} y2={y + 92} stroke="#45619f" strokeWidth={3} /><Tx x={70} y={y - 40} s={38} c={C.sky} a="start">{s}</Tx>
      <rect x={60} y={y - 26} width={mix(1000, 1080, k)} height={50} rx={6} fill="#3a4767" /><Tx x={mix(1000, 1080, k) + 30} y={y + 15} s={46} a="end" c="#c3cde2" w={800}>{n}</Tx>
      <rect x={60} y={y + 30} width={mix(330, 1560, k)} height={54} rx={6} fill="url(#blueG)" opacity={0.95} /><Star x={60 + mix(330, 1560, k)} y={y + 57} r={38} rot={k * 360} /><Tx x={mix(330, 1560, k)} y={y + 74} s={48} a="end" w={800}>SAMSUNG</Tx></g>; })}</Svg>
    {L.map(([t, , , y], i) => <H key={i} T={T} a={t + 0.35} size={90} x={1560} w={300} align="right" y={95 + i * 245} color={C.gold}>{y}</H>)}
  </BG>;
};

/** Ekran orqasi */
export const DarkScreen: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), f = useCurrentFrame(), k = pr(T, a - 0.35, 1.1, ioE), deg = k * 180, back = deg > 90;
  return <BG v={back ? 'red' : 'ink'}><div style={{position: 'absolute', left: 560, top: 90, width: 800, height: 780, perspective: 1800}}><div style={{width: '100%', height: '100%', transform: `rotateY(${deg}deg) scale(${1 + 0.05 * l})`, transformStyle: 'preserve-3d'}}>
    <div style={{position: 'absolute', inset: '0 190px', borderRadius: 46, background: back ? 'linear-gradient(160deg,#1a1216,#0a0709)' : `linear-gradient(${f * 3}deg,#2f6bff,#8a4dff,#ff7a2f,#35c48d)`, border: '12px solid #11182c', boxShadow: '0 40px 90px rgba(0,0,0,.6)', transform: back ? 'scaleX(-1)' : undefined, overflow: 'hidden'}}>{back ? <svg viewBox="0 0 420 780" style={{width: '100%', height: '100%'}}><Factory x={210} y={430} s={1.5} c="#4a2a30" /><Person x={210} y={640} s={1.7} c="#e8d9c9" /><text x={210} y={120} textAnchor="middle" fontFamily={HEAD} fontWeight={800} fontSize={62} fill="#ff8f87">CHIP SEXI</text></svg> : <div style={{position: 'absolute', left: -300 + ((l * 520) % 1100), top: -100, width: 130, height: 1100, background: 'rgba(255,255,255,.35)', transform: 'rotate(18deg)'}} />}</div>
  </div></div>
    <H T={T} a={T - l + 0.2} size={100} x={70} y={380} align="left" w={600} out={a - 0.1}>YALTIROQ</H><H T={T} a={T - l + 0.4} size={100} x={70} y={490} align="left" w={600} color={C.sky} out={a - 0.1}>EKRANLAR</H><H T={T} a={a + 0.4} size={100} x={1300} y={380} align="left" w={600} color={C.red}>BOSHQA</H><H T={T} a={a + 0.55} size={100} x={1300} y={490} align="left" w={600}>HIKOYA</H>
  </BG>;
};

const Taxi: React.FC<{x: number; y: number; s: number}> = ({x, y, s}) => <g transform={`translate(${x},${y}) scale(${s})`}><path d="M-120,0V-38L-82,-44L-48,-86H44L82,-44L120,-36V0Z" fill="#e7a93a" stroke="#6b430b" strokeWidth={3} /><path d="M-66,-46L-40,-76H-6V-46Z M4,-46V-76H38L64,-46Z" fill="#1d3266" /><rect x={-24} y={-106} width={48} height={20} rx={4} fill="#fff" /><Tx x={0} y={-90} s={19} c="#1a1410" w={800}>TAXI</Tx>{[-66, 66].map((v) => <g key={v}><circle cx={v} cy={2} r={24} fill="#10141f" /><circle cx={v} cy={2} r={10} fill="#8b96ad" /></g>)}</g>;
/** Kelishuv puli va rad javobi */
export const Envelope: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), go = pr(T, a + 0.15, 1.1, ioE), no = pr(T, b - 0.05, 0.6), x = mix(mix(470, 1270, go), 760, no);
  return <BG><Cam to={1.05} d={4}><Svg><rect y={810} width={1920} height={270} fill="#060a15" />
    <Tower x={300} y={812} w={330} h={600} label="SAMSUNG" /><Taxi x={1560} y={792} s={1.5} /><g transform="translate(1390,0)"><Person x={-60} y={690} s={2.7} c="#e8d9c9" /></g>
    <g transform={`translate(${x},${560 - Math.sin((no || go) * Math.PI) * 60}) rotate(${no * -22})`} filter="url(#sh)"><rect x={-150} y={-90} width={300} height={180} rx={8} fill="#efe6d2" /><path d="M-150,-90L0,30L150,-90" fill="none" stroke="#8a744a" strokeWidth={6} /><Coin x={0} y={30} r={50} /></g></Svg></Cam>
    <H T={T} a={a + 0.2} size={92} y={90} out={b - 0.1}>KELISHUV PULI</H><H T={T} a={b - 0.05} size={170} y={70} color={C.ember}>OLMADI</H><Src>Sahna — ramziy tasvir</Src>
  </BG>;
};

/** Taksichi va minora: 11 yil */
export const Goliath: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), k = pr(T, a - 1.6, b - a + 1.4, lin), yr = Math.min(2018, 2007 + Math.floor(k * 11.01)), cr = pr(T, a - 0.6, 1.6);
  return <BG v="red"><Cam from={1.14} to={1} d={4}><Svg><rect y={830} width={1920} height={250} fill="#0b0508" />
    <Tower x={1310} y={832} w={620} h={1000} label="SAMSUNG" star={false} lit={0.6 - 0.35 * cr} /><path d="M1100,832L1160,690L1090,600L1210,470L1150,380L1260,250" fill="none" stroke="#ffb36b" strokeWidth={9} strokeDasharray={800} strokeDashoffset={800 * (1 - cr)} />
    <Taxi x={430 + l * 14} y={818} s={1.15} /><Person x={660 + l * 14} y={770} s={1.55} c="#fff" /></Svg></Cam>
    <div style={{position: 'absolute', left: 90, top: 110, fontFamily: HEAD, fontWeight: 800, fontSize: 250, lineHeight: 1, color: C.white, fontVariantNumeric: 'tabular-nums'}}>{yr}</div>
    <Svg>{Array.from({length: 11}, (_, i) => <rect key={i} x={98 + i * 52} y={385} width={42} height={26} fill={k * 11 > i ? C.ember : '#45252b'} />)}</Svg><H T={T} a={a} size={130} x={92} y={430} align="left" color={C.ember}>11 YIL</H>
  </BG>;
};

/** Tan olinmagan bo'g'in */
export const MissingLink: React.FC<{a: number; b: number; c: number}> = ({a, b, c}) => {
  const T = useT(), l = useL(), f = useCurrentFrame(), br = pr(T, c - 0.5, 0.5);
  const Link = ({x, g}: {x: number; g?: boolean}) => <rect x={x - 90} y={425} width={180} height={90} rx={45} fill="none" stroke={g ? C.red : '#9fb4e0'} strokeWidth={22} strokeDasharray={g ? '26 20' : undefined} />;
  return <BG><Cam to={1.07} d={6.2}><Svg>
    <g transform={`translate(${-60 * br},0)`}><g transform={`translate(330,470) scale(${pop(T, a - 0.1, 0.5)})`}><circle r={190} fill="#12306a" stroke="#7db0ff" strokeWidth={6} /><path d="M-32,-110H32V-40L84,80Q92,108 60,108H-60Q-92,108 -84,80L-32,-40Z" fill="none" stroke="#fff" strokeWidth={9} /><path d={`M-62,30Q-30,${18 + Math.sin(f / 6) * 10} 0,30T62,30L84,82Q88,102 60,102H-60Q-88,102 -84,82Z`} fill={C.green} /></g><Link x={620} /><Link x={750} /></g>
    <g transform={`translate(${60 * br},0)`}><g transform={`translate(1590,470) scale(${pop(T, b - 0.1, 0.5)})`}><circle r={190} fill="#4a1620" stroke="#ff8f87" strokeWidth={6} />{Array.from({length: 9}, (_, i) => <circle key={i} cx={Math.cos(i * 2.4 + f / 50) * (30 + i * 13)} cy={Math.sin(i * 2.4 + f / 50) * (30 + i * 13)} r={20 + (i % 3) * 7} fill={i % 3 ? '#e5383b' : '#efe6d2'} opacity={0.9} />)}</g><Link x={1170} /><Link x={1300} /></g>
    <g opacity={1 - br}><Link x={880} /><Link x={1040} /></g><Tx x={960} y={560} s={260} c={C.red} w={800} o={br}>?</Tx></Svg>
    <H T={T} a={a} size={64} x={30} w={600} y={700}>KIMYOVIY MODDALAR</H><H T={T} a={b} size={64} x={1290} w={600} y={700}>KASALLIKLAR</H></Cam>
    <H T={T} a={c - 0.1} size={100} y={110} color={C.red}>BOG‘LIQLIK TAN OLINMADI</H>
  </BG>;
};

/** Ikki jinoyat ishi */
export const Cases: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), D: [number, string, string, string][] = [[a, '1996', 'PORA', 'sobiq prezident Ro Te Uga'], [b, '2009', 'SOLIQ', 'soliqdan qochish va ishonchni suiiste’mol']];
  return <BG v="red"><Cam to={1.06} d={5}>{D.map(([t, y, n, s], i) => { const k = pr(T, t - 0.3, 0.5); return <div key={n} style={{position: 'absolute', left: 190 + i * 800, top: mix(1150, 150, k), width: 740, height: 680, transform: `rotate(${(i ? 3 : -3) * k}deg)`}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: 300, height: 70, background: '#c79f5c', borderRadius: '14px 14px 0 0'}} /><div style={{position: 'absolute', inset: '56px 0 0 0', background: 'linear-gradient(170deg,#e0bd7e,#b88d49)', boxShadow: '0 30px 70px rgba(0,0,0,.5)'}} />
    <div style={{position: 'absolute', left: 40, top: 4, fontFamily: HEAD, fontWeight: 700, fontSize: 44, color: C.dark}}>{i + 1}-ISH</div><div style={{position: 'absolute', top: 100, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 200, lineHeight: 1, color: C.dark}}>{y}</div><div style={{position: 'absolute', top: 310, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 150, lineHeight: 1, color: '#9b1118'}}>{n}</div><div style={{position: 'absolute', top: 480, left: 60, right: 60, textAlign: 'center', fontFamily: BODY, fontWeight: 600, fontSize: 32, color: '#3b2a12', lineHeight: 1.3}}>{s}</div></div>; })}</Cam></BG>;
};

/** Bo'sh kamera */
export const Cell: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), k = pr(l, 0, 1.6);
  return <BG stars={false}><Cam to={1.1} d={2.2}><Svg><path d="M460,180H1460V760H460Z" fill="#1b2747" /><path d="M0,0L460,180V760L0,1080Z M1920,0L1460,180V760L1920,1080Z" fill="#101a33" /><path d="M0,1080L460,760H1460L1920,1080Z" fill="#0a1020" /><rect x={830} y={230} width={260} height={150} fill="#a9c4ff" />{[0, 1, 2, 3].map((i) => <rect key={i} x={874 + i * 50} y={230} width={10} height={150} fill="#101a33" />)}<path d="M830,380L640,900H1240L1090,380Z" fill="#a9c4ff" opacity={0.13} /><rect x={1080} y={600} width={340} height={40} fill="#45619f" /><rect x={1100} y={640} width={16} height={90} fill="#45619f" /><rect x={1390} y={640} width={16} height={90} fill="#45619f" />
    {Array.from({length: 13}, (_, i) => <rect key={i} x={i * 160 - 20 + k * 1100} y={0} width={34} height={1080} fill="url(#steel)" />)}</Svg></Cam>
    <H T={T} a={a - 0.2} size={250} y={330}>0 KUN</H><H T={T} a={a} size={72} y={590} color={C.sky} weight={700}>QAMOQDA O‘TIRGAN MUDDATI</H>
  </BG>;
};

/** Tarozi: ikki marta ishlatiladi */
export const Scale: React.FC<{a: number; b: number; l: string; r: string; q?: number}> = ({a, b, l: L, r: R, q}) => {
  const T = useT(), t = useL(), base = q ? 0 : -13, k = pr(T, q ? a : b, 0.9, ioE), ang = q ? 15 * k + Math.sin(t * 5) * 2 * (1 - k) : mix(base, 13, k) + Math.sin(t * 2) * 0.8, rad = (ang * Math.PI) / 180, D = 520;
  const pan = (s: number, name: string, ic: React.ReactNode, on: number) => { const x = 960 + s * D * Math.cos(rad), y = 300 + s * D * Math.sin(rad); return <g><path d={`M${x},${y}L${x - 150},${y + 250}H${x + 150}Z`} fill="none" stroke="#c9a24e" strokeWidth={4} /><path d={`M${x - 180},${y + 250}H${x + 180}Q${x + 120},${y + 320} ${x},${y + 320}T${x - 180},${y + 250}Z`} fill="url(#gold)" /><g transform={`translate(${x},${y + 250})`} opacity={on}>{ic}</g><Tx x={x} y={y + 392} s={70} w={800}>{name}</Tx></g>; };
  const gov = <g transform="translate(0,-50)"><Gov x={0} y={0} s={0.66} /></g>, tow = <Tower x={0} y={0} w={110} h={170} star={false} />;
  const law = <g transform="translate(0,-62)"><rect x={-90} y={-22} width={120} height={56} rx={8} fill="#8a5a2b" stroke="#3d240c" strokeWidth={4} transform="rotate(-20)" /><rect x={10} y={-8} width={130} height={18} rx={8} fill="#b98046" transform="rotate(-20)" /><rect x={-100} y={44} width={150} height={18} fill="#8a5a2b" /></g>;
  const oly = <g transform="translate(0,-72)">{[[-62, 0, '#2f8fff'], [0, 0, '#dfe6f5'], [62, 0, '#e5383b'], [-31, 34, '#e9b44c'], [31, 34, '#35c48d']].map(([x, y, c], i) => <circle key={i} cx={x as number} cy={y as number} r={30} fill="none" stroke={c as string} strokeWidth={8} />)}</g>;
  return <BG v={q ? 'red' : 'ink'}><Cam to={1.05} d={6.5} y={-6}><Svg><rect x={945} y={290} width={30} height={500} fill="url(#gold)" /><path d="M780,800H1140L1090,770H830Z" fill="url(#gold)" /><g transform={`rotate(${ang} 960 300)`}><rect x={960 - D} y={288} width={D * 2} height={22} rx={10} fill="url(#gold)" /></g><path transform="translate(960,262)" d={starPath(48)} fill="#dfe9ff" />
    {q ? <>{pan(-1, L, law, 1)}{pan(1, R, oly, 1)}</> : <>{pan(-1, L, gov, 1)}{pan(1, R, tow, 1)}</>}</Svg></Cam>
    {q ? <H T={T} a={b - 0.1} size={96} y={70} color={C.ember}>QONUN KUCHLIMI?</H> : <><H T={T} a={a - 0.3} size={84} y={60} out={b - 0.2} color={C.sky}>SAMSUNG DAVLATGA MUHTOJ EDI</H><H T={T} a={b - 0.1} size={84} y={60} color={C.ember}>ENDI DAVLAT SAMSUNGGA MUHTOJ</H></>}
  </BG>;
};

/** Yurak chizig'i */
export const Ecg: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), X0 = 60, per = 300, head = X0 + l * 300, stop = X0 + (a - (T - l)) * 300;
  const y = (x: number) => { if (x > stop) return 540; const q = ((x - X0) % per) / per; return 540 + (q > 0.36 && q < 0.4 ? 40 : q >= 0.4 && q < 0.46 ? -240 : q >= 0.46 && q < 0.5 ? 130 : q > 0.62 && q < 0.72 ? -34 : 0); };
  let d = `M${X0},540`; for (let x = X0; x < Math.min(head, 1870); x += 6) d += `L${x},${y(x).toFixed(0)}`;
  const flat = pr(T, a, 0.4), hx = Math.min(head, 1870);
  return <BG v={flat > 0.5 ? 'red' : 'ink'} stars={false}><Svg>{Array.from({length: 33}, (_, i) => <line key={i} x1={i * 60} x2={i * 60} y1={0} y2={1080} stroke="#7db0ff" opacity={0.08} />)}{Array.from({length: 18}, (_, i) => <line key={'h' + i} x1={0} x2={1920} y1={i * 60} y2={i * 60} stroke="#7db0ff" opacity={0.08} />)}<path d={d} fill="none" stroke={flat > 0.5 ? C.red : C.green} strokeWidth={10} strokeLinejoin="round" /><circle cx={hx} cy={y(hx)} r={16} fill="#fff" /></Svg>
    <H T={l} a={0.2} size={150} x={80} y={70} align="left">2014</H><Small T={l} a={0.6} x={88} y={225} w={700} align="left" size={34}>10-may · yurak xuruji</Small>
    <H T={T} a={b - 0.2} size={110} y={690} color={C.white}>QAYTA O‘ZINI TIKLAMADI</H>
  </BG>;
};

/** Nazorat ulushi 0,57 % */
export const Control: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), k = pr(T, a, 0.7);
  return <BG><Cam to={1.05} d={4.6}><Svg>{Array.from({length: 200}, (_, i) => { const on = i === 87, x = 110 + (i % 20) * 52, y = 150 + Math.floor(i / 20) * 62, q = pr(l, (i % 20) * 0.02, 0.3); return <rect key={i} x={x} y={y} width={42} height={50} rx={4} fill={on ? C.ember : '#22345f'} opacity={q * (on ? 1 : 1 - 0.35 * k)} stroke={on ? '#fff' : 'none'} strokeWidth={4} />; })}<path d={`M${530},${432}L1270,${432}`} stroke={C.ember} strokeWidth={5} strokeDasharray={760} strokeDashoffset={760 * (1 - k)} /></Svg>
    <H T={T} a={a} size={250} x={1230} y={290} w={640} align="left" color={C.ember}>0,57 %</H><Small T={T} a={a + 0.3} x={1240} y={545} w={600} align="left" size={32}>Li Je Yonning Samsung Electronics’dagi shaxsiy ulushi (2015)</Small><H T={T} a={b - 0.2} size={74} x={1236} y={690} w={640} align="left">NAZORAT YETMAYDI</H></Cam>
    <H T={l} a={0.1} size={64} x={110} y={60} align="left">SAMSUNG ELECTRONICS — 200 TA KATAK</H></BG>;
};

/** Ikki kompaniya birlashadi */
export const Merger: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), k = pr(T, b - 0.35, 0.45, ioE), hit = pr(T, b + 0.05, 0.4), sh = Math.sin(T * 90) * 8 * (T > b + 0.05 ? 1 - hit : 0);
  return <BG v="money"><Svg><g transform={`translate(${sh},0)`}>
    {[[-1, 'CHEIL INDUSTRIES', 'Li Je Yon — eng yirik egasi', 'url(#blueG)'], [1, 'SAMSUNG C&T', 'Samsung Electronics’da 4,1 % ulush', 'url(#steel)']].map(([s, n, d, c]) => <g key={n as string} transform={`translate(${960 + (s as number) * mix(560, 345, k)},400)`}><rect x={-345} y={-130} width={690} height={260} rx={10} fill={c as string} stroke="#dfe9ff" strokeWidth={4} /><Tx x={0} y={10} s={82} w={800}>{n}</Tx><Tx x={0} y={70} s={30} c="#dfe9ff" f={BODY} w={600}>{d}</Tx></g>)}
    {Array.from({length: 22}, (_, i) => <line key={i} x1={960} y1={400} x2={960 + Math.cos(i) * 500 * hit} y2={400 + Math.sin(i * 1.7) * 330 * hit} stroke="#ffd27a" strokeWidth={5} opacity={T > b + 0.05 ? 1 - hit : 0} strokeDasharray="40 300" strokeDashoffset={-380 * hit} />)}
    <path d="M960,540V650" stroke={C.ember} strokeWidth={14} opacity={hit} /><path d="M915,645h90l-45,58Z" fill={C.ember} opacity={hit} /></g></Svg>
    <H T={T} a={b + 0.2} size={110} y={720} color={C.ember}>NAZORAT MUSTAHKAMLANADI</H>
  </BG>;
};

const Shoe: React.FC<{x: number; y: number; s: number; r?: number}> = ({x, y, s, r = 0}) => <g transform={`translate(${x},${y}) rotate(${r}) scale(${s})`}><path d="M-62,80C-120,-10 -90,-120 0,-120C90,-120 120,-10 62,80L30,70C72,0 60,-76 0,-76C-60,-76 -72,0 -30,70Z" fill="url(#gold)" stroke="#6b430b" strokeWidth={4} />{[-1, 1].map((v) => [0, 1, 2].map((i) => <circle key={`${v}${i}`} cx={v * (72 - i * 6 + (i === 2 ? -14 : 0))} cy={20 - i * 48} r={6} fill="#3d240c" />))}</g>;
/** Uch ot — pora narxi */
export const Horse: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL();
  return <BG v="red"><Svg>{[0, 1, 2].map((i) => <Shoe key={i} x={480 + i * 480} y={mix(-300, 330, pop(l, i * 0.13, 0.5))} s={1.7} r={Math.sin(l * 3 + i) * 7} />)}</Svg>
    <H T={T} a={a - 0.1} size={150} y={590}>3 TA OT · 3,4 MLRD VON</H><Small T={T} a={a + 0.15} y={775} size={34}>Oliy sud bu otlarni pora deb topgan (2019)</Small></BG>;
};

/** 60 oylik hukm — 18 oy qamoq */
export const TermBar: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), n = Math.round(18 * pr(T, a - 0.3, 0.9, lin));
  return <BG><Cam to={1.04} d={3.4}><Svg>{Array.from({length: 60}, (_, i) => { const x = 180 + (i % 12) * 131, y = 260 + Math.floor(i / 12) * 104, on = i < n, k = pr(l, 0.01 * i, 0.25); return <g key={i} opacity={k}><rect x={x} y={y} width={116} height={88} rx={6} fill={on ? '#7a2a0c' : '#13224a'} stroke={on ? C.ember : '#33497f'} strokeWidth={3} />{on ? [0, 1, 2, 3].map((j) => <line key={j} x1={x + 20 + j * 25} x2={x + 20 + j * 25} y1={y + 6} y2={y + 82} stroke={C.ember} strokeWidth={6} />) : null}</g>; })}</Svg></Cam>
    <H T={l} a={0.1} size={100} x={180} y={100} align="left">HUKM: 5 YIL = 60 OY</H><H T={T} a={a} size={100} x={1000} w={740} y={100} align="right" color={C.ember}>~18 OY</H></BG>;
};

/** Bir xil asos: 2009 va 2022 */
export const Echo: React.FC<{a: number; b: number}> = ({a, b}) => {
  const T = useT(), l = useL(), k = pr(T, b - 0.2, 0.5);
  return <BG v="paper"><Cam to={1.05} d={3.5}>{[['2009', 'OLIMPIADA', 'UCHUN KERAK'], ['2022', 'IQTISODIYOT', 'UCHUN KERAK']].map(([y, n, m], i) => <Paper key={y} x={mix(i ? 1950 : -800, i ? 1010 : 220, pr(l, i * 0.12, 0.5))} y={110} w={690} h={740} r={i ? 2 : -2}><div style={{position: 'absolute', top: 30, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 170, lineHeight: 1, color: C.dark}}>{y}</div><div style={{position: 'absolute', top: 210, width: '100%', textAlign: 'center', fontFamily: HEAD, fontWeight: 700, fontSize: 56, color: '#6b5a40'}}>{i ? 'LI JE YON' : 'LI GON XI'} · AFV</div><Lines x={70} y={320} w={550} n={4} /><div style={{position: 'absolute', left: 50, right: 50, top: 480, padding: '18px 0 24px', textAlign: 'center', fontFamily: HEAD, fontWeight: 800, fontSize: 92, lineHeight: 1.05, color: C.dark, opacity: i ? k : 1, background: `linear-gradient(90deg,#ffd75e ${(i ? k : pr(T, a, 0.5)) * 100}%,transparent 0)`}}>{n}<br />{m}</div></Paper>)}</Cam><Vig k={0.35} /></BG>;
};

/** Ikki eshik */
export const Doors: React.FC<{a: number}> = ({a}) => {
  const T = useT(), l = useL(), op = pr(l, 0.25, 0.8);
  return <BG stars={false}><Cam to={1.06} d={2.8}><Svg><rect y={790} width={1920} height={290} fill="#060a15" />
    {[0, 1].map((i) => { const x = 420 + i * 680; return <g key={i}><rect x={x - 20} y={150} width={440} height={650} fill={i ? '#2a3350' : '#c9a24e'} /><rect x={x} y={170} width={400} height={630} fill={i ? '#0a0f1c' : '#ffe9b8'} />{i ? <><rect x={x} y={170} width={400} height={630} fill="#3a4564" /><rect x={x + 50} y={220} width={300} height={220} fill="#2f3954" /><rect x={x + 50} y={490} width={300} height={250} fill="#2f3954" /><rect x={x + 150} y={440} width={100} height={86} rx={10} fill="#8b96ad" /><path d={`M${x + 168},440v-34a32,32 0 0,1 64,0v34`} fill="none" stroke="#8b96ad" strokeWidth={15} /></> : <><path d={`M${x},170L${x - 150 * op},${130}V${850}L${x},800Z`} fill="#8a5a2b" /><path d={`M${x + 400 * (1 - op)},170H${x}V800H${x + 400 * (1 - op)}Z`} fill="#8a5a2b" opacity={1 - op} /><path d={`M${x},800H${x + 400}L${x + 520},1000H${x - 120}Z`} fill="#ffe9b8" opacity={0.18 * op} /></>}<Person x={x + 200} y={i ? 800 : 690} s={i ? 2.2 : 2.4} c={i ? '#c9d6f2' : '#3a2a12'} /></g>; })}</Svg>
    <H T={l} a={0.3} size={72} x={380} w={480} y={60} color={C.gold}>MEROSXO‘R</H><H T={T} a={a - 1.2} size={72} x={1060} w={480} y={60} color={C.sky}>ODDIY ODAM</H></Cam></BG>;
};
