import {ThreeCanvas} from '@remotion/three';
import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import * as THREE from 'three';
import {CameraRig} from './components/CameraRig';
import {Character3D} from './components/Character3D';
import {Effects} from './components/Effects';
import {Stage} from './components/Stage';
import {Subtitles} from './components/Subtitles';
import {cameraPoseAt} from './lib/camera';
import {CameraPoseContext} from './lib/cameraContext';
import {resolveCharacter} from './lib/timeline';
import type {SceneConfig} from './lib/types';

export const ShortVideo: React.FC<{scene: SceneConfig}> = ({scene}) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const pose = cameraPoseAt(scene.camera, frame, fps);
  const dof = scene.depthOfField ?? 2.5;

  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <ThreeCanvas
        width={width}
        height={height}
        shadows={{type: THREE.PCFShadowMap}}
        dpr={1}
        gl={{antialias: true, preserveDrawingBuffer: true}}
        camera={{fov: 40, near: 0.1, far: 100, position: pose.position}}
        onCreated={({gl}) => {
          gl.toneMapping = THREE.ACESFilmicToneMapping;
          gl.toneMappingExposure = 1.0;
        }}
      >
        <CameraPoseContext.Provider value={pose}>
          <CameraRig pose={pose} />
          <Stage env={scene.environment} props={scene.props} />
          {scene.characters.map((track, i) => {
            const s = resolveCharacter(track, frame, fps);
            return (
              <Character3D
                key={track.id}
                character={track.character}
                height={track.height}
                position={s.position}
                facing={s.facing}
                action={s.action}
                actionStart={s.actionStart}
                walkTo={s.walkTo}
                walkFrames={s.walkFrames}
                visible={s.visible}
                seed={i}
              />
            );
          })}
          {dof > 0 && <Effects focus={pose.target} strength={dof} />}
        </CameraPoseContext.Provider>
      </ThreeCanvas>

      {scene.subtitles && <Subtitles cues={scene.subtitles} />}

      {scene.audio?.voice && <Audio src={staticFile(scene.audio.voice)} />}
      {scene.audio?.music && <Audio src={staticFile(scene.audio.music.src)} volume={scene.audio.music.volume ?? 0.15} />}
      {scene.audio?.sfx?.map((s, i) => (
        <Sequence key={i} from={Math.round(s.at * fps)} layout="none">
          <Audio src={staticFile(s.src)} volume={s.volume ?? 0.8} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
