// Voyage renderer. One full-screen pass shows a key-art plate, or blends two of them during a
// transition (zoom about a point, radial blur, warp streaks, iris, flash); a second pass draws
// star points flying toward the camera. Plain WebGL: nothing here needs a library.
const ART = (n) => 'assets/img/vy_' + n + '.webp';
const IA = 1.5;                        // every plate is 3:2
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const mix = (a, b, k) => a + (b - a) * k;
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const ease = {
  io: (k) => (k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
  out: (k) => 1 - Math.pow(1 - k, 3),
  in: (k) => k * k * k,
  expoOut: (k) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k)),
  expoIn: (k) => (k <= 0 ? 0 : Math.pow(2, 10 * k - 10)),
};

const VS = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0.,1.);}';
const FS = `precision highp float;
varying vec2 v;
uniform sampler2D A,B;
uniform vec4 vA,vB;
uniform vec2 fA,fB,irisC,res;
uniform float blurA,blurB,hueA,hueB,mixAB,hasB,flash,iris,streak,time,dim,sat,aspect;
float h1(float n){return fract(sin(n*91.3458)*47453.5453);}
float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec3 hue(vec3 c,float a){
  if(abs(a)<.001)return c;
  const vec3 k=vec3(.57735);float ca=cos(a),sa=sin(a);
  return c*ca+cross(k,c)*sa+k*dot(k,c)*(1.-ca);
}
float inside(vec2 u){vec2 e=smoothstep(vec2(0.),vec2(.004),u)*smoothstep(vec2(0.),vec2(.004),1.-u);return e.x*e.y;}
vec3 plate(sampler2D T,vec4 V,vec2 f,float blur,float hu,vec2 s){
  if(blur<.003){vec2 u=(s-.5)*V.xy+V.zw;return hue(texture2D(T,u).rgb,hu)*inside(u);}
  vec3 c=vec3(0.);
  for(int i=0;i<16;i++){
    float k=1.-blur*float(i)/15.;
    vec2 u=((f+(s-f)*k)-.5)*V.xy+V.zw;
    c+=texture2D(T,u).rgb*inside(u);
  }
  return hue(c/16.,hu);
}
vec3 streaks(vec2 s){
  vec2 q=(s-fA)*vec2(aspect,1.);float r=length(q),a=atan(q.y,q.x);vec3 c=vec3(0.);
  for(int L=0;L<3;L++){
    float n=140.+90.*float(L),cell=floor(a/6.2831853*n),h=h1(cell+float(L)*17.3),g=h1(cell*1.7+3.1+float(L));
    float w=abs(fract(a/6.2831853*n)-.5)*2.;
    float seg=fract(r*(.9+g*1.6)-time*(1.6+g*2.4)+h*7.);
    float b=pow(h,7.)*smoothstep(1.,.2,w)*smoothstep(0.,.25,seg)*smoothstep(1.,.5,seg);
    c+=b*mix(vec3(.62,.78,1.),vec3(1.,.82,.56),step(.62,g));
  }
  return c*smoothstep(.02,.55,r)*2.6+vec3(1.,.9,.72)*.5*smoothstep(.22,0.,r);
}
void main(){
  vec2 s=vec2(v.x,1.-v.y);
  vec3 col=plate(A,vA,fA,blurA,hueA,s);
  if(hasB>.5){
    vec3 b=plate(B,vB,fB,blurB,hueB,s);
    if(iris>=0.){
      float d=length((s-irisC)*vec2(aspect,1.));
      col=mix(col,b,smoothstep(iris,iris-.014,d));
      col+=vec3(1.,.82,.55)*smoothstep(.022,0.,abs(d-iris))*.85*smoothstep(0.,.03,iris)*smoothstep(1.25,.9,iris);
    }else col=mix(col,b,mixAB);
  }
  if(streak>.002)col+=streaks(s)*streak;
  float l=dot(col,vec3(.3,.59,.11));
  col=mix(vec3(l),col,sat)*dim;
  col*=1.-.42*pow(length((s-.5)*vec2(1.,.86))*1.3,2.8);
  col+=(h2(s*res+fract(time)*61.)-.5)*.045;
  col=mix(col,vec3(1.,.95,.84),flash);
  gl_FragColor=vec4(col,1.);
}`;
const PVS = `attribute vec4 a;
uniform float t,aspect,dpr,str;uniform vec2 off;
varying float o;varying float g;
void main(){
  float z=fract(a.z-t),d=mix(.06,1.,z);
  vec2 xy=(a.xy+off*(1.-z)*.5)/d*.34;
  gl_Position=vec4(xy.x/max(aspect,.6),xy.y,0.,1.);
  o=smoothstep(1.,.82,z)*smoothstep(0.,.07,z)*(.35+.65*a.w)*str;
  g=a.w;
  gl_PointSize=dpr*(1.+3.2*(1.-z)*(1.-z))*(.6+a.w);
}`;
const PFS = `precision mediump float;varying float o;varying float g;
void main(){float d=length(gl_PointCoord-.5);float c=smoothstep(.5,.05,d);
gl_FragColor=vec4(mix(vec3(.72,.84,1.),vec3(1.,.86,.62),step(.7,g))*c*o,1.);}`;

