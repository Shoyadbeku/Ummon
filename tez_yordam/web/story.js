// "Tez yordam": why the word on the hood is written backwards. 37.27 s, 1119 frames. Word starts (frames) come from transcribe.py
export const FPS = 30, TOTAL = 1119;
export const SHOTS = [
  { id: 'hook', a: 0, b: 33, set: 'road' }, { id: 'boss', a: 34, b: 69 }, { id: 'paint', a: 70, b: 126 }, { id: 'flip', a: 127, b: 211 }, { id: 'mirror', a: 212, b: 252, set: 'mir' }, { id: 'order', a: 253, b: 299 },
  { id: 'crowd', a: 300, b: 349, set: 'road' }, { id: 'laugh', a: 350, b: 393, set: 'road' }, { id: 'blame', a: 394, b: 455, set: 'road' }, { id: 'wrong', a: 456, b: 488, set: 'road' }, { id: 'mock', a: 489, b: 517, set: 'road' },
  { id: 'no', a: 518, b: 565 }, { id: 'drivers', a: 566, b: 605, set: 'road' }, { id: 'smart', a: 606, b: 669 }, { id: 'ahead', a: 670, b: 717, set: 'road' }, { id: 'near', a: 718, b: 765, set: 'road' }, { id: 'eyes', a: 766, b: 790, set: 'road' }, { id: 'pov', a: 791, b: 822, set: 'road' },
  { id: 'explain', a: 823, b: 862, set: 'mir' }, { id: 'reflect', a: 863, b: 908, set: 'mir' }, { id: 'hood', a: 909, b: 955, set: 'road' }, { id: 'read', a: 956, b: 1017, set: 'road' }, { id: 'aha', a: 1018, b: 1056, set: 'road' }, { id: 'yield', a: 1057, b: 1118, set: 'road' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };


const BASE = { az: 112, el: 54, sky: '#dfe6ff', ground: '#a88a9a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 24, fogFar: 90,
  skyTop: '#2f86e8', skyHor: '#cfeaff', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.set === 'road' ? { fog: '#cfeaff', fogNear: 30, fogFar: 64, shadowExt: 13, az: 66, el: 50, sunI: 1.95 } : {}), ...(S.set === 'mir' ? { az: 70, el: 58, shadowExt: 7 } : {}),
  ...(['ahead', 'near', 'drivers', 'yield'].includes(S.id) ? { shadowExt: 18 } : {}), ...(['pov', 'read'].includes(S.id) ? { shadowExt: 16 } : {}),
  ...(S.id === 'no' ? { sky: '#8f96ea', hemi: 0.95, sunI: 1.5, vig: 0.9, az: 80, el: 62 } : {}), ...(S.id === 'smart' ? (f < BON ? { sky: '#7f86de', hemi: 0.8, sunI: 0.7, vig: 0.9 } : { gain: '#fff4d8', hemi: 1.6, sunI: 1.7, vig: 0.6, bloom: 0.7, az: 80 }) : {}) });
const BON = 627;
// ---------- the word on the hood: i = 0..8 (T E Z Y O R D A M); t = 0 normal, t = 1 mirrored ----------
const R = (k = 1) => ({ k, t: 1 });
export const WORD = { none: () => ({ k: 0, t: 0 }), rev: () => R(), norm: () => ({ k: 1, t: 0 }) };
const pulse = (f, t0, n = 10, a = 0.35) => { const t = (f - t0) / n; return t > 0 && t < 1 ? a * Math.sin(Math.PI * t) : 0; };
const wave = (a, gap) => (f) => (i) => { const p = pulse(f, a + i * gap, 11, 0.28); return { k: 1 + p, t: 1, z: p * 0.5, c: p > 0.04 ? '#ff7a12' : undefined }; };
const wordAt = (f, S) => { switch (S.id) {
  case 'boss': return WORD.none;
  case 'paint': return (i) => ({ k: Math.max(0, back((f - 74 - i * 5) / 8)), t: 0 });
  case 'flip': return (i) => ({ k: 1, t: ramp(f, 138 + i * 6.5, 156 + i * 6.5) });
  case 'wrong': return (i) => { const p = pulse(f, 458 + (i % 3) * 3, 12, 0.18); return { k: 1 + p, t: 1, z: p }; };
  case 'hood': return wave(912, 4.2)(f); case 'read': return wave(970, 4.6)(f); case 'reflect': return wave(868, 3.6)(f);
  default: return WORD.rev; } };

