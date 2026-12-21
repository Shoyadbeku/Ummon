// Shot plan for "Restoran" (hard chairs, red and yellow walls), timed to voice_raw.wav (42.65 s, 30 fps).
// Word start frames (whisper): Tez 0, restorani 23, egasi 39, zaldagi 56, yumshoq 70, divanlarni 85, olib tashlab 104, o'rniga 127, qattiq 143, stullar 161, qo'ydirdi 176 |
// devorlarini 199, yorqin 219, qizil 239, sariq 263, bo'yadi 287 | Menejerlar 305, ustidan kulib 337, noqulay 373, joyda 388, o'tirgisi kelmaydi 410, hamma 449, raqobatchilarga 465, qochib 493 |
// Dizaynerlar 530, ranglar 565, ko'zni 577, charchatishini 599, ogohlantirdi 628 | Lekin 647, maqsadi 679, odamlarning 694, uzoq 715, o'tirgisi 728, kelmasligi 742 |
// Qizil 761, sariq 782, miyada 806, ochlik 819, shoshilish 850, uyg'otardi 877 | Qattiq 900, stulda 911, hech kim 930, yigirma 951, daqiqadan 965, o'tira 990 |
// Natijada 1012, mijozlar 1033, tez 1048, ovqatlanib 1062, chiqib 1080, bo'shagan 1103, stulga 1118, darhol 1131, yangisi 1145, restoran 1181, bir kunda 1201, uch barobar 1216, pul 1252, topardi 1264.
export const FPS = 30, TOTAL = 1280;
export const SHOTS = [
  { id: 'throw', a: 0, b: 55, light: 'street' },
  { id: 'sofas', a: 56, b: 126, light: 'cosy' },
  { id: 'chairs', a: 127, b: 191, light: 'cosy' },
  { id: 'paint', a: 192, b: 304, light: 'room' },
  { id: 'laugh', a: 305, b: 360, light: 'room' },
  { id: 'squirm', a: 361, b: 448, light: 'room' },
  { id: 'flee', a: 449, b: 492, light: 'street' },
  { id: 'rival', a: 493, b: 529, light: 'rival' },
  { id: 'design', a: 530, b: 576, light: 'room' },
  { id: 'eyes', a: 577, b: 616, light: 'room' },
  { id: 'warn', a: 617, b: 646, light: 'room' },
  { id: 'plan', a: 647, b: 693, light: 'dark' },
  { id: 'swapsofa', a: 694, b: 760, light: 'room' },
  { id: 'brain', a: 761, b: 899, light: 'brain' },
  { id: 'hard', a: 900, b: 1011, light: 'room' },
  { id: 'eat', a: 1012, b: 1102, light: 'room' },
  { id: 'next', a: 1103, b: 1173, light: 'room' },
  { id: 'money', a: 1174, b: 1279, light: 'room' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };


// ---------- lights ----------
export const LIGHTS = {
  street: { az: 55, el: 46, sky: '#c4d6f2', ground: '#8a8478', hemi: 1.3, sun: '#fff1dc', sunI: 2.7, fog: '#cfe0f2', fogNear: 90, fogFar: 700, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.12, vig: 0.2, shadowExt: 22, env: 0.65 },
  rival: { az: -60, el: 46, sky: '#c4d6f2', ground: '#8a8478', hemi: 1.3, sun: '#fff1dc', sunI: 2.7, fog: '#cfe0f2', fogNear: 90, fogFar: 700, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.12, vig: 0.2, shadowExt: 22, env: 0.65 },
  cosy: { az: 68, el: 52, sky: '#ffe9cc', ground: '#8a6a4c', hemi: 1.4, sun: '#ffe2b8', sunI: 2.1, fog: '#e8d8c0', fogNear: 60, fogFar: 300, skyTop: '#c8b090', skyHor: '#e8d8c0', sat: 1.02, gain: '#fff6ea', vig: 0.26, shadowExt: 11, env: 0.45, bloom: 0.05 },
  room: { az: 66, el: 50, sky: '#fff4e2', ground: '#8a5a44', hemi: 1.5, sun: '#fff0d8', sunI: 2.5, fog: '#ffe0b0', fogNear: 60, fogFar: 300, skyTop: '#ffcf80', skyHor: '#ffe0b0', sat: 1.06, vig: 0.24, shadowExt: 11, env: 0.5, bloom: 0.05 },
  dark: { az: 25, el: 30, sky: '#6a5a78', ground: '#3a2020', hemi: 0.8, sun: '#ffd9a0', sunI: 2.4, fog: '#402020', fogNear: 60, fogFar: 300, skyTop: '#402020', skyHor: '#402020', sat: 1.05, vig: 0.62, shadowExt: 11, env: 0.12, bloom: 0.05 },
  brain: { az: 75, el: 48, sky: '#fff4e2', ground: '#a0603a', hemi: 1.7, sun: '#fff4e0', sunI: 2.6, fog: '#ffe0b0', fogNear: 80, fogFar: 400, skyTop: '#ffcf80', skyHor: '#ffe0b0', sat: 1.08, vig: 0.26, shadowExt: 12, env: 0.55, bloom: 0.05 },
};
export const lightFor = (S, f) => ({ ...LIGHTS[S.light] });

// ---------- world state ----------
const TABLES = [[-1.35, -1.9], [1.35, -1.9], [-4.1, -1.9], [4.1, -1.9], [-1.35, 0.5], [1.35, 0.5], [-4.1, 0.5], [4.1, 0.5]];
const DROP = Array.from({ length: 16 }, (_, i) => 138 + ((i * 7) % 16) * 2.1), HDROP = 158;
const fall = (f, f0, n = 8, h = 5) => { const d = f - f0; if (d < 0) return 9; if (d < n) return h * (1 - (d / n) ** 2); const u = (d - n) / 7; return u < 1 ? 0.28 * 4 * u * (1 - u) : 0; };
// thrown sofas: launch frame, flight length, from the restaurant door to the landing spot
export const THROWS = [{ f0: -13, n: 24, to: [100.75, 0.12, 5.5], h: 2.9, spin: 0.0, yaw: -0.25 }, { f0: 13, n: 20, to: [98.5, 0.12, 4.2], h: 2.8, spin: -Math.PI * 2, yaw: 0.45 }, { f0: 33, n: 26, to: [100.1, 2.6, 13.5], h: 2.2, spin: 1.2, yaw: 0.3 }];
const sofaFly = (f, T) => { const d = f - T.f0; if (d < 0) return null; const t = Math.min(1, d / T.n), from = [100, 0.9, -0.6];
  const p = [lerp(from[0], T.to[0], t), lerp(from[1], T.to[1], t) + T.h * 4 * t * (1 - t) * 0.6, lerp(from[2], T.to[2], t)], a = d - T.n;
  return { p, r: [t < 1 ? -0.35 * Math.sin(t * Math.PI) : 0, T.yaw * t, t < 1 ? T.spin * t + (T.spin ? 0 : 0.28 * Math.sin(t * 5)) : 0], q: a >= 0 && a < 9 ? 0.16 * Math.sin((1 - a / 9) * Math.PI) * (1 - a / 9) : 0 }; };
const OWNX = (f) => lerp(-2.55, 3.6, smooth(ramp(f, 236, 262)));
export const PASTE = 728;
const SW = [[1103, 'A', 1112], [1116, 'B', 1133], [1137, 'C', 1149], [1152, 'D', 1163], [1166, 'E', 1190]]; // who takes the chair: arrive, leave
export const worldAt = (f) => {
  const S = shotAt(f), W = { set: 'room', red: 1, yel: 1, yelS: 1, tables: true, chairs: () => 0, meal: 1, min: 610 + f * 0.05 };
  switch (S.id) {
    case 'throw': case 'flee': case 'rival': W.set = 'ext'; W.rival = S.id === 'rival'; if (S.id === 'throw') W.thrown = THROWS.map((t) => sofaFly(f, t)); return W;
    case 'brain': { W.set = 'brain'; const beat = Math.max(0, Math.sin((f - 806) * (f > 850 ? 0.75 : 0.42))) ** 6 * 0.09 * ramp(f, 800, 812);
      W.brain = { y: 2.15 + 0.06 * Math.sin(f * 0.09), yaw: 0.35 * Math.sin((f - 761) * 0.05), s: (0.35 + 0.65 * back(ramp(f, 764, 786), 1.5)) * (1 + beat), food: ramp(f, 815, 835), time: ramp(f, 848, 864), spin: (f - 815) * 0.035 + Math.max(0, f - 850) ** 1.5 * 0.0016 }; return W; }
    case 'sofas': { W.red = W.yel = W.yelS = 0; W.sofas = true; W.tables = false; W.chairs = null; const u = smooth(ramp(f, 103, 110)), g = Math.max(0, f - 108); W.sofaA = { p: [g * 0.105, 0.55 * u + 0.04 * Math.abs(Math.sin(f * 0.45)) * u, 1.4], r: 0.03 * Math.sin(f * 0.45) * u }; break; }
    case 'chairs': W.red = W.yel = W.yelS = 0; W.meal = 0; W.chairs = (i) => fall(f, DROP[i]); { const y = fall(f, HDROP, 9, 6); W.hero = y < 7 ? { p: [0.0, y, 2.2], r: y > 0.3 ? 0.35 * Math.min(1, y / 4) : 0 } : null; } break;
    case 'paint': W.red = ramp(f, 236, 262) ** 1; W.red = smooth(W.red); W.yel = smooth(ramp(f, 262, 284)); W.yelS = smooth(ramp(f, 262, 284)); W.meal = 0; W.chairs = null; W.tables = false; W.desk = false; W.kit = true;
      if (f < 262) { const x = OWNX(f), up = f < 236 ? 0.45 * Math.abs(Math.sin(f * 0.12)) * 0.3 : 0.38 * Math.sin((f - 236) * 0.9); W.roller = { p: [x + 0.32, 1.62 + up, -4.55], r: -0.12 + 0.1 * Math.sin(f * 0.5) }; }
      { const z = lerp(-4.2, 3.4, smooth(ramp(f, 262, 284))); if (f >= 255 && f < 288) W.rollerY = { p: [6.7, 1.5 + 0.4 * Math.sin(f * 0.9), z], r: 0, yaw: -Math.PI / 2 }; }
      break;
    case 'squirm': W.hero = { p: [0, 0, 2.2], r: 0.05 * Math.sin(f * 0.55) * ramp(f, 372, 390) }; break;
    case 'plan': W.clock = true; break;
    case 'swapsofa': { const t = ramp(f, PASTE, PASTE + 7); if (t < 1) W.hsofa = { p: [t * 6 * t, t * 2.5, 2.1], r: -t * 1.2 }; if (f >= PASTE + 2) W.hero = { p: [0, fall(f, PASTE + 2, 6, 4), 2.2] }; W.min = 610 + Math.max(0, f - 700) * 0.4; break; }
    case 'hard': { const wob = 0.045 * Math.sin(f * 0.7) * ramp(f, 935, 975); W.hero = { p: [0, 0, 2.2], r: wob + (f > 985 ? 1.35 * back(ramp(f, 985, 996), 0.6) * 1 : 0) }; if (f > 985) W.hero.p = [-0.45 * ramp(f, 985, 996), 0.02, 2.0]; W.min = 600 + 21 * smooth(ramp(f, 912, 984)); break; }
    case 'eat': W.meal = 1 - 0.95 * ramp(f, 1030, 1078); W.min = 630 + (f - 1012) * 0.2; break;
    case 'next': W.hero = { p: [0, 0, 2.2], r: 0.05 * Math.sin(f * 1.1) * (SW.some(([a]) => f >= a && f < a + 6) ? 1 : 0) }; W.min = 640 + (f - 1103) * 2.2; break;
    case 'money': W.min = 700 + (f - 1174) * 6; W.cash = { rain: 1244, pile: (p, i) => ramp(f, [1181, 1216, 1230][p] + i * [3.2, 1.5, 1.5][p], [1181, 1216, 1230][p] + i * [3.2, 1.5, 1.5][p] + 6) }; W.meal = 1; break;
  }
  return W;
};

// ---------- cameras ----------
const CAMS = {
  throw: [{ f: 0, pos: [101.2, 1.1, 10.2], look: [100.25, 2.3, 1], fov: 52, roll: -4 }, { f: 34, pos: [100.7, 1.6, 11.6], look: [100.0, 1.9, 1], fov: 46, roll: 0 }, { f: 55, pos: [100.7, 1.5, 11.0], look: [100.0, 2.2, 1], fov: 45, roll: 2 }],
  sofas: [{ f: 56, pos: [0.4, 1.35, 5.6], look: [0.0, 1.0, 1.0], fov: 41 }, { f: 98, pos: [0.2, 1.7, 7.6], look: [0, 1.2, 0], fov: 49 }, { f: 126, pos: [0.4, 1.7, 7.8], look: [0.6, 1.2, 0], fov: 51 }],
  chairs: [{ f: 127, pos: [-0.9, 2.3, 7.6], look: [0, 1.25, 0], fov: 46 }, { f: 160, pos: [-0.6, 1.7, 7.0], look: [0, 1.15, 1], fov: 43 }, { f: 191, pos: [-0.35, 1.35, 6.0], look: [0.3, 1.05, 2], fov: 42 }],
  paint: [{ f: 192, pos: [-1.6, 1.5, 0.7], look: [-1.8, 1.35, -4.2], fov: 42 }, { f: 236, pos: [-1.5, 1.6, 0.4], look: [-1.8, 1.45, -4.2], fov: 42 }, { f: 260, pos: [0.2, 1.8, 2.6], look: [2.6, 1.75, -4.4], fov: 46 }, { f: 280, pos: [-0.9, 1.9, 3.8], look: [3.8, 1.7, -3.4], fov: 50 }, { f: 304, pos: [-0.6, 1.8, 3.2], look: [3.4, 1.55, -3.4], fov: 46 }],
  laugh: [{ f: 305, pos: [0.4, 1.45, 6.1], look: [0, 1.3, 1.0], fov: 44 }, { f: 360, pos: [-0.15, 1.4, 5.5], look: [0, 1.35, 1.0], fov: 42 }],
  squirm: [{ f: 361, pos: [0.9, 1.3, 6.2], look: [0, 0.95, 2.2], fov: 42 }, { f: 410, pos: [0.2, 1.15, 5.3], look: [0, 0.95, 2.2], fov: 40 }, { f: 448, pos: [-0.4, 1.2, 5.0], look: [0, 1.0, 2.2], fov: 40 }],
  flee: [{ f: 449, pos: [101.8, 1.7, 15.6], look: [100, 1.9, 0], fov: 46 }, { f: 492, pos: [100.8, 1.5, 14.4], look: [100, 1.9, 0], fov: 44, roll: 2 }],
  rival: [{ f: 493, pos: [98.9, 1.8, 8.4], look: [100, 2.0, 19], fov: 46 }, { f: 529, pos: [99.5, 1.7, 9.6], look: [100.1, 1.9, 19], fov: 43 }],
  design: [{ f: 530, pos: [-0.5, 1.45, 6.2], look: [0, 1.35, 1.0], fov: 42 }, { f: 576, pos: [0.1, 1.45, 5.7], look: [0, 1.35, 1.0], fov: 41 }],
  eyes: [{ f: 577, pos: [0.1, 1.45, 4.6], look: [0, 1.4, 2.0], fov: 34 }, { f: 616, pos: [0.0, 1.45, 3.7], look: [0, 1.45, 2.0], fov: 30 }],
  warn: [{ f: 617, pos: [0.4, 1.45, 5.9], look: [0, 1.35, 1.0], fov: 42 }, { f: 646, pos: [0.15, 1.4, 5.4], look: [0, 1.35, 1.0], fov: 41 }],
  plan: [{ f: 647, pos: [0.5, 1.35, 4.4], look: [0, 1.4, 1.0], fov: 40 }, { f: 693, pos: [0.05, 1.4, 3.0], look: [0, 1.5, 1.0], fov: 36 }],
  swapsofa: [{ f: 694, pos: [-0.5, 1.3, 6.8], look: [0, 1.1, 2.0], fov: 42 }, { f: 726, pos: [-0.2, 1.25, 6.3], look: [0, 1.1, 2.0], fov: 41 }, { f: 760, pos: [0.1, 1.2, 5.6], look: [0, 1.05, 2.0], fov: 40 }],
  brain: [{ f: 761, pos: [-100, 1.0, 6.6], look: [-100, 2.1, -1], fov: 46 }, { f: 819, pos: [-99.6, 1.4, 6.8], look: [-100, 1.95, -1], fov: 46 }, { f: 860, pos: [-100.5, 1.3, 7.0], look: [-100, 1.9, -1], fov: 46 }, { f: 899, pos: [-100, 1.3, 6.0], look: [-100, 1.95, -1], fov: 46 }],
  hard: [{ f: 900, pos: [0.0, 0.85, 5.5], look: [0, 0.98, 2.2], fov: 41 }, { f: 930, pos: [0.4, 1.35, 6.6], look: [0, 1.4, 1.6], fov: 42 }, { f: 984, pos: [0.0, 1.35, 6.2], look: [0, 1.45, 1.6], fov: 42 }, { f: 1011, pos: [0.0, 1.35, 6.2], look: [0, 1.5, 1.6], fov: 42 }],
  eat: [{ f: 1012, pos: [-1.0, 1.35, 3.6], look: [-1.3, 1.02, 0.3], fov: 42 }, { f: 1058, pos: [1.0, 1.35, 3.9], look: [1.1, 1.05, 0.2], fov: 43 }, { f: 1102, pos: [0.2, 1.6, 5.8], look: [0.3, 1.15, 0], fov: 46 }],
  next: [{ f: 1103, pos: [0.35, 1.3, 5.9], look: [0, 1.2, 2.0], fov: 43 }, { f: 1173, pos: [-0.25, 1.25, 5.5], look: [0, 1.2, 2.0], fov: 43 }],
  money: [{ f: 1174, pos: [0.5, 1.4, 1.3], look: [0, 1.15, -3.4], fov: 42 }, { f: 1216, pos: [0.1, 1.45, 2.0], look: [0, 1.3, -3.0], fov: 44 }, { f: 1240, pos: [0.0, 1.5, 3.4], look: [0, 1.5, -3.0], fov: 47 }, { f: 1279, pos: [-0.15, 1.6, 3.1], look: [0, 1.6, -3.0], fov: 46 }],
};
const KICKS = [{ f: 11, a: 0.05 }, { f: 33, a: 0.04 }, { f: 167, a: 0.05 }, { f: 736, a: 0.05 }, { f: 987, a: 0.03 }, ...DROP.filter((_, i) => i % 3 === 0).map((f) => ({ f: Math.round(f + 8), a: 0.02 }))];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => {
  const S = shotAt(f), c = keyed(CAMS[S.id], f);
  // hand-held life, so no shot is ever frozen
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.071), c.pos[1] + 0.01 * Math.sin(f * 0.093 + 1), c.pos[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 7) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7); c.look = [c.look[0] + s * 0.4, c.look[1] + s * 1.6, c.look[2]]; c.roll = (c.roll || 0) + s * 16; } }
  const fl = (a, n, k) => (f >= a && f < a + n ? k * (1 - (f - a) / n) : 0);
  c.flash = Math.max(fl(449, 3, 0.2), fl(761, 5, 0.55), fl(900, 3, 0.25), fl(PASTE + 1, 4, 0.35), fl(1174, 3, 0.2));
  c.shadowAt = S.id === 'throw' || S.id === 'flee' ? [100, 0, 5] : S.id === 'rival' ? [100, 0, 17] : S.id === 'brain' ? [-100, 1, 0] : [0, 0, 0];
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const FOC = { sofas: [0, 1, 1.6], chairs: [0, 0.7, 2.2], squirm: [0, 1, 2.3], eyes: [0, 1.4, 2], plan: [0, 1.4, 1], swapsofa: [0, 1, 2.2], laugh: [0, 1.3, 1], design: [0, 1.3, 1], warn: [0, 1.3, 1], next: [0, 1, 2.3], rival: [100, 1, 16.5], flee: [100, 1, 8] };
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f), p = FOC[S.id]; return p ? { focus: dist(C.pos, p), cinf: S.id === 'plan' || S.id === 'eyes' ? 14 : 8 } : { focus: 10, cinf: 0 }; };

