export type Shot = {
  id: string; start: number; end: number;
  type: 'video' | 'photo' | 'bg';
  file?: string;                 // public/clips/*.mp4 or public/img/*
  zoom?: [number, number]; pan?: [number, number]; focus?: [number, number];
  fit?: 'cover' | 'contain';     // contain = original aspect on a blurred copy (vertical / 4:3 archive)
  back?: string;                 // pre-blurred backdrop for 'contain'
  frames?: number;               // clip is also available as public/seq/<id>/<n>.jpg
  source?: string;               // on-screen attribution, exactly as verified
  trans?: 'cut' | 'fade' | 'flash' | 'whip' | 'zoom';
  dim?: number;                  // 0..1 darken for graphics on top
  blur?: number;
  shift?: number;                // px, moves a 'contain' foreground sideways to clear a title
};
export type Overlay = {type: string; start: number; end: number; [k: string]: any};
export type Word = {w: string; s: number; e: number};
export type Timeline = {
  duration: number; fps: number; narrationEnd: number;
  shots: Shot[]; overlays: Overlay[];
  sentences: {start: number; end: number; text: string; words: Word[]}[];
  flashes: number[]; letterbox: {start: number; end: number}[];
  credits: {group: string; items: string[]}[];
};
