import data from './data/timeline.json';
export type Shot = {
  i: number; s: number; e: number; k: 'v' | 'p' | 'f' | 'm' | 'g';
  file?: string; label?: string; src?: string; fx?: string; sfx?: string; tag?: string; sub?: string; grade?: string;
  stamp?: string; stampAt?: number; overlay?: string; g?: string; p?: Record<string, any>; bg?: string; bgDark?: boolean;
  left?: string; right?: string; labelL?: string; labelR?: string;
};
export const FPS = 30;
export const SHOTS = data.scenes as unknown as Shot[];
export const CREDITS = data.credits as string[];
export const TOTAL = Math.round(data.end * FPS);
export const fr = (s: number) => Math.round(s * FPS);
export const GOLD = '#f2b63d';
export const RED = '#e5484d';
export const FONT = 'Inter, "Inter Display", "DejaVu Sans", sans-serif';
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
