import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { RGBELoader } from './lib/jsm/RGBELoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt, HALL, MAZE, HERO_SLOTS, DOOR } from './story.js';

// resolution: 4K by default (2160x3840); "#s0.5" in the URL renders a half-size preview
const SC = (() => { const m = location.hash.match(/s([0-9.]+)/); return m ? +m[1] : 1; })();
// REALISTIC world by default (PBR + HDRI + photo textures); "#toon" in the URL gives the old cartoon look
const REAL = !/toon/.test(location.hash);
const W = Math.round(2160 * SC), H = Math.round(3840 * SC), PXK = H / 1920; // pixel params are tuned at 1920 tall
const canvas = document.getElementById('c'); canvas.width = W; canvas.height = H;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.08, 2500);
const rx = (a) => a * Math.PI / 180;

// ---------- painted textures (own) ----------
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const hsl = (h, s, l, a = 1) => `hsla(${h},${s}%,${l}%,${a})`;
const asphalt = (seed = 3) => { const [c, g] = cv(256, 256), r = P.rng(seed); g.fillStyle = '#5b5e66'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 1400; i++) { g.fillStyle = hsl(225, 6, 30 + r() * 30, 0.5); g.fillRect(r() * 256, r() * 256, 2, 2); }
  for (let i = 0; i < 6; i++) { g.fillStyle = hsl(220, 8, 34, 0.35); g.beginPath(); g.ellipse(r() * 256, r() * 256, 20 + r() * 40, 8 + r() * 14, r() * 3, 0, 7); g.fill(); } return c; };
const concrete = (seed = 5) => { const [c, g] = cv(256, 256), r = P.rng(seed); g.fillStyle = '#b9b3a8'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 60; i++) { g.fillStyle = hsl(36, 8, 62 + r() * 14, 0.45); g.beginPath(); g.ellipse(r() * 256, r() * 256, 10 + r() * 30, 6 + r() * 14, 0, 0, 7); g.fill(); }
  g.strokeStyle = 'rgba(70,60,50,0.55)'; g.lineWidth = 3; g.strokeRect(1, 1, 254, 254); return c; };
const corrugated = (base = '#b8c4cf') => { const [c, g] = cv(256, 256); g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let x = 0; x < 256; x += 16) { g.fillStyle = 'rgba(40,50,70,0.18)'; g.fillRect(x, 0, 6, 256); g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(x + 8, 0, 3, 256); }
  g.fillStyle = 'rgba(60,40,30,0.25)'; g.fillRect(0, 248, 256, 8); return c; };
const brick = (seed = 2, hue = 12) => { const [c, g] = cv(256, 256), r = P.rng(seed); g.fillStyle = hsl(hue, 20, 70); g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 16; y++) for (let x = 0; x < 5; x++) { g.fillStyle = hsl(hue + r() * 8, 42 + r() * 12, 44 + r() * 12); g.fillRect(x * 52 + (y % 2) * 26 - 26 + 2, y * 16 + 2, 48, 12); } return c; };
const shingles = (hue = 8, seed = 9) => { const [c, g] = cv(256, 256), r = P.rng(seed); g.fillStyle = hsl(hue, 45, 42); g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 12; y++) for (let x = 0; x < 9; x++) { g.fillStyle = hsl(hue + r() * 6, 48, 46 + r() * 10); g.fillRect(x * 32 + (y % 2) * 16 - 16, y * 22, 30, 20); g.fillStyle = 'rgba(30,10,10,0.35)'; g.fillRect(x * 32 + (y % 2) * 16 - 16, y * 22 + 18, 30, 3); } return c; };
const siding = (hue, sat = 35, lig = 78) => { const [c, g] = cv(256, 256); g.fillStyle = hsl(hue, sat, lig); g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 256; y += 21) { g.fillStyle = hsl(hue, sat, lig - 16, 0.6); g.fillRect(0, y, 256, 3); } return c; };

// ---------- materials ----------
const grad = (() => { const d = new Uint8Array([90, 90, 90, 255, 255, 255, 255, 255]); const t = new THREE.DataTexture(d, 2, 1); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t; })();
const toon = (opts) => REAL ? new THREE.MeshStandardMaterial({ roughness: 0.82, metalness: 0, ...opts }) : new THREE.MeshToonMaterial({ gradientMap: grad, ...opts });
const texM = (c, rx_ = 1, ry_ = 1, color = '#ffffff') => toon({ map: P.tex(c, rx_, ry_), color });
const M = {
  grass: texM(P.grass(6), 1, 1), lawn: texM(P.grass(16), 1, 1, '#e8ffd8'), asphalt: texM(asphalt(), 1, 1), concrete: texM(concrete(), 1, 1),
  floor: texM(concrete(15), 1, 1, '#d9d4cc'), wall: texM(corrugated(), 1, 1), wallIn: texM(corrugated('#d6d0c2'), 1, 1),
  brick: texM(brick(), 1, 1), shingle: texM(shingles(), 1, 1), shingleB: texM(shingles(205, 4), 1, 1), shingleG: texM(shingles(140, 7), 1, 1),
  sidY: texM(siding(46, 60, 80), 1, 1), sidB: texM(siding(205, 40, 80), 1, 1), sidW: texM(siding(40, 20, 90), 1, 1), sidP: texM(siding(350, 45, 84), 1, 1), sidG: texM(siding(110, 30, 78), 1, 1),
  white: toon({ color: '#f4f1ea' }), trunk: toon({ color: '#6a4a32' }), leaf: toon({ color: '#5f9a3e' }), leaf2: toon({ color: '#77ad48' }), pine: toon({ color: '#3f6b36' }),
  steel: toon({ color: '#6f7780' }), steelD: toon({ color: '#4a5058' }), window: toon({ color: '#3a4a66' }), door: toon({ color: '#7a4a2e' }),
  olive: toon({ color: '#66734a' }), silver: toon({ color: '#c4cad1' }), glass: toon({ color: '#9fd2ee' }), black: toon({ color: '#2a2a30' }),
  enemy: toon({ color: '#5d636d' }), enemyB: toon({ color: '#8b98a8' }), red: toon({ color: '#c23b30' }), yellow: toon({ color: '#e8b730' }), blue: toon({ color: '#2e4f9a' }),
  lamp: new THREE.MeshBasicMaterial({ color: '#fff3c4' }), hill: toon({ color: '#7aa64c' }), hillFar: toon({ color: '#8cb06a' }), mount: toon({ color: '#9aaebd' }),
};
const NOINK = 'noink';

// ---------- mint.gg CC0 models (github.com/mintdotgg/free-3d-models) ----------
const MNAMES = (await (await fetch('models/list.txt')).text()).trim().split('\n');
const MOD = {};
{ const L = new GLTFLoader();
  await Promise.all(MNAMES.map(async (n) => {
    const g = (await L.loadAsync('models/' + n + '.glb')).scene;
    g.traverse((o) => { if (!o.isMesh) return; const m = o.material;
      if (m.map) { m.map.anisotropy = 4; }
      o.material = toon({ map: m.map || null, color: m.color ? m.color.clone() : new THREE.Color('#fff'), vertexColors: !!o.geometry.attributes.color && m.vertexColors, transparent: m.transparent, opacity: m.opacity, alphaTest: m.alphaTest || 0, side: m.side });
      o.castShadow = true; o.receiveShadow = true; });
    g.updateMatrixWorld(true);
    const b = new THREE.Box3().setFromObject(g), c = b.getCenter(new THREE.Vector3()), sz = b.getSize(new THREE.Vector3());
    const w = new THREE.Group(); w.add(g); g.position.set(-c.x, -b.min.y, -c.z);
    MOD[n] = { obj: w, size: sz };
  })); }
