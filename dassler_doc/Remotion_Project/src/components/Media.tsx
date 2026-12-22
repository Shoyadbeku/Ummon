import React from 'react';
import {AbsoluteFill, Easing, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type Fx = 'in' | 'out' | 'left' | 'right' | 'none' | '';

// Slow documentary camera move over the whole shot (Ken Burns).
export const useCamera = (fx: Fx, k = 0.07) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = interpolate(frame, [0, durationInFrames], [0, 1], {extrapolateRight: 'clamp'});
  // small "punch" on the cut gives rhythm
  const punch = interpolate(frame, [0, 7], [0.035, 0], {extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic)});
  if (fx === 'out') return `scale(${1.01 + k * (1 - p) + punch})`;
  if (fx === 'left') return `scale(${1.08 + punch}) translateX(${interpolate(p, [0, 1], [2.4, -2.4])}%)`;
  if (fx === 'right') return `scale(${1.08 + punch}) translateX(${interpolate(p, [0, 1], [-2.4, 2.4])}%)`;
  return `scale(${1.01 + k * p + punch})`;
};

// Framing, blurred backdrop (4:3 archive) and grade are baked by pipeline/cut.py.
export const Footage: React.FC<{src: string; fx: Fx; dim?: number}> = ({src, fx, dim = 0}) => (
  <AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
    <OffthreadVideo src={staticFile(src)} muted style={{width: '100%', height: '100%', objectFit: 'cover', transform: useCamera(fx)}} />
    {dim ? <AbsoluteFill style={{backgroundColor: `rgba(6,8,12,${dim})`}} /> : null}
  </AbsoluteFill>
);

// Photo with 2.5D parallax: pre-blurred backdrop drifts against the floating plate.
export const Photo: React.FC<{name: string; fx: Fx; fit?: 'cover' | 'contain'}> = ({name, fx, fit = 'contain'}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const cam = useCamera(fx, 0.1);
  const d = interpolate(frame, [0, durationInFrames], [-14, 14]);
  if (fit === 'cover')
    return (
      <AbsoluteFill style={{overflow: 'hidden', background: '#000'}}>
        <Img src={staticFile(`img/${name}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 32%', transform: cam}} />
      </AbsoluteFill>
    );
  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
      <Img src={staticFile(`img/${name}_blur.jpg`)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', transform: `scale(1.1) translateX(${-d}px)`}} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: `translateX(${d}px) ${cam}`}}>
        <Img src={staticFile(`img/${name}.jpg`)} style={{maxWidth: '88%', maxHeight: '90%', minHeight: '78%', objectFit: 'contain', boxShadow: '0 24px 60px rgba(0,0,0,0.6)'}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
