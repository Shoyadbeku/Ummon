import {Composition, staticFile} from 'remotion';
import {loadFont} from './fonts';
import {Main} from './Main';
import {FPS, DURATION} from './timeline';
loadFont('Anton', staticFile('fonts/anton-latin-400-normal.woff2'), '400');
loadFont('Manrope', staticFile('fonts/manrope-latin-wght-normal.woff2'), '200 800');
export const Root = () => <Composition id="Main" component={Main} width={1080} height={1920} fps={FPS} durationInFrames={DURATION} />;