const tintCache = new Map();
/** clone a model; fit = {x|y|z|max: metres} (smallest scale wins), tint multiplies the colour */
const mint = (n, fit, opts = {}) => {
  const m = MOD[n]; const o = m.obj.clone(true);
  let k = Infinity; for (const [ax, v] of Object.entries(fit)) k = Math.min(k, v / (ax === 'max' ? Math.max(m.size.x, m.size.y, m.size.z) : m.size[ax]));
  o.scale.setScalar(k); if (opts.sx) o.scale.x *= opts.sx;
  if (opts.tint || opts.emissive) o.traverse((q) => { if (!q.isMesh) return; const key = q.material.uuid + opts.tint + opts.emissive;
    if (!tintCache.has(key)) { const t = q.material.clone(); if (opts.tint) t.color.multiply(new THREE.Color(opts.tint)); if (opts.emissive) t.emissive = new THREE.Color(opts.emissive); tintCache.set(key, t); } q.material = tintCache.get(key); });
  if (opts.cast === false) o.traverse((q) => { if (q.isMesh) q.castShadow = false; });
  const g = new THREE.Group(); g.add(o); if (opts.yaw) o.rotation.y = opts.yaw;
  g.userData.k = k; g.userData.size = m.size.clone().multiplyScalar(k); return g;
};
/** local-space point near the max-x end of a model group (for the propeller) */
const noseOf = (g) => { g.updateMatrixWorld(true); const inv = g.matrixWorld.clone().invert(); let mx = -Infinity; const pts = [];
  g.traverse((o) => { if (!o.isMesh) return; const pa = o.geometry.attributes.position, mw = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld), v = new THREE.Vector3();
    for (let i = 0; i < pa.count; i += 3) { v.fromBufferAttribute(pa, i).applyMatrix4(mw); pts.push(v.clone()); if (v.x > mx) mx = v.x; } });
  const near = pts.filter((v) => v.x > mx - 0.4); const c = new THREE.Vector3(); near.forEach((v) => c.add(v)); c.divideScalar(near.length); c.x = mx; return c; };


