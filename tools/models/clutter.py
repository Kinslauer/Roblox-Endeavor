# Street clutter for the detail pass (2026-12-10, Andy's card: "Add lots": posters, graffiti, readable signs, trash,
# cables). Two kinds of piece, placed by src/server/Clutter.lua:
#   ground pieces (bottom centre = pivot): Trash_1..3, Dumpster_1..2, Barrier_1..2, Pallets, CableDrum
#   wall pieces: built with the back on y = 0 and the front toward -Y, which arrives in Roblox as the model's
#   LookVector (checked on a real server: Blender (x, y, z) -> Roblox (-x, z, y), a turn, never a mirror, so printed
#   text reads the right way round). Posters_1..3, Graffiti_1..2, Blade_1..4, Banner_1..4, MeterBox.
# Run: blender -b --python tools/models/clutter.py [-- Name ...]  -> out/Clutter_<Name>.fbx
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M, sag

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
POSTERS = ["P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9"]


# ============================================================================ ground
def trash(n):
    """A heap of bin bags against a wall, flattened boxes, cans, a wet newspaper."""
    reset()
    k = Kit(f"Clutter_Trash_{n}", 10 + n)
    g = k.rng
    for i in range(3 + n * 2):
        r = g.uniform(0.7, 1.15)
        x, y = g.uniform(-2.2, 2.2), g.uniform(-1.0, 1.0)
        k.ball("Bag", r, M((x, y, r * 0.62 + (0.4 if i > 4 else 0)), (0, 0, g.uniform(0, 180)), (1, 0.9, 0.78)), subd=2, lump=0.12, seed=i + n * 7)
        k.cyl("Bag", 0.12, 0.35, M((x, y, r * 1.35 + (0.4 if i > 4 else 0)), (g.uniform(-20, 20), 0, 0)), seg=6, r2=0.03)   # the knot
    for i in range(2 + n):
        w, d, h = g.uniform(1.0, 1.8), g.uniform(0.8, 1.4), g.uniform(0.6, 1.2)
        tilt = g.uniform(-25, 25)
        k.box("Cardboard", (w, d, h), M((g.uniform(-2.5, 2.5), g.uniform(-1.6, 0.2), h / 2 - 0.05), (tilt * 0.3, tilt, g.uniform(0, 90))), bevel=0.03, dent=0.05)
    for i in range(3):     # flattened boxes
        k.box("Cardboard", (g.uniform(1.4, 2.2), g.uniform(1.0, 1.6), 0.05), M((g.uniform(-3, 3), g.uniform(-2.2, -0.8), 0.03 + i * 0.03), (g.uniform(-3, 3), 0, g.uniform(0, 180))), dent=0.04)
    for i in range(5 + n):  # cans
        lying = g.random() < 0.7
        k.cyl("Steel", 0.13, 0.42, M((g.uniform(-3, 3), g.uniform(-2.4, 0.6), 0.13 if lying else 0.21), (90 if lying else 0, 0, g.uniform(0, 180))), seg=10, dent=0.01)
    k.bill("NEWS", 1.4, 1.0, M((g.uniform(-1.5, 1.5), -2.0, 0.03), (-90, 0, g.uniform(-30, 30))), wave=0.04, nx=4, ny=3, seed=n)
    if n == 3:   # an old tyre thrown on the pile
        k.ring("Tyre", 0.9, 0.32, M((2.6, 0.6, 0.35), (12, 4, 0)), seg=20, tseg=8)
    k.export()


