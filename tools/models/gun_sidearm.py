"""Exterior game meshes. The two Whisper looks share the arrival's grip origin.
The intro moves any group called Slide, including the Mark IV's rear bolt.
"""
from gunparts import Part, platform, rounded, T, RX, RY, weapon_light

ORIGIN = (0, -1.253, -1.606)


def diamond_panel(part, mount, x, center, width, height, rows=14, cols=7):
    """Shallow relief on grip panels. Staggered rows avoid dozens of boolean cuts."""
    for row in range(rows):
        for col in range(cols - row % 2):
            y = center[0] + (col + (row % 2 - cols + 1) / 2) * width / cols
            z = center[1] + (row - (rows - 1) / 2) * height / rows
            u, v = width * 0.45 / cols, height * 0.8 / rows
            part.side([(y-u, z), (y, z+v), (y+u, z), (y, z-v)], 0.042, x=x, bev=0, M=mount)


def lower(parts, length, rake, finish, nose, *, square=False, ribbed=False):
    mount = T(*ORIGIN) @ RX(-rake)
    frame = Part(1, "Frame", "Gunmetal", "Frame")
    frame.side([(-2.42, -0.39), (nose, -0.39), (nose, -0.85), (nose-0.19, -1.02),
                (-0.02, -1.02), (-0.58, -1.84), (-1.97, -1.62), (-2.04, -1.19),
                (-2.29, -0.98), (-2.55, -0.92)], 0.88, bev=0.069)
    frame.loft([[(x, y+dy, z) for x, y in rounded(w, depth, 0.24)]
                for z, dy, w, depth in ((0.58, -0.04, 0.91, 1.69), (-0.52, -0.04, 0.96, 1.56),
                    (-length+0.36, 0, 0.97, 1.76), (-length, 0.03, 0.94, 1.73))], M=mount)
    # Narrow loop with a visible air gap all around the trigger.
    guard = [(1.84, -0.94), (1.77, -2.11), (-0.45, -2.11)] if square else [
        (1.56, -0.94), (1.69, -1.34), (1.65, -1.68), (1.49, -1.92), (1.14, -2.08),
        (0.71, -2.12), (0.18, -2.07), (-0.28, -1.97), (-0.46, -1.85)]
    frame.side([(-0.55, -1.55), (-0.05, -0.95)] + guard, 0.36, bev=0.038)
    frame.side([(-0.32, -1.58), (-0.05, -1.04), (1.32, -1.04), (1.49, -1.33), (1.43, -1.68),
                (1.15, -1.87), (0.72, -1.96), (-0.21, -1.86)], 0.64, cut=True)
    trigger = Part(2, "Trigger", "Gunmetal", "Trigger", (0, 2.2, -2.2))
    trigger.side([(0.15, -0.91), (0.59, -0.91), (0.49, -1.23), (0.5, -1.47),
                  (0.73, -1.74), (0.64, -1.8), (0.32, -1.6), (0.22, -1.37)], 0.25, bev=0.031)
    grips = Part(3, "Grip panels", finish, "Grips", (2.3, 0, -1.2))
    for sx in (-1, 1):
        grips.side([(-0.78, 0.01), (-0.53, 0.39), (0.44, 0.39), (0.73, 0.09),
                    (0.65, -0.45), (0.83, -length+0.21), (0.64, -length+0.06),
                    (-0.59, -length+0.06), (-0.85, -length+0.26)], 0.27, x=sx*0.471, bev=0.115, M=mount)
        if ribbed:
            for k in range(8):
                grips.box((0.065, 0.94, 0.108), (sx*0.601, 0, -0.53-k*0.263), M=mount, bev=0.023)
        else:
            diamond_panel(grips, mount, sx*0.605, (0, -length/2+0.08), 1.01, length-0.92)
        for z in (0.04, -length+0.32):
            frame.cyl(0.095, 0.09, (sx*0.587, 0, z), axis="X", seg=12, M=mount)
        frame.cyl(0.12, 0.1, (sx*0.451, -0.41, -0.77), axis="X", seg=14)
    mag = Part(4, "Magazine", "Gunmetal", "Magazine", (0, -1, -4))
    mag.box((0.69, 1.16, length), (0, 0, -length/2-0.05), M=mount, bev=0.074)
    mag.box((0.99, 1.82, 0.19), (0, 0.09, -length-0.074), M=mount, bev=0.058)
    parts.extend([frame, trigger, grips, mag])
    return frame


