import React from 'react';
import {AbsoluteFill, Img, random, staticFile} from 'remotion';
import {geoMercator, geoPath} from 'd3-geo';
import geo from './data/geo.json';
import {At, Box, DIM, GOLD, INK, IVORY, ROSE, Rise, SANS, SERIF, Stage, WINE, back, env, fmt, inout, lin, out, p, shadow, w} from './lib';

const img = (n: string) => staticFile(`i/${n}`);
const L = -0.08; // scenes cut in a hair before the word
const big = (size: number, s: React.CSSProperties = {}): React.CSSProperties => ({fontFamily: SERIF, fontWeight: 900, fontSize: size, lineHeight: 1.04, color: IVORY, whiteSpace: 'nowrap', fontFeatureSettings: '"lnum" 1', ...s});
const small = (size: number, s: React.CSSProperties = {}): React.CSSProperties => ({fontFamily: SANS, fontWeight: 700, fontSize: size, lineHeight: 1.3, color: DIM, whiteSpace: 'nowrap', ...s});
const enter = (t: number, a: number, d = 0.35): React.CSSProperties => ({opacity: p(t, a, d)});

/* 0 — hero: name set between the stage and the cut-out singer (2.5D) */
const Hero = () => { const a = w(0, 'darhol') + L, b = w(1) + L; return (
  <At a={a} b={b} fi={0.01} fo={0.01}>{(t) => { const k = lin(t, a, b, 0, 1), e = p(t, a, 1.1); return (
    <AbsoluteFill style={{background: INK, overflow: 'hidden'}}>
      <Img src={img('ray24.jpg')} style={{position: 'absolute', width: 1920, height: 1080, transform: `scale(${1.12 + k * 0.05})`, filter: 'blur(7px) brightness(.5)'}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 120, textAlign: 'center', ...big(330, {letterSpacing: '-.02em'}), transform: `translateX(${(1 - e) * -500 - k * 30}px)`}}>RAYHON</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 455, textAlign: 'center', ...big(250, {letterSpacing: '-.01em', color: GOLD}), transform: `translateX(${(1 - e) * 500 + k * 30}px)`}}>G‘ANIYEVA</div>
      <Img src={img('ray24_cut.png')} style={{position: 'absolute', left: -10, width: 1920, height: 1080, transform: `translateY(${(1 - e) * 120 + 40}px) scale(${1.02 + k * 0.07})`, transformOrigin: '48% 60%', filter: 'drop-shadow(0 20px 60px rgba(0,0,0,.7))'}} />
    </AbsoluteFill>); }}</At>); };

/* 6 — film leader countdown into the ten facts */
const Leader = () => { const a = w(6) + L, b = w(7) + L; return (
  <At a={a} b={b} fi={0.01} fo={0.01}>{(t) => { const k = (t - a) / (b - a); return (
    <AbsoluteFill style={{background: '#d9ccb2'}}>
      <svg width={1920} height={1080}>
        <path d={`M960 540 L960 -700 A1240 1240 0 ${k > 0.5 ? 1 : 0} 1 ${960 + 1240 * Math.sin(k * 6.283)} ${540 - 1240 * Math.cos(k * 6.283)} Z`} fill="#b9a888" />
        <path d="M960 0V1080M0 540H1920" stroke="#1c1416" strokeWidth={4} />
        <circle cx={960} cy={540} r={430} fill="none" stroke="#1c1416" strokeWidth={7} /><circle cx={960} cy={540} r={385} fill="none" stroke="#1c1416" strokeWidth={4} />
      </svg>
      <div style={{position: 'absolute', left: 0, right: 0, top: 190, textAlign: 'center', ...big(500, {color: '#1c1416'}), transform: `scale(${0.8 + 0.2 * p(t, a, 0.35, back)})`}}>10</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 730, textAlign: 'center', ...big(92, {color: WINE}), ...enter(t, a + 0.2)}}>fakt</div>
    </AbsoluteFill>); }}</At>); };

