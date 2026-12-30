"""Small hard-surface modelling kit used by the build scripts.

Units: 1 = one screen height. Blender axes: +X right, +Z up, -Y towards the viewer.
The glTF exporter turns that into three.js axes (+Y up, +Z towards the viewer).
"""
import math

import bpy
import bmesh  # after bpy, which provides it when Blender runs as a Python module
from mathutils import Euler, Matrix, Vector

PALETTE = {
    # name: (base colour, metallic, roughness, emission strength)
    "Armour": ((0.62, 0.64, 0.68), 0.55, 0.38, 0),
    "Trim": ((0.20, 0.21, 0.24), 0.6, 0.45, 0),
    "Frame": ((0.07, 0.075, 0.09), 0.5, 0.5, 0),
    "Lens": ((1.0, 0.42, 0.08), 0.0, 0.3, 1.6),
    "Wall": ((0.045, 0.05, 0.065), 0.1, 0.75, 0),
    "Trace": ((0.15, 0.16, 0.19), 0.3, 0.55, 0),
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
