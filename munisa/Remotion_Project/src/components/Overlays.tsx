import React from 'react';
import {AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {geoNaturalEarth1, geoPath, geoInterpolate, geoMercator} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import type {Overlay} from '../types';
import {COLORS, SANS, SERIF} from '../theme';

const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const out = Easing.out(Easing.cubic);
const shadow = '0 4px 28px rgba(0,0,0,.75)';
const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

const useIO = (len: number, inF = 14, outF = 9) => {
  const f = useCurrentFrame();
  const i = interpolate(f, [0, inF], [0, 1], {...cl, easing: out});
  const o = interpolate(f, [len - outF, len], [1, 0], cl);
  return {f, i, o};
};

/** Text rising out of a mask, word by word */
const Rise: React.FC<{text: string; delay?: number; step?: number; style?: React.CSSProperties}> = ({text, delay = 0, step = 3, style}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig();
  return <div style={{...style, display: 'flex', flexWrap: 'wrap', columnGap: '0.27em'}}>
    {text.split(' ').map((w, i) => {
      const s = spring({frame: f - delay - i * step, fps, config: {damping: 18, stiffness: 120, mass: 0.7}});
      return <span key={i} style={{display: 'inline-block', overflow: 'hidden', padding: '0.08em 0', margin: '-0.08em 0'}}>
        <span style={{display: 'inline-block', transform: `translateY(${(1 - s) * 115}%)`}}>{w}</span></span>;
    })}
  </div>;
};

const Scrim: React.FC<{o: number; side?: 'left' | 'bottom'}> = ({o, side = 'left'}) => (
  <AbsoluteFill style={{opacity: o, background: side === 'left'
    ? 'linear-gradient(90deg, rgba(8,4,12,.86) 0%, rgba(8,4,12,.55) 34%, rgba(8,4,12,0) 66%)'
    : 'linear-gradient(0deg, rgba(8,4,12,.85) 0%, rgba(8,4,12,.35) 34%, rgba(8,4,12,0) 58%)'}} />
);

const Title: React.FC<{len: number}> = ({len}) => {
  const {f, i, o} = useIO(len, 20);
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} side="bottom" />
    <div style={{position: 'absolute', left: 120, bottom: 170, color: '#fff', textShadow: shadow}}>
      <Rise text="Munisa Rizayeva" style={{fontFamily: SERIF, fontWeight: 700, fontSize: 168, lineHeight: 1}} />
      <div style={{height: 4, width: 620 * interpolate(f, [12, 34], [0, 1], {...cl, easing: out}), background: COLORS.gold, margin: '22px 0 20px'}} />
      <Rise text="Siz bilmagan 10 ta fakt" delay={14} style={{fontFamily: SANS, fontWeight: 600, fontSize: 52, color: COLORS.gold}} />
    </div></AbsoluteFill>;
};

const Fact: React.FC<{len: number; n: number; title: string}> = ({len, n, title}) => {
  const {f, i, o} = useIO(len, 10); const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 15, stiffness: 110}});
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} />
    <div style={{position: 'absolute', left: 110, top: 0, bottom: 0, display: 'flex', alignItems: 'center', gap: 54, color: '#fff', textShadow: shadow}}>
      <div style={{fontFamily: SERIF, fontWeight: 700, fontSize: 400, lineHeight: 0.8, color: COLORS.gold, transform: `translateX(${(1 - s) * -160}px) scale(${0.85 + 0.15 * s})`, opacity: Math.min(1, s * 1.5), fontVariantNumeric: 'lining-nums'}}>{n}</div>
      <div style={{width: 4, height: 260 * s, background: 'rgba(255,255,255,.7)'}} />
      <Rise text={title} delay={7} step={4} style={{fontFamily: SANS, fontWeight: 800, fontSize: 74, lineHeight: 1.12, maxWidth: 760}} />
    </div></AbsoluteFill>;
};

const Lower: React.FC<{len: number; name: string; role: string}> = ({len, name, role}) => {
  const {i, o} = useIO(len);
  return <AbsoluteFill style={{opacity: o}}><div style={{position: 'absolute', left: 90, bottom: 120, color: '#fff', clipPath: `inset(0 ${(1 - i) * 100}% 0 0)`,
    background: 'linear-gradient(90deg, rgba(8,4,12,.82), rgba(8,4,12,.5))', borderLeft: `6px solid ${COLORS.gold}`, padding: '20px 40px 22px 30px'}}>
    <div style={{fontFamily: SERIF, fontWeight: 700, fontSize: 66, lineHeight: 1.05}}>{name}</div>
    <div style={{fontFamily: SANS, fontWeight: 500, fontSize: 31, color: COLORS.gold, marginTop: 6}}>{role}</div></div></AbsoluteFill>;
};

