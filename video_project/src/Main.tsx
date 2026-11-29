import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile} from 'remotion';
import {Shake, LookOverlay} from './Look';
import {ShotView, ShotT} from './Shot';
import {Overlays, HUD} from './Overlays';
import {Captions} from './Captions';
import {loadFonts} from './fonts';
import {fr} from './util';
import shots from './generated/shots.json';

loadFonts();

export const Main: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <Shake>
      {(shots as ShotT[]).map((s) => (
        <Sequence key={s.i} from={fr(s.s)} durationInFrames={Math.max(1, fr(s.e) - fr(s.s))} layout="none">
          <ShotView shot={s} dur={fr(s.e) - fr(s.s)} />
        </Sequence>
      ))}
      <div style={{position: 'absolute', left: 435, top: 0, width: 1500, height: 1543, transform: 'scale(0.7)', transformOrigin: '0 0'}}><Overlays /></div>
    </Shake>
    <LookOverlay />
    <HUD />
    <Captions />
    <Audio src={staticFile('audio/final_mix.wav')} />
  </AbsoluteFill>
);
