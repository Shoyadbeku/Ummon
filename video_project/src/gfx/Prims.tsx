import React from 'react';
import {AbsoluteFill, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {C, FONT_B, FONT_H, FONT_M, SAFE} from '../theme';
import {clamp, fr, inOut, outExpo, prog, rng} from '../util';

/** Soniya oralig'ida ko'rinadigan qatlam. Ichkarida useCurrentFrame() lokal. */
export const At: React.FC<{s: number; e: number; children: React.ReactNode}> = ({s, e, children}) => (
  <Sequence from={fr(s)} durationInFrames={Math.max(1, fr(e) - fr(s))} layout="none">{children}</Sequence>
);

export const useSpring = (delay = 0, damping = 13, stiffness = 140, mass = 0.7) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: frame - delay, fps, config: {damping, stiffness, mass}});
};

/** Chiqishda sekin so'nish (oxirgi `d` kadr) */
export const useOut = (dur: number, d = 8) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [dur - d, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
};

export const Box: React.FC<{y: number; children: React.ReactNode; align?: 'center' | 'flex-start' | 'flex-end'; x?: number}> = ({y, children, align = 'center', x = 0}) => (
  <div style={{position: 'absolute', left: SAFE.side + x, right: SAFE.side - x, top: y, display: 'flex', flexDirection: 'column', alignItems: align, textAlign: align === 'center' ? 'center' : align === 'flex-end' ? 'right' : 'left'}}>{children}</div>
);

/** Kinetik matn: so'zma-so'z sakrab chiqadi */
export const KText: React.FC<{lines: string[]; y: number; size?: number; color?: string; accent?: number[]; gap?: number; stagger?: number; delay?: number; align?: 'center' | 'flex-start'; font?: string; dur?: number; shadow?: boolean}> = ({lines, y, size = 150, color = C.ink, accent = [], gap = 0.98, stagger = 5, delay = 0, align = 'center', font = FONT_H, dur = 9999, shadow = true}) => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [dur - 7, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Box y={y} align={align}>
      {lines.map((ln, i) => {
        const p = prog(frame, delay + i * stagger, 12);
        return (
          <div key={i} style={{fontFamily: font, fontSize: size, lineHeight: gap, color: accent.includes(i) ? C.amber : color, textTransform: 'uppercase', letterSpacing: 1,
            opacity: p * out, transform: `translateY(${(1 - p) * 90}px) scale(${0.86 + 0.14 * p})`, filter: `blur(${(1 - p) * 10}px)`,
            textShadow: shadow ? '0 6px 30px rgba(0,0,0,0.85), 0 0 2px rgba(0,0,0,0.9)' : undefined}}>{ln}</div>
        );
      })}
    </Box>
  );
};

