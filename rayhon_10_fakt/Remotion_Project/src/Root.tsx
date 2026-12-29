import React from 'react';
import {Composition} from 'remotion';
import {Doc} from './Doc';
export const Root: React.FC = () => (
  <Composition id="Rayhon" component={Doc} width={1920} height={1080} fps={30} durationInFrames={13391} />
);
