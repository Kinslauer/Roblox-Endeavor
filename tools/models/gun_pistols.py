"""Exterior art for the full-size pistols. Local +Y points down the slide.
The parent platforms supply the grip transform and the hidden chart pieces.
"""
import math

import bpy

from gunparts import Part, rounded, T, RX, RZ


def stamp(part, text, x, y, z, size):
    """Small model marks baked into the moving mesh, including on FBX export."""
    curve = bpy.data.curves.new("Stamp", "FONT")
    curve.body, curve.size, curve.resolution_u = text, size, 2
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.space_character, curve.extrude = 1.1, 0.004
    obj = bpy.data.objects.new("Stamp", curve)
    bpy.context.collection.objects.link(obj)
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mesh.transform(T(x, y, z) @ RZ(90 if x > 0 else -90) @ RX(90))
    part.bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.curves.remove(curve)


def checkering(part, x, rows, step, width, height, relief):
    """Faceted diamonds on a sloping panel. Rows give z and the two side margins."""
    for i, (z, left, right) in enumerate(rows):
        y = left + (i % 2) * step / 2
        while y <= right:
            pts = [(x, y-width, z), (x, y, z-height), (x, y+width, z), (x, y, z+height)]
            if x < 0:
                pts.reverse()
            base = [part.bm.verts.new(p) for p in pts]
            top = part.bm.verts.new((x+math.copysign(relief, x), y, z))
            for j in range(4):
                part.bm.faces.new((base[j-1], base[j], top))
            part.bm.faces.new(base[::-1])
            y += step