// ---------- the cast (Ricks-style, our own designs) ----------
const CAST = {
  boss: { outfit: 'suit', top: '#167a78', shirt: '#ffffff', tie: '#ffbe0a', hairStyle: 'bald', hair: '#4a3022', moustache: true },
  work: { outfit: 'overalls', top: '#f1efe8', hat: 'cap', hatCol: '#2f6fb0' },
  man1: { outfit: 'suit', top: '#2b3350', tie: '#8c2f3a', hairStyle: 'hair', hair: '#2b211c', glasses: 'round' },
  man2: { outfit: 'suit', top: '#6a6f7a', tie: '#2f5fa8', hairStyle: 'curly', hair: '#6b4226' },
  man3: { outfit: 'suit', top: '#5a3f6b', tie: '#e0a63a', hairStyle: 'bun', hair: '#1e1714' },
  des1: { outfit: 'tee', top: '#22242c', hat: 'flatcap', hatCol: '#3f6f5a', glasses: 'round', goatee: '#3a2a22' },
  des2: { outfit: 'dress', top: '#3f86b8', hairStyle: 'bun', hair: '#a8552e', glasses: 'round' },
  c1: { outfit: 'hoodie', top: '#3f8f6f', hairStyle: 'hair', hair: '#5a3b2a' },
  c2: { outfit: 'dress', top: '#7a5fb0', hairStyle: 'pigtails', hair: '#8a4a26' },
  c3: { outfit: 'tee', top: '#4f7fb8', hat: 'beanie', hatCol: '#2f8f86' },
  c4: { outfit: 'tee', top: '#7fae4a', hairStyle: 'hair', hair: '#d9a441' },
  c5: { outfit: 'hoodie', top: '#e8eef4', hairStyle: 'curly', hair: '#1e1714' },
  c6: { outfit: 'suit', top: '#3a5a3a', tie: '#c9b26a', hat: 'fedora' },
  rival: { outfit: 'apron', top: '#5a78c8', hat: 'cap', hatCol: '#5a78c8', moustache: true },
};
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
// sitting cards: the origin is the seat, so the card is drawn higher (feet land on the ground line)
const K = (T, who, opts, pos, extra = {}) => {
  const o = CAST[who], s = extra.cs ?? 1.25, y0 = opts.pose === 'sit' ? 762 : 975;
  return { key: who + JSON.stringify(opts) + s, draw: (p) => { const g = p.g; g.save(); g.translate(300, y0); g.scale(s, s); T.rick(g, o, opts); g.restore(); },
    x: pos[0], y: pos[1], z: pos[2], ground: extra.ground ?? pos[1], ...extra };
};
const talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);

