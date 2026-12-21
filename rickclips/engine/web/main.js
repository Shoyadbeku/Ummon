import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { RGBELoader } from './lib/jsm/RGBELoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt, EXPLO, bomberAt, DECOYS, POP } from './story.js';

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
// instanced meshes need their own normal/depth shader (instanceMatrix), else AO/DOF see them at the origin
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
// night lights: campfire + truck work lamps (only on at night)
const nightLights = [];
for (const [x, y, z, c, r] of [[-18, 1.2, 2, '#ff9a4a', 22], [6, 3.2, 4.5, '#ffe2b0', 18], [16, 3.2, -5.5, '#ffe2b0', 18]]) { const l = new THREE.PointLight(c, 0, r, 1.3); l.position.set(x, y, z); scene.add(l); nightLights.push(l); }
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
// big meadow + far fields
plane(2400, 2400, M.grass, 0, 0, 0, 6, world);
// roads: the border road (along x) and the north road through the barrier
plane(300, 6, M.dirt, 0, 0.03, 14, 5, world); plane(6, 120, M.dirt, 30, 0.035, 74, 5, world);
// the far-east road where the real army slips through
plane(8, 600, M.dirt, 220, 0.03, 0, 5, world);

// ---------- props from mint ----------
const put = (n, fit, x, z, yaw = 0, opts = {}, parent = world) => { const o = mint(n, fit, opts); o.position.set(x, opts.y || 0, z); o.rotation.y = yaw; parent.add(o); return o; };
// border: rail fence along z = 24 with a barrier gate on the north road, signpost, sandbags, watchtower
for (let x = -120; x <= 120; x += 5.6) { if (Math.abs(x - 30) < 5) continue; put('wooden-post-and-rail-fence', { x: 5.8 }, x, 24, 0); }
put('parking-boom-barrier-gate', { x: 7 }, 30, 24.4, Math.PI);
put('wooden-arrow-signpost', { y: 2.6 }, 35.5, 21.5, -0.6);
for (const [x, z, r] of [[22, 21, 0], [38.5, 21, 0], [-40, 21, 0.1]]) put('sandbag-wall-barricade', { x: 4 }, x, z, r);
put('low-poly-wooden-watchtower', { y: 9 }, 44, 28, 0.3);
put('concrete-bunker', { x: 7 }, 60, 30, Math.PI + 0.2);

// camp
for (const [x, z, r, n] of [[-30, -6, 0.3, 'a-frame-canvas-tent'], [-23, -10, -0.2, 'bell-tent'], [-14, -9, 0.1, 'a-frame-canvas-tent'], [-36, 2, 1.2, 'bell-tent']]) put(n, n === 'bell-tent' ? { x: 5 } : { x: 5, y: 3.6 }, x, z, r);
put('burning-campfire', { x: 1.8 }, -18, 2, 0);
put('folding-camp-table', { x: 1.6 }, -31, -1, 0.2); put('low-poly-camping-lantern', { y: 0.35 }, -30.8, -1.1, 0, { y: 0.95 });
put('flag-on-pole', { y: 6 }, -25, 7, 0.5);
for (const [x, z, r] of [[-27, 4, 0.2], [-26, 2.6, 0.7], [-8, -12, 0.4]]) put('wooden-crate', { x: 1.2 }, x, z, r);
for (const [x, z, r] of [[-33, 9, 0.3], [-31.6, 9.8, 1.2], [3, -14, 0.5]]) put('rectangular-hay-bale', { x: 1.6 }, x, z, r);

// trucks with giant loudspeakers (primitive horns bolted on the mint trucks)
const hornM = toon({ color: '#8a9468', side: THREE.DoubleSide }), hornIn = toon({ color: '#3b4030' });
const hornSet = (truck, dy) => { const hs = [];
  for (const [ox, oy, rz, ry] of [[-0.5, 0, 0.0, 0], [0.9, 0.5, 0.25, 0.25], [0.25, 1.45, 0.12, -0.2]]) {
    const h = new THREE.Group(); h.position.set(0, dy + 1.0 + oy, -1.4 - ox); truck.add(h);
    const cone = add(new THREE.CylinderGeometry(1.0, 0.16, 2.4, 28, 1, true), hornM, 0, 0, 0, h); cone.rotation.z = -Math.PI / 2; cone.material = hornM; cone.geometry.computeVertexNormals();
    const back = add(new THREE.CylinderGeometry(0.3, 0.3, 0.6, 16), hornM, -1.4, 0, 0, h); back.rotation.z = Math.PI / 2;
    const mouth = add(new THREE.CircleGeometry(0.98, 28), hornIn, 1.18, 0, 0, h, { cast: false }); mouth.rotation.y = Math.PI / 2;
    const paper = add(new THREE.CircleGeometry(0.5, 28), toon({ color: '#d8d0b0' }), 1.19, 0, 0, h, { cast: false }); paper.rotation.y = Math.PI / 2;
    const dot = add(new THREE.CircleGeometry(0.16, 20), toon({ color: '#2a2a2e' }), 1.20, 0, 0, h, { cast: false }); dot.rotation.y = Math.PI / 2;
    const rim = add(new THREE.TorusGeometry(1.0, 0.07, 8, 32), toon({ color: '#c8ccd2' }), 1.2, 0, 0, h, { cast: false }); rim.rotation.y = Math.PI / 2;
    add(new THREE.CylinderGeometry(0.05, 0.05, 1.2, 8), M.black, -0.6, -0.6, 0, h);
    h.rotation.set(0, Math.PI + ry, rz); h.userData.base = h.scale.x; hs.push(h); }
  return hs; };
