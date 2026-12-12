"""Batch 1 of the Diner models, cartoon pass: A2 street pad, A4 interior shell, B1 booth, B2 table, B3 pendant lamp,
C2 tray, C3 tray liner.

    blender -b --factory-startup -P batch1.py -- <out_dir> <A2|A4|B1|B2|B3|C2|C3>
"""
import sys, os, math
from types import SimpleNamespace as NS
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import lib
from lib import box, cyl, sphere, prism, tube, arches, mat, rrect, finish, lathe, loft, frame, arc

out, which = sys.argv[sys.argv.index('--') + 1:][:2]
PI = math.pi


def P():
    return NS(
        red=mat('Red', '#E4301F', 0.42), gold=mat('Gold', '#FFC72C', 0.32), cream=mat('Cream', '#FFF1D6', 0.7),
        navy=mat('Navy', '#1B2B52', 0.4), navy2=mat('Navy2', '#2C4380', 0.45), steel=mat('Steel', '#B4B2AB', 0.35, 1.0),
        wood=mat('Wood', '#C07A3C', 0.6), wood2=mat('Wood2', '#9A5B2A', 0.6), white=mat('White', '#FFFFFF', 0.5),
        dark=mat('Dark', '#2B2E34', 0.7), glow=mat('Glow', '#FFE2A6', 0.4, emit=3.5), green=mat('Leaf', '#4C8A36', 0.75),
        leaf2=mat('Leaf2', '#6FA843', 0.75), concrete=mat('Concrete', '#B9B4AA', 0.9), glass=mat('Glass', '#7FB4D6', 0.06, alpha=0.36),
        piping=mat('Piping', '#FFE9C4', 0.6))


def empty(name, loc=(0, 0, 0), rz=0.0, parent=None):
    e = bpy.data.objects.new(name, None)
    e.location, e.rotation_euler = loc, (0, 0, rz)
    bpy.context.scene.collection.objects.link(e)
    e.parent = parent
    return e


def bez(p0, p1, p2, p3, n=12):
    out_ = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out_.append(tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3)))
    return out_


