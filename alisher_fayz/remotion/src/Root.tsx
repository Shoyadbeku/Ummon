import React from 'react';
import {Composition} from 'remotion';
import '@fontsource/anton/latin-400.css';
import '@fontsource-variable/inter';
import {Main} from './Main';
export const FPS = 30;
export const Root: React.FC = () => (
  <Composition id="Main" component={Main} width={1080} height={1920} fps={FPS} durationInFrames={Math.round(81.3 * FPS)} />
);
