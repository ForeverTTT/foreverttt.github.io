"""C1 · the menu: a board book with a cover, eight inner leaves and a back cover, each hinged at the spine.

    blender -b --factory-startup -P menu.py -- <out_dir>
Leaves are separate objects named Page_0 (cover) .. Page_9 (back cover) with their origin on the spine,
so the site can turn each one about its local Z axis.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import lib
from lib import box, cyl, prism, arches, mat, rrect

out = sys.argv[sys.argv.index('--') + 1]
lib.reset()

red = mat('Leather', '#C4281B', 0.55)
gold = mat('Gold', lib.GOLD, 0.35)
cream = mat('Paper', '#FBEFD2', 0.75)
navy = mat('Navy', lib.NAVY, 0.45)
tabred = mat('TabRed', lib.RED, 0.45)
brass = mat('Brass', '#9A8F7A', 0.35, 1.0)
thread = mat('Thread', '#E9B59A', 0.7)
line = mat('RedLine', '#C4281B', 0.6)

W, H = 0.235, 0.385            # one leaf, spine at x = 0
CT, LT = 0.0045, 0.0022        # cover and leaf thickness
N_IN = 8
GAP = 0.0003
stack = 2 * CT + N_IN * LT + (N_IN + 1) * GAP
tabs = [tabred, gold, navy]


def leaf(i, y, thick, cover=False, back=False):
    """One hinged leaf. Local frame: x from the spine outward, z up, y through the thickness."""
    hinge = bpy.data.objects.new('Page_%d' % i, None)
    hinge.location = (0, y, 0)
    bpy.context.scene.collection.objects.link(hinge)
    w, h = (W, H) if (cover or back) else (W - 0.006, H - 0.008)
    z0 = 0 if (cover or back) else 0.004
    board = prism('Board_%d' % i, rrect(w, h, 0.012, (0, 1, 1, 0), x0=0, y0=z0), thick, red if (cover or back) else cream, plane='XZ', bevel=min(0.0012, thick * 0.4), parent=hinge)
    if cover or back:
        s = -1 if cover else 1                                    # outer face: -y on the cover, +y on the back
        yo = s * thick / 2
        # stitching: short dashes just inside the edge on the outer face
        m = 0.008
        runs = [((m, m), (w - m, m)), ((w - m, m + 0.012), (w - m, h - m - 0.012)), ((w - m, h - m), (m, h - m))]
        for r, (a, b) in enumerate(runs):
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            n = int(length / 0.009)
            for k in range(n):
                t = (k + 0.5) / n
                px, pz = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
                horiz = abs(b[0] - a[0]) > abs(b[1] - a[1])
                box('Stitch', (0.0052, 0.0006, 0.0011) if horiz else (0.0011, 0.0006, 0.0052), (px, yo + s * 0.0002, pz), thread, parent=hinge, smooth=None)
        # metal corner protectors on the two outer corners
        for cz, sgn in ((0, 1), (h, -1)):
            pts = [(w, cz), (w, cz + sgn * 0.034), (w - 0.012, cz + sgn * 0.034), (w - 0.034, cz + sgn * 0.012), (w - 0.034, cz)]
            if sgn < 0:
                pts = pts[::-1]
            prism('Corner', pts, thick + 0.0016, brass, plane='XZ', bevel=0.0006, parent=hinge)
            cyl('Rivet', 0.0018, 0.0012, (w - 0.011, yo + s * 0.001, cz + sgn * 0.011), brass, n=10, rot=(math.radians(90), 0, 0), parent=hinge)
        if cover:
            arches('CoverArches', 0.118, 0.0016, gold, (w / 2 + 0.002, yo - 0.0006, h * 0.52), parent=hinge)
            prism('CoverPanel', rrect(w - 0.052, 0.098, 0.011, x0=0.028, y0=0.03), 0.0014, cream, loc=(0, yo - 0.0005, 0), plane='XZ', bevel=0.0005, parent=hinge)
            prism('CoverPanelLine', rrect(w - 0.064, 0.086, 0.007, x0=0.034, y0=0.036), 0.0004, line, loc=(0, yo - 0.0013, 0), plane='XZ', parent=hinge)
            prism('CoverPanelFill', rrect(w - 0.0665, 0.0835, 0.006, x0=0.03525, y0=0.03725), 0.0004, cream, loc=(0, yo - 0.0015, 0), plane='XZ', parent=hinge)
    else:
        # a thin red border line on both faces of an inner leaf: a frame made of four slim strips
        b, lw = 0.012, 0.0009
        for s in (-1, 1):
            yy = s * (thick / 2 + 0.0001)
            for (sx, sz, px, pz) in ((w - 2 * b, lw, w / 2, z0 + b), (w - 2 * b, lw, w / 2, z0 + h - b), (lw, h - 2 * b, b, z0 + h / 2), (lw, h - 2 * b, w - b, z0 + h / 2)):
                box('Border', (sx, 0.0002, sz), (px, yy, pz), line, parent=hinge, smooth=None)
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

# nine index tabs along the fore edge, one on each leaf after the cover, staggered from top to bottom
th, gap = 0.031, 0.0085
top = H - 0.045
for k in range(9):
    hinge, w, h, z0 = pages[k + 1]
    zc = top - k * (th + gap) - th / 2
    tab = prism('Tab_%d' % (k + 1), rrect(0.017, th, 0.005, (0, 1, 1, 0), x0=w - 0.003, y0=zc - th / 2), 0.0026, tabs[k % 3], plane='XZ', bevel=0.0006, parent=hinge)

# the spine: a red strip wrapping the back of the stack, with a line of stitching
box('Spine', (0.007, stack + 0.0012, H), (-0.0034, 0, H / 2), red, bevel=0.0018)
for k in range(int(H / 0.012)):
    box('SpineStitch', (0.0006, 0.0011, 0.0056), (-0.007, 0, 0.012 + k * 0.012), thread, smooth=None)

helpers, cam = lib.studio(0)
import bmesh
g = box('_ground', (3, 3, 0.002), (0, 0, -0.001), mat('_ground', '#E4E4E6', 0.9)); helpers.append(g)
tris = lib.export(os.path.join(out, 'C1_menu.glb'), helpers)
print('TRIS', tris, 'OBJECTS', len(bpy.data.objects) - len(helpers))

lib.shot(cam, os.path.join(out, 'C1_view1.jpg'), (-0.22, -0.62, 0.34), (0.12, 0, 0.19), 60)       # closed, front
# half open: the cover and the first three leaves swing out about the spine
for i, a in enumerate((118, 96, 74, 52)):
    pages[i][0].rotation_euler = (0, 0, math.radians(-a))
lib.shot(cam, os.path.join(out, 'C1_view2.jpg'), (0.02, -0.78, 0.5), (0.05, 0, 0.19), 60)
# fully open on a spread: cover and four leaves flat to the left
for i in range(5):
    pages[i][0].rotation_euler = (0, 0, math.radians(-178 + i * 0.6))
lib.shot(cam, os.path.join(out, 'C1_view3.jpg'), (0.0, -0.74, 0.34), (0.0, 0, 0.19), 60)
print('RENDERED')
