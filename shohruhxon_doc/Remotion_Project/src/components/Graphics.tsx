import React from 'react';
import {AbsoluteFill, Easing, Sequence, interpolate, random, spring, staticFile, OffthreadVideo, Img, useCurrentFrame, useVideoConfig} from 'remotion';
import {colors as c, fonts} from '../theme';
import {Footage, Photo} from './Media';
import mapData from '../map.json';
import sb from '../storyboard.json';

type P = Record<string, any> & {bgClip?: string};
const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const s2f = (s: number) => Math.round(s * 30);
/** spring that starts `at` seconds into the scene */
const useIn = (at = 0, damping = 200, stiffness = 100) => spring({frame: useCurrentFrame() - s2f(at), fps: 30, config: {damping, stiffness}});
const useT = (a: number, b: number, x = 0, y = 1) => interpolate(useCurrentFrame() / 30, [a, b], [x, y], {...clamp, easing: Easing.inOut(Easing.cubic)});

const T: React.CSSProperties = {fontFamily: fonts.title, fontWeight: 900, color: '#fff'};
const B: React.CSSProperties = {fontFamily: fonts.body, fontWeight: 600, color: c.paper};
const shadow = '0 6px 34px rgba(0,0,0,.65)';

const Bg: React.FC<{clip?: string; dim?: number; children?: React.ReactNode}> = ({clip, dim = 0.5, children}) => (
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #2a1a3f 0%, #0b0913 78%)', overflow: 'hidden'}}>
    {clip ? <Footage src={clip} fx="in" dim={dim} /> : null}
    <Dust />
    {children}
  </AbsoluteFill>
);
/** slow floating gold particles give the graphic scenes depth */
const Dust: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {Array.from({length: 26}, (_, i) => {
        const z = 0.4 + random(`z${i}`) * 1.2;
        const y = (random(`y${i}`) * 1200 - f * z * 1.1 + 2400) % 1200 - 60;
        return <div key={i} style={{position: 'absolute', left: random(`x${i}`) * 1920 + Math.sin(f / 40 + i) * 14 * z, top: y, width: 5 * z, height: 5 * z, borderRadius: 9, background: c.gold, opacity: 0.1 + 0.25 * random(`o${i}`), filter: z > 1.1 ? 'blur(2px)' : undefined}} />;
      })}
    </AbsoluteFill>
  );
};
const Mid: React.FC<{children: React.ReactNode; pb?: number}> = ({children, pb = 90}) => <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: pb}}>{children}</AbsoluteFill>;
/** masked line reveal */
const Rise: React.FC<{at?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({at = 0, children, style}) => (
  <div style={{overflow: 'hidden', padding: '0 12px 8px'}}><div style={{transform: `translateY(${(1 - useIn(at)) * 112}%)`, ...style}}>{children}</div></div>
);
const Rule: React.FC<{at?: number; w?: number; color?: string}> = ({at = 0, w = 260, color = c.gold}) => <div style={{height: 5, width: w * useIn(at), background: color, borderRadius: 3, margin: '14px 0'}} />;

/* ---------- full scenes ---------- */

const Title: React.FC<P> = ({bgClip}) => {
  const ls = useT(0, 5.5, 0, 12);
  return (
    <Bg clip={bgClip} dim={0.42}>
      <Mid>
        <Rise at={0.1} style={{...B, fontSize: 34, letterSpacing: 9, color: c.gold}}>XONANDA · AKTYOR</Rise>
        <Rise at={0.3} style={{...T, fontSize: 190, lineHeight: 1.05, letterSpacing: ls, textShadow: shadow}}>SHOHRUHXON</Rise>
        <Rule at={0.9} w={620} />
        <Rise at={1.1} style={{...B, fontSize: 44, letterSpacing: 2}}>Ko'pchilik bilmaydigan 10 ta fakt</Rise>
      </Mid>
    </Bg>
  );
};
/** stage name -> real name */
const NameCard: React.FC<P> = ({bgClip, at}) => {
  const strike = useT(at - 0.35, at, 0, 1);
  const w = ['SHOHRUX', 'ALISHEROVICH', "YO'LDOSHEV"];
  return (
    <Bg clip={bgClip} dim={0.6}>
      <Mid>
        <Rise at={0} style={{...B, fontSize: 32, letterSpacing: 8, color: c.gold}}>SAHNADAGI ISMI</Rise>
        <div style={{position: 'relative', opacity: 1 - 0.45 * strike}}>
          <Rise at={0.1} style={{...T, fontSize: 96, lineHeight: 1.1}}>SHOHRUHXON</Rise>
          <div style={{position: 'absolute', left: 0, top: 58, height: 10, borderRadius: 5, width: `${strike * 100}%`, background: c.red}} />
        </div>
        <Rise at={at} style={{...B, fontSize: 32, letterSpacing: 8, color: c.gold, marginTop: 26}}>ASL ISMI-SHARIFI</Rise>
        <div style={{display: 'flex', gap: 14}}>{w.map((x, i) => <Rise key={x} at={at + 0.1 + i * 0.28} style={{...T, fontSize: 80, lineHeight: 1.15, textShadow: shadow}}>{x}</Rise>)}</div>
      </Mid>
    </Bg>
  );
};
const Birth: React.FC<P> = ({bgClip, md, city}) => {
  const y = Math.round(interpolate(useCurrentFrame() / 30, [0.1, 1.3], [2006, 1985], {...clamp, easing: Easing.out(Easing.cubic)}));
  return (
    <Bg clip={bgClip} dim={0.5}>
      <Mid>
        <Rise at={0} style={{...B, fontSize: 38, letterSpacing: 10, color: c.gold}}>TUG'ILGAN SANASI</Rise>
        <div style={{...T, fontSize: 330, lineHeight: 1, letterSpacing: -6, textShadow: shadow}}>{y}</div>
        <Rule at={md - 0.2} w={420} />
        <div style={{display: 'flex', gap: 30}}><Rise at={md} style={{...T, fontWeight: 800, fontSize: 76, color: c.gold}}>29-MAY</Rise><Rise at={city} style={{...T, fontWeight: 800, fontSize: 76}}>TOSHKENT</Rise></div>
      </Mid>
    </Bg>
  );
};
const Node: React.FC<{at: number; x: number; y: number; w?: number; role: string; name: string; hot?: boolean}> = ({at, x, y, w = 440, role, name, hot}) => {
  const k = useIn(at, 15, 130);
  return (
    <div style={{position: 'absolute', left: x - w / 2, top: y, width: w, textAlign: 'center', padding: '22px 10px 26px', borderRadius: 20, background: hot ? c.gold : 'rgba(20,14,34,.88)', border: `3px solid ${c.gold}`, transform: `scale(${0.6 + 0.4 * k})`, opacity: Math.min(1, k * 1.5), boxShadow: shadow}}>
      <div style={{...B, fontSize: 27, letterSpacing: 3, color: hot ? '#4a3208' : c.gold}}>{role}</div>
      <div style={{...T, fontWeight: 800, fontSize: 42, lineHeight: 1.15, color: hot ? c.ink : '#fff'}}>{name}</div>
    </div>
  );
};
const Family: React.FC<P> = ({bgClip, t}) => {
  const [a, b, d, e, g] = t as number[];
  const L = (p: string, at: number) => <path d={p} stroke={c.gold} strokeWidth={5} fill="none" strokeDasharray={1400} strokeDashoffset={1400 * (1 - useIn(at))} />;
  return (
    <Bg clip={bgClip} dim={0.7}>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>{L('M620 290 H1300', b)}{L('M960 290 V560', d)}{L('M960 460 H400 V560', e)}{L('M960 460 H1520 V560', g)}</svg>
      <Node at={a} x={560} y={210} role="OTASI · AKTYOR" name="Alisher Yo'ldoshev" w={540} />
      <Node at={b} x={1360} y={210} role="ONASI · REJISSYOR, AKTRISA" name="Zebo Navro'zova" w={540} />
      <Node at={d} x={960} y={560} role="XONANDA · AKTYOR" name="Shohruhxon" hot />
      <Node at={e} x={400} y={560} role="UKASI" name="Shuhrat Yo'ldoshev" w={480} />
      <Node at={g} x={1520} y={560} role="UKASI · AKTYOR, XONANDA" name="Muhammad Ali Navro'zov" w={600} />
      <div style={{position: 'absolute', left: 0, width: 1920, top: 800, textAlign: 'center'}}><Rise at={0.1} style={{...T, fontSize: 60}}>SAN'ATKORLAR <span style={{color: c.gold}}>SULOLASI</span></Rise></div>
    </Bg>
  );
};
const Choice: React.FC<P> = ({bgClip, no, yes}) => {
  const n = useIn(no, 12, 150), y = useIn(yes, 12, 150);
  const box = (on: boolean, k: number, title: string): React.ReactNode => (
    <div style={{width: 700, height: 420, borderRadius: 28, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 16, background: 'rgba(16,11,28,.82)', border: `5px solid ${on ? c.green : c.red}`, opacity: on ? 0.35 + 0.65 * k : 1 - 0.4 * k, transform: `scale(${on ? 0.92 + 0.12 * k : 1 - 0.06 * k})`, boxShadow: shadow}}>
      <svg width={150} height={150} viewBox="0 0 100 100" style={{transform: `scale(${k})`}}><circle cx={50} cy={50} r={46} fill={on ? c.green : c.red} />{on ? <path d="M26 52 L44 70 L76 34" stroke="#fff" strokeWidth={11} fill="none" /> : <path d="M32 32 L68 68 M68 32 L32 68" stroke="#fff" strokeWidth={11} />}</svg>
      <div style={{...T, fontWeight: 800, fontSize: 52, textAlign: 'center', lineHeight: 1.15}}>{title.split('|').map((x) => <div key={x}>{x}</div>)}</div>
    </div>
  );
  return <Bg clip={bgClip} dim={0.62}><Mid><div style={{display: 'flex', gap: 70}}>{box(false, n, 'MUSIQA|KONSERVATORIYASI')}{box(true, y, 'AKTYORLIK|OLIYGOHI')}</div></Mid></Bg>;
};
/** two dates joined by a growing line */
const Span: React.FC<P> = ({bgClip, a, b, ya, yb, la, lb, head}) => {
  const p = useT(a + 0.4, b, 0, 1);
  const col = (at: number, y: string, l: string, hot?: boolean) => <div style={{width: 460, textAlign: 'center'}}><Rise at={at} style={{...T, fontSize: 170, lineHeight: 1, color: hot ? c.gold : '#fff'}}>{y}</Rise><Rise at={at + 0.2} style={{...B, fontSize: 40}}>{l}</Rise></div>;
  return (
    <Bg clip={bgClip} dim={0.6}><Mid>
      <Rise at={0} style={{...T, fontWeight: 800, fontSize: 50, marginBottom: 40, textAlign: 'center'}}>{head}</Rise>
      <div style={{display: 'flex', alignItems: 'center', gap: 20}}>{col(a, ya, la)}<div style={{width: 560, height: 10, borderRadius: 6, background: 'rgba(255,255,255,.18)', position: 'relative'}}><div style={{position: 'absolute', left: 0, top: 0, height: 10, borderRadius: 6, width: `${p * 100}%`, background: c.gold}} /><div style={{position: 'absolute', left: `calc(${p * 100}% - 18px)`, top: -13, width: 36, height: 36, borderRadius: 30, background: '#fff', boxShadow: `0 0 30px ${c.gold}`}} /></div>{col(b, yb, lb, true)}</div>
    </Mid></Bg>
  );
};
/** big counting figure */
const Big: React.FC<P> = ({bgClip, to, at = 0.2, dur = 1.6, plus, kicker, sub, unit}) => {
  const v = interpolate(useCurrentFrame() / 30, [at, at + dur], [0, to], {...clamp, easing: Easing.out(Easing.cubic)});
  const k = useIn(at + dur - 0.1, 10, 160);
  const txt = Math.round(v).toLocaleString('en-US').replace(/,/g, ' ');
  return (
    <Bg clip={bgClip} dim={0.62}><Mid>
      <Rise at={0} style={{...B, fontSize: 40, letterSpacing: 7, color: c.gold}}>{kicker}</Rise>
      <div style={{...T, fontSize: String(to).length > 7 ? 215 : 260, lineHeight: 1.1, whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums', transform: `scale(${1 + 0.05 * Math.sin(Math.PI * Math.min(1, k))})`, textShadow: shadow}}>{txt}{plus ? <span style={{color: c.gold}}>+</span> : null}{unit ? <span style={{color: c.gold, fontSize: 110}}> {unit}</span> : null}</div>
      <Rule at={at + 0.2} w={560} />
      <Rise at={at + 0.4} style={{...T, fontWeight: 800, fontSize: 52}}>{sub}</Rise>
    </Mid></Bg>
  );
};
/** real web page as a floating plate, with a marker highlight */
const Doc: React.FC<P> = ({img, w, h, hi, at = 0.7}) => {
  const {durationInFrames} = useVideoConfig();
  const f = useCurrentFrame();
  const p = f / durationInFrames, k = useIn(0, 18, 110), m = useT(at, at + 0.7);
  const s = Math.min(1500 / w, 800 / h);
  return (
    <Bg>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 40, perspective: 1800}}>
        <div style={{position: 'relative', width: w * s, height: h * s, borderRadius: 16, overflow: 'hidden', boxShadow: '0 40px 110px rgba(0,0,0,.7)', background: '#fff', opacity: Math.min(1, k * 1.5), transform: `translateY(${(1 - k) * 200}px) rotateY(${interpolate(p, [0, 1], [-7, 5])}deg) rotateX(3deg) scale(${1 + 0.09 * p})`}}>
          <Img src={staticFile(`img/${img}.jpg`)} style={{width: '100%', height: '100%'}} />
          {((hi || []) as number[][]).map((r, i) => <div key={i} style={{position: 'absolute', left: `${r[0]}%`, top: `${r[1]}%`, height: `${r[3]}%`, width: `${r[2] * Math.max(0, Math.min(1, m * (hi as any).length - i))}%`, background: 'rgba(255,205,40,.55)', mixBlendMode: 'multiply', borderRadius: 4}} />)}
        </div>
      </AbsoluteFill>
    </Bg>
  );
};
const Pic: React.FC<P> = ({name, fx = 'in'}) => <Photo name={name} fx={fx} />;
/** two sons, no faces: names and dates only */
const Sons: React.FC<P> = ({bgClip, a, b, a2, b2}) => {
  const card = (at: number, at2: number, n: string, name: string, d: string, pl: string) => {
    const k = useIn(at, 14, 120);
    return (
      <div style={{width: 720, borderRadius: 28, padding: '34px 30px 40px', textAlign: 'center', background: 'rgba(16,11,28,.84)', border: `3px solid ${c.gold}`, opacity: Math.min(1, k * 1.4), transform: `translateY(${(1 - k) * 140}px)`, boxShadow: shadow}}>
        <svg width={150} height={165} viewBox="0 0 100 112"><circle cx={50} cy={32} r={22} fill={c.gold} /><path d="M10 108 C10 74 30 62 50 62 C70 62 90 74 90 108 Z" fill={c.gold} opacity={0.85} /></svg>
        <div style={{...B, fontSize: 30, letterSpacing: 5, color: c.gold, marginTop: 8}}>{n}</div>
        <div style={{...T, fontSize: 58, lineHeight: 1.2}}>{name}</div>
        <Rise at={at2} style={{...T, fontWeight: 800, fontSize: 46, color: c.gold}}>{d}</Rise>
        <Rise at={at2 + 0.3} style={{...B, fontSize: 34}}>{pl}</Rise>
      </div>
    );
  };
  return <Bg clip={bgClip} dim={0.66}><Mid><div style={{display: 'flex', gap: 60}}>{card(a, a2, "TO'NG'ICH O'G'LI", 'Muhammad Yusuf', '2020-YIL SENTABR', "To'ng'ich farzand")}{b === undefined ? null : card(b, b2, "IKKINCHI O'G'LI", 'Baxtiyor', '12-YANVAR 2022', "Turkiyada tug'ilgan")}</div></Mid></Bg>;
};
const Letter: React.FC<P> = ({bgClip, lines}) => {
  const f = useCurrentFrame() / 30, k = useIn(0, 17, 110);
  return (
    <Bg clip={bgClip} dim={0.6}><Mid pb={60}>
      <div style={{width: 1240, padding: '64px 84px 72px', background: 'linear-gradient(160deg,#fbf4e3,#eadcbd)', borderRadius: 8, transform: `translateY(${(1 - k) * 220}px) rotate(${-1.6 + f * 0.12}deg)`, opacity: Math.min(1, k * 1.5), boxShadow: '0 40px 110px rgba(0,0,0,.65)'}}>
        <div style={{...B, fontSize: 30, letterSpacing: 5, color: '#9b6a1c', marginBottom: 20}}>SHOHRUHXONDAN TO'NG'ICH O'G'LIGA</div>
        {(lines as any[]).map((l, i) => { const n = Math.floor(interpolate(f, [l.t, l.t + l.x.length * 0.036], [0, l.x.length], clamp)); return <div key={i} style={{fontFamily: fonts.serif, fontWeight: 700, fontSize: 62, lineHeight: 1.32, color: '#2b2118', minHeight: 82}}>{l.x.slice(0, n)}</div>; })}
      </div>
    </Mid></Bg>
  );
};
const M = mapData as any;
const CA = ['Uzbekistan', 'Kazakhstan', 'Kyrgyzstan', 'Tajikistan', 'Turkmenistan'];
/** tour map: Tashkent -> Russian cities; or recognition across the region */
const Tour: React.FC<P> = ({stops, region}) => {
  const f = useCurrentFrame() / 30;
  const z = useT(0, region ? 5 : 9, 1.02, 1.12);
  const [tx, ty] = M.cities.toshkent;
  return (
    <Bg>
      <svg width={1920} height={1080} viewBox={`${960 - 960 / z} ${540 - 540 / z} ${1920 / z} ${1080 / z}`} style={{position: 'absolute'}}>
        {Object.keys(M.regions).map((n) => {
          const ca = CA.indexOf(n), ru = n === 'Russia';
          const at = region ? (ca >= 0 ? region[0] + ca * 0.18 : ru ? region[1] : 99) : ru || n === 'Uzbekistan' ? 0.2 : 99;
          const k = interpolate(f, [at, at + 0.5], [0, 1], clamp);
          return <g key={n}><path d={M.regions[n]} fill="#241a38" stroke="#5b4c78" strokeWidth={1.3} />{k ? <path d={M.regions[n]} fill={ru ? '#7d5bd0' : c.gold} opacity={k * (ru ? 0.5 : 0.72)} stroke="#fff" strokeWidth={1.4} /> : null}</g>;
        })}
        {((stops || []) as any[]).map((s) => {
          const [x, y] = M.cities[s.id], k = interpolate(f, [s.t - 0.35, s.t + 0.25], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
          const q = `M${tx} ${ty} Q${(tx + x) / 2} ${Math.min(ty, y) - 40} ${x} ${y}`;
          const pk = interpolate(f, [s.t + 0.1, s.t + 0.4], [0, 1], clamp);
          return k ? <g key={s.id}><path d={q} pathLength={1} stroke={c.gold} strokeWidth={5} fill="none" strokeDasharray="1" strokeDashoffset={1 - k} /><circle cx={x} cy={y} r={16 + ((f * 26) % 30)} fill="none" stroke="#fff" strokeWidth={2} opacity={pk * (1 - ((f * 26) % 30) / 30)} /><circle cx={x} cy={y} r={13 * pk} fill={c.red} stroke="#fff" strokeWidth={4} /></g> : null;
        })}
        {stops ? <circle cx={tx} cy={ty} r={13} fill={c.gold} stroke="#fff" strokeWidth={4} /> : null}
        {stops ? <text x={tx + 26} y={ty + 14} style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 38, fill: '#fff'}}>Toshkent</text> : null}
        {((stops || []) as any[]).map((s) => { const [x, y] = M.cities[s.id]; return <text key={s.id} x={x + (s.dx ?? 26)} y={y + (s.dy ?? 14)} textAnchor={s.anchor} opacity={interpolate(f, [s.t + 0.1, s.t + 0.4], [0, 1], clamp)} style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 46, fill: '#fff', paintOrder: 'stroke', stroke: '#0b0913', strokeWidth: 9}}>{s.n}</text>; })}
      </svg>
      <div style={{position: 'absolute', left: 80, bottom: 120}}><Rise at={0.1} style={{...T, fontSize: 68}}>{region ? 'MARKAZIY OSIYO VA ROSSIYA' : 'GASTROL SAFARLARI'}</Rise><Rise at={0.4} style={{...B, fontSize: 36, color: c.gold}}>{region ? "E'tirof chegara bilmaydi" : 'Toshkentdan Rossiya shaharlariga'}</Rise></div>
    </Bg>
  );
};
/** ranking plate */
const Top10: React.FC<P> = ({bgClip, y1, y2}) => {
  const k = useIn(0.2, 11, 120);
  return (
    <Bg clip={bgClip} dim={0.62}><Mid>
      <div style={{display: 'flex', gap: 40}}><Rise at={y1} style={{...T, fontSize: 84, color: c.gold}}>2018</Rise><Rise at={y2} style={{...T, fontSize: 84, color: c.gold}}>· 2021</Rise></div>
      <div style={{...T, fontSize: 300, lineHeight: 1.05, transform: `scale(${0.6 + 0.4 * k})`, opacity: Math.min(1, k * 1.4), textShadow: shadow}}>TOP-10</div>
      <Rule at={0.6} w={600} /><Rise at={0.8} style={{...T, fontWeight: 800, fontSize: 54}}>MARKAZIY OSIYO XONANDALARI</Rise>
    </Mid></Bg>
  );
};
const Medal: React.FC<P> = ({bgClip, y35}) => {
  const f = useCurrentFrame() / 30, k = useIn(0.1, 10, 110);
  return (
    <Bg clip={bgClip} dim={0.58}><Mid pb={70}>
      <div style={{position: 'relative', width: 300, height: 300, transform: `scale(${k}) rotateY(${Math.sin(f * 1.4) * 22}deg)`}}>
        <svg width={300} height={300} viewBox="0 0 100 100">{Array.from({length: 24}, (_, i) => <path key={i} d="M50 2 L53 20 L47 20 Z" fill={c.gold} transform={`rotate(${i * 15} 50 50)`} />)}<circle cx={50} cy={50} r={33} fill="#b87f22" stroke="#ffe5a8" strokeWidth={2} /><path d="M50 26 L57 42 L74 43.500 L61 55 L65 72 L50 63 L35 72 L39 55 L26 43.500 L43 42 Z" fill="#fff3d0" /></svg>
      </div>
      <Rise at={0.3} style={{...B, fontSize: 36, letterSpacing: 6, color: c.gold, marginTop: 14}}>2026-YIL AVGUST</Rise>
      <Rise at={y35} style={{...T, fontWeight: 800, fontSize: 46}}>MUSTAQILLIKNING 35 YILLIGI</Rise>
      <Rule at={y35 + 0.4} w={600} />
      <Rise at={y35 + 0.6} style={{...B, fontSize: 40}}>O'zbekiston Respublikasida</Rise>
      <Rise at={y35 + 0.8} style={{...T, fontSize: 92, lineHeight: 1.12, textShadow: shadow}}>XIZMAT KO'RSATGAN ARTIST</Rise>
    </Mid></Bg>
  );
};
const Chapter: React.FC<P> = ({bgClip, n, title}) => {
  const z = useT(0, 5, 1, 1.08);
  const k = useIn(0.05, 14, 120);
  return (
    <Bg clip={bgClip} dim={0.56}>
      <AbsoluteFill style={{transform: `scale(${z})`, flexDirection: 'row', alignItems: 'center', justifyContent: 'center', paddingBottom: 90, gap: 70}}>
        <div style={{position: 'relative', transform: `scale(${0.5 + 0.5 * k})`, opacity: Math.min(1, k * 1.4)}}>
          <div style={{...B, fontSize: 40, letterSpacing: 16, color: c.gold, textAlign: 'center', marginBottom: -34, paddingLeft: 16}}>FAKT</div>
          <div style={{...T, fontSize: n === 10 ? 400 : 440, lineHeight: 1.05, letterSpacing: -18, color: c.gold, textShadow: '0 10px 50px rgba(232,176,75,.35)', paddingRight: 20}}>{n}</div>
        </div>
        <div style={{width: 5, height: 330 * useIn(0.35), background: c.gold, borderRadius: 3}} />
        <div style={{maxWidth: 1120}}>
          {(title as string[]).map((l, i) => <Rise key={i} at={0.5 + i * 0.22} style={{...T, fontWeight: 800, fontSize: 78, whiteSpace: 'nowrap', lineHeight: 1.14, textShadow: shadow}}>{l}</Rise>)}
        </div>
      </AbsoluteFill>
    </Bg>
  );
};
const Ten: React.FC<P> = ({bgClip}) => (
  <Bg clip={bgClip} dim={0.62}>
    <Mid>
      <div style={{display: 'grid', gridTemplateColumns: 'repeat(5, 230px)', gap: 26, perspective: 1400}}>
        {Array.from({length: 10}, (_, i) => <TenCell key={i} i={i} />)}
      </div>
      <div style={{height: 34}} />
      <Rise at={1.6} style={{...T, fontWeight: 800, fontSize: 58, letterSpacing: 3}}>ENG QIZIQARLI <span style={{color: c.gold}}>10 TA FAKT</span></Rise>
    </Mid>
  </Bg>
);
const TenCell: React.FC<{i: number}> = ({i}) => {
  const k = useIn(0.15 + i * 0.12, 16, 120);
  return <div style={{height: 210, borderRadius: 18, background: 'linear-gradient(150deg, rgba(232,176,75,.26), rgba(10,12,18,.72))', border: `2px solid ${c.goldSoft}`, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `rotateY(${(1 - k) * 90}deg) translateY(${(1 - k) * 60}px)`, opacity: Math.min(1, k * 2), ...T, fontSize: 104}}>{i + 1}</div>;
};
const Year: React.FC<P> = ({bgClip, y, sub, at = 0.1}) => {
  const k = useIn(at, 13, 130);
  return (
    <Bg clip={bgClip} dim={0.42}>
      <Mid>
        <div style={{...T, fontSize: 360, lineHeight: 1, letterSpacing: useT(0, 4, -8, 10), transform: `scale(${1.35 - 0.35 * k})`, opacity: Math.min(1, k * 1.6), textShadow: shadow}}>{y}</div>
        <Rule at={at + 0.4} w={420} />
        <Rise at={at + 0.6} style={{...T, fontWeight: 800, fontSize: 58, color: c.gold}}>{sub}</Rise>
      </Mid>
    </Bg>
  );
};
const Split: React.FC<P> = ({a, b, la, lb}) => {
  const x = useT(0, 0.8, 100, 50);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill><OffthreadVideo muted src={staticFile(`clips/${a}.mp4`)} style={{position: 'absolute', left: -480 * (1 - (x - 50) / 50), width: 1920, height: 1080, filter: 'sepia(.35)'}} /></AbsoluteFill>
      <div style={{position: 'absolute', left: `${x}%`, top: 0, width: 960, height: 1080, overflow: 'hidden'}}><OffthreadVideo muted src={staticFile(`clips/${b}.mp4`)} style={{position: 'absolute', left: -480, width: 1920, height: 1080}} /></div>
      <div style={{position: 'absolute', left: `calc(${x}% - 4px)`, top: 0, width: 8, height: 1080, background: c.gold}} />
      <div style={{position: 'absolute', left: 60, top: 60, padding: '10px 26px', background: 'rgba(8,10,14,.7)', ...T, fontSize: 48}}>{la}</div>
      <div style={{position: 'absolute', right: 60, top: 60, padding: '10px 26px', background: 'rgba(8,10,14,.7)', ...T, fontSize: 48, color: c.gold}}>{lb}</div>
    </AbsoluteFill>
  );
};
const RECAP = ['San\'atkorlar sulolasi', 'Diplomli aktyor', '«Bo\'rilar» yulduzi', 'Afsonaviy duetlar', 'YouTube rekordlari', 'Shov-shuvli to\'y — 2016', 'Ikki o\'g\'il otasi', 'Markaziy Osiyo TOP-10', 'Paxta dalasidagi konsert', 'Xizmat ko\'rsatgan artist'];
const Recap: React.FC<P> = ({bgClip, ask}) => (
  <Bg clip={bgClip} dim={0.72}>
    <Mid pb={110}>
      {ask ? <Rise at={0} style={{...T, fontSize: 68, marginBottom: 14}}>QAYSI FAKT <span style={{color: c.gold}}>YANGILIK</span> BO'LDI?</Rise> : <Rise at={0} style={{...T, fontSize: 68, marginBottom: 14}}>10 TA FAKT</Rise>}
      <div style={{display: 'grid', gridTemplateColumns: '760px 760px', gridAutoFlow: 'column', gridTemplateRows: 'repeat(5, 118px)', gap: '14px 36px'}}>{RECAP.map((r, i) => <RecapRow key={r} i={i} r={r} ask={ask} />)}</div>
    </Mid>
  </Bg>
);
const RecapRow: React.FC<{i: number; r: string; ask?: boolean}> = ({i, r, ask}) => {
  const f = useCurrentFrame() / 30;
  const k = useIn(ask ? 0 : 0.1 + i * 0.16);
  const hot = ask && Math.floor(f * 5) % 10 === (i * 3) % 10;
  return <div style={{display: 'flex', alignItems: 'center', gap: 24, borderRadius: 16, padding: '0 26px', background: hot ? 'rgba(232,176,75,.9)' : 'rgba(14,18,28,.78)', border: '2px solid rgba(232,176,75,.45)', opacity: k, transform: `translateX(${(1 - k) * (i < 5 ? -90 : 90)}px)`}}><div style={{...T, fontSize: 58, width: 84, color: hot ? c.ink : c.gold}}>{i + 1}</div><div style={{...B, fontSize: 38, color: hot ? c.ink : '#fff'}}>{r}</div></div>;
};
const Comment: React.FC<P> = ({bgClip, text, head}) => {
  const f = useCurrentFrame() / 30;
  const k = useIn(0.05, 16, 120);
  const n = Math.floor(interpolate(f, [0.5, 0.5 + text.length * 0.045], [0, text.length], clamp));
  return (
    <Bg clip={bgClip} dim={0.55}>
      <Mid>
        <Rise at={0} style={{...T, fontSize: 66, marginBottom: 26}}>{head}</Rise>
        <div style={{width: 1180, borderRadius: 26, background: '#fff', padding: '34px 40px', display: 'flex', gap: 30, alignItems: 'center', transform: `translateY(${(1 - k) * 160}px)`, opacity: k, boxShadow: shadow}}>
          <div style={{width: 92, height: 92, borderRadius: 60, background: c.gold, flexShrink: 0}} />
          <div style={{flex: 1, borderBottom: '4px solid #111', paddingBottom: 12, ...B, color: '#111', fontWeight: 500, fontSize: 46, minHeight: 62}}>{text.slice(0, n)}<span style={{opacity: Math.floor(f * 3) % 2 ? 1 : 0}}>|</span></div>
        </div>
      </Mid>
    </Bg>
  );
};
const Subscribe: React.FC<P> = ({bgClip, like}) => {
  const f = useCurrentFrame() / 30;
  const on = f > 1.1, lk = f > like;
  const p1 = spring({frame: useCurrentFrame() - s2f(1.1), fps: 30, config: {damping: 9, stiffness: 180}});
  const p2 = spring({frame: useCurrentFrame() - s2f(like), fps: 30, config: {damping: 9, stiffness: 180}});
  return (
    <Bg clip={bgClip} dim={0.5}>
      <Mid><div style={{display: 'flex', gap: 60, alignItems: 'center'}}>
        <div style={{padding: '40px 74px', borderRadius: 90, background: on ? '#39414f' : '#e01f26', transform: `scale(${on ? 0.86 + 0.14 * p1 : 1})`, ...T, fontWeight: 800, fontSize: 74, boxShadow: shadow}}>{on ? "OBUNA BO'LDINGIZ ✓" : "OBUNA BO'LING"}</div>
        <div style={{transform: `scale(${lk ? 0.7 + 0.45 * p2 : 1}) rotate(${lk ? -12 * p2 : 0}deg)`}}>
          <svg width={210} height={210} viewBox="0 0 24 24"><path d="M2 21h4V9H2v12zM22 10a2 2 0 0 0-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1L13.200 1 6.600 7.600C6.200 8 6 8.500 6 9v10a2 2 0 0 0 2 2h9c.8 0 1.500-.5 1.800-1.200l3-7c.1-.3.2-.5.2-.8v-2z" fill={lk ? c.gold : '#fff'} /></svg>
        </div>
      </div></Mid>
    </Bg>
  );
};
const Credits: React.FC<P> = ({bgClip}) => {
  const list = (sb as any).credits as string[];
  const half = Math.ceil(list.length / 2);
  return (
    <Bg clip={bgClip} dim={0.86}>
      <AbsoluteFill style={{alignItems: 'center', paddingTop: 54}}>
        <Rise at={0.1} style={{...T, fontSize: 60}}>VIDEO MANBALARI <span style={{color: c.gold}}>· FOOTAGE SOURCES</span></Rise>
        <Rule at={0.3} w={520} />
        <div style={{display: 'flex', gap: 70, marginTop: 8}}>{[list.slice(0, half), list.slice(half)].map((col, j) => <div key={j} style={{width: 840}}>{col.map((x, i) => <Line key={x} i={i + j * 3} x={x} />)}</div>)}</div>
        <div style={{position: 'absolute', bottom: 34, ...B, fontWeight: 500, fontSize: 25, opacity: 0.85}}>Kadrlar huquqi egalariga tegishli · To'liq havolalar video tavsifida · Musiqa va grafika: original</div>
      </AbsoluteFill>
    </Bg>
  );
};
const Line: React.FC<{i: number; x: string}> = ({i, x}) => {
  const k = useIn(0.35 + i * 0.04);
  return <div style={{...B, fontWeight: 500, fontSize: 25, lineHeight: '38px', opacity: k, transform: `translateX(${(1 - k) * 30}px)`, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}><span style={{color: c.gold}}>▸ </span>{x}</div>;
};

export const GRAPHICS: Record<string, React.FC<P>> = {Title, Chapter, Ten, NameCard, Birth, Family, Choice, Span, Year, Big, Doc, Pic, Sons, Letter, Tour, Top10, Medal, Split, Recap, Comment, Subscribe, Credits};

/* ---------- overlays that ride on top of real footage ---------- */
const useFade = () => {
  const {durationInFrames} = useVideoConfig();
  return interpolate(useCurrentFrame(), [durationInFrames - 8, durationInFrames], [1, 0], clamp);
};
const Tag: React.FC<P> = ({kicker, text}) => {
  const k = useIn(0, 18, 170);
  return (
    <div style={{position: 'absolute', right: 80, bottom: 250, opacity: useFade() * k, transform: `translateX(${(1 - k) * 90}px)`, textAlign: 'right', padding: '18px 30px 22px 60px', background: 'linear-gradient(270deg, rgba(6,8,12,.86), rgba(6,8,12,.55) 70%, rgba(6,8,12,0))', borderRight: `6px solid ${c.gold}`}}>
      <div style={{...B, fontSize: 28, letterSpacing: 5, color: c.gold}}>{kicker}</div><div style={{...T, fontSize: 74, lineHeight: 1.1}}>{text}</div>
    </div>
  );
};
const Awards: React.FC<P> = ({items}) => (
  <div style={{position: 'absolute', right: 0, top: 0, width: 900, height: 1080, opacity: useFade(), background: 'linear-gradient(270deg, rgba(6,8,12,.92) 60%, rgba(6,8,12,0))', paddingLeft: 170, paddingTop: 150}}>
    {(items as any[]).map((it, i) => <Award key={i} {...it} />)}
  </div>
);
const Award: React.FC<{t: number; y: string; x: string}> = ({t, y, x}) => {
  const k = useIn(t, 18, 130);
  return <div style={{display: 'flex', alignItems: 'center', gap: 28, height: 138, opacity: k, transform: `translateX(${(1 - k) * 120}px)`}}><svg width={84} height={104} viewBox="0 0 84 104"><path d="M22 0 L42 44 L62 0 H74 L52 50 H32 L10 0Z" fill={c.blue} /><circle cx={42} cy={70} r={30} fill={c.gold} stroke="#fff" strokeWidth={3} /><path d="M42 52 l5.300 11.500 12.500 1.500 -9.200 8.600 2.400 12.400 -11 -6.200 -11 6.200 2.400 -12.400 -9.200 -8.600 12.500 -1.500z" fill="#fff" /></svg><div><div style={{...T, fontSize: 40, color: c.gold}}>{y}</div><div style={{...B, fontSize: 36, color: '#fff', width: 560, lineHeight: 1.15}}>{x}</div></div></div>;
};
const Badge: React.FC<P> = ({kicker, text, sub}) => {
  const k = useIn(0.05, 14, 130);
  return (
    <div style={{position: 'absolute', left: 80, top: 250, opacity: useFade() * Math.min(1, k * 1.4), transform: `scale(${0.8 + 0.2 * k})`, transformOrigin: '0 50%', padding: '30px 60px 34px 40px', background: 'rgba(6,8,12,.8)', borderRadius: 18, border: `3px solid ${c.gold}`, maxWidth: 900}}>
      <div style={{...B, fontSize: 34, letterSpacing: 4, color: c.gold}}>{kicker}</div><div style={{...T, fontSize: 84, lineHeight: 1.08}}>{text}</div>{sub ? <div style={{...B, fontSize: 34, marginTop: 10}}>{sub}</div> : null}
    </div>
  );
};
const Counter: React.FC<P> = ({n}) => (
  <div style={{position: 'absolute', right: 44, bottom: 34, opacity: useFade() * useIn(0.1), display: 'flex', alignItems: 'baseline', gap: 6, padding: '4px 16px', background: 'rgba(8,10,14,.6)', borderRadius: 4}}><span style={{...T, fontSize: 30, color: c.gold}}>{String(n).padStart(2, '0')}</span><span style={{...B, fontSize: 20, opacity: 0.85}}>/ 10</span></div>
);
export const OVERLAYS: Record<string, React.FC<P>> = {Tag, Awards, Badge, Counter};
