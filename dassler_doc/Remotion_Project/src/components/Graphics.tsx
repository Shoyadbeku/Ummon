import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {colors as c, fonts} from '../theme';
import {Footage, useCamera} from './Media';
import mapData from '../map.json';
import sb from '../storyboard.json';

type P = Record<string, any> & {bgClip?: string};
const clamp = {extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const};
const img = (n: string) => staticFile(`img/${n}.jpg`);
const useIn = (delay = 0, damping = 200) => {
  const frame = useCurrentFrame();
  return spring({frame: frame - delay, fps: 30, config: {damping}});
};
const useT = (a: number, b: number, x = 0, y = 1, e = Easing.inOut(Easing.cubic)) => interpolate(useCurrentFrame(), [a, b], [x, y], {...clamp, easing: e});

const Bg: React.FC<{clip?: string; dim?: number; children?: React.ReactNode}> = ({clip, dim = 0.5, children}) => (
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #1d222e 0%, #0a0c11 75%)', overflow: 'hidden'}}>
    {clip ? <Footage src={clip} fx="in" dim={dim} /> : <Leather />}
    {children}
  </AbsoluteFill>
);
// Drifting stitch lines: shoemaker motif.
const Leather: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', opacity: 0.13}}>
      {[-300, 100, 500, 900, 1300, 1700, 2100].map((x) => (
        <path key={x} d={`M${x} 1100 C ${x + 200} 700, ${x - 100} 400, ${x + 260} -40`} stroke={c.gold} strokeWidth={3} strokeDasharray="22 14" strokeDashoffset={-f * 0.8} fill="none" />
      ))}
    </svg>
  );
};
const Mid: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
  <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingBottom: 60, ...style}}>{children}</AbsoluteFill>
);
const T: React.CSSProperties = {fontFamily: fonts.title, fontWeight: 900, color: '#fff', textAlign: 'center'};
const Note: React.FC<{children: React.ReactNode}> = ({children}) => (
  <div style={{position: 'absolute', left: 40, bottom: 34, fontFamily: fonts.body, fontSize: 19, color: 'rgba(255,255,255,0.65)'}}>{children}</div>
);
const ILL = 'Illyustratsiya · asl kadr mavjud emas';

// The real photo of both brothers, torn in two (hook) — and mended (finale, rev).
const Rip: React.FC<P> = ({rev}) => {
  const f = useCurrentFrame();
  const p = rev ? interpolate(f, [0, 34], [1, 0], {...clamp, easing: Easing.inOut(Easing.cubic)}) : interpolate(f, [14, 60], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const shake = !rev && f > 11 && f < 22 ? Math.sin(f * 5) * 8 : 0;
  const zig = Array.from({length: 13}).map((_, i) => 50 + (random(`z${i}`) - 0.5) * 5);
  const L = `polygon(0 0, ${zig.map((x, i) => `${x}% ${(i / 12) * 100}%`).join(',')}, 0 100%)`;
  const R = `polygon(100% 0, ${zig.map((x, i) => `${x}% ${(i / 12) * 100}%`).join(',')}, 100% 100%)`;
  const base: React.CSSProperties = {position: 'absolute', width: 1500, height: 1080, left: 210, top: 0};
  return (
    <AbsoluteFill style={{background: '#08090c', overflow: 'hidden'}}>
      <Img src={img('tandem_blur')} style={{position: 'absolute', width: '100%', height: '100%', opacity: 0.6}} />
      <AbsoluteFill style={{transform: `translateX(${shake}px) scale(${1.02 + f * 0.0004})`}}>
        <Img src={img('tandem')} style={{...base, clipPath: L, transform: `translateX(${-150 * p}px) rotate(${-4 * p}deg)`}} />
        <Img src={img('tandem')} style={{...base, clipPath: R, transform: `translateX(${150 * p}px) rotate(${4 * p}deg)`}} />
      </AbsoluteFill>
      {rev ? <AbsoluteFill style={{background: '#000', opacity: interpolate(f, [70, 90], [0, 1], clamp)}} /> : null}
    </AbsoluteFill>
  );
};

const SplitTown: React.FC = () => {
  const cam = useCamera('in', 0.12);
  const d = useT(10, 40);
  const o = useT(30, 48);
  const line = 'M-20 640 C 400 520, 700 700, 1050 560 S 1650 480, 1940 600';
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <Img src={img('aerial')} style={{width: '100%', height: '100%', objectFit: 'cover', transform: cam}} />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <path d={`${line} L1940 0 L-20 0Z`} fill={c.a} opacity={0.38 * o} />
        <path d={`${line} L1940 1080 L-20 1080Z`} fill={c.p} opacity={0.38 * o} />
        <path d={line} fill="none" stroke="#fff" strokeWidth={9} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
      </svg>
    </AbsoluteFill>
  );
};

const Title: React.FC<P> = ({bgClip}) => {
  const a = useIn(0, 14);
  const w = useT(8, 34, 0, 900);
  const b = useIn(14);
  return (
    <Bg clip={bgClip} dim={0.62}>
      <Mid>
        <div style={{...T, fontFamily: fonts.serif, fontSize: 170, letterSpacing: 6, transform: `scale(${1.25 - 0.25 * a})`, opacity: a}}>IKKI AKA-UKA</div>
        <div style={{width: w, height: 4, background: c.gold, margin: '18px 0 26px'}} />
        <div style={{...T, fontSize: 62, fontWeight: 800, letterSpacing: 10, opacity: b}}><span style={{color: c.a}}>ADIDAS</span> vs <span style={{color: c.p}}>PUMA</span></div>
      </Mid>
    </Bg>
  );
};

const MapGer: React.FC = () => {
  const m = mapData as any;
  const p = useT(0, 105);
  const [x, y] = m.herzo;
  const s = interpolate(p, [0, 1], [0.95, 2.0]);
  const cx = interpolate(p, [0, 1], [960, x + 170]);
  const cy = interpolate(p, [0, 1], [540, y]);
  const pin = useIn(62, 10);
  const lab = useIn(72);
  const f = useCurrentFrame();
  const r = (f % 30) / 30;
  return (
    <AbsoluteFill style={{background: '#0c1420', overflow: 'hidden'}}>
      <svg width={1920} height={1080}>
        <g transform={`translate(960 540) scale(${s}) translate(${-cx} ${-cy})`}>
          {Object.entries(m.countries as Record<string, string>).map(([k, d]) => (
            <path key={k} d={d} fill={k === 'Germany' ? '#33405c' : '#192232'} stroke={k === 'Germany' ? c.gold : '#33415a'} strokeWidth={(k === 'Germany' ? 2.6 : 1.2) / s} />
          ))}
          {([['Berlin', m.berlin], ['Nyurnberg', m.nurnberg], ['Myunxen', m.munich]] as [string, number[]][]).map(([n, q]) => (
            <g key={n}><circle cx={q[0]} cy={q[1]} r={4 / s} fill="#fff" opacity={0.8} /><text x={q[0] + 10 / s} y={q[1] + 22 / s} fontSize={24 / s} fill="#fff" opacity={0.75} fontFamily={fonts.body}>{n}</text></g>
          ))}
          <circle cx={x} cy={y} r={(10 + 46 * r) / s} fill="none" stroke={c.gold} strokeWidth={3 / s} opacity={(1 - r) * pin} />
          <circle cx={x} cy={y} r={(11 * pin) / s} fill={c.gold} />
        </g>
      </svg>
      <div style={{position: 'absolute', right: 150, top: 280, textAlign: 'right', opacity: lab, transform: `translateX(${(1 - lab) * 40}px)`}}>
        <div style={{...T, fontSize: 84, textAlign: 'right'}}>HERSOGENAURAX</div>
        <div style={{fontFamily: fonts.body, fontSize: 34, color: c.paper}}>Herzogenaurach · Bavariya, Germaniya</div>
      </div>
      <Note>Xarita: Natural Earth (public domain) · bugungi chegaralar</Note>
    </AbsoluteFill>
  );
};

