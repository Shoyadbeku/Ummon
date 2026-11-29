import {Easing, interpolate} from 'remotion';
export const FPS = 30;
export const fr = (s: number) => Math.round(s * FPS);
export const outExpo = Easing.bezier(0.16, 1, 0.3, 1);
export const inOut = Easing.bezier(0.65, 0, 0.35, 1);
export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const rng = (seed: number) => { const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const prog = (frame: number, from: number, dur: number, easing = outExpo) =>
  interpolate(frame, [from, from + dur], [0, 1], {easing, extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
