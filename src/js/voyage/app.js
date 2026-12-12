// Voyage: the same page, explored as a star map. Every word of content is the Classic page's own
// DOM: sections and articles are moved into the panels here and moved back when you leave, so
// the two versions cannot drift apart. Only the HUD labels below are written here.
import { createStage } from './gl.js';

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
const root = document.documentElement;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
const B = (x, y) => [x / 1440, (y + 30) / 960];      // design-board pixels -> plate uv
const txt = (el) => (el ? el.textContent.replace(/\s+/g, ' ').trim() : '');

function h(tag, a, ...kids) {
  const el = document.createElement(tag);
  for (const k in (a || {})) {
    const v = a[k];
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k === 'html') el.innerHTML = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? '' : v);
  }
  kids.flat(3).forEach((c) => { if (c != null && c !== false) el.append(c); });
  return el;
}
const RETICLE = '<svg viewBox="-30 -30 60 60" aria-hidden="true"><circle class="r1" r="17"/><circle class="r2" r="24"/><path d="M-29 0h7M22 0h7M0-29v7M0 22v7"/><circle class="dot" r="3"/></svg>';
const CORNERS = '<i class="c tl"></i><i class="c tr"></i><i class="c bl"></i><i class="c br"></i>';

/* ---------- the ten systems ---------- */
const SECS = [
  { id: 'hero', zh: '黑洞', art: 'hole', cx: .68, cy: .43, at: B(432, 348) },
  { id: 'about', zh: '母星', art: 'planet', cx: .3, cy: .5, at: B(512, 177) },
  { id: 'journey', zh: '四星轨道', art: 'journey', cx: .27, cy: .45, at: B(245, 171) },
  { id: 'experience', zh: '空间站', art: 'station', cx: .45, cy: .5, at: B(87, 208) },
  { id: 'research', zh: '星云', art: 'nebula', cx: .5, cy: .5, at: B(182, 623) },
  { id: 'awards', zh: '星座', art: 'awards', cx: .3, cy: .45, at: B(547, 638) },
  { id: 'works', zh: '行星系', art: 'system', cx: .4, cy: .5, at: B(667, 525) },
  { id: 'life', zh: '宜居行星', art: 'life', cx: .3, cy: .5, at: B(729, 385) },
  { id: 'twin', zh: '点云体', art: 'twin', cx: .33, cy: .45, at: B(856, 536) },
  { id: 'contact', zh: '远去的信标', art: 'contact', cx: .26, cy: .62, at: B(950, 835) },
];
const byId = {};
const PLANETS = [   // where each project sits in the system plate, and which world you land on
  [484, 441, 'planet', 0], [695, 232, 'giant', -1.25], [797, 354, 'planet', -.75], [547, 355, 'rocky', 0],
  [667, 497, 'rocky', 2.9], [902, 598, 'giant', 3.05], [183, 264, 'rocky', -.45], [247, 135, 'rocky', -.9],
  [179, 541, 'asteroid', 0], [264, 600, 'asteroid', .5], [474, 711, 'asteroid', -.5], [598, 761, 'asteroid', 1.1], [862, 826, 'asteroid', 2.2],
];
const PAPERS = [B(791, 514), B(320, 201), B(1122, 419), B(863, 812), B(470, 596), B(282, 737)];
const SCENE = {
  title: { name: 'hole', cx: .68, cy: .43 }, map: { name: 'map', cx: .4, cy: .5 }, cruise: { name: 'cruise', cx: .5, cy: .46 },
  interior: { name: 'interior', cx: .5, cy: .45 },
};
const WALLS = [[...B(1186, 150), ...B(1336, 600)], [...B(1060, 250), ...B(1130, 546)]];   // the two wall panels in the archive plate
const SAT = [[B(393, 196), .13, 14], [B(640, 330), .136, -14]];                              // where figure cards orbit: centre, width, tilt
const CATS = ['all', 'agent', 'fullstack', 'ml', '3d', 'research'];

