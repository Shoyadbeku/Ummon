// "Soxta tugma": the lift engineer who ordered a button wired to nothing. 41.68 s, 1251 frames.
export const FPS = 30, TOTAL = 1251;
export const SHOTS = [
  { id: 'open', a: 0, b: 46 }, { id: 'many', a: 47, b: 91, set: 'store' }, { id: 'wires', a: 92, b: 153, set: 'back' }, { id: 'fake', a: 154, b: 210, set: 'macro' }, { id: 'order', a: 211, b: 250 }, { id: 'amaze', a: 251, b: 297 },
  { id: 'press1', a: 298, b: 361, set: 'lobby' }, { id: 'nothing', a: 362, b: 396, set: 'lobby' }, { id: 'peek', a: 397, b: 428, set: 'macro' }, { id: 'laugh', a: 429, b: 466, set: 'lobby' }, { id: 'say', a: 467, b: 492 },
  { id: 'boss', a: 493, b: 543, set: 'office' }, { id: 'cash', a: 544, b: 597, set: 'office' }, { id: 'no', a: 598, b: 621, set: 'office' }, { id: 'psych', a: 622, b: 685, set: 'lab' }, { id: 'result', a: 686, b: 724, set: 'gauge' },
  { id: 'rule', a: 725, b: 785, set: 'lobby' }, { id: 'board', a: 786, b: 868, set: 'lobby' }, { id: 'timer', a: 869, b: 919, set: 'lobby' }, { id: 'push', a: 920, b: 969, set: 'lobby' }, { id: 'late', a: 970, b: 1002, set: 'lobby' }, { id: 'rush', a: 1003, b: 1040, set: 'lobby' },
  { id: 'press2', a: 1041, b: 1074, set: 'macro' }, { id: 'captain', a: 1075, b: 1152, set: 'sky' }, { id: 'wait', a: 1153, b: 1186, set: 'lobby' }, { id: 'drop', a: 1187, b: 1227, set: 'gauge' }, { id: 'end', a: 1228, b: 1250, set: 'lobby' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t, lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t)), ramp = (f, a, b) => clamp((f - a) / (b - a));
const wob = (f, a, k = 8, w = 1.1) => (f < a ? 0 : Math.sin((f - a) * w) * Math.exp(-(f - a) / k));
const hits = (f, H, n = 3) => Math.max(0, ...H.map((h) => (f < h - 2 ? 0 : f < h ? (f - h + 2) / 2 : f < h + n ? 1 : 1 - (f - h - n) / 3)).map((x) => clamp(x)));

const BASE = { az: 62, el: 46, sky: '#e8e4ff', ground: '#c89088', hemi: 1.75, sun: '#ffeccb', sunI: 1.75, fog: '#ffe0b8', fogNear: 60, fogFar: 300, skyTop: '#2b9fdc', skyHor: '#ffe0ae', sat: 1.2, vig: 0.42, shadowExt: 8, bloom: 0.45, ao: 0.5, rim: 0.14 };
const LS = { store: { el: 38, shadowExt: 26, skyTop: '#3a2a8a', skyHor: '#c86ad0', fog: '#a86ad8', fogNear: 30, fogFar: 75 }, back: { az: 60, vig: 0.6, sky: '#d8d4ff' }, macro: { az: 118, el: 50 }, lobby: { az: 78, el: 50, shadowExt: 9 }, office: { az: 66 }, lab: { az: 70 }, sky: { az: 66, el: 40, skyTop: '#1f86e8', skyHor: '#a8e4ff', fog: '#a8e4ff', fogNear: 14, fogFar: 70, vig: 0.3 }, gauge: { az: 70 } };
export const lightFor = (S, f) => ({ ...BASE, ...(LS[S.set] || {}), ...(S.id === 'wait' ? { sun: '#ffb09a', sky: '#ffc4c0', vig: 0.65 } : {}), ...(S.id === 'nothing' ? { sun: '#ffd49a', vig: 0.6 } : {}) });