// ---------- vehicles ----------
const SP = 0.6; // metres per frame while driving
const hookZ = (f) => lerp(-1.9, 0.2, easeOut(f / 15)), brake = (f, t0) => { const t = f - t0; return t < 0 || t > 16 ? 0 : 0.055 * Math.exp(-t / 6) * Math.cos(t * 0.8); };
const yAmb = (f) => lerp(-17, 6.0, Math.pow(ramp(f, 1057, 1118), 1.35)), yHero = (f) => { const t = smooth(ramp(f, 1064, 1088)); return { x: lerp(0, -3.05, t), z: lerp(3.6, 0.2, smooth(ramp(f, 1066, 1100))), ry: -0.42 * Math.sin(Math.PI * t), t }; };
const jig = (f, a = 0.012, w = 0.8) => a * Math.abs(Math.sin(f * w));
export const worldAt = (f) => { const S = shotAt(f), W = { word: wordAt(f, S), off: 0 }, id = S.id;
  switch (id) {
    case 'hook': W.amb = { z: hookZ(f), pitch: brake(f, 12) + (f < 13 ? -0.012 : 0), bob: jig(f, f < 14 ? 0.03 : 0) }; W.siren = 1; W.fast = f < 14; W.off = -14 * (1 - easeOut(f / 15)); break;
    case 'boss': W.amb = { z: -2.2 }; break;
    case 'paint': W.amb = { z: -2.2 }; W.ladder = 1; break;
    case 'flip': W.amb = { z: -2.2, sq: pulse(f, 206, 8, 0.02) }; break;
    case 'order': W.amb = { z: -2.2 }; break;
    case 'no': W.amb = { z: -3.4 }; break;
    case 'smart': W.amb = { z: -3.6 }; W.bulb = { drop: back(ramp(f, 608, 624)), on: f >= BON && f !== BON + 3, pop: f >= BON ? Math.exp(-(f - BON) / 5) : 0 }; break;
    case 'crowd': case 'laugh': case 'blame': case 'wrong': case 'mock': W.amb = { z: -2.2 }; if (id === 'mock') { const t = (f - 495) / 7; W.bucket = { p: [0, t < 1 ? 1.2 + 2.8 * (1 - t * t) : 1.2, 2.03], r: t < 1 ? 0.5 * (1 - t) : 0.12 * Math.sin((f - 502) * 0.7) * Math.exp(-(f - 502) / 9), sq: t >= 1 ? 0.25 * Math.exp(-(f - 502) / 3) : 0 }; if (f < 495) W.bucket = null; } break;
    case 'drivers': { const b = (t0) => ({ still: 1, bob: 0.5 * Math.max(0, 1 - (f - t0) / 7) ** 2 + jig(f, 0.02, 0.5), sq: pulse(f, t0 + 7, 7, 0.06) }); W.hero = { x: 0.7, z: 2.6, ...b(560) }; W.c1 = f > 571 ? { x: -1.5, z: -1.7, ...b(572) } : null; W.c2 = f > 583 ? { x: 1.3, z: -5.4, ...b(584) } : null; break; }
    case 'ahead': W.off = f * SP; W.hero = { z: 0, bob: jig(f), steer: 0.1 * Math.sin(f * 0.15) }; W.amb = { z: lerp(-52, -34, (f - 670) / 47), bob: jig(f, 0.03) }; W.siren = 1; W.c1 = { x: 2.9, z: lerp(-20, -11, (f - 670) / 47), bob: jig(f + 3) }; break;
    case 'near': W.off = f * SP; W.amb = { z: lerp(-26, 0, easeOut((f - 716) / 50)), x: 0.5 * Math.sin(f * 0.16) * (1 - ramp(f, 740, 765)), lean: 0.035 * Math.sin(f * 0.16 + 1), bob: jig(f, 0.04, 0.9) }; W.siren = 1; W.fast = 1; break;
    case 'eyes': W.off = f * SP; W.hero = { bob: jig(f) }; W.amb = { z: lerp(-13, -10.5, (f - 766) / 24), x: -0.9, bob: jig(f, 0.03) }; W.siren = 1; break;
    case 'pov': case 'read': { W.off = f * SP; const z = id === 'pov' ? lerp(-17, -10.4, smooth(ramp(f, 791, 820))) : lerp(-9.6, -8.8, ramp(f, 956, 1017)); W.amb = { z, bob: jig(f, 0.012) }; W.siren = 1; W.cock = { steer: 0.1 * Math.sin(f * 0.15) }; W.c1 = { x: 2.9, z: 17 + 0.02 * (f - 791), bob: jig(f) }; if (id === 'pov') W.c2 = { x: -2.9, z: 24, bob: jig(f + 5) };
      W.mir = { pos: [200, 1.75, -0.7], look: [200, id === 'pov' ? 1.62 : 1.56, z], fov: id === 'pov' ? 18 : 16 }; break; }
    case 'explain': case 'reflect': W.sweep = id === 'reflect' ? ramp(f, 864, 884) : ramp(f, 826, 850); if (W.sweep <= 0 || W.sweep >= 1) W.sweep = null; break;
    case 'mirror': W.turn = Math.PI * back(ramp(f, 219, 236), 1.1); W.sweep = ramp(f, 234, 250) || null; if (W.sweep >= 1) W.sweep = null; break;
    case 'hood': W.off = f * SP; W.amb = { z: 0, bob: jig(f, 0.02, 0.9), lean: 0.012 * Math.sin(f * 0.2) }; W.siren = 1; W.fast = 1; break;
    case 'aha': W.off = f * SP; W.hero = { bob: jig(f) }; W.amb = { z: lerp(-10, -7.6, (f - 1018) / 38), x: -0.75, bob: jig(f, 0.03) }; W.siren = 1; break;
    case 'yield': { const h = yHero(f); W.off = f * SP; W.amb = { z: yAmb(f), bob: jig(f, 0.03, 0.9), pitch: -0.012 }; W.siren = 1; W.fast = f > 1085; W.hero = { x: h.x, z: h.z, ry: h.ry, lean: 0.05 * Math.sin(Math.PI * h.t), blink: 1, steer: 1.2 * Math.sin(Math.PI * h.t) }; W.c1 = { x: lerp(2.6, 3.2, h.t), z: lerp(-7, -13, ramp(f, 1057, 1118)), bob: jig(f) }; break; }
  }
  return W; };
