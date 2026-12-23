import {Composition, continueRender, delayRender} from 'remotion'; import {Main} from './Main';
const h = delayRender('shriftlar');
Promise.all(['700 100px Oswald', '600 40px Inter'].map((x) => document.fonts.load(x, 'Aa‘’O'))).then(() => continueRender(h));
export const Root = () => <Composition id="Main" component={Main} width={1080} height={1920} fps={30} durationInFrames={2240} />;
