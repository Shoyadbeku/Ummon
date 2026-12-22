/* Ummon Studiya: ovozga ishlov berish yadrosi. DOM yo‘q, shuning uchun Worker'da ham, Node testida ham ishlaydi.
   Tartib: xom ovoz → tozalash → montaj (EDL) → ohang va dinamika → makon → musiqa → master.
   Hamma signal 48 kHz Float32Array. */
export const SR = 48000;
const TAU = Math.PI * 2;
export const db = (g) => 20 * Math.log10(Math.max(g, 1e-9));
export const lin = (d) => 10 ** (d / 20);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

/* ---------- FFT ---------- */
export function makeFFT(n) {
  const cos = new Float64Array(n / 2), sin = new Float64Array(n / 2), rev = new Uint32Array(n);
  for (let i = 0; i < n / 2; i++) { cos[i] = Math.cos(TAU * i / n); sin[i] = Math.sin(TAU * i / n); }
  const bits = Math.log2(n);
  for (let i = 0; i < n; i++) { let r = 0; for (let b = 0; b < bits; b++) if (i & (1 << b)) r |= 1 << (bits - 1 - b); rev[i] = r; }
  return (re, im, inverse) => {
    for (let i = 0; i < n; i++) { const j = rev[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    const s = inverse ? 1 : -1;
    for (let len = 2; len <= n; len <<= 1) {
      const h = len >> 1, step = n / len;
      for (let i = 0; i < n; i += len) for (let k = 0, w = 0; k < h; k++, w += step) {
        const a = i + k, b = a + h, wr = cos[w], wi = s * sin[w];
        const tr = re[b] * wr - im[b] * wi, ti = re[b] * wi + im[b] * wr;
        re[b] = re[a] - tr; im[b] = im[a] - ti; re[a] += tr; im[a] += ti;
      }
    }
    if (inverse) for (let i = 0; i < n; i++) { re[i] /= n; im[i] /= n; }
  };
}

/* ---------- biquad (RBJ) ---------- */
export function biquad(type, f, q = 0.707, g = 0) {
  const w = TAU * clamp(f, 10, SR * 0.49) / SR, c = Math.cos(w), s = Math.sin(w), al = s / (2 * q), A = 10 ** (g / 40);
  let b0, b1, b2, a0, a1, a2;
  if (type === "hp") { b0 = (1 + c) / 2; b1 = -(1 + c); b2 = b0; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al; }
  else if (type === "lp") { b0 = (1 - c) / 2; b1 = 1 - c; b2 = b0; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al; }
  else if (type === "notch") { b0 = 1; b1 = -2 * c; b2 = 1; a0 = 1 + al; a1 = b1; a2 = 1 - al; }
  else if (type === "peak") { b0 = 1 + al * A; b1 = -2 * c; b2 = 1 - al * A; a0 = 1 + al / A; a1 = b1; a2 = 1 - al / A; }
  else {
    const r = 2 * Math.sqrt(A) * al, k = type === "ls" ? 1 : -1;
    b0 = A * (A + 1 - k * (A - 1) * c + r); b1 = k * 2 * A * (A - 1 - k * (A + 1) * c); b2 = A * (A + 1 - k * (A - 1) * c - r);
    a0 = A + 1 + k * (A - 1) * c + r; a1 = -k * 2 * (A - 1 + k * (A + 1) * c); a2 = A + 1 + k * (A - 1) * c - r;
  }
  return [b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0];
}
/* chastota javobi, dB */
export function response(c, f) {
  const w = TAU * f / SR, c1 = Math.cos(w), s1 = Math.sin(w), c2 = Math.cos(2 * w), s2 = Math.sin(2 * w);
  const nr = c[0] + c[1] * c1 + c[2] * c2, ni = c[1] * s1 + c[2] * s2, dr = 1 + c[3] * c1 + c[4] * c2, di = c[3] * s1 + c[4] * s2;
  return 10 * Math.log10((nr * nr + ni * ni) / (dr * dr + di * di) + 1e-20);
}
function run(x, c, out = x) {
  const [b0, b1, b2, a1, a2] = c; let z1 = 0, z2 = 0;
  for (let i = 0; i < x.length; i++) { const v = x[i], y = b0 * v + z1; z1 = b1 * v - a1 * y + z2; z2 = b2 * v - a2 * y; out[i] = y; }
  return out;
}

/* ---------- o‘lchovlar ---------- */
export function frameLevels(x, hop = 480) {            // 10 ms kadrlar, dBFS
  const n = Math.ceil(x.length / hop), o = new Float32Array(n);
  for (let k = 0; k < n; k++) { let s = 0, e = Math.min(x.length, (k + 1) * hop); for (let i = k * hop; i < e; i++) s += x[i] * x[i]; o[k] = 10 * Math.log10(s / hop + 1e-12); }
  return o;
}
const pct = (arr, p) => { const s = Float32Array.from(arr).sort(); return s.length ? s[Math.min(s.length - 1, Math.floor(p * s.length))] : -120; };
/* nutq darajasi: eng baland kadrlarga yaqin qismining o‘rtachasi; shovqin: eng past 10% */
export function speechStats(x) {
  const fr = frameLevels(x), top = pct(fr, 0.95), thr = Math.max(top - 25, -75);
  let s = 0, n = 0; for (const v of fr) if (v > thr) { s += 10 ** (v / 10); n++; }
  const level = n ? 10 * Math.log10(s / n) : -120;
  return { fr, level, noise: pct(fr.filter((v) => v > -110), 0.08), thr: level - 18 };
}
const KW = [[1.53512485958697, -2.69169618940638, 1.19839281085285, -1.69065929318241, 0.73248077421585], [1, -2, 1, -1.99004745483398, 0.99007225036621]];
export function lufs(chs) {                             // BS.1770-4, integral
  const hop = SR / 10, n = Math.floor(chs[0].length / hop); if (n < 1) return -70;
  const e = new Float64Array(n);
  for (const ch of chs) { const y = run(run(ch, KW[0], new Float32Array(ch.length)), KW[1]); for (let k = 0; k < n; k++) { let s = 0; for (let i = k * hop, z = i + hop; i < z; i++) s += y[i] * y[i]; e[k] += s / hop; } }
  const bl = []; const w = Math.min(4, n);
  for (let k = 0; k + w <= n; k++) { let s = 0; for (let j = 0; j < w; j++) s += e[k + j]; bl.push(s / w); }
  const L = (v) => -0.691 + 10 * Math.log10(v + 1e-15), mean = (a) => a.reduce((p, c) => p + c, 0) / a.length;
  let g = bl.filter((v) => L(v) > -70); if (!g.length) return -70;
  const r = L(mean(g)) - 10; g = g.filter((v) => L(v) > r); return L(mean(g));
}
/* mono fayl ikkala karnayda bir xil chalinadi, shuning uchun u ham stereo deb o‘lchanadi */
export const lufsOf = (L, R = L) => { if (L !== R) return lufs([L, R]); const v = lufs([L]); return v <= -70 ? v : v + 3.0103; };

/* 4x yuqori chastotali namunalash bilan haqiqiy cho‘qqi */
const TP = (() => { const T = 12, ph = []; for (let p = 1; p < 4; p++) { const h = new Float64Array(T); let s = 0; for (let i = 0; i < T; i++) { const t = i - (T / 2 - 1) - p / 4, w = 0.5 + 0.5 * Math.cos(Math.PI * t / (T / 2)); h[i] = t === 0 ? 1 : Math.sin(Math.PI * t) / (Math.PI * t) * w; s += h[i]; } ph.push(h.map((v) => v / s)); } return ph; })();
function tpAt(x, i) {                                   // i va i+1 orasidagi cho‘qqi
  let m = Math.abs(x[i]);
  if (i < 5 || i + 6 >= x.length) return m;
  for (const h of TP) { let s = 0; for (let k = 0; k < 12; k++) s += x[i - 5 + k] * h[k]; if (s < 0) s = -s; if (s > m) m = s; }
  return m;
}
export function truePeak(chs) {
  let m = 0;
  for (const x of chs) for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); if (a > m * 0.6) { const t = tpAt(x, i); if (t > m) m = t; } }
  return db(m);
}

