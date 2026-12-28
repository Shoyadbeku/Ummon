// "Klaviatura chiziqlari": the two little ridges on the home keys. 42.25 s, 1268 frames.
export const FPS = 30, TOTAL = 1268;
export const OX = { giant: 0, zavod: 100, majlis: 200, ofis: 300, tun: 400, nur: 500 };
export const SHOTS = [
  { id: 'hook', a: 0, b: 48, set: 'giant' }, { id: 'firma', a: 49, b: 84, set: 'zavod' }, { id: 'silliq', a: 85, b: 147, set: 'giant' }, { id: 'ikki', a: 148, b: 200, set: 'giant' }, { id: 'borma', a: 201, b: 242, set: 'giant' },
  { id: 'taklif', a: 243, b: 273, set: 'majlis' }, { id: 'muh', a: 274, b: 315, set: 'zavod' }, { id: 'etib', a: 316, b: 346, set: 'zavod' }, { id: 'kulish', a: 347, b: 370, set: 'zavod' }, { id: 'yuzlab', a: 371, b: 406, set: 'zavod' },
  { id: 'teg', a: 407, b: 461, set: 'giant' }, { id: 'mitti', a: 462, b: 501, set: 'majlis' }, { id: 'kimga', a: 502, b: 554, set: 'majlis' }, { id: 'lekin', a: 555, b: 583, set: 'zavod' }, { id: 'detal', a: 584, b: 614, set: 'nur' },
  { id: 'tez', a: 615, b: 668, set: 'ofis' }, { id: 'ozgar', a: 669, b: 714, set: 'ofis' }, { id: 'osha', a: 715, b: 774, set: 'giant' }, { id: 'chap', a: 775, b: 858, set: 'giant' }, { id: 'markaz', a: 859, b: 899, set: 'giant' },
  { id: 'ular', a: 900, b: 931, set: 'giant' }, { id: 'qaramay', a: 932, b: 1003, set: 'ofis' }, { id: 'qorongi', a: 1004, b: 1054, set: 'tun' }, { id: 'barmoq', a: 1055, b: 1112, set: 'giant' }, { id: 'soniya', a: 1113, b: 1153, set: 'nur' },
  { id: 'koz', a: 1154, b: 1222, set: 'ofis' }, { id: 'yoz', a: 1223, b: 1267, set: 'ofis' } ];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const back = (t, s = 1.7) => { t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1; };
const lerp = (a, b, t) => a + (b - a) * t, lerp3 = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));
export const ramp = (f, a, b) => clamp((f - a) / (b - a));

// ---------- light ----------
const BASE = { az: 118, el: 56, sky: '#dfe6ff', ground: '#a88a8a', hemi: 1.75, sun: '#fff0d2', sunI: 1.75, fog: '#eaf4ff', fogNear: 22, fogFar: 90, skyTop: '#ff8468', skyHor: '#ff8468', sat: 1.22, vig: 0.42, shadowExt: 9, bloom: 0.5, ao: 0.5, rim: 0.12 };
const LS = { giant: { shadowExt: 13, az: 125, el: 52, ground: '#b08aa0', fogNear: 60, fogFar: 200, fog: '#ffb8a0' }, zavod: { shadowExt: 7, az: 115, el: 58 }, majlis: { shadowExt: 5, az: 120, el: 52 }, ofis: { shadowExt: 7, az: 118, el: 56 }, tun: { shadowExt: 5, az: 122, el: 50 }, nur: { shadowExt: 4, az: 120, el: 50 } };
const DARK = { sky: '#7f90ff', ground: '#3a2a78', hemi: 0.85, sun: '#b9c4ff', sunI: 0.75, fog: '#1a1c50', vig: 0.62, bloom: 0.8 };
export const darkAt = (f) => (f >= 1019 && f <= 1112 ? 1 : 0);
export const lightFor = (S, f) => ({ ...BASE, ...LS[S.set], ...(darkAt(f) ? DARK : {}), ...(S.id === 'qorongi' && !darkAt(f) ? { hemi: 1.45, sunI: 1.2, sun: '#ffdca0', vig: 0.55 } : {}), ...(S.id === 'ikki' ? { vig: 0.62, sunI: 1.5 } : {}), ...(S.id === 'lekin' ? { hemi: 1.2, sunI: 1.4, sky: '#c4c0ff', vig: 0.62 } : {}), ...(S.id === 'kulish' ? { vig: 0.5 } : {}) });
export const worldAt = (f) => ({ });

// ---------- giant keyboard: fingers, presses, highlighted keys ----------
export const hookAt = (f) => { const hit = (t0, x, z) => { const d = f - t0; return { p: [x, d < 0 ? Math.min(3.2, 0.035 * d * d + 0.12 * -d) : d < 7 ? -0.3 : -0.3 + 0.12 * (d - 7) + 0.03 * (d - 7) ** 2, z], tilt: 0.5 }; };
  if (f < 19) return hit(7, 0.95, 0.1); const a = hit(7, 0.95, 0.1), b = hit(33, -0.95, 0.2), t = smooth(ramp(f, 19, 27)); return { p: [lerp(a.p[0], b.p[0], t), f < 27 ? lerp(Math.min(a.p[1], 3.2), b.p[1], t) : b.p[1], lerp(a.p[2], b.p[2], t)], tilt: 0.5 }; };
