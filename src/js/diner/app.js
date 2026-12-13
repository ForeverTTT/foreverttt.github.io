// Diner: the same page, visited as a small restaurant. 47 GLB models (assets/diner/, built by tools/diner-models/)
// make the room; five stations, hover / click, each object's own little move, and a menu book that shows
// the site's own nodes. Every word of content is read from ../index.html, so the three versions cannot drift apart.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as BGU from 'three/addons/utils/BufferGeometryUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { OutlinePass } from 'three/addons/postprocessing/OutlinePass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

const ROOT = '../';                                        // this page lives in /diner/, the site's files one level up
const $ = (s) => document.querySelector(s);
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1);
const PI = Math.PI, clamp = THREE.MathUtils.clamp, lerp = THREE.MathUtils.lerp;
const FLOOR = 0.38, TABLE = FLOOR + 0.76, CTOP = FLOOR + 1.04, CX = 1.6, PZ = -1.6;

// ---------------------------------------------------------------- models
// key: [file, top-level nodes that stay separate because they move or get picked]
const DEF = {
  store: ['A1_storefront_v2', /^(Door_[LR]|RoofArches|PylonArches|Ceiling)$/], street: ['A2_street'], post: ['A3_signpost', /^Sign_\d$/],
  shell: ['A4_interior', /^CeilFan/], counter: ['A5_counter'], boards: ['A6_boards', /^(Cell_\d+|ScreenDots)$/],
  pass: ['A7_pass', /^HeatGlow_\d$/], booth: ['B1_booth'], table: ['B2_table'], lamp: ['B3_lamp'], chair: ['B4_chair'],
  cork: ['B5_corkboard'], menu: ['C1_menu_v2', /^Page_\d$/], tray: ['C2_tray'], liner: ['C3_liner'], tnum: ['C4_tablenumber', /^Plate$/],
  frame: ['D1_photoframe', /^Frame$/], soda: ['D2_sodafountain', /^Tap_\d$/], pumps: ['D3_saucepumps', /^Pump_\d$/],
  flags: ['D4_flagpicks', /^Flag_\d$/], clock: ['D5_wallclock', /^Clock$/], tclock: ['D6_timeclock', /^Lever$/],
  rack: ['D7_cardrack', /^Card_\d$/], ticket: ['D8_ticket'], recipe: ['D9_recipebox', /^(Lid|Card_\d)$/],
  awards: ['D10_awards', /^Award_\d$/], cloche: ['D11_cloche', /^Cloche$/], jukebox: ['D12_jukebox', /^(Neon_\d|Record|Tonearm|Spare_\d)$/],
  polaroid: ['D13_polaroid', /^Photo$/], skis: ['D14_skis', /^Skis$/], notebook: ['D15_notebook', /^(Cover|Band)$/],
  robot: ['D16_robot', /^Head$/], bell: ['D17_bellprinter', /^(Button|Receipt)$/],
  mealbox: ['E1_mealbox', /^(Lid|Layer_\d)$/], popcorn: ['E2_popcorn', /^Pop_\d$/], shake: ['E3_milkshake', /^Straw_\d$/],
  coffee: ['E4_coffee'], pretzel: ['E5_pretzel'], cone: ['E6_cone'], rings: ['E7_onionrings', /^Ring_\d$/], bag: ['E8_bag', /^Pin$/],
  neon: ['F1_neon'], plant: ['F2_plant'], slamp: ['F3_streetlamp'], bits: ['F4_tablebits'], burger: ['F5_burgerfries'], bin: ['F6_recycling'],
};

function flags(o) {
  if (!o.isMesh) return;
  const m = o.material;
  if (m.transparent) m.depthWrite = false;
  if (m.name === 'Glass' && !m.userData.clear) { m.userData.clear = 1; m.opacity = Math.min(m.opacity, 0.16); m.roughness = 0.08; }   // clear enough to see the room through
  o.castShadow = !m.transparent;
  o.receiveShadow = !m.transparent;
}

// Everything that never moves is baked into one mesh per material; the named nodes are kept, and the many small
// meshes inside each of them are merged too (except the few inner nodes that move on their own).
const INNER = /^(Hand(Hour|Minute|Second)|Eye_[LR]|Photo)$/;
const _m = new THREE.Matrix4();
function baked(o, matrix) {
  let g = o.geometry.clone();
  for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'uv') g.deleteAttribute(k);
  if (!g.attributes.normal) g.computeVertexNormals();
  if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
  if (!g.index) g = BGU.mergeVertices(g);
  g.applyMatrix4(matrix);
  if (matrix.determinant() < 0) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) { const t = ix[i]; ix[i] = ix[i + 2]; ix[i + 2] = t; } }
  return g;
}
function gather(o, top, inv, buckets, gone) {
  if (o !== top && INNER.test(o.name)) return;
  if (o.isMesh && !(inv && o.children.length)) {
    const m = inv ? _m.multiplyMatrices(inv, o.matrixWorld) : o.matrixWorld;
    if (!buckets.has(o.material)) buckets.set(o.material, []);
    buckets.get(o.material).push(baked(o, m));
    gone.push(o);
  }
  for (const c of o.children) gather(c, top, inv, buckets, gone);
}
function emit(buckets, parent) {
  for (const [m, gs] of buckets) {
    const mesh = new THREE.Mesh(gs.length > 1 ? BGU.mergeGeometries(gs, false) : gs[0], m);
    mesh.name = 'merged:' + m.name;
    flags(mesh);
    parent.add(mesh);
  }
}
function prepare(root, dyn) {
  root.updateMatrixWorld(true);
  const proto = new THREE.Group(), buckets = new Map();
  for (const child of [...root.children]) {
    if (dyn && dyn.test(child.name)) {
      proto.add(child);
      if (!child.isMesh) {
        const inner = new Map(), gone = [];
        gather(child, child, new THREE.Matrix4().copy(child.matrixWorld).invert(), inner, gone);
        if (gone.length > 1) { gone.forEach((o) => o.removeFromParent()); emit(inner, child); }
      }
      child.traverse(flags);
      continue;
    }
    gather(child, child, null, buckets, []);
  }
  emit(buckets, proto);
  return proto;
}

// ---------------------------------------------------------------- renderer
const canvas = $('#c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.25));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;                   // redrawn only while something is moving
renderer.toneMapping = THREE.ACESFilmicToneMapping;
const scene = new THREE.Scene();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(52, 1, 0.05, 200);
const world = new THREE.Group();
scene.add(world);

// --- sky: a gradient dome, so the horizon can glow
const skyU = { top: { value: new THREE.Color() }, mid: { value: new THREE.Color() }, hor: { value: new THREE.Color() } };
const sky = new THREE.Mesh(new THREE.SphereGeometry(150, 32, 16), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, uniforms: skyU,
  vertexShader: 'varying vec3 d; void main(){ d = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform vec3 top, mid, hor; varying vec3 d; void main(){ float h = normalize(d).y; vec3 c = mix(hor, mid, smoothstep(-0.03, 0.2, h)); c = mix(c, top, smoothstep(0.16, 0.7, h)); gl_FragColor = vec4(c, 1.0); }',
}));
sky.renderOrder = -1;
scene.add(sky);

// --- lights: one low key light that casts the shadows, a dim sky fill, and the lamps of the place itself
const hemi = new THREE.HemisphereLight(0xffffff, 0xffffff, 1);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffffff, 1);
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
Object.assign(sun.shadow.camera, { left: -19, right: 19, top: 19, bottom: -19, near: 1, far: 70 });
sun.shadow.bias = -0.0003;
sun.shadow.normalBias = 0.03;
scene.add(sun);
const lamps = [];
function pointLamp(x, y, z, i, color = 0xffd9a0, dist = 9) {
  const p = new THREE.PointLight(color, i, dist, 1.7);
  p.position.set(x, y, z);
  p.userData.i = i;
  scene.add(p);
  lamps.push(p);
}
function spotLamp(x, y, z, i, angle, dist, color = 0xffd9a0, map = 512) {     // these throw real shadows: a pool of light under each lamp
  const p = new THREE.SpotLight(color, i, dist, angle, 0.75, 1.5);
  p.position.set(x, y, z);
  p.target.position.set(x, 0, z);
  p.userData.i = i;
  p.castShadow = true;
  p.shadow.mapSize.set(map, map);
  p.shadow.camera.near = 0.15;
  p.shadow.bias = -0.002;
  p.shadow.normalBias = 0.02;
  scene.add(p, p.target);
  lamps.push(p);
}
const beamTex = (() => {
  const c = document.createElement('canvas');
  c.width = 4; c.height = 128;
  const g = c.getContext('2d'), gr = g.createLinearGradient(0, 0, 0, 128);
  gr.addColorStop(0, '#fff'); gr.addColorStop(0.5, '#555'); gr.addColorStop(1, '#000');
  g.fillStyle = gr; g.fillRect(0, 0, 4, 128);
  return new THREE.CanvasTexture(c);
})();
const beams = [];
function beam(x, yTop, z, h, r, o = 0.16, color = 0xffd08a) {     // a soft cone of light under a lamp
  const m = new THREE.Mesh(new THREE.CylinderGeometry(0.07, r, h, 40, 1, true),
    new THREE.MeshBasicMaterial({ color, map: beamTex, transparent: true, opacity: o, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  m.position.set(x, yTop - h / 2, z);
  m.userData.o = o;
  scene.add(m);
  beams.push(m);
}
// pendants over the three tables, the counter, the kitchen behind the pass, the jukebox corner, the doorway, the street lamp
for (const [x, z] of [[-2.42, 2.15], [-2.42, 0.55], [3.0, 1.5]]) { spotLamp(x, 2.1, z, 2.5, 0.85, 5); beam(x, 2.02, z, 0.9, 0.62, 0.1); }
pointLamp(CX, 2.7, 0.7, 4.6);
pointLamp(CX, 2.3, -2.4, 4, 0xffa860, 6);
pointLamp(-2.6, 2.55, -1.3, 5.5, 0xffcf8a);
pointLamp(0, 2.75, 4.4, 7, 0xffc98a, 7);
spotLamp(4.2, 3.7, 6.9, 34, 0.95, 10, 0xffe2b0, 1024);
beam(4.2, 3.62, 6.9, 3.6, 2.0, 0.045, 0xffdfa8);

// --- stars for the night sky
const stars = (() => {
  const n = 320, pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const a = Math.random() * PI * 2, h = 0.06 + 0.94 * Math.random(), r = Math.sqrt(1 - h * h);
    pos.set([Math.cos(a) * r * 140, h * 140, Math.sin(a) * r * 140], i * 3);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const p = new THREE.Points(g, new THREE.PointsMaterial({ color: 0xdfe8ff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0, depthWrite: false }));
  scene.add(p);
  return p;
})();

// each mood: the sky, the key light, the fill outdoors and indoors (hemi / hemiIn ...), and how hard the lamps of the place work
const MOODS = {
  dusk: { name: '黄昏', top: 0x121a40, mid: 0x4d4682, hor: 0xff9b63, sky: 0x7384c8, ground: 0x3b2a3c, hemi: 0.5, hemiIn: 0.2, sun: 0xff9452, sunI: 2.5, at: [-16, 6.5, 10], env: 0.14, envIn: 0.08, exp: 1.15, expIn: 1.28, glow: 1.6, lamps: 1, beams: 1, bloom: 0.22, thr: 1.45, arch: 1.25, vig: 0.75, stars: 0 },
  night: { name: '夜晚', top: 0x03050f, mid: 0x0a1233, hor: 0x1c2a5e, sky: 0x4a5fa8, ground: 0x12121f, hemi: 0.16, hemiIn: 0.1, sun: 0x9db4ff, sunI: 0.5, at: [10, 18, 12], env: 0.05, envIn: 0.05, exp: 1.3, expIn: 1.4, glow: 1.9, lamps: 1.25, beams: 1.5, bloom: 0.3, thr: 1.3, arch: 1.6, vig: 1, stars: 0.9 },
  day: { name: '白天', top: 0x5fa8e6, mid: 0xbfe1f6, hor: 0xeef7fc, sky: 0xfff4e2, ground: 0xc9a680, hemi: 1.05, hemiIn: 1.0, sun: 0xfff0d8, sunI: 2.6, at: [-9, 17, 14], env: 0.5, envIn: 0.5, exp: 0.82, expIn: 0.82, glow: 1, lamps: 0.3, beams: 0, bloom: 0.12, thr: 1.6, arch: 0, vig: 0, stars: 0 },
};
const glowMats = new Set(), archMats = [];
let moodName = 'dusk', bloom = null, inside = 0;
function applyZone() {                                     // indoors the sky fill drops away and the lamps carry the room
  const m = MOODS[moodName];
  hemi.intensity = lerp(m.hemi, m.hemiIn, inside);
  scene.environmentIntensity = lerp(m.env, m.envIn, inside);
  renderer.toneMappingExposure = lerp(m.exp, m.expIn, inside);
}
function setMood(name) {
  const m = MOODS[moodName = name];
  skyU.top.value.set(m.top); skyU.mid.value.set(m.mid); skyU.hor.value.set(m.hor);
  hemi.color.set(m.sky); hemi.groundColor.set(m.ground);
  sun.color.set(m.sun); sun.intensity = m.sunI; sun.position.set(...m.at);
  applyZone();
  stars.material.opacity = m.stars; stars.visible = m.stars > 0;
  $('#vig').style.opacity = m.vig;
  $('#mood').textContent = m.name;
  lamps.forEach((l) => { l.intensity = l.userData.i * m.lamps; });
  beams.forEach((b) => { b.visible = m.beams > 0; b.material.opacity = b.userData.o * m.beams; });
  glowMats.forEach((g) => { g.emissiveIntensity = g.userData.now = g.userData.e0 * (/CellGlow|ScreenGlow|BoardFace|ShadeInside/.test(g.name) ? Math.min(m.glow, 0.4) : /HeatGlow|SpotGlow/.test(g.name) ? Math.min(m.glow, 0.45) : m.glow); });
  archMats.forEach((g) => { g.emissiveIntensity = m.arch; });
  if (bloom) { bloom.strength = m.bloom; bloom.threshold = m.thr; }
  renderer.shadowMap.needsUpdate = true;
}

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { samples: 4, type: THREE.HalfFloatType }));
composer.addPass(new RenderPass(scene, camera));
const outline = new OutlinePass(new THREE.Vector2(4, 4), scene, camera);
outline.edgeStrength = 5;
outline.edgeThickness = 1.6;
outline.edgeGlow = 0.2;
outline.visibleEdgeColor.set(0xffc72c);
outline.hiddenEdgeColor.set(0x8a6a10);
composer.addPass(outline);
bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.22, 0.4, 1.45);
composer.addPass(bloom);
composer.addPass(new OutputPass());