def g17(add):
    # Square upper with a narrow bevel along each shoulder and vertical rear flutes.
    slide = add(Part(1, "Slide", "Gunmetal", "Slide", explode=(0, 0, 7)))
    slide.front([(-0.5, -0.45), (0.5, -0.45), (0.5, 0.28), (0.398, 0.409),
                 (-0.398, 0.409), (-0.5, 0.28)], 7.13, y=0.6, bev=0.048)
    for i in range(13):
        y = -2.58 + i*0.102
        for side in (-1, 1):
            slide.box((0.098, 0.053, 0.82), (side*0.509, y, -0.132), cut=True)
    slide.side([(-0.08, 0.56), (-0.08, -0.03), (0.04, -0.095), (0.92, -0.095),
                (1.04, -0.018), (1.08, 0.1), (1.08, 0.56)], 1.02, x=0.19, cut=True)
    slide.cyl(0.296, 0.65, (0, 4.07, 0), seg=32, cut=True)
    slide.span((-0.57, -0.67, -0.51), (-0.38, -0.47, -0.335), cut=True)
    add(Part(14, "Back plate", "Polymer", "Slide", explode=(0, -1.8, 6))).front(
        [(x, z-0.064) for x, z in rounded(0.78, 0.68, 0.14)], 0.07, y=-2.965)
    add(Part(10, "Extractor", "Gunmetal", "Slide", explode=None)).side(
        [(-0.73, 0.08), (-0.65, 0.18), (-0.055, 0.18), (0.01, -0.018), (-0.64, -0.018)],
        0.089, x=0.49, bev=0.026)
    marks = add(Part("1a", "Slide legend", "Rubber", "Slide", explode=(0, 0, 7), label=""))
    stamp(marks, "17", -0.502, -0.86, -0.035, 0.32)
    stamp(marks, "9x19", -0.502, 1.43, -0.038, 0.205)
    add(Part(15, "Rear sight", "Polymer", "Slide", explode=(0, -0.8, 8.6))).side(
        [(-2.69, 0.38), (-2.32, 0.38), (-2.39, 0.6), (-2.6, 0.6)], 0.67, bev=0.022).span(
        (-0.091, -2.9, 0.467), (0.091, -2.22, 0.72), cut=True)
    add(Part(33, "Front sight", "Polymer", "Slide", explode=(0, 0.8, 8.6))).side(
        [(3.72, 0.4), (4.02, 0.4), (3.91, 0.59), (3.76, 0.59)], 0.135, bev=0.012)
    paint = add(Part("15a", "Sight paint", "White", "Slide", explode=(0, -0.8, 8.6), label=""))
    paint.side([(-2.706, 0.432), (-2.64, 0.565), (-2.61, 0.565), (-2.67, 0.432)],
               0.03, x=0.12)
    paint.side([(-2.706, 0.432), (-2.64, 0.565), (-2.61, 0.565), (-2.67, 0.432)],
               0.03, x=-0.12)
    paint.box((0.261, 0.034, 0.026), (0, -2.674, 0.437))
    paint.cyl(0.046, 0.044, (0, 3.743, 0.509), seg=12)
    barrel = add(Part(2, "Barrel", "Gunmetal", "Barrel", explode=(0, 1.6, 4.4)))
    barrel.tube(0.267, 0.175, 4.24, (0, 2.12, 0), seg=32)
    barrel.box((0.836, 1.096, 0.521), (0.05, 0.502, 0.137), bev=0.048)

    # The front of the dust cover comes almost flush with the slide. A single
    # cross-slot interrupts the lower lip, and the guard curls up at the front.
    f = add(Part(16, "Frame", "Polymer", "Frame"))
    f.side([(-2.92, -0.45), (4.16, -0.45), (4.13, -0.72), (4.08, -0.866),
            (3.88, -0.935), (2.18, -0.968), (1.68, -0.98), (1.08, -1.02),
            (-0.09, -1.15), (-0.31, -1.38), (-0.55, -1.96), (-0.85, -2.12),
            (-2.37, -1.85), (-2.41, -1.38), (-2.49, -1.12), (-2.62, -0.945),
            (-2.79, -0.82), (-3.06, -0.743), (-3.05, -0.616)], 1.024, bev=0.068)
    for side in (-1, 1):
        f.box((0.21, 2.29, 0.149), (side*0.52, 3.32, -0.794), cut=True)
    f.box((1.3, 0.16, 0.2), (0, 3.26, -0.982), cut=True)
    f.cyl(0.155, 0.059, (0, 4.138, -0.668), seg=24)
    guard = add(Part("16b", "Guard", "Polymer", "Frame", label=""))
    guard.side([(-0.58, -1.11), (1.98, -0.84), (1.67, -1.04), (1.56, -1.23),
                (1.535, -1.44), (1.57, -1.8), (1.64, -2.03), (1.61, -2.12),
                (0.12, -2.16), (-0.13, -2.11), (-0.3, -2.015), (-0.68, -2.13)],
               0.568, bev=0.048)
    guard.side([(-0.28, -1.51), (-0.23, -1.27), (-0.085, -1.128), (1.02, -1.014),
                (1.18, -1.068), (1.29, -1.19), (1.34, -1.355), (1.34, -1.69),
                (1.285, -1.805), (1.17, -1.893), (1.0, -1.929), (0.09, -1.96),
                (-0.109, -1.898), (-0.23, -1.773)], 1, cut=True)
    for i in range(7):
        guard.box((0.43, 0.078, 0.036), (0, 1.536+0.0025*(i-2)**2, -1.29-i*0.102))

    # A palm swell and three shallow finger grooves run into a level heel.
    grip = add(Part("16a", "Moulded grip", "Polymer", "Grips", explode=(2.1, 0, -2.7)))
    sections = [(-1.02, -2.52, -0.12, 1.018), (-1.28, -2.43, -0.26, 1.1),
                (-1.51, -2.415, -0.325, 1.13), (-1.78, -2.47, -0.37, 1.15),
                (-2, -2.535, -0.475, 1.166), (-2.18, -2.6, -0.65, 1.18),
                (-2.43, -2.73, -0.701, 1.18), (-2.69, -2.86, -0.64, 1.18),
                (-2.775, -2.91, -0.683, 1.18), (-2.89, -2.98, -0.838, 1.18),
                (-3.15, -3.124, -0.916, 1.18), (-3.34, -3.232, -0.883, 1.18),
                (-3.405, -3.268, -0.952, 1.18), (-3.57, -3.35, -1.073, 1.18),
                (-3.99, -3.468, -1.239, 1.18), (-4.18, -3.49, -1.25, 1.196),
                (-4.32, -3.45, -1.29, 1.17), (-4.437, -3.236, -1.425, 1.08)]
    grip.loft([[(x, y+(a+b)/2, z) for x, y in rounded(w, b-a, 0.355, 6)] for z, a, b, w in sections])
    for side in (-1, 1):
        rows = []
        for i in range(44):
            z = -1.87-i*0.053
            start = max(-2.989, -2.05+(z+1.87)*0.435)
            rows.append((z, start, start+1.011+(i/44)*0.17))
        checkering(grip, side*0.57, rows, 0.09, 0.045, 0.052, 0.043)
    for (z, a, b, w), (nz, na, nb, _) in zip(sections, sections[1:]):
        if z > -1.77 or z < -4.02:
            continue
        count = max(1, round((z-nz)*11))
        for i in range(count):
            u = (i+0.5)/count
            for y in (a+u*(na-a)+0.021, b+u*(nb-b)-0.021):
                grip.box((0.59, 0.105, 0.048), (0, y, z+u*(nz-z)))
    add(Part(21, "Locking block", "Gunmetal", "Frame", explode=(0, 5.6, 0.9))).box(
        (0.68, 0.74, 0.31), (0, 0.58, -0.64))
    latch = add(Part(20, "Slide lock", "Gunmetal", "Frame", explode=(0, 4.2, 1.6)))
    latch.box((1.103, 0.124, 0.266), (0, 0, 0), M=T(0, 0.927, -0.748) @ RX(-19), bev=0.016)
    for z in (-0.08, 0, 0.08):
        latch.box((1.13, 0.1, 0.028), (0, 0, z), M=T(0, 0.927, -0.748) @ RX(-19))
    stop = add(Part(26, "Slide stop lever", "Gunmetal", "Frame", explode=None))
    stop.side([(-1.15, -0.5), (-0.716, -0.52), (-0.57, -0.57), (0.2, -0.571),
               (0.217, -0.67), (-0.64, -0.704), (-0.865, -0.813), (-1.126, -0.788)], 0.072, x=-0.525)
    for i in range(4):
        stop.box((0.08, 0.362, 0.028), (-0.563, -0.942, -0.572-i*0.047))
    for num, y, z, r in ((27, 0.252, -0.86, 0.082), (28, -2.19, -1.479, 0.057), ("27a", 0.174, -0.578, 0.062)):
        add(Part(num, "Frame pin", "Gunmetal", "Frame", explode=None)).cyl(r, 1.151 if num == 28 else 1.045, (0, y, z), axis="X")
    tr = add(Part(25, "Trigger", "Polymer", "Trigger", explode=(0, 4.8, -1)))
    tr.side([(-0.25, -1.13), (0.33, -1.044), (0.315, -1.276), (0.38, -1.502),
             (0.505, -1.681), (0.64, -1.802), (0.552, -1.881), (0.418, -1.84),
             (0.23, -1.735), (0.066, -1.542), (0.013, -1.413), (-0.24, -1.327)], 0.32, bev=0.035)
    tr.side([(0.235, -1.26), (0.46, -1.393), (0.586, -1.67), (0.541, -1.773)], 0.064)
    add(Part(18, "Magazine catch", "Polymer", "Frame", explode=(0, 1.8, -1.6))).box(
        (1.234, 0.54, 0.29), (0, 0, 0), M=T(0, -0.837, -1.742) @ RX(-16), bev=0.032)
    add(Part(32, "Magazine", "Polymer", "Magazine", explode=(0, -0.4, -6))).side(
        [(-1.975, -1.67), (-0.682, -1.67), (-1.52, -4.58), (-2.917, -4.58)], 0.826, bev=0.055)
    add(Part(31, "Floorplate", "Polymer", "Magazine", explode=(0, -0.4, -8))).side(
        [(-2.91, -4.52), (-1.449, -4.495), (-1.49, -4.708), (-1.58, -4.756), (-3.04, -4.763)],
        1.036, bev=0.056)