def sights(rear, front, y0, y1, height):
    rear.box((0.68, 0.42, 0.15), (0, y0, height-0.23), bev=0.028)
    for sx in (-1, 1):
        rear.box((0.219, 0.24, 0.22), (sx*0.212, y0-0.065, height-0.11), bev=0.022)
    front.side([(y1-0.36, height-0.35), (y1+0.05, height-0.35),
                (y1+0.03, height-0.12), (y1-0.12, height), (y1-0.29, height)], 0.13, bev=0.017)


def whisper(mark):
    parts = []
    target = mark == "IV"
    frame = lower(parts, 3.03 if target else 2.36, 23 if target else 15,
                  "Polymer" if target else "Wood", 3.63 if target else 2.49, square=target)
    slide = Part(5, "Bolt" if target else "Open slide", "Gunmetal", "Slide", (0, -3, 2.6))
    barrel = Part(6, "Fixed upper", "Gunmetal" if target else "Stainless", "Barrel", (0, 2, 3.1))
    parts.extend([slide, barrel])
    if target:
        # Tubular fixed upper, flattened side window and a scalloped pair of ears.
        end = 5.95
        barrel.cyl(0.535, 5.65, (0, 0.615, 0), seg=32)
        barrel.cyl(0.455, 2.66, (0, 4.67, 0), seg=32)
        barrel.cyl(0.51, 0.18, (0, 5.74, 0), seg=28)
        barrel.side([(0.06, -0.17), (1.35, -0.17), (1.47, 0.23), (1.25, 0.43),
                     (0.21, 0.43), (0.06, 0.19)], 0.66, x=0.59, cut=True)
        slide.cyl(0.4, 4.04, (0, -0.38, 0), seg=24)
        slide.cyl(0.52, 0.25, (0, -2.45, 0), seg=28)
        for sx in (-1, 1):
            slide.box((0.35, 0.4, 0.71), (sx*0.49, -2.42, 0), bev=0.11)
            for k in range(5):
                slide.box((0.068, 0.23, 0.046), (sx*0.663, -2.42, -0.2+k*0.1))
        barrel.box((0.64, 2.97, 0.18), (0, 1.23, 0.5), bev=0.031)
        for k in range(8):
            barrel.box((0.79, 0.215, 0.1), (0, -0.14+k*0.39, 0.62), bev=0.023)
        barrel.box((0.58, 1.18, 0.18), (0, -1.47, 0.52), bev=0.035)
        sights(barrel, barrel, -1.81, 5.51, 0.805)
        frame.cyl(0.172, 1.03, (0, -1.76, -0.71), axis="X", seg=16)
        frame.box((1.13, 0.62, 0.13), (0, -1.53, -0.69), bev=0.043)
    else:
        end = 2.99
        slide.side([(-2.27, -0.44), (2.58, -0.44), (2.58, -0.04), (2.25, 0.04),
                    (0.26, 0.04), (-0.08, 0.46), (-2.13, 0.46), (-2.31, 0.26)], 1.0, bev=0.064)
        slide.box((0.76, 3.45, 0.81), (0, 1.39, 0.18), cut=True)
        barrel.cyl(0.319, 3.23, (0, 1.39, 0.092), seg=28)
        barrel.box((0.682, 0.83, 0.54), (0, 0.25, 0.087), bev=0.09)
        frame.cyl(0.171, 0.99, (0, 2.16, -0.62), axis="X", seg=20)
        for sx in (-1, 1):
            for k in range(8):
                slide.box((0.077, 0.054, 0.64), (sx*0.483, -2.03+k*0.115, -0.03), cut=True)
            frame.cyl(0.16, 0.11, (sx*0.47, -1.83, -0.67), axis="X", seg=18)
            frame.box((0.153, 0.59, 0.13), (sx*0.48, -1.59, -0.65), bev=0.038)
        sights(slide, barrel, -1.93, 2.51, 0.64)
        hammer = Part(7, "Spur", "Gunmetal", "Hammer", (0, -3, 0))
        hammer.side([(-2.06, -0.73), (-2.27, 0.01), (-2.56, 0.23), (-2.77, 0.18),
                     (-2.78, 0.04), (-2.54, -0.3), (-2.4, -0.67)], 0.32, bev=0.038)
        parts.append(hammer)
    # Slim silhouette with contrasting end bands. The lamp stays with the frame.
    axis = 0 if target else 0.092
    length = 5.15 if target else 4.53
    can = Part(8, "Suppressor", "Polymer", "Suppressor", (0, 4.5, 0))
    can.cyl(0.486, length, (0, end+length/2, axis), seg=32)
    for offset in (0.09, 0.26, length-0.19):
        can.cyl(0.512, 0.105, (0, end+offset, axis), seg=32)
    can.tube(0.445, 0.13, 0.091, (0, end+length+0.038, axis), seg=32)
    parts.append(can)
    # Scale the whole lamp, including its lens and clamp, around the mount.
    front = 3.89 if target else 3.21
    lamps = weapon_light("L", 0, 0, length=2.16 if target else 1.88)
    for lamp in lamps:
        for mesh in [lamp.bm] + lamp.cutters:
            for v in mesh.verts:
                v.co *= 0.76 if target else 0.62
                v.co.y += front
                v.co.z -= 0.99
    parts.extend(lamps)
    return parts


