import React from 'react';
import {Composition} from 'remotion';
import {Documentary} from './Documentary';
import {FPS, TOTAL} from './types';
export const Root: React.FC = () => <Composition id="Documentary" component={Documentary} durationInFrames={TOTAL} fps={FPS} width={1920} height={1080} />;
