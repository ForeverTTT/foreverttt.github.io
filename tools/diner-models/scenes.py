"""Put the exported GLBs together to check that they fit, and render short motion tests.

    blender -b --factory-startup -P scenes.py -- <glb_dir> <street|interior|door|book>
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import lib

out, mode = sys.argv[sys.argv.index('--') + 1:][:2]
PI = math.pi
lib.reset()


def load(name, loc=(0, 0, 0), rot=(0, 0, 0)):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(out, name + '.glb'))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('I_' + name, None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        o.rotation_mode = 'XYZ'                                    # the importer leaves quaternions; the tests below set Euler angles
        if o.parent is None:
            o.parent = root
    root.location, root.rotation_euler = loc, rot
    return new


def furnish():
    """Two booth sets by the left wall, a lamp over each table, and the tray, liner and menu on the front table."""
    tz = 0.38
    for ty in (-2.15, -0.55):
        tx = -2.42
        load('B2_table', (tx, ty, tz), (0, 0, PI / 2))
        load('B1_booth', (tx + 0.7, ty, tz), (0, 0, -PI / 2))
        load('B1_booth', (tx - 0.7, ty, tz), (0, 0, PI / 2))
        load('B3_lamp', (tx, ty, 3.095))
    top = tz + 0.76
    load('C2_tray', (-2.42, -2.42, top + 0.006))
    load('C3_liner', (-2.42, -2.42, top + 0.0162))
    load('C1_menu_v2', (-2.54, -2.0, top + 0.03), (-PI / 2, 0, 0))


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def small(samples=16):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 700, 450
    try:
        sc.eevee.taa_render_samples = samples
    except Exception:
        pass


if mode == 'street':
    load('A2_street')
    load('A1_storefront_v2')
    helpers, cam = lib.studio(0)
    lib.box('_ground', (200, 200, 0.02), (0, 0, -0.87), lib.mat('_ground', '#E4E4E6', 0.9))
    lib.shot(cam, os.path.join(out, 'S_street1.jpg'), (-19, -33, 14), (0.5, -3.2, 2.2), 50)
    lib.shot(cam, os.path.join(out, 'S_street2.jpg'), (24, -27, 11), (0.5, -3.2, 2.2), 50)

elif mode == 'interior':
    for o in load('A4_interior'):
        if o.name.startswith('Ceil'):
            o.hide_render = True
    furnish()
    helpers, cam = lib.studio(0)
    lib.box('_ground', (80, 80, 0.02), (0, 0, 0.24), lib.mat('_ground', '#E4E4E6', 0.9))
    lib.shot(cam, os.path.join(out, 'S_interior1.jpg'), (5.5, -12.5, 8.5), (-0.2, -0.2, 1.2), 42)
    lib.shot(cam, os.path.join(out, 'S_interior2.jpg'), (0.4, -5.6, 2.9), (-2.4, -1.7, 1.25), 45)
    lib.shot(cam, os.path.join(out, 'S_interior3.jpg'), (-1.2, -3.6, 2.25), (-2.45, -2.25, 1.16), 60)

elif mode == 'door':
    load('A2_street')
    for o in load('A1_storefront_v2'):
        if o.name == 'Ceiling':
            o.hide_render = True
    load('A4_interior')
    furnish()
    helpers, cam = lib.studio(0)
    lib.box('_ground', (200, 200, 0.02), (0, 0, -0.87), lib.mat('_ground', '#E4E4E6', 0.9))
    for (x, y) in ((-2.2, -1.0), (2.2, -1.0), (0, 1.6)):           # warm fill inside
        L = bpy.data.objects.new('Fill', bpy.data.lights.new('Fill', 'POINT'))
        L.data.energy, L.data.color, L.data.shadow_soft_size = 95, (1.0, 0.88, 0.7), 0.6
        L.location = (x, y, 2.75)
        bpy.context.scene.collection.objects.link(L)
    small()
    dl, dr = bpy.data.objects['Door_L'], bpy.data.objects['Door_R']
    N = 44
    for f in range(N):
        t = f / (N - 1)
        swing = math.radians(102) * ease((t - 0.18) / 0.34)
        dl.rotation_euler = (0, 0, -swing)
        dr.rotation_euler = (0, 0, swing)
        if t < 0.5:
            eye = lerp((0, -15.5, 2.9), (0, -7.0, 2.05), ease(t / 0.5))
            tgt = (0, -3.4, 2.0)
        else:
            u = ease((t - 0.5) / 0.5)
            eye = lerp((0, -7.0, 2.05), (1.3, -1.25, 2.0), u)
            tgt = lerp((0, -3.4, 2.0), (-2.4, -1.5, 1.05), u)
        lib.shot(cam, os.path.join(out, 'anim', 'door_%02d.jpg' % f), eye, tgt, 30)

elif mode == 'book':
    load('C1_menu_v2')
    helpers, cam = lib.studio(0)
    lib.box('_ground', (6, 6, 0.02), (0, 0, -0.075), lib.mat('_ground', '#E4E4E6', 0.9))
    small(24)
    pages = [bpy.data.objects['Page_%d' % i] for i in range(10)]
    N = 44
    for f in range(N):
        t = f / (N - 1)
        for i in range(6):                                         # the cover, then five leaves, one after another
            a = ease((t - 0.06 - i * 0.14) / 0.2)
            pages[i].rotation_euler = (0, 0, -math.radians(176 - i * 0.8) * a)
        lib.shot(cam, os.path.join(out, 'anim', 'book_%02d.jpg' % f), (0.0, -1.3, 0.66), (0.0, 0, 0.17), 62)

print('DONE', mode)
