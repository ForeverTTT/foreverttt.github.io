"""Shared helpers for the Diner models: palette, primitives, the arches logo, textures, export and preview renders."""
import math
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

RED, GOLD, CREAM, NAVY, GREY, WOOD = '#DA291C', '#FFC72C', '#FFF3DA', '#14213D', '#B9B4AA', '#B8763A'


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()


def srgb(hexs):
    h = hexs.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


_mats = {}


def mat(name, color, rough=0.6, metal=0.0, emit=0.0, alpha=1.0, image=None):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = srgb(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = srgb(color)
        b.inputs['Emission Strength'].default_value = emit
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try:
            m.surface_render_method = 'BLENDED'
        except Exception:
            m.blend_method = 'BLEND'
    if image is not None:
        t = m.node_tree.nodes.new('ShaderNodeTexImage')
        t.image = image
        m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    _mats[name] = m
    return m


def finish(bm, name, material, loc=(0, 0, 0), rot=(0, 0, 0), smooth=40, parent=None, uv=None):
    """bmesh -> object. Faces are smooth, edges sharper than `smooth` degrees stay crisp."""
    bm.normal_update()
    if smooth is not None:
        lim = math.radians(smooth)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > lim:
                e.smooth = False
    if uv:
        layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            n = f.normal
            ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co
                u, v = ((c.y, c.z) if ax == 0 else (c.x, c.z) if ax == 1 else (c.x, c.y))
                l[layer].uv = (u * uv, v * uv)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    if material:
        me.materials.append(material)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def box(name, size, loc, material, bevel=0.0, seg=2, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, min(size) * 0.49), segments=seg, profile=0.5, affect='EDGES')
    return finish(bm, name, material, loc, **kw)


def cyl(name, r, h, loc, material, n=32, r2=None, bevel=0.0, **kw):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bevel:
        ring = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-6]
        bmesh.ops.bevel(bm, geom=ring, offset=bevel, segments=2, profile=0.5, affect='EDGES')
    return finish(bm, name, material, loc, **kw)


def sphere(name, r, loc, material, sub=3, scale=(1, 1, 1), **kw):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return finish(bm, name, material, loc, smooth=180, **kw)


def prism(name, pts, depth, material, loc=(0, 0, 0), plane='XZ', bevel=0.0, **kw):
    """Extrude a closed 2D outline. plane 'XZ': outline in x/z, depth along y, centred. 'XY': depth along z."""
    bm = bmesh.new()
    vs = [bm.verts.new((p[0], 0, p[1]) if plane == 'XZ' else (p[0], p[1], 0)) for p in pts]
    f = bm.faces.new(vs)
    d = Vector((0, depth, 0)) if plane == 'XZ' else Vector((0, 0, depth))
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=d, verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.translate(bm, vec=-d / 2, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        sharp = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.2]
        bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=2, profile=0.5, affect='EDGES')
    return finish(bm, name, material, loc, **kw)


def rrect(w, h, r, corners=(1, 1, 1, 1), n=6, x0=0.0, y0=0.0):
    """Outline of a rectangle from (x0,y0) to (x0+w,y0+h); corners = round (bl, br, tr, tl)."""
    pts = []
    cs = [(x0 + r, y0 + r, 180), (x0 + w - r, y0 + r, 270), (x0 + w - r, y0 + h - r, 0), (x0 + r, y0 + h - r, 90)]
    sq = [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)]
    for k, (cx, cy, a0) in enumerate(cs):
        if corners[k] and r > 0:
            for i in range(n + 1):
                a = math.radians(a0 + 90 * i / n)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        else:
            pts.append(sq[k])
    return pts


def tube(name, pts, radius, material, res=3, cyclic=False, **kw):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (*c, 1)
    sp.use_cyclic_u = cyclic
    ob = bpy.data.objects.new(name, cu)
    cu.materials.append(material)
    bpy.context.scene.collection.objects.link(ob)
    for k, v in kw.items():
        setattr(ob, k, v)
    return ob


def arc(c, r, a0, a1, n=10, plane='XZ'):
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        u, v = r * math.cos(a), r * math.sin(a)
        out.append((c[0] + u, c[1], c[2] + v) if plane == 'XZ' else (c[0], c[1] + u, c[2] + v) if plane == 'YZ' else (c[0] + u, c[1] + v, c[2]))
    return out


