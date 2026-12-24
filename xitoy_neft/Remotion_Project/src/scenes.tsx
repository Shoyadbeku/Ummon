import React from 'react';
import {AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {geoEquirectangular, geoMercator, geoPath, geoGraticule10} from 'd3-geo';
import {feature} from 'topojson-client';
import world from 'world-atlas/countries-50m.json';
import brent from './brent.json';
import credits from './credits.json';
import {BODY, C, FPS, HEAD} from './theme';
import {LowerThird, Rise, SourceLabel, Stage, ease, fmt, pop, ramp} from './ui';
import type * as T from './types';

const useP = () => {const f = useCurrentFrame(); const {durationInFrames: d} = useVideoConfig(); return {f, d};};

export const ClipScene: React.FC<{s: T.Clip}> = ({s}) => {
  const {f, d} = useP();
  const z = s.zoom === 'none' ? 1 : s.zoom === 'out' ? interpolate(f, [0, d], [1.07, 1.0]) : interpolate(f, [0, d], [1.0, 1.07]);
  return (
    <AbsoluteFill style={{background: '#000'}}>
      <AbsoluteFill style={{transform: `scale(${z})`}}>
        <OffthreadVideo muted src={staticFile(`clips/${s.file}`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(0,0,0,.18), transparent 22%, transparent 68%, rgba(0,0,0,.42))'}} />
      {s.big ? <BigOver big={s.big} sub={s.sub} up={/^(wind|dong|cny|kun|yang|su7|coal|dark|indq|aosh)_/.test(s.file)} /> : null}
      {s.lt ? <LowerThird {...s.lt} /> : null}
      <SourceLabel text={s.label} date={s.date} />
    </AbsoluteFill>
  );
};

const BigOver: React.FC<{big: string; sub?: string; up?: boolean}> = ({big, sub, up}) => {
  const f = useCurrentFrame();
  const p = ramp(f, 3, 18);
  return (
    <AbsoluteFill style={{justifyContent: up ? 'flex-start' : 'flex-end', padding: up ? '170px 0 0 90px' : '0 0 128px 90px', background: up ? 'linear-gradient(180deg, rgba(0,0,0,.5), transparent 50%)' : undefined}}>
      <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 124, lineHeight: 1.05, color: C.ink, textShadow: '0 4px 40px rgba(0,0,0,.75)', clipPath: `inset(-10% ${(1 - p) * 100}% -20% 0)`, maxWidth: 1500}}>{big}</div>
      {sub ? <Rise d={9} style={{fontFamily: BODY, fontWeight: 600, fontSize: 36, color: C.oil, marginTop: 10, textShadow: '0 2px 18px rgba(0,0,0,.9)', maxWidth: 1300}}>{sub}</Rise> : null}
    </AbsoluteFill>
  );
};

export const HeadlineScene: React.FC<{s: T.Headline}> = ({s}) => {
  const {f, d} = useP();
  const n = s.items.length; const step = d / n;
  return (
    <Stage src="Haqiqiy sarlavhalar, havolalar video tavsifida">
      {s.items.map((it, i) => {
        const p = pop(f, i * step); if (f < i * step - 1) return null;
        const after = Math.max(0, Math.min(1, (f - (i + 1) * step) / 14)) * (i < n - 1 ? 1 : 0);
        return (
          <AbsoluteFill key={i} style={{alignItems: 'center', justifyContent: 'center', perspective: 1600}}>
            <div style={{width: 1340, background: '#f1ece1', color: '#15130f', padding: '54px 64px 58px', transform: `translateY(${(1 - p) * 420 - after * 60}px) rotate(${(i % 2 ? 1 : -1) * 1.1}deg) scale(${(1 + f * 0.0004) * (1 - after * 0.06)})`, opacity: Math.min(1, p * 1.4), filter: after ? `brightness(${1 - after * 0.5})` : undefined, boxShadow: '0 40px 90px rgba(0,0,0,.6)'}}>
              <div style={{display: 'flex', justifyContent: 'space-between', borderBottom: '3px solid #15130f', paddingBottom: 14, fontFamily: BODY, fontWeight: 600, fontSize: 28}}><span>{it.pub}</span><span>{it.date}</span></div>
              <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 66, lineHeight: 1.18, marginTop: 28}}>{it.title}</div>
              <div style={{fontFamily: BODY, fontSize: 32, lineHeight: 1.4, marginTop: 24, color: '#7a2a1e', fontWeight: 600}}>{it.uz}</div>
            </div>
          </AbsoluteFill>
        );
      })}
    </Stage>
  );
};