def dumpster(n):
    """A steel skip, sloped front, lid flaps (one up on _2), rust from the foot, wheels, tagged and posted over."""
    reset()
    k = Kit(f"Clutter_Dumpster_{n}", 20 + n)
    g = k.rng
    W, D, H = 6.4, 3.4, 3.6
    paint = "CarGrey" if n == 1 else "SignGreen"

    def mat(c):
        if c.z < 0.75 + 0.5 * math.sin(c.x * 1.7 + n) * math.sin(c.y * 2.3):
            return "Rust"
        return paint
    secs = []
    for zz in (0.5, 0.9, H * 0.6, H):
        lean = (zz / H) * 0.45
        secs.append([(-W / 2, -D / 2 - lean, zz), (W / 2, -D / 2 - lean, zz), (W / 2, D / 2, zz), (-W / 2, D / 2, zz)])
    k.loft(mat, secs, closed=True, cap=False)
    k.box("DarkMetal", (W - 0.2, D - 0.2, 0.1), M((0, 0, 0.55)))           # floor
    k.box("Rust", (W + 0.1, D + 0.55, 0.16), M((0, -0.2, H)), bevel=0.04)  # top rim
    for sx in (-1, 1):  # side pockets for the lifting forks
        k.box("DarkMetal", (0.25, D + 0.8, 0.5), M((sx * (W / 2 + 0.13), -0.2, H * 0.62)), bevel=0.04)
        for sy in (-1, 1):  # wheels
            k.cyl("Tyre", 0.28, 0.2, M((sx * (W / 2 - 0.6), sy * (D / 2 - 0.5), 0.28), (0, 90, 0)), seg=12)
            k.box("DarkMetal", (0.3, 0.3, 0.3), M((sx * (W / 2 - 0.6), sy * (D / 2 - 0.5), 0.55)))
    # lids: two flaps, the back hinge
    for i, sx in enumerate((-1, 1)):
        up = n == 2 and i == 1
        if up:
            k.box("Bag", (W / 2 - 0.1, D + 0.4, 0.08), M((sx * W / 4, D / 2 + 0.25, H + D / 2), (95, 0, 0)), dent=0.03)
        else:
            k.box("Bag", (W / 2 - 0.1, D + 0.5, 0.08), M((sx * W / 4, -0.2, H + 0.13), (-3, 0, 0)), dent=0.03)
    if n == 2:   # it overflows
        for i in range(4):
            r = g.uniform(0.7, 1.0)
            k.ball("Bag", r, M((g.uniform(0.6, 2.6), g.uniform(-1, 1), H + 0.1), (0, 0, 0), (1, 0.9, 0.8)), subd=2, lump=0.12, seed=i)
    # graffiti and a poster on the front
    k.bill("G2" if n == 1 else "G0", 4.6, 2.0, M((0, -D / 2 - 0.44 - 0.02, H * 0.55), (-7, 0, 0)), nx=4, ny=3)
    k.bill(POSTERS[3 + n], 0.9, 1.35, M((W / 2 - 0.8, -D / 2 - 0.4, 2.2), (-7, 0, 4)), curl=0.06, seed=n)
    k.export()


def barrier(n):
    """A concrete jersey barrier: chipped, hazard-striped end, sprayed, one exposed rebar end on _2."""
    reset()
    k = Kit(f"Clutter_Barrier_{n}", 30 + n)
    L = 7.0
    prof = [(-1.2, 0.0), (1.2, 0.0), (1.2, 0.35), (0.45, 1.0), (0.3, 2.8), (-0.3, 2.8), (-0.45, 1.0), (-1.2, 0.35)]
    secs = []
    cut = 0.9 if n == 2 else 0.0
    for i in range(9):
        x = -L / 2 + L * i / 8
        top = 1.0 - (cut * max(0, (x - 1.8) / 1.7)) if n == 2 else 1.0
        secs.append([(x, y, z * top + (0.04 * math.sin(i * 3.1 + j) if 0 < z < 2.8 else 0)) for j, (y, z) in enumerate(prof)])
    k.loft("Concrete", secs, closed=True, cap=True)
    for side in (-1, 1):
        k.bill("G0" if (side < 0) == (n == 1) else "G2", 4.2, 1.5, M((-0.6, side * 0.46, 1.6), (0, -7 * side if side < 0 else 0, 180 if side > 0 else 0)), nx=4, ny=2)
    for i in range(3):   # hazard stripes on the end
        k.box("Hazard", (0.04, 0.5, 0.3), M((-L / 2 - 0.01, 0, 0.7 + i * 0.6), (40, 0, 0)))
    if n == 2:
        for i in range(4):
            k.tube("Rust", [(L / 2 - 0.4, -0.3 + i * 0.2, 1.2 + i * 0.25), (L / 2 + 0.3, -0.4 + i * 0.25, 1.6 + i * 0.3), (L / 2 + 0.6, -0.2 + i * 0.2, 2.2 + i * 0.1)], 0.05, seg=5)
        for i in range(5):
            k.ball("Rubble", k.rng.uniform(0.15, 0.35), M((L / 2 + k.rng.uniform(0, 1.4), k.rng.uniform(-1.3, 1.3), 0.12)), subd=1, lump=0.06, seed=i)
    k.export()


