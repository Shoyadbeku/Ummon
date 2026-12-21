// Shot plan for "Soxta shahar" (the factory hidden under a fake town), timed to voice_raw.wav (37.88 s, 30 fps).
// Word start frames (whisper): zavod 69, tomini 84, soxta 126, shahar 137 | Ishchilar 162, aqldan 187 | chunki 239, uylar 286,
// daraxtlar 305, ko'chalar 322, o'yinchoq 354, mashinalar 375 | Ba'zi 411, tushlikda 441, kir 504, majbur 540 |
// Boshliqlar 562, katta 589, pul 600, kulishdi 657 | Lekin 671, razvedka 706, osmondan 739 | ular 772, harbiy 817, emas 843,
// tinch 879, mahallani 891 | Shu tufayli 924, bomba 1012, tushmadi 1023 | va 1034, urush 1050, minglab 1087, chiqardi 1122.
export const FPS = 30, TOTAL = 1137, RH = 12;
export const SHOTS = [
  { id: 'hook', a: 0, b: 161, light: 'hall' },
  { id: 'crazy', a: 162, b: 238, light: 'day' },
  { id: 'tour', a: 239, b: 410, light: 'day' },
  { id: 'laundry', a: 411, b: 561, light: 'day' },
  { id: 'bosses', a: 562, b: 670, light: 'day' },
  { id: 'spy', a: 671, b: 771, light: 'day' },
  { id: 'pilot', a: 772, b: 840, light: 'sky' },
  { id: 'below', a: 841, b: 923, light: 'day' },
  { id: 'cheer', a: 924, b: 1033, light: 'golden' },
  { id: 'hall', a: 1034, b: 1137, light: 'hall' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));
const add3 = (a, b, k = 1) => a.map((v, i) => v + b[i] * k);

// ---------- lights ----------
export const LIGHTS = {
  day: { az: 130, el: 50, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.15, sun: '#fff1dc', sunI: 2.5, fog: '#cfe0f2', fogNear: 140, fogFar: 1500,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.1, vig: 0.2, shadowExt: 34 },
  sky: { az: 130, el: 50, sky: '#c4d6f2', ground: '#8a8262', hemi: 1.2, sun: '#fff1dc', sunI: 2.4, fog: '#cfe0f2', fogNear: 160, fogFar: 1500,
    skyTop: '#3a7ad0', skyHor: '#cfe2f6', sat: 1.1, vig: 0.24, shadowExt: 14 },
  golden: { az: 200, el: 14, sky: '#a99ac8', ground: '#6a4c40', hemi: 1.05, sun: '#ffbf7a', sunI: 2.8, fog: '#f0c49a', fogNear: 120, fogFar: 1300,
    skyTop: '#6f78b8', skyHor: '#ffc88a', sunDisc: '#fff0c8', sunSize: 0.003, sat: 1.12, gain: '#fff2e2', vig: 0.26, shadowExt: 30 },
  hall: { az: 10, el: 40, sky: '#fff1da', ground: '#8d7e6e', hemi: 1.55, sun: '#fff1dc', sunI: 2.2, fog: '#e6d8c2', fogNear: 60, fogFar: 260,
    skyTop: '#3f80d4', skyHor: '#c3daf2', sat: 1.08, vig: 0.26, shadowExt: 80, hall: 1.1, gain: '#fff6ea' },
};
export const lightFor = (S, f) => {
  const L = { ...LIGHTS[S.light] };
  if (S.id === 'hook' && f > 96) { const t = smooth(ramp(f, 96, 130)); const D = LIGHTS.day; for (const k of ['hemi', 'sunI', 'fogNear', 'fogFar', 'vig']) L[k] = lerp(L[k], D[k], t); L.hall = lerp(L.hall, 0, t); if (t > 0.5) Object.assign(L, { sky: D.sky, ground: D.ground, fog: D.fog, gain: '#ffffff' }); L.shadowExt = 80; }
  if (S.id === 'below') L.shadowExt = 70;
  return L;
};

