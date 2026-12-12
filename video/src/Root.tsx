import React from 'react';
import {Composition} from 'remotion';
import {AmirTemur} from './AmirTemur';
import {FPS, H, sec, TOTAL_SEC, W} from './data';

export const RemotionRoot: React.FC = () => (
	<Composition id="AmirTemur" component={AmirTemur} durationInFrames={sec(TOTAL_SEC)} fps={FPS} width={W} height={H} />
);
