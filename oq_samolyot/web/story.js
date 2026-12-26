// "Oq samolyot": why airliners are painted plain white. 41.25 s, 1238 frames at 30 fps.
export const FPS = 30, TOTAL = 1238;
// key frames, taken from the spoken words
export const K = { sheet: 56, pBright: 82, pBlack: 100, pGold: 117, cross: 158, white: [226, 266], slam: 325, sec: [620, 634, 648], hit: 743,
  crack: [-1.15, 3.05], oil: [0.05, 3.3], bird: [1.2, 2.85], crackT: 876, oilT: 899, birdT: 944, ring: [964, 973, 982], color: [1026, 1062], cans: 1077 };
export const SHOTS = [
  { id: 'hook', a: 0, b: 45, set: 'hangar' }, { id: 'design', a: 46, b: 81, set: 'studio' }, { id: 'pics', a: 82, b: 157, set: 'studio' }, { id: 'reject', a: 158, b: 182, set: 'studio' },
  { id: 'order', a: 183, b: 225, set: 'hangar' }, { id: 'white', a: 226, b: 282, set: 'hangar' }, { id: 'market', a: 283, b: 337, set: 'meet' }, { id: 'sky', a: 338, b: 380, set: 'sky' }, { id: 'ignore', a: 381, b: 436, set: 'apron' },
  { id: 'rival', a: 437, b: 496, set: 'apron' }, { id: 'magnet', a: 497, b: 551, set: 'apron' }, { id: 'eng', a: 552, b: 610, set: 'hangar' }, { id: 'secret', a: 611, b: 675, set: 'vault' },
  { id: 'sun', a: 676, b: 709, set: 'apron' }, { id: 'rays', a: 710, b: 756, set: 'apron' }, { id: 'hot', a: 757, b: 787, set: 'apron' }, { id: 'cool', a: 788, b: 807, set: 'apron' },
  { id: 'walk', a: 808, b: 861, set: 'skin' }, { id: 'crack', a: 862, b: 896, set: 'skin' }, { id: 'oil', a: 897, b: 930, set: 'skin' }, { id: 'bird', a: 931, b: 961, set: 'skin' }, { id: 'spot', a: 962, b: 1015, set: 'skin' },
  { id: 'color', a: 1016, b: 1064, set: 'hangar' }, { id: 'scale', a: 1065, b: 1147, set: 'scale' }, { id: 'money', a: 1148, b: 1182, set: 'apron' }, { id: 'fuel', a: 1183, b: 1212, set: 'apron' }, { id: 'end', a: 1213, b: 1237, set: 'apron' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const OX = { hangar: 0, studio: 200, meet: 400, sky: 600, apron: 800, vault: 1000, skin: 1200, scale: 1400 };
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t, lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t)), ramp = (f, a, b) => clamp((f - a) / (b - a));
const BASE = { az: 62, el: 52, sky: '#dfe6ff', ground: '#9a93b0', hemi: 1.7, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 40, fogFar: 160, skyTop: '#2f8bf0', skyHor: '#c9ecff', sat: 1.24, vig: 0.42, shadowExt: 14, bloom: 0.4, ao: 0.45, rim: 0.12 };
export const lightFor = (S, f) => ({ ...BASE,
  ...(S.set === 'studio' || S.set === 'meet' ? { shadowExt: 7 } : {}), ...(S.set === 'apron' ? { fog: '#cfeaff', fogNear: 70, fogFar: 300, shadowExt: 15, sunI: 1.9 } : {}), ...(S.set === 'sky' ? { fog: '#bfe4ff', fogNear: 50, fogFar: 130, ground: '#b9cdf0', shadowExt: 8 } : {}),
  ...(S.id === 'eng' ? { sky: '#a9b4f0', hemi: 1.2, sunI: 1.1, vig: 0.72, gain: '#eaf0ff' } : {}), ...(S.set === 'vault' ? { sky: '#aab4ff', ground: '#503a80', hemi: 1.45, sunI: 1.3, vig: 0.62, bloom: 0.9, shadowExt: 7 } : {}),
  ...(S.id === 'sun' || S.id === 'hot' ? { gain: '#ffeec8', sun: '#ffd890', skyTop: '#ff9a4a', skyHor: '#ffe6a0', fog: '#ffe0a0', bloom: 0.8 } : {}), ...(S.id === 'rays' ? { az: 125, el: 55, sun: '#ffe6a8' } : {}), ...(S.id === 'hot' ? { vig: 0.55 } : {}),
  ...(S.set === 'skin' ? { shadowExt: 6, az: 70, el: 40, ao: 0.3 } : {}), ...(S.set === 'scale' ? { shadowExt: 9 } : {}) });