def single_action(add, style):
    modern = style == "2011"
    finish = "Coyote" if style == "M45A1" else "Gunmetal"
    front, dust = (4.09, 3.43) if modern else (4.72, 3.12)
    upper(add, style, finish, front, dust)
    lower(add, style, finish, dust)
    controls(add, style, finish)
    if modern:
        wide_grip(add)
    else:
        stocks(add, finish)


def upper(add, style, finish, front, dust):
    gi, modern = style == "GI", style == "2011"
    slide = add(Part(42, "Slide", finish, "Slide", explode=(0, 0, 7.6)))
    profile = [(-0.46, -0.427), (0.46, -0.427)]
    if modern:
        profile.extend([(0.46, 0.26), (0.299, 0.444), (-0.299, 0.444), (-0.46, 0.26)])
    else:
        profile.extend((0.46*math.cos(t*math.pi/16), 0.243+0.239*math.sin(t*math.pi/16)) for t in range(17))
    slide.front(profile, front+2.54, y=(front-2.54)/2, bev=0.027)
    slide.side([(-2.65, -0.4), (-2.535, -0.36), (-2.447, 0.074), (-2.27, 0.53),
                (-2.68, 0.6)], 1.35, cut=True)
    # Drop the flats away from the rounded lower nose, leaving the GI scallop.
    slide.side([(dust-0.04, -0.51), (dust+0.11, -0.371), (dust+0.34, -0.25),
                (dust+0.56, -0.19), (dust+0.77, -0.17), (front+0.1, -0.17),
                (front+0.1, -0.6)], 1.36, cut=True)
    slide.cyl(0.346, 0.48, (0, front-0.1, 0), seg=32, cut=True)
    port = 0.145 if gi else -0.036
    slide.side([(0.06, 0.6), (0.1, port+0.106), (0.189, port+0.029), (0.31, port),
                (1.033, port), (1.163, port+0.034), (1.248, port+0.168), (1.248, 0.6)],
               0.966, x=0.16, cut=True)
    for side in (-1, 1):
        if modern:
            for y0, count in ((-1.94, 5), (2.35, 4)):
                for i in range(count):
                    slide.side(rounded(0.193, 0.83, 0.092), 0.16,
                               M=T(side*0.469, y0+i*0.274, 0.077) @ RX(-17), cut=True)
        else:
            for y0, count, pitch in ([(-1.866, 19, 0.065)] if gi else [(-1.86, 8, 0.15), (3.427, 6, 0.153)]):
                # One sawtooth contour per bank keeps the many fine grooves inexpensive.
                points = [(0.59, -0.05)]
                for i in range(count):
                    y = i*pitch
                    points.extend([(0.479, y), (0.414, y+0.23*pitch), (0.414, y+0.54*pitch), (0.479, y+0.64*pitch)])
                points.append((0.59, count*pitch))
                slide.plan([(side*x, y) for x, y in points], 0.83 if gi or y0 < 0 else 0.55,
                           M=T(0, y0, -0.101 if gi or y0 < 0 else 0.043) @ RX(0 if gi else -16), cut=True)
    for y in (-2.119, 0.21, 1.21):
        slide.cyl(0.093, 0.16, (-0.469, y, -0.44), axis="X", seg=14, cut=True)
    marks = add(Part("42a", "Model stamp", "Rubber" if finish == "Gunmetal" else "HideLeather",
                     "Slide", explode=(0, 0, 7.6), label=""))
    if gi:
        stamp(marks, "M1911 A1    U.S. ARMY", -0.462, 1.177, -0.044, 0.155)
    elif modern:
        stamp(marks, "2 0 1 1", -0.462, 0.948, -0.05, 0.23)
    else:
        stamp(marks, "M45A1", -0.462, 1.56, -0.046, 0.29)
    barrel = add(Part(1, "Barrel", "Stainless", "Barrel", explode=(0, 2.7, 3.6)))
    barrel.tube(0.32 if modern else 0.28, 0.193, front+0.094, (0, (front+0.094)/2, 0), seg=32)
    barrel.cyl(0.363, 1.214, (0, 0.655, 0.068), seg=28)
    barrel.box((0.414, 1.11, 0.195), (0, 0.652, 0.347), bev=0.06)
    bushing = add(Part(2, "Nose collar", finish, "Slide", explode=(0, 4.68, 3.6)))
    bushing.tube(0.362, 0.325 if modern else 0.288, 0.207, (0, front-0.046, 0), seg=32)
    plug = add(Part(30, "Lower nose", finish, "Slide", explode=(0, 5.4, 1.62)))
    plug.cyl(0.346, front-dust, (0, (dust+front)/2, -0.537), seg=32)
    plug.cyl(0.228, 0.069, (0, front+0.013, -0.569), seg=24)
    if modern:
        barrel.cyl(0.124, 0.056, (0, front+0.05, -0.569))
    add(Part(8, "Extractor", finish, "Slide", explode=None)).cyl(0.092, 0.186, (0.23, -2.381, -0.088))
    add(Part(11, "Back plate", finish, "Slide", explode=None)).side(
        [(-2.39, 0.283), (-2.313, 0.305), (-2.461, -0.336), (-2.557, -0.363)], 0.411)
    fs = add(Part(12, "Front sight", "Gunmetal", "Slide", explode=(0, 0.72, 9.4)))
    rs = add(Part(33, "Rear sight", "Gunmetal", "Slide", explode=(0, -0.72, 9.4)))
    if gi:
        fs.side([(4.236, 0.474), (4.647, 0.474), (4.529, 0.538), (4.408, 0.553)], 0.087, bev=0.009)
        rs.side([(-2.012, 0.457), (-1.635, 0.457), (-1.78, 0.566), (-1.91, 0.566)], 0.513, bev=0.011)
        rs.box((0.104, 0.65, 0.15), (0, -1.82, 0.573), cut=True)
    else:
        fs.side([(front-0.657, 0.431), (front-0.068, 0.431), (front-0.101, 0.632),
                 (front-0.583, 0.632)], 0.142, bev=0.018)
        rs.side([(-2.319, 0.43), (-1.289, 0.43), (-1.39, 0.544), (-1.964, 0.647),
                 (-2.273, 0.647)], 0.706, bev=0.024)
        rs.box((0.162, 1.319, 0.3), (0, -1.841, 0.643), cut=True)
        dots = add(Part("33a", "Dots", "White", "Slide", explode=(0, -0.72, 9.4), label=""))
        for x in (-0.19, 0.19):
            dots.cyl(0.037, 0.051, (x, -2.293, 0.562), seg=12)
        dots.cyl(0.048, 0.072, (0, front-0.61, 0.556), seg=12)



