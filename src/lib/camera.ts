import {Easing, interpolate} from 'remotion';
import type {CameraShot, Vec3} from './types';

export interface CameraPose {
  position: Vec3;
  target: Vec3;
}

const DEG = Math.PI / 180;
const ease = Easing.inOut(Easing.cubic);

const orbitPoint = (target: Vec3, dist: number, angleDeg: number, height: number): Vec3 => [
  target[0] + Math.sin(angleDeg * DEG) * dist,
  target[1] + height,
  target[2] + Math.cos(angleDeg * DEG) * dist,
];

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerp3 = (a: Vec3, b: Vec3, t: number): Vec3 => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];

/** Bitta shot ichida p (0..1) holatdagi kamera. */
const poseInShot = (shot: CameraShot, p: number): CameraPose => {
  const e = ease(p);
  switch (shot.type) {
    case 'zoom': {
      const dist = lerp(shot.fromDist, shot.toDist, e);
      return {position: orbitPoint(shot.target, dist, shot.angle ?? 0, shot.height ?? 0.4), target: shot.target};
    }
    case 'pan': {
      const target = lerp3(shot.fromTarget, shot.toTarget, e);
      return {position: orbitPoint(target, shot.dist, shot.angle ?? 0, shot.height ?? 0.4), target};
    }
    case 'orbit': {
      const a = lerp(shot.fromAngle, shot.toAngle, e);
      return {position: orbitPoint(shot.target, shot.dist, a, shot.height ?? 0.5), target: shot.target};
    }
  }
};

/**
 * Kadr raqami bo'yicha kamera holati. Shotlar ketma-ket keladi (keskin kesim = yangi rakurs),
 * har biri ichida silliq harakat + juda yengil "qo'lda ushlangan" tebranish.
 */
export const cameraPoseAt = (shots: CameraShot[], frame: number, fps: number): CameraPose => {
  if (shots.length === 0) return {position: [0, 1.6, 7], target: [0, 1.1, 0]};
  const t = frame / fps;
  let start = 0;
  let idx = shots.length - 1;
  for (let i = 0; i < shots.length; i++) {
    if (t < start + shots[i].duration) {
      idx = i;
      break;
    }
    if (i < shots.length - 1) start += shots[i].duration;
  }
  const shot = shots[idx];
  const p = interpolate(t - start, [0, shot.duration], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  const pose = poseInShot(shot, p);
  // Yengil handheld drift (deterministik).
  const drift: Vec3 = [Math.sin(t * 1.3) * 0.03, Math.sin(t * 1.7 + 1) * 0.02, 0];
  return {position: [pose.position[0] + drift[0], pose.position[1] + drift[1], pose.position[2]], target: pose.target};
};

/** Shot boshlanish vaqtlari (soniya) — preview kadrlarini tanlashga qulay. */
export const shotStarts = (shots: CameraShot[]): number[] => {
  const out: number[] = [];
  let s = 0;
  for (const shot of shots) {
    out.push(s);
    s += shot.duration;
  }
  return out;
};

/**
 * Tez yozish uchun: berilgan fokus nuqtalari bo'yicha zoom/pan/orbit almashinib
 * turadigan shotlar ro'yxatini avtomatik tuzadi (har biri 1.5–2.5 s).
 */
export const autoCamera = (totalSec: number, focus: Vec3[], seed = 1): CameraShot[] => {
  const shots: CameraShot[] = [];
  let t = 0;
  let i = 0;
  const rnd = (n: number) => {
    const x = Math.sin(seed * 9301 + n * 49297) * 233280;
    return x - Math.floor(x);
  };
  while (t < totalSec - 0.01) {
    const duration = Math.min(1.5 + rnd(i) * 1.0, totalSec - t);
    const f = focus[i % focus.length];
    const side = rnd(i + 7) > 0.5 ? 1 : -1;
    const kind = i % 3;
    if (kind === 0) {
      shots.push({type: 'zoom', duration, target: f, fromDist: 5.2, toDist: 3.6, angle: side * (8 + rnd(i + 3) * 14)});
    } else if (kind === 1) {
      shots.push({type: 'orbit', duration, target: f, dist: 4.4, fromAngle: side * 25, toAngle: side * 5});
    } else {
      const g = focus[(i + 1) % focus.length];
      shots.push({type: 'pan', duration, fromTarget: f, toTarget: g, dist: 5, angle: side * 10});
    }
    t += duration;
    i++;
  }
  return shots;
};