/** Bosh grafik motiv: dunyoning kunlik 100 mln barreli, 100 ta bochka */
export const LedgerScene: React.FC<{s: T.Ledger}> = ({s}) => {
  const {f, d} = useP();
  const at = Math.min(d * 0.3, 40);
  const gap = interpolate(f, [at, at + 34], [s.from, s.to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease});
  return (
    <Stage title={s.note2 ?? 'Dunyoning kunlik nefti: 100 mln barrel'}>
      <div style={{position: 'absolute', left: 120, top: 236, width: 1000, display: 'grid', gridTemplateColumns: 'repeat(20, 1fr)', gap: '14px 10px'}}>
        {Array.from({length: 100}).map((_, i) => {
          const miss = Math.max(0, Math.min(1, gap - (99 - i)));
          const a = ramp(f, i * 0.12, i * 0.12 + 10);
          return (
            <div key={i} style={{height: 96, opacity: a, position: 'relative'}}>
              <div style={{position: 'absolute', inset: 0, borderRadius: '9px / 7px', border: `2px solid ${miss > 0.5 ? C.red : 'transparent'}`, opacity: miss}} />
              <div style={{position: 'absolute', inset: 0, borderRadius: '9px / 7px', background: `linear-gradient(90deg,#8d6014,${C.oil} 45%,#a8741a)`, opacity: 1 - miss, transform: `translateY(${miss * 26}px)`}}>
                <div style={{position: 'absolute', left: 0, right: 0, top: 30, height: 4, background: 'rgba(0,0,0,.3)'}} /><div style={{position: 'absolute', left: 0, right: 0, bottom: 30, height: 4, background: 'rgba(0,0,0,.3)'}} />
              </div>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 1210, top: 226, width: 590}}>
        <div style={{fontSize: 30, color: C.dim, fontWeight: 600}}>{gap > 0.05 ? 'Kunlik taqchillik' : 'Talab va taklif teng'}</div>
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 190, lineHeight: 1.1, color: gap > 0.05 ? C.red : C.oil}}>{gap > 0.05 ? '−' : ''}{fmt(gap > 0.05 ? gap : 100, gap % 1 > 0.04 && gap % 1 < 0.96 ? 1 : 0)}</div>
        <div style={{fontSize: 34, fontWeight: 600, marginBottom: 30}}>mln barrel / kun</div>
        {s.rows.map((r, i) => (
          <Rise key={i} d={i === s.rows.length - 1 ? at : 4 + i * 4} style={{display: 'flex', justifyContent: 'space-between', borderTop: `2px solid ${C.line}`, padding: '15px 0', fontSize: 31}}>
            <span style={{color: i === s.rows.length - 1 ? C.ink : C.dim}}>{r.txt}</span>
            <span style={{fontFamily: HEAD, fontWeight: 700, color: r.val < 0 ? C.red : C.oil}}>{r.val > 0 ? '+' : '−'}{fmt(Math.abs(r.val), r.val % 1 ? 1 : 0)}</span>
          </Rise>
        ))}
      </div>
    </Stage>
  );
};

