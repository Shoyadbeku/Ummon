// "Qush va poyezd": the bullet train whose nose was copied from a kingfisher. 45.24 s, 1357 frames.
export const FPS = 30, TOTAL = 1357;
const L0 = [['open', 0, 'vil'], ['chief', 59, 'vil'], ['nose', 98, 'depot'], ['jet', 132, 'depot'], ['bird', 183, 'pond'], ['present', 241, 'office'], ['laugh', 292, 'office'], ['laugh2', 334, 'office'], ['fast', 370, 'run'], ['cab', 401, 'run'], ['fast2', 446, 'run'],
  ['tiny', 481, 'depot'], ['ask', 531, 'office'], ['serious', 585, 'vil'], ['tube', 626, 'tube'], ['boom', 658, 'vil'], ['quake', 728, 'vil'], ['rattle', 760, 'house'], ['spy', 802, 'pond'], ['dive', 860, 'pond'], ['under', 895, 'under'], ['idea', 936, 'pond'],
  ['rebuild', 976, 'depot'], ['grow', 1036, 'depot'], ['gone', 1090, 'vil'], ['calm', 1149, 'house'], ['faster', 1193, 'run'], ['energy', 1266, 'power'], ['end', 1327, 'vil']];
export const SHOTS = L0.map(([id, a, set], i) => ({ id, a, b: (L0[i + 1] ? L0[i + 1][1] : TOTAL) - 1, set }));
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const X0 = { vil: 0, run: 300, office: 600, pond: 900, under: 1200, depot: 1500, house: 1800, tube: 2100, power: 2400 };
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const easeOut = (t) => 1 - Math.pow(1 - clamp(t), 3);
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
const ramp = (f, a, b) => clamp((f - a) / (b - a));

const BASE = { az: 62, el: 50, sky: '#e6ecff', ground: '#a89a90', hemi: 1.7, sun: '#fff0d2', sunI: 1.8, fog: '#d6ecff', fogNear: 70, fogFar: 420, skyTop: '#2f86ea', skyHor: '#cdeaff', sat: 1.24, vig: 0.4, shadowExt: 14, bloom: 0.45, ao: 0.5, rim: 0.12 };
const LS = {
  vil: { shadowExt: 26 }, run: { shadowExt: 16 }, pond: { shadowExt: 10, az: 75 }, office: { shadowExt: 8, az: 70, el: 58, fogNear: 30, fogFar: 120 }, house: { shadowExt: 7, az: 70, el: 58 }, depot: { shadowExt: 14, az: 60, el: 60, sky: '#e4e0ff', ground: '#8f83b8', hemi: 1.75 },
  under: { sky: '#d8f6ff', ground: '#4f9ed0', hemi: 1.8, sun: '#e8fbff', sunI: 1.4, fog: '#2fa6de', fogNear: 5, fogFar: 26, shadowExt: 7, gain: '#eefaff' }, tube: { sky: '#d9cfff', ground: '#6a5aa8', hemi: 1.6, sunI: 1.2, fog: '#1d1838', fogNear: 18, fogFar: 90, shadowExt: 9, vig: 0.55 }, power: { shadowExt: 9, az: 65, el: 50, fogNear: 60, fogFar: 200 } };
const LI = { serious: { skyTop: '#3a2a6e', skyHor: '#ff8a5a', sky: '#c9b8ff', ground: '#6a4a6a', hemi: 1.25, sun: '#ffb27a', sunI: 1.5, fog: '#e08a78', vig: 0.62 }, laugh2: { vig: 0.55 }, quake: { gain: '#ffeadb', vig: 0.5, az: 145, el: 42 }, rattle: { gain: '#ffeadb', vig: 0.55 }, spy: { sun: '#ffe9b8' }, tiny: { vig: 0.5 }, end: { shadowExt: 14 }, chief: { shadowExt: 14 }, open: { shadowExt: 14 } };
export const lightFor = (S) => ({ ...BASE, ...(LS[S.set] || {}), ...(LI[S.id] || {}) });
export const worldAt = () => ({});

