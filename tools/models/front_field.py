# The Front's open-world field pieces, v2 for the detail pass (2026-12-10, "a pass like this over everything"): the
# wire entanglement, the ruined chimney and the skyline smokestack, the dugout entrance (forward deploy points), the
# abandoned field gun, blasted stumps and the broken pylon, on kitlib. They replace the v1 builders in
# front_world.py (which still makes the calcified bodies and barrows). Same names, footprints and origins as v1:
# wire 10 long along X, chimney 9 x 9 base and 27.6 tall, smokestack 41.6, dugout ~7.5 x 8 with its door at -Y
# (the Roblox LookVector), field gun barrel at +Y, stumps 1.6 thick (A 3.5, B 7 tall), pylon 30 tall.
# Run: blender -b --python tools/models/front_field.py [-- Name ...] -> out/FrontWorld_<Name>.fbx
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M, sag

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def centred(k, floor=0.025):
    vs = [v.co for lst in k.parts.values() for bm, _ in lst for v in bm.verts]
    ax, ay = max(abs(c.x) for c in vs), max(abs(c.y) for c in vs)
    for x, y in ((ax - 0.03, 0), (-ax + 0.03, 0), (0, ay - 0.03), (0, -ay + 0.03)):
        k.box("DarkMetal", (0.05, 0.05, 0.05), M((x, y, floor)))


def rod(k, mat, a, b, r, seg=6):
    k.tube(mat, [a, b], r, seg=seg)


# ============================================================================ wire
def wire():
    """Screw pickets with eyes, a concertina coil that slumps and snags, two strung lines with barbs, a rag caught."""
    k = Kit("FrontWorld_Wire", 21)
    g = k.rng
    posts = []
    for x in (-4.6, -1.5, 1.6, 4.6):
        lean = g.uniform(-0.15, 0.15)
        top = (x + lean, lean * 0.5, 3.0)
        posts.append(top)
        rod(k, "Rust", (x, 0, -0.3), top, 0.06)
        for z in (1.4, 2.2, 2.8):   # the eyes the lines run through
            k.ring("Rust", 0.08, 0.02, M((x + lean * z / 3, lean * 0.5 * z / 3, z), (90, 0, 0)), seg=8, tseg=4)
        k.box("Rust", (0.06, 0.04, 0.5), M((x, 0, 0.25), (0, 0, 0)))   # the screw flat at the foot
    turns, radius = 26, 0.9
    steps = turns * 10
    pts = []
    for s in range(steps + 1):
        t = s / steps
        ang = t * turns * math.tau
        x = -5 + 10 * t
        slump = 0.3 * math.sin(t * math.pi * 3) ** 2 + g.uniform(-0.04, 0.04)
        rr = radius * (1 + 0.12 * math.sin(t * 17))
        pts.append((x, math.cos(ang) * rr, 1.0 + math.sin(ang) * rr * (1 - slump * 0.6) - slump))
    for i in range(0, len(pts) - 1, 40):
        k.tube("DarkMetal", pts[i:i + 41], 0.025, seg=4, cap=False)
    for s in range(0, len(pts), 3):   # barbs along the coil
        p = pts[s]
        k.box("DarkMetal", (0.14, 0.02, 0.02), M(p, (0, g.uniform(0, 90), g.uniform(0, 180))))
    for z in (2.2, 2.8):
        line = sag((-4.6, 0, z), (4.6, 0, z - 0.1), 0.15, n=16)
        k.tube("DarkMetal", line, 0.02, seg=4)
        for p in line[1:-1]:
            k.box("DarkMetal", (0.12, 0.02, 0.02), M(p, (0, 45, g.uniform(0, 180))))
    k.loft("Canvas", [[(0.8, -0.85, 1.7), (1.3, -0.9, 1.65), (1.7, -0.88, 1.6)], [(0.85, -0.9, 1.1), (1.25, -0.95, 1.0), (1.6, -0.92, 1.2)]], cap=False)
    centred(k, floor=-0.28)
    return k


