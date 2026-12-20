import sb from './storyboard.json';
import src from './sources.json';
export const FPS = 30;
export const AUDIO_DURATION = 594.27;
export const TOTAL_FRAMES = Math.ceil(AUDIO_DURATION * FPS);
export type Scene = {
  i: number; s: number; e: number; k: 'clip' | 'g';
  src?: string; in?: number; file?: string; z?: 'in' | 'out' | 'l' | 'r' | 'none';
  tag?: string; sub?: string; g?: string; p?: any; fx?: 'fade' | 'flash' | 'cut'; sfx?: string; grade?: 'dark' | 'cold' | 'warm';
};
export type Source = {channel: string; title: string; url: string; label: string; org?: string; kind: string};
export const SCENES = sb as Scene[];
export const SOURCES = src as Record<string, Source>;