// ---------- ink / normal-depth contract ----------
const ndMat = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vN = normalize(normalMatrix*normal); vec4 mv = modelViewMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying vec3 vN; varying float vD; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n*.5+.5, vD); }`,
  side: THREE.DoubleSide,
});
const cardNd = (map) => new THREE.ShaderMaterial({
  uniforms: { map: { value: map } },
  vertexShader: `varying vec2 vUv; varying float vD; void main(){ vUv=uv; vec4 mv = modelViewMatrix*vec4(position,1.); vD=-mv.z; gl_Position=projectionMatrix*mv; }`,
  fragmentShader: `uniform sampler2D map; varying vec2 vUv; varying float vD; void main(){ if(texture2D(map,vUv).a<.5) discard; gl_FragColor=vec4(0.,0.,0.,vD); }`,
  side: THREE.DoubleSide,
});

// ---------- helpers ----------
const add = (geo, mat, x = 0, y = 0, z = 0, parent = scene, opts = {}) => {
  const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = opts.cast ?? true; m.receiveShadow = true; parent.add(m); return m;
};
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d);
/** box with world-scaled UVs per face (1 tile per `t` metres) */
const tbox = (w, h, d, t = 2) => {
  const g = box(w, h, d), uv = g.attributes.uv;
  const dims = [[d, h], [d, h], [w, d], [w, d], [w, h], [w, h]];
  for (let f = 0; f < 6; f++) for (let k = 0; k < 4; k++) { const i = f * 4 + k; uv.setXY(i, uv.getX(i) * dims[f][0] / t, uv.getY(i) * dims[f][1] / t); }
  return g;
};
const plane = (w, d, mat, x, y, z, t = 4, parent = scene) => { const g = new THREE.PlaneGeometry(w, d); const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / t, uv.getY(i) * d / t);
  const m = add(g, mat, x, y, z, parent, { cast: false }); m.rotation.x = -Math.PI / 2; return m; };

// ---------- sky ----------
const skyU = { top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunDir: { value: new THREE.Vector3() }, sunCol: { value: new THREE.Color() }, sunSize: { value: 0 } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(2000, 32, 16), new THREE.ShaderMaterial({
  uniforms: skyU, side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: `varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform vec3 top, hor, sunDir, sunCol; uniform float sunSize; varying vec3 vP;
    void main(){ float h = clamp(vP.y,0.,1.); vec3 c = mix(hor, top, pow(h, .55)); if(vP.y<0.) c = hor;
      float s = dot(normalize(vP), normalize(sunDir)); c += sunCol * (smoothstep(1.-sunSize, 1.-sunSize*.6, s) + .35*pow(max(s,0.), 24.)*step(.001,sunSize));
      gl_FragColor = vec4(c,1.); }`,
}));
sky.userData.sky = true; scene.add(sky);
// REAL: photographed skies (Poly Haven, CC0), one per lighting mood
const REALSKY = {};
if (REAL) { const TL = new THREE.TextureLoader();
  await Promise.all(['day', 'golden', 'dawn', 'night'].map(async (k) => { const t = await TL.loadAsync('real/sky_' + k + '.jpg'); t.colorSpace = THREE.SRGBColorSpace;
    REALSKY[k] = new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, depthWrite: false, fog: false }); }));
  sky.material = REALSKY.day; }

// ---------- lights ----------
const hemi = new THREE.HemisphereLight('#ffffff', '#ffffff', 1); scene.add(hemi);
if (REAL) { const hdr = await new RGBELoader().loadAsync('real/sky.hdr'); const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromEquirectangular(hdr).texture; hdr.dispose(); pm.dispose(); }
const sun = new THREE.DirectionalLight('#ffffff', 2); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2;
scene.add(sun); scene.add(sun.target);
scene.fog = new THREE.Fog('#ffffff', 40, 600);
// ---------- world ----------
const world = new THREE.Group(); scene.add(world);
const dirtT = (() => { const [c, g] = cv(256, 256), r = P.rng(8); g.fillStyle = '#a8865c'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 900; i++) { g.fillStyle = hsl(30 + r() * 10, 30, 40 + r() * 25, 0.45); g.fillRect(r() * 256, r() * 256, 3, 2); }
  for (let i = 0; i < 10; i++) { g.fillStyle = hsl(28, 25, 34, 0.25); g.beginPath(); g.ellipse(r() * 256, r() * 256, 30 + r() * 30, 8 + r() * 10, 0, 0, 7); g.fill(); } return c; })();
M.dirt = texM(dirtT, 1, 1); M.mound = texM(P.grass(21), 1, 1, '#d8f0c0');
if (REAL) { const TL = new THREE.TextureLoader();
  const ld = async (f, srgb) => { const t = await TL.loadAsync('real/' + f); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  const [gd, gn, rd, rn] = await Promise.all([ld('grass_diff.jpg', 1), ld('grass_nor.jpg'), ld('road_diff.jpg', 1), ld('road_nor.jpg')]);
  M.grass = new THREE.MeshStandardMaterial({ map: gd, normalMap: gn, roughness: 0.95 });
  M.mound = M.grass;
  M.dirt = new THREE.MeshStandardMaterial({ map: rd, normalMap: rn, roughness: 0.9 }); }
// ================= WORLD: exterior plaza with the casino under construction + the windowless casino hall =================
const { x0: HX0, x1: HX1, z0: HZ0, z1: HZ1, H: HH } = HALL, HCX = (HX0 + HX1) / 2;
const put = (n, fit, x, z, yaw = 0, opts = {}, parent = world) => { const o = mint(n, fit, opts); o.position.set(x, opts.y || 0, z); o.rotation.y = yaw; parent.add(o); return o; };
const std = (o) => new THREE.MeshStandardMaterial({ roughness: 0.6, metalness: 0, ...o });
const glow = (c, k = 1.6) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k) });
// ---- painted textures ----
const carpetT = (() => { const [c, g] = cv(512, 512), r = P.rng(31); g.fillStyle = '#5e0f1e'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 4000; i++) { g.fillStyle = hsl(350, 60, 14 + r() * 14, 0.35); g.fillRect(r() * 512, r() * 512, 2, 2); }
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { const cx = x * 128 + 64 + (y % 2) * 64, cy = y * 128 + 64;
    for (const [dx, dy] of [[0, 0], [-512, 0], [512, 0]]) { const px = cx + dx, py = cy + dy;
      g.strokeStyle = '#d4a237'; g.lineWidth = 5; g.beginPath(); for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; g.moveTo(px, py); g.quadraticCurveTo(px + Math.cos(a + 0.5) * 38, py + Math.sin(a + 0.5) * 38, px + Math.cos(a) * 52, py + Math.sin(a) * 52); } g.stroke();
      g.fillStyle = '#1d6b6a'; g.beginPath(); g.arc(px, py, 14, 0, 7); g.fill(); g.strokeStyle = '#e8c05a'; g.lineWidth = 3; g.beginPath(); g.arc(px, py, 22, 0, 7); g.stroke(); } }
  g.strokeStyle = 'rgba(30,110,105,0.8)'; g.lineWidth = 4; for (let k = 0; k <= 4; k++) { g.beginPath(); g.arc(k * 128, (k % 2) * 128 + 128, 40, 0, 7); g.stroke(); } return c; })();
const damaskT = (() => { const [c, g] = cv(256, 256); g.fillStyle = '#6e1420'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 2; y++) for (let x = 0; x < 2; x++) { const cx = x * 128 + 64 + (y % 2) * 0, cy = y * 128 + 64; g.fillStyle = '#82202d';
    g.beginPath(); g.moveTo(cx, cy - 52); g.quadraticCurveTo(cx + 46, cy, cx, cy + 52); g.quadraticCurveTo(cx - 46, cy, cx, cy - 52); g.fill();
    g.strokeStyle = 'rgba(214,170,80,0.55)'; g.lineWidth = 2.5; g.stroke(); g.fillStyle = 'rgba(214,170,80,0.5)'; g.beginPath(); g.arc(cx, cy, 8, 0, 7); g.fill(); }
  g.fillStyle = 'rgba(214,170,80,0.6)'; g.fillRect(0, 0, 256, 3); return c; })();
const panelT = (() => { const [c, g] = cv(256, 256), r = P.rng(4); g.fillStyle = '#4b2414'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 200; i++) { g.strokeStyle = hsl(20, 50, 18 + r() * 14, 0.4); g.lineWidth = 1; g.beginPath(); const y = r() * 256; g.moveTo(0, y); g.bezierCurveTo(80, y + 6, 170, y - 6, 256, y + r() * 4); g.stroke(); }
  g.strokeStyle = '#2a120a'; g.lineWidth = 6; g.strokeRect(20, 30, 216, 196); g.strokeStyle = 'rgba(230,170,90,0.35)'; g.lineWidth = 2; g.strokeRect(26, 36, 204, 184); return c; })();
const paversT = (() => { const [c, g] = cv(256, 256), r = P.rng(12); g.fillStyle = '#9d958a'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = hsl(36, 10, 66 + r() * 14); g.fillRect(x * 64 + 2, y * 64 + 2, 60, 60);
    for (let i = 0; i < 40; i++) { g.fillStyle = hsl(36, 8, 50 + r() * 30, 0.3); g.fillRect(x * 64 + r() * 60, y * 64 + r() * 60, 2, 2); } } return c; })();
const stuccoT = (() => { const [c, g] = cv(256, 256), r = P.rng(13); g.fillStyle = '#e6d8bd'; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 3000; i++) { g.fillStyle = hsl(40, 25, 70 + r() * 22, 0.35); g.fillRect(r() * 256, r() * 256, 2, 2); }
  g.fillStyle = 'rgba(120,95,60,0.25)'; g.fillRect(0, 250, 256, 6); return c; })();
const ceilT = (() => { const [c, g] = cv(256, 256); g.fillStyle = '#2b1a12'; g.fillRect(0, 0, 256, 256); g.fillStyle = '#3a2418'; g.fillRect(16, 16, 224, 224);
  g.strokeStyle = '#b8892e'; g.lineWidth = 6; g.strokeRect(3, 3, 250, 250); g.strokeStyle = 'rgba(184,137,46,0.6)'; g.lineWidth = 2; g.strokeRect(24, 24, 208, 208); return c; })();
const tx = (c, srgb = true) => { const t = P.tex(c, 1, 1); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
M.carpet = std({ map: tx(carpetT), roughness: 0.95 }); M.damask = std({ map: tx(damaskT), roughness: 0.8 }); M.panel = std({ map: tx(panelT), roughness: 0.45 });
M.pavers = std({ map: tx(paversT), roughness: 0.85 }); M.stucco = std({ map: tx(stuccoT), roughness: 0.9 }); M.ceil = std({ map: tx(ceilT), roughness: 0.7 });
M.gold = std({ color: '#d8a640', metalness: 1, roughness: 0.28 }); M.chrome = std({ color: '#e4e6ec', metalness: 1, roughness: 0.16 }); M.felt = std({ color: '#0f5a3a', roughness: 1 });
M.mahog = std({ color: '#4a1a10', roughness: 0.35 }); M.blackLac = std({ color: '#141216', metalness: 0.3, roughness: 0.3 });

// ---- exterior ----
plane(2400, 2400, M.grass, 0, 0, 0, 6, world);
plane(150, 44, M.pavers, 0, 0.02, 30, 4, world); plane(400, 14, M.dirt, 60, 0.03, 59, 8, world);
plane(120, 120, M.pavers, HCX, 0.02, 10, 4, world);
const casino = put('casino-building', { x: 70 }, 0, -24, 0);
const BUILD = new THREE.Group(); world.add(BUILD);
put('crawler-crane', { y: 44 }, -40, 6, 0.6, {}, BUILD); put('crawler-crane', { y: 38 }, 52, -30, -2.2, {}, BUILD);
for (const x of [-30, -26.6, -23.2, 23.2, 26.6, 30]) for (let k = 0; k < 4; k++) put('steel-scaffolding-section', { y: 3.2 }, x, 9, 0, { y: k * 3.2 }, BUILD);
for (const [x, z] of [[-6, 36], [-3, 38.5], [11, 37], [14, 34]]) put('orange-traffic-cone', { y: 0.75 }, x, z, 0, {}, BUILD);
const dtable = put('drafting-table', { y: 1.35 }, 3, 31, -0.15, {}, BUILD);
// street: lamps, palms, cars
const extLights = [];
for (let x = -44; x <= 44; x += 14) { put('victorian-street-lamp', { y: 4.6 }, x, 50.5, 0); const b = add(new THREE.SphereGeometry(0.2, 12, 8), glow('#ffd9a0', 2.2), x, 4.0, 50.5, world, { cast: false }); b.userData.lamp = true; }
for (const x of [-30, 30]) { const l = new THREE.PointLight('#ffcf8a', 0, 30, 1.4); l.position.set(x, 4.2, 47); l.userData.base = 120; scene.add(l); extLights.push(l); }
for (const x of [-38, -22, 22, 38]) put('palm-tree', { y: 11 }, x, 21, x * 0.1);
put('black-stretch-limousine', { z: 8.2 }, -12, 55, Math.PI / 2); put('red-sports-car', { z: 4.6 }, 13, 56.5, -Math.PI / 2);
// distant city ring
for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2, d = 420 + (i % 3) * 60, h = 30 + (i * 37 % 70); add(box(40, h, 40), std({ color: i % 2 ? '#b9b2a8' : '#a6a8ad', roughness: 0.9 }), Math.cos(a) * d, h / 2, Math.sin(a) * d - 80, world, { cast: false }); }

// ---- the hall: shell ----
const hall = new THREE.Group(); world.add(hall);
const WT = 0.5, DW = 3.3, DH = 4.0;
const shell = (w, h, d, x, y, z) => add(tbox(w, h, d, 4), M.stucco, x, y, z, hall);
shell(HX1 - HX0 + WT, HH, WT, HCX, HH / 2, HZ0 - WT / 2);                                     // north
shell(WT, HH, HZ1 - HZ0, HX0 - WT / 2, HH / 2, 0); shell(WT, HH, HZ1 - HZ0, HX1 + WT / 2, HH / 2, 0); // west / east
{ const dl = DOOR.x - DW / 2, dr = DOOR.x + DW / 2;                                           // south with the door gap
  shell(dl - HX0 + WT / 2, HH, WT, (HX0 - WT / 2 + dl) / 2, HH / 2, HZ1 + WT / 2); shell(HX1 + WT / 2 - dr, HH, WT, (dr + HX1 + WT / 2) / 2, HH / 2, HZ1 + WT / 2);
  shell(DW, HH - DH, WT, DOOR.x, DH + (HH - DH) / 2, HZ1 + WT / 2); }
add(tbox(HX1 - HX0 + 2, 0.6, HZ1 - HZ0 + 2, 4), M.stucco, HCX, HH + 0.3, 0, hall);            // roof slab
add(tbox(HX1 - HX0 + 1.6, 0.5, 1, 2), M.stucco, HCX, HH + 0.85, HZ1 + 0.6, hall);              // cornice
const ceil = new THREE.Mesh(new THREE.PlaneGeometry(HX1 - HX0, HZ1 - HZ0), M.ceil); { const uv = ceil.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * (HX1 - HX0) / 4, uv.getY(i) * (HZ1 - HZ0) / 4); }
ceil.rotation.x = Math.PI / 2; ceil.position.set(HCX, HH - 0.01, 0); ceil.castShadow = false; ceil.receiveShadow = true; hall.add(ceil);
hall.traverse((o) => { if (o.isMesh && o.position.y > HH - 0.1) { o.castShadow = false; o.userData.roof = true; } });
plane(HX1 - HX0, HZ1 - HZ0, M.carpet, HCX, 0.04, 0, 5, hall);
// inner skins: wood wainscot + damask
const skin = (len, axis, x, z, nrm) => { const wain = 1.3;
  const a = add(axis === 'x' ? tbox(len, wain, 0.06, 2) : tbox(0.06, wain, len, 2), M.panel, x, wain / 2, z, hall, { cast: false });
  const b = add(axis === 'x' ? tbox(len, HH - wain, 0.04, 2.2) : tbox(0.04, HH - wain, len, 2.2), M.damask, x - (axis === 'z' ? nrm * 0.01 : 0), wain + (HH - wain) / 2, z - (axis === 'x' ? nrm * 0.01 : 0), hall, { cast: false });
  const rail = add(axis === 'x' ? box(len, 0.1, 0.12) : box(0.12, 0.1, len), M.gold, x, wain, z, hall, { cast: false });
  const crown = add(axis === 'x' ? box(len, 0.25, 0.2) : box(0.2, 0.25, len), M.gold, x, HH - 0.12, z, hall, { cast: false }); return [a, b]; };
skin(HX1 - HX0, 'x', HCX, HZ0 + 0.05, -1);
skin(HZ1 - HZ0, 'z', HX0 + 0.05, 0, -1); skin(HZ1 - HZ0, 'z', HX1 - 0.05, 0, 1);
{ const dl = DOOR.x - DW / 2, dr = DOOR.x + DW / 2; skin(dl - HX0, 'x', (HX0 + dl) / 2, HZ1 - 0.05, 1); skin(HX1 - dr, 'x', (dr + HX1) / 2, HZ1 - 0.05, 1); }
// columns
for (const x of [181, 189, 211, 219]) put('greek-marble-column', { y: HH }, x, HZ0 + 0.55, 0, {}, hall);
for (let x = HX0 + 4; x < HX1 - 2; x += 8) if (Math.abs(x - DOOR.x) > 3) put('greek-marble-column', { y: HH }, x, HZ1 - 0.55, 0, {}, hall);
// north wall windows + wall clock (removed on the owner's order)
const wins = [];
for (const x of [185, 196, 204, 215]) { const g = new THREE.Group(); g.position.set(x, 1.5, HZ0 + 0.12); hall.add(g);
  const sky = add(new THREE.PlaneGeometry(1.75, 3.35), glow('#d6ecff', 0.85), 0, 1.65, 0.01, g, { cast: false });
  const w = mint('arched-window', { y: 3.6 }); w.position.z = 0.06; g.add(w); wins.push({ g, sky, w }); }
const clock = put('round-classroom-wall-clock', { x: 1.3 }, 200, HZ0 + 0.2, 0, { y: 3.4 }, hall);
const winLights = [196, 204].map((x) => { const l = new THREE.PointLight('#cfe4ff', 0, 26, 1.4); l.position.set(x, 3.4, HZ0 + 2.5); l.userData.base = 90; scene.add(l); return l; });
// chandeliers + pendant lamps
const lamps = [];
for (const x of [188, 200, 212]) { put('crystal-chandelier', { y: 2.7 }, x, 0, 0, { y: HH - 2.75, cast: false }, hall).userData.hang = true;
  const b = add(new THREE.SphereGeometry(0.42, 16, 10), glow('#ffe7b8', 2.4), x, HH - 1.7, 0, hall, { cast: false }); b.userData.hang = true; lamps.push({ m: b, x, z: 0, base: 2.4, col: '#ffe7b8' }); }
for (let x = 180; x <= 220; x += 8) for (let z = -14; z <= 14; z += 7) { if (Math.abs(z) < 3 && [188, 200, 212].some((c) => Math.abs(c - x) < 5)) continue;
  put('pendant-ceiling-light', { y: 1.5 }, x, z, 0, { y: HH - 1.5, cast: false }, hall).userData.hang = true;
  const b = add(new THREE.CircleGeometry(0.2, 16), glow('#fff0cc', 2.6), x, HH - 1.47, z, hall, { cast: false }); b.rotation.x = Math.PI / 2; b.userData.hang = true; lamps.push({ m: b, x, z, base: 2.6, col: '#fff0cc' }); }
const hallLights = [];
for (const x of [182, 194, 206, 218]) for (const z of [-11, 0, 11]) { const l = new THREE.PointLight('#ffdcae', 0, 24, 1.5); l.position.set(x, HH - 1.4, z); l.userData.base = 70; l.userData.x = x; scene.add(l); hallLights.push(l); }
hallLights.push(...winLights.map((l) => (l.userData.win = true, l)), ...extLights.map((l) => (l.userData.ext = true, l)));
// outside of the hall: columns, palms, lamps by the door
for (const dx of [-2.6, 2.6]) put('greek-marble-column', { y: 5.2 }, DOOR.x + dx, HZ1 + 0.9, 0, {}, hall);
add(box(7.2, 0.45, 1.6), M.stucco, DOOR.x, 5.4, HZ1 + 0.9, hall);
for (const dx of [-6.5, 6.5]) put('potted-kentia-palm', { y: 2.6 }, DOOR.x + dx, HZ1 + 1.4, 0, {}, hall);
for (const x of [HX0 + 6, 196, 206]) put('victorian-street-lamp', { y: 4.6 }, x, HZ1 + 2.5, 0, {}, hall);
for (const x of [HX0 + 4, HX1 + 4]) put('palm-tree', { y: 10 }, x, HZ1 + 8, x);
put('black-stretch-limousine', { z: 8.2 }, 206, HZ1 + 14, Math.PI / 2 + 0.05);
plane(140, 12, M.dirt, HCX, 0.03, HZ1 + 16, 8, world);
// the door: two models back to back on a hinge
const doorPivot = new THREE.Group(); doorPivot.position.set(DOOR.x - DW / 2, 0, HZ1 + WT / 2); hall.add(doorPivot);
{ const o = mint('wooden-double-door', { x: DW }); o.position.set(DW / 2, 0, 0.13); doorPivot.add(o);
  const i = mint('wooden-double-door', { x: DW }); i.rotation.y = Math.PI; i.position.set(DW / 2, 0, -0.13); doorPivot.add(i); }
add(box(DW, 0.05, 1.2), M.gold, DOOR.x, 0.03, HZ1 + 0.3, hall);
const doorLight = new THREE.PointLight('#ffd9a8', 0, 14, 1.5); doorLight.position.set(DOOR.x, 2.6, HZ1 - 1.2); scene.add(doorLight);

// ---- slot machines (built from primitives: mint has no slot machine) ----
const SYMS = ['cherry', 'bell', 'diamond', 'star', 'lemon', 'clover', 'heart', 'bar'];
const drawSym = (g, s, x, y, r) => { g.save(); g.translate(x, y); g.lineWidth = r * 0.12; g.strokeStyle = '#2a1a1a';
  if (s === 'cherry') { g.strokeStyle = '#3f8a2a'; g.beginPath(); g.moveTo(-r * 0.4, 0); g.quadraticCurveTo(0, -r * 0.9, r * 0.3, -r * 0.8); g.moveTo(r * 0.4, r * 0.1); g.quadraticCurveTo(r * 0.2, -r * 0.5, r * 0.3, -r * 0.8); g.stroke();
    for (const dx of [-0.4, 0.4]) { g.fillStyle = '#e0202e'; g.beginPath(); g.arc(dx * r, r * 0.3, r * 0.38, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.7)'; g.beginPath(); g.arc(dx * r - r * 0.12, r * 0.18, r * 0.1, 0, 7); g.fill(); } }
  if (s === 'bell') { g.fillStyle = '#f2b51e'; g.beginPath(); g.moveTo(-r * 0.7, r * 0.5); g.quadraticCurveTo(-r * 0.6, -r * 0.8, 0, -r * 0.8); g.quadraticCurveTo(r * 0.6, -r * 0.8, r * 0.7, r * 0.5); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#c47a10'; g.beginPath(); g.arc(0, r * 0.62, r * 0.16, 0, 7); g.fill(); }
  if (s === 'diamond') { g.fillStyle = '#39c6f0'; g.beginPath(); g.moveTo(0, -r * 0.8); g.lineTo(r * 0.7, -r * 0.1); g.lineTo(0, r * 0.85); g.lineTo(-r * 0.7, -r * 0.1); g.closePath(); g.fill(); g.stroke(); g.fillStyle = 'rgba(255,255,255,.6)'; g.beginPath(); g.moveTo(0, -r * 0.8); g.lineTo(r * 0.25, -r * 0.1); g.lineTo(-r * 0.25, -r * 0.1); g.fill(); }
  if (s === 'star') { g.fillStyle = '#ffd21e'; g.beginPath(); for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? r * 0.38 : r * 0.85; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } g.closePath(); g.fill(); g.stroke(); }
  if (s === 'lemon') { g.fillStyle = '#f4e23a'; g.beginPath(); g.ellipse(0, 0, r * 0.75, r * 0.52, -0.3, 0, 7); g.fill(); g.stroke(); }
  if (s === 'clover') { g.fillStyle = '#2fae4a'; for (const a of [0, 1, 2, 3]) { g.beginPath(); g.arc(Math.cos(a * Math.PI / 2) * r * 0.32, Math.sin(a * Math.PI / 2) * r * 0.32 - r * 0.1, r * 0.3, 0, 7); g.fill(); } }
  if (s === 'heart') { g.fillStyle = '#ff3b6b'; g.beginPath(); g.moveTo(0, r * 0.75); g.bezierCurveTo(-r * 1.1, -r * 0.1, -r * 0.45, -r * 0.95, 0, -r * 0.35); g.bezierCurveTo(r * 0.45, -r * 0.95, r * 1.1, -r * 0.1, 0, r * 0.75); g.fill(); g.stroke(); }
  if (s === 'bar') { g.fillStyle = '#7b4dff'; g.beginPath(); g.ellipse(0, 0, r * 0.62, r * 0.62, 0, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#d9ccff'; g.beginPath(); g.ellipse(0, 0, r * 0.3, r * 0.3, 0, 0, 7); g.fill(); }
  g.restore(); };
// a reel strip: 8 symbols, one column; repeat 3/8 shows 3 at a time
const reelStrip = (seed) => { const [c, g] = cv(128, 1024), r = P.rng(seed); const gr = g.createLinearGradient(0, 0, 128, 0); gr.addColorStop(0, '#d9d4c8'); gr.addColorStop(0.5, '#ffffff'); gr.addColorStop(1, '#d9d4c8'); g.fillStyle = gr; g.fillRect(0, 0, 128, 1024);
  const order = [...SYMS].sort(() => r() - 0.5); order.forEach((s, k) => drawSym(g, s, 64, k * 128 + 64, 46)); const t = P.tex(c, 1, 3 / 8); t.wrapT = THREE.RepeatWrapping; return t; };
const screenT = (seed) => { const [c, g] = cv(384, 320), r = P.rng(seed); g.fillStyle = '#120a16'; g.fillRect(0, 0, 384, 320);
  for (let k = 0; k < 3; k++) { const gr = g.createLinearGradient(0, 0, 0, 320); gr.addColorStop(0, '#9b9488'); gr.addColorStop(0.2, '#ffffff'); gr.addColorStop(0.8, '#ffffff'); gr.addColorStop(1, '#9b9488'); g.fillStyle = gr; g.fillRect(14 + k * 122, 10, 110, 300);
    for (let j = 0; j < 3; j++) drawSym(g, SYMS[Math.floor(r() * SYMS.length)], 69 + k * 122, 60 + j * 100, 38); }
  g.fillStyle = 'rgba(255,40,60,0.85)'; g.fillRect(0, 156, 384, 6); return P.tex(c); };
const topperT = (hue) => { const [c, g] = cv(256, 96); const gr = g.createLinearGradient(0, 0, 0, 96); gr.addColorStop(0, hsl(hue, 90, 62)); gr.addColorStop(1, hsl(hue + 20, 90, 32)); g.fillStyle = gr; g.fillRect(0, 0, 256, 96);
  for (let i = 0; i < 16; i++) { g.fillStyle = '#fff6c8'; g.beginPath(); g.arc(8 + i * 16, 8, 4, 0, 7); g.fill(); g.beginPath(); g.arc(8 + i * 16, 88, 4, 0, 7); g.fill(); }
  drawSym(g, ['star', 'diamond', 'bell', 'heart'][Math.floor(hue / 90) % 4], 128, 48, 30); for (const dx of [-70, 70]) drawSym(g, 'star', 128 + dx, 48, 16); return P.tex(c); };
const VAR = [{ body: '#5a0b18', hue: 300, strip: '#ff3fd0' }, { body: '#0e2a52', hue: 200, strip: '#3fd8ff' }, { body: '#3b1a06', hue: 40, strip: '#ffc23f' }, { body: '#123d1c', hue: 120, strip: '#5fff7a' }];
const slotTemplate = (v, hero) => { const V = VAR[v], g = new THREE.Group(), body = std({ color: V.body, metalness: 0.5, roughness: 0.32 });
  const A = (geo, mat, x, y, z, rx_ = 0) => { const m = add(geo, mat, x, y, z, g); m.rotation.x = rx_; return m; };
  A(box(0.74, 0.95, 0.64), body, 0, 0.475, 0); A(box(0.76, 0.06, 0.66), M.chrome, 0, 0.98, 0);
  A(box(0.74, 0.1, 0.34), M.blackLac, 0, 1.04, 0.2, -0.3);
  for (const [dx, c] of [[-0.22, '#ff4040'], [-0.07, '#ffd040'], [0.08, '#40ff80'], [0.23, '#40c0ff']]) A(new THREE.CylinderGeometry(0.035, 0.035, 0.03, 12), glow(c, 1.8), dx, 1.1, 0.24, -0.3);
  A(box(0.72, 0.9, 0.48), body, 0, 1.52, -0.07); A(box(0.64, 0.6, 0.03), M.chrome, 0, 1.55, 0.18);
  const scr = A(new THREE.PlaneGeometry(0.56, 0.47), new THREE.MeshBasicMaterial({ map: screenT(v * 7 + 3), color: new THREE.Color(1.25, 1.25, 1.25) }), 0, 1.55, 0.197);
  A(box(0.76, 0.34, 0.5), body, 0, 2.14, -0.07); A(new THREE.PlaneGeometry(0.66, 0.26), new THREE.MeshBasicMaterial({ map: topperT(V.hue), color: new THREE.Color(1.6, 1.6, 1.6) }), 0, 2.14, 0.182);
  A(new THREE.CylinderGeometry(0.37, 0.37, 0.5, 24, 1, false, 0, Math.PI), M.chrome, 0, 2.31, -0.07).rotation.set(0, 0, Math.PI / 2);
  for (const s of [-1, 1]) A(box(0.025, 2.0, 0.025), glow(V.strip, 1.9), s * 0.375, 1.3, 0.21);
  A(box(0.5, 0.07, 0.14), M.chrome, 0, 0.64, 0.33); A(new THREE.CylinderGeometry(0.05, 0.05, 0.28, 12), glow('#ffeeaa', 2), 0, 2.62, -0.07);
  const lever = new THREE.Group(); lever.position.set(0.4, 1.32, -0.02); g.add(lever);
  add(new THREE.CylinderGeometry(0.05, 0.05, 0.08, 12), M.chrome, 0, 0, 0, lever).rotation.z = Math.PI / 2;
  add(new THREE.CylinderGeometry(0.018, 0.018, 0.55, 8), M.chrome, 0.04, 0.27, 0, lever); add(new THREE.SphereGeometry(0.06, 14, 10), std({ color: '#d0101e', roughness: 0.2 }), 0.04, 0.56, 0, lever);
  g.userData.lever = lever;
  if (hero) { scr.visible = false; g.userData.reels = [-0.18, 0, 0.18].map((dx, k) => { const t = reelStrip(v * 13 + k * 5 + 1); const m = new THREE.MeshBasicMaterial({ map: t, color: new THREE.Color(1.2, 1.2, 1.2) });
    A(new THREE.PlaneGeometry(0.17, 0.45), m, dx, 1.55, 0.198); return t; }); A(box(0.56, 0.012, 0.01), glow('#ff2840', 2), 0, 1.55, 0.2); }
  return g; };
// crowd slots: instanced per part
const ndInstN = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vN = normalize(normalMatrix*mat3(instanceMatrix)*normal); vec4 mv = modelViewMatrix*instanceMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying vec3 vN; varying float vD; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n*.5+.5, vD); }`, side: THREE.DoubleSide });
const SLOTS = new THREE.Group(); world.add(SLOTS);
{ const spots = [[], [], [], []]; let i = 0;
  for (const [x0, z0, x1, z1, yaw] of MAZE) { const len = Math.hypot(x1 - x0, z1 - z0), n = Math.floor(len / 0.82);
    for (let k = 0; k < n; k++) { const t = (k + 0.5) / n, x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t;
      if (HERO_SLOTS.some((h) => Math.hypot(h.x - x, h.z - z) < 0.5)) continue; spots[i++ % 4].push([x, z, yaw]); } }
  spots.forEach((list, v) => { const T0 = slotTemplate(v, false); T0.updateMatrixWorld(true);
    T0.traverse((o) => { if (!o.isMesh) return; const im = new THREE.InstancedMesh(o.geometry, o.material, list.length); const mm = new THREE.Matrix4(), q = new THREE.Quaternion();
      list.forEach(([x, z, yaw], k) => { q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), yaw); mm.compose(new THREE.Vector3(x, 0, z), q, new THREE.Vector3(1, 1, 1)); im.setMatrixAt(k, mm.clone().multiply(o.matrixWorld)); });
      im.castShadow = o.castShadow; im.receiveShadow = true; im.userData.nd = ndInstN; SLOTS.add(im); }); }); }