/* 10 — calendar + map of Uzbekistan zooming to Tashkent */
const fc = geo as unknown as {features: {properties: {n: string}; geometry: unknown}[]};
const MapSvg: React.FC<{scale: number; center: [number, number]; at?: [number, number]; hi?: string[]; names?: [string, number, number][]; children?: (pr: (c: [number, number]) => [number, number]) => React.ReactNode}> = ({scale, center, at = [960, 540], hi = [], names = [], children}) => {
  const pr = geoMercator().scale(scale).center(center).translate(at); const path = geoPath(pr); const P = (c: [number, number]) => pr(c) as [number, number];
  return (
    <svg width={1920} height={1080} style={{position: 'absolute'}}>
      {fc.features.map((f) => { const on = hi.includes(f.properties.n); return <path key={f.properties.n} d={path(f as never) ?? ''} fill={on ? '#7a1a34' : '#35262c'} stroke={on ? GOLD : '#7a5a63'} strokeWidth={on ? 3 : 1.4} />; })}
      {names.map(([n, x, y]) => { const q = P([x, y]); return <text key={n} x={q[0]} y={q[1]} textAnchor="middle" fill="rgba(246,238,225,.42)" fontFamily="Manrope" fontWeight={700} fontSize={26}>{n}</text>; })}
      {children?.(P)}
    </svg>);
};
const Birth = () => { const a = w(10) + L, b = w(11) + L, y = w(10, '1978'), d = w(10, '16-sentabr'), c = w(10, 'Toshkent'); return (
  <At a={a} b={b} fi={0.25} fo={0.01}>{(t) => { const z = p(t, c - 0.35, 2.4, inout), yr = Math.round(lin(t, a, y + 0.5, 1955, 1978)); return (
    <AbsoluteFill style={{background: '#171013', overflow: 'hidden'}}>
      <MapSvg scale={3300 + 5200 * z + (t - a) * 50} center={[63.5 + 5.6 * z, 41.3]} at={[1230, 500]} hi={['Uzbekistan']} names={[['Qozog‘iston', 64.5, 44.8], ['Turkmaniston', 59.6, 39.3], ['Tojikiston', 70.6, 38.6], ['Qirg‘iziston', 74.2, 41.5], ['O‘zbekiston', 63.6, 41.9]]}>{(P) => { const q = P([69.24, 41.3]), k = p(t, c, 0.5, back); return (
        <g opacity={p(t, c, 0.2)}>
          {[0, 1].map((i) => { const r = ((t - c) * 0.8 + i * 0.5) % 1; return <circle key={i} cx={q[0]} cy={q[1]} r={20 + r * 120} fill="none" stroke={GOLD} strokeWidth={4} opacity={1 - r} />; })}
          <circle cx={q[0]} cy={q[1]} r={17 * k} fill={GOLD} /><text x={q[0] - 46} y={q[1] - 34} textAnchor="end" fill={IVORY} fontFamily="Playfair Display" fontWeight={900} fontSize={84 * k}>Toshkent</text>
        </g>); }}</MapSvg>
      <AbsoluteFill style={{background: 'linear-gradient(90deg, #171013 16%, rgba(23,16,19,.75) 34%, transparent 52%)'}} />
      <Box x={150} y={200} s={{width: 520, height: 580, background: IVORY, borderRadius: 10, boxShadow: '0 40px 90px rgba(0,0,0,.6)', transform: `perspective(1400px) rotateY(12deg) translateY(${(1 - p(t, a, 0.7)) * 700}px)`}}>
        <div style={{background: ROSE, height: 128, borderRadius: '10px 10px 0 0', textAlign: 'center', ...big(80, {lineHeight: '122px'})}}>{yr}</div>
        <div style={{textAlign: 'center', marginTop: 24, ...big(300, {color: INK, lineHeight: 1}), opacity: 0.12 + 0.88 * p(t, d, 0.25), transform: `scale(${1.25 - 0.25 * p(t, d, 0.35)})`}}>{t < d ? 1 + Math.floor((t - a) * 14) % 29 : 16}</div>
        <div style={{textAlign: 'center', marginTop: -2, ...small(52, {color: WINE, fontWeight: 800}), ...enter(t, d + 0.1)}}>sentabr</div>
      </Box>
    </AbsoluteFill>); }}</At>); };

