# foreverttt.github.io

Personal site of Linhan Li (李林翰): <https://foreverttt.github.io/>

Plain static files, no framework and no bundler. `WorldHarness/` is a separate project page that lives in the same repository.

## Layout

| Path | What it is |
|---|---|
| `index.html` | Generated. Do not edit by hand. |
| `src/template.html` | Page shell: head, header, lightbox, script tag |
| `src/sections/*.html` | One file per section, in page order |
| `tools/macros.py` | Style macros used as `[[name]]` inside the sections |
| `tools/build.py` | Expands the sections into `index.html` |
| `assets/css/site.css` | Header, opening sequence, lightbox, scroll reveal |
| `assets/js/scene.js` | three.js: black hole, opening sequence, particle field |
| `assets/js/ui.js` | Navigation, project filter, lightbox, copy button |
| `assets/img/` | Images; referenced from sections as `[[img:name]]` |

## Edit and preview

```
python tools/build.py
python -m http.server 4173
```

Then open <http://localhost:4173/>. The page uses ES modules, so it has to be served over HTTP; opening the file directly will not run the scripts.

The opening sequence plays once per browser. To see it again, use "重播片头" in the footer.

three.js (MIT) is vendored in `assets/js/lib/`.
