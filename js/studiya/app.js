/* Studiya interfeysi: fayl, montaj, uslublar, ijro, chizish, eksport. Hisob-kitob worker.js da. */
import { SR, splitEDL, edlLength, biquad, response, makeFFT, lin, wav } from "./dsp.js";
import { PRESETS, BANDS, make } from "./presets.js";

const $ = (id) => document.getElementById(id), css = getComputedStyle(document.documentElement), col = (n) => css.getPropertyValue(n).trim();
const C = { ink: col("--ink"), line: col("--line"), fg: col("--fg"), muted: col("--muted"), gold: col("--saffron"), violet: col("--violet-2"), bad: col("--danger") };
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const store = { get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* xotira yopiq */ } } };
const KEY = "ummon-studiya-v1", MINE = "ummon-studiya-mine-v1", MAX_MIN = 30;

/* ---------- holat ---------- */
const saved = store.get(KEY, {});
let mine = store.get(MINE, []), preset = saved.preset || "diktor", P = make(saved.p || PRESETS[0].p), off = saved.off || {};
let edl = [], undo = [], redo = [], clip = null, name = "Namuna", rawLen = 0, hasMusic = false;
let out = null, job = 0, sel = null, cur = 0, view = [0, 1], mode = "wave", ab = "wet";
const persist = () => store.set(KEY, { preset, p: P, off });
const baseOf = (id) => make((PRESETS.find((x) => x.id === id) || mine.find((x) => x.id === id) || PRESETS[0]).p);

/* ---------- surgichlar ---------- */
const pc = (v) => `${Math.round(v * 100)}%`, dB = (v) => `${v > 0 ? "+" : v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)} dB`, neg = (v, d = 1) => v.toFixed(d).replace("-", "−");
const CTL = {
  clean: [["denoise", "Shovqinni yo‘qotish", 0, 1, 0.01, pc], ["dereverb", "Xona aks-sadosini kamaytirish", 0, 1, 0.01, pc], ["gate", "Pauza va nafas jimligi", 0, 1, 0.01, pc], ["hp", "Past gumburlashni kesish", 20, 160, 5, (v) => (v <= 20 ? "o‘chiq" : `${v} Hz`)]],
  tone: [["autoeq", "Avto ohang", 0, 1, 0.01, pc], ["pitch", "Ovoz chuqurligi", -6, 6, 0.5, (v) => (v ? `${v > 0 ? "+" : "−"}${Math.abs(v)} yarim ton` : "asl")], ["tempo", "Nutq tezligi", 0.8, 1.3, 0.01, (v) => `${v.toFixed(2)}×`]],
  dyn: [["comp", "Kuch va zichlik", 0, 1, 0.01, pc], ["level", "Gaplarni tenglashtirish", 0, 1, 0.01, pc], ["warm", "Iliqlik", 0, 1, 0.01, pc], ["air", "Jarang", 0, 1, 0.01, pc], ["deess", "«S» va «sh» ni yumshatish", 0, 1, 0.01, pc]],
  space: [["verb", "Aks-sado", 0, 1, 0.01, pc]],
  music: [["musicGain", "Musiqa balandligi", -30, 0, 1, dB], ["duck", "Gap paytida pasayish", 0, 24, 1, (v) => `−${v} dB`], ["intro", "Ovozdan oldin", 0, 10, 0.5, (v) => `${v} s`], ["outro", "Ovozdan keyin", 0, 10, 0.5, (v) => `${v} s`]],
  master: [["lufs", "Balandlik", -24, -8, 0.5, (v) => `${neg(v)} LUFS`], ["ceil", "Eng yuqori cho‘qqi", -6, -0.5, 0.5, (v) => `${neg(v)} dBTP`]] };
const NEUTRAL = { clean: { hp: 20, hum: false, denoise: 0, dereverb: 0, gate: 0 }, tone: { autoeq: 0, pitch: 0, tempo: 1, eq: BANDS.map(({ t, f, q }) => ({ t, f, q, g: 0 })) }, dyn: { comp: 0, level: 0, warm: 0, air: 0, deess: 0 }, space: { verb: 0 } };
const effective = () => Object.keys(NEUTRAL).reduce((p, m) => (off[m] ? { ...p, ...NEUTRAL[m] } : p), P);
const inputs = [];
function slider(host, id, label, min, max, step, fmt, get, set, def) {
  const d = document.createElement("div"); d.className = "field";
  d.innerHTML = `<label for="p-${id}"><span>${label}</span><output></output></label><input type="range" id="p-${id}" min="${min}" max="${max}" step="${step}">`;
  const i = d.lastChild, o = d.querySelector("output");
  const paint = () => { const v = get(), z = clamp(min < 0 && max > 0 ? -min / (max - min) : 0, 0, 1), t = (v - min) / (max - min), a = Math.min(z, t), l = Math.abs(t - z); i.value = v; o.textContent = fmt(v); i.style.setProperty("--len", `${l * 100}%`); i.style.setProperty("--from", l < 1 ? `${a / (1 - l) * 100}%` : "0"); };
  i.oninput = () => { set(+i.value); paint(); changed(); };
  i.ondblclick = () => { set(def()); paint(); changed(); };
  inputs.push(paint); host.append(d);
}
for (const [m, list] of Object.entries(CTL)) for (const [id, l, a, b, s, f] of list) slider($(`m-${m}`), id, l, a, b, s, f, () => P[id], (v) => { P[id] = v; }, () => baseOf(preset)[id]);
BANDS.forEach((b, k) => slider($("m-eq"), `eq${k}`, b.n, -12, 12, 0.5, dB, () => P.eq[k].g, (v) => { P.eq[k].g = v; }, () => baseOf(preset).eq[k].g));
$("m-clean").insertAdjacentHTML("beforeend", `<label class="st-check"><input type="checkbox" id="p-hum"> Elektr g‘uvillashini topib olib tashlash</label>`);
$("p-hum").onchange = (e) => { P.hum = e.target.checked; changed(); };
$("p-room").onchange = (e) => { P.room = e.target.value; if (!P.verb) P.verb = 0.25; paintAll(); changed(); };
$("lufsPick").onchange = (e) => { if (e.target.value) { P.lufs = +e.target.value; paintAll(); changed(); } };
inputs.push(() => { $("p-hum").checked = P.hum; $("p-room").value = P.room; });
for (const m of Object.keys(NEUTRAL)) {
  const art = document.querySelector(`[data-mod=${m}]`), l = document.createElement("label"); l.className = "st-sw"; l.innerHTML = `<input type="checkbox" id="on-${m}"> Yoqilgan`;
  l.firstChild.onchange = (e) => { off[m] = !e.target.checked; paintAll(); changed(); }; art.querySelector("header").append(l);
  inputs.push(() => { l.firstChild.checked = !off[m]; art.classList.toggle("off", !!off[m]); });
}
const paintLufs = () => { const o = [...$("lufsPick").options].find((x) => x.value && +x.value === P.lufs); $("lufsPick").value = o ? o.value : ""; };
const paintAll = () => { inputs.forEach((f) => f()); paintLufs(); };
let timer = 0;
function changed() { persist(); paintLufs(); dirtyEQ = true; clearTimeout(timer); timer = setTimeout(render, 220); }

