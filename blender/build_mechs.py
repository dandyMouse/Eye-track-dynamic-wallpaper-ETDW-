"""Three original mech bust silhouettes to choose from.

Each stands on z = 0 (the room's floor), is about 0.85 screen heights tall and keeps
Head, Jaw, Armour, Frame and Lens as separate objects. Head and Jaw pivot at the neck.
"""
import math

from kit import Part, empty, fresh_scene, place, save


def finish(root, *parts, head_scale=1):
    objects = {p.name.split("_")[0]: p.build(root) for p in parts}
    head = objects["Head"]
    for name in ("Jaw", "Lens"):
        child = objects[name]
        child.parent = head
        child.location = child.location - head.location
    head.scale = (head_scale,) * 3


def bulwark():
    """A: low, wide and heavy. Head sunk behind a high collar, one slit visor."""
    root = empty("Mech")
    neck = (0, 0.02, 0.44)
    armour, frame = Part("Armour", bevel=0.006), Part("Frame")
    head, jaw, lens = Part("Head", neck, 0.005), Part("Jaw", neck, 0.004), Part("Lens", neck, 0.002)

    frame.loft([(0, 0.2, 0.12, 0.14, 3), (0.42, 0.24, 0.12, 0.14, 3)], "Frame")
    frame.tube(0.085, 0.14, "Frame", place(0, 0.02, 0.45))
    frame.tube(0.075, 0.2, "Frame", place(0.33, 0.02, 0.33, ry=90), mirror=True)

    # Chest: two slabs split by a deep centre channel
    armour.loft([(0, 0.11, 0.1, 0.1, 5), (0.16, 0.135, 0.13, 0.1, 5), (0.3, 0.13, 0.12, 0.1, 5), (0.36, 0.1, 0.07, 0.1, 5)],
                "Armour", place(0.155, -0.06), mirror=True)
    armour.box(0.05, 0.05, 0.3, "Trim", place(0, -0.15, 0.15))
    for i in range(4):
        armour.box(0.11, 0.02, 0.012, "Trim", place(0.17, -0.19, 0.10 + i * 0.026), mirror=True)

    # Collar: a rampart of plates rising towards the back
    for angle, height, reach in ((38, 0.13, 0.2), (72, 0.2, 0.205), (108, 0.27, 0.205), (145, 0.31, 0.2)):
        a = math.radians(angle)
        at = place(math.sin(a) * reach, 0.02 - math.cos(a) * reach * 0.85, 0.36, rz=angle) @ place(rx=14)
        armour.slab([(-0.07, 0), (0.07, 0), (0.078, height - 0.03), (0.045, height), (-0.045, height), (-0.078, height - 0.03)],
                    0.03, "Armour", at, mirror=True)
    # Shoulders: stacked blocks
    shoulder = place(0.43, 0.02, 0.33, ry=8)
    armour.loft([(-0.2, 0.09, 0.13, 0.13, 4), (-0.05, 0.13, 0.17, 0.17, 4), (0.09, 0.13, 0.17, 0.17, 4), (0.15, 0.09, 0.12, 0.12, 4)],
                "Armour", shoulder, mirror=True)
    armour.loft([(0, 0.145, 0.185, 0.185, 5), (0.03, 0.145, 0.185, 0.185, 5)], "Trim", shoulder @ place(z=-0.07), mirror=True)
    armour.box(0.12, 0.02, 0.05, "Trim", shoulder @ place(0, -0.172, 0.03), mirror=True)

    # Head: flat-topped helmet with a brow shelf
    head.loft([(0.55, 0.125, 0.12, 0.13, 3.4), (0.60, 0.132, 0.145, 0.135, 3.4), (0.655, 0.12, 0.13, 0.125, 3.2), (0.69, 0.085, 0.08, 0.1, 3)], "Armour")
    head.loft([(0.45, 0.1, 0.07, 0.12, 3), (0.56, 0.115, 0.1, 0.12, 3)], "Frame")
    head.slab([(-0.14, -0.012), (0.14, -0.012), (0.125, 0.018), (-0.125, 0.018)], 0.05, "Trim", place(0, -0.135, 0.575, rx=-12))
    head.box(0.045, 0.2, 0.022, "Trim", place(0, -0.0, 0.69, rx=2))
    head.tube(0.042, 0.035, "Trim", place(0.137, 0.01, 0.55, ry=90), mirror=True)
    head.tube(0.024, 0.05, "Armour", place(0.142, 0.01, 0.55, ry=90), mirror=True)
    lens.box(0.19, 0.03, 0.017, "Lens", place(0, -0.098, 0.543))

    jaw.loft([(0.43, 0.06, 0.12, 0.02, 4), (0.475, 0.098, 0.145, 0.02, 4), (0.525, 0.11, 0.13, 0.02, 4)], "Armour")
    for i in range(3):
        jaw.box(0.012, 0.02, 0.05, "Trim", place(0.028 + i * 0.022, -0.137 + i * 0.006, 0.478), mirror=True)
    finish(root, armour, frame, head, jaw, lens)


