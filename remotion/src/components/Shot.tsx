import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {ShotSpec, Transition} from '../types';
import {Atmosphere} from './Atmosphere';

const ease = Easing.bezier(0.45, 0.05, 0.55, 0.95);
const easeOut = Easing.bezier(0.16, 1, 0.3, 1);

type Props = {
  shot: ShotSpec;
  index: number;
  lifeFrames: number; // total frames this shot is mounted
  inFrames: number; // frames of the incoming transition
  outFrames: number; // frames of the outgoing transition (next shot's)
  nextTrans: Transition | null;
};

/** Camera move as a function of eased progress 0..1. */
const camera = (shot: ShotSpec, p: number) => {
  const k = shot.strength ?? 1;
  const [fx, fy] = shot.focus ?? [0.5, 0.45];
  // translation that keeps the focus point drifting toward frame centre while zooming
  const toFocusX = (0.5 - fx) * 100;
  const toFocusY = (0.5 - fy) * 100;
  switch (shot.motion) {
    case 'pushIn': {
      const s = 1.05 + 0.13 * k * p;
      return {s, x: toFocusX * (s - 1) * 0.9, y: toFocusY * (s - 1) * 0.9, blur: 0};
    }
    case 'pullOut': {
      const s = 1.2 - 0.14 * k * p;
      return {s, x: toFocusX * (s - 1) * 0.9, y: toFocusY * (s - 1) * 0.9, blur: 0};
    }
    case 'panLeft':
      return {s: 1.15, x: (3.6 - 7.2 * p) * k, y: toFocusY * 0.08, blur: 0};
    case 'panRight':
      return {s: 1.15, x: (-3.6 + 7.2 * p) * k, y: toFocusY * 0.08, blur: 0};
    case 'tiltUp':
      return {s: 1.16, x: toFocusX * 0.08, y: (-4 + 8 * p) * k, blur: 0};
    case 'tiltDown':
      return {s: 1.16, x: toFocusX * 0.08, y: (4 - 8 * p) * k, blur: 0};
    case 'focusPull': {
      const s = 1.06 + 0.08 * k * p;
      const blur = interpolate(p, [0, 0.28], [7, 0], {extrapolateRight: 'clamp'});
      return {s, x: toFocusX * (s - 1), y: toFocusY * (s - 1), blur};
    }
    case 'drift':
      return {s: 1.1 + 0.04 * p, x: (-1.8 + 3.6 * p) * k, y: (1.2 - 2.4 * p) * k, blur: 0};
    case 'parallax':
    default: {
      const s = 1.08 + 0.05 * p;
      return {s, x: (1.6 - 3.2 * p) * k, y: toFocusY * (s - 1) * 0.5, blur: 0};
    }
  }
};

export const Shot: React.FC<Props> = ({shot, index, lifeFrames, inFrames, outFrames, nextTrans}) => {
  const frame = useCurrentFrame();
  const {width} = useVideoConfig();
  const p = ease(Math.min(1, Math.max(0, frame / Math.max(1, lifeFrames - 1))));
  const cam = camera(shot, p);
  const tin = inFrames > 0 ? Math.min(1, frame / inFrames) : 1;
  const tinE = easeOut(tin);
  const outStart = lifeFrames - outFrames;
  const tout = outFrames > 0 ? Math.max(0, (frame - outStart) / outFrames) : 0;

  let opacity = 1;
  let extraScale = 1;
  let extraX = 0;
  let blur = cam.blur;
  let clip: string | undefined;
  let bright = 1;

  switch (shot.trans) {
    case 'cut':
      break;
    case 'fade':
    case 'dissolve':
    case 'lightLeak':
    case 'flash':
      opacity = tin;
      break;
    case 'dip':
      opacity = interpolate(tin, [0.45, 1], [0, 1], {extrapolateLeft: 'clamp'});
      break;
    case 'blurZoom':
      opacity = tin;
      extraScale = 1 + 0.12 * (1 - tinE);
      blur += 14 * (1 - tinE);
      break;
    case 'whip':
      extraX = 100 * (1 - tinE);
      blur += 22 * Math.sin(Math.PI * Math.min(1, tin * 1.1)) * (1 - tin * 0.6);
      break;
    case 'wipe': {
      const w = tinE * 118 - 9;
      clip = `polygon(${w - 18}% 0%, ${w + 9}% 0%, ${w - 9}% 100%, ${w - 36}% 100%, -40% 100%, -40% 0%)`;
      if (tin >= 1) clip = undefined;
      break;
    }
    case 'iris': {
      const r = tinE * 80;
      clip = tin >= 1 ? undefined : `circle(${r}% at ${(shot.focus?.[0] ?? 0.5) * 100}% ${(shot.focus?.[1] ?? 0.45) * 100}%)`;
      break;
    }
  }
  // outgoing whip: push this shot away with motion blur
  if (nextTrans === 'whip' && tout > 0) {
    extraX -= 100 * easeOut(tout);
    blur += 22 * Math.sin(Math.PI * Math.min(1, tout));
  }
  if (nextTrans === 'dip' && tout > 0) {
    bright *= interpolate(tout, [0, 0.55], [1, 0], {extrapolateRight: 'clamp'});
  }
  if (nextTrans === 'blurZoom' && tout > 0) {
    extraScale *= 1 + 0.08 * easeOut(tout);
    blur += 10 * tout;
  }

  const g = shot.grade ?? {};
  const filter = [
    blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : '',
    `brightness(${(bright * (g.exposure ?? 1)).toFixed(3)})`,
    g.desat ? `saturate(${1 - g.desat})` : '',
    g.warmth ? `sepia(${g.warmth})` : '',
  ]
    .filter(Boolean)
    .join(' ');

  const src = staticFile(`img/${shot.img}.jpg`);
  const transform = (s: number, x: number, y: number) =>
    `translate3d(${x}%, ${y}%, 0) scale(${s})`;

  const isPar = shot.motion === 'parallax';
  // foreground (near subject) moves ~2x the background -> 2.5D depth
  const fgS = cam.s + 0.06 * (p - 0.5);
  const fgX = cam.x * 2.1;

  return (
    <AbsoluteFill
      style={{
        opacity,
        clipPath: clip,
        transform: `translateX(${extraX}%) scale(${extraScale})`,
        filter,
        overflow: 'hidden',
        backgroundColor: '#000',
      }}
    >
      <AbsoluteFill style={{transform: transform(cam.s, cam.x, cam.y), filter: isPar ? 'blur(1.2px)' : undefined}}>
        <Img src={src} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
      {isPar ? (
        <AbsoluteFill style={{transform: transform(fgS, fgX, cam.y)}}>
          <Img src={staticFile(`depth/${shot.img}.png`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </AbsoluteFill>
      ) : null}
      <Atmosphere fx={shot.fx ?? []} frame={frame} life={lifeFrames} seed={index} width={width} />
      {shot.trans === 'flash' && tin < 1 ? (
        <AbsoluteFill
          style={{
            backgroundColor: '#FFF4E0',
            opacity: interpolate(tin, [0, 0.12, 1], [0, 0.95, 0]),
            mixBlendMode: 'screen',
          }}
        />
      ) : null}
      {shot.trans === 'lightLeak' && tin < 1 ? (
        <AbsoluteFill
          style={{
            background: `radial-gradient(ellipse at ${20 + 60 * tin}% 40%, rgba(255,170,80,0.9), rgba(255,90,30,0.35) 35%, transparent 70%)`,
            opacity: Math.sin(Math.PI * tin),
            mixBlendMode: 'screen',
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
