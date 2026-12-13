import {useTexture} from '@react-three/drei';
import React, {useMemo} from 'react';
import {Easing, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import * as THREE from 'three';
import {useCameraPose} from '../lib/cameraContext';
import {CHARACTER_ASPECT, characterPath, type CharacterId} from '../lib/characters';
import type {CharacterAction, Facing, Vec3} from '../lib/types';

export interface Character3DProps {
  /** `CHARACTERS` dagi nom (masalan "erkak") yoki `characters/...png` yo'li. */
  character: CharacterId | string;
  /** Oyoq turgan nuqta (y = 0 — pol). */
  position?: Vec3;
  /** Bo'yi (3D birlikda). */
  height?: number;
  /** "right" — PNG asl holati, "left" — gorizontal ko'zgu. */
  facing?: Facing;
  action?: CharacterAction;
  /** Harakat boshlangan kadr (popIn/shock/walk shundan hisoblanadi). */
  actionStart?: number;
  /** `walk` uchun manzil. */
  walkTo?: Vec3;
  /** `walk` davomiyligi (kadr). */
  walkFrames?: number;
  /** Kameraga doim yuzlanib turish (Y o'qi bo'yicha). */
  billboard?: boolean;
  visible?: boolean;
  /** Bir nechta personaj bir xil "nafas" olmasligi uchun faza siljishi. */
  seed?: number;
}

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));

export const Character3D: React.FC<Character3DProps> = ({
  character,
  position = [0, 0, 0],
  height = 2.2,
  facing = 'right',
  action = 'idle',
  actionStart = 0,
  walkTo,
  walkFrames = 45,
  billboard = true,
  visible = true,
  seed = 0,
}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cam = useCameraPose();

  const texture = useTexture(staticFile(characterPath(character)));
  useMemo(() => {
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.anisotropy = 8;
    texture.needsUpdate = true;
  }, [texture]);

  const width = height * CHARACTER_ASPECT;
  const t = frame - actionStart; // harakat boshidan beri o'tgan kadrlar

  let [x, y, z] = position;
  let offX = 0;
  let offY = 0;
  let sx = 1;
  let sy = 1;
  let scale = 1;
  let rotZ = 0;
  let hidden = !visible;

  // Doimiy yengil nafas (idle asosi).
  const breath = Math.sin(((frame + seed * 17) / (fps * 2.4)) * Math.PI * 2);
  const idleSx = 1 - 0.008 * breath;
  const idleSy = 1 + 0.018 * breath;

  switch (action) {
    case 'idle': {
      sx = idleSx;
      sy = idleSy;
      break;
    }
    case 'talk': {
      // Ritmik sakrash: yerda — squash, havoda — stretch.
      const P = Math.round(fps * 0.3);
      const ph = (((t % P) + P) % P) / P;
      const hop = Math.sin(Math.PI * ph);
      const s = Math.cos(2 * Math.PI * ph);
      offY = hop * 0.05 * height;
      sy = 1 - 0.06 * s;
      sx = 1 + 0.045 * s;
      rotZ = Math.sin((t / (2 * P)) * Math.PI * 2) * 0.03;
      break;
    }
    case 'walk': {
      const to = walkTo ?? position;
      const p = clamp01(t / walkFrames);
      const e = Easing.inOut(Easing.quad)(p);
      x = position[0] + (to[0] - position[0]) * e;
      z = position[2] + (to[2] - position[2]) * e;
      if (p < 1) {
        // Har qadamda sakrash va o'ng-chapga og'ish.
        const S = Math.round(fps * 0.27);
        const wave = Math.sin((Math.PI * Math.max(0, t)) / S);
        const hop = Math.abs(wave);
        offY = hop * 0.07 * height;
        rotZ = wave * 0.12;
        sy = 1 + 0.04 * hop - 0.04 * (1 - hop);
        sx = 1 - 0.03 * hop + 0.03 * (1 - hop);
      } else {
        sx = idleSx;
        sy = idleSy;
      }
      break;
    }
    case 'shock': {
      // Keskin kattalashish + qisqa titrash, so'ng asl holatga qaytish.
      const pop = spring({frame: Math.max(0, t), fps, config: {damping: 7, stiffness: 320, mass: 0.6}});
      const back = interpolate(t, [fps * 0.7, fps * 1.4], [0, 1], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.inOut(Easing.cubic),
      });
      scale = 1 + 0.25 * pop * (1 - back);
      const decay = clamp01(1 - t / (fps * 0.6));
      offX = Math.sin(t * 2.3) * 0.04 * height * decay;
      rotZ = Math.sin(t * 3.1) * 0.06 * decay;
      offY = Math.sin(Math.PI * clamp01(t / (fps * 0.3))) * 0.06 * height;
      sx = idleSx;
      sy = idleSy;
      break;
    }
    case 'popIn': {
      if (t < 0) {
        hidden = true;
        break;
      }
      // Pastdan elastik sakrab chiqish (overshoot bilan).
      const sp = spring({frame: t, fps, config: {damping: 9, stiffness: 170, mass: 0.8}});
      offY = (sp - 1) * height * 0.9;
      scale = 0.35 + 0.65 * sp;
      const settled = clamp01((t - fps * 0.8) / (fps * 0.4));
      sx = 1 + (idleSx - 1) * settled + (1 - sp) * 0.15;
      sy = 1 + (idleSy - 1) * settled;
      break;
    }
  }

  // Kameraga yuzlanish (faqat Y o'qi atrofida).
  const rotY = billboard && cam ? Math.atan2(cam.position[0] - x, cam.position[2] - z) : 0;
  const flip = facing === 'left' ? -1 : 1;

  return (
    <group position={[x + offX, y + offY, z]} rotation={[0, rotY, 0]} visible={!hidden}>
      {/* Pivot — oyoq ostida: scale va og'ish shu nuqtadan bo'ladi */}
      <group scale={[sx * scale * flip, sy * scale, 1]} rotation={[0, 0, rotZ]}>
        <mesh position={[0, height / 2, 0]} castShadow>
          <planeGeometry args={[width, height]} />
          <meshStandardMaterial
            map={texture}
            alphaTest={0.5}
            transparent={false}
            side={THREE.DoubleSide}
            roughness={0.85}
            metalness={0}
            emissive="#ffffff"
            emissiveMap={texture}
            emissiveIntensity={0.35}
          />
        </mesh>
      </group>
    </group>
  );
};
