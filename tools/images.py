"""Convert the JPEG/PNG images in assets/img/ to WebP, capped to the size the page can use.

    python tools/images.py

Figures keep up to 2000 px so the lightbox can zoom; photos are capped at 1500 px.
Logos (logo_*.png) and blackhole.jpg (also the social preview image) are left as they are.
The originals are not deleted: remove them by hand once the .webp files look right.
"""
import os
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(HERE, "assets", "img")
FIGURES = ("fig_", "wh_", "ip_sys", "ip_agent", "cm_arch", "cm_a2a", "af_agent", "vit_", "thesis_", "tiny")


def main():
    before = after = 0
    for f in sorted(os.listdir(IMG)):
        stem, ext = os.path.splitext(f)
        if ext.lower() not in (".jpg", ".jpeg", ".png") or stem.startswith("logo_") or stem == "blackhole":
            continue
        src = os.path.join(IMG, f)
        im = Image.open(src)
        im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
        figure = stem.startswith(FIGURES)
        cap = 2000 if figure else (1920 if stem == "twin" else 1500)
        if max(im.size) > cap:
            k = cap / max(im.size)
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        dst = os.path.join(IMG, stem + ".webp")
        im.save(dst, "WEBP", quality=84 if figure else (74 if stem == "twin" else 80), method=6)
        b, a = os.path.getsize(src), os.path.getsize(dst)
        before += b; after += a
        print("%-18s %5d KB -> %4d KB  %s" % (f, b // 1024, a // 1024, im.size))
    print("total %.1f MB -> %.1f MB" % (before / 1048576, after / 1048576))


if __name__ == "__main__":
    main()