export const touchAt = (f) => { let y = 3.4 * Math.pow(1 - ramp(f, 404, 416), 2); for (const t of [432, 446]) { const u = ramp(f, t - 7, t + 5); if (u > 0 && u < 1) y = Math.max(y, 0.62 * Math.sin(u * Math.PI)); } return { p: [-1.5, y - 0.05, 0.05], tilt: 0.15 }; };
const HOME = [1.5, 2.5, 3.5, 4.5], TZ = [0.12, -0.06, 0.0, 0.2];
export const handsAt = (f) => { const S = shotAt(f); if (!['chap', 'ular', 'barmoq'].includes(S.id)) return null;
  const mk = (s, lift, dx, dz, up, th = 0) => { const off = [dx, up, dz]; return { tips: HOME.map((x, i) => [s * x + dx, 0.36 + lift[i], TZ[i] + dz]), off, th: [s * 0.95 + dx * 0.7, 0.42 + th, 1.95 + dz] }; };
  const land = (t, h = 2.2) => h * Math.pow(1 - ramp(f, t - 7, t), 2);
  if (S.id === 'chap') { const L = 779, R = 795, o = [0, 822, 828, 834], w = (k) => 0.12 * Math.max(0, Math.sin(f * 0.25 + k)); const side = (s, t0) => { const hov = 0.5 * (1 - smooth(ramp(f, 816, 836))); return mk(s, HOME.map((_, i) => (i ? 0.75 * (1 - Math.pow(ramp(f, o[i] - 6, o[i]), 2)) + (f < o[i] - 6 ? w(i + s) : 0) + land(t0) : land(t0) + (f > 838 ? 0.45 * Math.max(0, Math.sin((f - 838) * 0.42)) : 0))), 0, 9 * Math.pow(1 - smooth(ramp(f, t0 - 16, t0)), 1), hov * 0.5 + land(t0, 1.5), 0.3); }; return { L: side(-1, L), R: side(1, R) }; }
  if (S.id === 'ular') { const b = (k) => (k ? 0.1 * Math.max(0, Math.sin(f * 0.3 + k)) : 1.15 * Math.max(0, Math.sin(ramp(f, 902, 918) * Math.PI))); const l = HOME.map((_, i) => b(i)); return { L: mk(-1, l, 0, 0, 0.05), R: mk(1, l, 0, 0, 0.05) }; }
  const g = smooth(ramp(f, 1077, 1090)), inn = smooth(ramp(f, 1053, 1066)), dx = (1 - g) * (1.15 + 0.5 * Math.sin((f - 1055) * 0.24)), dz = (1 - g) * 0.55 * Math.sin((f - 1055) * 0.33) + 7 * (1 - inn), l = HOME.map((_, i) => (1 - g) * (0.35 + 0.22 * Math.sin(f * 0.5 + i * 1.6)) + (f > 1096 && !i ? 0.3 * Math.max(0, Math.sin((f - 1096) * 0.5)) : 0)); return { L: mk(-1, l, dx, dz, 0.35 * (1 - g)), R: mk(1, l, dx, dz, 0.35 * (1 - g)) }; };
export const pressAt = (f) => { const S = shotAt(f), P = []; if (S.id === 'hook') { const h = hookAt(f); if (h.p[1] < 0) P.push([h.p[0], h.p[2], 1.0, -h.p[1]]); } if (S.id === 'teg') { const h = touchAt(f); if (h.p[1] < 0.02) P.push([-1.5, 0, 0.4, 0.07]); }
  const H = handsAt(f); if (H) for (const s of [H.L, H.R]) s.tips.forEach((t) => { if (t[1] < 0.4) P.push([t[0], t[2], 0.5, 0.06]); }); if (S.id === 'borma') for (const [t, x] of [[217, -1.5], [230, 1.5]]) if (f >= t && f < t + 9) P.push([x, 0, 0.4, 0.26 * Math.sin((f - t) / 9 * Math.PI)]);
  const wave = S.id === 'osha' ? (k) => 0.24 * Math.max(0, Math.sin((k.x + 7 - (f - 715) * 0.42) * 0.9)) * (f < 756 ? 1 : 0) * (k.z === 0 && Math.abs(Math.abs(k.x) - 1.5) < 0.01 && f > 733 ? 0 : 1) : S.id === 'silliq' ? (k) => 0.12 * Math.max(0, 1 - Math.hypot(k.x - slideX(f), k.z - 0.6) / 0.8) : () => 0;
  return (k) => Math.max(wave(k), ...P.map(([x, z, r, d]) => (Math.abs(k.x - x) < k.w / 2 + r - 0.5 && Math.abs(k.z - z) < r ? d : 0)), 0); };
export const glowAt = (f) => { const S = shotAt(f), r = [0, 0, 0]; if (S.id === 'ikki') { r[0] = back(ramp(f, 161, 168)) ; r[1] = back(ramp(f, 171, 178)); r[2] = smooth(ramp(f, 154, 164)); r[0] = clamp(r[0]); r[1] = clamp(r[1]); r.ring = f > 178; }
  if (S.id === 'borma') { r[0] = r[1] = 1; r.noHalo = f < 217; } if (S.id === 'teg') { r[0] = r[1] = 0.95; r.noHalo = true; } if (S.id === 'osha') { r[0] = clamp(ramp(f, 733, 739)); r[1] = clamp(ramp(f, 741, 747)); r[2] = smooth(ramp(f, 731, 745)); r.ring = f > 746; }
  if (S.id === 'chap') { r[0] = r[1] = 1; r[2] = 0.45; r.ring = true; } if (S.id === 'markaz') { r[0] = r[1] = 1; r[2] = 0.7; r.ring = true; } if (S.id === 'ular') { r[0] = r[1] = 1; r[2] = 0.3; r.ring = f > 916; } if (S.id === 'barmoq') { r[0] = r[1] = 1; r.ring = f > 1088; r.dark = true; } return r; };