function readPage() {
  SECS.forEach((s, i) => {
    const el = document.getElementById(s.id);
    const tag = $$('span', el).find((x) => /^\d\d \/ /.test(txt(x)));
    Object.assign(s, { i, el, no: txt(tag).slice(0, 2), en: txt(tag).slice(5), tag: txt(tag), row: tag.parentElement, meta: txt(tag.nextElementSibling) });
    s.head = $('h1, h2', el);
    const nx = s.head.nextElementSibling;
    s.subEl = nx && nx.tagName === 'P' && /^[\x20-\x7E]+$/.test(txt(nx)) ? nx : null;
    s.short = txt(s.head).length > 10 ? s.en : txt(s.head);
    byId[s.id] = s;
  });
  byId.works.items = $$('article[data-cat]').map((el, i) => {
    const col = el.lastElementChild, kids = Array.from(col.children), cut = kids.findIndex((k) => k.tagName === 'DIV');
    const P = PLANETS[i];
    return { el, no: txt(kids[0]), name: txt($('h2', el)), sub: txt($('h2', el).nextElementSibling), cats: el.dataset.cat.split(' '),
      headEls: kids.slice(0, cut + 1), at: B(P[0], P[1]), scene: { name: P[2], cx: .3, cy: .52, hue: P[3] }, img: $('img', el) };
  });
  byId.experience.items = $$('#experience article').map((el, i) => ({
    el, no: 'ABCDE'[i], name: txt($('h2', el)), tag: txt($('img.logo + span', el)),
    date: txt($$('p', el).find((p) => /^\d{4}\.\d\d/.test(txt(p)))), img: $('img:not(.logo)', el) || $('img.logo', el), logo: !$('img:not(.logo)', el),
  }));
  const papers = $$('#research article').map((el) => {
    const badge = $$('span', el.lastElementChild.firstElementChild);
    return { el, status: txt(badge[0]), extra: txt(badge[1]), name: txt($('h2', el)).split(':')[0], img: $('img', el) };
  });
  const pat = $('#patents');
  papers.push({ el: pat, status: txt($('h2', pat)), extra: '', name: txt($('span', pat)), img: null, gold: true });
  papers.forEach((p, i) => { p.at = PAPERS[i]; p.no = String(i + 1); });
  byId.research.items = papers;
}

/* ---------- state ---------- */
let ui, stage, stageEl, spotsEl, crumbsEl, hintsEl, progEl, loadEl, routeEl;
let view = { k: 'none' }, here = 'hero', busy = false, spots = [], tick = null, built = false;
const seen = new Set();
try { (JSON.parse(localStorage.getItem('lf-vy-seen')) || []).forEach((x) => seen.add(x)); } catch (e) { /* first visit */ }
const mark = (id) => { seen.add(id); here = id; try { localStorage.setItem('lf-vy-seen', JSON.stringify([...seen])); } catch (e) { /* private mode */ } };
const narrow = () => innerWidth < 860;

/* content moves in, and back out again */
const ported = [], extras = [];
function port(el, host) {
  const m = document.createComment('vy');
  el.parentNode.insertBefore(m, el); host.append(el); ported.push([el, m]);
  return host;
}
function unport() {
  extras.splice(0).forEach((e) => e.remove());
  while (ported.length) { const [el, m] = ported.pop(); m.parentNode.insertBefore(el, m); m.remove(); }
  $$('.vy-hide').forEach((e) => e.classList.remove('vy-hide'));
}
const hide = (...els) => els.forEach((e) => e && e.classList.add('vy-hide'));
const cloneKids = (el) => Array.from(el.childNodes).map((n) => n.cloneNode(true));

/* ---------- pieces of HUD ---------- */
function panel(side, ...kids) {
  const body = h('div', { class: 'vy-scroll', tabindex: '0' }, kids);
  const p = h('section', { class: 'vy-panel vy-' + side }, h('button', { class: 'vy-grip', type: 'button', 'aria-label': '展开或收起内容', onclick: () => p.classList.toggle('open') }), body);
  p.insertAdjacentHTML('beforeend', CORNERS);
  p.body = body;
  return p;
}
function spot(at, cls, label, onclick, opts = {}) {
  const el = h('button', { class: 'vy-spot ' + cls, type: 'button', onclick, 'aria-label': opts.aria || txt(label) }, h('span', { class: 'vy-ret', html: opts.glyph || RETICLE }), label);
  spotsEl.append(el);
  const s = { el, at };
  spots.push(s);
  return s;
}
function quad(rect, cls, kids, onclick, aria) {
  const el = h(onclick ? 'button' : 'div', { class: 'vy-quad ' + cls, type: onclick ? 'button' : null, onclick, 'aria-label': aria, 'aria-hidden': onclick ? null : 'true' }, kids);
  spotsEl.append(el);
  const s = { el, rect };
  spots.push(s);
  return s;
}
function setCrumbs(parts) {
  crumbsEl.replaceChildren(...parts.flatMap((p, i) => {
    const node = p.go ? h('button', { type: 'button', onclick: p.go }, p.t) : h('span', { class: i === parts.length - 1 ? 'on' : '' }, p.t);
    return i ? [h('i', {}, '/'), node] : [node];
  }));
}
function setHints(list) {
  hintsEl.replaceChildren(...list.map(([k, t, fn]) => h(fn ? 'button' : 'span', { class: 'vy-hint', type: fn ? 'button' : null, onclick: fn }, h('kbd', {}, k), t)));
}
function setProg() {
  const n = SECS.filter((s) => seen.has(s.id)).length;
  progEl.replaceChildren('已探索', h('span', { class: 'vy-ticks' }, SECS.map((s) => h('i', { class: seen.has(s.id) ? 'on' : '' }))), h('b', {}, String(n).padStart(2, '0') + ' / ' + SECS.length));
}
function headBlock(s, extra) {
  return h('div', { class: 'vy-head' },
    h('p', { class: 'vy-mono gold' }, s.tag, h('span', {}, s.zh)),
    h('h2', { class: 'vy-h' + (txt(s.head).length > 10 ? ' long' : '') }, cloneKids(s.head)),
    s.subEl && h('p', { class: 'vy-sub' }, txt(s.subEl)),
    s.meta && h('p', { class: 'vy-mono' }, s.meta), extra);
}
const thumb = (img, cls) => img && h('img', { class: cls || 'vy-th', src: img.getAttribute('src'), alt: '', loading: 'lazy', decoding: 'async' });