# ============================================================================ chimney and smokestack
def chimney(name, seed, h, broken):
    """A tapered square brick stack on a concrete plinth: string courses, a soot stain at the top, iron ladder rungs;
    the broken one ends in a jagged bite with bricks fallen round its foot."""
    k = Kit(f"FrontWorld_{name}", seed)
    g = k.rng
    k.box("Concrete", (9, 9, 1.6), M((0, 0, 0.8)), bevel=0.1, dent=0.05)
    k.box("Concrete", (8.2, 8.2, 0.4), M((0, 0, 1.8)), bevel=0.05)
    rows = int(h)
    bite = g.uniform(0, math.tau)
    cut = [rows - 1 - int(g.uniform(0, 3) + 4 * (1 + math.cos(side * math.pi / 2 - bite))) for side in range(4)]
    for i in range(rows):
        z = 2.0 + i + 0.5
        w = 7.2 - i * (2.4 / rows)
        course = i % 6 == 0
        for side in range(4):
            a = side * math.pi / 2
            cx, cy = math.cos(a) * (w / 2 - 0.4), math.sin(a) * (w / 2 - 0.4)
            if broken and i > cut[side]:
                continue   # a jagged top: each face ends at its own height, lowest on the bite's side
            mat = "BrickDark" if (i > rows - 4 or course) else "Brick"
            sx = 0.8 if side % 2 == 0 else w
            sy = w if side % 2 == 0 else 0.8
            k.box(mat, (sx + (0.12 if course else 0), sy + (0.12 if course else 0), 1.0), M((cx, cy, z)), dent=0.02)
        if i % 2 == 0 and i < rows - 9:
            k.box("Rust", (0.5, 0.06, 0.06), M((0, -(w / 2 + 0.25), z)))   # ladder rungs
    for x in (-0.28, 0.28):
        k.box("Rust", (0.06, 0.06, rows - 9), M((x, -(6.4 / 2 + 0.3), 2 + (rows - 9) / 2), (2.2, 0, 0)))
    if broken:
        for i in range(14):   # bricks and lumps fallen round the foot
            a = bite + g.uniform(-0.8, 0.8)
            r = g.uniform(4.6, 6.5)
            k.box("Brick" if i % 3 else "BrickDark", (g.uniform(0.6, 1.4), g.uniform(0.4, 0.9), g.uniform(0.3, 0.6)),
                  M((math.cos(a) * r, math.sin(a) * r, 0.2), (g.uniform(-15, 15), g.uniform(-15, 15), g.uniform(0, 90))))
        k.ball("Rubble", 1.0, M((math.cos(bite) * 5.4, math.sin(bite) * 5.4, 0.1), (0, 0, 0), (2.4, 1.6, 0.7)), subd=2, lump=0.3, seed=seed)
    else:
        for z in (h * 0.45, h * 0.75):   # iron bands
            w = 7.2 - (z / h) * 2.4 + 0.25
            k.box("Rust", (w, w, 0.35), M((0, 0, z + 2)))
        w = 7.2 - 2.4
        k.box("BrickDark", (w + 0.6, w + 0.6, 0.8), M((0, 0, h + 2.4)))   # the corbelled cap
        k.box("Char", (w - 1.4, w - 1.4, 0.3), M((0, 0, h + 2.7)))         # soot in the throat
        k.box("Lens", (0.3, 0.3, 0.3), M((w / 2 + 0.3, 0, h + 2.4)))        # an aircraft lamp still burning
    centred(k)
    return k


