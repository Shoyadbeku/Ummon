import React from 'react';
import {Composition} from 'remotion';
import {Doc} from './Doc';
export const Root = () => <Composition id="Doc" component={Doc} defaultProps={{subs: true}} width={1920} height={1080} fps={30} durationInFrames={16350} />;