const geo = feature(world as any, (world as any).objects.countries) as any;
const LAKE = '#10161b';
export const MapScene: React.FC<{s: T.MapS}> = ({s}) => {
  const {f, d} = useP();
  const v = s.view; const seg = v.length > 1 ? interpolate(f, [0, d * 0.8], [0, v.length - 1], {extrapolateRight: 'clamp', easing: ease}) : 0;
  const a = Math.min(Math.floor(seg), Math.max(0, v.length - 2)); const u = seg - a; const A = v[a]; const B = v[a + 1] ?? A;
  const drift = 1 + f * 0.00022;
  const [lon, lat, sc] = [A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, A[2] * Math.pow(B[2] / A[2], u) * drift];
  const pr = geoMercator().center([lon, lat]).scale(sc).translate([960, 540]).clipExtent([[-40, -40], [1960, 1120]]);
  const path = geoPath(pr);
  const near = geo.features;
  return (
    <AbsoluteFill style={{background: LAKE, fontFamily: BODY, color: C.ink}}>
      <svg width={1920} height={1080}>
        <path d={path(geoGraticule10()) ?? ''} stroke="#1c252c" fill="none" />
        {near.map((c: any, i: number) => {
          const n = c.properties.name; const h = s.hi?.includes(n); const h2 = s.hi2?.includes(n);
          const p = path(c); if (!p) return null;
          return <path key={i} d={p} fill={h ? '#7a2b20' : h2 ? '#6b4d14' : '#262f36'} stroke={h ? C.red : h2 ? C.oil : '#3a464f'} strokeWidth={h || h2 ? 2.2 : 0.9} />;
        })}
        {s.routes?.map((r, i) => {
          const p = ramp(f, (r.at ?? 0.3) * FPS, (r.at ?? 0.3) * FPS + 40);
          const dd = path({type: 'LineString', coordinates: r.pts} as any) ?? '';
          const col = C[r.col ?? 'oil'];
          return <g key={i}><path d={dd} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} stroke={col} strokeWidth={9} strokeLinejoin="round" strokeLinecap="round" fill="none" opacity={p > 0 ? 1 : 0} /><path d={dd} stroke="#fff" strokeWidth={3} strokeDasharray="3 26" strokeDashoffset={-f * 1.6} fill="none" opacity={p > 0.98 ? 0.8 : 0} strokeLinecap="round" /></g>;
        })}
        {s.cut ? (() => {const q = pr(s.cut)!; const p = pop(f, 14); return <g transform={`translate(${q[0]},${q[1]}) scale(${p})`}><circle r={44} fill="rgba(216,64,47,.25)" stroke={C.red} strokeWidth={6} /><path d="M-20-20L20 20M20-20L-20 20" stroke={C.red} strokeWidth={10} strokeLinecap="round" /></g>;})() : null}
      </svg>
      {s.pts?.map((pt, i) => {
        const q = pr(pt.ll); if (!q) return null; const o = ramp(f, (pt.at ?? 0) * FPS, (pt.at ?? 0) * FPS + 12); const L = pt.side === 'l';
        return (
          <div key={i} style={{position: 'absolute', left: q[0], top: q[1], opacity: o}}>
            <div style={{position: 'absolute', left: -8, top: -8, width: 16, height: 16, borderRadius: 16, background: C.oil, boxShadow: `0 0 0 ${6 + 5 * Math.sin(f / 9)}px rgba(224,160,43,.25)`}} />
            <div style={{position: 'absolute', [L ? 'right' : 'left']: 24, top: -26, whiteSpace: 'nowrap', fontFamily: HEAD, fontWeight: 500, fontSize: 38, textShadow: '0 0 10px #000,0 0 18px #000'}}>{pt.txt}</div>
          </div>
        );
      })}
      {s.title ? <Rise style={{position: 'absolute', left: 90, bottom: 110, fontFamily: HEAD, fontWeight: 700, fontSize: 76, lineHeight: 1.15, maxWidth: 1250, textShadow: '0 0 30px #000,0 0 12px #000'}}>{s.title}</Rise> : null}
      <AbsoluteFill style={{boxShadow: 'inset 0 0 240px rgba(0,0,0,.65)'}} />
      <SourceLabel text="Xarita: Natural Earth" />
    </AbsoluteFill>
  );
};

