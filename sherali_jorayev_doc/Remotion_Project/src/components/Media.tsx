import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, interpolate, useCurrentFrame, useVideoConfig, staticFile, Easing} from 'remotion';

export type Fx = 'in' | 'out' | 'left' | 'right' | 'none';

// Ken Burns / documentary camera move, eased over the whole shot.
export const useCamera = (fx: Fx, strength = 1) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = interpolate(frame, [0, durationInFrames], [0, 1], {easing: Easing.inOut(Easing.sin), extrapolateRight: 'clamp'});
  const k = 0.08 * strength;
  switch (fx) {
    case 'in':
      return `scale(${1.02 + k * p})`;
    case 'out':
      return `scale(${1.02 + k * (1 - p)})`;
    case 'left':
      return `scale(${1.08}) translateX(${interpolate(p, [0, 1], [2.5, -2.5])}%)`;
    case 'right':
      return `scale(${1.08}) translateX(${interpolate(p, [0, 1], [-2.5, 2.5])}%)`;
    default:
      return 'scale(1.02)';
  }
};

const grade: React.CSSProperties = {filter: 'contrast(1.06) saturate(1.05) brightness(0.98)'};

export const Footage: React.FC<{src: string; fx: Fx; fit?: 'cover' | 'contain'; dim?: number; blur?: number}> = ({src, fx, fit = 'cover', dim = 0, blur = 0}) => {
  const transform = useCamera(fx);
  const url = staticFile(src);
  const inner: React.CSSProperties = {width: '100%', height: '100%', objectFit: fit, transform, ...grade};
  return (
    <AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
      {fit === 'contain' ? (
        <AbsoluteFill style={{filter: 'blur(40px) brightness(0.45) saturate(1.2)', transform: 'scale(1.2)'}}>
          <OffthreadVideo src={url} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
        </AbsoluteFill>
      ) : null}
      <AbsoluteFill style={{filter: blur ? `blur(${blur}px)` : undefined}}>
        <OffthreadVideo src={url} muted style={inner} />
      </AbsoluteFill>
      {dim ? <AbsoluteFill style={{backgroundColor: `rgba(0,0,0,${dim})`}} /> : null}
    </AbsoluteFill>
  );
};

// Photo with 2.5D feel: blurred backdrop + softly floating foreground plate.
export const Photo: React.FC<{src: string; fx: Fx}> = ({src, fx}) => {
  const transform = useCamera(fx, 1.3);
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const drift = interpolate(frame, [0, durationInFrames], [-12, 12]);
  const url = staticFile(src);
  return (
    <AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
      <AbsoluteFill style={{filter: 'blur(36px) brightness(0.4)', transform: `scale(1.25) translateX(${-drift}px)`}}>
        <Img src={url} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      </AbsoluteFill>
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: `${transform} translateX(${drift}px)`}}>
        <Img
          src={url}
          style={{maxWidth: '86%', maxHeight: '88%', objectFit: 'contain', boxShadow: '0 30px 80px rgba(0,0,0,0.6)', ...grade}}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
