import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame} from 'remotion';
import SH from './data/shots.json';
import {Abs, CREAM, GOLD, INK, L, P, RED, SANS, SERIF, Words, cut, ease, io, pop} from './fx';
import * as A from './ScenesA';
import * as B from './ScenesB';
import * as M from './Map';
import SRC from './data/sources.json';
const G: Record<string, React.FC<P>> = {...(A as any), ...(B as any), ...(M as any)};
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
            <div style={{height: 860, position: 'relative', transform: `perspective(1800px) rotateY(${(right ? 1 : -1) * (s.card === 'C' ? 0 : 5 - 3 * p)}deg) rotateZ(${(right ? -1 : 1) * (1.6 - p)}deg) scale(${(0.96 + p * 0.05) * punch})`, border: '12px solid #f6ebe4', boxShadow: '0 40px 90px rgba(0,0,0,.7)', overflow: 'hidden', background: '#111'}}>
              <OffthreadVideo muted src={staticFile(`clips/${id}.mp4`)} style={{height: '100%', maxWidth: 1180, objectFit: 'cover', display: 'block'}} />
            </div>
          </div>
        </>
      ) : <OffthreadVideo muted src={staticFile(`clips/${id}.mp4`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${punch}) ${cam}`}} />}
      <AbsoluteFill style={{background: 'linear-gradient(0deg, rgba(8,9,11,.86) 0%, rgba(8,9,11,.35) 24%, transparent 44%), radial-gradient(80% 85% at 50% 48%, transparent 55%, rgba(0,0,0,.45))'}} />
      <Txt f={f} d={d} s={s} lines={lines} side={s.card === 'R' ? 'cl' : right ? 'cr' : ''} />
    </AbsoluteFill>
  );
};
const Txt: React.FC<any> = ({f, d, s, lines, side}) => {
  const sh = '0 4px 34px rgba(0,0,0,.95)';
  if (s.st === 'yr') return <div style={{position: 'absolute', left: 130, top: 90, fontFamily: SERIF, fontWeight: 700, fontSize: 240, lineHeight: 1, color: 'transparent', WebkitTextStroke: `4px ${GOLD}`, fontVariantNumeric: 'lining-nums', transform: `translateX(${(1 - L(f, 0, 9)) * -300}px)`}}>{lines[0]}</div>;
  if (s.st === 'ask') return <Abs x={0} y={610} w={s.f > 10600 ? 1300 : 1920} style={{textAlign: 'center'}}><div style={{fontFamily: SERIF, fontWeight: 700, fontSize: 250, color: CREAM, textShadow: `0 0 70px ${INK}`, transform: `scale(${1.6 - 0.6 * L(f, 2, 14)})`, opacity: L(f, 2, 8), lineHeight: 1}}>{lines[0]}</div></Abs>;
  if (s.st === 'neon') {const on = f < 6 ? 0 : f < 10 ? 1 : f < 13 ? 0.2 : 1; return <Abs x={0} y={600} w={1920} style={{textAlign: 'center', fontFamily: SERIF, fontWeight: 700, fontSize: 230, color: '#dffaff', opacity: 0.15 + on * 0.85, textShadow: `0 0 24px ${RED},0 0 80px ${RED},0 0 140px ${RED}`, lineHeight: 1}}>{lines[0]}</Abs>;}
  if (!lines[0] && !s.big) return null;
  if (s.st === 'l3') {const k = L(f, 4, 18, 0, 1, io); return <Abs x={110} y={lines[1] ? 690 : 750} style={{maxWidth: 1500}}><div style={{display: 'inline-block', background: `linear-gradient(90deg,${RED},#0d5564)`, padding: '8px 32px 12px', clipPath: `inset(0 ${(1 - k) * 100}% 0 0)`, fontFamily: SERIF, fontWeight: 700, fontSize: 64, color: '#fff', lineHeight: 1.15}}>{lines[0]}</div>{lines[1] ? <div><div style={{display: 'inline-block', background: 'rgba(6,20,26,.92)', borderLeft: `6px solid ${GOLD}`, padding: '12px 28px', clipPath: `inset(0 ${(1 - L(f, 10, 24, 0, 1, io)) * 100}% 0 0)`, fontFamily: SANS, fontWeight: 700, fontSize: 34, color: CREAM}}>{lines[1]}</div></div> : null}</Abs>;}
  if (s.big) return <Abs x={110} y={590}><Words t={s.big} f={f} at={2} style={{fontSize: s.big.length > 7 ? 190 : 260, color: GOLD, textShadow: sh, fontVariantNumeric: 'lining-nums'}} /></Abs>;
  const n = lines[0].length; const q = s.txt.startsWith('«');
  if (side && s.card !== 'C') return <Abs x={side === 'cl' ? 110 : 1180} y={330} w={side === 'cl' ? 720 : 660}><div style={{height: 7, width: 170 * L(f, 3, 18), background: GOLD, marginBottom: 26}} /><Words t={lines[0]} f={f} at={4} style={{fontSize: n > 12 ? 92 : 130, textShadow: sh}} /></Abs>;
  if (q) return <Abs x={110} y={735} style={{display: 'flex', alignItems: 'center', gap: 28}}><svg width={74} height={74} viewBox="0 0 80 80" style={{transform: `scale(${pop(f - 2)}) rotate(${f * 4}deg)`}}><circle cx={40} cy={40} r={38} fill={INK} stroke={GOLD} strokeWidth={4} /><circle cx={40} cy={40} r={14} fill={RED} /><path d="M40 6 A34 34 0 0 1 74 40" stroke="#fff" opacity={0.5} strokeWidth={3} fill="none" /></svg><Words t={lines[0]} f={f} at={3} step={2} style={{fontSize: n > 20 ? 78 : 96, textShadow: sh}} /></Abs>;
  return s.i % 2 && s.card !== 'C' ? <Abs x={110} y={750} style={{display: 'flex', alignItems: 'center', gap: 24}}><div style={{width: 11, height: 92 * L(f, 2, 14), background: GOLD}} /><div style={{overflow: 'hidden'}}><div style={{fontFamily: SANS, fontWeight: 900, fontSize: n > 20 ? 56 : 74, color: '#fff', transform: `translateX(${(1 - L(f, 4, 18)) * -104}%)`, textShadow: sh, whiteSpace: 'nowrap', paddingRight: 20}}>{lines[0]}</div></div></Abs> : <Abs x={110} y={760}><div style={{display: 'inline-block', background: CREAM, borderRadius: 8, padding: '6px 32px', clipPath: `inset(0 ${(1 - L(f, 3, 16, 0, 1, io)) * 100}% 0 0)`, fontFamily: SANS, fontWeight: 900, fontSize: n > 20 ? 50 : 64, color: '#0e3a45'}}>{lines[0]}</div></Abs>;
};
const Label: React.FC<{t: string; ill?: boolean; f: number}> = ({t, ill, f}) => <div style={{position: 'absolute', left: 44, bottom: 26, fontFamily: SANS, fontWeight: 700, fontSize: 24, color: '#fff', maxWidth: 1500, background: ill ? 'rgba(110,62,24,.9)' : 'rgba(8,9,11,.72)', borderLeft: `5px solid ${ill ? GOLD : RED}`, padding: '6px 14px'}}>{t}</div>;

const Shot: React.FC<{s: any}> = ({s}) => {
  const f = useCurrentFrame(); const d = s.d; const k = L(f, 0, T, 0, 1, (n) => n); const e = ease(k); const o: React.CSSProperties = {};
  if (s.tr === 'whip') {const sg = s.i % 2 ? 1 : -1; o.transform = `translateX(${sg * (1 - e) * 100}%) skewX(${sg * (1 - e) * -7}deg)`;}
  if (s.tr === 'zoom') {o.transform = `scale(${1.32 - 0.32 * e})`; o.opacity = Math.min(1, k * 2.2);}
  const S = s.k === 'clip' ? ClipShot : G[s.name];
  return <AbsoluteFill style={o}><AbsoluteFill style={{overflow: 'hidden'}}><S f={f} d={d} s={s} /></AbsoluteFill>
    {s.label ? <Label t={s.label} f={f} /> : s.ill ? <Label t="Illyustratsiya" ill f={f} /> : null}{s.label && s.ill ? <div style={{position: 'absolute', left: 1500, bottom: 0}}><Label t="Illyustratsiya" ill f={f} /></div> : null}
    {s.tr === 'flash' ? <AbsoluteFill style={{background: '#fff3dc', opacity: 0.85 * (1 - L(f, 0, 8, 0, 1, (n) => n))}} /> : null}</AbsoluteFill>;
};
/** Yakuniy titr: VIDEO MANBALARI ro'yxati (ovoz davomida, o'ng ustunda) */
const C0 = 10692, CE = 11211; const used = Array.from(new Set((SH as any[]).flatMap((x) => (x.k === 'clip' ? [x.src] : (x.cut || []).map((c: any) => c[1]))))).filter((v, i, a) => a.findIndex((w) => (SRC as any)[w].id === (SRC as any)[v].id) === i);
const Credits: React.FC = () => {
  const f = useCurrentFrame() - C0; if (f < 0) return null; const h = used.length * 86; const p = L(f, 20, CE - C0 - 24, 0, 1, (n) => n);
  return <div style={{position: 'absolute', right: 0, top: 0, width: 620, height: 1080, background: 'rgba(6,18,23,.95)', borderLeft: `4px solid ${GOLD}`, transform: `translateX(${(1 - L(f, 0, 16)) * 100}%)`, overflow: 'hidden', fontFamily: SANS}}><div style={{position: 'absolute', top: 190, left: 34, right: 20, transform: `translateY(${-p * (h - 860)}px)`}}>{used.map((u) => {const q = (SRC as any)[u]; return <div key={u} style={{height: 86}}><div style={{fontWeight: 900, fontSize: 23, color: GOLD, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{q.channel}</div><div style={{fontWeight: 700, fontSize: 20, color: CREAM, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{q.title}</div><div style={{fontWeight: 700, fontSize: 18, color: '#9db6bb'}}>youtu.be/{q.id}</div></div>;})}</div><div style={{position: 'absolute', top: 0, left: 0, right: 0, padding: '36px 34px 18px', background: '#06141a', borderBottom: `2px solid ${RED}`}}><div style={{fontWeight: 900, fontSize: 36, color: '#fff'}}>VIDEO MANBALARI</div><div style={{fontWeight: 700, fontSize: 22, color: GOLD}}>FOOTAGE SOURCES · to‘liq havolalar tavsifda</div><div style={{fontWeight: 700, fontSize: 18, color: '#9db6bb'}}>Xarita: Natural Earth · Musiqa va SFX: original</div></div></div>;
};
export const Doc: React.FC<{}> = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: INK}}>
      {(SH as any[]).map((s, i) => <Sequence key={i} from={s.f} durationInFrames={Math.min(s.d + (i < SH.length - 1 ? T : 0), 11211 - s.f)} layout="none"><Shot s={s} /></Sequence>)}
      <Img src={cut('grain.png')} style={{position: 'absolute', width: 2160, height: 1215, left: -((f * 97) % 240), top: -((f * 53) % 135), opacity: 0.055, mixBlendMode: 'overlay'}} />
      <Credits />
      <AbsoluteFill style={{background: '#000', opacity: L(f, 11194, 11210, 0, 1, (n) => n)}} />
    </AbsoluteFill>
  );
};