const YearCard: React.FC<P> = ({year, sub, bgClip}) => {
  const s = useIn(0, 14);
  const t = useIn(9);
  const f = useCurrentFrame();
  return (
    <Bg clip={bgClip} dim={0.45}>
      <Mid>
        <div style={{...T, fontFamily: fonts.serif, fontSize: String(year).length > 5 ? 240 : 360, lineHeight: 1, letterSpacing: interpolate(f, [0, 90], [0, 16]), transform: `scale(${1.5 - 0.5 * s})`, opacity: s, textShadow: '0 12px 50px rgba(0,0,0,0.7)'}}>{year}</div>
        <div style={{width: 460 * t, height: 4, background: c.gold, margin: '20px 0'}} />
        <div style={{...T, fontWeight: 800, fontSize: 44, letterSpacing: 6, opacity: t, textShadow: '0 4px 20px #000'}}>{sub}</div>
      </Mid>
    </Bg>
  );
};

const Face: React.FC<{who: string; w: number; h: number; color: string; style?: React.CSSProperties}> = ({who, w, h, color, style}) => (
  <div style={{width: w, height: h, overflow: 'hidden', borderBottom: `8px solid ${color}`, boxShadow: '0 24px 60px rgba(0,0,0,0.6)', ...style}}>
    <Img src={img(who)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 15%', transform: useCamera('in', 0.1)}} />
  </div>
);
const SRCF = 'Suratlar: HerzoTV / YouTube (muzey ko\'rgazmasi)';

const Portrait: React.FC<P> = ({who, name, year, tags}) => {
  const a = useIn(0, 18);
  const f = useCurrentFrame();
  return (
    <Bg>
      <div style={{position: 'absolute', left: 230, top: 90, transform: `translateX(${(1 - a) * -200}px)`, opacity: a}}><Face who={who} w={700} h={800} color={c.p} /></div>
      <div style={{position: 'absolute', left: 1020, top: 270}}>
        <div style={{...T, fontSize: 76, textAlign: 'left', opacity: a}}>{name}</div>
        <div style={{fontFamily: fonts.body, fontSize: 36, color: c.gold, marginBottom: 34}}>{year} · aka</div>
        {tags.map((t: string, i: number) => {
          const s = spring({frame: f - 14 - i * 22, fps: 30, config: {damping: 200}});
          return <div key={t} style={{fontFamily: fonts.title, fontWeight: 800, fontSize: 48, color: '#fff', opacity: s, transform: `translateX(${(1 - s) * 60}px)`, borderLeft: `6px solid ${c.p}`, paddingLeft: 22, margin: '20px 0'}}>{t}</div>;
        })}
      </div>
      <Note>{SRCF}</Note>
    </Bg>
  );
};

const Halves: React.FC<{l: React.ReactNode; r: React.ReactNode; gap?: number}> = ({l, r, gap = 0}) => {
  const a = useIn(0, 20);
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 0, top: 0, width: 960 - gap, height: 1080, overflow: 'hidden', background: 'linear-gradient(160deg,#16305f,#0a1226)', transform: `translateX(${(1 - a) * -100}%)`}}>{l}</div>
      <div style={{position: 'absolute', right: 0, top: 0, width: 960 - gap, height: 1080, overflow: 'hidden', background: 'linear-gradient(200deg,#5e2018,#1d0b09)', transform: `translateX(${(1 - a) * 100}%)`}}>{r}</div>
      <div style={{position: 'absolute', left: 957, top: 0, width: 6, height: 1080, background: '#fff', opacity: a}} />
    </AbsoluteFill>
  );
};
const HalfFace: React.FC<{who: string; name: string; children?: React.ReactNode; color: string}> = ({who, name, children, color}) => (
  <AbsoluteFill style={{alignItems: 'center', paddingTop: 80}}>
    <Face who={who} w={480} h={530} color={color} />
    <div style={{...T, fontSize: 54, marginTop: 26}}>{name}</div>
    {children}
  </AbsoluteFill>
);
const Roles: React.FC = () => {
  const a = useIn(2, 12);
  const b = useIn(32, 12);
  const w = (s: number, t: string) => <div style={{...T, fontSize: 92, color: c.gold, transform: `scale(${s})`, marginTop: 6}}>{t}</div>;
  return (
    <AbsoluteFill><Halves l={<HalfFace who="adi" name="ADI" color={c.a}>{w(a, 'YASARDI')}</HalfFace>} r={<HalfFace who="rudolf" name="RUDOLF" color={c.p}>{w(b, 'SOTARDI')}</HalfFace>} /><Note>{SRCF}</Note></AbsoluteFill>
  );
};
const Paths: React.FC = () => {
  const a = useIn(2, 12);
  const b = useIn(52, 12);
  const w = (s: number, t: string) => <div style={{...T, fontSize: 80, color: c.gold, transform: `scale(${s})`, marginTop: 6}}>{t}</div>;
  return (
    <AbsoluteFill><Halves l={<HalfFace who="adi" name="ADI" color={c.a}>{w(b, 'FABRIKADA')}</HalfFace>} r={<HalfFace who="rudolf" name="RUDOLF" color={c.p}>{w(a, 'FRONTDA')}</HalfFace>} /><Note>{SRCF}</Note></AbsoluteFill>
  );
};
const Bubble: React.FC<{d: number; children: React.ReactNode}> = ({d, children}) => {
  const s = useIn(d, 13);
  return <div style={{marginTop: 22, background: c.paper, color: c.ink, borderRadius: 26, padding: '20px 36px', fontFamily: fonts.title, fontWeight: 800, fontSize: 40, maxWidth: 800, textAlign: 'center', transform: `scale(${s})`}}>{children}</div>;
};
// voice order: Rudolf's complaint first, then Adi's
const Thoughts: React.FC = () => (
  <AbsoluteFill><Halves l={<HalfFace who="adi" name="ADI" color={c.a}><Bubble d={76}>«Haddan tashqari maqtanchoq»</Bubble></HalfFace>} r={<HalfFace who="rudolf" name="RUDOLF" color={c.p}><Bubble d={8}>«Xotini ishga aralashyapti»</Bubble></HalfFace>} /><Note>{SRCF}</Note></AbsoluteFill>
);

