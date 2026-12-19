import React from 'react';
import {Composition} from 'remotion';
import {Documentary} from './Documentary';
import {FPS, W, H} from './theme';

export const TOTAL_SECONDS = 547;

export const RemotionRoot: React.FC = () => (
  <Composition id="Documentary" component={Documentary} durationInFrames={TOTAL_SECONDS * FPS} fps={FPS} width={W} height={H} />
);
