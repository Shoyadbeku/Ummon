// "Mushuk ko'zi": the inventor of glass road studs. 38.04 s, 1142 frames. Frame numbers follow the word starts of the voice-over.
export const FPS = 30, TOTAL = 1142;
export const SHOTS = [
  { id: 'hook', a: 0, b: 34, set: 'road' }, { id: 'crash', a: 35, b: 86, set: 'road' }, { id: 'inventor', a: 87, b: 139, set: 'shop' }, { id: 'middle', a: 140, b: 169, set: 'road' },
  { id: 'dome', a: 170, b: 228, set: 'shop' }, { id: 'balls', a: 229, b: 268, set: 'shop' }, { id: 'plant', a: 269, b: 310, set: 'road' }, { id: 'laugh', a: 311, b: 364, set: 'office' },
  { id: 'truck', a: 365, b: 426, set: 'day' }, { id: 'crush', a: 427, b: 476, set: 'macro' }, { id: 'nod', a: 477, b: 498, set: 'office' }, { id: 'but', a: 499, b: 535, set: 'shop' },
  { id: 'parts', a: 536, b: 583, set: 'parts' }, { id: 'press', a: 584, b: 664, set: 'macro' }, { id: 'wipe', a: 665, b: 747, set: 'macro' }, { id: 'back', a: 748, b: 803, set: 'macro' },
  { id: 'fog', a: 804, b: 859, set: 'road' }, { id: 'beam', a: 860, b: 902, set: 'road' }, { id: 'eyes', a: 903, b: 947, set: 'macro' }, { id: 'line', a: 948, b: 1042, set: 'curve' },
  { id: 'save', a: 1043, b: 1090, set: 'curve' }, { id: 'end', a: 1091, b: 1141, set: 'road' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
export const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
export const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
export const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- the winding moor road (set "curve") ----------
export const pathX = (z) => 9 * Math.sin(z * 0.034) + 5 * Math.sin(z * 0.017 + 1.1) - 5 * Math.sin(1.1);
export const pathY = (z) => 1.6 * Math.sin(z * 0.028 + 0.5) + 0.9 * Math.sin(z * 0.051) - 1.6 * Math.sin(0.5);
const pathA = (z) => Math.atan2(pathX(z + 0.5) - pathX(z - 0.5), 1);

// ---------- cars: pose per frame. front of the car = +z, seat is above the origin ----------
export const CARS = ['#e8322c', '#2f86ee', '#ffc21f', '#28b27a', '#b04be0', '#ff7f24', '#24b8c4', '#f0588c'];
export const hookZ = (f) => -74 + f * 0.62;
const crashIn = (f, a, b, A, B) => { const t = ramp(f, a, b), e = f - b, k = e > 0 ? Math.exp(-e / 7) : 0; return { x: lerp(A[0], B[0], t * t), z: lerp(A[1], B[1], t), ry: lerp(A[2], B[2], t * t) + 0.05 * k * Math.sin(e), y: e > 0 && e < 9 ? 0.32 * Math.sin(e / 9 * Math.PI) : 0, rz: B[3] * easeOut(e / 6), rx: e > 0 ? 0.13 * k : 0 }; };
export const carsAt = (f) => { const S = shotAt(f), o = [];
  switch (S.id) {
    case 'hook': o.push({ i: 0, x: 0.35 * Math.sin(f * 0.24), y: 0.03 * Math.abs(Math.sin(f * 0.9)), z: hookZ(f), ry: 0.24 * Math.cos(f * 0.24), rz: 0.07 * Math.sin(f * 0.24 + 0.6), lit: 1 }); break;
    case 'crash': o.push({ i: 0, lit: 0.8, ...crashIn(f, 30, 50, [-0.4, -25, 0.1], [1.25, -10.4, 1.0, 0.09]) }, { i: 1, lit: 0.8, ...crashIn(f, 38, 62, [-1.2, -36, 0], [0.25, -13.6, 0.5, -0.07]) }, { i: 2, lit: 0.8, ...crashIn(f, 46, 72, [-1.4, -46, 0], [-1.0, -16.6, -0.55, 0.06]) }); break;
    case 'fog': o.push({ i: 4, x: -0.3 + 0.12 * Math.sin(f * 0.12), y: 0.012 * Math.abs(Math.sin(f * 0.8)), z: lerp(-30, -26.2, ramp(f, 804, 859)), ry: 0.05 * Math.sin(f * 0.12), rz: 0, lit: 0.25 }); break;
    case 'beam': o.push({ i: 4, x: -1.0, y: 0, z: lerp(-36, -22, ramp(f, 856, 906)), ry: 0.05, rz: 0, lit: f < 864 ? 0.25 : 1.6 }); break;
    case 'save': for (let k = 0; k < 8; k++) { const up = k % 2 === 0, z = up ? lerp(-94 - k * 6, -70 - k * 6, ramp(f, 1036, 1096)) : lerp(-84 - k * 8, -112 - k * 8, ramp(f, 1036, 1096)); o.push({ i: k, x: pathX(z) + (up ? -1.25 : 1.25), y: pathY(z), z, ry: pathA(z) + (up ? 0 : Math.PI), rz: 0, lit: 0.9 }); } break;
    case 'end': o.push({ i: 2, x: lerp(1.9, 1.9, 0), y: 0, z: lerp(-40, -15.5, easeOut(ramp(f, 1080, 1112))), ry: -0.12, rz: 0, lit: 0.8, beam: 0 }, { i: 1, x: -1.9, y: 0, z: lerp(-46, -16.5, easeOut(ramp(f, 1080, 1116))), ry: 0.12, rz: 0, lit: 0.8, beam: 0 }); break;
  }
  return o; };
export const seatOf = (c, dx = 0, s = 1) => { const lz = -0.42 * s, lx = dx; return [c.x + Math.cos(c.ry) * lx + Math.sin(c.ry) * lz, c.y + 0.80 * s, c.z - Math.sin(c.ry) * lx + Math.cos(c.ry) * lz]; };
export const truckZ = (f) => lerp(-27, -2.6, Math.pow(ramp(f, 362, 430), 1.1));

// ---------- the stud under the tyre (set "macro"): tyre position, press 0..1, eyelids 0..1 ----------
export const TYRE_R = 3.2;
export const macroAt = (f) => { const S = shotAt(f); let z = -99, p = 0, lid = 0, mud = 0, flat = 0, lit = 0;
  if (S.id === 'crush') { z = f < 452 ? lerp(9, -0.1, ramp(f, 427, 452)) : lerp(-0.1, -11, ramp(f, 452, 478)); flat = f >= 449 ? 1 : 0; p = 0; }
  if (S.id === 'press') { z = lerp(-13, -1.45, 1 - Math.pow(1 - ramp(f, 580, 634), 1.35)) - 0.003 * Math.max(0, f - 634); p = smooth(ramp(f, 611, 632)); mud = 1; lid = 0.35 * p; }
  if (S.id === 'wipe') { z = -1.55 - 0.006 * (f - 665); p = 1; mud = f < 701 ? 1 : 0; lid = 0.35 + 0.65 * smooth(ramp(f, 678, 700)) - smooth(ramp(f, 706, 721)); if (f >= 733 && f < 741) lid = Math.sin((f - 733) / 8 * Math.PI); lid = clamp(lid); }
  if (S.id === 'back') { z = lerp(-2.0, -26, Math.pow(ramp(f, 748, 803), 1.7)); const e = (f - 783) / 30; p = f < 783 ? 1 - 0.12 * ramp(f, 765, 783) : Math.exp(-7 * e) * Math.cos(e * 24) * 0.88; lid = f >= 792 && f < 799 ? Math.sin((f - 792) / 7 * Math.PI) : 0; }
  if (S.id === 'eyes') { lit = f < 906 ? 0.15 : 0.8 + 0.6 * Math.exp(-(f - 906) / 7); lid = f < 903 ? 1 : 0; }
  return { z, p, lid, mud, flat, lit }; };

// ---------- light ----------
const DAY = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#cfe4ff', fogNear: 60, fogFar: 260, skyTop: '#3f8fe8', skyHor: '#cfeaff', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
const NIGHT = { ...DAY, az: 62, el: 48, sky: '#a9b8ff', ground: '#3d3f86', hemi: 1.45, sun: '#dbe5ff', sunI: 1.35, fog: '#3d50b0', fogNear: 14, fogFar: 85, skyTop: '#101a63', skyHor: '#4f66cc', sat: 1.25, vig: 0.5, bloom: 0.9, rim: 0.3 };
const LAMP = { ...DAY, sky: '#ffe9c8', ground: '#9a6a5a', hemi: 1.5, sun: '#ffd9a0', sunI: 1.8, fog: '#6a4030', fogNear: 30, fogFar: 90, vig: 0.55, gain: '#fff3e0', az: 60, el: 58 };
export const lightFor = (S, f) => { switch (S.id) {
  case 'inventor': case 'dome': case 'balls': case 'but': return { ...LAMP, shadowExt: 6 };
  case 'laugh': case 'nod': return { ...DAY, shadowExt: 7, az: 70, vig: 0.45 };
  case 'truck': return { ...DAY, shadowExt: 14, az: 40, el: 50 };
  case 'crush': return { ...DAY, shadowExt: 9, az: 30, el: 60 };
  case 'parts': return { ...DAY, shadowExt: 6, az: 60, el: 50, fogNear: 100, fogFar: 300, sky: '#cfe8ff', hemi: 1.6 };
  case 'press': case 'wipe': case 'back': return { ...NIGHT, hemi: S.id === 'wipe' ? 2.1 : 1.7, sunI: 1.6, az: 40, el: 52, fogNear: 30, fogFar: 120, shadowExt: 8 };
  case 'eyes': return { ...NIGHT, fog: '#5a6cc4', fogNear: 5, fogFar: 26, skyTop: '#4257b4', skyHor: '#5a6cc4', hemi: 1.2, sunI: 1.0, vig: 0.6, shadowExt: 7 };
  case 'hook': return { ...NIGHT, fogNear: 7, fogFar: 34, fog: '#34469f', skyHor: '#34469f', shadowExt: 8 };
  case 'crash': return { ...NIGHT, fogNear: 14, fogFar: 60, shadowExt: 11 };
  case 'fog': case 'beam': return { ...NIGHT, fog: '#6f80cc', fogNear: 2.5, fogFar: S.id === 'fog' ? 15 : 20, skyTop: '#5a6cc0', skyHor: '#6f80cc', hemi: 1.25, sunI: 0.9, vig: 0.6 };
  case 'line': case 'save': return { ...NIGHT, fogNear: 30, fogFar: 190, shadowExt: 22, hemi: 1.25 };
  default: return { ...NIGHT, shadowExt: 9 }; } };

// ---------- cameras ----------
const CAMS = {
  crash: [ { f: 35, pos: [-0.5, 1.6, -3.6], look: [0.7, 1.6, -12], fov: 54, roll: -5 }, { f: 52, pos: [0.1, 1.9, -2.3], look: [0.65, 1.5, -12], fov: 54, roll: 3 }, { f: 86, pos: [0.35, 2.5, -1.5], look: [0.5, 1.4, -12], fov: 52, roll: 0 } ],
  inventor: [ { f: 87, pos: [100.9, 1.35, 3.6], look: [100, 1.45, 0], fov: 46, roll: 5 }, { f: 100, pos: [100.5, 1.4, 4.3], look: [100, 1.45, 0], fov: 50, roll: 0 }, { f: 139, pos: [99.7, 1.5, 4.9], look: [100, 1.5, 0], fov: 50, roll: -2 } ],
  middle: [ { f: 140, pos: [0.4, 9.5, -1.0], look: [0, 0, -6.4], fov: 48, roll: 14 }, { f: 158, pos: [0.1, 4.4, -0.6], look: [0, 0.6, -6.2], fov: 48, roll: 0 }, { f: 169, pos: [0, 3.9, -0.8], look: [0, 0.6, -6.2], fov: 47, roll: -2 } ],
  dome: [ { f: 170, pos: [100.5, 1.55, 3.0], look: [100, 1.2, 0.9], fov: 40, roll: 6 }, { f: 192, pos: [100.05, 1.5, 3.25], look: [100, 1.3, 0.9], fov: 46, roll: 0 }, { f: 228, pos: [99.65, 1.6, 3.35], look: [100, 1.32, 0.9], fov: 47, roll: -3 } ],
  balls: [ { f: 229, pos: [100.35, 1.8, 3.5], look: [100, 1.35, 0.9], fov: 45, roll: -5 }, { f: 268, pos: [99.9, 1.5, 2.95], look: [100, 1.27, 1.0], fov: 41, roll: 2 } ],
  plant: [ { f: 269, pos: [0.5, 1.0, -2.6], look: [-0.1, 0.6, -9], fov: 50, roll: 4 }, { f: 310, pos: [-0.3, 2.3, -1.4], look: [0, 0.6, -10], fov: 50, roll: -2 } ],
  laugh: [ { f: 311, pos: [200.6, 1.55, 4.4], look: [200, 1.55, 0], fov: 50, roll: -4 }, { f: 335, pos: [200.1, 1.6, 5.3], look: [200, 1.5, 0], fov: 53, roll: 1 }, { f: 364, pos: [199.8, 1.65, 5.6], look: [200, 1.45, 0], fov: 53, roll: 3 } ],
  truck: [ { f: 365, pos: [300.6, 0.75, 3.6], look: [300.05, 1.1, -6], fov: 50, roll: -3 }, { f: 410, pos: [300.45, 0.5, 3.5], look: [300.05, 1.6, -6], fov: 54, roll: 2 }, { f: 426, pos: [300.35, 0.4, 3.6], look: [300.05, 1.9, -4], fov: 62, roll: 6 } ],
  crush: [ { f: 427, pos: [403.4, 2.0, 6.6], look: [400, 1.1, 0], fov: 48, roll: 3 }, { f: 452, pos: [402.4, 1.6, 6.0], look: [400, 0.8, 0], fov: 46, roll: 0 }, { f: 476, pos: [401.6, 2.3, 5.2], look: [400, 0.4, 0], fov: 42, roll: -4 } ],
  nod: [ { f: 477, pos: [200.3, 1.6, 4.0], look: [200, 1.6, 0], fov: 47, roll: 3 }, { f: 498, pos: [199.9, 1.62, 3.5], look: [200, 1.62, 0], fov: 46, roll: -2 } ],
  but: [ { f: 499, pos: [100.25, 1.5, 3.6], look: [100, 1.5, 0], fov: 44, roll: -5 }, { f: 535, pos: [99.95, 1.52, 2.9], look: [100, 1.5, 0], fov: 42, roll: 2 } ],
  parts: [ { f: 536, pos: [501.6, 1.9, 5.2], look: [500, 1.2, 0], fov: 46, roll: 4 }, { f: 568, pos: [499.2, 2.0, 5.6], look: [500, 1.3, 0], fov: 48, roll: -2 }, { f: 583, pos: [498.8, 1.7, 4.6], look: [500, 0.9, 0], fov: 44, roll: -3 } ],
  press: [ { f: 584, pos: [403.6, 1.9, 6.6], look: [400.1, 0.9, 0], fov: 48, roll: -3 }, { f: 622, pos: [402.9, 1.25, 5.0], look: [400, 0.65, 0], fov: 46, roll: 0 }, { f: 664, pos: [401.8, 0.95, 4.9], look: [400, 0.5, 0], fov: 42, roll: 3 } ],
  wipe: [ { f: 665, pos: [401.1, 0.9, 4.9], look: [400, 0.5, 0], fov: 42, roll: 4 }, { f: 700, pos: [400.4, 0.72, 4.1], look: [400, 0.42, 0], fov: 38, roll: 0 }, { f: 724, pos: [400.0, 0.62, 3.6], look: [400, 0.38, 0], fov: 37, roll: -2 }, { f: 747, pos: [399.7, 0.68, 4.1], look: [400, 0.42, 0], fov: 38, roll: -3 } ],
  back: [ { f: 748, pos: [398.9, 1.2, 4.8], look: [400, 0.9, -1], fov: 46, roll: -3 }, { f: 782, pos: [399.6, 1.1, 4.6], look: [400, 0.7, 0], fov: 42, roll: 0 }, { f: 803, pos: [400.2, 1.0, 4.2], look: [400, 0.6, 0], fov: 41, roll: 3 } ],
  fog: [ { f: 804, pos: [1.2, 1.7, -24.4], look: [-0.3, 1.2, -29.6], fov: 44, roll: 4 }, { f: 859, pos: [0.35, 1.55, -21.6], look: [-0.35, 1.25, -26.6], fov: 42, roll: -2 } ],
  beam: [ { f: 860, pos: [0.95, 0.5, -10.2], look: [-0.2, 0.75, -17], fov: 50, roll: -4 }, { f: 902, pos: [0.55, 0.42, -11.0], look: [-0.25, 0.6, -17], fov: 46, roll: 2 } ],
  eyes: [ { f: 903, pos: [400.9, 0.8, 4.2], look: [400, 0.5, 0], fov: 44, roll: 5 }, { f: 947, pos: [399.95, 0.62, 3.0], look: [400, 0.5, 0], fov: 38, roll: -2 } ],
  end: [ { f: 1091, pos: [0.9, 1.3, -1.8], look: [0.1, 1.2, -8], fov: 54, roll: 4 }, { f: 1141, pos: [-0.1, 1.45, -3.0], look: [0, 1.25, -8], fov: 50, roll: -1 } ] };
const FOCUS = { hook: 0, crash: [1, 0.8, -11], inventor: [100, 1.4, 0.3], middle: [0, 1, -6.2], dome: [100, 1.2, 1.1], balls: [100, 1.2, 1.1], plant: [0, 0.8, -7], laugh: [200, 1.5, 0.4], truck: [300, 0.4, 0], crush: [400, 0.4, 0.4], nod: [200, 1.5, 0.4], but: [100, 1.5, 0.3], parts: [500, 1, 0], press: [400, 0.4, 0.5], wipe: [400, 0.4, 0.5], back: [400, 0.5, 0.5], fog: [-0.3, 1.2, -27], beam: [0, 0.2, -14], eyes: [400, 0.5, 0.5], end: [0, 1.3, -6.6] };
const KICKS = [{ f: 50, a: 0.06 }, { f: 62, a: 0.05 }, { f: 72, a: 0.05 }, { f: 197, a: 0.012 }, { f: 260, a: 0.012 }, { f: 275, a: 0.02 }, { f: 282, a: 0.02 }, { f: 289, a: 0.02 }, { f: 296, a: 0.02 }, { f: 303, a: 0.02 }, { f: 400, a: 0.03 }, { f: 410, a: 0.04 }, { f: 419, a: 0.05 }, { f: 451, a: 0.10 }, { f: 576, a: 0.04 }, { f: 622, a: 0.03 }, { f: 785, a: 0.04 }, { f: 906, a: 0.03 }];
const keyed = (K, f) => { if (f <= K[0].f) return { ...K[0] }; if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f <= K[i + 1].f) { const x = (f - K[i].f) / (K[i + 1].f - K[i].f), t = K.length === 2 ? x * 0.5 + smooth(x) * 0.5 : smooth(x) * 0.7 + x * 0.3, a = K[i], b = K[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; } };
export const camAt = (f) => { const S = shotAt(f); let c, F;
  if (S.id === 'hook') { const z = hookZ(f), u = f / 34; c = { pos: [lerp(0.75, -0.7, smooth(u)), lerp(1.8, 1.45, u), z + lerp(3.9, 5.0, u)], look: [0.1, 1.22, z], fov: lerp(46, 56, u), roll: lerp(-11, 9, smooth(u)) }; F = [0, 1.2, z]; }
  else if (S.id === 'line') { const u = ramp(f, 948, 1042), z = -4 - 62 * (u * 0.75 + 0.25 * u * u), h = lerp(1.0, 13.5, smooth(ramp(f, 956, 1034))), L = lerp(16, 46, smooth(u)); c = { pos: [lerp(pathX(z), pathX(z) * 0.6, smooth(u)), pathY(z) + h, z], look: [lerp(pathX(z - L), pathX(z - L) * 0.55, u), pathY(z - L) + lerp(0.6, 0, u), z - L], fov: lerp(58, 56, u), roll: -5 * Math.sin(u * 5) }; F = [c.pos[0], 0, z - 14]; }
  else if (S.id === 'save') { const u = ramp(f, 1043, 1090), z = -72; c = { pos: [pathX(z) + lerp(0.6, -0.4, u), pathY(z) + lerp(2.4, 4.0, u), z + lerp(0, 2, u)], look: [pathX(z - 16), pathY(z - 16) + 0.9, z - 16], fov: 52, roll: lerp(4, -3, u) }; F = [pathX(z - 12), 0, z - 12]; }
  else { c = keyed(CAMS[S.id], f); F = FOCUS[S.id]; }
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && shotAt(k.f) === S) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(f >= 906 && f < 911 ? 0.22 * (1 - (f - 906) / 5) : 0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = F; c.shadowAt = [F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { road: 7, shop: 9, office: 9, macro: 12, parts: 0, day: 6, curve: 0 }[S.set] * (S.id === 'crash' || S.id === 'middle' ? 0 : 1), near: 0.12 }; };

// ---------- cast ----------
const CAST = {
  shaw: { outfit: 'suit', top: '#a8622e', shirt: '#fff4dc', tie: '#1f9c8a', hat: 'flatcap', hatCol: '#7d8f45', moustache: '#7a4320' },
  bowler: { outfit: 'suit', top: '#2c3a78', tie: '#ffcf30', hat: 'bowler', hatCol: '#34303c', moustache: '#4a4550' },
  top: { outfit: 'suit', top: '#7a2f8a', tie: '#ff8a1f', hat: 'tophat', glasses: 'round' },
  chief: { outfit: 'suit', top: '#a3283a', tie: '#e9edf5', hairStyle: 'bald', hair: '#e2dccf', goatee: '#e2dccf' },
  ann: { outfit: 'dress', top: '#ff6fa0', hairStyle: 'long', hair: '#f2b93a' },
  fred: { outfit: 'suit', top: '#1f9c8a', tie: '#ffcf30', hairStyle: 'hair', hair: '#d2571f' },
  tom: { outfit: 'vest', top: '#f3e3bd', hairStyle: 'spiky', hair: '#5a3420' },
  grace: { outfit: 'dress', top: '#5a6cf0', hairStyle: 'bun', hair: '#3a2320' },
  jack: { outfit: 'overalls', top: '#ff8a5a', pants: '#3d6fb5', hat: 'cap', hatCol: '#3fae5a' },
  reaper: { outfit: 'robe', top: '#5a4aa0', hat: 'hood' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0), CS = 1.25;
const talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
// ---------- Mixamo motions (motions only) driving our 2D cards ----------
const MOC = await (await fetch('mocap.json')).json();
const MJ = MOC.Talking.joints, mj = (n) => MJ.indexOf(n), r1 = (v) => Math.round(v * 10) / 10;
const mo = (clip, t, o = {}) => {
  const c = MOC[clip], n = c.frames.length - 1; let x = Math.max(0, t) * (o.speed || 1); x = o.once ? Math.min(x, n) : x % n;
  const i = Math.min(n - 1, Math.floor(x)), u = x - i, A = c.frames[i], B = c.frames[i + 1];
  const P = (j) => { const k = mj(j); return [0, 1, 2].map((d) => A[k][d] + (B[k][d] - A[k][d]) * u); };
  const F0 = c.frames[0], len = (a, b) => Math.hypot(F0[mj(a)][0] - F0[mj(b)][0], F0[mj(a)][1] - F0[mj(b)][1], F0[mj(a)][2] - F0[mj(b)][2]);
  const amp = o.amp ?? 1.35, v2 = (a, b, k) => [r1((b[0] - a[0]) * k * amp), r1(-(b[1] - a[1]) * k)], chest = P('Spine2'), out = {};
  for (const [side, pre] of [['L', 'Right'], ['R', 'Left']]) { if (o.arms === false || o['no' + side]) continue;
    const kA = 72 / len(pre + 'Arm', pre + 'ForeArm'), sh = P(pre + 'Arm'), el = P(pre + 'ForeArm'), hd = P(pre + 'Hand'); out[side] = { mo: [v2(sh, el, kA), v2(el, hd, kA)], front: hd[2] - chest[2] > 8 }; }
  const hips = P('Hips'), kL = 128 / len('LeftUpLeg', 'LeftLeg');
  const legs = o.legs === false ? null : ['Right', 'Left'].map((pre) => { const h = P(pre + 'UpLeg'), k = P(pre + 'Leg'), f = P(pre + 'Foot'); return [v2(h, k, kL), v2(k, f, kL)]; });
  const rx = Math.max(-30, Math.min(30, (hips[0] - F0[0][0]) * 2.6)), nk = P('Neck'), hd = P('Head'), lean = Math.atan2(chest[0] - hips[0], chest[1] - hips[1]) * 57.3;
  out.mo = { root: [r1(rx), r1(o.legs === false ? 0 : -(hips[1] - 97) * 3.0)], lean: r1(lean * 0.5), legs }; out.headTilt = r1((Math.atan2(hd[0] - nk[0], hd[1] - nk[1]) * 57.3) * 0.8); return out; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
const NT = '#dfe4ff'; // night tint for the cards

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cs = extra.cs || CS;
    out.push({ key: who + JSON.stringify(o) + cs, draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(cs, cs); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  const drive = (c, who, opts, s = 0.95) => A(who, { pose: 'sit', L: 'hold', R: 'hold', ...opts }, seatOf(c), { s, blob: false, tint: NT, roll: -c.rz, shadow: false });
  const cars = carsAt(f);
  switch (S.id) {
    case 'hook': drive(cars[0], 'fred', { expr: 'panic', ...(f < 5 ? { L: 'up', R: 'up' } : flap(f)), headTilt: tilt(f, 13, 0.5), blink: 0 }, 1.05); break;
    case 'crash': [['fred', 50], ['ann', 62], ['tom', 72]].forEach(([w, h], i) => { globalThis.SPIN = -f * 0.35; drive(cars[i], w, { expr: f < h ? 'panic' : 'dizzy', ...(f < h ? flap(f, i) : { L: 'hang', R: 'hang' }), headTilt: tilt(f, f < h ? 7 : 12, 0.3, i), blink: 0 }); if (f >= h) out[out.length - 1].key += f; });
      A('reaper', { expr: f < 62 ? 'sly' : 'laugh', L: 'hip', R: 'staff', propR: 'scythe', headTilt: tilt(f, 5, 0.3), blink: 0 }, [-1.2, 0.02 + (f > 62 ? 0.07 * bob() : 0), -9.9], { tint: NT, s: 0.95 }); break;
    case 'inventor': A('shaw', { expr: f < 112 ? 'smile' : 'proud', L: 'hip', R: f < 112 ? { a: 'holdUp', b: 'wave', t: osc(0.35) } : { a: 'wave', b: 'up', t: osc(0.3) }, propR: 'lantern', headTilt: tilt(f, 5, 0.2) }, [100.05, 0, -0.1]); break;
    case 'middle': A('shaw', { expr: f < 152 ? 'think' : 'beam', L: 'hip', R: 'point', look: 0.8, headTilt: tilt(f, 6, 0.3) }, [-0.9, 0.05 * bob(), -6.7], { tint: NT }); break;
    case 'dome': { const pr = f >= 191 && f < 197 || f >= 207 && f < 213; A('shaw', { expr: f < 191 ? 'smile' : pr ? 'grin' : 'laugh', L: 'hip', R: 'hold', look: tilt(f, 0.4, 0.2), headTilt: tilt(f, 6, 0.24) }, [100, pr ? -0.05 : 0, 0.15]); break; }
    case 'balls': A('shaw', { expr: f < 262 ? 'hungry' : 'proud', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.3) }, [100, 0.03 * bob(), 0.05]); break;
    case 'plant': { const h = [275, 282, 289, 296, 303].some((k) => f >= k - 3 && f < k + 1); A('shaw', { expr: f < 287 ? 'grin' : 'beam', L: f < 287 ? 'hip' : { a: 'point', b: 'wave', t: osc(0.4) }, R: h ? 'point' : 'up', propR: 'mallet', headTilt: tilt(f, 7, 0.4) }, [0.95, 0.06 * bob(), -8.4], { tint: NT }); break; }
    case 'laugh': { [['bowler', -0.78, -0.25], ['chief', 0.0, -0.4], ['top', 0.8, -0.25]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...(k === 0 ? { R: 'point', L: 'hip' } : k === 1 ? { L: { a: 'hold', b: 'wave', t: osc(0.5) }, R: 'hold' } : { L: 'point', R: 'hold' }), headTilt: tilt(f, 11, 0.55, k * 1.3), blink: 0 }, [200 + x, 0.07 * bob(k * 0.9), z]));
      A('shaw', { expr: f < 328 ? 'shock' : 'sad', L: 'hang', R: 'holdUp', propR: 'stud', headTilt: f < 328 ? 0 : tilt(f, 4, 0.12), look: -0.4 }, [200.62, 0, 1.75], { s: 0.72 }); break; }
    case 'truck': { const z = truckZ(f); A('jack', { pose: 'sit', expr: 'laugh', L: 'hold', R: { a: 'wave', b: 'up', t: osc(0.5) }, headTilt: tilt(f, 7, 0.4), blink: 0 }, [300, 2.05 + 0.03 * bob(), z + 0.62], { s: 1.0, blob: false, shadow: false }); break; }
    case 'nod': [['bowler', -0.78, -0.25, 'sly'], ['chief', 0, 0.1, 'proud'], ['top', 0.8, -0.25, 'stern']].forEach(([w, x, z, e], k) => A(w, { expr: e, L: 'hip', R: k === 1 ? 'thumb' : 'chin', headTilt: tilt(f, 6, 0.5, k) }, [200 + x, 0.04 * bob(k * 0.3), z])); break;
    case 'but': A('shaw', { expr: f < 522 ? 'sly' : 'wink', L: 'hip', R: { a: 'holdUp', b: 'wave', t: smooth(ramp(f, 502, 512)) }, propR: 'stud', headTilt: tilt(f, 7, 0.22), blink: 0 }, [100, 0, 0.1]); break;
    case 'fog': drive(cars[0], 'grace', { expr: f < 832 ? 'nervous' : 'panic', headTilt: tilt(f, 9, 0.16), look: tilt(f, 1, 0.16) }, 1.02); break;
    case 'beam': drive(cars[0], 'grace', { expr: f < 880 ? 'nervous' : 'hungry' }); break;
    case 'save': cars.forEach((c, k) => { if (k % 2 === 0) drive(c, ['fred', 'ann', 'tom', 'grace'][k / 2], { expr: ['laugh', 'proud', 'beam', 'hungry'][k / 2], R: { a: 'wave', b: 'up', t: osc(0.45, k) }, headTilt: tilt(f, 8, 0.3, k) }); }); break;
    case 'end': { const w = ramp(f, 1100, 1141); [['ann', -0.55, -9.6], ['fred', 1.5, -10.2], ['grace', -1.55, -11.2], ['tom', 0.75, -11.2]].forEach(([n, x, z], k) => A(n, { expr: k % 2 ? 'laugh' : 'proud', ...flap(f, k), headTilt: tilt(f, 6, 0.4, k) }, [x, 0.14 * bob(k), z], { tint: NT }));
      A('shaw', { expr: f < 1118 ? 'proud' : 'wink', L: 'hip', R: { a: 'wave', b: 'up', t: r1(0.5 + 0.3 * Math.sin(f * 0.3)) }, propR: 'stud', headTilt: tilt(f, 6, 0.22), blink: 0 }, [0.2, 0, -6.6], { tint: '#f4f5ff' });
      A('reaper', { expr: 'sad', ...mo('Walking', f * 1.1, { arms: false }), L: 'staff', propL: 'scythe', R: 'hang', headTilt: 10, look: 0.6, blink: 0 }, [lerp(-0.75, -1.25, w), 0, lerp(-7.0, -7.6, w)], { tint: NT, s: 0.86, roll: 0.06 }); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
// comic bang: jagged two-colour star that pops and shrinks; glint: white four-point sparkle
const star = (g, n, r0, r1, rot) => { g.beginPath(); for (let i = 0; i < n * 2; i++) { const a = rot + i * Math.PI / n, r = i % 2 ? r0 : r1 * (0.82 + 0.18 * Math.sin(i * 2.3)); g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); };
const comic = (g, t, c) => { g.translate(300, 700); const k = back(t / 0.35) * (1 - smooth((t - 0.6) / 0.4)); g.scale(Math.max(0.01, k), Math.max(0.01, k)); g.lineJoin = 'round'; g.lineWidth = 12; g.strokeStyle = '#2b1f1c';
  if (c === 'glint') { star(g, 4, 42, 230, t * 0.8); g.fillStyle = '#ffffff'; g.stroke(); g.fill(); return; }
  star(g, 11, 150, 270, 0.2); g.fillStyle = '#ff5a2e'; g.fill(); g.stroke(); star(g, 11, 90, 180, 0.35); g.fillStyle = c; g.fill(); };
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + c + t, (p) => { comic(p.g, t, c); }, [x, y, z], s)); };
  const at = (x, y, z, s, fn) => fn(x, y - 0.62 * s, z, s); // centre a burst on a point
  if (S.id === 'crash') { [[50, 2.15, -9.0], [62, 0.9, -12.0], [72, -0.6, -14.6]].forEach(([a, x, z]) => { at(x, 0.9, z, 1.3, (X, Y, Z, s) => burst(a, X, Y, Z, s, 9)); for (let i = 0; i < 6; i++) puff(a + 2 + i * 5, x + 0.25 * Math.sin(i * 2), 0.35 + i * 0.05, z, 0.8 + 0.1 * i, 18); }); }
  if (S.id === 'hook') for (let i = 0; i < 6; i++) puff(-8 + i * 7, i % 2 ? 0.9 : -0.9, -0.2, hookZ(f) - 1.2, 0.7, 14);
  if (S.id === 'plant') [275, 282, 289, 296, 303].forEach((a, i) => { puff(a, 0, -0.25, -4.7 - i * 1.7, 0.55, 14); });
  if (S.id === 'dome') { burst(197, 100, 0.75, 0.75, 0.55, 9); burst(213, 100, 0.75, 0.75, 0.45, 9); }
  if (S.id === 'balls') [[252, -0.1], [258, 0.1]].forEach(([a, x]) => burst(a, 100 + x, 1.0, 1.4, 0.22, 10, 'glint'));
  if (S.id === 'crush') { at(400.15, 0.95, 1.3, 1.35, (x, y, z, s) => burst(451, x, y, z, s, 10)); puff(452, 399, 0, 1.0, 1.6, 20); puff(454, 401, 0, 1.0, 1.6, 20); }
  if (S.id === 'parts') at(500, 0.8, 0.8, 2, (x, y, z, s) => burst(576, x, y, z, s, 0));
  if (S.id === 'wipe') [[719, -0.33], [725, 0.33], [732, -0.2], [738, 0.4]].forEach(([a, x], i) => at(400 + x + 0.1, 0.45 + (i % 2) * 0.05, 1.0, 0.5, (X, Y, Z, s) => burst(a, X, Y, Z, s, 12, 'glint')));
  if (S.id === 'back') for (const [a, x, y] of [[789, 399.45, 1.05], [794, 400.6, 0.95]]) burst(a, x, y - 0.25, 0.9, 0.4, 12, 'glint');
  if (S.id === 'back') at(400, 0.7, 1.0, 1.7, (x, y, z, s) => burst(785, x, y, z, s, 0));
  if (S.id === 'truck') for (let i = 0; i < 9; i++) { const a = 366 + i * 7; puff(a, 300 + (i % 2 ? 1.7 : -1.7), -0.1, truckZ(a) - 1, 1.5, 16); }
  return out; };