function resize() {
  const w = innerWidth, h = innerHeight;
  renderer.setSize(w, h, false);
  composer.setPixelRatio(renderer.getPixelRatio());
  composer.setSize(w, h);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
addEventListener('resize', resize);
resize();

// ---------------------------------------------------------------- tweens and little movers
const tweens = new Set();
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const lin = (t) => t;
const outBack = (t) => 1 + 2.70158 * Math.pow(t - 1, 3) + 1.70158 * Math.pow(t - 1, 2);
const bump = (u) => Math.sin(PI * clamp(u, 0, 1));
const seg = (u, a, b) => clamp((u - a) / (b - a), 0, 1);
function tw(dur, fn, e = ease, delay = 0) { return new Promise((res) => tweens.add({ t: -delay, dur, fn, e, res })); }
function stepTweens(dt) {
  for (const w of tweens) {
    w.t += dt;
    if (w.t < 0) continue;
    const k = Math.min(w.t / w.dur, 1);
    w.fn(w.e(k), k);
    if (k >= 1) { tweens.delete(w); w.res(); }
  }
}
const rest = new WeakMap(), _q = new THREE.Quaternion();
const R0 = (n) => rest.get(n) || rest.set(n, { p: n.position.clone(), q: n.quaternion.clone(), s: n.scale.clone() }).get(n);
const turn = (n, ax, a) => n.quaternion.copy(R0(n).q).multiply(_q.setFromAxisAngle(ax, a));
const move = (n, x, y, z) => { const r = R0(n); n.position.set(r.p.x + x, r.p.y + y, r.p.z + z); };
const size = (n, x, y = x, z = x) => { const r = R0(n); n.scale.set(r.s.x * x, r.s.y * y, r.s.z * z); };
const N = (g, name) => { const n = g.getObjectByName(name); if (!n) console.warn('missing node', name); return n; };
const NS = (g, base, n) => Array.from({ length: n }, (_, i) => N(g, base + (i + 1)));
const centre = (o) => new THREE.Box3().setFromObject(o).getCenter(V());

const puffGeo = new THREE.SphereGeometry(1, 10, 8);
function puff(p, { n = 6, color = 0xffffff, up = 0.22, spread = 0.05, r = 0.02, dur = 1.2 } = {}) {
  for (let i = 0; i < n; i++) {
    const m = new THREE.Mesh(puffGeo, new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, depthWrite: false }));
    const dx = (Math.random() - 0.5) * spread * 2, dz = (Math.random() - 0.5) * spread * 2;
    world.add(m);
    tw(dur, (e, k) => {
      m.position.set(p.x + dx * k, p.y + up * k, p.z + dz * k);
      m.scale.setScalar(r * (0.5 + k * 1.8));
      m.material.opacity = 0.75 * Math.sin(PI * Math.min(1, k * 1.15));
    }, lin, i * 0.09).then(() => world.remove(m));
  }
}

// ---------------------------------------------------------------- textures drawn or loaded here
const texLoader = new THREE.TextureLoader();
function photoPlane(mesh, url) {
  mesh.geometry.computeBoundingBox();
  const b = mesh.geometry.boundingBox, w = b.max.x - b.min.x, h = b.max.y - b.min.y;
  const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.55 });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat);
  p.position.set((b.min.x + b.max.x) / 2, (b.min.y + b.max.y) / 2, b.max.z + 0.0006);
  mesh.add(p);
  texLoader.load(url, (t) => {
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 8;
    const ia = t.image.width / t.image.height, pa = w / h;      // cover the plane without stretching
    if (ia > pa) { t.repeat.x = pa / ia; t.offset.x = (1 - t.repeat.x) / 2; } else { t.repeat.y = ia / pa; t.offset.y = (1 - t.repeat.y) / 2; }
    mat.map = t;
    mat.needsUpdate = true;
  });
  return p;
}
function canvasTex(w, h, draw) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
}
const FONT = '"Jost", "PingFang SC", "Microsoft YaHei", sans-serif';
function textPlane(w, h, draw, px = 1800) {
  const t = canvasTex(Math.round(w * px), Math.round(h * px), draw);
  return new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false }));
}

// ---------------------------------------------------------------- the site's own content
let D = null;
const q = (s) => D.querySelector(s);
const ch = (s, ...ix) => ix.reduce((n, i) => n && n.children[i], typeof s === 'string' ? q(s) : s);
const SEC = [['00', 'Hero', 'hero'], ['01', 'About', 'about'], ['02', 'Journey', 'journey'], ['03', 'Experience', 'experience'], ['04', 'Research', 'research'],
  ['05', 'Awards', 'awards'], ['06', 'Works', 'works'], ['07', 'Life', 'life'], ['08', 'Twin', 'twin'], ['09', 'Contact', 'contact']];