// ---------- Mixamo motions (Linzhan/Mixamo-Animations-Characters, motions only) driving our 2D cards ----------
const MOC = await (await fetch('mocap.json')).json();
const MJ = MOC.Talking.joints, mj = (n) => MJ.indexOf(n);
const r1 = (v) => Math.round(v * 10) / 10;
const mo = (clip, t, o = {}) => {
  const c = MOC[clip], n = c.frames.length - 1; let x = Math.max(0, t) * (o.speed || 1);
  x = o.once ? Math.min(x, n) : x % n;
  const i = Math.min(n - 1, Math.floor(x)), u = x - i, A = c.frames[i], B = c.frames[i + 1];
  const P = (j) => { const k = mj(j); return [0, 1, 2].map((d) => A[k][d] + (B[k][d] - A[k][d]) * u); };
  const F0 = c.frames[0], len = (a, b) => Math.hypot(F0[mj(a)][0] - F0[mj(b)][0], F0[mj(a)][1] - F0[mj(b)][1], F0[mj(a)][2] - F0[mj(b)][2]);
  const amp = o.amp ?? 1.35;
  const v2 = (a, b, k) => [r1((b[0] - a[0]) * k * amp), r1(-(b[1] - a[1]) * k)];
  const chest = P('Spine2'), out = {};
  for (const [side, pre] of [['L', 'Right'], ['R', 'Left']]) {
    if (o.arms === false || o['no' + side]) continue;
    const kA = 72 / len(pre + 'Arm', pre + 'ForeArm'), sh = P(pre + 'Arm'), el = P(pre + 'ForeArm'), hd = P(pre + 'Hand');
    out[side] = { mo: [v2(sh, el, kA), v2(el, hd, kA)], front: hd[2] - chest[2] > 8 };
  }
  const hips = P('Hips'), kL = 128 / len('LeftUpLeg', 'LeftLeg');
  const legs = o.legs === false ? null : ['Right', 'Left'].map((pre) => { const h = P(pre + 'UpLeg'), k = P(pre + 'Leg'), f = P(pre + 'Foot'); return [v2(h, k, kL), v2(k, f, kL)]; });
  const rest = o.rest ?? 97, rx = Math.max(-30, Math.min(30, (hips[0] - F0[0][0]) * 2.6));
  const nk = P('Neck'), hd = P('Head'), lean = Math.atan2(chest[0] - hips[0], chest[1] - hips[1]) * 57.3;
  out.mo = { root: [r1(rx), r1(o.legs === false ? 0 : -(hips[1] - rest) * 3.0)], lean: r1(Math.max(-9, Math.min(9, lean * 0.5))), legs };
  out.headTilt = r1((Math.atan2(hd[0] - nk[0], hd[1] - nk[1]) * 57.3) * 0.8);
  return out;
};

