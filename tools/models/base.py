# The Front's faction bases, v2 for the detail pass (2026-12-10, "a pass like this over everything"), on kitlib:
# the concrete bunker (40 x 60 x 12, doorway at -Y), the flagpole (22 tall; the cloth part ends in "_Flag", which
# Battlefield recolours per faction) and the locker terminal (4 x 2 x 6, screen at -Y). Origins and footprints match
# v1, so src/war/server/Battlefield.lua places them as before.
# Run: blender -b --python tools/models/base.py [-- Bunker Flag Locker] -> out/Base_<Name>.fbx
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M, sag

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def centred(k, floor=0.025, axes="xy"):
    """Specks so the bounding box stays centred on the origin (ModelAssets.Spawn pivots at its bottom centre)."""
    vs = [v.co for lst in k.parts.values() for bm, _ in lst for v in bm.verts]
    ax, ay = max(abs(c.x) for c in vs), max(abs(c.y) for c in vs)
    pts = []
    if "x" in axes:
        pts += [(ax - 0.03, 0), (-ax + 0.03, 0)]
    if "y" in axes:
        pts += [(0, ay - 0.03), (0, -ay + 0.03)]
    for x, y in pts:
        k.box("DarkMetal", (0.05, 0.05, 0.05), M((x, y, floor)))


def bag(k, mat, x, y, z, length, yaw=0.0, slump=0.0):
    g = k.rng
    w = 1.25 + g.uniform(-0.08, 0.08)
    k.ball(mat, 0.5, M((x, y, z), (g.uniform(-3, 3), g.uniform(-3, 3), yaw), (length * 1.02, w, 0.8 * (1 - slump))),
           subd=2, lump=0.06, seed=g.randint(0, 9999))
    a = math.radians(yaw)
    for s in (-1, 1):
        ex, ey = x + math.cos(a) * s * length * 0.5, y + math.sin(a) * s * length * 0.5
        k.cyl(mat, 0.09, 0.2, M((ex, ey, z), (0, 90, yaw)), seg=6, r2=0.03)


def bagwall(k, x0, y0, length, rows, yaw=0.0, slump=0.0):
    """A wall of sacks along local X from (x0, y0), turned by yaw."""
    g = k.rng
    n = max(2, round(length / 1.25))
    bl = length / n
    a = math.radians(yaw)
    for row in range(rows):
        off = bl / 2 if row % 2 else 0
        for i in range(n + (1 if row % 2 else 0)):
            u = off + i * bl
            if u - bl / 2 < -0.01 or u + bl / 2 > length + 0.01:
                continue
            mat = "SandbagDark" if g.random() < 0.3 else "Sandbag"
            bag(k, mat, x0 + math.cos(a) * u, y0 + math.sin(a) * u, 0.31 + row * 0.6, bl, yaw + g.uniform(-4, 4),
                slump=g.uniform(0, 0.15) if slump else 0.0)


def drum(k, x, y, z=0.0, tipped=False, mat="Olive"):
    g = k.rng
    rot = (90, 0, g.uniform(0, 180)) if tipped else (0, 0, g.uniform(0, 360))
    base = M((x, y, z + (0.45 if tipped else 0.62)), rot)
    k.cyl(mat, 0.45, 1.24, base, seg=18, dent=0.02)
    for h in (-0.3, 0.3):
        k.ring("Rust", 0.455, 0.03, base @ M((0, 0, h)), seg=18, tseg=4)
    k.cyl("DarkMetal", 0.08, 0.05, base @ M((0.22, 0.1, 0.63)), seg=8)


def crate(k, x, y, z, yaw):
    k.box("Olive", (2.0, 1.2, 1.0), M((x, y, z + 0.5), (0, 0, yaw)), bevel=0.04, dent=0.02)
    k.box("Olive", (2.04, 1.24, 0.12), M((x, y, z + 0.94), (0, 0, yaw)), bevel=0.02)
    for s in (-1, 1):
        k.box("DarkMetal", (0.08, 1.26, 0.9), M((x, y, z + 0.5), (0, 0, yaw)) @ M((s * 0.7, 0, 0)))


