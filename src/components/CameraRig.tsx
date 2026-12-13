import {useFrame, useThree} from '@react-three/fiber';
import React, {useLayoutEffect} from 'react';
import type * as THREE from 'three';
import type {CameraPose} from '../lib/camera';

/** Kamerani berilgan holatga qo'yadi (holat ShortVideo da kadr bo'yicha hisoblanadi). */
export const CameraRig: React.FC<{pose: CameraPose; fov?: number}> = ({pose, fov = 40}) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const apply = () => {
    camera.position.set(...pose.position);
    camera.lookAt(...pose.target);
    if (camera.fov !== fov) {
      camera.fov = fov;
      camera.updateProjectionMatrix();
    }
  };
  useLayoutEffect(apply);
  // Har bir render oldidan (Remotion har kadrda advance() chaqiradi).
  useFrame(apply);
  return null;
};
