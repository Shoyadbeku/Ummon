import type {CSSProperties, ReactNode} from 'react';
import {AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
export const C = {amber: '#FFB224', red: '#FF3B2F', green: '#3FAE49', ink: '#070b13', white: '#fff'};
export const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const out = Easing.bezier(0.16, 1, 0.3, 1);
export const usePop = (delay = 0, damping = 13, stiffness = 210) => {const frame = useCurrentFrame(); const {fps} = useVideoConfig(); return spring({frame: frame - delay, fps, config: {damping, stiffness, mass: 0.7}});};

/** Kinetic headline: every word punches in with vertical motion blur. `at` = local frame per word, from the voice timing. */
export const Kinetic = ({words, at, size = 150, y, color = C.white, accent = {}, align = 'center', slam = false, leave, lh = 1.12}: {words: string[][]; at: number[]; size?: number; y: number; color?: string; accent?: Record<number, string>; align?: 'center' | 'left'; slam?: boolean; leave?: number; lh?: number}) => {
  const fr = useCurrentFrame(); const {fps} = useVideoConfig(); let i = -1;
  const lv = leave === undefined ? 0 : interpolate(fr, [leave, leave + 6], [0, 1], {...cl, easing: Easing.in(Easing.cubic)});
  return <div style={{position: 'absolute', left: 60, right: 60, top: y, textAlign: align, fontFamily: 'Anton', fontSize: size, lineHeight: lh, textTransform: 'uppercase', letterSpacing: 1, transform: `translateY(${-lv * 80}px)`, opacity: 1 - lv}}>
    {words.map((line, l) => <div key={l} style={{display: 'flex', gap: size * 0.24, justifyContent: align === 'center' ? 'center' : 'flex-start'}}>{line.map((w) => {
      i++; const d = at[i] ?? at[at.length - 1]; const p = spring({frame: fr - d, fps, config: slam ? {damping: 16, stiffness: 320, mass: 0.6} : {damping: 14, stiffness: 200, mass: 0.6}});
      const blur = interpolate(fr - d, [0, 4], [14, 0], cl); const box = accent[i]?.startsWith('box:') ? accent[i].slice(4) : null;
      return <span key={i} style={{display: 'inline-block', opacity: fr >= d ? 1 : 0, transform: slam ? `scale(${interpolate(p, [0, 1], [2.3, 1])}) rotate(${interpolate(p, [0, 1], [-5, 0])}deg)` : `translateY(${(1 - p) * size * 0.8}px) scale(${0.8 + 0.2 * p})`, filter: `blur(${blur}px)`, color: box ? '#fff' : accent[i] ?? color, background: box ?? undefined, padding: box ? `0 ${size * 0.16}px` : undefined, borderRadius: 14, textShadow: box ? undefined : '0 6px 34px rgba(0,0,0,.75), 0 2px 6px rgba(0,0,0,.6)'}}>{w}</span>;
    })}</div>)}
  </div>;
};
export const Tag = ({children, y = 300, delay = 0, style}: {children: ReactNode; y?: number; delay?: number; style?: CSSProperties}) => {
  const p = usePop(delay, 18, 160);
  return <div style={{position: 'absolute', left: 64, top: y, opacity: p, transform: `translateX(${(1 - p) * -60}px)`, fontFamily: 'Manrope', fontWeight: 700, fontSize: 32, color: '#fff', background: 'rgba(7,11,19,.62)', borderRadius: 40, padding: '12px 28px', ...style}}>{children}</div>;
};
export const Bubble = ({children, mine, y, delay, tail = true, size = 58, name, scale = 1}: {children: ReactNode; mine?: boolean; y: number; delay: number; tail?: boolean; size?: number; name?: string; scale?: number}) => {
  const p = usePop(delay, 14, 190);
  return <div style={{position: 'absolute', top: y, [mine ? 'right' : 'left']: 70, maxWidth: 860, transformOrigin: mine ? '100% 100%' : '0% 100%', transform: `scale(${p * scale}) translateY(${(1 - p) * 60}px)`, opacity: Math.min(1, p * 2)}}>
    {name && <div style={{fontFamily: 'Manrope', fontWeight: 800, fontSize: 34, color: '#fff', margin: '0 0 12px 20px', textShadow: '0 2px 12px #000'}}>{name}</div>}
    <div style={{fontFamily: 'Manrope', fontWeight: 700, fontSize: size, lineHeight: 1.22, color: mine ? '#fff' : '#0d1420', background: mine ? 'linear-gradient(160deg,#2d8cff,#1465e8)' : '#f4f6fa', padding: '30px 42px', borderRadius: 52, borderBottomRightRadius: mine && tail ? 12 : 52, borderBottomLeftRadius: !mine && tail ? 12 : 52, boxShadow: '0 26px 70px rgba(0,0,0,.5)'}}>{children}</div>
  </div>;
};
export const Dots = () => {const fr = useCurrentFrame(); return <div style={{display: 'flex', gap: 20, padding: '12px 6px'}}>{[0, 1, 2].map((i) => <div key={i} style={{width: 34, height: 34, borderRadius: 17, background: '#7b8799', transform: `translateY(${-16 * Math.max(0, Math.sin((fr - i * 4) / 3.4))}px)`}} />)}</div>;};

/** 2.5D plane ticket */
export const Ticket = ({delay}: {delay: number}) => {
  const fr = useCurrentFrame(); const p = usePop(delay, 13, 120); const t = fr - delay;
  return <div style={{position: 'absolute', left: 110, top: 1010, width: 860, perspective: 1400}}><div style={{opacity: Math.min(1, p * 3), transform: `translateY(${(1 - p) * 900}px) rotateX(${(1 - p) * 70 + 8}deg) rotateY(${Math.sin(t / 16) * 9}deg) rotateZ(${(1 - p) * -30 - 5}deg)`, display: 'flex', height: 350, borderRadius: 34, overflow: 'hidden', boxShadow: '0 50px 90px rgba(0,0,0,.65)', background: '#f7f3ea', color: '#111a2b'}}>
    <div style={{flex: 1, padding: '30px 40px', fontFamily: 'Anton'}}>
      <div style={{fontFamily: 'Manrope', fontWeight: 800, fontSize: 28, color: '#8b93a3', letterSpacing: 4}}>CHIPTA</div>
      <div style={{fontSize: 74, marginTop: 14, display: 'flex', alignItems: 'center', gap: 20}}>MOSKVA<svg width={70} height={70} viewBox="-50 -50 100 100"><path transform="rotate(90)" d="M0-46C7-46 9-34 9-26V-10L46 14V24L9 12V32L20 42V48L0 42-20 48V42L-9 32V12L-46 24V14L-9-10V-26C-9-34-7-46 0-46Z" fill="#111a2b" /></svg></div>
      <div style={{fontSize: 74, lineHeight: 1.2}}>TOSHKENT</div>
    </div>
    <div style={{width: 210, background: C.amber, borderLeft: '7px dashed #f7f3ea', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 7}}>{Array.from({length: 13}, (_, i) => <div key={i} style={{width: 3 + random(i) * 9, height: 230, background: '#111a2b'}} />)}</div>
  </div></div>;
};
export const Months = () => {
  const fr = useCurrentFrame();
  return <div style={{position: 'absolute', left: 90, right: 90, top: 980, display: 'flex', gap: 26, alignItems: 'flex-end', height: 380}}>{[0, 1, 2, 3].map((i) => {
    const s = 3 + i * 10; const up = interpolate(fr, [s, s + 5], [0, 1], {...cl, easing: out}); const lvl = interpolate(fr, [s + 5, s + 13], [1, 0.05], {...cl, easing: Easing.inOut(Easing.quad)}); const h = up * lvl;
    return <div key={i} style={{flex: 1, opacity: 0.35 + 0.65 * up}}><div style={{height: 300, borderRadius: 26, background: 'rgba(255,255,255,.16)', border: '3px solid rgba(255,255,255,.4)', overflow: 'hidden', display: 'flex', alignItems: 'flex-end'}}><div style={{width: '100%', height: `${h * 100}%`, background: h < 0.35 ? C.red : C.amber}} /></div><div style={{fontFamily: 'Manrope', fontWeight: 800, fontSize: 34, color: '#fff', textAlign: 'center', marginTop: 14, textShadow: '0 2px 10px #000'}}>{i + 1}-oy</div></div>;
  })}</div>;
};
const Man = ({x, s, color, delay, label}: {x: number; s: number; color: string; delay: number; label: string}) => {const p = usePop(delay); return <g transform={`translate(${x},420) scale(${p * s})`}><circle cy={-225} r={52} fill={color} /><path d="M-85 0V-85A85 85 0 0 1 85-85V0Z" fill={color} /><text y={54} textAnchor="middle" fontFamily="Manrope" fontWeight={800} fontSize={40} fill="#fff">{label}</text></g>;};
export const Brothers = () => <svg width={1080} height={520} style={{position: 'absolute', top: 960, filter: 'drop-shadow(0 16px 30px rgba(0,0,0,.6))'}}><Man x={250} s={1.12} color="#e9eef7" delay={11} label="aka" /><Man x={830} s={1.12} color="#e9eef7" delay={15} label="aka" /><Man x={540} s={1.0} color={C.amber} delay={5} label="Akmal" /></svg>;
/** Corner brackets that follow an object; keys = [frame, cx, cy, w, h] in 0..1 */
export const Track = ({keys, label, color = C.amber}: {keys: number[][]; label: string; color?: string}) => {
  const fr = useCurrentFrame(); const p = usePop(2, 16, 180); const v = (i: number) => interpolate(fr, keys.map((k) => k[0]), keys.map((k) => k[i]), cl);
  const w = v(3) * 1080 * (1.5 - 0.5 * p), h = v(4) * 1920 * (1.5 - 0.5 * p), x = v(1) * 1080 - w / 2, y = v(2) * 1920 - h / 2, L = 70;
  return <svg width={1080} height={1920} style={{position: 'absolute', opacity: p}}><g fill="none" stroke={color} strokeWidth={9} strokeLinecap="round">
    <path d={`M${x} ${y + L}V${y}H${x + L}M${x + w - L} ${y}H${x + w}V${y + L}M${x + w} ${y + h - L}V${y + h}H${x + w - L}M${x + L} ${y + h}H${x}V${y + h - L}`} /></g>
    <g transform={`translate(${x},${y - 100})`}><rect width={label.length * 36 + 50} height={82} rx={16} fill={color} /><text x={25} y={63} fontFamily="Anton" fontSize={58} fill="#111">{label}</text></g></svg>;
};
export const Cctv = () => {const fr = useCurrentFrame(); return <AbsoluteFill><AbsoluteFill style={{background: 'repeating-linear-gradient(0deg,rgba(0,0,0,.26) 0 3px,transparent 3px 7px)'}} /><div style={{position: 'absolute', left: 0, right: 0, height: 160, top: ((fr * 46) % 2100) - 160, background: 'linear-gradient(transparent,rgba(190,230,255,.12),transparent)'}} /><div style={{position: 'absolute', left: 70, top: 270, display: 'flex', alignItems: 'center', gap: 18, fontFamily: 'Manrope', fontWeight: 800, fontSize: 38, color: '#fff'}}><div style={{width: 30, height: 30, borderRadius: 15, background: C.red, opacity: fr % 16 < 10 ? 1 : 0.15}} />REC</div></AbsoluteFill>;};
export const Finish = () => {const fr = useCurrentFrame(); const t = Math.floor(fr / 2);
  return <AbsoluteFill style={{pointerEvents: 'none'}}><AbsoluteFill style={{background: 'radial-gradient(ellipse at 50% 46%,transparent 52%,rgba(0,0,0,.5) 100%)'}} />
    <AbsoluteFill style={{backgroundImage: `url(${staticFile('grain.png')})`, backgroundPosition: `${random('x' + t) * 640}px ${random('y' + t) * 640}px`, mixBlendMode: 'overlay', opacity: 0.1}} /><Img src={staticFile('grain.png')} style={{display: 'none'}} /></AbsoluteFill>;};
export const Leak = ({seed}: {seed: string}) => {const fr = useCurrentFrame(); const x = random(seed) * 100; const o = interpolate(fr, [0, 8, 26], [0.5, 0.3, 0.1], cl); return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: o, background: `radial-gradient(circle at ${x + fr * 1.2}% 12%,rgba(255,150,50,.9),transparent 45%)`}} />;};
