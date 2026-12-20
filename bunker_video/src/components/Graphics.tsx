import React, {useMemo} from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing, OffthreadVideo, staticFile, random} from 'remotion';
import {geoOrthographic, geoPath, geoGraticule10, geoInterpolate, geoDistance} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import {Icon} from './Icon';
import {FONT, SourceLabel} from './Overlays';
import type {Scene} from '../data/timeline';
import {SOURCES} from '../data/timeline';

const GOLD = '#e8b04a';
const RED = '#e5484d';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Dark animated documentary backdrop (original). */
export const GBg: React.FC<{tint?: string}> = ({tint = '#0b1626'}) => {
  const f = useCurrentFrame();
  const dots = useMemo(() => new Array(70).fill(0).map((_, i) => ({x: random('x' + i) * 1920, y: random('y' + i) * 1080, r: 0.6 + random('r' + i) * 1.8, s: 0.15 + random('s' + i) * 0.5})), []);
  return (
    <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, ${tint} 0%, #04070c 75%)`}}>
      <svg width="1920" height="1080" style={{position: 'absolute', opacity: 0.5}}>
        {dots.map((d, i) => <circle key={i} cx={d.x} cy={(d.y - f * d.s + 1080) % 1080} r={d.r} fill="#9fb4d6" opacity={0.25 + 0.25 * Math.sin(f / 20 + i)} />)}
      </svg>
      <AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(255,255,255,0.025) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.025) 1px, transparent 1px)', backgroundSize: '80px 80px'}} />
    </AbsoluteFill>
  );
};

type Item = {icon: string; label: string; at: number; strike?: number; color?: string};

/** Row of icon cards that appear in sync with the narration; optional red strike. */
const Cards: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = scene.p;
  const items: Item[] = p.items;
  const n = items.length;
  const W = n > 4 ? 300 : 340;
  return (
    <AbsoluteFill>
      <GBg tint={p.tint} />
      {p.title ? <div style={{position: 'absolute', top: 170, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 40, fontWeight: 700, color: 'rgba(255,255,255,0.75)', letterSpacing: 6, textTransform: 'uppercase', opacity: interpolate(f, [0, 12], [0, 1], clamp)}}>{p.title}</div> : null}
      <div style={{position: 'absolute', top: 330, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 34}}>
        {items.map((it, i) => {
          const lf = Math.round((it.at - scene.s) * fps);
          const s = spring({frame: f - lf, fps, config: {damping: 14, stiffness: 140}});
          const st = it.strike !== undefined ? spring({frame: f - Math.round((it.strike - scene.s) * fps), fps, config: {damping: 200}, durationInFrames: 10}) : 0;
          const col = it.color ?? p.color ?? GOLD;
          return (
            <div key={i} style={{width: W, height: 380, borderRadius: 18, background: 'linear-gradient(160deg, rgba(255,255,255,0.09), rgba(255,255,255,0.02))', border: `1px solid ${st > 0.5 ? RED : 'rgba(255,255,255,0.14)'}`,
              boxShadow: `0 30px 60px rgba(0,0,0,0.5), 0 0 ${40 * s}px ${col}22`, opacity: s, transform: `translateY(${(1 - s) * 80}px) scale(${0.9 + 0.1 * s})`,
              display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 34, position: 'relative', filter: st > 0 ? `saturate(${1 - 0.8 * st})` : undefined}}>
              <Icon name={it.icon} size={130} color={st > 0.5 ? '#9aa3ad' : col} />
              <div style={{fontFamily: FONT, fontSize: 34, fontWeight: 700, color: '#fff', textAlign: 'center', padding: '0 18px', lineHeight: 1.15}}>{it.label}</div>
              {st > 0 ? <svg width={W} height={380} style={{position: 'absolute', inset: 0}}><line x1={40} y1={340} x2={40 + (W - 80) * st} y2={340 - 300 * st} stroke={RED} strokeWidth={10} strokeLinecap="round" /></svg> : null}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Big question card. */
const Question: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 12}});
  const p = scene.p;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <GBg tint="#1a1020" />
      <div style={{fontFamily: FONT, fontSize: 380, fontWeight: 900, color: GOLD, opacity: 0.9 * s, transform: `scale(${0.6 + 0.4 * s}) rotate(${(1 - s) * -10}deg)`, textShadow: `0 0 80px ${GOLD}55`, lineHeight: 1}}>{p.big ?? '?'}</div>
      {p.text ? <div style={{position: 'relative', fontFamily: FONT, fontSize: 54, fontWeight: 700, color: '#fff', marginTop: 30, opacity: interpolate(f, [10, 25], [0, 1], clamp), maxWidth: 1400, textAlign: 'center'}}>{p.text}</div> : null}
    </AbsoluteFill>
  );
};

