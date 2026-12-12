// WebGL layer: the black hole (hero, opening sequence, footer) and the particle field behind every section.
import * as THREE from 'three';
import { BH_FRAG } from './blackhole.glsl.js';

const root = document.documentElement;
const DEG = Math.PI / 180;
const INTRO_END = 12.6;
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };

function rng(seed) {
  return () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* ------------------------------------------------------------------ black hole */

class BlackHole {
  constructor(small) {
    this.renderer = new THREE.WebGLRenderer({ antialias: false, alpha: false, powerPreference: 'high-performance' });
    this.renderer.setPixelRatio(1);
    this.u = {
      uRes: { value: new THREE.Vector2(1, 1) }, uT: { value: 0 }, uPhase: { value: 0 }, uWarp: { value: 0 },
      uMix: { value: 1 }, uFlash: { value: 0 }, uExpo: { value: 1.25 }, uRoll: { value: 0 },
      uRo: { value: new THREE.Vector3(0, 0, 25) }, uShift: { value: new THREE.Vector2() },
    };
    const mat = new THREE.ShaderMaterial({
      uniforms: this.u, defines: { STEPS: small ? 96 : 130 },
      vertexShader: 'void main(){ gl_Position = vec4(position.xy, 0., 1.); }',
      fragmentShader: BH_FRAG, depthTest: false, depthWrite: false,
    });
    const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat);
    mesh.frustumCulled = false;
    this.scene = new THREE.Scene();
    this.scene.add(mesh);
    this.camera = new THREE.Camera();
    this.scale = 1;      // lowered automatically on slow GPUs
    this.w = 0; this.h = 0;
  }

  // Render one frame and copy it into a visible 2D canvas.
  draw(target, p) {
    const cv = target.cv;
    const cw = cv.clientWidth, ch = cv.clientHeight;
    if (cw < 2 || ch < 2) return;
    const k = (cw < 700 ? 1.1 : 0.75) * this.scale;
    const w = Math.round(clamp(cw * k, 260, 1280));
    const h = Math.max(2, Math.round(w * ch / cw));
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    if (this.w !== w || this.h !== h) { this.renderer.setSize(w, h, false); this.w = w; this.h = h; }
    const u = this.u;
    u.uRes.value.set(w, h);
    u.uT.value = p.t; u.uPhase.value = p.phase || 0; u.uWarp.value = p.warp || 0; u.uMix.value = p.mix;
    u.uFlash.value = p.flash || 0; u.uExpo.value = p.expo || 1.25; u.uRoll.value = p.roll || 0;
    const ce = Math.cos(p.el), se = Math.sin(p.el);
    u.uRo.value.set(p.dist * ce * Math.sin(p.az), p.dist * se, p.dist * ce * Math.cos(p.az));
    u.uShift.value.set(p.sx || 0, p.sy || 0);
    this.renderer.render(this.scene, this.camera);
    target.ctx.drawImage(this.renderer.domElement, 0, 0);
  }
}

/* ------------------------------------------------------------------ particle field */

const FIELD_VERT = /* glsl */ `
attribute vec3 aGraph;
attribute vec3 aOrbit;
attribute vec3 aCluster;
attribute vec4 aSeed;
uniform vec4 uW;
uniform float uTime, uBright, uPx, uDrift, uTurb;
varying float vA;
varying vec3 vC;
void main(){
  vec3 f = position;
  f.y = mod(f.y + uDrift * (.55 + .9 * aSeed.x) + 12., 24.) - 12.;
  // each particle switches form at its own pace, so a transition ripples through the field
  vec4 w = pow(max(uW, vec4(1e-4)), vec4(1. + 3.5 * aSeed.x));
  w /= dot(w, vec4(1.));
  vec3 p = f * w.x + aGraph * w.y + aOrbit * w.z + aCluster * w.w;
  float ph = aSeed.w * 6.2831853;
  p += uTurb * (.35 + aSeed.x) * vec3(sin(ph + uTime * .7), cos(ph * 1.7 + uTime * .6), sin(ph * 2.3 + uTime * .5));
  vec4 mv = modelViewMatrix * vec4(p, 1.);
  gl_Position = projectionMatrix * mv;
  float tw = .72 + .28 * sin(uTime * (.5 + aSeed.y * 1.9) + ph);
  float big = aSeed.y * aSeed.y * aSeed.y;
  gl_PointSize = (1.1 + 3.4 * big) * uPx * (10. / max(.5, -mv.z));
  vA = uBright * tw * (.3 + .7 * aSeed.z) * smoothstep(.6, 3.5, -mv.z);
  vC = mix(vec3(.70, .81, 1.), vec3(1., .86, .64), smoothstep(.6, .98, fract(aSeed.x * 7.31)));
}`;