export const ridgeAt = (f) => { const S = shotAt(f), one = { s: 1, y: 0 }, no = { s: 0, y: 0 }; let r = [no, no]; if (S.id === 'borma') r = [217, 230].map((t, k) => { const u = ramp(f, t - 9, t); return u <= 0 && k ? no : { s: 2.4 - 1.0 * u, y: f < t ? 2.9 * (1 - u * u) : 0, r: 2.5 * (1 - u) }; }); if (['teg', 'osha', 'chap', 'markaz', 'ular', 'barmoq'].includes(S.id)) { const k = S.id === 'teg' ? 0.75 : S.id === 'osha' || S.id === 'chap' ? 1.35 : 1.25; r = [{ ...one, s: k }, { ...one, s: k }]; } r.e = S.id === 'barmoq' ? 1.6 : ['chap', 'markaz', 'ular'].includes(S.id) ? 0.35 : 0; return r; };
export const slideX = (f) => lerp(-3.6, 1.35, 1 - Math.pow(1 - ramp(f, 85, 124), 2));
export const typed = (f) => { const S = shotAt(f); return { tez: 4 + (f - 615) * 0.75, ozgar: 45 + (f - 669) * 0.8, qaramay: 3 + (f - 932) * 0.42, koz: 8 + (f - 1154) * 0.42, yoz: 38 + (f - 1223) * 0.8 }[S.id] ?? 20; };
export const STAMPS = (f) => { const S = shotAt(f), p = (d) => (d < -7 || d > 14 ? 0 : d < 0 ? Math.pow(1 + d / 7, 3) : d < 4 ? 1 : 1 - (d - 4) / 10); return S.id === 'lekin' ? p(f - 577) : p(((f - 58) % 33 + 33) % 33 > 20 ? ((f - 58) % 33 + 33) % 33 - 33 : ((f - 58) % 33 + 33) % 33); };