# ------------------------------------------------------------------------------------------------ A2 · street pad
def street():
    c = P()
    asphalt = mat('Asphalt', '#3B3E47', 0.9)
    line = mat('RoadWhite', '#F4F1E8', 0.7)
    kerb = mat('Kerb', '#D9D3C7', 0.85)
    pav = mat('Pavers', '#FFFFFF', 0.85, image=lib.tile_image('pavers', (0.82, 0.80, 0.76), (0.75, 0.73, 0.69), n=4, grout=(0.6, 0.58, 0.55), gw=3, jitter=0.04))
    soil = mat('Soil', '#6B4A2E', 0.9)
    orange = mat('Orange', '#FF7A1A', 0.5)
    X0, X1, Y0, Y1 = -9.5, 10.5, -12.5, 6.5
    ZR = -0.16                                                    # road surface; the pavement is at z = 0
    pad = rrect(X1 - X0, Y1 - Y0, 1.6, n=10, x0=X0, y0=Y0)
    prism('Plinth', pad, 0.45, c.navy, loc=(0, 0, -0.625), plane='XY', bevel=0.06)
    prism('PlinthBand', rrect(X1 - X0 + 0.1, Y1 - Y0 + 0.1, 1.65, n=10, x0=X0 - 0.05, y0=Y0 - 0.05), 0.07, c.gold, loc=(0, 0, -0.41), plane='XY', bevel=0.02)
    prism('Road', pad, 0.24, asphalt, loc=(0, 0, ZR - 0.12), plane='XY', bevel=0.03)

    def walk(off):
        ys, xs, r = -7.2 - off, 6.4 + off, 1.6 + off
        pts = [(X0, ys)]
        pts += [(4.8 + r * math.cos(math.radians(a)), -5.6 + r * math.sin(math.radians(a))) for a in range(270, 361, 9)]
        pts += [(xs, Y1)]
        pts += [(X0 + 1.6 + 1.6 * math.cos(math.radians(a)), Y1 - 1.6 + 1.6 * math.sin(math.radians(a))) for a in range(90, 181, 9)]
        return pts

    prism('Kerb', walk(0.22), 0.25, kerb, loc=(0, 0, -0.155), plane='XY', bevel=0.03)
    prism('Sidewalk', walk(0), 0.2, pav, loc=(0, 0, -0.1), plane='XY', bevel=0.02, uv=1 / 3.2)

    def mark(name, sx, sy, x, y, m=line):
        return box(name, (sx, sy, 0.012), (x, y, ZR + 0.004), m)

    for i in range(5):                                            # zebra crossing in front of the door
        mark('Zebra%d' % i, 3.4, 0.55, 0, -8.1 - i * 0.95)
    for x in (-8.0, -6.0, -4.0, 4.0, 6.0, 8.0):                    # dashed centre line
        mark('Dash', 1.2, 0.14, x, -10.0, c.gold)
    mark('StopL', 0.3, 2.3, -2.3, -11.2)
    mark('StopR', 0.3, 2.3, 2.3, -8.75)
    for y in (2.2, -3.2):                                          # arrows down the drive-through lane
        prism('LaneArrow', [(-0.13, 0.9), (-0.13, 0), (-0.4, 0), (0, -0.7), (0.4, 0), (0.13, 0), (0.13, 0.9)], 0.012, line, loc=(8.5, y, ZR + 0.004), plane='XY')
    mark('LaneEdge', 0.12, 11.0, 10.1, 0.4)
    # tactile strip with domes along the kerb at the crossing
    box('Tactile', (3.8, 0.42, 0.014), (0, -6.92, 0.005), c.gold, bevel=0.004)
    for i in range(14):
        for j in range(2):
            sphere('TactileDome', 0.05, (-1.69 + i * 0.26, -7.02 + j * 0.2, 0.012), c.gold, sub=1, scale=(1, 1, 0.45))
    # a drain grate in the gutter and a manhole in the road
    box('Drain', (0.8, 0.34, 0.03), (-3.6, -7.62, ZR + 0.004), c.dark, bevel=0.008)
    for i in range(6):
        box('DrainBar', (0.05, 0.26, 0.012), (-3.9 + i * 0.12, -7.62, ZR + 0.02), c.steel)
    cyl('Manhole', 0.46, 0.03, (5.2, -10.9, ZR + 0.008), c.steel, n=28, bevel=0.008)
    cyl('ManholeLid', 0.38, 0.03, (5.2, -10.9, ZR + 0.016), c.dark, n=28, bevel=0.008)
    for a in range(4):
        box('ManholeRib', (0.62, 0.05, 0.01), (5.2, -10.9, ZR + 0.034), c.steel, rot=(0, 0, a * PI / 4))
    # a street tree in a square pit
    tx, ty = -7.7, 2.4
    frame('TreePit', rrect(1.5, 1.5, 0.12, x0=tx - 0.75, y0=ty - 0.75), rrect(1.14, 1.14, 0.06, x0=tx - 0.57, y0=ty - 0.57), 0.06, c.navy, plane='XY', loc=(0, 0, 0.02))
    box('TreeSoil', (1.16, 1.16, 0.04), (tx, ty, 0.01), soil)
    cyl('Trunk', 0.19, 1.9, (tx, ty, 0.95), c.wood2, n=14, r2=0.12)
    for (dx, dy, dz, r) in ((0, 0, 2.7, 1.15), (0.75, 0.2, 2.3, 0.75), (-0.7, -0.3, 2.35, 0.8), (0.1, 0.55, 3.35, 0.7), (-0.2, -0.6, 3.1, 0.6)):
        sphere('Canopy', r, (tx + dx, ty + dy, dz), c.green if r > 0.72 else c.leaf2, sub=2)
    # a clipped hedge along the back
    for i in range(6):
        box('Hedge%d' % i, (1.75, 0.75, 0.8), (-4.6 + i * 1.78, 5.85, 0.4), c.green if i % 2 else c.leaf2, bevel=0.3, seg=3)
    # bike hoops
    for i in range(3):
        y = -1.9 + i * 0.85
        tube('BikeHoop%d' % i, [(-8.3, y - 0.32, 0)] + arc((-8.3, y, 0.6), 0.32, 180, 0, 10, 'YZ') + [(-8.3, y + 0.32, 0)], 0.035, c.steel)
    # a twin-globe street lamp
    lx, ly = -8.7, -6.3
    cyl('LampFoot', 0.2, 0.5, (lx, ly, 0.25), c.navy, n=18, r2=0.12, bevel=0.03)
    cyl('LampPost', 0.075, 3.6, (lx, ly, 2.0), c.navy, n=16)
    cyl('LampCollar', 0.11, 0.12, (lx, ly, 2.6), c.gold, n=16, bevel=0.03)
    tube('LampArm', [(lx - 0.6, ly, 3.75), (lx - 0.6, ly, 3.55), (lx - 0.3, ly, 3.45), (lx + 0.3, ly, 3.45), (lx + 0.6, ly, 3.55), (lx + 0.6, ly, 3.75)], 0.04, c.navy)
    sphere('LampFinial', 0.1, (lx, ly, 3.86), c.gold, sub=2)
    for s in (-1, 1):
        cyl('LampCup', 0.12, 0.08, (lx + s * 0.6, ly, 3.79), c.gold, n=16, r2=0.16)
        sphere('LampGlobe', 0.24, (lx + s * 0.6, ly, 4.04), c.glow, sub=2)
    # traffic cones at the lane exit
    for (x, y) in ((9.6, -6.4), (7.3, -6.7)):
        box('ConeFoot', (0.44, 0.44, 0.04), (x, y, ZR + 0.02), orange, bevel=0.015)
        lathe('Cone', [(0.17, ZR + 0.04), (0.035, ZR + 0.58), (0, ZR + 0.6)], orange, n=16, loc=(x, y, 0))
        lathe('ConeBand', [(0.118, ZR + 0.24), (0.092, ZR + 0.34)], c.white, n=16, caps=False, loc=(x, y, 0))
    # a square post box by the bench side
    box('PostBox', (0.5, 0.42, 1.0), (-8.4, -4.4, 0.6), c.red, bevel=0.1, seg=3)
    box('PostBoxFoot', (0.4, 0.34, 0.12), (-8.4, -4.4, 0.06), c.navy, bevel=0.02)
    box('PostBoxSlot', (0.3, 0.02, 0.05), (-8.4, -4.615, 0.88), c.dark)
    box('PostBoxPlate', (0.26, 0.02, 0.2), (-8.4, -4.615, 0.55), c.cream, bevel=0.006)