const tilt = (f, k, a) => r1(a * Math.sin(f * k));
const SIT = { pose: 'sit' }, CHAIR = { pose: 'sit', chair: 1 };
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], tint = S.light === 'dark' ? '#f4e4d2' : S.light === 'cosy' ? '#fff4e4' : '#ffffff';
  const seed = { boss: 3, c1: 5, c2: 8, c3: 11, c4: 14, c5: 17, c6: 2 };
  const A = (who, opts, pos, extra = {}) => out.push(K(T, who, { blink: blinkAt(f, seed[who] || who.length * 7), ...opts }, pos, { tint, ...extra }));
  const mouthful = (f, ph, n = 5) => { const m = Math.floor((f + ph) / n) % 2; return { L: m ? 'mouth' : 'hold', R: m ? 'mouth' : 'hold', propR: 'burger', talk: m ? 0 : Math.floor(f / 2) % 2 }; };
  switch (S.id) {
    case 'throw': {
      const s0 = sofaFly(f, THROWS[0]), land = f >= 11;
      A('c1', { ...SIT, expr: land ? 'nervous' : 'shock', L: land ? 'hold' : 'up', R: land ? 'hold' : 'up', propR: 'burger', look: 0.2, headTilt: tilt(f, 0.4, land ? 2 : 8) }, [s0.p[0], s0.p[1] + 0.03 + (land && f < 19 ? 0.35 * Math.sin((f - 11) / 8 * Math.PI) : 0), s0.p[2] + 0.42], { roll: s0.r[2] * 0.8, blob: land, ground: 0.12, order: 3 });
      const push = [0, 13, 33].map((k) => ramp(f, k - 5, k + 2) - ramp(f, k + 4, k + 12)).reduce((a, b) => Math.max(a, b), 0);
      A('boss', { expr: f < 34 ? 'angry' : 'smugsmile', ...mo('Kicking', 14 + (f % 20) * 1.6, { arms: false }), L: { a: 'holdUp', b: 'point', t: q(push) }, R: { a: 'hip', b: 'point', t: q(push) }, talk: talk(f, 0, 30) }, [99.9, 0.55, 1.75], { ground: 0.5 });
      A('c2', { expr: 'shock', ...mo('Surprised', f + 14), look: 0.6 }, [97.9, 0.12, 2.9]);
      A('c6', { expr: 'shock', ...mo('Surprised', f + 30), look: -0.6 }, [102.3, 0.12, 2.7]);
      break;
    }
    case 'sofas': {
      const s = worldAt(f).sofaA, up = f > 106;
      A('c1', { ...SIT, expr: up ? 'shock' : 'sleepy', L: up ? 'up' : 'hang', R: up ? 'up' : 'hold', propR: up ? null : 'coffee', headTilt: up ? tilt(f, 0.6, 7) : 14 + tilt(f, 0.08, 3) }, [s.p[0] - 0.42, s.p[1] + 0.03, 1.86], { roll: s.r, blob: !up });
      if (!up) A('c2', { ...SIT, expr: 'smugsmile', L: 'hold', R: 'hang', propL: 'phone', headTilt: -9 + tilt(f, 0.09, 2) }, [s.p[0] + 0.42, 0.03, 1.84]);
      else A('c2', { ...SIT, expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 0.55, 8) }, [s.p[0] + 0.42, s.p[1] + 0.03, 1.84], { roll: s.r, blob: false });
      A('c3', { ...SIT, expr: 'sleepy', L: 'hang', R: 'hang', headTilt: -13 + tilt(f, 0.07, 3) }, [-1.8, 0.03, -0.62]); A('c5', { ...SIT, expr: 'beam', L: 'hold', R: 'hang', propL: 'coffee', headTilt: 6 }, [1.75, 0.03, -0.62]);
      if (f > 90) { const e = smooth(ramp(f, 90, 104)); A('boss', { expr: 'angry', ...mo('Walking', (f - 90) * 1.6, { arms: false }), L: 'hold', R: f > 103 ? 'up' : 'point', talk: talk(f, 92, 126) }, [s.p[0] + lerp(-2.6, -1.28, e), 0, 1.2]);
        A('work', { expr: 'stern', ...mo('Walking', (f - 82) * 1.6, { arms: false }), L: f > 103 ? 'up' : 'holdUp', R: 'hold' }, [s.p[0] + lerp(2.8, 1.3, e), 0, 1.2]); }
      break;
    }
    case 'chairs': {
      A('boss', { expr: f < 160 ? 'sly' : 'grin', ...(f < 176 ? mo('Pointing', f - 127, { speed: 1.4 }) : mo('Standing_Thumbs_Up', f - 164)), look: f < 160 ? 0.5 : 0, talk: talk(f, 130, 158) }, [0.72, 0, 1.45]);
      break;
    }
    case 'paint': {
      const run = f >= 236 && f < 262, x = OWNX(f);
      if (f < 262) A('boss', { expr: f < 236 ? 'sly' : 'grin', ...mo(run ? 'Fast_Run' : 'Happy_Idle', f - 192, { arms: false, speed: run ? 1.4 : 1 }), L: 'hip', R: { a: 'holdUp', b: 'up', t: q(f < 236 ? 0.8 : 1) }, look: 0.4 }, [x, 0, -4.25]);
      else A('boss', { expr: f < 286 ? 'grin' : 'laugh', ...(f < 286 ? mo('Cheering', f - 262) : mo('Laughing', f - 286)), look: 0.3 }, [3.3, 0, -3.1]);
      A('work', { expr: f < 236 ? 'think' : f < 262 ? 'shock' : 'beam', ...(f < 236 ? mo('Thinking', f - 192) : f < 262 ? mo('Surprised', f - 230) : mo('Standing_Clap', f - 262)), look: f < 236 ? -0.5 : 0.5 }, f < 250 ? [-1.25, 0, -3.9] : [4.0, 0, -2.2]);
      break;
    }
    case 'laugh': {
      const L = (w, off, p, e, l) => A(w, { expr: e, ...mo('Laughing', (f - 305) * 1.1 + off), look: l, talk: talk(f + off, 305, 360) }, p);
      L('man1', 0, [-0.5, 0, 1.6], 'laugh', 0.4); L('man3', 90, [0.52, 0, 1.6], 'laugh', -0.4);
      A('man2', { expr: 'laugh', ...mo('Pointing', f - 305, { speed: 1.3 }), look: 0.2, headTilt: tilt(f, 0.5, 5) }, [0.0, 0, 0.6]);
      break;
    }
    case 'squirm': {
      const w = ramp(f, 370, 390), up = f > 432;
      A('c4', { ...CHAIR, kick: r1(w * Math.sin(f * 0.55)), expr: f < 374 ? 'smile' : f < 410 ? 'nervous' : 'angry', L: w && Math.floor(f / 8) % 2 ? 'hip' : 'hang', R: f > 410 ? { a: 'wave', b: 'up', t: q(0.5 + 0.5 * Math.sin(f * 0.7), 1) } : Math.floor(f / 8) % 2 ? 'hang' : 'hip', headTilt: tilt(f, 0.55, 9 * w), look: 0.5 * Math.sin(f * 0.2), talk: talk(f, 412, 448) }, [0.09 * w * Math.sin(f * 0.55), 0.05 + 0.05 * w * Math.abs(Math.sin(f * 0.55)), 2.55], { roll: -0.09 * w * Math.sin(f * 0.55), ground: 0, order: 4 });
      A('man1', { expr: 'sly', ...mo('Talking', f - 361), look: 0.5, talk: talk(f, 361, 400) }, [-0.78, 0, 0.7]); A('man3', { expr: f < 410 ? 'smirk' : 'laugh', ...mo(f < 410 ? 'Shrugging' : 'Laughing', f - 361), look: -0.5 }, [0.8, 0, 0.6]);
      break;
    }
    case 'flee': {
      [['c1', -0.9, 0], ['c2', 0.75, 5], ['c3', -0.1, 10], ['c5', 1.5, 15], ['c6', -1.7, 17], ['c4', 0.4, 22]].forEach(([w, x, d], i) => { const t = f - 449 - d + 12, z = 1.6 + Math.max(0, t) * 0.27; if (z > 13.4) return;
        A(w, { expr: ['shock', 'nervous', 'laugh', 'shock', 'nervous', 'shock'][i], ...mo(i % 2 ? 'Goofy_Running' : 'Fast_Run', f * 1.25 + i * 7), look: 0.2 * (i % 3 - 1) }, [100 + x * (1 + z * 0.03) * 0.8, z < 6.9 ? 0.12 : 0, z]); });
      A('boss', { expr: 'smirk', ...mo('Shrugging', (f - 449) * 0.9), look: 0.2 }, [100, 0.5, 1.7]);
      break;
    }
    case 'rival': {
      A('rival', { expr: 'laugh', ...mo('Cheering', (f - 493) * 1.2), look: 0.2, talk: talk(f, 493, 529) }, [100.15, 0.12, 17.6]);
      A('c1', { ...SIT, expr: 'beam', L: 'up', R: 'hold', propR: 'burger', headTilt: tilt(f, 0.2, 5) }, [98.3, 0.15, 16.1]); A('c2', { ...SIT, expr: 'smugsmile', L: 'hold', propL: 'coffee', headTilt: tilt(f, 0.17, 5) }, [102.0, 0.15, 16.1]);
      [['c3', -3.4, 0], ['c5', 3.6, 6], ['c6', -4.6, 9]].forEach(([w, x, d], i) => { const t = smooth(ramp(f, 490 + d, 516 + d)); A(w, { expr: 'grin', ...mo('Goofy_Running', f * 1.3 + i * 9), look: x < 0 ? -0.6 : 0.6 }, [100 + lerp(x, [-0.55, 0.65, -1.2][i], t), 0.12, lerp(13.8, 15.6 + i * 0.3, t)]); });
      break;
    }
    case 'design': case 'warn': {
      const w = S.id === 'warn';
      A('des1', { expr: w ? 'angry' : 'stern', ...mo(w ? 'Hands_Forward_Gesture' : 'Talking', (f - 530) * (w ? 1.2 : 1), { noR: true }), R: 'holdUp', propR: 'swatch', look: 0.4, talk: talk(f, 532, 560) }, [-0.5, 0, 1.7]);
      A('des2', { expr: w ? 'nervous' : 'think', ...mo(w ? 'Talking_2' : 'Thinking', f - 530), look: -0.4, talk: w ? talk(f, 617, 646) : 0 }, [0.52, 0, 1.65]);
      if (w) A('boss', { expr: 'bored', ...mo('Shrugging', f - 612), look: 0 }, [0.05, 0, 0.8]);
      break;
    }
    case 'eyes': {
      A('c5', { expr: 'stern', L: { a: 'hang', b: 'mouth', t: 0 }, R: 'hang', over: ['tired', 0, -14, 1 + (Math.floor(f / 6) % 2) * 0.05], headTilt: tilt(f, 0.35, 5), noBrows: 1 }, [0, 0, 2.0]);
      break;
    }
    case 'plan': {
      A('boss', { expr: f < 668 ? 'sly' : 'smirk', L: Math.floor(f / 5) % 2 ? 'hold' : 'cross', R: f > 679 ? { a: 'hold', b: 'chin', t: q(ramp(f, 679, 686)) } : 'hold', headTilt: tilt(f, 0.1, 4), look: 0.4 * Math.sin((f - 647) * 0.08), talk: talk(f, 650, 676) }, [0, 0, 1.0]);
      break;
    }
    case 'swapsofa': {
      const on = f < PASTE, d = f - PASTE, y = on ? 0.03 : Math.max(0, d < 5 ? 0.35 * (d / 5) : d < 9 ? 0.35 * (1 - (d - 5) / 4) : d < 15 ? 0.12 * Math.sin((d - 9) / 6 * Math.PI) : 0);
      A('c3', { ...CHAIR, expr: on ? 'smugsmile' : f < 744 ? 'shock' : 'nervous', L: on ? 'hang' : 'up', R: on ? 'hold' : 'up', propR: on ? 'coffee' : null, headTilt: on ? 10 + tilt(f, 0.08, 3) : tilt(f, 0.8, 7) }, [0, y + 0.03, on ? 2.68 : 2.57], { order: 4, ground: 0 });
      A('boss', { expr: on ? 'sly' : 'laugh', ...(f < PASTE - 4 ? mo('Walking', f - 694, { arms: false }) : mo('Laughing', f - PASTE + 4, { arms: false })), L: f > PASTE - 6 && f < PASTE + 12 ? 'point' : 'hip', R: 'hip', look: -0.6, talk: talk(f, 698, 722) }, [lerp(2.1, 1.05, smooth(ramp(f, 694, 716))), 0, 1.55]);
      break;
    }
    case 'brain': {
      const hung = f >= 819, rush = f >= 850;
      A('c1', { expr: rush ? 'nervous' : hung ? 'laugh' : 'shock', ...(rush ? mo('Fast_Run', (f - 850) * 1.5) : hung ? mo('Excited', f - 819) : mo('Looking_Around', f - 761)), look: 0 }, [-100, 0, 1.4], { s: 0.86 });
      break;
    }
    case 'hard': {
      const w = ramp(f, 930, 975), out1 = f >= 985;
      if (!out1) A('c6', { ...CHAIR, kick: r1(w * Math.sin(f * 0.7)), expr: f < 930 ? 'smile' : f < 955 ? 'bored' : f < 970 ? 'nervous' : 'angry', L: Math.floor(f / (w > 0.5 ? 5 : 9)) % 2 && w > 0.1 ? 'hip' : 'hold', R: Math.floor(f / (w > 0.5 ? 5 : 9)) % 2 || w <= 0.1 ? 'hold' : 'hip', headTilt: tilt(f, 0.7, 9 * w), look: 0.5 * Math.sin(f * 0.15) }, [0.08 * w * Math.sin(f * 0.7), 0.05 + 0.06 * w * Math.abs(Math.sin(f * 0.7)), 2.55], { roll: -0.08 * w * Math.sin(f * 0.7), ground: 0, order: 4 });
      else { const t = ramp(f, 985, 1000); A('c6', { expr: 'shock', ...mo('Fast_Run', f * 1.2, { arms: false }), L: 'hip', R: 'hip', headTilt: tilt(f, 0.9, 8) }, [0.7 * smooth(ramp(f, 996, 1013)) * 1.6, 0.85 * 4 * t * (1 - t), 2.6], { ground: 0, order: 4 }); }
      break;
    }
    case 'eat': {
      const who = [['c2', 0, 0], ['c5', 1, 1], ['c4', 2, 2], ['c1', 3, 3], ['c6', 8, 4], ['c3', 9, 1], ['c4', 10, 3], ['c2', 11, 2]];
      who.forEach(([w, slot, ph], i) => { const ti = Math.floor(slot / 2), sd = slot % 2 ? 1 : -1; const [tx, tz] = TABLES[ti]; const go = 1070 + ((i * 5) % 8) * 3, x = tx + sd * 0.5, z = tz - 0.21;
        if (f < go) A(w, { ...CHAIR, expr: ['grin', 'beam', 'nervous', 'grin'][i % 4], ...mouthful(f, ph * 2, f < 1048 ? 5 : 3), headTilt: tilt(f + ph * 9, 0.6, 5) }, [x, 0.05, z], { ground: 0 });
        else { const d = f - go, xx = x + (tx < 0 ? -1 : 1) * d * 0.10; if (Math.abs(xx) < 5) A(w, { expr: 'beam', ...mo('Fast_Run', f * 1.3 + i * 5), look: tx < 0 ? -0.5 : 0.5 }, [xx, 0, z + Math.min(0.0, d * 0.0)]); } });
      break;
    }
    case 'next': {
      SW.forEach(([a, k, b], i) => { const w = { A: 'c1', B: 'c2', C: 'c3', D: 'c5', E: 'c4' }[k]; const first = i === 0;
        if (f < a - 11 && !first) return; if (f > b + 14) return;
        if (f < a && !first) { const t = ramp(f, a - 11, a); A(w, { expr: 'grin', ...mo('Fast_Run', f * 1.4 + i * 6), look: -0.6 }, [lerp(2.4, 0.1, easeOut(t)), 0.25 * Math.sin(t * Math.PI), 2.7], { ground: 0, order: 5 }); }
        else if (f < b) A(w, { ...CHAIR, expr: f - a < 6 ? 'grin' : 'beam', ...mouthful(f, i, 3), headTilt: tilt(f, 0.7, 5) }, [0, 0.05 + (f - a < 5 ? 0.1 * Math.sin((f - a) / 5 * Math.PI) : 0), 2.55], { ground: 0, order: 4 });
        else { const t = ramp(f, b, b + 14); A(w, { expr: 'beam', ...mo('Fast_Run', f * 1.4 + i * 6), look: -0.6 }, [lerp(0, -2.7, t), 0.2 * Math.sin(Math.min(1, t * 2) * Math.PI), 2.35], { ground: 0, order: 4 }); } });
      A('boss', { expr: 'smugsmile', ...mo('Pointing', (f - 1103) * 1.5), look: -0.2 }, [0.85, 0, 0.55]);
      break;
    }
    case 'money': {
      const three = f >= 1216;
      if (three) { const t = ramp(f, 1216, 1228); A('boss', { expr: 'laugh', ...mo('Cheering', (f - 1216) * 1.1, { arms: false }), L: { a: 'wave', b: 'up', t: q(0.5 + 0.5 * Math.sin(f * 0.5), 1) }, R: { a: 'up', b: 'wave', t: q(0.5 + 0.5 * Math.sin(f * 0.5), 1) }, propL: 'cash', propR: 'cash', talk: talk(f, 1240, 1279) }, [0, lerp(0.42, 1.0, t) + 1.6 * t * (1 - t), lerp(-4.3, -2.2, t)], { blob: false, order: 4 }); }
      else A('boss', { expr: three ? 'laugh' : 'grin', ...(three ? mo('Cheering', (f - 1216) * 1.1) : mo('Standing_Clap', f - 1174)), talk: talk(f, 1216, 1279) }, [0, 0.42, -4.35], { ground: 0 });
      [['man1', 0.45, 1.05], ['man3', 0.45, -1.1]].forEach(([w, , x], i) => { if (f >= 1222) A(w, { expr: 'shock', ...mo('Surprised', f - 1222 + i * 9), look: x > 0 ? -0.6 : 0.6 }, [x * lerp(2.2, 0.98, smooth(ramp(f, 1222, 1238))), 0, -1.6]); });
      break;
    }
  }
  return out;
};