def bunker():
    k = Kit("Base_Bunker", 41)
    g = k.rng
    W, D, H, t = 40, 60, 12, 2.0
    fy = -D / 2 + t / 2
    # shell: the walls with a little bevel, formwork lines cast into them
    k.box("Concrete", (W, t, H), M((0, D / 2 - t / 2, H / 2)), bevel=0.12, dent=0.02)
    for s in (-1, 1):
        k.box("Concrete", (t, D, H), M((s * (W / 2 - t / 2), 0, H / 2)), bevel=0.12, dent=0.02)
        k.box("Concrete", (13, t, H), M((s * 13.5, fy, H / 2)), bevel=0.12, dent=0.02)
    k.box("Concrete", (10, t, 3), M((0, fy, H - 1.5)), bevel=0.08)
    for z in [1.5 * i for i in range(1, 8)]:            # board lines on the outside faces
        for s in (-1, 1):
            k.box("Concrete", (0.06, D - 0.4, 0.07), M((s * (W / 2 + 0.01), 0, z)))
        k.box("Concrete", (W - 0.4, 0.06, 0.07), M((0, D / 2 + 0.01, z)))
        for s in (-1, 1):
            k.box("Concrete", (12.6, 0.06, 0.07), M((s * 13.5, -D / 2 - 0.01, z)))
    # sloped buttresses along the long walls
    for s in (-1, 1):
        for y in (-18, -6, 6, 18):
            k.prism("Concrete", [(0, 0), (2.6, 0), (0, 8.5)], 1.6, M((s * W / 2, y, 0), (0, 0, 0 if s > 0 else 180)))
    # roof slab, front and back lips, a spalled corner with rebar showing
    k.box("DarkConcrete", (W + 2, D + 2, 1.2), M((0, 0, H + 0.6)), bevel=0.1, dent=0.02)
    for s in (-1, 1):
        k.box("DarkConcrete", (W + 2, 1.0, 1.5), M((0, s * (D / 2 + 0.5), H + 1.9)), bevel=0.06)
    k.box("DarkConcrete", (2.6, 1.2, 1.0), M((W / 2 - 1.0, -D / 2 - 0.6, H + 0.4), (0, 14, 0)))     # broken lip block
    for i in range(5):
        k.cyl("Rust", 0.05, 1.6 + g.uniform(-0.3, 0.6), M((W / 2 - 0.4 - i * 0.45, -D / 2 - 0.4, H + 1.1), (g.uniform(-20, 20), 0, 0)), seg=6)
    # scars: chipped gouges from shell splinters
    for i in range(26):
        side = g.choice(("front", "left", "right"))
        h = g.uniform(1.0, H - 1.0)
        if side == "front":
            x = g.choice((-1, 1)) * g.uniform(7.5, 19.5)
            k.box("DarkConcrete", (g.uniform(0.3, 0.9), 0.12, g.uniform(0.2, 0.7)), M((x, -D / 2 - 0.02, h), (0, g.uniform(0, 90), 0)))
        else:
            s = -1 if side == "left" else 1
            k.box("DarkConcrete", (0.12, g.uniform(0.3, 0.9), g.uniform(0.2, 0.7)), M((s * (W / 2 + 0.02), g.uniform(-28, 28), h), (g.uniform(0, 90), 0, 0)))
    # the doorway: steel frame, two blast door leaves swung back against the front wall
    for s in (-1, 1):
        k.box("Steel", (0.5, t + 0.3, 9.0), M((s * 5.1, fy, 4.5)), bevel=0.04)
    k.box("Steel", (10.7, t + 0.3, 0.5), M((0, fy, 9.1)), bevel=0.04)
    for s in (-1, 1):
        leaf = M((s * 5.35, -D / 2 - 0.25, 0.05), (0, 0, s * -8)) @ M((s * 2.45, 0, 4.4))
        k.box("DarkMetal", (4.8, 0.35, 8.8), leaf, bevel=0.05, dent=0.03)
        for zz in (-3.2, 0, 3.2):
            k.box("Steel", (4.6, 0.12, 0.3), leaf @ M((0, -0.22, zz)))
        for xx in (-2.0, 2.0):
            for zz in (-4.0, 4.0):
                k.cyl("Steel", 0.08, 0.1, leaf @ M((xx, -0.2, zz), (90, 0, 0)), seg=8)
        k.box("Rust", (0.4, 0.03, 3.0), leaf @ M((g.uniform(-1.5, 1.5), -0.19, -2.5)))
        for zz in (2.6, 6.4):     # hinges
            k.cyl("Steel", 0.16, 0.6, M((s * 5.4, -D / 2 - 0.25, zz)), seg=10)
    k.box("Housing", (0.9, 0.5, 0.45), M((0, -D / 2 - 0.3, 9.8)), bevel=0.04)     # the lamp over the door
    k.box("Lens", (0.7, 0.05, 0.25), M((0, -D / 2 - 0.56, 9.75)))
    k.tube("DarkMetal", [(0.45, -D / 2 - 0.1, 9.8), (6.0, -D / 2 - 0.1, 9.8), (6.0, -D / 2 - 0.1, H + 0.2)], 0.05, seg=6)
    # rust streaks from the frame and the slits
    for s in (-1, 1):
        k.box("Rust", (0.3, 0.02, 2.2), M((s * 5.6, -D / 2 - 0.02, 7.6)))
    # firing slits with their steel shutters propped open above
    for x in (-15, -9, 9, 15):
        k.box("DarkMetal", (3.0, t + 0.2, 0.8), M((x, fy, 7.5)))
        k.box("Steel", (3.4, 0.25, 0.18), M((x, -D / 2 - 0.1, 7.0)), bevel=0.02)
        k.box("Steel", (3.4, 0.25, 0.18), M((x, -D / 2 - 0.1, 8.0)), bevel=0.02)
        k.box("DarkMetal", (3.2, 0.12, 0.9), M((x, -D / 2 - 0.3, 8.1), (-55, 0, 0)) @ M((0, 0, 0.45)), bevel=0.02)
        k.box("Rust", (0.25, 0.02, 1.6), M((x + g.uniform(-1, 1), -D / 2 - 0.02, 6.2)))
    # side doors' slits too, smaller
    for s in (-1, 1):
        for y in (-12, 0, 12):
            k.box("DarkMetal", (t + 0.2, 2.2, 0.6), M((s * (W / 2 - t / 2), y, 8.0)))
    # the entrance: sandbag walls either side, three rows, with returns to the wall
    for s in (-1, 1):
        bagwall(k, s * 6.0, -D / 2 - 2.6, 7.5, 3, yaw=0 if s > 0 else 180)
        bagwall(k, s * 13.6, -D / 2 - 2.4, 2.2, 3, yaw=90)
    # duckboards out of the door
    for i in range(14):
        y = -D / 2 - 0.4 - i * 0.55
        k.box("OldWood", (3.6 + g.uniform(-0.2, 0.2), 0.45, 0.12), M((g.uniform(-0.1, 0.1), y, 0.14), (0, g.uniform(-2, 2), g.uniform(-3, 3))))
    for s in (-1, 1):
        k.box("OldWood", (0.25, 8.0, 0.15), M((s * 1.4, -D / 2 - 4.2, 0.06)))
    # stores by the front corners: drums, crates, a jerrycan
    drum(k, -17.8, -D / 2 - 1.4)
    drum(k, -16.8, -D / 2 - 1.7, mat="Rust")
    drum(k, -17.2, -D / 2 - 3.0, tipped=True)
    crate(k, 17.0, -D / 2 - 1.6, 0, 4)
    crate(k, 17.2, -D / 2 - 1.5, 1.0, -6)
    crate(k, 17.6, -D / 2 - 3.2, 0, 85)
    k.box("Olive", (0.5, 1.0, 1.3), M((15.4, -D / 2 - 1.0, 0.65)), bevel=0.06)
    # roof: cast seams, tar patches, earth thrown up on it, a tarp over stacked stores
    for x in range(-16, 17, 8):
        k.box("DarkConcrete", (0.3, D + 1.6, 0.08), M((x, 0, H + 1.22)))
    for y in range(-24, 25, 8):
        k.box("DarkConcrete", (W + 1.6, 0.3, 0.08), M((0, y, H + 1.22)))
    for i in range(9):
        k.box("Burnt", (g.uniform(1.5, 4.0), g.uniform(1.0, 3.0), 0.03), M((g.uniform(-17, 17), g.uniform(-27, 27), H + 1.215), (0, 0, g.uniform(0, 90))))
    for x, y, r in ((-6, -22, 2.6), (15, -4, 2.0), (-16, 2, 1.8)):
        k.ball("Rubble", 1.0, M((x, y, H + 1.2), (0, 0, g.uniform(0, 90)), (r, r * 0.8, 0.55)), subd=2, lump=0.2, seed=g.randint(0, 999))
    for i in range(3):
        crate(k, 0 + i * 2.1, 2.0, H + 1.2, 0)
    crate(k, 1.0, 2.0, H + 2.2, 3)
    k.ball("Canvas", 1.0, M((2.1, 2.0, H + 2.4), (0, 0, 2), (3.9, 1.1, 1.35)), subd=2, lump=0.08, seed=7)
    for x in (0.2, 4.0):
        k.tube("Strap", [(x, 0.85, H + 1.3), (x, 0.9, H + 3.7), (x, 3.1, H + 3.7), (x, 3.15, H + 1.3)], 0.03, seg=4)
    # roof: vent stacks, a sandbagged lookout ring, the radio mast with its guy lines, cable down the side
    for x, y in ((-10, 10), (10, 10), (-10, -14), (10, -14)):
        k.cyl("Steel", 0.4, 2.2, M((x, y, H + 2.3)), seg=14)
        k.cyl("DarkMetal", 0.8, 0.3, M((x, y, H + 3.55)), seg=14, r2=0.2)
    rx, ry = 12, 20
    for i in range(10):
        a = i / 10 * math.tau
        for row in range(2):
            bag(k, "Sandbag" if (i + row) % 3 else "SandbagDark", rx + math.cos(a) * 3.2, ry + math.sin(a) * 3.2, H + 1.5 + row * 0.6,
                1.9, math.degrees(a) + 90 + (18 if row else 0))
    mx, my = -14, 22
    k.cyl("DarkConcrete", 0.9, 0.5, M((mx, my, H + 1.45)), seg=12)
    k.tube("Steel", [(mx, my, H + 1.6), (mx, my, H + 13.5)], 0.14, seg=8)
    for zz in (H + 6, H + 10, H + 13):
        k.box("Steel", (1.2, 0.08, 0.08), M((mx, my, zz)))
    for a in (30, 150, 270):
        r = math.radians(a)
        end = (mx + math.cos(r) * 6.0, my + math.sin(r) * 6.0, H + 1.25)
        k.tube("DarkMetal", sag((mx, my, H + 11.0), end, 0.3, 8), 0.025, seg=4)
        k.cyl("Steel", 0.15, 0.4, M(end), seg=6)
    k.tube("DarkMetal", sag((mx + 0.2, my, H + 3.0), (-W / 2 - 0.15, my, H + 0.6), 0.4, 8) + [(-W / 2 - 0.15, my, 1.0)], 0.06, seg=6)
    # roof drains and their stains
    for s in (-1, 1):
        for y in (-20, 20):
            k.box("DarkMetal", (1.2, 0.35, 0.3), M((s * (W / 2 + 1.4), y, H + 0.45)))
            k.box("Rust", (0.04, 0.6, 4.5), M((s * (W / 2 + 0.03), y, H - 2.4)))
    # inside: a floor, ceiling lamps in two rows, benches along the back, a rack of shelves
    k.box("DarkConcrete", (W - 2 * t, D - 2 * t, 0.3), M((0, 0, 0.15)))
    for x in (-8, 8):
        for y in (-18, -6, 6, 18):
            k.box("Housing", (1.4, 0.5, 0.25), M((x, y, H - 0.15)))
            k.box("Lens", (1.2, 0.35, 0.05), M((x, y, H - 0.3)))
    k.tube("DarkMetal", [(-8, -26, H - 0.12), (-8, 26, H - 0.12)], 0.06, seg=6)
    k.tube("DarkMetal", [(8, -26, H - 0.12), (8, 26, H - 0.12)], 0.06, seg=6)
    for x in (-12, 0, 12):
        k.box("OldWood", (8.0, 1.4, 0.2), M((x, D / 2 - t - 0.9, 1.3)), bevel=0.02)
        for s in (-1, 1):
            k.box("DarkMetal", (0.15, 1.2, 1.2), M((x + s * 3.6, D / 2 - t - 0.9, 0.6)))
    for s in (-1, 1):
        k.box("Steel", (1.4, 6.0, 0.12), M((s * (W / 2 - t - 0.8), 10, 2.0)))
        k.box("Steel", (1.4, 6.0, 0.12), M((s * (W / 2 - t - 0.8), 10, 3.6)))
        for yy in (7.1, 12.9):
            k.box("DarkMetal", (1.4, 0.12, 4.0), M((s * (W / 2 - t - 0.8), yy, 2.0)))
    centred(k)
    return k