// where the train's nose tip is (village track)
export const trainZ = (f, S) => { switch (S.id) { case 'open': return f < 18 ? 5.6 + 5 * (f / 18) ** 2 : 10.6 + 0.78 * (f - 18) + 0.05 * (f - 18) ** 2; case 'chief': return 40 + (f - 59) * 1.9; case 'boom': return -34 + (f - 658) * 1.7; case 'gone': return -34 + (f - 1090) * 1.35; case 'end': return 3.2; } return null; };
export const fishX = (f) => (f < 913 ? lerp(0.75, -0.05, ramp(f, 895, 913)) : 99);
const diveP = (t) => [lerp(0.1, -0.35, t), t < 0.25 ? 3.2 + 0.5 * Math.sin(t / 0.25 * Math.PI / 2) : 3.7 - 4.6 * ((t - 0.25) / 0.75) ** 1.7, lerp(0, 1.1, t)];
export const birdAt = (f, S) => { const u = (f - S.a) / (S.b - S.a), w = Math.sin(f * 0.25), fl = { th: 1.3, spread: 1.45, flap: 0.75 * Math.sin(f * 0.95) };
  switch (S.id) {
    case 'open': { const g = ramp(f, 14, 22), sh = f < 14 ? 0 : 1; return { p: [2.55, 1.27, 10.6], s: 1.75, r: [0, f < 5 ? -0.75 : lerp(-0.75, -0.35, smooth((f - 5) / 8)), sh * (-0.22 * g + 0.07 * Math.sin(f * 1.9))], o: { open: f > 2 ? 0.32 + 0.1 * Math.sin(f * 1.3) : 0.1, spread: g * (0.9 + 0.35 * Math.sin(f * 1.6)), sq: f < 6 ? 0.1 * Math.sin(f) : 0.03 * Math.sin(f * 1.5), cock: 0.12 * Math.sin(f * 0.5) } }; }
    case 'bird': return { p: [0.05, 3.2, 0.05], s: 1.6, r: [0, lerp(-1.25, -0.75, smooth(u)), 0], o: { nod: 0.12 * Math.sin(f * 0.18), cock: f > 206 ? 0.22 * smooth((f - 206) / 8) : 0, sq: 0.02 * w, open: f > 214 && f < 226 ? 0.25 * Math.abs(Math.sin((f - 214) * 0.5)) : 0, spread: f > 224 ? 0.35 * Math.abs(Math.sin((f - 224) * 0.4)) : 0 } };
    case 'tiny': return { p: [0, 2.53, 1.95], s: 1.35, r: [0, -0.75 + 0.25 * Math.sin(f * 0.08), 0], o: { fish: f >= 499, cock: 0.2 * Math.sin(f * 0.16), sq: f >= 499 && f < 508 ? 0.12 * Math.sin((f - 499) * 0.9) : 0.02 * w } };
    case 'ask': return { p: [0.12, 1.42, 2.72], s: 1.0, r: [0, -0.35 + 0.3 * Math.sin(f * 0.09), 0], o: { cock: 0.25 * Math.sin(f * 0.13), sq: 0.03 * w, open: 0.12 * Math.max(0, Math.sin(f * 0.4)) } };
    case 'spy': return { p: [1.25, 3.2, 0.0], s: 2.2, r: [0, -0.7 + 0.5 * Math.sin(f * 0.07), 0], o: { cock: 0.2 * Math.sin(f * 0.1), nod: 0.15 * Math.sin(f * 0.16) } };
    case 'dive': { const t = ramp(f, 864, 888); if (t <= 0) return { p: [0.1, 3.2, 0], s: 1.6, r: [0, -0.6, 0], o: { sq: 0.12 * Math.sin((f - 860) * 0.8), nod: 0.3 } }; const q = smooth(ramp(f, 865, 874)); return { p: diveP(t), s: 1.6, r: [lerp(0, Math.PI / 2 - 0.2, q), 0.25 * (1 - q), 0.45 * q], o: { th: lerp(0.4, 1.4, q), spread: 1.3 * Math.sin(Math.PI * ramp(f, 864, 875)), flap: 0, top: q > 0.6 } }; }
    case 'under': { if (f < 896) return null; if (f < 914) { const t = easeOut(ramp(f, 896, 914)); return { p: [-0.05, lerp(4.4, 0.85, t), 0.0], s: 1.9, r: [Math.PI / 2 - 0.05, 0, 0.45 + 0.4 * (1 - t)], o: { top: true, th: 1.42, spread: 0.12, open: f > 906 ? 0.35 : 0 } }; } const t = ramp(f, 916, 936), k = smooth(ramp(f, 913, 922)); return { p: [lerp(-0.05, -0.5, t), lerp(0.85, 0.2, k) + 3.2 * t * t, 0.1], s: 1.9, r: [lerp(Math.PI / 2, -0.7, k), 0.35 * k, 0], o: { top: k < 0.4, th: lerp(1.42, 0.55, k), spread: 0.55 * k, flap: 0.7 * Math.sin(f * 0.9), fish: true } }; }
    case 'idea': { const t = ramp(f, 938, 974); return { p: [lerp(-3.4, 3.6, t), 3.9 + 0.3 * Math.sin(t * 3.1), 1.6], s: 1.5, r: [-0.1, Math.PI / 2, 0], o: { ...fl, fish: true } }; }
    case 'grow': return { p: [-0.1 + 0.1 * w, 5.1 + 0.12 * Math.sin(f * 0.3), 4.2], s: 1.9, r: [0, 0.35, 0], o: { th: 0.9, spread: 1.5, flap: 0.8 * Math.sin(f * 1.1), open: f > 1062 ? 0.25 : 0 } };
    case 'gone': return { p: [4.2, 1.27, 8.8], s: 1.6, r: [0, f < 1112 ? 0.2 : 0.2 - 0.6 * smooth((f - 1112) / 14), 0], o: { cock: 0.2 * Math.sin(f * 0.12), sq: 0.02 * w, nod: 0.08 * w } };
    case 'faster': return { p: [3.15 + 0.12 * Math.sin(f * 0.13), 4.35 + 0.18 * Math.sin(f * 0.21), 4.0 + 1.8 * Math.sin(u * 2.2)], s: 2.3, r: [0, 0, 0.12 * Math.sin(f * 0.17)], o: { ...fl, open: 0.2 } };
    case 'energy': return { p: [-1.0 + 0.1 * w, 2.95 + 0.1 * Math.sin(f * 0.3), 0.6], s: 1.25, r: [0, 0.5, 0], o: { th: 0.9, spread: 1.5, flap: 0.8 * Math.sin(f * 1.1) } };
    case 'end': return { p: [-3.55, 2.93 + 0.03 * Math.abs(Math.sin(f * 0.4)), 6.45], s: 1.35, r: [0, 0.3 * Math.sin(f * 0.12), 0], o: { cock: 0.2 * Math.sin(f * 0.2), spread: 0.9 * Math.abs(Math.sin((f - 1327) * 0.22)), open: 0.2 } };
  } return null; };

