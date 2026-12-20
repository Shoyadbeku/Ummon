import React from 'react';
import {Composition} from 'remotion';
import {Documentary} from './Documentary';
import {FPS, TOTAL_FRAMES} from './data/timeline';

export const Root: React.FC = () => (
  <Composition id="Documentary" component={Documentary} durationInFrames={TOTAL_FRAMES} fps={FPS} width={1920} height={1080} />
);