/* ---------- 1. Tozalash ---------- */
function averagePSD(x, N, hop, pick) {
  const fft = makeFFT(N), re = new Float64Array(N), im = new Float64Array(N), P = new Float64Array(N / 2); let c = 0;
  const count = Math.max(1, Math.floor((x.length - N) / hop) + 1), skip = Math.max(1, Math.floor(count / 400));
  for (let k = 0; k < count; k += skip) {
    const o = k * hop; if (pick && !pick(o, N)) continue;
    for (let i = 0; i < N; i++) { re[i] = (x[o + i] || 0) * (0.5 - 0.5 * Math.cos(TAU * i / N)); im[i] = 0; }
    fft(re, im); for (let i = 0; i < N / 2; i++) P[i] += re[i] * re[i] + im[i] * im[i]; c++;
  }
  if (c) for (let i = 0; i < N / 2; i++) P[i] /= c * N * N * 0.375 / 2;
  return { P, c };
}
export function findHum(x) {                            // elektr tarmog‘i g‘uvillashi: 50 yoki 60 Hz va garmonikalari
  const N = 32768; if (x.length < N * 2) return null;
  // nutq asosiy toni xalaqit bermasligi uchun eng sokin oynalar olinadi
  const fr = frameLevels(x), H = 7200, lv = []; for (let o = 0; o + N <= x.length; o += H) { let s = 0; for (let k = o / 480; k < (o + N) / 480; k++) s += 10 ** (fr[k | 0] / 10); lv.push(s); }
  const lim = Float64Array.from(lv).sort()[Math.floor(lv.length * 0.15)], { P } = averagePSD(x, N, H, (o) => lv[o / H] <= lim), hz = SR / N;
  const line = (f) => {
    const c = Math.round(f / hz), a = Math.ceil(4 / hz), z = Math.round(16 / hz); let m = 0; const nb = [];
    for (let i = c - 1; i <= c + 1; i++) m = Math.max(m, P[i]);
    for (let i = c - z; i <= c + z; i++) if (Math.abs(i - c) > a && i > 0) nb.push(P[i]);
    nb.sort((p, q) => p - q); return 10 * Math.log10(m / (nb[Math.floor(nb.length * 0.75)] + 1e-20));
  };
  let best = null;
  for (const f0 of [50, 60]) {
    const hits = []; for (let k = 1; k <= 10; k++) { const v = line(f0 * k); if (v > 14) hits.push([f0 * k, v]); }
    const score = hits.reduce((s, h) => s + h[1], 0);
    if (hits.length && (hits[0][0] === f0 || hits.length >= 3) && (!best || score > best.score)) best = { f0, lines: hits.map((h) => h[0]), score };
  }
  return best;
}
async function rnnoise(x, amount, mod, level, tick) {
  const st = mod._rnnoise_create(), pi = mod._malloc(1920), po = mod._malloc(1920), F = 480;
  const y = new Float32Array(x.length), g = 32768 * clamp(lin(-24 - level), 0.05, 40), n = Math.ceil(x.length / F) + 1;
  // k < 0: tarmoq shovqinga moslashib olishi uchun birinchi soniya ikki marta o‘tadi
  for (let k = -Math.min(100, Math.floor(x.length / F)); k < n; k++) {
    const h = mod.HEAPF32, a = pi >> 2, b = po >> 2, o = k * F, from = k < 0 ? (-k - 1) * F : o;
    for (let i = 0; i < F; i++) h[a + i] = clamp((x[from + i] || 0) * g, -32768, 32767);
    mod._rnnoise_process_frame(st, po, pi);
    for (let i = 0; i < F; i++) { const p = o - F + i; if (p >= 0 && p < y.length) y[p] = h[b + i] / g * amount + x[p] * (1 - amount); }
    if (k % 3000 === 2999) await tick(k / n);
  }
  mod._rnnoise_destroy(st); mod._free(pi); mod._free(po); return y;
}
/* spektral bosqich: xona aks-sadosini (va RNNoise yuklanmasa, shovqinni ham) kamaytiradi */
async function spectral(x, dereverb, denoise, tick) {
  const N = 1024, H = 256, B = N / 2 + 1, fft = makeFFT(N), win = new Float64Array(N), re = new Float64Array(N), im = new Float64Array(N);
  for (let i = 0; i < N; i++) win[i] = Math.sqrt(0.5 - 0.5 * Math.cos(TAU * i / N));
  const y = new Float32Array(x.length), n = Math.ceil(x.length / H) + 3;
  let noise = null;
  if (denoise > 0) {
    const st = speechStats(x), quiet = st.fr.reduce((a, v, i) => (v < st.noise + 4 ? a.push(i) : 0, a), []);
    noise = new Float64Array(B); const step = Math.max(1, Math.floor(quiet.length / 200)); let c = 0;
    for (let q = 0; q < quiet.length; q += step) { const o = quiet[q] * 480; for (let i = 0; i < N; i++) { re[i] = (x[o + i] || 0) * win[i]; im[i] = 0; } fft(re, im); for (let b = 0; b < B; b++) noise[b] += re[b] * re[b] + im[b] * im[b]; c++; }
    for (let b = 0; b < B; b++) noise[b] /= c || 1;
  }
  const D = 9, hist = Array.from({ length: D }, () => new Float64Array(B)), sm = new Float64Array(B), G = new Float64Array(B).fill(1);
  const decay = Math.exp(-2 * 6.908 / 0.55 * D * H / SR), floor = lin(-6 - 14 * Math.max(dereverb, denoise));
  for (let k = 0; k < n; k++) {
    const o = (k - 3) * H; for (let i = 0; i < N; i++) { re[i] = (x[o + i] || 0) * win[i]; im[i] = 0; }
    fft(re, im); const old = hist[k % D];
    for (let b = 0; b < B; b++) {
      const p = re[b] * re[b] + im[b] * im[b]; let bad = dereverb * 1.6 * decay * old[b];
      sm[b] = 0.55 * sm[b] + 0.45 * p; old[b] = sm[b]; if (noise) bad += denoise * 2.5 * noise[b];
      const want = Math.max(floor, Math.sqrt(Math.max(0, 1 - bad / (sm[b] + 1e-20))));
      G[b] += (want - G[b]) * (want > G[b] ? 0.7 : 0.35);
    }
    for (let b = 0; b < B; b++) { const g = (G[Math.max(0, b - 1)] + 2 * G[b] + G[Math.min(B - 1, b + 1)]) / 4; re[b] *= g; im[b] *= g; if (b && b < N / 2) { re[N - b] = re[b]; im[N - b] = -im[b]; } }
    fft(re, im, true); for (let i = 0; i < N; i++) { const p = o + i; if (p >= 0 && p < y.length) y[p] += re[i] * win[i] / 2; }
    if (k % 4000 === 3999) await tick(k / n);
  }
  return y;
}
export async function clean(raw, p, rn, tick = async () => {}) {
  const info = { hum: null, engine: null };
  let x = Float32Array.from(raw);
  if (p.hp > 20) { run(x, biquad("hp", p.hp, 0.54)); run(x, biquad("hp", p.hp, 1.31)); }
  if (p.hum) { info.hum = findHum(raw); if (info.hum) for (const f of info.hum.lines) run(x, biquad("notch", f, Math.max(8, f / 5))); }
  const lvl = speechStats(x).level;
  if (p.denoise > 0 && rn) { x = await rnnoise(x, p.denoise, rn, lvl, tick); info.engine = "rnnoise"; }
  else if (p.denoise > 0) info.engine = "spektral";
  if (p.dereverb > 0 || info.engine === "spektral") x = await spectral(x, p.dereverb, info.engine === "spektral" ? p.denoise : 0, tick);
  return { x, info };
}

