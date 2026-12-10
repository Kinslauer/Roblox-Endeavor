# The Front's staged buildings, v2 for the detail pass (2026-12-10, "a pass like this over everything"), on kitlib:
# two footprints (Farmhouse 18 x 16 x 9, Hall 24 x 20 x 12), each with the four stages Battlefield swaps through
# (1 intact -> 2 damaged -> 3 ruined -> 4 rubble). Origin at the footprint centre on the ground; walls run along X
# (width) and Y (depth), height is Z; the door is in the -Y wall. The wall hull (where the walls stand, how thick,
# where the openings are) is v1's, so cover and the way in stay where they were; the detail rides on it: plaster over
# brick with bare patches, quoins, string course and cornice, framed windows with sills, lintels and shutters, a
# door leaf, tiled gable roof with gable ends, ridge, gutters and a chimney, plank floor and a few things inside.
# Run: blender -b --python tools/models/front_buildings.py [-- Farmhouse_1 ...] -> out/FrontBld_<Kit>_<stage>.fbx
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M
from mathutils import Matrix, Vector

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
T = 1.0   # wall thickness


def centred(k, W, D):
    for x, y in ((W / 2 + 1.2, 0), (-W / 2 - 1.2, 0), (0, D / 2 + 1.2), (0, -D / 2 - 1.2)):
        k.box("DarkMetal", (0.05, 0.05, 0.05), M((x, y, 0.025)))


class Side:
    """A wall's frame: local x along the wall, local -y outward, z up."""

    def __init__(self, name, L, m):
        self.name, self.L, self.m = name, L, m


def sides(W, D):
    R = lambda d: Matrix.Rotation(math.radians(d), 4, "Z")
    Tr = lambda x, y: Matrix.Translation((x, y, 0))
    return {"front": Side("front", W, Tr(0, -D / 2)), "back": Side("back", W, Tr(0, D / 2) @ R(180)),
            "left": Side("left", D, Tr(-W / 2, 0) @ R(-90)), "right": Side("right", D, Tr(W / 2, 0) @ R(90))}


def openings(L, windows, door):
    slots = windows + (1 if door else 0)
    pitch = L / (slots + 1)
    out = []
    for i in range(slots):
        cx = -L / 2 + pitch * (i + 1)
        is_door = door and i == slots // 2
        out.append((cx, 3.0 if is_door else 2.4, is_door))
    return out


