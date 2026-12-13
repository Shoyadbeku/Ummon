import React from 'react';
import {Composition} from 'remotion';
import {SCENES} from '../scenes';
import {ShortVideo} from './ShortVideo';

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;

/** `scenes/index.ts` dagi har bir sahna alohida kompozitsiya (1080x1920, 30fps). */
export const RemotionRoot: React.FC = () => (
  <>
    {SCENES.map((scene) => (
      <Composition
        key={scene.id}
        id={scene.id}
        component={ShortVideo}
        durationInFrames={Math.round(scene.durationSec * FPS)}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
        defaultProps={{scene}}
      />
    ))}
  </>
);