const OH = [11, 25, 38], P1 = [345, 356], PH = [168, 180, 190], RH = [1046, 1052, 1057, 1061, 1065, 1069, 1072], LAB = [640, 652, 664, 676], WH = [1160, 1167, 1174, 1181], CH = [1110, 1124, 1138];
const flyY = (f) => lerp(-3.2, 0.2, back(ramp(f, 1075, 1092), 1.2)) + 0.12 * Math.sin(f * 0.16), flyR = (f) => 0.07 * Math.sin(f * 0.13);
const runZ = (f) => lerp(10.2, 1.0, ramp(f, 1003, 1036)), stress = (f) => (f < 700 ? 0.96 : f < 1187 ? lerp(0.96, 0.08, back(ramp(f, 700, 712), 1.1)) : lerp(0.97, 0.05, back(ramp(f, 1205, 1218), 1.1)));
export const worldAt = (f) => { const S = shotAt(f), W = {};
  switch (S.id) {
    case 'open': W.ped = 1; W.press = hits(f, OH); break;
    case 'order': { const t = ramp(f, 214, 230); W.fly = { t, p: [lerp(0.75, 0.66, t), lerp(1.4, 1.4, t) + 1.5 * Math.sin(Math.PI * t) * 0.62, lerp(1.0, -2.98, t)], s: lerp(0.3, 0.13, t), pop: 1 + 1.1 * Math.exp(-Math.max(0, f - 230) / 4) * (f >= 230 ? 1 : 0) }; break; }
    case 'fake': { W.press = hits(f, PH, 4); const near = PH.map((h) => f - h).filter((d) => d > -9 && d < 9).map(Math.abs), k = near.length ? Math.min(1, Math.min(...near) / 8) : 1; W.hand = [0.02, 1.28, 0.62 - 0.24 * W.press + 0.55 * smooth(k) + 2.8 * smooth(ramp(f, 194, 202))]; if (f >= 192) { const t = ramp(f, 192, 198); W.mask = 3.2 * (1 - t) * (1 - t) + 0.12 * Math.abs(wob(f, 198, 4, 0.8)); W.maskR = 0.25 * wob(f, 198, 7, 0.7); } break; }
    case 'press1': W.press = hits(f, P1, 4); break;
    case 'nothing': W.weed = lerp(-2.4, 2.6, ramp(f, 362, 394)); break;
    case 'peek': W.pop = back(ramp(f, 405, 411), 2.4); break;
    case 'laugh': W.lit = Math.floor(f / 5) % 5; break;
    case 'boss': case 'cash': case 'no': W.press = S.id === 'boss' ? hits(f, [512, 522]) : 0; break;
    case 'psych': W.press = hits(f, LAB); break;
    case 'result': case 'drop': W.stress = stress(f); break;
    case 'rule': { const t = ramp(f, 758, 765); W.plq = { p: [0.36, 1.68 + 3.4 * (1 - t) * (1 - t) + 0.08 * Math.abs(wob(f, 765, 5, 0.9)), 1.15], r: 0.10 * wob(f, 765, 7, 0.8), s: 0.8 }; break; }
    case 'board': W.lit = 2; break;
    case 'timer': W.clock = lerp(0.02, 0.78, ramp(f, 869, 919)); W.lit = Math.floor(f / 8) % 5; break;
    case 'push': W.clock = lerp(0.78, 1, ramp(f, 920, 953)); W.ring = f >= 953 ? Math.sin(f * 1.7) * Math.exp(-(f - 953) / 9) : 0; W.doors = f < 955 ? 0.8 + 0.02 * Math.sin(f * 1.7) : 0.8 * (1 - smooth(ramp(f, 955, 966))); break;
    case 'late': W.doors = 1; break;
    case 'press2': { W.press = hits(f, RH, 1); break; }
    case 'captain': W.fy = flyY(f); W.fr = flyR(f); W.press = hits(f, CH, 4); break;
    case 'wait': W.press = hits(f, WH, 2); break;
    case 'end': W.doors = 1 - smooth(ramp(f, 1231, 1247)); W.clock = 1; W.ring = f < 1240 ? Math.sin(f * 1.7) * Math.exp(-(f - 1228) / 6) : 0; break;
  } return W; };