export const ChartScene: React.FC<{s: T.Chart}> = ({s}) => {
  const {f, d} = useP();
  const D = (brent as [string, number][]).filter(([x]) => x >= s.from && x <= s.to);
  const W = 1560, H = 610, X = 190, Y = 260; const lo = 50, hi = 140;
  const px = (i: number) => X + (i / (D.length - 1)) * W; const py = (v: number) => Y + H - ((v - lo) / (hi - lo)) * H;
  const k = interpolate(f, [6, Math.min(d - 20, 90)], [0, D.length - 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const i0 = Math.floor(k); const cur = D[i0];
  const pts = D.slice(0, i0 + 1).map(([, v], i) => `${px(i)},${py(v)}`).join(' ');
  const mon = ['yan', 'fev', 'mar', 'apr', 'may', 'iyn', 'iyl', 'avg', 'sen', 'okt', 'noy', 'dek'];
  return (
    <Stage title={s.title} src="Ma'lumot: EIA / FRED, Brent">
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        {[60, 80, 100, 120, 140].map((g) => <g key={g}><line x1={X} x2={X + W} y1={py(g)} y2={py(g)} stroke={C.line} strokeWidth={2} /><text x={X - 20} y={py(g) + 10} fill={C.dim} fontSize={28} textAnchor="end" fontFamily={BODY}>${g}</text></g>)}
        {D.map(([x], i) => i > 0 && x.slice(5, 7) !== D[i - 1][0].slice(5, 7) ? <text key={x} x={px(i)} y={Y + H + 46} fill={C.dim} fontSize={28} fontFamily={BODY}>{mon[+x.slice(5, 7) - 1]}</text> : null)}
        {s.ref ? <g><line x1={X} x2={X + W * ramp(f, 4, 30)} y1={py(s.ref.v)} y2={py(s.ref.v)} stroke={C.blue} strokeWidth={5} strokeDasharray="14 10" /><text x={X + 24} y={py(s.ref.v) - 18} fill={C.blue} fontSize={34} fontWeight={600} fontFamily={BODY}>{s.ref.txt}</text></g> : null}
        <polyline points={`${px(0)},${Y + H} ${pts} ${px(i0)},${Y + H}`} fill="rgba(224,160,43,.14)" />
        <polyline points={pts} fill="none" stroke={C.oil} strokeWidth={7} strokeLinejoin="round" />
        {s.mark?.map((m) => {const i = D.findIndex(([x]) => x >= m.d); if (i < 0 || i > i0) return null; return <g key={m.d}><line x1={px(i)} x2={px(i)} y1={Y} y2={Y + H} stroke={C.red} strokeWidth={3} /><text x={px(i) + 14} y={Y + 30} fill={C.ink} fontSize={32} fontWeight={600} fontFamily={BODY}>{m.txt}</text></g>;})}
        <circle cx={px(i0)} cy={py(cur[1])} r={13} fill={C.oil} stroke={C.bg} strokeWidth={5} />
      </svg>
      <div style={{position: 'absolute', right: 120, top: 84, fontFamily: HEAD, fontWeight: 700, fontSize: 96, lineHeight: 1, color: C.oil}}>${fmt(cur[1], 0)}</div>
    </Stage>
  );
};

export const BarsScene: React.FC<{s: T.Bars}> = ({s}) => {
  const f = useCurrentFrame(); const mx = Math.max(...s.items.map((i) => i.v)); const n = s.items.length; const h = Math.min(230, 660 / n);
  return (
    <Stage title={s.title} src={s.src}>
      <div style={{position: 'absolute', left: 120, right: 120, top: 190, bottom: 110, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
        {s.items.map((it, i) => {
          const at = (it.at ?? i * 0.35) * FPS; const p = ramp(f, at, at + 28); const w = Math.max(10, (it.v / mx) * 980) * p;
          return (
            <div key={i} style={{height: h, display: 'flex', alignItems: 'center', opacity: ramp(f, at - 4, at + 6)}}>
              <div style={{width: 360, fontSize: 42, fontWeight: 600, paddingRight: 24}}>{it.n}</div>
              <div style={{width: w, height: h * 0.56, background: C[it.col ?? 'oil']}} />
              <div style={{marginLeft: 22, fontFamily: HEAD, fontWeight: 700, fontSize: n < 4 ? 84 : 60, whiteSpace: 'nowrap'}}>{it.txt}</div>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 120, bottom: 54, fontSize: 27, color: C.dim}}>{s.unit}</div>
    </Stage>
  );
};

export const BigScene: React.FC<{s: T.Big}> = ({s}) => {
  const {f, d} = useP(); const p = ramp(f, 4, 38);
  return (
    <Stage src={s.src}>
      <AbsoluteFill style={{justifyContent: 'center', paddingLeft: 150, paddingRight: 150, transform: `scale(${1 + (f / d) * 0.035})`, transformOrigin: '20% 50%'}}>
        {s.num !== undefined ? <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 300, lineHeight: 1.08, color: C.oil, whiteSpace: 'nowrap'}}>{s.pre}{fmt(s.num * p, s.dec ?? 0)}<span style={{fontSize: 130}}>{s.suf ? ' ' + s.suf : ''}</span></div> : null}
        <Rise d={8} style={{fontFamily: HEAD, fontWeight: s.num !== undefined ? 500 : 700, fontSize: s.num !== undefined ? 66 : 104, lineHeight: 1.2, maxWidth: 1500, whiteSpace: 'pre-line'}}>{s.txt}</Rise>
      </AbsoluteFill>
    </Stage>
  );
};

export const ListScene: React.FC<{s: T.List}> = ({s}) => {
  const f = useCurrentFrame();
  return (
    <Stage title={s.title}>
      <div style={{position: 'absolute', left: 120, right: 120, top: 190, bottom: 90, display: 'flex', flexDirection: 'column', justifyContent: 'center'}}>
        {s.items.map((t, i) => {
          const on = s.on < 0 ? f > i * 14 : i === s.on; const past = s.done ? i <= s.on : i < s.on; const p = ramp(f, s.on < 0 ? i * 14 : on ? 6 : 0, (s.on < 0 ? i * 14 : on ? 6 : 0) + 16);
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 40, padding: '24px 34px', marginBottom: 14, background: on ? `rgba(224,160,43,${0.16 * p})` : 'transparent', opacity: s.on < 0 ? p : on ? 1 : past ? 0.75 : 0.34, transform: `translateX(${on ? p * 22 : 0}px)`}}>
              <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 82, width: 80, color: on || past ? C.oil : C.dim, lineHeight: 1.1}}>{i + 1}</div>
              <div style={{fontFamily: HEAD, fontWeight: 500, fontSize: 56, lineHeight: 1.2}}>{t}</div>
            </div>
          );
        })}
      </div>
    </Stage>
  );
};