const clean = (s) => (s || '').replace(/\s+/g, ' ').trim();
const secTitle = (i) => clean(i === 0 ? q('#hero h1')?.textContent : q('#' + SEC[i][2] + ' h2')?.textContent);
const whole = (i) => (i === 0 ? [q('#hero .hero-copy')] : i === 6 ? [...q('#works').children, ...q('#works-more').children] : [...q('#' + SEC[i][2]).children]);
const heading = (nodes) => { for (const n of nodes) { const h = n && (n.matches('h1,h2,h3,h4') ? n : n.querySelector('h1,h2,h3,h4')); if (h) return clean(h.textContent); } return ''; };
function lead(nodes) {                                     // a block without a heading is named by its own first words ("语言", "框架与工具")
  for (const n of nodes) {
    const w = D.createTreeWalker(n, 4), out = [];
    for (let t; out.length < 3 && (t = w.nextNode());) { const x = clean(t.textContent); if (x) out.push(x); }
    if (out.length) return out[0].length >= 2 ? out[0].slice(0, 40) : out.join(' ').slice(0, 40);
  }
  return '';
}
const titleOf = (it) => { const ns = it.get().filter(Boolean); return (it.title && it.title()) || heading(ns) || lead(ns) || secTitle(it.sec); };
const labelOf = (it) => it.label || SEC[it.sec][0] + ' / ' + SEC[it.sec][1] + ' · ' + titleOf(it);
// the site is drawn light-on-dark; on the menu's paper the same marks are set in ink
const INK = [[/#E9EEF7/gi, '#14213D'], [/#C5CCDA/gi, '#2F3A5A'], [/#8B96AB/gi, '#5F6880'], [/#7E89A0/gi, '#7A6F5C'], [/#566079/gi, '#B9AD93'], [/#D9B77E/gi, '#D0241A'],
  [/#05070D/gi, '#FFF6E3'], [/#3B4254/gi, '#C9BFA6'], [/#0B1120|#0A0F1C/gi, '#EADFC6'], [/rgba\(233,\s*238,\s*247,/gi, 'rgba(20,33,61,'], [/rgba\(217,\s*183,\s*126,/gi, 'rgba(208,36,26,'],
  [/rgba\(17,\s*26,\s*46,\s*\.72\)/gi, 'rgba(255,255,255,.55)'], [/rgba\(10,\s*15,\s*28,\s*\.78\)/gi, 'rgba(255,255,255,.6)'], [/rgba\(5,\s*7,\s*13,/gi, 'rgba(255,246,227,'],
  [/rgba\(0,\s*0,\s*0,\s*\.45\)/gi, 'rgba(20,33,61,.2)'], [/filter:\s*saturate\([^;]*;?/gi, '']];
const ink = (st) => INK.reduce((v, [a, b]) => v.replace(a, b), st);
function fix(src) {
  const n = src.cloneNode(true);
  n.querySelectorAll('canvas, script').forEach((x) => x.remove());
  for (const e of [n, ...n.querySelectorAll('*')]) {
    e.classList.add('in');
    e.removeAttribute('hidden');
    for (const a of ['src', 'href', 'poster', 'srcset']) { const v = e.getAttribute(a); if (v && /^assets\//.test(v)) e.setAttribute(a, ROOT + v); }
    if (e.tagName === 'A') { const h = e.getAttribute('href'); if (h && h[0] === '#') { e.removeAttribute('href'); if (h.length > 1) { e.dataset.go = h.slice(1); e.style.cursor = 'pointer'; } } else if (h) e.target = '_blank'; }
    if (e.tagName === 'IMG') e.loading = 'eager';
    const st = e.getAttribute('style');
    if (st) e.setAttribute('style', ink(st.replace(/url\((['"]?)assets\//g, 'url($1' + ROOT + 'assets/').replace(/(min-)?height:\s*[^;]*v[h][^;]*;?/g, '')));
  }
  return n;
}

// ---------------------------------------------------------------- stations and the camera
const ST = [
  { name: '街道', pos: V(0, 2.5, 15.5), tgt: V(0, 3.5, 3.4), yaw: 0.5 },
  { name: '柜台', pos: V(CX, 2.05, 2.75), tgt: V(CX, 1.95, -1.5), yaw: 1.1 },
  { name: '卡座', pos: V(-3.1, 1.7, 2.1), tgt: V(-2.3, 1.2, 2.02), yaw: 1.1 },
  { name: '出餐口', pos: V(CX - 0.1, 2.16, 0.7), tgt: V(CX - 0.1, 1.92, -1.6), yaw: 1.2 },
  { name: '角落', pos: V(-1.2, 1.95, 0.3), tgt: V(-2.56, 1.62, -2.37), yaw: 1.1 },
];
let cur = 0, yaw = 0, pitch = 0, busy = true, mode = 'roam';
const cam = { pos: ST[0].pos.clone(), tgt: ST[0].tgt.clone() };
const sph = new THREE.Spherical();
function pose(i, y = yaw, p = pitch) {
  const s = ST[i], d = s.tgt.clone().sub(s.pos);
  sph.setFromVector3(d);
  sph.theta += y;
  sph.phi = clamp(sph.phi - p, 0.5, 2.6);
  return { pos: s.pos.clone(), tgt: s.pos.clone().add(d.setFromSpherical(sph)) };
}
let flying = 0;
function fly(to, dur, viaP = [], viaT = []) {
  const P = new THREE.CatmullRomCurve3([cam.pos.clone(), ...viaP, to.pos], false, 'centripetal');
  const T = new THREE.CatmullRomCurve3([cam.tgt.clone(), ...viaT, to.tgt], false, 'centripetal');
  flying++;                                                // a moving camera alone does not need the shadows redrawn
  return tw(dur, (e) => { P.getPoint(e, cam.pos); T.getPoint(e, cam.tgt); }).then(() => { flying--; });
}

// ---------------------------------------------------------------- items
const items = [];
function item(o) {
  o.targets = [].concat(o.t).filter(Boolean);
  o.targets.forEach((t) => { t.userData.item = o; });
  (o.also || []).forEach((t) => { t.userData.item = o; });
  o.grp = o.grp ?? o.sec;
  o.k = 0;
  items.push(o);
  return o;
}

// ---------------------------------------------------------------- build
const protos = {};
function put(key, x, y, z, ry = 0, s = 1, parent = world) {
  const g = protos[key].clone(true);
  g.position.set(x, y, z);
  g.rotation.y = ry;
  g.scale.setScalar(s);
  parent.add(g);
  return g;
}
const ambient = [];      // (t, dt) callbacks that run every frame
let doorK = 0, setDoor = () => {};
const menu = { g: null, pages: [], k: new Array(10).fill(0), spread: 0 };

function build() {
  // --- shell, street, fixed furniture
  const store = put('store', 0, 0, 0);
  N(store, 'Ceiling').visible = false;
  put('street', 0, 0, 0);
  const shell = put('shell', 0, 0, 0);
  shell.children.filter((c) => /^CeilFan/.test(c.name)).forEach((c) => { c.position.x += 0.4; c.position.z += 2.3; });   // clear of the menu boards
  const fan = N(shell, 'CeilFanRotor');
  ambient.push((t) => turn(fan, Y, t * 1.4));
  const post = put('post', -4.7, 0, 6.9, 0.25);
  put('slamp', 5.3, 0, 6.9);
  for (const z of [2.15, 0.55]) {
    put('table', -2.42, FLOOR, z, PI / 2);
    put('booth', -1.72, FLOOR, z, -PI / 2);
    put('booth', -3.12, FLOOR, z, PI / 2);
    put('lamp', -2.42, 3.095, z);
  }
  put('table', 3.0, FLOOR, 1.5);
  put('chair', 3.0, FLOOR, 0.87);
  put('chair', 3.0, FLOOR, 2.13, PI);
  put('lamp', 3.0, 3.095, 1.5);
  put('bin', 3.5, FLOOR, 2.55, -PI / 2);
  put('plant', -1.0, FLOOR, 2.75);
  put('bits', 3.0, TABLE, 1.5, 0.2);
  put('bits', -2.1, TABLE, 2.15, -PI / 2);
  put('burger', -2.42, TABLE, 0.55, -PI / 2 + 0.3);
  put('neon', -3.78, 2.38, 1.35, PI / 2);
  put('counter', CX, FLOOR, -0.3);
  const pass = put('pass', CX, FLOOR, PZ);
  const boards = put('boards', CX, 3.488, PZ + 0.16, 0, 0.8);
  NS(pass, 'HeatGlow_', 2).forEach((g, i) => ambient.push((t) => size(g, 1 + 0.06 * Math.sin(t * 2 + i))));

  // --- doors and their six stickers
  const doorL = N(store, 'Door_L'), doorR = N(store, 'Door_R');
  setDoor = (k) => { doorK = k; turn(doorL, Y, -1.78 * k); turn(doorR, Y, 1.78 * k); };
  const logos = ['tum', 'oxford', 'cuhksz', 'siemens', 'mercura', 'infineon'];
  const stickers = logos.map((name, i) => {
    const door = i < 3 ? doorL : doorR, s = i < 3 ? -1 : 1;
    const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.5, transparent: true });
    const p = new THREE.Mesh(new THREE.PlaneGeometry(0.24, 0.17), mat);
    p.position.set(-s * (0.3 + (i % 3) * 0.3), 1.12 + ((i % 3) === 1 ? 0.06 : 0), 0.022);
    p.rotation.z = (i % 2 ? 1 : -1) * 0.07;
    p.userData.rz = p.rotation.z;
    door.add(p);
    const img = new Image();
    img.onload = () => {
      mat.map = canvasTex(480, 340, (c, w, h) => {
        c.fillStyle = '#fff';
        c.beginPath(); c.roundRect(4, 4, w - 8, h - 8, 44); c.fill();
        const k = Math.min((w - 90) / img.width, (h - 90) / img.height);
        c.drawImage(img, (w - img.width * k) / 2, (h - img.height * k) / 2, img.width * k, img.height * k);
      });
      mat.needsUpdate = true;
    };
    img.src = ROOT + 'assets/img/logo_' + name + '.png';
    return p;
  });

  // --- 00 Hero
  const roof = N(store, 'RoofArches');
  for (const n of [roof, N(store, 'PylonArches')]) n.traverse((o) => { if (o.isMesh) { o.material = o.material.clone(); o.material.emissive.set(0xffa200); archMats.push(o.material); } });
  item({ id: 'sign', sec: 0, st: [0], t: roof, get: () => [q('#hero h1'), q('#hero p.x-sub')], kick: (u) => size(roof, 1 + 0.07 * bump(u)) });
  const signs = NS(post, 'Sign_', 2);
  const coords = () => [...D.querySelectorAll('#hero .x-chrome span')].find((e) => /°/.test(e.textContent));
  item({ id: 'post', sec: 0, st: [0], t: post, aside: true, get: () => [coords()], title: () => clean(coords()?.textContent),
    pose: (k) => { turn(signs[0], Y, 0.7 * k); turn(signs[1], Y, -0.7 * k); } });
  item({ id: 'stickers', sec: 0, st: [0], t: stickers, get: () => [q('#hero ul.facts')], title: () => clean([...(q('#hero ul.facts li')?.querySelectorAll('*') || [])].filter((e) => !e.children.length).map((e) => e.textContent).join(' ')),
    kick: (u) => stickers.forEach((p, i) => { p.rotation.z = p.userData.rz + 0.22 * Math.sin(u * 14 + i) * (1 - u); }) });
  const doorway = new THREE.Mesh(new THREE.BoxGeometry(2.44, 2.4, 0.04), new THREE.MeshBasicMaterial({ visible: false }));   // so a click between the doors still counts
  doorway.position.set(0, 1.56, 3.2);
  world.add(doorway);
  item({ id: 'door', sec: 0, st: [0], t: [doorL, doorR], also: [doorway], go: 1, get: () => [], title: () => clean(q('#hero .x-enter a')?.textContent) });

  // --- 06 Works: eight dishes in the bay window
  const riser = new THREE.Mesh(new THREE.BoxGeometry(2.1, 0.26, 0.34), new THREE.MeshStandardMaterial({ color: 0xfff1d6, roughness: 0.6 }));
  riser.position.set(2.74, 1.18, 3.56);
  riser.castShadow = riser.receiveShadow = true;
  world.add(riser);
  const dish = (key, i, back) => put(key, (back ? [2.06, 2.42, 2.98, 3.34] : [1.88, 2.36, 3.04, 3.52])[i], back ? 1.31 : 1.05, back ? 3.56 : 3.92, 0, 1.7);   // clear of the centre mullion
  const steam = (g, dy) => () => { const c = centre(g); puff(V(c.x, c.y + dy, c.z), { n: 7, up: 0.3, r: 0.035, spread: 0.04 }); };
  const E = [
    ['mealbox', 0, 1, (g) => { const lid = N(g, 'Lid'), ls = NS(g, 'Layer_', 3); return { pose: (k) => { turn(lid, X, 1.05 * (1 - k)); ls.forEach((l, i) => size(l, 1, 0.04 + 0.96 * outBack(seg(k, 0.25 + i * 0.12, 0.8 + i * 0.07)), 1)); } }; }],
    ['popcorn', 0, 0, (g) => { const ps = NS(g, 'Pop_', 3); return { kick: (u) => ps.forEach((p, i) => { const v = seg(u, i * 0.15, 0.6 + i * 0.15); move(p, 0, 0.14 * bump(v), 0); turn(p, X, v * 6); }) }; }],
    ['shake', 1, 1, (g) => { const a = N(g, 'Straw_1'), b = N(g, 'Straw_2'); return { pose: (k) => { turn(a, Z, -0.3 * k); turn(b, Z, 0.3 * k); } }; }],
    ['coffee', 1, 0, (g) => ({ kick: () => {}, once: steam(g, 0.14) })],
    ['pretzel', 2, 0, (g) => ({ kick: (u) => { g.position.y = 1.05 + 0.03 * bump(u); }, once: () => { const c = centre(g); puff(V(c.x, c.y + 0.22, c.z), { n: 9, up: -0.2, r: 0.008, spread: 0.1, dur: 0.7 }); } })],
    ['cone', 2, 1, (g) => ({ kick: (u) => { g.rotation.y = ease(u) * PI * 2; } })],
    ['rings', 3, 0, (g) => { const rs = NS(g, 'Ring_', 5); return { kick: (u) => rs.forEach((r, i) => size(r, 1 + 0.22 * bump(seg(u, (4 - i) * 0.14, (4 - i) * 0.14 + 0.42)))) }; }],
    ['bag', 3, 1, (g) => { const pin = N(g, 'Pin'); return { kick: (u) => { move(pin, 0, 0.09 * Math.abs(Math.sin(u * PI * 2)) * (1 - u * 0.5), 0); } }; }],
  ];
  E.forEach(([key, i, back, mk], n) => {
    const g = dish(key, i, back), a = mk(g);
    if (a.pose) a.pose(0);
    item({ id: key, sec: 6, st: [0], t: g, far: 1.1, dir: V((2.7 - g.position.x) * 0.7, back ? 0.24 : 0.36, 1), get: () => [q('#work-0' + (n + 1))], ...a });   // looked at square-on, through the window glass
  });

  // --- counter top
  const frame = put('frame', 0.93, CTOP, -0.06, 0.18);
  const fr = N(frame, 'Frame');
  photoPlane(N(frame, 'Photo'), ROOT + 'assets/img/venice.webp');
  const B = '#about > div > div';
  item({ id: 'frame', sec: 1, st: [1], t: frame, get: () => [ch(B, 1)], pose: (k) => turn(fr, Z, 0.16 * (1 - k)) }).pose(0);
  const screen = N(boards, 'ScreenDots');
  item({ id: 'screen', sec: 1, st: [1, 3], t: screen, get: () => [ch(B, 2)], kick: (u) => size(screen, 1 + 0.05 * bump(u)) });
  const soda = put('soda', 3.15, CTOP, -0.3);
  const taps = NS(soda, 'Tap_', 7);
  item({ id: 'soda', sec: 1, st: [1], t: soda, get: () => [ch(B, 3, 0)], kick: (u) => taps.forEach((tp, i) => turn(tp, X, 0.5 * bump(seg(u, i * 0.1, i * 0.1 + 0.35)))), kd: 1.4 });
  const pumps = put('pumps', 3.71, FLOOR + 1.262, 1.0, -PI / 2);     // on the ledge under the side window
  const pm = NS(pumps, 'Pump_', 4);
  item({ id: 'pumps', sec: 1, st: [1], t: pumps, get: () => [ch(B, 3, 1)], kick: (u) => pm.forEach((p, i) => move(p, 0, -0.035 * bump(seg(u, i * 0.16, i * 0.16 + 0.4)), 0)) });
  const fl = put('flags', 1.22, CTOP, -0.04, 0, 1.6);
  const fg = NS(fl, 'Flag_', 4);
  item({ id: 'flags', sec: 1, st: [1], t: fl, get: () => [ch(B, 3, 2)], kick: (u) => fg.forEach((f, i) => turn(f, Y, 0.6 * Math.sin(u * 12 + i) * (1 - u))) });
  const bell = put('bell', 1.5, CTOP, 0.0, 0, 1.5);
  const btn = N(bell, 'Button'), rcp = N(bell, 'Receipt');
  item({ id: 'bell', sec: 9, st: [1], t: bell, get: () => [ch('#contact > div', 2)],
    pose: (k) => { move(btn, 0, -0.008 * bump(seg(k, 0, 0.25)), 0); size(rcp, 1, 0.22 + 0.78 * seg(k, 0.2, 1), 1); } }).pose(0);
  const exps = () => [...D.querySelectorAll('#experience article')];
  for (let i = 0; i < 5; i++) {
    const g = put('tnum', 0.18 + (i - 2) * 0.14, FLOOR + 1.555, -0.32, (i - 2) * -0.08);
    const pl = N(g, 'Plate');
    item({ id: 'tnum' + i, sec: 3, st: [1], t: g, get: () => [exps()[i]], kick: (u) => turn(pl, Y, ease(u) * PI * 2) });
  }
  // the ten light boxes: a contents page
  NS(boards, 'Cell_', 10).forEach((cell, i) => {
    cell.traverse((o) => { if (o.isMesh) o.material = o.material.clone(); });
    const p = textPlane(0.5, 0.33, (c, w, h) => {
      c.fillStyle = '#14213d';
      c.textAlign = 'center';
      c.font = '600 ' + h * 0.36 + 'px ' + FONT;
      c.fillText(SEC[i][0], w / 2, h * 0.46);
      c.font = '600 ' + h * 0.23 + 'px ' + FONT;
      c.fillText(SEC[i][1], w / 2, h * 0.8);
    }, 700);
    p.position.z = 0.013;
    cell.add(p);
    item({ id: 'cell' + i, sec: i, grp: 'toc', st: [1, 3], t: cell, level: true, get: () => whole(i), title: () => secTitle(i),
      kick: (u) => cell.traverse((o) => { if (o.isMesh && o.material.emissive) o.material.emissiveIntensity = (o.material.userData.now || 1) * (1 + 1.6 * bump(u)); }) });
  });

  // --- the pass: five tickets, five cloches, the recipe box, the time clock and its cards
  const papers = ['agent4re', 'madrag', 'seta', 'vit', 'thesis'];
  papers.forEach((id, i) => {
    const g = put('ticket', CX - 0.8 + i * 0.4, FLOOR + 1.925, PZ + 0.06, 0, 1.8);
    item({ id: 'ticket' + i, sec: 4, st: [3], t: g, get: () => [q('#paper-' + id)],
      pose: (k) => { g.position.y = FLOOR + 1.925 - 0.07 * k; g.rotation.x = 0.35 * Math.sin(k * 9) * (1 - k); } });
  });
  for (let i = 0; i < 5; i++) {
    const g = put('cloche', CX - 0.9 + i * 0.4, FLOOR + 1.076, PZ + 0.07);
    const cl = N(g, 'Cloche');
    item({ id: 'cloche' + i, sec: 6, st: [3], t: g, get: () => [q('#work-r' + (i + 1))], once: steam(g, 0.1),
      pose: (k) => { move(cl, 0.05 * k, 0.2 * k, -0.04 * k); turn(cl, Z, -0.5 * k); } });
  }
  const rb = put('recipe', CX + 1.05, FLOOR + 1.076, PZ + 0.1, -0.25, 1.5);
  const lid = N(rb, 'Lid'), rc = NS(rb, 'Card_', 3);
  item({ id: 'recipe', sec: 4, st: [3], t: rb, get: () => [q('#patents')],
    pose: (k) => { turn(lid, X, -1.9 * seg(k, 0, 0.6)); rc.forEach((c, i) => move(c, 0, 0.03 * outBack(seg(k, 0.35 + i * 0.12, 0.85 + i * 0.05)), 0)); } }).pose(0);
  const tc = put('tclock', CX + 1.2, FLOOR + 1.62, PZ);
  const lever = N(tc, 'Lever');
  const rack = put('rack', CX + 1.52, FLOOR + 1.55, PZ);
  NS(rack, 'Card_', 5).forEach((card, i) => {
    item({ id: 'card' + i, sec: 3, st: [3], t: card, get: () => [exps()[i]],
      pose: (k) => { move(card, 0, 0.075 * k, 0.012 * k); turn(lever, Z, -0.7 * bump(seg(k, 0.4, 1))); } });
  });

  // --- back wall: six awards under three world clocks
  const aw = put('awards', -1.05, 1.75, -2.935);
  const rows = () => [...ch('#awards > div', 1, 2).children];
  [1, 2, 4, 5, 6, 3].forEach((nIdx, i) => {
    const a = N(aw, 'Award_' + nIdx);
    item({ id: 'award' + i, sec: 5, st: [4, 3], t: a, get: () => [rows()[i]], kick: (u) => turn(a, Y, ease(u) * PI * 2) });
  });
  const arts = () => [...ch('#journey > div > div', 3).querySelectorAll('article')];
  [['Europe/Berlin', () => [arts()[0], arts()[3]]], ['Asia/Shanghai', () => [arts()[1]]], ['Europe/London', () => [arts()[2]]]].forEach(([tz, get], i) => {
    const g = put('clock', -1.6 + i * 0.55, 2.8, -2.935);
    const hh = N(g, 'HandHour'), hm = N(g, 'HandMinute'), hs = N(g, 'HandSecond');
    const parts = new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: 'numeric', minute: 'numeric', hour12: false }).formatToParts(new Date());
    const now = new Date(), val = (k) => +parts.find((p) => p.type === k).value;
    const off = ((val('hour') * 60 + val('minute')) - (now.getUTCHours() * 60 + now.getUTCMinutes()) + 1440) % 1440;
    const it = item({ id: 'clock' + i, sec: 2, st: [4, 3], t: g, get, plain: true, spin: 0, kick: (u) => { it.spin = (1 - ease(u)) * PI * 6; } });
    ambient.push(() => {
      const d = new Date(), sec = d.getUTCSeconds() + d.getUTCMilliseconds() / 1000, min = (d.getUTCHours() * 60 + d.getUTCMinutes() + off) % 1440 + sec / 60;
      hh.quaternion.setFromAxisAngle(Y, -(min / 720) * PI * 2 - it.spin / 12);
      hm.quaternion.setFromAxisAngle(Y, -(min / 60) * PI * 2 - it.spin);
      hs.quaternion.setFromAxisAngle(Y, -(sec / 60) * PI * 2);
    });
  });

  // --- the corner: jukebox, corkboard, skis, robot
  const L = '#life > div > div';
  const jb = put('jukebox', -3.3, FLOOR, -2.66);
  const neons = NS(jb, 'Neon_', 9), rec = N(jb, 'Record'), arm = N(jb, 'Tonearm');
  neons.forEach((n) => n.traverse((o) => { if (o.isMesh) o.material = o.material.clone(); }));
  let playing = 0, spin = 0;
  ambient.push((t, dt) => {
    neons.forEach((n, i) => n.traverse((o) => { if (o.isMesh) o.material.emissiveIntensity = 1.3 + 2.4 * Math.max(0, Math.sin(t * (playing ? 6 : 2.2) - i * 0.7)); }));
    spin += dt * 3.5 * playing;
    turn(rec, Y, spin);
    turn(arm, Z, 0.16 * (1 - playing));
  });
  [rec, N(jb, 'Spare_1'), N(jb, 'Spare_2')].forEach((r, i) => {
    item({ id: 'record' + i, sec: 7, st: [4], t: r, get: () => (i === 2 ? [ch(L, 2, 2), ch(L, 3, 0)] : [ch(L, 2, i)]),
      pose: (k) => { playing = k; if (i) move(r, 0, 0.03 * k, 0.05 * k); } });
  });
  const cork = put('cork', -3.835, 1.9, -0.95, PI / 2);
  [['sing', -0.36, 0.2, 1], ['photo', 0.05, -0.02, 2], ['ski', 0.38, 0.16, 3]].forEach(([img, x, y, f], i) => {
    const g = put('polaroid', x, y - 0.14, 0.03 + i * 0.004, 0, 3, cork);
    g.rotation.z = [-0.08, 0.05, -0.04][i];
    photoPlane(N(g, 'Photo'), ROOT + 'assets/img/' + img + '.webp');
    item({ id: 'polaroid' + i, sec: 7, st: [4], t: g, get: () => [ch(L, 3, f)], title: () => clean(ch(L, 3, f)?.querySelector('figcaption span')?.textContent),
      pose: (k) => { g.position.z = 0.03 + i * 0.004 + 0.12 * k; g.scale.setScalar(3 * (1 + 0.25 * k)); g.rotation.z = [-0.08, 0.05, -0.04][i] * (1 - k); } });
  });
  const skis = put('skis', -2.66, FLOOR, -2.93);
  const sk = N(skis, 'Skis');
  item({ id: 'skis', sec: 7, st: [4], t: skis, get: () => [ch(L, 3, 3)], title: () => clean(ch(L, 3, 3)?.querySelector('figcaption span')?.textContent),
    kick: (u) => turn(sk, Z, 0.05 * Math.sin(u * 22) * (1 - u)), once: () => puff(V(-2.66, 2.0, -2.72), { n: 10, up: -0.5, r: 0.012, spread: 0.12, dur: 0.9 }) });
  const robot = put('robot', -1.95, FLOOR, -2.4);
  const head = N(robot, 'Head'), eyes = [N(robot, 'Eye_L'), N(robot, 'Eye_R')];
  let dock = null;
  robot.traverse((o) => { if (o.isMesh && o.material.name === 'DockLight') dock = o.material; });
  const rob = item({ id: 'robot', sec: 8, st: [4], t: robot, get: () => [ch('#twin > div', 2), ch('#twin > div', 3)], a: 0,
    pose: (k) => { eyes.forEach((e) => size(e, 1, 1, 0.12 + 0.88 * outBack(seg(k, 0, 0.5)))); } });
  rob.pose(0);
  ambient.push((t) => {
    if (dock) dock.emissiveIntensity = 1.4 + 1.2 * Math.sin(t * 1.6);
    const want = Math.atan2(cam.pos.x - robot.position.x, cam.pos.z - robot.position.z);
    rob.a = lerp(rob.a, rob.k > 0.5 ? clamp(want, -1.4, 1.4) : 0.35 * Math.sin(t * 0.5), 0.06);
    turn(head, Y, rob.a);
  });

  // --- the booth: tray, liner, notebook and the menu
  const tray = put('tray', -2.42, TABLE + 0.006, 2.3, -PI / 2);
  const liner = put('liner', -2.42, TABLE + 0.0165, 2.3, -PI / 2);
  item({ id: 'liner', sec: 2, st: [2], t: [liner, tray], get: () => [ch('#journey > div > div', 3)], title: () => secTitle(2), kick: (u) => { liner.position.y = TABLE + 0.0165 + 0.03 * bump(u); } });
  const nb = put('notebook', -2.62, TABLE + 0.002, 2.69, -PI / 2 + 0.2, 1.4);
  const cover = N(nb, 'Cover'), band = N(nb, 'Band');
  item({ id: 'notebook', sec: 7, st: [2], t: nb, get: () => [ch(L, 4)], title: () => clean(ch(L, 4)?.querySelector('span span')?.textContent), pose: (k) => { band.visible = k < 0.02; turn(cover, Z, 2.9 * k); } });

  const mg = new THREE.Group();
  mg.add(protos.menu);
  world.add(mg);
  menu.g = mg;
  menu.lieP = V(-2.6, TABLE + 0.033, 1.57);
  menu.lieQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(-PI / 2, -PI / 2, 0, 'YXZ'));
  menu.holdP = V(-2.22, 1.33, 2.0);
  menu.holdQ = new THREE.Quaternion().setFromEuler(new THREE.Euler(-0.2, -PI / 2, 0, 'YXZ'));
  mg.position.copy(menu.lieP);
  mg.quaternion.copy(menu.lieQ);
  menu.pages = Array.from({ length: 10 }, (_, i) => N(protos.menu, 'Page_' + i));
  const ink = '#14213d', red = '#da291c';
  for (let s = 1; s <= 9; s++) {
    const left = textPlane(0.2, 0.29, (c, w, h) => {
      if (s === 1) { c.fillStyle = '#fff1d6'; c.beginPath(); c.roundRect(0, 0, w, h, w * 0.08); c.fill(); }   // the cover's inside is red
      c.textAlign = 'center';
      c.fillStyle = red;
      c.font = '600 ' + w * 0.5 + 'px ' + FONT;
      c.fillText(SEC[s][0], w / 2, h * 0.5);
      c.fillStyle = ink;
      c.font = '500 ' + w * 0.13 + 'px ' + FONT;
      c.fillText(SEC[s][1], w / 2, h * 0.64);
    }, 2400);
    const pl = menu.pages[s - 1], tl = s - 1 === 0 ? 0.004 : 0.0021;
    left.position.set(0.125, 0.18, -(tl + 0.0006));
    left.rotation.y = PI;
    pl.add(left);
    const right = textPlane(0.2, 0.29, (c, w, h) => {
      const t = secTitle(s);
      c.textAlign = 'center';
      c.fillStyle = ink;
      let f = w * 0.17;
      c.font = '600 ' + f + 'px ' + FONT;
      while (c.measureText(t).width > w * 0.9 && f > 20) { f *= 0.92; c.font = '600 ' + f + 'px ' + FONT; }
      c.fillText(t, w / 2, h * 0.44);
      c.fillStyle = red;
      c.fillRect(w * 0.38, h * 0.5, w * 0.24, h * 0.012);
      c.fillStyle = ink;
      c.font = '400 ' + w * 0.062 + 'px ' + FONT;
      c.fillText('内容在右侧 →', w / 2, h * 0.6);
    }, 2400);
    const pr = menu.pages[s], tr = s === 9 ? 0.004 : 0.0021;
    right.position.set(0.125, 0.18, tr + 0.0006);
    pr.add(right);
  }
  item({ id: 'menu', sec: 1, grp: 'menu', st: [2], t: mg, get: () => [], label: '翻开菜单', menu: true });
}

// ---------------------------------------------------------------- the menu
function posePages() {
  menu.pages.forEach((p, i) => {
    const k = menu.k[i], r = R0(p);
    p.quaternion.copy(r.q).multiply(_q.setFromAxisAngle(Y, -k * (PI - 0.02)));
    p.position.z = lerp(r.p.z, -r.p.z, k) + 0.02 * Math.sin(PI * k);
  });
}
const pad2 = (n) => String(n).padStart(2, '0');
function entriesOf(sec) {                                  // what a section holds, one entry per thing in the room, in the order the site gives them
  const seen = new Set(), out = [];
  if (sec === 0) return out;                               // the opening lines are one thing, read whole
  for (const it of items) {
    if (it.sec !== sec || it.go != null || it.menu || it.aside || it.grp === 'toc') continue;
    const n = it.get().filter(Boolean)[0];
    if (!n || seen.has(n)) continue;
    seen.add(n);
    out.push([it, n]);
  }
  return out.filter((x) => !out.some((y) => y !== x && x[1].contains(y[1])))   // a block that only wraps other entries is not one itself
    .sort((x, y) => (x[1].compareDocumentPosition(y[1]) & 4 ? -1 : 1)).map((x) => x[0]);
}
function headOf(sec) {                                     // the section's own heading: what is left of it once its entries are taken out
  const marked = entriesOf(sec).flatMap((it) => it.get().filter(Boolean));
  marked.forEach((n) => n.setAttribute('data-ent', ''));
  const nodes = whole(sec).filter(Boolean).map(fix);
  marked.forEach((n) => n.removeAttribute('data-ent'));
  nodes.forEach((n) => n.querySelectorAll('[data-ent]').forEach((x) => prune(x, n)));
  nodes.forEach((n) => n.querySelectorAll('button, [role="tablist"]').forEach((x) => prune(x, n)));   // the site's filters have nothing to filter here
  return nodes.filter((n) => !n.hasAttribute('data-ent') && hasContent(n)).map(tidy);
}
function tidy(n) {                                         // the site spaces a heading for a whole screen; on a menu page the same marks sit closer
  for (const e of [n, ...n.querySelectorAll('*')]) {
    const st = e.getAttribute('style');
    if (st) e.setAttribute('style', st.replace(/(padding(?:-(?:top|bottom|left|right))?|margin(?:-(?:top|bottom))?|gap)\s*:\s*([^;]+)/g,
      (m, k, v) => k + ':' + v.replace(/clamp\([^)]*\)/g, '0px').replace(/(\d+(?:\.\d+)?)px/g, (x, px) => Math.min(+px, 22) + 'px')));
  }
  return n;
}
const secList = (sec) => SEC.map((x, j) => ({ n: x[0], t: x[1] + ' · ' + secTitle(j), cur: j === sec, go: () => readSection(j) }));
const seqLen = (sec) => { const n = entriesOf(sec).length; return n > 1 ? n + 1 : 1; };
function menuPage(sec, k, dir) {
  const ents = entriesOf(sec), base = { sec, win: false, dir, first: sec === 0 && k === 0, last: sec === 9 && k === seqLen(sec) - 1 };
  if (ents.length <= 1) return { ...base, title: secTitle(sec), ready: whole(sec).filter(Boolean).map(fix).map(tidy), count: '', moreTitle: 'Menu', more: secList(sec) };
  const more = ents.map((x, j) => ({ n: pad2(j + 1), t: x.label || titleOf(x), cur: j === k - 1, go: () => setSpread(sec, j + 1), get: () => x.get() }));
  if (k === 0) return { ...base, title: secTitle(sec), ready: headOf(sec), count: ents.length + ' 项', more, cover: true };
  const it = ents[k - 1];
  return { ...base, title: it.label || titleOf(it), nodes: it.get(), count: k + ' / ' + ents.length, more };
}
async function setSpread(sec, k = 0) {
  sec = clamp(sec, 0, 9);
  k = clamp(k, 0, seqLen(sec) - 1);
  if (busy || mode !== 'menu' || (sec === menu.spread && k === menu.ent)) return;
  busy = true;
  const dir = sec > menu.spread || (sec === menu.spread && k > menu.ent) ? 1 : -1;
  menu.spread = sec; menu.ent = k;
  await showBook(menuPage(sec, k, dir));
  stamp(sec);
  busy = false;
}
function menuStep(dir) {
  let sec = menu.spread, k = menu.ent + dir;
  if (k < 0) { if (sec <= 0) return; sec--; k = seqLen(sec) - 1; }
  else if (k >= seqLen(sec)) { if (sec >= 9) return; sec++; k = 0; }
  return setSpread(sec, k);
}
let menuHeld = false;
async function readSection(k) {                            // any section can be opened from the index tabs, whatever is being read
  if (busy) return;
  if (mode === 'menu') return setSpread(k);
  if (mode !== 'focus') return;
  busy = true;
  settle(current);
  current = null;
  mode = 'menu';
  const dir = k >= page.sec ? 1 : -1;
  menu.spread = k; menu.ent = 0;
  await showBook(menuPage(k, 0, dir));
  stamp(k);
  busy = false;
}
const liftMenu = (a, b, qa, qb) => (e) => { menu.g.position.lerpVectors(a, b, e); menu.g.position.y += 0.12 * Math.sin(PI * e); menu.g.quaternion.slerpQuaternions(qa, qb, e); };
async function openMenu() {
  busy = true; mode = 'menu';
  setOutline(null);
  fly({ pos: V(-3.0, 1.6, 2.15), tgt: V(-2.22, 1.5, 2.32) }, 0.9);
  await tw(0.9, liftMenu(menu.lieP, menu.holdP, menu.lieQ, menu.holdQ));
  menuHeld = true;
  fromRect = screenRect(menu.g);                          // the menu in the hand becomes the menu on the screen
  setTimeout(() => { menu.g.visible = false; renderer.shadowMap.needsUpdate = true; }, 180);
  menu.spread = 1; menu.ent = 0;
  await showBook(menuPage(1, 0, 1));
  stamp(1);
  busy = false;
}
async function closeMenu() {
  busy = true;
  const h = hideBook(), f = fly(pose(cur), 0.9);
  if (menuHeld) {
    await sleep(phone() ? 0 : 900);
    menu.g.visible = true;
    await h;
    await tw(0.9, liftMenu(menu.holdP, menu.lieP, menu.holdQ, menu.lieQ));
  }
  await h;
  await f;
  menuHeld = false; fromRect = null;
  mode = 'roam'; busy = false;
}

// ---------------------------------------------------------------- the menu on the screen: everything is read in it
let shadow = null, current = null, bookOpen = false, fromRect = null;
const book = $('#book'), sleep = (ms) => new Promise((r) => setTimeout(r, ms)), phone = () => innerWidth <= 560;
let bookK = 1;
function layoutBook() {                                    // the menu keeps its own proportions and is scaled to the window
  const fit = innerWidth - 2 * Math.min(60, innerWidth * 0.06), W = clamp(fit, 780, 1240);   // room at the sides for the index tabs
  bookK = Math.min(1, fit / W);
  const H = Math.min(clamp(W * 1.05, 800, 980), (innerHeight - 84) / bookK), st = $('#bookwrap').style;
  st.setProperty('--bw', W + 'px'); st.setProperty('--bh', H + 'px'); st.setProperty('--k', bookK); st.setProperty('--wh', Math.round(H * 0.32) + 'px');
}
const seen = new Set(JSON.parse(localStorage.getItem('diner-seen') || '[]'));
function stamp(sec) {
  seen.add(sec);
  localStorage.setItem('diner-seen', JSON.stringify([...seen]));
  [...$('#card').children].forEach((c, i) => c.classList.toggle('on', seen.has(i)));
}
function viewRect() {                                      // where the 3D close-up shows: the picture window on the left page (a strip above the sheet on a phone)
  if (phone()) return { x: 0, y: 0, w: innerWidth, h: innerHeight * 0.34 };
  const w = $('#win'), m = w.parentElement, l = m.parentElement, had = ['nowin'].filter((c) => book.classList.contains(c));
  book.classList.remove(...had);
  const k = bookK, lx = l.offsetLeft + m.offsetLeft + w.offsetLeft - book.offsetWidth / 2, ly = l.offsetTop + m.offsetTop + w.offsetTop - book.offsetHeight / 2;
  const r = { x: innerWidth / 2 + lx * k, y: innerHeight / 2 - 6 + ly * k, w: w.offsetWidth * k, h: w.offsetHeight * k };
  book.classList.add(...had);
  return r;
}
function screenRect(obj) {
  const b = new THREE.Box3().setFromObject(obj), p = V();
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  camera.updateMatrixWorld();
  for (let i = 0; i < 8; i++) {
    p.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).project(camera);
    const x = ((p.x + 1) / 2) * innerWidth, y = ((1 - p.y) / 2) * innerHeight;
    x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);
  }
  return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
}
function setHole(on) {                                     // the dimmer leaves the window clear
  const d = $('#dim'), W = innerWidth, H = innerHeight;
  if (!on || phone()) { d.style.clipPath = ''; return; }
  const v = viewRect(), x0 = v.x + 2, y0 = v.y + 2, x1 = v.x + v.w - 2, y1 = v.y + v.h - 2;
  d.style.clipPath = `polygon(evenodd, 0 0, ${W}px 0, ${W}px ${H}px, 0 ${H}px, 0 0, ${x0}px ${y0}px, ${x1}px ${y0}px, ${x1}px ${y1}px, ${x0}px ${y1}px, ${x0}px ${y0}px)`;
}

// The page being read: one thing per spread. Its words go on the left page (under the picture window when the thing
// itself is in the room), its pictures go large on the right page with the rest of the section listed after them.
let page = null, shadowL = null;
const flow = () => shadow.querySelector('.site-body'), flowL = () => shadowL.querySelector('.site-body');
const hasContent = (n) => !!(clean(n.textContent) || n.querySelector('img, video, svg'));
function prune(x, root) { let p = x.parentElement; x.remove(); while (p && p !== root && !hasContent(p)) { const u = p.parentElement; p.remove(); p = u; } }
const isLogo = (m) => { const w = /(?:^|;)\s*(?:width|height):\s*([0-9.]+)px/.exec(m.getAttribute('style') || ''); return !m.closest('a[data-lb]') && (/logo_|icon/i.test(m.getAttribute('src') || '') || (!!w && +w[1] <= 96)); };
function takeShots(roots) {                                // every picture leaves the text and is shown whole, as wide as the page
  const out = [], units = new Set();
  const big = (node, href, cap) => {
    const f = document.createElement('figure'), a = document.createElement('a');
    f.className = 'big';
    a.href = href; a.target = '_blank'; a.rel = 'noopener';
    a.append(node);
    f.append(a);
    if (cap) { const c = document.createElement('figcaption'); c.textContent = cap; f.append(c); }
    out.push(f);
  };
  for (const root of roots) {
    for (const m of root.querySelectorAll('img, video')) {
      if (isLogo(m)) continue;
      const fig = m.closest('figure');
      units.add([fig || m.closest('a[data-lb]') || m, root]);
    }
  }
  const done = new Set();
  for (const [u, root] of units) {
    if (done.has(u)) continue;
    done.add(u);
    const media = u.matches('img, video') ? [u] : [...u.querySelectorAll('img, video')].filter((m) => !isLogo(m));
    const cap = clean(u.querySelector?.('figcaption')?.textContent) || '';
    media.forEach((m, k) => {
      const a = m.closest('a[data-lb]'), href = a && /\.(webp|png|jpe?g|gif|avif)$/i.test(a.getAttribute('href') || '') ? a.getAttribute('href') : m.getAttribute('src') || m.getAttribute('poster') || '';
      let node;
      if (m.tagName === 'IMG') { node = new Image(); node.src = href; node.alt = m.alt; }
      else { node = m.cloneNode(true); node.removeAttribute('style'); node.controls = true; }
      big(node, href, (a && a.dataset.lbCap) || (k === media.length - 1 ? cap : ''));
      const extra = a && a.dataset.lbExtra;
      if (extra) { const [src, c] = extra.split('|'), im = new Image(); im.src = src.replace(/^assets\//, ROOT + 'assets/'); im.alt = c || ''; big(im, im.src, c || ''); }
    });
    if (u === root) root.gone = true; else prune(u, root);
  }
  return out;
}
const entryAt = (el) => items.find((x) => !x.go && !x.menu && x.grp !== 'toc' && x.get().filter(Boolean)[0] === el);
function goCards(roots) {                                  // a row of links to other entries ("这学期做出来的东西") is set large, each with that entry's own picture
  for (const root of roots) {
    for (const row of new Set([...root.querySelectorAll('[data-go]')].map((a) => a.parentElement))) {
      const kids = [...row.children];
      if (kids.length < 2 || kids.some((a) => a.querySelector('img')) || [...row.childNodes].some((n) => n.nodeType === 3 && clean(n.textContent))) continue;   // plain text links only
      const pics = kids.map((a) => { const el = a.dataset.go && D.getElementById(a.dataset.go), im = el && entryAt(el) && [...el.querySelectorAll('img')].find((m) => !isLogo(m)); return im && im.getAttribute('src'); });
      if (!pics.every(Boolean)) continue;
      row.classList.add('go-row');
      kids.forEach((a, k) => {
        const name = document.createElement('span'), im = new Image();
        name.className = 'go-name';
        name.append(...a.childNodes);
        im.src = ROOT + pics[k]; im.alt = '';
        a.classList.add('go-card');
        a.append(im, name);
      });
      const label = row.previousElementSibling;
      if (label && !label.children.length && clean(label.textContent).length <= 20) label.classList.add('go-label');
    }
  }
}
function moreList(o) {                                     // the rest of the section, listed like the dishes on a menu
  const nav = document.createElement('nav'), h = document.createElement('div');
  nav.className = 'more';
  h.className = 'more-h';
  h.textContent = o.moreTitle || SEC[o.sec][0] + ' / ' + SEC[o.sec][1] + ' · ' + secTitle(o.sec);
  nav.append(h);
  o.more.forEach((r) => {
    const b = document.createElement('button'), n = document.createElement('i'), t = document.createElement('span');
    b.type = 'button';
    if (r.cur) b.className = 'cur';
    n.textContent = r.n; t.textContent = r.t;
    b.append(n, t);
    b.onclick = r.go;
    nav.append(b);
  });
  return nav;
}
function fillBook(o) {
  page = o;
  const s = SEC[o.sec], L = flowL(), R = flow();
  $('#lnum').textContent = s[0];
  $('#lname').textContent = s[1];
  $('#lsec').textContent = secTitle(o.sec);
  $('#ltitle').textContent = o.title;
  $('#pcount').textContent = o.count != null ? o.count : (o.i + 1) + ' / ' + o.n;
  $('#pprev').disabled = !!o.first;
  $('#pnext').disabled = !!o.last;
  book.classList.toggle('nowin', !o.win);
  [...$('#tabs').children].forEach((b, k) => b.classList.toggle('on', k === o.sec));
  const nodes = o.ready || o.nodes.filter(Boolean).map(fix), list = o.more && o.more.length > 1 ? [moreList(o)] : [];
  if (phone()) { const shots = takeShots(nodes); goCards(nodes); L.replaceChildren(); R.replaceChildren(...nodes.filter((n) => !n.gone && hasContent(n)), ...shots, ...list); }   // one column: words, pictures, list
  else {
    const shots = takeShots(nodes), text = nodes.filter((n) => !n.gone && hasContent(n));
    goCards(text);
    const pics = o.cover ? o.more.map((r) => {             // a section opens on its heading and its list, facing one picture from each entry
      const f = takeShots(r.get().filter(Boolean).map(fix))[0];
      if (!f) return null;
      const a = f.firstChild, c = document.createElement('figcaption');
      a.removeAttribute('href'); a.removeAttribute('target');
      a.setAttribute('role', 'button'); a.tabIndex = 0; a.style.cursor = 'pointer';
      a.onclick = r.go;
      f.querySelector('figcaption')?.remove();
      c.textContent = r.n + ' · ' + r.t;
      f.append(c);
      return f;
    }).filter(Boolean) : [];
    if (pics.length) { L.replaceChildren(...text, ...list); R.replaceChildren(...shots, ...pics); }
    else if (text.length) { L.replaceChildren(...text); R.replaceChildren(...shots, ...list); }
    else { L.replaceChildren(...list); R.replaceChildren(...shots); }          // a picture and nothing else: the list keeps the left page
  }
  $('#lbody').scrollTop = $('#pbody').scrollTop = 0;
  layoutPages();
  if (o.onFill) o.onFill();
}
function layoutPages() {
  if (!page) return;
  book.style.setProperty('--lt', ($('.lhead').offsetHeight + (page.win ? $('.lmid').offsetHeight + 16 : 2)) + 'px');
  flow().style.setProperty('--ph', Math.max(240, $('#pbody').clientHeight - 64) + 'px');
  if (book.classList.contains('opened')) setHole(page.win);
}
async function turnLeaf(dir, apply) {                          // the words fade, a leaf goes over, the new words come up
  if (phone()) { apply(); return; }
  const lf = $('#leaf');
  book.classList.add('fade');
  await sleep(170);
  lf.className = dir >= 0 ? 'fwd' : 'bwd';
  await sleep(400);
  apply();
  await sleep(230);
  book.classList.remove('fade');
  await sleep(200);
  lf.className = '';
}
async function pageStep(dir) {
  if (busy || !bookOpen || !(phone() || book.classList.contains('opened'))) return;
  if (mode === 'menu') return menuStep(dir);
  if (mode === 'focus') return stepItem(dir);
}
async function showBook(o) {
  if (bookOpen) return turnLeaf(o.dir, () => fillBook(o));
  bookOpen = true;
  fillBook(o);
  if (fromRect && !phone()) {
    const W = book.offsetWidth, H = book.offsetHeight, k = clamp(fromRect.h / bookK / H, 0.12, 0.9);
    book.style.setProperty('--from', `translate(${(fromRect.x + fromRect.w / 2 - innerWidth / 2) / bookK - k * W / 4}px, ${(fromRect.y + fromRect.h / 2 - innerHeight / 2 + 6) / bookK}px) scale(${k})`);
  } else book.style.removeProperty('--from');
  $('#panel').classList.add('on');
  $('#panel').setAttribute('aria-hidden', 'false');
  document.body.classList.add('panel');
  void book.offsetWidth;
  book.classList.add('in');                                // the closed menu arrives...
  await sleep(phone() ? 450 : 480);
  book.classList.add('open');                              // ...and its cover swings open
  await sleep(phone() ? 0 : 960);
  book.classList.add('opened');
  setHole(o.win);
}
async function hideBook() {
  if (!bookOpen) return;
  setHole(false);
  if (book.contains(document.activeElement)) document.activeElement.blur();
  book.classList.remove('opened');
  void book.offsetWidth;
  book.classList.remove('open');
  await sleep(phone() ? 0 : 900);
  book.classList.remove('in');
  document.body.classList.remove('panel');
  await sleep(480);
  $('#panel').classList.remove('on');
  $('#panel').setAttribute('aria-hidden', 'true');
  bookOpen = false;
}
function group(it) {                                       // the things shown beside this one; two things in the room that hold the same text count once
  const by = new Map();
  for (const x of items) {
    if (x.grp !== it.grp || x.go || x.menu || (x.aside && x !== it)) continue;
    const n = x.get().filter(Boolean)[0] || x;
    if (!by.has(n) || x === it) by.set(n, x);
  }
  return [...by.values()];
}
function closeUp(it) {
  const st = ST[it.st.includes(cur) ? cur : it.st[0]];
  const box = new THREE.Box3();
  it.targets.forEach((t) => box.expandByObject(t));
  const c = box.getCenter(V()), r = Math.max(box.getSize(V()).length() / 2, 0.07);
  const v = viewRect(), th = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
  const nx = ((v.x + v.w / 2) / innerWidth) * 2 - 1, ny = 1 - ((v.y + v.h / 2) / innerHeight) * 2;
  const d = clamp(Math.max(r / (th * (v.h / innerHeight)), r / (th * camera.aspect * (v.w / innerWidth))) * 1.12 + 0.1, 0.45, it.far || 14);
  const dir = it.dir ? it.dir.clone().normalize() : st.pos.clone().sub(c).normalize();
  if (it.level) { dir.x *= 0.35; dir.y = -0.1; }           // a board high on the wall is read square-on from just below it
  else dir.y = Math.max(dir.y, 0.22);
  dir.normalize();
  if (cur && c.y + dir.y * d > 3.05) { dir.y = Math.max((3.05 - c.y) / d, -0.3); dir.normalize(); }   // indoors the camera stays under the ceiling
  const pos = c.clone().addScaledVector(dir, d);
  const right = V().crossVectors(dir.clone().negate(), Y).normalize(), up = V().crossVectors(right, dir.clone().negate());
  return { pos, tgt: c.clone().addScaledVector(right, -nx * d * th * camera.aspect).addScaledVector(up, -ny * d * th) };
}
async function focus(it) {
  if (busy) return;
  if (it.go != null) return go(it.go);
  if (it.menu) return openMenu();
  busy = true;
  setOutline(null);
  const prev = current;
  if (prev && prev !== it) settle(prev);
  if (!it.st.includes(cur)) { cur = it.st[0]; yaw = pitch = 0; nav(); inside = cur ? 1 : 0; applyZone(); }
  mode = 'focus'; current = it;
  const g = group(it), i = g.indexOf(it);
  const ents = it.grp === 'toc' ? entriesOf(it.sec) : [];   // a board cell opens its section: the heading, then what the section holds
  const flight = fly(closeUp(it), prev ? 0.9 : 1.1);
  await showBook({ sec: it.sec, title: it.label || titleOf(it), i, n: g.length, win: !it.plain, dir: prev && g.indexOf(prev) > i ? -1 : 1, first: i <= 0, last: i >= g.length - 1,
    ...(ents.length > 1 ? { cover: true, ready: headOf(it.sec), more: ents.map((x, k) => ({ n: pad2(k + 1), t: x.label || titleOf(x), go: () => focus(x), get: () => x.get() })) }
      : g.length > 1 ? { nodes: it.get(), more: g.map((x, k) => ({ n: pad2(k + 1), t: x.label || titleOf(x), cur: x === it, go: () => focus(x) })) }
        : { nodes: it.get(), moreTitle: 'Menu', more: secList(it.sec) }) });
  stamp(it.sec);
  if (it.kick) tw(it.kd || 1.0, (e) => it.kick(e), lin, 0.15).then(() => it.kick(1));   // its little move plays once the window shows it
  if (it.pose) tw(0.9, (e) => it.pose((it.k = e)), lin, 0.15);
  if (it.once) setTimeout(it.once, 250);
  await flight;
  busy = false;
}
function settle(it) { if (it.pose && it.k > 0) { const k0 = it.k; tw(0.5, (e) => it.pose((it.k = k0 * (1 - e)))); } }
async function back() {
  if (busy) return;
  if (mode === 'menu') return closeMenu();
  if (mode !== 'focus') return;
  busy = true;
  settle(current);
  current = null;
  const f = fly(pose(cur), 0.9);
  await hideBook();
  await f;
  mode = 'roam'; busy = false;
}
function stepItem(dir) { const g = group(current), i = g.indexOf(current) + dir; if (g[i]) focus(g[i]); }

async function go(i) {
  if (busy || i === cur || mode !== 'roam') return;
  busy = true;
  setOutline(null);
  const from = cur;
  cur = i; yaw = pitch = 0;
  nav();
  const to = pose(i);
  if ((from === 0) !== (i === 0)) {                       // through the front doors
    const z0 = inside, z1 = i === 0 ? 0 : 1;
    tw(2.2, (e) => { inside = lerp(z0, z1, e); applyZone(); }, ease, 0.4);
    const inP = [V(0, 2.0, 6.2), V(0, 1.95, 3.4), V(0.2, 1.95, 2.5)], inT = [V(0, 1.9, 1), V(0.3, 1.9, -1), to.tgt.clone().lerp(V(0.3, 1.9, -1), 0.5)];
    tw(0.9, (e) => setDoor(e), ease, i === 0 ? 0 : 0.25);
    await (i === 0 ? fly(to, 2.6, [...inP].reverse(), [V(0, 1.9, 4), V(0, 2.2, 5), V(0, 2.6, 4)]) : fly(to, 3.0, inP, inT));
    tw(0.8, (e) => setDoor(1 - e));
  } else {
    await fly(to, 1.3);
  }
  busy = false;
}
function nav() { [...$('#nav').children].forEach((b, i) => b.setAttribute('aria-current', i === cur)); }

// ---------------------------------------------------------------- pointer
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
let hover = null, down = null, dragging = false, hints = false;
function setOutline(it) {
  hover = it;
  outline.selectedObjects = it ? it.targets : [];
  canvas.classList.toggle('hit', !!it);
  const lb = $('#label');
  lb.classList.toggle('on', !!it);
  if (it) lb.textContent = labelOf(it);
}
function pick(ev) {
  ndc.set((ev.clientX / innerWidth) * 2 - 1, -(ev.clientY / innerHeight) * 2 + 1);
  ray.setFromCamera(ndc, camera);
  const pool = items.filter((it) => it.st.includes(cur)).flatMap((it) => it.targets.concat(it.also || []));
  const hit = ray.intersectObjects(pool, true)[0];
  if (!hit) return null;
  let o = hit.object;
  while (o && !o.userData.item) o = o.parent;
  return o ? o.userData.item : null;
}
canvas.addEventListener('pointerdown', (ev) => { down = { x: ev.clientX, y: ev.clientY, yaw, pitch }; dragging = false; canvas.setPointerCapture(ev.pointerId); });
canvas.addEventListener('pointermove', (ev) => {
  const lb = $('#label');
  lb.style.left = ev.clientX + 'px';
  lb.style.top = ev.clientY + 'px';
  if (down) {
    const dx = ev.clientX - down.x, dy = ev.clientY - down.y;
    if (!dragging && Math.hypot(dx, dy) > 5) { dragging = true; canvas.classList.add('drag'); setOutline(null); }
    if (dragging && mode === 'roam' && !busy) {
      yaw = clamp(down.yaw + dx * 0.0042, -ST[cur].yaw, ST[cur].yaw);
      pitch = clamp(down.pitch + dy * 0.003, -0.45, 0.4);
    }
    return;
  }
  if (mode !== 'roam' || busy) { if (hover) setOutline(null); return; }
  const it = pick(ev);
  if (it !== hover) setOutline(it);
});
canvas.addEventListener('pointerup', (ev) => {
  const was = dragging;
  down = null; dragging = false;
  canvas.classList.remove('drag');
  if (was || busy) return;
  if (mode === 'roam') { const it = pick(ev); if (it) focus(it); } else back();
});
addEventListener('keydown', (ev) => {
  if (ev.key === 'Escape') back();
  else if (mode !== 'roam' && (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft')) pageStep(ev.key === 'ArrowRight' ? 1 : -1);
  else if (mode === 'roam' && /^[1-5]$/.test(ev.key)) go(+ev.key - 1);
});

// ---------------------------------------------------------------- frame loop
const clock = new THREE.Clock(), dots = $('#dots'), pv = V();
let fpsN = 0, fpsT = 0;
function frame() { step(clock.getDelta()); requestAnimationFrame(frame); }
function step(raw) {
  const dt = Math.min(raw, 0.05), t = clock.elapsedTime;
  fpsN++; fpsT += raw;
  if (fpsT > 1.5) {                                       // slow machine: render fewer pixels rather than drop frames
    const pr = renderer.getPixelRatio();
    if (fpsN / fpsT < 22 && pr > 1.01) { renderer.setPixelRatio(pr - 0.25); resize(); }
    fpsN = fpsT = 0;
  }
  if (tweens.size > flying || t < 1) renderer.shadowMap.needsUpdate = true;
  stepTweens(dt);
  for (const f of ambient) f(t, dt);
  if (mode === 'roam' && !busy) { const p = pose(cur); cam.pos.copy(p.pos); cam.tgt.lerp(p.tgt, 0.25); }
  camera.position.copy(cam.pos);
  camera.lookAt(cam.tgt);
  if (hints && mode === 'roam' && !busy) {
    const list = items.filter((it) => it.st.includes(cur));
    while (dots.children.length < list.length) dots.append(document.createElement('i'));
    [...dots.children].forEach((d, i) => {
      const it = list[i];
      if (!it) { d.style.display = 'none'; return; }
      const b = new THREE.Box3();
      it.targets.forEach((x) => b.expandByObject(x));
      b.getCenter(pv).project(camera);
      d.style.display = pv.z < 1 && Math.abs(pv.x) < 1 && Math.abs(pv.y) < 1 ? '' : 'none';
      d.style.left = ((pv.x + 1) / 2) * innerWidth + 'px';
      d.style.top = ((1 - pv.y) / 2) * innerHeight + 'px';
    });
  } else if (dots.children.length) dots.replaceChildren();
  composer.render();
}

// ---------------------------------------------------------------- start
async function start() {
  const names = Object.keys(DEF), loader = new GLTFLoader();
  let done = 0;
  const [html, css] = await Promise.all([
    fetch(ROOT + 'index.html').then((r) => r.text()),
    fetch(ROOT + 'assets/css/site.css').then((r) => r.text()),
    ...names.map((k) => loader.loadAsync(ROOT + 'assets/diner/' + DEF[k][0] + '.glb').then((g) => {
      protos[k] = prepare(g.scene, DEF[k][1]);
      $('#bar i').style.width = (++done / names.length) * 100 + '%';
    })),
    document.fonts.load('600 40px Jost').catch(() => {}),
  ]);
  D = new DOMParser().parseFromString(html, 'text/html');
  const vars = document.createElement('style');
  vars.textContent = (css.match(/:root\s*\{[^}]*\}/g) || []).join('\n');
  document.head.append(vars);
  const sheet = '<style>' + css.replace(/(^|[}\s,])body(?=\s*[{,])/g, '$1.site-body').replace(/url\((['"]?)\.\.\//g, 'url($1' + ROOT + 'assets/') +   // the sheet's own paths are relative to assets/css/
    '\n.site-body{--void:#fff6e3;--abyss:#f3e7cc;--star:#14213d;--soft:#2f3a5a;--mist:#5f6880;--label:#7a6f5c;--aurum:#d0241a;--line:rgba(20,33,61,.14);' +
    'background:transparent;color:#14213d;box-sizing:border-box;padding:2px 10px 34px 2px;overflow-x:hidden;overflow-wrap:anywhere;min-height:100%}' +
    '.site-body>*+*{margin-top:22px}.site-body>:first-child{padding-top:0!important;margin-top:0!important}.site-body img{height:auto}.site-body a{color:#0b57a4}' +
    '.site-body ::selection{background:rgba(208,36,26,.2)}.site-body img.logo.inked{filter:brightness(0);opacity:.8}' +   // a mark drawn in white for the dark site is set in ink on paper; coloured ones stay as they are
    '.big{margin:0}.big a{display:block;padding:8px;background:#fff;border:1px solid rgba(20,33,61,.14);border-radius:8px;box-shadow:0 10px 26px rgba(20,33,61,.16)}' +
    '.big img,.big video{display:block;margin:0 auto;max-width:100%;max-height:var(--ph,620px);width:auto;height:auto;border-radius:4px}' +
    '.big figcaption{margin:9px 2px 0;font:400 12.5px/1.5 Jost,var(--sys,sans-serif);letter-spacing:.04em;color:#7a6f5c}' +
    '.go-label{font-size:16px!important;letter-spacing:.12em!important;font-weight:600!important;color:#d0241a!important;margin:30px 0 12px!important}' +
    '.go-row{display:flex!important;flex-direction:column;flex-wrap:nowrap!important;gap:12px!important}' +
    '.site-body a.go-card{display:flex!important;flex-direction:row;align-items:center!important;gap:16px!important;min-height:0!important;padding:8px 14px 8px 8px;background:#fff;border:1px solid rgba(20,33,61,.16);border-radius:8px;box-shadow:0 6px 16px rgba(20,33,61,.13);color:#14213d!important;font-size:22px!important;font-weight:600;letter-spacing:0!important;cursor:pointer}' +
    '.site-body a.go-card:hover{border-color:#da291c;box-shadow:0 8px 20px rgba(208,36,26,.2)}' +
    '.go-card img{display:block;flex:none;width:44%;max-width:170px;aspect-ratio:16/10;object-fit:cover;object-position:50% 0;border-radius:4px}.go-name{flex:1;min-width:0;display:flex;align-items:center;justify-content:space-between;gap:8px;overflow-wrap:normal}' +
    '.more{display:flex;flex-direction:column;font-family:Jost,var(--sys,sans-serif)}.site-body>*+.more{margin-top:34px}' +
    '.more-h{font-size:12px;letter-spacing:.3em;text-transform:uppercase;color:#7a6f5c;padding:2px 4px 12px;border-bottom:2px solid #d0241a}' +
    '.more button{display:flex;align-items:baseline;gap:14px;width:100%;padding:13px 6px;background:none;border:0;border-bottom:1px dashed rgba(20,33,61,.24);font:inherit;font-size:15px;line-height:1.4;color:#14213d;text-align:left;cursor:pointer}' +
    '.more button i{font-style:normal;font-weight:600;color:#d0241a;flex:none;width:24px}.more button:hover,.more button.cur{background:rgba(255,199,44,.26)}.more button.cur span{font-weight:600}' +
    '</style><div class="site-body"></div>';
  shadow = $('#pbody').attachShadow({ mode: 'open' });
  shadowL = $('#lbody').attachShadow({ mode: 'open' });
  shadow.innerHTML = shadowL.innerHTML = sheet;
  const white = new Map();                                 // is this logo a plain white mark? (looked at once per file)
  const inkLogo = (ev) => {
    const im = ev.target;
    if (im.tagName !== 'IMG' || !im.classList.contains('logo')) return;
    const src = im.getAttribute('src');
    if (!white.has(src)) {
      let w = false;
      try {
        const c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true });
        c.width = c.height = 32;
        g.drawImage(im, 0, 0, 32, 32);
        const d = g.getImageData(0, 0, 32, 32).data;
        let n = 0, lum = 0;
        for (let i = 0; i < d.length; i += 4) if (d[i + 3] > 40) { n++; lum += Math.min(d[i], d[i + 1], d[i + 2]); }
        w = n > 0 && lum / n > 215;
      } catch (e) { /* unreadable: left as it is */ }
      white.set(src, w);
    }
    im.classList.toggle('inked', white.get(src));
  };
  shadow.addEventListener('load', inkLogo, true);
  shadowL.addEventListener('load', inkLogo, true);
  const jump = (ev) => {                                   // a link to another part of the page opens that section of the menu
    const a = ev.target.closest && ev.target.closest('[data-go]');
    const el = a && D.getElementById(a.dataset.go), sec = el && el.closest('main > section');
    if (!sec) return;
    const k = SEC.findIndex((x) => x[2] === (sec.id === 'works-more' ? 'works' : sec.id));
    if (k < 0) return;
    ev.preventDefault();
    const it = entryAt(el), at = it && mode === 'menu' ? entriesOf(k).findIndex((x) => x.get().filter(Boolean)[0] === el) : -1;
    if (it && mode === 'focus') focus(it);                 // straight to that entry: the thing in the room, or its page in the menu
    else if (at >= 0 && seqLen(k) > 1) setSpread(k, at + 1);
    else readSection(k);
  };
  shadow.addEventListener('click', jump);
  shadowL.addEventListener('click', jump);
  try { localStorage.setItem('lf-mode', 'diner'); } catch (e) { /* private mode */ }
  document.querySelectorAll('#seg a[data-mode]').forEach((a) => a.addEventListener('click', () => { try { localStorage.setItem('lf-mode', a.dataset.mode); } catch (e) { /* private mode */ } }));
  build();
  scene.traverse((o) => { const m = o.isMesh && o.material; if (m && m.emissive && m.emissive.getHex() && !archMats.includes(m) && !glowMats.has(m)) { m.userData.e0 = m.emissiveIntensity; glowMats.add(m); } });
  setMood('dusk');
  posePages();
  ST.forEach((s, i) => { const b = document.createElement('button'); b.className = 'chip'; b.textContent = (i + 1) + ' ' + s.name; b.onclick = () => go(i); $('#nav').append(b); });
  SEC.forEach((s) => { const c = document.createElement('i'); c.textContent = s[0]; $('#card').append(c); });
  [...$('#card').children].forEach((c, i) => c.classList.toggle('on', seen.has(i)));
  nav();
  $('#pclose').onclick = back;
  $('#pprev').onclick = () => pageStep(-1);
  $('#pnext').onclick = () => pageStep(1);
  SEC.forEach((x, k) => { const b = document.createElement('button'); b.textContent = x[0]; b.title = x[1]; b.onclick = () => readSection(k); $('#tabs').append(b); });
  layoutBook();
  addEventListener('resize', () => { layoutBook(); if (bookOpen) layoutPages(); });
  addEventListener('wheel', (ev) => {                      // the wheel scrolls the page under the pointer, wherever on that page it is
    if (!bookOpen || phone() || ev.ctrlKey) return;
    const side = ev.clientX < innerWidth / 2 ? [$('#lbody'), $('#pbody')] : [$('#pbody'), $('#lbody')];
    if (ev.composedPath().includes(side[0]) && side[0].scrollHeight > side[0].clientHeight + 1) return;
    ev.preventDefault();
    const el = side.find((x) => x.scrollHeight > x.clientHeight + 1);
    if (el) el.scrollTop += (ev.deltaMode === 1 ? ev.deltaY * 32 : ev.deltaY) / bookK;
  }, { passive: false });
  $('#mood').onclick = () => { const k = Object.keys(MOODS); setMood(k[(k.indexOf(moodName) + 1) % k.length]); };
  $('#hint').onclick = (e) => { hints = !hints; e.currentTarget.setAttribute('aria-pressed', hints); };
  requestAnimationFrame(frame);
  renderer.compile(scene, camera);
  $('#load').classList.add('off');
  busy = false;
  if (/[?&]debug\b/.test(location.search)) window.diner = { tick: async (n = 60) => { for (let i = 0; i < n; i++) { step(1 / 30); await null; if (i % 10 === 9) await new Promise((r) => setTimeout(r, 0)); } }, setMood, composer, tweens, get D() { return D; }, get state() { return { cur, mode, busy, bookOpen, sec: page && page.sec, title: page && page.title, ent: menu.ent }; }, pageStep, fillBook, group, titleOf, entriesOf, headOf, menuPage, items, go, focus, back, ST, cam, scene, renderer, camera, menu, setSpread, labels: () => items.map((it) => it.id + ' | ' + labelOf(it) + ' | ' + it.get().filter(Boolean).length) };
}
function webgl() { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; } }
if (!webgl()) location.replace(ROOT + '?classic');           // no WebGL: the plain version has everything
else start().catch((e) => { console.error(e); $('#loadtxt').innerHTML = '加载失败 · <a href="../?classic" style="color:inherit">打开简约版</a>'; });
