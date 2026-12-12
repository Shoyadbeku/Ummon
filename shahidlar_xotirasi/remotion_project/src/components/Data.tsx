import React from 'react';
import {AbsoluteFill, Img, useCurrentFrame} from 'remotion';
import {C} from '../theme';
import {HEAD, BODY} from '../fonts';
import {prog, ease, easeInOut, rand} from '../anim';
import {Kicker, Reveal} from './Type';
import {iconSrc, IconLayer} from './IconShot';

const fmt = (n: number) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

// Animated counter with icon and caption.
export const Counter: React.FC<{
  value: number;
  prefix?: string;
  suffix?: string;
  kicker?: string;
  label: string;
  sub?: string;
  img?: string;
  dur: number;
  at?: number;
  color?: string;
  dots?: boolean;
}> = ({value, prefix = '', suffix = '', kicker, label, sub, img, dur, at = 8, color = C.yellow, dots = true}) => {
  const f = useCurrentFrame();
  const p = prog(f, at, 50, easeInOut);
  const pop = prog(f, at + 46, 10);
  return (
    <AbsoluteFill>
      {img && <IconLayer name={img} dur={dur} x={1440} y={520} h={560} move="pushIn" rings={false} />}
      {dots && <DotField value={value} f={f} at={at} />}
      <div style={{position: 'absolute', left: 150, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 10, width: 980}}>
        {kicker && <Kicker text={kicker} delay={2} />}
        <div
          style={{
            fontFamily: HEAD,
            fontWeight: 700,
            fontSize: 230,
            lineHeight: 1,
            color,
            letterSpacing: '-0.01em',
            transform: `scale(${1 + 0.04 * Math.sin(pop * Math.PI)})`,
            transformOrigin: 'left center',
            opacity: prog(f, at - 4, 8),
            textShadow: '0 10px 40px rgba(0,0,0,0.5)',
          }}
        >
          {prefix}
          {fmt(value * p)}
          {suffix}
        </div>
        <Reveal delay={at + 10}>
          <div style={{fontFamily: HEAD, fontWeight: 600, fontSize: 64, color: C.white, textTransform: 'uppercase', lineHeight: 1.05}}>{label}</div>
        </Reveal>
        {sub && (
          <div style={{fontFamily: BODY, fontSize: 28, color: C.grey, opacity: prog(f, at + 22, 20), marginTop: 10}}>{sub}</div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// A field of small marks, each one "a person" (symbolic density, not to scale).
const DotField: React.FC<{value: number; f: number; at: number}> = ({f, at}) => {
  const cols = 60;
  const rows = 6;
  const items = [];
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const i = r * cols + c;
      const p = prog(f, at + rand(i) * 50, 10);
      items.push(<rect key={i} x={150 + c * 27} y={890 + r * 22} width={14} height={12} rx={2} fill={C.white} opacity={0.08 + 0.32 * p} />);
    }
  }
  return (
    <svg width={1920} height={1080} style={{position: 'absolute'}}>
      {items}
    </svg>
  );
};

// Horizontal timeline with year stops; `active` items light up at their frame.
export const Timeline: React.FC<{items: {year: string; label: string; at: number}[]; kicker?: string; dur: number; img?: string}> = ({items, kicker, img, dur}) => {
  const f = useCurrentFrame();
  const x0 = 180;
  const x1 = 1740;
  const y = 640;
  const lp = prog(f, 4, 40, easeInOut);
  const n = items.length;
  return (
    <AbsoluteFill>
      {img && <IconLayer name={img} dur={dur} x={960} y={330} h={400} move="drift" rings={false} />}
      {kicker && (
        <div style={{position: 'absolute', left: x0, top: 120}}>
          <Kicker text={kicker} delay={2} />
        </div>
      )}
      <svg width={1920} height={1080} style={{position: 'absolute'}}>
        <line x1={x0} y1={y} x2={x0 + (x1 - x0) * lp} y2={y} stroke={C.line} strokeWidth={3} />
        {items.map((it, i) => {
          const x = n === 1 ? 960 : x0 + ((x1 - x0) * i) / (n - 1);
          const p = prog(f, it.at, 16);
          return (
            <g key={i}>
              <line x1={x0} y1={y} x2={x} y2={y} stroke={C.yellow} strokeWidth={3} opacity={p} />
              <circle cx={x} cy={y} r={10 + 6 * p} fill={p > 0.5 ? C.yellow : C.bg} stroke={C.yellow} strokeWidth={3} />
            </g>
          );
        })}
      </svg>
      {items.map((it, i) => {
        const x = n === 1 ? 960 : x0 + ((x1 - x0) * i) / (n - 1);
        const p = prog(f, it.at, 18, ease);
        return (
          <div key={i} style={{position: 'absolute', left: x - 200, width: 400, top: y + 40, textAlign: 'center', opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
            <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: 76, color: C.white, lineHeight: 1}}>{it.year}</div>
            <div style={{fontFamily: BODY, fontSize: 26, color: C.grey, marginTop: 10, lineHeight: 1.35}}>{it.label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// Massive date/number typography with an icon behind.
export const BigDate: React.FC<{text: string; sub?: string; kicker?: string; img?: string; dur: number; size?: number}> = ({
  text,
  sub,
  kicker,
  img,
  dur,
  size = 380,
}) => {
  const f = useCurrentFrame();
  const chars = text.split('').map((c) => (c === ' ' ? '\u00A0' : c));
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center'}}>
      {img && (
        <div style={{position: 'absolute', inset: 0, opacity: 0.55}}>
          <IconLayer name={img} dur={dur} h={820} move="pullOut" rings={false} glow={C.red} />
        </div>
      )}
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at center, rgba(10,13,19,0.25), rgba(10,13,19,0.75))'}} />
      <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', zIndex: 2}}>
        {kicker && <Kicker text={kicker} delay={2} />}
        <div style={{display: 'flex', fontFamily: HEAD, fontWeight: 700, fontSize: size, color: C.white, lineHeight: 1, letterSpacing: '0.02em'}}>
          {chars.map((ch, i) => {
            const p = prog(f, 4 + i * 3, 18, ease);
            return (
              <span key={i} style={{display: 'inline-block', opacity: p, transform: `translateY(${(1 - p) * 80}px) scale(${1.3 - 0.3 * p})`, filter: `blur(${(1 - p) * 10}px)`, color: ch === '–' ? C.yellow : undefined}}>
                {ch}
              </span>
            );
          })}
        </div>
        {sub && (
          <Reveal delay={22}>
            <div style={{fontFamily: HEAD, fontWeight: 500, fontSize: 52, letterSpacing: '0.18em', color: C.yellow, textTransform: 'uppercase'}}>{sub}</div>
          </Reveal>
        )}
      </div>
    </AbsoluteFill>
  );
};

// N portraits/symbols side by side with names (split screen).
export const Panels: React.FC<{items: {img: string; name: string; role?: string; at: number}[]; kicker?: string; dur: number; title?: string}> = ({
  items,
  kicker,
  title,
}) => {
  const f = useCurrentFrame();
  const n = items.length;
  const w = 1920 / n;
  return (
    <AbsoluteFill>
      {items.map((it, i) => {
        const p = prog(f, it.at, 22, ease);
        const zoom = 1 + (f - it.at) * 0.0006;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: i * w,
              top: 0,
              width: w,
              height: 1080,
              overflow: 'hidden',
              clipPath: `inset(${(1 - p) * 50}% 0 ${(1 - p) * 50}% 0)`,
              borderRight: i < n - 1 ? `1px solid ${C.line}` : undefined,
              background: i % 2 ? '#161c27' : '#131822',
            }}
          >
            <Img
              src={iconSrc(it.img)}
              style={{position: 'absolute', left: '50%', top: '44%', maxWidth: w * 0.82, maxHeight: 520, transform: `translate(-50%,-50%) scale(${zoom})`, filter: 'drop-shadow(0 20px 30px rgba(0,0,0,0.5))'}}
            />
            <div style={{position: 'absolute', left: 0, right: 0, bottom: 210, textAlign: 'center', opacity: prog(f, it.at + 12, 16)}}>
              <div style={{fontFamily: HEAD, fontWeight: 700, fontSize: n > 2 ? 54 : 64, color: C.white, textTransform: 'uppercase', letterSpacing: '0.03em'}}>{it.name}</div>
              {it.role && <div style={{fontFamily: HEAD, fontSize: 24, letterSpacing: '0.26em', color: C.yellow, textTransform: 'uppercase', marginTop: 6}}>{it.role}</div>}
            </div>
          </div>
        );
      })}
      {(kicker || title) && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 70, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8}}>
          {kicker && <Kicker text={kicker} delay={2} />}
          {title && <div style={{fontFamily: HEAD, fontSize: 40, color: C.white, opacity: prog(f, 8, 20), letterSpacing: '0.1em'}}>{title}</div>}
        </div>
      )}
    </AbsoluteFill>
  );
};

// Category list (e.g. who were the victims) with icon; rows reveal on cue.
export const ListShot: React.FC<{items: {text: string; at: number}[]; kicker?: string; img?: string; dur: number}> = ({items, kicker, img, dur}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      {img && <IconLayer name={img} dur={dur} x={1380} y={540} h={640} move="pushIn" />}
      <div style={{position: 'absolute', left: 150, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 6}}>
        {kicker && (
          <div style={{marginBottom: 24}}>
            <Kicker text={kicker} delay={2} />
          </div>
        )}
        {items.map((it, i) => {
          const p = prog(f, it.at, 16, ease);
          return (
            <div key={i} style={{display: 'flex', alignItems: 'center', gap: 22, opacity: p, transform: `translateX(${(1 - p) * -40}px)`}}>
              <div style={{width: 12, height: 12, background: C.yellow, transform: 'rotate(45deg)'}} />
              <div style={{fontFamily: HEAD, fontWeight: 600, fontSize: 60, color: C.white, textTransform: 'uppercase', lineHeight: 1.18}}>{it.text}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