/* 11 — Nabi G‘aniyev: two authentic photographs, separated in depth */
const Nabi = () => { const a = w(11, 'afsonaviy') + L, b = w(12) + L, n = w(11, 'Nabi'), g = w(11, 'nabirasi'); return (
  <At a={a} b={b} fi={0.3} fo={0.01}>{(t) => { const k = lin(t, a, b, 0, 1); return (
    <AbsoluteFill><Stage t={t} hue="#3a2a22" />
      <Box x={170 + k * 26} y={92} s={{padding: 16, background: '#f0e6d2', transform: `rotate(${-3 + k}deg)`, boxShadow: '0 40px 90px rgba(0,0,0,.65)'}}><Img src={img('nabi.jpg')} style={{height: 700, display: 'block', filter: 'sepia(.35)'}} /></Box>
      <Img src={img('nabifull_cut.png')} style={{position: 'absolute', left: 1330 - k * 46, top: 60, height: 960, filter: 'sepia(.3) drop-shadow(0 30px 50px rgba(0,0,0,.7))', opacity: p(t, a + 0.25, 0.5)}} />
      <Box x={960} y={230} s={{opacity: 1}}><Rise t={t} at={n - 0.15}><div style={big(108)}>Nabi</div></Rise><Rise t={t} at={n}><div style={big(108, {color: GOLD})}>G‘aniyev</div></Rise>
        <div style={{...small(34, {marginTop: 14}), ...enter(t, n + 0.35)}}>afsonaviy kinorejissyor</div>
        <div style={{...small(34, {marginTop: 26, color: INK, background: GOLD, display: 'inline-block', padding: '8px 20px', fontWeight: 800}), ...enter(t, g, 0.25)}}>Otabek — uning nabirasi</div></Box>
    </AbsoluteFill>); }}</At>); };

/* 13 — family tree grown along a strip of film */
const Tree = () => { const a = w(13) + L, b = w(14) + L, c = [w(13) + 0.2, w(13, 'oddiy') + 0.3, w(13, 'boshli'), w(13, 'sulolaning')]; 
  const N: [string, string, string, number, number, number, string][] = [['nabi.jpg', 'Nabi G‘aniyev', 'kinorejissyor', 120, 90, c[0], '50% 20%'], ['otabek.jpg', 'Otabek G‘aniyev', 'aktyor', 640, 90, c[1], '40% 20%'], ['tamara.jpg', 'Tamara Shokirova', 'aktrisa', 640, 520, c[2], '50% 10%']];
  return (
  <At a={a} b={b} fi={0.3} fo={0.01}>{(t) => { const pan = lin(t, a, b, 0, -46), l1 = p(t, c[1] - 0.3, 0.6, inout), l2 = p(t, c[3] - 0.35, 0.7, inout), r = p(t, c[3], 0.6, back); return (
    <AbsoluteFill><Stage t={t} />
      <AbsoluteFill style={{transform: `translateX(${pan}px)`}}>
        <svg width={1920} height={1080} style={{position: 'absolute'}} fill="none" stroke={GOLD} strokeWidth={5}>
          <path d="M420 240H640" strokeDasharray="14 12" opacity={l1} />
          <path d="M940 240 C1120 240 1080 440 1240 440" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - l2} /><path d="M940 670 C1120 670 1080 470 1240 470" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - l2} />
        </svg>
        <div style={{position: 'absolute', left: 455, top: 180, ...small(26, {color: GOLD}), opacity: l1}}>nabirasi</div>
        {N.map(([f, n, s, x, y, at, pos]) => { const e = p(t, at - 0.1, 0.6); return (
          <Box key={n} x={x} y={y} s={{width: 300, transform: `translateY(${(1 - e) * 90}px)`, opacity: e}}>
            <div style={{height: 300, overflow: 'hidden', border: `4px solid ${GOLD}`, background: '#000'}}><Img src={img(f)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, transform: `scale(${1.05 + (t - at) * 0.02})`}} /></div>
            <div style={{marginTop: 10, ...big(34, {fontWeight: 700})}}>{n}</div><div style={small(24)}>{s}</div>
          </Box>); })}
        <Box x={1250} y={170} s={{width: 540, opacity: p(t, c[3], 0.25), transform: `scale(${0.8 + 0.2 * r})`}}>
          <div style={{height: 560, overflow: 'hidden', border: `7px solid ${ROSE}`, boxShadow: '0 0 110px rgba(209,47,75,.5)'}}><Img src={img('rayblue.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '37% 0'}} /></div>
          <div style={{marginTop: 12, ...big(62)}}>Rayhon G‘aniyeva</div>
        </Box>
      </AbsoluteFill>
    </AbsoluteFill>); }}</At>); };