/* ---------- 2. Montaj: bo‘laklar ro‘yxati [{a, b, g0, g1}] (a, b namuna raqami; g0→g1 kuchaytirish) ---------- */
export const edlLength = (edl) => edl.reduce((s, e) => s + e.b - e.a, 0);
export function renderEDL(src, edl) {
  if (edl.length === 1 && edl[0].a === 0 && edl[0].b === src.length && edl[0].g0 === 1 && edl[0].g1 === 1) return src.slice();
  const out = new Float32Array(edlLength(edl)), F = 144; let o = 0;
  edl.forEach((e, k) => {
    const n = e.b - e.a, d = (e.g1 - e.g0) / Math.max(1, n), pr = edl[k - 1], nx = edl[k + 1];
    const fi = !pr || pr.b !== e.a || pr.g1 !== e.g0, fo = !nx || nx.a !== e.b || nx.g0 !== e.g1; // choklarda 3 ms yumshatish
    for (let i = 0; i < n; i++) { let g = e.g0 + d * i; if (fi && i < F) g *= i / F; if (fo && n - i < F) g *= (n - i) / F; out[o + i] = src[e.a + i] * g; }
    o += n;
  });
  return out;
}
/* [s, t) oralig‘ini ajratadi: oldi, ichi, keti */
export function splitEDL(edl, s, t) {
  const A = [], M = [], Z = []; let o = 0;
  for (const e of edl) {
    const n = e.b - e.a, at = (i) => e.g0 + (e.g1 - e.g0) * i / n;
    const cut = (i, j, to) => { if (j > i) to.push({ a: e.a + i, b: e.a + j, g0: i ? at(i) : e.g0, g1: j < n ? at(j) : e.g1 }); };
    const i = clamp(s - o, 0, n), j = clamp(t - o, 0, n); cut(0, i, A); cut(i, j, M); cut(j, n, Z); o += n;
  }
  return [A, M, Z];
}
/* uzun pauzalarni topadi (tozalangan signal bo‘yicha), natija: [[s, t], …] */
export function findPauses(x, maxSec) {
  const st = speechStats(x), thr = Math.max(st.level - 28, Math.min(st.noise + 6, st.level - 16)), out = [], keep = Math.round(maxSec * SR);
  let a = -1;
  for (let k = 0; k <= st.fr.length; k++) {
    const q = k < st.fr.length && st.fr[k] < thr;
    if (q && a < 0) a = k;
    if (!q && a >= 0) { const s = a * 480, t = Math.min(x.length, k * 480), edge = a === 0 || k === st.fr.length, max = edge ? Math.min(keep, 0.25 * SR) : keep; if (t - s > max + 1200) { if (a === 0) out.push([0, t - max]); else if (edge) out.push([s + max, t]); else out.push([s + (max >> 1), t - (max - (max >> 1))]); } a = -1; }
  }
  return out;
}

