import React, { useMemo } from 'react';
import { Img, staticFile } from 'remotion';
import type { PlitkaManifest } from '../types';

interface Props {
  cx: number; // normallashgan Mercator markaz
  cy: number;
  W: number; // dunyo eni (px)
  eni: number;
  boyi: number;
  manifest: PlitkaManifest | null | undefined;
}

/**
 * NASA GIBS sun'iy yo'ldosh plitkalarini kamera ko'rinishiga qarab chizadi.
 * Pastda past aniqlikdagi (≤4) to'liq qatlam, ustida mavjud bo'lsa yuqori aniqlikdagi plitkalar.
 */
export const Plitkalar: React.FC<Props> = ({ cx, cy, W, eni, boyi, manifest }) => {
  const mavjud = useMemo(() => new Set(manifest?.mavjud ?? []), [manifest]);
  // 0–4 darajalar repozitoriyda doim bor; 5+ faqat xarita-tayyorlash.py yuklagan bo'lsa (manifestda)
  const maks = Math.max(4, manifest?.maksDaraja ?? 4);
  const kerakli = Math.max(0, Math.min(maks, Math.ceil(Math.log2(W / 256) - 0.25)));
  const darajalar = Array.from(new Set([Math.min(kerakli, 3), Math.min(kerakli, 4), kerakli]));

  const plitkalar: React.ReactNode[] = [];
  for (const z of darajalar) {
    const n = Math.pow(2, z);
    const t = W / n; // plitka o'lchami px
    const chap = cx * W - eni / 2;
    const tepa = cy * W - boyi / 2;
    const x1 = Math.floor(chap / t);
    const x2 = Math.floor((chap + eni) / t);
    const y1 = Math.max(0, Math.floor(tepa / t));
    const y2 = Math.min(n - 1, Math.floor((tepa + boyi) / t));
    for (let x = x1; x <= x2; x++) {
      const xx = ((x % n) + n) % n;
      for (let y = y1; y <= y2; y++) {
        const kalit = `${z}/${xx}/${y}`;
        if (z > 4 && !mavjud.has(kalit)) continue;
        plitkalar.push(
          <Img
            key={`${kalit}@${x}`}
            src={staticFile(`xarita/plitkalar/${kalit}.jpg`)}
            style={{
              position: 'absolute',
              left: x * t - chap - 0.5,
              top: y * t - tepa - 0.5,
              width: t + 1,
              height: t + 1,
              imageRendering: 'auto',
            }}
          />,
        );
      }
    }
  }
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: '#0b2a3d',
        // Namunadagi rang: to'q ko'k-yashil okean, tabiiy quruqlik
        filter: 'hue-rotate(-14deg) saturate(0.95) contrast(1.08) brightness(0.84)',
      }}
    >
      {plitkalar}
    </div>
  );
};