const Medals: React.FC<P> = ({bgClip}) => {
  const f = useCurrentFrame();
  return (
    <Bg clip={bgClip} dim={0.5}>
      <Mid style={{flexDirection: 'row', gap: 56}}>
        {['100 m', 'Uzunlikka\nsakrash', '200 m', '4×100 m'].map((t, i) => {
          const s = spring({frame: f - 3 - i * 8, fps: 30, config: {damping: 11}});
          return (
            <div key={t} style={{width: 340, textAlign: 'center', transform: `translateY(${(1 - s) * -500}px)`, opacity: Math.min(1, s * 2)}}>
              <div style={{width: 60, height: 170, margin: '0 auto -14px', background: 'linear-gradient(90deg,#b6382e 33%,#fff 33% 66%,#2d55a5 66%)'}} />
              <div style={{width: 240, height: 240, borderRadius: 120, margin: '0 auto', background: 'radial-gradient(circle at 35% 30%,#ffeaa8,#e0a52f 55%,#93620e)', boxShadow: '0 20px 50px rgba(0,0,0,.6)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: fonts.serif, fontWeight: 900, fontSize: 120, color: '#7a4f08'}}>{i + 1}</div>
              <div style={{...T, fontSize: 40, marginTop: 24, whiteSpace: 'pre-line', height: 100, textShadow: '0 3px 14px #000'}}>{t}</div>
            </div>
          );
        })}
      </Mid>
    </Bg>
  );
};
const Fact: React.FC<P> = ({big, text, bgClip}) => {
  const a = useIn(0, 16);
  const b = useIn(12);
  return (
    <Bg clip={bgClip} dim={0.6}><Mid>
      <div style={{...T, fontFamily: fonts.serif, fontSize: 280, lineHeight: 1, transform: `scale(${1.3 - 0.3 * a})`, opacity: a}}>{big}</div>
      <div style={{...T, fontWeight: 800, fontSize: 52, opacity: b, color: c.gold, marginTop: 16}}>{text}</div>
    </Mid></Bg>
  );
};

const Crack: React.FC = () => {
  const cam = useCamera('in', 0.1);
  const p = useT(18, 62, 0, 1, Easing.out(Easing.quad));
  const f = useCurrentFrame();
  const sh = f > 18 && f < 34 ? Math.sin(f * 4) * 6 : 0;
  const pts = Array.from({length: 15}).map((_, i) => `${960 + (random(`c${i}`) - 0.5) * 190},${i * 77.2}`);
  const br = [3, 5, 8, 10, 12];
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000', transform: `translateX(${sh}px)`}}>
      <Img src={img('villa')} style={{width: '100%', height: '100%', objectFit: 'cover', transform: cam, filter: 'grayscale(1) contrast(1.1)'}} />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <polyline points={pts.join(' ')} fill="none" stroke="#fff" strokeWidth={20} opacity={0.35} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
        <polyline points={pts.join(' ')} fill="none" stroke="#050505" strokeWidth={13} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
        {br.map((i, k) => {
          const [x, y] = pts[i].split(',').map(Number);
          const dx = (k % 2 ? 1 : -1) * (190 + k * 40);
          const q = interpolate(p, [i / 15, Math.min(1, i / 15 + 0.25)], [0, 1], clamp);
          return <polyline key={i} points={`${x},${y} ${x + dx * 0.5},${y + 60} ${x + dx},${y + 40}`} fill="none" stroke="#050505" strokeWidth={6} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - q} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};

const House: React.FC = () => {
  const f = useCurrentFrame();
  const draw = useT(0, 36);
  const gina = ['maqtanish', 'pul', 'fabrika', 'kelinlar', "kim boshliq?", 'eski gaplar', 'gina', 'gina', 'gina'];
  const at = (t: number) => spring({frame: f - t, fps: 30, config: {damping: 13}});
  const word = (t: number, s: string, x: number, y: number) => <text x={x} y={y} fontSize={52} fontWeight={800} fontFamily={fonts.title} fill={c.gold} textAnchor="middle" opacity={at(t)}>{s}</text>;
  const Person: React.FC<{x: number; k?: number; col: string}> = ({x, k = 1, col}) => <g transform={`translate(${x} 716) scale(${k})`} fill={col}><circle cx={0} cy={-122} r={24} /><path d="M-34 0 V-60 Q-34 -92 0 -92 Q34 -92 34 -60 V0Z" /></g>;
  return (
    <Bg>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <path d="M480 420 L960 150 L1440 420 M540 390 V720 H1380 V390 M960 150 V720" fill="none" stroke="#fff" strokeWidth={8} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
        <g opacity={at(44)}><Person x={640} col={c.a} /><Person x={725} col={c.a} /><Person x={795} k={0.6} col={c.a} /><Person x={850} k={0.55} col={c.a} /></g>
        <g opacity={at(50)}><Person x={1280} col={c.p} /><Person x={1195} col={c.p} /><Person x={1125} k={0.6} col={c.p} /><Person x={1070} k={0.55} col={c.p} /></g>
        {word(2, 'BIR QOZON', 270, 330)}{word(24, 'BIR HOVLI', 1650, 330)}{word(46, 'IKKI OILA', 960, 800)}
        {gina.map((g, i) => {
          const s = at(92 + i * 9);
          const x = 700 + (i % 3) * 260 + (i > 5 ? 20 : 0);
          const y = 520 - Math.floor(i / 3) * 86;
          return <g key={i} transform={`translate(${x} ${y - (1 - s) * 500}) rotate(${(random(`g${i}`) - 0.5) * 10})`} opacity={Math.min(1, s * 2)}><rect x={-122} y={-38} width={244} height={76} rx={8} fill={c.red} /><text x={0} y={13} fontSize={34} fontWeight={800} fontFamily={fonts.title} fill="#fff" textAnchor="middle">{g}</text></g>;
        })}
      </svg>
      <Note>Original grafika</Note>
    </Bg>
  );
};

const Fam: React.FC<{x: number; y: number; col: string; n?: number; flip?: boolean}> = ({x, y, col, n = 4, flip}) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -1 : 1} 1)`} fill={col}>
    {[[0, 1.25], [95, 1.12], [170, 0.72], [225, 0.6]].slice(0, n).map(([dx, k], i) => (
      <g key={i} transform={`translate(${dx} 0) scale(${k})`}><circle cx={0} cy={-128} r={25} /><path d="M-36 0 V-62 Q-36 -96 0 -96 Q36 -96 36 -62 V0Z" /></g>
    ))}
  </g>
);
const Shelter: React.FC = () => {
  const f = useCurrentFrame();
  const flick = 0.75 + 0.2 * Math.sin(f * 0.7) * random(`f${Math.floor(f / 4)}`);
  const quake = f % 48 < 8 ? Math.sin(f * 4) * 7 : 0;
  const run = interpolate(f, [8, 74], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
  const sit = useT(84, 104);
  const x = interpolate(run, [0, 1], [330, 720]);
  const y = interpolate(run, [0, 1], [270, 800]) - Math.abs(Math.sin(f * 0.5)) * 12 * (run < 1 ? 1 : 0);
  return (
    <AbsoluteFill style={{background: '#05070b', overflow: 'hidden'}}>
      <svg width={1920} height={1080} style={{transform: `translate(${quake}px, ${quake / 2}px) scale(${1 + f * 0.0004})`}}>
        <defs><radialGradient id="lamp" cx="62%" cy="44%" r="52%"><stop offset="0" stopColor="#ffcf7a" stopOpacity={0.75 * flick} /><stop offset="1" stopColor="#ffcf7a" stopOpacity="0" /></radialGradient></defs>
        <rect width={1920} height={250} fill="#0d1626" />
        {[200, 620, 1050, 1500].map((sx, i) => <polygon key={sx} points={`${sx},250 ${sx + 40},250 ${sx + 160 + Math.sin(f / 22 + i) * 160},0 ${sx + 60 + Math.sin(f / 22 + i) * 160},0`} fill="#cfe0ff" opacity={0.1} />)}
        <rect y={250} width={1920} height={830} fill="#241c16" />
        <path d="M250 250 L250 275 L700 820 L1700 820 L1700 400 L560 400 L440 250Z" fill="#3b2f25" />
        {Array.from({length: 9}).map((_, i) => <rect key={i} x={290 + i * 47} y={300 + i * 58} width={70} height={14} fill="#6b5541" />)}
        <rect x={560} y={384} width={1160} height={18} fill="#5a4734" /><rect x={690} y={816} width={1030} height={16} fill="#5a4734" />
        <rect x={560} y={400} width={1140} height={420} fill="url(#lamp)" />
        <line x1={1180} y1={400} x2={1180 + quake} y2={470} stroke="#111" strokeWidth={5} /><circle cx={1180 + quake} cy={484} r={18} fill="#ffe2a6" opacity={flick} />
        <g opacity={0.35 + 0.65 * sit}><Fam x={1560} y={814} col={c.p} flip /></g>
        <Fam x={x} y={y + 14} col={c.a} n={2} />
      </svg>
      <div style={{position: 'absolute', left: 1330, top: 520, ...T, fontSize: 34, color: '#fff', opacity: sit}}>Rudolf oilasi bilan</div>
      <div style={{position: 'absolute', left: x - 90, top: y - 260, ...T, fontSize: 34, color: '#fff', opacity: Math.min(1, run * 4)}}>Adi va xotini</div>
      <Note>{ILL}</Note>
    </AbsoluteFill>
  );
};

const Quote: React.FC<P> = ({text, by, img: who}) => {
  const f = useCurrentFrame();
  const n = Math.ceil(interpolate(f, [3, 38], [0, text.length], clamp));
  const b = useIn(30);
  return (
    <Bg>
      {who ? <div style={{position: 'absolute', right: 190, top: 120}}><Face who={who} w={560} h={680} color={c.p} /></div> : null}
      <div style={{position: 'absolute', left: who ? 170 : 260, top: 0, bottom: 60, width: who ? 940 : 1400, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
        <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: who ? 104 : 128, lineHeight: 1.15, color: '#fff', textAlign: who ? 'left' : 'center'}}>{text.slice(0, n)}<span style={{opacity: 0}}>{text.slice(n)}</span></div>
        <div style={{fontFamily: fonts.body, fontWeight: 600, fontSize: 34, color: c.gold, marginTop: 28, opacity: b, textAlign: who ? 'left' : 'center'}}>— {by}</div>
      </div>
      {who ? <Note>{SRCF}</Note> : null}
    </Bg>
  );
};

const Plane: React.FC<{x: number; y: number; s?: number}> = ({x, y, s = 1}) => <path transform={`translate(${x} ${y}) scale(${s})`} d="M0 -60 L12 -20 L95 10 L95 24 L12 14 L8 50 L32 66 L32 76 L0 68 L-32 76 L-32 66 L-8 50 L-12 14 L-95 24 L-95 10 L-12 -20Z" fill="#cdd6e6" />;
const Misread: React.FC = () => {
  const a = useT(4, 26);
  const b = useT(40, 66);
  const x = useIn(26, 11);
  return (
    <Bg>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <Fam x={330} y={800} col={c.a} n={1} />
        <text x={330} y={870} fontSize={42} fontWeight={800} fontFamily={fonts.title} fill={c.a} textAnchor="middle">ADI</text>
        <Plane x={960} y={210} s={1.2} /><Plane x={1190} y={160} s={0.8} /><Plane x={760} y={150} s={0.8} />
        <Fam x={1520} y={800} col={c.p} /><text x={1610} y={870} fontSize={42} fontWeight={800} fontFamily={fonts.title} fill={c.p} textAnchor="middle">RUDOLF</text>
        <path d="M400 640 L880 330" stroke="#9fb4d6" strokeWidth={8} strokeDasharray="22 14" opacity={a} fill="none" />
        <text x={560} y={420} fontSize={36} fontFamily={fonts.body} fontWeight={600} fill="#cdd6e6" textAnchor="middle" opacity={a}>aslida — samolyotlarga</text>
        <path d="M420 700 H1410" stroke={c.red} strokeWidth={12} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - b} />
        <path d="M1410 665 L1470 700 L1410 735Z" fill={c.red} opacity={b > 0.97 ? 1 : 0} />
        <text x={940} y={665} fontSize={44} fontFamily={fonts.title} fontWeight={800} fill="#fff" textAnchor="middle" opacity={x}>«Bu gap menga va oilamga»</text>
      </svg>
      <Note>{ILL}</Note>
    </Bg>
  );
};

const Stopwatch: React.FC = () => {
  const f = useCurrentFrame();
  const t = interpolate(f, [28, 118], [0, 3], clamp);
  const a = useIn(0, 14);
  return (
    <Bg><Mid>
      <svg width={620} height={620} viewBox="-310 -310 620 620" style={{transform: `scale(${a})`}}>
        <rect x={-24} y={-306} width={48} height={50} fill={c.gold} />
        <circle r={250} fill="#0d1017" stroke={c.gold} strokeWidth={14} />
        <circle r={214} fill="none" stroke={c.red} strokeWidth={16} pathLength={1} strokeDasharray={`${t / 3} 1`} transform="rotate(-90)" />
        {Array.from({length: 12}).map((_, i) => <rect key={i} x={-3} y={-196} width={6} height={22} fill="#fff" transform={`rotate(${i * 30})`} />)}
        <text y={42} fontSize={130} fontFamily={fonts.title} fontWeight={900} fill="#fff" textAnchor="middle">{t.toFixed(1)}</text>
        <text y={104} fontSize={38} fontFamily={fonts.body} fill={c.paper} textAnchor="middle">soniya</text>
      </svg>
      <div style={{...T, fontWeight: 800, fontSize: 48, opacity: useIn(34)}}>BITTA JUMLA</div>
    </Mid></Bg>
  );
};

const Spark: React.FC = () => {
  const f = useCurrentFrame();
  const fall = interpolate(f, [20, 82], [0, 1], {...clamp, easing: Easing.in(Easing.quad)});
  const fire = interpolate(f, [82, 160], [0, 1], clamp);
  const years = ["yillab yig'ilgan gina", 'gina', 'gina', 'gina', 'gina', 'gina'];
  return (
    <AbsoluteFill style={{background: '#070608', overflow: 'hidden'}}>
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 85%, rgba(255,120,30,${0.55 * fire}) 0%, transparent 62%)`}} />
      <svg width={1920} height={1080}>
        {[[960, 720], [700, 810], [960, 810], [1220, 810], [1480, 900], [440, 900]].map(([x, y], i) => (
          <g key={i} transform={`translate(${x} ${y}) rotate(${(random(`h${i}`) - 0.5) * 5})`}><rect x={i ? -122 : -250} y={-38} width={i ? 244 : 500} height={76} rx={6} fill="#4a3527" stroke="#7a5a40" strokeWidth={3} /><text y={13} fontSize={34} fontWeight={800} fontFamily={fonts.title} fill={c.paper} textAnchor="middle">{years[i]}</text></g>
        ))}
        {Array.from({length: 90}).map((_, i) => {
          const life = ((f * (0.012 + random(`l${i}`) * 0.016) + random(`o${i}`)) % 1);
          const x = 960 + (random(`x${i}`) - 0.5) * 1150 * fire + Math.sin(f / 9 + i) * 16;
          const y = 820 - life * (230 + 420 * random(`y${i}`));
          const r = (1 - life) * (16 + 46 * random(`r${i}`)) * fire;
          return <circle key={i} cx={x} cy={y} r={r} fill={life < 0.3 ? '#ffd873' : life < 0.6 ? '#ff8a2a' : '#c23a18'} opacity={0.62 * (1 - life)} />;
        })}
        {f < 84 ? <g><circle cx={960 + Math.sin(f / 6) * 22} cy={80 + 600 * fall} r={34 + 8 * Math.sin(f)} fill="#ff9d3a" opacity={0.25} /><circle cx={960 + Math.sin(f / 6) * 22} cy={80 + 600 * fall} r={11} fill="#ffe9b0" /></g> : null}
      </svg>
      <div style={{position: 'absolute', top: 120, width: '100%', ...T, fontSize: 60, opacity: useT(112, 130)}}>KICHKINA UCHQUN</div>
    </AbsoluteFill>
  );
};