const heroes = HERO_SLOTS.map((h, i) => { const g = slotTemplate(h.v ?? i % 4, true); g.position.set(h.x, 0, h.z); g.rotation.y = h.yaw; SLOTS.add(g);
  if (h.stool) { const s = mint('metal-bar-stool', { y: 0.95 }); s.position.set(h.x + Math.sin(h.yaw) * 0.75, 0, h.z + Math.cos(h.yaw) * 0.75); SLOTS.add(s); } return g; });
// a few gaming tables in the open space
for (const [x, z, yaw] of [[186, 15.5, 0.2], [214, 15.5, -0.2]]) { const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = yaw; SLOTS.add(g);
  const top = add(new THREE.CylinderGeometry(1.5, 1.5, 0.12, 40), M.felt, 0, 0.9, 0, g); top.scale.x = 1.5; const rim = add(new THREE.TorusGeometry(1.5, 0.08, 10, 48), M.mahog, 0, 0.96, 0, g); rim.rotation.x = Math.PI / 2; rim.scale.x = 1.5;
  add(new THREE.CylinderGeometry(0.5, 0.7, 0.86, 20), M.mahog, 0, 0.43, 0, g);
  const wheel = add(new THREE.CylinderGeometry(0.42, 0.46, 0.12, 37), std({ color: '#2a1408', roughness: 0.3 }), -0.9, 1.02, 0, g); g.userData.wheel = wheel;
  for (let k = 0; k < 7; k++) { const st = add(new THREE.CylinderGeometry(0.05, 0.05, 0.03 * (3 + k % 4), 16), std({ color: ['#c0202e', '#1d3fb0', '#f2f2f2', '#141414', '#2a9a3a'][k % 5], roughness: 0.4 }), 0.3 + (k % 4) * 0.22, 0.97 + 0.015 * (3 + k % 4), -0.5 + Math.floor(k / 4) * 0.35, g); }
  for (const a of [0.6, 1.6, 2.6, -2.2]) put('leather-armchair', { y: 1.0 }, Math.cos(a) * 2.6, Math.sin(a) * 1.9, -a + Math.PI / 2, {}, g); }