export const worldAt = () => ({});
const CAMS = {
  hook: [ { f: 0, pos: [0.75, 4.75, -1.5], look: [0, 5.05, -5.8], fov: 46, roll: -8 }, { f: 8, pos: [0.75, 4.7, -1.1], look: [0, 5.0, -5.8], fov: 46, roll: -5 }, { f: 45, pos: [-0.8, 1.5, 9.2], look: [0, 3.5, -4], fov: 57, roll: 1 } ],
  design: [ { f: 46, pos: [0.7, 1.3, 7.6], look: [0, 1.5, 0.4], fov: 50, roll: 4 }, { f: 81, pos: [-0.15, 1.6, 6.9], look: [0, 1.5, 0.4], fov: 50, roll: -1 } ],
  pics: [ { f: 82, pos: [-2.4, 1.7, 6.3], look: [-2.1, 1.75, 0.8], fov: 44, roll: -4 }, { f: 96, pos: [-1.9, 1.7, 5.9], look: [-1.9, 1.75, 0.8], fov: 44, roll: -1 }, { f: 103, pos: [-0.1, 1.7, 5.8], look: [0, 1.75, 0.8], fov: 44, roll: 2 }, { f: 114, pos: [0.3, 1.7, 5.6], look: [0.1, 1.75, 0.8], fov: 44, roll: 1 }, { f: 121, pos: [2.0, 1.7, 5.8], look: [2.1, 1.75, 0.8], fov: 44, roll: -3 }, { f: 136, pos: [2.3, 1.75, 5.7], look: [2.1, 1.75, 0.8], fov: 44, roll: -1 }, { f: 157, pos: [0, 2.0, 9.4], look: [0, 1.75, 0.5], fov: 54, roll: 2 } ],
  reject: [ { f: 158, pos: [0.5, 1.35, 8.6], look: [0, 1.6, 0.8], fov: 50, roll: -4 }, { f: 182, pos: [0.0, 1.5, 7.8], look: [0, 1.65, 0.8], fov: 50, roll: 2 } ],
  order: [ { f: 183, pos: [1.8, 1.2, 10.4], look: [0.1, 2.35, -1], fov: 56, roll: 4 }, { f: 225, pos: [-0.4, 1.5, 10.0], look: [0, 2.4, -1], fov: 55, roll: -1 } ],
  white: [ { f: 226, pos: [-3.2, 2.0, 9.4], look: [0, 2.7, -4], fov: 58, roll: -3 }, { f: 262, pos: [2.2, 3.0, 11.4], look: [0, 2.7, -4], fov: 56, roll: 2 }, { f: 270, pos: [1.0, 1.9, 9.6], look: [0.1, 2.0, 0], fov: 50, roll: 0 }, { f: 282, pos: [0.4, 1.7, 8.8], look: [0.05, 1.9, 0], fov: 48, roll: -2 } ],
  market: [ { f: 283, pos: [0.6, 1.7, 9.6], look: [0, 1.5, 2.6], fov: 48, roll: 4 }, { f: 322, pos: [-0.1, 1.75, 8.8], look: [0, 1.5, 2.6], fov: 47, roll: 0 }, { f: 337, pos: [-0.2, 1.6, 8.2], look: [0, 1.5, 2.6], fov: 47, roll: -3 } ],
  sky: [ { f: 338, pos: [4.0, 2.2, 9.4], look: [0.1, 0.9, 0], fov: 50, roll: -5 }, { f: 380, pos: [-3.4, 1.7, 9.8], look: [0, 0.8, 0], fov: 50, roll: 5 } ],
  ignore: [ { f: 381, pos: [-0.5, 0.95, 7.0], look: [0, 3.4, -3], fov: 60, roll: 3 }, { f: 436, pos: [0.4, 1.15, 6.4], look: [0, 3.2, -3], fov: 60, roll: -2 } ],
  rival: [ { f: 437, pos: [-1.6, 1.0, 8.4], look: [0, 2.5, -2], fov: 58, roll: -6 }, { f: 450, pos: [-1.0, 1.2, 9.0], look: [0, 2.45, -2], fov: 56, roll: -2 }, { f: 496, pos: [0.8, 1.6, 9.8], look: [0.1, 2.45, -2], fov: 55, roll: 2 } ],
  magnet: [ { f: 497, pos: [-0.5, 1.5, 9.8], look: [0, 2.0, 0], fov: 52, roll: 4 }, { f: 551, pos: [0.3, 1.8, 10.2], look: [0, 2.05, 0], fov: 52, roll: -3 } ],
  eng: [ { f: 552, pos: [1.6, 1.3, 9.6], look: [0, 1.9, 0], fov: 52, roll: -4 }, { f: 610, pos: [-0.2, 1.5, 7.2], look: [0, 1.5, 1], fov: 48, roll: 1 } ],
  secret: [ { f: 611, pos: [-0.35, 1.6, 8.5], look: [-0.05, 1.75, -0.5], fov: 50, roll: 4 }, { f: 652, pos: [0.4, 1.8, 8.2], look: [0, 1.8, -0.5], fov: 50, roll: -1 }, { f: 675, pos: [0.1, 1.75, 7.6], look: [0, 1.75, -0.5], fov: 50, roll: 1 } ],
  sun: [ { f: 676, pos: [0.5, 1.6, 7.6], look: [0, 6.9, -6], fov: 44, roll: -5 }, { f: 709, pos: [-0.6, 1.8, 11.6], look: [0, 5.4, -6], fov: 52, roll: 3 } ],
  rays: [ { f: 710, pos: [2.6, 1.8, 10.4], look: [0.0, 4.6, -7], fov: 58, roll: 4 }, { f: 756, pos: [-0.6, 2.2, 10.0], look: [0.3, 4.6, -7], fov: 58, roll: -2 } ],
  hot: [ { f: 757, pos: [-1.6, 4.9, -0.9], look: [-2.0, 2.75, -8], fov: 56, roll: -5 }, { f: 787, pos: [-2.5, 4.5, -0.6], look: [-2.2, 2.85, -8], fov: 56, roll: 3 } ],
  cool: [ { f: 788, pos: [0.8, 1.5, 7.8], look: [0.1, 1.8, -1], fov: 55, roll: 3 }, { f: 807, pos: [0.2, 1.6, 8.3], look: [0.1, 1.9, -1], fov: 55, roll: -1 } ],
  walk: [ { f: 808, pos: [-3.0, 1.7, 6.8], look: [-2.2, 1.95, 0], fov: 52, roll: 4 }, { f: 861, pos: [0.0, 1.8, 6.2], look: [-0.3, 2.0, 0], fov: 52, roll: -2 } ],
  crack: [ { f: 862, pos: [-0.3, 2.3, 5.0], look: [-1.05, 2.75, 0], fov: 46, roll: -4 }, { f: 874, pos: [-1.0, 2.85, 3.7], look: [-1.15, 3.0, 0], fov: 44, roll: 0 }, { f: 896, pos: [-1.15, 2.95, 3.1], look: [-1.15, 3.02, 0], fov: 42, roll: 3 } ],
  oil: [ { f: 897, pos: [0.5, 2.5, 4.2], look: [0.1, 2.75, 0], fov: 48, roll: 5 }, { f: 930, pos: [-0.1, 1.9, 4.7], look: [0.1, 2.2, 0], fov: 50, roll: -2 } ],
  bird: [ { f: 931, pos: [2.0, 2.5, 5.8], look: [1.0, 2.75, 0], fov: 50, roll: -5 }, { f: 943, pos: [1.7, 2.6, 5.3], look: [1.15, 2.8, 0], fov: 48, roll: -2 }, { f: 961, pos: [1.3, 2.7, 4.4], look: [1.2, 2.8, 0], fov: 46, roll: 2 } ],
  spot: [ { f: 962, pos: [0.4, 2.2, 6.9], look: [0.03, 2.4, 0], fov: 52, roll: 4 }, { f: 1015, pos: [-0.1, 2.1, 6.7], look: [0.03, 2.35, 0], fov: 52, roll: -1 } ],
  color: [ { f: 1016, pos: [2.8, 1.7, 9.4], look: [0, 2.6, -4], fov: 58, roll: 4 }, { f: 1064, pos: [-2.2, 2.6, 11.0], look: [0, 2.7, -4], fov: 57, roll: -3 } ],
  scale: [ { f: 1065, pos: [0.35, 2.0, 12.9], look: [0, 3.5, 0], fov: 50, roll: -4 }, { f: 1100, pos: [0.2, 2.6, 13.6], look: [0, 3.8, 0], fov: 51, roll: 1 }, { f: 1147, pos: [-0.8, 2.2, 13.0], look: [0, 3.6, 0], fov: 51, roll: 3 } ],
  money: [ { f: 1148, pos: [-1.4, 1.3, 7.2], look: [-0.2, 1.8, 0], fov: 52, roll: -5 }, { f: 1182, pos: [0.4, 1.9, 8.8], look: [0.15, 2.1, 0], fov: 53, roll: 2 } ],
  fuel: [ { f: 1183, pos: [0.4, 1.7, 9.4], look: [0.1, 2.3, -1], fov: 55, roll: 4 }, { f: 1212, pos: [-0.3, 1.6, 8.6], look: [0.1, 2.2, -1], fov: 54, roll: -2 } ],
  end: [ { f: 1213, pos: [0.5, 1.0, 8.0], look: [0, 2.8, 0], fov: 58, roll: -3 }, { f: 1237, pos: [0, 1.15, 7.2], look: [0, 2.75, 0], fov: 57, roll: 1 } ], };