def lower(add, style, finish, dust):
    modern, gi = style == "2011", style == "GI"
    fr = add(Part(34, "Frame", finish, "Frame"))
    fr.side([(-2.542, -0.424), (dust, -0.424), (dust, -0.69), (1.448, -0.69),
             (1.078, -0.918), (-0.154, -0.918), (-0.338, -0.97), (-0.505, -1.117),
             (-0.552, -1.329), (-0.51, -1.616), (-0.414, -1.845), (-0.361, -2.023),
             (-0.609, -2.178), (-0.802, -2.499), (-1.449, -4.48), (-3.163, -4.279),
             (-2.248, -1.89), (-2.162, -1.367), (-2.382, -1.079), (-2.976, -0.882),
             (-2.735, -0.713), (-2.591, -0.591)], 0.86, bev=0.044)
    if gi:
        fr.cyl(0.333, dust-0.923, (0, (dust+0.923)/2, -0.64), seg=28)
    else:
        fr.side([(1.01, -0.573), (dust, -0.573), (dust, -1.071), (1.285, -1.071),
                 (0.931, -0.866)], 0.828, bev=0.035)
        for side in (-1, 1):
            fr.side([(1.14, -0.931), (1.307, -0.776), (dust+0.072, -0.776),
                     (dust+0.072, -1.003), (1.21, -1.003)], 0.206, x=side*0.423, cut=True)
        for i in range(4):
            fr.box((0.79, 0.205, 0.126), (0, dust-0.11-i*0.398, -1.107), bev=0.026)

    # Round GI guard, or the squared-off undercut guard on the 2011.
    guard = add(Part("34a", "Guard", "Polymer" if modern else finish, "Frame", label=""))
    if modern:
        guard.side([(-0.716, -0.896), (1.365, -0.853), (1.097, -1.15), (1.125, -2.029),
                    (1.025, -2.109), (0.821, -2.032), (-0.788, -2.03)], 0.59, bev=0.056)
    else:
        guard.side([(-0.736, -0.859), (1.597, -0.82), (1.246, -1.02), (1.159, -1.202),
                    (1.147, -1.596), (1.095, -1.747), (0.976, -1.902), (0.78, -2.031),
                    (0.547, -2.086), (-0.298, -2.086), (-0.496, -2.137), (-0.756, -2.289)],
                   0.512, bev=0.052)
    guard.side([(x+0.229, z-1.519) for x, z in rounded(1.595, 0.878, 0.406, 7)], 1.23, cut=True)
    tr = add(Part(49, "Trigger", "Stainless" if modern else "Gunmetal", "Trigger", explode=(0, 7.5, -0.6)))
    if modern:
        tr.side([(-0.62, -1.062), (0.152, -1.065), (0.055, -1.248), (0.034, -1.68),
                 (0.128, -1.927), (-0.531, -1.927)], 0.314, bev=0.027)
        for i in range(3):
            tr.side([(x-0.245, z-1.243-i*0.233) for x, z in rounded(0.419, 0.157, 0.074)], 0.7, cut=True)
    else:
        lead = 0.037 if gi else 0.214
        tr.side([(-0.637, -1.061), (lead+0.044, -1.061), (lead-0.071, -1.201),
                 (lead-0.156, -1.389), (lead-0.166, -1.588), (lead-0.097, -1.779),
                 (lead+0.058, -1.936), (-0.57, -1.936)], 0.309, bev=0.022)
    # Narrow GI magazine lip, rubber pad on the M45, extended pad on the 2011.
    mg = add(Part(18, "Magazine", "Gunmetal" if gi else "Polymer", "Magazine", explode=(0, -0.54, -6.48)))
    mg.side([(-1.943, -1.427), (-0.948, -1.427), (-1.63, -4.537), (-2.952, -4.36)],
            0.77 if modern else 0.577, bev=0.035)
    mg.box((1.055 if modern else 0.735, 1.611, 0.323 if modern else 0.187 if not gi else 0.077),
           (0, 0, 0), M=T(0, -2.203, -4.529 if not gi else -4.425) @ RX(-7), bev=0.037)