def flag():
    k = Kit("Base_Flag", 42)
    g = k.rng
    k.box("DarkConcrete", (2.0, 2.0, 0.6), M((0, 0, 0.3)), bevel=0.06, dent=0.02)
    k.box("DarkConcrete", (1.2, 1.2, 0.4), M((0, 0, 0.8)), bevel=0.05)
    k.cyl("Steel", 0.17, 21.0, M((0, 0, 11.0)), seg=14, r2=0.11)
    k.cyl("Rust", 0.2, 1.2, M((0, 0, 1.4)), seg=14)                     # the rusted foot of the pole
    k.ball("Steel", 0.22, M((0, 0, 21.75)), subd=2)
    k.box("DarkMetal", (0.5, 0.3, 0.2), M((0.12, 0, 21.3)))               # the pulley
    k.tube("Strap", [(0.24, 0, 21.3), (0.24, 0, 2.0)], 0.02, seg=4)      # the halyard
    k.box("DarkMetal", (0.12, 0.4, 0.12), M((0.2, 0, 2.0)))               # cleat
    # the cloth: a sheet that waves along its length and hangs a little at the fly end
    sections = []
    nz = 7
    for i in range(14):
        x = 0.22 + i * (4.88 / 13)
        u = (x - 0.22) / 4.88
        ring_f, ring_b = [], []
        for j in range(nz):
            v = j / (nz - 1)
            z = 21.5 - v * 3.0 - u * u * 0.35
            y = 0.35 * u * math.sin(u * 7.0 + v * 0.8) + g.uniform(-0.01, 0.01)
            ring_f.append((x, y - 0.03, z))
            ring_b.append((x, y + 0.03, z))
        sections.append(ring_f + list(reversed(ring_b)))
    k.loft("Flag", sections, closed=True, cap=True)
    for z in (21.45, 18.55):          # ties to the halyard
        k.ring("Strap", 0.08, 0.02, M((0.22, 0, z), (0, 90, 0)), seg=8, tseg=4)
    # a ring of sandbags round the foot
    for i in range(6):
        a = i / 6 * math.tau
        bag(k, "Sandbag" if i % 2 else "SandbagDark", math.cos(a) * 1.7, math.sin(a) * 1.7, 0.31, 1.6, math.degrees(a) + 90)
    return k


