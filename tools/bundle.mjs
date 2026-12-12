// Bundles and minifies src/js into assets/js. three.js is tree-shaken into its own chunk
// (scene.min.js) that the page fetches only after it is readable.   Run: npm run bundle
import { build } from 'esbuild';
import { readdirSync, statSync } from 'node:fs';

await build({
  entryPoints: { main: 'src/js/main.js' },
  bundle: true, splitting: true, format: 'esm', target: 'es2020', minify: true, legalComments: 'none',
  outdir: 'assets/js', entryNames: '[name].min', chunkNames: '[name].min',
});
// Diner is a page of its own (diner/index.html) with its own bundle
await build({
  entryPoints: { diner: 'src/js/diner/app.js' },
  bundle: true, format: 'esm', target: 'es2020', minify: true, legalComments: 'none',
  outdir: 'assets/js', entryNames: '[name].min',
});
for (const f of readdirSync('assets/js')) {
  if (f.endsWith('.js')) console.log(f, Math.round(statSync('assets/js/' + f).size / 1024) + ' KB');
}