/* ---------- uslublar ---------- */
function drawPresets() {
  const h = $("presets"); h.replaceChildren();
  for (const x of [...mine, ...PRESETS]) {
    const b = document.createElement("button"); b.type = "button"; b.className = x.id === preset ? "active" : ""; b.setAttribute("aria-pressed", x.id === preset);
    const t = document.createElement("b"), s = document.createElement("small"); t.textContent = x.n; s.textContent = x.d || "O‘zim saqlagan"; b.append(t, s);
    b.onclick = () => { preset = x.id; P = { ...make(x.p), ...(hasMusic ? { musicGain: P.musicGain, duck: P.duck, intro: P.intro, outro: P.outro } : {}) }; off = {}; paintAll(); drawPresets(); changed(); };
    if (!mine.includes(x)) { h.append(b); continue; }
    const w = document.createElement("div"), d = document.createElement("button"); w.className = "st-mine"; d.type = "button"; d.className = "del"; d.textContent = "×"; d.setAttribute("aria-label", `${x.n} uslubini o‘chirish`);
    d.onclick = () => { mine = mine.filter((m) => m !== x); store.set(MINE, mine); if (preset === x.id) preset = "diktor"; drawPresets(); }; w.append(b, d); h.append(w);
  }
}
$("saveForm").onsubmit = (e) => {
  e.preventDefault(); const n = $("saveName").value.trim(); if (!n) { $("saveName").focus(); return; }
  const id = `m${Date.now()}`; mine.unshift({ id, n, p: structuredClone(effective()) }); store.set(MINE, mine); P = structuredClone(effective()); off = {}; preset = id; $("saveName").value = ""; persist(); paintAll(); drawPresets(); $("presets").scrollTo({ left: 0 }); say(`«${n}» uslubi saqlandi.`);
};

/* ---------- xabar ---------- */
let msgT = 0;
function say(t, bad) { const m = $("msg"); m.textContent = t; m.classList.toggle("bad", !!bad); m.hidden = !t; clearTimeout(msgT); if (t && !bad) msgT = setTimeout(() => { m.hidden = true; }, 6000); }

/* ---------- worker ---------- */
const W = new Worker(new URL("./worker.js", import.meta.url), { type: "module" });
W.onerror = (e) => { progress(null); say(`Ovoz yadrosi ishga tushmadi: ${e.message || "brauzer juda eski"}. Chrome, Edge yoki Safari'ning yangi versiyasida oching.`, true); };
const progress = (t, f = 0) => { $("prog").hidden = t === null; if (t !== null) { $("progTxt").textContent = `${t} ${Math.round(f * 100)}%`; $("progBar").style.width = `${f * 100}%`; } };
function render() { if (!rawLen) return; clearTimeout(timer); job++; W.postMessage({ t: "render", job, p: effective(), edl }); }
W.onmessage = ({ data: m }) => {
  if (m.t === "progress" && m.job === job) progress(m.label, m.f);
  if (m.t === "error" && m.job === job) { progress(null); say(`Ishlov berishda xato: ${m.m}. Faylni qisqartirib ko‘ring.`, true); }
  if (m.t === "enc") $("export").textContent = `${Math.round(m.f * 100)}%`;
  if (m.t === "file") finishExport(m);
  if (m.t === "pauses") cutPauses(m.list);
  if (m.t === "done" && m.job === job) done(m);
};
function done(m) {
  progress(null); const first = !out, wasAll = !out || (view[0] <= 0.001 && view[1] >= dur() - 0.001);
  out = { dry: m.dry, L: m.L, R: m.R || m.L, intro: m.intro / SR, tempo: effective().tempo, info: m.info, dur: m.L.length / SR };
  out.pw = peaks(m.L); out.pd = peaks(m.dry); out.dryPeak = out.pd.reduce((a, v) => Math.max(a, Math.abs(v)), 1e-4); specCache = null;
  if (wasAll) view = [0, dur()]; else view = [clamp(view[0], 0, dur()), Math.min(view[1], dur())]; if (view[1] - view[0] < 0.02) view = [0, dur()];
  if (sel && sel[1] > dur()) sel = null; cur = Math.min(cur, dur());
  $("export").disabled = false; stats(m.info); load(); dirty = dirtyMini = dirtyEQ = true; buttons();
  if (first && (m.info.silent || m.info.in.lufs < -60)) say("Bu yozuvda ovoz deyarli yo‘q. Mikrofon o‘chiq yoki boshqa mikrofon tanlangan bo‘lishi mumkin.", true);
}
function stats(i) {
  const f = (v, d = 1) => neg(v, d), rows = [[`${f(i.in.lufs)} → ${f(i.lufs)}`, "Balandlik, LUFS"], [`${f(Math.max(0, i.in.snr), 0)} → ${f(Math.max(0, i.snr), 0)} dB`, "Ovoz shovqindan baland"], [`${f(i.tp)} dBTP`, "Eng yuqori cho‘qqi"], [i.hum ? `${i.hum.slice(0, 3).join(", ")}${i.hum.length > 3 ? "…" : ""} Hz` : "Yo‘q", i.hum ? "G‘uvillash olib tashlandi" : "Elektr g‘uvillashi"]];
  $("stats").replaceChildren(...rows.map(([b, s]) => { const d = document.createElement("div"), x = document.createElement("b"), y = document.createElement("span"); x.textContent = b; y.textContent = s; d.append(x, y); return d; }));
  $("n-clean").textContent = i.engine === "spektral" ? "Bu brauzerda neyron tarmoq ishlamadi, oddiy spektral usul qo‘llandi." : "";
  $("n-dyn").textContent = `Hozir siqish ${f(i.gr)} dB gacha, «s» tovushi ${f(-i.sib)} dB gacha.`;
  const short = P.lufs - i.lufs; $("n-master").textContent = short > 0.5 ? `Nishonga ${f(short)} dB yetmadi: bundan baland qilinsa, ovoz buziladi.` : `Limiter ${f(i.lim)} dB gacha bosdi.`;
}

