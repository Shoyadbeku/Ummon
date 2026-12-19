import React from 'react';
import {interpolate, spring, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {BODY, C, HEAD} from './theme';

/** Letters fly in one by one with spring + blur (kinetic typography). */
export const StaggerText: React.FC<{
  text: string;
  at?: number;
  size?: number;
  color?: string;
  font?: string;
  weight?: number;
  stagger?: number;
  spacing?: number;
  shadow?: string;
  out?: number; // frame to start exit
}> = ({text, at = 0, size = 120, color = C.white, font = HEAD, weight = 400, stagger = 1.6, spacing = 4, shadow = '0 8px 40px rgba(0,0,0,0.65)', out}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const exit = out !== undefined ? interpolate(frame, [out, out + 8], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
  return (
    <div style={{display: 'flex', justifyContent: 'center', flexWrap: 'wrap', fontFamily: font, fontWeight: weight, fontSize: size, color, letterSpacing: spacing, lineHeight: 1, textShadow: shadow, opacity: exit}}>
      {text.split('').map((ch, i) => {
        const sp = spring({frame: frame - at - i * stagger, fps, config: {damping: 14, stiffness: 180, mass: 0.6}});
        const blur = (1 - Math.min(1, sp)) * 12;
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              whiteSpace: 'pre',
              opacity: Math.min(1, sp * 1.4),
              transform: `translateY(${(1 - sp) * 70}px) scale(${0.6 + 0.4 * sp})`,
              filter: blur > 0.3 ? `blur(${blur}px)` : undefined,
            }}
          >
            {ch}
          </span>
        );
      })}
    </div>
  );
};

/** Big word slams in from huge scale. */
export const Slam: React.FC<{text: string; at?: number; size?: number; color?: string; font?: string; stroke?: boolean; out?: number; rotate?: number}> = ({
  text, at = 0, size = 200, color = C.white, font = HEAD, stroke = false, out, rotate = 0,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: frame - at, fps, config: {damping: 11, stiffness: 220, mass: 0.7}});
  const sc = interpolate(sp, [0, 1], [3.2, 1]);
  const o = interpolate(frame - at, [0, 3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const exit = out !== undefined ? interpolate(frame, [out, out + 7], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
  return (
    <div
      style={{
        fontFamily: font,
        fontSize: size,
        lineHeight: 0.9,
        color: stroke ? 'transparent' : color,
        WebkitTextStroke: stroke ? `4px ${color}` : undefined,
        textAlign: 'center',
        transform: `scale(${sc}) rotate(${rotate}deg)`,
        opacity: o * exit,
        textShadow: stroke ? undefined : '0 10px 60px rgba(0,0,0,0.6)',
        letterSpacing: 2,
      }}
    >
      {text}
    </div>
  );
};

/** "FAKT 3" badge: animated ring + number. */
export const FactBadge: React.FC<{n: number; at?: number; color?: string; out?: number}> = ({n, at = 0, color = C.gold, out}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: frame - at, fps, config: {damping: 12, stiffness: 160}});
  const ring = interpolate(frame - at, [0, 18], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const exit = out !== undefined ? interpolate(frame, [out, out + 8], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}) : 1;
  const R = 92;
  const circ = 2 * Math.PI * R;
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 26, transform: `translateX(${(1 - sp) * -260}px)`, opacity: Math.min(1, sp) * exit}}>
      <div style={{position: 'relative', width: 220, height: 220}}>
        <svg width="220" height="220" style={{position: 'absolute', inset: 0, transform: 'rotate(-90deg)'}}>
          <circle cx="110" cy="110" r={R} stroke="rgba(255,255,255,0.15)" strokeWidth="10" fill="rgba(0,0,0,0.45)" />
          <circle cx="110" cy="110" r={R} stroke={color} strokeWidth="10" fill="none" strokeDasharray={circ} strokeDashoffset={circ * (1 - ring)} strokeLinecap="round" />
        </svg>
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: HEAD, fontSize: 150, color: '#fff', paddingTop: 10}}>{n}</div>
      </div>
      <div style={{fontFamily: BODY, fontWeight: 900, fontSize: 64, color, letterSpacing: 8, textShadow: '0 6px 30px rgba(0,0,0,0.7)'}}>FAKT</div>
    </div>
  );
};

