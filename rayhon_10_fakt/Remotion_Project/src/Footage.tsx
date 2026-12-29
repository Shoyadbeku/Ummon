import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile} from 'remotion';
import {GOLD, INK, SANS, SERIF, DIM, IVORY, inout, lin, out, p, shadow, tl, useT} from './lib';

export type Clip = {s: string; in: number; key: string; m: string; w: number; h: number; fx: number; fy: number; id: string; l: string};
export type ShotT = {k: number; spec: string; t: number; d: number; c: Clip[]};
export const SHOTS = tl.shots as unknown as ShotT[];

type Lay = 'full' | 'cover' | 'gate' | 'tv' | 'photo';
type Tr = 'cut' | 'flash' | 'whip' | 'zoom' | 'dip' | 'iris' | 'slide';
type Treat = {lay?: Lay; tr?: Tr; x?: number; rate?: number; g?: string; z?: [number, number]; sc?: number};
/** per-shot treatment, keyed by the sentence cue that starts the shot */
const T: Record<string, Treat> = {
  '0': {lay: 'cover', z: [1.0, 1.1]}, '0+2.0': {lay: 'cover', tr: 'flash'}, '0+3.9': {lay: 'cover', tr: 'whip'}, '0+5.6': {tr: 'zoom'},
  '1': {tr: 'whip'}, '2': {tr: 'flash'}, '3': {lay: 'cover', tr: 'iris'}, '3.mashhur': {lay: 'gate'}, '4': {tr: 'dip', g: 'contrast(1.1)', z: [1.09, 1.17]}, '4.butun': {lay: 'tv', tr: 'flash', x: 230},
  '4.yoshida-0.35': {lay: 'cover', tr: 'zoom', z: [1.25, 1.5]}, '5': {lay: 'cover', tr: 'dip'}, '7': {tr: 'dip', g: 'sepia(.35) contrast(1.1)'}, '8': {lay: 'tv', tr: 'slide', x: 260},
  '8.Tamara': {lay: 'cover'}, '9': {tr: 'dip', g: 'sepia(.35) contrast(1.1)'}, '9.asos': {lay: 'gate', tr: 'slide', x: -230}, '11': {tr: 'flash', g: 'sepia(.2) contrast(1.1)'}, '11.sobiq': {g: 'sepia(.2) contrast(1.1)'},
  '12': {lay: 'photo', tr: 'slide', x: 330}, '12.filmlarda': {tr: 'whip'}, '12.28': {lay: 'cover', tr: 'whip'}, '12.davlat': {lay: 'photo', tr: 'zoom', x: 300, sc: 1.4},
  '14': {lay: 'cover', tr: 'dip'}, '15': {lay: 'gate', tr: 'zoom', x: 290}, '16': {lay: 'gate', tr: 'flash'}, '16.Rayhonning': {lay: 'cover', tr: 'slide'}, '17': {lay: 'gate', tr: 'slide'}, '17.aynan': {lay: 'cover', z: [1, 1]},
  '18': {lay: 'gate', tr: 'slide', x: -250}, '18.o‘zining': {lay: 'cover', tr: 'dip'}, '19': {tr: 'dip'}, '20': {lay: 'cover', tr: 'zoom'}, '20.bo‘lsa-da': {tr: 'cut'}, '21': {tr: 'flash'}, '21.ingliz': {tr: 'whip'}, '22': {tr: 'slide'}, '22.ikki': {tr: 'zoom'},
  '23': {lay: 'tv', tr: 'dip', x: 330}, '23.bir': {lay: 'tv', x: 330}, '24': {tr: 'slide'}, '25': {lay: 'cover', tr: 'flash'}, '26.2002': {lay: 'tv', tr: 'flash', x: 250}, '26.chinakam': {lay: 'cover', tr: 'zoom'},
  '27': {tr: 'dip', lay: 'photo'}, '27.katta': {tr: 'slide'}, '27.ilk': {tr: 'zoom'}, '27.o‘zbek': {lay: 'cover', tr: 'iris'}, '28': {tr: 'dip'}, '29': {tr: 'flash'}, '29.qo‘shiqchi': {}, '31': {tr: 'dip'}, '32': {tr: 'slide'}, '32.kutil': {tr: 'dip'}, '32.e’tib-0.5': {lay: 'cover', tr: 'whip'},
  '33': {tr: 'dip'}, '37': {tr: 'zoom'}, '37.«Izlama»': {tr: 'whip'}, '38': {lay: 'cover', tr: 'dip', z: [1.14, 1.24]}, '39': {lay: 'photo', tr: 'slide', x: 260}, '40': {lay: 'cover', tr: 'flash'}, '40.har+1.1': {lay: 'tv', tr: 'dip', x: 330},
  '41': {tr: 'dip', g: 'grayscale(.8)', z: [1.1, 1.18]}, '41.xastalik': {lay: 'photo', tr: 'dip', x: -360, g: 'grayscale(.45)'}, '42': {tr: 'dip'}, '42.ammo': {tr: 'iris'}, '43': {lay: 'cover', tr: 'slide'}, '43.singlisi': {tr: 'zoom'}, '44': {tr: 'whip'}, '44.pediatr': {tr: 'zoom'},
  '45': {lay: 'tv', tr: 'dip', x: 340}, '46': {lay: 'cover', tr: 'flash'}, '47': {lay: 'tv', tr: 'slide', x: -290}, '47.2005': {lay: 'tv', tr: 'slide', x: 290, rate: 0.77}, '48': {lay: 'cover', tr: 'flash'}, '49': {lay: 'cover', tr: 'dip'}, '49.xizmat': {lay: 'tv', tr: 'zoom', x: 300},
  '50': {lay: 'tv', tr: 'dip', x: 340}, '50.sevgi': {lay: 'cover', tr: 'zoom'}, '50.shov': {lay: 'cover'}, '51': {lay: 'tv', tr: 'flash', x: 300}, '51.yosh': {lay: 'cover', tr: 'slide'}, '52': {tr: 'iris'}, '53': {lay: 'cover', tr: 'dip'}, '53.2016': {lay: 'cover', g: 'grayscale(1) contrast(1.05)'},
  '55': {tr: 'dip'}, '55.katta': {tr: 'whip'}, '55.2026': {tr: 'zoom'}, '56': {tr: 'iris'}, '57': {tr: 'flash'}, '57.taniqli': {tr: 'slide'}, '58.xonanda': {tr: 'dip'}, '58.«Endi': {tr: 'zoom'}, '59': {tr: 'dip'}, '59.muxlis': {tr: 'slide'}, '59.muqaddas': {tr: 'slide'},
  '60': {lay: 'gate', tr: 'dip'}, '60.eng': {tr: 'flash'}, '60.bugun': {tr: 'whip'}, '60.oila': {tr: 'whip'}, '60.Rayhon': {tr: 'zoom'}, '62': {tr: 'iris'}, '62.sevimli': {lay: 'cover'}, '63': {tr: 'dip'}, '64': {tr: 'slide'}, '64.xohlasangiz': {lay: 'cover', tr: 'whip'}, '65': {tr: 'flash'}, '66': {tr: 'dip'},
};
const DUR: Record<Tr, number> = {cut: 0, flash: 0.45, whip: 0.36, zoom: 0.42, dip: 0.6, iris: 0.6, slide: 0.55};
export const trOf = (s: ShotT): Tr => T[s.spec]?.tr ?? 'cut';
const BASE: Record<string, string> = {
  sNe: 'brightness(1.32) contrast(1.06) saturate(1.12)', pTV: 'brightness(1.12) contrast(1.05) sepia(.18)', M0D: 'brightness(1.2)', FZy: 'contrast(1.02)', X_i: '', '5Sc': 'brightness(1.12)', sIG: 'brightness(.9)', fHp: 'contrast(1.02) brightness(.95)', vYo: 'saturate(.85)', kPc: 'brightness(1.08)',
};