const FIELD_FRAG = /* glsl */ `
varying float vA;
varying vec3 vC;
void main(){
  vec2 d = gl_PointCoord - .5;
  float a = smoothstep(.25, 0., dot(d, d));
  gl_FragColor = vec4(vC * vA * a * a, 1.);
}`;

// which form each section asks for, and how bright the field may get behind its text
const FORMS = {
  hero: [0, 0], about: [1, .36], journey: [2, .36], experience: [2, .27], research: [3, .3],
  awards: [0, .55], works: [0, .26], 'works-more': [0, .26], life: [0, .55], twin: [0, .2], contact: [0, .3],
};

function buildForms(n) {
  const R = rng(20020611);
  const g = () => { let s = 0; for (let i = 0; i < 4; i++) s += R(); return (s - 2) * 1.2; };   // ~gaussian
  const field = new Float32Array(n * 3), graph = new Float32Array(n * 3), orbit = new Float32Array(n * 3),
    cluster = new Float32Array(n * 3), seed = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) {
    field[i * 3] = (R() - .5) * 36; field[i * 3 + 1] = (R() - .5) * 24; field[i * 3 + 2] = -15 + R() * 18;
    seed[i * 4] = R(); seed[i * 4 + 1] = R(); seed[i * 4 + 2] = R(); seed[i * 4 + 3] = R();
  }
  const put = (arr, i, x, y, z) => { arr[i * 3] = x; arr[i * 3 + 1] = y; arr[i * 3 + 2] = z; };
  const keep = (arr, i) => put(arr, i, field[i * 3], field[i * 3 + 1], field[i * 3 + 2]);

  // 1 — constellation graph: nodes joined by thin lines of particles
  const K = 44, nodes = [];
  for (let k = 0; k < K; k++) nodes.push([(R() - .5) * 17, (R() - .5) * 8.5, (R() - .5) * 6 - 1, .08 + .22 * R() * R()]);
  const edges = [];
  nodes.forEach((a, ai) => {
    const near = nodes.map((b, bi) => [Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), bi])
      .filter((e) => e[1] !== ai).sort((x, y) => x[0] - y[0]);
    for (let j = 0; j < 2; j++) if (near[j][0] < 6.5) edges.push([ai, near[j][1]]);
  });
  for (let i = 0; i < n; i++) {
    const r = R();
    if (r < .4) { const a = nodes[(R() * K) | 0]; put(graph, i, a[0] + g() * a[3], a[1] + g() * a[3], a[2] + g() * a[3]); }
    else if (r < .8) {
      const e = edges[(R() * edges.length) | 0], a = nodes[e[0]], b = nodes[e[1]], t = R(), j = .012;
      put(graph, i, a[0] + (b[0] - a[0]) * t + g() * j, a[1] + (b[1] - a[1]) * t + g() * j, a[2] + (b[2] - a[2]) * t + g() * j);
    } else keep(graph, i);
  }

  // 2 — orbits: three tilted ellipses, with a bright body riding each
  const rings = [[7.4, .34, .2], [5.1, .28, 2.3], [3., .4, 4.1]];
  const ct = Math.cos(1.13), st = Math.sin(1.13);
  for (let i = 0; i < n; i++) {
    const r = R();
    if (r < .72) {
      const ring = rings[(R() * 3) | 0];
      const body = R() < .22;
      const a = body ? ring[2] + g() * .05 : R() * 6.2831853;
      const rad = ring[0] * (1 + g() * (body ? .02 : .006));
      const x = Math.cos(a) * rad, z = Math.sin(a) * rad * (1 - ring[1]), y = g() * (body ? .1 : .02);
      put(orbit, i, x, y * ct - z * st, y * st + z * ct - 1.5);
    } else if (r < .78) { put(orbit, i, g() * .28, g() * .28, g() * .28 - 1.5); }
    else keep(orbit, i);
  }

  // 3 — five small spiral clusters, one per paper
  const cs = [[-7.2, 2.2, -2], [-3.4, -2.4, 0], [.6, 2.6, -3], [4.2, -1.8, -.5], [7.6, 1.6, -2.5]];
  for (let i = 0; i < n; i++) {
    if (R() < .78) {
      const c = cs[(R() * 5) | 0], k = cs.indexOf(c);
      const rad = Math.pow(R(), 1.7) * 1.9, arm = ((R() * 2) | 0) * Math.PI;
      const a = arm + rad * 2.6 + g() * .28, tilt = .9 + k * .37;
      const x = Math.cos(a) * rad, z = Math.sin(a) * rad, y = g() * .06 * (2 - rad);
      put(cluster, i, c[0] + x, c[1] + y * Math.cos(tilt) - z * Math.sin(tilt), c[2] + y * Math.sin(tilt) + z * Math.cos(tilt));
    } else keep(cluster, i);
  }
  return { field, graph, orbit, cluster, seed };
}

