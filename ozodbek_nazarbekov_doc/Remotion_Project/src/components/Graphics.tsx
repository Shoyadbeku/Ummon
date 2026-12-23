import React from 'react';
import {AbsoluteFill, Easing, Sequence, interpolate, random, spring, staticFile, OffthreadVideo, useCurrentFrame, useVideoConfig} from 'remotion';
import {colors as c, fonts} from '../theme';
import {Footage} from './Media';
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
  <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 40%, #1b2130 0%, #0a0c11 78%)', overflow: 'hidden'}}>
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
  const ls = useT(0, 5.5, 2, 12);
  return (
    <Bg clip={bgClip} dim={0.42}>
      <Mid>
        <Rise at={0.1} style={{...B, fontSize: 34, letterSpacing: 9, color: c.gold}}>O'ZBEKISTON XALQ ARTISTI</Rise>
        <Rise at={0.9} style={{...T, fontSize: 176, lineHeight: 1, letterSpacing: ls, textShadow: shadow}}>OZODBEK</Rise>
        <Rise at={1.15} style={{...T, fontSize: 118, lineHeight: 1.1, letterSpacing: ls * 1.1, color: c.gold, textShadow: shadow}}>NAZARBEKOV</Rise>
        <Rule at={2.2} w={520} />
        <Rise at={2.6} style={{...B, fontSize: 42, letterSpacing: 2}}>Sahnadan vazirlikkacha · 10 ta fakt</Rise>
      </Mid>
    </Bg>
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
        <div style={{maxWidth: 900}}>
          {(title as string[]).map((l, i) => <Rise key={i} at={0.5 + i * 0.22} style={{...T, fontWeight: 800, fontSize: 84, lineHeight: 1.12, textShadow: shadow}}>{l}</Rise>)}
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
const Birth: React.FC<P> = ({bgClip}) => {
  const y = Math.round(interpolate(useCurrentFrame() / 30, [0.6, 2.4], [1994, 1974], {...clamp, easing: Easing.out(Easing.cubic)}));
  return (
    <Bg clip={bgClip} dim={0.5}>
      <Mid>
        <Rise at={0.1} style={{...B, fontSize: 38, letterSpacing: 10, color: c.gold}}>TUG'ILGAN SANASI</Rise>
        <div style={{...T, fontSize: 330, lineHeight: 1, letterSpacing: -6, textShadow: shadow}}>{y}</div>
        <Rule at={2.6} w={420} />
        <Rise at={2.9} style={{...T, fontWeight: 800, fontSize: 80, color: c.gold}}>7-MAY</Rise>
      </Mid>
    </Bg>
  );
};
const M = mapData as any;
const MapUz: React.FC<P> = ({all}) => {
  const f = useCurrentFrame() / 30;
  const zoom = all ? useT(0, 4.4, 1, 1.05) : useT(0.4, 2.2, 1, 3.4);
  const [sx, sy] = M.shahrixon;
  const p = all ? 0 : useT(0.4, 2.2, 0, 1);
  const cx = 960 + (sx - 960) * p, cy = 520 + (sy - 520) * p;
  const pin = useIn(1.9, 11, 130);
  const names = Object.keys(M.regions);
  const order = ['Andijon', 'Ferghana', 'Namangan', 'Tashkent', 'Sirdaryo', 'Jizzakh', 'Samarkand', 'Kashkadarya', 'Surkhandarya', 'Navoi', 'Bukhoro', 'Khorezm', 'Karakalpakstan'];
  return (
    <Bg>
      <svg width={1920} height={1080} viewBox={`${cx - 960 / zoom} ${cy - 540 / zoom + (all ? 40 : 0)} ${1920 / zoom} ${1080 / zoom}`} style={{position: 'absolute'}}>
        {names.map((n) => {
          const k = all ? interpolate(f, [0.35 + order.indexOf(n) * 0.2, 0.75 + order.indexOf(n) * 0.2], [0, 1], clamp) : n === 'Andijon' ? interpolate(f, [0.2, 0.9], [0, 1], clamp) : 0;
          return <g key={n}><path d={M.regions[n]} fill="#1c2434" stroke="#55627c" strokeWidth={1.6 / Math.sqrt(zoom)} /><path d={M.regions[n]} fill={c.gold} opacity={k * (all ? 0.78 : 0.55)} stroke="#fff" strokeWidth={1.2 / zoom} /></g>;
        })}
        {!all ? (
          <g>
            <circle cx={sx} cy={sy} r={(6 + ((f * 22) % 26)) / 1.4} fill="none" stroke="#fff" strokeWidth={1} opacity={pin * (1 - ((f * 22) % 26) / 26)} />
            <circle cx={sx} cy={sy} r={5 * pin} fill={c.red} stroke="#fff" strokeWidth={1.4} />
          </g>
        ) : null}
      </svg>
      {all ? (
        <div style={{position: 'absolute', right: 80, top: 110, textAlign: 'right'}}><Rise at={0.2} style={{...T, fontSize: 78}}>BARCHA VILOYATLAR</Rise><Rise at={0.6} style={{...B, fontSize: 38, color: c.gold}}>2003-yildan boshlab yakkaxon konsertlar</Rise></div>
      ) : (
        <>
          <div style={{position: 'absolute', left: 90, top: 80}}><Rise at={0.1} style={{...B, fontSize: 40, letterSpacing: 6, color: c.gold}}>O'ZBEKISTON</Rise><Rise at={0.5} style={{...T, fontSize: 84}}>ANDIJON VILOYATI</Rise></div>
          <div style={{position: 'absolute', left: 1010, top: 545, opacity: pin, transform: `translateX(${(1 - pin) * -30}px)`, ...T, fontSize: 74, textShadow: shadow}}>SHAHRIXON</div>
        </>
      )}
    </Bg>
  );
};
const Age: React.FC<P> = ({bgClip, a20, a07, a33}) => {
  const cut = useT(a20 + 0.75, a20 + 1.05);
  const k = useIn(a33, 12, 120);
  return (
    <Bg clip={bgClip} dim={0.68}>
      <Mid>
        <Rise at={0} style={{...B, fontSize: 38, letterSpacing: 8, color: c.gold}}>OLIY MA'LUMOT DIPLOMI</Rise>
        <div style={{display: 'flex', alignItems: 'center', gap: 110, marginTop: 20}}>
          <div style={{position: 'relative', opacity: useIn(a20) * (1 - 0.55 * cut)}}>
            <div style={{...T, fontSize: 270, lineHeight: 1}}>20</div><div style={{...B, fontSize: 44, textAlign: 'center'}}>yoshda</div>
            <div style={{position: 'absolute', left: -20, top: 130, height: 16, width: `${cut * 112}%`, background: c.red, transform: 'rotate(-12deg)', borderRadius: 8}} />
          </div>
          <svg width={150} height={80} style={{opacity: useIn(a07)}}><path d="M0 40 H130 M100 8 L134 40 L100 72" stroke={c.gold} strokeWidth={10} fill="none" strokeDasharray={260} strokeDashoffset={260 * (1 - useIn(a07))} /></svg>
          <div style={{transform: `scale(${0.6 + 0.4 * k})`, opacity: Math.min(1, k * 1.5)}}>
            <div style={{...T, fontSize: 380, lineHeight: 1, color: c.gold, textShadow: shadow}}>33</div><div style={{...B, fontSize: 48, textAlign: 'center'}}>yoshda</div>
          </div>
        </div>
        <Rise at={a07 + 0.2} style={{...T, fontWeight: 800, fontSize: 64, marginTop: 14}}>2007-YIL</Rise>
      </Mid>
    </Bg>
  );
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
/** Concert marathon: one tile per day, lighting up as the narrator counts. */
const Calendar: React.FC<P> = ({bgClip, year, name, from, month2, n, a, b, range}) => {
  const f = useCurrentFrame() / 30;
  const lit = interpolate(f, [a, b], [0, n], clamp);
  const cols = 8;
  const days = Array.from({length: n}, (_, i) => (from ? (month2 && from + i > 30 ? from + i - 30 : from + i) : i + 1));
  return (
    <Bg clip={bgClip} dim={0.6}>
      <AbsoluteFill style={{flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 100, paddingBottom: 90}}>
        <div style={{width: 640}}>
          <Rise at={0.05} style={{...T, fontSize: 60, color: c.gold}}>{year}-YIL</Rise>
          <Rise at={0.3} style={{...T, fontWeight: 800, fontSize: 70, lineHeight: 1.1}}>«{name}»</Rise>
          <Rule at={0.6} w={300} />
          <div style={{display: 'flex', alignItems: 'baseline', gap: 24}}><div style={{...T, fontSize: 250, lineHeight: 1.05}}>{Math.round(lit)}</div><div style={{...T, fontSize: 84, color: c.gold}}>KUN</div></div>
          {range ? <Rise at={a} style={{...B, fontSize: 42}}>{range}</Rise> : null}
        </div>
        <div style={{display: 'grid', gridTemplateColumns: `repeat(${cols}, 104px)`, gap: 13}}>
          {days.map((d, i) => {
            const k = interpolate(lit, [i, i + 1], [0, 1], clamp);
            return <div key={i} style={{height: 104, borderRadius: 14, background: `rgba(232,176,75,${0.1 + 0.86 * k})`, border: '2px solid rgba(232,176,75,.6)', transform: `scale(${1 + 0.16 * Math.sin(Math.PI * k)})`, display: 'flex', alignItems: 'center', justifyContent: 'center', ...T, fontSize: 40, color: k > 0.5 ? c.ink : '#cbb'}}>{d}</div>;
          })}
        </div>
      </AbsoluteFill>
    </Bg>
  );
};
const Bars: React.FC<P> = ({bgClip}) => {
  const items = [{y: 2009, n: 21}, {y: 2010, n: 19}, {y: 2011, n: 31}];
  return (
    <Bg clip={bgClip} dim={0.64}>
      <Mid pb={110}>
        <Rise at={0} style={{...T, fontWeight: 800, fontSize: 54, letterSpacing: 2}}>KETMA-KET KONSERT KUNLARI</Rise>
        <div style={{display: 'flex', alignItems: 'flex-end', gap: 110, height: 600, marginTop: 10}}>{items.map((it, i) => <Bar key={it.y} {...it} i={i} />)}</div>
      </Mid>
    </Bg>
  );
};
const Bar: React.FC<{y: number; n: number; i: number}> = ({y, n, i}) => {
  const k = useIn(0.25 + i * 0.35);
  const best = n === 31;
  return (
    <div style={{textAlign: 'center'}}>
      <div style={{...T, fontSize: best ? 110 : 80, color: best ? c.gold : '#fff'}}>{Math.round(n * k)}</div>
      <div style={{width: 210, height: (n / 31) * 390 * k, borderRadius: '10px 10px 0 0', background: best ? `linear-gradient(${c.gold}, #9b6a1c)` : 'linear-gradient(#8fa0bf, #3b475e)', margin: '0 auto'}} />
      <div style={{...B, fontSize: 42, marginTop: 12}}>{y}</div>
    </div>
  );
};
const Albums: React.FC<P> = ({bgClip, items}) => {
  const f = useCurrentFrame() / 30;
  let pos = 0;
  (items as any[]).forEach((it, i) => { if (i) pos += spring({frame: useCurrentFrame() - s2f(it.t), fps: 30, config: {damping: 20, stiffness: 140}}); });
  const spin = f * 200;
  return (
    <Bg clip={bgClip} dim={0.5}>
      <AbsoluteFill style={{perspective: 1600}}>
        {(items as any[]).map((it, i) => {
          const d = i - pos;
          if (Math.abs(d) > 3) return null;
          const near = Math.max(0, 1 - Math.abs(d));
          return (
            <div key={i} style={{position: 'absolute', left: 960 - 210 + d * 440, top: 190, width: 420, height: 420, zIndex: 100 - Math.round(Math.abs(d) * 10), transform: `rotateY(${Math.max(-1, Math.min(1, d)) * -42}deg) scale(${0.78 + 0.3 * near})`, opacity: interpolate(Math.abs(d), [0, 1, 2.6], [1, 0.75, 0])}}>
              <div style={{position: 'absolute', right: -110 * near, top: 20, width: 380, height: 380, borderRadius: 400, background: 'repeating-radial-gradient(circle, #15171d 0 5px, #23262f 5px 8px)', transform: `rotate(${spin}deg)`}}><div style={{position: 'absolute', inset: 130, borderRadius: 200, background: c.gold}} /><div style={{position: 'absolute', left: 186, top: 60, width: 8, height: 60, background: 'rgba(255,255,255,.35)'}} /></div>
              <div style={{position: 'absolute', inset: 0, borderRadius: 10, background: `linear-gradient(145deg, hsl(${(i * 47 + 210) % 360} 45% 30%), #0d1018)`, border: '2px solid rgba(255,255,255,.22)', boxShadow: shadow, padding: 34, display: 'flex', flexDirection: 'column', justifyContent: 'space-between'}}>
                <div style={{...B, fontSize: 26, letterSpacing: 4, color: c.gold}}>ALBOM · {it.y}</div>
                <div style={{...T, fontSize: 56, lineHeight: 1.08}}>{it.title}</div>
                <div style={{...B, fontSize: 25, opacity: 0.8}}>Ozodbek Nazarbekov</div>
              </div>
            </div>
          );
        })}
      </AbsoluteFill>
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
/** Social-media noise, deliberately abstract: no strangers on screen. */
const Noise: React.FC<P> = ({calm}) => {
  const f = useCurrentFrame() / 30;
  const quiet = interpolate(f, [calm, calm + 1.1], [1, 0], clamp);
  const k = useIn(calm + 0.5, 14, 110);
  return (
    <Bg>
      {Array.from({length: 34}, (_, i) => {
        const st = random(`s${i}`) * 4 - 1.5, p = Math.max(0, f - st), heart = i % 2;
        const y = 1100 - ((p * (170 + 150 * random(`v${i}`))) % 1300);
        return p > 0 ? (
          <div key={i} style={{position: 'absolute', left: 60 + random(`l${i}`) * 1750, top: y, opacity: 0.85 * quiet, transform: `scale(${0.7 + random(`k${i}`)}) rotate(${Math.sin(f * 2 + i) * 9}deg)`}}>
            {heart ? <Heart size={92} /> : <div style={{padding: '16px 26px', borderRadius: 24, background: i % 4 ? c.blue : '#8a5bd6', ...B, fontSize: 34, color: '#fff'}}>{['+1K ko\'rish', 'izoh…', '@obuna', 'STORY'][i % 4 ? (i >> 1) % 4 : 3]}</div>}
          </div>
        ) : null;
      })}
      <Mid><div style={{opacity: k, transform: `scale(${0.7 + 0.3 * k})`, textAlign: 'center'}}>
        <svg width={260} height={300} viewBox="0 0 100 115"><path d="M50 4 L92 18 V55 C92 85 70 103 50 111 C30 103 8 85 8 55 V18 Z" fill="rgba(232,176,75,.18)" stroke={c.gold} strokeWidth={4} /><path d="M50 78 C20 58 28 36 41 38 C47 39 50 45 50 45 C50 45 53 39 59 38 C72 36 80 58 50 78Z" fill={c.gold} /></svg>
        <div style={{...T, fontSize: 70}}>OILA — SHOV-SHUVDAN YIROQ</div></div></Mid>
    </Bg>
  );
};
const Heart: React.FC<{size: number; color?: string}> = ({size, color = '#e8455f'}) => <svg width={size} height={size} viewBox="0 0 100 100"><path d="M50 90 C4 58 8 16 32 16 C44 16 50 28 50 28 C50 28 56 16 68 16 C92 16 96 58 50 90Z" fill={color} /></svg>;
const Five: React.FC<P> = ({bgClip}) => (
  <Bg clip={bgClip} dim={0.6}>
    <Mid>
      <div style={{display: 'flex', gap: 46}}>{[0, 1, 2, 3, 4].map((i) => <Kid key={i} i={i} />)}</div>
      <Rise at={0.9} style={{...T, fontSize: 96, marginTop: 24}}><span style={{color: c.gold}}>5 NAFAR</span> FARZAND OTASI</Rise>
    </Mid>
  </Bg>
);
const Kid: React.FC<{i: number}> = ({i}) => {
  const k = useIn(0.15 + i * 0.14, 11, 130);
  return <svg width={220} height={250} viewBox="0 0 100 114" style={{transform: `scale(${k})`}}><circle cx={50} cy={34} r={23} fill={c.gold} /><path d="M8 110 C8 74 30 64 50 64 C70 64 92 74 92 110 Z" fill={c.gold} opacity={0.85} /></svg>;
};
const RECAP = ['Diplom — 33 yoshda', 'Ustozi — Muhriddin Xoliqov', 'Bir oylik konsert rekordi', "10 dan ortiq albom", 'Xorijiy gastrollar', '«Yoshlar» telekanali', 'Madaniyat vaziri', 'Rektor va professor', 'Qardosh davlatlar unvonlari', 'Besh farzand otasi'];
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

export const GRAPHICS: Record<string, React.FC<P>> = {Title, Chapter, Ten, Birth, MapUz, Age, Year, Calendar, Bars, Albums, Split, Noise, Five, Recap, Comment, Subscribe, Credits};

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
const Step: React.FC<P> = ({date, role, active}) => {
  const k = useIn(0.05);
  const steps = ['2017', '2018', '2020'];
  return (
    <div style={{position: 'absolute', left: 70, top: 560, opacity: useFade() * k, padding: '24px 70px 28px 34px', background: 'linear-gradient(90deg, rgba(6,8,12,.9), rgba(6,8,12,.72) 70%, rgba(6,8,12,0))', borderLeft: `6px solid ${c.gold}`}}>
      <Rise at={0.1} style={{...T, fontSize: 58, color: c.gold}}>{date}</Rise>
      <Rise at={0.35} style={{...T, fontWeight: 800, fontSize: 54}}>{role}</Rise>
      <div style={{display: 'flex', alignItems: 'center', gap: 14, margin: '16px 12px 0'}}>{steps.map((s, i) => <React.Fragment key={s}>{i ? <div style={{width: 120, height: 5, background: i <= active ? c.gold : '#667'}} /> : null}<div style={{width: 24, height: 24, borderRadius: 20, background: i <= active ? c.gold : '#667'}} /><div style={{...B, fontSize: 30, color: i <= active ? '#fff' : '#99a'}}>{s}</div></React.Fragment>)}</div>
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
export const OVERLAYS: Record<string, React.FC<P>> = {Tag, Step, Awards, Badge, Counter};