/* ---------- views ---------- */
function sceneOf(v) {
  if (v.k === 'title' || v.k === 'map' || v.k === 'cruise') return SCENE[v.k];
  const s = byId[v.id];
  if (v.k === 'item') {
    if (v.id === 'works') return s.items[v.i].scene;
    if (v.id === 'experience') return SCENE.interior;
  }
  return { name: s.art, cx: s.cx, cy: s.cy };
}

function buildTitle() {
  const s = byId.hero, copy = $('.hero-copy', s.el);
  const box = h('div', { class: 'vy-title' }, h('p', { class: 'vy-mono' }, h('span', { class: 'gold' }, s.tag), h('span', {}, cloneKids(s.row.lastElementChild))));
  stageEl.append(box);
  port(copy, box);
  const start = h('button', { class: 'vy-btn primary', type: 'button', onclick: () => go({ k: 'map' }, 'pull', { from: B(979, 386), to: byId.hero.at }) }, '开始航行 ', h('span', { 'aria-hidden': 'true' }, '→'));
  $('.x-enter', copy).prepend(start); extras.push(start);
  box.append(h('p', { class: 'vy-mono vy-ready' }, '星图已就绪 · 10 个星系 · ' + byId.works.items.length + ' 颗行星 · 1 座空间站'));
  setCrumbs([{ t: s.no + ' / ' + s.en }]);
  setHints([['Enter', '开始航行', () => start.click()]]);
  mark('hero');
}

function buildMap(v) {
  let sel = v.sel || (SECS.find((s) => !seen.has(s.id)) || byId.about).id;
  const card = h('div', { class: 'vy-cardhost' });
  routeEl = h('div', { class: 'vy-route' }); spotsEl.append(routeEl);
  const marks = SECS.map((s) => spot(s.at, 'sys' + (s.id === 'contact' ? ' left' : ''), h('span', { class: 'vy-lab' }, h('b', {}, s.no), h('span', { class: 'kai' }, s.short), h('small', {}, s.zh + ' · ' + s.en)), () => pick(s.id), { aria: s.no + ' ' + s.short }));
  function pick(id) {
    sel = id; view.sel = id;
    const s = byId[id], d = Math.hypot(s.at[0] - byId[here].at[0], (s.at[1] - byId[here].at[1]) / 1.5) * 3.6;
    marks.forEach((m, i) => { m.el.className = 'vy-spot sys' + (SECS[i].id === 'contact' ? ' left' : '') + (SECS[i].id === id ? ' sel' : '') + (SECS[i].id === here ? ' here' : '') + (seen.has(SECS[i].id) ? ' seen' : ''); });
    const there = id === here;
    card.replaceChildren(panel('card',
      h('p', { class: 'vy-mono gold' }, s.tag, h('span', {}, s.zh)),
      h('h2', { class: 'vy-h mid' + (txt(s.head).length > 10 ? ' long' : '') }, cloneKids(s.head)),
      s.subEl && h('p', { class: 'vy-sub' }, txt(s.subEl)),
      s.meta && h('p', { class: 'vy-mono' }, s.meta),
      h('dl', { class: 'vy-dl' },
        h('div', {}, h('dt', {}, '距离'), h('dd', {}, there ? '—' : d.toFixed(1) + ' 光年')),
        h('div', {}, h('dt', {}, '航程'), h('dd', {}, there ? '—' : '约 6 秒')),
        h('div', {}, h('dt', {}, '状态'), h('dd', { class: there ? 'gold' : '' }, there ? '当前位置' : seen.has(id) ? '已探索' : '未探索'))),
      h('div', { class: 'vy-row' },
        there ? h('button', { class: 'vy-btn primary', type: 'button', onclick: () => enter(id, 'dive') }, '进入 ', h('span', { 'aria-hidden': 'true' }, '→'))
          : [h('button', { class: 'vy-btn primary', type: 'button', onclick: () => go({ k: 'cruise', to: id, from: here }, 'dive', { from: s.at, to: B(738, 420) }) }, '设定航线 ', h('span', { 'aria-hidden': 'true' }, '→')),
            h('button', { class: 'vy-btn', type: 'button', onclick: () => enter(id, 'warp') }, '直接跃迁')])));
  }
  stageEl.append(card, h('div', { class: 'vy-strip' }, SECS.map((s) => h('button', { type: 'button', onclick: () => pick(s.id) }, h('b', {}, s.no), s.short))));
  pick(sel);
  tick = () => {
    const a = stage.project(...byId[here].at), b = stage.project(...byId[sel].at), dx = b[0] - a[0], dy = b[1] - a[1];
    routeEl.style.cssText = 'left:' + a[0] + 'px;top:' + a[1] + 'px;width:' + Math.hypot(dx, dy) + 'px;transform:rotate(' + Math.atan2(dy, dx) + 'rad);opacity:' + (sel === here ? 0 : 1);
  };
  setCrumbs([{ t: '星图 Star Map' }]);
  setHints([['拖拽', '平移星图'], ['点击', '选择星系'], ['Enter', '设定航线'], ['Esc', '回到入场', back]]);
  view.enter = () => { const b = $('.vy-btn.primary', card); if (b) b.click(); };
}
// arriving at a system: the hero is the title screen, everything else is a section
function enter(id, how) {
  const s = byId[id];
  return go(id === 'hero' ? { k: 'title' } : { k: 'sec', id }, how, { from: view.k === 'cruise' ? B(738, 420) : s.at });
}

