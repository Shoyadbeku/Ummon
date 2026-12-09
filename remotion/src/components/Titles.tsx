import React from 'react';
import {AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import type {Chapter, LowerThird} from '../types';
import {COLORS, DISPLAY, SANS, SERIF} from '../theme';

const eo = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Main title after the cold open: letter-spaced kicker, serif title, light sweep across the type. */
export const TitleCard: React.FC<{text: string; sub: string; kicker: string; dur: number}> = ({text, sub, kicker, dur}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const out = interpolate(t, [dur - 0.8, dur], [1, 0], clamp);
  const p = eo(interpolate(t, [0.2, 1.8], [0, 1], clamp));
  const sweep = interpolate(t, [0.8, 2.6], [-30, 130], clamp);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: out}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0.35), rgba(0,0,0,0.85) 75%)'}} />
      <div style={{position: 'relative', textAlign: 'center', transform: `scale(${interpolate(t, [0, dur], [1.04, 1])})`}}>
        <div
          style={{
            fontFamily: SANS,
            fontWeight: 600,
            fontSize: 24,
            letterSpacing: interpolate(t, [0, 2], [30, 14], clamp),
            color: COLORS.gold,
            textTransform: 'uppercase',
            opacity: interpolate(t, [0.1, 0.9], [0, 1], clamp),
            marginBottom: 26,
          }}
        >
          {kicker}
        </div>
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 600,
            fontSize: 150,
            lineHeight: 0.95,
            color: COLORS.ivory,
            letterSpacing: interpolate(t, [0, 2.5], [18, 2], clamp),
            filter: `blur(${(1 - p) * 12}px)`,
            opacity: p,
            backgroundImage: `linear-gradient(100deg, ${COLORS.ivory} ${sweep - 12}%, #FFF7E3 ${sweep - 2}%, ${COLORS.gold} ${sweep}%, #FFF7E3 ${sweep + 2}%, ${COLORS.ivory} ${sweep + 12}%)`,
            WebkitBackgroundClip: 'text',
            backgroundClip: 'text',
            WebkitTextFillColor: 'transparent',
            textShadow: 'none',
          }}
        >
          {text}
        </div>
        <svg width={900} height={30} style={{marginTop: 22}}>
          <line x1={450 - 420 * p} x2={450 - 30} y1={15} y2={15} stroke={COLORS.gold} strokeWidth={1.5} />
          <line x1={450 + 30} x2={450 + 420 * p} y1={15} y2={15} stroke={COLORS.gold} strokeWidth={1.5} />
          <rect x={443} y={8} width={14} height={14} transform={`rotate(45 450 15) scale(1)`} fill="none" stroke={COLORS.gold} strokeWidth={1.5} opacity={p} />
        </svg>
        <div
          style={{
            marginTop: 18,
            fontFamily: SERIF,
            fontStyle: 'italic',
            fontWeight: 500,
            fontSize: 44,
            color: 'rgba(245,235,221,0.88)',
            opacity: interpolate(t, [1.4, 2.4], [0, 1], clamp),
            transform: `translateY(${interpolate(t, [1.4, 2.4], [16, 0], clamp)}px)`,
          }}
        >
          {sub}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Chapter marker: numeral + title over a darkened frame, lines drawing outward. */
export const ChapterCard: React.FC<{c: Chapter}> = ({c}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const dur = c.end - c.start;
  const p = eo(interpolate(t, [0, 1.2], [0, 1], clamp));
  const out = interpolate(t, [dur - 0.7, dur], [1, 0], clamp);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: out}}>
      <AbsoluteFill style={{background: 'rgba(5,4,3,0.5)', opacity: p}} />
      <div style={{position: 'relative', textAlign: 'center'}}>
        <div
          style={{
            fontFamily: DISPLAY,
            fontWeight: 600,
            fontSize: 34,
            color: COLORS.gold,
            letterSpacing: 16,
            opacity: p,
          }}
        >
          {c.num}
        </div>
        <svg width={700} height={24} style={{margin: '14px 0'}}>
          <line x1={350 - 330 * p} x2={350 + 330 * p} y1={12} y2={12} stroke={COLORS.gold} strokeWidth={1.2} opacity={0.8} />
        </svg>
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 600,
            fontSize: 104,
            color: COLORS.ivory,
            letterSpacing: interpolate(t, [0, 2], [14, 3], clamp),
            filter: `blur(${(1 - p) * 10}px)`,
            opacity: p,
            textShadow: '0 6px 40px rgba(0,0,0,0.8)',
          }}
        >
          {c.title}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Cinematic lower third: gold rule wipes in, then title and subline slide from a mask. */