export function createStage(canvas) {
  let gl, prog, pprog, quad, pbuf, U = {}, PU = {};
  const NP = Math.min(1400, Math.round(700 + innerWidth * .5));
  const tex = new Map();              // name -> { t, used } or a pending promise
  const st = {
    W: 1, H: 1, dpr: 1, time: 0,
    a: null, b: null,                 // { name, cx, cy, hue }
    k: 0, tr: null,                   // running transition
    ptr: [0, 0], ptrT: [0, 0], pan: [0, 0], zoom: 1,
    fly: .012, flyT: .012, travel: 0, stars: .55, starsT: .55,
    p: {},                            // per-frame uniforms written by a transition
    running: false, raf: 0, last: 0, onframe: null, lost: false,
  };

  function compile(vs, fs, attr) {
    const mk = (type, src) => {
      const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      return s;
    };
    const p = gl.createProgram();
    gl.attachShader(p, mk(gl.VERTEX_SHADER, vs)); gl.attachShader(p, mk(gl.FRAGMENT_SHADER, fs));
    gl.bindAttribLocation(p, 0, attr);
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    return p;
  }
  function init() {
    gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' })
      || canvas.getContext('webgl', { antialias: false, alpha: false });
    if (!gl) throw new Error('no webgl');
    prog = compile(VS, FS, 'p'); pprog = compile(PVS, PFS, 'a');
    U = {}; PU = {};
    ['A', 'B', 'vA', 'vB', 'fA', 'fB', 'irisC', 'res', 'blurA', 'blurB', 'hueA', 'hueB', 'mixAB', 'hasB', 'flash', 'iris', 'streak', 'time', 'dim', 'sat', 'aspect']
      .forEach((n) => { U[n] = gl.getUniformLocation(prog, n); });
    ['t', 'aspect', 'dpr', 'str', 'off'].forEach((n) => { PU[n] = gl.getUniformLocation(pprog, n); });
    quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const pts = new Float32Array(NP * 4);
    for (let i = 0; i < NP; i++) {
      pts[i * 4] = (Math.random() * 2 - 1) * 3; pts[i * 4 + 1] = (Math.random() * 2 - 1) * 3;
      pts[i * 4 + 2] = Math.random(); pts[i * 4 + 3] = Math.random();
    }
    pbuf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, pbuf); gl.bufferData(gl.ARRAY_BUFFER, pts, gl.STATIC_DRAW);
    tex.clear();
  }
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); st.lost = true; });
  canvas.addEventListener('webglcontextrestored', () => {
    try { init(); st.lost = false; const a = st.a; if (a) load(a.name); } catch (e) { /* stays dark; Classic is one click away */ }
  });

  function load(name) {
    const hit = tex.get(name);
    if (hit) { if (hit.t) hit.used = st.time; return hit.t ? Promise.resolve(hit) : hit; }
    const pr = new Promise((res, rej) => {
      const im = new Image(); let tries = 0;
      im.decoding = 'async';
      im.onload = () => {
        const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
        gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        const rec = { t, used: st.time }; tex.set(name, rec);
        // keep only the plates in use plus a few recent ones: each is ~6 MB on the GPU
        if (tex.size > 6) {
          const keep = [st.a && st.a.name, st.b && st.b.name, name];
          [...tex.entries()].filter(([n, r]) => r.t && !keep.includes(n)).sort((x, y) => x[1].used - y[1].used)
            .slice(0, tex.size - 6).forEach(([n, r]) => { gl.deleteTexture(r.t); tex.delete(n); });
        }
        res(rec);
      };
      im.onerror = () => {             // slow connections drop images: try again a few times
        if (tries++ < 3) setTimeout(() => { im.src = ART(name) + '?r=' + tries; }, 800 * tries);
        else { tex.delete(name); rej(new Error('art ' + name)); }
      };
      im.src = ART(name);
    });
    tex.set(name, pr);
    return pr;
  }

  /* image uv = (screen - .5) * (sx, sy) + (cx, cy); screen runs 0..1 from the top-left corner */
  function baseView(sc, zoom, pan) {
    const a = st.W / st.H; let sx, sy;
    if (a > IA) { sx = 1; sy = IA / a; } else { sy = 1; sx = a / IA; }
    sx /= zoom; sy /= zoom;
    const cx = sx >= 1 ? .5 : clamp(sc.cx + pan[0], sx / 2, 1 - sx / 2);
    const cy = sy >= 1 ? .5 : clamp(sc.cy + pan[1], sy / 2, 1 - sy / 2);
    return [sx, sy, cx, cy];
  }
  const about = (V, F, k) => [V[0] / k, V[1] / k, F[0] + (V[2] - F[0]) / k, F[1] + (V[3] - F[1]) / k];
  const toScreen = (V, F) => [(F[0] - V[2]) / V[0] + .5, (F[1] - V[3]) / V[1] + .5];
  function restView(sc, live) {
    const drift = [Math.sin(st.time * .11) * .004, Math.cos(st.time * .09) * .003];
    const pan = live ? [st.pan[0] + st.ptr[0] * .012 + drift[0], st.pan[1] + st.ptr[1] * .01 + drift[1]] : [0, 0];
    return baseView(sc, 1.05 * (live ? st.zoom : 1), pan);
  }

  function draw() {
    if (st.lost || !st.a) return;
    const a = tex.get(st.a.name), b = st.b && tex.get(st.b.name);
    if (!a || !a.t) return;
    const p = st.p;
    const VA = p.vA || restView(st.a, !st.tr), VB = st.b ? (p.vB || restView(st.b, false)) : VA;
    st.view = st.tr && st.b && (p.spotB || 0) > .5 ? VB : VA;
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.disable(gl.BLEND);
    gl.useProgram(prog);
    gl.bindBuffer(gl.ARRAY_BUFFER, quad);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, a.t); gl.uniform1i(U.A, 0);
    gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, b && b.t ? b.t : a.t); gl.uniform1i(U.B, 1);
    gl.uniform4fv(U.vA, VA); gl.uniform4fv(U.vB, VB);
    gl.uniform2fv(U.fA, p.fA || [.5, .5]); gl.uniform2fv(U.fB, p.fB || [.5, .5]);
    gl.uniform2fv(U.irisC, p.irisC || [.5, .5]); gl.uniform2f(U.res, canvas.width, canvas.height);
    gl.uniform1f(U.blurA, p.blurA || 0); gl.uniform1f(U.blurB, p.blurB || 0);
    gl.uniform1f(U.hueA, st.a.hue || 0); gl.uniform1f(U.hueB, (st.b && st.b.hue) || 0);
    gl.uniform1f(U.mixAB, p.mix || 0); gl.uniform1f(U.hasB, b && b.t ? 1 : 0);
    gl.uniform1f(U.flash, p.flash || 0); gl.uniform1f(U.iris, p.iris == null ? -1 : p.iris);
    gl.uniform1f(U.streak, p.streak || 0); gl.uniform1f(U.time, st.time % 600);
    gl.uniform1f(U.dim, p.dim == null ? 1 : p.dim); gl.uniform1f(U.sat, p.sat == null ? 1 : p.sat);
    gl.uniform1f(U.aspect, st.W / st.H);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    // star points, added on top
    if (st.stars > .01) {
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      gl.useProgram(pprog);
      gl.bindBuffer(gl.ARRAY_BUFFER, pbuf);
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 0, 0);
      gl.uniform1f(PU.t, st.travel % 1); gl.uniform1f(PU.aspect, st.W / st.H);
      gl.uniform1f(PU.dpr, st.dpr); gl.uniform1f(PU.str, st.stars);
      gl.uniform2f(PU.off, -st.ptr[0] * .5 - st.pan[0] * 6, st.ptr[1] * .5 + st.pan[1] * 6);
      gl.drawArrays(gl.POINTS, 0, NP);
    }
  }

  function frame(now) {
    if (!st.running) return;
    const dt = Math.min(.05, (now - st.last) / 1000 || 0); st.last = now; st.time += dt;
    st.ptr[0] += (st.ptrT[0] - st.ptr[0]) * Math.min(1, dt * 3.5);
    st.ptr[1] += (st.ptrT[1] - st.ptr[1]) * Math.min(1, dt * 3.5);
    st.fly += (st.flyT - st.fly) * Math.min(1, dt * 2.5);
    st.stars += (st.starsT - st.stars) * Math.min(1, dt * 2.5);
    st.travel += dt * st.fly;
    if (st.tr) {
      const tr = st.tr; tr.t += dt;
      const k = clamp(tr.t / tr.dur, 0, 1);
      st.p = {}; tr.fn(k, st.p);
      if (k >= 1) { st.tr = null; tr.done(); }
    }
    draw();
    if (st.onframe) st.onframe(dt);
    st.raf = requestAnimationFrame(frame);
  }

  function resize() {
    st.dpr = Math.min(window.devicePixelRatio || 1, innerWidth < 800 ? 2 : 1.75);
    st.W = canvas.clientWidth || innerWidth; st.H = canvas.clientHeight || innerHeight;
    canvas.width = Math.round(st.W * st.dpr); canvas.height = Math.round(st.H * st.dpr);
  }

  const run = (dur, fn) => new Promise((done) => { st.tr = { t: 0, dur, fn, done }; });

  /* ---------- transitions ---------- */
  // Each takes the plate we are leaving (st.a) to `to`. F and G are points on the two images (uv).
  async function swap(to, type, o = {}) {
    await load(to.name);
    if (!st.a) { st.a = to; st.p = {}; return; }
    const from = st.a, VA0 = restView(from, true), F = o.from || [from.cx, from.cy], G = o.to || [to.cx, to.cy];
    st.pan = [0, 0]; st.zoom = 1;
    st.b = to;
    const VB0 = restView(to, false), fA = toScreen(VA0, F), fB = toScreen(VB0, G);
    const fin = () => { st.a = to; st.b = null; st.p = {}; };
    if (type === 'cut') { fin(); return; }
    if (type === 'fade' || o.calm) {
      await run(o.calm ? .3 : (o.dur || .7), (k, p) => { p.mix = ease.io(k); p.vA = VA0; p.vB = VB0; p.spotB = k > .5 ? 1 : 0; });
    } else if (type === 'back') {         // step back out: the old plate shrinks away, the new one settles
      await run(o.dur || .9, (k, p) => {
        const e = ease.out(k);
        p.vA = about(VA0, F, 1 - .1 * e); p.vB = about(VB0, G, 1.16 - .16 * e);
        p.fB = fB; p.blurB = .12 * (1 - e); p.mix = ss(.05, .7, k); p.spotB = 1;
      });
    } else if (type === 'pull') {         // T1: out of the horizon, the hole becomes the galaxy's core
      st.flyT = -.5;
      await run(o.dur || 2.4, (k, p) => {
        const e = ease.expoOut(k);
        p.vA = about(VA0, F, 1 / (1 + 9 * e)); p.fA = fA; p.blurA = .25 * ss(0, .3, k);
        p.vB = about(VB0, G, 3.4 - 2.4 * ease.out(k)); p.fB = fB; p.blurB = .4 * (1 - ss(.2, .9, k));
        p.mix = ss(.12, .62, k); p.spotB = 1;
      });
      st.flyT = .012;
    } else if (type === 'dive') {         // T2, T4: lock on a point and dive at it
      st.flyT = .9;
      await run(o.dur || 1.7, (k, p) => {
        const e = ease.expoIn(Math.min(1, k * 1.25));
        p.vA = about(VA0, F, 1 + 7 * e); p.fA = fA; p.blurA = .55 * e;
        const s = ease.out(ss(.45, 1, k));
        p.vB = about(VB0, G, 1.5 - .5 * s); p.fB = fB; p.blurB = .45 * (1 - s);
        p.mix = ss(.5, .86, k); p.flash = .16 * ss(.45, .62, k) * (1 - ss(.62, .9, k)); p.spotB = k > .6 ? 1 : 0;
      });
      st.flyT = .012;
    } else if (type === 'warp') {         // T3: stars stretch, a flash, then the destination decelerates in
      const w = { name: 'warp', cx: .5, cy: .5 }; await load('warp');
      st.b = w; st.flyT = 3; st.starsT = 0;
      const VW = restView(w, false);
      await run(1.15, (k, p) => {
        const e = ease.in(k);
        p.vA = about(VA0, F, 1 + 3.5 * e); p.fA = fA; p.blurA = .6 * e; p.streak = ss(0, .7, k);
        p.vB = about(VW, [.5, .5], 1.6 - .4 * k); p.fB = [.5, .5]; p.blurB = .2; p.mix = ss(.45, 1, k);
      });
      st.a = w; st.b = to;
      await run(1.45, (k, p) => {
        const s = ease.out(ss(.2, 1, k));
        p.vA = about(VW, [.5, .5], 1.2 + 1.6 * k); p.fA = [.5, .5]; p.blurA = .3 + .4 * k;
        p.vB = about(VB0, G, 1.55 - .55 * s); p.fB = fB; p.blurB = .5 * (1 - s);
        p.streak = 1 - ss(.15, .6, k); p.mix = ss(.14, .4, k);
        p.flash = .92 * ss(.05, .2, k) * (1 - ss(.2, .55, k)); p.spotB = k > .3 ? 1 : 0;
      });
      st.flyT = .012; st.starsT = .55;
    } else if (type === 'dock') {         // T5: push into the port, the airlock opens like an iris
      const d = { name: 'dock', cx: .5, cy: .5 }; await load('dock');
      st.b = d;
      const VD = restView(d, false);
      await run(1.25, (k, p) => {
        const e = ease.in(k);
        p.vA = about(VA0, F, 1 + 5 * e); p.fA = fA; p.blurA = .45 * e;
        p.vB = about(VD, [.5, .5], 1.3 - .3 * ease.out(k)); p.fB = [.5, .5]; p.blurB = .3 * (1 - k); p.mix = ss(.5, .95, k);
      });
      st.a = d; st.b = to;
      await run(1.75, (k, p) => {
        const e = ease.io(k);
        p.vA = about(VD, [.5, .5], 1 + 2.6 * e); p.fA = [.5, .5]; p.blurA = .25 * e;
        p.vB = about(VB0, G, 1.22 - .22 * ease.out(k)); p.irisC = [.5, .5];
        p.iris = 1.35 * ease.in(ss(.12, 1, k)); p.spotB = k > .7 ? 1 : 0;
      });
    }
    fin();
  }

  init();
  return {
    load, swap, resize, ease,
    get busy() { return !!st.tr; },
    get size() { return [st.W, st.H]; },
    set(sc) { st.a = sc; st.b = null; st.p = {}; return load(sc.name); },
    /** image uv -> css pixels on the plate currently treated as "the scene" */
    project(u, v) { const V = st.view || restView(st.a || { cx: .5, cy: .5 }, true); return [((u - V[2]) / V[0] + .5) * st.W, ((v - V[3]) / V[1] + .5) * st.H, st.W / V[0], st.H / V[1]]; },
    pointer(x, y) { st.ptrT = [x, y]; },
    panBy(dx, dy) {
      const V = st.view, a = st.a; if (!V || !a) return;
      const lim = (c, s) => (s >= 1 ? [0, 0] : [s / 2 - c - .03, 1 - s / 2 - c + .03]);
      const lx = lim(a.cx, V[0]), ly = lim(a.cy, V[1]);
      st.pan[0] = clamp(st.pan[0] - dx / st.W * V[0], Math.min(lx[0], 0), Math.max(lx[1], 0));
      st.pan[1] = clamp(st.pan[1] - dy / st.H * V[1], Math.min(ly[0], 0), Math.max(ly[1], 0));
    },
    resetPan() { st.pan = [0, 0]; st.zoom = 1; },
    setZoom(z) { st.zoom = z; },
    setFly(v) { st.flyT = v; },
    setStars(v) { st.starsT = v; },
    fx(dur, fn) { return run(dur, fn).then(() => { st.p = {}; }); },
    onframe(fn) { st.onframe = fn; },
    start() { if (st.running) return; st.running = true; st.last = performance.now(); resize(); st.raf = requestAnimationFrame(frame); },
    stop() { st.running = false; cancelAnimationFrame(st.raf); },
  };
}