// ---------- 2D effects ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 6, ...extra });
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  const dust = (p, t) => { const g = p.g; for (let i = 0; i < 9; i++) { const u = (i - 4) / 4, x = 300 + u * (90 + 190 * easeOut(t)), r = (46 + 26 * ((i * 7) % 3)) * (0.6 + 0.7 * t), y = 960 - r * 0.55 - 60 * t * ((i * 5) % 3) * 0.5, a = 0.5 * (1 - t) ** 1.4; const G = g.createRadialGradient(x, y, 0, x, y, r); G.addColorStop(0, `rgba(236,226,208,${a})`); G.addColorStop(1, 'rgba(236,226,208,0)'); g.fillStyle = G; g.fillRect(x - r, y - r, 2 * r, 2 * r); } };
  const puff = (f0, pos, s, n = 14) => { if (f >= f0 && f < f0 + n) { const t = q((f - f0) / n); out.push(FX('dust' + t, (p) => dust(p, t), [pos[0], 0.02 + (S.id === 'throw' ? 0.12 : 0), pos[2]], s)); } };
  const burst = (f0, pos, s, col = '#fff3b0', n = 12) => { if (f >= f0 && f < f0 + n) { const t = q((f - f0) / n); out.push(FX('bst' + col + t, (p) => { p.g.translate(0, 450); p.g.scale(1.2, 1.2); T.fxBurst(p, t, col, 12, 40, 240); }, pos, s)); } };
  const stars = (f0, pos, s, n = 20) => { if (f >= f0 && f < f0 + n) { const t = q((f - f0) / n); out.push(FX('str' + t, (p) => T.fxStars(p, t), pos, s)); } };
  if (S.id === 'throw') { puff(11, [100.75, 0, 6.1], 1.3); puff(33, [98.5, 0, 4.8], 1.3); }
  if (S.id === 'chairs') { DROP.forEach((d, i) => { const [x, z] = TABLES[i >> 1]; if (Math.abs(x) < 3) puff(Math.round(d + 8), [x + (i % 2 ? 0.5 : -0.5), -0.1, z - 0.3], 0.8, 12); }); puff(167, [0, -0.1, 2.5], 1.0); }
  if (S.id === 'swapsofa') { puff(PASTE + 8, [0, -0.1, 2.6], 0.9); stars(PASTE + 10, [0, 0.9, 2.55], 0.5, 22); }
  if (S.id === 'hard') { stars(988, [0, 0.4, 2.65], 0.5, 22); }
  if (S.id === 'next') SW.forEach(([a]) => puff(a, [0, -0.1, 2.3], 0.7, 9));
  if (S.id === 'money') { stars(1222, [-0.78, 0.9, -2.1], 0.6); stars(1240, [0.78, 0.9, -2.1], 0.6); }
  if (S.id === 'brain' && f > 806) { const t = q(((f - 806) % 20) / 20); out.push(FX('ring' + t, (p) => T.fxRing(p, t), [-100, 0.35, -2.4], 2.9, { order: 1 })); }
  return out;
};
