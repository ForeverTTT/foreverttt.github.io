"""Batch 2c: D10 award shelf, D11 cloche, D12 jukebox, D13 polaroid, D14 skis, D15 red notebook,
D16 delivery robot and dock, D17 service bell and receipt printer.

    blender -b --factory-startup -P batch2c.py -- <out_dir> <names|ALL>
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def rosette(name, loc, petal, centre, tail, parent=None, r=0.06):
    e = empty(name, loc, parent=parent)
    for k, a in enumerate((-20, 18)):
        prism(name + 'Tail%d' % k, [(-0.02, 0), (0.02, 0), (0.02, -0.15), (0, -0.125), (-0.02, -0.15)], 0.003, tail, plane='XZ', rot=(0, R(a), 0), parent=e)
    for k in range(14):
        a = 2 * PI * k / 14
        sphere(name + 'Petal', r * 0.3, (r * math.cos(a), -0.006, r * math.sin(a)), petal, sub=1, scale=(1, 0.45, 1), parent=e)
    cyl(name + 'Disc', r, 0.01, (0, -0.007, 0), petal, n=24, rot=(PI / 2, 0, 0), parent=e)
    cyl(name + 'Blank', r * 0.62, 0.012, (0, -0.012, 0), centre, n=24, rot=(PI / 2, 0, 0), parent=e)
    return e


def awards():
    """Faces -Y, wall at y = 0. Award_1..6 are the six pieces, Spot_1..3 the lamps (SpotGlow_n their light)."""
    c = P()
    Wd = 1.56
    box('BackBoard', (Wd - 0.06, 0.016, 0.66), (0, -0.008, 0.36), c.navy2, bevel=0.006)
    frame('BackTrim', rrect(Wd - 0.06, 0.66, 0.02, n=4, x0=-Wd / 2 + 0.03, y0=0.03), rrect(Wd - 0.1, 0.62, 0.012, n=4, x0=-Wd / 2 + 0.05, y0=0.05), 0.02, c.gold, loc=(0, -0.01, 0))
    box('Shelf', (Wd, 0.24, 0.045), (0, -0.12, 0.0), c.navy, bevel=0.016, seg=3)
    box('ShelfLip', (Wd, 0.02, 0.02), (0, -0.235, 0.03), c.gold, bevel=0.006)
    for x in (-0.55, 0.55):
        prism('Bracket', [(0, 0), (0.2, 0), (0.17, -0.03), (0.03, -0.17), (0, -0.2)], 0.035, c.gold, loc=(x, -0.0, -0.022), plane='XZ', bevel=0.006, rot=(0, 0, -PI / 2))
    tube('SpotRail', [(-Wd / 2 + 0.1, -0.17, 0.74), (Wd / 2 - 0.1, -0.17, 0.74)], 0.012, c.steel)
    for x in (-Wd / 2 + 0.1, Wd / 2 - 0.1):
        tube('SpotArm', [(x, -0.01, 0.7), (x, -0.17, 0.74)], 0.01, c.steel)
    spot = mat('SpotGlow', '#FFE9B8', 0.4, emit=4.0)
    for k, x in enumerate((-0.5, 0.0, 0.5)):
        e = empty('Spot_%d' % (k + 1), (x, -0.17, 0.74), (R(-28), 0, 0))
        cyl('SpotNeck', 0.012, 0.04, (0, 0, -0.02), c.steel, n=10, parent=e)
        lathe('SpotShade', [(0.02, -0.04), (0.03, -0.05), (0.05, -0.12), (0.052, -0.125)], c.navy, n=18, caps=False, parent=e)
        cyl('SpotGlow_%d' % (k + 1), 0.04, 0.006, (0, 0, -0.116), spot, n=16, parent=e)
    top = 0.0225
    # two certificate frames, leaning back at either end
    for k, (x, m) in ((1, (-0.62, c.gold)), (6, (0.62, c.wood))):
        e = empty('Award_%d' % k, (x, -0.13, top), (R(-9), 0, 0))
        frame('CertRim', rrect(0.22, 0.28, 0.02, n=4, x0=-0.11, y0=0), rrect(0.17, 0.23, 0.008, n=4, x0=-0.085, y0=0.025), 0.02, m, parent=e)
        box('CertPaper', (0.172, 0.004, 0.232), (0, 0.004, 0.14), c.paper, parent=e)
        frame('CertLine', rrect(0.15, 0.21, 0.006, n=4, x0=-0.075, y0=0.035), rrect(0.144, 0.204, 0.004, n=4, x0=-0.072, y0=0.038), 0.0052, c.line, parent=e)
        cyl('CertSeal', 0.016, 0.006, (0.045, 0.001, 0.07), c.gold, n=14, rot=(PI / 2, 0, 0), parent=e)
        box('CertBack', (0.21, 0.006, 0.27), (0, 0.011, 0.14), c.navy, parent=e)
        box('CertProp', (0.05, 0.006, 0.2), (0, 0.05, 0.1), c.navy, rot=(R(24), 0, 0), parent=e)
    # two rosettes hanging on the board
    rosette('Award_2', (-0.36, -0.018, 0.4), c.red, c.paper, c.red2)
    rosette('Award_5', (0.36, -0.018, 0.4), c.gold, c.paper, c.navy)
    # a two-handled cup
    t = empty('Award_3', (-0.1, -0.13, top))
    box('CupPlinth', (0.13, 0.13, 0.05), (0, 0, 0.025), c.navy, bevel=0.012, parent=t)
    box('CupPlate', (0.09, 0.004, 0.026), (0, -0.066, 0.025), c.gold, bevel=0.002, parent=t)
    lathe('Cup', [(0.05, 0.05), (0.05, 0.062), (0.02, 0.075), (0.014, 0.13), (0.03, 0.15), (0.066, 0.22), (0.078, 0.3), (0.082, 0.305), (0.074, 0.305), (0.06, 0.225), (0, 0.16)], c.gold, n=28, parent=t)
    donut('CupBand', 0.071, 0.006, (0, 0, 0.26), c.gold, n=28, res=1, parent=t)
    for s in (-1, 1):
        tube('CupHandle', [(s * 0.072, 0, 0.285), (s * 0.115, 0, 0.29), (s * 0.125, 0, 0.24), (s * 0.095, 0, 0.19), (s * 0.05, 0, 0.185)], 0.008, c.gold, parent=t)
    arches('CupArches', 0.045, 0.004, c.red, (0, -0.0745, 0.235), rot=(R(8.5), 0, 0), n=16, parent=t)
    # a medal on a black, red and gold ribbon
    m = empty('Award_4', (0.13, -0.022, 0.56))
    cyl('MedalPeg', 0.008, 0.03, (0, -0.008, 0), c.brass, n=10, rot=(PI / 2, 0, 0), parent=m)
    for k, mm in enumerate((c.black, c.red, c.gold)):
        box('MedalRibbon%d' % k, (0.016, 0.003, 0.2), (-0.016 + k * 0.016, -0.008, -0.1), mm, parent=m)
    cyl('MedalLoop', 0.014, 0.006, (0, -0.008, -0.205), c.gold, n=14, rot=(PI / 2, 0, 0), parent=m)
    cyl('Medal', 0.055, 0.008, (0, -0.01, -0.265), c.gold, n=28, rot=(PI / 2, 0, 0), bevel=0.002, parent=m)
    donut('MedalRing', 0.042, 0.004, (0, -0.0145, -0.265), c.brass, n=24, res=1, rotation_euler=(PI / 2, 0, 0), parent=m)
    arches('MedalArches', 0.036, 0.003, c.red, (0, -0.0155, -0.283), n=14, parent=m)


def cloche():
    """Cloche lifts straight up off the plate."""
    c = P()
    lathe('Plate', [(0, 0), (0.09, 0), (0.165, 0.012), (0.17, 0.018), (0.158, 0.019), (0.09, 0.008), (0, 0.008)], c.cream, n=36)
    donut('PlateLine', 0.156, 0.0022, (0, 0, 0.0185), c.gold, n=36, res=1)
    donut('PlateLine2', 0.148, 0.0015, (0, 0, 0.0172), c.line, n=36, res=1)
    e = empty('Cloche', (0, 0, 0.013))
    prof = [(0.142, 0.0), (0.146, 0.004), (0.146, 0.01), (0.14, 0.014)] + [(0.138 * math.cos(R(a)), 0.014 + 0.118 * math.sin(R(a))) for a in range(0, 86, 7)] + [(0, 0.132)]
    lathe('Dome', prof, c.steel, n=36, parent=e)
    donut('DomeBand', 0.139, 0.004, (0, 0, 0.022), c.gold, n=36, res=1, parent=e)
    cyl('KnobBase', 0.022, 0.008, (0, 0, 0.134), c.gold, n=16, parent=e)
    cyl('KnobStem', 0.008, 0.02, (0, 0, 0.146), c.gold, n=10, parent=e)
    sphere('Knob', 0.02, (0, 0, 0.168), c.gold, sub=2, parent=e)
    arches('DomeArches', 0.04, 0.003, c.gold, (0, -0.1305, 0.045), rot=(R(-19), 0, 0), n=16, parent=e)

    def pose():
        o = bpy.data.objects['Cloche']
        o.location = (0.03, 0.02, 0.15)
        o.rotation_euler = (R(-16), R(10), 0)
    return {'pose': pose}


def jukebox():
    """Neon_1..9 run round the arch; Record spins about its own Z; Tonearm swings about its pivot."""
    c = P()
    Wd, D, hs = 0.84, 0.46, 1.05
    neon = mat('Neon', '#FFD23A', 0.3, emit=2.6)
    fy = -D / 2

    def arch(r, z0, n=18):
        return [(-r, z0), (r, z0)] + [(r * math.cos(R(180 * i / n)), hs + r * math.sin(R(180 * i / n))) for i in range(n + 1)]

    box('Plinth', (Wd + 0.08, D + 0.08, 0.1), (0, 0, 0.05), c.navy, bevel=0.03, seg=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('Foot', 0.04, 0.02, (sx * 0.34, sy * 0.17, -0.01), c.gold, n=14)
    prism('Body', arch(Wd / 2, 0.1), D, c.red, plane='XZ', bevel=0.03)
    # neon round the arch, in nine pieces
    path = [(-0.365, z) for z in (0.22, 0.42, 0.62, 0.82, 1.0)] + [(0.365 * math.cos(R(a)), hs + 0.365 * math.sin(R(a))) for a in range(180, -1, -10)] + [(0.365, z) for z in (1.0, 0.82, 0.62, 0.42, 0.22)]
    per = (len(path) - 1) / 9
    for k in range(9):
        a, b = round(k * per), round((k + 1) * per)
        tube('Neon_%d' % (k + 1), [(x, fy - 0.022, z) for (x, z) in path[a:b + 1]], 0.022, neon, res=2)
    tube('NeonTrack', [(x * 0.94, fy - 0.012, hs + (z - hs) * 0.94 if z > hs else z) for (x, z) in path], 0.012, c.gold, res=1)
    # the window: a dark cabinet behind a bubble of glass, one record playing and two waiting
    win = arch(0.27, 0.8)
    prism('Cabinet', win, 0.02, mat('Cabinet', '#22263A', 0.6), loc=(0, fy - 0.004, 0), plane='XZ')
    frame('WindowFrame', arch(0.295, 0.775), arch(0.268, 0.802), 0.05, c.gold, loc=(0, fy - 0.02, 0))
    prism('WindowGlass', win, 0.15, c.glass, loc=(0, fy - 0.075, 0), plane='XZ', bevel=0.04)
    box('Deck', (0.5, 0.14, 0.02), (0, fy - 0.075, 0.83), c.steel, bevel=0.006)
    rec = empty('Record', (0.06, fy - 0.03, 1.03), (PI / 2, 0, 0))
    cyl('RecordDisc', 0.165, 0.008, (0, 0, 0), c.black, n=40, parent=rec)
    for r_ in (0.14, 0.115, 0.09):
        donut('RecordGroove', r_, 0.0025, (0, 0, 0.0045), c.grey, n=40, res=1, parent=rec)
    cyl('RecordLabel', 0.058, 0.01, (0, 0, 0.001), c.red, n=28, parent=rec)
    arches('RecordArches', 0.05, 0.002, c.gold, (0, -0.028, 0.0065), rot=(-PI / 2, 0, 0), n=14, parent=rec)
    cyl('RecordPin', 0.008, 0.02, (0, 0, 0.005), c.gold, n=10, parent=rec)
    arm = empty('Tonearm', (0.215, fy - 0.05, 1.17))
    cyl('TonearmPivot', 0.022, 0.03, (0, 0, 0), c.steel, n=14, rot=(PI / 2, 0, 0), parent=arm)
    tube('TonearmBar', [(0, 0, 0), (-0.05, 0, -0.03), (-0.15, 0, -0.1)], 0.007, c.steel, parent=arm)
    box('TonearmHead', (0.035, 0.02, 0.022), (-0.16, 0, -0.108), c.gold, bevel=0.005, rot=(0, R(-35), 0), parent=arm)
    for k, x in enumerate((-0.205, -0.165)):
        sp = empty('Spare_%d' % (k + 1), (x, fy - 0.07, 0.925), (PI / 2, 0, R(62)))
        cyl('SpareDisc', 0.085, 0.006, (0, 0, 0), c.black, n=28, parent=sp)
        cyl('SpareLabel', 0.03, 0.008, (0, 0, 0), c.gold if k else c.cream, n=18, parent=sp)
    # the badge, buttons and coin slot
    cyl('Badge', 0.07, 0.02, (0, fy - 0.01, 0.705), c.cream, n=28, rot=(PI / 2, 0, 0), bevel=0.005)
    donut('BadgeRing', 0.07, 0.006, (0, fy - 0.02, 0.705), c.gold, n=28, res=1, rotation_euler=(PI / 2, 0, 0))
    arches('BadgeArches', 0.075, 0.006, c.red, (0, fy - 0.022, 0.668), n=20)
    cols = (c.cream, c.gold, c.navy2, c.cream, c.gold, c.navy2)
    for k in range(6):
        x = (-0.3 + k * 0.055) if k < 3 else (0.19 + (k - 3) * 0.055)
        box('Key_%d' % (k + 1), (0.042, 0.02, 0.05), (x, fy - 0.008, 0.705), cols[k], bevel=0.008)
    box('CoinPlate', (0.07, 0.012, 0.1), (0.3, fy - 0.004, 0.6), c.brass, bevel=0.01)
    box('CoinSlot', (0.008, 0.014, 0.04), (0.3, fy - 0.005, 0.615), c.black)
    # the speaker
    prism('Grille', rrect(0.52, 0.4, 0.07, n=6, x0=-0.26, y0=0.17), 0.016, c.navy, loc=(0, fy - 0.004, 0), plane='XZ', bevel=0.005)
    prism('GrilleCloth', rrect(0.46, 0.34, 0.05, n=6, x0=-0.23, y0=0.2), 0.02, mat('Cloth', '#C9A24A', 0.9), loc=(0, fy - 0.004, 0), plane='XZ')
    for k in range(7):
        box('GrilleBar', (0.022, 0.024, 0.34), (-0.18 + k * 0.06, fy - 0.012, 0.37), c.gold, bevel=0.008)
    for s in (-1, 1):
        box('Pilaster', (0.035, 0.035, hs - 0.2), (s * (Wd / 2 - 0.012), fy - 0.004, 0.1 + (hs - 0.2) / 2), c.gold, bevel=0.012)
        box('SideGrille', (0.012, 0.26, 0.5), (s * (Wd / 2 + 0.002), 0.02, 0.5), c.red2, bevel=0.006)
    sphere('Crown', 0.05, (0, fy + 0.03, hs + Wd / 2 + 0.03), c.gold, sub=2)


def polaroid():
    """Faces -Y. Photo is the blank picture area."""
    c = P()
    prism('Card', rrect(0.088, 0.107, 0.004, n=3, x0=-0.044, y0=-0.0535), 0.0012, c.white, plane='XZ')
    box('Photo', (0.076, 0.0006, 0.076), (0, -0.0008, 0.0095), mat('PhotoBlank', '#D5DBE0', 0.4))
    box('Tape', (0.03, 0.0005, 0.012), (0, -0.0012, 0.05), mat('Tape', '#F3E2A9', 0.6, alpha=0.75), rot=(0, R(4), 0))


def skis():
    """Leans against a wall at y = 0, standing on z = 0."""
    c = P()
    e = empty('Skis', (0, -0.3, 0), (R(-9), 0, 0))
    tip = [(-(1 - math.cos(R(a))) * 0.2, 1.48 + 0.2 * math.sin(R(a))) for a in range(0, 76, 8)]
    path2 = [(-0.014, 0.0), (-0.004, 0.03), (0, 0.08), (0, 0.5), (0, 1.0), (0, 1.48)] + tip[1:]
    widths = [0.07, 0.082, 0.086, 0.08, 0.082, 0.09] + [0.09 - 0.06 * (i / (len(tip) - 1)) ** 2 for i in range(1, len(tip))]
    for s in (-1, 1):
        x = s * 0.065
        sk = ribbon('Ski', [(x, y, z) for (y, z) in path2], widths, 0.013, c.red, parent=e)
        ribbon('SkiStripe', [(x, y - 0.0072, z) for (y, z) in path2[2:-2]], 0.014, 0.001, c.cream, parent=e)
        arches('SkiArches', 0.075, 0.003, c.gold, (x, -0.0085, 1.3), n=18, parent=e)
        box('BindingPlate', (0.074, 0.01, 0.34), (x, -0.012, 0.74), c.navy, bevel=0.003, parent=e)
        box('BindingToe', (0.06, 0.035, 0.06), (x, -0.03, 0.86), c.steel, bevel=0.01, parent=e)
        box('BindingHeel', (0.064, 0.05, 0.09), (x, -0.038, 0.62), c.navy, bevel=0.014, parent=e)
        box('BindingLever', (0.03, 0.02, 0.07), (x, -0.066, 0.6), c.gold, bevel=0.006, rot=(R(25), 0, 0), parent=e)
        ty, tz = path2[-1]
        for (dy, dz, r_) in ((0.0, 0.0, 0.03), (0.02, -0.035, 0.026), (0.045, -0.07, 0.02)):
            sphere('Snow', r_, (x, ty + dy - 0.006, tz + dz), c.white, sub=2, scale=(1.2, 0.7, 1), parent=e)
        # a pole each side
        px = s * 0.2
        tube('Pole', [(px, -0.03, 0.03), (px * 0.9, 0.0, 1.16)], 0.008, c.red, parent=e)
        tube('PoleGrip', [(px * 0.9, 0.0, 1.14), (px * 0.895, 0.003, 1.29)], 0.015, c.navy, parent=e)
        sphere('PoleCap', 0.018, (px * 0.895, 0.003, 1.295), c.navy, sub=2, parent=e)
        tube('PoleStrap', [(px * 0.895, 0.003, 1.28), (px * 0.895 + s * 0.05, 0.0, 1.22), (px * 0.9, 0.0, 1.15)], 0.004, c.gold, parent=e)
        cyl('PoleBasket', 0.045, 0.006, (px * 0.993, -0.028, 0.11), c.gold, n=16, parent=e)
        tube('PoleTip', [(px, -0.03, 0.035), (px * 1.002, -0.031, 0.0)], 0.004, c.steel, parent=e)
    box('Strap', (0.24, 0.03, 0.03), (0, -0.012, 1.05), c.navy, bevel=0.008, parent=e)
    box('StrapBuckle', (0.04, 0.012, 0.036), (0, -0.03, 1.05), c.gold, bevel=0.004, parent=e)


def notebook():
    """Lies flat. Cover opens about the spine (negative Y rotation); Band is the elastic, hide it once open."""
    c = P()
    w, h = 0.09, 0.14
    prism('BackCover', rrect(w, h, 0.008, (0, 1, 1, 0), n=4, x0=-w / 2, y0=-h / 2), 0.002, c.red, loc=(0, 0, 0.001), plane='XY')
    prism('Pages', rrect(w - 0.006, h - 0.006, 0.006, (0, 1, 1, 0), n=4, x0=-w / 2 + 0.002, y0=-h / 2 + 0.003), 0.0095, c.paper, loc=(0, 0, 0.0068), plane='XY')
    box('Spine', (0.005, h, 0.0135), (-w / 2 - 0.0005, 0, 0.0068), c.red, bevel=0.002)
    e = empty('Cover', (-w / 2, 0, 0.0115))
    prism('CoverBoard', rrect(w, h, 0.008, (0, 1, 1, 0), n=4, x0=0, y0=-h / 2), 0.002, c.red, loc=(0, 0, 0.001), plane='XY', parent=e)
    arches('CoverArches', 0.022, 0.0006, c.gold, (w - 0.022, -h / 2 + 0.012, 0.0023), rot=(-PI / 2, 0, 0), n=14, parent=e)
    frame('CoverLine', rrect(w - 0.012, h - 0.012, 0.005, n=4, x0=0.006, y0=-h / 2 + 0.006), rrect(w - 0.0135, h - 0.0135, 0.0045, n=4, x0=0.00675, y0=-h / 2 + 0.00675), 0.0005, c.red2, plane='XY', loc=(0, 0, 0.0021), parent=e)
    b = empty('Band', (0.022, 0, 0))
    box('BandTop', (0.007, h + 0.002, 0.0008), (0, 0, 0.0142), c.piping, parent=b)
    box('BandBottom', (0.007, h + 0.002, 0.0008), (0, 0, -0.0003), c.piping, parent=b)
    for s in (-1, 1):
        box('BandEdge', (0.007, 0.0008, 0.0152), (0, s * (h / 2 + 0.001), 0.007), c.piping, parent=b)
    prism('Bookmark', [(-0.004, 0), (0.004, 0), (0.004, -0.03), (0, -0.024), (-0.004, -0.03)], 0.0006, c.gold, loc=(-0.012, -h / 2 + 0.002, 0.007), plane='XY')


def robot():
    """Head turns about Z; DockLight is the ring of light on the charging pad; Eye_L / Eye_R are the eyes."""
    c = P()
    dock = mat('DockLight', '#FFD23A', 0.3, emit=2.2)
    eye = mat('EyeGlow', '#FFD86B', 0.3, emit=2.5)
    lathe('Dock', [(0, 0), (0.44, 0), (0.46, 0.012), (0.45, 0.04), (0.4, 0.05), (0, 0.05)], c.navy, n=40)
    donut('DockLight', 0.425, 0.012, (0, 0, 0.044), dock, n=40, res=2)
    box('DockPlug', (0.16, 0.1, 0.09), (0, 0.42, 0.045), c.navy, bevel=0.02)
    cyl('DockLed', 0.012, 0.01, (0, 0.368, 0.07), dock, n=10, rot=(PI / 2, 0, 0))
    z0 = 0.05
    lathe('Skirt', [(0, z0 + 0.03), (0.22, z0 + 0.03), (0.3, z0 + 0.05), (0.315, z0 + 0.14), (0.3, z0 + 0.2), (0.27, z0 + 0.22), (0, z0 + 0.22)], c.red, n=36)
    donut('SkirtLine', 0.312, 0.006, (0, 0, z0 + 0.1), c.gold, n=36, res=1)
    for a in (R(40), R(140), R(270)):
        cyl('Wheel', 0.035, 0.03, (0.19 * math.cos(a), 0.19 * math.sin(a), z0 + 0.03), c.black, n=14, rot=(PI / 2, 0, a))
    lathe('Chassis', [(0.27, z0 + 0.22), (0.275, z0 + 0.36), (0.262, z0 + 0.385), (0, z0 + 0.385)], c.cream, n=36)
    arches('RobotArches', 0.1, 0.008, c.gold, (0, -0.2755, z0 + 0.24), n=20)
    # the open back wall that carries the three trays
    a0, a1, ro, ri = R(25), R(155), 0.27, 0.235
    back = [(ro * math.cos(a0 + (a1 - a0) * i / 16), ro * math.sin(a0 + (a1 - a0) * i / 16)) for i in range(17)] + [(ri * math.cos(a1 - (a1 - a0) * i / 16), ri * math.sin(a1 - (a1 - a0) * i / 16)) for i in range(17)]
    prism('Spine', back, 0.68, c.cream, loc=(0, 0, z0 + 0.38 + 0.34), plane='XY', bevel=0.008)
    for k in range(3):
        z = z0 + 0.42 + k * 0.215
        cyl('Tray_%d' % (k + 1), 0.25, 0.022, (0, 0, z), c.caramel, n=36, bevel=0.006)
        donut('TrayRim_%d' % (k + 1), 0.25, 0.009, (0, 0, z + 0.012), c.wood2, n=36, res=1)
    lathe('Top', [(0, z0 + 1.04), (0.262, z0 + 1.04), (0.275, z0 + 1.06), (0.262, z0 + 1.085), (0, z0 + 1.085)], c.cream, n=36)
    h = empty('Head', (0, 0, z0 + 1.085))
    box('HeadShell', (0.46, 0.36, 0.25), (0, 0, 0.125), c.cream, bevel=0.1, seg=4, parent=h)
    box('Face', (0.38, 0.04, 0.19), (0, -0.168, 0.135), c.navy, bevel=0.035, seg=3, rot=(R(12), 0, 0), parent=h)
    for s, nm in ((-1, 'Eye_L'), (1, 'Eye_R')):
        cyl(nm, 0.034, 0.012, (s * 0.085, -0.189, 0.142), eye, n=20, rot=(PI / 2 + R(12), 0, 0), parent=h)
        sphere('Ear', 0.058, (s * 0.15, 0.03, 0.255), c.gold, sub=2, scale=(1, 0.7, 1), parent=h)
        cyl('Cheek', 0.014, 0.008, (s * 0.15, -0.178, 0.09), c.pink, n=12, rot=(PI / 2 + R(12), 0, 0), parent=h)
    tube('Smile', [(-0.03, -0.181, 0.1), (-0.012, -0.179, 0.09), (0.012, -0.179, 0.09), (0.03, -0.181, 0.1)], 0.004, eye, parent=h)
    donut('NeckRing', 0.2, 0.01, (0, 0, 0.004), c.gold, n=32, res=1, parent=h)


def bellprinter():
    """Button presses down; Receipt grows upward out of the printer (scale Z)."""
    c = P()
    lathe('BellBase', [(0, 0), (0.062, 0), (0.066, 0.006), (0.06, 0.014), (0, 0.014)], c.black, n=32)
    prof = [(0.056, 0.014), (0.058, 0.02)] + [(0.055 * math.cos(R(a)), 0.02 + 0.045 * math.sin(R(a))) for a in range(0, 81, 10)] + [(0.008, 0.066)]
    lathe('BellDome', prof, c.steel, n=32)
    donut('BellBand', 0.057, 0.003, (0, 0, 0.022), c.gold, n=32, res=1)
    e = empty('Button', (0, 0, 0.066))
    cyl('ButtonStem', 0.006, 0.014, (0, 0, 0.007), c.steel, n=10, parent=e)
    cyl('ButtonCap', 0.014, 0.008, (0, 0, 0.017), c.gold, n=14, bevel=0.003, parent=e)
    arches('BellArches', 0.022, 0.002, c.gold, (0, -0.0525, 0.026), rot=(R(-20), 0, 0), n=14)
    px = 0.16
    box('Printer', (0.11, 0.13, 0.095), (px, 0, 0.0525), c.navy, bevel=0.022, seg=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('PrinterFoot', 0.01, 0.006, (px + sx * 0.04, sy * 0.05, 0.003), c.black, n=10)
    box('PrinterSlot', (0.085, 0.012, 0.004), (px, 0.01, 0.1), c.black)
    box('PrinterCutter', (0.09, 0.006, 0.008), (px, 0.0, 0.103), c.steel)
    arches('PrinterArches', 0.045, 0.004, c.gold, (px, -0.0665, 0.03), n=16)
    cyl('PrinterLed', 0.005, 0.006, (px + 0.038, -0.066, 0.085), mat('Led', '#7BE07B', 0.3, emit=2.0), n=10, rot=(PI / 2, 0, 0))
    for k in range(4):
        box('PrinterVent', (0.006, 0.07, 0.006), (px + 0.0555, 0, 0.035 + k * 0.012), c.black)
    r = empty('Receipt', (px, 0.01, 0.1))
    w, L, nx, ny = 0.075, 0.09, 16, 8
    bm = bmesh.new()
    vs = []
    for j in range(ny + 1):
        t = j / ny
        vs.append([bm.verts.new((-w / 2 + w * i / nx, -0.05 * t * t, L * t + (0.004 if (j == ny and i % 2) else 0))) for i in range(nx + 1)])
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    finish(bm, 'ReceiptPaper', c.paper, smooth=180, parent=r)
    box('ReceiptLine', (0.058, 0.0008, 0.002), (0, -0.0105, 0.04), c.line, rot=(R(26), 0, 0), parent=r)


BUILD = {
    'D10': (awards, 'D10_awards', dict(views=((-0.35, -1, 0.2), (0.8, -0.8, 0.35)), ground=False, fill=0.85)),
    'D11': (cloche, 'D11_cloche', dict(views=((-0.5, -1, 0.5), (0.7, -1, 0.3)))),
    'D12': (jukebox, 'D12_jukebox', dict(views=((-0.45, -1, 0.3), (0.8, -0.8, 0.3)))),
    'D13': (polaroid, 'D13_polaroid', dict(views=((-0.3, -1, 0.1), (0.8, -0.7, 0.2)), ground=False)),
    'D14': (skis, 'D14_skis', dict(views=((-0.5, -1, 0.3), (0.9, -0.5, 0.3)))),
    'D15': (notebook, 'D15_notebook', dict(views=((-0.4, -1, 1.0), (0.7, -0.8, 0.5)))),
    'D16': (robot, 'D16_robot', dict(views=((-0.5, -1, 0.35), (0.8, 0.9, 0.4)))),
    'D17': (bellprinter, 'D17_bellprinter', dict(views=((-0.5, -1, 0.5), (0.8, -0.8, 0.4)))),
}
run(BUILD)