// ---------- cameras (local to the set) ----------
const CAMS = {
  hook: [ { f: 0, pos: [0.4, 0.95, 6.4], look: [0.35, 2.1, 0], fov: 56, roll: -7 }, { f: 9, pos: [0.35, 0.95, 6.7], look: [0.3, 2.0, 0], fov: 56, roll: -4 }, { f: 48, pos: [-0.3, 1.4, 7.2], look: [0.2, 1.9, 0], fov: 57, roll: 4 } ],
  firma: [ { f: 49, pos: [-1.2, 1.25, 4.6], look: [0.1, 1.5, -0.6], fov: 52, roll: 4 }, { f: 84, pos: [-0.2, 1.5, 4.9], look: [0.25, 1.5, -0.6], fov: 52, roll: -2 } ],
  silliq: [ { f: 85, pos: [-2.6, 1.1, 5.0], look: [-3.0, 0.95, 0.4], fov: 52, roll: 6 }, { f: 122, pos: [1.0, 1.3, 5.2], look: [1.0, 0.85, 0.4], fov: 52, roll: -4 }, { f: 147, pos: [1.3, 1.6, 4.7], look: [1.2, 0.7, 0.4], fov: 50, roll: 2 } ],
  ikki: [ { f: 148, pos: [0.8, 2.4, 6.0], look: [0, 0.85, 0], fov: 52, roll: 4 }, { f: 200, pos: [-0.2, 4.4, 7.6], look: [0, 0.5, 0], fov: 52, roll: -2 } ],
  borma: [ { f: 201, pos: [-0.9, 1.9, 6.6], look: [-0.4, 1.0, 0], fov: 52, roll: -4 }, { f: 242, pos: [0.2, 3.3, 7.4], look: [0, 0.6, 0], fov: 52, roll: 2 } ],
  taklif: [ { f: 243, pos: [-0.5, 1.3, 4.0], look: [0.06, 1.45, 0], fov: 50, roll: -4 }, { f: 273, pos: [0.2, 1.55, 4.0], look: [0.05, 1.45, 0], fov: 50, roll: 2 } ],
  muh: [ { f: 274, pos: [0.6, 1.1, 6.3], look: [0, 1.35, 0.8], fov: 48, roll: 4 }, { f: 315, pos: [-0.3, 1.45, 5.7], look: [0, 1.35, 0.8], fov: 47, roll: -2 } ],
  etib: [ { f: 316, pos: [-0.4, 1.35, 5.8], look: [0, 1.25, 1.0], fov: 48, roll: -3 }, { f: 346, pos: [0.3, 1.5, 5.3], look: [0, 1.25, 1.0], fov: 48, roll: 2 } ],
  kulish: [ { f: 347, pos: [0.3, 1.3, 5.0], look: [0, 1.4, 0.9], fov: 46, roll: 6 }, { f: 370, pos: [-0.2, 1.45, 4.6], look: [0, 1.4, 0.9], fov: 46, roll: -5 } ],
  yuzlab: [ { f: 371, pos: [0.4, 1.5, 5.8], look: [0, 1.5, 1.4], fov: 52, roll: -4 }, { f: 406, pos: [-0.3, 2.1, 5.9], look: [0, 1.1, 1.4], fov: 50, roll: 2 } ],
  teg: [ { f: 407, pos: [0.2, 1.9, 8.0], look: [-0.4, 2.4, 0], fov: 50, roll: 4 }, { f: 428, pos: [-0.2, 2.1, 7.6], look: [-0.4, 2.35, 0], fov: 50, roll: 0 }, { f: 461, pos: [-0.6, 1.9, 7.0], look: [-0.45, 2.3, 0], fov: 50, roll: -3 } ],
  mitti: [ { f: 462, pos: [0.35, 1.5, 4.3], look: [0, 1.3, 1.6], fov: 46, roll: -4 }, { f: 480, pos: [0.1, 1.65, 3.8], look: [0.02, 1.2, 1.7], fov: 46, roll: 0 }, { f: 501, pos: [0.0, 1.66, 3.35], look: [0.02, 1.2, 1.8], fov: 48, roll: 3 } ],
  kimga: [ { f: 502, pos: [0.4, 1.2, 5.9], look: [-0.1, 1.35, 0.6], fov: 48, roll: 4 }, { f: 528, pos: [0, 1.4, 5.5], look: [0, 1.35, 0.6], fov: 48, roll: 0 }, { f: 554, pos: [0.2, 1.5, 5.4], look: [0.05, 1.2, 0.6], fov: 48, roll: -3 } ],
  lekin: [ { f: 555, pos: [-0.6, 1.4, 5.4], look: [0.3, 1.6, -0.4], fov: 50, roll: 4 }, { f: 577, pos: [0.3, 1.5, 5.0], look: [0.45, 1.5, -0.5], fov: 50, roll: -1 }, { f: 583, pos: [0.35, 1.5, 4.9], look: [0.48, 1.45, -0.5], fov: 50, roll: -2 } ],
  detal: [ { f: 584, pos: [0.3, 1.5, 5.2], look: [0, 1.5, 0], fov: 50, roll: -8 }, { f: 614, pos: [-0.1, 1.6, 4.6], look: [0, 1.55, 0], fov: 50, roll: 4 } ],
  tez: [ { f: 615, pos: [0.5, 1.4, 4.7], look: [0.1, 1.2, 1.3], fov: 46, roll: 4 }, { f: 645, pos: [-0.2, 1.55, 4.2], look: [0.1, 1.2, 1.3], fov: 47, roll: 0 }, { f: 668, pos: [-0.3, 1.5, 3.8], look: [0.1, 1.2, 1.3], fov: 49, roll: -4 } ],
  ozgar: [ { f: 669, pos: [0.1, 1.5, 4.4], look: [0, 1.25, 0], fov: 52, roll: -4 }, { f: 714, pos: [-0.1, 2.7, 6.6], look: [0, 1.15, -1.0], fov: 54, roll: 2 } ],
  osha: [ { f: 715, pos: [-5.6, 1.5, 5.0], look: [-3.0, 0, -0.4], fov: 54, roll: -8 }, { f: 748, pos: [-0.6, 4.2, 7.2], look: [0, 0, -0.2], fov: 52, roll: 0 }, { f: 774, pos: [0.2, 6.6, 6.4], look: [0, 0, 0], fov: 50, roll: 3 } ],
  chap: [ { f: 775, pos: [0.3, 18.2, 9.6], look: [0, 0, 0.9], fov: 50, roll: 3 }, { f: 858, pos: [-0.1, 19.0, 10.0], look: [0, 0, 1.6], fov: 55, roll: -1 } ],
  markaz: [ { f: 859, pos: [0.7, 3.2, 7.8], look: [0, 0.8, 0], fov: 52, roll: -4 }, { f: 899, pos: [-0.2, 2.6, 6.9], look: [0, 0.8, 0], fov: 52, roll: 2 } ],
  ular: [ { f: 900, pos: [1.4, 3.4, -6.0], look: [0.1, 0.5, 0.6], fov: 52, roll: 4 }, { f: 931, pos: [-0.4, 3.0, -6.0], look: [0, 0.4, 0.6], fov: 54, roll: -3 } ],
  qaramay: [ { f: 932, pos: [0.3, 1.5, 4.7], look: [0.08, 1.2, 1.3], fov: 46, roll: 3 }, { f: 962, pos: [0.0, 1.5, 4.1], look: [0.05, 1.25, 1.3], fov: 46, roll: 0 }, { f: 1003, pos: [-0.3, 1.6, 4.5], look: [0.05, 1.25, 1.3], fov: 47, roll: -3 } ],
  qorongi: [ { f: 1004, pos: [0.5, 1.5, 4.2], look: [0, 1.4, 0.4], fov: 48, roll: 3 }, { f: 1054, pos: [-0.2, 1.55, 3.5], look: [0, 1.3, 0.5], fov: 48, roll: -2 } ],
  barmoq: [ { f: 1055, pos: [0.5, 13.6, 7.6], look: [0.4, 0, 1.0], fov: 50, roll: -4 }, { f: 1090, pos: [0.1, 12.2, 5.6], look: [0, 0, 0.8], fov: 50, roll: 0 }, { f: 1112, pos: [0, 10.0, 3.8], look: [0, 0, 0.5], fov: 50, roll: 2 } ],
  soniya: [ { f: 1113, pos: [-0.3, 1.5, 5.2], look: [0, 1.6, 0], fov: 50, roll: 6 }, { f: 1153, pos: [0.1, 1.6, 4.7], look: [0, 1.6, 0], fov: 50, roll: -3 } ],
  koz: [ { f: 1154, pos: [-0.9, 1.5, 4.3], look: [0.2, 1.3, 1.3], fov: 46, roll: -4 }, { f: 1190, pos: [-0.6, 1.5, 4.0], look: [0.24, 1.3, 1.35], fov: 45, roll: 0 }, { f: 1222, pos: [-0.4, 1.5, 3.75], look: [0.24, 1.32, 1.4], fov: 45, roll: 3 } ],
  yoz: [ { f: 1223, pos: [0.4, 1.4, 4.2], look: [0.05, 1.25, 1.2], fov: 48, roll: 3 }, { f: 1267, pos: [-0.1, 1.6, 5.2], look: [0, 1.35, 1.0], fov: 48, roll: -2 } ] };