# Makarov uses the legacy front-facing +Y ("Rifle") export in Assets.Weapons.
@platform("makarov", "Rifle", {"Makarov": {}}, origin=ORIGIN)
def makarov(o):
    parts = []
    f = lower(parts, 2.72, 12, "OldWood", 2.91)
    s = Part(5, "Rounded slide", "Gunmetal", "Slide", (0, 0, 2))
    s.front([(-0.48, -0.43), (0.48, -0.43), (0.48, 0.19), (0.38, 0.39),
             (0.2, 0.5), (-0.2, 0.5), (-0.38, 0.39), (-0.48, 0.19)], 5.98, y=0.7, bev=0.043)
    s.box((0.88, 0.88, 0.57), (0, 3.25, -0.58), bev=0.13)
    s.box((0.58, 1.18, 0.48), (0.54, 0.24, 0.32), cut=True)
    s.cyl(0.243, 0.57, (0, 3.64, 0), cut=True)
    for sx in (-1, 1):
        for k in range(10):
            s.box((0.065, 0.05, 0.62), (sx*0.47, -1.89+k*0.103, -0.08), cut=True)
    s.cyl(0.178, 0.15, (-0.48, -1.81, 0.073), axis="X", seg=16)
    s.box((0.14, 0.78, 0.148), (-0.536, -1.52, 0.09), bev=0.043)
    sights(s, s, -2.01, 3.42, 0.69)
    barrel = Part(6, "Barrel", "Gunmetal", "Barrel", (0, 2, 1))
    barrel.tube(0.226, 0.144, 4.02, (0, 1.68, 0), seg=24)
    f.tube(0.14, 0.091, 0.19, (0, -2.38, -0.21), axis="X", seg=18)
    f.box((0.17, 0.35, 0.39), (0, -2.27, -0.42), bev=0.043)
    return parts + [s, barrel]


@platform("arc", "Pistol", {"ArcPistol": {}}, origin=ORIGIN)
def arc(o):
    parts = []
    f = lower(parts, 3.0, 19, "Polymer", 4.47, square=True, ribbed=True)
    shell = Part(5, "Insulator", "Polymer", "Frame", (0, 0, 2))
    shell.side([(-2.4, -0.51), (4.91, -0.51), (4.91, 0.31), (4.48, 0.7),
                (-1.65, 0.7), (-2.4, 0.19)], 1.22, bev=0.11)
    coil = Part(6, "Coil", "ArcCoil", "Cell", (0, 2, 0))
    coil.cyl(0.478, 5.73, (0, 2.29, 0), seg=22)
    for k in range(6):
        shell.box((1.6, 0.32, 0.72), (0, 0, 0), M=T(0, 0.22+k*0.62, 0.06) @ RX(-26), cut=True)
    for sx in (-1, 1):
        f.box((0.09, 1.41, 0.49), (sx*0.597, -1.18, -0.07), bev=0.039)
        for k in range(3):
            coil.box((0.045, 0.26, 0.098), (sx*0.641, -1.56+0.38*k, -0.07), bev=0.013)
        f.box((0.175, 2.35, 0.28), (sx*0.44, 3.38, -0.96), bev=0.05)
    muzzle = Part(7, "Emitter", "Stainless", "Barrel", (0, 3, 0))
    muzzle.tube(0.57, 0.34, 0.51, (0, 5.01, 0), seg=12)
    for k in range(4):
        muzzle.box((0.33, 0.84, 0.15), (0, 0, 0), M=T(0, 5.18, 0) @ RY(45+k*90) @ T(0, 0, 0.51), bev=0.048)
    sights(shell, shell, -1.28, 4.4, 0.91)
    return parts + [shell, coil, muzzle]
