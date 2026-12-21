import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { RGBELoader } from './lib/jsm/RGBELoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt } from './story.js';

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
// indoor lamps (hall, office, classroom), scaled by L.lamps
const nightLights = [];
for (const [x, y, z, r] of [[-14, 7, -4, 16], [-4, 7, -4, 16], [6, 7, -4, 16], [16, 7, -4, 16], [-14, 7, 6, 16], [-4, 7, 6, 16], [6, 7, 6, 16], [16, 7, 6, 16], [80, 2.7, -0.5, 9], [80, 2.7, 3.2, 9], [-80, 3.3, -2, 10], [-80, 3.3, 3, 10]]) { const l = new THREE.PointLight('#ffe8c8', 0, r, 1.4); l.position.set(x, y, z); scene.add(l); nightLights.push(l); }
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

// ================= WORLD for "Qopqoqdagi teshik" (the hole in the pen cap) =================
// Areas: factory hall (0,0,0) · boss office (80,0,0) · classroom (-80,0,0) · giant tabletop (200,0,0) · playground (0,0,110)
const TL2 = new THREE.TextureLoader();
const ldT = async (f, srgb) => { const t = await TL2.loadAsync('real/' + f); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
const pbr = async (name, opts = {}) => { const [d, n] = await Promise.all([ldT(name + '_diff.jpg', 1), ldT(name + '_nor.jpg')]); return new THREE.MeshStandardMaterial({ map: d, normalMap: n, roughness: 0.85, ...opts }); };
M.conc = await pbr('conc', { roughness: 0.78 }); M.wood = await pbr('wood', { roughness: 0.55 }); M.plaster = await pbr('plaster', { roughness: 0.9 });
M.brick = await pbr('brick', { roughness: 0.92 });
M.plasterB = M.plaster.clone(); M.plasterB.color = new THREE.Color('#dfe8ee');
M.plasterY = M.plaster.clone(); M.plasterY.color = new THREE.Color('#f3e6c8');
M.ceil = new THREE.MeshStandardMaterial({ color: '#e9e6e0', roughness: 0.95 });
M.steelR = new THREE.MeshStandardMaterial({ color: '#5d646c', roughness: 0.45, metalness: 0.7 });
M.yellowS = new THREE.MeshStandardMaterial({ color: '#e3b21c', roughness: 0.5, metalness: 0.2 });
M.binM = new THREE.MeshStandardMaterial({ color: '#3d6fa8', roughness: 0.5, metalness: 0.35 });
M.glassW = new THREE.MeshStandardMaterial({ color: '#cfe6ff', roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.18, depthWrite: false });
M.board = new THREE.MeshStandardMaterial({ color: '#2f4a3a', roughness: 0.9 });
M.lampOn = new THREE.MeshBasicMaterial({ color: '#fff6e0' });
M.paint = new THREE.MeshStandardMaterial({ color: '#f1c232', roughness: 0.6 });

plane(2400, 2400, M.grass, 0, 0, 0, 6, world);

// ---------- pen cap + pen geometry (real millimetres, own design) ----------
const capProfile = (hole) => { const p = [];
  const out = [[5.7, 0], [5.6, 3], [5.35, 20], [5.0, 40], [4.55, 50], [3.9, 54.5], [2.8, 57], [1.6, 58]];
  if (hole) { out.push([1.45, 58], [1.4, 57.2], [1.4, 55.6]); } else out.push([0.0, 58.05]);
  p.push(...out);
  const inn = hole ? [[2.6, 55.2], [3.6, 52], [4.1, 44], [4.45, 20], [4.6, 2], [4.75, 0]] : [[0.0, 55.4], [2.6, 55.2], [3.6, 52], [4.1, 44], [4.45, 20], [4.6, 2], [4.75, 0]];
  p.push(...inn, [5.7, 0]);
  return p.map(([r, y]) => new THREE.Vector2(r, y)); };
const capGeo = (hole, seg = 40) => { const g = new THREE.LatheGeometry(capProfile(hole), seg); g.computeVertexNormals(); return g; };
const clipGeo = (() => { // the pocket clip: a bent strip down one side
  const s = new THREE.Shape(); s.moveTo(-1.6, 0); s.lineTo(1.6, 0); s.lineTo(1.6, 36); s.quadraticCurveTo(1.6, 39, 0, 39); s.quadraticCurveTo(-1.6, 39, -1.6, 36); s.lineTo(-1.6, 0);
  const g = new THREE.ExtrudeGeometry(s, { depth: 1.1, bevelEnabled: true, bevelThickness: 0.35, bevelSize: 0.35, bevelSegments: 2 }); g.translate(0, 0, -0.55); return g; })();
const capMat = new THREE.MeshPhysicalMaterial({ color: '#1f4fd6', roughness: 0.32, metalness: 0.0, clearcoat: 0.7, clearcoatRoughness: 0.12 });
const capInstMat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.32, metalness: 0.0 });
const holeMat = new THREE.MeshStandardMaterial({ color: '#06070d', roughness: 1 });
/** pen cap group, tip pointing +y, open end at y=0; scale = metres per mm */
const makeCap = (hole, scale, seg = 40) => { const g = new THREE.Group();
  const body = add(capGeo(hole, seg), capMat, 0, 0, 0, g); body.material.side = THREE.DoubleSide;
  const clip = add(clipGeo, capMat, 0, 17, 5.9, g); clip.rotation.x = -0.03;
  add(new THREE.CylinderGeometry(1.6, 1.6, 1.2, 16), capMat, 0, 56, 5.0, g).rotation.x = Math.PI / 2; // clip root
  if (hole) { const h = add(new THREE.CylinderGeometry(1.38, 1.38, 2.0, 20), holeMat, 0, 56.9, 0, g, { cast: false }); }
  g.scale.setScalar(scale); return g; };
