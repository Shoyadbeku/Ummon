import { Easing, interpolate, staticFile } from 'remotion';
import type { Uslub } from './types';

export const STANDART_USLUB: Uslub = {
  aksent: '#F9B40C', // namunadagi to'q sariq (AQSh)
  ikkinchi: '#8B5CF6', // binafsha (Buyuk Britaniya)
  qorongi: '#052C3E', // okean to'q ko'k-yashil
  shrift: 'Inter',
  subtitrUslubi: 'qator',
  donadorlik: true,
};

/** Namunaviy videodan olingan davlat ranglari palitrasi (navbat bilan ishlatiladi). */
export const DAVLAT_RANGLARI = [
  '#F9B40C', // sariq-to'q sariq
  '#8B3DFF', // binafsha
  '#F5D20A', // limon sariq
  '#8E1414', // to'q qizil
  '#2F5BFF', // ko'k
  '#A06BFF', // och binafsha
  '#5B3FD9', // indigo
  '#E78BF0', // pushti
  '#2E86DE', // havorang
];

export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));

export const silliq = Easing.bezier(0.45, 0, 0.2, 1);
export const chiqish = Easing.bezier(0.16, 1, 0.3, 1);

/** f kadrda [a,b] soniya oralig'idagi 0..1 progress (easing bilan). */
export const progress = (f: number, fps: number, a: number, b: number, ease = silliq) =>
  interpolate(f / fps, [a, b], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: ease,
  });

/** Loyiha ichidagi fayl yo'lini staticFile ga aylantiradi. http(s) manzillar o'zgarmaydi. */
export const aktiv = (asos: string, yol?: string) => {
  if (!yol) return '';
  if (/^https?:\/\//.test(yol)) return yol;
  if (yol.startsWith('/')) return staticFile(yol.slice(1));
  if (yol.startsWith('@/')) return staticFile(yol.slice(2)); // public/ ildiziga nisbatan
  return staticFile(`${asos}/${yol}`);
};

/** Deterministik psevdo-tasodif (render har safar bir xil bo'lishi uchun). */
export const tasodif = (urug: string | number) => {
  let h = 2166136261;
  const s = String(urug);
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return ((h >>> 0) % 100000) / 100000;
};

export const MANBA_MATNI: Record<string, string> = {
  ai: 'AI TASVIR',
  rekonstruksiya: 'AI REKONSTRUKSIYA',
  arxiv: 'ARXIV FOTO',
  foto: 'FOTO',
  xarita: 'XARITA',
  video: 'ARXIV VIDEO',
  grafika: 'INFOGRAFIKA',
};

/**
 * Formatga mos o'lcham koeffitsienti: barcha o'lchamlar "1920 enli 16:9" uchun yozilgan.
 * Vertikal 9:16 da (namunadagidek) elementlar kadr eniga nisbatan kattaroq bo'lishi kerak — 1080 eniga 1.0.
 */
export const olcham = (eni: number, boyi: number) => (boyi > eni ? eni / 1080 : eni / 1920);