/* ---------- fayl va mikrofon ---------- */
const decode = async (blob) => new OfflineAudioContext(1, 1, SR).decodeAudioData(await blob.arrayBuffer());
async function openAudio(blob, title) {
  say(""); progress("Fayl ochilmoqda", 0); stop();
  let b; try { b = await decode(blob); } catch { progress(null); say("Bu faylni brauzer ocha olmadi. MP3, WAV yoki M4A qilib yuklang.", true); return; }
  if (b.duration > MAX_MIN * 60) { progress(null); say(`Fayl ${Math.round(b.duration / 60)} daqiqa. Hozircha ${MAX_MIN} daqiqagacha ochiladi, uni bo‘lib yuklang.`, true); return; }
  if (b.duration < 0.2) { progress(null); say("Yozuv juda qisqa.", true); return; }
  const x = b.getChannelData(0).slice(); if (b.numberOfChannels > 1) { const r = b.getChannelData(1); for (let i = 0; i < x.length; i++) x[i] = (x[i] + r[i]) / 2; }
  rawLen = x.length; name = title; $("fileName").textContent = title; edl = [{ a: 0, b: rawLen, g0: 1, g1: 1 }]; undo = []; redo = []; clip = null; sel = null; cur = 0; out = null; $("export").disabled = true;
  W.postMessage({ t: "raw", x }, [x.buffer]); render(); buttons(); dirty = dirtyMini = true;
}
$("openBtn").onclick = () => $("audioFile").click();
$("audioFile").onchange = (e) => { const f = e.target.files[0]; e.target.value = ""; if (f) openAudio(f, f.name.replace(/\.[^.]+$/, "")); };
addEventListener("dragover", (e) => { e.preventDefault(); $("stage").classList.add("drag"); });
addEventListener("dragleave", (e) => { if (!e.relatedTarget) $("stage").classList.remove("drag"); });
addEventListener("drop", (e) => { e.preventDefault(); $("stage").classList.remove("drag"); const f = e.dataTransfer?.files[0]; if (f) openAudio(f, f.name.replace(/\.[^.]+$/, "")); });
let rec = null;
$("recBtn").onclick = async () => {
  if (rec) { rec.stop(); return; }
  stop(); dropCtx(); session("play-and-record"); let s; const b = $("recBtn");
  try { s = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false } }); }
  catch (e) { session("playback"); say(e?.name === "NotFoundError" ? "Mikrofon topilmadi." : "Mikrofonga ruxsat berilmadi yoki bu yerda ishlamaydi. Ovozni telefoningizda yozib, fayl qilib yuklang.", true); return; }
  const parts = [], t0 = Date.now(); rec = new MediaRecorder(s, { audioBitsPerSecond: 256000 });
  const tk = setInterval(() => { const q = (Date.now() - t0) / 1000; b.textContent = `To‘xtatish ${mmss(q, 0)}`; if (q > MAX_MIN * 60 - 5) rec?.stop(); }, 200);
  rec.ondataavailable = (e) => parts.push(e.data);
  rec.onstop = () => { clearInterval(tk); s.getTracks().forEach((t) => t.stop()); b.classList.remove("on"); b.textContent = "Mikrofonga yozish"; const type = rec.mimeType; rec = null; session("playback"); openAudio(new Blob(parts, { type }), `Yozuv ${new Date().toLocaleTimeString("uz", { hour: "2-digit", minute: "2-digit" })}`); };
  rec.start(500); b.classList.add("on"); b.textContent = "To‘xtatish 0:00";
};
$("musicBtn").onclick = () => $("musicFile").click();
$("musicFile").onchange = async (e) => {
  const f = e.target.files[0]; e.target.value = ""; if (!f) return; let b;
  try { b = await decode(f); } catch { say("Musiqa fayli ochilmadi. MP3 yoki WAV yuklang.", true); return; }
  const L = b.getChannelData(0).slice(), R = b.getChannelData(Math.min(1, b.numberOfChannels - 1)).slice(); W.postMessage({ t: "music", L, R }, [L.buffer, R.buffer]); setMusic(f.name);
};
$("musicDel").onclick = () => { W.postMessage({ t: "music" }); setMusic(null); };
function setMusic(n) { hasMusic = !!n; $("m-music").hidden = $("musicDel").hidden = !n; $("musicBtn").textContent = n ? "Boshqa musiqa" : "Fon musiqasi qo‘shish"; $("musicName").textContent = n || "Diktor gapirganda musiqa o‘zi pasayadi."; render(); }