# ------------------------------------------------------------------------------------------------ A4 · interior shell
def shell():
    c = P()
    x0, x1, y0, y1, zf, zc = -3.96, 3.96, -3.0, 3.06, 0.38, 3.1
    T, zw = 0.12, 1.2
    L_x, L_y = x1 - x0, y1 - y0
    checker = mat('Checker', '#FFFFFF', 0.45, image=lib.tile_image('checker', (0.86, 0.2, 0.13), (1.0, 0.94, 0.82), n=2, grout=(0.78, 0.7, 0.6), gw=2, jitter=0.03))
    box('Floor', (L_x, L_y, 0.04), ((x0 + x1) / 2, (y0 + y1) / 2, zf - 0.02), checker, uv=1.0)
    box('FloorSlab', (L_x + 0.02, L_y + 0.02, 0.12), ((x0 + x1) / 2, (y0 + y1) / 2, zf - 0.1), c.navy, bevel=0.02)
    box('FloorNose', (L_x, 0.07, 0.05), (0, y0 - 0.01, zf - 0.02), c.gold, bevel=0.015)

    def wall(tag, origin, ang, L, opening=None):
        """Local frame: x runs along the wall, the room is on the -y side, the liner fills y in [0, T]."""
        e = empty(tag, (origin[0], origin[1], 0), ang)
        spans = [(0, L, zw, zc)]
        rails = [(0, L)]
        if opening:
            a, b, za, zb = opening
            spans = [(0, a, zw, zc), (b, L, zw, zc), (a, b, zb, zc)]
            rails = [(0, a), (b, L)]
        for k, (a, b, za, zb) in enumerate(spans):
            box('%sUpper%d' % (tag, k), (b - a, T, zb - za), ((a + b) / 2, T / 2, (za + zb) / 2), c.cream, parent=e)
        box(tag + 'Wainscot', (L, T, zw - zf), (L / 2, T / 2, (zw + zf) / 2), c.red, parent=e)
        n = round(L / 0.66)
        pw = L / n
        for i in range(n):
            box('%sPanel%d' % (tag, i), (pw - 0.12, 0.04, 0.5), (pw * (i + 0.5), -0.012, 0.87), c.red, bevel=0.018, parent=e)
        for k, (a, b) in enumerate(rails):
            box('%sRail%d' % (tag, k), (b - a, 0.07, 0.07), ((a + b) / 2, -0.02, zw + 0.035), c.gold, bevel=0.02, parent=e)
        box(tag + 'Skirting', (L, 0.05, 0.16), (L / 2, -0.02, zf + 0.08), c.navy, bevel=0.012, parent=e)
        box(tag + 'Crown', (L, 0.12, 0.16), (L / 2, -0.05, zc - 0.08), c.navy, bevel=0.035, seg=3, parent=e)
        return e

    back = wall('WallBack', (x0, y1 - T), 0, L_x)
    left = wall('WallLeft', (x0 + T, y0), PI / 2, L_y)
    da, db, dza, dzb = y1 + 0.15, y1 + 1.85, 1.2, 2.6              # the drive-through window, in the right wall's frame
    right = wall('WallRight', (x1 - T, y1), -PI / 2, L_y, (da, db, dza, dzb))

    # right wall: trim round the drive-through opening, a hand-over shelf, a fire extinguisher
    for x in (da - 0.05, db + 0.05):
        box('PassJamb', (0.1, T + 0.06, dzb - dza + 0.1), (x, T / 2 - 0.03, (dza + dzb) / 2 + 0.05), c.navy, bevel=0.025, parent=right)
    box('PassHead', (db - da + 0.2, T + 0.06, 0.1), ((da + db) / 2, T / 2 - 0.03, dzb + 0.05), c.navy, bevel=0.025, parent=right)
    box('PassShelf', (db - da + 0.24, 0.34, 0.06), ((da + db) / 2, -0.08, dza + 0.03), c.wood, bevel=0.022, seg=3, parent=right)
    for x in (da + 0.1, db - 0.1):
        prism('PassBracket', [(0, 0), (0.24, 0), (0, -0.22)], 0.05, c.wood2, loc=(x, -0.02, dza), plane='XZ', bevel=0.008, rot=(0, 0, -PI / 2), parent=right)
    ex = 1.0
    box('ExtBracket', (0.2, 0.02, 0.34), (ex, -0.01, 1.62), c.steel, bevel=0.006, parent=right)
    cyl('Extinguisher', 0.08, 0.44, (ex, -0.1, 1.6), c.red, n=18, bevel=0.025, parent=right)
    cyl('ExtNeck', 0.03, 0.08, (ex, -0.1, 1.86), c.dark, n=12, parent=right)
    box('ExtHandle', (0.14, 0.03, 0.02), (ex + 0.03, -0.1, 1.91), c.gold, bevel=0.006, parent=right)
    tube('ExtHose', [(ex, -0.1, 1.86), (ex + 0.11, -0.1, 1.8), (ex + 0.11, -0.1, 1.5)], 0.012, c.dark, parent=right)
    box('ExtLabel', (0.1, 0.006, 0.12), (ex, -0.181, 1.62), c.cream, bevel=0.002, parent=right)

    # left wall: the arches between two sconces
    arches('WallArches', 1.15, 0.07, c.gold, (L_y / 2, -0.035, 1.6), parent=left)
    for x in (L_y / 2 - 1.55, L_y / 2 + 1.55):
        cyl('SconcePlate', 0.075, 0.03, (x, -0.015, 2.0), c.gold, n=16, rot=(PI / 2, 0, 0), parent=left)
        tube('SconceArm', [(x, -0.02, 2.0), (x, -0.16, 1.98), (x, -0.16, 2.03)], 0.016, c.gold, parent=left)
        lathe('SconceCup', [(0.0, 2.02), (0.07, 2.035), (0.115, 2.1), (0.125, 2.15)], c.gold, n=18, caps=False, loc=(x, -0.16, 0), parent=left)
        sphere('SconceGlow', 0.085, (x, -0.16, 2.14), c.glow, sub=2, parent=left)

    # back wall: a staff door with a porthole, two vent grilles
    dx = 6.45
    for x in (dx - 0.05, dx + 1.05):
        box('DoorJamb', (0.1, 0.09, 2.3), (x, -0.025, zf + 1.15), c.navy, bevel=0.025, parent=back)
    box('DoorHead', (1.2, 0.09, 0.1), (dx + 0.5, -0.025, zf + 2.25), c.navy, bevel=0.025, parent=back)
    hinge = empty('StaffDoor', (dx, -0.04, zf), parent=back)
    box('StaffDoorLeaf', (1.0, 0.05, 2.2), (0.5, 0, 1.1), c.wood, bevel=0.015, parent=hinge)
    box('StaffDoorPanel', (0.72, 0.02, 0.72), (0.5, -0.03, 0.62), c.wood2, bevel=0.03, seg=3, parent=hinge)
    cyl('StaffDoorRing', 0.23, 0.075, (0.5, -0.005, 1.6), c.steel, n=28, rot=(PI / 2, 0, 0), bevel=0.012, parent=hinge)
    cyl('StaffDoorGlass', 0.175, 0.08, (0.5, -0.005, 1.6), c.glass, n=28, rot=(PI / 2, 0, 0), parent=hinge)
    box('StaffDoorPush', (0.12, 0.012, 0.42), (0.86, -0.03, 1.12), c.gold, bevel=0.005, parent=hinge)
    box('StaffDoorKick', (0.9, 0.012, 0.22), (0.5, -0.03, 0.14), c.steel, bevel=0.005, parent=hinge)
    for hz in (0.25, 1.95):
        cyl('StaffDoorHinge', 0.025, 0.14, (0.0, -0.03, hz), c.steel, n=10, parent=hinge)
    for x in (1.5, 4.4):
        box('Vent', (0.84, 0.05, 0.36), (x, -0.02, 2.62), c.navy, bevel=0.03, seg=3, parent=back)
        for k in range(5):
            box('VentSlat', (0.7, 0.03, 0.028), (x, -0.045, 2.5 + k * 0.06), c.cream, bevel=0.008, parent=back)

    # a door mat inside the entrance
    box('Mat', (1.7, 0.85, 0.025), (0, y0 + 0.6, zf + 0.0125), c.navy, bevel=0.01)
    arches('MatArches', 0.44, 0.006, c.gold, (0, y0 + 0.38, zf + 0.027), rot=(-PI / 2, 0, 0), n=24)

    # ceiling, kept under the name Ceil* so a cutaway view can drop it
    box('Ceil', (L_x, L_y, 0.06), ((x0 + x1) / 2, (y0 + y1) / 2, zc + 0.022), c.navy)
    for k, y in enumerate((-1.5, 0.03, 1.56)):
        box('CeilBeam%d' % k, (L_x, 0.2, 0.12), (0, y, zc - 0.06), c.cream, bevel=0.03)
    for x in (-2.7, -0.9, 0.9, 2.7):
        for y in (-0.73, 0.8):
            if abs(x) < 1 and y > 0:
                continue                                           # the fan hangs here
            cyl('CeilLightRing', 0.17, 0.03, (x, y, zc - 0.015), c.gold, n=20, bevel=0.008)
            cyl('CeilLight', 0.125, 0.012, (x, y, zc - 0.034), c.glow, n=20)
    fx, fy = 0.0, 0.8
    cyl('CeilFanCanopy', 0.1, 0.07, (fx, fy, zc - 0.035), c.navy, n=20, r2=0.045)
    tube('CeilFanRod', [(fx, fy, zc), (fx, fy, zc - 0.34)], 0.02, c.navy)
    rotor = empty('CeilFanRotor', (fx, fy, zc - 0.38))
    cyl('CeilFanHub', 0.12, 0.1, (0, 0, 0), c.navy, n=20, bevel=0.03, parent=rotor)
    cyl('CeilFanBand', 0.125, 0.025, (0, 0, 0), c.gold, n=20, parent=rotor)
    for k in range(4):
        a = k * PI / 2 + 0.3
        box('CeilFanIron', (0.2, 0.05, 0.012), (0.18 * math.cos(a), 0.18 * math.sin(a), -0.01), c.gold, rot=(0, 0, a), parent=rotor)
        box('CeilFanBlade', (0.56, 0.16, 0.016), (0.52 * math.cos(a), 0.52 * math.sin(a), -0.01), c.wood, bevel=0.006, rot=(0.14, 0, a), parent=rotor)
    sphere('CeilFanLight', 0.085, (0, 0, -0.08), c.glow, sub=2, parent=rotor)
    return [o for o in bpy.data.objects if o.name.startswith('Ceil')]


