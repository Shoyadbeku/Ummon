import React from 'react';
import {useCurrentFrame} from 'remotion';
import {C} from '../theme';
import {HEAD, BODY, SERIF} from '../fonts';
import {prog, ease} from '../anim';

// Masked line reveal: text slides up from behind a mask.
export const Reveal: React.FC<{
  delay?: number;
  len?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
  dir?: 'up' | 'left';
}> = ({delay = 0, len = 18, children, style, dir = 'up'}) => {
  const f = useCurrentFrame();
  const p = prog(f, delay, len, ease);
  const tr = dir === 'up' ? `translateY(${(1 - p) * 105}%)` : `translateX(${(1 - p) * -105}%)`;
  return (
    <div style={{overflow: 'hidden', paddingBottom: '0.08em', ...style}}>
      <div style={{transform: tr, opacity: p > 0 ? 1 : 0}}>{children}</div>
    </div>
  );
};

export const Kicker: React.FC<{text: string; delay?: number; color?: string}> = ({text, delay = 0, color = C.yellow}) => {
  const f = useCurrentFrame();
  const p = prog(f, delay, 20);
  return (
    <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
      <div style={{width: 64 * p, height: 3, background: color}} />
      <Reveal delay={delay + 4}>
        <div
          style={{
            fontFamily: HEAD,
            fontWeight: 500,
            fontSize: 30,
            letterSpacing: '0.24em',
            color,
            textTransform: 'uppercase',
          }}
        >
          {text}
        </div>
      </Reveal>
    </div>
  );
};

export const Title: React.FC<{lines: string[]; delay?: number; size?: number; color?: string; stagger?: number}> = ({
  lines,
  delay = 0,
  size = 96,
  color = C.white,
  stagger = 5,
}) => (
  <div>
    {lines.map((l, i) => (
      <Reveal key={i} delay={delay + i * stagger} len={20}>
        <div
          style={{
            fontFamily: HEAD,
            fontWeight: 700,
            fontSize: size,
            lineHeight: 1.02,
            color,
            textTransform: 'uppercase',
            letterSpacing: '0.01em',
          }}
        >
          {l}
        </div>
      </Reveal>
    ))}
  </div>
);

export const Body: React.FC<{text: string; delay?: number; size?: number; color?: string; width?: number}> = ({
  text,
  delay = 0,
  size = 30,
  color = C.grey,
  width = 640,
}) => {
  const f = useCurrentFrame();
  const p = prog(f, delay, 22);
  return (
    <div
      style={{
        fontFamily: BODY,
        fontWeight: 400,
        fontSize: size,
        lineHeight: 1.45,
        color,
        maxWidth: width,
        opacity: p,
        transform: `translateY(${(1 - p) * 16}px)`,
      }}
    >
      {text}
    </div>
  );
};

export const SerifQuote: React.FC<{text: string; delay?: number; size?: number; wordAt?: number[]}> = ({text, delay = 0, size = 64, wordAt}) => {
  const f = useCurrentFrame();
  const words = text.split(' ');
  return (
    <div style={{fontFamily: SERIF, fontStyle: 'italic', fontWeight: 500, fontSize: size, color: C.white, lineHeight: 1.25}}>
      {words.map((w, i) => {
        const p = prog(f, wordAt && wordAt[i] !== undefined ? wordAt[i] : delay + i * 3, 14);
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              marginRight: '0.28em',
              opacity: p,
              filter: `blur(${(1 - p) * 8}px)`,
              transform: `translateY(${(1 - p) * 12}px)`,
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};