const penMat = new THREE.MeshStandardMaterial({ color: '#d8e6ff', roughness: 0.08, metalness: 0.1, transparent: true, opacity: 0.6, depthWrite: false });
const inkMat = new THREE.MeshStandardMaterial({ color: '#1b3aa8', roughness: 0.4 });
const tubeMat = new THREE.MeshStandardMaterial({ color: '#f2f2f2', roughness: 0.35, transparent: true, opacity: 0.85 });
const brassM = new THREE.MeshStandardMaterial({ color: '#c9b07a', roughness: 0.25, metalness: 0.9 });
/** classic stick pen, axis +y, writing tip at y=0, length ~150 mm */
const makePen = (scale) => { const g = new THREE.Group();
  const bar = add(new THREE.CylinderGeometry(3.9, 3.9, 132, 6, 1, false), penMat, 0, 14 + 66, 0, g, { cast: true }); bar.renderOrder = 3;
  add(new THREE.CylinderGeometry(1.35, 1.35, 125, 16), tubeMat, 0, 16 + 62, 0, g);
  add(new THREE.CylinderGeometry(1.0, 1.0, 92, 12), inkMat, 0, 16 + 78, 0, g);
  add(new THREE.CylinderGeometry(3.9, 1.6, 14, 6), penMat, 0, 7 + 0.5, 0, g).renderOrder = 3;
  add(new THREE.CylinderGeometry(1.3, 0.55, 6, 16), brassM, 0, 3, 0, g);
  add(new THREE.SphereGeometry(0.55, 12, 8), brassM, 0, 0.2, 0, g);
  add(new THREE.CylinderGeometry(3.3, 3.5, 6, 20), capMat, 0, 148, 0, g); // end plug
  g.scale.setScalar(scale); return g; };

