import type {CharacterAction, CharacterTrack, Facing, Vec3} from './types';

export interface CharacterState {
  action: CharacterAction;
  /** Joriy harakat boshlangan kadr. */
  actionStart: number;
  /** Harakat boshidagi joy (walk uchun — qayerdan). */
  position: Vec3;
  walkTo?: Vec3;
  walkFrames?: number;
  facing: Facing;
  /** Birinchi harakat popIn bo'lsa va hali vaqti kelmagan bo'lsa — false. */
  visible: boolean;
}

/** CharacterTrack + kadr → Character3D ga beriladigan holat. */
export const resolveCharacter = (track: CharacterTrack, frame: number, fps: number): CharacterState => {
  const events = [...track.timeline].sort((a, b) => a.at - b.at);
  let pos: Vec3 = [track.position[0], 0, track.position[1]];
  let facing: Facing = track.facing ?? 'right';
  const t = frame / fps;

  if (events.length === 0) return {action: 'idle', actionStart: 0, position: pos, facing, visible: true};

  const first = events[0];
  if (t < first.at) {
    return {
      action: first.action === 'popIn' ? 'popIn' : 'idle',
      actionStart: Math.round(first.at * fps),
      position: pos,
      facing: first.facing ?? facing,
      visible: first.action !== 'popIn',
    };
  }

  let current = first;
  for (let i = 0; i < events.length; i++) {
    const ev = events[i];
    if (ev.at > t) break;
    // Oldingi walk tugagan bo'lsa, personaj manzilda qoladi.
    if (i > 0) {
      const prev = events[i - 1];
      if (prev.action === 'walk' && prev.to) pos = [prev.to[0], 0, prev.to[1]];
    }
    if (ev.facing) facing = ev.facing;
    else if (ev.action === 'walk' && ev.to) facing = ev.to[0] < pos[0] ? 'left' : 'right';
    current = ev;
  }

  return {
    action: current.action,
    actionStart: Math.round(current.at * fps),
    position: pos,
    walkTo: current.action === 'walk' && current.to ? [current.to[0], 0, current.to[1]] : undefined,
    walkFrames: Math.round((current.duration ?? 1.5) * fps),
    facing,
    visible: true,
  };
};
