/* Tayyor ovoz uslublari. Har biri BASE ustiga yoziladi; eq: 5 polosaning kuchaytirishi, dB. */
export const BANDS = [
  { t: "ls", f: 110, q: 0.7, n: "Bas" }, { t: "peak", f: 300, q: 1, n: "Iliqlik" }, { t: "peak", f: 1200, q: 0.9, n: "O‘rta" },
  { t: "peak", f: 3800, q: 0.9, n: "Aniqlik" }, { t: "hs", f: 10000, q: 0.7, n: "Havo" }];
const eq = (...g) => BANDS.map(({ t, f, q }, i) => ({ t, f, q, g: g[i] }));
export const BASE = {
  hp: 70, hum: true, denoise: 0.95, dereverb: 0.45, pitch: 0, tempo: 1, gate: 0.4, level: 0.7, autoeq: 0.8, eq: eq(0, 0, 0, 0, 0),
  deess: 0.45, comp: 0.5, warm: 0.3, air: 0.35, verb: 0, room: "studiya", musicGain: -14, duck: 9, intro: 2, outro: 3, lufs: -14, ceil: -1 };
export const PRESETS = [
  { id: "diktor", n: "Diktor", d: "Jarangdor, to‘la va baland", p: { eq: eq(3, -1.5, 0, 2.5, 2), comp: 0.7, warm: 0.5, air: 0.5, verb: 0.1, lufs: -12 } },
  { id: "treyler", n: "Kino treyler", d: "Juda chuqur, salobatli", p: { pitch: -3, tempo: 0.95, eq: eq(5, -1, -1, 2, 2), comp: 0.85, warm: 0.8, air: 0.5, verb: 0.28, room: "zal", lufs: -11 } },
  { id: "radio", n: "Radio efir", d: "Zich, yaqin, FM uslubida", p: { hp: 80, eq: eq(4, -2, 0.5, 3, 2.5), comp: 0.95, level: 0.9, warm: 0.6, air: 0.6, gate: 0.55, lufs: -10 } },
  { id: "hikoya", n: "YouTube hikoya", d: "Iliq, sirli, aniq", p: { pitch: -1, eq: eq(2.5, -0.5, 0, 2, 1.5), comp: 0.6, warm: 0.5, air: 0.4, verb: 0.14, room: "xona", lufs: -14 } },
  { id: "reklama", n: "Reklama", d: "Eng baland va yorqin", p: { hp: 90, tempo: 1.04, eq: eq(2, -2, 1, 3.5, 3), comp: 1, level: 0.95, warm: 0.4, air: 0.75, gate: 0.6, lufs: -9 } },
  { id: "hujjatli", n: "Hujjatli film", d: "Tinch, chuqur, tabiiy", p: { pitch: -1.5, tempo: 0.98, eq: eq(3, 0, -0.5, 1.5, 1), comp: 0.5, warm: 0.45, air: 0.3, verb: 0.1, lufs: -16 } },
  { id: "podkast", n: "Podkast", d: "Tabiiy va tekis", p: { eq: eq(1.5, -1, 0, 1.5, 1), comp: 0.55, lufs: -16 } },
  { id: "audiokitob", n: "Audiokitob", d: "Mayin, charchatmaydi", p: { eq: eq(1, 0, 0, 0.5, 0.5), comp: 0.4, warm: 0.25, air: 0.15, deess: 0.6, gate: 0.5, lufs: -19, ceil: -3 } },
  { id: "tiklash", n: "Yozuvni tiklash", d: "Shovqin va aks-sadoga qarshi", p: { hp: 90, denoise: 1, dereverb: 0.9, gate: 0.7, level: 0.9, autoeq: 1, eq: eq(1.5, -2, 0, 2, 2), comp: 0.6, air: 0.6, lufs: -14 } },
  { id: "sahna", n: "Katta sahna", d: "Zal aks-sadosi bilan", p: { eq: eq(3, -1, 0, 2, 1), comp: 0.75, warm: 0.5, verb: 0.55, room: "stadion", lufs: -12 } },
  { id: "tozalash", n: "Faqat tozalash", d: "Ohangga tegmaydi", p: { gate: 0.25, level: 0, autoeq: 0, deess: 0, comp: 0, warm: 0, air: 0, lufs: -16 } }];
export const make = (p) => structuredClone({ ...BASE, ...p });