/* 26 — the real 2001 cassette sleeve, turning; then the year rolls to 2002 */
const Cassette = () => { const a = w(26) + L, b = w(26, '2002') + L, s = w(26, 'Sensiz'), y = w(26, 'oradan'); return (
  <At a={a} b={b} fi={0.2} fo={0.01}>{(t) => { const k = p(t, a, 1.2), r = p(t, y, 1.2, inout); return (
    <AbsoluteFill><Stage t={t} hue="#4a1530" />
      <div style={{position: 'absolute', left: 180, top: 150, height: 300, overflow: 'hidden'}}><div style={{transform: `translateY(${-300 * r}px)`}}>{['2001', '2002'].map((q) => <div key={q} style={big(290, {height: 300, lineHeight: '280px', color: q === '2002' ? GOLD : IVORY})}>{q}</div>)}</div></div>
      <Box x={190} y={490}><Rise t={t} at={s - 0.1}><div style={big(118, {fontFamily: SERIF, color: GOLD})}>«Sensiz»</div></Rise><div style={{...small(36, {marginTop: 8}), ...enter(t, s + 0.2)}}>ilk studiyaviy albom</div></Box>
      <div style={{position: 'absolute', left: 1130, top: 70, perspective: 1500}}>
        <div style={{transform: `rotateY(${-150 * (1 - k) - 20 + (t - a) * 9}deg) rotateX(5deg)`, transformStyle: 'preserve-3d', display: 'flex'}}>
          <Img src={img('al_sensiz.jpg')} style={{height: 780, boxShadow: '0 50px 120px rgba(0,0,0,.75)', borderRadius: 6}} />
        </div>
      </div>
    </AbsoluteFill>); }}</At>); };

/* 30 — the film's own end credits as evidence */
const Credits = () => { const a = w(30) + L, b = w(31) + L, q1 = w(30, 'ssenariy'), q2 = w(30, 'bosh', 0); return (
  <At a={a} b={b} fi={0.25} fo={0.01}>{(t) => { const m = p(t, q2 - 0.35, 0.9, inout), z = 1.5 + 0.03 * (t - a); const cy = 500 + (239 - 500) * m;
    const mark = (y: number, h: number, at: number) => { const e = p(t, at, 0.45, inout); return <div style={{position: 'absolute', left: 425, top: y, height: h, width: 430 * e, border: `3px solid ${GOLD}`, background: 'rgba(224,183,104,.16)', opacity: e ? 1 : 0}} />; };
    return (
    <AbsoluteFill style={{background: '#060405', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 1210 - 640, top: 450 - 360, width: 1280, height: 720, transform: `scale(${z * 1.12}) translateY(${360 - cy}px)`}}>
        <Img src={img('cred.png')} style={{width: 1280, height: 720}} />{mark(562, 38, q1 + 0.1)}{mark(201, 80, q2 + 0.05)}
      </div>
      <AbsoluteFill style={{background: 'linear-gradient(90deg,#060405 24%, transparent 48%), linear-gradient(0deg,#060405 19%, transparent 30%)'}} />
      <Box x={120} y={230}><Rise t={t} at={a + 0.15}><div style={big(96)}>Rayhon</div></Rise>
        {([['g‘oya', w(30, 'g‘oya')], ['ssenariy', q1], ['bosh prodyuser', q2]] as [string, number][]).map(([n, at]) => <div key={n} style={{display: 'flex', alignItems: 'center', gap: 20, marginTop: 26, transform: `translateX(${(1 - p(t, at)) * -40}px)`, ...enter(t, at)}}><div style={{width: 46, height: 5, background: GOLD}} /><div style={small(46, {color: IVORY, fontWeight: 800})}>{n}</div></div>)}
      </Box>
    </AbsoluteFill>); }}</At>); };

/* 34 — fifteen-plus records fanning out */
const Vinyl: React.FC<{size: number; rot: number; c: string}> = ({size, rot, c}) => (
  <svg width={size} height={size} viewBox="0 0 200 200" style={{transform: `rotate(${rot}deg)`, display: 'block'}}><circle cx={100} cy={100} r={99} fill="#191215" stroke="#7d656d" /><g fill="none" stroke="#4a393f" strokeWidth={0.9}>{[92, 85, 78, 71, 64, 57, 50].map((r) => <circle key={r} cx={100} cy={100} r={r} />)}</g><path d="M100 100L60 12A97 97 0 0 1 92 4Z" fill="rgba(255,255,255,.09)" /><path d="M100 100L140 188A97 97 0 0 1 108 196Z" fill="rgba(255,255,255,.07)" /><circle cx={100} cy={100} r={33} fill={c} /><circle cx={100} cy={100} r={4} fill="#000" /><path d="M78 92h44M84 108h32" stroke="rgba(0,0,0,.4)" strokeWidth={3} /></svg>);