def pallets():
    reset()
    k = Kit("Clutter_Pallets", 40)
    g = k.rng
    for p in range(4):
        z0 = p * 0.62
        rot = g.uniform(-8, 8)
        base = M((g.uniform(-0.2, 0.2), g.uniform(-0.2, 0.2), z0), (0, 0, rot))
        for i in range(7):   # top boards
            k.box("OldWood", (4.0, 0.42, 0.08), base @ M((0, -1.5 + i * 0.5, 0.56)), bevel=0.01, dent=0.01)
        for i in range(3):   # stringers
            k.box("Wood", (0.35, 3.4, 0.4), base @ M((-1.6 + i * 1.6, 0, 0.32)), bevel=0.02)
        for i in range(3):   # bottom boards
            k.box("OldWood", (4.0, 0.42, 0.08), base @ M((0, -1.4 + i * 1.4, 0.06)), bevel=0.01)
    k.box("OldWood", (4.0, 3.4, 0.6), M((2.2, -2.6, 0.4), (0, -50, 70)), bevel=0.02)   # one leaning against
    k.export()


def drum():
    reset()
    k = Kit("Clutter_CableDrum", 41)
    for sx in (-1, 1):
        k.cyl("Wood", 1.9, 0.18, M((sx * 1.1, 0, 1.9), (0, 90, 0)), seg=24)
        for i in range(6):
            a = i / 6 * math.tau
            k.box("Rust", (0.04, 0.1, 3.6), M((sx * 1.21, 0, 1.9), (math.degrees(a), 0, 0)))
    k.cyl("OldWood", 0.9, 2.1, M((0, 0, 1.9), (0, 90, 0)), seg=16)
    for i in range(9):   # wound cable
        k.ring("Rubber", 1.05 + (i % 3) * 0.13, 0.08, M((-0.85 + i * 0.21, 0, 1.9), (0, 90, 0)), seg=24, tseg=5)
    k.tube("Rubber", [(0.4, -1.3, 1.6)] + [tuple(v) for v in sag((0.4, -1.6, 1.3), (1.6, -3.5, 0.08), 0.0, 6)] + [(3.0, -4.0, 0.08)], 0.08, seg=6)
    k.export()


# ============================================================================ wall
def posters(n):
    """A patch of paper on a wall: a dozen-odd posters pasted over each other, some torn."""
    reset()
    k = Kit(f"Clutter_Posters_{n}", 50 + n)
    g = k.rng
    W = 4.5 + n
    for i in range(6 + n * 3):
        cell = g.choice(POSTERS)
        s = g.uniform(1.0, 1.5)
        x, z = g.uniform(-W / 2, W / 2), g.uniform(1.2, 4.4)
        k.bill(cell, 0.66 * s * 1.3, s * 1.3, M((x, -0.01 - i * 0.004, z), (0, g.uniform(-6, 6), 0)), curl=g.uniform(0, 0.25), wave=0.02, seed=i + n)
    k.box("DarkConcrete", (0.05, 0.05, 0.05), M((0, -0.01, 0.025)))   # a speck on the floor line: the pivot's bottom
    k.export()


def graffiti(n):
    reset()
    k = Kit(f"Clutter_Graffiti_{n}", 60 + n)
    cell = {1: "G0", 2: "G2"}[n]
    k.bill(cell, 7.6, 5.6, M((0, -0.012, 3.1)), nx=2, ny=2)
    k.box("DarkConcrete", (0.05, 0.05, 0.05), M((0, -0.01, 0.025)))
    k.export()


def blade(n):
    """A vertical shop sign sticking out from the wall on a bracket: printed both sides, a neon edge, a dead tube."""
    reset()
    k = Kit(f"Clutter_Blade_{n}", 70 + n)
    cell = f"V{n - 1}"
    neon = ["NeonPink", "NeonAmber", "Neon", "NeonRed"][n - 1]
    out, h, w = 1.9, 6.0, 1.5
    z0 = 9.0   # the bottom of the sign above the pavement
    y = -0.4 - out / 2
    k.box("Housing", (0.32, out, h), M((0, y, z0 + h / 2)), bevel=0.05)
    for side in (-1, 1):
        k.bill(cell, h * 0.25 * 1.0, h * 0.97, M((side * 0.17, y, z0 + h / 2), (0, 0, 90 * side)), nx=2, ny=4)
    # neon frame: front edge and top, with a gap where a tube died
    k.tube(neon, [(0, y - out / 2 - 0.06, z0 + 0.1), (0, y - out / 2 - 0.06, z0 + h * 0.62)], 0.06, seg=6)
    k.tube(neon, [(0, y - out / 2 - 0.06, z0 + h * 0.78), (0, y - out / 2 - 0.06, z0 + h - 0.1), (0, y + out / 2 - 0.1, z0 + h + 0.06)], 0.06, seg=6)
    k.tube("Burnt", [(0, y - out / 2 - 0.06, z0 + h * 0.63), (0, y - out / 2 - 0.06, z0 + h * 0.77)], 0.06, seg=6)
    for zz in (z0 + 0.6, z0 + h - 0.6):   # brackets to the wall
        k.box("DarkMetal", (0.12, 0.5, 0.12), M((0, -0.25, zz)))
        k.box("DarkMetal", (0.5, 0.08, 0.5), M((0, -0.04, zz)))
    k.tube("Rubber", [(0, -0.05, z0 + h * 0.5)] + [tuple(v) for v in sag((0.1, -0.08, z0 + h * 0.5), (0.4, -0.08, 0.2), 0.0, 5)], 0.04, seg=5)
    k.box("DarkConcrete", (0.05, 0.05, 0.05), M((0, -0.01, 0.025)))   # the pivot's floor line (the sign hangs high)
    k.export()