const FOCUS = { hook: [0, 4.5, -4.5], design: [0, 1.5, 0.6], pics: [0, 1.6, 0.8], reject: [0, 1.4, 1.6], order: [0, 1, 2], white: [0, 2, -2], market: [0, 1.4, 3], sky: [0, 1, 0], ignore: [0, 1.4, 1.5], rival: [0, 1.4, 1.5], magnet: [0, 1.4, 0.4], eng: [0, 1.4, 2.6], secret: [0, 1.4, 0], sun: [0, 7, -6], rays: [0, 2.5, -4], hot: [0, 2.5, -4], cool: [0, 1, 1], walk: [0, 1.4, 1.4], crack: [-0.85, 3, 0.1], oil: [0.1, 2.6, 0.1], bird: [1, 2.8, 0.1], spot: [0, 2, 0.8], color: [0, 2, -2], scale: [0, 3.6, 1], money: [0, 1.4, 1], fuel: [0, 1.4, 0.8], end: [0, 1.4, 1.4] };
const KICKS = [{ f: 82, a: 0.015 }, { f: 162, a: 0.03 }, { f: 166, a: 0.03 }, { f: 170, a: 0.03 }, { f: 325, a: 0.035 }, { f: 620, a: 0.012 }, { f: 634, a: 0.012 }, { f: 648, a: 0.016 }, { f: 743, a: 0.02 }, { f: 757, a: 0.02 }, { f: 888, a: 0.012 }, { f: 944, a: 0.045 }, { f: 1140, a: 0.035 }, { f: 1117, a: 0.02 }];
const keyed = (Q, f) => { if (f <= Q[0].f) return { ...Q[0] }; if (f >= Q[Q.length - 1].f) return { ...Q[Q.length - 1] };
  for (let i = 0; i < Q.length - 1; i++) if (f >= Q[i].f && f <= Q[i + 1].f) { const u = (f - Q[i].f) / (Q[i + 1].f - Q[i].f), t = Q.length === 2 ? u * 0.55 + smooth(u) * 0.45 : smooth(u), a = Q[i], b = Q[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; } };
export const camAt = (f) => { const S = shotAt(f), ox = OX[S.set], c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + ox + 0.014 * Math.sin(f * 0.13), c.pos[1] + 0.012 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [c.look[0] + ox, c.look[1], c.look[2]]; c.roll = c.roll || 0;
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look[1] += s * 2; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  const F = FOCUS[S.id]; c.F = [F[0] + ox, F[1], F[2]]; c.shadowAt = [c.F[0], S.id === 'hook' ? 2 : 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['studio', 'meet', 'vault'].includes(S.set) || S.id === 'eng' ? 8 : 0, near: 0.12 }; };
export const CAST = {
  boss: { outfit: 'suit', top: '#d11f45', tie: '#ffd23f', shirt: '#ffffff', hairStyle: 'hair', hair: '#cfd6e2', moustache: '#c3cbd8' },
  dizA: { outfit: 'apron', top: '#19a7b5', hat: 'flatcap', hatCol: '#e0356f', hair: '#3a2a22', goatee: '#3a2a22' }, dizB: { outfit: 'dress', top: '#ff9a1f', hairStyle: 'long', hair: '#7b3fe0', glasses: 'round' },
  mark: { outfit: 'dress', top: '#e8342c', hairStyle: 'bun', hair: '#1f1a28' }, marB: { outfit: 'school', top: '#8fd0ff', tie: '#7b4fe8', pants: '#3a4a8a', hairStyle: 'curly', hair: '#d9662a' }, marC: { outfit: 'hoodie', top: '#ff6fae', hairStyle: 'bald', hair: '#b88a5a', glasses: 'round' },
  rival: { outfit: 'suit', top: '#6a2fd0', tie: '#ffe23f', shirt: '#fff0b8', hat: 'tophat', hair: '#1a1420', moustache: '#1a1420' },
  engA: { outfit: 'overalls', top: '#ffffff', pants: '#2f6fe0', hat: 'hardhat', hatCol: '#ffd21e' }, engB: { outfit: 'vest', top: '#3a4a7a', hat: 'hardhat', hatCol: '#ff7a1f', moustache: '#5a3420' },
  painA: { outfit: 'overalls', top: '#ffe9b0', pants: '#e9eef6', hat: 'cap', hatCol: '#3fbf5a' }, painB: { outfit: 'overalls', top: '#8fe0d0', pants: '#e9eef6', hat: 'cap', hatCol: '#ff4fa0' },
  p1: { outfit: 'tee', top: '#3fbf5a', pants: '#2f4a8a', hairStyle: 'spiky', hair: '#2a1d1a' }, p2: { outfit: 'dress', top: '#19c3c9', hairStyle: 'long', hair: '#c9762a' }, p3: { outfit: 'hoodie', top: '#ffb71a', hat: 'beanie', hatCol: '#7b4fe8' }, p4: { outfit: 'school', top: '#ff8fb8', pants: '#7b3fe0', hairStyle: 'pigtails', hair: '#4a2a1a', kid: true }, p5: { outfit: 'trench', top: '#c98a4a', hat: 'fedora', hatCol: '#5a3a2a' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25, talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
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
};const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.3 + k * 9, { amp: 1.7 }); w.mo.lean = 11 * dir; return w; };
const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
const CASES = ['#ff8a1f', '#2f8bff', '#3fbf5a', '#ff4fa0', '#ffd21e'];
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OX[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(who.length - 1)), ...opts }, cy = extra.cy ?? 975, G0 = extra.glob || {};
    out.push({ key: who + JSON.stringify(o) + cy + JSON.stringify(G0), draw: (p) => { Object.assign(globalThis, G0); const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, x: pos[0] + ox, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k));
  switch (S.id) {
    case 'hook': { const z = lerp(-9.5, -7.6, (() => { const t = ramp(f, 0, 40); return t * t * (3 - 2 * t); })()) + 3.7; A('boss', { expr: f < 24 ? 'laugh' : 'proud', L: { a: 'wave', b: 'up', t: osc(0.35) }, R: { a: 'up', b: 'wave', t: osc(0.35, 1) }, headTilt: tilt(f, 6, 0.25), squash: r1(0.4 * Math.sin(f * 0.5)) / 10 }, [0, 4.07, z], { blob: false });
      [['painA', -1.55, 2.4], ['painB', 1.6, 2.2], ['engA', -2.5, 1.0], ['engB', 2.6, 0.8]].forEach(([w, x, zz], k) => A(w, { expr: 'laugh', ...flap(f, k), headTilt: tilt(f, 5, 0.35, k) }, [x, 0.14 * bob(k), zz])); break; }
    case 'design': A('dizA', { expr: f < 58 ? 'sly' : 'beam', L: 'hip', R: f < 58 ? 'point' : 'up', headTilt: tilt(f, 6, 0.25) }, [-1.22, 0.05 * bob(), 1.5]); A('dizB', { expr: f < 58 ? 'smile' : 'laugh', R: 'hip', L: f < 58 ? 'point' : 'up', propR: null, headTilt: tilt(f, 6, 0.28, 2) }, [1.22, 0.05 * bob(2), 1.5]); break;
    case 'pics': if (f > 132) { A('dizA', { expr: 'proud', L: 'hip', R: 'up', headTilt: tilt(f, 6, 0.25) }, [-1.0, 0, 3.0]); A('dizB', { expr: 'beam', R: 'hip', L: 'up', headTilt: tilt(f, 6, 0.28, 2) }, [1.0, 0, 3.0]); } break;
    case 'reject': A('boss', { expr: 'angry', L: { a: 'cross', b: 'wave', t: osc(0.8) }, R: { a: 'cross', b: 'wave', t: osc(0.8) }, headTilt: r1(9 * Math.sin(f * 0.6)), talk: talk(f, 158, 176) }, [-0.85, 0, 3.0]); A('dizB', { expr: 'shock', L: 'mouth', R: 'mouth', headTilt: tilt(f, 5, 0.5) }, [1.25, 0, 2.2]); break;
    case 'order': A('boss', { expr: 'stern', L: 'hip', R: { a: 'point', b: 'up', t: osc(0.3) }, headTilt: tilt(f, 6, 0.3), talk: talk(f, 183, 225) }, [-0.75, 0, 3.6]); A('painA', { expr: 'nervous', L: 'hang', R: 'holdUp', propR: 'spray', headTilt: tilt(f, 4, 0.3) }, [1.0, 0, 2.4]); A('painB', { expr: 'think', L: 'chin', R: 'hold', headTilt: tilt(f, 5, 0.22, 1) }, [1.85, 0, 1.4]); break;
    case 'white': case 'color': { const c = S.id === 'color', t = (() => { const u = c ? ramp(f, S.a, S.b) : ramp(f, ...K.white); return u * u * (3 - 2 * u); })(); const G1 = { SPR: c ? ['#ff3d8b', '#19c3c9', '#ffe23f'][Math.floor(f / 8) % 3] : '#ffffff' };
      ['painA', 'painB'].forEach((w, i) => { const z = (c ? lerp(-1.5, -4.6, t) : lerp(-1.0, -4.6, t)) + (i ? -0.4 : 0.3) + 0.9, h = 1.4 + 0.1 * Math.sin(f * 0.1 + i); A(w, { expr: c ? 'laugh' : 'beam', ...(i ? { L: { a: 'point', b: 'wave', t: osc(0.4) }, R: 'hip' } : { R: { a: 'point', b: 'wave', t: osc(0.4) }, L: 'hip', propR: 'spray' }), headTilt: tilt(f, 6, 0.3, i) }, [i ? 2.65 : -2.65, h, z], { blob: false, glob: i ? {} : G1 }); });
      if (!c) A('boss', { expr: f < 268 ? 'proud' : 'stern', L: f < 268 ? { a: 'wave', b: 'up', t: osc(0.35) } : 'hip', R: f < 268 ? { a: 'up', b: 'wave', t: osc(0.35) } : 'point', headTilt: tilt(f, 6, 0.3), talk: f >= 268 ? talk(f, 268, 282) : 0 }, [0, 0, 3.0]);
      else A('rival', { expr: 'sly', L: 'hip', R: { a: 'chin', b: 'mouth', t: osc(0.3) }, headTilt: tilt(f, 6, 0.25) }, [0.2, 0, 3.4]); break; }
    case 'market': { const m = f >= K.slam; A('mark', { expr: m ? 'angry' : f < 305 ? 'neutral' : 'stern', L: m ? 'hold' : 'hip', R: m ? 'hold' : { a: 'point', b: 'holdUp', t: osc(0.3) }, talk: m ? 0 : talk(f, 283, 324), headTilt: m ? r1(8 * Math.sin(f * 0.7)) : tilt(f, 5, 0.25) }, [0, 0, 2.1]); A('marB', { expr: m ? 'pain' : 'sad', L: m ? 'up' : 'chin', R: 'hang', look: 0.7, headTilt: tilt(f, 6, 0.3, 1) }, [-1.08, 0, 2.6]); A('marC', { expr: m ? 'angry' : 'bored', R: m ? 'wave' : 'chin', L: 'hang', look: -0.7, headTilt: tilt(f, 6, 0.28, 2) }, [1.08, 0, 2.6]); break; }
    case 'ignore': [['p1', 'bored', -1.05, 1.9], ['p2', 'sleepy', 0.05, 1.4], ['p5', 'neutral', 1.1, 1.9]].forEach(([w, e, x, z], k) => A(w, { expr: k === 1 && f > 408 ? 'sleepy' : e, L: 'hang', R: 'holdUp', propR: k === 1 ? 'suitcase' : 'bigphone', ...(k === 1 ? { R: 'hang', L: f > 404 ? 'mouth' : 'hip' } : {}), look: k === 1 ? 0 : 0.8, headTilt: k === 1 ? tilt(f, 9, 0.12) : r1(7 + 2 * Math.sin(f * 0.15 + k)) }, [x, 0, z], { glob: { CASE: CASES[k] } })); break;
    case 'rival': A('rival', { expr: f < 470 ? 'sly' : 'laugh', L: f < 470 ? 'hip' : 'up', R: f < 470 ? 'thumb' : 'up', headTilt: tilt(f, 7, 0.3), talk: 0 }, [-0.75, f < 470 ? 0 : 0.12 * bob(), 3.0]); [['p3', 1.15, 2.2], ['p4', 1.75, 1.2]].forEach(([w, x, z], k) => A(w, { expr: 'hungry', ...(f < 462 ? { L: 'hang', R: 'mouth' } : flap(f, k)), look: -0.4, headTilt: tilt(f, 6, 0.35, k) }, [x, f < 462 ? 0 : 0.18 * bob(k), z])); break;
    case 'magnet': { ['p1', 'p2', 'p5', 'p4', 'p3'].forEach((w, k) => { const t = ramp(f, 494 + k * 9, 522 + k * 9), q = t * t; if (t >= 1 || t <= 0) return; A(w, { expr: k % 2 ? 'shock' : 'panic', L: 'up', R: 'wave', propR: 'suitcase', headTilt: tilt(f, 8, 0.6, k) }, [lerp(-3.4, 0.35, q), lerp(0.35, 1.5, q), 0.9 + (k % 3) * 0.2], { roll: -0.25 - 0.75 * q, g0: 0, s: lerp(1, 0.8, q), glob: { CASE: CASES[k] } }); });
      A('rival', { expr: 'laugh', L: 'hip', R: 'up', headTilt: tilt(f, 7, 0.35) }, [1.45, 0.08 * bob(), 3.2]); A('boss', { expr: f < 520 ? 'shock' : 'sad', L: 'wave', R: f < 520 ? 'point' : 'hang', look: 0.8, headTilt: tilt(f, 6, 0.3) }, [-1.35, 0, 3.4]); break; }
    case 'eng': { const t = smooth(ramp(f, 554, 582)); A('engA', { expr: 'sly', ...(t < 1 ? mo('Walking', f * 1.3) : { L: 'hip', R: 'chin' }), headTilt: tilt(f, 5, 0.2) }, [lerp(-2.5, -0.62, t), 0, lerp(1.0, 2.6, t)]); A('engB', { expr: 'smirk', ...(t < 1 ? mo('Walking', f * 1.3 + 14) : { L: 'cross', R: 'cross' }), headTilt: tilt(f, 5, 0.2, 2) }, [lerp(2.5, 0.62, t), 0, lerp(1.0, 2.6, t)]); break; }
    case 'secret': A('engA', { expr: f < 648 ? 'proud' : 'wink', L: 'point', R: f < 634 ? 'hip' : 'point', headTilt: tilt(f, 6, 0.24) }, [-0.8, 0.45, -1.5]); A('engB', { expr: f < 648 ? 'smirk' : 'proud', R: 'point', L: f < 634 ? 'hip' : 'point', headTilt: tilt(f, 6, 0.24, 2) }, [0.8, 0.45, -1.5]); break;
    case 'rays': A('engA', { expr: f < K.hit ? 'grin' : 'laugh', L: 'hip', R: f < K.hit ? 'point' : 'up', headTilt: tilt(f, 6, 0.3) }, [-0.62, f < K.hit ? 0 : 0.12 * bob(), 3.0]); break;
    case 'hot': A('rival', { expr: 'panic', ...flap(f), headTilt: tilt(f, 9, 0.8) }, [-3.55, 2.38 + 0.4 * bob(), -7.5], { g0: 2.4, blob: false }); break;
    case 'cool': A('engB', { pose: 'sit', expr: 'bliss', L: 'hold', R: 'holdUp', propR: 'cocktail', headTilt: tilt(f, 5, 0.2) }, [0.4, 0.46, 1.45], { cy: 700, g0: 0, s: 1.05 }); A('p4', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.4) }, [-1.1, 0.15 * bob(), 1.3]); break;
    case 'walk': { const x = lerp(-2.2, 0.05, ramp(f, 808, 861)); A('engA', { expr: f < 836 ? 'think' : 'stern', ...mo('Walking', f * 1.1, { arms: false }), L: 'hang', R: 'holdUp', propR: 'lens', look: 0.8, headTilt: tilt(f, 6, 0.24) }, [x, 0, 1.5]); A('engB', { expr: 'think', ...mo('Walking', f * 1.1 + 15, { arms: false }), L: 'chin', R: 'hold', propR: 'clipboard', look: 0.6, headTilt: tilt(f, 5, 0.22, 1) }, [x - 1.0, 0, 1.6]); break; }
    case 'spot': A('engA', { expr: f < 990 ? 'shock' : 'beam', L: 'hip', R: 'up', headTilt: tilt(f, 6, 0.35) }, [-0.75, f > 990 ? 0.1 * bob() : 0, 1.7]); A('engB', { expr: f < 990 ? 'shock' : 'proud', L: 'up', R: f < 990 ? 'hip' : 'thumb', headTilt: tilt(f, 6, 0.35, 2) }, [0.75, 0, 1.7]); break;
    case 'scale': A('engA', { expr: f < 1110 ? 'nervous' : 'panic', ...(f < 1110 ? { L: 'chin', R: 'hip' } : flap(f)), headTilt: tilt(f, 7, 0.4) }, [-1.75, f < 1110 ? 0 : 0.12 * bob(), 4.2]); A('rival', { expr: f < 1110 ? 'think' : 'pain', ...(f < 1110 ? { L: 'hip', R: 'chin' } : flap(f, 1)), headTilt: tilt(f, 7, 0.4, 2) }, [1.75, f < 1110 ? 0 : 0.12 * bob(2), 4.2]); break;
    case 'money': A('rival', { expr: 'panic', ...flap(f), look: 0.5, headTilt: tilt(f, 9, 0.6) }, [0.1, 0.12 * bob(), 2.2]); break;
    case 'fuel': A('rival', { expr: f < 1198 ? 'panic' : 'dizzy', ...(f < 1198 ? { L: 'mouth', R: 'mouth' } : { L: 'wave', R: 'wave' }), headTilt: tilt(f, 8, 0.4) }, [0.3, 0, 2.7], { glob: { SPIN: r1(-f * 0.35) } }); break;
    case 'end': A('boss', { expr: 'wink', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.3) }, [0, 0.05 * bob(), 2.3]); A('engA', { expr: 'laugh', L: 'up', R: 'hip', headTilt: tilt(f, 6, 0.35) }, [-1.12, 0.12 * bob(1), 1.7]); A('engB', { expr: 'proud', R: 'up', L: 'hip', headTilt: tilt(f, 6, 0.35, 2) }, [1.15, 0.12 * bob(2), 1.7]); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set];
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x + ox, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, c, 12, 60, 240); }, [x + ox, y, z], s)); };
  if (S.id === 'pics') [[K.pBright, -2.25], [K.pBlack, 0], [K.pGold, 2.25]].forEach(([a, x]) => burst(a, x, 0.75, 1.1, 1.0, 11));
  if (S.id === 'reject') [0, 1, 2].forEach((i) => { burst(K.cross + 4 + i * 4, (i - 1) * 2.25, 0.8, 0.9, 0.9, 8, '#ff5a4a'); });
  if (S.id === 'white' || S.id === 'color') { const [a, b] = S.id === 'white' ? K.white : K.color; for (let i = 0; i < 9; i++) { const u = i / 9, z = lerp(-2, -7, u); puff(a + 3 + u * (b - a), i % 2 ? 2.0 : -2.0, 1.6 + (i % 3) * 0.6, z + 1, 0.9); } }
  if (S.id === 'white') burst(266, 0, 3.6, -1.2, 1.5, 12, '#ffffff');
  if (S.id === 'market') { burst(K.slam, 0, 0.1, 3.9, 0.9, 9, '#ff5a4a'); puff(K.slam + 1, -0.9, 0.9, 3.6, 0.6); puff(K.slam + 1, 0.9, 0.9, 3.6, 0.6); }
  if (S.id === 'magnet') for (let k = 0; k < 5; k++) burst(520 + k * 9, 0.4, 1.7, 1.2, 0.7, 8);
  if (S.id === 'secret') K.sec.forEach((a, i) => burst(a, (i - 1) * 1.45, 0.45, 0.6, 1.0, 10));
  if (S.id === 'rays') for (let i = 0; i < 12; i++) { const L = [[0.7, 4.0, -7.5], [1.6, 3.9, -4.5], [-0.3, 4.05, -10.5], [-3.2, 2.3, -7], [4.2, 2.3, -10], [1.5, 3.4, -3.0]][i % 6]; burst(K.hit - 1 + (i % 6) * 2.2 + Math.floor(i / 6) * 13, L[0], L[1] - 1.1, L[2] + 0.6, 1.2, 9); }
  if (S.id === 'hot') for (let i = 0; i < 12; i++) puff(753 + i * 3, [-3.2, -0.4, -1.8, 0.8][i % 4], 2.0 + (i % 3) * 0.6, -6.4 - (i % 3), 1.3, 18);
  if (S.id === 'bird') { burst(K.birdT, 1.2, 1.8, 0.7, 1.1, 9); }
  if (S.id === 'spot') K.ring.forEach((a, i) => { const p = [K.crack, [K.oil[0], K.oil[1] - 0.45], K.bird][i]; burst(a, p[0], p[1] - 0.8, 0.5, 0.85, 9); });
  if (S.id === 'scale') { [1086, 1102, 1117, 1140].forEach((a, i) => { puff(a, -2.4, 3.2, 2.8, 0.9); puff(a, 2.4, 3.2, 2.8, 0.9); }); }
  if (S.id === 'fuel') for (let i = 0; i < 6; i++) puff(1183 + i * 6, 3.4 + (i % 2), 0.4, -1 + (i % 3), 1.1);
  return out; };