// ---------- cameras (road shots are centred on x = 200, mirror shots on x = 400) ----------
const CAMS = {
  hook: [ { f: 0, pos: [0.45, 1.15, 5.7], look: [0, 1.5, 0], fov: 56, roll: -7 }, { f: 13, pos: [0.2, 1.05, 6.6], look: [0, 1.5, 0], fov: 58, roll: -2 }, { f: 33, pos: [-0.35, 1.35, 9.0], look: [0, 1.45, 1], fov: 52, roll: 2 } ],
  boss: [ { f: 34, pos: [0.9, 1.35, 5.9], look: [0.0, 1.4, 0.4], fov: 50, roll: 4 }, { f: 69, pos: [0.25, 1.5, 5.3], look: [0.05, 1.45, 0.4], fov: 50, roll: -1 } ],
  paint: [ { f: 70, pos: [0.8, 1.35, 5.4], look: [-0.3, 1.5, 0], fov: 54, roll: -4 }, { f: 126, pos: [-0.1, 1.75, 5.5], look: [-0.27, 1.5, 0], fov: 53, roll: 1 } ],
  flip: [ { f: 127, pos: [0.9, 3.1, 7.0], look: [0, 1.2, 0.9], fov: 48, roll: 3 }, { f: 170, pos: [0.0, 3.35, 6.5], look: [0, 1.25, 0.9], fov: 48, roll: 0 }, { f: 211, pos: [-0.5, 3.35, 6.1], look: [0, 1.3, 0.8], fov: 48, roll: -3 } ],
  mirror: [ { f: 212, pos: [0.9, 2.6, 5.7], look: [0, 1.15, 0], fov: 50, roll: 3 }, { f: 252, pos: [0.2, 3.35, 4.5], look: [0, 0.95, 0], fov: 50, roll: -2 } ],
  order: [ { f: 253, pos: [-0.5, 1.2, 6.2], look: [0, 1.4, 0], fov: 48, roll: -4 }, { f: 299, pos: [0.3, 1.5, 5.6], look: [0, 1.4, 0], fov: 48, roll: 2 } ],
  crowd: [ { f: 300, pos: [0.4, 1.3, 6.4], look: [0, 1.45, 0], fov: 50, roll: 3 }, { f: 349, pos: [-0.2, 2.1, 7.7], look: [0, 1.3, 0.5], fov: 50, roll: -1 } ],
  laugh: [ { f: 350, pos: [-0.5, 0.7, 5.4], look: [0, 1.1, 1.8], fov: 54, roll: -5 }, { f: 393, pos: [0.5, 0.95, 5.0], look: [0, 1.05, 1.8], fov: 54, roll: 5 } ],
  blame: [ { f: 394, pos: [0.4, 1.5, 6.8], look: [0, 1.35, 2], fov: 48, roll: 3 }, { f: 455, pos: [-0.1, 1.55, 5.7], look: [0, 1.4, 2], fov: 47, roll: -2 } ],
  wrong: [ { f: 456, pos: [-0.5, 1.5, 4.9], look: [0.05, 1.3, 0.3], fov: 52, roll: -5 }, { f: 488, pos: [0.0, 1.6, 5.7], look: [0.05, 1.2, 0.3], fov: 52, roll: 3 } ],
  mock: [ { f: 489, pos: [-0.3, 1.5, 6.4], look: [0, 1.5, 2], fov: 48, roll: -2 }, { f: 517, pos: [0.1, 1.5, 5.8], look: [0, 1.4, 2], fov: 48, roll: 2 } ],
  no: [ { f: 518, pos: [0.3, 1.5, 4.3], look: [0, 1.5, 1], fov: 44, roll: -4 }, { f: 565, pos: [0, 1.5, 3.8], look: [0, 1.5, 1], fov: 43, roll: 3 } ],
  drivers: [ { f: 566, pos: [0.8, 2.2, 9.6], look: [0.35, 1.05, 0], fov: 50, roll: 3 }, { f: 605, pos: [-0.3, 3.2, 10.6], look: [0.2, 0.9, -1], fov: 50, roll: -2 } ],
  smart: [ { f: 606, pos: [-0.5, 1.2, 6.0], look: [0, 1.9, 0.6], fov: 52, roll: -3 }, { f: 669, pos: [0.4, 1.5, 6.5], look: [0, 1.85, 0.6], fov: 50, roll: 2 } ],
  ahead: [ { f: 670, pos: [-2.6, 1.3, 5.6], look: [0.1, 1.1, 0], fov: 50, roll: -4 }, { f: 717, pos: [-0.8, 1.9, 6.4], look: [0.1, 1.2, -1], fov: 50, roll: 2 } ],
  near: [ { f: 718, pos: [0.9, 0.55, 6.4], look: [0, 1.7, -4], fov: 56, roll: 5 }, { f: 765, pos: [-0.3, 0.95, 6.2], look: [0, 1.6, 0], fov: 56, roll: -4 } ],
  eyes: [ { f: 766, pos: [0.15, 1.95, 3.7], look: [0.36, 1.6, 0], fov: 38, roll: 3 }, { f: 790, pos: [0.25, 1.9, 3.1], look: [0.38, 1.63, 0], fov: 37, roll: -2 } ],
  pov: [ { f: 791, pos: [0.1, 1.5, -0.45], look: [0, 1.52, 3], fov: 60, roll: 2 }, { f: 822, pos: [0.0, 1.62, 0.02], look: [0, 1.69, 1], fov: 56, roll: 0 } ],
  explain: [ { f: 823, pos: [2.0, 3.0, 5.0], look: [0, 0.9, 0.3], fov: 48, roll: 4 }, { f: 862, pos: [0.7, 3.7, 4.2], look: [0, 0.85, 0.2], fov: 48, roll: 0 } ],
  reflect: [ { f: 863, pos: [-0.7, 3.4, 2.7], look: [0, 0.8, -0.3], fov: 42, roll: -3 }, { f: 908, pos: [0.2, 3.35, 2.35], look: [0, 0.78, -0.35], fov: 38, roll: 2 } ],
  hood: [ { f: 909, pos: [-1.0, 1.9, 7.1], look: [0, 1.5, 1], fov: 48, roll: -5 }, { f: 955, pos: [0.4, 1.6, 6.7], look: [0, 1.5, 1], fov: 48, roll: 3 } ],
  read: [ { f: 956, pos: [0.0, 1.66, -0.02], look: [0, 1.7, 1], fov: 54, roll: -2 }, { f: 985, pos: [0, 1.7, 0.18], look: [0, 1.715, 1], fov: 48, roll: 1 }, { f: 1017, pos: [0, 1.71, 0.24], look: [0, 1.718, 1], fov: 46, roll: -1 } ],
  aha: [ { f: 1018, pos: [-0.3, 1.9, 4.6], look: [0.12, 1.5, 0], fov: 42, roll: -4 }, { f: 1056, pos: [0.3, 2.0, 5.2], look: [0.0, 1.5, 0], fov: 44, roll: 2 } ],
  yield: [ { f: 1057, pos: [1.0, 2.9, 12.0], look: [-0.2, 1.0, 0], fov: 46, roll: 3 }, { f: 1090, pos: [0.4, 2.0, 12.2], look: [-0.3, 1.2, 2], fov: 48, roll: -2 }, { f: 1118, pos: [0.3, 1.25, 12.2], look: [-0.05, 1.5, 6], fov: 56, roll: -6 } ] };