# ============================================================================ dugout
def dugout():
    """Sandbag walls each side, a timber door frame with a gas curtain, a log roof under corrugated sheet and bags,
    steps going down into the dark, a lamp hook and a crate by the door. Door at -Y."""
    k = Kit("FrontWorld_Dugout", 41)
    g = k.rng

    def sack(x, y, z, yaw):
        k.ball("Sandbag" if g.random() < 0.7 else "SandbagDark", 0.5, M((x, y, z), (g.uniform(-3, 3), g.uniform(-3, 3), yaw), (1.3, 0.75, 0.62)),
               subd=2, lump=0.05, seed=g.randint(0, 9999))

    for side in (-1, 1):
        for row in range(4):
            for i in range(5):
                sack(side * (2.6 + (row % 2) * 0.08), -3.2 + i * 1.35 + (row % 2) * 0.5, 0.3 + row * 0.58, 90 + g.uniform(-5, 5))
    for row in range(4):
        for i in range(5):
            sack(-2.4 + i * 1.2 + (row % 2) * 0.3, 3.4, 0.3 + row * 0.58, g.uniform(-5, 5))
    for x in (-1.6, 1.6):
        k.box("OldWood", (0.4, 0.4, 2.7), M((x, -3.4, 1.35)), dent=0.02)
    k.box("OldWood", (4.0, 0.45, 0.42), M((0, -3.4, 2.7)), dent=0.02)
    for i in range(9):   # the log roof, each log a little different
        y = -3.7 + i * 0.9
        k.cyl("OldWood", 0.24 + g.uniform(-0.03, 0.03), 7.0 + g.uniform(-0.3, 0.3), M((g.uniform(-0.2, 0.2), y, 2.62), (0, 90, g.uniform(-3, 3))), seg=8, dent=0.02)
    for i in range(3):   # corrugated sheets, overlapping, one lifted at a corner
        ridges = []
        for j in range(15):
            x = -1.15 + j * 0.165
            ridges.append((x, 0, 0.04 * math.sin(j * math.pi / 2)))
        sheet_y = -2.6 + i * 2.4
        sec = [[(p[0], sheet_y + dy, 3.0 + p[2] + (0.15 * (i == 2) * (p[0] + 1.15))) for p in ridges] for dy in (-1.3, 1.3)]
        k.loft("Steel" if i != 1 else "Rust", sec, cap=False, m=M((-1.3 + i * 1.3 - 1.3 * 0, 0, 0)))
    for i in range(12):
        sack(g.uniform(-2.6, 2.6), g.uniform(-2.8, 3.0), 3.35, g.uniform(0, 180))
    k.box("Char", (2.8, 0.2, 2.4), M((0, -3.0, 1.2)))                          # the dark way down
    for s in range(5):
        k.box("OldWood", (2.6, 0.5, 0.12), M((0, -2.8 + s * 0.55, 0.1 - s * 0.32)))   # steps
    k.loft("Canvas", [[(-1.4 + j * 0.35, -3.6, 2.5) for j in range(9)],
                      [(-1.4 + j * 0.35, -3.6 - 0.06 * math.sin(j), 1.4 + 0.3 * math.sin(j * 1.3)) for j in range(9)]], cap=False)   # the gas curtain, rolled half up
    k.cyl("Canvas", 0.18, 2.8, M((0, -3.62, 2.42), (0, 90, 0)), seg=8)
    rod(k, "Rust", (1.7, -3.65, 2.4), (1.95, -3.9, 2.3), 0.03)
    k.cyl("Housing", 0.14, 0.35, M((1.95, -3.95, 2.0)), seg=8)                  # a lantern on the hook
    k.cyl("Lens", 0.1, 0.22, M((1.95, -3.95, 2.0)), seg=8)
    k.box("Olive", (1.0, 0.6, 0.7), M((-2.0, -4.3, 0.35), (0, 0, 14)), bevel=0.03)   # a crate by the door
    centred(k, floor=-1.4)
    return k


