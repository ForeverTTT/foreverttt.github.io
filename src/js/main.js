import './ui.js';

const root = document.documentElement;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const dropIntro = () => root.classList.remove('intro', 'intro-pre', 'intro-loaded', 'intro-enter');

function webgl() {
  try {
    const c = document.createElement('canvas');
    return !!(c.getContext('webgl2') || c.getContext('webgl'));
  } catch (e) { return false; }
}
const hasGl = webgl();

/* ---------- Classic: the scrolling page with its own 3D scene ---------- */
let classicUp = false;
function classic() {
  if (classicUp) return;
  classicUp = true;
  if (calm || !hasGl) {
    // static fallback: the hero keeps its still image, sections sit on plain black
    dropIntro();
  } else {
    // three.js is large, so it loads after the page is readable
    import('./scene.js').then((m) => m.start()).catch((e) => {
      console.warn('3D scene unavailable', e);
      dropIntro();
    });
  }
}

/* ---------- Voyage: the same content explored as a star map ---------- */
let voyage = null;
const loadVoyage = () => voyage || (voyage = import('./voyage/app.js'));
function sectionInView() {
  let cur = 'hero';
  document.querySelectorAll('main > section').forEach((s) => { if (s.getBoundingClientRect().top <= innerHeight / 2) cur = s.id; });
  return cur === 'works-more' ? 'works' : cur;
}
function openVoyage(at) {
  return loadVoyage().then((m) => m.start(at)).catch((e) => {
    console.warn('Voyage unavailable', e);
    root.classList.remove('vy-on');
    classic();
  });
}
const modeBtn = document.getElementById('mode-voyage');
if (!hasGl) modeBtn.hidden = true;
/* ---------- Diner: the same content as a small restaurant, on its own page (diner/) ---------- */
const dinerBtn = document.getElementById('mode-diner');
if (!hasGl) dinerBtn.hidden = true;
dinerBtn.addEventListener('click', () => { try { localStorage.setItem('lf-mode', 'diner'); } catch (e) { /* private mode */ } });
modeBtn.addEventListener('click', () => { const at = sectionInView(); dropIntro(); openVoyage(at); });
window.addEventListener('lf-classic', classic);

if (root.classList.contains('vy-on')) {
  const target = document.getElementById(location.hash.slice(1));
  const sec = target && target.closest('main > section');
  openVoyage(sec ? (sec.id === 'works-more' ? 'works' : sec.id) : 'hero');
} else classic();
window.__lf = true;