const Big: React.FC<{len: number; text: string; sub?: string; at?: number}> = ({len, text, sub, at = 0}) => {
  const {i, o} = useIO(len);
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} />
    <div style={{position: 'absolute', left: 110, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', color: '#fff', textShadow: shadow, maxWidth: 1050}}>
      <Rise text={text} delay={at} style={{fontFamily: SERIF, fontWeight: 700, fontSize: 128, lineHeight: 1.02, fontVariantNumeric: 'lining-nums'}} />
      {sub ? <Rise text={sub} delay={at + 10} step={2} style={{fontFamily: SANS, fontWeight: 600, fontSize: 44, color: COLORS.gold, marginTop: 22}} /> : null}
    </div></AbsoluteFill>;
};

const Counter: React.FC<{len: number; from?: number; to: number; prefix?: string; suffix?: string; label: string; dur?: number}> = ({len, from = 0, to, prefix = '', suffix = '', label, dur = 34}) => {
  const {f, i, o} = useIO(len);
  const v = f >= dur ? to : interpolate(f, [0, dur], [from, to], {...cl, easing: Easing.out(Easing.exp)});
  const pop = interpolate(f, [dur - 6, dur, dur + 8], [1, 1.05, 1], cl);
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} side="bottom" />
    <div style={{position: 'absolute', left: 110, bottom: 130, color: '#fff', textShadow: shadow, opacity: i}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 190, lineHeight: 1, letterSpacing: '-0.03em', fontVariantNumeric: 'tabular-nums', transform: `scale(${pop})`, transformOrigin: '0 100%'}}>
        <span style={{color: COLORS.gold}}>{prefix}</span>{fmt(v)}<span style={{color: COLORS.gold}}>{suffix}</span></div>
      <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 42, marginTop: 16}}>{label}</div>
    </div></AbsoluteFill>;
};

const Range: React.FC<{len: number}> = ({len}) => {
  const {f, i, o} = useIO(len);
  const w = interpolate(f, [22, 78], [0, 1], {...cl, easing: Easing.inOut(Easing.cubic)});
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} side="bottom" />
    <div style={{position: 'absolute', left: 110, right: 110, bottom: 160, color: '#fff', fontFamily: SANS, textShadow: shadow, opacity: i}}>
      <div style={{fontWeight: 600, fontSize: 42, marginBottom: 26}}>Instagram storiesda bitta reklama</div>
      <div style={{position: 'relative', height: 14, background: 'rgba(255,255,255,.2)', width: 1500}}>
        <div style={{position: 'absolute', left: '35%', width: `${65 * w}%`, height: 14, background: COLORS.gold}} />
      </div>
      <div style={{position: 'relative', height: 120, width: 1500, fontWeight: 800, fontSize: 88, letterSpacing: '-0.02em'}}>
        <span style={{position: 'absolute', left: '35%', transform: 'translateX(-50%)', whiteSpace: 'nowrap'}}>$3 500</span>
        <span style={{position: 'absolute', left: '100%', transform: 'translateX(-88%)', whiteSpace: 'nowrap', opacity: interpolate(f, [60, 78], [0, 1], cl), color: COLORS.gold}}>$10 000</span>
      </div></div></AbsoluteFill>;
};