const FOCUS = { hook: [0, 1, 0.6], firma: [0, 1.2, 0.4], silliq: [0, 0.8, 0.6], ikki: [0, 0, 0], borma: [0, 0.4, 0], taklif: [0, 1.3, 0], muh: [0, 1.2, 1], etib: [0, 1.2, 1.7], kulish: [0, 1.3, 1], yuzlab: [0, 0.9, 1.6], teg: [-1.2, 1, 0], mitti: [0, 1.1, 1.7], kimga: [0, 1.2, 0.8], lekin: [0, 1.3, 0], detal: [0, 1.6, 0], tez: [0, 1.1, 1.3], ozgar: [0, 1, 0.5], osha: [0, 0, 0], chap: [0, 0, 1], markaz: [0, 0.5, 0], ular: [0, 0.4, 0], qaramay: [0, 1.1, 1.3], qorongi: [0, 1.1, 0.4], barmoq: [0, 0, 0.6], soniya: [0, 1.6, 0], koz: [0.2, 1.2, 1.4], yoz: [0, 1.1, 1.2] };
const KICKS = [{ f: 7, a: 0.09 }, { f: 33, a: 0.08 }, { f: 122, a: 0.035 }, { f: 163, a: 0.02 }, { f: 173, a: 0.02 }, { f: 217, a: 0.04 }, { f: 230, a: 0.04 }, { f: 350, a: 0.02 }, { f: 384, a: 0.03 }, { f: 415, a: 0.03 }, { f: 577, a: 0.05 }, { f: 640, a: 0.02 }, { f: 652, a: 0.02 }, { f: 779, a: 0.12 }, { f: 795, a: 0.12 }, { f: 966, a: 0.02 }, { f: 1090, a: 0.08 }, { f: 1138, a: 0.03 }];
const keyed = (K, f) => { if (f <= K[0].f) return { ...K[0] }; if (f >= K[K.length - 1].f) return { ...K[K.length - 1] };
  for (let i = 0; i < K.length - 1; i++) if (f >= K[i].f && f <= K[i + 1].f) { const t = smooth((f - K[i].f) / (K[i + 1].f - K[i].f)), a = K[i], b = K[i + 1]; return { pos: lerp3(a.pos, b.pos, t), look: lerp3(a.look, b.look, t), fov: lerp(a.fov, b.fov, t), roll: lerp(a.roll || 0, b.roll || 0, t) }; } };
export const camAt = (f) => { const S = shotAt(f), ox = OX[S.set], c = keyed(CAMS[S.id], f); if (S.id === 'silliq' && f < 122) { c.pos[0] = slideX(f) + lerp(0.7, -0.35, ramp(f, 85, 122)); c.look[0] = slideX(f) + 0.1; }
  c.pos = [ox + c.pos[0] + 0.012 * Math.sin(f * 0.13), c.pos[1] + 0.010 * Math.sin(f * 0.17 + 1), c.pos[2]]; c.look = [ox + c.look[0], c.look[1], c.look[2]];
  for (const k of KICKS) { const d = f - k.f; if (d >= 0 && d < 8 && k.f >= S.a) { const s = (d % 2 ? -1 : 1) * k.a * (1 - d / 8); c.look = [c.look[0], c.look[1] + s * 2, c.look[2]]; c.roll += s * (k.a > 0.06 ? 12 : 22); } }
  c.flash = Math.max(0, ...SHOTS.slice(1).map((s) => (f >= s.a && f < s.a + 2 ? 0.07 * (1 - (f - s.a) / 2) : 0)), f === 577 ? 0.16 : f === 578 ? 0.06 : 0);
  const F = FOCUS[S.id]; c.F = [ox + F[0], F[1], F[2]]; c.shadowAt = [ox + F[0], 0, F[2]]; return c; };
const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
export const dofAt = (f) => { const S = shotAt(f), C = camAt(f); return { focus: dist(C.pos, C.F), cinf: S.set === 'nur' || ['chap', 'barmoq'].includes(S.id) ? 0 : S.set === 'giant' ? 9 : 10, near: 0.12 }; };

// ---------- cast ----------
const CAST = {
  temur: { outfit: 'knit', top: '#ff7a1f', band: '#fff1d6', hairStyle: 'mop', hair: '#c4482a' },
  bosh: { outfit: 'coat', top: '#2f6fe0', hat: 'muff', under: 'bald', hatCol: '#ff5236', hairStyle: 'bald', hair: '#dfe2ea', moustache: '#8a8a96' },
  zuh: { outfit: 'coat', top: '#d8367a', hat: 'kerch', hatCol: '#ffb71a', hairStyle: 'bun', hair: '#3a241a' },
  anv: { outfit: 'coat', top: '#1fa58f', hat: 'gog', under: 'spiky', hair: '#2a2230', goatee: '#2a2230' },
  siz: { outfit: 'hoodie', top: '#19b36b', hat: 'muff', under: 'hair', hatCol: '#ffc928', hairStyle: 'hair', hair: '#33241f' },
  sev: { outfit: 'dress', top: '#8a4fe8', hairStyle: 'pony', hair: '#e8a02e' },
  of1: { outfit: 'school', top: '#8fd8ff', tie: '#ff5236', hairStyle: 'curly', hair: '#a8502a' }, of2: { outfit: 'knit', top: '#35c7b6', band: '#ffffff', hairStyle: 'pony', hair: '#5a2f8a' }, of3: { outfit: 'tee', top: '#ffc928', hairStyle: 'mop', hair: '#2a2230' }, of4: { outfit: 'suit', top: '#4a3f8f', tie: '#ffc928', hairStyle: 'hair', hair: '#d9d3ca', moustache: '#d9d3ca' }, of5: { outfit: 'dress', top: '#ff6a4d', hairStyle: 'bun', hair: '#1f1a24', glasses: 'round' } };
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