// ---------- the recon plane: straight line over the factory ----------
const DIR = [0.7809, 0, 0.6247], SIDE = [-0.6247, 0, 0.7809], UP = [0, 1, 0];
export const PIL_F = 3.75, PIL_U = 0.4;
export const PLANE_YAW = -Math.atan2(DIR[2], DIR[0]);
export const planeAt = (f) => {
  const on = f >= 671 && f <= 1033;
  const pos = add3([0, 60, 0], DIR, 0.9 * (f - 800));
  return { on, pos, bank: 0.04 * Math.sin(f * 0.03) };
};

// ---------- cameras ----------
// keys: { f, pos, look, fov, roll }. Smootherstep glides between keys; every hold creeps.
const Y = RH;
const CAMS = {
  hook: [
    { f: 0, pos: [6.4, 2.7, -15.2], look: [1.6, 2.15, -19.6], fov: 36 },
    { f: 8, pos: [6.6, 2.75, -15.0], look: [1.6, 2.15, -19.6], fov: 36 },
    { f: 66, pos: [14, 6.2, -2.5], look: [-6, 2.4, -16], fov: 52 },
    { f: 84, pos: [3.5, 6.5, 9.5], look: [-2, 11.5, 2], fov: 52 },
    { f: 112, pos: [0.2, 18, 11.2], look: [-6, 14.5, -12], fov: 52 },
    { f: 161, pos: [44, 48, 72], look: [-2, Y, 2], fov: 46 },
  ],
  crazy: [
    { f: 162, pos: [-7.0, Y + 1.75, -4.9], look: [-7.0, Y + 1.3, 5.0], fov: 42 },
    { f: 238, pos: [-7.0, Y + 1.75, -3.8], look: [-7.0, Y + 1.35, 5.0], fov: 38 },
  ],
  tour: [
    { f: 239, pos: [-42, Y + 3.0, -1.5], look: [-32, Y + 2.3, 9.5], fov: 44 },
    { f: 292, pos: [-31, Y + 3.6, -1.0], look: [-18, Y + 2.2, -11], fov: 44 },
    { f: 328, pos: [-8, Y + 6.5, -0.5], look: [8, Y + 0.6, 0], fov: 44 },
    { f: 366, pos: [11.6, Y + 1.8, 4.4], look: [19.2, Y + 1.3, 2.2], fov: 44 },
    { f: 410, pos: [12.4, Y + 1.8, 4.3], look: [19.2, Y + 1.6, 2.2], fov: 41 },
  ],
  laundry: [
    { f: 411, pos: [29.2, Y + 1.9, -22.4], look: [31.2, Y + 1.45, -15.5], fov: 46 },
    { f: 561, pos: [29.6, Y + 1.8, -20.9], look: [31.0, Y + 1.5, -15.5], fov: 41 },
  ],
  bosses: [
    { f: 562, pos: [-27.4, Y + 1.7, 1.6], look: [-30.4, Y + 1.35, -4.2], fov: 37 },
    { f: 630, pos: [-27.6, Y + 1.7, 0.9], look: [-30.4, Y + 1.4, -4.2], fov: 37 },
    { f: 642, pos: [-27.6, Y + 1.65, 0.8], look: [-30.4, Y + 1.45, -4.2], fov: 44 },
    { f: 670, pos: [-27.7, Y + 1.65, 0.6], look: [-30.4, Y + 1.45, -4.2], fov: 42 },
  ],
  below: [
    { f: 841, pos: [42, 96, 58], look: [4, Y, -2], fov: 40 },
    { f: 923, pos: [36, 90, 50], look: [2, Y, -2], fov: 37, roll: 3 },
  ],
  cheer: [
    { f: 924, pos: [-6.5, Y + 1.6, -2.4], look: [4, Y + 3.4, 4.2], fov: 44 },
    { f: 1033, pos: [-5.4, Y + 1.6, -1.6], look: [4, Y + 3.6, 4.2], fov: 40 },
  ],
  hall: [
    { f: 1034, pos: [23.6, 2.0, 4.6], look: [19.4, 1.9, 0.6], fov: 40 },
    { f: 1050, pos: [24.6, 2.4, 5.6], look: [19.0, 2.0, 0.2], fov: 42 },
    { f: 1137, pos: [43, 9.2, 30], look: [2, 2.6, -6], fov: 54 },
  ],
};
const KICKS = [{ f: 600, a: 0.04 }, { f: 1012, a: 0.03 }];
const keyed = (K, f) => {
  if (f <= K[0].f) return { ...K[0] };
  if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) {
    const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1];
    return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) };
  }
};
export const camAt = (f) => {
  const S = shotAt(f); let c;
  if (S.id === 'spy') { // fixed low camera on the roof, panning to follow the plane
    const P = planeAt(f).pos, t = ramp(f, 671, 771);
    c = { pos: lerp3([7.5, Y + 1.4, 12.5], [7.0, Y + 1.3, 12.0], t), look: lerp3([-14, Y + 14, -8], add3(P, DIR, 8), smooth(ramp(f, 671, 730))), fov: lerp(58, 50, t), roll: lerp(-4, 2, t) };
  } else if (S.id === 'pilot') { // travelling with the plane, beside the cockpit
    const P = planeAt(f).pos, t = ramp(f, 772, 840);
    c = { pos: add3(add3(add3(P, DIR, lerp(11.2, 10.6, t)), SIDE, lerp(4.4, 3.9, t)), UP, lerp(2.8, 2.5, t)), look: add3(add3(P, DIR, PIL_F), UP, PIL_U + 0.55), fov: 21, roll: -3 };
  } else c = keyed(CAMS[S.id], f);
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 7) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 7); c.look = [c.look[0], c.look[1] + s * 3, c.look[2] + s * 2]; c.roll = (c.roll || 0) + s * 20; } }
  // flashes on the two big jumps
  c.flash = f >= 671 && f < 675 ? 0.45 * (1 - (f - 671) / 4) : f >= 1034 && f < 1039 ? 0.7 * (1 - (f - 1034) / 5) : f >= 162 && f < 165 ? 0.3 * (1 - (f - 162) / 3) : 0;
  if (S.id === 'pilot') c.shadowAt = add3(planeAt(f).pos, DIR, 2);
  if (S.id === 'hook' || S.id === 'hall') c.shadowAt = [0, 6, 0];
  if (S.id === 'below') c.shadowAt = [6, Y, 0];
  if (S.id === 'spy') c.shadowAt = [5, Y, 8];
  return c;
};

