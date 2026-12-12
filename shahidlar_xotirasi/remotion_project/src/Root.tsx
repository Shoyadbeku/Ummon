import React from 'react';
import {Composition} from 'remotion';
import {Main} from './Main';
import timeline from './data/scene_timeline.json';

export const Root: React.FC = () => {
  const total = Math.round(timeline.duration * 30);
  return (
    <>
      <Composition id="Main" component={Main} durationInFrames={total} fps={30} width={1920} height={1080} defaultProps={{total}} />
    </>
  );
};