export const FlowScene: React.FC<{s: T.Flow}> = ({s}) => {
  const f = useCurrentFrame(); const n = s.nodes.length; const w = 1680 / n;
  return (
    <Stage title={s.title} src={s.src}>
      <div style={{position: 'absolute', left: 120, top: 440, width: 1680, display: 'flex'}}>
        {s.nodes.map((nd, i) => {
          const p = ramp(f, nd.at * FPS, nd.at * FPS + 16); const bad = s.bad === i;
          return (
            <div key={i} style={{width: w, position: 'relative', opacity: p}}>
              {i < n - 1 ? <div style={{position: 'absolute', left: 62, top: 26, height: 8, width: (w - 62) * ramp(f, nd.at * FPS + 10, nd.at * FPS + 34), background: C.line, overflow: 'hidden'}}><div style={{position: 'absolute', left: ((f * 5) % (w + 60)) - 60, width: 60, height: 8, background: C.oil}} /></div> : null}
              <div style={{width: 60, height: 60, borderRadius: 60, background: bad ? C.red : C.oil, transform: `scale(${pop(f, nd.at * FPS)})`}} />
              <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: n > 4 ? 56 : 68, lineHeight: 1.12, marginTop: 38, paddingRight: 30, color: bad ? C.red : C.ink}}>{nd.t}</div>
              {nd.s ? <div style={{fontSize: 34, lineHeight: 1.35, color: C.dim, marginTop: 16, paddingRight: 40}}>{nd.s}</div> : null}
            </div>
          );
        })}
      </div>
    </Stage>
  );
};

