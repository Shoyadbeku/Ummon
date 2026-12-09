import {Easing, interpolate} from 'remotion';

const eo = Easing.bezier(0.65, 0, 0.35, 1);
const c = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** 0..1 amount of the 2.39:1 letterbox at time t (seconds). */
export const letterboxAmount = (t: number, boxes: {start: number; end: number}[]) => {
  let bar = 0;
  for (const lb of boxes) {
    const a = interpolate(t, [lb.start, lb.start + 1.0], [0, 1], {...c, easing: eo});
    const b = interpolate(t, [lb.end - 1.0, lb.end], [1, 0], {...c, easing: eo});
    bar = Math.max(bar, Math.min(a, b));
  }
  return bar;
};
