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

if (calm || !webgl()) {
  // static fallback: the hero keeps its still image, sections sit on plain black
  dropIntro();
} else {
  // three.js is large, so it loads after the page is readable
  import('./scene.js').then((m) => m.start()).catch((e) => {
    console.warn('3D scene unavailable', e);
    dropIntro();
  });
}
window.__lf = true;