export const LowerThirdView: React.FC<{l: LowerThird}> = ({l}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const dur = l.end - l.start;
  const p = eo(interpolate(t, [0, 0.9], [0, 1], clamp));
  const p2 = eo(interpolate(t, [0.25, 1.2], [0, 1], clamp));
  const out = eo(interpolate(t, [dur - 0.7, dur], [0, 1], clamp));
  return (
    <AbsoluteFill style={{justifyContent: 'flex-start', alignItems: 'flex-start'}}>
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse 45% 40% at 18% 14%, rgba(0,0,0,0.6), transparent 75%)',
          opacity: p * (1 - out),
        }}
      />
      <div style={{position: 'absolute', left: 110, top: 96, opacity: 1 - out, transform: `translateX(${-30 * out}px)`}}>
        <div style={{width: 360 * p, height: 3, background: `linear-gradient(90deg, ${COLORS.gold}, transparent)`}} />
        <div style={{overflow: 'hidden', marginTop: 14}}>
          <div
            style={{
              fontFamily: SERIF,
              fontWeight: 600,
              fontSize: 58,
              color: COLORS.ivory,
              transform: `translateY(${(1 - p2) * 100}%)`,
              textShadow: '0 3px 18px rgba(0,0,0,0.85)',
            }}
          >
            {l.title}
          </div>
        </div>
        <div style={{overflow: 'hidden'}}>
          <div
            style={{
              fontFamily: SANS,
              fontWeight: 600,
              fontSize: 22,
              letterSpacing: 7,
              textTransform: 'uppercase',
              color: COLORS.gold,
              transform: `translateY(${(1 - p2) * 120}%)`,
              textShadow: '0 2px 10px rgba(0,0,0,0.9)',
            }}
          >
            {l.sub}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const EndCard: React.FC<{text: string; sub: string; dur: number}> = ({text, sub, dur}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const p = eo(interpolate(t, [0.3, 2.2], [0, 1], clamp));
  const out = interpolate(t, [dur - 1.2, dur - 0.1], [1, 0], clamp);
  return (
    <AbsoluteFill style={{justifyContent: 'center', alignItems: 'center', opacity: out}}>
      <AbsoluteFill style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0.45), rgba(0,0,0,0.92) 75%)', opacity: p}} />
      <div style={{position: 'relative', textAlign: 'center'}}>
        <div
          style={{
            fontFamily: SERIF,
            fontWeight: 600,
            fontSize: 112,
            color: COLORS.ivory,
            letterSpacing: interpolate(t, [0, 3], [16, 3], clamp),
            filter: `blur(${(1 - p) * 10}px)`,
            opacity: p,
          }}
        >
          {text}
        </div>
        <svg width={600} height={20} style={{margin: '18px 0'}}>
          <line x1={300 - 280 * p} x2={300 + 280 * p} y1={10} y2={10} stroke={COLORS.gold} strokeWidth={1.5} />
        </svg>
        <div
          style={{
            fontFamily: SERIF,
            fontStyle: 'italic',
            fontSize: 42,
            color: 'rgba(245,235,221,0.85)',
            opacity: interpolate(t, [1.6, 2.8], [0, 1], clamp),
          }}
        >
          {sub}
        </div>
      </div>
    </AbsoluteFill>
  );
};
