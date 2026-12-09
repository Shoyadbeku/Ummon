import React from 'react';
import {Composition} from 'remotion';
import {Documentary, timeline} from './Documentary';

export const RemotionRoot: React.FC = () => (
  <Composition
    id="Documentary"
    component={Documentary}
    durationInFrames={Math.round(timeline.duration * timeline.fps)}
    fps={timeline.fps}
    width={timeline.width}
    height={timeline.height}
  />
);
