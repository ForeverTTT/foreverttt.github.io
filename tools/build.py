"""Build index.html from src/template.html + src/sections/*.html.

    python tools/build.py

Section files are plain HTML with two kinds of tokens:
  [[name]]      a style macro from tools/macros.py (expanded into the style attribute)
  [[img:name]]  an image in assets/img/ (extension looked up automatically)
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from macros import M  # noqa: E402

SECTIONS = [
    ("01-hero", "hero"), ("02-about", "about"), ("03-journey", "journey"),
    ("04-experience", "experience"), ("05-research", "research"), ("06-awards", "awards"),
    ("07-works-a", "works"), ("08-works-b", "works-more"), ("09-life", "life"),
    ("10-twin", "twin"), ("11-contact", "contact"),
]
IMG_DIR = os.path.join(ROOT, "assets", "img")
# when both a .webp and its original exist, the .webp wins
EXT = {}
for _f in sorted(os.listdir(IMG_DIR), key=lambda f: f.endswith(".webp")):
    EXT[_f.rsplit(".", 1)[0]] = _f

try:
    from PIL import Image
except Exception:  # sizes are optional
    Image = None


def expand(s):
    for _ in range(4):
        s = re.sub(r"\[\[([a-z0-9]+)\]\]", lambda m: M.get(m.group(1), m.group(0)), s)
    return s


def img_tag(m):
    tag = m.group(0)
    name = re.search(r'src="assets/img/([^"]+)"', tag).group(1)
    extra = ' loading="lazy" decoding="async"'
    if Image is not None:
        w, h = Image.open(os.path.join(IMG_DIR, name)).size
        extra += ' width="%d" height="%d"' % (w, h)
    return tag[:-1] + extra + ">"


def section(stem, sid):
    s = io.open(os.path.join(ROOT, "src", "sections", stem + ".html"), encoding="utf-8").read()
    s = expand(s).replace("font-style:italic;", "").replace(";font-style:italic", "")
    s = re.sub(r"\[\[img:([a-z0-9_]+)\]\]", lambda m: "assets/img/" + EXT[m.group(1)], s)
    left = re.findall(r"\[\[[^\]]*\]\]", s)
    assert not left, (stem, left)
    # figures open in the lightbox; without JS the link simply opens the image
    s = re.sub(r'<a href="#lightbox"([^>]*)><img src="([^"]+)"', r'<a href="\2" data-lb\1><img src="\2"', s)
    # "more figures" links and counts are filled in by ui.js from what the page really holds
    s = s.replace('href="#lightbox"', 'href="#" data-lb-first hidden')
    s = re.sub(r"\s*·\s*另有 \d+ 张 →", "<span data-lb-more></span>", s)
    assert "另有" not in s and "#lightbox" not in s, stem
    if sid != "hero":  # one h1 per page
        s = s.replace("<h1 ", "<h2 ").replace("</h1>", "</h2>")
    s = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', s)
    s = re.sub(r"<img [^>]*>", img_tag, s)
    return '<section id="%s" class="sec">\n%s</section>\n' % (sid, s)


def main():
    body = "\n".join(section(a, b) for a, b in SECTIONS)
    ids = re.findall(r'\sid="([^"]+)"', body)
    dup = sorted({i for i in ids if ids.count(i) > 1})
    assert not dup, dup
    tpl = io.open(os.path.join(ROOT, "src", "template.html"), encoding="utf-8").read()
    out = tpl.replace("<!--SECTIONS-->", body)
    io.open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8", newline="\n").write(out)
    print("index.html", len(out) // 1024, "KB,", len(SECTIONS), "sections")


if __name__ == "__main__":
    main()
