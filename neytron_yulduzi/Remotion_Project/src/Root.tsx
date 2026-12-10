import React from 'react';
import {Composition} from 'remotion';
import {Documentary} from './Documentary';
import {AUDIO_END, CREDITS_LEN} from './data/timeline';

export const FPS = 30;
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="Documentary"
      component={Documentary}
      durationInFrames={Math.round((AUDIO_END + CREDITS_LEN) * FPS)}
      fps={FPS}
      width={1920}
      height={1080}
    />
  </>
);