const Discs = () => { const a = w(34) + L, b = w(35) + L, n = w(34, '15'); return (
  <At a={a} b={b} fi={0.25} fo={0.01}>{(t) => { const k = p(t, n - 0.7, 1.1, inout), num = Math.round(lin(t, n - 0.7, n + 0.3, 0, 15)); return (
    <AbsoluteFill><Stage t={t} />
      {Array.from({length: 15}).map((_, i) => { const u = (i - 7) / 7; return <div key={i} style={{position: 'absolute', left: 960 - 210 + u * 800 * k, top: 300 + Math.abs(u) ** 2 * 170 * k - 100, zIndex: 20 - Math.abs(i - 7), filter: 'drop-shadow(0 18px 30px rgba(0,0,0,.6))', opacity: p(t, a + i * 0.02, 0.3)}}><Vinyl size={420 - Math.abs(u) * 130} rot={t * 70 + i * 24} c={[ROSE, GOLD, '#8c3b57', '#c9b79a'][i % 4]} /></div>; })}
      <div style={{position: 'absolute', zIndex: 40, left: 0, right: 0, top: 240, textAlign: 'center', ...big(340, {textShadow: '0 0 60px rgba(0,0,0,.9), 0 10px 40px rgba(0,0,0,.9)'}), opacity: p(t, n - 0.75, 0.25)}}>{num}<span style={{color: GOLD, opacity: p(t, n + 0.3, 0.2)}}>+</span></div>
      <div style={{position: 'absolute', zIndex: 40, left: 0, right: 0, top: 660, textAlign: 'center', ...small(44, {color: IVORY, fontWeight: 800, textShadow: shadow}), ...enter(t, w(34, 'studiyaviy'))}}>studiyaviy albom</div>
    </AbsoluteFill>); }}</At>); };