def heron():
    """B: tall and lean. Long swept head on a segmented neck, blade collarbones."""
    root = empty("Mech")
    neck = (0, 0.05, 0.56)
    armour, frame = Part("Armour", bevel=0.005), Part("Frame")
    head, jaw, lens = Part("Head", neck, 0.004), Part("Jaw", neck, 0.003), Part("Lens", neck, 0.002)

    frame.loft([(0, 0.1, 0.09, 0.09, 2.6), (0.3, 0.15, 0.1, 0.1, 2.6)], "Frame")
    for i in range(7):  # neck vertebrae, leaning forward
        t = i / 6
        frame.loft([(-0.014, 0.05 - t * 0.008, 0.055, 0.05, 2.6), (0.014, 0.056 - t * 0.008, 0.06, 0.055, 2.6)],
                   "Trim" if i % 2 else "Frame", place(0, 0.07 - 0.03 * t, 0.33 + t * 0.25, rx=8))
    for x, y in ((0.062, 0.03), (0.045, 0.1)):
        frame.tube(0.011, 0.3, "Frame", place(x, y, 0.45, ry=-6), mirror=True, seg=10)

    # Chest keel and ribs
    armour.loft([(0, 0.045, 0.13, 0.05, 2.2), (0.16, 0.06, 0.19, 0.05, 2.2), (0.31, 0.045, 0.13, 0.05, 2.2)], "Armour", place(0, -0.03))
    for i in range(4):
        armour.slab([(0.0, -0.022), (0.15 + i * 0.02, 0.012), (0.17 + i * 0.02, 0.045), (0.0, 0.022)], 0.05, "Armour" if i % 2 else "Trim",
                    place(0.045, -0.12, 0.03 + i * 0.062, rz=32), mirror=True)
    # Collarbone blades sweeping up and out past the shoulders
    armour.slab([(0, 0), (0.2, 0.02), (0.47, 0.19), (0.30, 0.13), (0.03, 0.07)], 0.045, "Armour",
                place(0.05, -0.05, 0.27, rz=10), mirror=True)
    armour.slab([(0.02, 0), (0.2, 0.015), (0.40, 0.13), (0.2, 0.07)], 0.03, "Trim", place(0.06, 0.03, 0.30, rz=4), mirror=True)
    # Teardrop shoulders
    armour.loft([(-0.33, 0.012, 0.015, 0.015, 2.4), (-0.16, 0.055, 0.075, 0.08, 2.4), (0.0, 0.078, 0.1, 0.11, 2.4), (0.07, 0.055, 0.07, 0.08, 2.4), (0.1, 0.02, 0.03, 0.03, 2.4)],
                "Armour", place(0.31, 0.03, 0.29, ry=-14), mirror=True)
    armour.tube(0.03, 0.05, "Lens", place(0.325, -0.065, 0.295, rx=90), mirror=True, seg=16)
    frame.tube(0.04, 0.26, "Frame", place(0.2, 0.03, 0.27, ry=80), mirror=True)

    # Head lofted along its length: narrow muzzle, long tapering crest behind
    along = place(0, 0, 0.66, rx=-102)
    head.loft([(-0.21, 0.018, 0.022, 0.016, 2.6), (-0.12, 0.045, 0.04, 0.03, 2.6), (0, 0.075, 0.07, 0.05, 2.6), (0.12, 0.07, 0.075, 0.05, 2.6),
               (0.26, 0.04, 0.055, 0.03, 2.6), (0.42, 0.010, 0.016, 0.01, 2.6)], "Armour", along)
    head.slab([(-0.11, -0.015), (0.10, 0.0), (0.36, 0.10), (0.08, 0.055), (-0.08, 0.02)], 0.012, "Trim",
              place(0.066, 0.05, 0.69, rz=86, ry=0), mirror=True)
    head.loft([(0, 0.05, 0.05, 0.06, 2.6), (0.1, 0.06, 0.06, 0.07, 2.6)], "Frame", place(0, 0.05, 0.555))
    # Three lenses a side, stepping back along the cheek
    for i, (x, y, z, r) in enumerate(((0.045, -0.12, 0.665, 0.016), (0.063, -0.075, 0.68, 0.013), (0.074, -0.035, 0.693, 0.010))):
        head.tube(r + 0.007, 0.022, "Frame", place(x, y, z, rx=90, rz=52 + i * 10), mirror=True, seg=16)
        lens.tube(r, 0.03, "Lens", place(x, y, z, rx=90, rz=52 + i * 10), mirror=True, seg=16)
    jaw.loft([(-0.18, 0.014, 0.012, 0.012, 3), (-0.05, 0.04, 0.02, 0.02, 3), (0.07, 0.052, 0.028, 0.025, 3)], "Trim", place(0, 0.0, 0.592, rx=-96))
    finish(root, armour, frame, head, jaw, lens, head_scale=1.5)