def controls(add, style, finish):
    gi = style == "GI"
    hm = add(Part(14, "Hammer", finish, "Hammer", explode=(0, -3.6, 2.88)))
    if gi:
        hm.side([(-2.195, -0.639), (-2.342, 0.264), (-2.602, 0.187), (-2.741, 0.213),
                 (-2.867, 0.274), (-2.99, 0.25), (-3.02, 0.179), (-2.791, 0.071),
                 (-2.619, -0.059), (-2.511, -0.304), (-2.487, -0.655)], 0.277, bev=0.026)
        for i in range(5):
            hm.box((0.279, 0.023, 0.037), (0, -2.963+i*0.045, 0.245+0.014*math.sin(i*0.84)))
    else:
        hm.side([(-2.104, -0.69), (-2.31, 0.087), (-2.644, 0.239), (-2.78, 0.236),
                 (-2.888, 0.146), (-2.928, -0.01), (-2.839, -0.154), (-2.613, -0.303),
                 (-2.436, -0.69)], 0.26, bev=0.026)
        hm.side(rounded(0.393, 0.247, 0.12, 6), 0.843, M=T(0, -2.647, 0.003) @ RX(-27), cut=True)
    gs = add(Part(13, "Grip safety", finish, "Frame", explode=(0, -3.6, 0.36)))
    tail = [(-3.195, -0.784), (-3.375, -0.827), (-3.446, -0.931), (-3.419, -1.053),
            (-3.331, -1.111)] if gi else [(-3.203, -0.796), (-3.449, -0.755), (-3.643, -0.634),
            (-3.585, -0.864), (-3.406, -1.031), (-3.172, -1.129)]
    gs.side([(-2.269, -0.568), (-2.816, -0.758), *tail, (-2.92, -1.117), (-2.719, -1.197),
             (-2.578, -1.362), (-2.52, -1.563), (-2.541, -1.848), (-2.619, -2.129),
             (-2.788, -2.446), (-2.386, -2.48), (-2.01, -1.267)], 0.74, bev=0.053)
    housing = add(Part(27, "Backstrap", finish, "Frame", explode=(0, -3.96, -2.16)))
    housing.side([(-2.38, -2.372), (-2.782, -2.438), (-3.165, -3.205), (-3.452, -3.902),
                  (-3.485, -4.181), (-3.397, -4.282), (-2.89, -4.332)], 0.757, bev=0.056)
    if style != "2011":
        housing.tube(0.125, 0.072, 0.138, (0, -3.265, -4.372), axis="X", seg=18)
    for num, y, z, r in ((15, -2.357, -0.644, 0.069), (40, -1.989, -0.902, 0.045),
                         (28, -3.111, -4.095, 0.072)):
        add(Part(num, "Frame pin", finish, "Frame", explode=None)).cyl(r, 0.914, (0, y, z), axis="X", seg=16)
    add(Part(32, "Plunger tube", finish, "Frame", explode=None)).cyl(0.081, 0.839, (-0.463, -1.199, -0.556))
    safety = add(Part(37, "Thumb safety", finish, "Frame", explode=(0, -0.36, 2.34)))
    for side in ((-1,) if gi else (-1, 1)):
        safety.side([(-2.971, -0.862), (-2.359, -0.472), (-2.217, -0.307), (-1.96, -0.455),
                     (-1.615, -0.5), (-1.759, -0.778), (-2.493, -1.084)], 0.078, x=side*0.449)
        safety.side([(-2.59, -0.708), (-2.22, -0.563), (-1.725, -0.523), (-1.726, -0.626),
                     (-2.156, -0.685), (-2.526, -0.822)], 0.234 if not gi else 0.136, x=side*0.536, bev=0.032)
    stop = add(Part(43, "Slide stop", finish, "Frame", explode=(0, 5.8, 1)))
    stop.side([(-0.83, -0.45), (0.388, -0.45), (0.437, -0.712), (0.333, -0.807),
               (-0.731, -0.749)], 0.118, x=-0.475, bev=0.038)
    for i in range(4):
        stop.box((0.11, 0.474, 0.028), (-0.542, -0.525, -0.495-i*0.049))
    stop.cyl(0.103, 1.013, (0, 0.285, -0.649), axis="X")
    catch = add(Part(19, "Magazine catch", finish, "Frame", explode=None))
    catch.cyl(0.143, 1.163, (0, -0.826, -1.67), axis="X")
    catch.cyl(0.065, 0.041, (0.583, -0.826, -1.67), axis="X")
    for i in range(5):
        catch.box((0.046, 0.028, 0.217), (-0.582, -0.924+i*0.049, -1.67))



