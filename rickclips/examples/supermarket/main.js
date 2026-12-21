import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { RGBELoader } from './lib/jsm/RGBELoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt, ROUTE, STACKS, LOADN } from './story.js';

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
const ndInstMat = new THREE.ShaderMaterial({
  vertexShader: `varying vec3 vN; varying float vD; void main(){ mat4 im = instanceMatrix; vN = normalize(normalMatrix*mat3(im)*normal); vec4 mv = modelViewMatrix*im*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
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
// ---------- world: the supermarket (inside x -12..12, z -30..30, front glass wall at z = 30) + parking + town ----------
const nightLights = [];
const world = new THREE.Group(); scene.add(world);
const TL = new THREE.TextureLoader();
const ldT = async (f, srgb, rep = 1) => { const t = await TL.loadAsync('real/' + f); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 16; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
{ const [gd, gn, td, tn, ad, an, pd, pn] = await Promise.all([ldT('grass_diff.jpg', 1), ldT('grass_nor.jpg'), ldT('interior_tiles_diff.jpg', 1), ldT('interior_tiles_nor.jpg'),
    ldT('asphalt_02_diff.jpg', 1), ldT('asphalt_02_nor.jpg'), ldT('painted_plaster_wall_diff.jpg', 1), ldT('painted_plaster_wall_nor.jpg')]);
  M.grass = new THREE.MeshStandardMaterial({ map: gd, normalMap: gn, roughness: 0.95, color: '#9fbc86' });
  M.tiles = new THREE.MeshStandardMaterial({ map: td, normalMap: tn, roughness: 0.35, color: '#fff4e6' });
  M.asphalt = new THREE.MeshStandardMaterial({ map: ad, normalMap: an, roughness: 0.9, color: '#d8d8d8' });
  M.plaster = new THREE.MeshStandardMaterial({ map: pd, normalMap: pn, roughness: 0.9, color: '#fffaf0' });
  M.plasterG = new THREE.MeshStandardMaterial({ map: pd, normalMap: pn, roughness: 0.9, color: '#d8efe0' }); }
M.ceil = new THREE.MeshStandardMaterial({ color: '#f4f2ee', roughness: 0.9 });
M.panel = new THREE.MeshBasicMaterial({ color: '#fffdf4' });
M.frame = new THREE.MeshStandardMaterial({ color: '#30343a', roughness: 0.4, metalness: 0.7 });
M.glassM = new THREE.MeshStandardMaterial({ color: '#cfe6f2', roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.22, depthWrite: false });
M.stripe = new THREE.MeshStandardMaterial({ color: '#2f8a4e', roughness: 0.5 });
M.stripeR = new THREE.MeshStandardMaterial({ color: '#d8432f', roughness: 0.5 });
M.counter = new THREE.MeshStandardMaterial({ color: '#e9e4dc', roughness: 0.4 });
M.counterTop = new THREE.MeshStandardMaterial({ color: '#3b3f46', roughness: 0.3, metalness: 0.3 });
M.belt = new THREE.MeshStandardMaterial({ color: '#1d1f22', roughness: 0.6 });
M.white = new THREE.MeshStandardMaterial({ color: '#f4f2ec', roughness: 0.5 });
M.yellow = new THREE.MeshBasicMaterial({ color: '#ffd23a' });

const put = (n, fit, x, z, yaw = 0, opts = {}, parent = world) => { const o = mint(n, fit, opts); o.position.set(x, opts.y || 0, z); o.rotation.y = yaw; parent.add(o); return o; };
/** instanced copies of a mint model: list of [x, y, z, yaw, scaleMul, pitch] */
const putInst = (n, fit, list, parent = world) => {
  const src = mint(n, fit); src.updateMatrixWorld(true); const dm = new THREE.Object3D(), out = [];
  src.traverse((o) => { if (!o.isMesh) return; const im = new THREE.InstancedMesh(o.geometry, o.material, list.length); im.castShadow = true; im.receiveShadow = true;
    list.forEach(([x, y, z, yaw = 0, s = 1, pitch = 0], i) => { dm.position.set(x, y, z); dm.rotation.set(pitch, yaw, 0); dm.scale.setScalar(s); dm.updateMatrix(); im.setMatrixAt(i, new THREE.Matrix4().multiplyMatrices(dm.matrix, o.matrixWorld)); });
    im.userData.base = o.matrixWorld.clone(); parent.add(im); out.push(im); });
  return out; };

const SX0 = -12, SX1 = 12, SZ0 = -30, SZ1 = 30, SH = 5.2;
// floor + outside
plane(SX1 - SX0, SZ1 - SZ0, M.tiles, 0, 0.02, 0, 2.4, world);
plane(3000, 3000, M.grass, 0, -0.02, 0, 7, world);
plane(90, 70, M.asphalt, 0, 0.0, 66, 8, world);           // parking lot
M.walk = M.tiles.clone(); M.walk.color.set('#c9c6c0'); plane(28, 4, M.walk, 0, 0.012, 32.2, 2.4, world);          // sidewalk in front of the doors
for (let x = -40; x <= 40; x += 3.2) for (const z of [44, 66, 88]) if (Math.abs(x) > 4) plane(0.12, 7, M.white, x, 0.015, z, 2, world);
// walls (no shadows from them: the sun stands in for the ceiling lights)
const wallM = (w, h, d, x, y, z, mat = M.plaster) => add(tbox(w, h, d, 3), mat, x, y, z, world, { cast: false });
wallM(SX1 - SX0 + 0.6, SH, 0.3, 0, SH / 2, SZ0 - 0.15);
wallM(0.3, SH, SZ1 - SZ0, SX0 - 0.15, SH / 2, 0); wallM(0.3, SH, SZ1 - SZ0, SX1 + 0.15, SH / 2, 0);
// green band on the inner walls
for (const [w, d, x, z] of [[SX1 - SX0, 0.05, 0, SZ0 + 0.02], [0.05, SZ1 - SZ0, SX0 + 0.02, 0], [0.05, SZ1 - SZ0, SX1 - 0.02, 0]]) add(box(w, 0.5, d), M.stripe, x, 3.3, z, world, { cast: false });
// front: plaster header above a glass storefront, the sliding doors in the middle
wallM(SX1 - SX0 + 0.6, SH - 3.2, 0.3, 0, 3.2 + (SH - 3.2) / 2, SZ1 + 0.15, M.plaster);
add(box(SX1 - SX0 + 0.7, 0.45, 0.36), M.stripe, 0, 3.75, SZ1 + 0.2, world, { cast: false });
add(box(SX1 - SX0 + 0.7, 0.18, 0.37), M.stripeR, 0, 4.25, SZ1 + 0.2, world, { cast: false });
const glassPane = (w, h, x, y, z, parent = world) => { const g = add(box(w, h, 0.03), M.glassM, x, y, z, parent, { cast: false }); g.userData.ndSkip = true; g.renderOrder = 3; return g; };
for (const s of [-1, 1]) { const x0 = s * 2.2, x1 = s * 12; const cx = (x0 + x1) / 2, w = Math.abs(x1 - x0);
  glassPane(w, 3.2, cx, 1.6, SZ1); add(box(w, 0.12, 0.14), M.frame, cx, 0.06, SZ1, world); add(box(w, 0.12, 0.14), M.frame, cx, 3.2, SZ1, world);
  for (let x = x0; s * x <= 12.01; x += s * 2.45) add(box(0.1, 3.2, 0.14), M.frame, x, 1.6, SZ1, world); }
// door frame + two sliding leaves
add(box(4.6, 0.22, 0.3), M.frame, 0, 3.1, SZ1 + 0.05, world);
const doorL = new THREE.Group(), doorR = new THREE.Group(); world.add(doorL); world.add(doorR);
for (const [d, s] of [[doorL, -1], [doorR, 1]]) { glassPane(2.0, 2.9, 0, 1.5, 0, d); for (const xx of [-1, 1]) add(box(0.08, 2.95, 0.08), M.frame, xx, 1.5, 0, d); add(box(2.05, 0.1, 0.08), M.frame, 0, 2.95, 0, d); add(box(2.05, 0.1, 0.08), M.frame, 0, 0.06, 0, d); add(box(0.06, 0.8, 0.12), M.frame, -s * 0.8, 1.2, 0.05, d); d.position.set(s * 1.05, 0, SZ1 + 0.12); d.userData.s = s; }
// ceiling + light panels + roof
const ceiling = new THREE.Group(); world.add(ceiling);
{ const c = add(new THREE.PlaneGeometry(SX1 - SX0, SZ1 - SZ0), M.ceil, 0, SH, 0, ceiling, { cast: false }); c.rotation.x = Math.PI / 2;
  for (let x = -9; x <= 9; x += 4.5) for (let z = -27; z <= 27; z += 4) add(box(1.2, 0.05, 2.4), M.panel, x, SH - 0.03, z, ceiling, { cast: false }).userData.ndSkip = true;
  const roof = add(box(SX1 - SX0 + 0.6, 0.3, SZ1 - SZ0 + 0.6), M.counter, 0, SH + 0.15, 0, ceiling, { cast: false }); }

// ---------- aisles: back-to-back mint shelf units ----------
const SHELF = 'supermarket-shelf-unit', SF = { y: 2.1 };
const shelfList = [];
const ROWS = [-7, -2.5, 2.5, 7];
for (const xr of ROWS) for (let z = -20.5; z <= 13.5; z += 3.17) { if (Math.abs(z - (-4.65)) < 1.2) continue;
  shelfList.push([xr + 0.6, z, Math.PI / 2]); shelfList.push([xr - 0.6, z, -Math.PI / 2]); }
for (let z = -22; z <= 14; z += 3.17) { shelfList.push([SX0 + 0.62, z, Math.PI / 2]); shelfList.push([SX1 - 0.62, z, -Math.PI / 2]); }
for (let x = 1.5; x <= 10.5; x += 3.17) shelfList.push([x, SZ0 + 0.62, 0]);
putInst(SHELF, SF, shelfList.map(([x, z, yaw]) => [x, 0, z, yaw]));
// end caps of each row (fruit crates)
const crates = [], fruits = [];
for (const xr of ROWS) for (const z of [16.6, -23.4]) { crates.push([xr, 0, z, 0.2]); }
putInst('wooden-crate', { x: 1.5 }, crates);
const FR = ['red-apple', 'banana-bunch', 'ripe-pineapple', 'whole-watermelon'];
FR.forEach((n, k) => { const l = []; crates.forEach(([x, , z], i) => { if (i % 4 !== k) return; for (let j = 0; j < 7; j++) l.push([x - 0.5 + (j % 4) * 0.33, 1.05, z - 0.25 + Math.floor(j / 4) * 0.42, j * 1.3]); });
  putInst(n, n === 'whole-watermelon' ? { y: 0.34 } : n === 'ripe-pineapple' ? { y: 0.36 } : { y: 0.17 }, l); });

// ---------- back-left corner: the milk (dairy fridges) + bread ----------
const FRIDGES = [];
for (let i = 0; i < 5; i++) FRIDGES.push(put('double-door-refrigerator', { y: 2.25 }, -11.2 + i * 1.08, SZ0 + 0.55, 0, { tint: '#9aa2aa' }));
put('double-door-refrigerator', { y: 2.25 }, SX0 + 0.55, SZ0 + 2.0, Math.PI / 2, { tint: '#9aa2aa' });
// milk crates in front of the fridges
const milkCr = [[-10.4, 0, -27.4, 0.05], [-8.8, 0, -27.5, -0.06], [-7.2, 0, -27.4, 0.04]];
putInst('wooden-crate', { x: 1.3 }, milkCr);
{ const l = []; for (const [x, , z] of milkCr) for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) l.push([x - 0.42 + i * 0.28, 0.95, z - 0.17 + j * 0.34, 0.1 * i]); putInst('milk-carton', { y: 0.32 }, l); }
put('wooden-display-cabinet', { y: 2.1 }, -5.4, SZ0 + 0.35, 0);
{ const l = []; for (let i = 0; i < 6; i++) l.push([-6.2 + (i % 3) * 0.3, 0.5 + Math.floor(i / 3) * 0.62, SZ0 + 0.45, i]); putInst('crusty-bread-loaf', { x: 0.28 }, l); }
// the hero milk carton on the front crate (the one the boss taps at the end)
const heroMilk = put('milk-carton', { y: 0.34 }, -8.75, -27.3, 0.3, { y: 0.95 });

// ---------- front: flowers, sweets, bakery ovens, carts, checkout ----------
// flower stand (left of the doors)
const flowerCr = [[-3.0, 0, 26.6, 0.1], [-4.4, 0, 26.0, -0.2], [-3.4, 0, 25.0, 0.15], [-5.6, 0, 26.8, 0.05]];
putInst('wooden-crate', { x: 1.2 }, flowerCr);
const BQ = ['red-tulip-bouquet', 'red-rose-bouquet', 'flower-bouquet-in-vase', 'potted-tulips'];
BQ.forEach((n, k) => { const l = []; flowerCr.forEach(([x, , z], i) => { for (let j = 0; j < 3; j++) if ((i + j) % 4 === k || (j === 2 && k === (i + 1) % 4)) l.push([x - 0.35 + j * 0.35, 0.88, z + (j % 2 ? 0.15 : -0.12), i + j]); });
  putInst(n, n === 'red-tulip-bouquet' ? { y: 0.62 } : n === 'red-rose-bouquet' ? { y: 0.55 } : { y: 0.5 }, l); });
for (const [x, z] of [[-6.6, 27.6], [-2.0, 27.8], [-1.8, 25.4]]) put('potted-tulips', { y: 0.55 }, x, z, x);
// sweets table (right of the doors)
const sweetCr = [[2.8, 0, 26.4, -0.1], [4.2, 0, 25.6, 0.12], [3.2, 0, 24.9, 0.05], [5.4, 0, 26.6, -0.05]];
putInst('wooden-crate', { x: 1.2 }, sweetCr);
const SW = [['glazed-chocolate-donut', { x: 0.24 }], ['sprinkle-donut', { x: 0.24 }], ['chocolate-cupcake', { y: 0.2 }], ['lollipop', { y: 0.32 }]];
SW.forEach(([n, fit], k) => { const l = []; sweetCr.forEach(([x, , z], i) => { for (let j = 0; j < 6; j++) if ((i + j) % 4 === k) l.push([x - 0.4 + (j % 3) * 0.4, 0.88, z - 0.2 + Math.floor(j / 3) * 0.38, j]); }); putInst(n, fit, l); });
put('strawberry-layer-cake', { x: 0.42 }, 4.2, 25.6, 0.4, { y: 0.88 }); put('strawberry-layer-cake', { x: 0.36 }, 5.6, 26.4, 1.2, { y: 0.88 });
// bakery: wall ovens stacked against the front-right wall, bread crates in front
const OV = []; for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) OV.push(put('built-in-wall-oven', { x: 1.0 }, 8.1 + i * 1.05, 28.9, Math.PI, { y: j * 1.02 }));
const ovenGlow = []; OV.forEach((o) => { const g = add(new THREE.PlaneGeometry(0.62, 0.42), new THREE.MeshBasicMaterial({ color: '#ffb35a' }), o.position.x, o.position.y + 0.47, 28.38, world, { cast: false }); g.rotation.y = Math.PI; ovenGlow.push(g); });
const breadCr = [[8.4, 0, 27.0, 0.05], [9.8, 0, 26.9, -0.08], [9.1, 0, 25.6, 0.1]];
putInst('wooden-crate', { x: 1.25 }, breadCr);
{ const l1 = [], l2 = [], l3 = []; breadCr.forEach(([x, , z], i) => { for (let j = 0; j < 4; j++) (i === 1 ? l2 : i === 2 ? l3 : l1).push([x - 0.36 + (j % 2) * 0.5, 0.9, z - 0.18 + Math.floor(j / 2) * 0.36, j]); });
  putInst('crusty-bread-loaf', { x: 0.34 }, l1); putInst('butter-croissant', { x: 0.26 }, l2); putInst('bread-roll', { x: 0.22 }, l3); }
// parked carts by the door
putInst('shopping-cart', { z: 0.95 }, [0, 1, 2, 3].map((i) => [6.4, 0, 21.0 - i * 0.32, Math.PI]));
// checkout counters (left front)
const regs = [];
for (const x of [-10.2, -7.6]) { add(box(0.9, 0.9, 3.2), M.counter, x, 0.45, 20.5, world); add(box(0.92, 0.04, 3.22), M.counterTop, x, 0.92, 20.5, world); add(box(0.6, 0.02, 2.2), M.belt, x, 0.95, 20.0, world);
  regs.push(put('retail-cash-register', { x: 0.5 }, x, 21.6, -Math.PI / 2, { y: 0.94 })); }
// pendant lamps over the bakery
for (const x of [8.4, 10.2]) put('pendant-ceiling-light', { y: 1.4 }, x, 26.4, 0, { y: SH - 1.4 });

// ---------- the customer's cart (moves) + its load ----------
const cart = put('shopping-cart', { z: 0.95 }, 0, 0, 0);
const LOAD = ['chocolate-cupcake', 'juice-box-with-straw', 'bowl-of-potato-chips', 'plastic-soda-bottle', 'red-aluminum-soda-can', 'glazed-chocolate-donut', 'egg-carton', 'wheel-of-cheddar-cheese',
  'butter-croissant', 'lollipop', 'red-apple', 'banana-bunch', 'sprinkle-donut', 'ripe-pineapple', 'orange-juice-glass', 'strawberry-layer-cake'];
const LFIT = { 'chocolate-cupcake': { y: 0.16 }, 'juice-box-with-straw': { y: 0.2 }, 'bowl-of-potato-chips': { x: 0.24 }, 'plastic-soda-bottle': { y: 0.3 }, 'red-aluminum-soda-can': { y: 0.14 },
  'glazed-chocolate-donut': { x: 0.2 }, 'egg-carton': { x: 0.3 }, 'wheel-of-cheddar-cheese': { x: 0.24 }, 'butter-croissant': { x: 0.2 }, 'lollipop': { y: 0.26 }, 'red-apple': { y: 0.1 },
  'banana-bunch': { y: 0.22 }, 'sprinkle-donut': { x: 0.2 }, 'ripe-pineapple': { y: 0.3 }, 'orange-juice-glass': { y: 0.16 }, 'strawberry-layer-cake': { x: 0.26 } };
const cartItems = [];
{ const r = P.rng(4);
  for (let i = 0; i < LOADN; i++) { const n = LOAD[i % LOAD.length], o = mint(n, LFIT[n]); const lay = Math.floor(i / 9), k = i % 9;
    o.position.set(-0.17 + (k % 3) * 0.17 + (r() - 0.5) * 0.05, 0.6 + lay * 0.15 + (r() - 0.5) * 0.03, -0.28 + Math.floor(k / 3) * 0.22 + (r() - 0.5) * 0.05);
    o.rotation.set((r() - 0.5) * 0.5, r() * 6, (r() - 0.5) * 0.5); o.visible = false; cart.add(o); cartItems.push(o); } }
// flying products (shelf -> cart)
const flyers = LOAD.map((n) => { const o = mint(n, LFIT[n]); o.visible = false; scene.add(o); return o; });

// ---------- the customer's route (yellow dashes on the floor, seen from above) ----------
const dashes = (() => { const pts = []; for (let i = 0; i < ROUTE.length - 1; i++) { const [ax, az] = ROUTE[i], [bx, bz] = ROUTE[i + 1], L = Math.hypot(bx - ax, bz - az);
    for (let d = 0; d < L; d += 1.0) pts.push([ax + (bx - ax) * d / L, az + (bz - az) * d / L, Math.atan2(bx - ax, bz - az)]); }
  const im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.32, 0.03, 0.62), M.yellow, pts.length), dm = new THREE.Object3D();
  pts.forEach(([x, z, a], i) => { dm.position.set(x, 0.06, z); dm.rotation.set(0, a, 0); dm.updateMatrix(); im.setMatrixAt(i, dm.matrix); });
  im.count = 0; im.userData.ndSkip = true; world.add(im); im.userData.n = pts.length; return im; })();

// ---------- money: stacks of mint gold coins growing next to the tills ----------
const COIN_H = 0.034, COIN_MAX = 40;
const coinList = Array.from({ length: STACKS.length * COIN_MAX }, (_, i) => { const s = STACKS[Math.floor(i / COIN_MAX)], k = i % COIN_MAX; return [s[0] + Math.sin(k * 2.1) * 0.012, 0.95 + k * COIN_H, s[1] - 0.1 + Math.cos(k * 1.7) * 0.012, 0, 1, Math.PI / 2]; });
const coinInst = putInst('gold-coin', { x: 0.2 }, coinList); coinInst.forEach((im) => { im.material = im.material.clone(); im.material.color.set('#f0b232'); im.material.metalness = 0.85; im.material.roughness = 0.3; im.material.transparent = false; im.material.opacity = 1; im.material.depthWrite = true; });
const coinMats = coinInst.map((im) => { const a = []; for (let i = 0; i < im.count; i++) { const m = new THREE.Matrix4(); im.getMatrixAt(i, m); a.push(m); } return a; });
const ZERO = new THREE.Matrix4().makeScale(0, 0, 0);
const setCoins = (lv) => coinInst.forEach((im, j) => { for (let i = 0; i < im.count; i++) im.setMatrixAt(i, (i % COIN_MAX) < lv[Math.floor(i / COIN_MAX)] ? coinMats[j][i] : ZERO); im.instanceMatrix.needsUpdate = true; });
// coin stack top surface needs a table: a low counter
add(box(2.4, 0.9, 0.8), M.counter, -3.3, 0.45, 21.0, world); add(box(2.42, 0.04, 0.82), M.counterTop, -3.3, 0.92, 21.0, world);
const coinFly = Array.from({ length: 14 }, () => { const c = mint('gold-coin', { x: 0.2 }); c.visible = false; scene.add(c); return c; });

// ---------- outside: cars, trees, and a town full of supermarkets ----------
const CARS = ['blue-sedan-car', 'beige-hatchback-car', 'black-sedan-car', 'burgundy-hatchback-car'];
{ let i = 0; for (const [x, z] of [[-11.2, 44], [-4.8, 44], [8.0, 44], [14.4, 44], [-17.6, 66], [1.6, 66], [11.2, 66], [-8, 88], [17.6, 88]]) put(CARS[i++ % 4], { z: 4.5 }, x, z + 1.0, i % 2 ? 0 : Math.PI); }
{ const r = P.rng(8), tl = [], tl2 = [];
  for (let i = 0; i < 70; i++) { const a = r() * Math.PI * 2, d = 50 + r() * 70, x = Math.cos(a) * d, z = Math.sin(a) * d + 20; if (Math.abs(x) < 50 && z > -40 && z < 105) continue; (i % 2 ? tl : tl2).push([x, 0, z, r() * 6, 0.85 + r() * 0.3]); }
  for (const z of [36, 102]) for (let x = -44; x <= 44; x += 11) if (z > 40 || Math.abs(x + 2) > 18) tl.push([x + 2, 0, z, x, 0.8]);
  putInst('alder-tree', { y: 9 }, tl); putInst('ash-tree', { y: 10 }, tl2); }
// the town: roads + many supermarkets ("almost every supermarket in the world")
const town = new THREE.Group(); world.add(town);
{ for (const x of [-300, -180, -60, 60, 180, 300]) plane(12, 900, M.asphalt, x, 0.01, 0, 10, town);
  for (const z of [-300, -180, -60, 130, 250, 370]) plane(900, 12, M.asphalt, 0, 0.012, z, 10, town);
  const r = P.rng(21), B = ['supermarket-building', 'supermarket-with-parking-lot'];
  let i = 0; for (let x = -360; x <= 360; x += 120) for (let z = -360; z <= 420; z += 120) { if (Math.abs(x) <= 60 && z > -100 && z < 150) continue;
    const n = B[i++ % 2]; put(n, { x: n === 'supermarket-building' ? 70 : 90 }, x + (r() - 0.5) * 14, z + (r() - 0.5) * 14, Math.floor(r() * 4) * Math.PI / 2, {}, town); } }

const tmpE = new THREE.Euler();
function worldState(W, f) {
  doorL.position.x = -1.05 - (W.doors ?? 0) * 2.05; doorR.position.x = 1.05 + (W.doors ?? 0) * 2.05;
  ceiling.visible = !W.noCeil;
  cart.visible = !!W.cart;
  if (W.cart) { cart.position.set(W.cart.x, 0, W.cart.z); cart.rotation.y = W.cart.yaw; cartItems.forEach((o, i) => { o.visible = i < (W.cart.items || 0); }); }
  dashes.count = Math.floor((W.path || 0) * dashes.userData.n);
  setCoins(STACKS.map((_, i) => Math.round((W.coins || 0) * COIN_MAX * [0.18, 0.32, 0.5, 0.74, 1][i])));
  coinFly.forEach((c, i) => { const q = (W.coinFly || [])[i]; c.visible = !!q; if (q) { c.position.set(...q.pos); c.rotation.set(q.rot, q.rot * 0.7, 0); } });
  flyers.forEach((o, i) => { const q = (W.fly || []).find((x) => x.i === i); o.visible = !!q; if (q) { o.position.set(...q.pos); o.rotation.set(q.spin, q.spin * 1.3, 0); } });
  const k = 1 + (W.milkPulse || 0) * 0.12; heroMilk.scale.set(k, k, k);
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
  nightLights.forEach((l, i) => { l.intensity = (L.night || 0) * (i === 0 ? 2.2 : 1.4); });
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
      o.material = o.userData.nd || (o.isInstancedMesh ? ndInstMat : ndMat);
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
