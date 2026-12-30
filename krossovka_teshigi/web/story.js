// "Krossovka teshigi": why the top of a running shoe has one more hole. 34.6 s, 1038 frames. Word starts (frames) come from transcribe.py
import { eye, up, tongueP } from './shoe.js';
export const FPS = 30, TOTAL = 1038;
export const SHOTS = [
  { id: 'hook', a: 0, b: 60, set: 'fac' }, { id: 'belt', a: 61, b: 98, set: 'fac' }, { id: 'eyes', a: 99, b: 149, set: 'fac' }, { id: 'drill', a: 150, b: 200, set: 'fac' }, { id: 'demand', a: 201, b: 232, set: 'fac' },
  { id: 'laugh', a: 233, b: 307, set: 'shop' }, { id: 'press', a: 308, b: 358, set: 'fac' }, { id: 'decor', a: 359, b: 419, set: 'room' }, { id: 'web', a: 420, b: 486, set: 'lock' }, { id: 'tie', a: 487, b: 558, set: 'lock' },
  { id: 'hole', a: 559, b: 616, set: 'lock' }, { id: 'run', a: 617, b: 679, set: 'stad' }, { id: 'lock', a: 680, b: 744, set: 'fac' }, { id: 'pull', a: 745, b: 783, set: 'fac' }, { id: 'heel', a: 784, b: 876, set: 'tread' },
  { id: 'scrape', a: 877, b: 940, set: 'clinic' }, { id: 'blister', a: 941, b: 971, set: 'clinic' }, { id: 'nail', a: 972, b: 997, set: 'clinic' }, { id: 'heal', a: 998, b: 1037, set: 'clinic' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const rng = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };



const SX = { fac: 0, shop: 100, stad: 200, room: 300, lock: 400, clinic: 500, tread: 600 };
// ---------- where the giant sneaker stands in each shot (set-local) ----------
const pl = (x, y, z, s, yaw) => ({ x, y, z, s, yaw });
export const PL = { hook: pl(.1, .34, 0, 1.25, -1.0), eyes: pl(0, .34, 0, 1.25, -1.05), drill: pl(.45, .34, 0, 1.6, -1.15), lock: pl(0, .34, 0, 1, -1.3), pull: pl(0, .34, 0, .95, -Math.PI / 2), decor: pl(.15, .81, -.05, .82, -.75), web: pl(.1, .58, 0, 1, -.95), tie: pl(.35, .58, 0, 1, -.95), hole: pl(.1, .58, 0, 1, -.95), heel: pl(.12, .58, 0, .92, -.12) };
export const wp = (p, q) => { const c = Math.cos(p.yaw), s = Math.sin(p.yaw); return [p.x + p.s * (q[0] * c + q[2] * s), p.y + p.s * q[1], p.z + p.s * (-q[0] * s + q[2] * c)]; };
export const beltX = (i, f) => ((i * 1.15 + f * .05) % 10.35) - 5.2;
export const runZ = (f) => (f < 660 ? .15 + (f - 660) * .26 : .15 + 2.3 * easeOut((f - 660) / 26));
export const spiderY = (f) => { const top = wp(PL.web, eye(5, 1))[1]; return lerp(top - .02, top - .5, back(ramp(f, 426, 450))) + .05 * Math.sin(f * .14); };
export const slip = (f) => { const s = f < 813 ? .5 - .5 * Math.cos((f - 784) * .62) : 0, k = f < 813 ? .4 : 1; return { s, tilt: k * .09 * Math.sin(f * .5), lift: k * .09 * Math.abs(Math.sin(f * .25)) }; };
export const drillAt = (f) => { const h = wp(PL.drill, eye(5, 1, 0)), gapD = f < 162 ? .34 * (1 - smooth(ramp(f, 150, 162))) : f < 190 ? -.16 * ramp(f, 163, 190) : lerp(-.16, .42, back(ramp(f, 190, 199))), j = f > 162 && f < 191 ? .012 * Math.sin(f * 2.7) : 0; const p = [h[0] - .78 - gapD, h[1] + j, h[2] + .1]; return { p, yaw: .12, pit: j * 2, eng: [p[0] - .62, p[1] - 1.56, p[2] - .06] }; };
// the lace on side d: dangling, lifted, pushed through the extra hole (a loop stays outside), crossed through the other loop, pulled tight
const add3 = (a, x, y, z) => [a[0] + x, a[1] + y, a[2] + z];
export const lacePath = (f, d) => { const A = eye(4, d, 0), X = eye(5, d, .02), Xi = up(.322, .78, d, -.14), M = [(A[0] + X[0]) / 2, (A[1] + X[1]) / 2, (A[2] + X[2]) / 2], N = [M[0], M[1], -M[2]], T = tongueP(.35), o = (p, k, s = d) => add3(p, 0, k * .55, s * k * .9);
  const K = [
    [A, o(A, .1), add3(A, .06, .02, d * .24), [A[0] + .1, .85, d * .66], [A[0] + .15, .68, d * .7], [A[0] + .2, .5, d * .74], [A[0] + .26, .35, d * .8], [A[0] + .32, .22, d * .86], [A[0] + .4, .14, d * .92]],
    [A, o(A, .1), o(A, .3), o(M, .5), o(M, .62), o(X, .66), o(X, .56), o(X, .42), o(X, .24)],
    [A, o(A, .14), o(M, .34), o(X, .24), X, Xi, [T[0] - .02, T[1] + .16, d * .2], [T[0] + .02, T[1] + .5, d * .3], [T[0] + .1, T[1] + .75, d * .5]],
    [A, o(A, .12), o(M, .28), o(X, .18), X, Xi, [T[0] + .08, T[1] + .12, d * .02], o(N, .15, -d), [N[0] + .1, N[1] + .1, -d * .95]],
    [A, o(A, .05), o(M, .08), o(X, .07), X, Xi, [T[0] + .08, T[1] + .06, 0], o(N, .08, -d), [N[0] + .06, 1.3, -d * .84]] ];
  const u = f < 704 ? smooth(ramp(f, 682, 703)) : f < 727 ? 1 + smooth(ramp(f, 704, 726)) : f < 752 ? 2 + smooth(ramp(f, 727, 747)) : 3 + easeOut(ramp(f, 754, 771)); const i = Math.min(3, Math.floor(u)), t = u - i; return K[i].map((p, k) => lerp3(p, K[i + 1][k], t)); };

const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 22, fogFar: 90, skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.22, vig: 0.42, shadowExt: 7, bloom: 0.5, ao: 0.5, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE, ...(S.set === 'stad' ? { fogNear: 70, fogFar: 260, fog: '#cfe4ff', shadowExt: 12, az: 70, sunI: 1.9, skyTop: '#2f86ea', skyHor: '#bfe6ff' } : {}), ...(S.id === 'web' ? { sky: '#a9b8f0', hemi: 1.3, sunI: 1.15, vig: .62, gain: '#e8f0ff' } : {}), ...(S.id === 'hole' ? { sky: '#b8bcf0', hemi: 1.1, sunI: 1.1, vig: .7, gain: '#fff3d8', bloom: .9 } : {}),
  ...(S.set === 'tread' ? { sky: '#c8d4ff', hemi: 1.55, sunI: 1.9, az: 70, el: 48 } : {}), ...(S.set === 'clinic' ? { az: 100, el: 52 } : {}), ...(['lock', 'pull', 'eyes'].includes(S.id) ? { az: 80, el: 62 } : {}) });