/* ---------- 3. Ohang va dinamika ---------- */
/* WSOLA: balandlikni o‘zgartirmay cho‘zish */
export function stretch(x, r) {
  if (Math.abs(r - 1) < 0.002) return x;
  const N = 1536, H = N / 2, S = 512, n = Math.round(x.length * r), y = new Float32Array(n + N), w = new Float32Array(N);
  for (let i = 0; i < N; i++) w[i] = 0.5 - 0.5 * Math.cos(TAU * i / N);
  let prev = 0; const at = (i) => x[i] || 0;
  for (let o = 0, first = true; o < n; o += H, first = false) {
    const c = Math.round(o / r); let best = c;
    if (!first) {
      const t = prev + H; let bs = -Infinity;
      const score = (p, st) => { let s = 0, e = 1e-9; for (let i = 0; i < H; i += st) { const v = at(p + i); s += v * at(t + i); e += v * v; } return s / Math.sqrt(e); };
      for (let d = -S; d <= S; d += 6) { const s = score(c + d, 6); if (s > bs) { bs = s; best = c + d; } }
      const m = best; bs = -Infinity; for (let d = -6; d <= 6; d++) { const s = score(m + d, 2); if (s > bs) { bs = s; best = m + d; } }
    }
    for (let i = 0; i < N; i++) y[o + i] += at(best + i) * (first && i < H ? 1 : w[i]);
    prev = best;
  }
  return y.subarray(0, n);
}
export function resample(x, r) {                        // r > 1: tezroq o‘qish (baland ovoz)
  if (Math.abs(r - 1) < 1e-6) return x;
  const n = Math.floor(x.length / r), y = new Float32Array(n), T = 16, cut = Math.min(1, 1 / r), Q = 512, tab = new Float32Array((T + 1) * Q + 1);
  for (let i = 0; i < tab.length; i++) { const t = i / Q - T / 2, w = Math.abs(t) < T / 2 ? 0.5 + 0.5 * Math.cos(TAU * t / T) : 0; tab[i] = (Math.abs(t) < 1e-9 ? cut : Math.sin(Math.PI * t * cut) / (Math.PI * t)) * w; }
  for (let i = 0; i < n; i++) { const p = i * r, k = Math.floor(p), f = p - k; let s = 0; for (let j = 1; j <= T; j++) { const q = k - T / 2 + j; if (q >= 0 && q < x.length) s += x[q] * tab[Math.round((j - f) * Q)]; } y[i] = s; }
  return y;
}
function gate(x, amount) {                              // nutq orasidagi nafas va qoldiq shovqinni bosadi
  const st = speechStats(x), thr = st.level - 34 + 14 * amount, range = -30 * amount, n = st.fr.length, g = new Float32Array(n);
  for (let k = 0; k < n; k++) { const v = Math.max(st.fr[k], st.fr[Math.min(n - 1, k + 1)], st.fr[Math.min(n - 1, k + 2)]); g[k] = Math.max(range, Math.min(0, (v - thr) * 1.8)); }
  let c = 0; for (let k = 0; k < n; k++) { c = g[k] > c ? g[k] : Math.max(g[k], c - 1.6); g[k] = c; }
  applyDb(x, g);
}
function applyDb(x, g, hop = 480) {                     // kadrlar bo‘yicha dB egri chizig‘ini silliq qo‘llaydi
  let cur = lin(g[0] || 0);
  for (let k = 0; k * hop < x.length; k++) { const t = lin(g[Math.min(g.length - 1, k)]), d = (t - cur) / hop, e = Math.min(x.length, (k + 1) * hop); for (let i = k * hop; i < e; i++) { cur += d; x[i] *= cur; } cur = t; }
}
function leveler(x, amount) {                           // baland-past gaplarni tenglashtiradi, pauzada ko‘tarmaydi
  const st = speechStats(x), n = st.fr.length, W = 30, g = new Float32Array(n); let last = 0;
  const ps = new Float64Array(n + 1), pn = new Float64Array(n + 1);
  for (let k = 0; k < n; k++) { const v = st.fr[k] > st.thr; ps[k + 1] = ps[k] + (v ? 10 ** (st.fr[k] / 10) : 0); pn[k + 1] = pn[k] + (v ? 1 : 0); }
  for (let k = 0; k < n; k++) { const a = Math.max(0, k - W), b = Math.min(n, k + W), c = pn[b] - pn[a]; if (c > 10) last = clamp((st.level - 10 * Math.log10((ps[b] - ps[a]) / c)) * amount, -10, 10); g[k] = last; }
  for (const dir of [1, -1]) { let s = dir > 0 ? g[0] : g[n - 1]; for (let i = 0; i < n; i++) { const k = dir > 0 ? i : n - 1 - i; s += (g[k] - s) * 0.08; g[k] = s; } }
  applyDb(x, g);
}
/* Avto-EQ nishoni: o‘rtacha nutq spektri (Byrne va b., 1994, 1/3 oktava) + efir uslubidagi tuzatish */
const AEQ = [[125, 57.5, 2], [250, 60, 0], [500, 61.5, -2], [1000, 54, -0.5], [2000, 49, 1.5], [4000, 45.7, 3.5], [8000, 43.6, 3], [12500, 41.3, 2.5]];
export function autoEQ(x) {
  const st = speechStats(x), N = 4096, { P, c } = averagePSD(x, N, 2048, (o) => st.fr[Math.floor((o + N / 2) / 480)] > st.thr);
  if (!c) return AEQ.map(() => 0);
  const m = AEQ.map(([f]) => { const a = Math.max(1, Math.floor(f * 0.84 * N / SR)), b = Math.ceil(f * 1.19 * N / SR); let s = 0; for (let i = a; i <= b; i++) s += P[i]; return 10 * Math.log10(s + 1e-14); });
  const d = AEQ.map(([, t, u], i) => t + u - m[i]), mid = (d[1] + d[2] + d[3] + d[4]) / 4;
  // juda bo‘sh polosa (past sifatli yozuv) ko‘tarilsa, faqat shovqin chiqadi
  return d.map((v) => { v -= mid; return v > 20 ? 0 : v > 12 ? 3 : clamp(v * 0.7, -7, 7); });
}
function deess(x, amount) {
  const hp = run(run(x, biquad("hp", 5200), new Float32Array(x.length)), biquad("lp", 11000)), st = speechStats(x), thr = st.level - 13 - 9 * amount; let e = 0, g = 0, most = 0;
  const a = Math.exp(-1 / (0.0015 * SR)), r = Math.exp(-1 / (0.04 * SR));
  for (let i = 0; i < x.length; i++) {
    const p = hp[i] * hp[i]; e = p > e ? a * e + (1 - a) * p : r * e + (1 - r) * p;
    if ((i & 7) === 0) { const over = 10 * Math.log10(e + 1e-12) - thr; g = over > 0 ? 1 - lin(-Math.min(4 + 7 * amount, over * 0.6 * (0.4 + amount))) : 0; if (g > most) most = g; }
    x[i] -= hp[i] * g;
  }
  return -db(1 - most);
}
function compress(x, thr, ratio, att, rel, knee, gr) {
  const a = Math.exp(-1 / (att * SR)), r = Math.exp(-1 / (rel * SR)), sl = 1 / ratio - 1, A = 240; let e = 0, g = 0, m = 1;
  for (let i = 0; i < x.length; i++) {
    const q = i + A < x.length ? x[i + A] : 0, p = q * q; e += (p - e) * 0.006; // ~3.5 ms RMS, 5 ms oldinga qaraydi
    if ((i & 3) === 0) {
      const o = 10 * Math.log10(e + 1e-12) - thr, want = o < -knee / 2 ? 0 : o > knee / 2 ? sl * o : sl * (o + knee / 2) ** 2 / (2 * knee);
      const k = want < g ? a ** 4 : r ** 4; g = want + (g - want) * k; m = Math.exp(g * 0.1151292546);
      if (gr) { const j = i / 480 | 0; if (g < gr[j]) gr[j] = g; }
    }
    x[i] *= m;
  }
}
function harmonics(x, warm, air) {
  const st = speechStats(x), k = lin(-14 - st.level), n = x.length;
  if (warm > 0) {                                       // iliqlik: 90–900 Hz ga juft garmonika
    const b = run(run(x, biquad("lp", 900), new Float32Array(n)), biquad("hp", 90)), h = new Float32Array(n);
    for (let i = 0; i < n; i++) { const v = clamp(b[i] * k, -1.4, 1.4); h[i] = (v * v * 0.8 - v * v * v * 0.35) / k; }
    run(h, biquad("hp", 110)); run(h, biquad("lp", 3500)); for (let i = 0; i < n; i++) x[i] += h[i] * warm * 0.9;
  }
  if (air > 0) {                                        // jarang: 2.2–7 kHz dan yangi yuqori garmonikalar (8 kHz gacha kesilgani uchun aliasing yo‘q)
    const b = run(run(run(x, biquad("hp", 2200), new Float32Array(n)), biquad("lp", 7000)), biquad("lp", 7000)), h = new Float32Array(n), q = k * 5;
    for (let i = 0; i < n; i++) { const v = clamp(b[i] * q, -1.3, 1.3); h[i] = (v * v * 0.9 + v * v * v * 0.6) / q; }
    run(h, biquad("hp", 4500)); for (let i = 0; i < n; i++) x[i] += h[i] * air * 1.1 + b[i] * air * 0.16;
  }
}
function scaleTo(x, target) { const g = lin(target - speechStats(x).level); if (g < 1e4) for (let i = 0; i < x.length; i++) x[i] *= g; }