const Stamp: React.FC<{d: number; text: string; color?: string; size?: number; rot?: number}> = ({d, text, color = c.red, size = 84, rot = -7}) => {
  const s = useIn(d, 16);
  const f = useCurrentFrame();
  return <div style={{border: `9px solid ${color}`, color, fontFamily: fonts.title, fontWeight: 900, fontSize: size, letterSpacing: 4, padding: '12px 40px', transform: `rotate(${rot}deg) scale(${3 - 2 * s})`, opacity: f < d ? 0 : Math.min(1, s * 1.4), background: 'rgba(244,238,226,0.86)', whiteSpace: 'nowrap'}}>{text}</div>;
};
const Paper: React.FC<{children: React.ReactNode; w?: number; h?: number}> = ({children, w = 1080, h = 760}) => {
  const a = useIn(0, 18);
  return <div style={{width: w, height: h, background: 'linear-gradient(170deg,#efe5cf,#d9caab)', boxShadow: '0 30px 80px rgba(0,0,0,.6)', transform: `translateY(${(1 - a) * 300}px) rotate(-1.2deg)`, position: 'relative', padding: 64, color: c.ink}}>{children}</div>;
};
const Lines: React.FC<{n: number}> = ({n}) => <>{Array.from({length: n}).map((_, i) => <div key={i} style={{height: 9, background: 'rgba(40,30,20,0.2)', width: `${70 + 28 * random(`ln${i}`)}%`, margin: '24px 0'}} />)}</>;