const Vid: React.FC<{c: Clip; rate?: number; style: React.CSSProperties}> = ({c, rate = 1, style}) => (
  <OffthreadVideo muted src={staticFile(`c/${c.key}.mp4`)} playbackRate={rate} style={{...style, filter: BASE[c.s] || undefined}} />
);
/** object-position for a cover crop that never cuts the face */
export const facePos = (c: Clip, W = 1920, H = 1080) => {
  const ar = c.w / c.h, box = W / H;
  if (ar < box) { const vis = ar / box; return `50% ${100 * Math.min(1, Math.max(0, (c.fy - 0.13 * vis) / (1 - vis)))}%`; }
  const vis = box / ar; return `${100 * Math.min(1, Math.max(0, (c.fx - vis / 2) / (1 - vis || 1)))}% 50%`;
};
const Holes: React.FC<{side: 'left' | 'right'; off: number}> = ({side, off}) => (
  <div style={{position: 'absolute', [side]: 12, top: 0, bottom: 0, width: 34, overflow: 'hidden'}}>
    {Array.from({length: 16}).map((_, i) => (<div key={i} style={{position: 'absolute', top: i * 62 - 62 + (off % 62), width: 34, height: 38, borderRadius: 8, background: 'rgba(246,238,225,.86)'}} />))}
  </div>
);