/* Efir stansiyalaridagi kabi: fazani aylantirib, nutq to‘lqinining nosimmetrik cho‘qqilarini tekislaydi, so‘ng yumshoq qirqadi */
function density(x, c) {
  for (const f of [120, 200, 320, 480]) { const k = (Math.tan(Math.PI * f / SR) - 1) / (Math.tan(Math.PI * f / SR) + 1); let z = 0; for (let i = 0; i < x.length; i++) { const v = x[i], y = k * v + z; z = v - k * y; x[i] = y; } }
  const t = lin(speechStats(x).level + 12.5 - 4 * c), top = t * 1.7;     // t dan past qismi o‘zgarmaydi
  for (let i = 0; i < x.length; i++) { const v = Math.abs(x[i]); if (v > t) { const u = t + (top - t) * Math.tanh((v - t) / (top - t)); x[i] = x[i] < 0 ? -u : u; } }
}

export async function tone(src, p, tick = async () => {}) {
  const info = { eq: null, sib: 0, gr: null };
  let x = src;
  const r = 2 ** (p.pitch / 12); if (Math.abs(r - 1) > 0.002 || Math.abs(p.tempo - 1) > 0.002) { x = stretch(x, r / p.tempo); await tick(0.2); x = resample(x, r); }
  x = Float32Array.from(x); if (speechStats(x).level < -90) return { x, info: { ...info, silent: true } };
  scaleTo(x, -20);
  if (p.gate > 0) gate(x, p.gate);
  if (p.level > 0) leveler(x, p.level);
  await tick(0.4);
  if (p.autoeq > 0) { info.eq = autoEQ(x).map((v) => v * p.autoeq); info.eq.forEach((g, i) => { if (Math.abs(g) > 0.2) run(x, biquad(i === 7 ? "hs" : i === 0 ? "ls" : "peak", i === 7 ? 10000 : i === 0 ? 150 : AEQ[i][0], i === 7 || i === 0 ? 0.7 : 1.1, g)); }); }
  for (const b of p.eq) if (Math.abs(b.g) > 0.05) run(x, biquad(b.t, b.f, b.q, b.g));
  await tick(0.55);
  if (p.deess > 0) info.sib = deess(x, p.deess);
  info.gr = new Float32Array(Math.ceil(x.length / 480));
  if (p.comp > 0) {
    scaleTo(x, -20); const c = p.comp;
    compress(x, -13 - 7 * c, 1.5 + 3.5 * c, 0.004, 0.09, 8, info.gr);     // tez: cho‘qqilar
    const g2 = new Float32Array(info.gr.length); scaleTo(x, -20);
    compress(x, -18 - 6 * c, 1.2 + 1.3 * c, 0.03, 0.35, 10, g2);          // sekin: zichlik
    for (let i = 0; i < g2.length; i++) info.gr[i] += g2[i];
  }
  await tick(0.75);
  if (p.warm > 0 || p.air > 0) harmonics(x, p.warm, p.air);
  if (p.comp > 0) density(x, p.comp);
  scaleTo(x, -20); await tick(0.9);
  return { x, info };
}