const K = (f, pos, look, fov, roll = 0) => ({ f, pos, look, fov, roll });
const CAMS = {
  open: [ K(0, [0.8, 1.9, 4.5], [0.06, 1.3, 1.2], 50, -6), K(46, [0.1, 1.75, 5.1], [0.06, 1.35, 0.8], 52, 4) ],
  many: [ K(47, [100.9, 2.6, 8.2], [100, 1.6, -3], 56, 5), K(91, [99.4, 9.5, 5.2], [100, 5.2, -12], 60, -4) ],
  wires: [ K(92, [200.9, 2.9, 4.2], [200, 2.7, 0], 48, 4), K(112, [200.3, 1.5, 4.3], [200, 1.2, 0.2], 48, 0), K(128, [200.15, 1.35, 3.9], [200, 1.15, 0.2], 48, -2), K(153, [199.9, 1.3, 4.0], [199.95, 1.15, 0.2], 48, -3) ],
  fake: [ K(154, [299.0, 1.7, 3.6], [300.1, 1.35, 0.2], 50, 4), K(190, [299.3, 1.5, 3.2], [300.05, 1.35, 0.2], 48, 0), K(210, [299.85, 1.4, 2.7], [300, 1.4, 0.2], 46, -4) ],
  order: [ K(211, [0.7, 1.3, 5.4], [0.0, 1.45, -0.6], 50, 4), K(250, [-0.2, 1.35, 4.2], [0, 1.45, -0.6], 50, -3) ],
  amaze: [ K(251, [-0.8, 1.2, 6.0], [-0.05, 1.45, 1], 46, -4), K(297, [0.4, 1.45, 5.0], [0.02, 1.5, 1], 46, 3) ],
  press1: [ K(298, [399.6, 1.8, 6.2], [400, 1.75, 0], 50, 2), K(336, [400.15, 1.45, 2.3], [400.2, 1.4, -1.6], 48, 0), K(361, [400.35, 1.4, 1.2], [400.36, 1.33, -1.6], 46, -3) ],
  nothing: [ K(362, [400.25, 1.0, 5.4], [400.05, 1.4, -0.5], 48, 3), K(396, [399.9, 1.2, 4.6], [400.05, 1.4, -0.5], 48, -2) ],
  peek: [ K(397, [300.3, 1.8, 4.3], [299.75, 1.5, 0.3], 50, -4), K(428, [299.95, 1.65, 4.1], [299.75, 1.55, 0.3], 50, 3) ],
  laugh: [ K(429, [400.5, 1.15, 6.2], [400, 1.45, 1.6], 48, 4), K(466, [399.8, 1.4, 5.5], [400, 1.5, 1.6], 46, -4) ],
  say: [ K(467, [0.4, 1.4, 5.3], [0.0, 1.5, 1], 46, 3), K(492, [0.1, 1.55, 4.7], [0.0, 1.6, 1], 44, -2) ],
  boss: [ K(493, [500.7, 1.9, 5.3], [500, 1.55, 0], 50, 4), K(543, [499.8, 1.75, 4.3], [500, 1.5, 0], 48, -2) ],
  cash: [ K(544, [499.6, 2.0, 4.5], [500, 1.55, 0.2], 48, -4), K(597, [500.4, 1.7, 3.8], [500, 1.5, 0.2], 48, 3) ],
  no: [ K(598, [500.0, 1.6, 4.5], [500, 1.5, 0.2], 48, 3), K(621, [500.1, 1.6, 4.0], [500, 1.5, 0.2], 48, -3) ],
  psych: [ K(622, [600.5, 1.5, 5.6], [600, 1.5, -0.5], 50, 3), K(642, [600.2, 1.9, 5.8], [600, 2.1, -0.5], 50, 0), K(662, [599.8, 3.6, 3.6], [600, 4.05, -1.2], 48, -2), K(685, [600.1, 3.9, 2.7], [600, 4.2, -1.2], 48, 3) ],
  result: [ K(686, [800.5, 1.5, 5.4], [800, 1.95, 0], 52, 5), K(724, [799.85, 1.8, 5.2], [800, 1.9, 0], 52, -3) ],
  rule: [ K(725, [400.9, 1.2, 5.6], [400.05, 1.6, 0.6], 48, 3), K(764, [400.3, 1.4, 5.0], [400.0, 1.6, 0.6], 48, 0), K(785, [400.05, 1.6, 4.8], [400.0, 1.6, 0.6], 48, -3) ],
  board: [ K(786, [401.3, 1.2, 6.4], [400, 1.55, 0], 50, 4), K(830, [400.5, 1.6, 6.4], [400, 1.6, 0], 50, 0), K(868, [399.9, 1.5, 4.4], [400, 1.45, -0.5], 48, -2) ],
  timer: [ K(869, [400.7, 2.6, 3.7], [400, 3.35, 0], 46, -5), K(919, [400.0, 2.5, 3.1], [400, 3.35, 0], 46, 3) ],
  push: [ K(920, [400.5, 1.3, 6.0], [400, 1.95, 0], 50, -3), K(969, [399.8, 1.5, 5.5], [400, 1.95, 0], 50, 2) ],
  late: [ K(970, [399.6, 1.2, 9.2], [400.05, 1.4, 6], 50, -5), K(1002, [400.1, 1.35, 8.6], [400.05, 1.45, 6], 50, 4) ],
  rush: [ K(1003, [400.35, 1.25, -1.5], [400, 1.5, 6], 56, 4), K(1040, [400.0, 1.35, -1.5], [400, 1.45, 3], 58, -3) ],
  press2: [ K(1041, [299.5, 1.6, 4.0], [299.78, 1.55, 0.3], 50, 5), K(1074, [299.75, 1.55, 3.5], [299.8, 1.55, 0.3], 50, -4) ],
  captain: [ K(1075, [702.2, 0.4, 6.6], [700, 1.5, 0], 52, 6), K(1108, [700.5, 1.0, 5.6], [700, 1.55, 0], 50, 0), K(1152, [699.2, 1.5, 4.6], [700, 1.6, 0], 48, -4) ],
  wait: [ K(1153, [400.4, 1.4, 2.6], [400.15, 1.45, -1.4], 48, 4), K(1186, [400.2, 1.45, 1.7], [400.12, 1.5, -1.4], 48, -4) ],
  drop: [ K(1187, [799.5, 1.5, 5.2], [800, 1.95, 0], 52, -4), K(1227, [800.1, 1.75, 4.8], [800, 1.9, 0], 52, 3) ],
  end: [ K(1228, [400.4, 1.4, 5.0], [400.0, 1.6, 0], 50, -3), K(1250, [400.05, 1.5, 4.5], [400.0, 1.6, 0], 50, 1) ] };