/** Animated number counter. */
export const Counter: React.FC<{from?: number; to: number; at?: number; dur?: number; size?: number; color?: string; prefix?: string; suffix?: string; format?: (n: number) => string}> = ({
  from = 0, to, at = 0, dur = 30, size = 260, color = C.white, prefix = '', suffix = '', format,
}) => {
  const frame = useCurrentFrame();
  const v = interpolate(frame - at, [0, dur], [from, to], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  const done = frame - at >= dur;
  const pop = done ? interpolate(frame - at - dur, [0, 4, 10], [1, 1.12, 1], {extrapolateRight: 'clamp'}) : 1;
  const txt = format ? format(v) : Math.round(v).toString();
  return (
    <div style={{fontFamily: HEAD, fontSize: size, color, lineHeight: 0.9, transform: `scale(${pop})`, textShadow: '0 10px 60px rgba(0,0,0,0.6)', fontVariantNumeric: 'tabular-nums'}}>
      {prefix}
      {txt}
      {suffix}
    </div>
  );
};

/** Rubber-stamp style label. */
export const Stamp: React.FC<{text: string; at: number; color?: string; size?: number; rotate?: number}> = ({text, at, color = C.red, size = 96, rotate = -8}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: frame - at, fps, config: {damping: 9, stiffness: 260, mass: 0.6}});
  if (frame < at) return null;
  return (
    <div
      style={{
        display: 'inline-block',
        border: `10px solid ${color}`,
        borderRadius: 18,
        padding: '10px 34px 2px',
        fontFamily: HEAD,
        fontSize: size,
        color,
        letterSpacing: 6,
        transform: `rotate(${rotate}deg) scale(${interpolate(sp, [0, 1], [2.6, 1])})`,
        opacity: Math.min(1, sp * 2),
        background: 'rgba(0,0,0,0.35)',
        boxShadow: `0 0 40px ${color}55`,
      }}
    >
      {text}
    </div>
  );
};

/** Pill label with sweeping highlight. */
export const Pill: React.FC<{text: string; at: number; color?: string; textColor?: string; size?: number; icon?: React.ReactNode}> = ({text, at, color = C.gold, textColor = '#111', size = 50, icon}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const sp = spring({frame: frame - at, fps, config: {damping: 14, stiffness: 170}});
  const wipe = interpolate(frame - at, [0, 14], [0, 100], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  return (
    <div
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: 18,
        background: color,
        color: textColor,
        fontFamily: BODY,
        fontWeight: 900,
        fontSize: size,
        padding: '16px 34px',
        borderRadius: 14,
        clipPath: `inset(0 ${100 - wipe}% 0 0 round 14px)`,
        transform: `translateY(${(1 - sp) * 40}px)`,
        boxShadow: '0 14px 40px rgba(0,0,0,0.45)',
        letterSpacing: 1,
      }}
    >
      {icon}
      {text}
    </div>
  );
};

/* ---------- simple line icons ---------- */
export const IconBall: React.FC<{size?: number; color?: string}> = ({size = 60, color = '#111'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2">
    <circle cx="12" cy="12" r="10" />
    <path d="M12 7l4 3-1.5 4.5h-5L8 10z" fill={color} />
    <path d="M12 2v5M16 10l5-1M14.5 14.5l3 4M9.5 14.5l-3 4M8 10L3 9" />
  </svg>
);
export const IconMic: React.FC<{size?: number; color?: string}> = ({size = 60, color = '#111'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2.2" strokeLinecap="round">
    <rect x="9" y="2" width="6" height="12" rx="3" fill={color} />
    <path d="M5 11a7 7 0 0 0 14 0M12 18v4M8 22h8" />
  </svg>
);
export const IconEyeOff: React.FC<{size?: number; color?: string; progress?: number}> = ({size = 200, color = '#fff', progress = 1}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="1.6" strokeLinecap="round">
    <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z" />
    <circle cx="12" cy="12" r="3" />
    <path d="M3 3l18 18" stroke={C.red} strokeWidth="2.4" pathLength={1} strokeDasharray="1" strokeDashoffset={1 - progress} />
  </svg>
);
export const IconFilm: React.FC<{size?: number; color?: string}> = ({size = 70, color = '#111'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth="2">
    <rect x="2" y="4" width="20" height="16" rx="2" />
    <path d="M7 4v16M17 4v16M2 9h5M2 15h5M17 9h5M17 15h5" />
  </svg>
);
