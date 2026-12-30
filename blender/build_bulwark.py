"""Bulwark: the chosen mech bust, detail pass.

Heavy, wide and guarded: a low helmet with a slit visor behind a rampart collar.
Dark structure sits underneath and separate armour plates are mounted on top, so every seam is real.
Stands on z = 0. Head and Jaw pivot at the neck.
"""
import math

from kit import Part, Surface, empty, fresh_scene, place, save

NECK = (0, 0.02, 0.44)


def vent(part, at, width, height, slats, mirror=False):
    """Recess-look louvre: dark box, frame and angled slats. Front is local -Y."""
    part.box(width, 0.010, height, "Frame", at, mirror)
    for x in (-1, 1):
        part.box(0.006, 0.018, height + 0.006, "Armour2", at @ place(x * width / 2), mirror)
    for z in (-1, 1):
        part.box(width + 0.006, 0.018, 0.006, "Armour2", at @ place(0, 0, z * height / 2), mirror)
    for i in range(slats):
        z = -height / 2 + height * (i + 0.5) / slats
        part.box(width - 0.006, 0.013, height / slats * 0.42, "Steel", at @ place(0, -0.004, z, rx=-28), mirror)


def lamp(part, at, radius, mirror=False):
    part.tube(radius * 1.45, 0.014, "Trim", at @ place(rx=90), mirror, seg=24)
    part.ring(radius, radius * 0.28, 0.022, "Steel", at, mirror, seg=24)
    part.tube(radius * 0.96, 0.019, "Lens", at @ place(rx=90), mirror, seg=24)


def piston(part, a, b, radius, mirror=False):
    mid = [(p + q) / 2 for p, q in zip(a, b)]
    part.hose([a, mid, b], radius * 0.6, "Steel", mirror, seg=2, sides=12)
    near = [p + (q - p) * 0.52 for p, q in zip(a, b)]
    part.hose([a, [(p + q) / 2 for p, q in zip(a, near)], near], radius, "Trim", mirror, seg=2, sides=14)


def torso(armour, frame):
    frame.loft([(-0.02, 0.16, 0.10, 0.13, 3), (0.2, 0.20, 0.115, 0.14, 3), (0.36, 0.23, 0.10, 0.14, 3), (0.42, 0.15, 0.08, 0.11, 3)], "Frame")

    # Spine of stacked blocks between the chest halves, with the core lamp in it
    for i in range(6):
        frame.box(0.062, 0.05, 0.028, "Trim" if i % 2 else "Armour2", place(0, -0.135 - 0.004 * i, 0.012 + i * 0.033))
    frame.loft([(-0.05, 0.034, 0.03, 0.02, 5), (0.05, 0.046, 0.03, 0.02, 5)], "Armour2", place(0, -0.165, 0.265))
    lamp(armour, place(0, -0.199, 0.268), 0.021)
    for x in (-1, 1):
        frame.hose([(x * 0.022, -0.17, 0.32), (x * 0.03, -0.165, 0.36), (x * 0.03, -0.10, 0.395)], 0.008, "Trim", ribs=True)

    # Chest halves: broad at the top, drawn in at the waist
    at = place(0.150, -0.055, 0, rz=7)
    rings = [(-0.02, 0.088, 0.080, 0.09, 4), (0.10, 0.108, 0.105, 0.10, 4.2), (0.235, 0.134, 0.138, 0.10, 4.4), (0.315, 0.134, 0.128, 0.10, 4.4), (0.372, 0.100, 0.070, 0.09, 4)]
    skin = Surface(rings)
    armour.loft(rings, "Trim", at, mirror=True, seg=44)
    a, b, c, d = skin.stops[1:5]
    rows = [(0.0, a, "Armour2"), (a, b, "Armour"), (b, c, "Armour"), (c, 0.985, "Armour")]
    for i, (t0, t1, mat) in enumerate(rows):
        cuts = [(-0.30, -0.115), (-0.115, 0.115), (0.115, 0.30)] if i != 2 else [(-0.30, -0.03), (-0.03, 0.30)]
        for u0, u1 in cuts:
            armour.panel(skin, u0, u1, t0, t1, mat, at=at, mirror=True)
    armour.panel(skin, -0.085, 0.045, a + 0.04, b - 0.05, "Armour2", height=0.004, lift=0.006, at=at, mirror=True)
    vent(armour, at @ skin.mount(-0.02, (a + b) / 2 - 0.01, 0.013), 0.082, 0.056, 5, mirror=True)
    armour.panel(skin, 0.055, 0.105, c + 0.05, 0.93, "Accent", height=0.003, lift=0.006, at=at, mirror=True)
    armour.box(0.030, 0.010, 0.011, "Accent", at @ skin.mount(-0.07, (b + c) / 2, 0.010), mirror=True)
    for k in range(3):
        armour.box(0.005, 0.008, 0.030, "Trim", at @ skin.mount(0.05 + k * 0.012, (b + c) / 2, 0.008, turn=18), mirror=True)
    armour.bolts(skin, [(u, t) for u in (-0.105, 0.105) for t in (a + 0.04, b - 0.04, c + 0.05)] + [(-0.135, a + 0.04), (0.135, a + 0.04), (-0.05, a - 0.05), (0.05, a - 0.05)], at=at, mirror=True)
    # Trapezius: bridges the chest to the shoulder so the arms read as attached
    trap = [(0, 0.052, 0.085, 0.085, 4), (0.10, 0.050, 0.095, 0.095, 4), (0.17, 0.038, 0.075, 0.075, 4)]
    tat = place(0.225, 0.02, 0.352, ry=78)
    armour.loft(trap, "Trim", tat, mirror=True, seg=32)
    tskin = Surface(trap)
    for u0, u1 in ((0.52, 0.72), (0.72, 0.98), (0.02, 0.14)):
        armour.panel(tskin, u0, u1, 0.06, 0.92, "Armour2", at=tat, mirror=True)