const Layout: React.FC<{s: ShotT; t: number}> = ({s, t}) => {
  const c = s.c[0], q = T[s.spec] ?? {};
  const lay: Lay = q.lay ?? (c.m === 'film' ? 'cover' : 'full');
  const loc = t - s.t, prog = Math.min(1, Math.max(0, loc / (s.d + 0.4)));
  const [z0, z1] = q.z ?? (s.k % 2 ? [1.02, 1.09] : [1.09, 1.02]);
  const z = z0 + (z1 - z0) * inout(prog) * 0.6 + (z1 - z0) * prog * 0.4;
  const fill: React.CSSProperties = {width: '100%', height: '100%', objectFit: 'cover'};
  if (lay === 'full' || lay === 'cover')
    return (
      <AbsoluteFill style={{background: '#000', filter: q.g}}>
        <AbsoluteFill style={{transform: `scale(${z})`, transformOrigin: `${c.fx * 100}% ${Math.min(60, c.fy * 100 + 8)}%`}}>
          <Vid c={c} rate={q.rate} style={{...fill, objectPosition: facePos(c)}} />
        </AbsoluteFill>
      </AbsoluteFill>
    );
  /* framed archive material: original ratio kept, blurred copy of the same shot behind */
  const ar = c.w / c.h, H = lay === 'photo' ? 770 : 790, W = Math.min(1240, H * ar), h = W / ar;
  const ent = out(Math.min(1, loc / 0.9));
  const x = (q.x ?? 0) * (0.86 + 0.14 * ent), y = -52;
  const wob = lay === 'gate' ? Math.sin(t * 23) * 1.1 : 0;
  const tilt = lay === 'photo' ? (s.k % 2 ? -1 : 1) * (2.4 - 1.2 * ent) : (q.x ? Math.sign(-q.x) * 2.2 * (1.4 - ent) : 0);
  const pad = lay === 'gate' ? '12px 60px' : lay === 'photo' ? '18px 18px 18px' : '0';
  return (
    <AbsoluteFill style={{background: '#000', filter: q.g}}>
      <Img src={staticFile(`c/${c.key}.jpg`)} style={{width: '100%', height: '100%', transform: `scale(${1.15 + prog * 0.1})`}} />
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 45%, transparent 30%, rgba(0,0,0,.6))'}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', perspective: 1600}}>
        <div style={{
          position: 'relative', padding: pad, transform: `translate(${x}px, ${y + wob}px) scale(${0.965 + 0.045 * prog}) rotateY(${tilt * 1.6}deg) rotate(${lay === 'photo' ? tilt : 0}deg)`,
          background: lay === 'gate' ? '#0a0808' : lay === 'photo' ? '#f3ead9' : 'transparent', borderRadius: lay === 'tv' ? 14 : 4, boxShadow: '0 40px 110px rgba(0,0,0,.7), 0 0 0 1px rgba(224,183,104,.28)',
        }}>
          {lay === 'gate' ? <><Holes side="left" off={t * 90} /><Holes side="right" off={t * 90} /></> : null}
          <div style={{width: W, height: h, overflow: 'hidden', borderRadius: lay === 'tv' ? 14 : 2, position: 'relative', background: '#000'}}>
            <Vid c={c} rate={q.rate} style={{...fill, transform: `scale(${(q.sc ?? 1.01) + prog * 0.05})`}} />
            {lay === 'tv' ? <div style={{position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(0,0,0,.13) 0 1px, transparent 1px 4px)', boxShadow: 'inset 0 0 90px rgba(0,0,0,.45)'}} /> : null}
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/* ---- split screens ---- */
const a0 = (l: string) => (/^\d/.test(l) ? 800 : 640);
const Pane: React.FC<{c: Clip; t: number; a: number; style: React.CSSProperties; W: number; label?: string; sub?: string; rate?: number; from?: number}> = ({c, t, a, style, W, label, sub, rate, from = 1}) => {
  const o = p(t, a, 0.7);
  return (
    <div style={{position: 'absolute', overflow: 'hidden', background: '#000', ...style, transform: `translateY(${(1 - o) * 1080 * from}px)`}}>
      <div style={{position: 'absolute', inset: 0, transform: `scale(${1.03 + 0.03 * Math.max(0, t - a)})`}}><Vid c={c} rate={rate} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: facePos(c, W, 1080)}} /></div>
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(0deg, rgba(10,6,8,.86) 0%, transparent 42%)'}} />
      {label ? <div style={{position: 'absolute', left: 0, right: 0, top: a0(label), textAlign: 'center', fontFamily: SERIF, fontWeight: 900, fontFeatureSettings: '"lnum" 1', fontSize: /^\d/.test(label) ? 66 : 104, color: IVORY, textShadow: shadow, opacity: p(t, a + 0.35, 0.4)}}>{label}</div> : null}
      {sub ? <div style={{position: 'absolute', left: 0, right: 0, top: 786, textAlign: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 27, color: GOLD, opacity: p(t, a + 0.5, 0.4)}}>{sub}</div> : null}
    </div>
  );
};
const Split: React.FC<{s: ShotT; t: number}> = ({s, t}) => {
  if (s.spec === '1') return (
    <AbsoluteFill style={{background: INK}}>{s.c.map((c, i) => <Pane key={i} c={c} t={t} a={s.t + i * 0.28} W={634} from={i % 2 ? -1 : 1} style={{left: i * 643, width: 634, top: 0, height: 1080}} label={['2005', '2012', '2024'][i]} />)}</AbsoluteFill>);
  if (s.spec === '22') return (
    <AbsoluteFill style={{background: INK}}>
      <Pane c={s.c[0]} t={t} a={s.t} W={956} style={{left: 0, width: 956, top: 0, height: 1080}} label="O‘zbekcha" sub="«Izlama»" />
      <Pane c={s.c[1]} t={t} a={s.t + 1.0} W={956} from={-1} style={{left: 964, width: 956, top: 0, height: 1080}} label="Русский" sub="«Мама»" />
    </AbsoluteFill>);
  const a2 = s.t + 1.0; const k = p(t, a2, 0.8);
  return (
    <AbsoluteFill style={{background: INK}}>
      <Pane c={s.c[0]} t={t} a={s.t - 1} W={1920} style={{left: 0, width: 1920 - 964 * k, top: 0, height: 1080}} />
      <Pane c={s.c[1]} t={t} a={a2} W={956} rate={0.52} from={-1} style={{left: 964, width: 956, top: 0, height: 1080}} />
    </AbsoluteFill>);
};