export const TitleScene: React.FC<{s: T.Title}> = ({s}) => {
  const {f, d} = useP(); const p = ramp(f, 4, 26);
  return (
    <AbsoluteFill style={{background: C.bg}}>
      {s.file ? <AbsoluteFill style={{transform: `scale(${1.04 + (f / d) * 0.05})`, filter: 'brightness(.42) saturate(.6)'}}><OffthreadVideo muted src={staticFile(`clips/${s.file}`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></AbsoluteFill> : null}
      <AbsoluteFill style={{justifyContent: 'center', paddingLeft: 140}}>
        {s.no ? <div style={{fontFamily: BODY, fontWeight: 600, fontSize: 38, color: C.oil, opacity: p}}>{s.no}</div> : null}
        <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 150, lineHeight: 1.12, color: C.ink, maxWidth: 1600, clipPath: `inset(-5% ${(1 - p) * 100}% -12% 0)`}}>{s.txt}</div>
      </AbsoluteFill>
      {s.label ? <SourceLabel text={s.label} /> : null}
    </AbsoluteFill>
  );
};

/** Tuz g'ori / qoya g'or kesimi: illustrativ sxema (arxiv kadri emas) */
export const CavesScene: React.FC<{s: T.Caves}> = ({s}) => {
  const f = useCurrentFrame();
  return (
    <Stage title={s.title} src={s.src ?? 'Illustrativ sxema'}>
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <rect x={0} y={370} width={1920} height={710} fill="#1a1713" /><rect x={0} y={370} width={1920} height={10} fill="#4a4032" />
        {[470, 600, 740, 890].map((y, i) => <path key={y} d={`M0 ${y} Q480 ${y + 20 - i * 9} 960 ${y} T1920 ${y}`} stroke="#2b251d" strokeWidth={5} fill="none" />)}
        {[0, 1, 2, 3, 4].map((i) => {
          const x = 210 + i * 340; const p = ramp(f, 8 + i * 6, 60 + i * 6); const top = 620, h = 330;
          return <g key={i}><line x1={x + 70} x2={x + 70} y1={340} y2={top + 10} stroke={C.dim} strokeWidth={8} /><rect x={x + 48} y={318} width={44} height={52} fill={C.dim} />
            <clipPath id={`c${i}`}><rect x={x} y={top} width={140 + 60} height={h} rx={64} /></clipPath>
            <rect x={x} y={top} width={200} height={h} rx={64} fill="#0b0a08" stroke="#5c4f3c" strokeWidth={5} />
            <g clipPath={`url(#c${i})`}><path d={`M${x - 20} ${top + h} V${top + h - p * 285 + 6 * Math.sin(f / 14 + i)} Q${x + 60} ${top + h - p * 285 - 9 * Math.sin(f / 12)} ${x + 220} ${top + h - p * 285 + 5 * Math.cos(f / 13)} V${top + h} Z`} fill={C.oil} opacity={0.92} /></g></g>;
        })}
      </svg>
    </Stage>
  );
};

export const CreditsScene: React.FC = () => {
  const {f, d} = useP(); const col = Math.ceil(credits.length / 3);
  return (
    <Stage title="Video manbalari / Footage sources">
      <div style={{position: 'absolute', left: 120, right: 120, top: 200, display: 'flex', gap: 50, opacity: 1 - ramp(f, d - 16, d - 2)}}>
        {[0, 1, 2].map((c) => <div key={c} style={{flex: 1}}>{credits.slice(c * col, (c + 1) * col).map((t, i) => <Rise key={t} d={6 + i + c * 4} style={{fontSize: 23, lineHeight: 1.25, padding: '5px 0', borderBottom: `1px solid ${C.line}`}}>{t}</Rise>)}</div>)}
      </div>
    </Stage>
  );
};