const trucks = [];
for (const [x, z, yaw, n] of [[6, 2, Math.PI / 2, 'army-cargo-truck'], [16, -8, Math.PI / 2 + 0.3, 'military-cargo-truck']]) {
  const t = put(n, { z: 7.2 }, x, z, yaw); t.userData.horns = hornSet(t, 3.0); trucks.push(t); }
// decoy horn trucks among the field (seen at dawn)
for (const [x, z, yaw] of [[-34, -44, 0.4], [38, -52, -0.5], [2, -78, 0.1]]) { const t = put('low-poly-army-truck', { z: 7 }, x, z, yaw); hornSet(t, 2.1); }

// the decoy tanks: one hero (inflates, pops) + the field of "hundreds"
const decoyTint = '#e6f0cf';
const hero = put('vintage-world-war-tank', { z: 6.4 }, -6, 4, Math.PI / 2 - 0.25, { tint: decoyTint, emissive: '#2e3d1a' });
const carried = put('vintage-world-war-tank', { z: 6.4 }, 0, 0, Math.PI / 2, { tint: decoyTint, emissive: '#2e3d1a' });
const field = DECOYS.map(([x, z, yaw]) => put('vintage-world-war-tank', { z: 6.4 }, x, z, yaw, { tint: decoyTint, emissive: '#2e3d1a' }));
// the real army on the far-east road
const realArmy = [];
for (let i = 0; i < 9; i++) { const n = i % 3 === 2 ? 'army-cargo-truck' : i % 3 === 1 ? 'low-poly-tank' : 'vintage-world-war-tank';
  const o = put(n, { z: n === 'army-cargo-truck' ? 7.2 : 6.6 }, 220, 0, 0, { tint: n === 'vintage-world-war-tank' ? '#9fae86' : undefined }); realArmy.push(o); }
const jeep = put('vintage-army-4x4', { z: 4.2 }, 220, 0, 0); realArmy.push(jeep);

