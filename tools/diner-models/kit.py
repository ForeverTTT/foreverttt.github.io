"""Shared by the batch-2 model scripts: palette, small helpers, and the build/export/preview driver."""
import sys, os, math, random, traceback
from types import SimpleNamespace as NS
import bpy, bmesh
import numpy as np
from mathutils import Vector
import lib
from lib import box, cyl, sphere, prism, tube, arches, mat, rrect, finish, lathe, loft, frame, arc

PI = math.pi
R = math.radians


def P():
    return NS(
        red=mat('Red', '#E4301F', 0.42), red2=mat('Red2', '#B92416', 0.5), gold=mat('Gold', '#FFC72C', 0.32), cream=mat('Cream', '#FFF1D6', 0.7),
        navy=mat('Navy', '#1B2B52', 0.4), navy2=mat('Navy2', '#2C4380', 0.45), steel=mat('Steel', '#B4B2AB', 0.35, 1.0),
        wood=mat('Wood', '#C07A3C', 0.6), wood2=mat('Wood2', '#9A5B2A', 0.6), white=mat('White', '#FFFFFF', 0.5),
        dark=mat('Dark', '#2B2E34', 0.7), black=mat('Black', '#17181C', 0.5), glow=mat('Glow', '#FFE2A6', 0.4, emit=3.5),
        green=mat('Leaf', '#3F7F35', 0.7), leaf2=mat('Leaf2', '#6FA843', 0.7), concrete=mat('Concrete', '#B9B4AA', 0.9),
        glass=mat('Glass', '#7FB4D6', 0.06, alpha=0.36), piping=mat('Piping', '#FFE9C4', 0.6), orange=mat('Orange', '#FF7A1A', 0.5),
        pink=mat('Pink', '#FF9DB0', 0.5), brown=mat('Brown', '#6B3E1E', 0.6), caramel=mat('Caramel', '#B8763A', 0.6),
        kraft=mat('Kraft', '#C99A63', 0.85), yellow=mat('Yellow', '#FFD84A', 0.45), brass=mat('Brass', '#D9A441', 0.3, 1.0),
        blue=mat('Blue', '#3F7FD1', 0.45), purple=mat('Purple', '#8A5BD1', 0.45), grey=mat('Grey', '#8F9399', 0.6),
        paper=mat('Paper', '#FFF4DC', 0.8), line=mat('RedLine', '#DA2B1D', 0.7))


def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    e.location, e.rotation_euler = loc, rot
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


def ring(r, z, n=32, c=(0, 0), a0=0.0):
    return [(c[0] + r * math.cos(a0 + 2 * PI * i / n), c[1] + r * math.sin(a0 + 2 * PI * i / n), z) for i in range(n)]


def donut(name, r, t, loc, material, n=20, res=2, **kw):
    """A torus lying flat."""
    o = tube(name, ring(r, 0, n), t, material, res=res, cyclic=True, **kw)
    o.location = loc
    return o


def ribbon(name, path, width, thick, material, **kw):
    """A flat strip swept along a path that stays in a YZ plane; its width runs along X."""
    rings = []
    for i, p in enumerate(path):
        a, b = Vector(path[max(i - 1, 0)]), Vector(path[min(i + 1, len(path) - 1)])
        t = (b - a).normalized()
        n = Vector((0, -t.z, t.y)) * (thick / 2)
        w = (width[i] if isinstance(width, (list, tuple)) else width) / 2
        q = Vector(p)
        rings.append([tuple(q + Vector((-w, 0, 0)) - n), tuple(q + Vector((w, 0, 0)) - n), tuple(q + Vector((w, 0, 0)) + n), tuple(q + Vector((-w, 0, 0)) + n)])
    return loft(name, rings, material, **kw)


def staves(name, r0, z0, r1, z1, n, parity, material, sub=3, **kw):
    """Every other stripe of a tapered tub, as its own surface (so two calls give two colours)."""
    bm = bmesh.new()
    for k in range(parity, n, 2):
        cols = []
        for j in range(sub + 1):
            a = 2 * PI * (k + j / sub) / n
            cols.append((bm.verts.new((r0 * math.cos(a), r0 * math.sin(a), z0)), bm.verts.new((r1 * math.cos(a), r1 * math.sin(a), z1))))
        for (a0, a1), (b0, b1) in zip(cols, cols[1:]):
            bm.faces.new((a0, b0, b1, a1))
    return finish(bm, name, material, smooth=60, **kw)


def speckle_image(name, base, var=0.08, size=128, seed=5):
    rng = np.random.default_rng(seed)
    img = np.ones((size, size, 4), np.float32)
    img[..., :3] = np.array(base) * (1 - var + 2 * var * rng.random((size, size, 1)))
    im = bpy.data.images.new(name, size, size)
    im.pixels.foreach_set(np.clip(img, 0, 1).ravel())
    im.pack()
    return im


def stripes(name, n, r, z0, z1, mats, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=12):
    """A candy-striped stick: n short cylinders in alternating materials, stacked from z0 to z1."""
    h = (z1 - z0) / n
    e = empty(name, loc, rot, parent)
    for k in range(n):
        cyl('%s_%d' % (name, k), r, h + 0.0002, (0, 0, z0 + h * (k + 0.5)), mats[k % len(mats)], n=seg, parent=e)
    return e


def run(BUILD, res=(900, 580), samples=28):
    args = sys.argv[sys.argv.index('--') + 1:]
    out = args[0]
    keys = list(BUILD) if len(args) < 2 or args[1] == 'ALL' else args[1].split(',')
    for key in keys:
        fn, fname, pv = BUILD[key]
        try:
            lib.reset()
            r = fn() or {}
            tris = lib.export(os.path.join(out, fname + '.glb'))
            count = len(bpy.data.objects)
            for o in r.get('hide', []):
                o.hide_render = True
            if r.get('pose'):
                r['pose']()
            lib.preview(os.path.join(out, fname), res=res, samples=samples, **pv)
            print('TRIS', key, tris, 'OBJECTS', count, flush=True)
        except Exception:
            print('FAILED', key, flush=True)
            traceback.print_exc()
            sys.stdout.flush()