export const worldAt = () => ({});
const k3 = (f, pos, look, fov, roll = 0) => ({ f, pos, look, fov, roll });
const EY = (id, i) => wp(PL[id], eye(i, 1)), off = (p, x, y, z) => [p[0] + x, p[1] + y, p[2] + z];
const CAMS = {
  hook: [k3(0, [.25, 1.0, 6.2], [.05, 1.95, 0], 60, -7), k3(12, [.2, 1.25, 7.2], [0, 1.5, 0], 55, -2), k3(60, [-.2, 1.45, 6.9], [0, 1.5, 0], 54, 2)],
  belt: [k3(61, [-1.2, 1.9, .5], [.35, 1.35, -3.8], 54, 4), k3(98, [.7, 2.0, .3], [0, 1.4, -3.8], 54, -3)],
  eyes: [k3(99, off(EY('eyes', 0), -.75, 1.15, 1.9), off(EY('eyes', 1), 0, 0, 0), 46, -4), k3(149, off(EY('eyes', 4), -1.15, .75, 1.75), off(EY('eyes', 5), .1, .02, 0), 42, 4)],
  drill: [k3(150, off(EY('drill', 5), -.8, .5, 4.9), off(EY('drill', 5), -.62, -.12, 0), 50, 4), k3(184, off(EY('drill', 5), -.75, .35, 4.0), off(EY('drill', 5), -.6, .0, 0), 50, 0), k3(200, off(EY('drill', 5), -.6, .3, 3.3), off(EY('drill', 5), -.25, .05, 0), 50, -3)],
  demand: [k3(201, [.2, 1.6, 6.2], [0, 1.75, 0], 50, -3), k3(232, [-.1, 1.75, 5.9], [0, 1.85, 0], 50, 2)],
  laugh: [k3(233, [.4, 1.35, 6.3], [0, 1.55, 0], 52, 3), k3(307, [-.3, 1.55, 6.6], [0, 1.65, 0], 52, -3)],
  press: [k3(308, [.6, 1.6, 6.0], [.05, 1.5, -1.2], 52, -4), k3(358, [-.4, 1.7, 5.5], [.0, 1.55, -1.2], 52, 3)],
  decor: [k3(359, [.4, 1.9, 6.9], [0, 1.65, 0], 50, 4), k3(384, [0, 1.95, 6.1], [0, 1.6, 0], 50, 0), k3(419, [-.45, 1.85, 6.5], [0, 1.7, 0], 50, -4)],
  web: [k3(420, off(EY('web', 5), -.55, .35, 2.1), off(EY('web', 5), .05, -.2, 0), 48, -3), k3(455, off(EY('web', 5), -.7, .3, 2.5), off(EY('web', 5), .1, -.12, 0), 50, 1), k3(486, off(EY('web', 5), -.5, .45, 3.3), off(EY('web', 5), .15, -.05, 0), 52, 3)],
  tie: [k3(487, [-.4, 1.9, 6.0], [-.1, 1.4, 0], 50, 3), k3(530, [-.75, 1.9, 4.6], [-.2, 1.4, 0], 50, -2), k3(558, [-.4, 1.85, 5.6], [-.1, 1.42, 0], 50, 1)],
  hole: [k3(559, off(EY('hole', 5), -1.1, .8, 4.4), off(EY('hole', 5), .1, .05, 0), 50, 3), k3(592, off(EY('hole', 5), -1.2, .6, 1.75), off(EY('hole', 5), 0, 0, 0), 44, -3), k3(616, off(eye5n('hole', .5), 0, 0, 0), EY('hole', 5), 26, -9)],
  run: [k3(617, [-.5, .85, 3.4], [0, 1.5, -6], 58, -5), k3(655, [.2, 1.1, 5.2], [0, 1.6, 0], 54, 0), k3(679, [.5, 1.2, 6.4], [0, 1.7, 1.5], 52, 3)],
  lock: [k3(680, [-.8, 2.75, 3.1], [0, 1.25, .1], 48, 4), k3(712, [.5, 2.75, 2.2], [0, 1.45, -.15], 48, -2), k3(744, [-.25, 2.95, 2.0], [0, 1.55, -.2], 50, 3)],
  pull: [k3(745, [.3, 2.3, 6.8], [0, 1.45, 0], 52, -3), k3(783, [-.15, 2.1, 7.5], [0, 1.65, 0], 52, 2)],
  heel: [k3(784, [-.7, 1.7, 5.0], [-.4, 1.4, 0], 50, -4), k3(814, [-.75, 1.55, 3.9], [-.4, 1.3, 0], 50, 2), k3(876, [.1, 1.75, 6.0], [.1, 1.5, 0], 50, -2)],
  scrape: [k3(877, [-1.0, 1.7, 6.6], [0, 1.45, 0], 52, 3), k3(899, [-2.9, 1.5, 3.3], [-.75, .95, -.3], 50, -2), k3(940, [-2.55, 1.35, 2.5], [-.85, .95, -.35], 50, 3)],
  blister: [k3(941, [-.1, 1.5, 4.0], [.25, .8, .5], 46, -4), k3(971, [.2, 1.25, 3.1], [.3, .85, .6], 46, 3)],
  nail: [k3(972, [2.2, 1.75, 3.9], [.9, .95, .8], 46, 4), k3(997, [1.75, 1.45, 3.2], [.85, .85, .85], 44, -3)],
  heal: [k3(998, [.3, 1.7, 7.0], [.05, 1.3, .3], 54, -3), k3(1037, [-.1, 1.8, 7.5], [0, 1.65, 0], 54, 2)] };
