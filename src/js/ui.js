// Page behaviour that does not need WebGL: navigation, reveal on scroll, project filter, lightbox, copy.
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
const root = document.documentElement;
const sections = $$('main > section');

/* ---------- header, nav highlight, section ticks ---------- */
const header = $('#site-header'), nav = $('#site-nav'), menuBtn = $('#menu-btn'), ticks = $('#ticks');
const navFor = { 'works-more': 'works', twin: 'life', awards: 'research' };
sections.forEach(() => ticks.appendChild(document.createElement('li')));

let lastY = 0, queued = false;
function onScroll() {
  queued = false;
  const y = window.scrollY, mid = window.innerHeight / 2;
  header.classList.toggle('solid', y > 40);
  header.classList.toggle('away', y > lastY && y > 600 && !nav.classList.contains('open'));
  lastY = y;
  let cur = 0;
  sections.forEach((s, i) => { if (s.getBoundingClientRect().top <= mid) cur = i; });
  const id = sections[cur].id, target = '#' + (navFor[id] || id);
  $$('a', nav).forEach((a) => {
    if (a.getAttribute('href') === target) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
  });
  $$('li', ticks).forEach((li, i) => li.classList.toggle('on', i === cur));
}
window.addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(onScroll); } }, { passive: true });
onScroll();

function setMenu(open) {
  nav.classList.toggle('open', open);
  menuBtn.setAttribute('aria-expanded', String(open));
  menuBtn.setAttribute('aria-label', open ? '关闭菜单' : '打开菜单');
}
menuBtn.addEventListener('click', () => setMenu(!nav.classList.contains('open')));
nav.addEventListener('click', (e) => { if (e.target.closest('a')) setMenu(false); });

/* ---------- reveal on scroll ---------- */
if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  const picked = [];
  $$('main > section:not(#hero) :is(article, figure, h2, blockquote, li, form)').forEach((el) => {
    if (!picked.some((p) => p.contains(el))) picked.push(el);
  });
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -10% 0px' });
  picked.forEach((el) => { el.classList.add('rv'); io.observe(el); });
}

/* ---------- project filter ---------- */
const CATS = ['all', 'agent', 'fullstack', 'ml', '3d', 'research'];
const filterBtns = $$('#works button').slice(0, CATS.length);
const projects = $$('article[data-cat]');
const researchHead = $('[data-research-head]');
filterBtns.forEach((btn, i) => {
  btn.setAttribute('aria-pressed', String(i === 0));
  btn.addEventListener('click', () => {
    const cat = CATS[i];
    filterBtns.forEach((b, j) => {
      const on = j === i;
      b.setAttribute('aria-pressed', String(on));
      b.style.background = on ? '#D9B77E' : 'transparent';
      b.style.color = on ? '#05070D' : '';
      b.style.borderColor = on ? '#D9B77E' : '';
      b.style.fontWeight = on ? '500' : '';
    });
    projects.forEach((p) => {
      p.hidden = !(cat === 'all' || p.dataset.cat.split(' ').includes(cat));
      if (!p.hidden) p.classList.add('in');
    });
    if (researchHead) researchHead.hidden = !projects.some((p) => !p.hidden && p.id.startsWith('work-r'));
  });
});

/* ---------- lightbox ---------- */
const lbThumbs = $('#lb-thumbs');
const lb = $('#lb'), lbImg = $('#lb-img'), lbView = $('#lb-view'), lbCap = $('#lb-cap'), lbCount = $('#lb-count'), lbZoom = $('#lb-zoom');
let group = [], at = 0, zoom = 1, px = 0, py = 0, opener = null;

function slidesOf(scope) {
  const out = [];
  $$('a[data-lb]', scope).forEach((a) => {
    const img = $('img', a), fig = a.closest('figure'), cap = fig && $('figcaption', fig);
    out.push({ src: a.getAttribute('href'), alt: img.alt, cap: a.dataset.lbCap || (cap ? cap.textContent.replace(/\s*·\s*另有.*$/, '').trim() : img.alt), from: a });
    (a.dataset.lbExtra || '').split(';;').filter(Boolean).forEach((x) => {
      const [src, text] = x.split('|');
      out.push({ src, alt: text, cap: text, from: a });
    });
  });
  return out;
}
function apply() {
  lbImg.style.transform = 'translate(' + px + 'px,' + py + 'px) scale(' + zoom + ')';
  lbZoom.textContent = Math.round(zoom * 100) + '%';
}
function setZoom(z, keep) {
  zoom = Math.max(1, Math.min(6, z));
  if (zoom === 1 || !keep) { px = 0; py = 0; }
  apply();
}
function show(i) {
  at = (i + group.length) % group.length;
  const s = group[at];
  lbImg.src = s.src; lbImg.alt = s.alt;
  lbCap.textContent = s.cap;
  lbCount.textContent = group.length > 1 ? String(at + 1).padStart(2, '0') + ' / ' + String(group.length).padStart(2, '0') : '';
  $('#lb-prev').style.visibility = $('#lb-next').style.visibility = group.length > 1 ? '' : 'hidden';
  $$('button', lbThumbs).forEach((b, j) => b.setAttribute('aria-current', String(j === at)));
  setZoom(1);
}
function openLb(slides, i, from) {
  if (!slides.length) return;
  group = slides; opener = from;
  lb.hidden = false;
  root.style.overflow = 'hidden';
  // Voyage shows the whole set as a strip of thumbnails; Classic keeps its plain viewer
  lbThumbs.replaceChildren(...(root.classList.contains('vy-on') && slides.length > 1 ? slides.map((s, j) => {
    const b = document.createElement('button'), im = document.createElement('img');
    b.type = 'button'; b.setAttribute('aria-label', '第 ' + (j + 1) + ' 张'); im.src = s.src; im.alt = '';
    b.append(im); b.addEventListener('click', () => show(j));
    return b;
  }) : []));
  show(i);
  $('#lb-close').focus();
}
function closeLb() {
  lb.hidden = true;
  root.style.overflow = '';
  lbImg.removeAttribute('src');
  if (opener) opener.focus({ preventScroll: true });
}
const scopeOf = (a) => a.closest('article') || a.closest('section');

