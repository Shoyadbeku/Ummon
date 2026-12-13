#!/usr/bin/env node
// 3D model / HDRI yuklovchi.
//
//   npm run fetch-model -- "wooden chair"                 # Sketchfab -> (topilmasa) Poly Haven
//   npm run fetch-model -- "sofa" --name divan --count 2
//   npm run fetch-model -- "table" --source polyhaven      # faqat Poly Haven
//   npm run fetch-model -- --hdri "studio" --res 2k        # Poly Haven HDRI (.hdr)
//
// Variantlar:
//   --max-mb 20        maksimal hajm (MB), standart 20
//   --count 1          nechta model yuklash
//   --name <nom>       fayl nomi (standart: model nomidan)
//   --source auto|sketchfab|polyhaven
//   --allow-nc         Sketchfab'da NonCommercial litsenziyalarni ham qabul qilish (YouTube uchun tavsiya etilmaydi)
//   --res 1k|2k|4k     Poly Haven tekstura / HDRI o'lchami, standart 1k
//
// Natija: assets/models/<nom>.glb (yoki .hdr) va assets/models/CREDITS.md ga muallif/litsenziya.

import 'dotenv/config';
import {NodeIO} from '@gltf-transform/core';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {EnvHttpProxyAgent, fetch as undiciFetch} from 'undici';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const MODELS_DIR = path.join(ROOT, 'assets', 'models');
const UA = 'ummon-ricks-shorts/1.0 (model fetch script)';

// Proksi bo'lsa (HTTPS_PROXY) undici orqali, bo'lmasa oddiy fetch.
const hasProxy = Boolean(process.env.HTTPS_PROXY || process.env.https_proxy);
const dispatcher = hasProxy ? new EnvHttpProxyAgent() : undefined;
const http = (url, opts = {}) =>
  (hasProxy ? undiciFetch : fetch)(url, {...opts, headers: {'User-Agent': UA, ...(opts.headers ?? {})}, ...(dispatcher ? {dispatcher} : {})});

// ---------- argumentlar ----------
const argv = process.argv.slice(2);
const opt = {maxMb: 20, count: 1, source: 'auto', res: '1k', allowNc: false, name: null, hdri: null, query: null};
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--max-mb') opt.maxMb = Number(argv[++i]);
  else if (a === '--count') opt.count = Number(argv[++i]);
  else if (a === '--source') opt.source = argv[++i];
  else if (a === '--res') opt.res = argv[++i];
  else if (a === '--name') opt.name = argv[++i];
  else if (a === '--hdri') opt.hdri = argv[++i];
  else if (a === '--allow-nc') opt.allowNc = true;
  else if (!a.startsWith('--')) opt.query = opt.query ? `${opt.query} ${a}` : a;
}
if (!opt.query && !opt.hdri) {
  console.error('Foydalanish: npm run fetch-model -- "<qidiruv>" [--count N] [--name nom] [--source auto|sketchfab|polyhaven]');
  console.error('            npm run fetch-model -- --hdri "<qidiruv>" [--res 1k]');
  process.exit(1);
}
const MAX_BYTES = opt.maxMb * 1024 * 1024;
fs.mkdirSync(MODELS_DIR, {recursive: true});

// ---------- yordamchilar ----------
const slug = (s) =>
  s.toLowerCase().normalize('NFKD').replace(/[^\w\s-]/g, '').trim().replace(/[\s-]+/g, '_').slice(0, 48) || 'model';

const uniquePath = (base, ext) => {
  let p = path.join(MODELS_DIR, `${base}${ext}`);
  for (let n = 2; fs.existsSync(p); n++) p = path.join(MODELS_DIR, `${base}_${n}${ext}`);
  return p;
};

const download = async (url, dest, headers = {}) => {
  const res = await http(url, {headers});
  if (!res.ok) throw new Error(`Yuklab bo'lmadi (${res.status}): ${url}`);
  const buf = Buffer.from(await res.arrayBuffer());
  fs.mkdirSync(path.dirname(dest), {recursive: true});
  fs.writeFileSync(dest, buf);
  return buf.length;
};