const FOCUS = { open: [0.2, 1.2, 1.4], order: [0, 1.3, 0], amaze: [0, 1, 1], say: [0, 1, 1] };
const KICKS = [...OH.map((f) => ({ f, a: 0.04 })), { f: 118, a: 0.035 }, { f: 198, a: 0.03 }, { f: 230, a: 0.02 }, { f: 408, a: 0.025 }, { f: 598, a: 0.05 }, { f: 712, a: 0.02 }, { f: 765, a: 0.045 }, { f: 966, a: 0.03 }, ...RH.map((f) => ({ f, a: 0.012 })), { f: 1217, a: 0.03 }, { f: 1247, a: 0.02 }];
const keyed = (Q, f) => { if (f <= Q[0].f) return { ...Q[0] }; if (f >= Q[Q.length - 1].f) return { ...Q[Q.length - 1] };
  for (let i = 0; i < Q.length - 1; i++) if (f >= Q[i].f && f <= Q[i + 1].f) { const t = smooth((f - Q[i].f) / (Q[i + 1].f - Q[i].f)), a = Q[i], b = Q[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll, b.roll, t) }; } };
export const camAt = (f) => { const S = shotAt(f), c = keyed(CAMS[S.id], f), sh = S.id === 'rush' ? 0.02 : 0;
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13) + sh * Math.sin(f * 2.3), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1) + sh * Math.cos(f * 2.9), c.pos[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)));
  c.F = FOCUS[S.id] || c.look; c.shadowAt = [c.F[0], 0, c.F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: ['open', 'amaze', 'say', 'laugh', 'late'].includes(S.id) ? 6 : 0, near: 0.12 }; };