/* ---------- montaj ---------- */
const dur = () => (out ? out.dur : 1);
const toEdit = (t) => clamp(Math.round((t - out.intro) * out.tempo * SR), 0, edlLength(edl)), toOut = (n) => n / SR / out.tempo + out.intro;
function commit(next, c = cur, s = null) { if (!edlLength(next)) { say("Hammasini kesib bo‘lmaydi.", true); return; } undo.push(edl); if (undo.length > 200) undo.shift(); redo = []; edl = next; cur = c; sel = s; render(); buttons(); dirty = true; }
const gainSeg = (m, f0, f1) => { const n = edlLength(m); let o = 0; return m.map((e) => { const l = e.b - e.a, r = (i) => f0 + (f1 - f0) * i / n, z = { ...e, g0: e.g0 * r(o), g1: e.g1 * r(o + l) }; o += l; return z; }); };
function edit(k) {
  if (!out) return;
  if (k === "undo" || k === "redo") { const [a, b] = k === "undo" ? [undo, redo] : [redo, undo]; if (a.length) { b.push(edl); edl = a.pop(); sel = null; render(); buttons(); dirty = true; } return; }
  if (k === "pauses") { W.postMessage({ t: "pauses", sec: +$("pauseSec").value * out.tempo, edl }); return; }
  if (k === "paste") { if (!clip) return; const at = toEdit(sel ? sel[0] : cur), [A, , Z] = splitEDL(edl, at, sel ? toEdit(sel[1]) : at), t = toOut(at); commit([...A, ...clip, ...Z], t, [t, t + edlLength(clip) / SR / out.tempo]); return; }
  if (!sel) return; const [A, M, Z] = splitEDL(edl, toEdit(sel[0]), toEdit(sel[1])); if (!M.length) return;
  if (k === "copy" || k === "x") { clip = M; buttons(); if (k === "copy") { say("Nusxa olindi. Kursorni qo‘ying va «Qo‘yish»ni bosing."); return; } }
  if (k === "cut" || k === "x") commit([...A, ...Z], sel[0]);
  else if (k === "keep") { view = [0, dur()]; commit(M, 0); }
  else { const [a, b] = { mute: [0, 0], up: [1.4125, 1.4125], down: [0.7079, 0.7079], fin: [0, 1], fout: [1, 0] }[k]; commit([...A, ...gainSeg(M, a, b), ...Z], cur, sel); }
}
function cutPauses(list) {
  if (!list.length) { say("Bundan uzun pauza topilmadi."); return; }
  let next = edl, sum = 0; for (const [s, t] of [...list].reverse()) { const [A, , Z] = splitEDL(next, s, t); next = [...A, ...Z]; sum += t - s; }
  view = [0, dur()]; commit(next, 0); say(`${list.length} ta pauza qisqardi, yozuv ${(sum / SR).toFixed(1)} s ga kamaydi.`);
}
$("tools").onclick = (e) => { const k = e.target.dataset.ed; if (k) edit(k); };
function buttons() { for (const b of $("tools").querySelectorAll("[data-ed]")) { const k = b.dataset.ed; b.disabled = !out || (b.hasAttribute("data-sel") && !sel) || (k === "undo" && !undo.length) || (k === "redo" && !redo.length) || (k === "paste" && !clip); } $("zoomSel").disabled = !sel; }