const FOCUS = { hook: [0, 1, 2], boss: [0, 1, 1], paint: [0, 1, 0.3], flip: [0, 1, 1], mirror: [0, 1, 0.3], order: [0, 1, 1.4], crowd: [0, 1, 1.4], laugh: [0, 1, 1.8], blame: [0, 1, 2], wrong: [0, 1, 0.6], mock: [0, 1, 2], no: [0, 1, 1], drivers: [0, 1, -1], smart: [0, 1, 0.8], ahead: [0, 1, 0], near: [0, 1, 0], eyes: [0.4, 1.5, 0], pov: [0, 1.7, 0.9], explain: [0, 1, 0.4], reflect: [0, 0.8, -0.6], hood: [0, 1.4, 2], read: [0, 1.7, 0.9], aha: [0.3, 1.5, 0], yield: [0, 1, 2] };
const KICKS = [{ f: 13, a: 0.04 }, { f: 210, a: 0.02 }, { f: 254, a: 0.02 }, { f: 458, a: 0.035 }, { f: 502, a: 0.04 }, { f: 519, a: 0.03 }, { f: 627, a: 0.03 }, { f: 982, a: 0.004 }, { f: 1019, a: 0.02 }];
const OX = (S) => (S.set === 'road' ? 200 : S.set === 'mir' ? 400 : 0);
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};