# ------------------------------------------------------------------------------------------------ B1 · booth seat
def booth():
    c = P()
    BW = 1.36
    box('Kick', (BW - 0.04, 0.6, 0.04), (0, 0.02, 0.02), c.steel, bevel=0.01)
    box('Plinth', (BW - 0.08, 0.56, 0.13), (0, 0.02, 0.105), c.navy, bevel=0.02)
    box('SeatBase', (BW - 0.06, 0.64, 0.1), (0, 0, 0.215), c.red, bevel=0.03)
    for s in (-1, 1):
        box('Cushion', (BW / 2 - 0.05, 0.58, 0.2), (s * (BW / 4 - 0.012), -0.04, 0.36), c.red, bevel=0.085, seg=4)
    tube('SeatPiping', [(-0.645, 0.24, 0.268), (-0.645, -0.322, 0.268), (0.645, -0.322, 0.268), (0.645, 0.24, 0.268)], 0.013, c.piping)

    def crown(x):
        return 1.08 + 0.2 * max(math.sin(PI * (x + BW / 2) / BW), 0) ** 0.8

    xs = [BW / 2 - BW * i / 24 for i in range(25)]
    prism('BackBoard', [(-BW / 2, 0.14), (BW / 2, 0.14)] + [(x, crown(x)) for x in xs], 0.07, c.wood, loc=(0, 0.33, 0), plane='XZ', bevel=0.012)
    cw = (BW - 0.1) / 7
    for i in range(7):
        x = -BW / 2 + 0.05 + cw * (i + 0.5)
        top = crown(x) - 0.07
        box('Channel%d' % i, (cw - 0.004, 0.16, top - 0.42), (x, 0.215, (top + 0.42) / 2), c.red, bevel=0.07, seg=4)
        if i:
            for z in (0.7, 0.93):
                sphere('Button', 0.016, (x - cw / 2, 0.15, z), c.gold, sub=1, scale=(1, 0.6, 1))
    tube('TopPiping', [(x * 0.96, 0.292, crown(x * 0.96) - 0.012) for x in xs], 0.017, c.piping)
    tube('BackPiping', [(-0.63, 0.14, 0.468), (0.63, 0.14, 0.468)], 0.013, c.piping)
    box('BackRail', (BW - 0.14, 0.02, 0.07), (0, 0.372, 0.62), c.navy, bevel=0.008)
    for x in (-0.3, 0.3):                                          # coat hooks on the back
        tube('Hook', [(x, 0.37, 0.95), (x, 0.43, 0.95), (x, 0.45, 0.99)], 0.011, c.gold)
        sphere('HookTip', 0.018, (x, 0.45, 0.995), c.gold, sub=1)
    top = [(0.385, 1.12), (0.27, 1.12)] + bez((0.27, 1.12), (0.03, 1.12), (-0.12, 0.62), (-0.37, 0.62))[1:]
    for s in (-1, 1):
        prism('Side', [(-0.37, 0.0), (0.385, 0.0)] + top, 0.05, c.wood, loc=(s * BW / 2, 0, 0), plane='XZ', bevel=0.014, rot=(0, 0, PI / 2))
        tube('SideCap', [(s * BW / 2, y, z + 0.004) for (y, z) in top], 0.021, c.gold)
        arches('SideArches', 0.18, 0.012, c.gold, (s * (BW / 2 + 0.028), 0.0, 0.2), rot=(0, 0, s * PI / 2), n=24)
        box('SideFoot', (0.07, 0.72, 0.03), (s * BW / 2, 0.01, 0.015), c.steel, bevel=0.008)