/* ---------- ijro ---------- */
let ac = null, nodes = null, bufs = null, playing = false, startAt = 0, startPos = 0, an = null, gDry, gWet;
/* iPhone ovozsiz rejimda Web Audio'ni o‘chiradi: sessiya turi «playback» bo‘lsa yoki oddiy <audio> chalinib tursa, ovoz chiqadi */
const session = (t) => { try { if (navigator.audioSession) navigator.audioSession.type = t; } catch { /* qo‘llanmaydi */ } };
let hush = null;
function unlock() {
  session("playback"); if (!/iP(hone|ad|od)/.test(navigator.userAgent) && !(navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1)) return;
  if (!hush) { const z = new Float32Array(SR / 2); hush = new Audio(URL.createObjectURL(new Blob([wav(z, z, 16)], { type: "audio/wav" }))); hush.loop = true; hush.setAttribute("playsinline", ""); }
  hush.play().catch(() => {});
}
function dropCtx() { kill(); ac?.close().catch(() => {}); ac = null; an = null; bufs = null; spec = null; }
let watch = 0;
function guard(retry) {                                  // soat yurmasa, ovoz tizimi to‘xtab qolgan: bir marta qayta ochamiz, bo‘lmasa oddiy pleyer
  clearTimeout(watch); const c = ac, t = c.currentTime;
  watch = setTimeout(() => { if (!playing || ac !== c || c.currentTime > t + 0.05) return; const p = startPos; playing = false; dropCtx(); if (retry) play(p, false); else { icon(); openPlain(); say("Brauzer ovozni to‘xtatib qo‘ydi. Pastdagi oddiy pleyerdan eshiting."); } }, 900);
}
function ctx() {
  if (ac) return ac; ac = new AudioContext({ sampleRate: SR, latencyHint: "playback" }); an = ac.createAnalyser(); an.fftSize = 4096; an.smoothingTimeConstant = 0.75; an.connect(ac.destination);
  gDry = ac.createGain(); gWet = ac.createGain(); gDry.connect(an); gWet.connect(an); mix(true); return ac;
}
function mix(now) { if (!ac) return; const t = ac.currentTime, i = out?.info, m = $("match").checked && i ? Math.min(lin(i.lufs - i.dryLufs), 0.95 / out.dryPeak) : 1; for (const [g, v] of [[gDry, ab === "dry" ? m : 0], [gWet, ab === "wet" ? 1 : 0]]) { g.gain.cancelScheduledValues(t); if (now) g.gain.value = v; else g.gain.setTargetAtTime(v, t, 0.012); } }
function load() { bufs = null; if (!$("plain").hidden) openPlain(); if (playing) { const p = pos(); play(p); } }
function mkBufs() {
  if (bufs) return bufs; const w = ac.createBuffer(2, out.L.length, SR); w.copyToChannel(out.L, 0); w.copyToChannel(out.R, 1);
  const d = ac.createBuffer(1, Math.max(1, out.dry.length), SR); d.copyToChannel(out.dry, 0); return (bufs = { w, d });
}
const pos = () => { if (!playing) return cur; let t = startPos + Math.max(0, ac.currentTime - startAt); const [a, b] = range(); if ($("loop").checked && t >= b) t = a + ((t - a) % (b - a)); return Math.min(t, dur()); };
const range = () => (sel && sel[1] - sel[0] > 0.03 ? sel : [0, dur()]);
function kill() { if (nodes) for (const n of nodes) { n.onended = null; try { n.stop(); } catch { /* hali boshlanmagan */ } n.disconnect(); } nodes = null; }
function play(at, retry = true) {
  if (!out) return; unlock(); ctx(); ac.resume().catch(() => {}); const { w, d } = mkBufs(); kill(); mix(); const [a, b] = range(), loop = $("loop").checked;
  let p = clamp(at, 0, dur()); if (loop && (p < a || p >= b - 0.01)) p = a; if (p >= dur() - 0.02) p = 0;
  const W1 = ac.createBufferSource(), D1 = ac.createBufferSource(), t = ac.currentTime + 0.03; W1.buffer = w; D1.buffer = d; W1.connect(gWet); D1.connect(gDry);
  if (loop) {                                            // ikkala manba bir xil oraliqda aylanadi; asl yozuvga kirish jimligi qo‘shiladi
    W1.loop = true; W1.loopStart = a; W1.loopEnd = b; const pad = ac.createBuffer(1, w.length, SR), o = Math.round(out.intro * SR); pad.copyToChannel(out.dry.subarray(0, Math.max(0, w.length - o)), 0, o); D1.buffer = pad; D1.loop = true; D1.loopStart = a; D1.loopEnd = b; W1.start(t, p); D1.start(t, p);
  } else { const o = p - out.intro; W1.start(t, p); D1.start(t + Math.max(0, -o), Math.max(0, o)); if (sel && p >= a - 0.01 && p < b) { W1.stop(t + b - p); } W1.onended = () => { const e = pos(); playing = false; cur = sel && e >= b - 0.1 ? a : e >= dur() - 0.1 ? 0 : e; kill(); icon(); dirty = true; }; }
  nodes = [W1, D1]; playing = true; startAt = t; startPos = p; icon(); guard(retry);
}
function stop() { if (!playing) return; cur = pos(); playing = false; kill(); hush?.pause(); icon(); dirty = true; }
const icon = () => { $("playIcon").setAttribute("d", playing ? "M6 4h4v16H6zM14 4h4v16h-4z" : "M7 4v16l13-8z"); $("play").setAttribute("aria-label", playing ? "To‘xtatish" : "Ijro"); };
const toggle = () => (playing ? stop() : play(sel ? sel[0] : cur));
$("play").onclick = toggle;
/* zaxira: brauzerning o‘z pleyeri, Web Audio'siz */
let plainURL = [];
function openPlain() {
  if (!out) return; stop(); plainURL.forEach((u) => URL.revokeObjectURL(u)); $("plain").hidden = false;
  plainURL = [[out.L, out.R, "plainWet"], [out.dry, out.dry, "plainDry"]].map(([l, r, id]) => { const u = URL.createObjectURL(new Blob([wav(l, r, 16)], { type: "audio/wav" })); $(id).src = u; return u; });
}
$("noSound").onclick = () => { if ($("plain").hidden) { openPlain(); $("plain").scrollIntoView({ block: "center" }); } else { $("plain").hidden = true; $("plainWet").pause(); $("plainDry").pause(); } };
$("loop").onchange = () => { if (playing) play(pos()); };
$("match").onchange = () => mix();
function setAB(v) { ab = v; document.querySelectorAll("[data-ab]").forEach((b) => { b.classList.toggle("active", b.dataset.ab === v); b.setAttribute("aria-pressed", b.dataset.ab === v); }); mix(); dirty = true; }
document.querySelectorAll("[data-ab]").forEach((b) => { b.onclick = () => setAB(b.dataset.ab); });

