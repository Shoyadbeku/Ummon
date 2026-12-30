import React from 'react';
import {AbsoluteFill, Audio, Img, staticFile, useCurrentFrame} from 'remotion';
import {Footage, SHOTS, Sources} from './Footage';
import {GOLD, IVORY, INK, SANS, SENT, loadFonts, useT, w} from './lib';
import {SCENE_SRC, Scenes} from './Scenes';
import {Outro, Overlays} from './Overlays';
loadFonts();

/* captions: short phrases, current word in gold */
type Cue = {a: number; b: number; w: [string, number][]};
export const CUES: Cue[] = (() => {
  const r: Cue[] = [];
  for (const s of SENT) {
    let cur: [string, number][] = [];
    const push = () => { if (cur.length) r.push({a: cur[0][1], b: 0, w: cur}); cur = []; };
    s.w.forEach((x, i) => {
      if (x[0] === '—') { if (cur.length) cur[cur.length - 1] = [cur[cur.length - 1][0] + ' —', cur[cur.length - 1][1]]; return; }
      cur.push(x);
      const len = cur.map((c) => c[0]).join(' ').length, nx = s.w[i + 1];
      const left = s.w.slice(i + 1).map((c) => c[0]).join(' ').length;
      if ((left > 14 && (len > 40 || (nx && len + nx[0].length > 46))) || (/[,.!?:»]$/.test(x[0]) && len > 22 && left > 8)) push();
    });
    push();
  }
  r.forEach((c, i) => { const n = r[i + 1]?.a ?? 446.2; c.b = Math.min(n, c.w[c.w.length - 1][1] + 1.4); });
  return r;
})();
const Captions: React.FC = () => {
  const t = useT() + 0.04; const c = CUES.find((q) => t >= q.a && t < q.b); if (!c) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 902, display: 'flex', justifyContent: 'center'}}>
      <div style={{fontFamily: SANS, fontWeight: 800, fontSize: 46, lineHeight: 1.2, color: IVORY, padding: '8px 30px 11px', borderRadius: 10, background: 'rgba(10,7,9,.6)', whiteSpace: 'nowrap'}}>
        {c.w.map((x, i) => { const on = t >= x[1] && (i === c.w.length - 1 || t < c.w[i + 1][1]); return <span key={i} style={{color: on ? GOLD : IVORY}}>{x[0]}{i < c.w.length - 1 ? ' ' : ''}</span>; })}
      </div>
    </div>);
};
const Grain: React.FC = () => { const g = Math.floor(useCurrentFrame() / 2); return (
  <AbsoluteFill style={{pointerEvents: 'none'}}>
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 78% 74% at 50% 48%, transparent 56%, rgba(0,0,0,.3) 88%, rgba(0,0,0,.5))'}} />
    <Img src={staticFile(`grain/g${g % 4}.png`)} style={{position: 'absolute', left: -100 + ((g * 37) % 200) - 100, top: -60 + ((g * 53) % 120) - 60, width: 2220, height: 1260, opacity: 0.06, mixBlendMode: 'overlay'}} />
  </AbsoluteFill>); };
const ALL = [...new Set([...SHOTS.flatMap((s) => s.c.map((c) => c.l.replace(' / YouTube', ''))), 'Zohirshox Ganiev · Tamara va Otabek suratlari', 'Jasurbek Ruziyev Retro Urgut · «Sensiz» muqovasi, 2001', 'daryo.uz · sarlavhalar, 2015–2016', 'Natural Earth · xarita'])];
export const Doc: React.FC<{subs?: boolean}> = ({subs = true}) => (
  <AbsoluteFill style={{background: INK}}>
    <Footage /><Scenes /><Overlays /><Outro src={ALL} /><Grain />
    <Sources extra={SCENE_SRC} />{subs ? <Captions /> : null}
    <Audio src={staticFile('mix.wav')} />
  </AbsoluteFill>
);
void w;