// a lost guest's dice on a table, champagne flutes on the slots tray area
for (const [x, z] of [[187, 15.3], [213.6, 15.1]]) put('champagne-flute', { y: 0.26 }, x, z, 0, { y: 0.96 }, SLOTS);

// ---- the counting room (owner's profit) ----
const ROOM = new THREE.Group(); ROOM.position.set(260, 0, 0); world.add(ROOM);
plane(14, 12, M.carpet, 260, 0.03, 0, 4, world);
add(tbox(14, 6, 0.3, 2.2), M.damask, 0, 3, -5, ROOM); add(tbox(14, 1.3, 0.34, 2), M.panel, 0, 0.65, -4.98, ROOM);
add(tbox(0.3, 6, 12, 2.2), M.damask, -7, 3, 1, ROOM); add(tbox(0.34, 1.3, 12, 2), M.panel, -6.98, 0.65, 1, ROOM);
add(tbox(0.3, 6, 12, 2.2), M.damask, 7, 3, 1, ROOM);
const rc = new THREE.Mesh(new THREE.PlaneGeometry(14, 12), M.ceil); rc.rotation.x = Math.PI / 2; rc.position.set(0, 6, 1); ROOM.add(rc);
add(box(14, 0.2, 0.26), M.gold, 0, 1.3, -4.82, ROOM);
put('steel-combination-safe', { y: 1.9 }, -3.6, -3.9, 0.25, {}, ROOM); put('greek-marble-column', { y: 6 }, -5.5, -4.3, 0, {}, ROOM); put('greek-marble-column', { y: 6 }, 5.5, -4.3, 0, {}, ROOM);
put('crystal-chandelier', { y: 2 }, 0, -0.5, 0, { y: 4, cast: false }, ROOM); add(new THREE.SphereGeometry(0.3, 14, 10), glow('#ffe7b8', 2.4), 260, 4.7, -0.5, world, { cast: false });
put('potted-kentia-palm', { y: 2.4 }, 4.6, -3.8, 0, {}, ROOM);
const desk = add(box(3.4, 0.1, 1.5), M.mahog, 0.6, 0.77, -1.6, ROOM); add(box(3.2, 0.72, 1.3), M.mahog, 0.6, 0.36, -1.6, ROOM); add(box(3.42, 0.04, 1.52), M.gold, 0.6, 0.82, -1.6, ROOM);
const cashStacks = [];
{ let k = 0; for (let layer = 0; layer < 3; layer++) for (let i = 0; i < 5 - layer; i++) for (let j = 0; j < 2; j++) {
  const o = mint('stack-of-cash-banknotes', { x: 0.42 }); o.position.set(0.6 - (4 - layer) * 0.21 + i * 0.42 + 0.0, 0.84 + layer * 0.085, -1.75 + j * 0.24); ROOM.add(o); cashStacks.push({ o, k: k++ }); } }
