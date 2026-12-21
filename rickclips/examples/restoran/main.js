import * as THREE from './lib/three.module.js';
import * as T from './toon.js';
import * as P from './paint.js';
import { GLTFLoader } from './lib/jsm/GLTFLoader.js';
import { RGBELoader } from './lib/jsm/RGBELoader.js';
import { SHOTS, TOTAL, shotAt, camAt, dofAt, lightFor, actorsAt, worldAt, fxAt} from './story.js';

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
      if (REAL) { m.metalness = Math.min(m.metalness, 0.85); if (m.normalMap) m.normalMap.anisotropy = 4; } else o.material = toon({ map: m.map || null });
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
const EXT = new THREE.Group(), ROOM = new THREE.Group(), BRAIN = new THREE.Group(); world.add(EXT, ROOM, BRAIN);
const TL = new THREE.TextureLoader();
const photo = async (n, tint = '#ffffff', rough = 0.9, nk = 1) => { const ld = async (s, c) => { const t = await TL.loadAsync(`real/${n}.${s}.jpg`); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (c) t.colorSpace = THREE.SRGBColorSpace; return t; };
  const [d, nn] = await Promise.all([ld('Diffuse', 1), ld('nor_gl')]); return new THREE.MeshStandardMaterial({ map: d, normalMap: nn, normalScale: new THREE.Vector2(nk, nk), roughness: rough, color: tint }); };
const [mAsph, mPave, mFloor, mWall] = await Promise.all([photo('clean_asphalt', '#ffffff', 0.92), photo('pavement_02', '#ffffff', 0.9), photo('floor_tiles_06', '#ffffff', 0.45, 0.6), photo('white_plaster_02', '#ead9b8', 0.95, 0.6)]);
const wallC = (c, r = 0.8, k = 1.55) => { const m = mWall.clone(); m.color.set(c).multiplyScalar(k); m.roughness = r; return m; };
mWall.color.multiplyScalar(1.35);
const put = (n, fit, x, z, yaw = 0, opts = {}, parent = world) => { const o = mint(n, fit, opts); o.position.set(x, opts.y || 0, z); o.rotation.y = yaw; parent.add(o); return o; };
const wallPlane = (w, h, mat, x, y, z, yaw, parent, t = 2.2) => { const g = new THREE.PlaneGeometry(w, h), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w / t, uv.getY(i) * h / t);
  const m = add(g, mat, x, y, z, parent, { cast: false }); m.rotation.y = yaw; return m; };