def stocks(add, finish):
    earth = finish == "Coyote"
    screws = [(-1.39, -1.042), (-2.364, -3.768)]
    for side, number in ((-1, 45), (1, 46)):
        offset = (side*2.38, 0, -2.67)
        panel = add(Part(number, "Stock", "G10" if earth else "OldWood", "Grips", explode=offset))
        panel.side([(-1.841, -0.69), (-1.715, -0.591), (-1.252, -0.612), (-0.678, -0.748),
                    (-0.655, -0.828), (-1.751, -4.33), (-1.857, -4.395), (-3.05, -4.21),
                    (-3.149, -4.099)], 0.214, x=side*0.515, bev=0.073)
        if earth:
            laminate(add, side, offset)
        rows = []
        for i in range(48):
            z = -0.811-i*0.069
            left = -1.74+(z+0.811)*0.378
            right = -0.821+(z+0.811)*0.309
            rows.append((z, left, right))
        checkering(panel, side*0.615, rows, 0.115, 0.054, 0.062, 0.032 if earth else 0.047)
        for i, (y, z) in enumerate(screws):
            screw = add(Part(47, "Slotted screw", finish, "Frame", explode=None,
                             label="47" if side < 0 and i == 0 else ""))
            screw.cyl(0.168, 0.064, (side*0.649, y, z), axis="X")
            screw.cyl(0.131, 0.049, (side*0.687, y, z), axis="X")
            screw.box((0.073, 0.305, 0.036), (0, 0, 0), M=T(side*0.728, y, z) @ RX(65-i*34), cut=True)