def locker():
    k = Kit("Base_Locker", 43)
    g = k.rng
    k.box("DarkMetal", (4.0, 2.0, 5.8), M((0, 0, 3.1)), bevel=0.06, dent=0.015)
    k.box("Steel", (4.3, 2.3, 0.18), M((0, -0.1, 6.05)), bevel=0.03)            # rain hood
    for s in (-1, 1):
        k.box("DarkMetal", (0.3, 0.3, 0.25), M((s * 1.7, 0.7, 0.12)))           # feet
        k.box("DarkMetal", (0.3, 0.3, 0.25), M((s * 1.7, -0.7, 0.12)))
        door = M((s * 1.0, -1.03, 3.0))
        k.box("Steel", (1.8, 0.08, 4.9), door, bevel=0.02, dent=0.02)
        for zz in (-1.9, -1.6, -1.3):                                            # louvres
            k.box("DarkMetal", (1.2, 0.06, 0.08), door @ M((0, -0.05, zz)))
        for zz in (-1.8, 1.6):                                                    # hinges
            k.cyl("Steel", 0.06, 0.35, door @ M((s * 0.93, -0.03, zz)), seg=8)
        k.box("Steel", (0.12, 0.12, 0.8), door @ M((-s * 0.75, -0.1, 0.0)), bevel=0.02)   # handle
        k.box("Rust", (0.3, 0.02, 1.2), door @ M((g.uniform(-0.5, 0.5), -0.05, -1.6)))
    # the screen in its bezel, the keypad under it, a lamp
    k.box("Housing", (2.7, 0.2, 1.5), M((0, -1.1, 5.0)), bevel=0.04)
    k.box("Screen", (2.4, 0.1, 1.2), M((0, -1.18, 5.0)))
    k.box("Housing", (0.9, 0.16, 0.6), M((0, -1.12, 3.95)), bevel=0.02)
    for i in range(3):
        for j in range(3):
            k.box("Steel", (0.18, 0.06, 0.12), M((-0.25 + i * 0.25, -1.22, 4.1 - j * 0.15)))
    k.cyl("Lens", 0.08, 0.08, M((1.6, -1.14, 5.7), (90, 0, 0)), seg=8)
    # conduit from the top to the ground behind it
    k.tube("DarkMetal", [(1.4, 0.4, 6.1), (1.4, 0.4, 6.5), (1.4, 1.25, 6.5), (1.4, 1.25, 0.1)], 0.08, seg=6)
    k.box("Housing", (0.6, 0.3, 0.6), M((1.4, 1.2, 1.2)))
    centred(k)
    return k


BUILDS = {"Bunker": bunker, "Flag": flag, "Locker": locker}
for name, fn in BUILDS.items():
    if WANT and name not in WANT:
        continue
    reset()
    k = fn()
    objs = k.export()
    print("BUILT", k.name, len(objs), "parts", sum(len(o.data.polygons) for o in objs), "faces")
print("BASE DONE")