function buildCruise(v) {
  const to = byId[v.to], from = byId[v.from] || byId.hero;
  let p = 0, speed = .42, gone = false;
  const pct = h('b', {}, '0%'), bar = h('i'), vel = h('b', {}, '0.42');
  const jump = () => { if (!gone) { gone = true; enter(v.to, 'warp'); } };
  spot(B(738, 420), 'target', h('span', { class: 'vy-lab' }, h('b', {}, to.no), h('span', { class: 'kai' }, to.short)), jump);
  stageEl.append(
    h('div', { class: 'vy-cruise' },
      h('p', { class: 'vy-mono gold' }, '航线已锁定 · Course Locked'),
      h('p', { class: 'vy-mono' }, to.tag, h('span', {}, to.zh)),
      h('h2', { class: 'vy-h mid' + (txt(to.head).length > 10 ? ' long' : '') }, cloneKids(to.head)),
      to.subEl && h('p', { class: 'vy-sub' }, txt(to.subEl))),
    h('div', { class: 'vy-velo' }, h('p', { class: 'vy-mono' }, '航速 Velocity'), h('p', { class: 'vy-num' }, vel, h('small', {}, 'c'))),
    h('div', { class: 'vy-eta' },
      h('div', { class: 'vy-bar' }, h('span', {}, from.no + ' ' + from.short), h('span', { class: 'track' }, bar), h('span', {}, to.no + ' ' + to.short), pct),
      h('div', { class: 'vy-row' },
        h('button', { class: 'vy-btn primary', type: 'button', onclick: jump }, '跃迁至目的地'),
        h('button', { class: 'vy-btn', type: 'button', onclick: () => go({ k: 'map', sel: v.to }, 'back') }, '改道'))));
  stage.setFly(.35);
  tick = (dt) => {
    if (gone) return;
    p = Math.min(1, p + dt * speed / 2.6);
    stage.setZoom(1 + .3 * p); stage.setFly(.2 + speed * .9);
    bar.style.transform = 'scaleX(' + p + ')'; pct.textContent = Math.round(p * 100) + '%'; vel.textContent = speed.toFixed(2);
    if (p >= 1) jump();
  };
  view.keys = { w: () => { speed = Math.min(.98, speed + .08); }, s: () => { speed = Math.max(.12, speed - .08); }, ' ': jump };
  setCrumbs([{ t: '航行中' }, { t: from.no + ' ' + from.short + ' → ' + to.no + ' ' + to.short }]);
  setHints([['W', '加速', view.keys.w], ['S', '减速', view.keys.s], ['空格', '跃迁', jump], ['M', '改道']]);
}

function secCrumbs(s, item) {
  const base = [{ t: s.tag, go: item ? () => go({ k: 'sec', id: s.id }, 'back') : null }];
  return item ? base.concat({ t: item }) : base;
}

function buildSec(v) {
  const s = byId[v.id];
  mark(s.id);
  if (s.id === 'works') return buildSystem(s);
  if (s.id === 'experience') return buildStation(s);
  if (s.id === 'research') return buildNebula(s, -1);
  // a plain section: its heading on the plate, the section itself in the panel
  const p = panel('right');
  p.body.append(port(s.el.firstElementChild, h('div', { class: 'vy-portal sec-' + s.id })));
  hide(s.row, s.head, s.subEl);
  stageEl.append(headBlock(s), p);
  setCrumbs(secCrumbs(s));
  setHints([['滚轮', '阅读'], ['←', '上一个星系'], ['→', '下一个星系'], ['M', '星图'], ['Esc', '回到星图', back]]);
}