def arches(name, H, depth, material, loc=(0, 0, 0), rot=(0, 0, 0), n=44, **kw):
    """The golden arches as a solid: two tall arches in the XZ plane, feet on z=0, facing -Y."""
    a, c, p = 0.309 * H, 0.266 * H, 2.2
    bm = bmesh.new()
    for side in (-1, 1):
        ring = []
        for i in range(n + 1):
            u = -1 + (1 + c / a) * i / n                      # outer foot -> the middle
            du = 1e-4
            def P(t):
                return Vector((side * (-c + a * t), 0, H * (1 - abs(t) ** p)))
            pt, tg = P(u), (P(u + du) - P(u - du)).normalized()
            nrm = Vector((-tg.z, 0, tg.x))
            w = (0.085 + 0.085 * (pt.z / H) ** 0.9) * H        # thicker toward the crown
            if u > 0:
                w *= 1 - 0.38 * (u / (c / a)) ** 2             # the inner leg thins toward the join
            ring.append((pt + nrm * w / 2, pt - nrm * w / 2))
        vs = [[bm.verts.new(q + Vector((0, y, 0))) for q in pair for y in (-depth / 2, depth / 2)] for pair in ring]   # per sample: Lf, Lb, Rf, Rb
        for i in range(n):
            A, B = vs[i], vs[i + 1]
            for q in ((A[0], A[2], B[2], B[0]), (A[3], A[1], B[1], B[3]), (A[1], A[0], B[0], B[1]), (A[2], A[3], B[3], B[2])):
                bm.faces.new(q)
        bm.faces.new((vs[0][0], vs[0][1], vs[0][3], vs[0][2]))
        bm.faces.new((vs[n][2], vs[n][3], vs[n][1], vs[n][0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, material, loc, rot, smooth=50, **kw)


def lathe(name, prof, material, n=32, caps=True, closed=False, **kw):
    """Revolve a profile [(r, z), ...] about Z. A radius of 0 closes that end with a point."""
    bm = bmesh.new()
    rings = []
    for r, z in prof:
        if r <= 1e-7:
            rings.append([bm.verts.new((0, 0, z))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)])
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1 and len(b) > 1:
                bm.faces.new((a[0], b[i], b[j]))
            elif len(b) == 1 and len(a) > 1:
                bm.faces.new((a[i], a[j], b[0]))
            elif len(a) > 1:
                bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps and not closed:
        for r in (rings[0], rings[-1]):
            if len(r) > 1:
                bm.faces.new(r)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, material, **kw)


def loft(name, rings, material, caps=(True, True), closed=False, **kw):
    """Skin a list of rings, each a list of 3D points with the same count."""
    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in list(zip(vs, vs[1:])) + ([(vs[-1], vs[0])] if closed else []):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if not closed:
        if caps[0]:
            bm.faces.new(vs[0])
        if caps[1]:
            bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, material, **kw)


