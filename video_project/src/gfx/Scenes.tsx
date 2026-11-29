import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame} from 'remotion';
import {C, FONT_B, FONT_H, FONT_M, SAFE} from '../theme';
import {clamp, fr, inOut, outExpo, prog, rng} from '../util';
import {Box, Icon, Check, Cross} from './Prims';
import {MAP} from '../mapdata';

/* ===================== XARITA ===================== */
export type MapMode = 'intro' | 'campos' | 'route';
export const MapView: React.FC<{mode: MapMode; dur: number}> = ({mode, dur}) => {
  const frame = useCurrentFrame();
  const t = clamp(frame / dur);
  const {niteroi, campos, saoPaulo} = MAP.pts as any;
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const appear = prog(frame, 0, 12);
  // kamera: butun Braziliya -> hudud
  const target = mode === 'intro' ? niteroi : [(niteroi[0] + campos[0] + saoPaulo[0]) / 3, (niteroi[1] + campos[1] + saoPaulo[1]) / 3];
  const zEnd = mode === 'intro' ? 4.2 : mode === 'campos' ? 5.0 : 4.0;
  const zStart = mode === 'intro' ? 1.0 : mode === 'campos' ? 2.2 : 2.6;
  const z = interpolate(inOut(t), [0, 1], [zStart, zEnd]);
  const cx = 450 + (450 - target[0]) * 0, cy = 450;
  const draw = prog(frame, 2, 30, inOut);
  const pulse = (frame % 30) / 30;
  const pin = (p: number[], label: string, color: string, delay: number, dy = -70, dx = 0) => {
    const s = spring({frame: frame - delay, fps: 30, config: {damping: 9, stiffness: 200}});
    return (
      <g transform={`translate(${p[0]} ${p[1]})`}>
        <circle r={4 + pulse * 22 / z * 3} fill="none" stroke={color} strokeWidth={2.4 / z} opacity={(1 - pulse) * s} />
        <circle r={5 / Math.sqrt(z)} fill={color} transform={`scale(${s})`} />
        <text x={dx} y={dy / z * 1.6} textAnchor="middle" fontFamily={FONT_H} fontSize={34 / z * 1.9} fill={C.ink} stroke="#000" strokeWidth={5 / z} paintOrder="stroke" opacity={s} style={{textTransform: 'uppercase'}}>{label}</text>
      </g>
    );
  };
  return (
    <AbsoluteFill style={{opacity: out * appear}}>
      <div style={{position: 'absolute', left: 250, top: 280, width: 1000, height: 1000, borderRadius: 36, overflow: 'hidden', border: '3px solid rgba(255,255,255,.25)', background: 'rgba(5,10,16,0.72)', boxShadow: '0 30px 90px rgba(0,0,0,.7)'}}>
        <svg viewBox="0 0 900 900" width="1000" height="1000">
          <defs>
            <pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="rgba(120,200,255,0.10)" strokeWidth="1" /></pattern>
          </defs>
          <rect width="900" height="900" fill="url(#grid)" />
          <g transform={`translate(${450} ${450}) scale(${z}) translate(${-target[0]} ${-target[1]})`}>
            {MAP.ctx.map((d: string, i: number) => <path key={i} d={d} fill="rgba(255,255,255,0.05)" stroke="rgba(255,255,255,0.16)" strokeWidth={1 / z} />)}
            <path d={MAP.d} fill="rgba(255,178,36,0.14)" stroke={C.amber} strokeWidth={2.4 / z} strokeDasharray="3000" strokeDashoffset={3000 * (1 - draw)} />
            {mode === 'intro' && pin(niteroi, 'Niteroy', C.red, 16, -34)}
            {mode === 'campos' && <>
              <line x1={campos[0]} y1={campos[1]} x2={campos[0] + (niteroi[0] - campos[0]) * prog(frame, 18, 30)} y2={campos[1] + (niteroi[1] - campos[1]) * prog(frame, 18, 30)} stroke={C.blue} strokeWidth={2.4 / z} strokeDasharray={`${5 / z} ${4 / z}`} />
              {pin(campos, 'Kampos', C.blue, 6, -24)}{pin(niteroi, 'Niteroy', C.red, 22, 26)}
            </>}
            {mode === 'route' && <>
              <line x1={campos[0]} y1={campos[1]} x2={campos[0] + (saoPaulo[0] - campos[0]) * prog(frame, 14, 40)} y2={campos[1] + (saoPaulo[1] - campos[1]) * prog(frame, 14, 40)} stroke={C.blue} strokeWidth={2.2 / z} strokeDasharray={`${4 / z} ${4 / z}`} />
              <line x1={campos[0]} y1={campos[1]} x2={campos[0] + (niteroi[0] - campos[0]) * prog(frame, 70, 24)} y2={campos[1] + (niteroi[1] - campos[1]) * prog(frame, 70, 24)} stroke={C.red} strokeWidth={3.4 / z} />
              {pin(campos, 'Kampos', C.ink, 4, -22)}{pin(saoPaulo, 'San-Paulu', C.blue, 20, 24)}{pin(niteroi, 'Niteroy', C.red, 74, 26)}
            </>}
          </g>
        </svg>
        <div style={{position: 'absolute', left: 26, top: 22, fontFamily: FONT_M, fontWeight: 500, fontSize: 40, letterSpacing: 6, color: C.amber}}>BRAZILIYA</div>
      </div>
    </AbsoluteFill>
  );
};

