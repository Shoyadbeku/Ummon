import {Composition} from 'remotion';
import {Film} from './Film';
import data from './shots.json';
export const Root = () => (
  <Composition id="Film" component={Film} width={1920} height={1080} fps={data.fps} durationInFrames={data.frames} />
);