def laminate(add, side, offset):
    # Irregular bands flow around the thumb recess. Vary their width and
    # colour separately from the checkering so the pattern survives distance.
    layers = [add(Part("45a", "Laminate", mat, "Grips", explode=offset, label=""))
              for mat in ("HideLeather", "Coyote", "Gunmetal")]
    for i in range(14):
        t = (i+0.5)/14
        points = []
        for j in range(29):
            u = j/28
            z = -0.723-0.129*t-u*(3.402+0.02*t)
            wave = math.sin(2.4*i+u*33)*0.013+math.sin(i+u*14)*0.018
            wave += 0.186*math.exp(-((u-0.263)/0.059)**2)*math.sin(t*math.pi)
            y = -1.75+t*0.967-u*(1.285-0.222*t)+wave
            w = (0.017+0.009*math.cos(i*1.4+u*22))*(1.38 if i%4 == 0 else 1)
            points.append((y, z, w))
        layers[(0, 1, 1, 2, 1, 0)[i%6]].side([(y-w, z) for y, z, w in points] +
            [(y+w, z) for y, z, w in reversed(points)], 0.026, x=side*0.623, bev=0)


def wide_grip(add):
    # A separate, wider polymer grip module, scalloped behind the magazine
    # catch, with a flared metal skirt following the magazine's base angle.
    grip = add(Part(45, "Grip module", "Polymer", "Grips", explode=(0, 0, -2.85)))
    grip.side([(-1.851, -0.597), (-0.936, -0.597), (-0.664, -0.941), (-0.446, -1.038),
               (-0.568, -1.495), (-0.611, -1.844), (-0.749, -2.098), (-0.919, -2.317),
               (-1.004, -2.645), (-0.974, -2.81), (-1.449, -4.46), (-3.34, -4.225),
               (-2.476, -2.04), (-2.243, -1.837)], 1.12, bev=0.105)
    for side in (-1, 1):
        offset = (side*2.15, 0, -2.85)
        panel = add(Part(46, "Inset", "Rubber", "Grips", explode=offset, label=""))
        panel.side([(-1.819, -0.762), (-1.71, -0.681), (-1.105, -0.681), (-0.99, -0.859),
                    (-1.08, -1.132), (-1.384, -1.261), (-1.445, -1.446), (-1.212, -1.622),
                    (-1.136, -1.853), (-1.282, -1.932), (-1.443, -2.154), (-1.55, -2.439),
                    (-1.334, -2.682), (-1.784, -4.244), (-3.076, -4.066)], 0.079, x=side*0.555, bev=0.036)
        rows = []
        for i in range(51):
            z = -0.813-i*0.063
            left = -1.74+(z+0.813)*0.371
            right = min(-1.167, -1.413+(z+2.67)*0.293)
            if -2.632 < z < -1.15:
                right = min(right, -1.597 if z < -1.97 else -1.526)
            rows.append((z, left, right))
        checkering(panel, side*0.59, rows, 0.108, 0.052, 0.059, 0.036)
        screw = add(Part(47, "Grip screw", "Steel", "Frame", explode=None))
        screw.tube(0.15, 0.079, 0.114, (side*0.614, -1.489, -1.009), axis="X", seg=16)
    well = add(Part("45b", "Flared magwell", "Gunmetal", "Grips", explode=(0, 0, -3.7), label=""))
    well.loft([[(x, y, z) for x, y in rounded(w, d, 0.308, 6)]
               for w, d, z in ((1.163, 1.97, 0.187), (1.317, 2.109, 0.124), (1.507, 2.213, -0.073),
                               (1.488, 2.186, -0.161), (1.35, 2.139, -0.219))],
              M=T(0, -2.41, -4.299) @ RX(-8))