const tilt = (f, a, w, k = 0) => r1(a * Math.sin(f * w + k)), flap = (f, k = 0) => ((Math.floor(f / 3) + k) % 2 ? { L: 'up', R: 'wave' } : { L: 'wave', R: 'up' });
const run = (f, dir, k = 0) => { const w = mo('Walking', f * 2.0 + k * 9, { amp: 1.7 }); w.mo.lean = 9 * dir; return w; };
const typing = (f, k = 0) => ({ L: 'none', R: 'none', k });  // the arms are 3D (world.js) so the hands really reach the keys
export const typists = [];
export const actorsAt = (f, T) => {
  const S = shotAt(f), out = [], ox = OX[S.set], dk = darkAt(f) ? '#b9bdf2' : undefined;
  typists.length = 0;
  const A = (who, opts, pos, extra = {}) => { const o = { blink: blinkAt(f, who.length * 7 + who.charCodeAt(0)), ...opts }, cy = extra.cy ?? 975;
    out.push({ key: who + JSON.stringify(o) + cy + (extra.pk || ''), draw: (p) => { const g = p.g; g.save(); g.translate(300, cy); g.scale(CS, CS); T.rick(g, CAST[who], o); g.restore(); }, y: pos[1], z: pos[2], ground: extra.g0 ?? 0, tint: dk, ...extra, x: ox + pos[0] }); };
  const sit = (who, { k, ...opts }, x, z, dy = 0, extra = {}) => { if (opts.L === 'none') typists.push({ x, y: 0.06 + dy, z, k }); A(who, { pose: 'sit', ...opts }, [x, 0.06 + dy, z], { cy: SEAT, ...extra }); };
  const bob = (k = 0) => Math.abs(Math.sin(f * 0.4 + k)), osc = (w, k = 0) => r1(0.5 + 0.5 * Math.sin(f * w + k)), hop = (a, n, h) => (f >= a && f < a + n ? h * Math.sin((f - a) / n * Math.PI) : 0);
  switch (S.id) {
    case 'hook': { const fly = f >= 7 && f < 22, r = f >= 22; const x = f < 22 ? lerp(-0.55, -0.85, ramp(f, 7, 20)) : lerp(-0.85, 1.15, smooth(ramp(f, 22, 36))); A('temur', { expr: f < 22 ? 'panic' : f < 38 ? 'pain' : 'shock', ...(fly ? { L: 'up', R: 'up' } : r && f < 37 ? run(f, 1) : {}), L: 'up', R: 'up', headTilt: tilt(f, 8, 0.7) }, [x, hop(7, 15, 0.95) + hop(34, 9, 0.45), 1.35], { roll: fly ? 0.28 * Math.sin((f - 7) / 15 * Math.PI) : 0 }); break; }
    case 'firma': A('temur', { expr: f < 66 ? 'smile' : 'proud', ...mo('Talking', f - 49, { noL: true }), L: 'hold', propL: 'clipboard', headTilt: tilt(f, 5, 0.25) }, [-0.42, 0, 0.75]); A('zuh', { expr: 'neutral', L: 'hip', R: { a: 'point', b: 'hold', t: osc(0.25) }, look: 0.8, headTilt: tilt(f, 4, 0.2, 2) }, [2.5, 0, 0.5]); break;
    case 'silliq': { const d = f >= 122; if (!d) A('temur', { expr: f < 100 ? 'shock' : 'panic', ...flap(f), headTilt: tilt(f, 10, 0.6) }, [slideX(f), 0.02, 0.6], { roll: r1(3 * Math.sin(f * 0.5)) / 10 }); else { globalThis.SPIN = -f * 0.3; A('temur', { pose: 'sit', expr: f < 134 ? 'dizzy' : 'think', L: f < 134 ? 'hang' : 'hip', R: f < 134 ? 'up' : { a: 'hang', b: 'point', t: osc(0.45) }, headTilt: tilt(f, 9, 0.45), sp: f < 134 ? f : 0 }, [slideX(f), -0.42 + hop(122, 8, 0.3), 0.6], { cy: SEAT }); } break; }
    case 'ikki': A('temur', { expr: f < 163 ? 'think' : f < 182 ? 'shock' : 'beam', L: f < 163 ? 'hip' : 'point', R: f < 163 ? 'chin' : f < 172 ? 'hip' : 'point', look: f < 163 ? 0 : f < 172 ? -1 : f < 184 ? 1 : 0, headTilt: tilt(f, 6, 0.3) }, [0, hop(163, 9, 0.12) + hop(173, 9, 0.12), 0.1]); break;
    case 'borma': A('temur', { expr: f < 209 ? 'sly' : f < 234 ? 'grin' : 'proud', L: f < 217 ? 'up' : f < 234 ? 'point' : 'hip', R: f < 226 ? 'hip' : f < 230 ? 'up' : 'point', look: f < 219 ? -0.9 : f < 234 ? 0.9 : 0, headTilt: tilt(f, 6, 0.35) }, [0, hop(217, 9, 0.16) + hop(230, 9, 0.16), -0.15]); break;
    case 'taklif': A('temur', { expr: f < 258 ? 'beam' : 'grin', L: { a: 'wave', b: 'up', t: osc(0.45) }, R: 'point', talk: talk(f, 245, 270), look: 0.5, headTilt: tilt(f, 6, 0.32) }, [-0.58, 0.03 * bob(), 0.35]); break;
    case 'muh': { const c = (k) => back(ramp(f, 274 + k * 5, 285 + k * 5)); A('zuh', { expr: f < 300 ? 'neutral' : 'bored', L: 'hip', R: 'hold', propR: 'clipboard', look: -0.4, headTilt: tilt(f, 4, 0.22, 1) }, [-0.8, 0, lerp(0.0, 0.8, c(1))]); A('anv', { expr: f < 300 ? 'smirk' : 'bored', L: 'cross', R: 'holdUp', propR: 'piyola', headTilt: tilt(f, 4, 0.2, 2) }, [0.8, 0, lerp(0.0, 0.8, c(2))]); A('bosh', { expr: f < 296 ? 'stern' : 'bored', L: 'cross', R: 'cross', headTilt: tilt(f, 5, 0.25) }, [0, 0, lerp(0.2, 1.25, c(0))]); break; }
    case 'etib': { A('bosh', { expr: 'bored', L: 'hip', R: 'holdUp', propR: 'piyola', look: 1, headTilt: 7 }, [0.72, 0, 0.7]); A('zuh', { expr: 'sleepy', L: 'mouth', R: 'hip', look: -1, headTilt: -8 }, [-0.78, 0, 0.6]); const t = ramp(f, 316, 346); A('anv', { expr: 'bored', ...run(f, 1), look: 1 }, [lerp(-1.5, 2.2, t), 0, 0.15]); A('temur', { expr: f < 332 ? 'smile' : 'nervous', L: { a: 'wave', b: 'up', t: osc(0.5) }, R: { a: 'wave', b: 'point', t: r1(0.3 * osc(0.4)) }, propR: 'cap', talk: talk(f, 318, 342), headTilt: tilt(f, 7, 0.4) }, [-0.02, 0.05 * bob(), 1.75]); break; }
    case 'kulish': [['zuh', -0.68, 0.6], ['anv', 0.68, 0.6], ['bosh', 0, 1.1]].forEach(([w, x, z], k) => A(w, { expr: 'laugh', ...(k === 1 ? flap(f, 1) : { L: 'hold', R: k ? { a: 'point', b: 'hold', t: osc(0.5) } : 'hold' }), headTilt: tilt(f, 11, 0.6, k * 1.5), squash: r1(0.5 * Math.sin(f * 0.95 + k)) / 12 }, [x, 0.06 * bob(k), z])); break;
    case 'yuzlab': { A('bosh', { expr: f < 380 ? 'stern' : f < 394 ? 'panic' : 'dizzy', ...(f < 394 ? { L: 'up', R: 'up' } : flap(f)), headTilt: tilt(f, 8, 0.5), sp: f >= 394 ? f : 0 }, [0, 0.05 * bob(), 1.35]); globalThis.SPIN = -f * 0.3; A('anv', { expr: 'shock', L: 'up', R: 'mouth', headTilt: tilt(f, 6, 0.4) }, [1.35, 0, 0.55]); break; }
    case 'teg': A('temur', { expr: f < 420 ? 'smile' : f < 444 ? 'nervous' : 'sad', L: f < 444 ? 'hold' : 'hang', R: f < 444 ? 'chin' : 'hang', look: -1, headTilt: tilt(f, 6, 0.3) }, [0.75, 0, 0.9]); break;
    case 'mitti': { globalThis.LENS = r1(Math.sin(f * 0.22)); A('bosh', { expr: f < 484 ? 'think' : 'smirk', L: 'hang', R: 'chin', over: ['lens', 20, 112, 1.0], ln: globalThis.LENS, headTilt: tilt(f, 5, 0.2) }, [0.0, 0.02, 1.12]);  break; }
    case 'kimga': { const sh = f < 520 ? mo('Shrugging', (f - 502) * 1.4, { arms: false }) : {}; const s = f < 522 ? { L: { a: 'hang', b: 'shrug', t: osc(0.35) }, R: { a: 'hang', b: 'shrug', t: osc(0.35) } } : null;
      A('zuh', { expr: f < 524 ? 'smirk' : 'laugh', ...(s ?? { L: 'hold', R: 'mouth' }), headTilt: tilt(f, 8, 0.35, 2) }, [-0.95, 0, 0.45]); A('bosh', { expr: f < 520 ? 'bored' : f < 543 ? 'smirk' : 'laugh', ...sh, ...(s ?? { L: 'hip', R: f < 530 ? 'up' : f < 536 ? { a: 'up', b: 'point', t: r1(ramp(f, 530, 535)) } : 'point' }), talk: f < 526 ? talk(f, 503, 526) : 0, headTilt: tilt(f, 7, 0.35) }, [-0.22, 0, 0.95], { pk: 'b' }); break; }
    case 'lekin': { const t = ramp(f, 566, 576); A('temur', { expr: f < 566 ? 'stern' : f < 577 ? 'chomp' : 'grin', L: f < 577 ? 'hip' : 'up', R: { a: 'up', b: 'point', t: r1(t) }, look: 0.8, headTilt: tilt(f, 5, 0.3) }, [-0.42, hop(577, 7, 0.12), 0.35]); break; }
    case 'detal': A('temur', { expr: 'beam', L: 'up', R: 'up', headTilt: tilt(f, 6, 0.4) }, [0, -0.62 + 0.05 * bob(), 0.5], { blob: false }); break;
    case 'tez': sit('sev', { expr: f < 630 ? 'grin' : f < 648 ? 'chomp' : 'panic', ...typing(f), look: f < 630 ? 0.6 : 0, headTilt: tilt(f, 6, 0.8) }, 0, 1.12, 0.02 * bob()); break;
    case 'ozgar': [['of1', -1.35, -1.48], ['of2', 1.35, -1.48], ['of3', -2.5, -3.78], ['of4', 0, -3.78], ['of5', 2.5, -3.78]].forEach(([w, x, z], k) => sit(w, { expr: ['grin', 'laugh', 'beam', 'proud', 'smile'][k], ...typing(f, k), headTilt: tilt(f, 7, 0.6, k) }, x, z, 0.03 * bob(k))); sit('sev', { expr: f < 690 ? 'beam' : 'laugh', ...(f < 690 ? typing(f) : { L: 'up', R: 'up' }), headTilt: tilt(f, 6, 0.6) }, 0, 1.12, 0.03 * bob()); break;
    case 'markaz': A('temur', { expr: f < 878 ? 'proud' : 'wink', L: 'point', R: 'point', talk: talk(f, 860, 876), look: f < 878 ? tilt(f, 1, 0.3) : 0, headTilt: tilt(f, 6, 0.3) }, [0, 0.04 * bob(), 0.05]); break;
    case 'qaramay': { const m = f >= 966, dy = m ? 0 : -250 * (1 - Math.pow(ramp(f, 955, 966), 2)); sit('siz', { expr: f < 955 ? 'smile' : f < 966 ? 'shock' : 'grin', ...typing(f), look: f < 955 ? tilt(f, 1, 0.2) : 0, ...(f >= 955 ? { over: ['mask', 0, r1(-8 + dy), 1.05] } : {}), headTilt: tilt(f, 7, 0.3) }, 0, 1.12, 0.01 * bob()); if (f > 978) { const t = back(ramp(f, 979, 989)); A('bosh', { expr: 'shock', L: 'up', R: 'mouth', headTilt: tilt(f, 6, 0.4) }, [lerp(-1.9, -0.74, t), 0, 0.4]); } break; }
    case 'qorongi': sit('siz', { expr: f < 1018 ? 'smile' : f < 1032 ? 'shock' : 'grin', ...(f < 1018 || f > 1036 ? typing(f) : { L: 'up', R: 'up' }), look: f < 1032 ? 0 : tilt(f, 1, 0.3), headTilt: tilt(f, 6, 0.3) }, 0, 0.22, 0.01 * bob()); break;
    case 'soniya': A('siz', { expr: f < 1138 ? 'shock' : 'beam', L: f < 1138 ? { a: 'wave', b: 'up', t: osc(0.4) } : 'up', R: f < 1138 ? 'chin' : 'up', headTilt: tilt(f, 6, 0.35) }, [0, -0.72 + hop(1138, 9, 0.2), 0.6], { blob: false }); break;
    case 'koz': sit('siz', { expr: f < 1190 ? 'smile' : 'grin', ...typing(f), look: 2.1, blink: 0, headTilt: r1(4 + 2 * Math.sin(f * 0.25)) }, -0.05, 1.12, 0.01 * bob()); break;
    case 'yoz': { A('temur', { expr: 'beam', ...(f < 1250 ? flap(f) : { L: 'up', R: 'thumb' }), headTilt: tilt(f, 6, 0.4, 2) }, [-0.98, 0.05 * bob(), 0.6]); A('bosh', { expr: f < 1245 ? 'shock' : 'proud', L: f < 1245 ? 'up' : 'thumb', R: f < 1245 ? 'up' : 'hip', headTilt: tilt(f, 6, 0.35) }, [0.86, 0.5 + 0.05 * bob(1), 0.3], { blob: false }); sit('siz', { expr: f < 1250 ? 'laugh' : 'wink', ...(f < 1250 ? typing(f) : { L: 'hip', R: 'thumb' }), headTilt: tilt(f, 6, 0.4) }, 0, 1.12, 0.02 * bob()); break; }
  }
  return out; };