const CAMS = {
  open: [ { f: 0, pos: [3.15, 1.3, 13.7], look: [0.35, 2.0, 5], fov: 50, roll: -7 }, { f: 18, pos: [3.3, 1.35, 13.8], look: [0.9, 1.9, 5], fov: 54, roll: -3 }, { f: 58, pos: [3.5, 1.5, 14.0], look: [1.5, 1.8, 5], fov: 54, roll: 4 } ],
  chief: [ { f: 59, pos: [-3.3, 2.0, 10.6], look: [-2.75, 2.25, 4], fov: 50, roll: 4 }, { f: 97, pos: [-3.7, 2.3, 9.6], look: [-3.0, 2.25, 4], fov: 46, roll: -2 } ],
  nose: [ { f: 98, pos: [-1.4, 1.2, 11.6], look: [0.45, 1.85, 1], fov: 48, roll: -4 }, { f: 131, pos: [0.6, 1.6, 10.8], look: [0.45, 1.75, 1], fov: 48, roll: 2 } ],
  jet: [ { f: 132, pos: [0.3, 1.8, 15.2], look: [-0.2, 2.5, 2], fov: 50, roll: 3 }, { f: 166, pos: [0.0, 1.8, 14.8], look: [-0.2, 2.3, 2], fov: 49, roll: -1 }, { f: 182, pos: [0.1, 1.8, 14.0], look: [-0.1, 2.2, 2], fov: 48, roll: -2 } ],
  bird: [ { f: 183, pos: [-0.7, 3.45, 3.5], look: [-0.32, 3.62, 0], fov: 42, roll: -5 }, { f: 240, pos: [0.0, 3.7, 2.9], look: [-0.27, 3.64, 0], fov: 40, roll: 3 } ],
  present: [ { f: 241, pos: [-0.7, 1.5, 4.0], look: [0.05, 1.9, -4], fov: 50, roll: 3 }, { f: 291, pos: [0.25, 1.6, 3.2], look: [0.05, 1.9, -4], fov: 50, roll: -2 } ],
  laugh: [ { f: 292, pos: [-0.5, 1.3, 6.6], look: [0, 1.25, 0], fov: 52, roll: -4 }, { f: 333, pos: [0.4, 1.4, 6.0], look: [0, 1.3, 0], fov: 51, roll: 3 } ],
  laugh2: [ { f: 334, pos: [0.2, 1.5, 4.4], look: [0, 1.4, 0], fov: 50, roll: 3 }, { f: 369, pos: [-0.1, 1.5, 3.5], look: [0, 1.42, 0], fov: 46, roll: -3 } ],
  fast: [ { f: 370, pos: [5.6, 1.1, 11], look: [0.2, 2.2, -3], fov: 50, roll: -7 }, { f: 400, pos: [4.6, 1.5, 9.5], look: [0.2, 2.1, -3], fov: 54, roll: -2 } ],
  cab: [ { f: 401, pos: [0.4, 3.25, -3.3], look: [0.02, 2.95, 1], fov: 58, roll: 3 }, { f: 445, pos: [0.05, 3.2, -2.6], look: [0.03, 2.95, 1], fov: 56, roll: -2 } ],
  fast2: [ { f: 446, pos: [-3.6, 0.7, 9], look: [0, 2.0, -1], fov: 56, roll: 6 }, { f: 480, pos: [-2.6, 1.0, 6.6], look: [0.1, 2.0, -1], fov: 58, roll: -1 } ],
  tiny: [ { f: 481, pos: [0.4, 2.95, 4.0], look: [0, 2.9, 1.9], fov: 40, roll: -4 }, { f: 501, pos: [0.3, 2.9, 4.2], look: [0, 2.85, 1.9], fov: 42, roll: 1 }, { f: 524, pos: [0.5, 2.3, 11.4], look: [0, 1.95, 1], fov: 48, roll: 2 }, { f: 530, pos: [0.45, 2.3, 11.5], look: [0, 1.95, 1], fov: 48, roll: 1 } ],
  ask: [ { f: 531, pos: [0.7, 1.7, 6.7], look: [0, 1.3, 1.5], fov: 50, roll: 4 }, { f: 584, pos: [-0.4, 1.7, 6.1], look: [0, 1.32, 1.5], fov: 49, roll: -2 } ],
  serious: [ { f: 585, pos: [0.9, 1.5, 9.5], look: [0, 1.75, 0], fov: 46, roll: -5 }, { f: 625, pos: [0.15, 1.6, 7.6], look: [0, 1.72, 0], fov: 38, roll: 1 } ],
  tube: [ { f: 626, pos: [1.0, 1.5, 11.5], look: [0, 2.0, 0], fov: 58, roll: 5 }, { f: 657, pos: [-0.5, 1.6, 10.4], look: [0, 2.05, 0], fov: 62, roll: -4 } ],
  boom: [ { f: 658, pos: [5.2, 2.0, 15], look: [0.4, 3.6, -20], fov: 42, roll: 2 }, { f: 680, pos: [5.6, 2.1, 15.5], look: [0.4, 4.2, -20], fov: 44, roll: -2 }, { f: 727, pos: [6.0, 2.6, 17], look: [0.4, 5.0, -20], fov: 48, roll: 3 } ],
  quake: [ { f: 728, pos: [-0.6, 2.0, 2.9], look: [11, 2.55, 2.0], fov: 46, roll: -4 }, { f: 759, pos: [0.4, 2.0, 1.4], look: [11, 2.6, 2.0], fov: 46, roll: 4 } ],
  rattle: [ { f: 760, pos: [0.5, 1.5, 5.9], look: [0, 1.4, -1], fov: 50, roll: 4 }, { f: 801, pos: [-0.3, 1.5, 5.3], look: [0, 1.4, -1], fov: 50, roll: -4 } ],
  spy: [ { f: 802, pos: [-0.7, 1.35, 12.6], look: [0, 2.0, 3], fov: 46, roll: -3 }, { f: 859, pos: [0.3, 1.4, 11.2], look: [0.05, 2.0, 3], fov: 45, roll: 2 } ],
  dive: [ { f: 860, pos: [-1.2, 2.9, 6.4], look: [-0.1, 2.9, 0], fov: 44, roll: 4 }, { f: 874, pos: [-1.0, 2.2, 6.6], look: [-0.15, 2.2, 0.3], fov: 46, roll: 0 }, { f: 890, pos: [-0.7, 1.5, 6.4], look: [-0.25, 0.9, 0.8], fov: 46, roll: -3 }, { f: 894, pos: [-0.7, 1.45, 6.2], look: [-0.27, 0.8, 0.8], fov: 46, roll: -3 } ],
  under: [ { f: 895, pos: [0.5, 0.4, 6.4], look: [0, 0.55, 0], fov: 48, roll: 4 }, { f: 935, pos: [-0.3, 0.3, 5.6], look: [-0.05, 0.35, 0], fov: 47, roll: -3 } ],
  idea: [ { f: 936, pos: [0.4, 1.5, 11.4], look: [0, 1.65, 5], fov: 44, roll: -3 }, { f: 975, pos: [-0.2, 1.5, 10.5], look: [0, 1.65, 5], fov: 44, roll: 2 } ],
  rebuild: [ { f: 976, pos: [4.4, 1.6, 8.4], look: [0, 1.9, -3.5], fov: 50, roll: -4 }, { f: 1035, pos: [2.8, 2.6, 8.6], look: [0, 1.9, -3.5], fov: 48, roll: 1 } ],
  grow: [ { f: 1036, pos: [3.6, 3.3, 12.6], look: [0.1, 2.0, -0.5], fov: 48, roll: 2 }, { f: 1060, pos: [4.6, 4.2, 14.8], look: [0.1, 2.2, 0], fov: 49, roll: -3 }, { f: 1089, pos: [3.4, 3.6, 14.6], look: [0, 2.3, 0], fov: 48, roll: 0 } ],
  gone: [ { f: 1090, pos: [4.2, 1.8, 14.2], look: [0.8, 3.4, -18], fov: 42, roll: -3 }, { f: 1148, pos: [4.0, 1.9, 13.6], look: [0.7, 3.6, -18], fov: 41, roll: 2 } ],
  calm: [ { f: 1149, pos: [-0.5, 1.5, 6.1], look: [0, 1.25, -1], fov: 50, roll: -2 }, { f: 1192, pos: [0.3, 1.45, 5.4], look: [0, 1.25, -1], fov: 48, roll: 1 } ],
  faster: [ { f: 1193, pos: [5.4, 1.3, 14.5], look: [0.6, 3.1, -4], fov: 52, roll: -6 }, { f: 1222, pos: [5.0, 2.2, 14.5], look: [0.5, 3.0, -3], fov: 54, roll: 2 }, { f: 1265, pos: [4.0, 3.2, 15.5], look: [0.4, 2.8, 0], fov: 54, roll: -3 } ],
  energy: [ { f: 1266, pos: [0.6, 1.8, 8.9], look: [0.05, 2.9, -1], fov: 51, roll: 3 }, { f: 1326, pos: [-0.3, 2.0, 8.3], look: [0.05, 2.85, -1], fov: 50, roll: -2 } ],
  end: [ { f: 1327, pos: [-3.0, 2.2, 13.8], look: [-2.75, 2.35, 3], fov: 46, roll: -3 }, { f: 1356, pos: [-3.2, 2.35, 12.0], look: [-2.95, 2.4, 3], fov: 44, roll: 1 } ] };
