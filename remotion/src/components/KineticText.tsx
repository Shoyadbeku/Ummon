import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Kinetic} from '../types';
import {COLORS, DISPLAY, SANS, SERIF} from '../theme';

const eo = Easing.bezier(0.16, 1, 0.3, 1);

/** Word-by-word mask reveal with blur-to-sharp and tightening tracking. */
const RevealWords: React.FC<{text: string; t: number; stagger: number; style: React.CSSProperties}> = ({
  text,
  t,
  stagger,
  style,
}) => {
  const words = text.split(' ');
  return (
    <div style={{...style, display: 'flex', flexWrap: 'wrap', justifyContent: 'inherit', gap: '0 0.28em'}}>
      {words.map((w, i) => {
        const p = eo(Math.min(1, Math.max(0, (t - i * stagger) / 0.7)));
        return (
          <span key={i} style={{display: 'inline-block', overflow: 'hidden', paddingBottom: '0.08em'}}>
            <span
              style={{
                display: 'inline-block',
                transform: `translateY(${(1 - p) * 105}%)`,
                filter: `blur(${(1 - p) * 8}px)`,
                opacity: p,
              }}
            >
              {w}
            </span>
          </span>
        );
      })}
    </div>
  );
};

export const KineticText: React.FC<{k: Kinetic}> = ({k}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const dur = k.end - k.start;
  const out = interpolate(t, [dur - 0.5, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const outBlur = (1 - out) * 10;
  const line = eo(Math.min(1, Math.max(0, (t - 0.25) / 1.1)));
  const drift = interpolate(t, [0, dur], [0, -12]);

  if (k.style === 'number') {
    // "172 000" / "150 000+" / "1937": count up to the value (years count only the last steps)
    const m = k.text.match(/^([\d\s]+)(\+?)$/);
    const target = m ? parseInt(m[1].replace(/\s/g, ''), 10) : NaN;
    const isYear = m && target > 1800 && target < 2100 && !/\s/.test(m[1]);
    const from = isYear ? target - 37 : Math.round(target * 0.55);
    const value = Math.round(interpolate(t, [0, 1.3], [from, target], {extrapolateRight: 'clamp', easing: eo}));
    const fmtNum = (n: number) => (isYear ? String(n) : n.toLocaleString('en-US').replace(/,/g, '\u2009'));
    const counting = isNaN(target) ? k.text : fmtNum(value) + (m?.[2] ?? '');
    return (
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: out, filter: `blur(${outBlur}px)`}}>
        <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0.55), transparent 65%)'}} />
        <div
          style={{
            fontFamily: DISPLAY,
            fontWeight: 600,
            fontSize: 230,
            color: COLORS.ivory,
            letterSpacing: interpolate(t, [0, 1.4], [40, 14], {extrapolateRight: 'clamp'}),
            textShadow: '0 0 60px rgba(233,194,122,0.45), 0 6px 30px rgba(0,0,0,0.8)',
            transform: `scale(${interpolate(t, [0, dur], [1.06, 1])})`,
            opacity: interpolate(t, [0, 0.4], [0, 1], {extrapolateRight: 'clamp'}),
          }}
        >
          {counting}
        </div>
        {k.sub ? (
          <div
            style={{
              position: 'absolute',
              top: 700,
              fontFamily: SANS,
              fontWeight: 500,
              fontSize: 30,
              letterSpacing: 12,
              textTransform: 'uppercase',
              color: COLORS.gold,
              opacity: interpolate(t, [0.6, 1.2], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
            }}
          >
            {k.sub}
          </div>
        ) : null}
      </AbsoluteFill>
    );
  }

  if (k.style === 'stamp') {
    const p = eo(Math.min(1, t / 0.35));
    return (
      <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: out}}>
        <div
          style={{
            fontFamily: DISPLAY,
            fontWeight: 700,
            fontSize: 120,
            color: '#E8D9C0',
            border: '6px solid rgba(232,217,192,0.9)',
            padding: '10px 50px',
            letterSpacing: 14,
            transform: `rotate(-6deg) scale(${2.2 - 1.2 * p})`,
            opacity: p,
            textShadow: '0 4px 30px rgba(0,0,0,0.8)',
            boxShadow: '0 0 60px rgba(0,0,0,0.5)',
            background: 'rgba(80,20,10,0.35)',
          }}
        >
          {k.text}
        </div>
      </AbsoluteFill>
    );
  }

  const left = k.style === 'side' || k.align === 'left';
  const isQuote = k.style === 'quote';
  return (
    <AbsoluteFill
      style={{
        justifyContent: 'center',
        alignItems: left ? 'flex-start' : 'center',
        padding: left ? '0 0 120px 150px' : '0 0 110px 0',
        opacity: out,
        filter: outBlur > 0.1 ? `blur(${outBlur}px)` : undefined,
      }}
    >
      <AbsoluteFill
        style={{
          background: left
            ? 'linear-gradient(90deg, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.25) 45%, transparent 70%)'
            : 'radial-gradient(ellipse 70% 55% at 50% 45%, rgba(0,0,0,0.55), transparent 75%)',
          opacity: interpolate(t, [0, 0.5], [0, 1], {extrapolateRight: 'clamp'}),
        }}
      />
      <div
        style={{
          position: 'relative',
          maxWidth: left ? 1050 : 1500,
          textAlign: left ? 'left' : 'center',
          justifyContent: left ? 'flex-start' : 'center',
          display: 'flex',
          flexDirection: 'column',
          alignItems: left ? 'flex-start' : 'center',
          transform: `translateY(${drift}px)`,
        }}
      >
        {left ? (
          <div
            style={{
              position: 'absolute',
              left: -42,
              top: 8,
              width: 4,
              height: `${line * 100}%`,
              background: `linear-gradient(${COLORS.gold}, ${COLORS.goldDeep})`,
            }}
          />
        ) : null}
        <RevealWords
          text={isQuote ? `“${k.text}”` : k.text}
          t={t}
          stagger={0.12}
          style={{
            fontFamily: SERIF,
            fontWeight: 600,
            fontStyle: isQuote ? 'italic' : 'normal',
            fontSize: left ? 96 : isQuote ? 92 : 112,
            lineHeight: 1.04,
            color: COLORS.ivory,
            textShadow: '0 4px 28px rgba(0,0,0,0.85), 0 0 2px rgba(0,0,0,0.6)',
            justifyContent: left ? 'flex-start' : 'center',
          }}
        />
        {!left ? (
          <svg width={520} height={20} style={{marginTop: 18}}>
            <line x1={260 - 240 * line} x2={260 + 240 * line} y1={10} y2={10} stroke={COLORS.gold} strokeWidth={2} />
            <circle cx={260} cy={10} r={5 * line} fill={COLORS.gold} />
          </svg>
        ) : null}
        {k.sub ? (
          <div
            style={{
              marginTop: left ? 26 : 8,
              fontFamily: SANS,
              fontWeight: 500,
              fontSize: 28,
              letterSpacing: 8,
              textTransform: 'uppercase',
              color: COLORS.gold,
              opacity: interpolate(t, [0.7, 1.3], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}),
            }}
          >
            {k.sub}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