/* ---------- 4. Makon ---------- */
export const ROOMS = { studiya: [0.35, 0.5, 8, 7500], xona: [0.7, 0.75, 14, 6500], zal: [1.9, 1.35, 28, 5200], stadion: [3.6, 2, 55, 4000] };
function reverb(x, L, R, kind, amount, off) {            // 8 chiziqli FDN, Hadamard matritsa
  const [rt, size, pre, damp] = ROOMS[kind] || ROOMS.studiya, base = [1031, 1327, 1523, 1801, 2053, 2311, 2539, 2851];
  const len = base.map((v) => Math.round(v * size) | 1), buf = len.map((n) => new Float32Array(n)), g = len.map((n) => 10 ** (-3 * n / SR / rt)), lp = new Float64Array(8), pos = new Int32Array(8), v = new Float64Array(8);
  const send = run(run(x, biquad("hp", 220), new Float32Array(x.length)), biquad("lp", damp)), pd = Math.round(pre * SR / 1000), k = 1 - Math.exp(-TAU * damp / SR), wet = amount * 0.55 / Math.sqrt(rt + 0.4), s8 = 1 / Math.sqrt(8);
  for (let i = 0; off + i < L.length; i++) {
    const inp = i >= pd && i - pd < send.length ? send[i - pd] : 0; let l = 0, r = 0;
    for (let j = 0; j < 8; j++) { const o = buf[j][pos[j]]; lp[j] += (o - lp[j]) * k; v[j] = lp[j] * g[j]; if (j & 1) r += j & 2 ? -o : o; else l += j & 2 ? -o : o; }
    for (let h = 1; h < 8; h <<= 1) for (let a = 0; a < 8; a++) if (!(a & h)) { const p = v[a], q = v[a | h]; v[a] = p + q; v[a | h] = p - q; }
    for (let j = 0; j < 8; j++) { buf[j][pos[j]] = v[j] * s8 + (j & 4 ? -inp : inp); if (++pos[j] === len[j]) pos[j] = 0; }
    L[off + i] += l * wet; R[off + i] += r * wet;
  }
}
function addMusic(L, R, m, p, voice, off) {              // ovoz bor joyda musiqa o‘zi pasayadi
  const g0 = lin(-23 + p.musicGain - lufsOf(m[0], m[1])), fr = frameLevels(voice), n = Math.ceil(L.length / 480), k0 = off / 480, duck = new Float32Array(n);
  const near = (k) => { for (let j = Math.max(0, k - 25); j <= Math.min(fr.length - 1, k + 12); j++) if (fr[j] > -42) return true; return false; };
  let c = 0; for (let k = 0; k < n; k++) { const want = near(Math.round(k - k0)) ? -p.duck : 0; c += (want - c) * (want < c ? 0.09 : 0.025); duck[k] = c; }
  const ml = m[0].length, fi = 0.8 * SR, fo = Math.min(2.5 * SR, L.length / 3); let a = lin(duck[0]);
  for (let i = 0; i < L.length; i++) { const k = i / 480 | 0, t = lin(duck[k]); a += (t - a) * 0.004; let g = g0 * a; if (i < fi) g *= i / fi; if (L.length - i < fo) g *= (L.length - i) / fo; const j = i % ml; L[i] += m[0][j] * g; R[i] += m[1][j] * g; }
}