for (let i = 0; i < 10; i++) { const o = mint('stack-of-cash-banknotes', { x: 0.42 }); o.position.set(-2.2 + (i % 5) * 0.45, (Math.floor(i / 5)) * 0.08, -0.4 - (i % 2) * 0.3); o.rotation.y = i * 0.7; ROOM.add(o); cashStacks.push({ o, k: 28 + i, floor: true }); }
const coins = []; for (let i = 0; i < 46; i++) { const o = mint('gold-coin', { x: 0.13 }, { cast: false }); world.add(o); coins.push(o); }
const roomLights = [[257, 3.6, 1.5], [263, 3.6, 1.5]].map(([x, y, z]) => { const l = new THREE.PointLight('#ffd9a8', 0, 16, 1.5); l.position.set(x, y, z); l.userData.base = 45; l.userData.room = true; scene.add(l); return l; });
hallLights.push(...roomLights);
const hourglass = new THREE.Group(); world.add(hourglass); { const hg = mint('sand-hourglass', { y: 0.5 }, { cast: false }); hg.position.y = -0.25; hourglass.add(hg); }
const sideT = new THREE.Group(); world.add(sideT); add(new THREE.CylinderGeometry(0.34, 0.34, 0.05, 28), M.gold, 0, 0.98, 0, sideT); add(new THREE.CylinderGeometry(0.05, 0.05, 0.96, 12), M.chrome, 0, 0.48, 0, sideT); add(new THREE.CylinderGeometry(0.24, 0.26, 0.04, 20), M.chrome, 0, 0.02, 0, sideT);
const wallet = mint('brown-leather-wallet', { x: 0.16 }); world.add(wallet);

