export const FPS = 30;
/** Ovoz 89.47 s + yakuniy kadr */
export const TOTAL_SECONDS = 91.0;
export const TOTAL_FRAMES = Math.round(TOTAL_SECONDS * FPS);
export const f = (seconds: number) => Math.round(seconds * FPS);