class Field {
  constructor(canvas, small) {
    this.cv = canvas;
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, powerPreference: 'high-performance' });
    this.dpr = Math.min(window.devicePixelRatio || 1, 1.75);
    this.renderer.setPixelRatio(this.dpr);
    this.renderer.setClearColor(0x05070D, 1);
    this.camera = new THREE.PerspectiveCamera(50, 1, .1, 80);
    this.camera.position.set(0, 0, 10);
    const n = small ? 15000 : 60000;
    const f = buildForms(n);
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(f.field, 3));
    geo.setAttribute('aGraph', new THREE.BufferAttribute(f.graph, 3));
    geo.setAttribute('aOrbit', new THREE.BufferAttribute(f.orbit, 3));
    geo.setAttribute('aCluster', new THREE.BufferAttribute(f.cluster, 3));
    geo.setAttribute('aSeed', new THREE.BufferAttribute(f.seed, 4));
    this.u = {
      uW: { value: new THREE.Vector4(1, 0, 0, 0) }, uTime: { value: 0 }, uBright: { value: 0 },
      uPx: { value: this.dpr }, uDrift: { value: 0 }, uTurb: { value: 0 },
    };
    this.points = new THREE.Points(geo, new THREE.ShaderMaterial({
      uniforms: this.u, vertexShader: FIELD_VERT, fragmentShader: FIELD_FRAG,
      blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, transparent: true,
    }));
    this.points.frustumCulled = false;
    this.scene = new THREE.Scene();
    this.scene.add(this.points);
    this.w = [1, 0, 0, 0];
    this.bright = 0; this.offY = 0;
    this.secs = Array.from(document.querySelectorAll('main > section'));
    this.resize(true);
  }

  resize(force) {
    const w = window.innerWidth, h = window.innerHeight;
    // mobile browsers change the height when the address bar slides; don't rebuild for that
    if (!force && w === this.vw && Math.abs(h - this.vh) < 140) return;
    this.vw = w; this.vh = h;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.fov = w < h ? 68 : 50;
    this.camera.updateProjectionMatrix();
  }

  frame(time, cx, cy) {
    const mid = window.innerHeight / 2;
    let cur = null, rel = 0;
    for (const s of this.secs) {
      const r = s.getBoundingClientRect();
      if (r.top <= mid && r.bottom > mid) { cur = s; rel = (mid - r.top) / Math.max(1, r.height) - .5; break; }
    }
    const [form, bright] = FORMS[cur ? cur.id : 'hero'] || FORMS.works;
    let top = 0;
    for (let i = 0; i < 4; i++) { this.w[i] += ((i === form ? 1 : 0) - this.w[i]) * .035; top = Math.max(top, this.w[i]); }
    this.bright += (bright - this.bright) * .05;
    this.offY += (rel * 5 * (1 - this.w[0]) - this.offY) * .08;      // formed shapes ride along with their section
    const u = this.u;
    u.uW.value.set(this.w[0], this.w[1], this.w[2], this.w[3]);
    u.uTime.value = time;
    u.uBright.value = this.bright;
    u.uDrift.value = window.scrollY * .0032;
    u.uTurb.value = (1 - top) * 1.6;
    this.points.rotation.y = Math.sin(time * .05) * .22 + cx * .1;
    this.points.rotation.x = cy * .06;
    this.points.position.y = this.offY;
    this.renderer.render(this.scene, this.camera);
  }
}

