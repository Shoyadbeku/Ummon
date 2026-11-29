import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
import {FPS} from './util';

export const DURATION = Math.ceil(629.52 * FPS);
export const Root: React.FC = () => (
  <Composition id="Main" component={Main} durationInFrames={DURATION} fps={FPS} width={1920} height={1080} />
);