# ------------------------------------------------------------------------------------------------ B2 · table
def table():
    c = P()
    TW, TD, TH = 1.25, 0.78, 0.76
    prism('Top', rrect(TW, TD, 0.13, n=8, x0=-TW / 2, y0=-TD / 2), 0.05, c.cream, loc=(0, 0, TH - 0.025), plane='XY', bevel=0.014)
    prism('Edge', rrect(TW + 0.036, TD + 0.036, 0.148, n=8, x0=-TW / 2 - 0.018, y0=-TD / 2 - 0.018), 0.058, c.red, loc=(0, 0, TH - 0.043), plane='XY', bevel=0.022)
    prism('Rim', rrect(TW - 0.02, TD - 0.02, 0.12, n=8, x0=-TW / 2 + 0.01, y0=-TD / 2 + 0.01), 0.02, c.steel, loc=(0, 0, TH - 0.08), plane='XY')
    prism('Apron', rrect(TW - 0.34, TD - 0.26, 0.08, n=6, x0=-TW / 2 + 0.17, y0=-TD / 2 + 0.13), 0.05, c.navy, loc=(0, 0, TH - 0.113), plane='XY', bevel=0.012)
    frame('Inlay', rrect(TW - 0.1, TD - 0.1, 0.085, n=8, x0=-TW / 2 + 0.05, y0=-TD / 2 + 0.05), rrect(TW - 0.116, TD - 0.116, 0.077, n=8, x0=-TW / 2 + 0.058, y0=-TD / 2 + 0.058), 0.002, c.red, plane='XY', loc=(0, 0, TH))
    arches('TopArches', 0.075, 0.003, c.gold, (TW / 2 - 0.15, -TD / 2 + 0.085, TH + 0.001), rot=(-PI / 2, 0, 0), n=20)
    lathe('Base', [(0.31, 0.025), (0.31, 0.05), (0.28, 0.075), (0.13, 0.1), (0.095, 0.135), (0.095, 0.16)], c.steel, n=32)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        cyl('Glide', 0.032, 0.025, (0.25 * math.cos(a), 0.25 * math.sin(a), 0.0125), c.dark, n=12)
        cyl('Bolt', 0.016, 0.014, (0.292 * math.cos(a + 0.5), 0.292 * math.sin(a + 0.5), 0.08), c.dark, n=6)
    cyl('Column', 0.06, TH - 0.26, (0, 0, 0.15 + (TH - 0.26) / 2), c.steel, n=24)
    for z, r, m in ((0.2, 0.082, c.steel), (0.42, 0.075, c.gold), (TH - 0.17, 0.085, c.steel)):
        cyl('Collar', r, 0.05, (0, 0, z), m, n=24, bevel=0.014)
    cyl('Spider', 0.21, 0.025, (0, 0, TH - 0.125), c.steel, n=24, bevel=0.008)
    for k in range(4):
        a = k * PI / 2
        box('SpiderArm', (0.52, 0.05, 0.025), (0, 0, TH - 0.105), c.steel, rot=(0, 0, a + PI / 4)) if k < 2 else None


