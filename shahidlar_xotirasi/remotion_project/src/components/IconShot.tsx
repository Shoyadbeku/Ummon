import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {C} from '../theme';
import {prog, ease, lerp, easeInOut} from '../anim';
import {Kicker, Title, Body} from './Type';
import {HudFrame} from './Hud';

export type Move = 'pushIn' | 'pullOut' | 'panL' | 'panR' | 'rise' | 'drift' | 'tiltIn';

export const iconSrc = (name: string) => staticFile(`cut/${name}.png`);

// One illustrated asset with depth: blurred far copy, glow, rings, sharp icon, camera move.
export const IconLayer: React.FC<{
  name: string;
  dur: number;
  move?: Move;
  x?: number; // center x px
  y?: number;
  h?: number; // target height px
  glow?: string;
  rings?: boolean;
  delay?: number;
  far?: boolean;
  maxW?: number;
}> = ({name, dur, move = 'pushIn', x = 960, y = 540, h = 760, glow = C.yellow, rings = true, delay = 0, far = true, maxW}) => {
  const f = useCurrentFrame();
  const t = Math.min(1, Math.max(0, (f - delay) / Math.max(1, dur - delay)));
  const tt = easeInOut(t);
  const pin = prog(f, delay, 26, ease);
  let s = 1;
  let dx = 0;
  let dy = 0;
  let rot = 0;
  switch (move) {
    case 'pushIn':
      s = lerp(0.96, 1.1, tt);
      break;
    case 'pullOut':
      s = lerp(1.14, 0.98, tt);
      break;
    case 'panL':
      dx = lerp(50, -50, tt);
      s = 1.04;
      break;
    case 'panR':
      dx = lerp(-50, 50, tt);
      s = 1.04;
      break;
    case 'rise':
      dy = lerp(40, -20, tt);
      s = lerp(1, 1.06, tt);
      break;
    case 'drift':
      dx = Math.sin(t * Math.PI) * 18;
      dy = lerp(10, -10, tt);
      s = lerp(1.0, 1.05, tt);
      break;
    case 'tiltIn':
      rot = lerp(-2.2, 0.8, tt);
      s = lerp(0.98, 1.08, tt);
      break;
  }
  const appear = 0.86 + 0.14 * pin;
  return (
    <AbsoluteFill>
      {/* glow */}
      <div
        style={{
          position: 'absolute',
          left: x - h * 0.75,
          top: y - h * 0.75,
          width: h * 1.5,
          height: h * 1.5,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${glow}2a 0%, ${glow}0d 35%, transparent 68%)`,
          opacity: pin,
          transform: `translate(${dx * 0.3}px, ${dy * 0.3}px) scale(${0.9 + 0.1 * tt})`,
        }}
      />
      {rings && <Rings x={x + dx * 0.4} y={y + dy * 0.4} r={h * 0.56} delay={delay} />}
      {far && (
        <Img
          src={iconSrc(name)}
          style={{
            position: 'absolute',
            left: x,
            top: y,
            height: h * 1.35,
            transform: `translate(-50%,-50%) translate(${dx * -0.5}px, ${dy * -0.5}px) scale(${s * 1.05})`,
            filter: 'blur(26px) saturate(0.9)',
            opacity: 0.16 * pin,
          }}
        />
      )}
      <Img
        src={iconSrc(name)}
        style={{
          position: 'absolute',
          left: x,
          top: y,
          maxHeight: h,
          maxWidth: maxW ?? h * 1.45,
          transform: `translate(-50%,-50%) translate(${dx}px, ${dy + (1 - pin) * 30}px) scale(${s * appear}) rotate(${rot}deg)`,
          opacity: pin,
          filter: `drop-shadow(0 30px 40px rgba(0,0,0,0.45))`,
        }}
      />
    </AbsoluteFill>
  );
};

export const Rings: React.FC<{x: number; y: number; r: number; delay?: number}> = ({x, y, r, delay = 0}) => {
  const f = useCurrentFrame();
  const p = prog(f, delay + 4, 40, ease);
  const rot = f * 0.12;
  const c1 = 2 * Math.PI * r;
  const c2 = 2 * Math.PI * (r + 34);
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
      <g transform={`rotate(${rot} ${x} ${y})`}>
        <circle cx={x} cy={y} r={r} fill="none" stroke={C.line} strokeWidth={1.5} strokeDasharray={`${c1 * p} ${c1}`} />
        <circle
          cx={x}
          cy={y}
          r={r + 34}
          fill="none"
          stroke={C.yellow}
          strokeOpacity={0.35}
          strokeWidth={1}
          strokeDasharray="2 10"
          strokeDashoffset={-f * 0.6}
          style={{opacity: p}}
        />
        {[0, 90, 180, 270].map((a) => (
          <line
            key={a}
            x1={x + Math.cos((a * Math.PI) / 180) * (r - 8)}
            y1={y + Math.sin((a * Math.PI) / 180) * (r - 8)}
            x2={x + Math.cos((a * Math.PI) / 180) * (r + 8)}
            y2={y + Math.sin((a * Math.PI) / 180) * (r + 8)}
            stroke={C.yellow}
            strokeWidth={2}
            opacity={p * 0.8}
          />
        ))}
      </g>
      <circle cx={x} cy={y} r={r + 34} fill="none" stroke="transparent" strokeDasharray={`${c2}`} />
    </svg>
  );
};

export type IconShotProps = {
  img: string;
  dur: number;
  layout?: 'center' | 'left' | 'right';
  kicker?: string;
  title?: string[];
  body?: string;
  move?: Move;
  hud?: string; // small top-left tag
  glow?: string;
  titleSize?: number;
};

// Full scene: icon + typographic block.
export const IconShot: React.FC<IconShotProps> = ({
  img,
  dur,
  layout = 'right',
  kicker,
  title,
  body,
  move = 'pushIn',
  hud,
  glow,
  titleSize = 92,
}) => {
  const hasText = !!(kicker || title || body);
  const iconX = !hasText || layout === 'center' ? 960 : layout === 'right' ? 1320 : 600;
  const iconH = !hasText || layout === 'center' ? 780 : 700;
  const textLeft = layout === 'right' ? 150 : 1080;
  const iconY = layout === 'center' && hasText ? 470 : 540;
  return (
    <AbsoluteFill>
      <IconLayer name={img} dur={dur} move={move} x={iconX} y={iconY} h={layout === 'center' && hasText ? 640 : iconH} glow={glow} maxW={hasText && layout !== 'center' ? 800 : undefined} />
      {hasText && layout !== 'center' && (
        <div style={{position: 'absolute', left: textLeft, top: 0, bottom: 0, width: 700, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 26}}>
          {kicker && <Kicker text={kicker} delay={6} />}
          {title && <Title lines={title} delay={10} size={titleSize} />}
          {body && <Body text={body} delay={22} />}
        </div>
      )}
      {hasText && layout === 'center' && (
        <div style={{position: 'absolute', left: 0, right: 0, top: 820, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
          {kicker && <Kicker text={kicker} delay={6} />}
          {title && <Title lines={title} delay={10} size={titleSize * 0.7} />}
        </div>
      )}
      {hud && <HudFrame label={hud} />}
    </AbsoluteFill>
  );
};