// ===== the dining hall (centre 0,0): x -7..7, back wall z = -5 =====
const RH = 4.3;
plane(14, 14, mFloor, 0, 0, 2, 2.4, ROOM);
wallPlane(14, RH, mWall, 0, RH / 2, -5, 0, ROOM); wallPlane(14, RH, mWall, 7, RH / 2, 2, -Math.PI / 2, ROOM); wallPlane(14, RH, mWall, -7, RH / 2, 2, Math.PI / 2, ROOM);
{ const c = plane(14, 14, wallC('#f3efe6', 0.9), 0, RH, 2, 3, ROOM); c.material.emissive = new THREE.Color('#6b6256'); c.rotation.x = Math.PI / 2; }
// fresh paint: overlays revealed behind the roller (uP = metres painted along the wall, wobbly wet edge)
const paintMat = (c) => { const m = wallC(c, 0.42); m.userData.uP = { value: 0 }; m.onBeforeCompile = (s) => { s.uniforms.uP = m.userData.uP;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vPp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvPp = position.xy;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vPp; uniform float uP;').replace('void main() {', 'void main() {\n float row = floor(vPp.y*2.6); float ed = uP - 7. + .55*sin(row*2.4) + .06*sin(vPp.y*31.) + .03*sin(vPp.y*83.); if (vPp.x > ed) discard;'); };
  return m; };
const RED = '#d0120c', YEL = '#ffb800';
const pRed = paintMat(RED), pYel = paintMat(YEL), pYelS = paintMat(YEL);
wallPlane(14, RH - 1.3, pRed, 0, 1.3 + (RH - 1.3) / 2, -4.985, 0, ROOM); wallPlane(14, 1.3, pYel, 0, 0.65, -4.98, 0, ROOM);
wallPlane(14, RH, pYelS, 6.985, RH / 2, 2, -Math.PI / 2, ROOM); const lw = wallPlane(14, RH, pYelS, -6.985, RH / 2, 2, Math.PI / 2, ROOM);
const trim = add(box(14, 0.09, 0.05), new THREE.MeshStandardMaterial({ color: '#fff6e6', roughness: 0.5 }), 0, 1.3, -4.96, ROOM);
for (const [w, x, z, r] of [[14, 0, -4.95, 0], [14, 6.95, 2, Math.PI / 2], [14, -6.95, 2, Math.PI / 2]]) { const b = add(box(w, 0.16, 0.05), new THREE.MeshStandardMaterial({ color: '#4b2d20', roughness: 0.6 }), x, 0.08, z, ROOM); b.rotation.y = r; }
// fixed furniture
for (const [x, z] of [[-3.4, -2.6], [0, -2.6], [3.4, -2.6], [-3.4, 1.2], [3.4, 1.2]]) put('pendant-ceiling-light', { y: 1.35 }, x, z, 0, { y: RH - 1.35 }, ROOM);
const desk = put('reception-desk', { x: 2.7 }, 0, -3.7, 0, {}, ROOM), deskTop = desk.userData.size.y;
const register = put('retail-cash-register', { x: 0.55 }, 0.85, -3.6, 0, { y: deskTop * 0.8 }, ROOM);
put('potted-areca-palm', { y: 1.9 }, -6.1, -4.1, 0, {}, ROOM); put('potted-areca-palm', { y: 1.9 }, 6.2, -4.1, 2, {}, ROOM);
put('self-service-touchscreen-kiosk', { y: 1.8 }, -4.6, -4.4, 0.2, {}, ROOM); put('outdoor-vending-machine', { y: 1.95 }, 4.5, -4.4, -0.1, {}, ROOM);
put('metal-street-trash-can', { y: 1.0 }, 2.9, -4.4, 0, {}, ROOM);
for (const x of [-2.6, 2.6]) put('framed-painting', { x: 1.1 }, x, -4.9, 0, { y: 2.1 }, ROOM);
// wall clock: mint body, with our own dial and moving hands on top
const clock = put('round-classroom-wall-clock', { x: 1.25 }, 0, -4.85, 0, { y: 2.45 }, ROOM); const CLK = new THREE.Group(); { const s = clock.userData.size; CLK.position.set(0, s.y / 2, s.z / 2 + 0.012); clock.add(CLK);
  const [c, g] = cv(512, 512); g.translate(256, 256); g.fillStyle = '#fbfaf5'; g.beginPath(); g.arc(0, 0, 256, 0, 7); g.fill(); for (let i = 0; i < 60; i++) { g.save(); g.rotate(i * Math.PI / 30); g.fillStyle = '#1c1c20'; const b = i % 5 === 0; g.fillRect(b ? -7 : -2.5, -238, b ? 14 : 5, b ? 46 : 20); g.restore(); }
  add(new THREE.CircleGeometry(s.x * 0.40, 48), new THREE.MeshStandardMaterial({ map: P.tex(c), roughness: 0.6 }), 0, 0, 0, CLK, { cast: false }); }
const hand = (w, l, c, z) => { const g = new THREE.Group(); g.position.z = z; CLK.add(g); add(box(w, l, 0.008), new THREE.MeshStandardMaterial({ color: c, roughness: 0.5 }), 0, l * 0.4, 0, g, { cast: false }); return g; };
const hH = hand(0.045, 0.27, '#1b1b1f', 0.01), hM = hand(0.032, 0.40, '#1b1b1f', 0.02);

// before: soft sofas
const SOFAS = new THREE.Group(); ROOM.add(SOFAS);
const sofaA = put('beige-three-seat-sofa', { x: 2.3 }, 0, 1.4, 0, {}, SOFAS);
put('chesterfield-sofa', { x: 2.2 }, -1.9, -1.1, 0.25, {}, SOFAS); put('blue-velvet-sofa', { x: 2.2 }, 1.9, -1.1, -0.25, {}, SOFAS);
put('beige-three-seat-sofa', { x: 2.2 }, -4.8, 0.6, 0.6, {}, SOFAS); put('chesterfield-sofa', { x: 2.2 }, 4.8, 0.6, -0.6, {}, SOFAS);
// after: bistro tables with hard folding chairs
const TABLES = [[-1.35, -1.9], [1.35, -1.9], [-4.1, -1.9], [4.1, -1.9], [-1.35, 0.5], [1.35, 0.5], [-4.1, 0.5], [4.1, 0.5]];
const TAB = new THREE.Group(), CHS = new THREE.Group(); ROOM.add(TAB, CHS);
const chairs = [], meals = [];
TABLES.forEach(([x, z], i) => { put('cafe-bistro-table', { y: 0.76 }, x, z, i, {}, TAB);
  for (const s of [-1, 1]) chairs.push(put('metal-folding-chair', { y: 0.92 }, x + s * 0.5, z - 0.55, -s * 0.12, {}, CHS));
  const m = new THREE.Group(); m.position.set(x, 0.765, z); TAB.add(m); meals.push(m); put('classic-cheeseburger', { x: 0.2 }, -0.2, 0.1, i, {}, m); put('french-fries-carton', { y: 0.2 }, 0.02, 0.02, 0.4, {}, m); put('fast-food-drink-cup', { y: 0.27 }, 0.24, 0.06, 0, {}, m); });
const heroChair = put('metal-folding-chair', { y: 0.95 }, 0, 2.2, 0, {}, ROOM);
const heroSofa = put('chesterfield-sofa', { x: 2.2 }, 0, 2.1, 0, {}, ROOM);
// painting kit
const KIT = new THREE.Group(); ROOM.add(KIT); put('step-ladder', { y: 1.9 }, -4.0, -4.1, 0.5, {}, KIT);
const bucket = (x, z, c) => { const b = put('metal-paint-bucket', { y: 0.52 }, x, z, 0.4, {}, KIT); const s = b.userData.size; const d = add(new THREE.CircleGeometry(0.135, 28), new THREE.MeshStandardMaterial({ color: c, roughness: 0.25 }), 0, 0.345, 0, b, { cast: false }); d.rotation.x = -Math.PI / 2; return b; };
bucket(-1.75, -3.2, RED); bucket(-1.2, -2.95, YEL); bucket(1.3, -2.8, YEL);
const roller = put('paint-roller', { y: 0.95 }, 0, -4.4, 0, {}, KIT), rollerY = put('paint-roller', { y: 0.95 }, 0, 0, 0, {}, KIT);
// wet paint on the roller drum: a sleeve fitted to the model's own drum
const sleeve = (r, c) => { r.updateMatrixWorld(true); const inv = r.matrixWorld.clone().invert(), H = r.userData.size.y, b = new THREE.Box3(), v = new THREE.Vector3(), pts = [];
  r.traverse((o) => { if (!o.isMesh) return; const pa = o.geometry.attributes.position, mw = new THREE.Matrix4().multiplyMatrices(inv, o.matrixWorld); for (let i = 0; i < pa.count; i++) { v.fromBufferAttribute(pa, i).applyMatrix4(mw); if (v.y > H * 0.9) pts.push(v.clone()); } });
  b.setFromPoints(pts); const w = (b.max.x - b.min.x), cx = (b.max.x + b.min.x) / 2, cz = (b.max.z + b.min.z) / 2, rad = H * 0.137;
  const m = add(new THREE.CylinderGeometry(rad, rad, w * 0.9, 28), new THREE.MeshStandardMaterial({ color: c, roughness: 0.25 }), cx - w * 0.02, H - rad * 0.98, cz, r); m.rotation.z = Math.PI / 2; };
sleeve(roller, RED); sleeve(rollerY, YEL);
// money
const CASH = new THREE.Group(); ROOM.add(CASH); const bundles = [];
for (let p = 0; p < 3; p++) for (let k = 0; k < 9; k++) { const b = put('stack-of-cash-banknotes', { x: 0.62 }, [0, -0.78, 0.78][p] + Math.sin(k * 5 + p) * 0.02, [-2.35, -2.5, -2.5][p], Math.sin(k * 3.3 + p) * 0.1, {}, CASH); b.userData.p = p; b.userData.i = k; bundles.push(b); }
const coins = []; { const r = P.rng(5); for (let i = 0; i < 26; i++) { const c = put('gold-coin', { y: 0.17 }, (r() - 0.5) * 3.0, -3.0 + r() * 2.6, 0, {}, CASH); c.userData.r = [r(), r(), r()]; coins.push(c); } }

// ===== the street (centre x = 100) =====
plane(400, 8, mAsph, 100, 0.0, 11, 5, EXT); plane(400, 6.4, mPave, 100, 0.12, 3.8, 3, EXT); plane(400, 40, mPave, 100, 0.11, -19, 3, EXT); plane(400, 40, mPave, 100, 0.12, 35, 3, EXT);
const curbM = new THREE.MeshStandardMaterial({ color: '#a9a6a0', roughness: 0.9 }); add(box(400, 0.14, 0.25), curbM, 100, 0.07, 7, EXT); add(box(400, 0.14, 0.25), curbM, 100, 0.07, 15, EXT);
for (let x = -60; x < 260; x += 5) plane(2.4, 0.16, new THREE.MeshStandardMaterial({ color: '#ece8da', roughness: 0.8 }), x, 0.012, 11, 4, EXT);
put('restaurant-building', { x: 13 }, 100, -4.6, 0, { y: 0.1 }, EXT);
put('corner-cafe-building', { y: 9 }, 100, 22.4, Math.PI, { y: 0.1 }, EXT);
for (const [x, z, r] of [[82, -7, 0], [118, -7, 0], [138, -7, 0], [62, -7, 0], [82, 26, Math.PI], [118, 26, Math.PI], [138, 26, Math.PI], [62, 26, Math.PI]]) put('downtown-storefront-row', { x: 16 }, x, z, r, { y: 0.1 }, EXT);
for (const x of [91.5, 108.5, 126, 74]) { put('elm-tree', { y: 6.5 }, x, 5.6, x, { y: 0.1 }, EXT); put('elm-tree', { y: 6.5 }, x + 1, 17.4, x + 2, { y: 0.1 }, EXT); }
for (const x of [94.6, 105.4]) put('double-arm-street-lamp', { y: 6 }, x, 6.4, 0, { y: 0.1 }, EXT);
put('vintage-yellow-taxi', { z: 4.8 }, 110, 9, Math.PI / 2, {}, EXT); put('blue-sedan-car', { z: 4.6 }, 89.5, 12.9, -Math.PI / 2, {}, EXT); put('blue-sedan-car', { z: 4.6 }, 121, 12.9, -Math.PI / 2, {}, EXT);
put('metal-street-trash-can', { y: 1.1 }, 103.6, 6.1, 0, { y: 0.12 }, EXT); put('wooden-park-bench', { x: 1.9 }, 95.6, 3.2, 0.3, { y: 0.12 }, EXT);
const thrown = ['beige-three-seat-sofa', 'blue-velvet-sofa', 'chesterfield-sofa'].map((n) => put(n, { x: 2.3 }, 100, 0, 0, {}, EXT));
const rivalSofas = [[98.0, 16.6, Math.PI + 0.35, 'blue-velvet-sofa'], [102.4, 16.6, Math.PI - 0.35, 'chesterfield-sofa']].map(([x, z, r, n]) => put(n, { x: 2.2 }, x, z, r, { y: 0.12 }, EXT));

// ===== inside the brain (centre x = -100): red and yellow halves =====
plane(40, 40, mFloor, -100, 0, 0, 2.4, BRAIN); { const a = wallPlane(30, 18, wallC(RED, 0.6), -110.6, 9, -9, Math.PI / 4, BRAIN, 4), b = wallPlane(30, 18, wallC(YEL, 0.6, 2.3), -89.4, 9, -9, -Math.PI / 4, BRAIN, 4); }
const brain = put('anatomical-human-brain', { x: 1.75 }, -100, 0, 0, {}, BRAIN);
const orbA = [['classic-cheeseburger', { x: 0.75 }], ['french-fries-carton', { y: 0.8 }], ['fast-food-drink-cup', { y: 0.9 }], ['classic-cheeseburger', { x: 0.75 }], ['french-fries-carton', { y: 0.8 }]].map(([n, f]) => put(n, f, -100, 0, 0, {}, BRAIN));
const orbB = [0, 1, 2, 3].map(() => put('stopwatch', { y: 0.95 }, -100, 0, 0, {}, BRAIN));
const pop1 = (t) => { t = Math.max(0, Math.min(1, t)) - 1; return t * t * (2.7 * t + 1.7) + 1; };

function worldState(W, f) {
  EXT.visible = W.set === 'ext'; ROOM.visible = W.set === 'room'; BRAIN.visible = W.set === 'brain';
  if (W.set === 'ext') { thrown.forEach((o, i) => { const s = W.thrown && W.thrown[i]; o.visible = !!s; if (s) { o.position.set(...s.p); o.rotation.set(s.r[0], s.r[1], s.r[2]); o.scale.set(1 + (s.q || 0), 1 - (s.q || 0), 1 + (s.q || 0)); } }); rivalSofas.forEach((o) => { o.visible = !!W.rival; }); return; }
  if (W.set === 'brain') { const B = W.brain; brain.position.set(-100, B.y, -1); brain.rotation.y = B.yaw; brain.scale.setScalar(B.s);
    const orb = (L, k, r, sp, y0, ph) => L.forEach((o, i) => { const a = ph + i / L.length * Math.PI * 2 + sp, s = Math.max(0.001, pop1(k * 1.6 - i * 0.12)); o.visible = k > 0 && k * 1.6 > i * 0.12; o.position.set(-100 + Math.cos(a) * r, y0 + 0.28 * Math.sin(a * 2 + i), -1 + Math.sin(a) * r * 0.75); o.scale.setScalar(s); o.rotation.set(0, 0.5 * Math.sin(a), 0.22 * Math.sin(f * 0.13 + i)); });
    orb(orbA, B.food, 1.62, B.spin, B.y + 0.35, 0); orb(orbB, B.time, 1.75, -B.spin * 1.7, B.y - 0.55, 0.5); return; }
  pRed.userData.uP.value = W.red * 15.4 - 0.6; pYel.userData.uP.value = W.yel * 15.4 - 0.6; pYelS.userData.uP.value = W.yelS * 15.4 - 0.6;
  SOFAS.visible = !!W.sofas; if (W.sofaA) { sofaA.position.set(...W.sofaA.p); sofaA.rotation.z = W.sofaA.r || 0; }
  TAB.visible = !!W.tables; CHS.visible = !!W.chairs; TAB.children.forEach((o) => { o.visible = !W.cash || Math.abs(o.position.x) > 3; }); chairs.forEach((o, i) => { const y = W.chairs ? W.chairs(i) : 0; o.visible = y < 6 && (!W.cash || Math.abs(o.position.x) > 3); o.position.y = y; });
  meals.forEach((m) => { m.visible = W.meal > 0 && (!W.cash || Math.abs(m.position.x) > 3); m.scale.setScalar(1); m.children[0].scale.setScalar(Math.max(0.01, W.meal || 0.01)); });
  heroChair.visible = !!W.hero; if (W.hero) { heroChair.position.set(...W.hero.p); heroChair.rotation.set(0, W.hero.yaw || 0, W.hero.r || 0); heroChair.scale.setScalar(W.hero.s ?? 1); }
  heroSofa.visible = !!W.hsofa; if (W.hsofa) { heroSofa.position.set(...W.hsofa.p); heroSofa.rotation.z = W.hsofa.r || 0; }
  KIT.visible = !!W.kit; if (W.kit) { roller.visible = !!W.roller; if (W.roller) { roller.position.set(...W.roller.p); roller.rotation.z = W.roller.r; } rollerY.visible = !!W.rollerY; if (W.rollerY) { rollerY.position.set(...W.rollerY.p); rollerY.rotation.set(0, W.rollerY.yaw || 0, W.rollerY.r); } }
  const min = W.min ?? 610; hM.rotation.z = -min / 60 * Math.PI * 2; hH.rotation.z = -min / 720 * Math.PI * 2; clock.visible = W.clock !== false;
  desk.visible = register.visible = W.desk !== false;
  CASH.visible = !!W.cash; if (W.cash) { bundles.forEach((b) => { const t = W.cash.pile(b.userData.p, b.userData.i); b.visible = t > 0; b.position.y = b.userData.i * 0.112 + (1 - Math.min(1, t)) * 1.4; });
    coins.forEach((c) => { const [a, b2, d] = c.userData.r, t = (f - W.cash.rain) / 30 - a * 0.9; c.visible = f >= W.cash.rain && t > 0; if (c.visible) { const y = 4.2 - 1.0 * t - 4.2 * t * t; c.position.y = Math.max(0.02, y); if (y > 0.02) c.rotation.set(t * 9 * b2 + a * 6, t * 11 * d, 0); else c.rotation.set(-Math.PI / 2, 0, a * 6); } }); }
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
  if (REAL) { const envI = L.night ? 0.08 : (L.env ?? 0.6); scene.traverse((o) => { if (o.material && o.material.isMeshStandardMaterial) o.material.envMapIntensity = envI; }); scene.environmentIntensity = envI; }
  sun.color.set(L.sun); sun.intensity = L.sunI;
  scene.fog.color.set(L.fog); scene.fog.near = L.fogNear; scene.fog.far = L.fogFar;
  skyU.top.value.set(L.skyTop); skyU.hor.value.set(L.skyHor); skyU.sunCol.value.set(L.sunDisc || '#000'); skyU.sunSize.value = L.sunSize || 0;
  inkU.sat.value = L.sat; inkU.gain.value.set(L.gain || '#ffffff'); inkU.lift.value.set(L.lift || '#000000');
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