# ------------------------------------------------------------------------------------------------ B3 · pendant lamp
def lamp():
    """Hangs from the origin, so it can swing about its top."""
    c = P()
    inner = mat('ShadeInside', '#FFF3D0', 0.5, emit=0.9)
    lathe('Rose', [(0, 0.0), (0.085, 0.0), (0.085, -0.018), (0.06, -0.05), (0.02, -0.065)], c.navy, n=24)
    cyl('RoseBand', 0.088, 0.012, (0, 0, -0.012), c.gold, n=24)
    tube('Cord', [(0, 0, -0.05), (0, 0, -0.7)], 0.007, c.dark)
    cyl('CordGrip', 0.015, 0.035, (0, 0, -0.08), c.gold, n=10)
    lathe('Socket', [(0.012, -0.685), (0.034, -0.7), (0.052, -0.735), (0.052, -0.8), (0.07, -0.828)], c.navy, n=24)
    cyl('SocketBand', 0.056, 0.022, (0, 0, -0.768), c.gold, n=24, bevel=0.005)
    r0, r1, z0, hh = 0.07, 0.265, -0.826, 0.24

    def dome(a, dr=0.0):
        return (r0 + (r1 - r0) * math.sin(a) - dr, z0 - hh * (1 - math.cos(a)))

    steps = [math.radians(90 * i / 14) for i in range(15)]
    lathe('Shade', [dome(a) for a in steps], c.gold, n=40, caps=False)
    lathe('ShadeInside', [dome(a, 0.009) for a in steps], inner, n=40, caps=False)
    rr, rz = dome(PI / 2)
    tube('ShadeRim', [(rr * math.cos(2 * PI * i / 40), rr * math.sin(2 * PI * i / 40), rz) for i in range(40)], 0.012, c.gold, cyclic=True, res=2)
    vr, vz = dome(math.radians(21))
    for k in range(14):
        a = 2 * PI * k / 14
        box('Vent', (0.036, 0.011, 0.01), (vr * math.cos(a), vr * math.sin(a), vz + 0.002), c.dark, rot=(0, 0.33, a), bevel=0.003)
    cyl('BulbNeck', 0.032, 0.09, (0, 0, -0.9), c.cream, n=14)
    sphere('Bulb', 0.068, (0, 0, -0.985), c.glow, sub=2, scale=(1, 1, 1.15))
    arches('ShadeArches', 0.105, 0.009, c.red, (0, -0.2628, -0.999), rot=(math.radians(-23.7), 0, 0), n=24)


