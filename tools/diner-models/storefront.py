"""A1 · the restaurant exterior.  blender -b --factory-startup -P storefront.py -- <out_dir>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import lib
from lib import box, cyl, sphere, prism, tube, arc, arches, mat, rrect, finish

out = sys.argv[sys.argv.index('--') + 1]
lib.reset()

red = mat('Red', lib.RED, 0.45)
gold = mat('Gold', lib.GOLD, 0.35)
cream = mat('Cream', lib.CREAM, 0.8)
navy = mat('Navy', lib.NAVY, 0.4)
steel = mat('Steel', '#A9A7A0', 0.35, 1.0)
wood = mat('Wood', lib.WOOD, 0.6)
white = mat('White', '#FFFFFF', 0.5)
glass = mat('Glass', '#6E8FA8', 0.08, 0.0, alpha=0.32)
dark = mat('Dark', '#2B2E34', 0.7)
concrete = mat('Concrete', '#A8A49C', 0.9)
green = mat('Leaf', '#3F6B2F', 0.8)
lampglow = mat('Glow', '#FFE2A6', 0.4, emit=3.0)
brick = mat('Brick', '#A33A26', 0.85, image=lib.brick_image())
roofred = mat('RoofRed', '#C9301F', 0.5)

W, D = 10.0, 8.0            # footprint
X, Y = W / 2, D / 2
FL = 0.36                   # floor level (two steps up)
BASE, SILL, HEAD, TOP = 1.0, 1.0, 3.1, 3.5

# ---------- walls
box('BrickBase', (W + 0.12, D + 0.12, BASE), (0, 0, BASE / 2), brick, uv=1.0, smooth=None)
box('BaseCap', (W + 0.2, D + 0.2, 0.07), (0, 0, BASE + 0.035), cream, bevel=0.02)
# back and left walls are solid; the right wall carries the drive-through window; the front is glass between piers
box('WallBack', (W, 0.3, TOP - BASE), (0, Y - 0.15, (TOP + BASE) / 2), cream)
box('WallLeft', (0.3, D, TOP - BASE), (-X + 0.15, 0, (TOP + BASE) / 2), cream)
box('WallRight', (0.3, D, TOP - BASE), (X - 0.15, 0, (TOP + BASE) / 2), cream)
box('Header', (W, 0.34, TOP - HEAD), (0, -Y + 0.17, (TOP + HEAD) / 2), cream)
for x in (-X + 0.25, X - 0.25):
    box('Pier', (0.5, 0.36, HEAD - BASE), (x, -Y + 0.18, (HEAD + BASE) / 2), cream, bevel=0.02)
box('Floor', (W - 0.4, D - 0.4, 0.1), (0, 0, FL - 0.05), mat('FloorTile', '#E9D9BE', 0.6))
box('Ceiling', (W - 0.4, D - 0.4, 0.1), (0, 0, TOP - 0.25), cream)
box('Cornice', (W + 0.36, D + 0.36, 0.16), (0, 0, TOP + 0.08), navy, bevel=0.03)


def glazing(name, x0, x1, z0, z1, y, cols, rows=1, frame=0.07, depth=0.1, parent=None, ox=0.0):
    """A framed window: navy mullions and one glass sheet. x measured from ox."""
    w, h = x1 - x0, z1 - z0
    cx, cz = (x0 + x1) / 2 - ox, (z0 + z1) / 2
    box(name + '_Glass', (w - frame, 0.02, h - frame), (cx, y, cz), glass, parent=parent)
    for i in range(cols + 1):
        box(name + '_V%d' % i, (frame, depth, h), (x0 - ox + w * i / cols, y, cz), navy, bevel=0.012, parent=parent)
    for j in range(rows + 1):
        box(name + '_H%d' % j, (w + frame, depth, frame), (cx, y, z0 + h * j / rows), navy, bevel=0.012, parent=parent)


FY = -Y + 0.12
glazing('WinL', -4.5, -1.35, SILL + 0.07, HEAD, FY, 3, 2)
glazing('Transom', -1.25, 1.25, 2.82, HEAD, FY, 2, 1)
box('DoorJambL', (0.1, 0.16, 2.82 - FL), (-1.3, FY, (2.82 + FL) / 2), navy, bevel=0.012)
box('DoorJambR', (0.1, 0.16, 2.82 - FL), (1.3, FY, (2.82 + FL) / 2), navy, bevel=0.012)

# ---------- doors: two leaves hinged at their outer edges, each its own object so it can swing
for s, nm in ((-1, 'Door_L'), (1, 'Door_R')):
    hinge = bpy.data.objects.new(nm, None)
    hinge.location = (s * 1.25, FY, FL)
    bpy.context.scene.collection.objects.link(hinge)
    dw, dh = 1.22, 2.42
    cx = -s * dw / 2
    box(nm + '_Glass', (dw - 0.16, 0.02, dh - 0.2), (cx, 0, dh / 2 + 0.02), glass, parent=hinge)
    for dx in (-dw / 2 + 0.05, dw / 2 - 0.05):
        box(nm + '_Stile', (0.1, 0.07, dh), (cx + dx, 0, dh / 2), navy, bevel=0.012, parent=hinge)
    for dz, hh in ((0.09, 0.18), (dh - 0.05, 0.1)):
        box(nm + '_Rail', (dw, 0.07, hh), (cx, 0, dz), navy, bevel=0.012, parent=hinge)
    box(nm + '_Kick', (dw - 0.22, 0.075, 0.12), (cx, 0, 0.26), steel, parent=hinge)
    hx = cx - s * (dw / 2 - 0.2)                               # pull handle near the meeting edge
    hd = tube(nm + '_Handle', [(hx, -0.1, 0.75), (hx, -0.1, 1.75)], 0.028, gold)
    hd.parent = hinge
    for hz in (0.82, 1.68):
        st = tube(nm + '_Stand', [(hx, -0.02, hz), (hx, -0.1, hz)], 0.016, gold)
        st.parent = hinge
    box(nm + '_Closer', (0.34, 0.06, 0.07), (cx, 0.06, dh + 0.02), steel, bevel=0.01, parent=hinge)

# ---------- bay showcase window on the right of the doors
bx0, bx1, by = 1.6, 4.5, -Y - 0.62
box('BayBase', (bx1 - bx0 + 0.12, 0.74, BASE), ((bx0 + bx1) / 2, -Y - 0.31, BASE / 2), brick, uv=1.0, smooth=None)
box('BaySill', (bx1 - bx0 + 0.2, 0.84, 0.07), ((bx0 + bx1) / 2, -Y - 0.31, BASE + 0.035), cream, bevel=0.02)
box('BayRoof', (bx1 - bx0 + 0.2, 0.84, 0.12), ((bx0 + bx1) / 2, -Y - 0.31, HEAD + 0.02), navy, bevel=0.03)
glazing('BayFront', bx0, bx1, SILL + 0.07, HEAD - 0.04, by, 3, 1)
for i, x in enumerate((bx0, bx1)):                              # side panes
    box('BaySide%d' % i, (0.02, 0.6, HEAD - SILL - 0.2), (x, -Y - 0.31, (HEAD + SILL) / 2), glass)
for k in range(3):                                              # stepped display shelves, empty
    box('Shelf%d' % k, (bx1 - bx0 - 0.3, 0.62 - 0.17 * k, 0.05), ((bx0 + bx1) / 2, -Y - 0.34 + 0.085 * k, SILL + 0.3 + 0.5 * k), white, bevel=0.015)
    box('ShelfRiser%d' % k, (bx1 - bx0 - 0.3, 0.05, 0.5), ((bx0 + bx1) / 2, -Y - 0.06 + 0.17 * k - 0.17 * 2 + 0.3, SILL + 0.05 + 0.5 * k), white)
for x in (bx0 + 0.5, (bx0 + bx1) / 2, bx1 - 0.5):               # small spotlights under the bay roof
    cyl('Spot', 0.05, 0.08, (x, -Y - 0.4, HEAD - 0.1), dark, n=12)
    cyl('SpotGlow', 0.035, 0.01, (x, -Y - 0.4, HEAD - 0.145), lampglow, n=12)

# ---------- striped awnings
def awning(name, cx, y, z, w, out_=0.75, drop=0.45, stripes=7, face='-Y'):
    for i in range(stripes):
        m = red if i % 2 == 0 else white
        sw = w / stripes
        x = cx - w / 2 + sw * (i + 0.5)
        pts = [(0, 0), (-out_, -drop), (-out_, -drop - 0.16), (-out_ + 0.03, -drop - 0.16), (-out_ + 0.03, -drop + 0.02), (0, 0.05)]
        o = prism(name + '_%d' % i, pts, sw, m, plane='XZ', smooth=None)
        if face == '-Y':
            o.rotation_euler = (0, 0, math.radians(90)); o.location = (x, y, z)
        else:                                                   # +X wall
            o.rotation_euler = (0, 0, math.radians(180)); o.location = (y, x, z)


awning('AwnL', -2.93, -Y - 0.02, HEAD + 0.12, 3.3)
awning('AwnDT', -1.2, X + 0.02, 2.75, 1.7, 0.6, 0.38, 5, face='+X')

# ---------- drive-through window on the right wall
dx = X + 0.02
box('DT_Frame', (0.12, 1.5, 1.3), (dx, -1.2, 1.95), navy, bevel=0.02)
box('DT_Glass', (0.14, 1.3, 1.1), (dx, -1.2, 1.95), glass)
box('DT_Mullion', (0.15, 0.06, 1.1), (dx, -1.2, 1.95), navy)
box('DT_Sill', (0.4, 1.7, 0.07), (dx + 0.16, -1.2, 1.27), wood, bevel=0.02)
for y in (-1.85, -0.55):
    box('DT_Bracket', (0.3, 0.06, 0.2), (dx + 0.14, y, 1.15), wood)

# ---------- wall lamps
def wall_lamp(name, p, out_dir):
    ox, oy = out_dir
    pts = [(p[0], p[1], p[2])] + [(p[0] + ox * (0.22 - 0.22 * math.cos(a)), p[1] + oy * (0.22 - 0.22 * math.cos(a)), p[2] + 0.22 * math.sin(a)) for a in [math.radians(t) for t in range(0, 181, 20)]]
    tube(name + '_Arm', pts, 0.016, navy)
    tip = pts[-1]
    cyl(name + '_Shade', 0.16, 0.13, (tip[0], tip[1], tip[2] - 0.08), navy, n=20, r2=0.04)
    sphere(name + '_Bulb', 0.05, (tip[0], tip[1], tip[2] - 0.14), lampglow, sub=2)
    cyl(name + '_Plate', 0.06, 0.02, p, navy, n=14, rot=(math.radians(90) * abs(oy), math.radians(90) * abs(ox), 0))


wall_lamp('LampFL', (-4.75, -Y - 0.02, 2.55), (0, -1))
wall_lamp('LampFR', (4.75, -Y - 0.02, 2.55), (0, -1))
wall_lamp('LampR1', (X + 0.02, 1.2, 2.55), (1, 0))
wall_lamp('LampR2', (X + 0.02, -2.9, 2.55), (1, 0))

# ---------- mansard roof with flared eaves and golden ribs
RH, OVER, INSET = 1.65, 0.6, 1.5
def roof_half(s):                 # s: 0 at the eave, 1 at the top
    k = (1 - s) ** 1.9            # flare: flattest at the eave
    return X + OVER - INSET * (1 - k) + 0.0, Y + OVER - INSET * (1 - k), TOP + 0.16 + RH * s


bm = bmesh.new()
N = 9
rings = []
for i in range(N + 1):
    hx, hy, z = roof_half(i / N)
    rings.append([bm.verts.new(c) for c in ((-hx, -hy, z), (hx, -hy, z), (hx, hy, z), (-hx, hy, z))])
for i in range(N):
    for k in range(4):
        a, b = rings[i], rings[i + 1]
        bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
bm.faces.new(rings[N])
bm.faces.new(list(reversed(rings[0])))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
finish(bm, 'Roof', roofred, smooth=35)
hx0, hy0, z0 = roof_half(0)
box('Fascia', (2 * hx0 + 0.06, 2 * hy0 + 0.06, 0.14), (0, 0, z0 - 0.02), red, bevel=0.03)
box('Gutter', (2 * hx0 + 0.14, 2 * hy0 + 0.14, 0.05), (0, 0, z0 - 0.1), gold, bevel=0.02)
hxT, hyT, zT = roof_half(1)
box('RoofDeck', (2 * hxT - 0.1, 2 * hyT - 0.1, 0.06), (0, 0, zT + 0.03), dark)
box('Parapet', (2 * hxT + 0.1, 2 * hyT + 0.1, 0.1), (0, 0, zT + 0.02), red, bevel=0.03)


def rib(name, fx, fy, side):
    """A rib running up one slope. fx/fy in -1..1 is the position along that side."""
    pts = []
    for i in range(N + 1):
        hx, hy, z = roof_half(i / N)
        p = {'F': (fx * hx, -hy, z), 'B': (fx * hx, hy, z), 'L': (-hx, fy * hy, z), 'R': (hx, fy * hy, z)}[side]
        pts.append(p)
    tube(name, pts, 0.055, gold, res=2)


for k, f in enumerate([i / 5 - 1 for i in range(11)]):          # 11 ribs front and back incl. the hips
    rib('RibF%d' % k, f, 0, 'F'); rib('RibB%d' % k, f, 0, 'B')
for k, f in enumerate([i / 4 - 1 for i in range(1, 8)]):
    rib('RibL%d' % k, 0, f, 'L'); rib('RibR%d' % k, 0, f, 'R')

# ---------- the arches on the roof and on the roadside pylon
arches('RoofArches', 2.0, 0.3, gold, (0, -hyT + 0.45, zT + 0.34))
box('ArchBase', (2.7, 0.5, 0.3), (0, -hyT + 0.45, zT + 0.2), navy, bevel=0.04)
px, py = -X - 1.5, -Y + 0.6
cyl('PylonPole', 0.15, 6.1, (px, py, 3.05), navy, n=24)
cyl('PylonFoot', 0.3, 0.3, (px, py, 0.15), navy, n=24, bevel=0.04)
box('PylonBar', (2.0, 0.34, 0.26), (px, py, 6.2), navy, bevel=0.04)
arches('PylonArches', 1.6, 0.28, gold, (px, py, 6.33))

# ---------- roof plant: two air-conditioning units and vents
def ac_unit(name, p, s=(1.3, 0.9, 0.6)):
    box(name, s, (p[0], p[1], p[2] + s[2] / 2 + 0.08), mat('ACGrey', '#B7B2A6', 0.6), bevel=0.04)
    for i in range(6):
        box(name + '_Louvre%d' % i, (s[0] * 0.55, 0.03, 0.035), (p[0] - s[0] * 0.15, p[1] - s[1] / 2 - 0.005, p[2] + 0.2 + i * 0.065), dark)
    cyl(name + '_Fan', 0.3, 0.04, (p[0], p[1], p[2] + s[2] + 0.1), dark, n=20)
    for dx_ in (-s[0] / 2 + 0.1, s[0] / 2 - 0.1):
        box(name + '_Foot', (0.1, s[1], 0.08), (p[0] + dx_, p[1], p[2] + 0.04), dark)


ac_unit('AC1', (-2.2, 0.4, zT + 0.06))
ac_unit('AC2', (2.0, 1.3, zT + 0.06), (1.1, 0.8, 0.55))
for i, (x, y, h) in enumerate(((2.6, -0.6, 0.7), (-0.3, 1.6, 0.5))):
    cyl('Vent%d' % i, 0.14, h, (x, y, zT + 0.06 + h / 2), steel, n=16)
    cyl('VentCap%d' % i, 0.22, 0.1, (x, y, zT + 0.1 + h), steel, n=16, r2=0.05)

# ---------- downpipes
for i, (x, y) in enumerate(((X + 0.08, Y - 0.5), (-X - 0.08, Y - 0.5))):
    s = 1 if x > 0 else -1
    tube('Downpipe%d' % i, [(x + s * 0.5, y, z0 - 0.1), (x + s * 0.5, y, z0 - 0.3), (x, y, z0 - 0.55), (x, y, 0.3), (x + s * 0.18, y, 0.12)], 0.05, steel)
    for z in (1.2, 2.6):
        box('PipeClamp%d' % i, (0.14, 0.14, 0.04), (x, y, z), steel)

# ---------- entrance: steps, handrail, mat, bin, planters, menu board
box('Step1', (3.4, 1.5, 0.18), (0, -Y - 0.75, 0.09), concrete, bevel=0.02)
box('Step2', (3.0, 1.1, 0.18), (0, -Y - 0.55, 0.27), concrete, bevel=0.02)
box('DoorMat', (1.6, 0.7, 0.025), (0, -Y - 0.45, 0.372), red, bevel=0.01)
rail = [(-1.62, -Y - 1.45, 0.02), (-1.62, -Y - 1.45, 0.95), (-1.62, -Y - 0.15, 1.3), (-1.62, -Y - 0.15, 0.37)]
tube('Handrail', rail, 0.025, steel)
box('Bin', (0.36, 0.36, 0.8), (1.75, -Y - 0.28, 0.4 + 0.36), steel, bevel=0.03)
box('BinSlot', (0.24, 0.02, 0.08), (1.75, -Y - 0.465, 0.98), dark)
for i, x in enumerate((-4.4, -3.2)):
    box('Planter%d' % i, (0.6, 0.6, 0.55), (x, -Y - 0.5, 0.275), mat('PlanterGrey', '#8E8A82', 0.8), bevel=0.03)
    sphere('Shrub%d' % i, 0.36, (x, -Y - 0.5, 0.86), green, sub=2, scale=(1, 1, 1.05))
mx, my = X + 1.3, -Y + 1.2                                   # outdoor menu board for the drive-through, left blank
cyl('BoardPost', 0.05, 1.0, (mx, my, 0.5), navy, n=14)
cyl('BoardFoot', 0.22, 0.05, (mx, my, 0.025), navy, n=18)
box('BoardFrame', (0.12, 0.8, 1.15), (mx, my, 1.5), navy, bevel=0.03)
box('BoardFace', (0.13, 0.66, 1.0), (mx, my, 1.5), mat('BoardFace', '#FFF8E8', 0.5, emit=0.6))

helpers, cam = lib.studio(60)
tris = lib.export(os.path.join(out, 'A1_storefront.glb'), helpers)
print('TRIS', tris, 'OBJECTS', len(bpy.data.objects) - len(helpers))
lib.shot(cam, os.path.join(out, 'A1_view1.jpg'), (-15, -22, 8.5), (-0.8, 0, 3.6), 50)
lib.shot(cam, os.path.join(out, 'A1_view2.jpg'), (17, -17, 6.5), (0.2, 0, 3.2), 50)
lib.shot(cam, os.path.join(out, 'A1_view3.jpg'), (0.5, -10.5, 2.2), (0.6, -4, 2.1), 35)
print('RENDERED')