/* 35 — gallery walk: each sleeve reaches the middle on the word that names it */
const ALB: [string, string, string, string?][] = [['Sensiz', 'al_sensiz', '«Sensiz»', '2001 · albom muqovasi'], ['Baxtli', 'al_baxtli', '«Baxtli bo‘laman»', '2002 · albom muqovasi'], ['Sevgilim', 'al_sevgilim', '«Sevgilim»', 'albom muqovasi'], ['Faqat', 'al_faqat', '«Faqat muhabbat»', '2005 · konsert dasturi afishasi'], ['Sog‘indim', 'al_sogindim', '«Sog‘indim»', 'klipdan kadr'], ['Doimo', 'al_doimo', '«Doimo»', 'klipdan kadr'], ['Izlama', 'al_izlama', '«Izlama»', 'klipdan kadr'], ['Javob', 'al_javob', '«Javob ber»', 'klip muqovasi'], ['Tomchi', 'al_tomchi', '«Tomchi»', 'klip muqovasi'], ['Mayli', 'al_mayli', '«Mayli manda»', '2020 · albom muqovasi']];
const Wall = () => { const a = w(35) + L, b = w(36) + L; const at = ALB.map((x) => w(35, x[0])); const X = [0]; for (let i = 1; i < 10; i++) X.push(X[i - 1] + 820); const end = w(35, 'kabi'); return (
  <At a={a} b={b} fi={0.25} fo={0.01}>{(t) => {
    let cam = 0; for (let i = 1; i < 10; i++) cam += 820 * p(t, at[i] - 0.28, 0.55, inout);
    const zo = p(t, end - 0.1, 1.3, inout); const act = at.filter((q) => q - 0.05 <= t).length - 1;
    return (
    <AbsoluteFill style={{overflow: 'hidden'}}><Stage t={t} hue="#43101f" />
      <div style={{position: 'absolute', left: 0, right: 0, top: 742, height: 338, background: 'linear-gradient(180deg, #2a1218, #0d0a0c)'}} />
      <div style={{position: 'absolute', left: 960, top: 420, transform: `scale(${1 - 0.6 * zo}) translateX(${-cam * (1 - zo) - (4700 - Math.max(0, t - end) * 520) * zo}px)`}}>
        {ALB.map(([k, f, n, s], i) => { const on = i === act ? p(t, at[i] - 0.05, 0.35) : i < act ? 0.4 : 0.15; const sel = zo > 0.02 ? Math.max(on, zo) : on; return (
          <div key={k} style={{position: 'absolute', left: X[i] - 360, top: -270, width: 720, height: 540, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.86 + 0.16 * sel})`, filter: `brightness(${0.4 + 0.6 * sel})`}}>
            <div style={{position: 'absolute', top: -330, left: 160, width: 400, height: 900, background: 'linear-gradient(180deg, rgba(255,226,170,.2), transparent 75%)', clipPath: 'polygon(38% 0,62% 0,118% 100%,-18% 100%)', opacity: sel}} />
            <Img src={img(f + '.jpg')} style={{maxWidth: 720, maxHeight: 540, border: '12px solid #efe4cf', boxShadow: '0 36px 80px rgba(0,0,0,.7)'}} />
          </div>); })}
      </div>
      {ALB.map(([k, , n, s], i) => i === act && zo < 0.05 ? <div key={k} style={{position: 'absolute', left: 0, right: 0, top: 722, textAlign: 'center'}}><Rise t={t} at={at[i] - 0.1} d={0.4}><div style={big(76)}>{n}</div></Rise><div style={small(24, {marginTop: 2})}>{s}</div></div> : null)}
      <div style={{position: 'absolute', left: 0, right: 0, top: 590, textAlign: 'center', ...big(88, {color: GOLD}), opacity: p(t, end + 0.7, 0.4)}}>har yili — yangi sevimli qo‘shiq</div>
    </AbsoluteFill>); }}</At>); };

/* 36 — wall of her real video covers, each with a running play bar */
const Tube = () => { const a = w(36) + L, b = w(37) + L, m = w(36, 'millionlab'); return (
  <At a={a} b={b} fi={0.25} fo={0.01}>{(t) => { const k = lin(t, a, b, 0, 1); return (
    <AbsoluteFill style={{background: INK, overflow: 'hidden', perspective: 1500}}>
      <div style={{position: 'absolute', left: -260, top: -150, width: 2500, transform: `rotateX(24deg) rotateZ(-7deg) translate(${-k * 170}px, ${40 - k * 130}px) scale(1.05)`, display: 'grid', gridTemplateColumns: 'repeat(5, 480px)', gap: 24}}>
        {Array.from({length: 20}).map((_, i) => { const v = (random('v' + i) * 0.4 + (t - a) * 0.11) % 1; return (
          <div key={i} style={{position: 'relative', height: 270, borderRadius: 14, overflow: 'hidden', transform: `scale(${0.7 + 0.3 * p(t, a + random('d' + i) * 0.5, 0.5, back)})`}}>
            <Img src={img(`w${i % 15}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
            <div style={{position: 'absolute', left: 0, bottom: 0, height: 8, width: '100%', background: 'rgba(255,255,255,.35)'}}><div style={{width: `${v * 100}%`, height: 8, background: ROSE}} /></div>
          </div>); })}
      </div>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse 60% 50% at 50% 45%, rgba(13,10,12,.86), rgba(13,10,12,.35))', opacity: p(t, m - 0.5, 0.5)}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 320, textAlign: 'center'}}><Rise t={t} at={m - 0.1}><div style={big(190)}>millionlab</div></Rise><div style={{...small(48, {color: GOLD, fontWeight: 800}), ...enter(t, w(36, 'marta'))}}>marta tomosha qilinmoqda</div></div>
    </AbsoluteFill>); }}</At>); };