function worldState(W, f) {
  { const cut = !!W.cutaway; hall.traverse((o) => { if (o.userData.roof || o.userData.hang) o.visible = !cut; }); }
  BUILD.visible = !!W.build;
  SLOTS.visible = !!W.furnished;
  wins.forEach((w, i) => { const t = W.win ? W.win[i] : 0; const s = Math.max(0.001, 1 - t); w.w.scale.set(1 + 0.25 * Math.sin(Math.min(1, t) * Math.PI), s, 1); w.w.position.y = (1 - s) * 1.8; w.g.visible = t < 1; w.sky.material.color.set('#d6ecff').multiplyScalar(0.85 * (1 - t)); w.sky.scale.y = s; w.sky.position.y = 1.65 * s + (1 - s) * 1.8; });
  { const t = W.clock || 0; clock.position.set(200 + t * 0.6, 3.4 - 9 * t * t, HZ0 + 0.2 + t * 1.6); clock.rotation.set(-t * 2.2, 0, t * 3); clock.visible = t < 1; }
  doorPivot.rotation.y = -(W.door || 0) * 1.7; doorLight.intensity = (W.doorLight ?? (W.door || 0)) * 60;
  lamps.forEach((l, i) => { const on = W.lampOn ? W.lampOn(l.x, l.z) : 1; l.m.material.color.set(l.col).multiplyScalar(l.base * (0.06 + 0.94 * on)); });
  hallLights.forEach((l) => { if (l.userData.ext || l.userData.win || l.userData.room) return; l.intensity *= W.lampOn ? W.lampOn(l.position.x, l.position.z) : 1; });
  winLights.forEach((l, i) => { l.intensity *= Math.max(0, 1 - (W.win ? W.win[1 + i] || 0 : 0)); });
  world.traverse((o) => { if (o.userData.lamp) o.material.color.set('#ffd9a0').multiplyScalar(0.25 + 2 * (curL.night || 0)); });
  cashStacks.forEach(({ o, k }) => { const t = W.cash == null ? 1 : Math.max(0, Math.min(1, W.cash * 40 - k)); o.visible = t > 0.01; o.scale.set(1, Math.max(0.01, t), 1); });
  coins.forEach((o, i) => { const c = W.coins ? W.coins(i) : null; o.visible = !!c; if (c) { o.position.set(...c.pos); o.rotation.set(c.rx, c.ry, 0); } });
  heroes.forEach((h, i) => { const s = W.spin ? W.spin(i) : null; if (h.userData.reels) h.userData.reels.forEach((t, k) => { t.offset.y = s ? s[k] : 0.06 * k; });
    h.userData.lever.rotation.x = W.lever ? W.lever(i) : 0; });
  SLOTS.traverse((o) => { if (o.userData.wheel) o.userData.wheel.rotation.y = f * 0.12; });
  hourglass.visible = sideT.visible = !!W.glass; if (W.glass) { hourglass.position.set(...W.glass.pos); hourglass.rotation.set(0, W.glass.yaw || 0, W.glass.roll); hourglass.position.y += 0.27; sideT.position.set(W.glass.pos[0], 0, W.glass.pos[2]); }
  wallet.visible = !!W.wallet; if (W.wallet) { wallet.position.set(...W.wallet.pos); wallet.rotation.set(...W.wallet.rot); }
}
// ---------- cards ----------
const CK = Math.min(2, Math.max(1, SC * 1.35)), CW = Math.round(1500 * CK), CH = Math.round(2500 * CK), CM = 2.25;
const cardGeo = new THREE.PlaneGeometry(CM * 0.6, CM); cardGeo.translate(0, CM / 2 - CM * 0.025, 0);
const blobTex = P.tex(P.radial('20,14,30', 0.6));
class Card {
  constructor() {
    [this.c, this.g] = cv(CW, CH);
    this.t = new THREE.CanvasTexture(this.c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 4;
    this.mat = new THREE.MeshBasicMaterial({ map: this.t, transparent: true, alphaTest: 0.02, side: THREE.DoubleSide, fog: true });
    this.mesh = new THREE.Mesh(cardGeo, this.mat); this.mesh.userData.nd = cardNd(this.t); this.mesh.castShadow = true;
    this.mesh.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: this.t, alphaTest: 0.5 });
    this.blob = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: blobTex, transparent: true, depthWrite: false, fog: true }));
    this.blob.rotation.x = -Math.PI / 2; this.blob.userData.ndSkip = true; this.blob.renderOrder = 1;
    scene.add(this.mesh); scene.add(this.blob); this.key = ''; this.mesh.visible = this.blob.visible = false;
  }
  draw(key, fn) {
    if (key === this.key) return; this.key = key;
    const g = this.g; g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, CW, CH); g.setTransform(CW / 600, 0, 0, CH / 1000, 0, 0);
    const p = new T.Pen(g); fn(p); this.t.needsUpdate = true;
  }
}
const cards = []; const getCard = (i) => cards[i] || (cards[i] = new Card());