/** One shot + its incoming transition. It stays mounted 0.65 s longer so the next one can move over it. */
const One: React.FC<{s: ShotT}> = ({s}) => {
  const t = useT() + s.t;
  const tr = trOf(s), D = DUR[tr], q = D ? Math.min(1, Math.max(0, (t - s.t) / D)) : 1, e = out(q);
  const st: React.CSSProperties = {};
  if (tr === 'dip') st.opacity = q;
  if (tr === 'flash') st.opacity = Math.min(1, q * 4);
  if (tr === 'whip') { st.transform = `translateX(${(1 - e) * 100 * (s.k % 2 ? 1 : -1)}%)`; st.filter = q < 1 ? `blur(${(1 - q) * 16}px)` : undefined; }
  if (tr === 'slide') { st.transform = `translateY(${(1 - Easing.bezier(0.7, 0, 0.2, 1)(q)) * 100 * (s.k % 2 ? 1 : -1)}%)`; }
  if (tr === 'zoom') { st.opacity = Math.min(1, q * 2.2); st.transform = `scale(${1 + (1 - e) * 0.35})`; st.filter = q < 1 ? `blur(${(1 - q) * 9}px)` : undefined; }
  if (tr === 'iris') st.clipPath = q < 1 ? `circle(${interpolate(Easing.inOut(Easing.cubic)(q), [0, 1], [0, 116])}% at 50% 44%)` : undefined;
  return (
    <AbsoluteFill style={st}>
      {s.c.length > 1 ? <Split s={s} t={t} /> : <Layout s={s} t={t} />}
      {tr === 'flash' && q < 1 ? <AbsoluteFill style={{background: '#ffeccd', opacity: (1 - e) * 0.85}} /> : null}
    </AbsoluteFill>
  );
};