// ---------- lens ----------
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => {
  const S = shotAt(f), C = camAt(f);
  switch (S.id) {
    case 'hook': return { focus: dist(C.pos, [1.4, 2.1, -18.4]), cinf: lerp(14, 0, smooth(ramp(f, 6, 50))) };
    case 'crazy': return { focus: dist(C.pos, [-9.4, Y + 1.6, 2.4]), cinf: 10 };
    case 'tour': return f < 360 ? { focus: 20, cinf: 0 } : { focus: dist(C.pos, [18.8, Y + 1.4, 2.6]), cinf: 12 };
    case 'laundry': return { focus: dist(C.pos, [30.4, Y + 1.6, -17.4]), cinf: 11 };
    case 'bosses': return { focus: dist(C.pos, [-30.4, Y + 1.6, -4.2]), cinf: 13 };
    case 'spy': return { focus: dist(C.pos, [4.6, Y + 1.6, 8.6]), cinf: 0 };
    case 'pilot': return { focus: dist(C.pos, add3(add3(planeAt(f).pos, DIR, PIL_F), UP, PIL_U + 0.55)), cinf: 10 };
    case 'below': return { focus: 90, cinf: 0 };
    case 'cheer': return { focus: dist(C.pos, [1.4, Y + 1.6, 1.8]), cinf: 8 };
    case 'hall': return { focus: dist(C.pos, [19.6, 1.6, 1.4]), cinf: lerp(13, 0, smooth(ramp(f, 1050, 1100))) };
  }
  return { focus: 10, cinf: 0 };
};