def wall(k, s, H, windows, door=False, top=1.0, frac=1.0, ruin=0.0, mat="Brick", stage=1):
    """One wall on its side frame. top/frac cut it like v1; ruin > 0 makes the top jagged (piece by piece)."""
    g = k.rng
    L = s.L
    H2 = H * top
    keep = -L / 2 + L * frac
    ops = openings(L, windows, door)

    def piece(xa, xb, za, zb, material=mat):
        xb = min(xb, keep)
        if xb - xa < 0.2 or zb - za < 0.2:
            return
        if ruin:
            # cut in 0.8 columns, each with its own broken top
            n = max(1, int((xb - xa) / 0.8))
            w = (xb - xa) / n
            for i in range(n):
                x0 = xa + i * w
                ztop = zb - (g.uniform(0, ruin) if zb >= H2 - 0.01 else 0)
                if ztop - za < 0.2:
                    continue
                k.box(material, (w + 0.02, T, ztop - za), s.m @ M((x0 + w / 2, 0, (za + ztop) / 2)), dent=0.03)
        else:
            k.box(material, (xb - xa, T, zb - za), s.m @ M(((xa + xb) / 2, 0, (za + zb) / 2)), dent=0.015)

    cursor = -L / 2
    for cx, ow, is_door in ops:
        piece(cursor, cx - ow / 2, 0, H2)
        if is_door:
            piece(cx - ow / 2, cx + ow / 2, min(6.0, H2 * 0.75), H2)
        else:
            piece(cx - ow / 2, cx + ow / 2, 0, min(2.5, H2 * 0.3))
            piece(cx - ow / 2, cx + ow / 2, min(5.2, H2 * 0.7), H2)
        cursor = cx + ow / 2
    piece(cursor, L / 2, 0, H2)

    # dressing on the outer face (local -y), only where the wall still stands
    face = -T / 2 - 0.04
    for cx, ow, is_door in ops:
        if cx + ow / 2 > keep:
            continue
        if is_door:
            dz = min(6.0, H2 * 0.75)
            if dz > H2 - 0.1:
                continue
            for sx in (-1, 1):
                k.box("OldWood", (0.25, 0.3, dz), s.m @ M((cx + sx * (ow / 2 - 0.12), face + 0.1, dz / 2)))
            k.box("Concrete", (ow + 0.8, 0.35, 0.45), s.m @ M((cx, face, dz + 0.2)), bevel=0.04)
            k.box("Concrete", (ow + 0.6, 0.9, 0.2), s.m @ M((cx, face - 0.3, 0.1)), bevel=0.04)   # the step
            if stage <= 2:   # the door leaf, standing ajar inward
                k.box("OldWood", (ow - 0.4, 0.14, dz - 0.15), s.m @ M((cx - ow / 2 + 0.2, 0.3, dz / 2), (0, 0, -55)) @ M(((ow - 0.4) / 2, 0, 0)), dent=0.01)
        else:
            sz, lz = min(2.5, H2 * 0.3), min(5.2, H2 * 0.7)
            if lz > H2 - 0.1:
                continue
            k.box("Concrete", (ow + 0.5, 0.5, 0.2), s.m @ M((cx, face - 0.1, sz - 0.05)), bevel=0.03)          # sill
            k.box("Concrete", (ow + 0.6, 0.3, 0.45), s.m @ M((cx, face + 0.05, lz + 0.2)), bevel=0.03)        # lintel
            for sx in (-1, 1):
                k.box("OldWood", (0.16, 0.25, lz - sz), s.m @ M((cx + sx * (ow / 2 - 0.08), 0.0, (sz + lz) / 2)))
            k.box("OldWood", (ow, 0.25, 0.14), s.m @ M((cx, 0.0, (sz + lz) / 2)))                              # transom
            k.box("OldWood", (0.1, 0.22, lz - sz), s.m @ M((cx, 0.0, (sz + lz) / 2)))                          # mullion
            if stage == 1 and g.random() < 0.6:
                k.box("GlassDark", (ow - 0.3, 0.04, (lz - sz) / 2 - 0.2), s.m @ M((cx - 0.05 * g.random(), 0.02, sz + (lz - sz) * 0.73)))
            # shutters: open against the wall, one hanging by a hinge on damaged houses
            for sx in (-1, 1):
                if stage >= 3 or (stage == 2 and g.random() < 0.5):
                    continue
                hang = stage == 2 or g.random() < 0.2
                rot = (0, 25 * sx, 8 * sx) if hang else (0, 0, 0)
                k.box("Olive", (ow / 2 - 0.05, 0.08, lz - sz - 0.1),
                      s.m @ M((cx + sx * (ow / 2 + ow / 4 + 0.05), face - 0.04, (sz + lz) / 2 - (0.2 if hang else 0)), rot), dent=0.01)
    # plaster over the brick, patches fallen away to show it; quoins at the corners; the string course
    if mat == "Brick":
        cz = 0.9
        x = -L / 2 + 0.6
        while x < min(L / 2 - 0.6, keep - 0.4):
            w = g.uniform(0.9, 1.8)
            z = cz
            while z < H2 - 0.8:
                h = g.uniform(0.8, 1.6)
                if g.random() < (0.07 if stage == 1 else 0.12):
                    inside = any(abs(x + w / 2 - cx) < ow / 2 + w / 2 and (is_door or (z + h > min(2.5, H2 * 0.3) and z < min(5.2, H2 * 0.7)))
                                 for cx, ow, is_door in ops)
                    if not inside:
                        k.box("Plaster", (w, 0.08, min(h, H2 - 0.6 - z)), s.m @ M((x + w / 2, face + 0.01, z + min(h, H2 - 0.6 - z) / 2)))
                z += h
            x += w
        for end in (-1, 1):
            ex = end * (L / 2 + 0.05)
            if ex > keep:
                continue
            for i in range(int(H2 / 0.9)):
                k.box("Concrete", (0.9 if i % 2 else 0.55, 0.2, 0.42), s.m @ M((ex - end * (0.45 if i % 2 else 0.28), face - 0.03, 0.4 + i * 0.9)))
        if top >= 0.99:
            k.box("Brick", (min(L, keep + L / 2) + 0.3, 0.3, 0.35), s.m @ M((-L / 2 + min(L, keep + L / 2) / 2, face - 0.05, H - 0.4)))   # cornice
        if H2 > 4.8:
            k.box("Brick", (min(L, keep + L / 2), 0.2, 0.25), s.m @ M((-L / 2 + min(L, keep + L / 2) / 2, face - 0.05, 4.8)))   # string course
    # soot over the openings of burnt walls
    if stage >= 2:
        for cx, ow, is_door in ops:
            lz = min(6.0 if is_door else 5.2, H2 * (0.75 if is_door else 0.7))
            if cx > keep or lz > H2 - 0.6:
                continue
            k.box("Char", (ow * 0.9, 0.04, min(1.6, H2 - lz - 0.2)), s.m @ M((cx, face - 0.05, lz + 0.5 + min(1.6, H2 - lz - 0.2) / 2)))