const Arrest: React.FC = () => (
  <Bg><Mid>
    <Paper>
      <div style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 58}}>RUDOLF DASSLER</div>
      <div style={{fontFamily: fonts.body, fontSize: 32, opacity: 0.7}}>1945 · urush oxiri</div>
      <Lines n={13} />
      <div style={{position: 'absolute', left: 70, top: 250}}><Stamp d={12} text="1. NEMISLAR HIBSI" /></div>
      <div style={{position: 'absolute', left: 170, top: 470}}><Stamp d={92} text="2. AQSH LAGERI" rot={5} color="#22406f" /></div>
    </Paper>
  </Mid><Note>Original grafika · haqiqiy hujjat emas</Note></Bg>
);
const NoProof: React.FC = () => (
  <Bg><Mid>
    <Paper h={620}>
      <div style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 54}}>DALIL:</div>
      <div style={{fontFamily: fonts.serif, fontWeight: 900, fontSize: 210, textAlign: 'center', opacity: 0.22, lineHeight: 1.1}}>?</div>
      <div style={{position: 'absolute', left: 250, top: 180}}><Stamp d={8} text="ISBOT YO'Q" /></div>
      <div style={{position: 'absolute', left: 180, top: 400}}><Stamp d={48} text="GUMON — YETARLI" size={66} rot={3} color="#333" /></div>
    </Paper>
  </Mid><Note>Original grafika · haqiqiy hujjat emas</Note></Bg>
);

const icon = {
  bino: <g><path d="M-90 80 V-20 L-45 -60 V-20 L0 -60 V-20 L45 -60 V80Z" /><rect x={58} y={-110} width={26} height={190} /></g>,
  dastgoh: <g><path d="M-95 60 H95 V84 H-95Z M50 60 V-30 H-70 V20 H-54 V-6 H20 V60Z" /><circle cx={72} cy={-14} r={24} /><rect x={-66} y={20} width={8} height={34} /></g>,
  ishchi: <g><circle cy={-66} r={30} /><path d="M-48 84 V6 Q-48 -30 0 -30 Q48 -30 48 6 V84Z" /></g>,
};
const Divide: React.FC = () => {
  const f = useCurrentFrame();
  const rows: [keyof typeof icon, string, number][] = [['bino', 'BINOLAR', 40], ['dastgoh', 'DASTGOHLAR', 66], ['ishchi', 'ISHCHILAR', 100]];
  return (
    <Bg>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <line x1={960} x2={960} y1={70} y2={900} stroke="#fff" strokeWidth={5} strokeDasharray="20 14" />
        <text x={400} y={120} fontSize={62} fontWeight={900} fontFamily={fonts.title} fill={c.a} textAnchor="middle">ADI</text>
        <text x={1520} y={120} fontSize={62} fontWeight={900} fontFamily={fonts.title} fill={c.p} textAnchor="middle">RUDOLF</text>
        {rows.map(([k, n, d], r) => {
          const s = spring({frame: f - d, fps: 30, config: {damping: 20}});
          const o = interpolate(f, [d - 14, d - 4], [0, 1], clamp);
          const y = 270 + r * 235;
          return (
            <g key={k} opacity={o}>
              {[0, 1, 2, 3].map((i) => {
                const left = i < 2;
                const x0 = 780 + i * 120;
                const x1 = left ? 280 + i * 230 : 1410 + (i - 2) * 230;
                return <g key={i} transform={`translate(${x0 + (x1 - x0) * s} ${y}) scale(0.85)`} fill={s > 0.4 ? (left ? c.a : c.p) : c.paper}>{icon[k]}</g>;
              })}
              <text x={960} y={y + 14} fontSize={40} fontWeight={800} fontFamily={fonts.title} fill="#fff" stroke="#0a0c11" strokeWidth={14} paintOrder="stroke" textAnchor="middle" opacity={s}>{n}</text>
            </g>
          );
        })}
      </svg>
      <Note>Original grafika</Note>
    </Bg>
  );
};
const Choose: React.FC = () => {
  const f = useCurrentFrame();
  const sway = Math.sin(f / 8) * 60;
  const a = useIn(50, 12);
  return (
    <AbsoluteFill>
      <Halves l={<AbsoluteFill style={{alignItems: 'center', paddingTop: 110}}><div style={{...T, fontSize: 96, color: '#bcd3ff'}}>ADI?</div></AbsoluteFill>} r={<AbsoluteFill style={{alignItems: 'center', paddingTop: 110}}><div style={{...T, fontSize: 96, color: '#ffc4b8'}}>RUDOLF?</div></AbsoluteFill>} />
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <g transform={`translate(${960 + sway} 720) scale(2.8)`} fill={c.paper}>{icon.ishchi}</g>
        <path d="M680 560 H480 M530 505 L470 560 L530 615" stroke="#fff" strokeWidth={14} fill="none" opacity={0.5 + 0.5 * Math.sin(f / 5)} />
        <path d="M1240 560 H1440 M1390 505 L1450 560 L1390 615" stroke="#fff" strokeWidth={14} fill="none" opacity={0.5 - 0.5 * Math.sin(f / 5)} />
      </svg>
      <div style={{position: 'absolute', top: 270, width: '100%', textAlign: 'center'}}><span style={{...T, fontSize: 76, background: c.gold, color: c.ink, padding: '10px 40px', display: 'inline-block', transform: `scale(${a})`}}>SEN KIM BILANSAN?</span></div>
    </AbsoluteFill>
  );
};

const letters = (word: string, keep: number, color: string, f: number, d: number) => (
  <span>{word.split('').map((ch, i) => {
    const k = i < keep;
    const o = k ? 1 : interpolate(f, [d, d + 14], [1, 0.16], clamp);
    return <span key={i} style={{color: k ? color : '#fff', opacity: o}}>{ch}</span>;
  })}</span>
);
const WordPuma: React.FC = () => {
  const f = useCurrentFrame();
  const ruda = useIn(46, 13);
  const strike = useT(98, 112, 0, 100);
  const puma = useIn(140, 11);
  return (
    <Bg><Mid>
      <div style={{...T, fontSize: 86, letterSpacing: 4}}>{letters('RUDOLF', 2, c.p, f, 26)} {letters('DASSLER', 2, c.p, f, 26)}</div>
      <div style={{position: 'relative', ...T, fontSize: 170, color: c.gold, transform: `scale(${ruda * (1 - 0.25 * (strike / 100))})`, marginTop: 24, opacity: 1 - 0.45 * (strike / 100)}}>RUDA<div style={{position: 'absolute', left: 0, top: '52%', height: 12, width: `${strike}%`, background: c.red}} /></div>
      <div style={{...T, fontSize: 270, lineHeight: 1.05, letterSpacing: 10, transform: `scale(${puma}) skewX(-8deg)`, opacity: puma, color: '#fff', textShadow: `0 0 70px ${c.p}`}}>PUMA</div>
    </Mid></Bg>
  );
};
const WordAdidas: React.FC = () => {
  const f = useCurrentFrame();
  const r = useIn(62, 12);
  return (
    <Bg><Mid>
      <div style={{...T, fontSize: 104, letterSpacing: 4}}>{letters('ADI', 3, c.a, f, 30)} {letters('DASSLER', 3, c.a, f, 30)}</div>
      <div style={{color: c.gold, fontSize: 70, opacity: r}}>↓</div>
      <div style={{...T, fontSize: 240, letterSpacing: 8, transform: `scale(${r})`, textShadow: `0 0 70px ${c.a}`}}>ADIDAS</div>
      <div style={{fontFamily: fonts.body, fontSize: 32, color: c.paper, opacity: r}}>rasman ro'yxatga olingan: 1949</div>
    </Mid></Bg>
  );
};

