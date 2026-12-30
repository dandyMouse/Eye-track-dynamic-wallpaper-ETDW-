"""Small hard-surface modelling kit used by the build scripts.

Units: 1 = one screen height. Blender axes: +X right, +Z up, -Y towards the viewer.
The glTF exporter turns that into three.js axes (+Y up, +Z towards the viewer).
"""
import bisect
import math

import bpy
import bmesh  # after bpy, which provides it when Blender runs as a Python module
from mathutils import Euler, Matrix, Vector

PALETTE = {
    # name: (base colour, metallic, roughness, emission strength)
    "Armour": ((0.50, 0.52, 0.56), 0.55, 0.38, 0),
    "Armour2": ((0.16, 0.17, 0.21), 0.6, 0.42, 0),
    "Accent": ((0.80, 0.22, 0.03), 0.2, 0.45, 0),
    "Steel": ((0.55, 0.56, 0.58), 1.0, 0.25, 0),
    "Trim": ((0.09, 0.095, 0.115), 0.6, 0.45, 0),
    "Frame": ((0.07, 0.075, 0.09), 0.5, 0.5, 0),
    "Lens": ((0.62, 0.17, 0.008), 0.0, 0.45, 1.5),
    "Wall": ((0.030, 0.033, 0.045), 0.1, 0.75, 0),
    "Trace": ((0.11, 0.12, 0.15), 0.3, 0.55, 0),
    "Tag": ((0.88, 0.88, 0.85), 0.0, 0.7, 0),
}


def material(name):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    colour, metallic, roughness, glow = PALETTE[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*colour, 1)
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = (*colour, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    if glow:
        shader.inputs["Emission Color"].default_value = (*colour, 1)
        shader.inputs["Emission Strength"].default_value = glow
    return mat


def place(x=0, y=0, z=0, rx=0, ry=0, rz=0):
    """Transform from a position and rotations in degrees."""
    turn = Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix().to_4x4()
    return Matrix.Translation((x, y, z)) @ turn


def spline(path, t):
    """Point and unit direction at `t` (0-1) on a Catmull-Rom curve through `path`."""
    pts = [Vector(p) for p in path]
    pts = [pts[0] * 2 - pts[1], *pts, pts[-1] * 2 - pts[-2]]
    spans = len(pts) - 3
    u = min(max(t, 0), 1) * spans
    i = min(int(u), spans - 1)
    u -= i
    a, b, c, d = pts[i:i + 4]
    point = 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)
    ahead = 0.5 * ((c - a) + 2 * (2 * a - 5 * b + 4 * c - d) * u + 3 * (3 * b - a - 3 * c + d) * u ** 2)
    return point, ahead.normalized()


class Surface:
    """The skin of a loft, addressed as (u, t) so plates and fittings can be mounted on it.

    u goes round it: 0 front, 0.25 the +X side, 0.5 back. t goes from the first ring (0) to the last (1).
    """

    def __init__(self, rings):
        self.rings = rings
        run = [0]
        for a, b in zip(rings, rings[1:]):
            run.append(run[-1] + math.dist((a[0], a[2]), (b[0], b[2])))
        self.length = run[-1]
        self.stops = [r / self.length for r in run]
        # Even spacing round the middle ring, so squarish shapes don't bunch up.
        ring, steps = self.ring(0.5), 720
        self.table, total, last = [0], 0, self.on_ring(ring, -math.pi / 2)
        for i in range(1, steps + 1):
            here = self.on_ring(ring, -math.pi / 2 + math.tau * i / steps)
            total += (here - last).length
            self.table.append(total)
            last = here
        self.girth = total

    def ring(self, t):
        for i in range(len(self.stops) - 1):
            if t <= self.stops[i + 1] or i == len(self.stops) - 2:
                f = (t - self.stops[i]) / (self.stops[i + 1] - self.stops[i])
                return [a + (b - a) * f for a, b in zip(self.rings[i], self.rings[i + 1])]

    @staticmethod
    def on_ring(ring, angle):
        z, hx, front, back, p = ring
        c, s = math.cos(angle), math.sin(angle)
        return Vector((math.copysign(abs(c) ** (2 / p), c) * hx, math.copysign(abs(s) ** (2 / p), s) * (back if s > 0 else front), z))

    def point(self, u, t):
        want = (u % 1) * self.girth
        i = min(bisect.bisect_right(self.table, want), len(self.table) - 1)
        lo, hi = self.table[i - 1], self.table[i]
        step = i - 1 + (want - lo) / (hi - lo)
        return self.on_ring(self.ring(t), -math.pi / 2 + math.tau * step / (len(self.table) - 1))

    def mount(self, u, t, lift=0.0, turn=0):
        """Transform sitting on the skin: local -Y points straight out, local X runs round it."""
        e = 0.004
        x = (self.point(u + e, t) - self.point(u - e, t)).normalized()
        climb = self.point(u, min(1, t + e)) - self.point(u, max(0, t - e))
        out = x.cross(climb).normalized()
        z = x.cross(-out)
        m = Matrix((x, -out, z)).transposed().to_4x4()
        m.translation = self.point(u, t) + out * lift
        return m @ Matrix.Rotation(math.radians(turn), 4, "Y")


