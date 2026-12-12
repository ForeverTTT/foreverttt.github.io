"""Batch 2a: A3 signpost, A5 counter, A6 overhead boards, A7 pass and kitchen, B4 chair, B5 corkboard, C4 table number,
F2 potted plant, F3 street lamp, F6 recycling station.

    blender -b --factory-startup -P batch2a.py -- <out_dir> <names|ALL>
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def signpost():
    c = P()
    box('Block', (0.5, 0.5, 0.3), (0, 0, 0.15), c.concrete, bevel=0.05, seg=3)
    cyl('Flange', 0.16, 0.05, (0, 0, 0.325), c.navy, n=20, bevel=0.012)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        cyl('FlangeBolt', 0.018, 0.02, (0.12 * math.cos(a), 0.12 * math.sin(a), 0.355), c.gold, n=6)
    cyl('Pole', 0.055, 2.9, (0, 0, 1.75), c.navy, n=20)
    for z in (0.5, 1.25, 3.12):
        cyl('Collar', 0.078, 0.07, (0, 0, z), c.navy, n=20, bevel=0.018)
    cyl('Neck', 0.07, 0.06, (0, 0, 3.22), c.gold, n=20, bevel=0.015)
    sphere('Ball', 0.115, (0, 0, 3.34), c.gold, sub=2)
    arches('PoleArches', 0.14, 0.014, c.gold, (0, -0.058, 0.74), n=20)
    pts = [(-0.3, -0.18), (0.92, -0.18), (1.16, 0), (0.92, 0.18), (-0.3, 0.18), (-0.42, 0)]
    for k, (z, m, rz) in enumerate(((2.78, c.red, 0.0), (2.3, c.cream, PI))):
        e = empty('Sign_%d' % (k + 1), (0, 0, z), (0, 0, rz))
        prism('SignRim', [(0.37 + (x - 0.37) * 1.05, y * 1.16) for x, y in pts], 0.03, c.gold, loc=(0, -0.085, 0), plane='XZ', bevel=0.008, parent=e)
        prism('SignFace', pts, 0.05, m, loc=(0, -0.085, 0), plane='XZ', bevel=0.012, parent=e)
        for dz in (-0.1, 0.1):
            box('SignClamp', (0.17, 0.17, 0.05), (0, -0.01, dz), c.steel, bevel=0.012, parent=e)
        for (x, y) in ((-0.18, 0.11), (-0.18, -0.11), (0.86, 0.11), (0.86, -0.11)):
            cyl('SignRivet', 0.014, 0.012, (x, -0.113, y), c.gold, n=8, rot=(PI / 2, 0, 0), parent=e)


def counter():
    c = P()
    L, D = 4.2, 0.78
    prism('Kick', rrect(L - 0.1, D - 0.08, 0.27, (1, 1, 0, 0), n=8, x0=-L / 2 + 0.05, y0=-D / 2 + 0.06), 0.1, c.steel, loc=(0, 0, 0.05), plane='XY')
    prism('Body', rrect(L, D, 0.3, (1, 1, 0, 0), n=8, x0=-L / 2, y0=-D / 2), 0.86, c.red, loc=(0, 0, 0.53), plane='XY', bevel=0.02)
    prism('TopBand', rrect(L + 0.1, D + 0.08, 0.35, (1, 1, 0, 0), n=8, x0=-L / 2 - 0.05, y0=-D / 2 - 0.06), 0.035, c.gold, loc=(0, 0, 0.975), plane='XY', bevel=0.01)
    prism('Top', rrect(L + 0.14, D + 0.1, 0.37, (1, 1, 0, 0), n=8, x0=-L / 2 - 0.07, y0=-D / 2 - 0.08), 0.05, c.cream, loc=(0, 0, 1.015), plane='XY', bevel=0.018)
    pw = 3.6 / 5
    for i in range(5):
        box('Panel%d' % i, (pw - 0.1, 0.035, 0.6), (-1.8 + pw * (i + 0.5), -D / 2 - 0.004, 0.53), c.red, bevel=0.022, seg=3)
    arches('CounterArches', 0.4, 0.03, c.gold, (0, -D / 2 - 0.03, 0.32), n=32)
    tube('FootRail', [(-L / 2 + 0.3, -D / 2 - 0.13, 0.2), (L / 2 - 0.3, -D / 2 - 0.13, 0.2)], 0.024, c.steel)
    for x in (-1.75, -0.6, 0.6, 1.75):
        tube('RailBracket', [(x, -D / 2 + 0.02, 0.14), (x, -D / 2 - 0.13, 0.2)], 0.014, c.steel)
    # staff side: an open shelf and drawer pulls
    box('StaffRecess', (L - 0.5, 0.03, 0.62), (0, D / 2 + 0.002, 0.55), c.navy, bevel=0.01)
    box('StaffShelf', (L - 0.6, 0.05, 0.025), (0, D / 2 + 0.01, 0.55), c.steel)
    for x in (-1.4, -0.5, 0.5, 1.4):
        tube('Pull', [(x - 0.1, D / 2 + 0.02, 0.78), (x - 0.1, D / 2 + 0.05, 0.78), (x + 0.1, D / 2 + 0.05, 0.78), (x + 0.1, D / 2 + 0.02, 0.78)], 0.009, c.gold)
    # a rounded little till, its screen toward the staff and a small display toward the customer
    rx, top = 0.45, 1.04
    box('TillBase', (0.38, 0.34, 0.1), (rx, 0.04, top + 0.05), c.navy, bevel=0.035, seg=3)
    box('TillDrawer', (0.3, 0.012, 0.035), (rx, 0.212, top + 0.04), c.steel, bevel=0.005)
    box('TillScreen', (0.32, 0.035, 0.24), (rx, 0.0, top + 0.25), c.navy, bevel=0.03, seg=3, rot=(R(-18), 0, 0))
    box('TillScreenFace', (0.27, 0.01, 0.19), (rx, 0.019, top + 0.256), mat('ScreenGlow', '#BFE3F2', 0.3, emit=0.8), bevel=0.01, rot=(R(-18), 0, 0))
    cyl('TillNeck', 0.03, 0.08, (rx, 0.0, top + 0.12), c.navy, n=12)
    for i in range(4):
        for j in range(3):
            box('TillKey', (0.03, 0.03, 0.014), (rx - 0.06 + i * 0.04, 0.09 + j * 0.04, top + 0.102), (c.cream, c.gold, c.red)[(i + j) % 3], bevel=0.005)
    tube('TillStalk', [(rx + 0.12, -0.1, top + 0.08), (rx + 0.12, -0.14, top + 0.2)], 0.012, c.navy)
    box('TillCustomer', (0.17, 0.03, 0.075), (rx + 0.12, -0.15, top + 0.23), c.navy, bevel=0.012, rot=(R(15), 0, 0))
    box('TillCustomerFace', (0.14, 0.008, 0.05), (rx + 0.12, -0.166, top + 0.226), mat('ScreenGlow', '#BFE3F2', 0.3, emit=0.8), rot=(R(15), 0, 0))
    box('CardReader', (0.09, 0.14, 0.03), (rx + 0.42, -0.16, top + 0.035), c.navy, bevel=0.012, rot=(R(18), 0, 0))
    # a glass dessert case at the left end
    dx = -1.42
    box('CaseBase', (0.98, 0.62, 0.05), (dx, 0, top + 0.025), c.cream, bevel=0.018)
    box('CaseGlass', (0.92, 0.56, 0.44), (dx, 0, top + 0.27), c.glass, bevel=0.12, seg=4)
    box('CaseShelf', (0.84, 0.48, 0.014), (dx, 0, top + 0.25), c.white, bevel=0.004)
    box('CaseCap', (0.7, 0.4, 0.03), (dx, 0.02, top + 0.5), c.navy, bevel=0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube('CasePost', [(dx + sx * 0.44, sy * 0.26, top + 0.05), (dx + sx * 0.44, sy * 0.26, top + 0.44)], 0.01, c.steel)
    cols = (c.pink, c.brown, c.yellow)
    for i in range(3):
        for (z, y) in ((top + 0.07, -0.06), (top + 0.277, 0.02)):
            donut('Donut', 0.05, 0.026, (dx - 0.26 + i * 0.26, y, z), cols[(i + (z > top + 0.2)) % 3], n=14)
            donut('DonutBase', 0.05, 0.024, (dx - 0.26 + i * 0.26, y, z - 0.008), c.caramel, n=14)
        cyl('CakeStand', 0.07, 0.01, (dx - 0.26 + i * 0.26, 0.15, top + 0.262), c.white, n=16)
        sphere('Cupcake', 0.045, (dx - 0.26 + i * 0.26, 0.15, top + 0.31), cols[i], sub=2, scale=(1, 1, 0.8))
        cyl('CupcakeCase', 0.035, 0.045, (dx - 0.26 + i * 0.26, 0.15, top + 0.285), c.caramel, n=12, r2=0.045)


def boards():
    """Hangs from z = 0 (the ceiling). Cell_1..Cell_10 are the ten light panels, top then bottom in each box."""
    c = P()
    cell = mat('CellGlow', '#FFF2D2', 0.5, emit=1.6)
    dots = mat('DotMatrix', '#FFFFFF', 0.5, image=lib.tile_image('dots', (0.42, 0.26, 0.06), (0.42, 0.26, 0.06), n=8, grout=(0.03, 0.03, 0.04), gw=17, jitter=0.15))
    bw, bh, bd, gap, n, sw, sh, drop = 0.62, 0.86, 0.12, 0.05, 5, 0.95, 0.42, 0.5
    total = n * bw + n * gap + sw
    x0 = -total / 2
    tube('Rail', [(x0 + 0.02, 0, -drop + 0.06), (x0 + total - 0.02, 0, -drop + 0.06)], 0.022, c.steel)
    k = 0
    for i in range(n):
        cx = x0 + bw / 2 + i * (bw + gap)
        box('Board%d' % i, (bw, bd, bh), (cx, 0, -drop - bh / 2), c.navy, bevel=0.04, seg=3)
        for j in range(2):
            k += 1
            box('Cell_%d' % k, (bw - 0.09, 0.02, bh / 2 - 0.075), (cx, -bd / 2 - 0.002, -drop - bh / 4 - 0.008 - j * (bh / 2 - 0.016)), cell, bevel=0.014)
        for s in (-1, 1):
            tube('Rod', [(cx + s * 0.2, 0, 0), (cx + s * 0.2, 0, -drop)], 0.012, c.steel)
            cyl('RodPlate', 0.045, 0.016, (cx + s * 0.2, 0, -0.008), c.steel, n=14)
            cyl('RodCollar', 0.026, 0.05, (cx + s * 0.2, 0, -drop + 0.06), c.gold, n=12)
        cyl('BoardStud', 0.012, 0.01, (cx, -bd / 2 - 0.002, -drop - bh / 2), c.gold, n=8, rot=(PI / 2, 0, 0))
    sx = x0 + total - sw / 2
    box('Screen', (sw, bd, sh), (sx, 0, -drop - sh / 2), c.black, bevel=0.035, seg=3)
    box('ScreenDots', (sw - 0.08, 0.02, sh - 0.08), (sx, -bd / 2 - 0.002, -drop - sh / 2), dots, uv=5.0)
    for s in (-1, 1):
        tube('Rod', [(sx + s * 0.3, 0, 0), (sx + s * 0.3, 0, -drop)], 0.012, c.steel)
        cyl('RodPlate', 0.045, 0.016, (sx + s * 0.3, 0, -0.008), c.steel, n=14)
    arches('RailArches', 0.2, 0.03, c.gold, (x0 + 2 * (bw + gap) + bw / 2, 0, -drop + 0.03), n=24)


def passwall():
    """Dining side is -Y. HeatGlow_1/2 are the lamp glows; TicketRail takes the order tickets."""
    c = P()
    Wd, H, T = 3.3, 2.72, 0.16
    oa, ob, za, zb = -1.05, 1.05, 1.05, 2.0
    tile = mat('RedTile', '#FFFFFF', 0.4, image=lib.tile_image('redtile', (0.86, 0.2, 0.13), (0.8, 0.17, 0.11), n=4, grout=(0.97, 0.7, 0.6), gw=3, jitter=0.03))
    heat = mat('HeatGlow', '#FFB25E', 0.4, emit=4.0)
    box('Plinth', (Wd, T + 0.04, 0.14), (0, T / 2, 0.07), c.navy, bevel=0.02)
    box('Lower', (Wd, T, za - 0.14), (0, T / 2, (za + 0.14) / 2), tile, uv=1 / 0.6)
    for s in (-1, 1):
        box('Pier', (Wd / 2 - ob, T, zb - za), (s * (ob + (Wd / 2 - ob) / 2), T / 2, (za + zb) / 2), c.cream)
        box('Jamb', (0.07, T + 0.05, zb - za), (s * (ob + 0.01), T / 2, (za + zb) / 2), c.steel, bevel=0.012)
    box('Upper', (Wd, T, H - zb), (0, T / 2, (H + zb) / 2), c.cream)
    box('Head', (ob - oa + 0.16, T + 0.05, 0.07), (0, T / 2, zb + 0.01), c.steel, bevel=0.012)
    box('Crown', (Wd, T + 0.1, 0.14), (0, T / 2 - 0.02, H - 0.07), c.navy, bevel=0.035, seg=3)
    box('Sill', (ob - oa + 0.34, 0.56, 0.05), (0, T / 2 - 0.06, za), c.steel, bevel=0.015)
    for x in (oa + 0.1, ob - 0.1):
        prism('SillBracket', [(0, 0), (0.22, 0), (0, -0.2)], 0.04, c.steel, loc=(x, 0, za - 0.03), plane='XZ', rot=(0, 0, -PI / 2))
    arches('PassArches', 0.44, 0.045, c.gold, (0, -0.022, zb + 0.16), n=32)
    tube('TicketRail', [(oa + 0.06, -0.06, zb - 0.07), (ob - 0.06, -0.06, zb - 0.07)], 0.02, c.steel)
    for x in (oa + 0.06, 0, ob - 0.06):
        tube('RailArm', [(x, 0.0, zb - 0.03), (x, -0.06, zb - 0.07)], 0.011, c.steel)
    for x in (oa + 0.06, ob - 0.06):
        sphere('RailEnd', 0.03, (x, -0.06, zb - 0.07), c.gold, sub=2)
    for k, x in enumerate((-0.5, 0.5)):
        tube('HeatCord', [(x, 0.2, zb + 0.0), (x, 0.2, zb - 0.2)], 0.01, c.dark)
        lathe('HeatShade', [(0.035, zb - 0.19), (0.06, zb - 0.22), (0.17, zb - 0.37), (0.18, zb - 0.39)], c.orange, n=24, caps=False, loc=(x, 0.2, 0))
        cyl('HeatCap', 0.04, 0.04, (x, 0.2, zb - 0.19), c.dark, n=14)
        sphere('HeatGlow_%d' % (k + 1), 0.06, (x, 0.2, zb - 0.36), heat, sub=2)
    # the kitchen behind
    kd = 1.25
    box('KFloor', (Wd, kd, 0.04), (0, T + kd / 2, 0.02), c.grey)
    box('KBack', (Wd, 0.06, H), (0, T + kd, H / 2), mat('KitchenWall', '#DADCDD', 0.4))
    for s in (-1, 1):
        box('KSide', (0.06, kd, H), (s * (Wd / 2 - 0.03), T + kd / 2, H / 2), c.cream)
    box('KTable', (1.5, 0.6, 0.05), (0.7, T + 0.45, 0.9), c.steel, bevel=0.012)
    for sx in (-0.68, 0.68):
        for sy in (-0.24, 0.24):
            cyl('KLeg', 0.02, 0.88, (0.7 + sx, T + 0.45 + sy, 0.44), c.steel, n=10)
    box('KUnderShelf', (1.4, 0.5, 0.02), (0.7, T + 0.45, 0.3), c.steel)
    box('Fryer', (0.8, 0.62, 0.92), (-0.95, T + 0.48, 0.46), c.steel, bevel=0.03)
    box('FryerOil', (0.7, 0.4, 0.02), (-0.95, T + 0.44, 0.925), mat('Oil', '#E8A21C', 0.2))
    box('FryerBack', (0.8, 0.08, 0.3), (-0.95, T + 0.76, 1.07), c.steel, bevel=0.02)
    for k, x in enumerate((-1.13, -0.77)):
        box('Basket%d' % k, (0.28, 0.32, 0.1), (x, T + 0.44, 0.96), c.dark, bevel=0.02)
        tube('BasketHandle%d' % k, [(x, T + 0.3, 1.0), (x, T + 0.12, 1.12), (x, T + 0.02, 1.12)], 0.012, c.black)
        cyl('FryerKnob%d' % k, 0.03, 0.03, (x, T + 0.165, 0.7), c.red, n=14, rot=(PI / 2, 0, 0))
    box('FryerPanel', (0.7, 0.01, 0.16), (-0.95, T + 0.166, 0.7), c.dark)
    box('KShelf', (2.6, 0.32, 0.025), (0, T + kd - 0.18, 1.72), c.steel)
    for x in (-1.1, 0, 1.1):
        prism('KShelfBracket', [(0, 0), (0.28, 0), (0, -0.22)], 0.03, c.steel, loc=(x, T + kd - 0.03, 1.71), plane='XZ', rot=(0, 0, -PI / 2))
    for k, (x, r, h) in enumerate(((-0.9, 0.13, 0.2), (-0.55, 0.1, 0.16))):
        cyl('Pot%d' % k, r, h, (x, T + kd - 0.18, 1.735 + h / 2), c.steel, n=20, bevel=0.012)
        tube('PotHandle%d' % k, [(x - r, T + kd - 0.18, 1.735 + h * 0.8), (x - r - 0.05, T + kd - 0.18, 1.735 + h * 0.8)], 0.012, c.black)
    for k in range(4):
        box('BoxStack%d' % k, (0.26, 0.22, 0.07), (0.3 + (k % 2) * 0.02, T + kd - 0.18, 1.77 + k * 0.072), c.cream if k % 2 else c.red, bevel=0.01)
    for k, m in enumerate((c.red, c.yellow, c.white)):
        lathe('Bottle%d' % k, [(0.04, 1.735), (0.04, 1.88), (0.015, 1.93), (0.012, 1.97)], m, n=14, loc=(0.85 + k * 0.13, T + kd - 0.18, 0))
    tube('ToolRail', [(-0.3, T + kd - 0.05, 1.5), (1.2, T + kd - 0.05, 1.5)], 0.01, c.steel)
    for k, x in enumerate((-0.1, 0.25, 0.6, 0.95)):
        tube('Tool%d' % k, [(x, T + kd - 0.06, 1.5), (x, T + kd - 0.06, 1.2)], 0.008, c.steel)
        if k % 2:
            sphere('Ladle%d' % k, 0.045, (x, T + kd - 0.07, 1.17), c.steel, sub=1, scale=(1, 0.6, 1))
        else:
            box('Spatula%d' % k, (0.08, 0.008, 0.1), (x, T + kd - 0.06, 1.16), c.steel, bevel=0.003)


def chair():
    c = P()
    prism('Seat', rrect(0.44, 0.42, 0.1, n=6, x0=-0.22, y0=-0.21), 0.035, c.red, loc=(0, 0, 0.45), plane='XY', bevel=0.014)
    box('SeatLip', (0.36, 0.05, 0.04), (0, -0.195, 0.442), c.red, bevel=0.019, seg=3)
    box('Spine', (0.3, 0.06, 0.12), (0, 0.2, 0.49), c.red, bevel=0.028, seg=3)
    e = empty('Back', (0, 0.215, 0.5), (R(-12), 0, 0))
    frame('BackShell', rrect(0.42, 0.42, 0.13, n=6, x0=-0.21, y0=0.0), rrect(0.15, 0.04, 0.02, n=6, x0=-0.075, y0=0.07), 0.028, c.red, parent=e)
    arches('BackArches', 0.12, 0.006, c.gold, (0, -0.016, 0.2), n=20, parent=e)
    arches('BackArchesRear', 0.12, 0.006, c.gold, (0, 0.016, 0.2), rot=(0, 0, PI), n=20, parent=e)
    for sx in (-1, 1):
        for sy in (-1, 1):
            tube('Leg', [(sx * 0.16, sy * 0.15, 0.435), (sx * 0.21, sy * 0.2, 0.0)], 0.012, c.steel)
            cyl('Foot', 0.016, 0.02, (sx * 0.21, sy * 0.2, 0.01), c.dark, n=10)
        tube('SideBrace', [(sx * 0.19, -0.18, 0.2), (sx * 0.19, 0.18, 0.2)], 0.008, c.steel)
    tube('CrossBrace', [(-0.19, 0.0, 0.2), (0.19, 0.0, 0.2)], 0.008, c.steel)
    box('SeatPlate', (0.3, 0.28, 0.012), (0, 0, 0.428), c.steel, bevel=0.004)


def corkboard():
    """Faces -Y, the wall is at y = 0. Pin_1..3 are the pushpins."""
    c = P()
    Wd, H = 1.2, 0.85
    cork = mat('Cork', '#FFFFFF', 0.9, image=speckle_image('cork', (0.76, 0.5, 0.26), 0.1))
    frame('Frame', rrect(Wd, H, 0.1, n=8, x0=-Wd / 2, y0=-H / 2), rrect(Wd - 0.14, H - 0.14, 0.045, n=8, x0=-Wd / 2 + 0.07, y0=-H / 2 + 0.07), 0.05, c.navy, loc=(0, -0.03, 0))
    frame('FrameLine', rrect(Wd - 0.13, H - 0.13, 0.05, n=8, x0=-Wd / 2 + 0.065, y0=-H / 2 + 0.065), rrect(Wd - 0.16, H - 0.16, 0.036, n=8, x0=-Wd / 2 + 0.08, y0=-H / 2 + 0.08), 0.056, c.gold, loc=(0, -0.03, 0))
    prism('Cork', rrect(Wd - 0.12, H - 0.12, 0.05, n=8, x0=-Wd / 2 + 0.06, y0=-H / 2 + 0.06), 0.02, cork, loc=(0, -0.018, 0), plane='XZ', uv=2.0)
    box('BackBoard', (Wd - 0.04, 0.01, H - 0.04), (0, -0.005, 0), c.wood2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('Screw', 0.014, 0.008, (sx * (Wd / 2 - 0.045), -0.057, sy * (H / 2 - 0.045)), c.gold, n=8, rot=(PI / 2, 0, 0))
    for k, (x, z, m) in enumerate(((-0.36, 0.2, c.red), (0.05, -0.02, c.yellow), (0.38, 0.16, c.navy2))):
        e = empty('Pin_%d' % (k + 1), (x, -0.028, z))
        cyl('PinNeedle', 0.003, 0.03, (0, -0.008, 0), c.steel, n=6, rot=(PI / 2, 0, 0), parent=e)
        cyl('PinCollar', 0.012, 0.012, (0, -0.014, 0), m, n=12, rot=(PI / 2, 0, 0), parent=e)
        sphere('PinHead', 0.02, (0, -0.032, 0), m, sub=2, scale=(1, 0.75, 1), parent=e)
    arches('BoardArches', 0.045, 0.006, c.gold, (0, -0.058, -H / 2 + 0.012), n=16)


def tablenumber():
    c = P()
    lathe('Base', [(0.062, 0), (0.062, 0.008), (0.052, 0.016), (0.018, 0.03), (0.009, 0.042)], c.steel, n=24)
    cyl('Rod', 0.005, 0.1, (0, 0, 0.09), c.steel, n=10)
    box('Clip', (0.026, 0.02, 0.014), (0, 0, 0.14), c.steel, bevel=0.004)
    e = empty('Plate', (0, 0, 0.142))
    frame('PlateRim', rrect(0.124, 0.134, 0.032, n=6, x0=-0.062, y0=0), rrect(0.096, 0.096, 0.02, n=6, x0=-0.048, y0=0.026), 0.014, c.red, parent=e)
    prism('PlateFace', rrect(0.1, 0.1, 0.022, n=6, x0=-0.05, y0=0.024), 0.008, c.cream, plane='XZ', parent=e)
    arches('PlateArches', 0.017, 0.003, c.gold, (0, -0.0075, 0.005), n=14, parent=e)
    arches('PlateArchesRear', 0.017, 0.003, c.gold, (0, 0.0075, 0.005), rot=(0, 0, PI), n=14, parent=e)


def plant():
    c = P()
    rnd = random.Random(4)
    lathe('Pot', [(0.15, 0.0), (0.17, 0.02), (0.2, 0.34), (0.215, 0.36), (0.215, 0.4), (0.19, 0.4), (0.18, 0.36)], c.red, n=28)
    cyl('PotBand', 0.212, 0.03, (0, 0, 0.3), c.gold, n=28)
    cyl('Soil', 0.185, 0.02, (0, 0, 0.365), c.brown, n=24)
    arches('PotArches', 0.12, 0.01, c.gold, (0, -0.182, 0.1), rot=(R(5.4), 0, 0), n=20)
    for k in range(13):
        a = k * 2.4 + rnd.uniform(-0.2, 0.2)
        lean = 0.15 + 0.65 * (k / 12)
        L = rnd.uniform(0.42, 0.62)
        tip = (math.sin(lean) * L * math.cos(a), math.sin(lean) * L * math.sin(a), 0.37 + math.cos(lean) * L)
        tube('Stem%d' % k, [(0.03 * math.cos(a), 0.03 * math.sin(a), 0.37), tip], 0.01, c.leaf2)
        sphere('Leaf%d' % k, 0.16, tip, c.green if k % 3 else c.leaf2, sub=2, scale=(0.62, 0.16, 1.0), rot=(lean * 0.9, 0, a - PI / 2))


def streetlamp():
    c = P()
    lathe('Foot', [(0.24, 0), (0.24, 0.06), (0.16, 0.12), (0.12, 0.42), (0.085, 0.5)], c.navy, n=20)
    cyl('Post', 0.07, 3.3, (0, 0, 2.1), c.navy, n=16)
    for z in (0.62, 1.6, 3.5):
        cyl('Collar', 0.1, 0.09, (0, 0, z), c.gold if z < 1 else c.navy, n=16, bevel=0.025)
    tube('Arm', [(0, 0, 3.6)] + [(-0.55 + 0.55 * math.cos(a), 0, 3.75 + 0.55 * math.sin(a)) for a in [R(d) for d in range(0, 181, 15)]], 0.045, c.navy)
    tube('Scroll', [(0, 0, 3.2), (-0.25, 0, 3.35), (-0.35, 0, 3.6)], 0.02, c.gold)
    cyl('ShadeCap', 0.1, 0.1, (-1.1, 0, 3.7), c.navy, n=16, r2=0.06)
    lathe('Shade', [(0.07, 3.68), (0.2, 3.6), (0.24, 3.52)], c.gold, n=24, caps=False, loc=(-1.1, 0, 0))
    sphere('Globe', 0.2, (-1.1, 0, 3.43), mat('LampGlow', '#FFE2A6', 0.4, emit=3.5), sub=2)
    sphere('Finial', 0.08, (0, 0, 3.78), c.gold, sub=2)
    arches('PostArches', 0.16, 0.014, c.gold, (0, -0.072, 1.0), n=20)


def recycling():
    """Flap swings in about its top edge."""
    c = P()
    Wd, D, H = 0.66, 0.52, 1.12
    box('Kick', (Wd - 0.06, D - 0.06, 0.07), (0, 0, 0.035), c.steel, bevel=0.01)
    box('Body', (Wd, D, H - 0.07), (0, 0, 0.07 + (H - 0.07) / 2), c.red, bevel=0.05, seg=3)
    box('FlapFrame', (0.46, 0.02, 0.3), (0, -D / 2 - 0.004, 0.83), c.navy, bevel=0.03, seg=3)
    e = empty('Flap', (0, -D / 2 - 0.012, 0.955))
    box('FlapPanel', (0.4, 0.014, 0.24), (0, 0, -0.125), c.navy2, bevel=0.012, parent=e)
    box('FlapPlate', (0.2, 0.006, 0.09), (0, -0.009, -0.11), c.cream, bevel=0.006, parent=e)
    tube('FlapHinge', [(-0.2, 0, 0), (0.2, 0, 0)], 0.01, c.steel, parent=e)
    arches('BinArches', 0.26, 0.016, c.gold, (0, -D / 2 - 0.012, 0.3), n=28)
    # the tray shelf on top
    prism('Shelf', rrect(Wd + 0.04, D + 0.04, 0.06, n=6, x0=-Wd / 2 - 0.02, y0=-D / 2 - 0.02), 0.03, c.navy, loc=(0, 0, H + 0.015), plane='XY', bevel=0.01)
    tube('ShelfRail', [(-Wd / 2, -D / 2 + 0.02, H + 0.03), (-Wd / 2, -D / 2 + 0.02, H + 0.1), (-Wd / 2, D / 2, H + 0.1), (Wd / 2, D / 2, H + 0.1), (Wd / 2, -D / 2 + 0.02, H + 0.1), (Wd / 2, -D / 2 + 0.02, H + 0.03)], 0.012, c.steel)
    for (x, y) in ((-Wd / 2, D / 2), (Wd / 2, D / 2)):
        tube('RailPost', [(x, y, H + 0.03), (x, y, H + 0.1)], 0.012, c.steel)
    box('SideVent', (0.02, 0.3, 0.16), (Wd / 2 + 0.002, 0, 0.3), c.red2, bevel=0.008)
    for k in range(4):
        box('SideSlat', (0.022, 0.26, 0.012), (Wd / 2 + 0.004, 0, 0.25 + k * 0.035), c.dark)


BUILD = {
    'A3': (signpost, 'A3_signpost', dict(views=((-0.5, -1, 0.3), (0.9, -0.7, 0.3)))),
    'A5': (counter, 'A5_counter', dict(views=((-0.6, -1, 0.5), (0.7, 1, 0.5)), fill=0.85)),
    'A6': (boards, 'A6_boards', dict(views=((-0.5, -1, 0.15), (0.6, -1, -0.2)), ground=False, fill=0.85)),
    'A7': (passwall, 'A7_pass', dict(views=((-0.5, -1, 0.35), (0.6, -1, 0.9)), fill=0.9)),
    'B4': (chair, 'B4_chair', dict(views=((-0.7, -1, 0.45), (0.8, 0.9, 0.4)))),
    'B5': (corkboard, 'B5_corkboard', dict(views=((-0.5, -1, 0.2), (0.9, -0.5, 0.2)), ground=False)),
    'C4': (tablenumber, 'C4_tablenumber', dict(views=((-0.5, -1, 0.35), (0.9, -0.6, 0.3)))),
    'F2': (plant, 'F2_plant', dict()),
    'F3': (streetlamp, 'F3_streetlamp', dict(views=((-0.3, -1, 0.25), (0.9, -0.6, 0.2)))),
    'F6': (recycling, 'F6_recycling', dict()),
}
run(BUILD)
