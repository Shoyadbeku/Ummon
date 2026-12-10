import React from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import {SOURCES} from '../data/sources';

export const C = {
  bg: '#07090d',
  ink: '#f4f1ea',
  dim: 'rgba(244,241,234,0.62)',
  red: '#e2353f',
  gold: '#e1b955',
  green: '#1f9d55',
  blue: '#5aa9ff',
  panel: 'rgba(12,14,20,0.78)',
};
export const FONT = '"Inter Display", Inter, "DejaVu Sans", sans-serif';
export const MONO = '"JetBrains Mono", "DejaVu Sans Mono", monospace';

export const useT = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return {f, fps, t: f / fps};
};

/** fade-in/out envelope for a scene of `dur` frames */
export const useFade = (dur: number, inF = 8, outF = 8) => {
  const f = useCurrentFrame();
  return interpolate(f, [0, inF, dur - outF, dur], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
};

export const pop = (f: number, fps: number, delay = 0, damping = 14) =>
  spring({frame: f - delay, fps, config: {damping, stiffness: 140, mass: 0.7}});

export const ease = (f: number, a: number, b: number, from = 0, to = 1) =>
  interpolate(f, [a, b], [from, to], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.bezier(0.22, 1, 0.36, 1),
  });

/* ---------------- film look ---------------- */
export const Grain: React.FC<{opacity?: number}> = ({opacity = 0.09}) => {
  const f = useCurrentFrame();
  const seed = f % 12;
  return (
    <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: 'overlay', opacity}}>
      <svg width="100%" height="100%">
        <filter id={`g${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{strength?: number}> = ({strength = 0.75}) => (
  <AbsoluteFill
    style={{
      pointerEvents: 'none',
      background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,${strength}) 100%)`,
    }}
  />
);

/* ---------------- source label ---------------- */
export const SourceLabel: React.FC<{id: string; extra?: string}> = ({id, extra}) => {
  const {f, fps} = useT();
  const s = SOURCES[id];
  if (!s) return null;
  const p = pop(f, fps, 4, 18);
  return (
    <div
      style={{
        position: 'absolute',
        right: 36,
        bottom: 26,
        display: 'flex',
        alignItems: 'center',
        gap: 10,
        padding: '7px 14px 7px 10px',
        background: 'rgba(0,0,0,0.62)',
        borderLeft: `3px solid ${C.gold}`,
        color: C.ink,
        fontFamily: FONT,
        fontSize: 19,
        fontWeight: 500,
        letterSpacing: 0.2,
        opacity: p,
        transform: `translateX(${(1 - p) * 30}px)`,
        maxWidth: 820,
      }}
    >
      <span>
        {s.label}
        {extra ? <span style={{color: C.dim}}> · {extra}</span> : null}
      </span>
    </div>
  );
};

/* ---------------- archival footage ---------------- */
export const Footage: React.FC<{
  id: string;
  dur: number; // frames
  startFrom?: number; // seconds into clip
  zoom?: [number, number];
  pan?: [number, number];
  bw?: boolean;
  showLabel?: boolean;
  labelExtra?: string;
  rate?: number;
}> = ({id, dur, startFrom = 0, zoom = [1.04, 1.12], pan = [0, 0], bw = false, showLabel = true, labelExtra, rate = 1}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = SOURCES[id];
  const z = interpolate(f, [0, dur], zoom, {extrapolateRight: 'clamp'});
  const x = interpolate(f, [0, dur], [0, pan[0]], {extrapolateRight: 'clamp'});
  const y = interpolate(f, [0, dur], [0, pan[1]], {extrapolateRight: 'clamp'});
  const filter = bw
    ? 'grayscale(1) contrast(1.12) brightness(1.02)'
    : 'contrast(1.08) saturate(0.92) sepia(0.12)';
  const video = (style: React.CSSProperties) => (
    <OffthreadVideo
      src={staticFile(s.file)}
      startFrom={Math.round(startFrom * fps)}
      playbackRate={rate}
      muted
      style={style}
    />
  );
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      {/* blurred fill for 4:3 archive in 16:9 frame (no stretching) */}
      <AbsoluteFill style={{filter: `blur(38px) brightness(0.45) ${filter}`, transform: 'scale(1.25)'}}>
        {video({width: '100%', height: '100%', objectFit: 'cover'})}
      </AbsoluteFill>
      <AbsoluteFill style={{transform: `scale(${z}) translate(${x}px, ${y}px)`, filter}}>
        {video({width: '100%', height: '100%', objectFit: 'contain'})}
      </AbsoluteFill>
      <Grain opacity={0.13} />
      <Vignette strength={0.6} />
      {showLabel ? <SourceLabel id={id} extra={labelExtra} /> : null}
    </AbsoluteFill>
  );
};

