"""A1 · the restaurant exterior, cartoon pass: chunkier proportions, rounder edges, many more small props.

    blender -b --factory-startup -P storefront2.py -- <out_dir>
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import lib
from lib import box, cyl, sphere, prism, tube, arches, mat, rrect, finish

out = sys.argv[sys.argv.index('--') + 1]
lib.reset()

red = mat('Red', '#E4301F', 0.42)
gold = mat('Gold', '#FFC72C', 0.32)
cream = mat('Cream', '#FFF1D6', 0.75)
navy = mat('Navy', '#1B2B52', 0.4)
steel = mat('Steel', '#B4B2AB', 0.35, 1.0)
wood = mat('Wood', '#C07A3C', 0.6)
white = mat('White', '#FFFFFF', 0.5)
glass = mat('Glass', '#7FB4D6', 0.06, 0.0, alpha=0.36)
dark = mat('Dark', '#2B2E34', 0.7)
concrete = mat('Concrete', '#B9B4AA', 0.9)
green = mat('Leaf', '#4C8A36', 0.75)
leaf2 = mat('Leaf2', '#6FA843', 0.75)
glow = mat('Glow', '#FFE2A6', 0.4, emit=3.5)
bulbs = [mat('BulbY', '#FFD257', 0.4, emit=2.5), mat('BulbR', '#FF6A4D', 0.4, emit=2.0), mat('BulbW', '#FFF6DC', 0.4, emit=2.5)]
brick = mat('Brick', '#B5402A', 0.85, image=lib.brick_image(cols=3, rows=7))
roofred = mat('RoofRed', '#D9331F', 0.45)
pink = mat('Pink', '#FF8FA3', 0.6)

W, D = 8.6, 6.8
X, Y = W / 2, D / 2
FL = 0.36
BASE, SILL, HEAD, TOP = 0.95, 0.95, 3.0, 3.4
FY = -Y + 0.14

# ---------- walls: soft-cornered, with corner quoins and a row of dentils under the cornice
def ring(name, w, d, h, t, z, material, gap, **kw):
    """A hollow rectangle of four walls, with a gap in the front one for the door."""
    box(name + 'Back', (w, t, h), (0, d / 2 - t / 2, z), material, **kw)
    for s in (-1, 1):
        box(name + 'Side', (t, d - 2 * t + 0.02, h), (s * (w / 2 - t / 2), 0, z), material, **kw)
        fw = w / 2 - gap
        box(name + 'Front', (fw, t, h), (s * (gap + fw / 2), -d / 2 + t / 2, z), material, **kw)


ring('BrickBase', W + 0.16, D + 0.16, BASE, 0.5, BASE / 2, brick, 1.36, bevel=0.05, uv=1.0)
ring('BaseCap', W + 0.3, D + 0.3, 0.1, 0.62, BASE + 0.05, cream, 1.36, bevel=0.045, seg=3)
box('Threshold', (2.74, 0.52, FL), (0, -Y + 0.18, FL / 2), concrete, bevel=0.02)
box('WallBack', (W, 0.34, TOP - BASE), (0, Y - 0.17, (TOP + BASE) / 2), cream, bevel=0.06)
box('WallLeft', (0.34, D, TOP - BASE), (-X + 0.17, 0, (TOP + BASE) / 2), cream, bevel=0.06)
box('WallRight', (0.34, D, TOP - BASE), (X - 0.17, 0, (TOP + BASE) / 2), cream, bevel=0.06)
box('Header', (W, 0.38, TOP - HEAD), (0, -Y + 0.19, (TOP + HEAD) / 2), cream, bevel=0.05)
for x in (-X + 0.32, X - 0.32):
    box('Pier', (0.64, 0.44, HEAD - BASE), (x, -Y + 0.2, (HEAD + BASE) / 2), cream, bevel=0.07, seg=3)
box('Floor', (W - 0.4, D - 0.4, 0.1), (0, 0, FL - 0.05), mat('FloorTile', '#EBD9BA', 0.6))
box('Ceiling', (W - 0.4, D - 0.4, 0.1), (0, 0, TOP - 0.25), cream)
box('Cornice', (W + 0.5, D + 0.5, 0.22), (0, 0, TOP + 0.11), navy, bevel=0.07, seg=3)
for sx in (-1, 1):
    for sy in (-1, 1):
        for k in range(5):                                         # alternating corner stones
            w = 0.5 if k % 2 == 0 else 0.34
            box('Quoin', (w, w, 0.3), (sx * (X + 0.02 - w / 2 + 0.06), sy * (Y + 0.02 - w / 2 + 0.06), BASE + 0.32 + k * 0.44), mat('Quoin', '#F2DDB4', 0.8), bevel=0.04)
n = int(W / 0.34)
for i in range(n):
    xx = -X + 0.2 + (W - 0.4) * i / (n - 1)
    for yy in (-Y - 0.14, Y + 0.14):
        box('Dentil', (0.16, 0.12, 0.13), (xx, yy, TOP - 0.03), cream, bevel=0.02)
n = int(D / 0.34)
for i in range(1, n - 1):
    yy = -Y + 0.2 + (D - 0.4) * i / (n - 1)
    for xx in (-X - 0.14, X + 0.14):
        box('Dentil', (0.12, 0.16, 0.13), (xx, yy, TOP - 0.03), cream, bevel=0.02)


def glazing(name, x0, x1, z0, z1, y, cols, rows=1, frame=0.12, depth=0.16, parent=None):
    w, h = x1 - x0, z1 - z0
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    box(name + '_Glass', (w - frame, 0.03, h - frame), (cx, y, cz), glass, parent=parent)
    for i in range(cols + 1):
        box(name + '_V%d' % i, (frame, depth, h + frame), (x0 + w * i / cols, y, cz), navy, bevel=0.035, seg=3, parent=parent)
    for j in range(rows + 1):
        box(name + '_H%d' % j, (w + frame, depth, frame), (cx, y, z0 + h * j / rows), navy, bevel=0.035, seg=3, parent=parent)


glazing('WinL', -3.75, -1.5, SILL + 0.12, HEAD, FY, 2, 2)
glazing('Transom', -1.22, 1.22, 2.72, HEAD, FY, 2, 1)
for s in (-1, 1):
    box('DoorJamb', (0.14, 0.2, 2.72 - FL), (s * 1.29, FY, (2.72 + FL) / 2), navy, bevel=0.035, seg=3)

# ---------- doors, each leaf hinged at its outer edge
for s, nm in ((-1, 'Door_L'), (1, 'Door_R')):
    hinge = bpy.data.objects.new(nm, None)
    hinge.location = (s * 1.22, FY, FL)
    bpy.context.scene.collection.objects.link(hinge)
    dw, dh = 1.2, 2.34
    cx = -s * dw / 2
    box(nm + '_Glass', (dw - 0.2, 0.03, dh - 0.4), (cx, 0, dh / 2 + 0.1), glass, parent=hinge)
    for dx in (-dw / 2 + 0.07, dw / 2 - 0.07):
        box(nm + '_Stile', (0.14, 0.1, dh), (cx + dx, 0, dh / 2), navy, bevel=0.03, seg=3, parent=hinge)
    for dz, hh in ((0.17, 0.34), (dh - 0.07, 0.14)):
        box(nm + '_Rail', (dw, 0.1, hh), (cx, 0, dz), navy, bevel=0.03, seg=3, parent=hinge)
    box(nm + '_Kick', (dw - 0.3, 0.11, 0.2), (cx, 0, 0.17), gold, bevel=0.02, parent=hinge)
    hx = cx - s * (dw / 2 - 0.24)
    tube(nm + '_Handle', [(hx, -0.15, 0.62), (hx, -0.15, 1.72)], 0.045, gold).parent = hinge
    for hz in (0.72, 1.62):
        tube(nm + '_Stand', [(hx, -0.02, hz), (hx, -0.15, hz)], 0.026, gold).parent = hinge
    box(nm + '_Push', (0.2, 0.012, 0.34), (cx - s * (dw / 2 - 0.24), 0.056, 1.17), gold, bevel=0.005, parent=hinge)
    box(nm + '_Closer', (0.4, 0.09, 0.1), (cx, 0.08, dh + 0.02), steel, bevel=0.025, parent=hinge)
    for hz in (0.3, dh - 0.3):
        cyl(nm + '_Hinge', 0.035, 0.16, (0, 0, hz), steel, n=12, parent=hinge)
# a blank hanging sign on a cord inside the left door
tube('SignCord', [(-0.74, FY - 0.07, 2.25), (-0.62, FY - 0.07, 2.02), (-0.5, FY - 0.07, 2.25)], 0.008, dark)
prism('DoorSign', rrect(0.44, 0.26, 0.05, x0=-0.84, y0=1.78), 0.02, cream, loc=(0, FY - 0.075, 0), plane='XZ', bevel=0.006)
prism('DoorSignRim', rrect(0.48, 0.3, 0.06, x0=-0.86, y0=1.76), 0.016, red, loc=(0, FY - 0.07, 0), plane='XZ', bevel=0.006)

for nm in ('SignCord', 'DoorSign', 'DoorSignRim'):               # the sign swings with the left leaf
    o = bpy.data.objects[nm]
    o.parent = bpy.data.objects['Door_L']
    o.location = (o.location.x + 1.22, o.location.y - FY, o.location.z - FL)

# ---------- bay showcase
bx0, bx1 = 1.6, 3.8
bc = (bx0 + bx1) / 2
box('BayBase', (bx1 - bx0 + 0.24, 0.9, BASE), (bc, -Y - 0.36, BASE / 2), brick, bevel=0.05, uv=1.0)
box('BaySill', (bx1 - bx0 + 0.4, 1.04, 0.1), (bc, -Y - 0.36, BASE + 0.05), cream, bevel=0.045, seg=3)
box('BayRoof', (bx1 - bx0 + 0.4, 1.04, 0.2), (bc, -Y - 0.36, HEAD + 0.06), navy, bevel=0.07, seg=3)
glazing('BayFront', bx0, bx1, SILL + 0.12, HEAD - 0.06, -Y - 0.76, 2, 1)
for i, x in enumerate((bx0, bx1)):
    box('BaySide%d' % i, (0.03, 0.7, HEAD - SILL - 0.3), (x, -Y - 0.4, (HEAD + SILL) / 2), glass)
    box('BayPost%d' % i, (0.12, 0.16, HEAD - SILL - 0.06), (x, -Y - 0.06, (HEAD + SILL) / 2), navy, bevel=0.035)
for k in range(3):                                                 # stepped white display tiers, empty
    dpt = 0.66 - 0.2 * k
    box('Tier%d' % k, (bx1 - bx0 - 0.3, dpt, 0.07), (bc, -Y - 0.06 - dpt / 2, SILL + 0.34 + 0.46 * k), white, bevel=0.025, seg=3)
    box('TierBack%d' % k, (bx1 - bx0 - 0.3, 0.06, 0.46), (bc, -Y - 0.06 - dpt + 0.2 if k else -Y - 0.09, SILL + 0.57 + 0.46 * k), white, bevel=0.02) if k < 2 else None
for x in (bx0 + 0.45, bc, bx1 - 0.45):
    cyl('Spot', 0.07, 0.1, (x, -Y - 0.5, HEAD - 0.1), dark, n=14, r2=0.045)
    cyl('SpotGlow', 0.05, 0.012, (x, -Y - 0.5, HEAD - 0.155), glow, n=14)


# ---------- striped awnings with a scalloped edge
def awning(name, cx, y, z, w, reach=0.85, drop=0.5, stripes=6, face='-Y'):
    sw = w / stripes
    for i in range(stripes):
        m = red if i % 2 == 0 else white
        a = cx - w / 2 + sw * (i + 0.5)
        pts = [(0, 0.06), (0, -0.02), (reach - 0.05, -drop - 0.02), (reach - 0.05, -drop - 0.2), (reach, -drop - 0.2), (reach, -drop + 0.03)]
        o = prism(name + '_%d' % i, pts, sw + 0.002, m, plane='XZ', bevel=0.012)
        d = cyl(name + '_Scallop%d' % i, sw / 2, 0.05, (0, 0, 0), m, n=18)
        if face == '-Y':
            o.rotation_euler = (0, 0, math.radians(-90)); o.location = (a, y, z)
            d.rotation_euler = (math.radians(90), 0, 0); d.location = (a, y - reach + 0.025, z - drop - 0.2)
        else:
            o.location = (y, a, z)
            d.rotation_euler = (0, math.radians(90), 0); d.location = (y + reach - 0.025, a, z - drop - 0.2)
    for e in (-1, 1):                                              # side cheeks
        pts = [(0, 0.06), (0, -drop - 0.1), (reach, -drop - 0.2), (reach, -drop + 0.03)]
        c = prism(name + '_Cheek', pts, 0.03, red, plane='XZ', bevel=0.008)
        if face == '-Y':
            c.rotation_euler = (0, 0, math.radians(-90)); c.location = (cx + e * (w / 2), y, z)
        else:
            c.location = (y, cx + e * (w / 2), z)


awning('AwnL', -2.62, -Y - 0.02, HEAD + 0.2, 2.7)
awning('AwnBay', bc, -Y - 0.86, HEAD + 0.22, bx1 - bx0 + 0.3, 0.55, 0.32, 6)
awning('AwnDT', -1.0, X + 0.02, 2.72, 1.9, 0.7, 0.4, 5, face='+X')

# ---------- flower box under the left window
box('FlowerBox', (2.3, 0.34, 0.3), (-2.62, -Y - 0.2, SILL - 0.02), wood, bevel=0.05, seg=3)
for i in range(12):
    fx = -3.62 + i * 0.182
    sphere('FlowerLeaf', 0.13, (fx, -Y - 0.2, SILL + 0.17), green if i % 2 else leaf2, sub=1, scale=(1.1, 1, 0.7))
    sphere('Flower', 0.075, (fx + 0.03, -Y - 0.25, SILL + 0.27 + 0.03 * (i % 3)), (red, gold, white, pink)[i % 4], sub=1)

# ---------- drive-through window on the right wall
dx = X + 0.03
box('DT_Frame', (0.2, 1.7, 1.4), (dx, -1.0, 1.9), navy, bevel=0.05, seg=3)
box('DT_Glass', (0.24, 1.36, 1.06), (dx, -1.0, 1.9), glass)
box('DT_Mullion', (0.25, 0.09, 1.06), (dx, -1.0, 1.9), navy, bevel=0.02)
box('DT_Sill', (0.5, 1.9, 0.1), (dx + 0.2, -1.0, 1.16), wood, bevel=0.04, seg=3)
for y in (-1.75, -0.25):
    prism('DT_Bracket', [(0, 0), (0.36, 0), (0, -0.3)], 0.08, wood, plane='XZ', bevel=0.012).location = (dx + 0.02, y, 1.1)
cyl('DT_Bell', 0.07, 0.06, (dx + 0.3, -0.5, 1.24), gold, n=16, r2=0.02)
# the speaker post and a blank menu board for the lane
sx_, sy_ = X + 1.5, 1.5
cyl('SpeakerPost', 0.07, 1.1, (sx_, sy_, 0.55), navy, n=16)
box('SpeakerBox', (0.3, 0.42, 0.5), (sx_, sy_, 1.3), red, bevel=0.07, seg=3)
cyl('SpeakerGrille', 0.13, 0.03, (sx_ - 0.15, sy_, 1.33), dark, n=18, rot=(0, math.radians(90), 0))
mx, my = X + 1.5, -Y + 1.0
for o in (-0.42, 0.42):
    cyl('BoardPost', 0.055, 1.0, (mx, my + o, 0.5), navy, n=14)
box('BoardFrame', (0.2, 1.3, 1.3), (mx, my, 1.6), navy, bevel=0.07, seg=3)
box('BoardFace', (0.22, 1.08, 1.06), (mx, my, 1.6), mat('BoardFace', '#FFF8E8', 0.5, emit=0.7), bevel=0.03)
arches('BoardArches', 0.34, 0.06, gold, (mx, my, 2.28), rot=(0, 0, math.radians(90)))


# ---------- gooseneck wall lamps
def wall_lamp(name, p, d):
    ox, oy = d
    pts = [p] + [(p[0] + ox * (0.26 - 0.26 * math.cos(math.radians(t))), p[1] + oy * (0.26 - 0.26 * math.cos(math.radians(t))), p[2] + 0.26 * math.sin(math.radians(t))) for t in range(0, 181, 15)]
    tube(name + '_Arm', pts, 0.028, navy)
    tip = pts[-1]
    cyl(name + '_Shade', 0.24, 0.2, (tip[0], tip[1], tip[2] - 0.1), navy, n=24, r2=0.06)
    cyl(name + '_Rim', 0.25, 0.03, (tip[0], tip[1], tip[2] - 0.2), gold, n=24)
    sphere(name + '_Bulb', 0.085, (tip[0], tip[1], tip[2] - 0.2), glow, sub=2)
    sphere(name + '_Rose', 0.08, p, navy, sub=2, scale=(1, 1, 1))


wall_lamp('LampFL', (-4.0, -Y - 0.03, 2.5), (0, -1))
wall_lamp('LampFR', (4.02, -Y - 0.03, 2.5), (0, -1))
wall_lamp('LampR1', (X + 0.03, 1.6, 2.5), (1, 0))
wall_lamp('LampR2', (X + 0.03, -2.7, 2.5), (1, 0))

# ---------- big flared mansard roof, fat golden ribs, seam rings, rolled eave
RH, OVER, INSET = 2.1, 0.85, 1.75
def roof_half(s):
    k = (1 - s) ** 2.1
    return X + OVER - INSET * (1 - k), Y + OVER - INSET * (1 - k), TOP + 0.22 + RH * s


bm = bmesh.new()
N = 12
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
tube('EaveRoll', [(-hx0, -hy0, z0), (hx0, -hy0, z0), (hx0, hy0, z0), (-hx0, hy0, z0)], 0.11, gold, res=3, cyclic=True)
box('Soffit', (2 * hx0 - 0.1, 2 * hy0 - 0.1, 0.1), (0, 0, z0 - 0.06), red)
hxT, hyT, zT = roof_half(1)
box('RoofDeck', (2 * hxT - 0.1, 2 * hyT - 0.1, 0.08), (0, 0, zT + 0.02), dark)
tube('TopRoll', [(-hxT, -hyT, zT), (hxT, -hyT, zT), (hxT, hyT, zT), (-hxT, hyT, zT)], 0.1, gold, res=3, cyclic=True)
for s in (0.3, 0.62):                                              # horizontal seam rings
    hx, hy, z = roof_half(s)
    tube('Seam', [(-hx, -hy, z), (hx, -hy, z), (hx, hy, z), (-hx, hy, z)], 0.03, mat('RoofSeam', '#B5281A', 0.5), res=2, cyclic=True)


def rib(name, fx, fy, side):
    pts = []
    for i in range(N + 1):
        hx, hy, z = roof_half(i / N)
        pts.append({'F': (fx * hx, -hy, z), 'B': (fx * hx, hy, z), 'L': (-hx, fy * hy, z), 'R': (hx, fy * hy, z)}[side])
    tube(name, pts, 0.085, gold, res=3)


for k in range(9):
    f = k / 4 - 1
    rib('RibF%d' % k, f, 0, 'F'); rib('RibB%d' % k, f, 0, 'B')
for k in range(1, 6):
    f = k / 3 - 1
    rib('RibL%d' % k, 0, f, 'L'); rib('RibR%d' % k, 0, f, 'R')

# a string of coloured bulbs under the front and right eaves
def bulb_string(p0, p1, n=14, sag=0.16):
    pts = []
    for i in range(n * 4 + 1):
        t = i / (n * 4)
        seg = (t * 4) % 1
        pts.append((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] - sag * 4 * seg * (1 - seg)))
    tube('BulbWire', pts, 0.012, dark, res=1)
    for i in range(n):
        q = pts[i * 4 + 2]
        sphere('Bulb', 0.075, (q[0], q[1], q[2] - 0.09), bulbs[i % 3], sub=1, scale=(1, 1, 1.25))
        cyl('BulbCap', 0.035, 0.05, (q[0], q[1], q[2] - 0.015), dark, n=8)


bulb_string((-hx0 + 0.3, -hy0 + 0.12, z0 - 0.16), (hx0 - 0.3, -hy0 + 0.12, z0 - 0.16), 18)
bulb_string((hx0 - 0.12, -hy0 + 0.3, z0 - 0.16), (hx0 - 0.12, hy0 - 0.3, z0 - 0.16), 14)

# ---------- the arches: an oversized pair on the roof, another on the roadside pylon, a small blade sign by the door
arches('RoofArches', 2.7, 0.42, gold, (0, -hyT + 0.3, zT + 0.42))
box('ArchBase', (3.5, 0.7, 0.42), (0, -hyT + 0.3, zT + 0.22), navy, bevel=0.1, seg=3)
for i in range(7):                                                 # marquee bulbs along the base
    sphere('BaseBulb', 0.07, (-1.5 + i * 0.5, -hyT - 0.07, zT + 0.22), bulbs[0], sub=1)
px, py = -X - 1.7, -Y + 0.3
cyl('PylonPole', 0.2, 6.0, (px, py, 3.0), navy, n=24)
cyl('PylonFoot', 0.42, 0.4, (px, py, 0.2), navy, n=24, bevel=0.08)
cyl('PylonCollar', 0.27, 0.18, (px, py, 5.4), gold, n=24, bevel=0.04)
box('PylonBar', (2.5, 0.5, 0.4), (px, py, 6.1), navy, bevel=0.1, seg=3)
arches('PylonArches', 2.0, 0.4, gold, (px, py, 6.3))
tube('BladeArm', [(X - 0.3, -Y - 0.02, 2.2), (X - 0.3, -Y - 0.55, 2.2)], 0.03, navy)
box('BladePlate', (0.07, 0.62, 0.62), (X - 0.3, -Y - 0.42, 1.82), red, bevel=0.03, seg=3)
for s in (-1, 1):
    arches('BladeArches', 0.36, 0.03, gold, (X - 0.3 + s * 0.045, -Y - 0.42, 1.63), rot=(0, 0, math.radians(90)))


# ---------- roof plant
def ac_unit(name, p, s=(1.3, 0.95, 0.66)):
    box(name, s, (p[0], p[1], p[2] + s[2] / 2 + 0.1), mat('ACGrey', '#C4BFB2', 0.6), bevel=0.09, seg=3)
    for i in range(5):
        box(name + '_Louvre%d' % i, (s[0] * 0.56, 0.05, 0.05), (p[0] - s[0] * 0.14, p[1] - s[1] / 2 - 0.005, p[2] + 0.25 + i * 0.085), dark, bevel=0.012)
    cyl(name + '_FanRing', 0.34, 0.07, (p[0], p[1], p[2] + s[2] + 0.12), dark, n=24, bevel=0.02)
    for a in range(4):
        b = box(name + '_Blade%d' % a, (0.3, 0.09, 0.012), (p[0], p[1], p[2] + s[2] + 0.17), steel)
        b.rotation_euler = (0.25, 0, math.radians(90 * a + 20))
    for dx_ in (-s[0] / 2 + 0.14, s[0] / 2 - 0.14):
        box(name + '_Foot', (0.14, s[1], 0.1), (p[0] + dx_, p[1], p[2] + 0.05), dark, bevel=0.02)


ac_unit('AC1', (-1.5, 0.7, zT + 0.06))
ac_unit('AC2', (1.5, 1.0, zT + 0.06), (1.1, 0.85, 0.6))
for i, (x, y, h) in enumerate(((2.0, -0.4, 0.8), (-0.2, 1.4, 0.55))):
    cyl('Vent%d' % i, 0.17, h, (x, y, zT + 0.06 + h / 2), steel, n=18)
    cyl('VentCap%d' % i, 0.3, 0.16, (x, y, zT + 0.14 + h), steel, n=18, r2=0.06)
    cyl('VentBand%d' % i, 0.19, 0.06, (x, y, zT + 0.12), steel, n=18)
# satellite dish, aerial and a pennant
sphere('Dish', 0.42, (-2.3, -0.5, zT + 0.75), white, sub=2, scale=(1, 0.28, 1)).rotation_euler = (math.radians(-35), 0, math.radians(25))
tube('DishArm', [(-2.3, -0.5, zT + 0.06), (-2.3, -0.42, zT + 0.7)], 0.03, steel)
tube('DishFeed', [(-2.3, -0.5, zT + 0.75), (-2.42, -0.86, zT + 1.0)], 0.014, steel)
tube('Aerial', [(2.3, 1.3, zT + 0.06), (2.3, 1.3, zT + 1.9)], 0.02, steel)
for k, hz in enumerate((1.2, 1.5, 1.8)):
    tube('AerialBar%d' % k, [(2.3 - 0.3 + k * 0.07, 1.3, zT + hz), (2.3 + 0.3 - k * 0.07, 1.3, zT + hz)], 0.012, steel)
tube('FlagPole', [(hxT - 0.25, hyT - 0.25, zT), (hxT - 0.25, hyT - 0.25, zT + 2.3)], 0.03, steel)
sphere('FlagBall', 0.07, (hxT - 0.25, hyT - 0.25, zT + 2.33), gold, sub=2)
prism('Flag', [(0, 0), (0.75, 0.2), (0, 0.44)], 0.02, red, plane='XZ').location = (hxT - 0.22, hyT - 0.25, zT + 1.8)
# a service ladder up the back wall
for s in (-0.25, 0.25):
    tube('LadderRail', [(-2.6 + s, Y + 0.22, 0.2), (-2.6 + s, Y + 0.22, TOP + 0.4)], 0.025, steel)
for k in range(11):
    tube('LadderRung%d' % k, [(-2.85, Y + 0.22, 0.45 + k * 0.3), (-2.35, Y + 0.22, 0.45 + k * 0.3)], 0.018, steel)

# ---------- downpipes with hoppers
for i, (x, y) in enumerate(((X + 0.12, Y - 0.6), (-X - 0.12, Y - 0.6))):
    s = 1 if x > 0 else -1
    tube('Downpipe%d' % i, [(x + s * 0.6, y, z0 - 0.15), (x + s * 0.6, y, z0 - 0.4), (x, y, z0 - 0.8), (x, y, 0.36), (x + s * 0.26, y, 0.14)], 0.065, steel)
    box('Hopper%d' % i, (0.26, 0.26, 0.22), (x, y, z0 - 0.86), steel, bevel=0.05)
    for z in (1.1, 2.2):
        box('PipeClamp%d' % i, (0.2, 0.2, 0.06), (x, y, z), steel, bevel=0.015)

# ---------- entrance: rounded steps, striped mat, rails, lantern posts
box('Step1', (3.6, 1.7, 0.18), (0, -Y - 0.85, 0.09), concrete, bevel=0.06, seg=3)
box('Step2', (3.1, 1.25, 0.18), (0, -Y - 0.62, 0.27), concrete, bevel=0.06, seg=3)
box('DoorMat', (1.8, 0.8, 0.04), (0, -Y - 0.5, 0.375), red, bevel=0.018)
for i in range(4):
    box('MatStripe', (0.07, 0.72, 0.045), (-0.6 + i * 0.4, -Y - 0.5, 0.376), gold)
for s in (-1, 1):
    tube('Handrail', [(s * 1.72, -Y - 1.6, 0.02), (s * 1.72, -Y - 1.6, 0.98), (s * 1.72, -Y - 0.2, 1.34), (s * 1.72, -Y - 0.2, 0.37)], 0.04, steel)
    sphere('RailKnob', 0.07, (s * 1.72, -Y - 1.6, 1.0), gold, sub=2)
    cyl('LanternPost', 0.055, 1.5, (s * 2.15, -Y - 1.65, 0.75), navy, n=14)
    cyl('LanternBase', 0.14, 0.1, (s * 2.15, -Y - 1.65, 0.05), navy, n=16, bevel=0.03)
    box('LanternCage', (0.26, 0.26, 0.34), (s * 2.15, -Y - 1.65, 1.66), navy, bevel=0.06, seg=3)
    box('LanternGlow', (0.2, 0.28, 0.22), (s * 2.15, -Y - 1.65, 1.66), glow, bevel=0.03)
    box('LanternGlow2', (0.28, 0.2, 0.22), (s * 2.15, -Y - 1.65, 1.66), glow, bevel=0.03)
    cyl('LanternCap', 0.2, 0.14, (s * 2.15, -Y - 1.65, 1.9), navy, n=4, r2=0.02)

# ---------- street furniture
# a litter bin, round and chunky
cyl('Bin', 0.24, 0.72, (2.75, -Y - 1.5, 0.36), red, n=24, bevel=0.05)
cyl('BinLid', 0.27, 0.12, (2.75, -Y - 1.5, 0.78), navy, n=24, bevel=0.04)
box('BinSlot', (0.26, 0.04, 0.09), (2.75, -Y - 1.74, 0.6), dark, bevel=0.01)
# two planters with round shrubs and a few flowers
for i, x in enumerate((-4.0, 4.05)):
    cyl('Planter%d' % i, 0.36, 0.56, (x, -Y - 0.75, 0.28), red, n=24, r2=0.3, bevel=0.04)
    cyl('PlanterRim%d' % i, 0.39, 0.09, (x, -Y - 0.75, 0.58), gold, n=24, bevel=0.03)
    sphere('Shrub%d' % i, 0.46, (x, -Y - 0.75, 1.0), green, sub=2, scale=(1, 1, 0.95))
    for k in range(5):
        a = k * 1.256
        sphere('ShrubBud', 0.1, (x + 0.36 * math.cos(a), -Y - 0.75 + 0.36 * math.sin(a), 0.98 + 0.12 * math.sin(a * 2)), leaf2, sub=1)
# a bench
bx_, by_ = -2.6, -Y - 1.25
for k in range(3):
    box('BenchSlat%d' % k, (1.7, 0.13, 0.05), (bx_, by_ - 0.16 + k * 0.16, 0.48), wood, bevel=0.018)
for k in range(2):
    box('BenchBack%d' % k, (1.7, 0.05, 0.13), (bx_, by_ + 0.24, 0.7 + k * 0.18), wood, bevel=0.018)
for s in (-0.7, 0.7):
    tube('BenchLeg', [(bx_ + s, by_ - 0.2, 0.0), (bx_ + s, by_ - 0.2, 0.45), (bx_ + s, by_ + 0.22, 0.45), (bx_ + s, by_ + 0.26, 0.95)], 0.03, navy)
    tube('BenchLeg2', [(bx_ + s, by_ + 0.22, 0.45), (bx_ + s, by_ + 0.22, 0.0)], 0.03, navy)
# an A-frame board, left blank
ax_, ay_ = 1.1, -Y - 2.6
for s in (-1, 1):
    b = box('AFrame', (0.7, 0.05, 1.0), (ax_, ay_ + s * 0.14, 0.5), red, bevel=0.02)
    b.rotation_euler = (math.radians(-s * 14), 0, 0)
    f = box('AFrameFace', (0.56, 0.055, 0.78), (ax_, ay_ + s * 0.145, 0.52), cream, bevel=0.01)
    f.rotation_euler = (math.radians(-s * 14), 0, 0)
# a fire hydrant
hx_, hy_ = -X - 0.6, -Y - 1.4
cyl('Hydrant', 0.15, 0.5, (hx_, hy_, 0.25), red, n=18, bevel=0.03)
sphere('HydrantTop', 0.16, (hx_, hy_, 0.52), red, sub=2, scale=(1, 1, 0.8))
cyl('HydrantNut', 0.05, 0.08, (hx_, hy_, 0.68), gold, n=6)
cyl('HydrantBase', 0.2, 0.07, (hx_, hy_, 0.035), red, n=18, bevel=0.02)
for s in (-1, 1):
    cyl('HydrantCap', 0.07, 0.1, (hx_ + s * 0.17, hy_, 0.34), gold, n=12, rot=(0, math.radians(90), 0))
# bollards along the lane
for k in range(3):
    cyl('Bollard%d' % k, 0.09, 0.8, (X + 0.75, -2.6 + k * 1.6, 0.4), gold, n=16)
    sphere('BollardTop%d' % k, 0.09, (X + 0.75, -2.6 + k * 1.6, 0.8), gold, sub=2)
    cyl('BollardBand%d' % k, 0.095, 0.1, (X + 0.75, -2.6 + k * 1.6, 0.6), dark, n=16)

helpers, cam = lib.studio(70)
tris = lib.export(os.path.join(out, 'A1_storefront_v2.glb'), helpers)
print('TRIS', tris, 'OBJECTS', len(bpy.data.objects) - len(helpers))
lib.shot(cam, os.path.join(out, 'A1v2_view1.jpg'), (-17, -25, 10), (-1.2, -0.6, 4.4), 50)
lib.shot(cam, os.path.join(out, 'A1v2_view2.jpg'), (20, -21, 8.5), (-0.4, -0.4, 4.2), 50)
lib.shot(cam, os.path.join(out, 'A1v2_view3.jpg'), (0.4, -11.5, 2.0), (0.4, -4, 2.3), 40)
print('RENDERED')
