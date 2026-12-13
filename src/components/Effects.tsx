import {useThree} from '@react-three/fiber';
import {DepthOfField, EffectComposer, ToneMapping, Vignette} from '@react-three/postprocessing';
import {ToneMappingMode} from 'postprocessing';
import React, {useEffect, useMemo} from 'react';
import {useDelayRender} from 'remotion';
import * as THREE from 'three';
import type {Vec3} from '../lib/types';

/**
 * EffectComposer birinchi kadrdan KEYIN yaratiladi. Remotion esa kadrni bir marta chizadi,
 * shuning uchun kompozer tayyor bo'lgach yana bir marta chizdiramiz (aks holda kadr qora chiqadi).
 */
const RenderWhenReady: React.FC = () => {
  const advance = useThree((s) => s.advance);
  const {delayRender, continueRender} = useDelayRender();
  useEffect(() => {
    const handle = delayRender("EffectComposer tayyor bo'lishini kutish");
    const id = requestAnimationFrame(() => {
      advance(performance.now());
      continueRender(handle);
    });
    return () => {
      cancelAnimationFrame(id);
      continueRender(handle);
    };
  }, [advance, delayRender, continueRender]);
  return null;
};

/** Yengil fon xiraligi (depth of field) — fokus doim kamera qaragan nuqtada. */
export const Effects: React.FC<{focus: Vec3; strength: number}> = ({focus, strength}) => {
  const target = useMemo(() => new THREE.Vector3(), []);
  target.set(...focus);
  return (
    <EffectComposer multisampling={4}>
      <DepthOfField target={target} focalLength={0.02} bokehScale={strength} height={960} />
      <Vignette offset={0.3} darkness={0.35} />
      {/* Kompozer ishlatilganda renderer tone mapping'i qo'llanmaydi — shu yerda beramiz */}
      <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
      <RenderWhenReady />
    </EffectComposer>
  );
};
