import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {clamp, ease, easeIn, prog} from '../anim';

export type Trans = 'fade' | 'zoom' | 'wipeL' | 'wipeR' | 'wipeUp' | 'iris' | 'blur' | 'slideL' | 'slideUp' | 'cut' | 'flash';
export const TR = 14; // overlap frames

// Applies an "in" transition at the start and an "out" transition at the end of a scene.
export const SceneWrap: React.FC<{dur: number; tin: Trans; tout: Trans; children: React.ReactNode}> = ({
  dur,
  tin,
  tout,
  children,
}) => {
  const f = useCurrentFrame();
  const pi = tin === 'cut' ? 1 : prog(f, 0, TR, ease);
  const po = tout === 'cut' ? 0 : prog(f, dur - TR, TR, easeIn); // 0 -> 1 at very end
  const st: React.CSSProperties = {};
  let opacity = 1;
  const tf: string[] = [];
  const filters: string[] = [];
  let clip: string | undefined;

  const applyIn = (t: Trans, p: number) => {
    switch (t) {
      case 'fade':
        opacity *= p;
        break;
      case 'flash':
        opacity *= p;
        break;
      case 'zoom':
        opacity *= p;
        tf.push(`scale(${1.12 - 0.12 * p})`);
        break;
      case 'blur':
        opacity *= p;
        filters.push(`blur(${(1 - p) * 18}px)`);
        tf.push(`scale(${1.04 - 0.04 * p})`);
        break;
      case 'wipeL':
        clip = `inset(0 ${(1 - p) * 100}% 0 0)`;
        break;
      case 'wipeR':
        clip = `inset(0 0 0 ${(1 - p) * 100}%)`;
        break;
      case 'wipeUp':
        clip = `inset(${(1 - p) * 100}% 0 0 0)`;
        break;
      case 'iris':
        clip = `circle(${p * 75}% at 50% 50%)`;
        break;
      case 'slideL':
        opacity *= p;
        tf.push(`translateX(${(1 - p) * 220}px)`);
        break;
      case 'slideUp':
        opacity *= p;
        tf.push(`translateY(${(1 - p) * 160}px)`);
        break;
      default:
        break;
    }
  };
  const applyOut = (t: Trans, p: number) => {
    switch (t) {
      case 'fade':
      case 'flash':
      case 'wipeL':
      case 'wipeR':
      case 'wipeUp':
      case 'iris':
        opacity *= 1 - p;
        break;
      case 'zoom':
        opacity *= 1 - p;
        tf.push(`scale(${1 + 0.18 * p})`);
        break;
      case 'blur':
        opacity *= 1 - p;
        filters.push(`blur(${p * 18}px)`);
        break;
      case 'slideL':
        opacity *= 1 - p;
        tf.push(`translateX(${-p * 220}px)`);
        break;
      case 'slideUp':
        opacity *= 1 - p;
        tf.push(`translateY(${-p * 160}px)`);
        break;
      default:
        break;
    }
  };
  if (pi < 1) applyIn(tin, pi);
  if (po > 0) applyOut(tout, po);
  st.opacity = clamp(opacity);
  if (tf.length) st.transform = tf.join(' ');
  if (filters.length) st.filter = filters.join(' ');
  if (clip) st.clipPath = clip;
  return <AbsoluteFill style={st}>{children}</AbsoluteFill>;
};