const TownMap: React.FC = () => {
  const f = useCurrentFrame();
  const river = 'M-20 560 C 300 440, 520 660, 860 540 S 1420 420, 1940 590';
  const d = useT(0, 26);
  const a = useIn(24, 14);
  const p = useIn(64, 14);
  const houses = Array.from({length: 74}).map((_, i) => {
    const x = 60 + random(`hx${i}`) * 1800;
    const up = i % 2 === 0;
    return {x, y: up ? 120 + random(`hy${i}`) * 290 : 700 + random(`hy${i}`) * 200, up, w: 34 + random(`hw${i}`) * 26};
  });
  return (
    <AbsoluteFill style={{background: '#12161c', overflow: 'hidden'}}>
      <svg width={1920} height={1080} style={{transform: `scale(${1.02 + f * 0.0005})`}}>
        <path d={`${river} L1940 0 L-20 0Z`} fill={c.a} opacity={0.24 * a} /><path d={`${river} L1940 1080 L-20 1080Z`} fill={c.p} opacity={0.24 * p} />
        {houses.map((h, i) => <g key={i} fill={h.up ? (a > 0.5 ? c.a : '#4a5260') : p > 0.5 ? c.p : '#4a5260'} opacity={0.7}><rect x={h.x} y={h.y} width={h.w} height={h.w * 0.7} /><path d={`M${h.x - 5} ${h.y} L${h.x + h.w / 2} ${h.y - h.w * 0.5} L${h.x + h.w + 5} ${h.y}Z`} /></g>)}
        <path d={river} fill="none" stroke="#5fb0d8" strokeWidth={62} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - d} />
        <text x={960} y={524} fontSize={30} fill="#06202c" fontFamily={fonts.body} fontWeight={700} textAnchor="middle" opacity={d}>AURAX DARYOSI</text>
        <text x={960} y={300} fontSize={150} fontWeight={900} fontFamily={fonts.title} fill="#fff" stroke="#12161c" strokeWidth={26} paintOrder="stroke" textAnchor="middle" opacity={a}>ADIDAS</text>
        <text x={960} y={830} fontSize={150} fontWeight={900} fontFamily={fonts.title} fill="#fff" stroke="#12161c" strokeWidth={26} paintOrder="stroke" textAnchor="middle" opacity={p}>PUMA</text>
      </svg>
      <Note>Sxema · masshtabsiz</Note>
    </AbsoluteFill>
  );
};
const Forbidden: React.FC = () => {
  const row = (d: number, x: number, t: string, ic: React.ReactNode) => {
    const s = useIn(d, 14);
    const k = useT(d + 16, d + 26);
    return (
      <g transform={`translate(${x} 440) scale(${0.7 + 0.3 * s})`} opacity={s}>
        <circle r={210} fill="#141a24" stroke="#fff" strokeWidth={5} />{ic}
        <circle r={210} fill="none" stroke={c.red} strokeWidth={24} opacity={k} />
        <line x1={-148} y1={-148} x2={-148 + 296 * k} y2={-148 + 296 * k} stroke={c.red} strokeWidth={24} opacity={k ? 1 : 0} />
        <text y={300} fontSize={52} fontWeight={800} fontFamily={fonts.title} fill="#fff" textAnchor="middle">{t}</text>
      </g>
    );
  };
  return (
    <Bg>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {row(12, 600, "DO'STLASHISH", <g><g transform="translate(-62 20) scale(1.05)" fill={c.a}>{icon.ishchi}</g><g transform="translate(62 20) scale(1.05)" fill={c.p}>{icon.ishchi}</g></g>)}
        {row(50, 1320, "TURMUSH QURISH", <g fill="none" strokeWidth={20}><circle cx={-46} cy={10} r={78} stroke={c.a} /><circle cx={46} cy={10} r={78} stroke={c.p} /></g>)}
      </svg>
    </Bg>
  );
};
const Nickname: React.FC<P> = ({bgClip}) => {
  const f = useCurrentFrame();
  const bow = useT(20, 60, 0, 58);
  const t = useIn(30, 14);
  return (
    <Bg clip={bgClip} dim={0.62}>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {[150, 340, 1580, 1770].map((x, i) => (
          <g key={x} transform={`translate(${x} 860) scale(${i < 2 ? 2.5 : -2.5} 2.5)`} fill={i % 2 ? c.p : c.a}><path d="M-26 0 V-70 Q-26 -100 0 -100 Q26 -100 26 -70 V0Z" /><g transform={`rotate(${bow} 0 -96)`}><circle cx={0} cy={-126} r={22} /></g></g>
        ))}
      </svg>
      <Mid><div style={{...T, fontFamily: fonts.serif, fontSize: 112, lineHeight: 1.1, opacity: t, textShadow: '0 6px 30px #000', transform: `translateY(${(1 - t) * 40}px)`}}>«EGIK BO'YINLAR<br />SHAHRI»</div></Mid>
      <span style={{display: 'none'}}>{f}</span>
    </Bg>
  );
};

const Pact: React.FC<P> = ({stage}) => {
  const f = useCurrentFrame();
  const tear = stage === 2 ? interpolate(f, [16, 44], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)}) : 0;
  const s1 = useIn(26, 14);
  const s2 = useIn(38, 14);
  const doc = (
    <div style={{width: 1100, height: 720, background: 'linear-gradient(170deg,#efe5cf,#d9caab)', padding: 60, position: 'relative', color: c.ink}}>
      <div style={{fontFamily: fonts.title, fontWeight: 900, fontSize: 60, textAlign: 'center'}}>YASHIRIN KELISHUV</div>
      <div style={{fontFamily: fonts.serif, fontWeight: 700, fontSize: 52, textAlign: 'center', marginTop: 40}}>«Peleni hech kim yollamaydi»</div>
      <Lines n={5} />
      <div style={{position: 'absolute', left: 90, bottom: 60, fontFamily: fonts.title, fontWeight: 900, fontSize: 58, color: '#1e4fae', borderTop: `4px solid ${c.ink}`, paddingTop: 12, opacity: stage === 2 ? 1 : s1}}>ADIDAS</div>
      <div style={{position: 'absolute', right: 110, bottom: 60, fontFamily: fonts.title, fontWeight: 900, fontSize: 58, color: '#b2341f', borderTop: `4px solid ${c.ink}`, paddingTop: 12, opacity: stage === 2 ? 1 : s2}}>PUMA</div>
    </div>
  );
  const zig = [52, 47, 53, 48, 54, 49, 52, 46, 51];
  const cp = (l: boolean) => `polygon(${l ? '0 0' : '100% 0'}, ${zig.map((x, i) => `${x}% ${i * 12.5}%`).join(',')}, ${l ? '0 100%' : '100% 100%'})`;
  const half = (l: boolean) => <div style={{position: 'absolute', left: 410, top: 130, clipPath: cp(l), transform: `translate(${(l ? -1 : 1) * 190 * tear}px, ${tear * 40}px) rotate(${(l ? -8 : 8) * tear}deg)`}}>{doc}</div>;
  return (
    <Bg>
      <AbsoluteFill style={{transform: `scale(${1 + f * 0.0006})`}}>{stage === 2 ? <>{half(true)}{half(false)}</> : <div style={{position: 'absolute', left: 410, top: 130}}>{doc}</div>}</AbsoluteFill>
      {stage === 2 ? <Mid><Stamp d={22} text="PUMA BUZDI" size={110} /></Mid> : null}
      <Note>Original grafika · «Pele bitimi» haqidagi naqlga ko'ra, haqiqiy hujjat emas</Note>
    </Bg>
  );
};
const PriceWar: React.FC = () => {
  const f = useCurrentFrame();
  const g = useT(38, 100);
  const pts = Array.from({length: 40}).map((_, i) => [380 + i * 30, 800 - Math.pow(i / 39, 2.4) * 560 - Math.sin(i * 1.7) * 14]);
  const n = Math.max(2, Math.ceil(pts.length * g));
  const cur = pts[n - 1];
  const a = useIn(2, 14);
  return (
    <Bg>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <path d="M360 200 V820 H1600" stroke="#fff" strokeWidth={5} fill="none" opacity={0.5} />
        <polyline points={pts.slice(0, n).map((q) => q.join(',')).join(' ')} fill="none" stroke={c.red} strokeWidth={14} strokeLinejoin="round" />
        <circle cx={cur[0]} cy={cur[1]} r={22} fill={c.red} />
        <text x={1500} y={880} fontSize={34} fill={c.paper} fontFamily={fonts.body} textAnchor="end">takliflar poygasi →</text>
        <text x={390} y={245} fontSize={34} fill={c.paper} fontFamily={fonts.body}>narx ($)</text>
      </svg>
      <div style={{position: 'absolute', left: 440, top: 300, ...T, fontSize: 74, textAlign: 'left', opacity: a}}>PELENI HECH KIM<br />YOLLAMAYDI</div>
      <div style={{position: 'absolute', left: 440, top: 490, fontFamily: fonts.title, fontWeight: 800, fontSize: 36, color: c.gold, opacity: interpolate(f, [70, 84], [0, 1], clamp)}}>aks holda — ikkalasi ham xonavayron</div>
      <Note>Shartli grafik · aniq ma'lumot emas</Note>
    </Bg>
  );
};
const Money: React.FC<P> = ({bgClip}) => {
  const f = useCurrentFrame();
  const v = Math.round(interpolate(f, [16, 92], [0, 120000], {...clamp, easing: Easing.out(Easing.cubic)}) / 100) * 100;
  const s = useIn(0, 16);
  return (
    <Bg clip={bgClip} dim={0.62}><Mid>
      <div style={{...T, fontFamily: fonts.serif, fontSize: 280, lineHeight: 1, transform: `scale(${s})`, fontVariantNumeric: 'tabular-nums', textShadow: '0 10px 50px #000'}}>${v.toLocaleString('en-US').replace(/,/g, ' ')}</div>
      <div style={{...T, fontWeight: 800, fontSize: 44, color: c.gold, marginTop: 20, opacity: useIn(40)}}>bir necha soniya uchun — naqlga ko'ra</div>
    </Mid></Bg>
  );
};