export const Footage: React.FC = () => (
  <AbsoluteFill style={{background: INK}}>
    {SHOTS.map((s) => s.c.length ? (
      <Sequence key={s.k} from={Math.round(s.t * 30)} durationInFrames={Math.max(1, Math.min(Math.round((s.t + s.d + 0.62) * 30), 13391) - Math.round(s.t * 30))} layout="none"><One s={s} /></Sequence>
    ) : null)}
  </AbsoluteFill>
);

/** source credit: on screen for exactly as long as the clip it belongs to */
export const Sources: React.FC<{extra: {a: number; b: number; l: string}[]}> = ({extra}) => {
  const t = useT();
  const x = extra.find((e) => t >= e.a && t < e.b);
  let label = x?.l, since = x?.a ?? 0;
  if (!label) {
    const s = SHOTS.find((q) => t >= q.t && t < q.t + q.d);
    if (!s || !s.c.length) return null;
    label = [...new Set(s.c.map((c) => c.l))].map((l) => l.replace(' / YouTube', '')).join('  |  ') ; if (s.c.length === 1) label = s.c[0].l; else label += ' · YouTube'; since = s.t;
    if (SHOTS[s.k - 1]?.c[0]?.l === label) since = 0;
  }
  return (
    <div style={{position: 'absolute', left: 56, bottom: 30, display: 'flex', alignItems: 'center', gap: 12, padding: '7px 16px 8px 12px', background: 'rgba(10,7,9,.62)', borderRadius: 6, opacity: since ? lin(t, since, since + 0.15, 0.4, 1) : 1}}>
      <div style={{width: 4, height: 22, background: GOLD}} />
      <div style={{fontFamily: SANS, fontWeight: 700, fontSize: 21, color: IVORY, whiteSpace: 'nowrap'}}><span style={{color: DIM, fontWeight: 500}}>{label.startsWith('Grafika') || label.startsWith('Foto') ? '' : 'Manba: '}</span>{label}</div>
    </div>
  );
};