function buildSystem(s) {
  let cat = 'all';
  const names = $$('#works button').slice(0, CATS.length).map(txt);
  const rows = [], list = h('div', { class: 'vy-list' });
  const marks = s.items.map((it, i) => {
    const m = spot(it.at, 'planet' + (i > 7 ? ' rock' : ''), h('span', { class: 'vy-lab' }, h('b', {}, it.no), h('span', {}, it.name)), () => openItem('works', i), { aria: it.no + ' ' + it.name });
    const tip = h('span', { class: 'vy-tip' }, thumb(it.img), h('span', {}, h('b', { class: 'kai' }, it.name), h('small', {}, it.sub)));
    m.el.append(tip);
    const row = h('button', { type: 'button', class: 'vy-item', onclick: () => openItem('works', i), onpointerenter: () => m.el.classList.add('hot'), onpointerleave: () => m.el.classList.remove('hot') }, h('b', {}, it.no), h('span', {}, it.name));
    rows.push(row);
    return m;
  });
  const researchHead = $('[data-research-head] h2') || $('[data-research-head]');
  list.append(...rows.slice(0, 8), h('p', { class: 'vy-mono vy-sep' }, txt(researchHead)), ...rows.slice(8));
  const chips = h('div', { class: 'vy-chips' }, names.map((n, i) => h('button', { type: 'button', 'aria-pressed': String(i === 0), onclick: (e) => {
    cat = CATS[i];
    $$('button', chips).forEach((b) => b.setAttribute('aria-pressed', String(b === e.currentTarget)));
    s.items.forEach((it, j) => { const on = cat === 'all' || it.cats.includes(cat); rows[j].hidden = !on; marks[j].el.classList.toggle('off', !on); });
  } }, n)));
  const p = panel('index', h('p', { class: 'vy-mono gold' }, s.tag, h('span', {}, s.zh)), h('h2', { class: 'vy-h mid' }, cloneKids(s.head)), s.subEl && h('p', { class: 'vy-sub' }, txt(s.subEl)), h('p', { class: 'vy-mono' }, s.meta), chips, list);
  stageEl.append(p);
  setCrumbs(secCrumbs(s));
  setHints([['拖拽', '环视'], ['点击', '登陆行星'], ['M', '星图'], ['Esc', '回到星图', back]]);
}

function buildStation(s) {
  const dock = (i) => openItem('experience', i);
  spot(B(745, 470), 'port', h('span', { class: 'vy-lab' }, h('small', {}, '对接口 Docking Port')), () => dock(0), { aria: '对接，进入档案舱' });
  const list = h('div', { class: 'vy-list' }, s.items.map((it, i) => h('button', { type: 'button', class: 'vy-bay', onclick: () => dock(i) },
    h('b', { class: 'vy-letter' }, it.no), h('span', { class: 'grow' }, h('small', { class: 'gold' }, it.tag), h('span', {}, it.name), h('small', {}, it.date)), thumb(it.img, it.logo ? 'vy-th logo' : 'vy-th'))));
  const p = panel('index', h('p', { class: 'vy-mono' }, '舱位清单', h('span', {}, s.items.length + ' 份档案')), list);
  stageEl.append(headBlock(s, h('div', { class: 'vy-row' }, h('button', { class: 'vy-btn primary', type: 'button', onclick: () => dock(0) }, h('kbd', {}, 'E'), '对接 · 进入档案舱 ', h('span', { 'aria-hidden': 'true' }, '→')))), p);
  view.keys = { e: () => dock(0) };
  setCrumbs(secCrumbs(s));
  setHints([['拖拽', '环视'], ['E', '对接', () => dock(0)], ['M', '星图'], ['Esc', '回到星图', back]]);
}

function buildNebula(s, cur) {
  s.items.forEach((it, i) => {
    const lab = h('span', { class: 'vy-lab paper' }, thumb(it.img), h('small', { class: 'gold' }, it.status, it.extra && h('i', {}, it.extra)), h('span', { class: it.gold ? 'kai' : '' }, it.name));
    const side = it.at[0] > .5 && i !== 2 ? ' left' : '';
    spot(it.at, 'star' + side + (i === cur ? ' sel' : '') + (it.gold ? ' gold' : '') + (i === 4 ? ' drawn' : ''), lab, () => openItem('research', i), { aria: it.status + ' ' + it.name });
  });
  if (cur < 0) {
    stageEl.append(headBlock(s), h('div', { class: 'vy-strip' }, s.items.map((it, i) => h('button', { type: 'button', onclick: () => openItem('research', i) }, h('b', {}, it.no), it.name))));
    setCrumbs(secCrumbs(s));
    setHints([['拖拽', '穿行星云'], ['点击', '点亮一颗星'], ['M', '星图'], ['Esc', '回到星图', back]]);
  }
}

function openItem(id, i) {
  const s = byId[id];
  if (id === 'works') return go({ k: 'item', id, i }, view.k === 'item' ? 'fade' : 'dive', { from: s.items[i].at });
  if (id === 'experience') return go({ k: 'item', id, i }, view.k === 'item' ? 'fade' : 'dock', { from: B(745, 470) });
  return go({ k: 'item', id, i }, 'fade');
}