/* ---------- 5. Master: LUFS nishoni va haqiqiy cho‘qqi limiteri ---------- */
export function limit(L, R, gain, ceil) {
  const n = L.length, look = 96, c = lin(ceil), need = new Float32Array(n).fill(1), mono = L === R, gate = c * 0.6;
  const l = new Float32Array(n), r = mono ? l : new Float32Array(n);
  for (let i = 0; i < n; i++) { l[i] = L[i] * gain; if (!mono) r[i] = R[i] * gain; }
  for (const x of mono ? [l] : [l, r]) for (let i = 0; i < n; i++) { const a = Math.abs(x[i]); if (a > gate) { const t = tpAt(x, i); if (t > c) { const q = c / t; if (q < need[i]) need[i] = q; if (i + 1 < n && q < need[i + 1]) need[i + 1] = q; } } }
  // oldinga qarab minimum (monoton navbat) → bo‘shatish → o‘rtacha oyna
  const W = look + 1, dq = new Int32Array(W + 2), box = new Float64Array(W).fill(1); let h = 0, q = 0, env = 1, sum = W, most = 1;
  const cap = dq.length, rel = 1 - Math.exp(-1 / (0.06 * SR));
  for (let i = 0; i < n + look; i++) {
    const v = i < n ? need[i] : 1;
    while (q > h && (dq[(q - 1) % cap] < n ? need[dq[(q - 1) % cap]] : 1) >= v) q--;
    dq[q++ % cap] = i; while (dq[h % cap] < i - look) h++;
    const m = dq[h % cap] < n ? need[dq[h % cap]] : 1;
    env = m < env ? m : env + (m - env) * rel;
    sum += env - box[i % W]; box[i % W] = env;
    const o = i - look; if (o >= 0) { const g = Math.min(1, sum / W); if (g < most) most = g; l[o] *= g; if (!mono) r[o] *= g; }
  }
  const tp = truePeak(mono ? [l] : [l, r]); if (tp > ceil) { const g = lin(ceil - tp); for (let i = 0; i < n; i++) { l[i] *= g; if (!mono) r[i] *= g; } }
  return { L: l, R: r, gr: db(most) };
}
export async function master(voice, p, music, tick = async () => {}) {
  const intro = Math.round((music ? p.intro : 0) * 100) * 480, tail = p.verb > 0 ? Math.round((ROOMS[p.room] || ROOMS.studiya)[0] * 0.8 * 100) * 480 : 0, outro = Math.round((music ? p.outro : 0) * 100) * 480;
  const n = intro + voice.length + Math.max(tail, outro); let L = new Float32Array(n), R = L; L.set(voice, intro);
  if (p.verb > 0 || music) R = L.slice();
  if (p.verb > 0) reverb(voice, L, R, p.room, p.verb, intro);
  if (music) addMusic(L, R, music, p, voice, intro);
  await tick(0.3);
  const start = lufsOf(L, R); if (start <= -69) return { L, R, intro, lufs: start, tp: truePeak([L, R]), gr: 0 };
  let g = p.lufs - start, out, now = -70;
  for (let k = 0; k < 5; k++) { out = limit(L, R, lin(g), p.ceil); now = lufsOf(out.L, out.R); await tick(0.4 + k * 0.12); const e = p.lufs - now; if (Math.abs(e) < 0.15) break; g = Math.min(g + e * 1.15, p.lufs - start + 14); }
  return { ...out, intro, lufs: now, tp: truePeak(out.L === out.R ? [out.L] : [out.L, out.R]) };
}

