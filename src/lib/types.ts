import type {CharacterId} from './characters';

/** Barcha vaqtlar SONIYADA beriladi (kadrga avtomatik o'giriladi, 30fps). */
export type Vec3 = [number, number, number];
/** Pol ustidagi nuqta: [x, z]. (y = 0 — pol.) */
export type FloorPoint = [number, number];

export type CharacterAction = 'idle' | 'talk' | 'walk' | 'shock' | 'popIn';
export type Facing = 'left' | 'right';

export interface CharacterEvent {
  /** Harakat boshlanadigan vaqt (soniya). */
  at: number;
  action: CharacterAction;
  /** Faqat `walk` uchun: borib to'xtaydigan nuqta [x, z]. */
  to?: FloorPoint;
  /** Faqat `walk` uchun: yurish davomiyligi (soniya). Standart 1.5. */
  duration?: number;
  /** Shu harakatdan boshlab qarash tomoni. `walk` da berilmasa — yurish yo'nalishiga qaraydi. */
  facing?: Facing;
}

export interface CharacterTrack {
  /** Sahna ichidagi noyob nom (masalan "ali"). */
  id: string;
  /** `CHARACTERS` dagi nom yoki `characters/...png` yo'li. */
  character: CharacterId | string;
  /** Boshlang'ich joy [x, z]. */
  position: FloorPoint;
  /** Personaj bo'yi (3D birlikda). Standart 2.2. */
  height?: number;
  facing?: Facing;
  /** Vaqt bo'yicha harakatlar. Birinchisi `popIn` bo'lsa, undan oldin personaj ko'rinmaydi. */
  timeline: CharacterEvent[];
}

/** Kamera kadri (shot). Har biri 1.5–2.5 soniya bo'lishi kerak va doim harakatda bo'ladi. */
export type CameraShot =
  | {
      type: 'zoom';
      duration: number;
      /** Qaraladigan nuqta (odatda personaj ko'kragi). */
      target: Vec3;
      /** Boshlang'ich va oxirgi masofa. fromDist > toDist = zoom in. */
      fromDist: number;
      toDist: number;
      /** Gorizontal burchak (gradus). 0 = to'g'ridan, + = o'ngdan. */
      angle?: number;
      /** Kamera balandligi target ga nisbatan. */
      height?: number;
    }
  | {
      type: 'pan';
      duration: number;
      /** Kamera shu ikki nuqta orasida yon tomonga suriladi. */
      fromTarget: Vec3;
      toTarget: Vec3;
      dist: number;
      angle?: number;
      height?: number;
    }
  | {
      type: 'orbit';
      duration: number;
      target: Vec3;
      dist: number;
      /** Burchaklar (gradus). */
      fromAngle: number;
      toAngle: number;
      height?: number;
    };

export interface SubtitleCue {
  /** Matn: bir nechta so'z bo'lsa, vaqt so'zlarga avtomatik bo'linadi (1–2 so'zdan). */
  text: string;
  start: number;
  end: number;
}

export interface PropModel {
  /** `assets/` ga nisbatan .glb yo'li, masalan `models/wooden_chair.glb`. */
  src: string;
  position: Vec3;
  /** Gradusda [x, y, z]. */
  rotation?: Vec3;
  /** Qo'lda masshtab. `height` berilsa e'tiborga olinmaydi. */
  scale?: number;
  /** Model bo'yini shu balandlikka (metr) moslash — Sketchfab modellari o'lchami har xil bo'ladi. Personaj ~2.2. */
  height?: number;
}

export interface SceneConfig {
  /** Remotion kompozitsiya nomi (faqat harf, raqam, `-`). */
  id: string;
  durationSec: number;
  environment?: {
    /** Fon rangi (HDRI bo'lmasa). */
    sky?: string;
    floorColor?: string;
    /** Orqa devor (HDRI bo'lmaganda chuqurlik va DoF ko'rinishi uchun). */
    wallColor?: string | null;
    /** `assets/` ga nisbatan .hdr fayl — realistik yorug'lik va aks. */
    hdri?: string;
    /** HDRI ni fon sifatida ham ko'rsatish. */
    hdriBackground?: boolean;
  };
  props?: PropModel[];
  characters: CharacterTrack[];
  camera: CameraShot[];
  subtitles?: SubtitleCue[];
  audio?: {
    /** `assets/` ga nisbatan, masalan `audio/demo/voice.mp3`. */
    voice?: string;
    music?: {src: string; volume?: number};
    sfx?: {src: string; at: number; volume?: number}[];
  };
  /** Fon xiraligi kuchi (0 = o'chiq). Standart 2.5. */
  depthOfField?: number;
  /** Preview uchun asosiy kadrlar (soniya). `npm run preview -- <id>` shularni PNG qiladi. */
  previewAt: number[];
}