const countries = (feature(world as any, (world as any).objects.countries) as any).features;
const TAS: [number, number] = [69.24, 41.3], LON: [number, number] = [-0.13, 51.5];
/** Verified geography (Natural Earth): Tashkent <-> London */
const MapScene: React.FC<{len: number; reverse?: boolean; label?: string}> = ({len, reverse, label}) => {
  const {f, i, o} = useIO(len, 12);
  const proj = React.useMemo(() => geoMercator().center([36, 48]).scale(1050).translate([960, 540]), []);
  const paths = React.useMemo(() => { const g = geoPath(proj); return countries.map((c: any) => ({id: c.id, d: g(c) || ''})); }, [proj]);
  const a = reverse ? LON : TAS, b = reverse ? TAS : LON;
  const k = interpolate(f, [14, Math.min(len - 14, 84)], [0, 1], {...cl, easing: Easing.inOut(Easing.cubic)});
  const it = geoInterpolate(a, b);
  const pts = Array.from({length: 60}, (_, j) => proj(it((j / 59) * k))!);
  const [hx, hy] = pts[59]; const P = (c: [number, number]) => proj(c)!;
  const z = interpolate(f, [0, len], [1.0, 1.1], cl);
  const Dot: React.FC<{c: [number, number]; n: string; show: number; dx: number}> = ({c, n, show, dx}) => { const [x, y] = P(c); const r = (f % 40) / 40;
    return <g opacity={show}><circle cx={x} cy={y} r={10 + r * 34} fill="none" stroke={COLORS.gold} strokeWidth={3} opacity={1 - r} /><circle cx={x} cy={y} r={11} fill={COLORS.gold} />
      <text x={x + dx} y={y + 74} textAnchor="middle" fill="#fff" fontFamily="Inter" fontWeight={800} fontSize={46}>{n}</text></g>; };
  return <AbsoluteFill style={{opacity: i * o, background: '#120a18'}}>
    <svg viewBox="0 0 1920 1080" style={{transform: `scale(${z})`, width: '100%', height: '100%'}}>
      {paths.map((p: any, j: number) => <path key={j} d={p.d} fill={p.id === '860' || p.id === '826' ? '#6b3a52' : '#2a1b33'} stroke="#4b3557" strokeWidth={1.2} />)}
      <polyline points={pts.map((p) => p.join(',')).join(' ')} fill="none" stroke={COLORS.gold} strokeWidth={6} strokeLinecap="round" />
      <circle cx={hx} cy={hy} r={9} fill="#fff" />
      <Dot c={TAS} n="Toshkent" show={reverse ? interpolate(k, [0.9, 1], [0, 1], cl) : 1} dx={0} />
      <Dot c={LON} n="London" show={reverse ? 1 : interpolate(k, [0.9, 1], [0, 1], cl)} dx={0} />
    </svg>
    {label ? <div style={{position: 'absolute', left: 110, top: 100, color: '#fff'}}><Rise text={label} delay={8} style={{fontFamily: SERIF, fontWeight: 700, fontSize: 96, fontVariantNumeric: 'lining-nums'}} /></div> : null}
  </AbsoluteFill>;
};

/** Song names appear the moment each is spoken */
const Songs: React.FC<{len: number; items: [string, number][]; start: number}> = ({len, items, start}) => {
  const {f, i, o} = useIO(len); const {fps} = useVideoConfig();
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} />
    <div style={{position: 'absolute', left: 110, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 8, textShadow: shadow}}>
      {items.map(([n, at], j) => { const lf = f - (at - start) * fps; const s = spring({frame: lf, fps, config: {damping: 20, stiffness: 150}});
        const next = items[j + 1]; const cur = lf >= 0 && (!next || f < (next[1] - start) * fps);
        return <div key={n} style={{fontFamily: SERIF, fontWeight: 700, fontSize: 84, lineHeight: 1.12, color: cur ? COLORS.gold : 'rgba(255,255,255,.78)', opacity: s, transform: `translateX(${(1 - s) * -70}px)`}}>{n}</div>; })}
    </div></AbsoluteFill>;
};

const Years: React.FC<{len: number; items: {y: string; t: string; at: number}[]; start: number}> = ({len, items, start}) => {
  const {f, i, o} = useIO(len); const {fps} = useVideoConfig();
  const W = 1560; const gap = W / Math.max(1, items.length - 1);
  const last = Math.max(0, items.filter((x) => f >= (x.at - start) * fps).length - 1);
  const reach = items.reduce((acc, x, j) => j === 0 ? 0 : Math.max(acc, interpolate(f, [(x.at - start) * fps - 14, (x.at - start) * fps], [(j - 1) * gap, j * gap], cl)), 0);
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} side="bottom" />
    <div style={{position: 'absolute', left: 180, bottom: 250, width: W, height: 5, background: 'rgba(255,255,255,.22)', opacity: i}}>
      <div style={{width: reach, height: 5, background: COLORS.gold}} />
      {items.map((x, j) => { const s = spring({frame: f - (x.at - start) * fps, fps, config: {damping: 16, stiffness: 140}});
        return <div key={j} style={{position: 'absolute', left: j * gap, top: -10, transform: 'translateX(-50%)', textAlign: 'center', opacity: s, width: 420, color: '#fff', textShadow: shadow}}>
          <div style={{width: 24, height: 24, borderRadius: 12, background: COLORS.gold, margin: '0 auto', transform: `scale(${s})`}} />
          <div style={{fontFamily: SANS, fontWeight: 800, fontSize: j === last ? 92 : 72, position: 'absolute', bottom: 34, left: 0, right: 0, color: j === last ? COLORS.gold : '#fff'}}>{x.y}</div>
          <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 34, marginTop: 20, lineHeight: 1.2}}>{x.t}</div></div>; })}
    </div></AbsoluteFill>;
};