const Fifty: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [4, 62], [0, 50], {...clamp, easing: Easing.out(Easing.cubic)}));
  return (
    <Bg>
      <div style={{position: 'absolute', left: 90, top: 190}}><Face who="adi_poster" w={420} h={580} color={c.a} /></div>
      <div style={{position: 'absolute', right: 90, top: 190}}><Face who="rudolf_poster" w={420} h={580} color={c.p} /></div>
      <Mid><div style={{...T, fontFamily: fonts.serif, fontSize: 400, lineHeight: 1}}>{n}</div><div style={{...T, fontSize: 64, color: c.gold, letterSpacing: 10}}>YIL</div></Mid>
      <Note>Tarixiy afisha: HerzoTV / YouTube</Note>
    </Bg>
  );
};
const Versus: React.FC = () => {
  const f = useCurrentFrame();
  const hit = Math.sin(f / 5) * 26;
  const a = useIn(0, 18);
  return (
    <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: 1000, height: 1080, clipPath: 'polygon(0 0,100% 0,84% 100%,0 100%)', transform: `translateX(${(1 - a) * -900 + hit * 0.4}px)`}}><Img src={img('adi_poster')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 10%'}} /></div>
      <div style={{position: 'absolute', right: 0, top: 0, width: 1000, height: 1080, clipPath: 'polygon(16% 0,100% 0,100% 100%,0 100%)', transform: `translateX(${(1 - a) * 900 - hit * 0.4}px)`}}><Img src={img('rudolf_poster')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 10%'}} /></div>
      <Mid><div style={{...T, fontSize: 170, fontStyle: 'italic', color: '#fff', WebkitTextStroke: '6px #000', paintOrder: 'stroke', transform: `scale(${1 + Math.abs(hit) / 200})`}}>VS</div></Mid>
      <Note>Tarixiy afisha: HerzoTV / YouTube</Note>
    </AbsoluteFill>
  );
};
const Trunk: React.FC = () => {
  const f = useCurrentFrame();
  const open = useT(8, 34, 0, -62);
  const box = (i: number, x: number, y: number) => {
    const s = spring({frame: f - 26 - i * 7, fps: 30, config: {damping: 13}});
    return <g key={i} transform={`translate(${x} ${y - (1 - s) * 260})`} opacity={s}><rect x={-62} y={-34} width={124} height={68} fill={i % 2 ? '#e8772e' : '#f1a34b'} stroke="#7b3b10" strokeWidth={4} /><path d="M-40 14 q20 -26 44 -8 q18 14 38 8 v8 h-82z" fill="#fff" /></g>;
  };
  return (
    <AbsoluteFill style={{background: 'linear-gradient(#f0b87a,#d9825a 60%,#4a4640 60%)', overflow: 'hidden'}}>
      <svg width={1920} height={1080} style={{transform: `scale(${1.02 + f * 0.0006})`}}>
        <path d="M0 650 L300 480 L520 600 L860 430 L1200 610 L1500 470 L1920 640 V660 H0Z" fill="#7f5a55" />
        {[...Array(6)].map((_, i) => <rect key={i} x={i * 360 - (f * 2) % 360} y={960} width={180} height={12} fill="#e9d9a8" opacity={0.6} />)}
        <g>{[box(0, 660, 560), box(1, 790, 560), box(2, 920, 560), box(3, 725, 492), box(4, 855, 492), box(5, 790, 424)]}</g>
        <g transform={`rotate(${-open} 1010 560)`}><path d="M1010 552 L560 540 L548 566 L1010 572Z" fill="#22496a" /></g>
        <path d="M540 580 H1010 L1090 440 Q1110 410 1150 410 H1340 Q1380 410 1410 440 L1500 560 L1640 590 Q1670 600 1670 640 V740 H540Z" fill="#2e6a99" />
        <path d="M1100 560 L1150 460 H1240 V560Z M1262 460 H1340 L1430 560 H1262Z" fill="#bfe0ee" />
        <rect x={528} y={690} width={1160} height={26} rx={10} fill="#c9ced3" /><rect x={542} y={610} width={26} height={50} fill={c.red} />
        {[760, 1450].map((x) => <g key={x}><circle cx={x} cy={745} r={78} fill="#15171a" /><circle cx={x} cy={745} r={36} fill="#c9ced3" /></g>)}
      </svg>
      <Note>Original illyustratsiya · asl kadr mavjud emas</Note>
    </AbsoluteFill>
  );
};
const Ranking: React.FC = () => {
  const f = useCurrentFrame();
  // Latest full-year company revenues, each in its reporting currency
  const rows: [string, number, string, string, number][] = [['PUMA', 8.8, '€8,8 mlrd · 2024', c.p, 6], ['ADIDAS', 23.7, '€23,7 mlrd · 2024', c.a, 22], ['NIKE', 46.3, '$46,3 mlrd · 2025', c.gold, 48]];
  const crown = useIn(92, 10);
  return (
    <Bg>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {rows.map(([n, val, t, col, d], i) => {
          const h = interpolate(f, [d, d + 34], [0, (val / 46.3) * 560], {...clamp, easing: Easing.out(Easing.cubic)});
          const x = 480 + i * 480;
          return <g key={n}><rect x={x - 130} y={800 - h} width={260} height={h} fill={col} /><text x={x} y={864} fontSize={52} fontWeight={900} fontFamily={fonts.title} fill="#fff" textAnchor="middle">{n}</text><text x={x} y={780 - h} fontSize={34} fontWeight={600} fontFamily={fonts.body} fill={c.paper} textAnchor="middle">{t}</text></g>;
        })}
        <g transform={`translate(1440 ${120 - (1 - crown) * 300}) scale(1)`}><path d="M-80 40 L-92 -40 L-44 -4 L0 -62 L44 -4 L92 -40 L80 40Z" fill="#ffd45e" stroke="#8a5c0a" strokeWidth={5} /></g>
      </svg>
      <Note>Yillik tushum: kompaniyalarning o'z hisobot valyutasida</Note>
    </Bg>
  );
};