# ============================================================================ field gun
def fieldgun():
    """A towed gun left behind: shield with a sight window, cradle, recoil cylinders, a long barrel with a muzzle
    brake pointing up, split trails with spades, two spoked wheels (one tyre burst), spent cases round the trail."""
    k = Kit("FrontWorld_FieldGun", 51)
    g = k.rng
    k.box("Olive", (3.3, 0.12, 2.1), M((0, 1.25, 1.75), (10, 0, 0)), dent=0.02)           # shield
    k.box("Olive", (3.3, 0.5, 0.12), M((0, 1.45, 2.8), (-35, 0, 0)))                         # its folded top
    k.box("DarkMetal", (0.35, 0.14, 0.25), M((-0.8, 1.25, 1.95), (10, 0, 0)))               # sight window frame
    k.box("Olive", (1.1, 1.8, 0.8), M((0, 0.3, 1.45)), bevel=0.06)                          # cradle
    k.cyl("Olive", 0.38, 1.2, M((0, 0.3, 1.15), (0, 90, 0)), seg=12)                         # trunnion
    for x in (-0.22, 0.22):
        rod(k, "Steel", (x, -0.4, 1.95), (x, 2.0, 2.5), 0.09, seg=8)                         # recoil cylinders
    k.tube("DarkMetal", [(0, -0.6, 1.75), (0, 2.4, 2.55), (0, 4.9, 3.22)], 0.2, seg=12)      # barrel
    k.cyl("DarkMetal", 0.3, 0.5, M((0, 5.0, 3.25), (-75, 0, 0)), seg=12)                     # muzzle brake
    for s in (-1, 1):
        k.box("DarkMetal", (0.08, 0.38, 0.24), M((s * 0.31, 5.0, 3.25), (-75, 0, 0)))
    k.box("Olive", (0.5, 0.6, 0.6), M((0, -0.9, 1.55)), bevel=0.04)                         # breech
    for side in (-1, 1):
        k.tube("Olive", [(side * 0.4, 0.0, 1.0), (side * 1.0, -2.2, 0.6), (side * 1.45, -4.3, 0.18)], 0.15, seg=6)   # trails
        k.prism("Olive", [(-0.35, 0), (0.35, 0), (0.25, -0.55), (-0.25, -0.55)], 0.08, M((side * 1.48, -4.45, 0.35), (90, 0, 0)))   # spade
        wx = side * 1.6
        burst = side > 0
        if not burst:
            k.ring("Tyre", 0.86, 0.16, M((wx, 0.4, 1.0), (0, 90, 0)), seg=20, tseg=6)
        else:
            k.ring("Tyre", 0.86, 0.14, M((wx, 0.4, 0.95), (0, 90, 0), (1, 1, 0.9)), seg=20, tseg=6)
        k.ring("Olive", 0.72, 0.06, M((wx, 0.4, 1.0), (0, 90, 0)), seg=20, tseg=4)
        k.cyl("Olive", 0.22, 0.32, M((wx, 0.4, 1.0), (0, 90, 0)), seg=10)
        for sp in range(10):
            a = sp * math.tau / 10
            rod(k, "OldWood", (wx, 0.4, 1.0), (wx, 0.4 + math.cos(a) * 0.72, 1.0 + math.sin(a) * 0.72), 0.04, seg=4)
    rod(k, "Rust", (-1.6, 0.4, 1.0), (1.6, 0.4, 1.0), 0.1, seg=8)
    for i in range(7):   # spent cases
        k.cyl("Copper", 0.09, 0.7, M((g.uniform(-1.2, 1.2), g.uniform(-3.5, -1.0), 0.09), (90, 0, g.uniform(0, 180))), seg=8)
    k.box("OldWood", (1.4, 0.6, 0.5), M((1.3, -2.6, 0.25), (0, 0, 20)), dent=0.02)          # an empty shell box
    centred(k)
    return k


# ============================================================================ stumps
def stump(name, seed, h):
    """A shell-blasted trunk: fluted, burnt black at the break, long splinters, a strip of hanging bark, roots."""
    k = Kit(f"FrontWorld_{name}", seed)
    g = k.rng
    rings = []
    for i in range(6):
        z = -0.3 + i * (h * 0.66 + 0.3) / 5
        r = 0.8 - 0.25 * i / 5
        if i == 0:
            r *= 1.35
        rings.append([(math.cos(a) * r * (1 + 0.1 * math.sin(a * 5 + i)), math.sin(a) * r * (1 + 0.1 * math.sin(a * 5 + i)), z)
                      for a in [j / 12 * math.tau for j in range(12)]])
    k.loft(lambda c: "Char" if c.z > h * 0.55 else "DeadBark", rings, closed=True, cap=True)
    for i in range(9):   # splinters round the break
        a = i * math.tau / 9 + g.uniform(-0.2, 0.2)
        r0 = 0.5
        k.tube("DeadBark" if i % 3 else "OldWood", [(math.cos(a) * r0, math.sin(a) * r0, h * 0.64),
                                                     (math.cos(a) * (r0 + 0.1), math.sin(a) * (r0 + 0.1), h * g.uniform(0.75, 1.0))], 0.12, seg=4)
    for i in range(5):   # roots
        a = i * math.tau / 5 + 0.4
        k.tube("DeadBark", [(math.cos(a) * 0.5, math.sin(a) * 0.5, 0.5), (math.cos(a) * 1.2, math.sin(a) * 1.2, 0.15), (math.cos(a) * 2.0, math.sin(a) * 2.0, -0.25)], 0.26, seg=6)
    a = g.uniform(0, math.tau)
    k.loft("DeadBark", [[(math.cos(a + d) * 0.72, math.sin(a + d) * 0.72, h * 0.45) for d in (-0.2, 0, 0.2)],
                        [(math.cos(a + d) * 0.95, math.sin(a + d) * 0.95, h * 0.2) for d in (-0.25, 0, 0.25)]], cap=False)   # a peeled bark strip
    if h > 5:
        k.tube("DeadBark", [(0, 0, h * 0.45), (0.9, 0.2, h * 0.62), (1.8, 0.4, h * 0.74)], 0.22, seg=6)
        k.tube("DeadBark", [(1.2, 0.27, h * 0.67), (1.4, 0.9, h * 0.8)], 0.08, seg=4)
    for i in range(3):
        k.box("Rust", (0.05, 0.05, 0.3), M((math.cos(i * 2) * 0.62, math.sin(i * 2) * 0.62, h * 0.3 + i * 0.4), (60, 0, i * 120)))   # shrapnel in the wood
    centred(k, floor=-0.2)
    return k


