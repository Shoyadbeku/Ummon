import {Easing, interpolate} from 'remotion';
export const letterboxAmount = (t: number, spans: {start: number; end: number}[]) => {
  let v = 0;
  for (const s of spans)
    v = Math.max(v, interpolate(t, [s.start, s.start + 0.8, s.end - 0.8, s.end], [s.start < 0.1 ? 1 : 0, 1, 1, 0], {
      extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic)}));
  return v;
};
