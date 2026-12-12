"""Batch 2d: E1 pop-up meal box, E2 popcorn, E3 two-straw milkshake, E4 coffee cup, E5 pretzel, E6 mountain cone,
E7 onion-ring tower, E8 takeaway bag, F1 neon sign, F4 table bits, F5 burger and fries.

    blender -b --factory-startup -P batch2d.py -- <out_dir> <names|ALL>
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def mealbox():
    """Exported open. Lid swings about the back top edge; Layer_1..3 fold flat about their bottom edges (X rotation)."""
    c = P()
    Wd, D, H, t = 0.2, 0.13, 0.12, 0.004
    box('Floor', (Wd, D, t), (0, 0, t / 2), c.red)
    box('Front', (Wd, t, H), (0, -D / 2 + t / 2, H / 2), c.red, bevel=0.0015)
    box('BackWall', (Wd, t, H), (0, D / 2 - t / 2, H / 2), c.red, bevel=0.0015)
    for s in (-1, 1):
        box('Side', (t, D, H), (s * (Wd / 2 - t / 2), 0, H / 2), c.red, bevel=0.0015)
        box('SideLiner', (0.001, D - 2 * t, H - t), (s * (Wd / 2 - t - 0.0005), 0, H / 2 + t / 2), c.cream)
        prism('Ear', [(-0.05, 0), (0.05, 0), (0.03, 0.045), (-0.03, 0.045)], 0.003, c.red, loc=(s * (Wd / 2 - 0.002), 0, H), plane='XZ', rot=(0, s * R(-28), PI / 2))
    box('FrontLiner', (Wd - 2 * t, 0.001, H - t), (0, -D / 2 + t + 0.0005, H / 2 + t / 2), c.cream)
    box('BackLiner', (Wd - 2 * t, 0.001, H - t), (0, D / 2 - t - 0.0005, H / 2 + t / 2), c.cream)
    arches('BoxArches', 0.07, 0.004, c.gold, (0, -D / 2 - 0.001, 0.018), n=24)
    lid = empty('Lid', (0, D / 2, H), (R(-9), 0, 0))
    box('LidOuter', (Wd, 0.003, D), (0, 0.0015, D / 2), c.red, bevel=0.001, parent=lid)
    box('LidInner', (Wd - 0.006, 0.001, D - 0.004), (0, -0.0005, D / 2), c.cream, parent=lid)
    arches('LidHandle', 0.085, 0.004, c.gold, (0, 0.001, D - 0.004), n=28, parent=lid)

    def bumps(spec, base, n=40):
        pts = [(-0.092, 0.0), (0.092, 0.0)]
        for i in range(n + 1):
            x = 0.092 - 0.184 * i / n
            z = base
            for (cx, r, h) in spec:
                if abs(x - cx) < r:
                    z = max(z, base + h * math.sqrt(1 - ((x - cx) / r) ** 2))
            pts.append((x, z))
        return pts

    e1 = empty('Layer_1', (0, -0.034, t))
    prism('Hills', bumps([(-0.058, 0.05, 0.05), (0.0, 0.045, 0.036), (0.06, 0.05, 0.056)], 0.022), 0.003, c.leaf2, plane='XZ', parent=e1)
    for (x, r) in ((-0.07, 0.014), (0.03, 0.011), (0.075, 0.012)):
        sphere('Bush', r, (x, -0.003, 0.03), c.green, sub=1, scale=(1, 0.3, 1), parent=e1)
    e2 = empty('Layer_2', (0, 0.0, t))
    prism('Slopes', bumps([(-0.05, 0.062, 0.07), (0.052, 0.06, 0.082)], 0.05), 0.003, c.green, plane='XZ', parent=e2)
    prism('Waterfall', [(-0.014, 0.0), (0.014, 0.0), (0.009, 0.11), (-0.009, 0.11)], 0.003, c.white, loc=(0.002, -0.0025, 0), plane='XZ', parent=e2)
    for k in range(3):
        box('WaterLine', (0.002, 0.001, 0.07), (-0.005 + k * 0.006, -0.0045, 0.055), mat('Water', '#BFE3F2', 0.4), parent=e2)
    for (x, r) in ((-0.018, 0.012), (0.004, 0.014), (0.024, 0.011)):
        sphere('Mist', r, (x, -0.005, 0.008), c.white, sub=1, scale=(1, 0.3, 0.8), parent=e2)
    e3 = empty('Layer_3', (0, 0.034, t))
    peaks = [(-0.094, 0), (0.094, 0), (0.094, 0.08), (0.062, 0.145), (0.036, 0.105), (0.0, 0.17), (-0.03, 0.115), (-0.06, 0.15), (-0.094, 0.085)]
    prism('Peaks', peaks, 0.003, mat('Peak', '#7C93B5', 0.7), plane='XZ', parent=e3)
    for (x, z) in ((0.062, 0.145), (0.0, 0.17), (-0.06, 0.15)):
        prism('SnowCap', [(x - 0.014, z - 0.03), (x - 0.004, z - 0.022), (x + 0.004, z - 0.03), (x + 0.013, z - 0.024), (x, z + 0.001)], 0.0034, c.white, loc=(0, -0.0003, 0), plane='XZ', parent=e3)


def popcorn():
    """Pop_1..3 are three kernels on top that can jump."""
    c = P()
    rnd = random.Random(11)
    k1, k2 = mat('Popcorn', '#FFF2C6', 0.8), mat('Popcorn2', '#FFDD86', 0.8)
    r0, r1, h = 0.055, 0.082, 0.17
    staves('BucketRed', r0, 0, r1, h, 16, 1, c.red, rot=(0, 0, R(11.25)))
    staves('BucketWhite', r0, 0, r1, h, 16, 0, c.white, rot=(0, 0, R(11.25)))
    lathe('BucketInside', [(0, 0.004), (r0 - 0.002, 0.004), (r1 - 0.002, h)], c.cream, n=32, caps=False)
    cyl('BucketFoot', r0 + 0.001, 0.006, (0, 0, 0.003), c.red2, n=32)
    donut('BucketRim', r1, 0.004, (0, 0, h), c.white, n=32, res=1)
    arches('BucketArches', 0.052, 0.008, c.gold, (0, -0.0655, 0.055), rot=(R(9), 0, 0), n=22)
    n = 0
    for i in range(96):
        a, u = rnd.uniform(0, 2 * PI), rnd.random()
        rr = 0.076 * math.sqrt(u)
        z = h - 0.012 + 0.07 * (1 - (rr / 0.08) ** 2) + rnd.uniform(-0.006, 0.006)
        name = 'Kernel'
        if rr < 0.03 and n < 3 and z > h + 0.045:
            n += 1
            name = 'Pop_%d' % n
        sphere(name, rnd.uniform(0.012, 0.018), (rr * math.cos(a), rr * math.sin(a), z), k1 if i % 3 else k2, sub=1,
               scale=(rnd.uniform(0.8, 1.2), rnd.uniform(0.8, 1.2), rnd.uniform(0.75, 1.1)), rot=(rnd.uniform(0, 3), rnd.uniform(0, 3), 0))
    for (x, y) in ((0.09, -0.04), (-0.085, -0.06), (0.07, -0.085), (-0.1, 0.01)):
        sphere('Fallen', 0.014, (x, y, 0.011), k1, sub=1, scale=(1, 1.1, 0.8))


def milkshake():
    """Straw_1 and Straw_2 lean apart; rotate them about Y to bring them together."""
    c = P()
    shake = mat('Shake', '#FFB3C4', 0.5)
    cream = mat('Whipped', '#FFFBF0', 0.6)
    lathe('Foot', [(0, 0), (0.046, 0), (0.048, 0.008), (0.022, 0.02), (0.014, 0.05), (0.02, 0.062)], c.steel, n=28)
    donut('FootRing', 0.047, 0.003, (0, 0, 0.004), c.gold, n=28, res=1)
    donut('StemRing', 0.016, 0.004, (0, 0, 0.035), c.gold, n=18, res=1)
    lathe('Shake', [(0.019, 0.062), (0.031, 0.09), (0.039, 0.16), (0.045, 0.218), (0, 0.222)], shake, n=28)
    lathe('Glass', [(0.021, 0.06), (0.034, 0.09), (0.042, 0.16), (0.05, 0.236), (0.052, 0.238)], c.glass, n=28, caps=False)
    for k in range(14):
        a = 2 * PI * k / 14
        tube('Flute', [(r_ * math.cos(a), r_ * math.sin(a), z) for (r_, z) in ((0.0345, 0.09), (0.0425, 0.16), (0.0465, 0.19))], 0.0016, mat('Shake2', '#FF9DB4', 0.5), res=1)
    lathe('Band', [(0.0462, 0.186), (0.051, 0.226)], c.red, n=28, caps=False)
    donut('BandTop', 0.0512, 0.0022, (0, 0, 0.226), c.gold, n=28, res=1)
    donut('BandFoot', 0.0465, 0.0022, (0, 0, 0.186), c.gold, n=28, res=1)
    arches('BandArches', 0.028, 0.004, c.gold, (0, -0.0475, 0.191), rot=(R(7), 0, 0), n=16)
    for (r_, z) in ((0.044, 0.236), (0.035, 0.258), (0.025, 0.277), (0.015, 0.293)):
        sphere('Cream', r_, (0, 0, z), cream, sub=2, scale=(1, 1, 0.55))
    sphere('Cherry', 0.013, (0.004, 0, 0.311), c.red, sub=2)
    tube('CherryStem', [(0.004, 0, 0.322), (0.008, 0.002, 0.34), (0.018, 0.004, 0.35)], 0.0012, c.brown, res=1)
    for s, nm in ((-1, 'Straw_1'), (1, 'Straw_2')):
        stripes(nm, 12, 0.0042, 0.0, 0.26, (c.red, c.white), loc=(s * 0.014, 0.012, 0.1), rot=(0, s * R(21), 0), seg=10)


def coffee():
    c = P()
    lathe('Cup', [(0, 0), (0.03, 0), (0.0425, 0.115), (0.044, 0.118), (0.041, 0.118), (0.029, 0.004), (0, 0.004)], c.cream, n=32)
    lathe('Lid', [(0.0455, 0.112), (0.047, 0.117), (0.0455, 0.125), (0.041, 0.128), (0.04, 0.137), (0.033, 0.14), (0, 0.14)], c.navy, n=32, caps=False)
    box('SipHole', (0.012, 0.006, 0.002), (0, -0.03, 0.1405), c.black, bevel=0.0008)
    box('SipRidge', (0.03, 0.012, 0.004), (0, -0.03, 0.139), c.navy, bevel=0.0015)
    cyl('VentDot', 0.0015, 0.002, (0, 0.028, 0.1405), c.black, n=8)
    lathe('Sleeve', [(0.0352, 0.034), (0.0415, 0.092)], c.caramel, n=32, caps=False)
    for k in range(36):
        a = 2 * PI * k / 36
        tube('Ridge', [(0.0358 * math.cos(a), 0.0358 * math.sin(a), 0.035), (0.042 * math.cos(a), 0.042 * math.sin(a), 0.091)], 0.0011, c.wood2, res=1)
    arches('SleeveArches', 0.034, 0.004, c.gold, (0, -0.0385, 0.045), rot=(R(6.2), 0, 0), n=18)
    donut('CupFoot', 0.0298, 0.0012, (0, 0, 0.001), c.piping, n=28, res=1)


def pretzel():
    c = P()
    rnd = random.Random(3)
    dough = mat('Pretzel', '#A8591F', 0.45)
    paper = mat('Greaseproof', '#FFFFFF', 0.8, image=lib.tile_image('gingham', (0.86, 0.2, 0.13), (1.0, 0.96, 0.9), n=2, grout=(0.93, 0.58, 0.5), gw=0, jitter=0.0))
    box('Paper', (0.21, 0.19, 0.0012), (0, 0.0, 0.0006), paper, uv=20.0, rot=(0, 0, R(14)))
    sc = 0.0185

    def pt(t):
        r_ = 3.3 - 0.4 * t * t
        s = min(max((abs(t) - 2.4) / 1.6, 0), 1)
        return (r_ * math.sin(t) * sc, -r_ * math.cos(t) * sc + 0.012, 0.0135 + 0.02 * s * s * (3 - 2 * s) + (0.004 if t > 0 else 0))

    ts = [-4 + 8 * i / 72 for i in range(73)]
    tube('Pretzel', [pt(t) for t in ts], 0.0125, dough, res=3)
    for t in (-4, 4):
        sphere('PretzelEnd', 0.013, pt(t), dough, sub=2)
    tube('PretzelSheen', [(x, y, z + 0.0095) for (x, y, z) in [pt(t) for t in ts]], 0.0045, mat('PretzelTop', '#C97A2E', 0.35), res=1)
    for i in range(46):
        x, y, z = pt(rnd.uniform(-3.9, 3.9))
        s = rnd.uniform(0.0022, 0.0034)
        box('Salt', (s, s, s), (x + rnd.uniform(-0.006, 0.006), y + rnd.uniform(-0.006, 0.006), z + 0.0125), c.white, rot=(rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 1)))


def cone():
    c = P()
    soft = mat('SoftServe', '#FFF8E6', 0.55)
    # a little wire stand so it can sit on a table
    donut('StandRing', 0.0205, 0.0025, (0, 0, 0.062), c.gold, n=20, res=1)
    donut('StandFoot', 0.04, 0.0025, (0, 0, 0.0025), c.gold, n=24, res=1)
    for k in range(3):
        a = 2 * PI * k / 3 + 0.5
        tube('StandLeg', [(0.0205 * math.cos(a), 0.0205 * math.sin(a), 0.062), (0.04 * math.cos(a), 0.04 * math.sin(a), 0.0025)], 0.0022, c.gold, res=1)
    z0 = 0.012
    lathe('Wafer', [(0, z0), (0.005, z0), (0.046, z0 + 0.15), (0.048, z0 + 0.153), (0, z0 + 0.15)], c.caramel, n=28)
    for d in (-1, 1):
        for k in range(7):
            pts = []
            for i in range(9):
                z = 0.088 + 0.062 * i / 8
                a = 2 * PI * k / 7 + d * 2.2 * i / 8
                r_ = 0.005 + 0.041 * z / 0.15 + 0.0006
                pts.append((r_ * math.cos(a), r_ * math.sin(a), z0 + z))
            tube('WaferLine', pts, 0.0011, c.wood2, res=1)
    lathe('Sleeve', [(0.0062, z0 + 0.002), (0.0295, z0 + 0.088)], c.red, n=28, caps=False)
    donut('SleeveEdge', 0.0297, 0.0016, (0, 0, z0 + 0.088), c.gold, n=28, res=1)
    arches('SleeveArches', 0.03, 0.004, c.gold, (0, -0.0185, z0 + 0.04), rot=(R(15.3), 0, 0), n=16)
    zb = z0 + 0.15
    sphere('SoftBase', 0.047, (0, 0, zb + 0.006), soft, sub=2, scale=(1, 1, 0.45))
    turns, N = 4.6, 110
    path = []
    for i in range(N + 1):
        u = i / N
        a = 2 * PI * turns * u
        r_ = 0.034 * (1 - u) ** 0.85
        path.append((r_ * math.cos(a), r_ * math.sin(a), zb + 0.012 + 0.108 * u))
    radii = (0.019, 0.0165, 0.014, 0.0115, 0.009, 0.0065)
    per = N // len(radii)
    for k, rad in enumerate(radii):
        tube('Swirl%d' % k, path[k * per:(k + 1) * per + 2], rad, soft, res=2)
    lathe('SwirlTip', [(0.006, zb + 0.118), (0.0, zb + 0.137)], soft, n=12, caps=False)
    jam = []
    for i in range(70):
        u = i / 69
        a = 2 * PI * 2.6 * u + 1.0
        r_ = 0.004 + 0.049 * u ** 0.9
        jam.append((r_ * math.cos(a), r_ * math.sin(a), zb + 0.135 - 0.118 * u))
    tube('Jam', jam, 0.0038, mat('Jam', '#D4202A', 0.25), res=2)


def onionrings():
    """Ring_1 (bottom, largest) .. Ring_5 (top)."""
    c = P()
    rnd = random.Random(8)
    fried, crumb = mat('Fried', '#E2A12E', 0.7), mat('Crumb', '#F3C25A', 0.75)
    lathe('Dish', [(0, 0), (0.07, 0), (0.076, 0.006), (0.072, 0.02), (0.062, 0.022), (0.056, 0.012), (0, 0.012)], c.cream, n=32)
    donut('DishBand', 0.0745, 0.003, (0, 0, 0.008), c.red, n=32, res=1)
    box('DishPlate', (0.036, 0.004, 0.016), (0, -0.074, 0.011), c.red, bevel=0.0015)
    arches('DishArches', 0.012, 0.002, c.gold, (0, -0.0765, 0.005), n=12)
    cyl('Stick', 0.005, 0.27, (0, 0, 0.147), c.wood, n=10)
    sphere('StickKnob', 0.009, (0, 0, 0.284), c.wood2, sub=2)
    z = 0.018
    for k, (r_, t) in enumerate(((0.058, 0.0165), (0.051, 0.015), (0.044, 0.0135), (0.037, 0.012), (0.03, 0.0105))):
        z += t
        e = empty('Ring_%d' % (k + 1), (0, 0, z), (R(rnd.uniform(-5, 5)), R(rnd.uniform(-5, 5)), rnd.uniform(0, 3)))
        donut('RingBody', r_, t, (0, 0, 0), fried, n=26, res=2, parent=e)
        for i in range(22):
            a, b = rnd.uniform(0, 2 * PI), rnd.uniform(-0.4, PI)
            rr = r_ + t * math.cos(b)
            sphere('RingCrumb', rnd.uniform(0.003, 0.0048), (rr * math.cos(a), rr * math.sin(a), t * math.sin(b)), crumb if i % 2 else fried, sub=1, parent=e)
        z += t * 0.92


def bag():
    """Pin can hop off the top fold."""
    c = P()
    Wd, D, H = 0.2, 0.11, 0.26
    kraft2 = mat('Kraft2', '#B38450', 0.85)

    def rect(w, d, z, y=0.0):
        return [(-w / 2, y - d / 2, z), (w / 2, y - d / 2, z), (w / 2, y + d / 2, z), (-w / 2, y + d / 2, z)]

    loft('Bag', [rect(Wd, D, 0), rect(Wd, D, 0.19), rect(Wd, 0.05, H - 0.015, -0.01), rect(Wd, 0.022, H, -0.02)], c.kraft, smooth=20)
    box('Fold', (Wd + 0.003, 0.012, 0.05), (0, -0.036, H - 0.02), c.kraft, bevel=0.003, rot=(R(6), 0, 0))
    box('FoldLine', (Wd + 0.004, 0.013, 0.002), (0, -0.0375, H - 0.021), kraft2, rot=(R(6), 0, 0))
    for s in (-1, 1):
        box('Gusset', (0.0015, 0.002, 0.18), (s * (Wd / 2 + 0.0003), 0, 0.095), kraft2)
        box('GussetBase', (0.0015, D * 0.7, 0.002), (s * (Wd / 2 + 0.0003), 0, 0.045), kraft2)
    box('BaseCrease', (Wd - 0.02, 0.0015, 0.002), (0, -D / 2 - 0.0003, 0.03), kraft2)
    arches('BagArches', 0.105, 0.003, c.gold, (0, -D / 2 - 0.001, 0.07), n=28)
    cyl('Sticker', 0.021, 0.0015, (0.07, -D / 2 - 0.0008, 0.04), c.paper, n=24, rot=(PI / 2, 0, 0))
    donut('StickerLine', 0.017, 0.0008, (0.07, -D / 2 - 0.0017, 0.04), c.line, n=24, res=1, rotation_euler=(PI / 2, 0, 0))
    p = empty('Pin', (0, -0.046, H - 0.012), (R(8), 0, 0))
    lathe('PinDrop', [(0, -0.052), (0.012, -0.03), (0.024, -0.008), (0.026, 0.004), (0.022, 0.017), (0.012, 0.027), (0, 0.03)], c.red, n=22, parent=p)
    cyl('PinDot', 0.0105, 0.012, (0, -0.02, 0.004), c.paper, n=16, rot=(PI / 2, 0, 0), parent=p)


def neon():
    """Faces -Y. NeonStar, NeonBunTop, NeonWave, NeonPatty and NeonBunBottom are the tubes."""
    c = P()
    ny, nr = mat('NeonYellow', '#FFD83A', 0.3, emit=3.2), mat('NeonRed', '#FF3B2F', 0.3, emit=3.2)
    prism('Acrylic', rrect(0.56, 0.6, 0.05, n=5, x0=-0.28, y0=-0.2), 0.008, mat('Acrylic', '#DDE6EA', 0.1, alpha=0.28), plane='XZ')
    for (x, z) in ((-0.25, -0.17), (0.25, -0.17), (-0.25, 0.37), (0.25, 0.37)):
        cyl('Standoff', 0.01, 0.022, (x, -0.004, z), c.steel, n=10, rot=(PI / 2, 0, 0))
    y = -0.022
    star = [((0.105 if i % 2 == 0 else 0.046) * math.sin(PI * i / 5), y, 0.25 + (0.105 if i % 2 == 0 else 0.046) * math.cos(PI * i / 5)) for i in range(10)]
    tube('NeonStar', star, 0.009, ny, cyclic=True, res=2)
    top = [(0.21 * math.cos(R(a)), y, 0.045 + 0.095 * math.sin(R(a))) for a in range(0, 181, 12)]
    tube('NeonBunTop', top, 0.009, ny, cyclic=True, res=2)
    tube('NeonWave', [(-0.22 + 0.44 * i / 40, y, 0.008 + 0.013 * math.sin(2 * PI * 4.5 * i / 40)) for i in range(41)], 0.008, ny, res=2)
    tube('NeonPatty', [(x, y, z - 0.045) for (x, z) in rrect(0.44, 0.042, 0.02, n=5, x0=-0.22, y0=-0.021)], 0.009, nr, cyclic=True, res=2)
    tube('NeonBunBottom', [(x, y, z - 0.115) for (x, z) in rrect(0.42, 0.05, 0.022, n=5, x0=-0.21, y0=-0.025)], 0.009, ny, cyclic=True, res=2)
    for (x, z) in ((-0.15, 0.045), (0.15, 0.045), (-0.18, -0.045), (0.18, -0.045), (0, 0.145), (-0.15, -0.115), (0.15, -0.115)):
        cyl('Clip', 0.005, 0.02, (x, -0.012, z), c.steel, n=8, rot=(PI / 2, 0, 0))
    for s in (-1, 1):
        tube('Chain', [(s * 0.22, 0, 0.4), (s * 0.11, 0, 0.54), (0, 0, 0.66)], 0.006, c.dark, res=1)
        for k in range(5):
            u = (k + 0.5) / 5
            donut('Link', 0.013, 0.003, (s * 0.22 * (1 - u), 0, 0.4 + 0.26 * u), c.dark, n=10, res=1, rotation_euler=(PI / 2, 0, 0.6 * s))
    donut('Hook', 0.02, 0.005, (0, 0, 0.675), c.steel, n=14, res=1, rotation_euler=(PI / 2, 0, 0))
    box('Transformer', (0.2, 0.07, 0.13), (0, 0.0, -0.31), c.black, bevel=0.012)
    arches('TransformerArches', 0.06, 0.004, c.gold, (0, -0.036, -0.345), n=18)
    for s in (-1, 1):
        tube('Mount', [(s * 0.06, 0, -0.245), (s * 0.06, 0, -0.2)], 0.007, c.steel, res=1)
    tube('Cable', [(0.1, 0, -0.3), (0.14, 0, -0.3), (0.15, 0, -0.36), (0.12, 0, -0.39)], 0.006, c.black)
    for k in range(4):
        box('TransformerVent', (0.003, 0.05, 0.006), (-0.1005, 0, -0.34 + k * 0.014), c.dark)


def tablebits():
    """Four groups: Napkins, Straws, BottleRed, BottleYellow."""
    c = P()
    n = empty('Napkins', (-0.14, 0, 0))
    box('NapkinBox', (0.12, 0.09, 0.13), (0, 0, 0.065), c.steel, bevel=0.012, parent=n)
    box('NapkinSlot', (0.08, 0.004, 0.034), (0, -0.0455, 0.085), c.black, bevel=0.004, parent=n)
    box('NapkinPaper', (0.064, 0.022, 0.04), (0, -0.05, 0.088), c.white, bevel=0.004, rot=(R(18), 0, 0), parent=n)
    arches('NapkinArches', 0.03, 0.003, c.red, (0, -0.0465, 0.022), n=16, parent=n)
    box('NapkinLid', (0.1, 0.07, 0.008), (0, 0, 0.134), c.steel, bevel=0.003, parent=n)
    s = empty('Straws', (0.0, 0, 0))
    lathe('StrawCup', [(0, 0), (0.03, 0), (0.033, 0.1), (0.035, 0.103), (0.031, 0.103), (0.028, 0.006), (0, 0.006)], c.red, n=24, parent=s)
    donut('StrawBand', 0.0338, 0.0025, (0, 0, 0.09), c.steel, n=24, res=1, parent=s)
    arches('StrawArches', 0.03, 0.003, c.gold, (0, -0.031, 0.03), rot=(R(1.8), 0, 0), n=16, parent=s)
    for k in range(7):
        a = 2 * PI * k / 7
        stripes('Straw%d' % k, 9, 0.003, 0.0, 0.19, (c.red, c.white) if k % 2 else (c.navy2, c.white), loc=(0.012 * math.cos(a), 0.012 * math.sin(a), 0.008),
                rot=(R(7) * math.sin(a), -R(7) * math.cos(a), 0), parent=s, seg=8)
    for nm, x, m, cap in (('BottleRed', 0.11, c.red, c.red2), ('BottleYellow', 0.19, c.yellow, c.gold)):
        b = empty(nm, (x, 0, 0))
        lathe(nm + 'Body', [(0, 0), (0.026, 0), (0.029, 0.008), (0.029, 0.1), (0.014, 0.126), (0.012, 0.134)], m, n=20, parent=b)
        donut(nm + 'Rib', 0.0292, 0.002, (0, 0, 0.06), cap, n=20, res=1, parent=b)
        lathe(nm + 'Cap', [(0.014, 0.132), (0.014, 0.14), (0.005, 0.172), (0, 0.174)], cap, n=14, parent=b)


def burgerfries():
    """Two groups: Burger and Fries."""
    c = P()
    rnd = random.Random(2)
    bun, fry = mat('Bun', '#D98F3A', 0.55), mat('Fry', '#F7C948', 0.6)
    b = empty('Burger', (-0.07, 0, 0))
    lathe('BunBottom', [(0, 0), (0.05, 0), (0.057, 0.008), (0.057, 0.02), (0, 0.02)], bun, n=28, parent=b)
    lathe('Patty', [(0, 0.02), (0.058, 0.021), (0.061, 0.03), (0.058, 0.039), (0, 0.039)], c.brown, n=28, parent=b)
    box('Cheese', (0.11, 0.11, 0.004), (0, 0, 0.041), c.yellow, rot=(0, 0, R(45)), parent=b)
    for k in range(4):
        a = PI / 4 + k * PI / 2 + PI / 4
        box('CheeseDrip', (0.03, 0.03, 0.004), (0.066 * math.cos(a), 0.066 * math.sin(a), 0.036), c.yellow, rot=(0.5 * math.sin(a), -0.5 * math.cos(a), a + PI / 4), parent=b)
    bm = bmesh.new()
    ctr = bm.verts.new((0, 0, 0.047))
    rim = [bm.verts.new(((0.062 + 0.006 * math.sin(9 * a)) * math.cos(a), (0.062 + 0.006 * math.sin(9 * a)) * math.sin(a), 0.047 + 0.004 * math.sin(9 * a + 1))) for a in [2 * PI * i / 54 for i in range(54)]]
    for i in range(54):
        bm.faces.new((ctr, rim[i], rim[(i + 1) % 54]))
    finish(bm, 'Lettuce', c.leaf2, smooth=180, parent=b)
    cyl('Tomato', 0.052, 0.008, (0, 0, 0.054), c.red, n=28, bevel=0.002, parent=b)
    dome = [(0, 0.058), (0.054, 0.058), (0.059, 0.066)] + [(0.059 * math.cos(R(a)), 0.066 + 0.04 * math.sin(R(a))) for a in range(10, 81, 10)] + [(0, 0.106)]
    lathe('BunTop', dome, bun, n=28, parent=b)
    for i in range(18):
        a, e = rnd.uniform(0, 2 * PI), R(rnd.uniform(28, 82))
        sphere('Sesame', 0.004, (0.059 * math.cos(e) * math.cos(a), 0.059 * math.cos(e) * math.sin(a), 0.066 + 0.04 * math.sin(e) + 0.001), c.cream, sub=1, scale=(1, 0.55, 0.4), rot=(0, 0, a + rnd.uniform(-1, 1)), parent=b)
    f = empty('Fries', (0.07, 0, 0))

    def rect(w, d, z):
        return [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)]

    loft('Carton', [rect(0.05, 0.028, 0), rect(0.078, 0.042, 0.085)], c.red, caps=(True, False), smooth=20, parent=f)
    prism('CartonBack', [(-0.039, 0), (0.039, 0)] + [(0.039 * math.cos(R(a)), 0.028 * math.sin(R(a))) for a in range(0, 181, 15)], 0.002, c.red, loc=(0, 0.021, 0.085), plane='XZ', parent=f)
    arches('CartonArches', 0.038, 0.003, c.gold, (0, -0.0165, 0.022), rot=(R(4.7), 0, 0), n=18, parent=f)
    for s in (-1, 1):
        box('CartonStripe', (0.005, 0.002, 0.07), (s * 0.027, -0.0185, 0.045), c.white, rot=(R(4.7), s * R(-9), 0), parent=f)
    for i in range(18):
        x, y = rnd.uniform(-0.03, 0.03), rnd.uniform(-0.012, 0.014)
        L = rnd.uniform(0.07, 0.105)
        box('Fry', (0.0075, 0.0075, L), (x, y, 0.045 + L / 2), fry, bevel=0.001, rot=(R(rnd.uniform(-9, 9)), R(rnd.uniform(-12, 12)) + x * 4, rnd.uniform(0, 1)), parent=f)


BUILD = {
    'E1': (mealbox, 'E1_mealbox', dict(views=((-0.5, -1, 0.55), (0.75, -0.8, 0.5)))),
    'E2': (popcorn, 'E2_popcorn', dict(views=((-0.4, -1, 0.45), (0.8, -0.8, 0.5)))),
    'E3': (milkshake, 'E3_milkshake', dict(views=((-0.3, -1, 0.3), (0.8, -0.7, 0.35)))),
    'E4': (coffee, 'E4_coffee', dict(views=((-0.4, -1, 0.4), (0.7, -0.8, 0.6)))),
    'E5': (pretzel, 'E5_pretzel', dict(views=((-0.2, -1, 1.3), (0.7, -0.8, 0.55)))),
    'E6': (cone, 'E6_cone', dict(views=((-0.3, -1, 0.3), (0.8, -0.7, 0.45)))),
    'E7': (onionrings, 'E7_onionrings', dict(views=((-0.4, -1, 0.4), (0.8, -0.7, 0.55)))),
    'E8': (bag, 'E8_bag', dict(views=((-0.5, -1, 0.35), (0.85, -0.6, 0.4)))),
    'F1': (neon, 'F1_neon', dict(views=((-0.3, -1, 0.1), (0.9, -0.6, 0.1)), ground=False)),
    'F4': (tablebits, 'F4_tablebits', dict(views=((-0.4, -1, 0.5), (0.7, -0.9, 0.35)))),
    'F5': (burgerfries, 'F5_burgerfries', dict(views=((-0.4, -1, 0.55), (0.7, -0.9, 0.4)))),
}
run(BUILD)