def lantern():
    """C: round and ceremonial. Dome helmet with one great eye, petal collar, broken halo."""
    root = empty("Mech")
    neck = (0, 0.03, 0.45)
    armour, frame = Part("Armour", bevel=0.005), Part("Frame")
    head, jaw, lens = Part("Head", neck, 0.004), Part("Jaw", neck, 0.003), Part("Lens", neck, 0.002)

    frame.loft([(0, 0.16, 0.13, 0.13, 2.3), (0.3, 0.2, 0.14, 0.14, 2.3), (0.42, 0.09, 0.08, 0.08, 2.3)], "Frame")
    frame.tube(0.07, 0.12, "Frame", place(0, 0.03, 0.45))

    # Petal collar: two overlapping rows
    petal = [(-0.035, 0), (0.035, 0), (0.062, -0.10), (0.045, -0.17), (0, -0.21), (-0.045, -0.17), (-0.062, -0.10)]
    for row, (count, radius, z, tilt, scale, mat) in enumerate(((12, 0.14, 0.33, -42, 1.15, "Trim"), (10, 0.10, 0.41, -52, 0.95, "Armour"))):
        for i in range(count):
            angle = 360 * (i + 0.5 * row) / count
            at = place(0, 0.02, z, rz=angle) @ place(0, -radius, 0, rx=tilt)
            armour.slab([(x * scale, y * scale) for x, y in petal], 0.018, mat, at)
    armour.loft([(0, 0.12, 0.17, 0.05, 2.4), (0.2, 0.15, 0.2, 0.05, 2.4), (0.27, 0.1, 0.14, 0.05, 2.4)], "Armour")
    armour.ring(0.034, 0.012, 0.03, "Trim", place(0, -0.195, 0.14))
    armour.tube(0.03, 0.03, "Lens", place(0, -0.19, 0.14, rx=90))

    # Ball shoulders with an equatorial band
    ball = [(r * math.sin(t), r * math.cos(t)) for r in (0.115,) for t in [math.radians(d) for d in range(-80, 81, 20)]]
    armour.loft([(z, c, c, c, 2) for z, c in ball], "Armour", place(0.37, 0.02, 0.24, ry=18), mirror=True, seg=28)
    armour.loft([(-0.014, 0.124, 0.124, 0.124, 2), (0.014, 0.124, 0.124, 0.124, 2)], "Trim", place(0.37, 0.02, 0.24, ry=18), mirror=True, seg=28)
    frame.tube(0.045, 0.2, "Frame", place(0.25, 0.02, 0.27, ry=80), mirror=True)

    # Broken halo behind the head
    for start, sweep in ((-38, 62), (32, 50), (98, 50), (156, 62)):
        armour.ring(0.27, 0.03, 0.022, "Armour", place(0, 0.15, 0.60), seg=14, start=start, sweep=sweep)
    for angle in (28, 90, 152):
        a = math.radians(angle)
        armour.box(0.02, 0.03, 0.075, "Lens", place(math.cos(a) * 0.285, 0.15, 0.60 + math.sin(a) * 0.285, ry=90 - angle))
    frame.box(0.05, 0.05, 0.24, "Frame", place(0.16, 0.15, 0.36, ry=30), mirror=True)

    # Dome helmet
    dome = [(-0.105, 0.098), (-0.06, 0.128), (0, 0.142), (0.05, 0.133), (0.095, 0.104), (0.125, 0.064), (0.14, 0.02)]
    head.loft([(z, r, r, r, 2.1) for z, r in dome], "Armour", place(0, 0.02, 0.62), seg=32)
    eye = place(0, -0.115, 0.625)
    head.ring(0.062, 0.020, 0.05, "Trim", eye, seg=36)
    head.ring(0.044, 0.010, 0.03, "Frame", eye, seg=36)
    head.tube(0.062, 0.02, "Frame", eye @ place(y=0.012, rx=90), seg=32)
    lens.tube(0.028, 0.03, "Lens", eye @ place(y=-0.004, rx=90), seg=28)
    lens.tube(0.008, 0.02, "Lens", place(0.075, -0.098, 0.56, rx=90, rz=35), mirror=True, seg=12)
    head.slab([(-0.012, 0), (0.012, 0), (0.008, 0.15), (-0.008, 0.15)], 0.02, "Trim", place(0, -0.095, 0.705, rx=-52))
    head.tube(0.034, 0.04, "Trim", place(0.143, 0.02, 0.62, ry=90), mirror=True)

    # Jaw grille
    jaw.loft([(0.465, 0.055, 0.075, 0.04, 2.6), (0.535, 0.085, 0.108, 0.04, 2.6)], "Frame")
    for i in range(-3, 4):
        a = math.radians(i * 17)
        jaw.box(0.011, 0.016, 0.075, "Armour", place(math.sin(a) * 0.09, 0.005 - math.cos(a) * 0.108, 0.5, rz=math.degrees(a)) @ place(rx=20))
    finish(root, armour, frame, head, jaw, lens)


def build(blend_dir, glb_dir):
    for name, make in (("mech-a", bulwark), ("mech-b", heron), ("mech-c", lantern)):
        fresh_scene()
        make()
        save(name, blend_dir, glb_dir)
