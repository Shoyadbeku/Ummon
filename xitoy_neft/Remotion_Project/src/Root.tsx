import React from 'react';
import {Composition} from 'remotion';
import {Film} from './Film';
import scenesJson from './scenes.json';
import type {Scene} from './types';
import {FPS} from './theme';
const all = scenesJson as unknown as Scene[];
export const Root: React.FC = () => (
  <Composition id="Film" component={Film} width={1920} height={1080} fps={FPS} durationInFrames={Math.round(all[all.length - 1].e * FPS)} defaultProps={{}} />
);