const Ask: React.FC<P> = ({text, sub, bgClip}) => {
  const f = useCurrentFrame();
  const words = String(text).split(' ');
  return (
    <Bg clip={bgClip} dim={0.62}><Mid>
      <div style={{display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '10px 30px', maxWidth: 1500}}>
        {words.map((w, i) => {
          const s = spring({frame: f - i * 4, fps: 30, config: {damping: 14}});
          return <span key={i} style={{...T, fontSize: words.length > 5 ? 92 : 112, color: i === words.length - 1 ? c.gold : '#fff', transform: `translateY(${(1 - s) * 60}px)`, opacity: s, textShadow: '0 6px 30px rgba(0,0,0,.7)'}}>{w}</span>;
        })}
      </div>
      {sub ? <div style={{fontFamily: fonts.body, fontSize: 40, color: c.paper, marginTop: 28, opacity: useIn(40)}}>{sub}</div> : null}
    </Mid></Bg>
  );
};
const Dates: React.FC = () => {
  const b = useIn(50);
  return (
    <AbsoluteFill style={{filter: 'saturate(0.25)'}}>
      <Halves
        l={<HalfFace who="rudolf_poster" name="RUDOLF" color="#aaa"><div style={{...T, fontFamily: fonts.serif, fontSize: 88}}>1898 — 1974</div></HalfFace>}
        r={<AbsoluteFill style={{opacity: 0.25 + 0.75 * b}}><HalfFace who="adi_poster" name="ADI" color="#aaa"><div style={{...T, fontFamily: fonts.serif, fontSize: 88}}>1900 — 1978</div></HalfFace></AbsoluteFill>}
      />
      <Note>Tarixiy afisha: HerzoTV / YouTube</Note>
    </AbsoluteFill>
  );
};
const GraveMap: React.FC = () => {
  const f = useCurrentFrame();
  const d = useT(70, 130);
  const a = useIn(34, 14);
  const b = useIn(50, 14);
  const G: React.FC<{x: number; y: number; k?: number; col?: string}> = ({x, y, k = 1, col = '#5a6470'}) => <path transform={`translate(${x} ${y}) scale(${k})`} d="M-18 24 V-14 Q-18 -32 0 -32 Q18 -32 18 -14 V24Z" fill={col} />;
  return (
    <AbsoluteFill style={{background: '#10151a', overflow: 'hidden'}}>
      <svg width={1920} height={1080} style={{transform: `scale(${1.1 - f * 0.0005})`}}>
        <rect x={200} y={120} width={1520} height={740} rx={16} fill="#1b2a22" stroke="#76808a" strokeWidth={8} />
        <path d="M200 490 H1720 M960 120 V860" stroke="#39453f" strokeWidth={40} />
        {Array.from({length: 84}).map((_, i) => {
          const x = 270 + (i % 14) * 106;
          const y = 190 + Math.floor(i / 14) * 118;
          if (Math.abs(x - 960) < 45 || Math.abs(y - 490) < 50) return null;
          return <G key={i} x={x} y={y} />;
        })}
        <G x={300} y={210} k={2.4 * a} col={c.a} /><G x={1620} y={780} k={2.4 * b} col={c.p} />
        <text x={370} y={226} fontSize={56} fontWeight={900} fontFamily={fonts.title} fill="#fff" stroke="#10151a" strokeWidth={14} paintOrder="stroke" opacity={a}>ADI</text>
        <text x={1550} y={800} fontSize={56} fontWeight={900} fontFamily={fonts.title} fill="#fff" stroke="#10151a" strokeWidth={14} paintOrder="stroke" textAnchor="end" opacity={b}>RUDOLF</text>
        <line x1={345} y1={270} x2={345 + 1225 * d} y2={270 + 470 * d} stroke={c.gold} strokeWidth={8} strokeDasharray="24 16" />
        <text x={960} y={470} fontSize={54} fontWeight={800} fontFamily={fonts.title} fill={c.gold} stroke="#10151a" strokeWidth={16} paintOrder="stroke" textAnchor="middle" opacity={d}>IMKON QADAR UZOQDA</text>
      </svg>
      <Note>Sxema · qabrlarning aniq joylashuv rejasi emas</Note>
    </AbsoluteFill>
  );
};
const Share: React.FC = () => {
  const f = useCurrentFrame();
  const a = useIn(0, 14);
  const fly = useT(38, 74);
  return (
    <Bg>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <g transform="translate(420 520) scale(3)" fill={c.a} opacity={a}>{icon.ishchi}</g>
        <g transform="translate(1500 520) scale(3)" fill={c.p} opacity={a}>{icon.ishchi}</g>
        <path d="M570 420 Q960 130 1350 420" fill="none" stroke="#fff" strokeWidth={6} strokeDasharray="18 14" strokeDashoffset={-f * 2} opacity={0.6} />
        <g transform={`translate(${570 + 780 * fly} ${420 - 4 * 145 * fly * (1 - fly)})`}><rect x={-80} y={-50} width={160} height={100} rx={18} fill="#fff" /><path d="M-18 -26 L30 0 L-18 26Z" fill={c.red} /></g>
      </svg>
      <div style={{position: 'absolute', top: 640, width: '100%', ...T, fontSize: 72, opacity: useIn(28)}}>UNGA YUBORING</div>
    </Bg>
  );
};
const Credits: React.FC = () => {
  const o = useT(0, 14);
  const list = Object.values((sb as any).sources as Record<string, string[]>);
  const yt = list.filter((x) => !x[0].startsWith('ia:'));
  const ia = list.filter((x) => x[0].startsWith('ia:'));
  const it = (h: string, t: string) => <div key={h + t} style={{fontFamily: fonts.body, fontSize: 27, color: '#fff', margin: '13px 0', width: 830, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}><b style={{color: c.gold}}>{h}</b> — {t}</div>;
  return (
    <AbsoluteFill style={{background: c.ink, opacity: o, alignItems: 'center', paddingTop: 54}}>
      <div style={{...T, fontSize: 52, color: c.gold, letterSpacing: 6}}>VIDEO MANBALARI</div>
      <div style={{fontFamily: fonts.body, fontSize: 22, color: c.paper, marginBottom: 22}}>FOOTAGE SOURCES · to'liq havolalar video tavsifida</div>
      <div style={{columnCount: 2, columnGap: 40, width: 1700}}>
        {yt.map((x) => it(`${x[1]} / YouTube`, x[2]))}
        {ia.map((x) => it('Internet Archive', x[2]))}
        {it('adidas arxivi', 'adidas-group.com, tarixiy suratlar')}
        {it('adi & käthe dassler memorial foundation', 'oilaviy suratlar')}
        {it('Wikimedia Commons', 'HaSe, Tilman AB, Jdassler, Coolcaesar')}
        {it('Wikimedia Commons', 'Bundesarchiv / G. Pahl, Univ. of Oregon, AP, Panini')}
        {it('Natural Earth', 'xarita (public domain)')}
        {it('Musiqa va tovush effektlari', 'original sintez')}
      </div>
    </AbsoluteFill>
  );
};

export const GRAPHICS: Record<string, React.FC<any>> = {
  Rip, SplitTown, Title, MapGer, YearCard, Portrait, Roles, Paths, Thoughts, Medals, Fact, Crack, House, Shelter, Quote, Misread, Stopwatch, Spark,
  Arrest, NoProof, Divide, Choose, WordPuma, WordAdidas, TownMap, Forbidden, Nickname, Pact, PriceWar, Money, Fifty, Versus, Trunk, Ranking, Ask, Dates, GraveMap, Share, Credits,
};