def collar(armour, frame):
    """Rampart: five plates a side, rising towards the back, each a layered slab on struts."""
    for i, (angle, height, half) in enumerate(((30, 0.115, 0.058), (60, 0.175, 0.062), (92, 0.235, 0.064), (124, 0.285, 0.064), (156, 0.31, 0.062))):
        a = math.radians(angle)
        at = place(math.sin(a) * 0.205, 0.025 - math.cos(a) * 0.178, 0.365, rz=angle) @ place(rx=13)
        w, h = half, height
        outline = [(-w, 0.0), (w, 0.0), (w * 1.12, h * 0.55), (w * 1.02, h - 0.028), (w * 0.62, h), (-w * 0.62, h), (-w * 1.02, h - 0.028), (-w * 1.12, h * 0.55)]
        armour.slab(outline, 0.022, "Trim", at, mirror=True)
        inner = [(x * 0.90, 0.010 + z * (h - 0.022) / h) for x, z in outline]
        split = h * 0.42
        lower = [(-w * 0.9, 0.010), (w * 0.9, 0.010), (w * 0.97, split - 0.012), (w * 0.60, split), (-w * 0.60, split), (-w * 0.97, split - 0.012)]
        upper = [(-w * 0.97, split - 0.004), (-w * 0.60, split + 0.007), (w * 0.60, split + 0.007), (w * 0.97, split - 0.004), inner[3], inner[4], inner[5], inner[6]]
        armour.slab(lower, 0.010, "Armour2", at @ place(y=-0.0145), mirror=True)
        armour.slab(upper, 0.013, "Armour", at @ place(y=-0.0155), mirror=True)
        armour.slab([(x * 0.86, 0.012 + z * 0.93) for x, z in outline], 0.008, "Armour2", at @ place(y=0.014), mirror=True)
        if i:
            armour.box(w * 0.9, 0.007, 0.007, "Accent" if i == 2 else "Trim", at @ place(0, -0.024, h - 0.036), mirror=True)
            armour.box(w * 0.55, 0.007, 0.005, "Trim", at @ place(0, -0.024, h - 0.049), mirror=True)
        for x in (-1, 1):
            armour.tube(0.0045, 0.006, "Steel", at @ place(x * w * 0.70, -0.0215, 0.024, rx=90), mirror=True, seg=6)
        frame.box(0.022, 0.035, 0.07, "Frame", at @ place(0, 0.03, 0.02), mirror=True)
    frame.ring(0.150, 0.045, 0.030, "Trim", place(0, 0.02, 0.385, rx=90), seg=48)