const CAST = {
  eng: { outfit: 'overalls', top: '#ffd23f', pants: '#3f6fe0', hat: 'hardhat', hatCol: '#ff8a1f', moustache: '#8a4a24', glasses: 'round' },
  colA: { outfit: 'overalls', top: '#ff6a5a', pants: '#2f9a8a', hat: 'hardhat', hatCol: '#ffd23f' }, colB: { outfit: 'lab', hairStyle: 'bun', hair: '#e8622a', glasses: 'round' }, colC: { outfit: 'hoodie', top: '#6a4fd8', hairStyle: 'curly', hair: '#3a2430', goatee: '#3a2430' },
  bossA: { outfit: 'suit', top: '#2f3f7a', tie: '#ff4438', hat: 'tophat', moustache: '#d8d4e0' }, bossB: { outfit: 'dress', top: '#d8346a', hairStyle: 'beehive', hair: '#ffb52e' }, bossC: { outfit: 'plaid', top: '#e98a2c', tie: '#2f8f6a', hairStyle: 'combover', hair: '#6a4a3a', goatee: '#6a4a3a' },
  psyA: { outfit: 'lab', hairStyle: 'spiky', hair: '#dfe3ee', glasses: 'round', moustache: '#dfe3ee' }, psyB: { outfit: 'lab', hairStyle: 'curly', hair: '#b03a5a' }, insp: { outfit: 'uniform', hat: 'gendarme', moustache: '#3a2a24' },
  rusher: { outfit: 'suit', top: '#3f8f5a', tie: '#ffb51a', hairStyle: 'combover', hair: '#a8562a' }, captain: { outfit: 'suit', top: '#3f8f5a', tie: '#ffb51a', hat: 'crown' }, pass: { outfit: 'tee', top: '#ff8f2e', hairStyle: 'spiky', hair: '#7a3a24' },
  gran: { outfit: 'dress', top: '#8a5ad0', hairStyle: 'bun', hair: '#d9d6e2', glasses: 'round' }, kid: { outfit: 'overalls', top: '#ffd23f', pants: '#3f8bf0', hairStyle: 'pigtails', hair: '#e07a2a' }, cowboy: { outfit: 'overalls', top: '#d8433a', hat: 'straw' }, biker: { outfit: 'hoodie', top: '#40384f', hairStyle: 'bald', hair: '#c98a4a', beard: '#7a4a2e' },
};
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

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], X = { store: 100, back: 200, macro: 300, lobby: 400, office: 500, lab: 600, sky: 700, gauge: 800 }[S.set] || 0;
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7), ...opts }, cy = 975, cs = CS, ham = globalThis.HAM;
    out.push({ key: who + JSON.stringify(o) + (extra.pk || ''), draw: (p) => { const g = p.g; globalThis.HAM = ham; g.save(); g.translate(300, cy); g.scale(cs, cs); if (extra.pre) extra.pre(g); T.rick(g, CAST[who], o); if (extra.post) extra.post(g); g.restore(); }, x: X + pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? 0, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), lol = (k) => r1(9 * Math.sin(f * 0.7 + k)), FL = 0.05;
  // steam out of the ears (over the head)
  const steam = (k) => ({ pk: 'st' + (f % 12) + k, post: (g) => { if (!k) return; for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { const t = ((f % 12) / 12 + i / 3) % 1; g.globalAlpha = 1 - t * 0.6; g.beginPath(); g.arc(s * (112 + 70 * t), -548 - 70 * t, 12 + 24 * t, 0, 7); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 6; g.strokeStyle = '#2b1f1c'; g.stroke(); } g.globalAlpha = 1; } });
  const near = (H, b = 7, a = 4) => H.map((h) => f - h).filter((d) => d > -b && d < a).pop();
  switch (S.id) {
    case 'open': { const d = near(OH, 8, 4); globalThis.HAM = r1(d == null ? -0.5 : d < 0 ? lerp(1.5, -0.7, Math.sin(clamp(-d / 8) * Math.PI / 2)) : 1.5); A('eng', { expr: d != null && d >= 0 ? 'pain' : f < 25 ? 'hungry' : 'grin', L: 'hip', R: 'wave', propR: 'mallet', headTilt: tilt(f, 6, 0.4) }, [-0.42, 0, 1.35], { pk: 'h' + globalThis.HAM }); break; }
    case 'wires': A('eng', { expr: f < 116 ? 'sly' : f < 130 ? 'grin' : 'laugh', L: 'hip', R: f < 130 ? 'chin' : 'mouth', look: 0.6, headTilt: tilt(f, f < 130 ? 5 : 9, f < 130 ? 0.25 : 0.7) }, [lerp(-2.2, -0.56, smooth(ramp(f, 98, 112))), -0.45, 0.95], { s: 0.86, blob: false }); break;
    case 'order': A('eng', { expr: f < 232 ? 'stern' : 'proud', L: 'hip', R: f < 214 ? 'up' : { a: 'up', b: 'point', t: r1(smooth(ramp(f, 214, 220))) }, talk: talk(f, 211, 246), headTilt: tilt(f, 6, 0.35) }, [-0.5, 0, 0.8]); break;
    case 'amaze': { const w = ['colA', 'colB', 'colC'], e = [['neutral', 'shock'], ['think', 'hungry'], ['bored', 'nervous']]; w.forEach((n, i) => { const h = 256 + i * 7; A(n, { expr: e[i][f < h ? 0 : 1], ...(f < h ? { L: 'hang', R: 'hang' } : i === 1 ? mo('Surprised', (f - h) * 1.4, { once: 1, legs: false }) : i ? mo('Shrugging', (f - h) * 1.1, { legs: false }) : { L: 'mouth', R: 'mouth' }), headTilt: tilt(f, 7, 0.28, i) }, [(i - 1) * 0.66, 0.22 * Math.max(0, wob(f, h, 5, 0.6)), 1.1 - 0.4 * Math.abs(i - 1)]); }); break; }
    case 'press1': { const d = near(P1, 9, 5); A('pass', { expr: f < 345 ? 'smile' : 'grin', L: 'hang', R: d == null && f > 345 ? 'holdUp' : { a: 'hang', b: 'point', t: r1(f < 345 ? smooth(ramp(f, 332, 344)) : 1) }, look: 0.7, headTilt: tilt(f, 4, 0.2) }, [0.12, FL, -1.4], { g0: FL }); break; }
    case 'nothing': A('pass', { expr: f < 380 ? 'bored' : 'think', L: 'hang', R: 'hang', look: f < 378 ? lerp(-0.8, 0.8, ramp(f, 362, 378)) : 0, headTilt: r1(lerp(-5, 7, smooth(ramp(f, 362, 392)))), blink: f % 14 < 4 ? 1 : 0 }, [0.05, FL, -1.0], { g0: FL }); break;
    case 'peek': A('pass', { expr: f < 408 ? 'think' : 'hungry', L: f < 408 ? 'chin' : 'mouth', R: f < 408 ? 'holdUp' : 'wave', propR: 'magnifier', look: 0.8, headTilt: f < 408 ? 6 : tilt(f, 8, 0.6), blink: 0 }, [-0.86, 0.12 + 0.2 * Math.max(0, wob(f, 408, 5, 0.6)), 0.75], { blob: false }); break;
    case 'laugh': { A('biker', { expr: 'laugh', L: 'hold', R: 'point', headTilt: lol(1) }, [-1.0, 0.08 * bob(1), 1.3]); A('gran', { expr: 'laugh', L: 'point', R: 'mouth', headTilt: lol(2) }, [1.02, 0.08 * bob(2), 1.3], { s: 0.92 }); A('pass', { expr: 'laugh', L: 'point', R: 'hold', headTilt: lol(3) }, [0.52, 0.08 * bob(3), 0.6]); A('cowboy', { expr: 'laugh', L: 'hold', R: 'point', headTilt: lol(0) }, [-0.48, 0.08 * bob(0), 0.6]); A('eng', { expr: 'nervous', L: 'hold', R: 'hold', headTilt: tilt(f, 3, 0.9), squash: 0.05 }, [0.02, 0, 2.2], { s: 0.86 }); break; }
    case 'say': A('colB', { expr: 'panic', L: 'up', R: { a: 'wave', b: 'up', t: osc(0.5) }, talk: 0, headTilt: tilt(f, 7, 0.5) }, [-0.66, 0.05 * bob(), 0.9]); A('colC', { expr: 'sad', L: 'point', R: 'mouth', headTilt: tilt(f, 5, 0.35, 2) }, [0.68, 0, 0.8]); A('eng', { expr: 'sly', L: 'hip', R: 'chin', headTilt: tilt(f, 4, 0.2) }, [0.0, 0, 1.6], { s: 0.86 }); break;
    case 'boss': A('bossA', { expr: f < 524 ? 'stern' : 'angry', L: 'hip', R: 'chin', headTilt: tilt(f, 4, 0.2) }, [0, 0.12, -0.7], { s: 1.05 }); A('bossB', { expr: f < 518 ? 'bored' : 'stern', L: 'cross', R: 'cross', headTilt: tilt(f, 5, 0.22, 1) }, [-0.92, 0.05, -0.4]); A('bossC', { expr: f < 530 ? 'think' : 'angry', L: 'hip', R: 'cross', headTilt: tilt(f, 5, 0.22, 2) }, [0.95, 0.05, -0.4]); break;
    case 'cash': A('bossA', { expr: f < 566 ? 'shock' : 'pain', L: 'mouth', R: 'mouth', headTilt: tilt(f, 7, 0.5) }, [0, 0.12, -0.7], { s: 1.05 }); A('bossB', { expr: 'panic', L: 'up', R: 'up', headTilt: tilt(f, 7, 0.45, 1) }, [-0.92, 0.05 + 0.06 * bob(), -0.4]); A('bossC', { expr: 'panic', L: { a: 'up', b: 'wave', t: osc(0.5) }, R: 'mouth', headTilt: tilt(f, 7, 0.45, 2) }, [0.95, 0.05 + 0.06 * bob(1), -0.4]); break;
    case 'no': { const sh = r1(12 * Math.sin(f * 0.75)); A('bossA', { expr: 'angry', L: 'cross', R: 'cross', headTilt: sh }, [0, 0.12, -0.7], { s: 1.05 }); A('bossB', { expr: 'angry', L: 'hip', R: 'cross', headTilt: -sh }, [-0.92, 0.05, -0.4]); A('bossC', { expr: 'angry', L: 'cross', R: 'hip', headTilt: sh }, [0.95, 0.05, -0.4]); break; }
    case 'psych': { A('pass', { expr: f < 650 ? 'nervous' : 'bliss', L: 'hang', R: near(LAB, 6, 4) != null ? 'point' : { a: 'point', b: 'holdUp', t: 0.4 }, look: 0.6, headTilt: tilt(f, 4, 0.25) }, [0.12, 0.1, -1.65], { g0: 0.1 }); const w = f >= 664; A('psyA', { expr: w ? 'shock' : 'think', L: 'holdUp', propL: 'clipboard', R: w ? 'up' : 'chin', headTilt: tilt(f, 5, 0.25) }, [-0.52, 3.05, -1.35], { blob: false }); A('psyB', { expr: w ? 'hungry' : 'neutral', L: w ? 'mouth' : 'hold', R: w ? 'mouth' : 'holdUp', propR: w ? null : 'clipboard', headTilt: tilt(f, 5, 0.25, 2) }, [0.58, 3.05, -1.45], { blob: false }); break; }
    case 'result': { const w = f >= 704; A('psyA', { expr: w ? 'laugh' : 'hungry', L: w ? 'up' : 'hold', R: w ? 'wave' : 'point', look: 0.4, headTilt: tilt(f, 7, 0.4) }, [-0.66, w ? 0.14 * bob() : 0, 1.3], { s: 0.92 }); A('psyB', { expr: w ? 'beam' : 'shock', L: 'point', R: w ? 'up' : 'mouth', look: -0.4, headTilt: tilt(f, 7, 0.4, 2) }, [0.68, w ? 0.14 * bob(1.4) : 0, 1.3], { s: 0.92 }); break; }
    case 'rule': { const t = smooth(ramp(f, 719, 738)); A('insp', { expr: f < 765 ? 'stern' : 'proud', ...(f < 737 ? run(f, 0) : { L: 'hip', R: f < 757 ? 'up' : f < 768 ? 'point' : 'thumb' }), look: 0.4, headTilt: tilt(f, 4, 0.2) }, [lerp(-1.5, -0.56, t), 0, 1.4]); break; }
    case 'board': { const Q = [['kid', 0.72, -0.62, -1.15, 793], ['gran', 0.94, 0.2, -1.5, 809], ['biker', 1.04, -0.35, -1.6, 822], ['cowboy', 1, 0.62, -1.05, 836]]; Q.forEach(([w, s, x, z, a], i) => { const t = ramp(f, a, a + 26), go = t > 0 && t < 1, sd = i % 2 ? 1 : -1; A(w, { expr: t < 1 ? 'smile' : ['laugh', 'smile', 'smugsmile', 'grin'][i], ...(go ? run(f, 0, i) : { L: i === 3 ? 'wave' : 'hang', R: i === 0 ? 'wave' : 'hang' }), headTilt: tilt(f, 5, 0.3, i) }, [lerp(sd * (1.0 + 0.25 * i), x, smooth(t * 2.2)), lerp(0, FL, ramp(t, 0.6, 0.7)), lerp(2.6 - 0.35 * i, z, t)], { s }); }); break; }
    case 'timer': A('insp', { expr: 'stern', L: 'hip', R: 'up', headTilt: tilt(f, 5, 0.3) }, [-0.36, 0.72 + 0.03 * bob(), 1.1], { s: 0.85, blob: false }); A('kid', { expr: 'hungry', L: 'up', R: 'wave', headTilt: tilt(f, 6, 0.3) }, [0.42, 0.95 + 0.05 * bob(1), 1.1], { s: 0.66, blob: false }); break;
    case 'push': { [['gran', 0.92, 0.28, -1.5], ['kid', 0.72, -0.3, -1.1]].forEach(([w, s, x, z], i) => A(w, { expr: f < 953 ? 'neutral' : 'smile', L: 'hang', R: 'hang', headTilt: tilt(f, 4, 0.3, i) }, [x, FL, z], { s })); const st = f < 955, k = 0.03 * Math.sin(f * 1.6); A('biker', { expr: st ? 'pain' : 'shock', L: st ? 'point' : 'up', R: st ? 'point' : 'up', headTilt: st ? tilt(f, 8, 0.9) : tilt(f, 4, 0.5) }, [st ? k : 0, 0, st ? 0.45 : lerp(0.45, 1.3, smooth(ramp(f, 955, 963)))], { s: 1.05 }); break; }
    case 'late': A('rusher', { expr: f < 984 ? 'shock' : 'panic', L: f < 984 ? 'holdUp' : 'up', propL: f < 984 ? 'watch' : null, R: 'hang', propR: 'briefcase', look: f < 984 ? -0.7 : 0, headTilt: tilt(f, 7, 0.5) }, [0.05, 0.16 * Math.max(0, wob(f, 984, 6, 0.6)), 6]); A('gran', { expr: 'smile', L: 'hang', R: 'hang', headTilt: tilt(f, 4, 0.2) }, [-1.15, 0, 3.4], { s: 0.92 }); A('cowboy', { expr: 'sleepy', L: 'hang', R: 'hold', headTilt: tilt(f, 4, 0.2) }, [1.25, 0, 3.0]); break;
    case 'rush': A('rusher', { expr: 'panic', ...run(f * 1.35, 0), propR: 'briefcase', headTilt: tilt(f, 9, 0.8) }, [0.18 * Math.sin(f * 0.25), 0.12 * bob(), runZ(f)]); A('gran', { expr: 'shock', L: 'up', R: 'mouth' }, [-1.5, 0, 5.2], { s: 0.92 }); A('cowboy', { expr: 'shock', L: 'mouth', R: 'up' }, [1.6, 0, 6.4]); break;
    case 'press2': A('rusher', { expr: near(RH, 2, 2) != null ? 'pain' : 'panic', L: 'up', R: { a: 'holdUp', b: 'point', t: r1(0.55 + 0.45 * hits(f, RH, 1)) }, look: 0.7, headTilt: tilt(f, 9, 0.9), blink: 0 }, [-0.62, 0.1 + 0.03 * bob(), 0.8], { blob: false, ...steam(1) }); break;
    case 'captain': { const y = flyY(f), r = flyR(f), w = Math.round(Math.sin(f * 0.35) * 5) / 5, hit = near(CH, 6, 5) != null; A('captain', { expr: f < 1108 ? 'grin' : f < 1132 ? 'proud' : 'bliss', L: hit ? 'hold' : 'hold', R: hit ? 'hold' : f > 1115 ? { a: 'wave', b: 'up', t: osc(0.3) } : 'hold', headTilt: r1(6 * Math.sin(f * 0.18)) }, [-0.45 * r, y + 0.08, -0.32], { roll: r, blob: false, s: 1.08, pk: 'c' + w, pre: (g) => { g.beginPath(); g.moveTo(-58, -462); g.quadraticCurveTo(-150 - 26 * w, -330, -178 - 34 * w, -110); g.quadraticCurveTo(-90, -146 + 22 * w, 0, -112); g.quadraticCurveTo(90, -146 - 22 * w, 178 - 34 * w, -110); g.quadraticCurveTo(150 - 26 * w, -330, 58, -462); g.closePath(); g.fillStyle = '#e8304a'; g.fill(); g.lineWidth = 9; g.lineJoin = 'round'; g.strokeStyle = '#2b1f1c'; g.stroke(); } }); break; }
    case 'wait': { const h = near(WH, 4, 3) != null; A('gran', { expr: 'bored', L: 'hang', R: 'hang', headTilt: tilt(f, 3, 0.2) }, [-0.72, FL, -1.55], { s: 0.92 }); A('rusher', { expr: h ? 'pain' : 'nervous', L: 'mouth', R: h ? 'point' : { a: 'holdUp', b: 'point', t: 0.5 }, look: 0.6, headTilt: tilt(f, 6, 1.1), blink: 0 }, [0.13, FL + 0.03 * bob(), -1.35], steam(1)); break; }
    case 'drop': { const c = f >= 1207; A('rusher', { expr: f < 1207 ? 'panic' : f < 1213 ? 'shock' : 'bliss', L: c ? 'hip' : 'mouth', R: c ? (f > 1214 ? 'thumb' : 'hang') : 'mouth', headTilt: tilt(f, c ? 5 : 8, c ? 0.2 : 1.1), blink: 0 }, [0.0, 0.02 * (c ? 0 : bob()), 1.7], { ...steam(c ? 0 : 1), s: 0.92 }); break; }
    case 'end': A('gran', { expr: 'smile', L: 'hang', R: 'wave', headTilt: tilt(f, 5, 0.4) }, [-0.55, FL, -1.4], { s: 0.92 }); A('rusher', { expr: 'bliss', L: 'hip', R: 'thumb', headTilt: tilt(f, 5, 0.3) }, [0.1, FL, -1.0]); A('eng', { expr: 'wink', L: 'thumb', R: 'hip', headTilt: tilt(f, 5, 0.3), blink: 0 }, [0.54, 0, 1.6], { s: 0.88 }); break;
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a + 0.7) / n); out.push(FX('b' + t + c, (p) => { const g = p.g, k = back(Math.min(1, t * 2.2), 2) * (t > 0.6 ? 1 - (t - 0.6) * 1.6 : 1); g.translate(300, 600); g.rotate(0.3 * t); for (const [R, r, fl, lw] of [[250, 128, c, 13], [140, 74, '#ffffff', 0]]) { g.beginPath(); for (let i = 0; i < 22; i++) { const a = i / 22 * Math.PI * 2, q = k * (i % 2 ? r : R * (0.8 + 0.2 * Math.sin(i * 2.7))); i ? g.lineTo(Math.cos(a) * q, Math.sin(a) * q) : g.moveTo(Math.cos(a) * q, Math.sin(a) * q); } g.closePath(); g.fillStyle = fl; g.fill(); if (lw) { g.lineWidth = lw; g.lineJoin = 'round'; g.strokeStyle = '#241726'; g.stroke(); } } }, [x, y, z], s)); };
  const stars = (a, b, x, y, z, s) => { if (f < a || f > b) return; const t = q2(((f - a) * 0.035) % 1); out.push(FX('st' + t, (p) => { p.g.translate(90, 500); T.fxStars(p, t); }, [x, y, z], s)); };
  if (S.id === 'open') OH.forEach((h) => { burst(h, 0.42, 0.95, 1.7, 0.75, 7); });
  if (S.id === 'wires') burst(118, 200, 0.15, 0.95, 1.1, 10);
  if (S.id === 'fake') { burst(198, 300, 0.1, 0.1, 2.6, 10); PH.forEach((h) => { if (f >= h && f < h + 9) { const t = q2((f - h) / 9); puff(h, 299.35, 0.7, 0.6, 9, 0.95); } }); }
  if (S.id === 'order') burst(230, 0.66, 0.75, -2.7, 0.75, 9);
  if (S.id === 'peek') burst(406, 300, 0.35, 0.35, 1.7, 9);
  if (S.id === 'no') burst(598, 500, 0.35, 0.9, 1.6, 8, '#ff9a3c');
  if (S.id === 'rule') { burst(765, 400.36, 0.6, 1.05, 2.4, 10); puff(766, 399.7, 1.4, 0.9); puff(767, 401.0, 1.4, 0.9); }
  if (S.id === 'result') burst(712, 799.0, 1.6, 0.5, 1.5, 11, '#7af0a8'); if (S.id === 'drop') burst(1217, 799.0, 1.6, 0.5, 1.5, 10, '#7af0a8');
  if (S.id === 'push') { puff(965, 399.8, 0.35, 0.8, 5); }
  if (S.id === 'rush') for (let i = 0; i < 7; i++) puff(1005 + i * 5, 400 + 0.15, runZ(1005 + i * 5) + 0.6, 0.9);
  if (S.id === 'press2') RH.forEach((h) => burst(h, 300.02, 0.95, 0.9, 0.5, 5));
  if (S.id === 'captain') CH.forEach((h) => burst(h, 700, flyY(f) + 0.42, 0.75, 0.65, 7));
  return out; };