/* ===================== QOG'OZ (yozuv) ===================== */
export const NoteScene: React.FC<{dur: number; t0: number}> = ({dur, t0}) => {
  // t0: sahnaning mutlaq boshlanishi (soniya). Satr vaqtlari nutq bilan sinxron.
  const frame = useCurrentFrame();
  const abs = frame / 30 + t0;
  const rows = [
    {at: 144.63, time: '16:30', text: 'Belgilangan joyda bo\'lish', icon: 'pin'},
    {at: 147.81, time: '18:30', text: 'Kapsulalarni yutish', icon: 'pill'},
    {at: 150.76, time: '???', text: 'Metallar bilan himoyalanib, niqob signalini kutish', icon: 'radio'},
  ];
  const p = prog(frame, 0, 18);
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const tilt = -2.2 + Math.sin(frame / 50) * 0.5;
  return (
    <AbsoluteFill style={{opacity: out}}>
      <div style={{position: 'absolute', left: 70, right: 70, top: 300, transform: `translateY(${(1 - p) * 120}px) rotate(${tilt}deg)`, opacity: p,
        background: 'linear-gradient(180deg,#efe6cf,#ddd0ae)', borderRadius: 6, padding: '56px 52px 60px', boxShadow: '0 40px 100px rgba(0,0,0,.75)', clipPath: 'polygon(0 2%,6% 0,15% 1.4%,30% 0,48% 1.2%,65% 0,82% 1.5%,100% 0,100% 98%,92% 100%,76% 98.6%,58% 100%,40% 98.4%,22% 100%,8% 98.7%,0 100%)'}}>
        <div style={{fontFamily: FONT_M, fontWeight: 500, fontSize: 38, letterSpacing: 8, color: '#8a2a2a', marginBottom: 6}}>QOG'OZ PARCHASI &middot; PORTUGAL TILIDA</div>
        <div style={{height: 4, background: '#2a2a2a', opacity: 0.4, marginBottom: 30}} />
        {rows.map((r, i) => {
          const k = clamp((abs - r.at) / 0.9);
          const shown = Math.floor(k * r.text.length);
          const rp = spring({frame: frame - (r.at - t0) * 30, fps: 30, config: {damping: 12, stiffness: 160}});
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 28, marginBottom: 40, opacity: abs >= r.at - 0.05 ? 1 : 0.0}}>
              <div style={{fontFamily: FONT_H, fontSize: i === 2 ? 150 : 170, color: i === 2 ? '#b22' : '#171717', minWidth: 330, textAlign: 'center', transform: `scale(${0.7 + 0.3 * rp})`, letterSpacing: 2}}>{r.time}</div>
              <div style={{fontFamily: FONT_M, fontWeight: 700, fontSize: 56, color: '#1d1d1d', lineHeight: 1.12}}>{r.text.slice(0, shown)}<span style={{opacity: k < 1 ? 1 : 0}}>|</span></div>
            </div>
          );
        })}
        <div style={{fontFamily: FONT_M, fontWeight: 500, fontSize: 34, color: '#555', letterSpacing: 3}}>mazmuni taxminan shunday</div>
      </div>
    </AbsoluteFill>
  );
};