// ---------- world state ----------
export const worldAt = (f) => {
  const S = shotAt(f);
  const W = { treeGrow: 1, carLift: 0, laundry: 5, rollout: null };
  if (f < 162) W.treeGrow = 0;
  if (S.id === 'crazy') W.treeGrow = f < 176 ? 0 : back(ramp(f, 176, 192), 2.2);
  if (S.id === 'tour') W.carLift = easeOut(ramp(f, 378, 392)) - 0.06 * Math.sin(Math.max(0, f - 392) * 0.3) * Math.exp(-Math.max(0, f - 392) * 0.08);
  if (S.id === 'laundry') W.laundry = f < 470 ? 0 : f < 488 ? 1 : f < 500 ? 2 : f < 508 ? 3 : f < 517 ? 4 : 5;
  if (S.id === 'hall') W.rollout = smooth(ramp(f, 1060, 1137));
  return W;
};

// ---------- the cast (Ricks-style, our own designs) ----------
const CAST = {
  bek: { outfit: 'overalls', top: '#e9b949', pants: '#4f78ad', hat: 'cap', hatCol: '#3d7a4a' },
  tolib: { outfit: 'tee', top: '#c0563b', pants: '#3b3f52', hat: 'hardhat' },
  rosa: { outfit: 'overalls', top: '#d94b3b', pants: '#3f5f8f', hairStyle: 'bun', hair: '#3a2a22' },
  jules: { outfit: 'vest', top: '#6d5a8a', hairStyle: 'curly', hair: '#2b1f1c', moustache: true },
  apron: { outfit: 'apron', top: '#5f8fbf', pants: '#3b3f52', hat: 'flatcap', hatCol: '#7a6a55' },
  reader: { outfit: 'tee', top: '#5a8f6a', pants: '#4a3f36', hair: '#4a3020', glasses: 'round' },
  boss1: { outfit: 'suit', top: '#2b2f3d', tie: '#9b2a2a', hat: 'fedora' },
  boss2: { outfit: 'suit', top: '#5a4a3a', tie: '#2f5f8a', hat: 'bowler', moustache: true },
  pilot: { outfit: 'pilot', hat: 'pilot', glasses: 'goggles' },
  walker: { outfit: 'overalls', top: '#8fb4d6', pants: '#3d5a80', hat: 'cap', hatCol: '#c23b30' },
};
const blinkAt = (f, seed) => { const per = 38 + (seed * 17) % 31, ph = (f + seed * 13) % per; return ph < 2 ? 0.5 : ph < 4 ? 1 : 0; };
const q = (x, n = 2) => Math.round(x * 10 ** n) / 10 ** n;
const K = (T, who, opts, pos, extra = {}) => {
  const o = CAST[who], s = extra.cs ?? 1.25;
  return { key: who + JSON.stringify(opts) + s, draw: (p) => { const g = p.g; g.save(); g.translate(300, 975); g.scale(s, s); T.rick(g, o, opts); g.restore(); },
    x: pos[0], y: pos[1], z: pos[2], ground: extra.ground ?? pos[1], ...extra };
};
// ---------- Mixamo motions (Linzhan/Mixamo-Animations-Characters, motions only) driving our 2D cards ----------
const MOC = await (await fetch('mocap.json')).json();
const MJ = MOC.Talking.joints, mj = (n) => MJ.indexOf(n);
const r1 = (v) => Math.round(v * 10) / 10;
/** sample clip at time t (frames @30fps); returns rick opts: arms (L/R), legs, root offset, lean, head tilt */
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
const talk = (f, a, b) => (f >= a && f <= b && Math.floor(f / 3) % 2 ? 1 : 0);
const walkPh = (f, sp = 0.045) => q((f * sp) % 1, 2);