# ------------------------------------------------------------------------------------------------ C2 · tray
def tray():
    c = P()
    TW, TD = 0.46, 0.34

    def ring(w, d, r, z):
        return [(x, y, z) for (x, y) in rrect(w, d, r, n=8, x0=-w / 2, y0=-d / 2)]

    loft('Tray', [ring(TW - 0.07, TD - 0.07, 0.045, 0.0), ring(TW - 0.012, TD - 0.012, 0.066, 0.024), ring(TW + 0.006, TD + 0.006, 0.075, 0.03),
                  ring(TW + 0.008, TD + 0.008, 0.076, 0.034), ring(TW - 0.004, TD - 0.004, 0.07, 0.0365), ring(TW - 0.02, TD - 0.02, 0.062, 0.033),
                  ring(TW - 0.076, TD - 0.076, 0.042, 0.007)], c.navy, smooth=60)
    for s in (-1, 1):                                              # a grip with a finger slot at each end
        xo = TW / 2 - 0.014 if s > 0 else -TW / 2 - 0.05
        xi = TW / 2 + 0.014 if s > 0 else -TW / 2 - 0.036
        frame('Grip', rrect(0.064, 0.17, 0.028, x0=xo, y0=-0.085), rrect(0.022, 0.104, 0.011, x0=xi, y0=-0.052), 0.009, c.navy, plane='XY', loc=(0, 0, 0.031))
    for k in range(7):                                             # anti-slip ribs on the floor
        for s in ((-1, 1) if 1 < k < 5 else (0,)):                 # the middle ribs stop short of the mark
            box('Rib', ((TW - 0.17) if s == 0 else 0.085, 0.005, 0.0016), (s * 0.1025, -0.09 + k * 0.03, 0.0075), c.navy2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('Foot', 0.016, 0.006, (sx * 0.15, sy * 0.095, -0.003), c.navy2, n=12)
            sphere('Stud', 0.006, (sx * (TW / 2 - 0.018), sy * (TD / 2 - 0.018), 0.036), c.gold, sub=1, scale=(1, 1, 0.5))
    arches('TrayArches', 0.075, 0.0024, c.navy2, (0, -0.0375, 0.008), rot=(-PI / 2, 0, 0), n=20)


# ------------------------------------------------------------------------------------------------ C3 · tray liner
def liner():
    c = P()
    paper = mat('LinerPaper', '#FFF4DC', 0.8)
    crease = mat('LinerCrease', '#EBDDBC', 0.8)
    printm = mat('LinerPrint', '#F5C660', 0.7)
    w, h, cs, R = 0.37, 0.255, 0.068, 0.03
    nx_, ny_ = 1 / math.sqrt(2), -1 / math.sqrt(2)                 # toward the corner that curls up

    def warp(x, y, z):
        d = (x - w / 2) * nx_ + (y + h / 2) * ny_ + cs             # how far past the fold line
        if d <= 0:
            return (x, y, z)
        fx, fy, a = x - nx_ * d, y - ny_ * d, d / R
        s, co = R * math.sin(a) - z * math.sin(a), R * (1 - math.cos(a)) + z * math.cos(a)
        return (fx + nx_ * s, fy + ny_ * s, co)

    def sheet(name, xa, xb, ya, yb, nx, ny, z, m):
        bm = bmesh.new()
        vs = [[bm.verts.new(warp(xa + (xb - xa) * i / nx, ya + (yb - ya) * j / ny, z)) for i in range(nx + 1)] for j in range(ny + 1)]
        for j in range(ny):
            for i in range(nx):
                bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
        return finish(bm, name, m, smooth=180)

    sheet('Liner', -w / 2, w / 2, -h / 2, h / 2, 32, 22, 0.0, paper)
    sheet('CreaseV', -0.0007, 0.0007, -h / 2, h / 2, 1, 8, 0.0002, crease)
    sheet('CreaseH', -w / 2, w / 2, -0.0007, 0.0007, 8, 1, 0.0002, crease)
    b, lw = 0.015, 0.0016
    line = mat('LinerLine', '#DA2B1D', 0.7)
    sheet('BorderB', -w / 2 + b, w / 2 - b, -h / 2 + b, -h / 2 + b + lw, 40, 1, 0.0003, line)
    sheet('BorderT', -w / 2 + b, w / 2 - b, h / 2 - b - lw, h / 2 - b, 4, 1, 0.0003, line)
    sheet('BorderL', -w / 2 + b, -w / 2 + b + lw, -h / 2 + b, h / 2 - b, 1, 4, 0.0003, line)
    sheet('BorderR', w / 2 - b - lw, w / 2 - b, -h / 2 + b, h / 2 - b, 1, 30, 0.0003, line)
    arches('LinerArches', 0.135, 0.0005, printm, (0, -0.07, 0.0005), rot=(-PI / 2, 0, 0), n=28)
    for x in (-0.13, 0.13):                                        # a small dot each side of the mark
        cyl('LinerDot', 0.006, 0.0004, (x, 0, 0.0004), line, n=14)


BUILD = {
    'A2': (street, 'A2_street', dict(views=((-0.6, -1, 0.75), (0.75, -1, 0.6)), fill=0.82)),
    'A4': (shell, 'A4_interior', dict(views=((0.45, -1, 0.8), (-0.55, -1, 0.55)), fill=0.8)),
    'B1': (booth, 'B1_booth', dict(views=((-0.7, -1, 0.45), (0.75, 0.9, 0.45)))),
    'B2': (table, 'B2_table', dict(views=((-0.7, -1, 0.5), (0.6, -1, 0.12)))),
    'B3': (lamp, 'B3_lamp', dict(views=((-0.5, -1, 0.12), (0.5, -1, -0.45)), ground=False)),
    'C2': (tray, 'C2_tray', dict(views=((-0.5, -1, 0.85), (0.6, -1, 0.3)))),
    'C3': (liner, 'C3_liner', dict(views=((-0.3, -1, 1.2), (0.7, -1, 0.45)))),
}
fn, fname, pv = BUILD[which]
lib.reset()
hide = fn() or []
tris = lib.export(os.path.join(out, fname + '.glb'))
count = len(bpy.data.objects)
for o in hide:
    o.hide_render = True
lib.preview(os.path.join(out, fname), **pv)
print('TRIS', which, tris, 'OBJECTS', count)