/* ===================== SHAXS KARTALARI ===================== */
const Silhouette: React.FC = () => (
  <svg width="170" height="200" viewBox="0 0 170 200"><rect width="170" height="200" fill="#1a2028" /><circle cx="85" cy="72" r="38" fill="#3a4654" /><path d="M20 200c0-52 30-82 65-82s65 30 65 82z" fill="#3a4654" /></svg>
);
export const IdCard: React.FC<{name: string; role: string; meta: string; y: number; delay?: number; side: 'l' | 'r'; dur: number}> = ({name, role, meta, y, delay = 0, side, dur}) => {
  const frame = useCurrentFrame();
  const p = spring({frame: frame - delay, fps: 30, config: {damping: 14, stiffness: 130}});
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const scan = ((frame - delay) * 9) % 220;
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: y, opacity: out * clamp(p * 2), transform: `translateX(${(1 - p) * (side === 'l' ? -700 : 700)}px) rotate(${side === 'l' ? -1.5 : 1.5}deg)`,
      background: 'rgba(10,14,20,0.90)', border: `3px solid ${C.amber}`, borderRadius: 22, padding: 30, display: 'flex', gap: 30, boxShadow: `0 0 60px ${C.amber}33, 0 30px 80px rgba(0,0,0,.7)`}}>
      <div style={{position: 'relative', width: 170, height: 200, flex: '0 0 auto', overflow: 'hidden', border: '2px solid rgba(255,255,255,.3)'}}>
        <Silhouette />
        <div style={{position: 'absolute', left: 0, right: 0, top: scan, height: 6, background: C.blue, boxShadow: `0 0 20px ${C.blue}`, opacity: 0.8}} />
      </div>
      <div>
        <div style={{fontFamily: FONT_M, fontWeight: 500, fontSize: 32, letterSpacing: 6, color: C.amber}}>SHAXS ANIQLANDI</div>
        <div style={{fontFamily: FONT_H, fontSize: 64, lineHeight: 1.05, color: C.ink, textTransform: 'uppercase', margin: '6px 0 8px'}}>{name}</div>
        <div style={{fontFamily: FONT_B, fontWeight: 800, fontSize: 36, color: C.ink}}>{role}</div>
        <div style={{fontFamily: FONT_B, fontWeight: 600, fontSize: 32, color: C.dim, marginTop: 4}}>{meta}</div>
      </div>
    </div>
  );
};

/* ===================== NURLI JISM ===================== */
export const GlowObject: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const appear = prog(frame, 0, 20);
  const vanish = interpolate(frame, [dur - 40, dur - 4], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const flick = 0.85 + 0.15 * Math.sin(frame / 3) + (rng(frame) - 0.5) * 0.08;
  const hover = Math.sin(frame / 22) * 14;
  const o = appear * vanish;
  return (
    <AbsoluteFill style={{opacity: o}}>
      <div style={{position: 'absolute', left: 750 - 300, top: 560 + hover, width: 600, height: 600}}>
        {/* ko'k nurlar */}
        {[-34, -17, 0, 17, 34].map((a, i) => (
          <div key={i} style={{position: 'absolute', left: 300 - 8, top: 300, width: 16, height: 760 * (0.8 + 0.2 * Math.sin(frame / 9 + i)), transformOrigin: '50% 0', transform: `rotate(${a}deg)`,
            background: `linear-gradient(180deg, ${C.blue}, transparent)`, opacity: 0.55 * flick, filter: 'blur(5px)'}} />
        ))}
        <div style={{position: 'absolute', left: 90, top: 150, width: 420, height: 230, borderRadius: '50%', background: `radial-gradient(ellipse at 50% 40%, #fff2c2 0%, ${C.amber} 38%, #d46a00 72%, transparent 100%)`,
          boxShadow: `0 0 120px 40px rgba(255,170,30,${0.6 * flick}), 0 0 300px 120px rgba(255,120,0,${0.35 * flick})`, transform: `scale(${flick})`}} />
      </div>
      <div style={{position: 'absolute', left: SAFE.side, right: SAFE.side, top: 1320, textAlign: 'center', fontFamily: FONT_M, fontWeight: 500, fontSize: 40, letterSpacing: 6, color: C.blue, opacity: prog(frame, 20, 14)}}>GUVOHNING TA'RIFI BO'YICHA &middot; TASVIRIY</div>
    </AbsoluteFill>
  );
};