/* 54 — real headlines, in the order they were published */
const NEWS: [string, string, string][] = [['daryo.uz', '09.01.2015', 'Xonanda Rayhon turmush o‘rtog‘i bilan ajrashayotganini tasdiqladi'], ['daryo.uz', '30.04.2015', 'Rayhon va Yigitali munosabatlari tiklangani xabar qilindi'], ['daryo.uz', '10.05.2016', 'Yigitali: «Rayhonga uylanib, yoshlik qilgandirman...»']];
const News = () => { const a = w(54) + L, b = w(55) + L, h = w(54, 'eng'); return (
  <At a={a} b={b} fi={0.3} fo={0.01}>{(t) => (
    <AbsoluteFill><Stage t={t} hue="#26262e" />
      {NEWS.map(([s, d, n], i) => { const at = a + 0.15 + i * 1.15, e = p(t, at, 0.6); return (
        <Box key={d} x={110 + i * 150} y={190 + i * 215} s={{width: 1370, padding: '26px 40px 30px', background: '#f4efe4', transform: `translateX(${(1 - e) * (i % 2 ? 900 : -900)}px) rotate(${[-2, 1.4, -1][i]}deg)`, opacity: Math.min(1, e * 2), boxShadow: '0 30px 70px rgba(0,0,0,.6)'}}>
          <div style={{display: 'flex', justifyContent: 'space-between', borderBottom: '2px solid #1c1416', paddingBottom: 8}}><span style={small(27, {color: WINE, fontWeight: 800})}>{s}</span><span style={small(27, {color: '#5b5048'})}>{d}</span></div>
          <div style={{marginTop: 14, ...big(39, {color: '#1c1416', whiteSpace: 'nowrap', fontWeight: 700, lineHeight: 1.16})}}>{n}</div>
        </Box>); })}
      <div style={{position: 'absolute', right: 110, top: 50, textAlign: 'right', opacity: p(t, h, 0.3)}}><div style={big(72, {color: GOLD})}>eng ko‘p muhokama</div></div>
    </AbsoluteFill>)}</At>); };

/* 58 — one family: 2 + 1 + 2 = 5 */
const Kid: React.FC<{g: boolean; c: string}> = ({g, c}) => (
  <svg width={170} height={300} viewBox="0 0 170 300"><circle cx={85} cy={56} r={40} fill={c} />{g ? <><path d="M42 48c-26 30-14 62-8 70M128 48c26 30 14 62 8 70" stroke={c} strokeWidth={13} fill="none" strokeLinecap="round" /><path d="M85 106c-28 0-36 18-40 40L22 222h126l-23-76c-4-22-12-40-40-40Z" fill={c} /></> : <path d="M85 106c-32 0-44 18-44 44v72h88v-72c0-26-12-44-44-44Z" fill={c} />}<path d="M64 218v70M106 218v70" stroke={c} strokeWidth={24} strokeLinecap="round" /></svg>);
const Five = () => { const a = w(58) + L, b = w(58, 'xonanda') + L; const g = w(58, 'qizi'), o = w(58, 'bir'), e = w(58, 'egizak'), z = w(58, 'bois', -0.55);
  const K: [boolean, string, number][] = [[true, '#e58fa0', g - 0.25], [true, '#e58fa0', g - 0.05], [false, '#e58fa0', o + 0.1], [false, GOLD, e], [false, GOLD, e + 0.2]];
  return (
  <At a={a} b={b} fi={0.3} fo={0.01}>{(t) => { const m = p(t, z, 0.7, inout); return (
    <AbsoluteFill><Stage t={t} />
      {K.map(([gi, c, at], i) => { const x0 = [230, 430, 630, 1160, 1380][i], x1 = 430 + i * 215; return <Box key={i} x={x0 + (x1 - x0) * m} y={250} s={{transform: `translateY(${(1 - p(t, at, 0.5, back)) * 160}px)`, opacity: p(t, at, 0.2)}}><Kid g={gi} c={c} /></Box>; })}
      <div style={{position: 'absolute', left: 230, top: 130, opacity: (1 - m) * p(t, a + 0.1, 0.3)}}><div style={big(52, {color: '#e58fa0'})}>Farhod Alimov</div></div><div style={{position: 'absolute', left: 230, top: 590, ...small(36, {color: IVORY}), opacity: (1 - m) * p(t, o, 0.3)}}>2 qiz va 1 o‘g‘il</div>
      <div style={{position: 'absolute', left: 1160, top: 130, opacity: (1 - m) * p(t, w(58, 'Rayhonning'), 0.3)}}><div style={big(52, {color: GOLD})}>Rayhon</div></div><div style={{position: 'absolute', left: 1160, top: 590, ...small(36, {color: IVORY}), opacity: (1 - m) * p(t, e + 0.2, 0.3)}}>egizak o‘g‘illar</div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 590, textAlign: 'center', ...big(120), opacity: m, transform: `scale(${0.7 + 0.3 * m})`}}>2 + 1 + 2 = <span style={{color: GOLD}}>5</span></div>
    </AbsoluteFill>); }}</At>); };

