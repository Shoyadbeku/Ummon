import React from 'react';
import {Composition} from 'remotion';
import {AlisherShort, TOTAL_FRAMES} from './AlisherShort';

export const Root: React.FC = () => (
  <Composition
    id="AlisherShort"
    component={AlisherShort}
    durationInFrames={TOTAL_FRAMES}
    fps={30}
    width={1080}
    height={1920}
  />
);