/* ===================== GAZETA SARLAVHASI ===================== */
export const Headline: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const p = spring({frame, fps: 30, config: {damping: 13, stiffness: 120}});
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const words = ["O'ZGA", 'SAYYORALIKLAR', 'BILAN', 'UCHRASHUV', 'FOJIASI'];
  return (
    <div style={{position: 'absolute', left: 50, right: 50, top: 420, opacity: out * p, transform: `rotate(${-2.5 * (1 - p) - 1.5}deg) scale(${0.85 + 0.15 * p})`, background: C.paper, padding: '36px 34px 44px', boxShadow: '0 40px 90px rgba(0,0,0,.8)'}}>
      <div style={{borderTop: '6px solid #111', borderBottom: '2px solid #111', padding: '6px 0', marginBottom: 20, fontFamily: FONT_M, fontWeight: 500, fontSize: 34, letterSpacing: 10, color: '#222', textAlign: 'center'}}>SHOSHILINCH XABAR</div>
      <div style={{fontFamily: FONT_H, fontSize: 116, lineHeight: 1.02, color: '#0d0d0d', textTransform: 'uppercase', textAlign: 'center'}}>
        {words.map((w, i) => <span key={i} style={{display: 'inline-block', marginRight: 22, opacity: prog(frame, 8 + i * 4, 8), transform: `translateY(${(1 - prog(frame, 8 + i * 4, 8)) * 40}px)`}}>{w}</span>)}
      </div>
      <div style={{marginTop: 22, fontFamily: FONT_M, fontWeight: 500, fontSize: 32, letterSpacing: 5, color: '#8a2a2a', textAlign: 'center'}}>ILLYUSTRATSIYA &middot; MATBUOT SARLAVHALARI RUHIDA</div>
    </div>
  );
};

/* ===================== NAZARIYA KARTASI ===================== */
export const TheoryCard: React.FC<{n: number; title: string; sub: string; dur: number; color?: string; icon: string}> = ({n, title, sub, dur, color = C.amber, icon}) => {
  const frame = useCurrentFrame();
  const p = spring({frame, fps: 30, config: {damping: 12, stiffness: 150}});
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 280, opacity: out * clamp(p * 1.5), transform: `translateY(${(1 - p) * -160}px)`, display: 'flex', alignItems: 'center', gap: 34,
      background: 'rgba(7,9,13,0.88)', border: `3px solid ${color}`, borderRadius: 28, padding: '34px 40px', boxShadow: `0 0 70px ${color}44, 0 30px 80px rgba(0,0,0,.7)`}}>
      <div style={{fontFamily: FONT_H, fontSize: 260, lineHeight: 0.9, color, textShadow: `0 0 50px ${color}88`}}>{n}</div>
      <div style={{flex: 1}}>
        <div style={{fontFamily: FONT_M, fontWeight: 500, fontSize: 40, letterSpacing: 8, color: C.dim}}>{n}-NAZARIYA</div>
        <div style={{fontFamily: FONT_H, fontSize: 108, lineHeight: 1, color: C.ink, textTransform: 'uppercase'}}>{title}</div>
        <div style={{fontFamily: FONT_B, fontWeight: 600, fontSize: 38, color: C.dim, marginTop: 10}}>{sub}</div>
      </div>
      <Icon name={icon} size={120} color={color} />
    </div>
  );
};

