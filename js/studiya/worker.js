/* Studiya Worker: bosqichlarni keshlab hisoblaydi; yangi so‘rov kelsa, eskisi to‘xtaydi. */
import * as D from "./dsp.js";
import { loadRN } from "./rn.js";
const rnReady = loadRN();
let raw = null, rawId = 0, music = null, musicId = 0, latest = 0, last = null, inStats = null;
const cache = {};
const pick = (p, keys) => JSON.stringify(keys.map((k) => p[k]));
const sleep = () => new Promise((r) => setTimeout(r));
class Stop extends Error {}
async function stage(name, key, fn) { if (cache[name]?.key !== key) { const v = await fn(); cache[name] = { key, v }; } return cache[name].v; }

async function render({ job, p, edl }) {
  const say = (label, from, to) => async (f) => { postMessage({ t: "progress", job, label, f: from + (to - from) * f }); await sleep(); if (job !== latest) throw new Stop(); };
  try {
    const s1 = say("Shovqin tozalanmoqda", 0, 0.5), s2 = say("Ohang va dinamika", 0.5, 0.75), s3 = say("Mastering", 0.75, 1);
    await s1(0);
    const kc = rawId + pick(p, ["hp", "hum", "denoise", "dereverb"]);
    const c = await stage("clean", kc, async () => D.clean(raw, p, await rnReady, s1));
    if (!inStats) { const a = D.speechStats(raw); inStats = { lufs: D.lufsOf(raw), snr: a.level - a.noise }; }
    await s2(0);
    const ke = JSON.stringify(edl), kt = kc + ke + pick(p, ["pitch", "tempo", "gate", "level", "autoeq", "eq", "deess", "comp", "warm", "air"]);
    const v = await stage("tone", kt, () => D.tone(D.renderEDL(c.x, edl), p, s2));
    await s3(0);
    const km = kt + musicId + pick(p, ["verb", "room", "musicGain", "duck", "intro", "outro", "lufs", "ceil"]);
    const m = await stage("master", km, () => D.master(v.x, p, music, s3));
    const kd = rawId + ke + p.tempo, dry = await stage("dry", kd, async () => { const x = D.stretch(D.renderEDL(raw, edl), 1 / p.tempo); return { x, lufs: D.lufsOf(x) }; });
    if (job !== latest) return;
    last = m;
    const o = D.speechStats(v.x), L = m.L.slice(), R = m.L === m.R ? null : m.R.slice(), dx = dry.x.slice();
    postMessage({ t: "done", job, L, R, dry: dx, intro: m.intro, info: { in: inStats, dryLufs: dry.lufs, lufs: m.lufs, tp: m.tp, lim: m.gr, snr: o.level - o.noise, hum: c.info.hum?.lines || null, engine: c.info.engine, eq: v.info.eq, sib: v.info.sib, gr: v.info.gr ? v.info.gr.reduce((a, b) => Math.min(a, b), 0) : 0, silent: !!v.info.silent } }, [L.buffer, dx.buffer, ...(R ? [R.buffer] : [])]);
  } catch (e) { if (!(e instanceof Stop)) { console.error(e); postMessage({ t: "error", job, m: String(e?.message || e) }); } }
}
async function encode({ fmt, name, zipped }) {
  const { L, R } = last, [kind, q] = fmt.split("-");
  if (kind === "wav") { const w = D.wav(L, R, +q); return zipped ? { blob: D.zip(`${name}.wav`, w), ext: "zip" } : { blob: new Blob([w], { type: "audio/wav" }), ext: "wav" }; }
  const { Mp3Encoder } = await import("./vendor/lamejs.js"), enc = new Mp3Encoder(2, D.SR, +q), N = 1152 * 40, parts = [];
  const i16 = (x, a) => { const o = new Int16Array(Math.min(N, x.length - a)); for (let i = 0; i < o.length; i++) o[i] = Math.max(-32768, Math.min(32767, Math.round(x[a + i] * 32767))); return o; };
  for (let a = 0; a < L.length; a += N) { const b = enc.encodeBuffer(i16(L, a), i16(R, a)); if (b.length) parts.push(new Uint8Array(b)); if (a % (N * 20) === 0) { postMessage({ t: "enc", f: a / L.length }); await sleep(); } }
  const z = enc.flush(); if (z.length) parts.push(new Uint8Array(z));
  return { blob: new Blob(parts, { type: "audio/mpeg" }), ext: "mp3" };
}
onmessage = async ({ data: m }) => {
  if (m.t === "raw") { raw = m.x; rawId++; inStats = null; last = null; latest = 0; for (const k in cache) delete cache[k]; }
  if (m.t === "music") { music = m.L ? [m.L, m.R] : null; musicId++; }
  if (m.t === "render") { latest = m.job; render(m); }
  if (m.t === "pauses") postMessage({ t: "pauses", list: D.findPauses(D.renderEDL(cache.clean?.v.x || raw, m.edl), m.sec) });
  if (m.t === "export") try { postMessage({ t: "file", ...(await encode(m)) }); } catch (e) { console.error(e); postMessage({ t: "file", err: String(e?.message || e) }); }
};