def shoulders(armour, frame):
    at = place(0.440, 0.02, 0.335, ry=7)
    rings = [(-0.215, 0.078, 0.108, 0.108, 4), (-0.07, 0.122, 0.158, 0.158, 4.4), (0.07, 0.126, 0.162, 0.162, 4.4), (0.135, 0.092, 0.118, 0.118, 4)]
    skin = Surface(rings)
    armour.loft(rings, "Trim", at, mirror=True, seg=48)
    a, b = skin.stops[1:3]
    for u0, u1 in ((-0.13, 0.13), (0.13, 0.37), (0.37, 0.63), (0.63, 0.87)):
        armour.panel(skin, u0, u1, 0.03, a - 0.055, "Armour2", at=at, mirror=True)
        armour.panel(skin, u0, u1, b, 0.985, "Armour", at=at, mirror=True)
    for u0, u1 in ((-0.13, -0.055), (-0.055, 0.13), (0.13, 0.25), (0.25, 0.37), (0.37, 0.63), (0.63, 0.87)):
        armour.panel(skin, u0, u1, a + 0.045, b, "Armour", height=0.008, at=at, mirror=True)
    # Belt with lugs, in the gap between the upper and lower plates
    armour.panel(skin, -0.499, 0.499, a - 0.045, a + 0.035, "Trim", height=0.013, gap=0.001, at=at, mirror=True)
    for k in range(16):
        armour.box(0.018, 0.010, 0.013, "Steel" if k % 4 == 2 else "Armour2", at @ skin.mount(k / 16, a - 0.004, 0.015), mirror=True)
    # Front: hatch, status lamp and stripes. Side: a round bearing cap.
    m = (a + b) / 2 + 0.02
    armour.panel(skin, -0.040, 0.075, a + 0.09, b - 0.045, "Armour2", height=0.005, lift=0.008, at=at, mirror=True)
    armour.panel(skin, -0.026, 0.062, a + 0.125, b - 0.085, "Armour", height=0.004, lift=0.013, at=at, mirror=True)
    armour.box(0.040, 0.008, 0.007, "Trim", at @ skin.mount(0.018, m, 0.020), mirror=True)
    lamp(armour, at @ skin.mount(-0.093, m + 0.06, 0.012), 0.0085, mirror=True)
    for k in range(3):
        armour.box(0.022, 0.006, 0.006, "Accent", at @ skin.mount(-0.093, m - 0.045 - k * 0.032, 0.011), mirror=True)
    cap = at @ skin.mount(0.25, m, 0.012)
    armour.tube(0.050, 0.020, "Trim", cap @ place(rx=90), mirror=True, seg=36)
    armour.ring(0.036, 0.010, 0.032, "Armour", cap, mirror=True, seg=36)
    armour.tube(0.020, 0.036, "Steel", cap @ place(rx=90), mirror=True, seg=6)
    armour.bolts(skin, [(s * 0.115, t) for s in (-1, 1) for t in (a + 0.09, b - 0.05, b + 0.06)] + [(u, 0.10) for u in (-0.10, 0.10, 0.16, 0.34)], lift=0.008, at=at, mirror=True)
    vent(armour, at @ skin.mount(0.0, a * 0.50, 0.010), 0.068, 0.036, 3, mirror=True)
    # Top deck: hatch, grab rail and two exhaust stubs
    deck = at @ place(z=0.135)
    armour.loft([(0, 0.080, 0.102, 0.102, 5), (0.014, 0.074, 0.096, 0.096, 5)], "Armour", deck, mirror=True, seg=36)
    armour.loft([(0.014, 0.042, 0.046, 0.046, 5), (0.022, 0.038, 0.042, 0.042, 5)], "Armour2", deck @ place(0, -0.03), mirror=True, seg=28)
    for x in (-0.03, 0.03):
        armour.tube(0.016, 0.055, "Trim", deck @ place(x, 0.055, 0.035, rx=-14), mirror=True, seg=20)
        armour.ring(0.013, 0.007, 0.008, "Steel", deck @ place(x, 0.0485, 0.062, rx=76), mirror=True, seg=20)

    # Joint and upper arm, so the pod sits on something and runs into the floor
    frame.tube(0.066, 0.20, "Trim", place(0.31, 0.02, 0.325, ry=90), mirror=True, seg=28)
    for k in range(4):
        frame.tube(0.074, 0.013, "Armour2" if k % 2 else "Frame", place(0.262 + k * 0.022, 0.02, 0.325, ry=90), mirror=True, seg=28)
    piston(frame, (0.20, -0.105, 0.375), (0.345, -0.075, 0.41), 0.013, mirror=True)
    arm = [(-0.06, 0.066, 0.078, 0.078, 3.6), (0.05, 0.070, 0.084, 0.084, 3.6), (0.13, 0.054, 0.066, 0.066, 3.6), (0.2, 0.05, 0.06, 0.06, 3)]
    frame.loft(arm, "Frame", place(0.425, 0.02), mirror=True, seg=32)
    askin = Surface(arm)
    for u0, u1 in ((-0.13, 0.13), (0.13, 0.37), (0.63, 0.87)):
        frame.panel(askin, u0, u1, 0.0, 0.58, "Armour2", at=place(0.425, 0.02), mirror=True)
    piston(frame, (0.375, -0.072, 0.02), (0.385, -0.085, 0.16), 0.012, mirror=True)