/* ---------- chizish ---------- */
let dirty = true, dirtyMini = true, dirtyEQ = true, specCache = null;
const mmss = (t, d = 1) => `${Math.floor(t / 60)}:${(t % 60).toFixed(d).padStart(d ? 3 + d : 2, "0")}`;
function fit(c) { const r = Math.min(2, devicePixelRatio || 1), w = c.clientWidth, h = c.clientHeight, W0 = Math.round(w * r), H0 = Math.round(h * r); if (c.width !== W0 || c.height !== H0) { c.width = W0; c.height = H0; } const g = c.getContext("2d"); g.setTransform(r, 0, 0, r, 0, 0); g.clearRect(0, 0, w, h); return [g, w, h]; }
function peaks(x) { const B = 128, n = Math.ceil(x.length / B), p = new Float32Array(n * 2); for (let k = 0; k < n; k++) { let a = 0, b = 0; for (let i = k * B, e = Math.min(x.length, i + B); i < e; i++) { const v = x[i]; if (v < a) a = v; if (v > b) b = v; } p[2 * k] = a; p[2 * k + 1] = b; } return p; }
function trace(g, x, pk, off0, w, y, h, v0, v1, color) {   // off0: signal boshlanadigan vaqt
  const sp = (v1 - v0) * SR / w; g.fillStyle = color; g.beginPath();
  for (let px = 0; px < w; px++) {
    const s = (v0 - off0) * SR + px * sp, e = s + sp; let a = 0, b = 0; if (e <= 0 || s >= x.length) continue;
    if (sp >= 256) for (let k = Math.max(0, s >> 7), z = Math.min(pk.length / 2, Math.ceil(e / 128)); k < z; k++) { if (pk[2 * k] < a) a = pk[2 * k]; if (pk[2 * k + 1] > b) b = pk[2 * k + 1]; }
    else { a = 9; b = -9; for (let i = Math.max(0, Math.floor(s)), z = Math.min(x.length, Math.ceil(e) + 1); i < z; i++) { if (x[i] < a) a = x[i]; if (x[i] > b) b = x[i]; } if (a > b) continue; }
    const t = y + h / 2 - b * h / 2, u = Math.max(1, (b - a) * h / 2); g.rect(px, t, 1, u);
  }
  g.fill();
}
const RAMP = (() => { const st = [[0, 11, 10, 16], [0.3, 52, 40, 110], [0.55, 110, 91, 255], [0.8, 255, 178, 63], [1, 255, 246, 222]], o = new Uint8Array(256 * 3); for (let i = 0; i < 256; i++) { const t = i / 255; let k = 0; while (k < st.length - 2 && t > st[k + 1][0]) k++; const f = (t - st[k][0]) / (st[k + 1][0] - st[k][0]); for (let j = 0; j < 3; j++) o[i * 3 + j] = st[k][j + 1] + (st[k + 1][j + 1] - st[k][j + 1]) * f; } return o; })();
const FN = 1024, fft = makeFFT(FN);
function spectro(x, off0, w, h, v0, v1) {
  const W2 = Math.min(900, Math.floor(w)), H2 = Math.floor(h), im = new ImageData(W2, H2), re = new Float64Array(FN), ii = new Float64Array(FN), bin = Array.from({ length: H2 }, (_, y) => 60 * (16000 / 60) ** (1 - y / H2) * FN / SR);
  for (let c = 0; c < W2; c++) {
    const s = Math.round((v0 + (v1 - v0) * (c + 0.5) / W2 - off0) * SR) - FN / 2; for (let i = 0; i < FN; i++) { re[i] = (x[s + i] || 0) * (0.5 - 0.5 * Math.cos(2 * Math.PI * i / FN)); ii[i] = 0; } fft(re, ii);
    for (let y = 0; y < H2; y++) { const b = bin[y], k = Math.floor(b), f = b - k, m = (q) => re[q] * re[q] + ii[q] * ii[q], d = 10 * Math.log10(m(k) * (1 - f) + m(k + 1) * f + 1e-9) - 48, v = clamp((d + 78) / 78, 0, 1) * 255 | 0, o = (y * W2 + c) * 4; im.data[o] = RAMP[v * 3]; im.data[o + 1] = RAMP[v * 3 + 1]; im.data[o + 2] = RAMP[v * 3 + 2]; im.data[o + 3] = 255; }
  }
  const cv = document.createElement("canvas"); cv.width = W2; cv.height = H2; cv.getContext("2d").putImageData(im, 0, 0); return cv;
}
const X = (t, w) => (t - view[0]) / (view[1] - view[0]) * w;
function drawWave() {
  const [g, w, h] = fit($("wave")), R = 24, lane = (h - R - 6) / 2, [v0, v1] = view; g.font = '600 13px Manrope, sans-serif'; g.textBaseline = "middle";
  const Y = [R, R + lane + 6]; g.fillStyle = "#16141f"; Y.forEach((y) => g.fillRect(0, y, w, lane));
  if (!out) { g.fillStyle = C.muted; g.fillText("Ovoz tayyorlanmoqda…", 14, R + lane / 2); return; }
  const span = v1 - v0, step = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 15, 30, 60, 120, 300, 600].find((s) => s / span * w > 72) || 600;
  g.fillStyle = C.muted; for (let t = Math.ceil(v0 / step) * step; t <= v1; t += step) { const x = X(t, w); g.globalAlpha = 0.35; g.fillRect(x, R - 7, 1, 7); g.globalAlpha = 1; if (x < w - 46) g.fillText(mmss(t, step < 0.1 ? 2 : step < 1 ? 1 : 0), x + 5, 11); }
  if (mode === "spec") { const k = `${v0},${v1},${w},${h}`; if (specCache?.k !== k) specCache = { k, a: spectro(out.dry, out.intro, w, lane, v0, v1), b: spectro(out.L, 0, w, lane, v0, v1) }; g.drawImage(specCache.a, 0, Y[0], w, lane); g.drawImage(specCache.b, 0, Y[1], w, lane); }
  else { trace(g, out.dry, out.pd, out.intro, w, Y[0], lane, v0, v1, ab === "dry" ? C.fg : C.muted); trace(g, out.L, out.pw, 0, w, Y[1], lane, v0, v1, ab === "wet" ? C.gold : "#9c7440"); }
  if (sel) { const a = X(sel[0], w), b = X(sel[1], w); g.fillStyle = "rgba(138,123,255,.3)"; g.fillRect(a, R, b - a, h - R); g.fillStyle = C.violet; g.fillRect(a - 1, R, 2, h - R); g.fillRect(b - 1, R, 2, h - R); }
  ["Asl", "Studiya"].forEach((t, i) => { g.font = '800 13px Manrope, sans-serif'; const q = g.measureText(t).width; g.fillStyle = "rgba(11,10,16,.8)"; g.fillRect(6, Y[i] + 6, q + 14, 24); g.fillStyle = i ? C.gold : C.fg; g.fillText(t, 13, Y[i] + 18); });
  const c = X(pos(), w); if (c >= 0 && c <= w) { g.fillStyle = "#fff"; g.fillRect(c - 1, R - 8, 2, h - R + 8); g.beginPath(); g.moveTo(c - 6, R - 12); g.lineTo(c + 6, R - 12); g.lineTo(c, R - 3); g.fill(); }
}
function drawMini() { const [g, w, h] = fit($("mini")); if (!out) return; trace(g, out.L, out.pw, 0, w, 2, h - 4, 0, dur(), "#7d5f38"); const a = view[0] / dur() * w, b = view[1] / dur() * w; g.fillStyle = "rgba(255,255,255,.1)"; g.fillRect(a, 0, b - a, h); g.fillStyle = C.fg; g.fillRect(a, 0, 2, h); g.fillRect(b - 2, 0, 2, h); }
const F0 = 40, F1 = 18000, fx = (f, w) => Math.log(f / F0) / Math.log(F1 / F0) * w, xf = (x, w) => F0 * (F1 / F0) ** (x / w), gy = (d, h) => h / 2 - d / 15 * (h / 2 - 8);
let spec = null;
function drawEQ() {
  const [g, w, h] = fit($("eq")), p = effective(); g.font = '600 13px Manrope, sans-serif'; g.textBaseline = "alphabetic";
  for (const [f, l] of [[100, "100"], [300, "300"], [1000, "1k"], [3000, "3k"], [10000, "10k"]]) { const x = fx(f, w); g.fillStyle = "#221f30"; g.fillRect(x, 0, 1, h); g.fillStyle = C.muted; g.fillText(l, x + 5, h - 7); }
  for (const d of [-12, -6, 0, 6, 12]) { g.fillStyle = d ? "#221f30" : C.line; g.fillRect(0, gy(d, h), w, 1); if (d) { g.fillStyle = C.muted; g.fillText(`${d > 0 ? "+" : "−"}${Math.abs(d)}`, 6, gy(d, h) - 4); } }
  if (an && playing) { spec ||= new Float32Array(an.frequencyBinCount); an.getFloatFrequencyData(spec); g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 2) { const a = xf(x, w) * 4096 / SR, b = Math.max(a + 1, xf(x + 2, w) * 4096 / SR); let m = -150; for (let k = Math.floor(a); k < b; k++) m = Math.max(m, spec[k]); g.lineTo(x, h - clamp((m + 95) / 75, 0, 1) * h * 0.92); } g.lineTo(w, h); g.fillStyle = "rgba(110,91,255,.45)"; g.fill(); }
  const cs = p.eq.map((b) => biquad(b.t, b.f, b.q, b.g)), line = (fn, c, lw, dash = []) => { g.beginPath(); for (let x = 0; x <= w; x += 3) g[x ? "lineTo" : "moveTo"](x, gy(fn(xf(x, w)), h)); g.strokeStyle = c; g.lineWidth = lw; g.setLineDash(dash); g.stroke(); g.setLineDash([]); };
  const e = out?.info.eq; if (e && !off.tone) { const F = [150, 250, 500, 1000, 2000, 4000, 8000, 10000], ac0 = e.map((v, i) => biquad(i === 7 ? "hs" : i === 0 ? "ls" : "peak", F[i], i % 7 ? 1.1 : 0.7, v)); line((f) => ac0.reduce((s, c) => s + response(c, f), 0), C.violet, 2, [5, 5]); g.fillStyle = C.violet; g.textAlign = "right"; g.fillText("Avto ohang", w - 10, 20); g.textAlign = "left"; }
  line((f) => cs.reduce((s, c) => s + response(c, f), 0), C.gold, 3);
  P.eq.forEach((b) => { const x = fx(b.f, w), y = gy(b.g, h); g.beginPath(); g.arc(x, y, 9, 0, 7); g.fillStyle = C.gold; g.fill(); g.lineWidth = 3; g.strokeStyle = "#0b0a10"; g.stroke(); });
}
let hold = 0, holdT = 0; const tb = new Float32Array(2048);
function drawMeter() { const [g, w, h] = fit($("meter")); if (!w) return; let v = 0; if (an && playing) { an.getFloatTimeDomainData(tb); for (const s of tb) v = Math.max(v, Math.abs(s)); } const f = (a) => clamp((20 * Math.log10(a + 1e-6) + 48) / 48, 0, 1) * w, now = performance.now(); if (v >= hold || now - holdT > 1200) { hold = v; holdT = now; } g.fillStyle = C.line; g.fillRect(0, 9, w, 10); g.fillStyle = v > 0.98 ? C.bad : C.gold; g.fillRect(0, 9, f(v), 10); if (hold > 0.005) { g.fillStyle = C.fg; g.fillRect(Math.min(w - 3, f(hold)), 5, 3, 18); } }
let wasPlaying = false;
function frame() {
  if (playing) { const t = pos(), s = view[1] - view[0]; if (s < dur() - 0.01 && (t > view[1] || t < view[0])) { view = t + s > dur() ? [dur() - s, dur()] : [t, t + s]; dirtyMini = true; } dirty = true; }
  if (dirty) { drawWave(); $("time").textContent = `${mmss(pos())} / ${out ? mmss(dur()) : "0:00.0"}`; } if (dirtyMini) drawMini(); if (dirtyEQ || playing || wasPlaying) { drawEQ(); drawMeter(); }
  wasPlaying = playing; dirty = dirtyMini = dirtyEQ = false; requestAnimationFrame(frame);
}
const ro = new ResizeObserver(() => { dirty = dirtyMini = dirtyEQ = true; specCache = null; }); for (const i of ["wave", "mini", "eq"]) ro.observe($(i));