def roof(k, W, D, H, frac=1.0, holes=0.0):
    """A clay-tiled gable along X: rafters, battens, rows of tiles (some gone), ridge, gutters, brick gable ends."""
    g = k.rng
    rise = D * 0.22
    slope = math.atan2(rise, D / 2)
    run = math.hypot(rise, D / 2) + 0.7
    xl = -W / 2 - 0.5
    xr = -W / 2 + W * frac + 0.5
    for side in (-1, 1):
        base = Matrix.Translation((0, side * D / 4, H + rise / 2)) @ Matrix.Rotation(-side * slope, 4, "X")
        k.box("OldWood", (xr - xl, run, 0.12), base @ M(((xl + xr) / 2, 0, -0.12)))     # sarking boards
        rows = int(run / 0.55)
        for r in range(rows):
            yy = -run / 2 + (r + 0.5) * run / rows
            # tiles laid in short runs so missing ones leave gaps
            x = xl
            while x < xr - 0.2:
                w = min(g.uniform(1.6, 3.2), xr - x)
                if g.random() > holes:
                    k.box("RoofTile", (w, 0.62, 0.09), base @ M((x + w / 2, yy * side, 0.02 + 0.03 * (r % 2)), (side * -6, 0, 0)))
                x += w
        k.tube("Rust", [(xl, side * (D / 2 + 0.55), H - 0.15), (xr, side * (D / 2 + 0.55), H - 0.15)], 0.12, seg=6)   # gutter
    k.cyl("RoofTile", 0.22, xr - xl, M(((xl + xr) / 2, 0, H + rise + 0.08), (0, 90, 0)), seg=8)                        # ridge
    for i in range(max(2, int((xr - xl) / 2.4))):   # rafters showing under the eaves
        x = xl + 0.4 + i * 2.4
        for side in (-1, 1):
            k.box("OldWood", (0.25, 0.9, 0.3), M((x, side * (D / 2 + 0.3), H - 0.05), (side * -math.degrees(slope), 0, 0)))
    # gable ends: brick triangles on the walls
    for gx, keepit in ((-W / 2, True), (W / 2, frac >= 0.99)):
        if keepit:
            k.prism("Brick", [(-D / 2, 0), (D / 2, 0), (0, rise)], T, M((gx, 0, H)) @ Matrix.Rotation(math.radians(90), 4, "Z"))
    if frac < 0.99:   # the broken edge: rafters sticking out over the gap
        for i in range(4):
            x = xr - 0.3 + g.uniform(0, 1.0)
            for side in (-1, 1):
                k.tube("Char", [(x, side * D / 2, H), (x + g.uniform(0.3, 1.4), side * D / 4, H + rise * 0.5 + g.uniform(-0.6, 0))], 0.13, seg=5)