function buildItem(v) {
  const s = byId[v.id], it = s.items[v.i], n = s.items.length;
  const step = (d) => openItem(v.id, (v.i + d + n) % n);
  const host = h('div', { class: 'vy-portal item-' + v.id });
  port(it.el, host);
  const nav = (d) => { const o = s.items[(v.i + d + n) % n]; return h('button', { type: 'button', class: 'vy-step', onclick: () => step(d) }, d < 0 && '‹ ', h('b', {}, o.no), ' ', o.name, d > 0 && ' ›'); };
  const backBtn = (t) => h('button', { type: 'button', class: 'vy-back', onclick: back }, '‹ ', t);
  if (v.id === 'works') {
    const heads = it.headEls.map((e) => e.cloneNode(true));
    hide(...it.headEls);
    stageEl.append(backBtn('返回行星系'),
      h('div', { class: 'vy-head' }, h('p', { class: 'vy-mono gold' }, s.tag, h('span', {}, '行星 ' + String(v.i + 1).padStart(2, '0') + ' / ' + n)), h('div', { class: 'vy-clone' }, heads)),
      panel('right', host), h('div', { class: 'vy-steps' }, nav(-1), nav(1)));
    // the project's own figures orbit the planet as image cards; a click opens that figure
    const figs = $$('a[data-lb]', it.el);
    if (figs.length) quad([-.247, .179, .527, 1.061], 'orbit');
    figs.slice(0, 2).forEach((a, k) => {
      const img = $('img', a), fig = a.closest('figure'), cap = a.dataset.lbCap || txt(fig && $('figcaption', fig)).replace(/\s*·\s*另有.*$/, '') || img.alt;
      const [c, w, ry] = SAT[k], hv = w * 1.5 * .62;
      const sat = quad([c[0] - w / 2, c[1] - hv / 2, c[0] + w / 2, c[1] + hv / 2], 'sat s' + (k + 1), [
        h('span', { class: 'vy-plate', style: 'transform:perspective(900px) rotateY(' + ry + 'deg)' }, thumb(img, 'vy-satimg'), h('i', { class: 'c tl' }), h('i', { class: 'c tr' }), h('i', { class: 'c bl' }), h('i', { class: 'c br' })),
        h('span', { class: 'vy-satcap' }, h('small', { class: 'gold' }, '卫星 · 图 ' + (k + 1) + ' / ' + figs.length), cap && h('span', {}, cap)),
      ], () => a.click(), '放大查看：' + (cap || img.alt));
      sat.bob = k + 1;
    });
    setHints([['滚轮', '阅读'], ['←', '上一颗'], ['→', '下一颗'], ['Esc', '返回行星系', back]]);
  } else if (v.id === 'experience') {
    stageEl.append(backBtn('离开档案舱'), panel('left', h('p', { class: 'vy-mono gold' }, '档案 ' + it.no, h('span', {}, (v.i + 1) + ' / ' + n)), host),
      h('div', { class: 'vy-tabs' }, s.items.map((o, j) => h('button', { type: 'button', 'aria-pressed': String(j === v.i), onclick: () => step(j - v.i) }, h('b', {}, o.no), o.name))));
    spot(B(720, 410), 'window', h('span', { class: 'vy-lab' }, h('small', {}, '观景窗 · 返回空间站外部')), back);
    // the other archives hang on the right wall; the next two are lit, and a click walks over to one
    WALLS.forEach((w, k) => {
      const j = (v.i + 1 + k) % n, o = s.items[j];
      quad(w, 'wall ' + (k ? 'far' : 'near') + (o.logo ? ' logo' : ''), [thumb(o.img, 'vy-wallimg'),
        h('span', { class: 'vy-wallcap' }, h('b', { class: 'vy-letter' }, o.no), !k && [h('small', { class: 'gold' }, o.tag), h('span', {}, o.name), h('small', {}, o.date)])],
      () => step(j - v.i), '档案 ' + o.no + ' ' + o.name);
    });
    view.keys = { a: () => step(-1), d: () => step(1) };
    setHints([['A', '上一份', () => step(-1)], ['D', '下一份', () => step(1)], ['滚轮', '阅读'], ['Esc', '离开档案舱', back]]);
  } else {
    buildNebula(s, v.i);
    stageEl.append(backBtn('返回星云'), panel('right', h('p', { class: 'vy-mono gold' }, it.status, h('span', {}, (v.i + 1) + ' / ' + n)), host), h('div', { class: 'vy-steps' }, nav(-1), nav(1)));
    setHints([['滚轮', '阅读'], ['←', '上一颗星'], ['→', '下一颗星'], ['Esc', '返回星云', back]]);
  }
  view.step = step;
  setCrumbs(secCrumbs(s, (v.id === 'experience' ? '档案 ' : '') + it.no + ' ' + it.name));
}

