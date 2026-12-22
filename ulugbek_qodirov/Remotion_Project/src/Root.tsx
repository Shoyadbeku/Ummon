import {Composition,staticFile,continueRender,delayRender} from 'remotion';
import {Main} from './Main';
const h=delayRender('fonts');
Promise.all([
  new FontFace('Anton',`url(${staticFile('f/anton-latin-400-normal.woff2')})`).load(),
  new FontFace('InstrSerif',`url(${staticFile('f/instrument-serif-latin-400-italic.woff2')})`).load(),
]).then(fs=>{fs.forEach(f=>(document.fonts as any).add(f));continueRender(h)});
export const Root=()=><Composition id="Main" component={Main} width={1080} height={1920} fps={30} durationInFrames={1434}/>;