const credit = (line) => {
  const f = path.join(MODELS_DIR, 'CREDITS.md');
  if (!fs.existsSync(f)) fs.writeFileSync(f, '# 3D model va HDRI mualliflari\n\nVideo tavsifida (description) mualliflarni ko\'rsating (CC-BY talabi).\n\n');
  fs.appendFileSync(f, `- ${line}\n`);
};

const mb = (b) => `${(b / 1024 / 1024).toFixed(1)} MB`;

// ---------- Sketchfab ----------
async function fromSketchfab(query, count) {
  const token = process.env.SKETCHFAB_API_TOKEN;
  if (!token) {
    console.log('ℹ️  SKETCHFAB_API_TOKEN yo\'q (.env) — Sketchfab o\'tkazib yuborildi.');
    return 0;
  }
  const auth = {Authorization: `Token ${token}`};
  const url = new URL('https://api.sketchfab.com/v3/search');
  url.search = new URLSearchParams({type: 'models', q: query, downloadable: 'true', archives_flavours: 'false', sort_by: '-likeCount', count: '24'}).toString();
  console.log(`🔎 Sketchfab: "${query}"`);
  const res = await http(url, {headers: auth});
  if (!res.ok) {
    console.log(`⚠️  Sketchfab qidiruv xatosi: ${res.status}`);
    return 0;
  }
  const data = await res.json();
  const candidates = (data.results ?? []).filter((m) => {
    const glb = m.archives?.glb;
    if (!glb?.size || glb.size > MAX_BYTES) return false;
    if (m.isAgeRestricted) return false;
    const lic = m.license?.label ?? '';
    if (!opt.allowNc && /NonCommercial/i.test(lic)) return false;
    return true;
  });
  if (!candidates.length) {
    console.log(`⚠️  Sketchfab'da ${opt.maxMb} MB dan kichik, mos litsenziyali bepul .glb topilmadi.`);
    return 0;
  }
  let done = 0;
  for (const m of candidates) {
    if (done >= count) break;
    const dl = await http(`https://api.sketchfab.com/v3/models/${m.uid}/download`, {headers: auth});
    if (!dl.ok) {
      console.log(`⚠️  ${m.name}: yuklash havolasi olinmadi (${dl.status}), keyingisi...`);
      continue;
    }
    const links = await dl.json();
    if (!links.glb?.url) continue;
    const base = opt.name ? (count > 1 ? `${opt.name}_${done + 1}` : opt.name) : slug(m.name);
    const dest = uniquePath(base, '.glb');
    const size = await download(links.glb.url, dest); // imzolangan S3 havola — token kerak emas
    console.log(`✅ ${path.relative(ROOT, dest)}  (${mb(size)}) — "${m.name}" by ${m.user?.displayName ?? m.user?.username}, ${m.license?.label}`);
    credit(`\`${path.basename(dest)}\` — "${m.name}" by ${m.user?.displayName ?? m.user?.username} (Sketchfab, ${m.license?.label}) ${m.viewerUrl}`);
    done++;
  }
  return done;
}

// ---------- Poly Haven ----------
async function polyhavenSearch(type, query) {
  const res = await http(`https://api.polyhaven.com/assets?type=${type}`);
  if (!res.ok) throw new Error(`Poly Haven API xatosi: ${res.status}`);
  const all = await res.json();
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  const scored = Object.entries(all)
    .map(([id, a]) => {
      const hay = [id, a.name, ...(a.tags ?? []), ...(a.categories ?? [])].join(' ').toLowerCase();
      const title = `${id} ${a.name}`.toLowerCase();
      const score = words.reduce((s, w) => s + (hay.includes(w) ? 1 : 0), 0);
      // Nomida so'z bo'lsa yuqoriroq (masalan "chair" -> stul, "armchair"/divan emas).
      const titleScore = words.reduce((s, w) => s + (new RegExp(`(^|[^a-z])${w}`).test(title) ? 1 : 0), 0);
      return {id, a, score, titleScore};
    })
    .filter((x) => x.score === words.length)
    .sort((x, y) => y.titleScore - x.titleScore || (y.a.download_count ?? 0) - (x.a.download_count ?? 0));
  return scored;
}

