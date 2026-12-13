import {Clone, Environment, useGLTF} from '@react-three/drei';
import React, {useMemo} from 'react';
import {staticFile} from 'remotion';
import * as THREE from 'three';
import type {PropModel, SceneConfig} from '../lib/types';

const DEG = Math.PI / 180;

/** .glb modelni yuklab, barcha qismlariga soya tashlash/qabul qilishni yoqadi. */
export const GlbProp: React.FC<PropModel> = ({src, position, rotation = [0, 0, 0], scale = 1, height}) => {
  const gltf = useGLTF(staticFile(src));
  const fit = useMemo(() => {
    gltf.scene.traverse((o) => {
      if ((o as THREE.Mesh).isMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
      }
    });
    // O'lcham va polga qo'yish: modelning pastki nuqtasi y = 0 bo'ladi.
    const box = new THREE.Box3().setFromObject(gltf.scene);
    const size = box.getSize(new THREE.Vector3());
    const s = height && size.y > 0 ? height / size.y : scale;
    const center = box.getCenter(new THREE.Vector3());
    return {s, offset: [-center.x * s, -box.min.y * s, -center.z * s] as [number, number, number]};
  }, [gltf, height, scale]);
  return (
    <group position={position} rotation={[rotation[0] * DEG, rotation[1] * DEG, rotation[2] * DEG]}>
      <Clone object={gltf.scene} position={fit.offset} scale={fit.s} />
    </group>
  );
};

/** Realistik yorug'lik, aniq soya tushadigan pol va (ixtiyoriy) HDRI muhit. */
export const Stage: React.FC<{env: SceneConfig['environment']; props?: PropModel[]}> = ({env = {}, props = []}) => {
  const sky = env.sky ?? '#cfe3f2';
  const floor = env.floorColor ?? '#d9c8a9';
  const wall = env.wallColor === undefined ? '#e8dcc6' : env.wallColor;

  return (
    <>
      {!env.hdriBackground && <color attach="background" args={[sky]} />}
      {!env.hdriBackground && <fog attach="fog" args={[sky, 14, 40]} />}

      {env.hdri ? (
        <Environment
          files={staticFile(env.hdri)}
          background={env.hdriBackground ?? false}
          backgroundBlurriness={0.15}
          environmentIntensity={0.55}
        />
      ) : (
        <hemisphereLight args={['#ffffff', '#8a7a66', 0.9]} />
      )}

      <ambientLight intensity={0.15} />
      {/* Asosiy "quyosh" — aniq soya beradi */}
      <directionalLight
        position={[4, 9, 6]}
        intensity={env.hdri ? 2.0 : 2.4}
        color="#fff4e0"
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0004}
        shadow-normalBias={0.02}
        shadow-radius={3}
        shadow-camera-left={-10}
        shadow-camera-right={10}
        shadow-camera-top={10}
        shadow-camera-bottom={-10}
        shadow-camera-near={0.5}
        shadow-camera-far={30}
      />
      {/* Orqadan yumshoq kontur yorug'ligi */}
      <directionalLight position={[-5, 4, -6]} intensity={0.6} color="#cfe0ff" />

      {/* Pol — soyani qabul qiladi */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[80, 80]} />
        <meshStandardMaterial color={floor} roughness={0.9} />
      </mesh>

      {wall && (
        <mesh position={[0, 6, -6]} receiveShadow>
          <planeGeometry args={[80, 12]} />
          <meshStandardMaterial color={wall} roughness={0.95} />
        </mesh>
      )}

      {props.map((p, i) => (
        <GlbProp key={`${p.src}-${i}`} {...p} />
      ))}
    </>
  );
};
