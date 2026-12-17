export type Fit = "cover" | "contain";
export type Move = "in" | "out" | "left" | "right" | "up" | "none";
export interface SourceInfo { label: string; date?: string }
export interface BaseScene { start: number; end: number; source?: SourceInfo; note?: string }
export interface ClipScene extends BaseScene { type: "clip"; src: string; from: number; fit?: Fit; move?: Move; crop?: { x: number; y: number; scale: number } ; rate?: number; bw?: boolean }
export interface PhotoScene extends BaseScene { type: "photo"; src: string; fit?: Fit; move?: Move; focus?: { x: number; y: number }; bw?: boolean }
export interface TitleScene extends BaseScene { type: "title"; kicker?: string; title: string; sub?: string; bg?: string; bgFrom?: number; bgType?: "clip" | "photo" }
export interface StatScene extends BaseScene { type: "stat"; value: number; prefix?: string; suffix?: string; label: string; sub?: string; bg?: string; bgFrom?: number; bgType?: "clip" | "photo" }
export interface MapScene extends BaseScene { type: "map"; pins: { name: string; lon: number; lat: number; main?: boolean }[]; caption?: string; region?: "uz" | "world" }
export interface QuoteScene extends BaseScene { type: "quote"; text: string; who?: string; bg?: string; bgFrom?: number; bgType?: "clip" | "photo" }
export interface SplitScene extends BaseScene { type: "split"; items: { src: string; from?: number; kind: "clip" | "photo"; caption?: string; source?: string }[] }
export interface TimelineScene extends BaseScene { type: "timeline"; items: { year: string; text: string }[]; highlight?: number }
export interface CreditsScene extends BaseScene { type: "credits"; lines: string[] }
export type Scene = ClipScene | PhotoScene | TitleScene | StatScene | MapScene | QuoteScene | SplitScene | TimelineScene | CreditsScene;
export interface Lower { start: number; end: number; name: string; role?: string }
export interface Word { w: string; s: number; e: number }
export interface Cue { start: number; end: number; words: Word[] }
export interface Timeline { duration: number; scenes: Scene[]; lowers: Lower[]; cues: Cue[]; chapters?: { start: number; end: number; n: string; title: string }[] }