const Compare: React.FC<{len: number; at2: number}> = ({len, at2}) => {
  const {f, i, o} = useIO(len);
  const k = interpolate(f, [at2, at2 + 26], [0, 1], {...cl, easing: Easing.inOut(Easing.cubic)});
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} side="bottom" />
    <div style={{position: 'absolute', left: 110, bottom: 140, display: 'flex', alignItems: 'center', gap: 44, color: '#fff', fontFamily: SERIF, fontWeight: 700, fontSize: 130, textShadow: shadow, opacity: i}}>
      <span>Jiguli</span><span style={{width: 300 * k, height: 6, background: COLORS.gold}} />
      <span style={{color: COLORS.gold, clipPath: `inset(-20% ${(1 - k) * 100}% -20% 0)`}}>Gelendvagen</span></div></AbsoluteFill>;
};

const Langs: React.FC<{len: number}> = ({len}) => {
  const {f, i, o} = useIO(len); const {fps} = useVideoConfig();
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} />
    <div style={{position: 'absolute', left: 110, top: 0, bottom: 0, display: 'flex', alignItems: 'center', gap: 60, color: '#fff', textShadow: shadow}}>
      <div style={{fontFamily: SERIF, fontWeight: 700, fontSize: 420, lineHeight: 0.8, color: COLORS.gold, fontVariantNumeric: 'lining-nums'}}>{Math.min(5, 1 + Math.floor(Math.max(0, f - 6) / 9))}</div>
      <div><div style={{fontFamily: SANS, fontWeight: 800, fontSize: 92}}>ta til</div>
        <div style={{display: 'flex', gap: 14, marginTop: 24}}>{[0, 1, 2, 3, 4].map((j) => { const s = spring({frame: f - 6 - j * 9, fps, config: {damping: 14}}); return <div key={j} style={{width: 72, height: 14, background: COLORS.gold, transform: `scaleX(${s})`, transformOrigin: '0 0'}} />; })}</div></div>
    </div></AbsoluteFill>;
};

/** 10 weddings in one day: a clock hand lights the marks */
const Clock: React.FC<{len: number}> = ({len}) => {
  const {f, i, o} = useIO(len);
  const k = interpolate(f, [8, Math.min(len - 20, 110)], [0, 10], {...cl, easing: Easing.inOut(Easing.quad)});
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} />
    <div style={{position: 'absolute', left: 110, top: 0, bottom: 0, display: 'flex', alignItems: 'center', gap: 70, color: '#fff', textShadow: shadow, opacity: i}}>
      <svg width={430} height={430} viewBox="-215 -215 430 430">
        <circle r={200} fill="rgba(8,4,12,.55)" stroke="rgba(255,255,255,.35)" strokeWidth={4} />
        {Array.from({length: 10}, (_, j) => { const a = ((j + 1) / 10) * 2 * Math.PI - Math.PI / 2; const on = k >= j + 0.85;
          return <circle key={j} cx={Math.cos(a) * 160} cy={Math.sin(a) * 160} r={on ? 17 : 9} fill={on ? COLORS.gold : 'rgba(255,255,255,.35)'} />; })}
        <line x1={0} y1={0} x2={Math.cos((k / 10) * 2 * Math.PI - Math.PI / 2) * 122} y2={Math.sin((k / 10) * 2 * Math.PI - Math.PI / 2) * 122} stroke="#fff" strokeWidth={8} strokeLinecap="round" />
        <circle r={12} fill="#fff" /></svg>
      <div><div style={{fontFamily: SANS, fontWeight: 800, fontSize: 200, lineHeight: 1, fontVariantNumeric: 'tabular-nums'}}>{Math.floor(k + 0.15)}<span style={{color: COLORS.gold}}>{k > 9.8 ? '+' : ''}</span></div>
        <div style={{fontFamily: SANS, fontWeight: 600, fontSize: 48}}>to‘y, bir kunning o‘zida</div></div>
    </div></AbsoluteFill>;
};

