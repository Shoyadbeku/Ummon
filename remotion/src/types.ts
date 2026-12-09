export type Motion =
  | 'pushIn'
  | 'pullOut'
  | 'panLeft'
  | 'panRight'
  | 'tiltUp'
  | 'tiltDown'
  | 'parallax'
  | 'focusPull'
  | 'drift';

export type Transition =
  | 'cut'
  | 'fade'
  | 'dissolve'
  | 'blurZoom'
  | 'whip'
  | 'flash'
  | 'wipe'
  | 'iris'
  | 'dip'
  | 'lightLeak';

export type Fx = 'lightSweep' | 'dust' | 'godRays' | 'fog' | 'embers';

export type ShotSpec = {
  img: string; // file name without extension, in public/img
  start: number; // seconds, absolute (cut point)
  end: number; // seconds, absolute (next cut point)
  motion: Motion;
  focus?: [number, number]; // point of interest 0..1
  strength?: number; // motion amount multiplier
  trans: Transition; // transition INTO this shot
  transDur?: number; // seconds
  fx?: Fx[];
  grade?: {warmth?: number; exposure?: number; desat?: number};
};

export type Word = {w: string; s: number; e: number};
export type CaptionLine = {start: number; end: number; words: Word[]};

export type KineticStyle = 'big' | 'side' | 'number' | 'quote' | 'stamp';
export type Kinetic = {
  text: string;
  sub?: string;
  start: number;
  end: number;
  style: KineticStyle;
  align?: 'center' | 'left' | 'right';
};

export type Chapter = {num: string; title: string; start: number; end: number};
export type LowerThird = {title: string; sub: string; start: number; end: number};

export type Timeline = {
  fps: number;
  width: number;
  height: number;
  duration: number; // seconds
  narrationStart: number;
  audio: string;
  shots: ShotSpec[];
  captions: CaptionLine[];
  kinetic: Kinetic[];
  chapters: Chapter[];
  lowerThirds: LowerThird[];
  hook: {start: number; end: number};
  title: {start: number; end: number; text: string; sub: string; kicker: string};
  ending: {start: number; end: number; text: string; sub: string};
  letterbox: {start: number; end: number}[];
  flashes: number[];
};