/** Bank balance counter vs. empty shelves / fuel. */
const Money: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = scene.p;
  const v = interpolate(f, [0, 1.6 * fps], [0, p.to], {...clamp, easing: Easing.out(Easing.cubic)});
  const fade = p.fadeAt ? interpolate(f, [(p.fadeAt - scene.s) * fps, (p.fadeAt - scene.s) * fps + 25], [1, 0.25], clamp) : 1;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <GBg tint="#0f1a12" />
      <div style={{position: 'relative', fontFamily: FONT, fontSize: 36, color: 'rgba(255,255,255,0.7)', letterSpacing: 8, textTransform: 'uppercase', marginBottom: 20}}>{p.label}</div>
      <div style={{position: 'relative', fontFamily: '"JetBrains Mono", monospace', fontSize: 150, fontWeight: 800, color: '#7ee2a8', opacity: fade, textShadow: '0 0 50px rgba(126,226,168,0.35)'}}>${Math.round(v).toLocaleString('en-US').replace(/,/g, ' ')}</div>
      {p.note ? <div style={{position: 'relative', fontFamily: FONT, fontSize: 40, color: RED, marginTop: 30, fontWeight: 700, opacity: interpolate(f, [(p.noteAt - scene.s) * fps, (p.noteAt - scene.s) * fps + 10], [0, 1], clamp)}}>{p.note}</div> : null}
    </AbsoluteFill>
  );
};

