import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
import cfg from './sfx.json';
export const FPS = 30;
export const Root: React.FC = () => (
  <Composition id="Shorts" component={Main} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(cfg.duration * FPS)} />
);