/* ---------------- photo with 2.5D Ken Burns ---------------- */
export const Photo: React.FC<{
  id: string;
  dur: number;
  zoom?: [number, number];
  from?: [number, number];
  to?: [number, number];
  cover?: boolean;
  dim?: number;
  showLabel?: boolean;
  labelExtra?: string;
  filter?: string;
}> = ({id, dur, zoom = [1.05, 1.18], from = [0, 0], to = [0, 0], cover = true, dim = 0, showLabel = true, labelExtra, filter = ''}) => {
  const f = useCurrentFrame();
  const s = SOURCES[id];
  const k = interpolate(f, [0, dur], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin)});
  const z = zoom[0] + (zoom[1] - zoom[0]) * k;
  const x = from[0] + (to[0] - from[0]) * k;
  const y = from[1] + (to[1] - from[1]) * k;
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      {!cover && (
        <AbsoluteFill style={{filter: 'blur(40px) brightness(0.4)', transform: 'scale(1.2)'}}>
          <Img src={staticFile(s.file)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </AbsoluteFill>
      )}
      {/* background plane moves slower than foreground for a subtle parallax */}
      <AbsoluteFill style={{transform: `scale(${z}) translate(${x}px, ${y}px)`, filter}}>
        <Img src={staticFile(s.file)} style={{width: '100%', height: '100%', objectFit: cover ? 'cover' : 'contain'}} />
      </AbsoluteFill>
      {dim > 0 && <AbsoluteFill style={{background: `rgba(0,0,0,${dim})`}} />}
      <Grain opacity={0.07} />
      <Vignette strength={0.55} />
      {showLabel ? <SourceLabel id={id} extra={labelExtra} /> : null}
    </AbsoluteFill>
  );
};

/* ---------------- lower third (person name) ---------------- */
export const LowerThird: React.FC<{name: string; line: string; delay?: number; dur: number}> = ({name, line, delay = 0, dur}) => {
  const {f, fps} = useT();
  const p = pop(f, fps, delay, 16);
  const out = interpolate(f, [dur - 12, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const w = ease(f, delay, delay + 18, 0, 1);
  return (
    <div style={{position: 'absolute', left: 90, top: 700, opacity: out, fontFamily: FONT}}>
      <div style={{height: 4, width: 520 * w, background: C.gold, marginBottom: 14}} />
      <div
        style={{
          color: C.ink,
          fontSize: 54,
          fontWeight: 800,
          letterSpacing: 0.5,
          textTransform: 'uppercase',
          opacity: p,
          transform: `translateY(${(1 - p) * 20}px)`,
          textShadow: '0 3px 18px rgba(0,0,0,0.8)',
        }}
      >
        {name}
      </div>
      <div
        style={{
          color: C.ink,
          fontSize: 28,
          fontWeight: 400,
          marginTop: 6,
          opacity: pop(f, fps, delay + 6, 18) * 0.9,
          textShadow: '0 2px 12px rgba(0,0,0,0.9)',
        }}
      >
        {line}
      </div>
    </div>
  );
};

/* ---------------- chapter card / kicker ---------------- */
export const Kicker: React.FC<{num?: string; text: string; sub?: string; delay?: number; top?: number}> = ({
  num,
  text,
  sub,
  delay = 0,
  top = 120,
}) => {
  const {f, fps} = useT();
  const p = pop(f, fps, delay, 15);
  return (
    <div style={{position: 'absolute', left: 90, top, fontFamily: FONT, color: C.ink}}>
      {num && (
        <div
          style={{
            display: 'inline-block',
            padding: '6px 14px',
            background: C.red,
            fontWeight: 800,
            fontSize: 26,
            letterSpacing: 3,
            opacity: p,
            transform: `translateX(${(1 - p) * -40}px)`,
          }}
        >
          {num}
        </div>
      )}
      <div
        style={{
          fontSize: 76,
          fontWeight: 900,
          lineHeight: 1.02,
          marginTop: 14,
          textTransform: 'uppercase',
          maxWidth: 1400,
          opacity: pop(f, fps, delay + 4, 15),
          transform: `translateY(${(1 - pop(f, fps, delay + 4, 15)) * 30}px)`,
          textShadow: '0 6px 30px rgba(0,0,0,0.7)',
        }}
      >
        {text}
      </div>
      {sub && (
        <div style={{fontSize: 34, fontWeight: 400, color: C.dim, marginTop: 12, opacity: pop(f, fps, delay + 10, 18)}}>
          {sub}
        </div>
      )}
    </div>
  );
};

/* ---------------- background for graphics ---------------- */
export const GraphicBG: React.FC<{tint?: string}> = ({tint = '#12203a'}) => {
  const f = useCurrentFrame();
  const a = (f / 9) % 360;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(circle at ${50 + 12 * Math.sin((a * Math.PI) / 180)}% 40%, ${tint} 0%, ${C.bg} 62%)`,
      }}
    >
      <AbsoluteFill
        style={{
          opacity: 0.08,
          backgroundImage:
            'linear-gradient(rgba(255,255,255,.5) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.5) 1px, transparent 1px)',
          backgroundSize: '80px 80px',
          transform: `translateY(${(f * 0.3) % 80}px)`,
        }}
      />
      <Grain opacity={0.06} />
    </AbsoluteFill>
  );
};

export const Citation: React.FC<{text: string; delay?: number}> = ({text, delay = 10}) => {
  const {f, fps} = useT();
  const p = pop(f, fps, delay, 18);
  return (
    <div
      style={{
        position: 'absolute',
        right: 36,
        bottom: 26,
        padding: '7px 14px',
        background: 'rgba(0,0,0,0.6)',
        borderLeft: `3px solid ${C.blue}`,
        color: C.ink,
        fontFamily: FONT,
        fontSize: 19,
        opacity: p,
        maxWidth: 900,
      }}
    >
      {text}
    </div>
  );
};