/** Value of money falling vs. essentials rising. */
const ValueShift: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = interpolate(f, [10, 2.2 * fps], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const bars = [{l: 'Pulning kuchi', a: 0.92, b: 0.12, c: RED}, {l: 'Suv va oziq-ovqat', a: 0.3, b: 0.95, c: '#4cc38a'}];
  return (
    <AbsoluteFill><GBg />
      <div style={{position: 'absolute', left: 360, right: 360, top: 280, display: 'flex', flexDirection: 'column', gap: 120}}>
        {bars.map((b, i) => (
          <div key={i}>
            <div style={{fontFamily: FONT, fontSize: 42, color: '#fff', fontWeight: 700, marginBottom: 18}}>{b.l}</div>
            <div style={{height: 54, background: 'rgba(255,255,255,0.08)', borderRadius: 27}}>
              <div style={{height: 54, width: `${(b.a + (b.b - b.a) * t) * 100}%`, background: b.c, borderRadius: 27, boxShadow: `0 0 30px ${b.c}66`}} />
            </div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/** Days in the bunker. */
const Days: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const steps: {at: number; label: string}[] = scene.p.steps;
  let cur = 0;
  steps.forEach((s, i) => { if ((s.at - scene.s) * fps <= f) cur = i; });
  const lf = (steps[cur].at - scene.s) * fps;
  const s = spring({frame: f - lf, fps, config: {damping: 14}});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <GBg tint="#141414" />
      <div style={{fontFamily: FONT, fontSize: 210, fontWeight: 900, color: '#fff', transform: `translateY(${(1 - s) * 60}px)`, opacity: s, letterSpacing: -4}}>{steps[cur].label}</div>
      <div style={{position: 'relative', display: 'flex', gap: 14, marginTop: 40}}>
        {new Array(21).fill(0).map((_, i) => <div key={i} style={{width: 34, height: 34, borderRadius: 4, background: i <= cur * 7 + Math.min(6, (f - lf) / 3) ? GOLD : 'rgba(255,255,255,0.12)'}} />)}
      </div>
    </AbsoluteFill>
  );
};

/** Words crossed out one after another, then a final word. */
const Words: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = scene.p;
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      <GBg />
      <div style={{position: 'relative', display: 'flex', gap: 70}}>
        {p.items.map((w: {text: string; at: number}, i: number) => {
          const lf = (w.at - scene.s) * fps;
          const s = spring({frame: f - lf, fps, config: {damping: 16}});
          const st = interpolate(f, [lf + 12, lf + 20], [0, 1], clamp);
          return <div key={i} style={{position: 'relative', fontFamily: FONT, fontSize: 92, fontWeight: 800, color: st > 0.5 ? '#7b8592' : '#fff', opacity: s, transform: `translateY(${(1 - s) * 40}px)`}}>
            {w.text}<div style={{position: 'absolute', left: 0, top: '52%', height: 9, width: `${st * 100}%`, background: RED, borderRadius: 5}} /></div>;
        })}
      </div>
      {p.final ? (() => {
        const lf = (p.final.at - scene.s) * fps;
        const s = spring({frame: f - lf, fps, config: {damping: 14}});
        return <div style={{position: 'relative', fontFamily: FONT, fontSize: 96, fontWeight: 900, color: GOLD, marginTop: 90, opacity: s, transform: `scale(${0.8 + 0.2 * s})`, textShadow: `0 0 50px ${GOLD}55`}}>{p.final.text}</div>;
      })() : null}
    </AbsoluteFill>
  );
};

/** Sunrise sky (illustrative, original graphic). */
const Sky: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = interpolate(f, [0, (scene.e - scene.s) * fps], [0, 1], clamp);
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, hsl(${210 - 10 * t},60%,${18 + 30 * t}%) 0%, hsl(${30 + 10 * t},80%,${30 + 30 * t}%) 100%)`}}>
      <div style={{position: 'absolute', left: 960 - 160, top: 900 - 420 * t, width: 320, height: 320, borderRadius: '50%', background: 'radial-gradient(circle, #fff6d5 0%, #ffd27a 45%, rgba(255,180,80,0) 70%)', filter: 'blur(4px)'}} />
      <svg width="1920" height="1080" style={{position: 'absolute', bottom: 0}}><path d="M0 900 L240 820 L420 870 L640 790 L900 860 L1150 780 L1400 850 L1650 800 L1920 860 L1920 1080 L0 1080 Z" fill="#0b0f14" /></svg>
    </AbsoluteFill>
  );
};

/** Network of nodes reconnecting. */
const Network: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const items: Item[] = scene.p.items;
  const cx = 960, cy = 560, R = 330;
  return (
    <AbsoluteFill><GBg />
      <svg width="1920" height="1080" style={{position: 'absolute'}}>
        {items.map((it, i) => {
          const a = -Math.PI / 2 + (i / items.length) * Math.PI * 2;
          const x = cx + Math.cos(a) * R * 1.35, y = cy + Math.sin(a) * R;
          const lf = (it.at - scene.s) * fps;
          const t = interpolate(f, [lf, lf + 15], [0, 1], clamp);
          return <line key={i} x1={cx} y1={cy} x2={cx + (x - cx) * t} y2={cy + (y - cy) * t} stroke={GOLD} strokeWidth={4} strokeDasharray="12 10" strokeDashoffset={-f * 2} opacity={0.8} />;
        })}
      </svg>
      <div style={{position: 'absolute', left: cx - 90, top: cy - 90, width: 180, height: 180, borderRadius: 90, background: 'rgba(232,176,74,0.15)', border: `2px solid ${GOLD}`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}><Icon name="bunker" size={100} color={GOLD} /></div>
      {items.map((it, i) => {
        const a = -Math.PI / 2 + (i / items.length) * Math.PI * 2;
        const x = cx + Math.cos(a) * R * 1.35, y = cy + Math.sin(a) * R;
        const s = spring({frame: f - (it.at - scene.s) * fps - 10, fps, config: {damping: 14}});
        return <div key={i} style={{position: 'absolute', left: x - 150, top: y - 80, width: 300, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: s, transform: `scale(${0.7 + 0.3 * s})`}}>
          <Icon name={it.icon} size={84} color="#fff" /><div style={{fontFamily: FONT, fontSize: 32, fontWeight: 700, color: '#fff', marginTop: 10, textAlign: 'center'}}>{it.label}</div></div>;
      })}
    </AbsoluteFill>
  );
};

// ---------------- Maps (Natural Earth via world-atlas, public domain) ----------------
const land = feature(world as any, (world as any).objects.countries) as any;
type Pin = {lon: number; lat: number; label: string; sub?: string; at?: number};

const MapScene: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = scene.p;
  const dur = (scene.e - scene.s) * fps;
  const t = interpolate(f, [0, Math.min(dur * 0.7, 3.2 * fps)], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
  const c0: [number, number] = p.from ?? [p.to[0] - 60, 10];
  const lon = c0[0] + (p.to[0] - c0[0]) * t, lat = c0[1] + (p.to[1] - c0[1]) * t;
  const scale = Number(interpolate(t, [0, 1], [Number(p.s0 ?? 430), Number(p.s1 ?? 1600)])) * (1 + 0.04 * (f / dur));
  const proj = geoOrthographic().scale(scale).translate([960, 540]).rotate([-lon, -lat]).clipAngle(90);
  const path = geoPath(proj);
  const hl: string[] = p.highlight ?? [];
  const pins: Pin[] = p.pins ?? [];
  const arcs: {from: [number, number]; to: [number, number]; label?: string}[] = p.arcs ?? [];
  const arcT = interpolate(f, [p.arcsAt ? (p.arcsAt - scene.s) * fps : dur * 0.45, (p.arcsAt ? (p.arcsAt - scene.s) * fps : dur * 0.45) + 40], [0, 1], clamp);
  return (
    <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, #0d2238 0%, #03070d 75%)'}}>
      <svg width="1920" height="1080">
        <defs><radialGradient id="oc" cx="50%" cy="45%"><stop offset="0%" stopColor="#123a5e" /><stop offset="100%" stopColor="#071a2c" /></radialGradient></defs>
        <path d={path({type: 'Sphere'} as any) ?? ''} fill="url(#oc)" stroke="rgba(120,180,255,0.35)" strokeWidth={2} />
        <path d={path(geoGraticule10()) ?? ''} fill="none" stroke="rgba(255,255,255,0.06)" />
        {land.features.map((ft: any, i: number) => (
          <path key={i} d={path(ft) ?? ''} fill={hl.includes(ft.properties.name) ? '#c99a3f' : '#2a3b4f'} stroke={hl.includes(ft.properties.name) ? '#ffd88a' : 'rgba(255,255,255,0.18)'} strokeWidth={hl.includes(ft.properties.name) ? 1.5 : 0.6} />
        ))}
        {arcs.map((a, i) => {
          const ip = geoInterpolate(a.from, a.to);
          const pts: [number, number][] = [];
          const N = 60, upto = Math.max(1, Math.round(N * Math.min(1, arcT * 1.2 - i * 0.05)));
          for (let k = 0; k <= upto; k++) pts.push(ip(k / N) as [number, number]);
          const d = geoPath(proj)({type: 'LineString', coordinates: pts} as any) ?? '';
          const end = proj(a.to);
          const km = Math.round(geoDistance(a.from, a.to) * 6371 / 100) * 100;
          return <g key={i}><path d={d} fill="none" stroke={GOLD} strokeWidth={3} strokeDasharray="10 8" opacity={0.9} />
            {end && upto >= N && a.label ? <text x={end[0]} y={end[1] - 18} fill="#fff" fontFamily="Inter" fontWeight={700} fontSize={26} textAnchor="middle" style={{paintOrder: 'stroke'}} stroke="#000" strokeWidth={5}>{a.label} · {km.toLocaleString('en-US').replace(/,/g, ' ')} km</text> : null}</g>;
        })}
        {pins.map((pn, i) => {
          const xy = proj([pn.lon, pn.lat]);
          if (!xy) return null;
          const lf: number = pn.at ? (pn.at - scene.s) * fps : dur * 0.55;
          const s = spring({frame: f - lf, fps, config: {damping: 12}});
          const pulse = (f - lf) % 40 / 40;
          return <g key={i} opacity={s}>
            <circle cx={xy[0]} cy={xy[1]} r={14 + 40 * pulse} fill="none" stroke={GOLD} strokeWidth={3} opacity={1 - pulse} />
            <circle cx={xy[0]} cy={xy[1]} r={11 * s} fill={GOLD} stroke="#fff" strokeWidth={3} />
            <text x={xy[0] + 28} y={xy[1] - 8} fill="#fff" fontFamily="Inter" fontWeight={800} fontSize={44} style={{paintOrder: 'stroke'}} stroke="#000" strokeWidth={6}>{pn.label}</text>
            {pn.sub ? <text x={xy[0] + 28} y={xy[1] + 32} fill="rgba(255,255,255,0.85)" fontFamily="Inter" fontWeight={500} fontSize={28} style={{paintOrder: 'stroke'}} stroke="#000" strokeWidth={5}>{pn.sub}</text> : null}
          </g>;
        })}
      </svg>
      <div style={{position: 'absolute', right: 50, bottom: 40, fontFamily: FONT, fontSize: 18, color: 'rgba(255,255,255,0.55)'}}>Xarita: Natural Earth (jamoat mulki)</div>
    </AbsoluteFill>
  );
};

/** Two footage panels side by side. */
const Split: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = scene.p;
  const panel = (side: any, i: number) => {
    const lf = ((side.at ?? scene.s) - scene.s) * fps;
    const s = spring({frame: f - lf, fps, config: {damping: 18}});
    return <div key={i} style={{position: 'relative', width: 930, height: 1080, overflow: 'hidden', opacity: 0.4 + 0.6 * Math.min(1, s), transform: `translateY(${(1 - s) * 20}px)`}}>
      <OffthreadVideo src={staticFile(`clips/${side.file}`)} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${1.05 + 0.05 * f / ((scene.e - scene.s) * fps)})`}} />
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(0deg, rgba(0,0,0,0.75) 0%, rgba(0,0,0,0) 45%)'}} />
      <div style={{position: 'absolute', bottom: 130, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 60, fontWeight: 900, color: i ? '#9be3b8' : GOLD, textShadow: '0 4px 20px #000', opacity: Math.min(1, s)}}>{side.label}</div>
      {side.src ? <div style={{position: 'absolute', left: 0, bottom: 0, width: '100%', height: 120}}><SourceLabel text={SOURCES[side.src].label} durationInFrames={9999} /></div> : null}
    </div>;
  };
  return <AbsoluteFill style={{background: '#000', flexDirection: 'row', justifyContent: 'space-between'}}>{[p.left, p.right].map(panel)}
    <div style={{position: 'absolute', left: 955, top: 0, width: 10, height: 1080, background: GOLD, opacity: 0.8}} /></AbsoluteFill>;
};