// ground detail: instanced grass tufts and little flowers (cheap, adds texture up close)
const ndInst = new THREE.ShaderMaterial({
  vertexShader: `varying float vD; void main(){ vec4 mv = modelViewMatrix*instanceMatrix*vec4(position,1.); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
  fragmentShader: `varying float vD; void main(){ gl_FragColor = vec4(0.5,1.,0.5, vD); }`, side: THREE.DoubleSide });
if (!REAL) { const DR = P.rng(77), dm = new THREE.Object3D();
  const onRoad = (x, z) => (Math.abs(z - 14) < 2.6 && Math.abs(x) < 160) || (Math.abs(x - 30) < 2.6 && z > 10 && z < 140) || Math.abs(x - 220) < 3.6;
  const spots = []; const zone = (n, x0, x1, z0, z1) => { for (let i = 0; i < n; i++) { const x = x0 + DR() * (x1 - x0), z = z0 + DR() * (z1 - z0); if (!onRoad(x, z)) spots.push([x, z]); } };
  zone(9000, -70, 70, -95, 34); zone(3500, 200, 245, -10, 70); zone(1800, 4, 36, 66, 90);
  const hillY = (x, z) => { const d = Math.hypot(x - 20, z - 95); return d < 30 ? Math.sqrt(30 * 30 - d * d) * 0.27 : 0; };
  const GR = ['#5f9a2e', '#7bb63a', '#4c8526'].map((c) => toon({ color: c }));
  const tuft = new THREE.ConeGeometry(0.05, 1, 4); tuft.translate(0, 0.5, 0);
  for (let k = 0; k < 3; k++) {
    const list = spots.filter((_, i) => i % 3 === k), im = new THREE.InstancedMesh(tuft, GR[k], list.length * 3);
    list.forEach(([x, z], i) => { for (let j = 0; j < 3; j++) {
      dm.position.set(x + (DR() - 0.5) * 0.18, hillY(x, z), z + (DR() - 0.5) * 0.18); dm.rotation.set((DR() - 0.5) * 0.6, DR() * 6, (DR() - 0.5) * 0.6);
      const h = 0.22 + DR() * 0.3; dm.scale.set(1, h, 1); dm.updateMatrix(); im.setMatrixAt(i * 3 + j, dm.matrix); } });
    im.userData.nd = ndInst; im.frustumCulled = false; world.add(im); }
  const FL = ['#ffffff', '#ffd83a', '#e8505a', '#b58cf0'];
  const fl = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.045, 1), toon({ color: '#ffffff' }), 2600);
  for (let i = 0; i < 2600; i++) { const [x, z] = spots[Math.floor(DR() * spots.length)];
    dm.position.set(x + 0.2, hillY(x, z) + 0.06 + DR() * 0.08, z + 0.15); dm.rotation.set(0, 0, 0); dm.scale.setScalar(0.8 + DR() * 0.6); dm.updateMatrix();
    fl.setMatrixAt(i, dm.matrix); fl.setColorAt(i, new THREE.Color(FL[i % 4])); }
  fl.userData.nd = ndInst; fl.frustumCulled = false; world.add(fl); }
// nature: pines and birches around, bushes, rocks, grass clumps, enemy hill
const R = P.rng(51);
const TREES = ['low-poly-pine-tree', 'pine-tree', 'cartoon-pine-tree', 'low-poly-birch-tree', 'low-poly-oak-tree'];
const clear = (x, z) => (Math.abs(z - 14) < 6 && Math.abs(x) < 160) || (Math.abs(x - 30) < 6 && z > 10 && z < 140) || (x > -70 && x < 70 && z > -90 && z < 30) || (Math.abs(x - 220) < 9);
for (let i = 0; i < 150; i++) { const a = R() * Math.PI * 2, d = 40 + R() * 300, x = Math.cos(a) * d, z = Math.sin(a) * d; if (clear(x, z)) continue; put(TREES[i % 5], { y: 7 + R() * 5 }, x, z, R() * 6); }
// forest along the far-east road
for (let z = -280; z < 280; z += 9) for (const s of [-1, 1]) if (R() < 0.8 && !(s > 0 && z > 14 && z < 70)) put(TREES[(((Math.round(z / 9) + s) % 3) + 3) % 3], { y: 8 + R() * 5 }, 220 + s * (9 + R() * 8), z + R() * 4, R() * 6);
for (let i = 0; i < 40; i++) { const x = -90 + R() * 180, z = 26 + R() * 40; if (Math.abs(x - 30) < 6) continue; put(i % 3 ? 'round-green-bush' : 'tall-wild-grass-clump', { y: 0.9 + R() * 0.8 }, x, z, R() * 6); }
for (let i = 0; i < 18; i++) { const x = -80 + R() * 160, z = -100 + R() * 90; if (x > -66 && x < 66 && z > -86 && z < 26) continue; put(i % 2 ? 'mossy-boulder' : 'low-poly-boulder-cluster', { x: 2 + R() * 3 }, x, z, R() * 6); }
// enemy hill north of the border with a scout's bush
const hill = add(new THREE.SphereGeometry(30, 40, 16, 0, Math.PI * 2, 0, Math.PI / 2), M.mound, 20, 0, 95, world); hill.scale.y = 0.27;
put('round-green-bush', { y: 1.5 }, 21.8, 77.6, 0.3, { y: 6.6 }); put('round-green-bush', { y: 1.2 }, 17.6, 78.4, 1.1, { y: 6.5 });
put('mossy-boulder', { x: 2.4 }, 24.5, 79, 0.5, { y: 6.2 });
// far farms
put('red-wooden-barn', { x: 12 }, -140, -160, 0.6); put('low-poly-farmhouse', { x: 12 }, -110, -175, 0.2); put('low-poly-windmill', { y: 16 }, -170, -130, 0.8);
put('red-wooden-barn', { x: 12 }, 120, 210, 2.4); put('low-poly-farmhouse', { x: 12 }, 150, 190, 2.9);
for (let i = 0; i < 16; i++) { const a = R() * Math.PI * 2, d = 520 + R() * 300; const h = add(new THREE.SphereGeometry(70 + R() * 60, 20, 10), i % 2 ? M.hill : M.hillFar, Math.cos(a) * d, -20, Math.sin(a) * d, world, { cast: false }); h.scale.y = 0.45 + R() * 0.3; }
if (!REAL) for (let i = 0; i < 12; i++) { const a = R() * Math.PI * 2, d = 1000 + R() * 300, hh = 180 + R() * 140; add(new THREE.ConeGeometry(160 + R() * 80, hh, 7), M.mount, Math.cos(a) * d, hh / 2 - 10, Math.sin(a) * d, world, { cast: false }); }
// clouds
const clouds = [];
{ const r = P.rng(90);
  for (let i = 0; i < 18; i++) {
    const c = document.createElement('canvas'); c.width = 600; c.height = 400; const pen = new T.Pen(c.getContext('2d')); pen.ol = 0;
    pen.g.translate(300, 200); pen.g.scale(1.4, 1.2); pen.g.translate(-300, -200); T.fxCloud(pen, i + 1);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 0.667), new THREE.MeshBasicMaterial({ map: P.tex(c), transparent: true, fog: false, depthWrite: false }));
    const a = r() * Math.PI * 2, d = 900 + r() * 400; m.position.set(Math.cos(a) * d, 200 + r() * 260, Math.sin(a) * d); m.scale.setScalar(260 + r() * 200);
    m.userData.ndSkip = true; m.renderOrder = -1; m.visible = !REAL; scene.add(m); clouds.push(m);
  } }
// enemy bombers (grey, clean toon paint baked from the texture)
const greyPlane = () => { const g = new THREE.Group(); const m = mint('vintage-four-engine-bomber', { x: 26 }, { yaw: Math.PI }); g.add(m); m.position.y = -m.userData.size.y * 0.5;
  m.traverse((o) => { if (!o.isMesh || !o.material.map) return; const geo = o.geometry.clone(), pa = geo.attributes.position, uv = geo.attributes.uv;
    const im = o.material.map.image, c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d'); x.drawImage(im, 0, 0, 256, 256);
    const px = x.getImageData(0, 0, 256, 256).data, col = new Float32Array(pa.count * 3);
    for (let i = 0; i < pa.count; i++) { const u = Math.min(255, Math.max(0, Math.floor(uv.getX(i) * 256))), v = Math.min(255, Math.max(0, Math.floor(uv.getY(i) * 256))), j = (v * 256 + u) * 4;
      const l = (0.3 * px[j] + 0.59 * px[j + 1] + 0.11 * px[j + 2]) / 255, t = Math.pow(Math.min(1, 0.22 + l * 0.9), 1.1); col[i * 3] = t * 0.72; col[i * 3 + 1] = t * 0.75; col[i * 3 + 2] = t * 0.82; }
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3)); o.geometry = geo; o.material = toon({ vertexColors: true, color: '#ffffff' }); });
  return g; };
const bombers = [0, 1, 2].map(() => { const b = greyPlane(); scene.add(b); return b; });

function worldState(S, f) {
  const W = worldAt(f);
  carried.visible = !!W.carry; if (W.carry) { carried.position.set(...W.carry.pos); carried.rotation.set(W.carry.roll || 0, W.carry.yaw, 0); }
  // hero decoy: inflate, then pop
  const k = W.inflate ?? 1, pop = W.pop || 0;
  const sy = Math.max(0.1, k * (1 - 0.88 * pop)), wob = 1 + 0.06 * Math.sin(f * 0.9) * (k < 1 && k > 0.1 ? 1 : 0) + 0.12 * pop * Math.sin(f * 2.1);
  hero.scale.set(wob * (1 + 0.08 * (1 - k)), sy, wob * (1 + 0.08 * (1 - k))); hero.rotation.z = 0.15 * pop * Math.sin(f * 1.3);
  // horns throb when blasting
  for (const t of trucks) for (const h of t.userData.horns) { const s = 1 + (W.blast || 0) * 0.07 * Math.sin(f * 1.7 + h.position.z); h.scale.setScalar(s); }
  // decoy field: deflates where the bombs fall
  field.forEach((o, i) => { let t = 0; for (const e of EXPLO) { if (f < e.f) continue; if (Math.hypot(e.x - o.position.x, e.z - o.position.z) < 9) t = Math.max(t, Math.min(1, (f - e.f) / 10)); }
    o.scale.set(1 + 0.25 * t, Math.max(0.12, 1 - 0.88 * t), 1 + 0.25 * t); o.position.y = t > 0 && t < 1 ? Math.sin(t * Math.PI) * 2.5 : 0; });
  // real army rolling north on the east road
  realArmy.forEach((o, i) => { o.visible = W.army != null; if (W.army != null) { o.position.set(220 + (i % 2 ? 1.6 : -1.6), 0, W.army - i * 13); o.rotation.y = 0; } });
  bombers.forEach((b, i) => { const B = bomberAt(f, i); b.visible = B.on; if (B.on) { b.position.set(...B.pos); b.rotation.set(0, 0, B.bank || 0); } });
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