/** Typeset excerpt of the published award list; labelled as an excerpt, not as a scan of the decree */
const Decree: React.FC<{len: number}> = ({len}) => {
  const {f, i, o} = useIO(len, 18);
  const h = interpolate(f, [44, 80], [0, 100], {...cl, easing: Easing.inOut(Easing.cubic)});
  return <AbsoluteFill style={{opacity: o, alignItems: 'center', justifyContent: 'center'}}>
    <div style={{width: 1180, background: '#f4ecdd', color: '#1d1410', padding: '70px 90px 60px', transform: `translateY(${(1 - i) * 90 - f * 0.12}px) rotate(-1.2deg)`, opacity: i, boxShadow: '0 50px 120px rgba(0,0,0,.7)', fontFamily: SERIF}}>
      <div style={{fontSize: 38, fontWeight: 600}}>2026-yil 28-may</div>
      <div style={{fontSize: 66, fontWeight: 700, lineHeight: 1.12, margin: '14px 0 34px'}}>“O‘zbekiston Respublikasida xizmat ko‘rsatgan artist” faxriy unvoni</div>
      <div style={{fontSize: 50, fontWeight: 600, lineHeight: 1.3}}><span style={{backgroundImage: 'linear-gradient(#f0c24e,#f0c24e)', backgroundRepeat: 'no-repeat', backgroundSize: `${h}% 100%`, padding: '2px 8px', margin: '0 -8px'}}>Rizayeva Munisaxon Baxodirovna</span><br />“O‘zbekkonsert” davlat muassasasi xonandasi</div>
      <div style={{fontFamily: SANS, fontSize: 24, marginTop: 40, color: '#6d5a4c'}}>Mukofotlanganlar ro‘yxatidan parcha. Matn: Anhor.uz (hujjat nusxasi emas)</div>
    </div></AbsoluteFill>;
};

const Ask: React.FC<{len: number; items: [string, number][]; start: number}> = ({len, items, start}) => {
  const {f, i, o} = useIO(len); const {fps} = useVideoConfig();
  return <AbsoluteFill style={{opacity: o}}><Scrim o={i} />
    <div style={{position: 'absolute', left: 110, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 26, textShadow: shadow}}>
      {items.map(([n, at]) => { const s = spring({frame: f - (at - start) * fps, fps, config: {damping: 18}});
        return <div key={n} style={{fontFamily: SANS, fontWeight: 800, fontSize: 68, color: '#fff', opacity: s, transform: `translateX(${(1 - s) * -80}px)`, borderLeft: `8px solid ${COLORS.gold}`, paddingLeft: 30, lineHeight: 1.2}}>{n}</div>; })}
    </div></AbsoluteFill>;
};

const Note: React.FC<{len: number; text: string}> = ({len, text}) => { const {i, o} = useIO(len);
  return <div style={{position: 'absolute', left: 44, bottom: 38, opacity: i * o, fontFamily: SANS, fontWeight: 500, fontSize: 23, color: 'rgba(255,255,255,.92)', background: 'rgba(8,5,12,.66)', padding: '9px 16px'}}>{text}</div>; };

const Credits: React.FC<{len: number; groups: {group: string; items: string[]}[]}> = ({len, groups}) => {
  const {i} = useIO(len);
  const f = useCurrentFrame(); const end = interpolate(f, [len - 18, len], [1, 0], cl);
  return <AbsoluteFill style={{opacity: end, color: '#fff', padding: '64px 90px'}}>
    <Rise text="Video manbalari" style={{fontFamily: SERIF, fontWeight: 700, fontSize: 84}} />
    <div style={{opacity: i, columnCount: 4, columnGap: 40, marginTop: 30}}>
      {groups.map((g) => <div key={g.group} style={{breakInside: 'avoid', marginBottom: 18}}>
        <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 26, color: COLORS.gold, marginBottom: 5}}>{g.group}</div>
        {g.items.map((x) => <div key={x} style={{fontFamily: SANS, fontWeight: 400, fontSize: 20, lineHeight: 1.35}}>{x}</div>)}</div>)}
    </div></AbsoluteFill>;
};

const MAP: Record<string, React.FC<any>> = {title: Title, fact: Fact, lower: Lower, big: Big, counter: Counter, range: Range, map: MapScene, songs: Songs, years: Years,
  compare: Compare, langs: Langs, clock: Clock, decree: Decree, ask: Ask, note: Note, credits: Credits};
export const OverlayView: React.FC<{o: Overlay; len: number}> = ({o, len}) => { const C = MAP[o.type]; return C ? <C {...o} len={len} /> : null; };