/** End credits: footage sources. */
const Credits: React.FC<{scene: Scene}> = ({scene}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const list: string[] = scene.p.list;
  const dur = (scene.e - scene.s) * fps;
  const y = interpolate(f, [20, dur], [0, -Math.max(0, list.length * 52 - 560)], clamp);
  return (
    <AbsoluteFill style={{background: 'linear-gradient(180deg, #05080d, #0b1320)'}}>
      <div style={{position: 'absolute', top: 90, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 56, fontWeight: 900, color: GOLD, letterSpacing: 8}}>VIDEO MANBALARI</div>
      <div style={{position: 'absolute', top: 180, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 24, color: 'rgba(255,255,255,0.6)'}}>Barcha havolalar video tavsifida · Footage sources</div>
      <div style={{position: 'absolute', top: 260, left: 0, right: 0, height: 760, overflow: 'hidden'}}>
        <div style={{transform: `translateY(${y}px)`, columnCount: 2, columnGap: 80, padding: '0 180px'}}>
          {list.map((l, i) => <div key={i} style={{fontFamily: FONT, fontSize: 28, color: '#fff', lineHeight: '52px', opacity: interpolate(f, [i * 2, i * 2 + 12], [0, 1], clamp), breakInside: 'avoid'}}>{l}</div>)}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const Graphic: React.FC<{scene: Scene}> = ({scene}) => {
  switch (scene.g) {
    case 'cards': return <Cards scene={scene} />;
    case 'question': return <Question scene={scene} />;
    case 'money': return <Money scene={scene} />;
    case 'value': return <ValueShift scene={scene} />;
    case 'days': return <Days scene={scene} />;
    case 'words': return <Words scene={scene} />;
    case 'sky': return <Sky scene={scene} />;
    case 'network': return <Network scene={scene} />;
    case 'map': return <MapScene scene={scene} />;
    case 'split': return <Split scene={scene} />;
    case 'credits': return <Credits scene={scene} />;
    default: return <GBg />;
  }
};