// ---------- helpers: rooms ----------
const wallBox = (w, h, d, mat, x, y, z, t = 3, parent = world) => add(tbox(w, h, d, t), mat, x, y, z, parent);
/** room with walls (gaps for windows on the listed sides), floor and a non-shadowing ceiling */
const room = (x0, x1, z0, z1, h, wall, floor, o = {}) => {
  const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, W = x1 - x0, D = z1 - z0, T = 0.3;
  plane(W, D, floor, cx, 0.03, cz, o.ft || 3, world);
  const side = (axis, at, a0, a1, win) => { // one wall along x (axis 'x') or along z
    const L = a1 - a0, mid = (a0 + a1) / 2;
    const seg = (b0, b1, y0, y1) => { const l = b1 - b0, m = (b0 + b1) / 2, hh = y1 - y0; return axis === 'x' ? wallBox(l, hh, T, wall, m, y0 + hh / 2, at, o.wt || 3) : wallBox(T, hh, l, wall, at, y0 + hh / 2, m, o.wt || 3); };
    if (!win) return seg(a0, a1, 0, h);
    const [wy0, wy1, step, gap] = win; seg(a0, a1, 0, wy0); seg(a0, a1, wy1, h);
    let b = a0; while (b < a1 - 0.01) { const e = Math.min(a1, b + step - gap); seg(b, e, wy0, wy1); b = e + gap; }
  };
  side('x', z0, x0 - T / 2, x1 + T / 2, o.wz0); if (!o.openZ1) side('x', z1, x0 - T / 2, x1 + T / 2, o.wz1);
  side('z', x0, z0, z1, o.wx0); side('z', x1, z0, z1, o.wx1);
  if (o.ceil !== false) { const c = add(new THREE.PlaneGeometry(W, D), o.ceilMat || M.ceil, cx, h, cz, world, { cast: false }); c.rotation.x = Math.PI / 2; }
};
const put = (n, fit, x, z, yaw = 0, opts = {}, parent = world) => { const o = mint(n, fit, opts); o.position.set(x, opts.y || 0, z); o.rotation.y = yaw; parent.add(o); return o; };
const ndInstN = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ vN = normalize(normalMatrix*mat3(instanceMatrix)*normal); vec4 mv = modelViewMatrix*instanceMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying vec3 vN; varying float vD; void main(){ vec3 n = normalize(vN); if(!gl_FrontFacing) n = -n; gl_FragColor = vec4(n*.5+.5, vD); }`, side: THREE.DoubleSide });
const dm = new THREE.Object3D();

// ================= 1. FACTORY HALL (x -22..22, z -16..16, h 10) =================
room(-22, 22, -16, 22, 10, M.brick, M.conc, { ft: 4, wt: 2.2, wz0: [3.6, 7.2, 4, 2.6], wx0: [3.6, 7.2, 4, 2.6], wx1: [3.6, 7.2, 4, 2.6], wz1: [3.6, 7.2, 4, 2.6], ceilMat: M.ceil });
// roof trusses (cast long striped shadows)
for (let x = -20; x <= 20; x += 4) { wallBox(0.35, 0.5, 38, M.steelR, x, 9.4, 3); for (const z of [-12, -4, 4, 12, 19]) { const d = add(box(0.15, 1.6, 0.15), M.steelR, x, 8.6, z, world); d.rotation.x = 0.5; } }
for (const z of [-12, -4, 4, 12, 19]) wallBox(44, 0.25, 0.25, M.steelR, 0, 8.0, z);
// yellow floor lines
for (const z of [-6.2, 6.2]) plane(40, 0.14, M.paint, 0, 0.02, z, 1, world);
// window glass in the window bands
for (const [w, d, x, z] of [[44, 0.05, 0, -16], [44, 0.05, 0, 22]]) add(box(w, 3.6, d), M.glassW, x, 5.4, z, world, { cast: false }).userData.ndSkip = true;
for (const x of [-22, 22]) add(box(0.05, 3.6, 38), M.glassW, x, 5.4, 3, world, { cast: false }).userData.ndSkip = true;
// conveyor lines along x
const BELTS = [-2.6, 2.6], belts = [];
let beltTop = 1;
for (const z of BELTS) for (let x = -18; x <= 10; x += 4.0) { const b = put('conveyor-belt', { x: 4.05 }, x, z, 0); beltTop = b.userData.size.y; belts.push(b); }
// caps riding on the belts (instanced, own cap design)
const CAPS_S = 0.0026; // ~15 cm caps on the line (stylised scale so they read)
const capInstGeo = (() => { const g = capGeo(true, 14); g.scale(CAPS_S, CAPS_S, CAPS_S); return g; })();
const beltCaps = BELTS.map((z, bi) => { const n = 90, im = new THREE.InstancedMesh(capInstGeo, capInstMat, n); im.castShadow = true; im.receiveShadow = true; im.userData.nd = ndInstN; im.frustumCulled = false; world.add(im); return { im, z, n, bi }; });
const CAPCOL = ['#1f4fd6', '#d62a2a', '#1b1b1f', '#1f9a4a'];
beltCaps.forEach(({ im, n }) => { for (let i = 0; i < n; i++) im.setColorAt(i, new THREE.Color(CAPCOL[(i * 7) % 4 === 0 ? 1 : (i * 5) % 9 === 0 ? 2 : 0])); });
// bins piled with caps at the end of the lines
const binCaps = []; { const R = P.rng(31);
  for (const [bx, bz] of [[15.5, -2.6], [15.5, 2.6], [19, 0], [19, -6.5], [19, 6.5]]) {
    const w = 3.0, h = 1.3; for (const [dx, dz, sx, sz] of [[0, -w / 2, w, 0.08], [0, w / 2, w, 0.08], [-w / 2, 0, 0.08, w], [w / 2, 0, 0.08, w]]) add(box(sx, h, sz), M.binM, bx + dx, h / 2, bz + dz, world);
    const n = 700, im = new THREE.InstancedMesh(capInstGeo, capInstMat, n); im.castShadow = false; im.receiveShadow = true; im.userData.nd = ndInstN;
    for (let i = 0; i < n; i++) { const u = (R() - 0.5) * (w - 0.25), v = (R() - 0.5) * (w - 0.25), r = Math.hypot(u, v) / (w * 0.7);
      dm.position.set(bx + u, h - 0.1 + (1 - r) * 0.55 * R() + 0.06, bz + v); dm.rotation.set(R() * 6, R() * 6, R() * 6); dm.scale.setScalar(1); dm.updateMatrix(); im.setMatrixAt(i, dm.matrix);
      im.setColorAt(i, new THREE.Color(CAPCOL[i % 11 === 0 ? 1 : i % 13 === 0 ? 2 : 0])); }
    world.add(im); binCaps.push(im); } }
// robot arms and machines
const arms = [];
for (const [x, z, yaw] of [[-12, -5.6, 0], [-4, 5.6, Math.PI], [4, -5.6, 0.2], [-14, 5.6, Math.PI]]) arms.push(put('industrial-robot-arm', { y: 2.6 }, x, z, yaw));
for (const [x, n, s] of [[-17, 'cnc-milling-machine', { y: 2.2 }], [-11, 'metal-lathe-machine', { x: 3.4 }], [-5, 'cnc-milling-machine', { y: 2.2 }], [1, 'drill-press', { y: 1.9 }], [6, 'metal-lathe-machine', { x: 3.4 }]]) put(n, s, x, -13.8, 0);
for (const [x, z, yaw] of [[-20.6, -9, Math.PI / 2], [-20.6, -4, Math.PI / 2], [-20.6, 6, Math.PI / 2], [20.6, 11, -Math.PI / 2]]) { put('industrial-metal-shelving-unit', { y: 2.4 }, x, z, yaw); }
for (const [x, z, r] of [[-18, 11, 0.2], [-15.5, 12.5, 0], [10, 12.5, 0.3], [12.5, -11, 0.1], [-8, 13.2, 0.4]]) { put('wooden-pallet', { x: 1.3 }, x, z, r); put('wooden-crate', { x: 1.0 }, x, z, r + 0.3, { y: 0.16 }); }
// THE giant prototype cap on a pallet (front of the hall)
const GCAP = [0, 0, 10.2], GS = 1.6 / 58;
put('wooden-pallet', { x: 1.6 }, GCAP[0], GCAP[2], 0.15);
const gcap0 = makeCap(false, GS), gcap1 = makeCap(true, GS);
for (const c of [gcap0, gcap1]) { c.position.set(GCAP[0], 0.17, GCAP[2]); c.rotation.y = -0.5; world.add(c); }
// hall lamps
for (const x of [-14, -4, 6, 16]) for (const z of [-4, 6]) { const l = put('pendant-ceiling-light', { y: 0.6 }, x, z, 0, { y: 7.4 }); add(new THREE.CylinderGeometry(0.03, 0.03, 0.8, 6), M.steelR, x, 8.4, z, world); }

// ================= 2. BOSS OFFICE (x 73..87, z -5..5, h 3.6) =================
room(73, 87, -5, 5, 3.6, M.plasterY, M.wood, { ft: 2.2, wt: 2.5, wz0: [0.9, 2.8, 3.5, 2.4], openZ1: true });
add(box(14, 1.9, 0.04), M.glassW, 80, 1.85, -5, world, { cast: false }).userData.ndSkip = true;
put('executive-office-desk', { x: 2.6 }, 80, -1.6, 0);
const deskTop = MOD['executive-office-desk'].size.y * (2.6 / MOD['executive-office-desk'].size.x);
put('office-desk-chair', { y: 1.25 }, 80, -2.9, Math.PI);
put('office-desk-chair', { y: 1.15 }, 78.4, 1.2, 0.3); put('office-desk-chair', { y: 1.15 }, 81.8, 1.4, -0.4);
put('wooden-bookshelf', { y: 2.3 }, 75.2, -4.5, 0); put('wooden-bookshelf', { y: 2.3 }, 84.8, -4.5, 0);
put('potted-areca-palm', { y: 1.9 }, 86.0, -3.6, 0.4); put('potted-areca-palm', { y: 1.7 }, 74.0, -3.2, 1.2);
put('steel-combination-safe', { y: 1.1 }, 86.2, 0.5, -Math.PI / 2);
put('desktop-computer-monitor', { x: 0.6 }, 81.2, -2.0, -0.3, { y: deskTop });
put('office-calculator', { x: 0.22 }, 79.0, -1.35, 0.3, { y: deskTop });
put('colored-pencils-set', { y: 0.16 }, 81.25, -1.9, 0, { y: deskTop });
const cash = [];
for (let i = 0; i < 6; i++) { const c = put('stack-of-cash-banknotes', { x: 0.3 }, 79.45 + (i % 3) * 0.33, -1.05 - Math.floor(i / 3) * 0.24, 0.05 * i, { y: deskTop }); cash.push(c); }
for (let i = 0; i < 4; i++) { const c = put('stack-of-cash-banknotes', { x: 0.3 }, 79.6 + (i % 2) * 0.33, -1.15 - Math.floor(i / 2) * 0.24, 0.1 * i, { y: deskTop + 0.085 }); cash.push(c); }
put('pendant-ceiling-light', { y: 0.45 }, 80, -0.5, 0, { y: 3.0 }); put('pendant-ceiling-light', { y: 0.45 }, 80, 3.2, 0, { y: 3.0 });
// a little model of the cap on the boss's desk
const deskCap = makeCap(false, 0.3 / 58); deskCap.position.set(80.9, deskTop, -1.15); deskCap.rotation.set(0, 0.4, 0); world.add(deskCap);

// ================= 3. CLASSROOM (x -87..-73, z -6..6, h 3.6) =================
room(-87, -73, -6, 6, 3.6, M.plasterB, M.wood, { ft: 2.2, wt: 2.5, wx0: [0.95, 2.9, 3.0, 2.0], wz1: [0.95, 2.9, 3.5, 2.2] });
add(box(14, 1.95, 0.04), M.glassW, -80, 1.92, 6, world, { cast: false }).userData.ndSkip = true;
add(box(0.04, 1.95, 12), M.glassW, -87, 1.92, 0, world, { cast: false }).userData.ndSkip = true;
put('wall-mounted-whiteboard', { x: 3.6 }, -80, -5.84, 0, { y: 1.0 });
put('round-classroom-wall-clock', { y: 0.45 }, -76, -5.8, 0, { y: 2.6 });
put('wooden-bookshelf', { y: 1.9 }, -74, -5.2, 0); put('potted-areca-palm', { y: 1.5 }, -86, -5.2, 0.4);
const DESKS = []; for (const z of [-2.4, 0.6, 3.6]) for (const x of [-84, -80.5, -77]) DESKS.push([x, z]);
for (const [x, z] of DESKS) put('school-desk-and-chair', { y: 1.05 }, x, z, Math.PI);
put('executive-office-desk', { x: 1.8 }, -83.4, -4.4, 0, { tint: '#d8c8b0' });
for (const [x, z, r] of [[-74.2, 4.8, 0.3], [-86, 5, 1]]) put('rubber-playground-ball', { y: 0.28 }, x, z, r);
put('brown-teddy-bear', { y: 0.35 }, -76.5, 4.9, -0.5);

// ================= 4. GIANT TABLETOP (x 200, ×15 scale) =================
const TS = 15;
plane(90, 90, M.wood, 200, 0.01, 0, 14, world);
wallBox(90, 40, 1, M.plaster, 200, 20, -40, 18); wallBox(1, 40, 90, M.plaster, 155, 20, 0, 18);
put('colored-pencils-set', { y: 0.11 * TS }, 196.5, -6, 0.3); put('office-calculator', { x: 0.16 * TS }, 205.5, -5.2, -0.35);
put('brown-teddy-bear', { y: 0.25 * TS }, 192, -10, 0.5); put('stack-of-cash-banknotes', { x: 0.16 * TS }, 207, 3.5, 0.5);
const PS = 0.001 * TS; // metres per mm on the tabletop
const PENY = 151 * PS; const tPen = makePen(PS); tPen.rotation.x = Math.PI; tPen.position.set(200, PENY, 0); world.add(tPen); // standing on its end plug, tip up
const tCap = makeCap(false, PS); world.add(tCap); // slides onto the tip
// the air-hole hero: a bigger cap standing up (×30)
const AS = 0.03, ACAP = [212, 0, -14];
const aCap = makeCap(true, AS); aCap.position.set(ACAP[0], 0, ACAP[2]); aCap.rotation.y = -0.6; world.add(aCap);
const AIR_TIP = [ACAP[0], 58.2 * AS, ACAP[2]];
// air particles leaving the hole
const AIRN = 260, airIm = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshStandardMaterial({ color: '#e8f8ff', emissive: '#bfe9ff', emissiveIntensity: 0.55, roughness: 0.2, transparent: true, opacity: 0.8 }), AIRN);
airIm.userData.ndSkip = true; airIm.frustumCulled = false; airIm.castShadow = false; airIm.renderOrder = 4; world.add(airIm);
const AIRR = P.rng(5), AIRP = Array.from({ length: AIRN }, () => [AIRR(), AIRR(), AIRR(), AIRR()]);

// ================= 5. PLAYGROUND (0,0,110) =================
const PG = [0, 0, 110];
const TREES = ['linden-tree', 'hornbeam-tree', 'italian-cypress-tree', 'fir-tree'];
const busy = (x, z) => (Math.abs(x) < 34 && z > -28 && z < 34) || (Math.abs(x - 80) < 18 && Math.abs(z) < 16) || (Math.abs(x + 80) < 20 && Math.abs(z) < 18) || (Math.abs(x - 200) < 60 && Math.abs(z) < 60) || (Math.abs(x - PG[0]) < 17 && Math.abs(z - PG[2]) < 14);
plane(26, 20, M.conc, PG[0], 0.015, PG[2], 3, world);
put('childrens-playground-set', { x: 9 }, PG[0] - 5, PG[2] - 5, 0.2);
put('playground-slide', { y: 3.0 }, PG[0] + 6, PG[2] - 4, -0.5);
const mgr = put('playground-merry-go-round', { x: 3.2 }, PG[0] + 2.5, PG[2] + 2.5, 0);
put('slatted-park-bench', { x: 2.0 }, PG[0] - 8, PG[2] + 6, 0.6); put('slatted-park-bench', { x: 2.0 }, PG[0] + 10, PG[2] + 5, -0.7);
const pball = put('rubber-playground-ball', { y: 0.35 }, PG[0] - 2, PG[2] + 5, 0);
{ const R = P.rng(12); for (let i = 0; i < 26; i++) { const a = i / 26 * Math.PI * 2 + R() * 0.2, d = 19 + R() * 14; put(TREES[i % 4], { y: 8 + R() * 5 }, PG[0] + Math.cos(a) * d, PG[2] + Math.sin(a) * d, R() * 6); } }
// far trees + hills
{ const R = P.rng(51); for (let i = 0; i < 40; i++) { const a = R() * Math.PI * 2, d = 70 + R() * 200, x = Math.cos(a) * d, z = 110 + Math.sin(a) * d; if (busy(x, z)) continue; put(TREES[i % 4], { y: 9 + R() * 6 }, x, z, R() * 6); }
  for (let i = 0; i < 16; i++) { const a = R() * Math.PI * 2, d = 520 + R() * 300; const h = add(new THREE.SphereGeometry(70 + R() * 60, 20, 10), M.hill, Math.cos(a) * d, -20, Math.sin(a) * d, world, { cast: false }); h.scale.y = 0.45 + R() * 0.3; } }
// a few trees visible outside the hall / class windows
{ const R = P.rng(3); for (let i = 0; i < 30; i++) { const x = -110 + R() * 140, z = (R() < 0.5 ? -1 : 1) * (28 + R() * 30); if (busy(x, z)) continue; put(TREES[i % 4], { y: 8 + R() * 4 }, x, z, R() * 6); }
  for (let i = 0; i < 10; i++) put(TREES[i % 4], { y: 8 + R() * 4 }, -100 - R() * 25, -20 + R() * 40, R() * 6); }

const clouds = [];
function worldState(S, f) {
  const W = worldAt(f);
  gcap0.visible = !W.hole; gcap1.visible = !!W.hole;
  // caps flowing along the belts
  for (const B of beltCaps) { for (let i = 0; i < B.n; i++) { let u = ((i / B.n) + f * 0.0042 + B.bi * 0.37) % 1; const x = -20 + u * 32;
      dm.position.set(x, beltTop + 0.045, B.z + Math.sin(i * 2.3) * 0.22); dm.rotation.set(Math.PI / 2, 0, i * 0.9); dm.scale.setScalar(1); dm.updateMatrix(); B.im.setMatrixAt(i, dm.matrix); }
    B.im.instanceMatrix.needsUpdate = true; }
  arms.forEach((a, i) => { a.children[0].rotation.y = 0.5 * Math.sin(f * 0.05 + i * 1.7); });
  cash.forEach((c, i) => { const t = W.cash != null ? Math.min(1, Math.max(0, (W.cash - i * 4) / 4)) : 0; c.visible = t < 1; c.scale.setScalar(1 - t * 0.9); });
  // tabletop pen cap sliding on
  const k = W.capOn ?? 0; tCap.rotation.set(0, 0.5 + (1 - k) * 1.2, 0);
  tCap.position.set(200, PENY - 50 * PS + (1 - k) * 1.1, 0);
  mgr.children[0].rotation.y = f * 0.045;
  pball.position.y = Math.abs(Math.sin(f * 0.11)) * 0.9; pball.position.x = PG[0] - 2 + Math.sin(f * 0.02) * 1.5;
  // air jet out of the hole
  airIm.visible = W.air > 0;
  if (W.air > 0) for (let i = 0; i < AIRN; i++) { const [a, b, c, d] = AIRP[i]; const t = ((f * 0.012 * (0.7 + a * 0.6)) + b) % 1, r = 0.012 + t * 0.12 * (0.4 + c);
    const ang = d * 6.283 + t * 5 + f * 0.02;
    dm.position.set(AIR_TIP[0] + Math.cos(ang) * r * 0.9, AIR_TIP[1] - 0.04 + t * 0.62 * W.air, AIR_TIP[2] + Math.sin(ang) * r * 0.9);
    dm.scale.setScalar((0.0035 + 0.006 * c) * (1 - t * 0.6) * Math.min(1, W.air * 1.5)); dm.rotation.set(0, 0, 0); dm.updateMatrix(); airIm.setMatrixAt(i, dm.matrix); }
  airIm.instanceMatrix.needsUpdate = true;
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
function applyLight(L) {
  hemi.color.set(L.sky); hemi.groundColor.set(L.ground); hemi.intensity = L.hemi * (REAL ? 0.35 : 1);
  if (REAL) sky.material = REALSKY[L.night ? 'night' : L.el <= 13 ? 'dawn' : L.el <= 25 ? 'golden' : 'day'];
  if (REAL) { const envI = L.night ? 0.08 : (L.env ?? 0.6); scene.traverse((o) => { if (o.material && o.material.isMeshStandardMaterial) o.material.envMapIntensity = envI; }); }
  sun.color.set(L.sun); sun.intensity = L.sunI;
  scene.fog.color.set(L.fog); scene.fog.near = L.fogNear; scene.fog.far = L.fogFar;
  skyU.top.value.set(L.skyTop); skyU.hor.value.set(L.skyHor); skyU.sunCol.value.set(L.sunDisc || '#000'); skyU.sunSize.value = L.sunSize || 0;
  inkU.sat.value = L.sat; inkU.gain.value.set(L.gain || '#ffffff'); inkU.lift.value.set(L.lift || '#000000');
  nightLights.forEach((l) => { l.intensity = (L.lamps || 0) * 1.6; });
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
    c.mesh.rotation.set(0, Math.atan2(cam.position.x - a.x, cam.position.z - a.z) + (a.yaw || 0), a.roll || 0);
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
  for (const c of clouds) c.quaternion.copy(camera.quaternion);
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
