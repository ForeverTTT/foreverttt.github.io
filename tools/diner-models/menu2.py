"""C1 · the menu, cartoon pass: a chunky board book with puffy covers, fat tabs and more trim.

    blender -b --factory-startup -P menu2.py -- <out_dir>
Leaves are separate objects Page_0 (cover) .. Page_9 (back cover), origin on the spine; turn them about local Z.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import lib
from lib import box, cyl, sphere, prism, tube, arches, mat, rrect

out = sys.argv[sys.argv.index('--') + 1]
lib.reset()

red = mat('Leather', '#DA2B1D', 0.5)
gold = mat('Gold', '#FFC72C', 0.3)
cream = mat('Paper', '#FFF3D6', 0.7)
navy = mat('Navy', '#1B2B52', 0.42)
tabred = mat('TabRed', '#E4301F', 0.42)
brass = mat('Brass', '#D9A441', 0.3, 1.0)
thread = mat('Thread', '#FFE3B8', 0.7)
line = mat('RedLine', '#DA2B1D', 0.6)

W, H = 0.25, 0.36
CT, LT = 0.008, 0.0042
R = 0.026
N_IN = 8
GAP = 0.0004
stack = 2 * CT + N_IN * LT + (N_IN + 1) * GAP
tabs = [tabred, gold, navy]


def leaf(i, y, thick, cover=False, back=False):
    hinge = bpy.data.objects.new('Page_%d' % i, None)
    hinge.location = (0, y, 0)
    bpy.context.scene.collection.objects.link(hinge)
    outer = cover or back
    w, h = (W, H) if outer else (W - 0.008, H - 0.012)
    z0 = 0 if outer else 0.006
    prism('Board_%d' % i, rrect(w, h, R if outer else R - 0.006, (0, 1, 1, 0), n=8, x0=0, y0=z0), thick, red if outer else cream, plane='XZ',
          bevel=thick * 0.42 if outer else thick * 0.3, parent=hinge)
    if outer:
        s = -1 if cover else 1
        yo = s * thick / 2
        # a raised gold frame and fat stitches just inside the edge
        m = 0.012
        prism('Frame_%d' % i, rrect(w - 2 * m, h - 2 * m, R - 0.008, n=8, x0=m, y0=m), 0.0012, gold, loc=(0, yo + s * 0.0002, 0), plane='XZ', bevel=0.0004, parent=hinge)
        prism('FrameFill_%d' % i, rrect(w - 2 * m - 0.005, h - 2 * m - 0.005, R - 0.0105, n=8, x0=m + 0.0025, y0=m + 0.0025), 0.0016, red, loc=(0, yo + s * 0.0002, 0), plane='XZ', bevel=0.0004, parent=hinge)
        mm = 0.0215
        runs = [((mm + 0.016, mm), (w - mm - 0.016, mm)), ((w - mm, mm + 0.018), (w - mm, h - mm - 0.018)), ((w - mm - 0.016, h - mm), (mm + 0.016, h - mm)), ((mm, h - mm - 0.018), (mm, mm + 0.018))]
        for a, b in runs:
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            n = int(length / 0.0125)
            for k in range(n):
                t = (k + 0.5) / n
                px, pz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
                box('Stitch', (0.0078, 0.0014, 0.002) if horiz else (0.002, 0.0014, 0.0078), (px, yo + s * 0.0012, pz), thread, bevel=0.0006, parent=hinge)
        # chunky brass corner caps with a dome rivet on the two outer corners
        for cz, sgn in ((0, 1), (h, -1)):
            L = 0.05
            pts = [(w + 0.001, cz - sgn * 0.001), (w + 0.001, cz + sgn * L), (w - 0.014, cz + sgn * L), (w - L, cz + sgn * 0.014), (w - L, cz - sgn * 0.001)]
            if sgn < 0:
                pts = pts[::-1]
            prism('Corner', pts, thick + 0.003, brass, plane='XZ', bevel=0.0012, parent=hinge)
            sphere('Rivet', 0.0034, (w - 0.015, yo + s * 0.0016, cz + sgn * 0.015), brass, sub=2, scale=(1, 0.6, 1), parent=hinge)
        if cover:
            arches('CoverArches', 0.152, 0.0052, gold, (w / 2 + 0.003, yo - 0.0022, h * 0.47), parent=hinge)
            prism('CoverPanel', rrect(w - 0.07, 0.092, 0.018, n=8, x0=0.036, y0=0.04), 0.003, cream, loc=(0, yo - 0.0012, 0), plane='XZ', bevel=0.001, parent=hinge)
            prism('CoverPanelLine', rrect(w - 0.084, 0.078, 0.012, n=8, x0=0.043, y0=0.047), 0.0006, line, loc=(0, yo - 0.0028, 0), plane='XZ', parent=hinge)
            prism('CoverPanelFill', rrect(w - 0.087, 0.075, 0.0105, n=8, x0=0.0445, y0=0.0485), 0.0006, cream, loc=(0, yo - 0.003, 0), plane='XZ', parent=hinge)
            for sx in (0.058, w - 0.052):                           # two little studs beside the panel
                sphere('Stud', 0.0036, (sx, yo - 0.0028, 0.086), brass, sub=2, scale=(1, 0.6, 1), parent=hinge)
        else:
            arches('BackArches', 0.05, 0.003, gold, (w / 2, yo + 0.0014, 0.05), rot=(0, 0, math.pi), parent=hinge)
    else:
        # inner leaf: a red border with a dot at each corner, on both faces
        b, lw = 0.016, 0.0013
        for s in (-1, 1):
            yy = s * (thick / 2 + 0.00012)
            for (sx, sz, px, pz) in ((w - 2 * b - 0.012, lw, w / 2, z0 + b), (w - 2 * b - 0.012, lw, w / 2, z0 + h - b), (lw, h - 2 * b - 0.012, b, z0 + h / 2), (lw, h - 2 * b - 0.012, w - b, z0 + h / 2)):
                box('Border', (sx, 0.00025, sz), (px, yy, pz), line, parent=hinge, smooth=None)
            for cx_, cz_ in ((b, z0 + b), (w - b, z0 + b), (b, z0 + h - b), (w - b, z0 + h - b)):
                cyl('BorderDot', 0.0026, 0.0003, (cx_, yy, cz_), line, n=12, rot=(math.radians(90), 0, 0), parent=hinge)
    return hinge, w, h, z0


y = -stack / 2 + CT / 2
pages = [leaf(0, y, CT, cover=True)]
y += CT / 2 + GAP
for i in range(1, N_IN + 1):
    y += LT / 2
    pages.append(leaf(i, y, LT))
    y += LT / 2 + GAP
y += CT / 2
pages.append(leaf(N_IN + 1, y, CT, back=True))

# nine fat index tabs, each with a blank cream label, staggered down the fore edge
th, gap = 0.03, 0.0052
top = H - 0.034
for k in range(9):
    hinge, w, h, z0 = pages[k + 1]
    zc = top - k * (th + gap) - th / 2
    prism('Tab_%d' % (k + 1), rrect(0.03, th, 0.009, (0, 1, 1, 0), n=6, x0=w - 0.006, y0=zc - th / 2), 0.0046, tabs[k % 3], plane='XZ', bevel=0.0014, parent=hinge)
    for s in (-1, 1):
        prism('TabLabel_%d' % (k + 1), rrect(0.013, th - 0.012, 0.003, n=4, x0=w + 0.006, y0=zc - th / 2 + 0.006), 0.0004, cream, loc=(0, s * 0.0024, 0), plane='XZ', parent=hinge)

# the spine: a rounded red back with three raised gold bands and a line of stitches
box('Spine', (0.012, stack + 0.003, H), (-0.0058, 0, H / 2), red, bevel=0.0052, seg=3)
for zc in (0.05, H / 2, H - 0.05):
    box('SpineBand', (0.0145, stack + 0.0052, 0.012), (-0.0058, 0, zc), gold, bevel=0.003, seg=3)
for k in range(int(H / 0.016) - 1):
    zz = 0.016 + k * 0.016
    if min(abs(zz - 0.05), abs(zz - H / 2), abs(zz - (H - 0.05))) > 0.012:
        box('SpineStitch', (0.0014, 0.002, 0.0078), (-0.0122, 0, zz), thread, bevel=0.0006)
# a gold ribbon bookmark hanging out of the bottom, with a forked end
prism('Ribbon', [(0.1, 0.012), (0.116, 0.012), (0.116, -0.062), (0.108, -0.05), (0.1, -0.062)], 0.0009, gold, loc=(0, 0.002, 0), plane='XZ')

helpers, cam = lib.studio(0)
helpers.append(box('_ground', (3, 3, 0.002), (0, 0, -0.064), mat('_ground', '#E4E4E6', 0.9)))
tris = lib.export(os.path.join(out, 'C1_menu_v2.glb'), helpers)
print('TRIS', tris, 'OBJECTS', len(bpy.data.objects) - len(helpers))

lib.shot(cam, os.path.join(out, 'C1v2_view1.jpg'), (-0.42, -0.95, 0.5), (0.12, 0, 0.16), 70)        # closed
for i, a in enumerate((128, 104, 80, 56, 32)):                                                     # fanned open
    pages[i][0].rotation_euler = (0, 0, math.radians(-a))
lib.shot(cam, os.path.join(out, 'C1v2_view2.jpg'), (0.02, -1.25, 0.72), (0.02, 0, 0.16), 70)
for i in range(5):                                                                                 # open on a spread
    pages[i][0].rotation_euler = (0, 0, math.radians(-177 + i * 0.5))
lib.shot(cam, os.path.join(out, 'C1v2_view3.jpg'), (0.0, -1.15, 0.55), (0.0, 0, 0.17), 70)
print('RENDERED')