const FOCUS = { open: [2.4, 1.6, 9], chief: [-3.6, 2, 5], nose: [0.8, 1.5, 4], jet: [0.2, 2, 4], bird: [0, 3.6, 0], present: [-0.9, 1.4, -2], laugh: [0, 1.2, 1], laugh2: [0, 1.4, 1], fast: [0.5, 2, 1], cab: [0, 2.9, 0], fast2: [0, 2, 0], tiny: [0, 2.7, 2], ask: [0, 1.3, 2.4], serious: [0, 1.6, 3], tube: [0, 2, 1], boom: [0, 4, -20], quake: [8, 2, 2], rattle: [0, 1.4, 1], spy: [0, 1.4, 7.5], dive: [0, 2, 0.5], under: [0, 0, 0], idea: [0, 1.5, 7.5], rebuild: [0, 1.6, 0], grow: [0, 2, 2], gone: [0, 3, -4], calm: [0, 1.3, 1], faster: [0.5, 2.6, 0], energy: [0, 2, 0.5], end: [-3.4, 2, 6] };
const KICKS = [{ f: 16, a: 0.05 }, { f: 170, a: 0.05 }, { f: 420, a: 0.02 }, { f: 680, a: 0.09 }, { f: 688, a: 0.05 }, { f: 731, a: 0.03 }, { f: 741, a: 0.03 }, { f: 751, a: 0.03 }, { f: 763, a: 0.03 }, { f: 773, a: 0.03 }, { f: 783, a: 0.03 }, { f: 793, a: 0.03 }, { f: 1038, a: 0.03 }];
const keyed = (K, f) => { if (f <= K[0].f) return { ...K[0] }; if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) { const r = (f - K[i].f) / (K[i + 1].f - K[i].f), t = lerp(r, smooth(r), 0.75), a = K[i], b = K[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; } };
const off = (p, x) => [p[0] + x, p[1], p[2]];
export const camAt = (f) => { const S = shotAt(f), x = X0[S.set], c = keyed(CAMS[S.id], f);
  c.pos = [c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.roll = c.roll || 0;
  if (['fast', 'fast2', 'tube', 'faster'].includes(S.id) || (S.id === 'open' && f > 14) || (S.id === 'boom' && f > 683 && f < 710)) { c.look = [c.look[0], c.look[1] + 0.035 * Math.sin(f * 2.3), c.look[2]]; c.roll += 0.35 * Math.sin(f * 1.7); }
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * 22; } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f >= 680 && f < 685 ? 0.55 * (1 - (f - 680) / 5) : 0);
  const F = FOCUS[S.id]; c.pos = off(c.pos, x); c.look = off(c.look, x); c.F = off(F, x); c.shadowAt = [c.F[0], 0, c.F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: { office: 9, house: 6, pond: 7, depot: 5, under: 5 }[S.set] || 0, near: 0.12 }; };