def frame(name, outer, inner, depth, material, plane='XZ', **kw):
    """A flat ring between two outlines with the same number of points (a picture frame, a handle slot)."""
    bm = bmesh.new()
    def V(p, s):
        return bm.verts.new((p[0], s, p[1]) if plane == 'XZ' else (p[0], p[1], s))
    n = len(outer)
    assert n == len(inner)
    of, ob_ = [V(p, -depth / 2) for p in outer], [V(p, depth / 2) for p in outer]
    nf, nb = [V(p, -depth / 2) for p in inner], [V(p, depth / 2) for p in inner]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((of[i], of[j], nf[j], nf[i]))
        bm.faces.new((ob_[i], nb[i], nb[j], ob_[j]))
        bm.faces.new((of[i], ob_[i], ob_[j], of[j]))
        bm.faces.new((nf[i], nf[j], nb[j], nb[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return finish(bm, name, material, **kw)


def tile_image(name, a, b, n=2, size=256, grout=(0.55, 0.53, 0.5), gw=3, jitter=0.05, seed=3):
    """n x n tiles, colours a and b alternating like a checkerboard. Colours are sRGB 0..1 tuples."""
    rng = np.random.default_rng(seed)
    img = np.zeros((size, size, 4), np.float32)
    img[..., :3] = grout
    img[..., 3] = 1
    t = size / n
    for r in range(n):
        for c in range(n):
            col = np.array(a if (r + c) % 2 == 0 else b) * (1 - jitter + 2 * jitter * rng.random())
            img[int(r * t + gw / 2):int((r + 1) * t - gw / 2), int(c * t + gw / 2):int((c + 1) * t - gw / 2), :3] = col
    im = bpy.data.images.new(name, size, size)
    im.pixels.foreach_set(np.clip(img, 0, 1).ravel())
    im.pack()
    return im


def bounds(skip=()):
    bpy.context.view_layer.update()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in bpy.data.objects:
        if o in skip or o.type not in ('MESH', 'CURVE') or o.hide_render:
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            lo = Vector((min(lo.x, p.x), min(lo.y, p.y), min(lo.z, p.z)))
            hi = Vector((max(hi.x, p.x), max(hi.y, p.y), max(hi.z, p.z)))
    return lo, hi


def preview(prefix, views=((-0.6, -1, 0.55), (0.8, -1, 0.4)), lens=50, fill=1.0, ground=True, res=None, samples=None):
    """Frame whatever is in the scene and render one JPEG per view direction."""
    lo, hi = bounds()
    c, R = (lo + hi) / 2, (hi - lo).length / 2
    helpers, cam = studio(0)
    if ground:
        helpers.append(box('_ground', (R * 40, R * 40, R * 0.02), (c.x, c.y, lo.z - R * 0.013), mat('_ground', '#E4E4E6', 0.9)))
    dist = R / math.sin(math.atan(18 * 900 / 1400 / lens)) * fill
    if res:
        bpy.context.scene.render.resolution_x, bpy.context.scene.render.resolution_y = res
    if samples:
        try:
            bpy.context.scene.eevee.taa_render_samples = samples
        except Exception:
            pass
    for i, d in enumerate(views):
        shot(cam, '%s_view%d.jpg' % (prefix, i + 1), tuple(c + Vector(d).normalized() * dist), tuple(c), lens)
    return helpers, cam


def brick_image(name='brick', size=256, cols=4, rows=10):
    rng = np.random.default_rng(7)
    img = np.zeros((size, size, 4), np.float32)
    img[..., :3] = (0.72, 0.66, 0.58)
    img[..., 3] = 1
    bw, bh, m = size / cols, size / rows, 3
    for r in range(rows):
        off = (bw / 2) if r % 2 else 0
        for c in range(-1, cols + 1):
            x0, x1 = int(c * bw + off + m), int((c + 1) * bw + off - m)
            y0, y1 = int(r * bh + m), int((r + 1) * bh - m)
            col = np.array((0.50, 0.13, 0.085)) * (0.82 + 0.36 * rng.random()) + rng.normal(0, 0.012, 3)
            for xa, xb in ((max(x0, 0), min(x1, size)),):
                if xb > xa:
                    img[y0:y1, xa:xb, :3] = col
    img[..., :3] += rng.normal(0, 0.012, (size, size, 1))
    im = bpy.data.images.new(name, size, size)
    im.pixels.foreach_set(np.clip(img, 0, 1).ravel())
    im.pack()
    return im


def export(path, helpers=()):
    for o in bpy.data.objects:
        o.select_set(o not in helpers)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_apply=True, use_selection=True, export_yup=True)
    tris = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:
        if o in helpers or o.type not in ('MESH', 'CURVE'):
            continue
        me = o.evaluated_get(dg).to_mesh()
        tris += sum(len(p.vertices) - 2 for p in me.polygons)
    return tris


def studio(ground=30):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('W')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.82, 0.84, 0.88, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.7
    sc.world = w
    helpers = []
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 2.4
    sun.data.angle = math.radians(8)
    sun.rotation_euler = (math.radians(52), 0, math.radians(-38))
    sc.collection.objects.link(sun)
    helpers.append(sun)
    if ground:
        g = box('_ground', (ground, ground, 0.02), (0, 0, -0.01), mat('_ground', '#E4E4E6', 0.9))
        helpers.append(g)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    sc.collection.objects.link(cam)
    sc.camera = cam
    helpers.append(cam)
    for eng in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try:
            sc.render.engine = eng
            break
        except Exception:
            pass
    try:
        sc.eevee.taa_render_samples = 48
        sc.eevee.use_shadows = True
        sc.eevee.use_raytracing = True
    except Exception:
        pass
    sc.view_settings.view_transform = 'Standard'
    sc.render.resolution_x, sc.render.resolution_y = 1400, 900
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 90
    return helpers, cam


def shot(cam, path, eye, target, lens=50):
    cam.location = eye
    cam.data.lens = lens
    d = Vector(target) - Vector(eye)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