export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), ox = OX(S), cock = S.id === 'pov' || S.id === 'read', F = FOCUS[S.id];
  if (!cock) c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; else c.pos = [c.pos[0] + 0.002 * Math.sin(f * 0.4), c.pos[1] + 0.002 * Math.sin(f * 0.7), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.pos = [c.pos[0] + ox, c.pos[1], c.pos[2]]; c.look = [c.look[0] + ox, c.look[1], c.look[2]];
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = [F[0] + ox, F[1], F[2]]; c.shadowAt = cock ? [ox, 0, -4] : [c.F[0], 0, S.id === 'near' ? -6 : F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { eyes: 14, aha: 5, no: 12, blame: 8, mock: 6, pov: 9, read: 12, near: 0, ahead: 0, hook: 0, drivers: 0, yield: 0, mirror: 0, explain: 0, reflect: 0, flip: 3 }[S.id] ?? 6, near: 0.12 }; };
const CAST = {
  dizayner: { outfit: 'suit', top: '#7a35d8', shirt: '#ffe9a8', tie: '#ff8a1f', hat: 'beret', hatCol: '#ff3f6a', hair: '#2a1f24', glasses: 'round', goatee: '#2a1f24' },
  boyoqchi: { outfit: 'overalls', top: '#ffffff', pants: '#ffb53a', hat: 'paper', moustache: '#8a4a24' },
  boyoqchiB: { outfit: 'overalls', top: '#ffffff', pants: '#ffb53a', hair: null, moustache: '#8a4a24' },
  usta: { outfit: 'vest', top: '#2f6fd0', hat: 'hardhat', hatCol: '#ffd02e', beard: '#5a3a2a' }, shogird: { outfit: 'overalls', top: '#3fc4e0', pants: '#3a5ad0', hat: 'beanie', hatCol: '#3fae5a' },
  buvi: { outfit: 'dress', top: '#2fa58f', hairStyle: 'bun', hair: '#dcdce8', glasses: 'round' }, talaba: { outfit: 'hoodie', top: '#ff5f3a', hairStyle: 'spiky', hair: '#1f1a28', backpack: '#3a6fe0' },
  janob: { outfit: 'suit', top: '#c8323c', shirt: '#fff', tie: '#2b2838', hat: 'bowler', moustache: '#4a3328' }, malika: { outfit: 'dress', top: '#ff6fb0', hairStyle: 'long', hair: '#e0a030' }, bola: { outfit: 'stripes', top: '#3fae5a', pants: '#8a4fe0', hairStyle: 'curly', hair: '#c85a20' },
  haydovchi: { outfit: 'stripes', top: '#2f7bf0', hat: 'flatcap', hatCol: '#3fa86a', hair: '#7a3d20' }, opa: { outfit: 'suit', top: '#ffd23f', shirt: '#fff', hairStyle: 'bun', hair: '#8a2f1f', glasses: 'aviator' }, amaki: { outfit: 'tee', top: '#7ddc6a', hairStyle: 'bald', hair: '#9a9aa8', moustache: '#6a6a78' } };
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, SEAT = 975 - 255 * 0.6 * CS - 18;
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
  out.mo = { root: [r1(rx), r1(o.legs === false ? 0 : -(hips[1] - rest) * 3.0)], lean: r1(lean * 0.5), legs };
  out.headTilt = r1((Math.atan2(hd[0] - nk[0], hd[1] - nk[1]) * 57.3) * 0.8);
  return out;
};