/* ===================== SAVOLLAR RO'YXATI ===================== */
export const QuestionList: React.FC<{dur: number; t0: number}> = ({dur, t0}) => {
  const frame = useCurrentFrame();
  const abs = frame / 30 + t0;
  const qs = [
    {at: 495.4, t: 'Nega aynan quyosh botganda?', icon: 'clock'},
    {at: 499.28, t: 'Nega qo\'rg\'oshin niqoblar?', icon: 'skull'},
    {at: 501.36, t: 'Ularni kim yasagan?', icon: 'eye'},
    {at: 502.66, t: 'Qanday radiatsiya kutilgan?', icon: 'wave'},
    {at: 508.28, t: 'Nega ochiq havoda yomg\'irpo\'sh?', icon: 'sun'},
    {at: 511.32, t: 'Porlagan jism nima edi?', icon: 'eye'},
  ];
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const heading = prog(frame, 0, 12);
  return (
    <AbsoluteFill style={{opacity: out}}>
      <Box y={270}><div style={{fontFamily: FONT_H, fontSize: 110, color: C.amber, opacity: heading, textTransform: 'uppercase', textShadow: '0 8px 30px #000'}}>Javobsiz savollar</div></Box>
      <div style={{position: 'absolute', left: 60, right: 60, top: 430}}>
        {qs.map((q, i) => {
          const s = spring({frame: frame - (q.at - t0) * 30, fps: 30, config: {damping: 13, stiffness: 150}});
          const active = abs >= q.at && (i === qs.length - 1 || abs < qs[i + 1].at);
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 24, marginBottom: 20, padding: '20px 28px', borderRadius: 18, background: active ? 'rgba(255,178,36,0.20)' : 'rgba(8,10,14,0.78)', border: `3px solid ${active ? C.amber : 'rgba(255,255,255,.18)'}`,
              opacity: abs >= q.at ? 1 : 0, transform: `translateX(${(1 - s) * 500}px) scale(${active ? 1.03 : 1})`}}>
              <div style={{fontFamily: FONT_H, fontSize: 80, color: C.amber, minWidth: 70}}>{i + 1}</div>
              <div style={{fontFamily: FONT_M, fontWeight: 700, fontSize: 58, color: C.ink, flex: 1, lineHeight: 1.1, textTransform: 'uppercase'}}>{q.t}</div>
              <Icon name={q.icon} size={78} color={active ? C.amber : C.dim} />
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* ===================== PUL DIAGRAMMASI ===================== */
export const MoneyBars: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const a = prog(frame, 6, 24), b = prog(frame, 40, 20);
  const bar = (label: string, h: number, color: string, p: number) => (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-end', height: 520}}>
      <div style={{width: 260, height: Math.max(8, h * p), background: `linear-gradient(180deg, ${color}, ${color}88)`, borderRadius: '14px 14px 0 0', boxShadow: `0 0 40px ${color}55`}} />
      <div style={{fontFamily: FONT_M, fontWeight: 700, fontSize: 52, color: C.ink, marginTop: 18, textTransform: 'uppercase', letterSpacing: 2}}>{label}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{opacity: out}}>
      <div style={{position: 'absolute', left: 90, right: 90, top: 330, display: 'flex', justifyContent: 'space-around', alignItems: 'flex-end', background: 'rgba(8,10,14,0.80)', borderRadius: 28, padding: '50px 30px 40px', border: '2px solid rgba(255,255,255,.2)'}}>
        {bar('Uydan', 440, C.amber, a)}
        {bar('Topilgan', 56, C.red, b)}
      </div>
    </AbsoluteFill>
  );
};

/* ===================== CTA ===================== */
export const Subscribe: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const p = spring({frame, fps: 30, config: {damping: 11, stiffness: 140}});
  const click = frame > 40;
  const press = click ? spring({frame: frame - 40, fps: 30, config: {damping: 8, stiffness: 300}}) : 0;
  const bell = frame > 56 ? Math.sin((frame - 56) * 1.1) * 22 * Math.max(0, 1 - (frame - 56) / 60) : 0;
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 600, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 30, opacity: out * p, transform: `scale(${0.7 + 0.3 * p})`}}>
      <div style={{background: click && press > 0.1 ? '#2b2b2b' : '#ff1d1d', color: '#fff', fontFamily: FONT_H, fontSize: 84, padding: '22px 56px', borderRadius: 22, letterSpacing: 3, textTransform: 'uppercase', transform: `scale(${1 - 0.06 * Math.min(1, press)})`, boxShadow: '0 20px 60px rgba(255,0,0,.35)'}}>{click && press > 0.1 ? 'Obuna bo\'ldingiz' : 'Obuna bo\'ling'}</div>
      <div style={{transform: `rotate(${bell}deg)`, transformOrigin: '50% 10%'}}>
        <svg width="120" height="120" viewBox="0 0 64 64"><path d="M32 6a4 4 0 0 1 4 4v2c9 2 14 9 14 18v10l5 8H9l5-8V30c0-9 5-16 14-18v-2a4 4 0 0 1 4-4zM27 54a5 5 0 0 0 10 0z" fill={click && frame > 56 ? C.amber : '#fff'} /></svg>
      </div>
    </div>
  );
};

export const CommentBubble: React.FC<{dur: number}> = ({dur}) => {
  const frame = useCurrentFrame();
  const p = spring({frame, fps: 30, config: {damping: 12, stiffness: 140}});
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const txt = 'Menimcha, ular...';
  const n = Math.floor(clamp((frame - 14) / 36) * txt.length);
  return (
    <div style={{position: 'absolute', left: 70, right: 70, top: 520, opacity: out * p, transform: `translateY(${(1 - p) * 80}px)`}}>
      <div style={{background: 'rgba(255,255,255,0.96)', borderRadius: 34, padding: '34px 40px', boxShadow: '0 30px 80px rgba(0,0,0,.6)'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22, marginBottom: 14}}>
          <div style={{width: 74, height: 74, borderRadius: '50%', background: '#cfd6df'}} />
          <div style={{fontFamily: FONT_B, fontWeight: 800, fontSize: 38, color: '#222'}}>Izohlar</div>
        </div>
        <div style={{fontFamily: FONT_B, fontWeight: 600, fontSize: 52, color: '#111', minHeight: 70}}>{txt.slice(0, n)}<span style={{opacity: frame % 16 < 8 ? 1 : 0}}>|</span></div>
      </div>
    </div>
  );
};
