import React from 'react';
import { CalculateMetadataFunction, Composition, staticFile } from 'remotion';
import { Hujjatli } from './Hujjatli';
import type { HujjatliProps, PlitkaManifest, Storyboard } from './types';

const yukla = async <T,>(yol: string): Promise<T | null> => {
  try {
    const r = await fetch(staticFile(yol));
    if (!r.ok) return null;
    return (await r.json()) as T;
  } catch {
    return null;
  }
};

// storyboard.json va plitka manifestini oldindan o'qib, davomiylik va o'lchamni aniqlaydi
const metadata: CalculateMetadataFunction<HujjatliProps> = async ({ props }) => {
  const sb = props.storyboard ?? (await yukla<Storyboard>(props.storyboardYoli));
  const plitkalar = props.plitkalar ?? (await yukla<PlitkaManifest>('xarita/plitkalar.json'));
  if (!sb) {
    throw new Error(`Storyboard topilmadi: public/${props.storyboardYoli}`);
  }
  const fps = sb.meta.fps || 30;
  return {
    durationInFrames: Math.max(1, Math.ceil(sb.meta.davomiylik * fps)),
    fps,
    width: sb.meta.eni || 1080,
    height: sb.meta.boyi || 1920,
    props: { ...props, storyboard: sb, plitkalar },
  };
};

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Hujjatli"
      component={Hujjatli}
      durationInFrames={300}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={{ storyboardYoli: 'loyiha/namuna/storyboard.json', storyboard: null, plitkalar: null }}
      calculateMetadata={metadata}
    />
  );
};