/** "Urilgan" ulkan so'z (impakt) */
export const Slam: React.FC<{text: string; y: number; size?: number; color?: string; rot?: number; dur?: number; bg?: string}> = ({text, y, size = 220, color = C.ink, rot = -3, dur = 9999, bg}) => {
  const frame = useCurrentFrame();
  const p = spring({frame, fps: 30, config: {damping: 9, stiffness: 220, mass: 0.6}});
  const out = interpolate(frame, [dur - 6, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Box y={y}>
      <div style={{fontFamily: FONT_H, fontSize: size, color, textTransform: 'uppercase', transform: `scale(${2.2 - 1.2 * p}) rotate(${rot}deg)`, opacity: clamp(p * 1.6) * out,
        background: bg, padding: bg ? '6px 34px' : 0, textShadow: '0 10px 40px rgba(0,0,0,.9)', letterSpacing: 2}}>{text}</div>
    </Box>
  );
};

export const Chip: React.FC<{text: string; y: number; delay?: number; color?: string; x?: number; size?: number; align?: 'center' | 'flex-start' | 'flex-end'; icon?: React.ReactNode; dur?: number}> = ({text, y, delay = 0, color = C.amber, x = 0, size = 54, align = 'center', icon, dur = 9999}) => {
  const p = useSpring(delay, 14, 150);
  const frame = useCurrentFrame();
  const out = interpolate(frame, [dur - 6, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Box y={y} align={align} x={x}>
      <div style={{display: 'inline-flex', alignItems: 'center', gap: 18, background: 'rgba(8,10,14,0.78)', border: `3px solid ${color}`, borderRadius: 18, padding: '14px 30px',
        fontFamily: FONT_M, fontWeight: 700, fontSize: size, color: C.ink, letterSpacing: 2, textTransform: 'uppercase', opacity: p * out, transform: `translateX(${(1 - p) * -80}px) scale(${0.9 + 0.1 * p})`, backdropFilter: 'blur(6px)', boxShadow: `0 0 40px ${color}33`}}>
        {icon}{text}
      </div>
    </Box>
  );
};

/** Pastki-uchdan holat kartochkasi (lower third) */
export const LowerThird: React.FC<{kicker: string; title: string; y?: number; delay?: number; color?: string}> = ({kicker, title, y = 1000, delay = 0, color = C.amber}) => {
  const p = prog(useCurrentFrame(), delay, 14);
  return (
    <div style={{position: 'absolute', left: SAFE.side - 20, top: y, opacity: p, transform: `translateX(${(1 - p) * -200}px)`, background: 'linear-gradient(90deg, rgba(0,0,0,0.72), rgba(0,0,0,0.42) 75%, transparent)', padding: '20px 60px 20px 20px', borderRadius: 14}}>
      <div style={{display: 'flex'}}>
        <div style={{width: 10, background: color, marginRight: 22, boxShadow: `0 0 24px ${color}`}} />
        <div>
          <div style={{fontFamily: FONT_M, fontWeight: 500, fontSize: 40, color, letterSpacing: 6, textTransform: 'uppercase'}}>{kicker}</div>
          <div style={{fontFamily: FONT_H, fontSize: 96, color: C.ink, textTransform: 'uppercase', textShadow: '0 6px 24px #000', lineHeight: 1.05}}>{title}</div>
        </div>
      </div>
    </div>
  );
};

export const Counter: React.FC<{from: number; to: number; dur?: number; y: number; size?: number; suffix?: string; color?: string; delay?: number; format?: (n: number) => string}> = ({from, to, dur = 40, y, size = 300, suffix = '', color = C.ink, delay = 0, format}) => {
  const frame = useCurrentFrame();
  const p = prog(frame, delay, dur, inOut);
  const v = Math.round(from + (to - from) * p);
  const pop = spring({frame: frame - delay, fps: 30, config: {damping: 12, stiffness: 160}});
  return (
    <Box y={y}>
      <div style={{fontFamily: FONT_H, fontSize: size, color, lineHeight: 1, transform: `scale(${0.8 + 0.2 * pop})`, opacity: pop, textShadow: '0 10px 50px rgba(0,0,0,.9)'}}>{format ? format(v) : v}{suffix}</div>
    </Box>
  );
};

/** Ma'lumot satri; "✗" va "✓" SVG bilan */
export const Cross: React.FC<{size?: number; color?: string}> = ({size = 64, color = C.red}) => (
  <svg width={size} height={size} viewBox="0 0 64 64"><path d="M10 10 L54 54 M54 10 L10 54" stroke={color} strokeWidth="10" strokeLinecap="round" /></svg>
);
export const Check: React.FC<{size?: number; color?: string}> = ({size = 64, color = '#5dffb0'}) => (
  <svg width={size} height={size} viewBox="0 0 64 64"><path d="M8 34 L25 50 L56 14" stroke={color} strokeWidth="10" strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
);

export const ListRows: React.FC<{rows: {t: string; ok?: boolean}[]; y: number; delay?: number; step?: number; size?: number; dur?: number}> = ({rows, y, delay = 0, step = 14, size = 70, dur = 9999}) => {
  const frame = useCurrentFrame();
  const out = interpolate(frame, [dur - 7, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', left: SAFE.side, right: SAFE.side, top: y, opacity: out}}>
      {rows.map((r, i) => {
        const p = prog(frame, delay + i * step, 14);
        const cp = spring({frame: frame - (delay + i * step + 8), fps: 30, config: {damping: 8, stiffness: 240, mass: 0.6}});
        return (
          <div key={i} style={{display: 'flex', alignItems: 'center', gap: 26, marginBottom: 22, background: 'rgba(8,10,14,0.80)', borderLeft: `10px solid ${r.ok ? '#5dffb0' : C.red}`, borderRadius: 14, padding: '18px 28px',
            transform: `translateX(${(1 - p) * -600}px)`, opacity: p}}>
            <div style={{transform: `scale(${cp})`}}>{r.ok ? <Check size={size} /> : <Cross size={size} />}</div>
            <div style={{fontFamily: FONT_M, fontWeight: 700, fontSize: size, color: C.ink, textTransform: 'uppercase', letterSpacing: 2}}>{r.t}</div>
          </div>
        );
      })}
    </div>
  );
};

export const Stamp: React.FC<{text: string; y: number; color?: string; rot?: number; size?: number; delay?: number; dur?: number}> = ({text, y, color = C.red, rot = -8, size = 110, delay = 0, dur = 9999}) => {
  const frame = useCurrentFrame();
  const p = spring({frame: frame - delay, fps: 30, config: {damping: 8, stiffness: 260, mass: 0.5}});
  const out = interpolate(frame, [dur - 6, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <Box y={y}>
      <div style={{fontFamily: FONT_H, fontSize: size, color, border: `10px solid ${color}`, padding: '8px 40px', borderRadius: 16, letterSpacing: 4, textTransform: 'uppercase',
        transform: `rotate(${rot}deg) scale(${p > 0 ? 3 - 2 * p : 0})`, opacity: clamp(p * 2) * out * 0.95, textShadow: '0 0 30px rgba(0,0,0,.6)', background: 'rgba(0,0,0,0.30)', mixBlendMode: 'normal'}}>{text}</div>
    </Box>
  );
};

export const Chapter: React.FC<{n: string; title: string; y?: number; color?: string; dur?: number; sub?: string}> = ({n, title, y = 500, color = C.amber, dur = 9999, sub}) => {
  const frame = useCurrentFrame();
  const p = prog(frame, 0, 16);
  const out = interpolate(frame, [dur - 8, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const line = prog(frame, 6, 20, inOut);
  return (
    <Box y={y}>
      <div style={{opacity: p * out}}>
        <div style={{fontFamily: FONT_M, fontWeight: 500, fontSize: 52, letterSpacing: 18, color, textTransform: 'uppercase', transform: `translateY(${(1 - p) * -40}px)`}}>{n}</div>
        <div style={{height: 6, width: 520 * line, background: color, margin: '16px auto', boxShadow: `0 0 30px ${color}`}} />
        <div style={{fontFamily: FONT_H, fontSize: 168, lineHeight: 1, color: C.ink, textTransform: 'uppercase', textShadow: '0 12px 50px #000', transform: `scale(${0.9 + 0.1 * p})`}}>{title}</div>
        {sub && <div style={{fontFamily: FONT_B, fontWeight: 600, fontSize: 46, color: C.dim, marginTop: 14, letterSpacing: 3}}>{sub}</div>}
      </div>
    </Box>
  );
};

/** SVG ikonkalar */
export const Icon: React.FC<{name: string; size?: number; color?: string}> = ({name, size = 120, color = C.ink}) => {
  const p = {fill: 'none', stroke: color, strokeWidth: 5, strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const};
  const paths: Record<string, React.ReactNode> = {
    bottle: <><path {...p} d="M26 8h12v10l6 10v26a4 4 0 0 1-4 4H24a4 4 0 0 1-4-4V28l6-10z" /><path {...p} d="M20 36h24" /></>,
    towel: <><path {...p} d="M10 14h44v36H10z" /><path {...p} d="M10 24h44M10 34h44" /></>,
    clock: <><circle {...p} cx="32" cy="32" r="24" /><path {...p} d="M32 18v15l10 6" /></>,
    bus: <><rect {...p} x="8" y="10" width="48" height="38" rx="8" /><path {...p} d="M8 30h48M18 54v-6M46 54v-6" /><circle {...p} cx="20" cy="39" r="2" /><circle {...p} cx="44" cy="39" r="2" /></>,
    sun: <><circle {...p} cx="32" cy="32" r="11" /><path {...p} d="M32 6v8M32 50v8M6 32h8M50 32h8M13 13l6 6M45 45l6 6M13 51l6-6M45 19l6-6" /></>,
    cash: <><rect {...p} x="6" y="16" width="52" height="32" rx="4" /><circle {...p} cx="32" cy="32" r="8" /></>,
    watch: <><circle {...p} cx="32" cy="32" r="15" /><path {...p} d="M26 8h12l2 9M26 56h12l2-9M32 25v8l5 3" /></>,
    tv: <><rect {...p} x="6" y="12" width="52" height="34" rx="5" /><path {...p} d="M22 54h20M26 46v8M38 46v8" /></>,
    radio: <><rect {...p} x="6" y="20" width="52" height="32" rx="5" /><circle {...p} cx="22" cy="36" r="8" /><path {...p} d="M38 30h14M38 38h14M14 20L46 6" /></>,
    pin: <><path {...p} d="M32 58C20 42 14 32 14 24a18 18 0 0 1 36 0c0 8-6 18-18 34z" /><circle {...p} cx="32" cy="24" r="6" /></>,
    skull: <><path {...p} d="M14 34a18 18 0 1 1 36 0v8l-6 2v8H20v-8l-6-2z" /><circle {...p} cx="24" cy="32" r="4" /><circle {...p} cx="40" cy="32" r="4" /></>,
    doc: <><path {...p} d="M14 6h26l12 12v40H14z" /><path {...p} d="M40 6v12h12M22 30h22M22 40h22M22 50h14" /></>,
    pill: <><rect {...p} x="6" y="22" width="52" height="20" rx="10" transform="rotate(-35 32 32)" /><path {...p} d="M26 22l12 20" transform="rotate(-35 32 32)" /></>,
    eye: <><path {...p} d="M4 32C14 16 50 16 60 32 50 48 14 48 4 32z" /><circle {...p} cx="32" cy="32" r="8" /></>,
    wave: <><path {...p} d="M4 32h10l5-18 8 36 8-30 5 12h20" /></>,
  };
  return <svg width={size} height={size} viewBox="0 0 64 64">{paths[name]}</svg>;
};

export const Trefoil: React.FC<{size?: number; delay?: number; y?: number}> = ({size = 460, delay = 0, y = 560}) => {
  const frame = useCurrentFrame();
  const p = spring({frame: frame - delay, fps: 30, config: {damping: 11, stiffness: 120}});
  const sector = (a0: number, a1: number, r0: number, r1: number) => {
    const P = (a: number, r: number) => `${(r * Math.cos((a * Math.PI) / 180)).toFixed(2)} ${(r * Math.sin((a * Math.PI) / 180)).toFixed(2)}`;
    return `M ${P(a0, r0)} L ${P(a0, r1)} A ${r1} ${r1} 0 0 1 ${P(a1, r1)} L ${P(a1, r0)} A ${r0} ${r0} 0 0 0 ${P(a0, r0)} Z`;
  };
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: y, display: 'flex', justifyContent: 'center', transform: `scale(${p}) rotate(${(1 - p) * 120 + frame * 0.6}deg)`, opacity: p, filter: 'drop-shadow(0 0 40px rgba(255,200,0,.55))'}}>
      <svg width={size} height={size} viewBox="-100 -100 200 200">
        <circle r="97" fill="#101010" stroke="#ffd21e" strokeWidth="5" />
        {[-150, -30, 90].map((a) => <path key={a} d={sector(a, a + 60, 22, 80)} fill="#ffd21e" />)}
        <circle r="14" fill="#ffd21e" />
      </svg>
    </div>
  );
};
