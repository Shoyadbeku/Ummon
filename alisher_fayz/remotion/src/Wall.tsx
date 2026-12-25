import React, {useMemo} from 'react';
import {AbsoluteFill, Easing, random, staticFile} from 'remotion';
import {getLength, getPointAtLength} from '@remotion/paths';
import {C, lerp, out3, useT} from './lib';
import glyphs from './data/glyphs.json';
type G = {d: string; w: number; strokes: number[][][]}; const GL = glyphs as unknown as Record<string, G>;

export type Writing = {text: string; x: number; y: number; size: number; a: number; b: number};
/** Asosiy yozuv: ovozdagi "Alisher / va / Nigora" so'zlariga sinxron vaqtlar beriladi */
export const names = (t: [number, number][]): Writing[] => [
  {text: 'Alisher', x: 128, y: 800, size: 292, a: t[0][0], b: t[0][1]},
  {text: 'va', x: 440, y: 1000, size: 195, a: t[1][0], b: t[1][1]},
  {text: 'Nigora', x: 165, y: 1270, size: 298, a: t[2][0], b: t[2][1]},
];
export const DONE = names([[-9, -8], [-8, -7], [-7, -6]]);
type S = {d: string; len: number; a: number; b: number; sc: number; gx: number; gy: number; rot: number};
const build = (w: Writing, id: number) => {
  const sc = w.size / 100; let x = 0; const letters: {d: string; tf: string}[] = []; const st: S[] = []; let tot = 0; const raw: Omit<S, 'a' | 'b'>[] = [];
  [...w.text].forEach((ch, i) => {
    const g = GL[ch]; const jy = (random(`${id}y${i}`) - 0.5) * 9; const rot = (random(`${id}r${i}`) - 0.5) * 9; const gx = w.x + x * sc, gy = w.y + jy * sc;
    letters.push({d: g.d, tf: `translate(${gx} ${gy}) rotate(${rot}) scale(${sc})`});
    g.strokes.forEach((s) => { const d = 'M' + s.map((p) => p.join(' ')).join('L'); const len = Math.max(1, getLength(d)); raw.push({d, len, sc, gx, gy, rot}); tot += len + 14; });
    x += g.w + 1;
  });
  let acc = 0; raw.forEach((r) => { const a = w.a + ((w.b - w.a) * acc) / tot; acc += r.len; const b = w.a + ((w.b - w.a) * acc) / tot; acc += 14; st.push({...r, a, b}); });
  return {letters, st};
};
export const Chalk: React.FC<{items: Writing[]; id: string; opacity?: number; tip?: boolean; glow?: number; color?: string}> = ({items, id, opacity = 1, tip = true, glow = 0, color = '#FBF8F0'}) => {
  const t = useT(); const B = useMemo(() => items.map(build), [items]);
  let pen: {x: number; y: number; on: boolean} | null = null; const all = B.flatMap((b) => b.st);
  for (const s of all) if (t >= s.a - 0.001 && t <= s.b + 0.05) {
    const p = getPointAtLength(s.d, s.len * Math.min(1, Math.max(0, (t - s.a) / (s.b - s.a))))!; const r = (s.rot * Math.PI) / 180;
    pen = {x: s.gx + (p.x * Math.cos(r) - p.y * Math.sin(r)) * s.sc, y: s.gy + (p.x * Math.sin(r) + p.y * Math.cos(r)) * s.sc, on: true};
  }
  const last = all[all.length - 1].b, first = all[0].a;
  return <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, overflow: 'visible', filter: glow > 0.01 ? `drop-shadow(0 0 ${26 * glow}px rgba(255,214,130,${0.95 * glow}))` : undefined}}>
    <defs>
      <mask id={`${id}n`} maskUnits="userSpaceOnUse" x={-200} y={0} width={1500} height={1920}><image href={staticFile('img/chalk.png')} x={-200} y={200} width={1500} height={1500} preserveAspectRatio="none" /></mask>
      {B.map((b, i) => <mask key={i} id={`${id}${i}`} maskUnits="userSpaceOnUse" x={-200} y={0} width={1500} height={1920}>
        {b.st.map((s, k) => t < s.a ? null : <path key={k} d={s.d} transform={`translate(${s.gx} ${s.gy}) rotate(${s.rot}) scale(${s.sc})`} fill="none" stroke="#fff" strokeWidth={17} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={`${s.len * Math.min(1, (t - s.a) / Math.max(0.001, s.b - s.a))} 9999`} />)}
      </mask>)}
    </defs>
    <g transform="rotate(-4 540 960)" opacity={opacity}>
      <g mask={`url(#${id}n)`}>{B.map((b, i) => <g key={i} mask={`url(#${id}${i})`}>{b.letters.map((l, k) => <path key={k} d={l.d} transform={l.tf} fill={color} stroke={color} strokeWidth={2.2} />)}</g>)}</g>
      {pen && tip ? <g transform={`translate(${pen.x} ${pen.y})`}>
        <ellipse cx={60} cy={34} rx={92} ry={22} transform="rotate(28)" fill="rgba(5,12,18,.38)" style={{filter: 'blur(10px)'}} />
        <g transform="rotate(-38)"><rect x={-4} y={-22} width={196} height={44} rx={15} fill="#F7F2E6" /><rect x={-4} y={4} width={196} height={18} rx={9} fill="#CFC7B6" /><ellipse cx={190} cy={0} rx={9} ry={21} fill="#E3DCCB" /></g>
      </g> : null}
      {tip && t > first && t < last + 1.2 ? Array.from({length: 46}).map((_, i) => {
        const born = first + ((last - first) * i) / 46; const age = t - born; if (age < 0 || age > 1.1) return null;
        const s = all.find((q) => born <= q.b) ?? all[0]; const px = s.gx + 40 * s.sc * 0.5 + (random(`dx${i}`) - 0.5) * 60, py = s.gy - 30 * s.sc * 0.5;
        return <circle key={i} cx={px + (random(`v${i}`) - 0.5) * 90 * age} cy={py + 60 * age + 420 * age * age} r={2 + random(`q${i}`) * 4} fill="#fff" opacity={0.75 * (1 - age / 1.1)} />;
      }) : null}
    </g>
  </svg>;
};
/** Ko'k ohakli eski devor. Kamera: [vaqt, masshtab, x, y] kalit kadrlari */
export const WallCam: React.FC<{cam: [number, number, number, number][]; children?: React.ReactNode; light?: number; over?: React.ReactNode; ease?: (n: number) => number}> = ({cam, children, light = 1, over, ease = Easing.bezier(0.45, 0, 0.2, 1)}) => {
  const t = useT(); let k = cam.findIndex((c) => t < c[0]); if (k === -1) k = cam.length; const a = cam[Math.max(0, k - 1)], b = cam[Math.min(cam.length - 1, k)];
  const v = (i: 1 | 2 | 3) => a === b ? a[i] : lerp(t, a[0], b[0], a[i], b[i], ease);
  return <AbsoluteFill style={{background: '#16303d', overflow: 'hidden'}}>
    <AbsoluteFill style={{transform: `scale(${v(1)}) translate(${v(2)}px, ${v(3)}px)`}}>
      <div style={{position: 'absolute', left: -700, top: -300, width: 2500, height: 2500, backgroundImage: `url(${staticFile('img/wall.jpg')})`, backgroundSize: 'cover', filter: `brightness(${0.62 * light}) saturate(1.05)`}} />
      {children}
    </AbsoluteFill>
    <AbsoluteFill style={{background: 'linear-gradient(118deg, rgba(255,214,150,.30) 0%, rgba(255,200,130,.06) 38%, rgba(4,10,18,.62) 100%)'}} />
    {over}
  </AbsoluteFill>;
};
/** Bo'yoqchi valigi: har bir o'tishda bo'yoq izi qoladi */
export const Roller: React.FC<{passes: {a: number; b: number; y: number; dir: 1 | -1}[]}> = ({passes}) => {
  const t = useT(); const e = Easing.bezier(0.5, 0.05, 0.35, 1);
  const W = 1500, H = 440, X0 = -210; let head: {x: number; y: number} | null = null;
  return <>{passes.map((p, i) => {
    if (t < p.a) return null; const q = lerp(t, p.a, p.b, 0, 1, e); const nx = passes[i + 1];
    if (t <= p.b + 0.001) head = {x: p.dir > 0 ? X0 + W * q : X0 + W * (1 - q), y: p.y};
    else if (!nx) head = {x: p.dir > 0 ? X0 + W : X0, y: p.y};
    else if (t < nx.a) { const m = lerp(t, p.b, nx.a, 0, 1); head = {x: p.dir > 0 ? X0 + W : X0, y: p.y + (nx.y - p.y) * m}; }
    return <div key={i} style={{position: 'absolute', left: X0, top: p.y - H / 2, width: W, height: H, clipPath: p.dir > 0 ? `inset(0 ${(1 - q) * 100}% 0 0)` : `inset(0 0 0 ${(1 - q) * 100}%)`}}>
      <Img2 src="img/stroke.png" w={W} h={H} /></div>;
  })}
  {head ? <RollerTool {...(head as {x: number; y: number})} spin={(head as {x: number}).x} h={H - 34} /> : null}</>;
};
const Img2: React.FC<{src: string; w: number; h: number}> = ({src, w, h}) => <div style={{width: w, height: h, backgroundImage: `url(${staticFile(src)})`, backgroundSize: '100% 100%'}} />;
const RollerTool: React.FC<{x: number; y: number; spin: number; h: number}> = ({x, y, spin, h}) => (
  <div style={{position: 'absolute', left: x - 62, top: y - h / 2, width: 124, height: h}}>
    <div style={{position: 'absolute', inset: '14px -46px -34px 26px', background: 'rgba(5,8,12,.5)', filter: 'blur(26px)', borderRadius: 50}} />
    <svg width={900} height={1500} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
      <path d={`M62 ${h - 6} v44 q0 34 34 34 h70 q36 0 36 36 v150`} fill="none" stroke="#2b2e31" strokeWidth={19} strokeLinecap="round" /><path d={`M60 ${h - 6} v44 q0 32 34 32 h70 q36 0 36 36 v150`} fill="none" stroke="#a9b1b6" strokeWidth={9} strokeLinecap="round" />
      <g transform={`translate(166 ${h + 230})`}><rect width={76} height={620} rx={30} fill="#C9541F" /><rect x={8} width={20} height={620} rx={10} fill="#F08A48" opacity={0.8} />{[60, 100, 140, 180].map((v) => <rect key={v} x={4} y={v} width={68} height={13} rx={6} fill="#8d3510" />)}</g>
    </svg>
    <div style={{position: 'absolute', inset: 0, borderRadius: 30, overflow: 'hidden', background: '#EFE7D6'}}>
      <div style={{position: 'absolute', inset: 0, backgroundImage: `url(${staticFile('img/paint.jpg')})`, backgroundSize: '520px', backgroundPosition: `${spin}px 0`, filter: 'brightness(1.5) contrast(1.6) saturate(.4)', opacity: 0.55}} />
      <div style={{position: 'absolute', inset: 0, background: 'linear-gradient(90deg, rgba(40,28,16,.62), rgba(255,255,255,.35) 34%, rgba(255,255,255,0) 58%, rgba(40,28,16,.7))'}} />
    </div>
  </div>
);
/** Qo'lda chizilgan chiziq */
export const Sketch: React.FC<{d: string; a: number; b: number; w?: number; c?: string; o?: number}> = ({d, a, b, w = 11, c = C.gold, o = 1}) => {
  const t = useT(); if (t < a) return null; const l = getLength(d); return <path d={d} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" opacity={o} strokeDasharray={`${l * lerp(t, a, b, 0, 1, out3)} 99999`} />;
};