/* ---------- moving between views ---------- */
async function go(next, how = 'fade', o = {}) {
  if (busy) return;
  busy = true;
  ui.classList.add('moving');
  if (!o.silent) await wait(calm ? 0 : 200);
  unport(); stageEl.replaceChildren(); spotsEl.replaceChildren(); spots = []; tick = null; routeEl = null;
  const sc = sceneOf(next), same = stage.current === sc.name && (stage.hue || 0) === (sc.hue || 0);
  const slow = setTimeout(() => loadEl.classList.add('on'), 500);
  try {
    if (!same) {
      // the wait notice is for the download only, never for the camera move
      await Promise.all([stage.load(sc.name), how === 'warp' && !calm && stage.load('warp'), how === 'dock' && !calm && stage.load('dock')]);
      clearTimeout(slow); loadEl.classList.remove('on');
      await stage.swap(sc, how, Object.assign({ calm }, o)); stage.current = sc.name; stage.hue = sc.hue || 0;
    }
  } catch (e) {                          // a plate that will not load: do not strand the visitor
    clearTimeout(slow); busy = false; console.warn('voyage', e);
    return leave();
  }
  clearTimeout(slow); loadEl.classList.remove('on');
  stage.resetPan(); stage.setFly(.012);
  view = next;
  ui.dataset.view = next.k + (next.id ? ' ' + next.id : '');
  if (next.k === 'title') buildTitle(); else if (next.k === 'map') buildMap(next); else if (next.k === 'cruise') buildCruise(next);
  else if (next.k === 'sec') buildSec(next); else buildItem(next);
  setProg(); place();
  if (!o.pop) history.pushState({ vy: { k: next.k, id: next.id, i: next.i, sel: next.sel, to: next.to, from: next.from } }, '');
  ui.classList.remove('moving');
  busy = false;
  // fetch the plates the next step is likely to need while the visitor looks around
  const ahead = { title: ['map'], map: ['warp', 'cruise'], cruise: ['warp'], 'sec works': ['planet'], 'sec experience': ['dock', 'interior'] }[ui.dataset.view] || [];
  ahead.forEach((n) => stage.load(n).catch(() => {}));
}
function back() {
  if (view.k === 'item') return go({ k: 'sec', id: view.id }, view.id === 'research' ? 'fade' : 'back');
  if (view.k === 'sec') return go({ k: 'map', sel: view.id }, 'back', { to: byId[view.id].at });
  if (view.k === 'cruise') return go({ k: 'map', sel: view.to }, 'back');
  if (view.k === 'map') return go({ k: 'title' }, 'back');
}
function seat() {
  const T = performance.now() / 1000;
  for (const s of spots) {
    if (s.rect) {                      // a rectangle on the plate; satellites drift a little on their orbit
      const dx = s.bob ? Math.sin(T * .35 + s.bob * 2) * .004 : 0, dy = s.bob ? Math.cos(T * .28 + s.bob) * .006 : 0;
      const a = stage.project(s.rect[0] + dx, s.rect[1] + dy), b = stage.project(s.rect[2] + dx, s.rect[3] + dy);
      s.el.style.cssText = 'transform:translate(' + a[0].toFixed(1) + 'px,' + a[1].toFixed(1) + 'px);width:' + (b[0] - a[0]).toFixed(1) + 'px;height:' + (b[1] - a[1]).toFixed(1) + 'px';
    } else {
      const p = stage.project(s.at[0], s.at[1]);
      s.el.style.transform = 'translate(' + p[0].toFixed(1) + 'px,' + p[1].toFixed(1) + 'px)';
    }
  }
}
function place() { seat(); if (tick) tick(0); }

/* content links (#works, #paper-seta …) lead to the matching place in the voyage */
function follow(hash) {
  const el = document.getElementById(hash.slice(1));
  if (!el) return false;
  for (const s of SECS) {
    const i = (s.items || []).findIndex((it) => it.el === el || it.el.contains(el));
    if (i >= 0) { openItem(s.id, i); return true; }
  }
  const sec = el.closest('main > section');
  if (!sec) return false;
  const id = sec.id === 'works-more' ? 'works' : sec.id;
  enter(id, 'warp');
  return true;
}

/* ---------- Classic <-> Voyage ---------- */
function classicTarget() {
  if (view.k === 'item') return byId[view.id].items[view.i].el;
  if (view.k === 'sec') return byId[view.id].el;
  if (view.k === 'cruise') return byId[view.to].el;
  return byId.hero.el;
}
function toDiner() {                                       // the third version is its own page
  try { localStorage.setItem('lf-mode', 'diner'); } catch (e) { /* private mode */ }
  location.href = 'diner/';
}
export async function leave() {
  if (busy || !built) return;
  busy = true;
  const target = classicTarget();
  ui.classList.add('out');
  await wait(calm ? 0 : 620);
  unport(); stageEl.replaceChildren(); spotsEl.replaceChildren(); spots = []; tick = null;
  stage.stop(); stage.current = null;
  root.classList.remove('vy-on'); ui.hidden = true; ui.classList.remove('out');
  try { localStorage.setItem('lf-mode', 'classic'); } catch (e) { /* private mode */ }
  root.style.scrollBehavior = 'auto';
  target.scrollIntoView({ block: 'start' });
  root.style.scrollBehavior = '';
  root.classList.add('vy-landed'); setTimeout(() => root.classList.remove('vy-landed'), 1200);
  window.dispatchEvent(new Event('lf-classic'));
  view = { k: 'none' }; busy = false;
}
export async function start(at) {
  if (!built) build();
  try { localStorage.setItem('lf-mode', 'voyage'); } catch (e) { /* private mode */ }
  root.classList.add('vy-on'); ui.hidden = false;
  stage.resize(); stage.start();
  const id = at && byId[at] ? at : 'hero';
  history.replaceState({ vy: { k: 'title' } }, '');
  await go(id === 'hero' ? { k: 'title' } : { k: 'sec', id }, 'cut', { pop: id === 'hero', silent: true });
  ui.classList.add('ready');
}

