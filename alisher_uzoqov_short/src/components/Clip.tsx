import React from 'react';
import {AbsoluteFill, interpolate, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig, Easing} from 'remotion';

/** Footage clip, cover-fit into 9:16 with Ken Burns motion. */
export const Clip: React.FC<{
  src: string;
  from?: number; // seconds into the clip file
  zoom?: [number, number];
  pan?: [number, number]; // x offset in px (start,end)
  panY?: [number, number];
  filter?: string;
  rate?: number;
  objectPosition?: string;
  style?: React.CSSProperties;
}> = ({src, from = 0, zoom = [1.05, 1.15], pan = [0, 0], panY = [0, 0], filter, rate = 1, objectPosition = 'center', style}) => {
  const frame = useCurrentFrame();
  const {durationInFrames} = useVideoConfig();
  const p = interpolate(frame, [0, durationInFrames], [0, 1], {extrapolateRight: 'clamp', easing: Easing.inOut(Easing.quad)});
  const sc = zoom[0] + (zoom[1] - zoom[0]) * p;
  const x = pan[0] + (pan[1] - pan[0]) * p;
  const y = panY[0] + (panY[1] - panY[0]) * p;
  return (
    <AbsoluteFill style={{overflow: 'hidden', ...style}}>
      <OffthreadVideo
        src={staticFile(`clips/${src}.mp4`)}
        startFrom={Math.round(from * 30)}
        playbackRate={rate}
        muted
        style={{
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          objectPosition,
          transform: `translate(${x}px, ${y}px) scale(${sc})`,
          filter,
        }}
      />
    </AbsoluteFill>
  );
};