const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.3 + k * 9, { amp: 1.7 }); w.mo.lean = 11 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });


const SITY = 0.47;
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OX(S), n = f - S.a;
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: pos[0] + ox, y: pos[1], z: pos[2], ground: extra.g0 ?? 0.012, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), lol = (k = 0, sp = 1.5) => mo('Laughing', (f + k * 23) * sp, { amp: 1.4 });
  const drive = (who, car, opts) => A(who, { pose: 'sit', L: 'hold', R: 'hold', ...opts }, [(car.x || 0) + 0.4 * Math.cos(car.ry || 0) - 0.2 * Math.sin(car.ry || 0), SITY + (car.bob || 0), (car.z || 0) - 0.2], { cy: SEAT, blob: false });
  const W = worldAt(f);
  switch (S.id) {
    case 'hook': { const t = easeOut(ramp(f, 9, 20)); A('malika', { expr: 'shock', ...flap(f), headTilt: tilt(f, 8, 0.6) }, [lerp(-0.7, -1.02, t), 0.7 * Math.sin(Math.PI * t), 4.4], { roll: 0.35 * Math.sin(Math.PI * t) }); A('janob', { expr: 'panic', ...flap(f, 1), headTilt: tilt(f, 8, 0.6, 2) }, [lerp(0.7, 1.02, t), 0.8 * Math.sin(Math.PI * t), 4.2], { roll: -0.35 * Math.sin(Math.PI * t) }); if (f < 9) out.length = 0; break; }
    case 'boss': A('dizayner', { expr: f < 52 ? 'proud' : 'sly', L: 'holdUp', propL: 'plan', R: f < 50 ? { a: 'hip', b: 'point', t: r1(ramp(f, 44, 50)) } : 'point', talk: talk(f, 36, 66), headTilt: tilt(f, 5, 0.25) }, [-0.62, 0, 1.75]); A('boyoqchi', { expr: f < 54 ? 'smile' : 'think', L: 'hip', R: 'holdUp', propR: 'brush', look: -0.8, headTilt: tilt(f, 5, 0.22, 1) }, [1.15, 0, 1.3]); break;
    case 'paint': { const t = r1(osc(0.55)); A('boyoqchi', { expr: f < 100 ? 'bliss' : 'proud', L: 'hip', R: { a: 'up', b: 'point', t }, propR: 'brush', look: 0.8, headTilt: tilt(f, 5, 0.3) }, [-1.22, 0.66, 0.62], { g0: 0.67 }); break; }
    case 'flip': { const u = osc(0.24); A('dizayner', { expr: f < 160 ? 'sly' : 'proud', L: { a: 'up', b: 'wave', t: u }, R: { a: 'wave', b: 'up', t: u }, talk: f < 160 ? talk(f, 130, 158) : 0, headTilt: r1(9 * Math.sin(f * 0.24)), look: r1(Math.sin(f * 0.12)) }, [0.12 * Math.sin(f * 0.12), 0, 3.3]); A('boyoqchi', { expr: f < 150 ? 'think' : 'shock', L: 'chin', R: 'hang', look: 0.9, headTilt: tilt(f, 5, 0.2) }, [-0.95, 0, 3.0]); break; }
    case 'order': A('dizayner', { expr: 'angry', R: 'hip', L: 'mouth', propL: 'horn', talk: talk(f, 254, 292), headTilt: r1(6 * Math.sin(f * 0.5)), look: -1 }, [0.62, 0, 2.3]); A('boyoqchi', { expr: f < 276 ? 'shock' : 'panic', ...(f < 276 ? { L: 'wave', R: 'hang' } : { L: 'hang', R: 'thumb' }), look: 0.8, headTilt: tilt(f, 7, 0.45), squash: r1(0.4 * Math.sin(f * 0.6)) / 10 }, [-0.78, 0, 1.8]); break;
    case 'crowd': { [['usta', -0.75, 1.9, 300, -1], ['shogird', 0.78, 1.8, 306, 1], ['buvi', -1.35, 3.0, 322, -1], ['talaba', 1.3, 3.1, 328, 1], ['malika', -0.35, 3.7, 334, -1]].forEach(([w, x, z, t0, s], k) => { const t = smooth(ramp(f, t0 - 8, t0 + 10)); if (t <= 0) return; A(w, { expr: k % 2 ? 'hungry' : 'shock', ...(t < 1 ? run(f, -s, k) : { L: s < 0 ? 'hip' : 'point', R: s < 0 ? 'point' : 'hip' }), look: -s * 0.8, headTilt: tilt(f, 5, 0.25, k) }, [x + s * 1.9 * (1 - t), 0.05 * (t < 1 ? bob(k) : 0), z], k === 4 ? { s: 0.72 } : {}); }); break; }
    case 'laugh': A('usta', { expr: 'laugh', ...lol(0), headTilt: tilt(f, 7, 0.5) }, [-0.86, 0, 1.6]); A('talaba', { expr: 'laugh', ...lol(1), headTilt: tilt(f, 7, 0.5, 2) }, [0.86, 0, 1.7]); A('buvi', { expr: 'laugh', L: 'hip', R: 'point', headTilt: tilt(f, 8, 0.55, 1) }, [0.05, 0.06 * bob(1), 0.7]); A('bola', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.6) }, [0.92, 0.5, 2.7], { roll: 1.57 + 0.16 * Math.sin(f * 0.55), g0: 0.012, s: 0.8 }); break;
    case 'blame': A('boyoqchi', { expr: f < 425 ? 'nervous' : 'sad', ...(f < 430 ? mo('Shrugging', n * 1.3) : { L: 'hang', R: 'holdUp', propR: 'brush' }), headTilt: tilt(f, 5, 0.3), look: tilt(f, 1, 0.2) }, [0, 0, 2.0]); [['janob', -1, 396], ['shogird', 1, 402], ['malika', -1, 412], ['talaba', 1, 418]].forEach(([w, s, t0], k) => { const t = back(ramp(f, t0 - 6, t0 + 6)); A(w, { expr: k % 2 ? 'laugh' : 'stern', [s < 0 ? 'R' : 'L']: 'point', [s < 0 ? 'L' : 'R']: 'hip', look: -s, headTilt: tilt(f, 6, 0.35, k) }, [s * (k < 2 ? 0.92 : 1.12) + s * 1.4 * (1 - t), 0.04 * bob(k), k < 2 ? 2.5 : 1.2]); }); break;
    case 'wrong': A('bola', { expr: f < 474 ? 'think' : 'dizzy', L: 'wave', R: 'wave', headTilt: tilt(f, 4, 0.3) }, [0.68, 1.62 + 0.01 * Math.sin(f * 0.5), 1.35], { roll: Math.PI + 0.07 * Math.sin(f * 0.35), s: 0.84 }); A('buvi', { expr: 'laugh', L: 'hip', R: 'point', headTilt: tilt(f, 7, 0.5) }, [-1.0, 0.05 * bob(), 1.2], { s: 0.92 }); break;
    case 'mock': { const h = f >= 502; A(h ? 'boyoqchiB' : 'boyoqchi', { expr: 'sad', L: h ? 'wave' : 'hang', R: h ? 'wave' : 'hang', headTilt: h ? 0 : tilt(f, 4, 0.3), squash: h ? r1(4 * Math.exp(-(f - 502) / 3)) / 20 : 0 }, [0, 0, 2.0]); A('malika', { expr: 'laugh', R: 'holdUp', propR: 'selfie', L: 'hip', headTilt: tilt(f, 7, 0.5) }, [-1.0, 0.05 * bob(), 2.4]); A('janob', { expr: 'laugh', L: 'point', R: 'hip', headTilt: tilt(f, 7, 0.5, 2) }, [1.0, 0.05 * bob(1), 2.4]); A('usta', { expr: 'laugh', ...lol(0) }, [-0.75, 0, 0.9]); A('talaba', { expr: 'laugh', ...lol(1) }, [0.75, 0, 0.9]); break; }
    case 'no': A('dizayner', { expr: f < 542 ? 'stern' : 'sly', L: 'hip', R: f < 552 ? { a: 'wave', b: 'holdUp', t: osc(0.75) } : 'thumb', headTilt: r1(8 * Math.sin(f * 0.38)), talk: talk(f, 520, 562) }, [0, 0, 1.0]); break;
    case 'drivers': [['haydovchi', W.hero], ['opa', W.c1], ['amaki', W.c2]].forEach(([w, c], k) => c && drive(w, c, { expr: ['smile', 'grin', 'beam'][k], ...(Math.floor((f + k * 9) / 14) % 2 ? { R: { a: 'wave', b: 'up', t: osc(0.5, k) } } : {}), headTilt: tilt(f, 6, 0.25, k) })); break;
    case 'smart': { const on = f >= BON; A('dizayner', { expr: on ? 'proud' : 'think', L: on ? { a: 'up', b: 'wave', t: osc(0.4) } : 'hip', R: on ? { a: 'wave', b: 'up', t: osc(0.4, 1.5) } : 'chin', look: on ? 0 : 0.7, headTilt: tilt(f, 6, on ? 0.35 : 0.15) }, [0, on ? 0.35 * Math.abs(Math.sin((f - BON) * 0.22)) * Math.exp(-(f - BON) / 22) : 0, 0.9]);
      if (on) [['haydovchi', -1], ['opa', 1]].forEach(([w, s], k) => { const t = back(ramp(f, 634 + k * 5, 646 + k * 5)); if (t > 0) A(w, { expr: 'beam', ...mo('Standing_Clap', (f + k * 7) * 1.5), headTilt: tilt(f, 5, 0.4, k) }, [s * (0.98 + 1.5 * (1 - t)), 0, 1.5]); }); break; }
    case 'ahead': drive('haydovchi', W.hero, { expr: f < 700 ? 'bliss' : 'smile', headTilt: tilt(f, 9, 0.32) }); drive('amaki', W.c1, { expr: 'bored', headTilt: tilt(f, 4, 0.2) }); break;
    case 'eyes': drive('haydovchi', W.hero, { expr: f < 777 ? 'think' : 'shock', look: f < 772 ? 0 : -1, headTilt: f < 772 ? 3 : r1(-6 + 2 * Math.sin(f * 0.6)) }); break;
    case 'aha': drive('haydovchi', W.hero, { expr: f < 1034 ? 'hungry' : 'beam', L: f < 1034 ? 'wave' : 'point', R: 'hold', look: f < 1034 ? -0.8 : 0, headTilt: tilt(f, 7, 0.5) }); break;
    case 'yield': drive('haydovchi', W.hero, { expr: f < 1070 ? 'shock' : f < 1088 ? 'smile' : 'proud', ...(f > 1085 ? { L: { a: 'wave', b: 'up', t: osc(0.6) } } : {}), look: f < 1085 ? -0.6 : 0.8, headTilt: tilt(f, 6, 0.3) }); drive('amaki', W.c1, { expr: 'smile', headTilt: tilt(f, 5, 0.3) }); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };

  const X = OX(S);
  if (S.id === 'hook') for (let i = 0; i < 6; i++) puff(9 + i * 2, X + (i % 2 ? 1.5 : -1.5), 2.6 + (i % 3) * 0.5, 1.1, 18, 0.05);
  if (S.id === 'paint') for (let i = 0; i < 9; i++) burst(75 + i * 5, [-0.35, 0.02, 0.38, -0.8, -0.45, -0.12, 0.2, 0.5, 0.85][i] * 0.9, (i < 3 ? 1.35 : 0.95) - 0.05, 0.35, 0.42, 8);
  if (S.id === 'flip') { burst(208, 0, 0.75, 0.8, 1.2, 4); }
  if (S.id === 'order') for (let i = 0; i < 4; i++) { const t0 = 256 + i * 9; if (f >= t0 && f < t0 + 9) { const t = q2((f - t0) / 9); out.push(FX('ring' + t, (p) => { const g = p.g; g.translate(300, 500); g.globalAlpha = 1 - t; g.lineCap = 'round'; for (const k of [0, 1, 2]) { const r = 50 + k * 42 + 60 * t; for (const [w, c] of [[20, '#241726'], [11, '#ffe45c']]) { g.lineWidth = w; g.strokeStyle = c; g.beginPath(); g.arc(120, 0, r, Math.PI * 0.82, Math.PI * 1.18); g.stroke(); } } }, [-0.1, 0.95, 2.5], 0.5)); } }
  if (S.id === 'crowd') for (let i = 0; i < 6; i++) puff(300 + i * 6, X + (i % 2 ? 1.2 : -1.2), 2 + (i % 3) * 0.5, 0.7);
  if (S.id === 'mock') burst(502, X, 0.95, 2.3, 1.1, 9);
  if (S.id === 'smart') burst(BON, 0, 2.0, 0.7, 1.8, 10);
  if (S.id === 'drivers') { puff(566, X + 1, 3.6, 1.2); puff(579, X - 1.3, 0.5, 1.2); puff(591, X + 1.4, -3.4, 1.2); }
  if (S.id === 'near') for (let i = 0; i < 9; i++) { const t0 = 719 + i * 5; const w = lerp(-26, 0, easeOut((t0 - 716) / 50)); puff(t0, X + (i % 2 ? 1.5 : -1.5), w - 1, 1.3); }
  if (S.id === 'yield') { const h = yHero(f); for (let i = 0; i < 5; i++) puff(1068 + i * 4, X + yHero(1068 + i * 4).x + (i % 2 ? 0.8 : -0.8), yHero(1068 + i * 4).z - 1.4, 1.0); }
  return out; };