/* ------------------------------------------------------------------ director */

export function start() {
  const small = matchMedia('(max-width: 760px)').matches || matchMedia('(pointer: coarse)').matches;
  const targets = {};
  document.querySelectorAll('canvas[data-bh]').forEach((cv) => {
    targets[cv.dataset.bh] = { cv, ctx: cv.getContext('2d'), seen: false };
  });
  const bh = new BlackHole(small);
  const starsCv = document.getElementById('stars');
  let field = null;
  try { field = new Field(starsCv, small); } catch (e) { console.warn('particle field unavailable', e); }

  const io = new IntersectionObserver((es) => {
    es.forEach((e) => { for (const k in targets) if (targets[k].cv === e.target) targets[k].seen = e.isIntersecting; });
  }, { rootMargin: '80px' });
  for (const k in targets) io.observe(targets[k].cv);

  let mx = 0, my = 0, cx = 0, cy = 0;
  // drag anywhere on a black-hole section to orbit it; it keeps coasting after release
  const orbit = { az: 0, el: 0, vaz: 0, vel: 0, on: false, id: -1, x: 0, y: 0, host: null };
  for (const k in targets) {
    const host = targets[k].cv.parentElement;
    host.classList.add('orbitable');
    host.addEventListener('pointerdown', (e) => {
      if (intro || e.button !== 0 || e.target.closest('a, button, input')) return;
      Object.assign(orbit, { on: true, id: e.pointerId, x: e.clientX, y: e.clientY, vaz: 0, vel: 0, host });
      host.classList.add('dragging');
      root.classList.add('orbited');
    });
  }
  const release = (e) => {
    if (!orbit.on || e.pointerId !== orbit.id) return;
    orbit.on = false;
    orbit.host.classList.remove('dragging');
  };
  window.addEventListener('pointerup', release);
  window.addEventListener('pointercancel', release);
  window.addEventListener('pointermove', (e) => {
    mx = e.clientX / window.innerWidth - .5; my = e.clientY / window.innerHeight - .5;
    if (!orbit.on || e.pointerId !== orbit.id) return;
    const dx = e.clientX - orbit.x, dy = e.clientY - orbit.y;
    orbit.x = e.clientX; orbit.y = e.clientY;
    orbit.vaz = -dx * .0065;
    orbit.vel = e.pointerType === 'touch' ? 0 : dy * .0042;      // a vertical swipe on a phone scrolls the page
    orbit.az += orbit.vaz;
    orbit.el = clamp(orbit.el + orbit.vel, -.5, .72);
  }, { passive: true });
  window.addEventListener('resize', () => { if (field) field.resize(false); });

  root.classList.add('has-gl');
  const fill = document.getElementById('intro-fill'), pct = document.getElementById('intro-pct');
  let intro = root.classList.contains('intro');
  let t0 = performance.now() - (intro ? 0 : 13200);   // without the intro, start at the hero pose
  let lastBh = 0, prev = 0, slow = 0, frames = 0;
  // ?intro&t=5.9 holds the opening sequence at one moment (for checking a single frame)
  const hold = parseFloat(new URLSearchParams(location.search).get('t'));

  const flag = (name, on) => { if (root.classList.contains(name) !== on) root.classList.toggle(name, on); };
  const finishIntro = () => {
    intro = false;
    root.classList.remove('intro', 'intro-pre', 'intro-loaded', 'intro-enter');
    try { localStorage.setItem('lf-intro', '1'); } catch (e) { /* private mode */ }
  };
  const replay = () => {
    Object.assign(orbit, { az: 0, el: 0, vaz: 0, vel: 0, on: false });
    window.scrollTo({ top: 0, behavior: 'instant' });
    root.classList.remove('intro-loaded', 'intro-enter');
    root.classList.add('intro', 'intro-pre');
    intro = true; t0 = performance.now();
  };
  document.getElementById('intro-skip').addEventListener('click', () => { if (intro) t0 = performance.now() - INTRO_END * 1000; });
  document.querySelectorAll('[data-replay]').forEach((b) => b.addEventListener('click', replay));

  // wide screens: the hole sits to the right of the name; tall screens: above it, a little further away
  const heroPose = (asp) => (asp > 1.2 ? { sx: asp * .25, sy: .012, d: 25 } : { sx: .02, sy: .31, d: 40 });

  function introFrame(t, hero) {
    const asp = hero.cv.clientWidth / Math.max(1, hero.cv.clientHeight);
    const end = heroPose(asp);
    const x = clamp((t - 2.2) / 3.4);
    let phase = .03 * t + 1.6 * 3.4 * Math.pow(x, 4) / 4;
    if (t > 5.6) phase += 1.6 * (t - 5.6);
    const e = 1 - Math.pow(1 - clamp((t - 5.8) / 7.4), 3);
    const e2 = smooth(8.6, INTRO_END, t);
    bh.draw(hero, {
      t, phase, warp: Math.pow(x, 2.2), mix: smooth(5.75, 6.3, t), flash: Math.exp(-Math.pow((t - 5.95) / .3, 2)),
      expo: 1.25, roll: -.13, dist: 96 + (end.d - 96) * e,
      el: (9.5 + (4.2 - 9.5) * e - cy * 5 * e2) * DEG, az: .55 - .4 * e + cx * .22 * e2,
      sx: end.sx * e2, sy: end.sy * e2,
    });
    flag('intro-loaded', t >= 5.5);
    flag('intro-pre', t < 9.3);
    flag('intro-enter', t >= 11.8);
    const p = clamp(t / 5.5);
    fill.style.transform = 'scaleX(' + p.toFixed(3) + ')';
    pct.textContent = ('00' + Math.round(p * 100)).slice(-3);
    if (t >= INTRO_END && !(hold >= 0)) finishIntro();
  }

  function loop(now) {
    requestAnimationFrame(loop);
    if (root.classList.contains('vy-on')) { prev = now; return; }   // Voyage is on screen: Classic rests
    const dt = now - prev; prev = now;
    cx += (mx - cx) * .06; cy += (my - cy) * .06;
    if (!orbit.on) {                       // coast, then let the tilt settle back
      orbit.az += orbit.vaz; orbit.el = clamp(orbit.el + orbit.vel, -.5, .72);
      orbit.vaz *= .95; orbit.vel *= .9; orbit.el *= .997;
    }
    const t = intro && hold >= 0 ? hold : (now - t0) / 1000;
    const hero = targets.hero, far = targets.far;
    let drewBh = false;

    if (intro && hero) {
      if (now - lastBh > 15) { lastBh = now; introFrame(t, hero); drewBh = true; }
    } else if (now - lastBh > 30) {
      if (hero && hero.seen) {
        const asp = hero.cv.clientWidth / Math.max(1, hero.cv.clientHeight);
        const sc = clamp(window.scrollY / Math.max(1, hero.cv.clientHeight));
        const pose = heroPose(asp);
        bh.draw(hero, Object.assign(pose, {
          t, mix: 1, expo: 1.25, roll: -.13, dist: pose.d + 10 * sc,
          el: (4.2 - cy * 5 + 1.4 * Math.sin(t * .23)) * DEG + orbit.el,
          az: .15 + .016 * (t - 13.2) + cx * .22 + orbit.az,
        }));
        drewBh = true;
      } else if (far && far.seen) {
        bh.draw(far, {
          t, mix: 1, expo: 1.2, roll: .1, dist: 64, el: (7 - cy * 6) * DEG + orbit.el,
          az: 2.4 + .016 * t + cx * .25 + orbit.az, sx: 0, sy: -.035,
        });
        far.cv.classList.add('on');
        drewBh = true;
      }
      if (drewBh) lastBh = now;
    }
    if (hero && drewBh && !hero.cv.classList.contains('on') && (intro || hero.seen)) hero.cv.classList.add('on');

    // the field is hidden behind the hero while the page sits at the top
    if (field && !intro && window.scrollY > 2) field.frame(now / 1000, cx, cy);

    // slow GPU: step the black hole's resolution down until frames arrive on time
    if (drewBh && dt < 400) {
      frames++; if (dt > 42) slow++;
      if (frames >= 45) {
        if (slow > 27 && bh.scale > .45) bh.scale *= .8;
        frames = 0; slow = 0;
      }
    }
  }
  requestAnimationFrame((now) => { prev = now; if (intro) t0 = now; loop(now); });
}