export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [];
  const tint = S.light === 'golden' ? '#ffe6cc' : S.light === 'hall' && S.id === 'hall' ? '#fff3e2' : '#ffffff';
  const A = (who, opts, pos, extra = {}) => out.push(K(T, who, { blink: blinkAt(f, who.length * 7), ...opts }, pos, { tint, ...extra }));
  switch (S.id) {
    case 'hook': {
      if (f > 110) break; // above the roof nobody is in shot
      const hit = Math.floor(f / 5) % 2;
      A('rosa', { expr: 'stern', L: 'hold', R: hit ? 'holdUp' : 'hold', propR: 'wrench', look: -0.4 }, [-3.2, 2.62, -16.6], { ground: 2.62 });
      A('bek', { expr: 'neutral', ...mo('Talking', f), propR: 'clipboard', look: -0.5, talk: talk(f, 20, 60) }, [3.0, 0, -18.2]);
      A('tolib', { expr: 'neutral', ...mo('Walking', f) }, [-14 + f * 0.05, 0, -10.5]);
      A('walker', { expr: 'smile', ...mo('Walking', f + 9), propR: 'wrench' }, [10 - f * 0.04, 0, -9.2], { flip: true });
      break;
    }
    case 'crazy': {
      const laugh = f >= 186;
      const shake = laugh ? q(5 * Math.sin(f * 0.6), 1) : 0;
      A('bek', { expr: laugh ? 'laugh' : 'think', ...(laugh ? mo('Laughing', f - 186) : mo('Thinking', f - 162)), look: 0.6 }, [-8.25, Y, 0.6]);
      A('tolib', { expr: laugh ? 'laugh' : 'shock', ...(laugh ? mo('Laughing', f - 150) : mo('Surprised', f - 162)), look: 0.6, talk: talk(f, 200, 236) }, [-6.0, Y, 1.5]);
      const pat = f >= 192 && f < 214 ? Math.floor(f / 4) % 2 : 0;
      A('jules', { expr: f < 192 ? 'think' : 'beam', ...(f < 192 ? mo('Thinking', f - 140) : mo('Excited', f - 192)), look: -0.3 }, [-7.6, Y, 6.7]);
      break;
    }
    case 'tour': {
      if (f >= 360) {
        const up = f >= 378;
        A('tolib', { expr: f < 378 ? 'neutral' : f < 396 ? 'smirk' : 'smugsmile', ...(up ? { ...mo('Victory', f - 378, { arms: false }), L: 'up', R: 'hip' } : mo('Happy_Idle', f - 360)), look: -0.4 }, [20.7, Y, 2.9]);
      }
      if (f < 330) A('walker', { expr: 'smile', ...mo('Walking', f) }, [-34 + (f - 239) * 0.05, Y, 4.0]);
      break;
    }
    case 'laundry': {
      const hang = f >= 470 && f < 530 && Math.floor((f - 470) / 9) % 2 === 0;
      const sigh = f >= 538;
      A('apron', { expr: sigh ? 'sleepy' : f < 455 ? 'bored' : 'neutral', ...(sigh ? mo('Disappointed', f - 538, { once: true }) : f >= 466 && f < 530 ? mo('Pick_Fruit', (f - 466) * 1.3) : mo('Sad_Idle', f - 411)), look: 0.3 }, [30.2, Y, -17.3]);
      A('reader', { pose: 'sit', expr: f < 520 ? 'bored' : 'sleepy', L: 'hold', R: 'hold', propR: 'book', look: -0.2 }, [32.7, Y + 0.55, -15.0], { ground: Y });
      break;
    }
    case 'bosses': {
      const shock = f >= 589 && f < 636, laugh = f >= 636;
      const shake = laugh ? q(6 * Math.sin(f * 0.7), 1) : 0;
      A('boss2', { expr: laugh ? 'laugh' : shock ? 'shock' : 'think', ...(laugh ? mo('Laughing', f - 636) : shock ? { ...mo('Surprised', f - 589, { once: true }), R: 'holdUp' } : { ...mo('Thinking', f - 562), R: 'holdUp' }), propR: laugh ? null : 'bill', look: 0.3 }, [-29.6, Y, -4.5]);
      A('boss1', { expr: laugh ? 'laugh' : shock ? 'angry' : 'stern', ...(laugh ? mo('Laughing', f - 600) : shock ? mo('Talking_2', f - 589) : mo('Talking', f - 562)), propR: laugh ? null : 'cigar', look: -0.3, talk: talk(f, 606, 630) }, [-31.2, Y, -4.0]);
      break;
    }
    case 'spy': {
      A('bek', { expr: f < 720 ? 'think' : 'nervous', ...mo('Looking_Around', f - 671), look: -0.5 }, [4.4, Y, 9.9]);
      A('tolib', { expr: f < 735 ? 'neutral' : 'shock', ...(f < 735 ? mo('Looking_Around', f - 620) : mo('Pointing', f - 735, { once: true })), look: -0.6 }, [3.0, Y, 7.4]);
      break;
    }
    case 'pilot': {
      const P = planeAt(f).pos, at = add3(add3(P, DIR, PIL_F), UP, PIL_U);
      A('pilot', { pose: 'sit', expr: f < 818 ? 'think' : 'bored', ...mo('Thinking', f - 772, { legs: false }), look: 0.5 }, at, { cs: 1.25, s: 0.62, blob: false, order: 3 });
      break;
    }
    case 'below': {
      A('apron', { expr: 'neutral', ...mo('Pick_Fruit', f - 841) }, [30.2, Y, -17.3], { s: 1.0 });
      A('walker', { ...mo('Walking', f), expr: 'smile' }, [-10 + (f - 841) * 0.04, Y, 4.0]);
      break;
    }
    case 'cheer': {
      const joy = f >= 1012, relief = f >= 960;
      const hop = (s) => (joy ? q(Math.abs(Math.sin((f + s) * 0.32)) * 0.35, 2) : 0);
      A('bek', { expr: joy ? 'laugh' : relief ? 'smile' : 'nervous', ...(joy ? mo('Joyful_Jump', f - 1012) : relief ? mo('Happy_Idle', f - 960) : mo('Sad_Idle', f - 924)), look: 0.4 }, [1.2, Y, 1.2]);
      A('rosa', { expr: joy ? 'laugh' : relief ? 'grin' : 'nervous', ...(joy ? mo('Cheering', f - 1012) : relief ? mo('Standing_Clap', f - 960) : mo('Sad_Idle', f - 900)), look: 0.2 }, [2.9, Y, 2.9]);
      A('tolib', { expr: joy ? 'beam' : relief ? 'smirk' : 'shock', ...(joy ? mo('Standing_Cheering', f - 1012) : relief ? mo('Standing_Thumbs_Up', f - 960) : mo('Surprised', f - 924, { once: true })), look: 0.5 }, [-0.4, Y, 3.2]);
      break;
    }
    case 'hall': {
      const hit = Math.floor(f / 4) % 2;
      A('rosa', { expr: 'grin', L: 'hold', R: hit ? 'holdUp' : 'hold', propR: 'wrench', look: -0.5 }, [19.7, 0, 1.6]);
      A('bek', { expr: 'beam', ...mo('Standing_Thumbs_Up', f - 1034), look: 0.4 }, [21.6, 0, 3.4]);
      A('tolib', { ...mo('Walking', f), expr: 'neutral' }, [6 + (f - 1034) * 0.05, 0, 9.2]);
      A('walker', { ...mo('Walking', f + 7), expr: 'smile', propR: 'clipboard' }, [-6, 0, -9 + (f - 1034) * 0.04]);
      break;
    }
  }
  return out;
};