async function fromPolyHaven(query, count) {
  console.log(`🔎 Poly Haven (zaxira): "${query}"`);
  const found = await polyhavenSearch('models', query);
  if (!found.length) {
    console.log('⚠️  Poly Haven\'da ham topilmadi. Inglizcha boshqa so\'z bilan urinib ko\'ring (masalan "chair", "table", "plant").');
    return 0;
  }
  let done = 0;
  for (const {id, a} of found) {
    if (done >= count) break;
    const files = await (await http(`https://api.polyhaven.com/files/${id}`)).json();
    const g = files.gltf?.[opt.res]?.gltf ?? files.gltf?.['1k']?.gltf;
    if (!g) continue;
    const total = g.size + Object.values(g.include ?? {}).reduce((s, f) => s + f.size, 0);
    if (total > MAX_BYTES) {
      console.log(`⚠️  ${id}: ${mb(total)} — juda katta, o'tkazildi.`);
      continue;
    }
    // .gltf + .bin + teksturalarni vaqtinchalik papkaga yuklab, bitta .glb ga yig'amiz.
    const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'ph-'));
    const gltfPath = path.join(tmp, `${id}.gltf`);
    await download(g.url, gltfPath);
    for (const [rel, f] of Object.entries(g.include ?? {})) await download(f.url, path.join(tmp, rel));
    const io = new NodeIO();
    const doc = await io.read(gltfPath);
    const base = opt.name ? (count > 1 ? `${opt.name}_${done + 1}` : opt.name) : slug(id);
    const dest = uniquePath(base, '.glb');
    await io.write(dest, doc);
    fs.rmSync(tmp, {recursive: true, force: true});
    const authors = Object.keys(a.authors ?? {}).join(', ');
    console.log(`✅ ${path.relative(ROOT, dest)}  (${mb(fs.statSync(dest).size)}) — "${a.name}" by ${authors}, CC0`);
    console.log(`   O'lchami (sm): ${(a.dimensions ?? []).map((d) => Math.round(d / 10)).join(' x ')} — 1 birlik = 1 metr.`);
    credit(`\`${path.basename(dest)}\` — "${a.name}" by ${authors} (Poly Haven, CC0) https://polyhaven.com/a/${id}`);
    done++;
  }
  return done;
}

async function fetchHdri(query) {
  console.log(`🔎 Poly Haven HDRI: "${query}"`);
  const found = await polyhavenSearch('hdris', query);
  if (!found.length) {
    console.log('⚠️  HDRI topilmadi. Masalan: "studio", "sunset", "room", "park", "night".');
    return 0;
  }
  const {id, a} = found[0];
  const files = await (await http(`https://api.polyhaven.com/files/${id}`)).json();
  const h = files.hdri?.[opt.res]?.hdr ?? files.hdri?.['1k']?.hdr;
  if (!h || h.size > MAX_BYTES) {
    console.log('⚠️  Mos o\'lchamdagi .hdr topilmadi.');
    return 0;
  }
  const dest = uniquePath(opt.name ?? `${id}_${opt.res}`, '.hdr');
  const size = await download(h.url, dest);
  console.log(`✅ ${path.relative(ROOT, dest)}  (${mb(size)}) — "${a.name}", CC0`);
  credit(`\`${path.basename(dest)}\` — HDRI "${a.name}" (Poly Haven, CC0) https://polyhaven.com/a/${id}`);
  return 1;
}

// ---------- asosiy ----------
try {
  let got = 0;
  if (opt.hdri) {
    got = await fetchHdri(opt.hdri);
  } else {
    if (opt.source !== 'polyhaven') got = await fromSketchfab(opt.query, opt.count);
    if (got < opt.count && opt.source !== 'sketchfab') got += await fromPolyHaven(opt.query, opt.count - got);
  }
  if (!got) process.exit(2);
} catch (e) {
  console.error('❌', e.message ?? e);
  process.exit(1);
}