def banner(n):
    """A flat shopfront sign above a door: a lit box, printed face, neon trim, cables down to the shutter."""
    reset()
    k = Kit(f"Clutter_Banner_{n}", 80 + n)
    cell = ["S0", "S1", "S2", "S3"][n - 1]
    neon = ["NeonAmber", "Neon", "NeonPink", "NeonRed"][n - 1]
    w, h, z = 8.0, 2.0, 7.6
    k.box("Housing", (w + 0.3, 0.5, h + 0.3), M((0, -0.25, z)), bevel=0.06)
    k.bill(cell, w, h, M((0, -0.52, z)), nx=2, ny=1)
    k.tube(neon, [(-w / 2, -0.56, z - h / 2 - 0.12), (w / 2 * (0.4 if n == 3 else 1), -0.56, z - h / 2 - 0.12)], 0.05, seg=6)
    for sx in (-1, 1):
        k.box("DarkMetal", (0.1, 0.6, 0.1), M((sx * w * 0.4, -0.3, z + h / 2 + 0.2)))
        k.tube("Rubber", [tuple(v) for v in sag((sx * w * 0.45, -0.05, z - h / 2), (sx * (w * 0.45 + 0.3), -0.05, 0.3), 0.0, 4)], 0.035, seg=5)
    k.box("DarkConcrete", (0.05, 0.05, 0.05), M((0, -0.01, 0.025)))
    k.export()


def meter():
    """Electric meter boxes, conduit and a bird's nest of cables taped to the wall."""
    reset()
    k = Kit("Clutter_MeterBox", 90)
    g = k.rng
    for i in range(3):
        x = -1.2 + i * 1.2
        k.box("Housing" if i != 1 else "Rust", (1.0, 0.45, 1.4), M((x, -0.23, 5.0)), bevel=0.05, dent=0.01)
        k.box("GlassDark", (0.5, 0.04, 0.4), M((x, -0.47, 5.3)))
        k.cyl("DarkMetal", 0.09, 5.0, M((x, -0.12, 2.5 + 0.0)), seg=8)   # conduit to the ground
    for i in range(6):
        a = (g.uniform(-1.6, 1.6), -0.2, 5.6)
        b = (g.uniform(-3.5, 3.5), -0.15, g.uniform(6.5, 9.5))
        k.tube("Rubber", [tuple(v) for v in sag(a, b, g.uniform(0.2, 0.6), 6)], 0.035, seg=5, cap=False)
    k.bill("P8", 0.8, 1.2, M((1.9, -0.02, 4.6)), curl=0.1, seed=3)
    k.box("DarkConcrete", (0.05, 0.05, 0.05), M((0, -0.01, 0.025)))
    k.export()


BUILDS = [("Trash", lambda: [trash(i) for i in (1, 2, 3)]), ("Dumpster", lambda: [dumpster(i) for i in (1, 2)]),
          ("Barrier", lambda: [barrier(i) for i in (1, 2)]), ("Pallets", pallets), ("CableDrum", drum),
          ("Posters", lambda: [posters(i) for i in (1, 2, 3)]), ("Graffiti", lambda: [graffiti(i) for i in (1, 2)]),
          ("Blade", lambda: [blade(i) for i in (1, 2, 3, 4)]), ("Banner", lambda: [banner(i) for i in (1, 2, 3, 4)]),
          ("MeterBox", meter)]
for name, fn in BUILDS:
    if WANT and name not in WANT:
        continue
    fn()
print("CLUTTER DONE")