/* 61 — which of the ten? */
export const TEN: [string, string][] = [['nabi.jpg', 'Sulola'], ['kid.jpg', '2 yoshda kinoda'], ['t3.jpg', 'Ingliz tili filologi'], ['ray02.jpg', '«Baxtli bo‘laman»'], ['cred2.jpg', '«Kechir»'], ['al_javob.jpg', '15+ albom'], ['tamara.jpg', 'Onasi va singlisi'], ['t8.jpg', '27 yoshda unvon'], ['t9.jpg', 'To‘y va ajrashish'], ['far1.jpg', 'Katta oila va Umra']];
const Quiz = () => { const a = w(61) + L, b = w(62) + L; return (
  <At a={a} b={b} fi={0.3} fo={0.01}>{(t) => { const sel = Math.floor((t - a) * 5.2) % 10; return (
    <AbsoluteFill><Stage t={t} />
      <div style={{position: 'absolute', left: 0, right: 0, top: 70, textAlign: 'center'}}><Rise t={t} at={a + 0.1}><div style={big(92)}>Qaysi biri <span style={{color: GOLD}}>yangilik</span> bo‘ldi?</div></Rise></div>
      {TEN.map(([f, n], i) => { const e = p(t, a + 0.1 + i * 0.05, 0.5, back), on = i === sel; return (
        <Box key={i} x={130 + (i % 5) * 338} y={240 + Math.floor(i / 5) * 300} s={{width: 312, height: 270, overflow: 'hidden', opacity: Math.min(1, e), transform: `scale(${(on ? 1.07 : 1) * e})`, border: `4px solid ${on ? GOLD : 'rgba(246,238,225,.25)'}`, zIndex: on ? 3 : 1, background: '#000'}}>
          <Img src={img(f)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 18%', opacity: on ? 1 : 0.55}} /><div style={{position: 'absolute', inset: 0, background: 'linear-gradient(0deg, rgba(0,0,0,.88), transparent 60%)'}} />
          <div style={{position: 'absolute', left: 14, bottom: 42, ...big(50, {color: GOLD})}}>{i + 1}</div><div style={{position: 'absolute', left: 14, bottom: 12, ...small(23, {color: IVORY})}}>{n}</div>
        </Box>); })}
    </AbsoluteFill>); }}</At>); };

export const Scenes: React.FC = () => <><Hero /><Leader /><Birth /><Nabi /><Tree /><Cassette /><Credits /><Discs /><Wall /><Tube /><News /><Five /><Quiz /></>;
/** credits for stills used inside graphic scenes */
export const SCENE_SRC = [
  {a: w(0, 'darhol') + L, b: w(1) + L, l: 'RizaNovaUZ / YouTube · Rayhon SHOW 2024'}, {a: w(6) + L, b: w(7) + L, l: 'Grafika'}, {a: w(10) + L, b: w(11) + L, l: 'Grafika · xarita: Natural Earth'},
  {a: w(11, 'afsonaviy') + L, b: w(12) + L, l: 'UZBEK TV / YouTube · «Millat fidoyilari»'}, {a: w(13) + L, b: w(14) + L, l: 'UZBEK TV, Zohirshox Ganiev, RayhonVevo, RizaNovaUZ · YouTube'},
  {a: w(26) + L, b: w(26, '2002') + L, l: 'Jasurbek Ruziyev Retro Urgut / YouTube · albom muqovasi, 2001'}, {a: w(34) + L, b: w(35) + L, l: 'Grafika'}, {a: w(35) + L, b: w(36) + L, l: 'Rayhon Ganieva, RizaNovaUZ · YouTube (rasmiy muqova va kliplar)'},
  {a: w(36) + L, b: w(37) + L, l: 'Rayhon Ganieva, RizaNovaUZ · YouTube (klip muqovalari)'}, {a: w(54) + L, b: w(55) + L, l: 'daryo.uz sarlavhalari · grafika'}, {a: w(58) + L, b: w(58, 'xonanda') + L, l: 'Grafika'}, {a: w(61) + L, b: w(62) + L, l: 'ushbu videodagi kadrlar'},
];
export {MapSvg, big, small, env, fmt, img};