const q2 = (x) => Math.round(x * 100) / 100;
const FX = (key, draw, pos, s, extra = {}) => ({ key, draw, x: pos[0], y: pos[1], z: pos[2], s, blob: false, shadow: false, order: 5, ...extra });
export const fxAt = (f, T) => { const S = shotAt(f), out = [], ox = OX[S.set];
  const puff = (a, x, y, z, s = 1, n = 16) => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('puff' + t, (p) => { p.g.translate(150, 560); p.g.scale(1.4, 1.4); T.fxPuff(p, t); }, [ox + x, y, z], s)); };
  const burst = (a, x, y, z, s, n = 10, c = '#ffe45c') => { if (f < a || f >= a + n) return; const t = q2((f - a) / n); out.push(FX('b' + t + c, (p) => { p.g.translate(50, 450); T.fxBurst(p, t, c, 12, 60, 240); }, [ox + x, y, z], s)); };
  if (S.id === 'hook') { puff(7, 0.2, 0, 1.6, 1.3); puff(8, 1.9, 0, 1.2, 1.2); puff(33, -1.5, 0, 1.7, 1.3); puff(34, 0.1, 0, 1.5, 1.2); }
  if (S.id === 'silliq') { for (let i = 0; i < 6; i++) { const x = slideX(88 + i * 5); burst(90 + i * 5, x - 0.2, -0.2, 0.9, 0.55, 9, '#ffffff'); } puff(122, 1.4, 0, 0.9, 1.1); }
  if (S.id === 'borma') { burst(217, -1.5, -0.35, 0.6, 1.0, 9); burst(230, 1.5, -0.35, 0.6, 1.0, 9); }
  if (S.id === 'ikki') { burst(163, -1.5, -0.35, 0.3, 1.0, 9); burst(173, 1.5, -0.35, 0.3, 1.0, 9); }
  if (S.id === 'lekin') { burst(577, 1.15, 0.45, 0.1, 1.2, 7); puff(578, 1.15, 0.9, 0.2, 1.0, 14); }
  if (S.id === 'tez') for (let i = 0; i < 5; i++) puff(643 + i * 5, -0.35 + (i % 3) * 0.3, 1.0, 1.85, 0.5, 16);
  if (S.id === 'soniya') burst(1138, 0, 1.65, 0.5, 1.3, 10);
  if (S.id === 'teg') { const h = touchAt(f).p, e = f < 416 ? 'shock' : f < 432 ? 'think' : f < 446 ? 'neutral' : 'bored', lk = f < 416 ? 0 : f < 432 ? -0.8 : 0.4; out.push(FX('face' + e + lk + blinkAt(f, 3), (p) => { const g = p.g; g.save(); g.translate(300, 500); g.scale(3.3, 3.3); T.drawFace(g, 0, 0, e, lk, { blink: blinkAt(f, 3) }); g.restore(); }, [ox + h[0] + 1.5, h[1] + 3.0, h[2] + 1.0], 1.0, { order: 6 })); burst(446, -1.5, 0, 1.0, 0.5, 8, '#ffffff'); }
  return out; };