def neck(frame):
    frame.tube(0.078, 0.16, "Frame", place(0, 0.03, 0.45), seg=28)
    for i in range(5):
        frame.ring(0.076, 0.010, 0.010, "Trim", place(0, 0.03, 0.395 + i * 0.022, rx=90), seg=32)
    for x, y, r in ((0.075, -0.055, 0.011), (0.098, -0.02, 0.013), (0.105, 0.03, 0.011)):
        frame.hose([(x + 0.035, y - 0.01, 0.375), (x + 0.028, y - 0.008, 0.425), (x + 0.002, y, 0.47), (x - 0.012, y + 0.01, 0.52)], r, "Trim", mirror=True, ribs=True, seg=32)


def helmet(head, jaw, lens):
    # Skull under the plates
    head.loft([(0.45, 0.090, 0.065, 0.12, 3), (0.515, 0.108, 0.085, 0.125, 3), (0.565, 0.112, 0.090, 0.125, 3)], "Frame", seg=32)
    rings = [(0.548, 0.124, 0.122, 0.132, 3.3), (0.600, 0.132, 0.146, 0.138, 3.4), (0.652, 0.121, 0.132, 0.128, 3.3), (0.690, 0.086, 0.086, 0.100, 3)]
    skin = Surface(rings)
    head.loft(rings, "Trim", seg=48)
    a, b = skin.stops[1:3]
    for u0, u1, mat in ((-0.040, 0.040, "Armour2"), (0.040, 0.17, "Armour"), (0.17, 0.33, "Armour"), (0.33, 0.5, "Armour")):
        for t0, t1 in ((a, b), (b, 0.985)):
            head.panel(skin, u0, u1, t0, t1, mat)
            if u0 > 0:
                head.panel(skin, -u1, -u0, t0, t1, mat)
    for side in (1, -1):
        for u0, u1 in ((0.17, 0.33), (0.33, 0.5)):
            lo, hi = sorted((side * u0, side * u1))
            head.panel(skin, lo, hi, 0.03, a, "Armour2")
        head.bolts(skin, [(side * 0.060, b - 0.06), (side * 0.150, b - 0.06), (side * 0.190, b - 0.06), (side * 0.31, b - 0.06), (side * 0.07, 0.93)], radius=0.0034)
        for k in range(3):
            head.box(0.020, 0.007, 0.0045, "Trim", skin.mount(side * 0.108, a + 0.06 + k * 0.045, 0.008))
    head.box(0.013, 0.008, 0.026, "Accent", skin.mount(0, (a + b) / 2 + 0.03, 0.008))

    # Crest rail over the top
    head.loft([(0.686, 0.070, 0.070, 0.085, 3), (0.700, 0.060, 0.060, 0.075, 3)], "Armour", seg=36)
    head.box(0.034, 0.150, 0.018, "Trim", place(0, 0.005, 0.703))
    head.box(0.022, 0.120, 0.014, "Armour2", place(0, 0.005, 0.713))
    for k in range(4):
        head.box(0.026, 0.010, 0.006, "Steel", place(0, -0.036 + k * 0.026, 0.720))

    # Brow shelf in two layers, then a deep hooded slit
    for w, y, z, d, h, mat in ((0.150, -0.128, 0.5785, 0.060, 0.020, "Armour"), (0.134, -0.137, 0.5945, 0.040, 0.012, "Armour2")):
        head.slab([(-w, -h / 2), (w, -h / 2), (w * 0.93, h / 2), (-w * 0.93, h / 2)], d, mat, place(0, y, z, rx=-9))
    head.box(0.226, 0.030, 0.052, "Frame", place(0, -0.080, 0.544))
    lens.box(0.186, 0.012, 0.0135, "Lens", place(0, -0.0985, 0.5465))
    for x in (-0.062, 0, 0.062):
        lens.box(0.0035, 0.015, 0.0150, "Frame", place(x, -0.1005, 0.5465))
    lens.tube(0.0050, 0.008, "Lens", place(0.045, -0.1625, 0.5785, rx=90), seg=14)
    lens.tube(0.0050, 0.008, "Lens", place(0.061, -0.1615, 0.5785, rx=90), seg=14)
    for x in (-1, 1):
        head.slab([(-0.014, -0.030), (0.012, -0.024), (0.014, 0.020), (-0.014, 0.024)], 0.034, "Armour", place(x * 0.112, -0.090, 0.546, rz=x * 30))

    # Ears: bearing, cap and a stubby antenna on one side only
    for x in (-1, 1):
        head.tube(0.044, 0.026, "Trim", place(x * 0.139, 0.012, 0.560, ry=90), seg=36)
        head.tube(0.034, 0.040, "Armour", place(x * 0.143, 0.012, 0.560, ry=90), seg=36)
        head.tube(0.022, 0.050, "Trim", place(x * 0.144, 0.012, 0.560, ry=90), seg=28)
        head.tube(0.013, 0.058, "Steel", place(x * 0.144, 0.012, 0.560, ry=90), seg=6)
        head.box(0.018, 0.030, 0.040, "Armour2", place(x * 0.139, 0.058, 0.578, rx=-20))
    head.tube(0.008, 0.040, "Trim", place(0.146, 0.058, 0.615, rx=-10), seg=14)
    head.tube(0.0035, 0.110, "Steel", place(0.146, 0.070, 0.680, rx=-10), seg=10)
    head.tube(0.006, 0.010, "Accent", place(0.146, 0.0795, 0.735, rx=-10), seg=12)

    # Jaw: chin block with a grille, cheek plates bolted either side
    rings = [(0.428, 0.052, 0.112, 0.02, 4), (0.468, 0.090, 0.140, 0.02, 4.2), (0.522, 0.106, 0.128, 0.02, 4.2)]
    jaw.loft(rings, "Trim", seg=44)
    skin = Surface(rings)
    c = skin.stops[1]
    jaw.panel(skin, -0.150, 0.150, 0.03, c, "Armour2")
    for lo, hi in ((-0.330, -0.115), (0.115, 0.330)):
        jaw.panel(skin, lo, hi, c, 0.97, "Armour", height=0.008)
    jaw.panel(skin, -0.115, 0.115, 0.86, 0.985, "Armour")
    for k in range(-4, 5):
        jaw.box(0.0075, 0.014, 0.030, "Steel" if k % 2 else "Armour2", skin.mount(k * 0.0235, c + (0.86 - c) / 2, 0.004))
    jaw.bolts(skin, [(s * u, t) for s in (-1, 1) for u, t in ((0.135, 0.90), (0.135, c + 0.09), (0.235, 0.90), (0.10, 0.20))], radius=0.0036, lift=0.008)
    jaw.box(0.030, 0.010, 0.012, "Accent", skin.mount(0, 0.24, 0.008))
    for x in (-1, 1):  # breather canisters
        at = place(x * 0.082, -0.128, 0.462, rx=78, rz=x * 24)
        jaw.tube(0.022, 0.034, "Trim", at, seg=24)
        jaw.tube(0.018, 0.044, "Armour2", at, seg=24)
        jaw.tube(0.009, 0.050, "Steel", at, seg=12)
        jaw.hose([(x * 0.092, -0.115, 0.450), (x * 0.108, -0.085, 0.428), (x * 0.105, -0.035, 0.425), (x * 0.085, 0.02, 0.440)], 0.0095, "Trim", ribs=True, seg=36)


def build(blend_dir, glb_dir):
    fresh_scene()
    root = empty("Mech")
    armour, frame = Part("Armour", bevel=0.0018), Part("Frame", bevel=0.0018)
    head, jaw, lens = Part("Head", NECK, 0.0015), Part("Jaw", NECK, 0.0013), Part("Lens", NECK, 0.0008)
    torso(armour, frame)
    collar(armour, frame)
    shoulders(armour, frame)
    neck(frame)
    helmet(head, jaw, lens)
    armour.build(root)
    frame.build(root)
    skull = head.build(root)
    for part in (jaw, lens):
        part.build(skull).location = (0, 0, 0)
    save("mech", blend_dir, glb_dir)