/* ---------- fayllar ---------- */
export function wav(L, R, bits) {
  const ch = 2, by = bits / 8, n = L.length, b = new ArrayBuffer(44 + n * ch * by), v = new DataView(b), s = (o, t) => [...t].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
  s(0, "RIFF"); v.setUint32(4, 36 + n * ch * by, true); s(8, "WAVEfmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, ch, true); v.setUint32(24, SR, true); v.setUint32(28, SR * ch * by, true); v.setUint16(32, ch * by, true); v.setUint16(34, bits, true); s(36, "data"); v.setUint32(40, n * ch * by, true);
  let o = 44; for (let i = 0; i < n; i++) for (const x of [L, R]) {
    if (bits === 16) { v.setInt16(o, clamp(Math.round(x[i] * 32767 + Math.random() - Math.random()), -32768, 32767), true); o += 2; }
    else { const q = clamp(Math.round(x[i] * 8388607), -8388608, 8388607); v.setUint8(o, q & 255); v.setUint8(o + 1, (q >> 8) & 255); v.setUint8(o + 2, (q >> 16) & 255); o += 3; }
  }
  return new Uint8Array(b);
}
/* bitta faylli, siqilmagan ZIP: WAV'ni to‘g‘ridan-to‘g‘ri saqlab bo‘lmaydigan joylar uchun */
export function zip(name, data) {
  const T = new Uint32Array(256).map((_, i) => { for (let k = 0; k < 8; k++) i = i & 1 ? 0xedb88320 ^ (i >>> 1) : i >>> 1; return i; });
  let c = ~0; for (let i = 0; i < data.length; i++) c = T[(c ^ data[i]) & 255] ^ (c >>> 8); c = ~c >>> 0;
  const nm = new TextEncoder().encode(name), N = nm.length, hd = (sig, extra, size) => { const v = new DataView(new ArrayBuffer(size)); v.setUint32(0, sig, true); let o = 4; if (extra) { v.setUint16(o, 20, true); o += 2; } v.setUint16(o, 20, true); v.setUint16(o + 2, 0x800, true); v.setUint16(o + 8, 0x21, true); v.setUint32(o + 10, c, true); v.setUint32(o + 14, data.length, true); v.setUint32(o + 18, data.length, true); v.setUint16(o + 22, N, true); return v; };
  const a = hd(0x04034b50, 0, 30), b = hd(0x02014b50, 1, 46), e = new DataView(new ArrayBuffer(22)); e.setUint32(0, 0x06054b50, true); e.setUint16(8, 1, true); e.setUint16(10, 1, true); e.setUint32(12, 46 + N, true); e.setUint32(16, 30 + N + data.length, true);
  return new Blob([a, nm, data, b, nm, e], { type: "application/zip" });
}