def chimney(k, x, y, H, D, broken=False):
    rise = D * 0.22
    top = H + rise + 1.6 - (1.4 if broken else 0)
    k.box("Brick", (1.8, 1.8, top), M((x, y, top / 2)), dent=0.02)          # the stack stands on the ground (a ruin shows it whole)
    k.box("SootBrick", (2.2, 0.3, 1.6), M((x, y - 1.0, 0.8)), dent=0.02)     # the hearth
    if not broken:
        k.box("Concrete", (2.1, 2.1, 0.25), M((x, y, top + 0.1)), bevel=0.03)
        for dx in (-0.4, 0.4):
            k.cyl("Rust", 0.18, 0.6, M((x + dx, y, top + 0.5)), seg=8)


def floor(k, W, D, stage):
    """Plank floor on joists; burnt through in the middle of a ruined house."""
    g = k.rng
    n = int((W - 2 * T) / 0.5)
    for i in range(n):
        x = -W / 2 + T + 0.25 + i * 0.5
        if stage >= 3 and abs(x) < W * 0.2 and g.random() < 0.6:
            continue
        k.box("OldWood" if stage < 3 or g.random() < 0.6 else "Char", (0.48, D - 2 * T, 0.12), M((x, 0, 0.24)), dent=0.005)
    k.box("Plaster", (W - 2 * T, D - 2 * T, 0.18), M((0, 0, 0.09)))


def furnish(k, W, D, stage):
    g = k.rng
    if stage >= 4:
        return
    # a table and a fallen chair, a cupboard against the back wall, a stove with its pipe
    tx, ty = -W * 0.18, D * 0.1
    if stage <= 2:
        k.box("OldWood", (2.4, 1.2, 0.12), M((tx, ty, 1.35)))
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.box("OldWood", (0.12, 0.12, 1.25), M((tx + sx * 1.05, ty + sy * 0.45, 0.7)))
        k.box("OldWood", (0.6, 0.6, 0.08), M((tx + 1.8, ty - 0.6, 0.35), (80, 0, 20)))
        k.box("OldWood", (1.6, 0.6, 2.4), M((W * 0.25, D / 2 - T - 0.35, 1.5)), dent=0.02)
        k.box("Housing", (1.0, 0.9, 1.1), M((W / 2 - T - 0.7, D * 0.25, 0.85)), bevel=0.05)
        k.tube("Housing", [(W / 2 - T - 0.7, D * 0.25, 1.4), (W / 2 - T - 0.7, D * 0.25, 3.2), (W / 2 - T - 0.2, D * 0.25, 3.6)], 0.12, seg=8)
    for i in range(2 if stage <= 2 else 1):
        k.box("Olive", (1.0, 0.6, 0.7), M((-W / 2 + T + 0.9, -D / 2 + T + 0.8 + i * 0.7, 0.65), (0, 0, g.uniform(-10, 10))), bevel=0.03)