function build() {
  built = true;
  readPage();
  const canvas = h('canvas', { id: 'vy-gl', 'aria-hidden': 'true' });
  spotsEl = h('div', { class: 'vy-spots' }); stageEl = h('div', { class: 'vy-stage' });
  crumbsEl = h('nav', { class: 'vy-crumbs', 'aria-label': '当前位置' }); hintsEl = h('div', { class: 'vy-hints' }); progEl = h('div', { class: 'vy-prog' });
  loadEl = h('div', { class: 'vy-load', role: 'status' }, '载入场景');
  ui = h('div', { id: 'vy', class: 'vy', hidden: true },
    canvas, h('div', { class: 'vy-shade', 'aria-hidden': 'true' }), spotsEl,
    h('header', { class: 'vy-top' },
      h('button', { class: 'vy-brand', type: 'button', onclick: () => view.k !== 'title' && go({ k: 'title' }, 'back') }, h('i', { 'aria-hidden': 'true' }), 'Linhan Li'),
      crumbsEl,
      h('div', { class: 'vy-tools' },
        h('button', { class: 'vy-mapbtn', type: 'button', onclick: toMap }, '星图', h('kbd', {}, 'M')),
        h('div', { class: 'vy-seg', role: 'group', 'aria-label': '版本切换' },
          h('button', { type: 'button', 'aria-pressed': 'true' }, h('b', {}, '探索版'), h('span', {}, 'Voyage')),
          h('button', { type: 'button', 'aria-pressed': 'false', onclick: leave }, h('b', {}, '简约版'), h('span', {}, 'Classic')),
          h('button', { type: 'button', 'aria-pressed': 'false', onclick: toDiner }, h('b', {}, '餐厅版'), h('span', {}, 'Diner'))))),
    stageEl, h('footer', { class: 'vy-bottom' }, hintsEl, progEl), loadEl);
  document.body.append(ui);
  stage = createStage(canvas);
  stage.onframe((dt) => { if (spots.length) seat(); if (tick && !busy) tick(dt); });

  window.addEventListener('resize', () => { if (!ui.hidden) { stage.resize(); place(); } });
  // look around: the pointer tilts the view, a drag on open space pans it
  let drag = null;
  ui.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'mouse') stage.pointer(e.clientX / innerWidth * 2 - 1, e.clientY / innerHeight * 2 - 1);
    if (drag && drag.id === e.pointerId) { stage.panBy(e.clientX - drag.x, e.clientY - drag.y); drag.x = e.clientX; drag.y = e.clientY; }
  });
  ui.addEventListener('pointerdown', (e) => { if (e.target === spotsEl || e.target === stageEl || e.target === canvas) { drag = { id: e.pointerId, x: e.clientX, y: e.clientY }; ui.classList.add('drag'); } });
  const drop = () => { drag = null; ui.classList.remove('drag'); };
  ui.addEventListener('pointerup', drop); ui.addEventListener('pointercancel', drop); ui.addEventListener('pointerleave', drop);

  ui.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a || a.hasAttribute('data-lb') || a.hasAttribute('data-lb-first') || a.getAttribute('href').length < 2) return;
    if (follow(a.getAttribute('href'))) e.preventDefault();
  });
  document.addEventListener('keydown', (e) => {
    if (ui.hidden || busy || e.ctrlKey || e.metaKey || e.altKey || !$('#lb').hidden) return;
    if (/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
    const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
    if (view.keys && view.keys[k]) { e.preventDefault(); view.keys[k](); }
    else if (k === 'Escape') back();
    else if (k === 'm') toMap();
    else if (k === 'Enter' && view.k === 'title' && e.target.tagName !== 'A' && e.target.tagName !== 'BUTTON') go({ k: 'map' }, 'pull', { from: B(979, 386), to: byId.hero.at });
    else if (k === 'Enter' && view.k === 'map' && e.target.tagName !== 'BUTTON') view.enter();
    else if ((k === 'ArrowLeft' || k === 'ArrowRight') && !/vy-scroll/.test(e.target.className)) {
      const d = k === 'ArrowLeft' ? -1 : 1;
      if (view.k === 'item') view.step(d);
      else if (view.k === 'sec') { const s = SECS[(byId[view.id].i + d + SECS.length) % SECS.length]; enter(s.id, 'warp'); }
    }
  }, true);   // capture: runs before the figure viewer closes itself, so its Esc and arrows stay its own
  window.addEventListener('popstate', (e) => {
    if (ui.hidden || !e.state || !e.state.vy) return;
    go(e.state.vy, 'fade', { pop: true });
  });
}
function toMap() {
  if (view.k === 'map') return;
  const id = view.id || view.to || 'hero';
  go({ k: 'map', sel: id }, view.k === 'title' ? 'pull' : 'back', view.k === 'title' ? { from: B(979, 386), to: byId.hero.at } : { to: byId[id].at });
}
