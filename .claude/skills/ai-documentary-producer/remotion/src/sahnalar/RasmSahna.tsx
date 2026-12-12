import React from 'react';
import { Img, OffthreadVideo, useVideoConfig } from 'remotion';
import type { Sahna } from '../types';
import { aktiv, clamp, tasodif } from '../util';

interface Props {
  sahna: Sahna;
  t: number;
  davom: number;
  asos: string;
}

/**
 * Rasm sahnasi: hech qachon statik emas.
 *  - zoom_in / zoom_out — Ken Burns
 *  - chapga / ongga / tepaga / pastga — panorama
 *  - parallax — 2.5D: rasm perspektivada siljiydi, oldingi qatlamlar (qatlamlar[]) tezroq harakatlanadi
 */
export const RasmSahna: React.FC<Props> = ({ sahna, t, davom, asos }) => {
  const { width: eni, height: boyi } = useVideoConfig();
  const harakat = sahna.kamera?.harakat ?? (['zoom_in', 'ongga', 'zoom_out', 'chapga', 'parallax'] as const)[
    Math.floor(tasodif(sahna.id) * 5)
  ];
  const kuch = sahna.kamera?.kuch ?? 1;
  // Sahna uzunligiga bog'liq bo'lmagan, bir tekis tezlik (o'tish chetlarida ham harakat davom etadi)
  const p = clamp((t + 0.5) / (davom + 1));
  const e = p; // chiziqli — kamera to'xtab qolgandek ko'rinmasligi uchun

  let sc = 1.08;
  let tx = 0;
  let ty = 0;
  let ry = 0;
  const siljish = 0.045 * kuch;
  switch (harakat) {
    case 'zoom_in':
      sc = 1.04 + 0.16 * kuch * e;
      break;
    case 'zoom_out':
      sc = 1.2 * (1 + 0.0 * kuch) - 0.16 * kuch * e;
      break;
    case 'chapga':
      sc = 1.14;
      tx = (siljish - 2 * siljish * e) * -1;
      break;
    case 'ongga':
      sc = 1.14;
      tx = siljish - 2 * siljish * e;
      break;
    case 'tepaga':
      sc = 1.16;
      ty = siljish - 2 * siljish * e;
      break;
    case 'pastga':
      sc = 1.16;
      ty = -(siljish - 2 * siljish * e);
      break;
    case 'parallax':
      sc = 1.12 + 0.05 * e;
      tx = (0.03 - 0.06 * e) * kuch;
      ry = (2.5 - 5 * e) * kuch;
      break;
    default:
      sc = 1.05 + 0.03 * e;
  }

  const src = aktiv(asos, sahna.rasm);
  const asosiy = sahna.video ? (
    <OffthreadVideo src={aktiv(asos, sahna.video)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
  ) : src ? (
    <Img src={src} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
  ) : (
    <div style={{ width: '100%', height: '100%', background: 'linear-gradient(135deg,#123,#345)' }} />
  );

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', background: '#000', perspective: 1400 }}>
      {/* Xira fon — chetlarda bo'shliq qolmasligi uchun */}
      {src && !sahna.video ? (
        <Img
          src={src}
          style={{
            position: 'absolute', inset: -40, width: eni + 80, height: boyi + 80, objectFit: 'cover',
            filter: 'blur(30px) brightness(0.6)',
          }}
        />
      ) : null}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `rotateY(${ry}deg) translate(${tx * eni}px, ${ty * boyi}px) scale(${sc})`,
          transformOrigin: '50% 50%',
        }}
      >
        {asosiy}
      </div>
      {(sahna.qatlamlar ?? []).map((q, i) => {
        const ch = q.chuqurlik;
        return (
          <Img
            key={i}
            src={aktiv(asos, q.rasm)}
            style={{
              position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover',
              transform: `translate(${(0.02 - 0.04 * e) * eni * (1 + ch * 2) * kuch}px, 0) scale(${1.1 + ch * 0.08 + e * 0.04 * ch})`,
            }}
          />
        );
      })}
      {/* Kinematografik rang va vinyetka */}
      <div
        style={{
          position: 'absolute', inset: 0,
          background: 'linear-gradient(180deg, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.55) 100%)',
        }}
      />
    </div>
  );
};
