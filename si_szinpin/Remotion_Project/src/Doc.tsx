import React from 'react';
import {AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import SH from './data/shots.json';
import CAP from './data/captions.json';
import {Abs, CREAM, GOLD, INK, L, Num, P, RED, SANS, SERIF, Small, Stamp, Words, cut, ease, io, pop} from './fx';
import * as A from './ScenesA';
import * as B from './ScenesB';
import {MapVillage, YearMap, MapIowa} from './Map';
const G: Record<string, React.FC<P>> = {...(A as any), ...(B as any), MapVillage, YearMap, MapIowa};
const T = 9;

const ClipShot: React.FC<P> = ({f, d, s}) => {
  const id = `${s.src}_${Math.floor(s.at * 10 + 1e-6)}`; const p = f / (d + T); const v = s.i % 4; const m = s.card ? 0.06 : 0.09;
  const cam = v === 0 ? `scale(${1.02 + p * m})` : v === 1 ? `scale(${1.02 + m - p * m})` : v === 2 ? `scale(${1.07}) translateX(${(p - 0.5) * 3}%)` : `scale(${1.03 + p * m}) translateY(${(0.5 - p) * 1.6}%)`;
  const punch = 1 + 0.06 * (1 - L(f, 0, 10));
  const lines = (s.txt || '').split('|');
  const right = s.card === 'L';
  return (
    <AbsoluteFill style={{background: '#000'}}>
      {s.card ? (
        <>
          <Img src={staticFile(`clips/${id}_bg.jpg`)} style={{position: 'absolute', width: '100%', height: '100%', transform: `scale(${1.1 + p * 0.06})`}} />
          <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: s.card === 'C' ? 'center' : right ? 'flex-start' : 'flex-end', padding: '0 150px 70px'}}>
            <div style={{height: 860, position: 'relative', transform: `perspective(1800px) rotateY(${(right ? 1 : -1) * (s.card === 'C' ? 0 : 5 - 3 * p)}deg) rotateZ(${(right ? -1 : 1) * (1.6 - p)}deg) scale(${(0.96 + p * 0.05) * punch})`, border: '14px solid #ece4d2', boxShadow: '0 40px 90px rgba(0,0,0,.7)', overflow: 'hidden', background: '#111'}}>
              <OffthreadVideo muted src={staticFile(`clips/${id}.mp4`)} style={{height: '100%', maxWidth: 1180, objectFit: 'cover', display: 'block'}} />
            </div>
          </div>
        </>
      ) : <OffthreadVideo muted src={staticFile(`clips/${id}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${punch}) ${cam}`}} />}
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(8,9,11,.86) 0%, rgba(8,9,11,.35) 24%, transparent 44%), radial-gradient(80% 85% at 50% 48%, transparent 55%, rgba(0,0,0,.45))'}} />
      {s.target ? <svg viewBox="0 0 1920 1080" style={{position: 'absolute', inset: 0}}><g transform={`translate(960 430) scale(${L(f, 0, 24, 2.6, 1, io)}) rotate(${f * 0.8})`} fill="none" stroke={RED} strokeWidth={9}><circle r={250} /><circle r={330} strokeDasharray="70 34" /><path d="M-400 0 H-190 M400 0 H190 M0 -400 V-190 M0 400 V190" /></g></svg> : null}
      <Txt f={f} d={d} s={s} lines={lines} side={s.card === 'R' ? 'cl' : right ? 'cr' : ''} />
    </AbsoluteFill>
  );
};
/** Matn turlari: lower third, shtamp, katta raqam, hisoblagich va uch xil sarlavha */
const Txt: React.FC<any> = ({f, d, s, lines, side}) => {
  if (s.count) return <Abs x={110} y={560}><Num f={f} at={2} dur={40} to={s.count[1]} dec={s.count[2]} suf={s.count[3]} style={{fontSize: 260, textShadow: '0 8px 40px #000'}} /></Abs>;
  if (s.st === 'title') return <Abs x={110} y={600}><div style={{width: 260 * L(f, 2, 18), height: 10, background: RED, marginBottom: 20}} /><Words t="SI SZINPIN" f={f} at={3} step={6} style={{fontSize: 210, letterSpacing: '0.02em', textShadow: '0 8px 50px #000'}} /></Abs>;
  if (!lines[0] && !s.big) return null;
  if (s.st === 'l3') {const k = L(f, 5, 19, 0, 1, io); const x = side === 'cr' ? 1190 : 110; return <Abs x={x} y={side ? 400 : 660} style={{maxWidth: side ? 660 : 1300}}><div style={{display: 'inline-block', background: RED, padding: '10px 28px', clipPath: `inset(0 ${(1 - k) * 100}% 0 0)`}}><div style={{fontFamily: SERIF, fontWeight: 900, fontSize: side ? 66 : 62, color: '#fff', lineHeight: 1.15}}>{lines[0]}</div></div>{lines[1] ? <div><div style={{display: 'inline-block', background: 'rgba(12,13,16,.92)', padding: '12px 28px', clipPath: `inset(0 ${(1 - L(f, 11, 26, 0, 1, io)) * 100}% 0 0)`, fontFamily: SANS, fontWeight: 700, fontSize: 32, color: CREAM, lineHeight: 1.3}}>{lines[1]}</div></div> : null}</Abs>;}
  if (s.st === 'stamp') return <><Stamp t={lines[0]} f={f} at={Math.min(16, d * 0.3)} size={lines[0].length > 18 ? 74 : 112} style={{left: 150, top: 590, background: 'rgba(12,13,16,.86)'}} rot={-5} />{s.big ? <Abs x={1330} y={90}><Words t={s.big} f={f} at={4} style={{fontSize: 150, textShadow: '0 6px 40px #000', fontVariantNumeric: 'lining-nums'}} /></Abs> : null}</>;
  if (s.st === 'note') return <Abs x={110} y={420}><Words t="Bolaligi" f={f} at={2} style={{fontSize: 120}} /><Small style={{color: GOLD}}>{lines[0].toUpperCase()}</Small></Abs>;
  const long = lines[0].length > 24;
  if (s.big) return <Abs x={110} y={side ? 300 : 480}><Words t={s.big} f={f} at={3} style={{fontSize: s.big.length > 6 ? 170 : 230, color: RED, textShadow: '0 6px 50px rgba(0,0,0,.9)', fontVariantNumeric: 'lining-nums'}} /><div style={{fontFamily: SANS, fontWeight: 900, fontSize: 54, color: CREAM, opacity: L(f, 10, 20), letterSpacing: `${0.02 + 0.1 * (1 - L(f, 10, 34))}em`, textShadow: '0 3px 20px #000'}}>{lines[0]}</div></Abs>;
  if (side) return <Abs x={side === 'cl' ? 110 : 1190} y={360} w={side === 'cl' ? 780 : 660}><div style={{height: 8, width: 150 * L(f, 3, 18), background: RED, marginBottom: 26}} /><Words t={lines[0]} f={f} at={5} style={{fontSize: side === 'cr' ? 82 : lines[0].length > 12 ? 90 : 120, textShadow: '0 6px 40px rgba(0,0,0,.8)'}} /></Abs>;
  const v = s.i % 3;
  if (v === 0) return <Abs x={110} y={long ? 730 : 700} style={{display: 'flex', alignItems: 'center', gap: 26}}><div style={{width: 12, height: 100 * L(f, 2, 14), background: RED}} /><div style={{overflow: 'hidden'}}><div style={{fontFamily: SANS, fontWeight: 900, fontSize: long ? 52 : 72, color: '#fff', transform: `translateX(${(1 - L(f, 4, 18)) * -104}%)`, textShadow: '0 3px 24px #000', whiteSpace: 'nowrap', paddingRight: 20}}>{lines[0]}</div></div></Abs>;
  if (v === 1) return <Abs x={0} y={long ? 730 : 690} w={1920} style={{textAlign: 'center'}}><Words t={lines[0]} f={f} at={3} step={2.4} style={{fontSize: long ? 66 : 104, textShadow: '0 6px 44px rgba(0,0,0,.95)'}} /></Abs>;
  return <Abs x={110} y={740}><div style={{display: 'inline-block', background: CREAM, padding: '8px 30px', clipPath: `inset(0 ${(1 - L(f, 3, 16, 0, 1, io)) * 100}% 0 0)`, fontFamily: SANS, fontWeight: 900, fontSize: long ? 48 : 60, color: INK}}>{lines[0]}</div></Abs>;
};
const Label: React.FC<{t: string; ill?: boolean; f: number}> = ({t, ill, f}) => <div style={{position: 'absolute', left: 44, bottom: 26, fontFamily: SANS, fontWeight: 700, fontSize: 25, color: '#fff', background: ill ? 'rgba(90,70,20,.85)' : 'rgba(8,9,11,.72)', borderLeft: `5px solid ${ill ? GOLD : RED}`, padding: '6px 14px'}}>{t}</div>;