class Part:
    """Collects shapes into one named object with a live bevel modifier."""

    def __init__(self, name, pivot=(0, 0, 0), bevel=0.004):
        self.name, self.pivot, self.bevel = name, Vector(pivot), bevel
        self.bm = bmesh.new()
        self.mats = []

    def add(self, verts, faces, mat, at=None, mirror=False):
        if mat not in self.mats:
            self.mats.append(mat)
        slot = self.mats.index(mat)
        at = at or Matrix()
        for flip in (False, True) if mirror else (False,):
            made = []
            for v in verts:
                p = at @ Vector(v)
                if flip:
                    p.x = -p.x
                made.append(self.bm.verts.new(p - self.pivot))
            for f in faces:
                face = self.bm.faces.new([made[i] for i in f])
                face.material_index = slot
        return self

    def loft(self, rings, mat, at=None, mirror=False, seg=24):
        """Stack of superellipse rings: (z, half width, front, back, squareness)."""
        verts, faces = [], []
        for z, hx, front, back, p in rings:
            for i in range(seg):
                a = 2 * math.pi * (i + 0.5) / seg
                c, s = math.cos(a), math.sin(a)
                x = math.copysign(abs(c) ** (2 / p), c) * hx
                y = math.copysign(abs(s) ** (2 / p), s) * (back if s > 0 else front)
                verts.append((x, y, z))
        for r in range(len(rings) - 1):
            for i in range(seg):
                j = (i + 1) % seg
                faces.append((r * seg + i, r * seg + j, (r + 1) * seg + j, (r + 1) * seg + i))
        faces.append(tuple(reversed(range(seg))))
        faces.append(tuple(range((len(rings) - 1) * seg, len(rings) * seg)))
        return self.add(verts, faces, mat, at, mirror)

    def tube(self, radius, length, mat, at=None, mirror=False, seg=20, top=None):
        """Cylinder or cone along local Z, centred on the origin."""
        top = radius if top is None else top
        h = length / 2
        return self.loft([(-h, radius, radius, radius, 2), (h, top, top, top, 2)], mat, at, mirror, seg)

    def box(self, sx, sy, sz, mat, at=None, mirror=False):
        x, y, z = sx / 2, sy / 2, sz / 2
        v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        return self.add(v, f, mat, at, mirror)

    def slab(self, outline, depth, mat, at=None, mirror=False):
        """Flat plate: an outline in local XZ, given counter-clockwise from the front, `depth` thick along Y."""
        n, d = len(outline), depth / 2
        v = [(x, -d, z) for x, z in outline] + [(x, d, z) for x, z in outline]
        f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
        f += [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
        return self.add(v, f, mat, at, mirror)

    def ring(self, radius, width, depth, mat, at=None, mirror=False, seg=32, start=0, sweep=360):
        """Flat ring or arc in local XZ with a rectangular section."""
        closed = sweep >= 360
        steps = seg if closed else seg + 1
        v, f = [], []
        for i in range(steps):
            a = math.radians(start + sweep * i / seg)
            for r, y in ((radius, -depth / 2), (radius + width, -depth / 2), (radius + width, depth / 2), (radius, depth / 2)):
                v.append((r * math.cos(a), y, r * math.sin(a)))
        for i in range(seg):
            j = (i + 1) % steps
            for k in range(4):
                m = (k + 1) % 4
                f.append((i * 4 + k, i * 4 + m, j * 4 + m, j * 4 + k))
        if not closed:
            e = seg * 4
            f += [(3, 2, 1, 0), (e, e + 1, e + 2, e + 3)]
        return self.add(v, f, mat, at, mirror)

    def panel(self, skin, u0, u1, t0, t1, mat, height=0.006, gap=0.005, lift=0.0, at=None, mirror=False):
        """Armour plate that follows `skin` between two u and two t values, leaving a seam around it."""
        gu, gt = gap / 2 / skin.girth, gap / 2 / skin.length
        u0, u1, t0, t1 = u0 + gu, u1 - gu, t0 + gt, t1 - gt
        cols = max(2, math.ceil((u1 - u0) * 44))
        us = [u0 + (u1 - u0) * i / cols for i in range(cols + 1)]
        ts = [t0] + [t for t in skin.stops if t0 + 0.01 < t < t1 - 0.01] + [t1]
        verts, faces, n = [], [], len(us)
        for level in (lift + height, lift - 0.002):
            for t in ts:
                verts += [skin.mount(u, t, level).translation for u in us]
        base = n * len(ts)
        for r in range(len(ts) - 1):
            for c in range(cols):
                a = r * n + c
                faces.append((a, a + 1, a + n + 1, a + n))
        edge = list(range(n)) + [r * n + n - 1 for r in range(1, len(ts))]
        edge += [base - 1 - c for c in range(1, n)] + [r * n for r in range(len(ts) - 2, 0, -1)]
        for a, b in zip(edge, edge[1:] + edge[:1]):
            faces.append((a, a + base, b + base, b))
        return self.add(verts, faces, mat, at, mirror)

    def bolts(self, skin, spots, mat="Steel", radius=0.0042, lift=0.006, at=None, mirror=False):
        for u, t in spots:
            m = (at or Matrix()) @ skin.mount(u, t, lift) @ place(rx=90)
            self.tube(radius, 0.005, mat, m, mirror, seg=6)
        return self

    def hose(self, path, radius, mat, mirror=False, seg=28, sides=10, ribs=False):
        """Round cable along a curve, optionally ribbed like a bellows."""
        verts, faces = [], []
        for i in range(seg + 1):
            p, ahead = spline(path, i / seg)
            side = ahead.cross(Vector((0.13, 0.31, 0.94))).normalized()
            up = side.cross(ahead)
            r = radius * (0.8 if ribs and i % 2 else 1)
            verts += [p + (side * math.cos(a) + up * math.sin(a)) * r for a in (math.tau * k / sides for k in range(sides))]
        for i in range(seg):
            for k in range(sides):
                m = (k + 1) % sides
                faces.append((i * sides + k, i * sides + m, (i + 1) * sides + m, (i + 1) * sides + k))
        faces += [tuple(reversed(range(sides))), tuple(range(seg * sides, (seg + 1) * sides))]
        return self.add(verts, faces, mat, None, mirror)

    def build(self, parent=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        for name in self.mats:
            mesh.materials.append(material(name))
        mesh.shade_smooth()
        mesh.set_sharp_from_angle(angle=math.radians(35))
        obj = bpy.data.objects.new(self.name, mesh)
        obj.location = self.pivot
        obj.parent = parent
        bpy.context.scene.collection.objects.link(obj)
        if self.bevel:
            mod = obj.modifiers.new("Bevel", "BEVEL")
            mod.width, mod.segments = self.bevel, 2
            mod.limit_method, mod.angle_limit = "ANGLE", math.radians(35)
            mod.harden_normals = True
        return obj


def fresh_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def empty(name):
    obj = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def triangles():
    graph = bpy.context.evaluated_depsgraph_get()
    total = 0
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            mesh = obj.evaluated_get(graph).to_mesh()
            total += sum(len(p.vertices) - 2 for p in mesh.polygons)
    return total


def save(name, blend_dir, glb_dir):
    count = triangles()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_dir / f"{name}.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=str(glb_dir / f"{name}.glb"), export_format="GLB", export_apply=True, export_yup=True)
    print(f"TRIS {name}: {count:,}")