def rubble(k, cx, cy, radius, count, zmax, seed, mats=("Brick", "Rubble", "Plaster")):
    """A heap: one lumpy mound plus broken bricks, plaster slabs and timber thrown on it."""
    g = k.rng
    k.ball("Rubble", 1.0, M((cx, cy, 0.0), (0, 0, g.uniform(0, 90)), (radius, radius * 0.8, zmax * 0.8)), subd=2, lump=0.2, seed=seed)
    for i in range(count):
        a, r = g.uniform(0, math.tau), radius * math.sqrt(g.random())
        sz = (g.uniform(0.6, 1.9), g.uniform(0.5, 1.2), g.uniform(0.3, 0.8))
        z = max(0.1, zmax * 0.8 * (1 - (r / radius) ** 2)) + sz[2] / 2 - 0.2
        k.box(mats[i % len(mats)], sz, M((cx + r * math.cos(a), cy + r * math.sin(a), z), (g.uniform(-25, 25), g.uniform(-25, 25), g.uniform(0, 90))), dent=0.03)
    for i in range(max(1, count // 8)):
        a = g.uniform(0, math.tau)
        L = g.uniform(2.0, 4.5)
        k.box("OldWood" if i % 2 else "Char", (L, 0.35, 0.3), M((cx + math.cos(a) * radius * 0.4, cy + math.sin(a) * radius * 0.4, zmax * 0.6),
                                                                 (g.uniform(-20, 20), g.uniform(-25, 25), math.degrees(a))))


def stage(kit, W, D, H, n):
    k = Kit(f"FrontBld_{kit}_{n}", (len(kit) * 131 + n * 17) % 9999)
    S = sides(W, D)
    if n == 1:
        wall(k, S["front"], H, 2, door=True)
        wall(k, S["back"], H, 2)
        wall(k, S["left"], H, 1)
        wall(k, S["right"], H, 1)
        roof(k, W, D, H)
        chimney(k, W * 0.3, D * 0.2, H, D)
        floor(k, W, D, 1)
        furnish(k, W, D, 1)
    elif n == 2:
        wall(k, S["front"], H, 2, door=True, stage=2)
        wall(k, S["back"], H, 2, top=0.75, frac=0.6, ruin=1.2, stage=2)
        wall(k, S["right"], H, 1, stage=2)
        wall(k, S["left"], H, 1, top=0.55, frac=0.7, ruin=1.5, mat="SootBrick", stage=2)
        roof(k, W, D, H, frac=0.55, holes=0.25)
        chimney(k, W * 0.3, D * 0.2, H, D, broken=True)
        floor(k, W, D, 2)
        furnish(k, W, D, 2)
        rubble(k, W * 0.2, D * 0.35, D * 0.3, 18, 1.6, 2)
        rubble(k, -W * 0.35, -D * 0.1, D * 0.2, 10, 1.2, 3)
    elif n == 3:
        wall(k, S["front"], H, 2, door=True, top=0.5, frac=0.8, ruin=1.8, mat="SootBrick", stage=3)
        wall(k, S["right"], H, 1, top=0.4, frac=0.6, ruin=1.5, mat="SootBrick", stage=3)
        wall(k, S["back"], H, 2, top=0.3, frac=0.35, ruin=1.0, stage=3)
        k.box("Char", (W * 0.4, 0.5, 0.4), M((-W * 0.1, D * 0.1, 0.6), (0, 8, 25)))     # fallen rafter
        k.box("Char", (W * 0.3, 0.45, 0.35), M((W * 0.1, -D * 0.05, 1.2), (0, -14, -40)))
        chimney(k, W * 0.3, D * 0.2, H * 0.55, D, broken=True)
        floor(k, W, D, 3)
        furnish(k, W, D, 3)
        rubble(k, 0, 0, min(W, D) * 0.4, 60, 2.8, 4)
    else:
        rubble(k, 0, 0, min(W, D) * 0.45, 90, 3.6, 5)
        rubble(k, W * 0.3, D * 0.25, min(W, D) * 0.2, 25, 1.8, 6)
        k.box("SootBrick", (W * 0.45, 1.0, 2.2), M((-W * 0.15, -D * 0.3, 0.9), (0, 8, 12)), dent=0.05)   # a wall stub
        for sx in (-1, 1):   # the door frame left standing
            k.box("OldWood", (0.25, 0.3, 5.0), M((-W * 0.15 + sx * 1.4, -D * 0.3 - 0.6, 2.4), (0, sx * 3, 12)))
        k.box("OldWood", (W * 0.35, 0.5, 0.4), M((W * 0.15, D * 0.15, 1.6), (0, -11, -30)))
        k.box("Plaster", (W - 2 * T, D - 2 * T, 0.18), M((0, 0, 0.09)))
    centred(k, W, D)
    return k


KITS = {"Farmhouse": (18, 16, 9), "Hall": (24, 20, 12)}
for kit, (W, D, H) in KITS.items():
    for n in range(1, 5):
        name = f"{kit}_{n}"
        if WANT and name not in WANT:
            continue
        reset()
        k = stage(kit, W, D, H, n)
        # nothing below the ground: the game pivots the model at its bounding box's bottom
        k.warp(lambda c: Vector((c.x, c.y, max(c.z, 0.0))))
        objs = k.export()
        print("BUILT", k.name, len(objs), "parts", sum(len(o.data.polygons) for o in objs), "faces")
print("FRONT BUILDINGS DONE")