# ============================================================================ pylon
def pylon():
    """A lattice tower, one leg sheared at the foot, concrete footings, cross arms with insulator strings, a cut cable
    hanging, a danger plate on the leg (a plain red plate, no words)."""
    k = Kit("FrontWorld_Pylon", 71)
    g = k.rng
    h = 30.0

    def leg(x, y, z):
        f = 1 - z / h * 0.75
        return (x * f, y * f, z)

    corners = [(-3, -3), (3, -3), (3, 3), (-3, 3)]
    levels = [0, 4, 8, 12, 16, 20, 24, 27, 30]
    for c, (x, y) in enumerate(corners):
        if c != 1:
            k.box("Concrete", (1.2, 1.2, 0.8), M((x, y, 0.2)), bevel=0.05, dent=0.03)
    for i in range(len(levels) - 1):
        z0, z1 = levels[i], levels[i + 1]
        for c in range(4):
            a, b = corners[c], corners[(c + 1) % 4]
            if i == 0 and c == 1:
                k.box("Rust", (0.3, 0.3, 1.2), M(leg(a[0], a[1], 3.2), (25, 10, 0)))   # the sheared stub
                continue
            k.box("Steel", (0.28, 0.28, 0.1), M(leg(a[0], a[1], z1)))
            rod(k, "Steel" if i > 2 else "Rust", leg(a[0], a[1], z0), leg(a[0], a[1], z1), 0.14, seg=5)
            if i == 0 and c == 0:
                continue
            rod(k, "Steel", leg(a[0], a[1], z0), leg(b[0], b[1], z1), 0.06, seg=4)
            rod(k, "Steel", leg(b[0], b[1], z0), leg(a[0], a[1], z1), 0.06, seg=4)
            rod(k, "Steel", leg(a[0], a[1], z1), leg(b[0], b[1], z1), 0.06, seg=4)
    for z, w in ((20, 9), (25, 7.5)):
        for y in (-0.35, 0.35):
            rod(k, "Steel", (-w, y, z), (w, y, z), 0.1, seg=5)
            rod(k, "Steel", (-w, y, z), (-1.2, y, z + 2), 0.07, seg=4)
            rod(k, "Steel", (w, y, z), (1.2, y, z + 2), 0.07, seg=4)
        for x in (-w + 0.4, w - 0.4):
            k.tube("DarkMetal", [(x, 0, z), (x, 0, z - 0.4)], 0.03, seg=4)
            for d in range(5):
                k.cyl("Glass" if d % 2 else "White", 0.18, 0.1, M((x, 0, z - 0.5 - d * 0.22)), seg=10)
    k.tube("DarkMetal", sag((8.6, 0, 18.9), (10, 2.5, 4), 1.0, n=10), 0.06, seg=5)   # the cut line hanging down
    k.box("Red", (0.6, 0.04, 0.6), M(leg(-3.15, -3.15, 6), (0, 0, 45)))
    k.warp(lambda c: c.__class__((c.x + 0.004 * c.z * max(0, c.z - 2) / 3, c.y, c.z)))   # it leans toward the sheared leg
    centred(k)
    return k


BUILDS = {
    "Wire": wire,
    "Chimney": lambda: chimney("Chimney", 31, 26, True),
    "Smokestack": lambda: chimney("Smokestack", 32, 40, False),
    "Dugout": dugout,
    "FieldGun": fieldgun,
    "Stump_A": lambda: stump("Stump_A", 61, 3.5),
    "Stump_B": lambda: stump("Stump_B", 62, 7.0),
    "Pylon": pylon,
}

for name, fn in BUILDS.items():
    if WANT and name not in WANT:
        continue
    reset()
    k = fn()
    objs = k.export()
    print("BUILT", k.name, len(objs), "parts")
print("FRONT FIELD DONE")