// captions and "more figures" links only promise what the group really holds
$$('a[data-lb]').forEach((a) => {
  const n = slidesOf(scopeOf(a)).length - 1;
  const more = $('[data-lb-more]', a.closest('figure') || a);
  if (more && n > 0) more.textContent = ' · 另有 ' + n + ' 张 →';
});
$$('a[data-lb-first]').forEach((a) => { if (slidesOf(scopeOf(a)).length > 1) a.hidden = false; });

document.addEventListener('click', (e) => {
  const a = e.target.closest('a[data-lb], a[data-lb-first]');
  if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
  e.preventDefault();
  const slides = slidesOf(scopeOf(a));
  openLb(slides, a.hasAttribute('data-lb') ? slides.findIndex((s) => s.from === a) : 0, a);
});
$('#lb-close').addEventListener('click', closeLb);
$('#lb-prev').addEventListener('click', () => show(at - 1));
$('#lb-next').addEventListener('click', () => show(at + 1));
$('#lb-in').addEventListener('click', () => setZoom(zoom * 1.4, true));
$('#lb-out').addEventListener('click', () => setZoom(zoom / 1.4, true));
lb.addEventListener('click', (e) => { if (e.target === lb || e.target.classList.contains('lb-stage')) closeLb(); });
lbView.addEventListener('wheel', (e) => { e.preventDefault(); setZoom(zoom * (e.deltaY < 0 ? 1.15 : 1 / 1.15), true); }, { passive: false });
lbView.addEventListener('dblclick', () => setZoom(zoom > 1 ? 1 : 2.5));

// drag to pan, two fingers to pinch
const pts = new Map();
let pinch = 0, pinchZoom = 1;
lbView.addEventListener('pointerdown', (e) => {
  lbView.setPointerCapture(e.pointerId);
  pts.set(e.pointerId, [e.clientX, e.clientY]);
  if (pts.size === 2) { const [a, b] = [...pts.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); pinchZoom = zoom; }
  lbView.classList.add('drag');
});
lbView.addEventListener('pointermove', (e) => {
  const p = pts.get(e.pointerId);
  if (!p) return;
  if (pts.size === 1 && zoom > 1) { px += e.clientX - p[0]; py += e.clientY - p[1]; apply(); }
  pts.set(e.pointerId, [e.clientX, e.clientY]);
  if (pts.size === 2 && pinch > 0) {
    const [a, b] = [...pts.values()];
    setZoom(pinchZoom * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch, true);
  }
});
const endPtr = (e) => { pts.delete(e.pointerId); if (pts.size < 2) pinch = 0; if (!pts.size) lbView.classList.remove('drag'); };
lbView.addEventListener('pointerup', endPtr);
lbView.addEventListener('pointercancel', endPtr);

document.addEventListener('keydown', (e) => {
  if (lb.hidden) { if (e.key === 'Escape') setMenu(false); return; }
  if (e.key === 'Escape') closeLb();
  else if (e.key === 'ArrowLeft') show(at - 1);
  else if (e.key === 'ArrowRight') show(at + 1);
  else if (e.key === '+' || e.key === '=') setZoom(zoom * 1.4, true);
  else if (e.key === '-') setZoom(zoom / 1.4, true);
  else if (e.key === 'Tab') {            // keep focus inside the dialog
    const f = $$('button', lb).filter((b) => b.offsetParent !== null && b.style.visibility !== 'hidden');
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
});

/* ---------- copy e-mail ---------- */
$$('[data-copy]').forEach((btn) => {
  const hint = $('span', btn), idle = hint ? hint.textContent : '';
  btn.addEventListener('click', async () => {
    let ok = true;
    try { await navigator.clipboard.writeText(btn.dataset.copy); } catch (e) { ok = false; }
    if (!ok) { window.location.href = 'mailto:' + btn.dataset.copy; return; }
    if (hint) { hint.textContent = '已复制 ✓'; setTimeout(() => { hint.textContent = idle; }, 1800); }
  });
});

/* ---------- images: retry when a slow connection drops one ---------- */
$$('main img').forEach((img) => {
  let tries = 0;
  const base = img.getAttribute('src');
  const again = () => {
    if (tries >= 3) return;
    tries += 1;
    setTimeout(() => { img.loading = 'eager'; img.src = base + '?r=' + tries; }, 900 * tries);
  };
  img.addEventListener('error', again);
  if (img.complete && img.naturalWidth === 0 && img.loading !== 'lazy') again();
});