function eye5n(id, k) { const a = eye(5, 1, 0), b = up(.322, .6, 1, .1), n = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...n); return wp(PL[id], a.map((v, i) => v + n[i] / l * k)); }
const FOCUS = { hook: [0, 1.2, .6], belt: [.2, 1, -3.4], eyes: EY('eyes', 3), drill: EY('drill', 5), demand: [0, 1.5, .8], laugh: [0, 1.2, .9], press: [0, 1.2, -.9], decor: [0, 1.4, .3], web: EY('web', 5), tie: EY('tie', 4), hole: EY('hole', 5), run: [0, 1.2, 1], lock: [0, 1.5, -.1], pull: [0, 1.4, .2], heel: [-.3, 1.2, .3], scrape: [-.8, 1, .2], blister: [.3, .8, .8], nail: [1, .7, 1.1], heal: [0, 1.2, .6] };
const KICKS = [{ f: 8, a: .07 }, { f: 191, a: .03 }, { f: 212, a: .025 }, ...[312, 319, 326, 333, 340, 347, 352, 357].map((f) => ({ f, a: .018 })), { f: 373, a: .02 }, { f: 541, a: .015 }, { f: 660, a: .03 }, { f: 771, a: .04 }, { f: 815, a: .03 }, { f: 957, a: .015 }, { f: 1017, a: .025 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};

export const camAt = (f) => { const S = shotAt(f), X = SX[S.set], c = keyed(CAMS[S.id], f); if (S.id === 'run') { const z = runZ(f); c.pos[2] = Math.min(z + lerp(4.3, 5.0, ramp(f, 617, 655)), lerp(5.2, 6.4, ramp(f, 658, 679))); c.look = [c.look[0], c.look[1], z]; }
  c.pos = [X + c.pos[0] + .012 * Math.sin(f * .13), c.pos[1] + .010 * Math.sin(f * .17 + 1), c.pos[2]]; c.look = [X + c.look[0], c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? .07 * (1 - (f - s.a) / 2) : 0)), S.id === 'hole' ? .95 * ramp(f, 604, 616) ** 2 : 0, S.id === 'run' ? .8 * (1 - ramp(f, 617, 624)) : 0);
  const F = FOCUS[S.id]; c.F = [X + F[0], F[1], F[2]]; c.shadowAt = [X + F[0], 0, S.id === 'run' ? runZ(f) : F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'stad' ? 0 : ['web', 'hole', 'eyes', 'lock'].includes(S.id) ? 9 : 6, near: .12 }; };