// ---------- render targets & post ----------
const rtColor = new THREE.WebGLRenderTarget(W, H, { samples: 4, type: THREE.HalfFloatType });
const rtNd = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const rtInk = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType });
const fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), fsGeo = new THREE.PlaneGeometry(2, 2);
const fs = (mat) => { const s = new THREE.Scene(); s.add(new THREE.Mesh(fsGeo, mat)); return s; };
const inkU = { col: { value: rtColor.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, px: { value: 1.6 }, fogCol: { value: new THREE.Color() },
  sat: { value: 1.08 }, lift: { value: new THREE.Color(0, 0, 0) }, gain: { value: new THREE.Color(1, 1, 1) }, vig: { value: 0.22 }, flash: { value: 0 },
  real: { value: REAL ? 1 : 0 }, expo: { value: 1 }, tanH: { value: 0.36 }, aspect: { value: W / H }, aoI: { value: 0.6 }, rimCol: { value: new THREE.Color(1, 1, 1) }, rimI: { value: 0.28 }, bloomI: { value: 0.35 }, grade: { value: 1 } };
const inkScene = fs(new THREE.ShaderMaterial({ uniforms: inkU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D col, nd; uniform vec2 res; uniform float real, expo, px, sat, vig, flash, tanH, aspect, aoI, rimI, bloomI, grade; uniform vec3 fogCol, lift, gain, rimCol; varying vec2 vUv;
  float edgeAt(vec2 uv, float r){
    vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01) return 0.; float d = c.a; vec3 n = c.rgb*2.-1.;
    float e = 0.; float rr = r * clamp(7./d, .62, 1.25);
    for (int i=0;i<16;i++){ float a = float(i)*.785398 + (i>7 ? .39 : 0.); float k = i>7 ? .5 : 1.;
      vec2 o = vec2(cos(a), sin(a))*rr*k/res; vec4 s = texture2D(nd, uv+o);
      float ds = s.a; bool card = dot(s.rgb,s.rgb) < .01;
      if (card && ds > 0.) continue;
      if (card) ds = 1e4;
      vec3 ns = s.rgb*2.-1.;
      e = max(e, smoothstep(.006, .02, (ds - d)/d));
      if (!card && abs(ds-d)/d < .06) e = max(e, smoothstep(.88, .72, dot(n, ns)) * .9);
    }
    return e * (1. - smoothstep(140., 520., d)*.8);
  }
  bool isTuft(vec4 c){ return c.g > .999 && abs(c.r-.5) < .002 && abs(c.b-.5) < .002; } // grass tufts: no AO
  vec3 vpos(vec2 uv, float d){ return vec3((uv*2.-1.)*vec2(tanH*aspect, tanH)*d, -d); }
  // screen-space ambient occlusion (normal-oriented, ~0.7 m world radius)
  float aoAt(vec2 uv){
    vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01 || isTuft(c)) return 0.;
    float d = c.a; if (d > 160.) return 0.;
    vec3 n = normalize(c.rgb*2.-1.); vec3 P = vpos(uv, d);
    float R = .7, rpx = R / (2.*tanH*d) * res.y; rpx = clamp(rpx, 3., res.y*.06);
    float occ = 0.; float ang = fract(sin(dot(uv*res, vec2(12.9898,78.233)))*43758.5453)*6.2832;
    for (int i=0;i<14;i++){ float t = (float(i)+.5)/14.; float a = ang + float(i)*2.3999;
      vec2 suv = uv + vec2(cos(a), sin(a))*rpx*t/res;
      vec4 s = texture2D(nd, suv); if (dot(s.rgb,s.rgb) < .01 || s.a <= 0. || isTuft(s)) continue;
      vec3 v = vpos(suv, s.a) - P; float l = length(v);
      occ += max(0., dot(n, v/l) - .12) * (1. - smoothstep(R*.5, R*1.6, l)); }
    return clamp(occ/14.*1.6, 0., 1.) * (1. - smoothstep(60., 160., d));
  }
  // rim light only on true silhouettes: something much farther (or sky) right behind the edge
  float rimAt(vec2 uv){ vec4 c = texture2D(nd, uv); if (dot(c.rgb,c.rgb) < .01 || c.a > 200.) return 0.;
    vec3 n = normalize(c.rgb*2.-1.); vec2 dir = length(n.xy) > .05 ? normalize(n.xy) : vec2(0., 1.);
    float sil = 0.;
    for (int i=1;i<=3;i++){ vec4 s = texture2D(nd, uv + dir*px*1.6*float(i)/res);
      bool sky = dot(s.rgb,s.rgb) < .01 && s.a <= 0.; if (sky || (dot(s.rgb,s.rgb) >= .01 && s.a > c.a*1.25 + .5)) sil = max(sil, 1. - float(i-1)*.3); }
    return sil * pow(1. - clamp(n.z, 0., 1.), 1.5) * (1. - smoothstep(60., 200., c.a)); }
  vec3 bloomAt(vec2 uv){ vec3 b = vec3(0.); float r = px*9.;
    for (int i=0;i<16;i++){ float a = float(i)*2.3999, t = sqrt((float(i)+.5)/16.);
      vec3 s = texture2D(col, uv + vec2(cos(a), sin(a))*r*t/res).rgb; b += max(s - .96, 0.); }
    return b/16.; }
  void main(){
    vec3 c = texture2D(col, vUv).rgb;
    vec4 nd0 = texture2D(nd, vUv); bool wpx = dot(nd0.rgb, nd0.rgb) >= .01;
    if (real > 0. && wpx) { vec3 x = c * expo; c = clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14), 0., 1.); } // ACES filmic
    c *= 1. - aoI * aoAt(vUv);
    c += rimCol * rimI * rimAt(vUv) * (.4 + .6*dot(c, vec3(.333)));
    c += bloomI * bloomAt(vUv) * 2.;
    float e = real > 0. ? 0. : edgeAt(vUv, px);
    c = mix(c, vec3(.012,.01,.014), e);
    float l = dot(c, vec3(.299,.587,.114)); c = mix(vec3(l), c, sat);
    c = c*gain + lift;
    if (grade > 0.) { // gentle filmic S-curve + split toning (cool shadows, warm highlights)
      vec3 sc = c*c*(3.-2.*c); c = mix(c, sc, .14*grade);
      float lw = dot(c, vec3(.299,.587,.114));
      c += grade * lw*lw*vec3(.018,.007,-.012);
      c = mix(vec3(lw), c, 1. + .06*grade); }
    vec2 q = vUv-.5; c *= 1. - vig*dot(q*vec2(1.,.75), q*vec2(1.,.75))*2.2;
    c = mix(c, vec3(1.), flash);
    gl_FragColor = vec4(c,1.); }` }));
const dofU = { src: { value: rtInk.texture }, nd: { value: rtNd.texture }, res: { value: new THREE.Vector2(W, H) }, focus: { value: 5 }, cinf: { value: 0 }, near: { value: 1 } };
const dofScene = fs(new THREE.ShaderMaterial({ uniforms: dofU, vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
  fragmentShader: `uniform sampler2D src, nd; uniform vec2 res; uniform float focus, cinf, near; varying vec2 vUv;
  float coc(vec2 uv){ float d = texture2D(nd, uv).a; if (d <= 0.) d = 2000.; float k = 1. - focus/d; return k > 0. ? cinf*k : min(-k*cinf*near, cinf*1.4); }
  void main(){
    float c0 = coc(vUv);
    if (cinf < .5 || c0 < .6) { gl_FragColor = linearToOutputTexel(vec4(texture2D(src, vUv).rgb, 1.)); return; }
    vec3 acc = vec3(0.); float wsum = 0.;
    for (int i=0;i<48;i++){ float fi = float(i); float r = sqrt((fi+.5)/48.); float a = fi*2.39996;
      vec2 o = vec2(cos(a), sin(a))*r*c0/res; float cs = coc(vUv+o);
      float w = smoothstep(r*c0-1.5, r*c0+.5, cs + .5);
      acc += texture2D(src, vUv+o).rgb*w; wsum += w; }
    gl_FragColor = linearToOutputTexel(vec4(acc/max(wsum,1e-3), 1.)); }` }));
dofScene.children[0].material.toneMapped = false;

// ---------- per-frame state ----------
const tmpV = new THREE.Vector3();
let curL = {};
function applyLight(L) {
  hemi.color.set(L.sky); hemi.groundColor.set(L.ground); hemi.intensity = L.hemi * (REAL ? 0.35 : 1);
  if (REAL) sky.material = REALSKY[L.night ? 'night' : L.el <= 13 ? 'dawn' : L.el <= 25 ? 'golden' : 'day'];
  if (REAL) { const envI = L.env ?? (L.night ? 0.08 : 0.6); scene.traverse((o) => { if (o.material && o.material.isMeshStandardMaterial) o.material.envMapIntensity = envI; }); }
  sun.color.set(L.sun); sun.intensity = L.sunI;
  scene.fog.color.set(L.fog); scene.fog.near = L.fogNear; scene.fog.far = L.fogFar;
  skyU.top.value.set(L.skyTop); skyU.hor.value.set(L.skyHor); skyU.sunCol.value.set(L.sunDisc || '#000'); skyU.sunSize.value = L.sunSize || 0;
  inkU.sat.value = L.sat; inkU.gain.value.set(L.gain || '#ffffff'); inkU.lift.value.set(L.lift || '#000000');
  curL = L; hallLights.forEach((l) => { const u = l.userData; l.intensity = (u.ext ? (L.night || 0) : u.win ? (L.win || 0) : u.room ? (L.room || 0) : (L.hall || 0)) * u.base; });
}
function placeSun(L, focus) {
  const az = rx(L.az), el = rx(L.el); tmpV.set(Math.cos(el) * Math.cos(az), Math.sin(el), Math.cos(el) * Math.sin(az));
  skyU.sunDir.value.copy(tmpV);
  sun.position.copy(focus).addScaledVector(tmpV, 120); sun.target.position.copy(focus);
  const ext = L.shadowExt || 30, sc = sun.shadow.camera; sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = 300; sc.updateProjectionMatrix();
}

function drawActors(list, cam) {
  cards.forEach((c) => { c.mesh.visible = c.blob.visible = false; });
  list.forEach((a, i) => {
    const c = getCard(i);
    c.draw(a.key, a.draw);
    c.mesh.visible = true; c.mesh.position.set(a.x, a.y, a.z);
    const s = a.s || 1; c.mesh.scale.set(s * (a.flip ? -1 : 1), s, s);
    c.mesh.rotation.order = 'YXZ'; c.mesh.rotation.set(-(a.pitch || 0), Math.atan2(cam.position.x - a.x, cam.position.z - a.z) + (a.yaw || 0), a.roll || 0);
    c.mat.color.set(a.tint || '#ffffff'); c.mat.opacity = a.alpha ?? 1;
    c.mesh.castShadow = a.shadow !== false;
    c.mesh.renderOrder = a.order || 2;
    if (a.blob !== false) { c.blob.visible = true; c.blob.position.set(a.x, (a.ground ?? a.y) + 0.03, a.z); c.blob.scale.set(0.95 * s, 0.6 * s, 1); }
  });
}

const swapForNd = (on) => {
  scene.traverse((o) => {
    if (!o.isMesh) return;
    if (on) {
      o.userData.mat0 = o.material;
      if (o.userData.ndSkip) { o.userData.vis0 = o.visible; o.visible = false; return; }
      if (o === sky || o.userData.sky) { o.userData.vis0 = o.visible; o.visible = false; return; }
      o.material = o.userData.nd || ndMat;
    } else {
      o.material = o.userData.mat0; if (o.userData.vis0 !== undefined) { o.visible = o.userData.vis0; delete o.userData.vis0; }
    }
  });
};

window.renderFrame = (f) => {
  const S = shotAt(f), L = lightFor(S, f), C = camAt(f);
  applyLight(L);
  camera.position.set(...C.pos); camera.up.set(0, 1, 0); camera.lookAt(...C.look); camera.rotateZ(rx(C.roll || 0));
  camera.fov = C.fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  const W_ = worldAt(f); worldState(W_, f);
  placeSun(L, new THREE.Vector3(...(C.shadowAt || C.look)));
  drawActors([...actorsAt(f, T), ...fxAt(f, T)], camera);
  sky.position.copy(camera.position);
  renderer.setRenderTarget(rtColor); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(scene, camera);
  const fog = scene.fog; scene.fog = null; const sm = renderer.shadowMap.enabled; renderer.shadowMap.enabled = false; renderer.shadowMap.autoUpdate = false;
  swapForNd(true); renderer.setRenderTarget(rtNd); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(scene, camera); swapForNd(false);
  scene.fog = fog; renderer.shadowMap.enabled = sm; renderer.shadowMap.autoUpdate = true;
  const D = dofAt(f);
  inkU.tanH.value = Math.tan(camera.fov * Math.PI / 360); inkU.rimCol.value.set(L.sun || '#ffffff'); inkU.aoI.value = L.ao ?? 0.4; inkU.rimI.value = REAL ? 0. : (L.rim ?? 0.22); inkU.expo.value = L.expo ?? 1.15; inkU.bloomI.value = L.bloom ?? 0.15;
  inkU.px.value = 2.5 * PXK; inkU.flash.value = C.flash || 0; inkU.vig.value = L.vig ?? 0.22;
  renderer.setRenderTarget(rtInk); renderer.render(inkScene, fsCam);
  dofU.focus.value = D.focus; dofU.cinf.value = D.cinf * 0.4 * PXK; dofU.near.value = D.near ?? 0.12;
  renderer.setRenderTarget(null); renderer.render(dofScene, fsCam);
  return true;
};
window.TOTAL = TOTAL;
const OS = (() => { const m = location.hash.match(/o([0-9.]+)/); return m ? +m[1] : SC; })();
window.grab = (q) => { if (Math.abs(OS - SC) < 1e-6) return canvas.toDataURL('image/jpeg', q);
  const o = document.createElement('canvas'); o.width = Math.round(2160 * OS); o.height = Math.round(3840 * OS);
  const g = o.getContext('2d'); g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; g.drawImage(canvas, 0, 0, o.width, o.height);
  return o.toDataURL('image/jpeg', q); };
window.ready = true;
