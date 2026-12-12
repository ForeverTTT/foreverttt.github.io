"""Batch 2b: D1 photo frame, D2 soda fountain, D3 sauce pumps, D4 flag picks, D5 wall clock, D6 time clock,
D7 card rack, D8 order ticket, D9 recipe box.

    blender -b --factory-startup -P batch2b.py -- <out_dir> <names|ALL>
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *


def photoframe():
    """Stands on z = 0 and leans back. Photo is the blank picture; Rosette is the ribbon in the corner."""
    c = P()
    Wd, H = 0.2, 0.27
    e = empty('Frame', (0, 0, 0), (R(-10), 0, 0))
    frame('FrameRim', rrect(Wd, H, 0.032, n=6, x0=-Wd / 2, y0=0), rrect(Wd - 0.052, H - 0.052, 0.012, n=6, x0=-Wd / 2 + 0.026, y0=0.026), 0.024, c.gold, parent=e)
    frame('FrameLine', rrect(Wd - 0.044, H - 0.044, 0.016, n=6, x0=-Wd / 2 + 0.022, y0=0.022), rrect(Wd - 0.056, H - 0.056, 0.01, n=6, x0=-Wd / 2 + 0.028, y0=0.028), 0.027, c.line, parent=e)
    box('Back', (Wd - 0.012, 0.006, H - 0.012), (0, 0.011, H / 2), c.navy, parent=e)
    box('Photo', (Wd - 0.048, 0.004, H - 0.048), (0, 0.005, H / 2), c.paper, parent=e)
    box('Glass', (Wd - 0.048, 0.002, H - 0.048), (0, -0.003, H / 2), mat('ClearGlass', '#F2F8FB', 0.05, alpha=0.14), parent=e)
    arches('FrameArches', 0.017, 0.003, c.red, (0, -0.0125, 0.0045), n=14, parent=e)
    leg = empty('Leg', (0, 0.015, H * 0.76), (R(27), 0, 0), parent=e)
    prism('LegStrut', [(-0.03, 0), (0.03, 0), (0.022, -0.21), (-0.022, -0.21)], 0.006, c.caramel, plane='XZ', bevel=0.002, parent=leg)
    box('LegHinge', (0.07, 0.01, 0.016), (0, 0.0, 0.0), c.steel, parent=leg)
    ro = empty('Rosette', (Wd / 2 - 0.022, -0.014, H - 0.026), parent=e)
    for k, a in enumerate((-22, 16)):
        prism('RosetteTail%d' % k, [(-0.011, 0), (0.011, 0), (0.011, -0.062), (0, -0.05), (-0.011, -0.062)], 0.002, c.red2, plane='XZ', rot=(0, R(a), 0), parent=ro)
    for k in range(12):
        a = 2 * PI * k / 12
        sphere('RosettePetal', 0.0095, (0.027 * math.cos(a), -0.003, 0.027 * math.sin(a)), c.red, sub=1, scale=(1, 0.5, 1), parent=ro)
    cyl('RosetteDisc', 0.027, 0.006, (0, -0.004, 0), c.red, n=20, rot=(PI / 2, 0, 0), parent=ro)
    cyl('RosetteCentre', 0.014, 0.008, (0, -0.007, 0), c.gold, n=16, rot=(PI / 2, 0, 0), parent=ro)


def sodafountain():
    """Tap_1..Tap_7 are the seven levers, each pivoting at its top."""
    c = P()
    Wd, D = 0.78, 0.6
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('Foot', 0.03, 0.03, (sx * (Wd / 2 - 0.07), sy * (D / 2 - 0.07), 0.015), c.dark, n=12)
    box('Base', (Wd, D, 0.16), (0, 0, 0.1), c.red, bevel=0.045, seg=3)
    box('Tray', (0.64, 0.22, 0.025), (0, -D / 2 + 0.14, 0.19), c.steel, bevel=0.006)
    for i in range(14):
        box('TrayBar', (0.008, 0.19, 0.006), (-0.29 + i * 0.0446, -D / 2 + 0.14, 0.205), c.dark)
    box('Column', (Wd - 0.04, 0.32, 0.42), (0, D / 2 - 0.18, 0.38), c.steel, bevel=0.02)
    box('Splash', (Wd - 0.08, 0.01, 0.34), (0, D / 2 - 0.345, 0.38), mat('SteelBrushed', '#C9C8C2', 0.5, 1.0))
    box('Hood', (Wd, D - 0.04, 0.25), (0, 0, 0.705), c.red, bevel=0.075, seg=4)
    box('HoodLid', (0.46, 0.3, 0.02), (0, 0.04, 0.835), c.steel, bevel=0.008)
    sphere('HoodKnob', 0.022, (0, 0.04, 0.855), c.dark, sub=2)
    arches('HoodArches', 0.13, 0.012, c.gold, (0, -(D - 0.04) / 2 - 0.004, 0.668), n=28)
    box('ValveBar', (0.72, 0.15, 0.075), (0, -0.19, 0.545), c.black, bevel=0.02)
    cols = (c.red, c.orange, c.yellow, c.leaf2, c.blue, c.purple, c.white)
    for i in range(7):
        x = -0.3 + i * 0.1
        cyl('ButtonRing%d' % (i + 1), 0.034, 0.012, (x, -0.268, 0.548), c.steel, n=18, rot=(PI / 2, 0, 0))
        cyl('Button_%d' % (i + 1), 0.027, 0.02, (x, -0.274, 0.548), cols[i], n=18, rot=(PI / 2, 0, 0), bevel=0.005)
        cyl('Nozzle%d' % (i + 1), 0.02, 0.06, (x, -0.2, 0.48), c.dark, n=12, r2=0.014)
        e = empty('Tap_%d' % (i + 1), (x, -0.245, 0.508))
        box('TapLever', (0.032, 0.008, 0.12), (0, 0, -0.06), c.steel, bevel=0.003, parent=e)
        box('TapPad', (0.04, 0.014, 0.03), (0, -0.002, -0.118), c.black, bevel=0.005, parent=e)
    for k in range(5):
        box('SideSlat', (0.012, 0.2, 0.014), (-Wd / 2 - 0.001, 0.08, 0.3 + k * 0.035), c.dark)
    box('Badge', (0.2, 0.008, 0.045), (0, -D / 2 - 0.002, 0.09), c.steel, bevel=0.01)
    for k in range(6):                                             # a stack of paper cups at the side
        lathe('Cup%d' % k, [(0, 0.004), (0.03, 0.0), (0.043, 0.105), (0.046, 0.108), (0.043, 0.111)], c.cream if k < 5 else c.red, n=18, caps=False, loc=(Wd / 2 + 0.085, -0.12, 0.016 * k))


def saucepumps():
    """Pump_1..Pump_4 press straight down."""
    c = P()
    Wd, D = 0.64, 0.22
    box('Plinth', (Wd, D, 0.02), (0, 0, 0.01), c.wood, bevel=0.006)
    box('Skirt', (Wd - 0.012, D - 0.012, 0.075), (0, 0, 0.057), c.navy, bevel=0.012)
    box('Trough', (Wd, D, 0.07), (0, 0, 0.128), c.steel, bevel=0.014)
    box('Well', (Wd - 0.04, D - 0.04, 0.01), (0, 0, 0.16), c.dark)
    arches('TroughArches', 0.05, 0.006, c.gold, (0, -D / 2 + 0.003, 0.032), n=18)
    for s in (-1, 1):
        tube('Handle', [(s * Wd / 2, -0.05, 0.13), (s * (Wd / 2 + 0.03), -0.05, 0.13), (s * (Wd / 2 + 0.03), 0.05, 0.13), (s * Wd / 2, 0.05, 0.13)], 0.007, c.steel)
    for i, m in enumerate((c.red, c.yellow, c.white, c.brown)):
        x = -0.225 + i * 0.15
        cyl('Canister%d' % (i + 1), 0.064, 0.11, (x, 0, 0.175), c.steel, n=22, bevel=0.008)
        cyl('Lid%d' % (i + 1), 0.068, 0.014, (x, 0, 0.236), c.steel, n=22, bevel=0.004)
        e = empty('Pump_%d' % (i + 1), (x, 0, 0.243))
        cyl('PumpStem', 0.008, 0.08, (0, 0, 0.04), c.steel, n=10, parent=e)
        cyl('PumpCollar', 0.018, 0.014, (0, 0, 0.008), c.steel, n=12, parent=e)
        cyl('PumpHead', 0.026, 0.03, (0, 0, 0.09), m, n=16, bevel=0.007, parent=e)
        sphere('PumpKnob', 0.021, (0, 0, 0.116), m, sub=2, scale=(1, 1, 0.7), parent=e)
        tube('PumpSpout', [(0, 0, 0.082), (0, -0.055, 0.082), (0, -0.07, 0.055)], 0.007, c.steel, parent=e)


def flagpicks():
    """Flag_1..Flag_4 turn about their picks."""
    c = P()
    lathe('Cup', [(0, 0), (0.038, 0), (0.046, 0.07), (0.049, 0.075), (0.045, 0.076), (0.037, 0.008), (0, 0.008)], c.red, n=24)
    donut('BandTop', 0.0478, 0.003, (0, 0, 0.07), c.steel, n=24, res=1)
    donut('BandFoot', 0.0385, 0.003, (0, 0, 0.004), c.steel, n=24, res=1)
    arches('CupArches', 0.036, 0.004, c.gold, (0, -0.0415, 0.018), rot=(R(6.5), 0, 0), n=18)
    for k, (a, lean, h, fz) in enumerate(((0.4, 0.2, 0.16, 0.3), (1.9, 0.26, 0.145, 1.5), (3.5, 0.18, 0.17, -0.9), (5.0, 0.3, 0.15, 2.6))):
        base = (0.012 * math.cos(a), 0.012 * math.sin(a), 0.01)
        tip = (base[0] + math.sin(lean) * h * math.cos(a), base[1] + math.sin(lean) * h * math.sin(a), 0.01 + math.cos(lean) * h)
        tube('Pick%d' % (k + 1), [base, tip], 0.0016, c.wood, res=1)
        e = empty('Flag_%d' % (k + 1), tip, (0, 0, fz))
        box('FlagPaper', (0.042, 0.0008, 0.027), (0.021, 0, -0.0135), c.paper, parent=e)
        box('FlagLine', (0.036, 0.001, 0.0012), (0.021, 0, -0.004), c.line, parent=e)


def wallclock():
    """Faces -Y with the wall at y = 0. HandHour / HandMinute / HandSecond turn about the centre (clockwise is negative)."""
    c = P()
    Rr = 0.2
    e = empty('Clock', (0, -0.012, 0), (PI / 2, 0, 0))             # local +z is the front, local +y is up
    lathe('Rim', [(Rr - 0.03, 0.0), (Rr + 0.004, 0.0), (Rr + 0.014, 0.012), (Rr + 0.014, 0.034), (Rr + 0.002, 0.048), (Rr - 0.022, 0.048), (Rr - 0.03, 0.036)], c.red, n=44, closed=True, parent=e)
    cyl('Case', Rr - 0.02, 0.022, (0, 0, 0.011), c.red2, n=44, parent=e)
    cyl('Face', Rr - 0.028, 0.004, (0, 0, 0.024), c.cream, n=44, parent=e)
    for k in range(12):
        a = 2 * PI * k / 12
        big = k % 3 == 0
        box('Tick%d' % k, (0.011 if big else 0.006, 0.04 if big else 0.024, 0.002), ((Rr - (0.058 if big else 0.05)) * math.sin(a), (Rr - (0.058 if big else 0.05)) * math.cos(a), 0.027), c.navy, rot=(0, 0, -a), parent=e)
    hh = empty('HandHour', (0, 0, 0.029), (0, 0, -R(305)), parent=e)
    prism('HandHourBlade', [(-0.008, -0.02), (0.008, -0.02), (0.006, 0.085), (0, 0.098), (-0.006, 0.085)], 0.003, c.navy, plane='XY', parent=hh)
    hm = empty('HandMinute', (0, 0, 0.033), (0, 0, -R(60)), parent=e)
    prism('HandMinuteBlade', [(-0.006, -0.025), (0.006, -0.025), (0.004, 0.125), (0, 0.14), (-0.004, 0.125)], 0.003, c.navy, plane='XY', parent=hm)
    hs = empty('HandSecond', (0, 0, 0.037), (0, 0, -R(200)), parent=e)
    box('HandSecondBlade', (0.003, 0.185, 0.002), (0, 0.055, 0), c.red, parent=hs)
    cyl('HandCap', 0.012, 0.012, (0, 0, 0.037), c.gold, n=16, bevel=0.003, parent=e)
    lathe('Glass', [(Rr - 0.026, 0.04), (Rr - 0.07, 0.052), (0, 0.057)], mat('ClearGlass', '#F2F8FB', 0.05, alpha=0.14), n=44, parent=e)
    arches('RimArches', 0.03, 0.004, c.gold, (0, Rr - 0.027, 0.05), rot=(-PI / 2, 0, 0), n=16, parent=e)
    box('Bracket', (0.06, 0.012, 0.09), (0, -0.006, 0.15), c.steel, bevel=0.004)
    for s in (-1, 1):
        box('Lug', (0.03, 0.02, 0.04), (s * (Rr + 0.012), -0.022, 0), c.brass, bevel=0.006)


def timeclock():
    """Faces -Y, wall at y = 0. Lever swings down about its pivot on the right side."""
    c = P()
    box('Body', (0.26, 0.13, 0.4), (0, -0.065, 0), c.navy, bevel=0.032, seg=3)
    for z in (0.225, -0.225):
        cyl('Ear', 0.032, 0.014, (0, -0.007, z), c.navy, n=18, rot=(PI / 2, 0, 0))
        cyl('EarHole', 0.011, 0.016, (0, -0.007, z + (0.006 if z > 0 else -0.006)), c.dark, n=10, rot=(PI / 2, 0, 0))
    arches('ClockArches', 0.036, 0.005, c.gold, (0, -0.131, 0.155), n=16)
    d = empty('Dial', (0, -0.13, 0.075), (PI / 2, 0, 0))
    cyl('DialRing', 0.072, 0.02, (0, 0, 0.004), c.brass, n=32, bevel=0.005, parent=d)
    cyl('DialFace', 0.06, 0.004, (0, 0, 0.014), c.cream, n=32, parent=d)
    for k in range(12):
        a = 2 * PI * k / 12
        box('DialTick', (0.003, 0.009, 0.001), (0.05 * math.sin(a), 0.05 * math.cos(a), 0.0165), c.navy, rot=(0, 0, -a), parent=d)
    box('DialHour', (0.005, 0.03, 0.002), (0.009, 0.009, 0.018), c.navy, rot=(0, 0, -R(45)), parent=d)
    box('DialMinute', (0.004, 0.044, 0.002), (-0.006, 0.018, 0.02), c.navy, rot=(0, 0, R(18)), parent=d)
    cyl('DialCap', 0.006, 0.006, (0, 0, 0.02), c.brass, n=10, parent=d)
    box('SlotFrame', (0.21, 0.02, 0.04), (0, -0.133, -0.035), c.brass, bevel=0.008)
    box('Slot', (0.18, 0.022, 0.012), (0, -0.134, -0.035), c.black)
    box('Door', (0.2, 0.012, 0.115), (0, -0.131, -0.125), c.navy2, bevel=0.012)
    for k in range(4):
        box('Louvre', (0.11, 0.014, 0.008), (-0.02, -0.132, -0.16 + k * 0.02), c.dark)
    cyl('Keyhole', 0.009, 0.014, (0.075, -0.133, -0.1), c.brass, n=12, rot=(PI / 2, 0, 0))
    for sx in (-1, 1):
        for z in (0.17, -0.17):
            cyl('Rivet', 0.006, 0.006, (sx * 0.108, -0.131, z), c.brass, n=8, rot=(PI / 2, 0, 0))
    cyl('LeverBoss', 0.026, 0.022, (0.136, -0.07, -0.04), c.brass, n=16, rot=(0, PI / 2, 0))
    e = empty('Lever', (0.15, -0.07, -0.04))
    tube('LeverArm', [(0, 0, 0), (0.022, 0, 0.012), (0.022, -0.012, 0.105)], 0.009, c.red, parent=e)
    sphere('LeverKnob', 0.02, (0.022, -0.013, 0.118), c.red, sub=2, parent=e)


def cardrack():
    """Faces -Y, wall at y = 0. Card_1..Card_5 lift straight out of their pockets."""
    c = P()
    Wd, H = 0.2, 0.66
    box('Plate', (Wd, 0.012, H), (0, -0.006, 0), c.steel, bevel=0.004)
    box('Header', (Wd - 0.008, 0.024, 0.1), (0, -0.018, H / 2 - 0.058), c.red, bevel=0.01)
    arches('RackArches', 0.062, 0.006, c.gold, (0, -0.031, H / 2 - 0.09), n=20)
    for s in (-1, 1):
        box('Cheek', (0.008, 0.06, H - 0.14), (s * (Wd / 2 - 0.004), -0.036, -0.06), c.steel, bevel=0.002)
    notch = [(0.012 * math.cos(R(a)), 0.16 + 0.012 * math.sin(R(a))) for a in range(0, -181, -30)]
    card = [(-0.042, 0.004), (-0.038, 0), (0.038, 0), (0.042, 0.004), (0.042, 0.156), (0.038, 0.16)] + notch + [(-0.038, 0.16), (-0.042, 0.156)]
    for i in range(5):
        z = 0.14 - i * 0.105
        box('Lip%d' % i, (Wd - 0.016, 0.006, 0.075), (0, -0.058, z - 0.015), c.steel, bevel=0.002, rot=(R(14), 0, 0))
        box('Shelf%d' % i, (Wd - 0.016, 0.05, 0.006), (0, -0.035, z - 0.052), c.steel)
        e = empty('Card_%d' % (i + 1), (0, -0.03, z - 0.048), (R(8), 0, 0))
        prism('CardPaper', card, 0.0025, c.paper, plane='XZ', parent=e)
        box('CardLine', (0.066, 0.003, 0.0016), (0, 0, 0.138), c.line, parent=e)
    for (x, z) in ((-0.08, H / 2 - 0.02), (0.08, H / 2 - 0.02), (-0.08, -H / 2 + 0.02), (0.08, -H / 2 + 0.02)):
        cyl('Screw', 0.007, 0.006, (x, -0.013 if z < 0 else -0.031, z), c.brass, n=8, rot=(PI / 2, 0, 0))


def ticket():
    """Hangs from its top edge at the origin; scale Z for a longer or shorter slip."""
    c = P()
    w, L, nx, ny = 0.075, 0.2, 20, 14

    def P3(x, t, off=0.0):
        return (x, -0.03 * t * t - off, -L * t)

    bm = bmesh.new()
    vs = []
    for j in range(ny + 1):
        t = j / ny
        row = []
        for i in range(nx + 1):
            p = P3(-w / 2 + w * i / nx, t)
            row.append(bm.verts.new((p[0], p[1], p[2] - (0.005 if (j == ny and i % 2) else 0))))
        vs.append(row)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    finish(bm, 'Ticket', c.paper, smooth=180)

    def strip(name, t0, t1, x0, x1, m):
        b2 = bmesh.new()
        q = [b2.verts.new(P3(x, t, 0.0004)) for (x, t) in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))]
        b2.faces.new(q)
        return finish(b2, name, m, smooth=None)

    strip('TicketHead', 0.07, 0.085, -w / 2 + 0.008, w / 2 - 0.008, c.line)
    for k in range(6):
        t = 0.2 + k * 0.1
        strip('TicketRule%d' % k, t, t + 0.012, -w / 2 + 0.008, w / 2 - (0.008 if k % 2 else 0.022), mat('Rule', '#E6D7B4', 0.8))
    box('Clip', (0.034, 0.014, 0.018), (0, 0, 0.002), c.steel, bevel=0.004)
    cyl('ClipSpring', 0.006, 0.036, (0, 0, 0.012), c.steel, n=8, rot=(0, PI / 2, 0))


def recipebox():
    """Lid swings back about its rear edge (negative X rotation); Latch flips up; Card_1..3 stand inside."""
    c = P()
    Wd, D, H, t = 0.16, 0.11, 0.075, 0.006
    box('Floor', (Wd, D, t), (0, 0, t / 2), c.navy, bevel=0.002)
    for s in (-1, 1):
        box('WallX', (t, D, H), (s * (Wd / 2 - t / 2), 0, H / 2), c.navy, bevel=0.002)
        box('WallY', (Wd, t, H), (0, s * (D / 2 - t / 2), H / 2), c.navy, bevel=0.002)
    box('Lining', (Wd - 2 * t, D - 2 * t, 0.002), (0, 0, t + 0.001), c.red2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl('Foot', 0.008, 0.004, (sx * 0.06, sy * 0.038, -0.002), c.brass, n=10)
    box('Hasp', (0.04, 0.004, 0.016), (0, -D / 2 - 0.002, H - 0.022), c.gold, bevel=0.0015)
    cyl('HaspPin', 0.004, 0.008, (0, -D / 2 - 0.006, H - 0.022), c.gold, n=8, rot=(PI / 2, 0, 0))
    for x in (-0.05, 0.05):
        cyl('Hinge', 0.004, 0.024, (x, D / 2 + 0.003, H), c.brass, n=8, rot=(0, PI / 2, 0))
    lid = empty('Lid', (0, D / 2 + 0.003, H))
    box('LidTop', (Wd + 0.012, D + 0.012, t), (0, -D / 2 - 0.003, 0.024), c.navy, bevel=0.0025, parent=lid)
    box('LidFront', (Wd + 0.012, 0.005, 0.028), (0, -D - 0.0055, 0.011), c.navy, bevel=0.002, parent=lid)
    for s in (-1, 1):
        box('LidSide', (0.005, D + 0.012, 0.028), (s * (Wd / 2 + 0.0035), -D / 2 - 0.003, 0.011), c.navy, bevel=0.002, parent=lid)
    box('LidBack', (Wd + 0.012, 0.005, 0.02), (0, 0.0005, 0.015), c.navy, bevel=0.002, parent=lid)
    arches('LidArches', 0.045, 0.002, c.gold, (0, -D / 2 - 0.026, 0.028), rot=(-PI / 2, 0, 0), n=18, parent=lid)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sphere('LidStud', 0.004, (sx * (Wd / 2 - 0.008), -D / 2 - 0.003 + sy * (D / 2 - 0.008), 0.027), c.gold, sub=1, scale=(1, 1, 0.6), parent=lid)
    latch = empty('Latch', (0, -D - 0.009, 0.0), parent=lid)
    box('LatchPlate', (0.03, 0.004, 0.034), (0, 0, -0.012), c.gold, bevel=0.0015, parent=latch)
    cyl('LatchRing', 0.006, 0.006, (0, -0.001, -0.022), c.brass, n=10, rot=(PI / 2, 0, 0), parent=latch)
    for k in range(3):
        tx = -0.055 + k * 0.04
        pts = [(-0.07, 0), (0.07, 0), (0.07, 0.056), (tx + 0.036, 0.056), (tx + 0.032, 0.066), (tx + 0.004, 0.066), (tx, 0.056), (-0.07, 0.056)]
        e = empty('Card_%d' % (k + 1), (0, -0.022 + k * 0.022, t + 0.002), (R(-7), 0, 0))
        prism('CardPaper', pts, 0.0016, c.paper, plane='XZ', parent=e)
        box('CardLine', (0.12, 0.002, 0.001), (0, 0, 0.046), c.line, parent=e)

    def pose():
        bpy.data.objects['Lid'].rotation_euler = (R(-108), 0, 0)
        bpy.data.objects['Latch'].rotation_euler = (R(-70), 0, 0)
    return {'pose': pose}


BUILD = {
    'D1': (photoframe, 'D1_photoframe', dict(views=((-0.5, -1, 0.3), (0.8, 0.8, 0.4)))),
    'D2': (sodafountain, 'D2_sodafountain', dict(views=((-0.5, -1, 0.35), (0.8, -0.8, 0.3)))),
    'D3': (saucepumps, 'D3_saucepumps', dict(views=((-0.5, -1, 0.5), (0.7, -1, 0.25)))),
    'D4': (flagpicks, 'D4_flagpicks', dict(views=((-0.5, -1, 0.4), (0.8, -0.7, 0.5)))),
    'D5': (wallclock, 'D5_wallclock', dict(views=((-0.35, -1, 0.1), (0.9, -0.5, 0.15)), ground=False)),
    'D6': (timeclock, 'D6_timeclock', dict(views=((-0.5, -1, 0.15), (0.9, -0.6, 0.15)), ground=False)),
    'D7': (cardrack, 'D7_cardrack', dict(views=((-0.5, -1, 0.15), (0.9, -0.5, 0.2)), ground=False)),
    'D8': (ticket, 'D8_ticket', dict(views=((-0.4, -1, 0.1), (0.9, -0.5, 0.1)), ground=False)),
    'D9': (recipebox, 'D9_recipebox', dict(views=((-0.5, -1, 0.6), (0.7, -0.8, 0.45)))),
}
run(BUILD)