const CAST = {
  eng: { outfit: 'lab', shirt: '#36c2b0', tie: '#f23a2c', hat: 'hardhat', hatCol: '#ff8a1f', glasses: 'round' },
  wA: { outfit: 'vest', top: '#2b3f9a', hat: 'hardhat', hatCol: '#ffffff', moustache: '#5a3420' }, wB: { outfit: 'vest', top: '#36c2b0', hat: 'hardhat', hatCol: '#f5c02e', hairStyle: 'pigtails', hair: '#2a1f24' },
  dir: { outfit: 'suit', top: '#8a2f5a', tie: '#ffc928', hairStyle: 'bald', hair: '#cfd2dc', moustache: '#cfd2dc' },
  c1: { outfit: 'trench', top: '#d9a057', tie: '#2f9be8', hat: 'fedora', hatCol: '#7a4a2e' }, c2: { outfit: 'dress', top: '#1fa88f', hairStyle: 'pigtails', hair: '#e0562a' }, c3: { outfit: 'hoodie', top: '#ff8a1f', hat: 'beanie', hatCol: '#2f9be8', print: '#ffffff' }, c4: { outfit: 'tee', top: '#e8344a', pants: '#2b3f9a', hairStyle: 'spiky', hair: '#ffd34a' },
  diva: { outfit: 'dress', top: '#ff3f6a', hairStyle: 'curly', hair: '#ffd34a', glasses: 'aviator' }, pal: { outfit: 'dress', top: '#5a5ae0', hairStyle: 'bun', hair: '#4a2a5a' },
  lazy: { outfit: 'hoodie', top: '#8a4fe0', hat: 'beanie', hatCol: '#ffc928' }, pas: { outfit: 'tee', top: '#f23a2c', pants: '#2a2433', hairStyle: 'hair', hair: '#d9a441' },
  r1: { outfit: 'sport', top: '#ffd21f', sash: '#f23a2c', hat: 'headband', hairUnder: 'spiky', hair: '#3a2418', hatCol: '#f23a2c', shoes: '#f23a2c' }, r2: { outfit: 'sport', top: '#36c2b0', pants: '#1d3a5a', hairStyle: 'bun', hair: '#a8421f', shoes: '#ffffff' }, r3: { outfit: 'sport', top: '#ff5fa2', pants: '#4a2a8a', hat: 'headband', hairUnder: 'curly', hair: '#1f1a20', hatCol: '#ffffff', shoes: '#36e0ff' } };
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
// front-view sprint: knees pump up, arms swing the other way
const sprint = (f, k = 0) => { const a = f * .62 + k, L = Math.max(0, Math.sin(a)), R = Math.max(0, -Math.sin(a)), leg = (s, u) => [[r1(s * (4 + 20 * u)), r1(124 * (1 - .62 * u))], [r1(-s * 8 * u), r1(124 * (1 - .45 * u))]]; const arm = (s, u) => ({ mo: [[r1(s * (44 - 8 * u)), r1(52 - 26 * u)], [r1(-s * (8 + 26 * u)), r1(10 - 74 * u)]], front: u > .5 }); return { L: arm(-1, R), R: arm(1, L), mo: { root: [0, r1(-26 * Math.abs(Math.cos(a)))], lean: r1(4 * Math.sin(a)), legs: [leg(-1, L), leg(1, R)] } }; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
export const actorsAt = (f, T) => {
  const S = shotAt(f), X = SX[S.set], out = [];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = extra.cy ?? 975, cs = extra.cs || CS;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(cs, cs); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: X + pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * .4 + k)), osc = (w, k = 0) => r1(.5 + .5 * Math.sin(f * w + k)), hop = (a, h, n) => { const t = (f - a) / n; return t > 0 && t < 1 ? h * 4 * t * (1 - t) : 0; };
  switch (S.id) {
    case 'hook': { const h = f >= 8, e = hop(8, .75, 13);
      A('eng', { expr: f < 8 ? 'laugh' : f < 40 ? 'proud' : 'grin', ...(f < 34 ? { L: 'up', R: 'up' } : { L: 'point', R: { a: 'thumb', b: 'wave', t: osc(.5) } }), headTilt: tilt(f, 6, .32) }, [1.02, .34 + e * .5, 1.5], { g0: .34 });
      A('wA', { expr: h && f < 34 ? 'panic' : f < 8 ? 'shock' : 'hungry', ...(f < 36 ? flap(f) : { L: 'hip', R: 'point' }), headTilt: tilt(f, 7, .4) }, [-1.12, .34 + e, 1.4], { g0: .34, roll: h ? .3 * Math.exp(-(f - 8) / 9) : 0 }); break; }
    case 'belt': A('wA', { expr: 'smile', L: { a: 'hold', b: 'point', t: osc(.3) }, R: 'hold', headTilt: tilt(f, 6, .25) }, [-.72, .12, -4.75]); A('eng', { expr: 'think', L: 'hip', R: { a: 'chin', b: 'holdUp', t: osc(.2) }, look: -.7, headTilt: tilt(f, 5, .22) }, [.85, .12, -4.75]); break;
    case 'drill': { const d = drillAt(f); A('eng', { expr: f < 191 ? (f < 163 ? 'sly' : 'angry') : 'laugh', L: f < 191 ? 'hip' : 'up', R: 'point', look: .8, headTilt: f > 162 && f < 191 ? tilt(f, 2.5, 2.3) : tilt(f, 6, .4) }, d.eng, { g0: -3, blob: false }); break; }
    case 'demand': { A('eng', { expr: f < 210 ? 'angry' : 'chomp', L: 'hip', R: f < 212 ? { a: 'wave', b: 'up', t: osc(.6) } : { a: 'point', b: 'wave', t: osc(.5) }, look: .7, talk: talk(f, 202, 230), headTilt: tilt(f, 7, .45) }, [-.95, 0, 1.1]); A('dir', { expr: f < 214 ? 'bored' : 'shock', L: f < 214 ? 'hip' : 'up', R: f < 214 ? 'chin' : 'up', look: -.7, headTilt: tilt(f, 5, .3) }, [.95, .05 * (f > 214 ? bob() : 0), .45]); break; }
    case 'laugh': { [['c1', -1.05, 1.1, 0], ['c2', 1.08, 1.1, 1], ['c3', -.86, -.85, 2], ['c4', .92, -.85, 3]].forEach(([w, x, z, k]) => { const p = Math.floor((f - 233 + k * 9) / 17) % 2; A(w, { expr: p || k > 1 ? 'laugh' : 'grin', ...(x < 0 ? { R: p ? 'point' : 'hold', L: p ? 'hip' : 'hold' } : { L: p ? 'point' : 'hold', R: p ? 'hip' : 'hold' }), headTilt: r1(9 * Math.sin(f * .5 + k * 1.6)), squash: r1(3 * Math.sin(f * .75 + k)) / 100 }, [x, .09 * bob(k * 1.3), z]); }); break; }
    case 'press': A('wA', { expr: f < 326 ? 'shock' : 'panic', ...flap(f), headTilt: tilt(f, 8, .5) }, [-1.22, 0, .1]); A('wB', { expr: f < 336 ? 'nervous' : 'think', ...mo('Shrugging', (f - 312) * 1.2), headTilt: tilt(f, 7, .3, 1) }, [1.25, 0, .05]); break;
    case 'decor': A('diva', { expr: f < 380 ? 'smugsmile' : 'laugh', R: f < 376 ? 'point' : { a: 'wave', b: 'up', t: osc(.4) }, L: 'hip', headTilt: tilt(f, 8, .26) }, [-1.08, 0, 1.0]); A('pal', { expr: 'bliss', L: { a: 'mouth', b: 'up', t: f < 374 ? 0 : osc(.4, 1) }, R: { a: 'mouth', b: 'up', t: f < 374 ? 0 : osc(.4, 2) }, headTilt: tilt(f, 8, .26, 1.5) }, [1.15, .07 * bob(), .85]); break;
    case 'web': { [['pas', 424, 462, -1], ['r2', 440, 482, 1]].forEach(([w, a, b, s], k) => { const t = ramp(f, a, b); if (t > 0 && t < 1) A(w, { expr: k ? 'bored' : 'smugsmile', ...run(f, -s, k), look: -s, headTilt: tilt(f, 5, .3, k) }, [s * lerp(2.3, -2.3, t), .04 * bob(k), -1.35]); }); break; }
    case 'tie': A('lazy', { expr: f < 535 ? 'think' : 'bored', ...(f < 535 ? { L: 'chin', R: { a: 'point', b: 'holdUp', t: osc(.25) } } : mo('Shrugging', (f - 532) * 1.3)), look: .8, headTilt: f < 535 ? tilt(f, 6, .2) : tilt(f, 10, .3) }, [-1.12, 0, .7]); break;
    case 'run': { const z = runZ(f), win = f >= 662; [['r2', -1.35, -2.2, 1.4], ['r3', 1.4, -3.1, 2.7]].forEach(([w, x, dz, k]) => A(w, { expr: 'pain', ...sprint(f, k), headTilt: tilt(f, 5, .6, k) }, [x, 0, z + dz - (f > 660 ? (f - 660) * -.02 : 0)])); A('r1', { expr: win ? 'laugh' : 'beam', ...sprint(f), ...(win ? { L: 'up', R: 'up' } : {}), headTilt: tilt(f, 5, .62) }, [0, win ? hop(664, .35, 14) : 0, z]); break; }
    case 'pull': { const t = easeOut(ramp(f, 754, 771)), j = f > 756 && f < 772 ? .02 * Math.sin(f * 2.2) : 0; [['r1', -1], ['r3', 1]].forEach(([w, s], k) => A(w, { expr: f < 771 ? 'pain' : 'laugh', ...(s < 0 ? { R: 'point', L: 'point' } : { L: 'point', R: 'point' }), look: -s, headTilt: r1(s * 6 + 3 * Math.sin(f * .7 + k)), ...(s < 0 ? { L: f < 771 ? 'hold' : 'up' } : { R: f < 771 ? 'hold' : 'up' }) }, [s * (1.12 + .14 * t + j), .34, .15], { g0: .34, roll: -s * .16 * t })); break; }
    case 'scrape': A('r1', { expr: f < 899 ? 'nervous' : 'pain', ...(f < 899 ? { L: 'hip', R: 'chin' } : flap(f)), look: -.4, headTilt: tilt(f, 8, .4) }, [1.15, 0, -1.7]); break;
    case 'blister': A('r1', { expr: 'panic', ...flap(f), headTilt: tilt(f, 8, .5) }, [1.05, .3, -1.2], { g0: .3 }); break;
    case 'nail': A('r1', { expr: 'dizzy', L: 'up', R: 'up', headTilt: tilt(f, 9, .4) }, [.75, .3, -1.2], { g0: .3 }); globalThis.SPIN = -f * .35; out[0].key += f; break;
    case 'heal': { const u = f > 1016; A('r1', { expr: u ? 'laugh' : 'hungry', ...(u ? { L: 'up', R: 'up' } : { L: 'hip', R: 'point' }), headTilt: tilt(f, 7, .4) }, [-1.02, u ? .42 * Math.abs(Math.sin((f - 1016) * .28)) : 0, 1.7]); A('eng', { expr: u ? 'proud' : 'grin', L: u ? 'hip' : 'point', R: u ? 'thumb' : 'hip', headTilt: tilt(f, 6, .3) }, [1.1, 0, 1.6]); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), X = SX[S.set], out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };

  // a burst centred on a world point (the card origin sits at its lower edge)
  const pop = (a, p, s, n = 10) => burst(a, X + p[0], p[1] - .62 * s, p[2], s, n), dust = (a, x, z, s = 1, n = 16, y = 0) => puff(a, X + x, z, s, n, y);
  if (S.id === 'hook') { [[-1.5, 1.1], [1.4, .9], [-.5, 2.1], [.7, 2.2], [-2, .2], [1.9, .1]].forEach(([x, z], i) => dust(8 + (i % 3), x, z, 1.5, 20, .2)); }
  if (S.id === 'drill') pop(191, off(EY('drill', 5), 0, 0, .35), .8, 11);
  if (S.id === 'press') [312, 319, 326, 333, 340, 347, 352, 357].forEach((a, i) => pop(a, [(i % 3 - 1) * .3, 1.75, -.35], .4, 6));
  if (S.id === 'decor') pop(373, off(EY('decor', 5), -.1, .1, .35), .6, 9);
  if (S.id === 'tie') dust(541, .05, .75, .5, 12, .6);
  if (S.id === 'pull') pop(771, [0, 2.95, .1], .9, 11);
  if (S.id === 'heel') pop(815, off(wp(PL.heel, [-1.1, .75, .5]), 0, 0, .3), .7, 11);
  if (S.id === 'heal') { const Q = pl(0, .3, 0, 1, -.55); [[1000, [-1.13, .6, .35]], [1007, [.62, .4, .6]], [1014, [1.35, .3, .35]]].forEach(([a, q]) => { const p = wp(Q, q); dust(a, p[0], p[2] + .1, .8, 14, p[1] - .75); pop(a, off(p, 0, 0, .15), .5, 9); }); }
  return out; };