const Shot: React.FC<{s: any}> = ({s}) => {
  const f = useCurrentFrame(); const d = s.d; const k = L(f, 0, T, 0, 1, (n) => n); const e = ease(k); const o: React.CSSProperties = {};
  if (s.tr === 'whip') {const sg = s.i % 2 ? 1 : -1; o.transform = `translateX(${sg * (1 - e) * 100}%) skewX(${sg * (1 - e) * -7}deg)`;}
  if (s.tr === 'zoom') {o.transform = `scale(${1.32 - 0.32 * e})`; o.opacity = Math.min(1, k * 2.2);}
  const S = s.k === 'clip' ? ClipShot : G[s.name];
  return <AbsoluteFill style={o}><AbsoluteFill style={{overflow: 'hidden'}}><S f={f} d={d} s={s} /></AbsoluteFill>
    {s.label ? <Label t={s.label} f={f} /> : s.ill ? <Label t="Illyustratsiya" ill f={f} /> : null}{s.label && s.ill ? <div style={{position: 'absolute', right: 0, bottom: 0}}><Label t="Illyustratsiya" ill f={f} /></div> : null}
    {s.tr === 'flash' ? <AbsoluteFill style={{background: '#fff3dc', opacity: 0.85 * (1 - L(f, 0, 8, 0, 1, (n) => n))}} /> : null}
    {s.ch ? <Abs x={0} y={0} w={1920} style={{textAlign: 'center', opacity: L(f, 4, 14) * (1 - L(f, 92, 104))}}><div style={{display: 'inline-block', background: INK, color: GOLD, fontFamily: SANS, fontWeight: 900, fontSize: 28, letterSpacing: '0.12em', padding: '12px 34px', borderBottom: `4px solid ${RED}`}}>{s.ch.toUpperCase()}</div></Abs> : null}</AbsoluteFill>;
};
const Caps: React.FC = () => {
  const f = useCurrentFrame(); const c = (CAP as any[]).find((x) => f >= x.s && f < x.e); if (!c) return null;
  const t = f / 30 + 0.04; const k = L(f, c.s, c.s + 4);
  return <div style={{position: 'absolute', bottom: 84, width: 1920, textAlign: 'center', opacity: k}}><span style={{display: 'inline-block', background: 'rgba(8,9,11,.8)', borderRadius: 8, padding: '9px 28px 12px', fontFamily: SANS, fontWeight: 700, fontSize: 44, lineHeight: 1.25, whiteSpace: 'nowrap'}}>{c.w.map(([s, w]: any, i: number) => <span key={i} style={{color: s <= t ? '#fff' : 'rgba(255,255,255,.55)'}}>{w}{i < c.w.length - 1 ? ' ' : ''}</span>)}</span></div>;
};
export const Doc: React.FC<{subs: boolean}> = ({subs}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: INK}}>
      {(SH as any[]).map((s, i) => <Sequence key={i} from={s.f} durationInFrames={Math.min(s.d + (i < SH.length - 1 ? T : 0), 16350 - s.f)} layout="none"><Shot s={s} /></Sequence>)}
      <Img src={cut('grain.png')} style={{position: 'absolute', width: 2160, height: 1215, left: -((f * 97) % 240), top: -((f * 53) % 135), opacity: 0.055, mixBlendMode: 'overlay'}} />
      {subs ? <AbsoluteFill style={{pointerEvents: 'none'}}><Caps /></AbsoluteFill> : null}
      <AbsoluteFill style={{background: '#000', opacity: L(f, 16320, 16349, 0, 1, (n) => n)}} />
    </AbsoluteFill>
  );
};
export {Audio, Easing, pop};
