"""Room, pylon and label-tag blockouts."""
import random

from mathutils import Vector

from kit import Part, empty, fresh_scene, place, save

ASPECT = 16 / 9  # the page rescales the room's width to the real window
DEPTH = 1.2


def circuit(part, u_len, v_len, to_wall, seed, count=32):
    """Raised right-angled traces with pads, as a stand-in for the circuit texture."""
    rng = random.Random(seed)
    step = 0.05
    for _ in range(count):
        u = round(rng.uniform(0.05, u_len - 0.05) / step) * step
        v = round(rng.uniform(0.05, v_len - 0.05) / step) * step
        width = rng.choice([0.006, 0.006, 0.012])
        for leg in range(2):
            run = rng.randint(2, 7) * step * rng.choice([-1, 1])
            along_u = leg == 0
            u2 = min(u_len - 0.03, max(0.03, u + run)) if along_u else u
            v2 = v if along_u else min(v_len - 0.03, max(0.03, v + run))
            size = (abs(u2 - u) + width, abs(v2 - v) + width)
            part.add(*plate((u + u2) / 2, (v + v2) / 2, *size, 0.006, to_wall), "Trace")
            u, v = u2, v2
        part.add(*plate(u, v, 0.024, 0.024, 0.012, to_wall), "Trace")


def plate(u, v, su, sv, height, to_wall):
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    verts = [to_wall(u + a * su / 2, v + b * sv / 2, h) for h in (0, height) for a, b in corners]
    # No underside: it's against the wall.
    return verts, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def room():
    fresh_scene()
    root = empty("Room")
    w, h = ASPECT / 2, 0.5
    walls = {
        "Back": (ASPECT, 1, lambda u, v, o: (u - w, DEPTH - o, v - h)),
        "Left": (DEPTH, 1, lambda u, v, o: (-w + o, u, v - h)),
        "Right": (DEPTH, 1, lambda u, v, o: (w - o, u, v - h)),
        "Floor": (ASPECT, DEPTH, lambda u, v, o: (u - w, v, -h + o)),
        "Ceiling": (ASPECT, DEPTH, lambda u, v, o: (u - w, v, h - o)),
    }
    inward = {"Back": (0, -1, 0), "Left": (1, 0, 0), "Right": (-1, 0, 0), "Floor": (0, 0, 1), "Ceiling": (0, 0, -1)}
    for seed, (name, (ul, vl, f)) in enumerate(walls.items()):
        wall = Part(f"Wall_{name}", bevel=0)
        wall.add([f(0, 0, 0), f(ul, 0, 0), f(ul, vl, 0), f(0, vl, 0)], [(0, 1, 2, 3)], "Wall")
        obj = wall.build(root)
        if obj.data.polygons[0].normal.dot(Vector(inward[name])) < 0:
            obj.data.flip_normals()
        traces = Part(f"Traces_{name}", bevel=0)
        circuit(traces, ul, vl, f, seed + 11)
        traces.build(root)


def pylon():
    fresh_scene()
    root = empty("Pylon")
    core = Part("Pylon_Core", bevel=0)
    core.tube(0.05, 1.0, "Frame", seg=24)
    core.build(root)
    shell = Part("Pylon_Shell", bevel=0.003)
    for z, length, r in ((-0.41, 0.18, 0.074), (-0.16, 0.24, 0.066), (0.12, 0.24, 0.066), (0.395, 0.21, 0.074)):
        for k in range(3):  # three curved panels with gaps between them
            shell.ring(r - 0.014, 0.014, length, "Armour", place(z=z, rx=90, rz=k * 120), seg=6, start=4, sweep=112)
    for z in (-0.29, -0.02, 0.265):
        shell.tube(0.058, 0.014, "Trim", place(z=z), seg=20)
        shell.tube(0.053, 0.022, "Lens", place(z=z), seg=20)
    for k in range(3):
        shell.box(0.02, 0.014, 0.12, "Trim", place(z=0.12, rz=k * 120 + 30) @ place(y=-0.069))
    shell.build(root)


def tags():
    fresh_scene()
    a = Part("Tag_A", bevel=0)
    a.slab([(-0.07, -0.025), (0.06, -0.025), (0.07, -0.015), (0.07, 0.025), (-0.07, 0.025)], 0.006, "Tag")
    a.box(0.016, 0.004, 0.05, "Lens", place(-0.062, -0.003))
    for i, length in enumerate((0.08, 0.055, 0.068)):
        a.box(length, 0.003, 0.005, "Trim", place(-0.045 + length / 2, -0.004, 0.012 - i * 0.012))
    a.build()

    b = Part("Tag_B", bevel=0)
    b.ring(0.034, 0.008, 0.006, "Tag", seg=32)
    b.ring(0.018, 0.006, 0.006, "Lens", seg=16, start=30, sweep=200)
    b.box(0.05, 0.005, 0.004, "Tag", place(0.066))
    b.build()

    c = Part("Tag_C", bevel=0)
    c.slab([(-0.03, -0.05), (0.03, -0.05), (0.03, 0.035), (0.015, 0.05), (-0.03, 0.05)], 0.006, "Trim")
    for i in range(5):
        c.box(0.004 + 0.008 * (i % 3), 0.004, 0.006, "Tag", place(-0.016 + i * 0.001, -0.004, -0.034 + i * 0.016))
    c.box(0.012, 0.004, 0.012, "Lens", place(0.014, -0.004, 0.022))
    c.build()

    d = Part("Tag_D", bevel=0)
    d.slab([(-0.05, -0.012), (0.05, -0.012), (0.062, 0), (0.05, 0.012), (-0.05, 0.012), (-0.062, 0)], 0.006, "Lens")
    for i in range(4):
        d.box(0.012, 0.004, 0.012, "Trim", place(-0.033 + i * 0.022, -0.004))
    d.build()


def build(blend_dir, glb_dir):
    for name, make in (("room", room), ("pylon", pylon), ("tags", tags)):
        make()
        save(name, blend_dir, glb_dir)