// ---------- 2D effects ----------
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => {
  const S = shotAt(f), out = [];
  if (S.id === 'crazy' && f >= 176 && f < 192) { const t = q((f - 176) / 16); out.push(FX('puffT' + t, (p) => { p.g.translate(150, 700); p.g.scale(1.1, 1.1); T.fxPuff(p, t); }, [-6.1, Y, 6.6], 0.9)); }
  if (S.id === 'tour' && f >= 380 && f < 400) { const t = q((f - 380) / 20); out.push(FX('starC' + t, (p) => T.fxStars(p, t), [18, Y + 1.6, 1.8], 0.7)); }
  if (S.id === 'hook' || S.id === 'hall') { // sparks from the riveting gun
    const at = S.id === 'hook' ? [-2.2, 3.9, -17.2] : [19.0, 1.7, 0.9];
    if (Math.floor(f / 5) % 2) { const t = q(((f % 5) / 5), 1); out.push(FX('spark' + t, (p) => T.fxBurst(p, t, '#ffd36b', 8, 20, 110), at, 0.35)); }
  }
  if (S.id === 'cheer' && f >= 1012) { const t = q(((f - 1012) / 21) % 1, 2); out.push(FX('stars' + t, (p) => T.fxStars(p, t), [1.4, Y + 2.6, 2.2], 1.1)); }
  return out;
};