const CAST = {
  eng: { outfit: 'lab', shirt: '#7fc4ff', tie: '#ee2f2b', hairStyle: 'hair', hair: '#2f3050', glasses: 'round' },
  bosh: { outfit: 'suit', top: '#d98a1f', tie: '#2b4a9c', hairStyle: 'bald', hair: '#9a5a34', moustache: '#8a4a26' },
  aki: { outfit: 'vest', top: '#2f6fd0', hat: 'hardhat', hatCol: '#ffcf2e' },
  rina: { outfit: 'suit', top: '#e2447a', shirt: '#fff4d8', hairStyle: 'bun', hair: '#5b2f8a' },
  taro: { outfit: 'overalls', top: '#d6f0ff', pants: '#b03a2a', hat: 'hardhat', hatCol: '#ff7a3a' },
  buvi: { outfit: 'dress', top: '#7a52c4', hairStyle: 'bun', hair: '#e6e2ee' },
  bobo: { outfit: 'tee', top: '#2f9a92', pants: '#5a4a3a', hairStyle: 'bald', hair: '#f4f2ee', beard: '#f7f5f0' },
  bola: { outfit: 'tee', top: '#ffcf2e', pants: '#2f6fd0', hairStyle: 'spiky', hair: '#ff6a2a', kid: true },
  mash: { outfit: 'pilot', hat: 'pilot' },
};
const blinkAt = (f, seed) => ((f + seed * 13) % (38 + (seed * 17) % 31) < 4 ? 1 : 0);
const CS = 1.25;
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
  const S = shotAt(f), out = [], ox = X0[S.set];
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(extra.cs || CS, extra.cs || CS); T.rick(g, CAST[who], o); g.restore(); }, x: ox + pos[0], y: pos[1], z: pos[2], ground: extra.g0 ?? pos[1], ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), Py = 1.06;
  switch (S.id) {
    case 'chief': A('eng', { expr: f < 78 ? 'proud' : 'wink', L: 'hip', R: f < 76 ? { a: 'hang', b: 'point', t: r1(back(ramp(f, 64, 74))) } : 'thumb', headTilt: tilt(f, 5, 0.22) }, [-3.55, Py, 5.4]); A('taro', { expr: 'hungry', ...flap(f, 0), headTilt: tilt(f, 6, 0.3) }, [-4.6, Py + 0.1 * bob(), 2.4], { g0: Py }); break;
    case 'nose': A('eng', { expr: f < 122 ? 'think' : 'sly', L: { a: 'point', b: 'wave', t: r1(0.4 * osc(0.3)) }, R: f < 122 ? 'chin' : 'hip', look: -0.8, headTilt: tilt(f, 6, 0.18), talk: talk(f, 100, 142) }, [1.5, 0, 4.4]); break;
    case 'jet': A('eng', { expr: f < 168 ? 'think' : 'stern', L: f < 168 ? 'chin' : 'hip', R: f < 168 ? 'hang' : { a: 'wave', b: 'holdUp', t: osc(0.8) }, look: 0.8, headTilt: f < 168 ? tilt(f, 5, 0.25) : r1(9 * Math.sin(f * 0.55)) }, [-0.45, 0, 7.6]); break;
    case 'present': A('eng', { expr: f < 266 ? 'beam' : 'proud', R: 'hip', L: { a: 'point', b: 'up', t: r1(0.45 * osc(0.28)) }, talk: talk(f, 246, 286), look: -0.7, headTilt: tilt(f, 6, 0.24) }, [1.02, 0, -1.7]); break;
    case 'laugh': { A('bosh', { expr: 'laugh', ...(Math.floor(f / 4) % 2 ? { L: 'hold', R: 'hold' } : { L: 'hold', R: 'wave' }), headTilt: tilt(f, 9, 0.55) }, [-0.95, 0.07 * bob(), 1.2], { g0: 0 }); A('rina', { expr: 'laugh', L: 'point', R: 'mouth', headTilt: tilt(f, 8, 0.5, 2) }, [0.95, 0.07 * bob(1), 1.25], { g0: 0 }); A('aki', { expr: 'laugh', ...mo('Laughing', (f - 292) * 1.4 + 40), headTilt: tilt(f, 8, 0.6, 1) }, [0.02, 0, 0.0]); A('taro', { expr: 'laugh', ...flap(f, 1), headTilt: tilt(f, 9, 0.5, 3) }, [-1.75, 0.1 * bob(2), -0.6], { g0: 0 }); break; }
    case 'laugh2': { const t = ramp(f, 334, 346); A('eng', { expr: f < 350 ? 'nervous' : 'sad', L: 'hang', R: 'hang', headTilt: r1(-6 * smooth((f - 348) / 10)), look: f < 350 ? tilt(f, 1, 0.5) : 0, squash: r1(3 * smooth((f - 348) / 10)) / 100 }, [0, 0, 1.0]); A('bosh', { expr: 'laugh', R: 'point', L: 'hold', headTilt: tilt(f, 9, 0.6) }, [lerp(-2.2, -0.92, back(t)), 0.05 * bob(), 0.55], { g0: 0 }); A('rina', { expr: 'laugh', L: 'point', R: 'wave', headTilt: tilt(f, 9, 0.6, 2) }, [lerp(2.2, 0.92, back(t)), 0.05 * bob(1), 0.55], { g0: 0 }); A('aki', { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 9, 0.5, 1) }, [-0.5, 0.08 * bob(2), -0.7], { g0: 0 }); A('taro', { expr: 'laugh', L: 'wave', R: 'up', headTilt: tilt(f, 9, 0.5, 4) }, [0.6, 0.08 * bob(3), -0.8], { g0: 0 }); break; }
    case 'cab': A('mash', { expr: f < 420 ? 'grin' : 'panic', L: { a: 'point', b: 'hold', t: r1(0.4 * osc(0.4)) }, R: f < 420 ? 'thumb' : 'up', headTilt: tilt(f, 5, f < 420 ? 0.2 : 0.7), look: f < 420 ? -0.5 : 0 }, [-0.52, 1.62, -0.35], { s: 0.98, blob: false }); break;
    case 'tiny': if (f > 500) { A('bosh', { expr: 'shock', L: 'hip', R: { a: 'point', b: 'up', t: 0.5 }, look: 0.8, headTilt: 7 + tilt(f, 3, 0.3) }, [-0.72, 0, 5.4]); A('aki', { expr: 'nervous', ...mo('Shrugging', (f - 500) * 1.2), look: -0.8, headTilt: tilt(f, 6, 0.25) }, [1.15, 0, 5.3]); } break;
    case 'ask': A('bosh', { expr: f < 556 ? 'think' : 'stern', ...mo('Shrugging', (f - 531) * 1.0), talk: talk(f, 534, 556), headTilt: tilt(f, 7, 0.24) }, [-1.02, 0, 1.4]); A('rina', { expr: f < 556 ? 'smirk' : 'laugh', L: { a: 'point', b: 'wave', t: osc(0.3) }, R: 'hip', talk: talk(f, 556, 578), look: -0.7, headTilt: tilt(f, 7, 0.26, 2) }, [1.0, 0, 1.3]); break;
    case 'serious': A('eng', { expr: 'stern', L: 'cross', R: 'cross', headTilt: tilt(f, 3, 0.12), look: 0 }, [0, 0.32, 3.4]); break;
    case 'quake': { A('buvi', { expr: 'panic', L: 'wave', R: 'wave', headTilt: tilt(f, 9, 0.9) }, [6.85, 0.05 * bob(), 1.15], { g0: 0 }); A('bobo', { expr: 'shock', L: 'up', R: 'up', headTilt: tilt(f, 9, 0.8, 2) }, [6.85, 0.08 * bob(1), 2.75], { g0: 0 }); break; }
    case 'rattle': { A('buvi', { expr: 'panic', ...flap(f, 0), headTilt: tilt(f, 9, 0.7) }, [-1.02, 0.06 * bob(), 0.5], { g0: 0 }); A('bobo', { expr: 'shock', L: 'wave', R: 'wave', headTilt: tilt(f, 9, 0.8, 2) }, [1.02, 0.06 * bob(1), 0.4], { g0: 0 }); A('bola', { expr: 'dizzy', ...flap(f, 1), headTilt: tilt(f, 10, 0.6, 1) }, [0.0, 0.1 * bob(2), 0.2], { g0: 0 }); globalThis.SPIN = -f * 0.35; out[out.length - 1].key += f; break; }
    case 'spy': { const up = f < 846; A('eng', { expr: up ? 'smile' : 'hungry', L: 'hang', R: up ? 'mouth' : { a: 'mouth', b: 'point', t: 0.6 }, propR: up ? null : 'binoculars', ...(up ? { over: ['binoculars', 0, -14, 1.75] } : {}), headTilt: tilt(f, 6, 0.13) }, [-0.3, 0.18, 7.55]); break; }
    case 'idea': A('eng', { expr: f < 940 ? 'shock' : f < 956 ? 'hungry' : 'beam', L: f < 944 ? 'hang' : { a: 'wave', b: 'up', t: osc(0.45) }, R: f < 944 ? 'chin' : 'point', headTilt: tilt(f, 6, 0.3) }, [0, 0.18 + (f > 944 ? 0.1 * bob() : 0), 7.5], { g0: 0.18 }); break;
    case 'rebuild': A('eng', { expr: 'proud', L: { a: 'point', b: 'up', t: osc(0.25) }, R: 'hip', look: -0.7, talk: talk(f, 980, 1030), headTilt: tilt(f, 5, 0.22) }, [2.45, 0, 2.4]); A('taro', { expr: 'grin', L: 'hang', R: { a: 'hold', b: 'up', t: osc(0.5) }, propR: 'wrench', headTilt: tilt(f, 6, 0.3) }, [2.5, 0, -2.6]); break;
    case 'grow': A('eng', { expr: f < 1052 ? 'hungry' : 'proud', ...(f < 1056 ? { L: 'point', R: 'hip' } : flap(f)), headTilt: tilt(f, 6, 0.3) }, [1.75, f > 1056 ? 0.12 * bob() : 0, 6.4], { g0: 0 }); A('taro', { expr: f < 1050 ? 'shock' : 'laugh', ...(f < 1050 ? { L: 'wave', R: 'wave' } : flap(f, 1)), headTilt: tilt(f, 6, 0.35, 1) }, [2.75, f > 1050 ? 0.12 * bob(1) : 0, 4.0], { g0: 0 }); break;
    case 'calm': A('buvi', { expr: 'bliss', L: 'hang', R: { a: 'mouth', b: 'hold', t: r1(0.5 + 0.5 * Math.sin(f * 0.14)) }, propR: 'coffee', headTilt: tilt(f, 4, 0.14) }, [-0.95, 0, 0.6]); A('bobo', { expr: 'bliss', L: { a: 'mouth', b: 'hold', t: r1(0.5 + 0.5 * Math.sin(f * 0.14 + 2)) }, propL: 'coffee', R: 'hip', headTilt: tilt(f, 4, 0.13, 2) }, [0.95, 0, 0.6]); A('bola', { expr: 'smile', L: 'wave', R: { a: 'wave', b: 'up', t: osc(0.35) }, headTilt: tilt(f, 6, 0.2, 1) }, [0, 0, 0.1]); break;
    case 'energy': { const d = f >= 1297; A('eng', { expr: !d ? 'smile' : f < 1312 ? 'hungry' : 'proud', L: d ? { a: 'wave', b: 'up', t: osc(0.45) } : 'hip', R: 'point', look: 0.8, talk: talk(f, 1268, 1294), headTilt: tilt(f, 6, 0.24) }, [-1.05, d ? 0.08 * bob() : 0, 0.9], { g0: 0 }); break; }
    case 'end': { A('eng', { expr: f < 1342 ? 'proud' : 'wink', L: 'hip', R: 'thumb', headTilt: 0 }, [-3.55, Py, 6.4]); A('bosh', { expr: 'beam', ...(Math.floor(f / 3) % 2 ? { L: 'hold', R: 'hold' } : { L: 'holdUp', R: 'holdUp' }), headTilt: tilt(f, 6, 0.4) }, [-4.65, Py + 0.05 * bob(), 5.2], { g0: Py }); A('rina', { expr: 'laugh', ...flap(f), headTilt: tilt(f, 6, 0.4, 2) }, [-2.65, Py + 0.12 * bob(1), 4.9], { g0: Py }); A('aki', { expr: 'laugh', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.45, 1) }, [-5.4, Py + 0.12 * bob(2), 3.4], { g0: Py }); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [];
  const puff = (a, x, z, s = 1, n = 16, y = 0) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, '#ffe45c', 12, 60, 240); }, [x, y, z], s)); };
  const bubble = (a, b, x, y, z, s, prop, k = 2.6) => { if (f < a || f > b) return; const t = q2(back(ramp(f, a, a + 9))), w = q2(0.04 * Math.sin(f * 0.2)); out.push(FX('bub' + prop + t + w, (p) => { const g = p.g; g.translate(300, 500); g.scale(t, t); g.lineWidth = 9; g.strokeStyle = '#2b1f1c'; g.fillStyle = '#ffffff'; const c = [[-130, 10, 95], [-60, -90, 105], [70, -95, 110], [140, 0, 95], [60, 85, 105], [-60, 90, 100]]; for (const pass of [0, 1]) for (const [cx, cy, r] of c) { g.beginPath(); g.arc(cx, cy, pass ? r - 5 : r, 0, 7); g.fill(); if (!pass) g.stroke(); } g.beginPath(); g.ellipse(0, 0, 150, 110, 0, 0, 7); g.fill(); for (const [cx, cy, r] of [[-40, 235, 27], [-15, 295, 17]]) { g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.stroke(); } g.rotate(w); T.drawProp(g, prop, 0, 25, k); }, [x, y, z], s)); };
  for (const e of []) e;
  const ox = X0[S.set];
  if (S.id === 'jet') { puff(170, 1.45, 6.0, 1.5, 12, 1.2); }
  if (S.id === 'grow') { for (let i = 0; i < 5; i++) puff(1037 + i * 4, i % 2 ? 2.0 : -2.0, 2.5 + i, 1.4, 16, 0.4); }
  if (S.id === 'dive') { puff(888, -0.35, 1.15, 0.42, 9, -0.02); }
  if (S.id === 'gone') puff(1138, 0, -21.6, 2.4, 11, 6.6);
  if (S.id === 'rattle') { puff(784, -1.95, -1.4, 0.8); puff(789, 1.95, -1.4, 0.8); }
  if (S.id === 'chief') for (let i = 0; i < 5; i++) puff(60 + i * 8, -2.4, 3 - i, 0.8, 16, 0.9);
  out.forEach((o) => { o.x += ox; });
  return out; };