/* ---------- sichqoncha, barmoq, klaviatura ---------- */
function setView(a, b) { const s = clamp(b - a, Math.min(0.02, dur()), dur()), l = clamp(a, 0, dur() - s); view = [l, l + s]; dirty = dirtyMini = true; }
const zoom = (k, c = (view[0] + view[1]) / 2) => setView(c - (c - view[0]) * k, c + (view[1] - c) * k);
$("zoomIn").onclick = () => zoom(0.5, playing || (cur > view[0] && cur < view[1]) ? pos() : undefined); $("zoomOut").onclick = () => zoom(2); $("zoomAll").onclick = () => setView(0, dur()); $("zoomSel").onclick = () => { if (sel) { const p = (sel[1] - sel[0]) * 0.05; setView(sel[0] - p, sel[1] + p); } };
document.querySelectorAll("[data-view]").forEach((b) => { b.onclick = () => { mode = b.dataset.view; document.querySelectorAll("[data-view]").forEach((q) => { q.classList.toggle("active", q === b); q.setAttribute("aria-pressed", q === b); }); dirty = true; }; });
const at = (e, c) => { const r = c.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top, r.width, r.height]; };
let drag = null; const wv = $("wave");
wv.onpointerdown = (e) => { if (!out || e.button) return; const [x, , w] = at(e, wv), t = view[0] + x / w * (view[1] - view[0]); let a = t; if (sel) { if (Math.abs(X(sel[0], w) - x) < 9) a = sel[1]; else if (Math.abs(X(sel[1], w) - x) < 9) a = sel[0]; } if (e.shiftKey) a = sel ? sel[0] : cur; drag = { a, x, moved: a !== t }; wv.setPointerCapture(e.pointerId); };
wv.onpointermove = (e) => { if (!drag) return; const [x, , w] = at(e, wv); if (!drag.moved && Math.abs(x - drag.x) < 5) return; drag.moved = true; const t = clamp(view[0] + x / w * (view[1] - view[0]), 0, dur()); sel = [Math.min(drag.a, t), Math.max(drag.a, t)]; dirty = true; };
wv.onpointerup = () => { if (!drag) return; if (!drag.moved) { sel = null; cur = clamp(drag.a, 0, dur()); if (playing) play(cur); } else if (sel) { if (sel[1] - sel[0] < 0.005) sel = null; else if (playing) play(sel[0]); else cur = sel[0]; } drag = null; dirty = true; buttons(); };
wv.onpointercancel = () => { drag = null; buttons(); };
wv.ondblclick = () => { if (out) { sel = [out.intro, Math.min(dur(), toOut(edlLength(edl)))]; buttons(); dirty = true; } };
wv.addEventListener("wheel", (e) => { if (!out) return; const [x, , w] = at(e, wv), s = view[1] - view[0]; if (e.ctrlKey || e.metaKey || e.altKey) { e.preventDefault(); zoom(Math.exp(clamp(e.deltaY, -80, 80) * 0.006), view[0] + x / w * s); } else if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) { e.preventDefault(); setView(view[0] + e.deltaX / w * s, view[1] + e.deltaX / w * s); } }, { passive: false });
let md = false; const mv = (e) => { const [x, , w] = at(e, $("mini")), s = view[1] - view[0], c = x / w * dur(); setView(c - s / 2, c + s / 2); };
$("mini").onpointerdown = (e) => { if (out) { md = true; e.target.setPointerCapture(e.pointerId); mv(e); } }; $("mini").onpointermove = (e) => { if (md) mv(e); }; $("mini").onpointerup = $("mini").onpointercancel = () => { md = false; };
let eb = -1; const ec = $("eq");
ec.onpointerdown = (e) => { const [x, y, w, h] = at(e, ec); let best = 34; eb = -1; P.eq.forEach((b, k) => { const d = Math.hypot(fx(b.f, w) - x, gy(b.g, h) - y); if (d < best) { best = d; eb = k; } }); if (eb >= 0) ec.setPointerCapture(e.pointerId); };
ec.onpointermove = (e) => { if (eb < 0) return; const [x, y, w, h] = at(e, ec), b = P.eq[eb]; b.f = Math.round(clamp(xf(x, w), F0 * 1.2, 16000)); b.g = clamp(Math.round((h / 2 - y) / (h / 2 - 8) * 30) / 2, -12, 12); paintAll(); changed(); };
ec.onpointerup = ec.onpointercancel = () => { eb = -1; };
addEventListener("keydown", (e) => {
  const t = e.target; if (/^(TEXTAREA|SELECT)$/.test(t.tagName) || (t.tagName === "INPUT" && t.type === "text")) return; const c = e.ctrlKey || e.metaKey, k = e.code;
  if (k === "Space" && !(t.tagName === "BUTTON") && t.type !== "checkbox") { e.preventDefault(); toggle(); }
  else if (k === "KeyB" && !c) setAB(ab === "wet" ? "dry" : "wet");
  else if ((k === "Delete" || k === "Backspace") && sel) { e.preventDefault(); edit("cut"); }
  else if (c && k === "KeyZ") { e.preventDefault(); edit(e.shiftKey ? "redo" : "undo"); } else if (c && k === "KeyY") { e.preventDefault(); edit("redo"); }
  else if (c && k === "KeyA" && out) { e.preventDefault(); wv.ondblclick(); }
  else if (c && sel && k === "KeyC") { e.preventDefault(); edit("copy"); } else if (c && sel && k === "KeyX") { e.preventDefault(); edit("x"); } else if (c && clip && k === "KeyV") { e.preventDefault(); edit("paste"); }
  else if (k === "Home") { e.preventDefault(); cur = 0; if (playing) play(0); dirty = true; }
  else if (k === "Escape" && sel) { sel = null; buttons(); dirty = true; }
});

/* ---------- eksport ---------- */
const hosted = !!window.claude?.use, saver = hosted ? window.claude.use("downloads") : null;
$("export").onclick = () => { if (!out) return; if (job && !$("prog").hidden) { say("Ishlov tugashini kuting, keyin yuklab oling."); return; } const f = $("fmt").value; $("export").disabled = true; $("export").textContent = "0%"; W.postMessage({ t: "export", fmt: f, name: fname(), zipped: hosted }); };
const fname = () => `${name.replace(/[‘’ʻʼ]/g, "'").replace(/[\\/:*?"<>|]+/g, " ").trim() || "ovoz"} - studiya`;
async function finishExport(m) {
  const b = $("export"); b.disabled = false; b.textContent = "Yuklab olish"; if (m.err) { say(`Fayl tayyorlanmadi: ${m.err}`, true); return; }
  const file = `${fname()}.${m.ext}`;
  if (!hosted) { const a = document.createElement("a"); a.href = URL.createObjectURL(m.blob); a.download = file; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); say(`${file} tayyor.`); return; }
  const s = await saver; if (!s) { say("Bu ko‘rinishda faylni saqlab bo‘lmaydi. Sahifani claude.ai saytida oching.", true); return; }
  try { await s.save({ filename: file, data: m.blob }); say(m.ext === "zip" ? "WAV fayl ZIP ichida saqlandi." : "Fayl saqlandi."); }
  catch (e) { if (e?.code !== "declined") say(e?.code === "too_large" ? "Fayl juda katta. MP3 192 ni tanlang." : "Fayl saqlanmadi. Yana bir marta bosing yoki sahifani brauzerda oching.", true); }
}

/* ---------- boshlash ---------- */
paintAll(); drawPresets(); buttons(); setAB("wet"); requestAnimationFrame(frame);
fetch(new URL("../../media/studiya-namuna.mp3", import.meta.url)).then((r) => { if (!r.ok) throw 0; return r.blob(); }).then((b) => { if (!rawLen) openAudio(b, "Namuna: sun’iy ovoz, ataylab shovqin qo‘shilgan"); }).catch(() => { $("fileName").textContent = "Ovoz yuklang yoki mikrofonga yozing"; });
