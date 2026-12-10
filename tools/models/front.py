# The Front's battlefield props, v2 for the detail pass (2026-12-10, "a pass like this over everything"): sandbag
# nests, the low sandbags soldiers stack, two truck wrecks, the tank trap and the ammo crate, on kitlib. Footprints
# and origins match v1 and the fallback boxes in src/war/server/Battlefield.lua (nest 6 x 1.3 x 1.9 along X, low
# bags 5 x 1.4 x 1.3, truck 6.6 x 14 x ~5 along Y with the cab at +Y, trap 4 x 4 x 4, crate 2 x 1.2 x 1.3).
# Run: blender -b --python tools/models/front.py [-- Name ...] -> out/Front_<Name>.fbx
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def centred(k, floor=0.025):
    """Specks so the bounding box stays centred on the origin (ModelAssets.Spawn pivots at its bottom centre)."""
    vs = [v.co for lst in k.parts.values() for bm, _ in lst for v in bm.verts]
    ax, ay = max(abs(c.x) for c in vs), max(abs(c.y) for c in vs)
    for x, y in ((ax - 0.03, 0), (-ax + 0.03, 0), (0, ay - 0.03), (0, -ay + 0.03)):
        k.box("DarkMetal", (0.05, 0.05, 0.05), M((x, y, floor)))


def bag(k, mat, x, y, z, length, yaw=0.0, slump=0.0, torn=False):
    """One filled sack: a lumpy pillow with tied, pinched ends; slump flattens it, torn spills sand at one end."""
    g = k.rng
    w = 1.25 + g.uniform(-0.08, 0.08)
    k.ball(mat, 0.5, M((x, y, z), (g.uniform(-3, 3), g.uniform(-3, 3), yaw), (length * 1.02, w, 0.8 * (1 - slump))),
           subd=2, lump=0.06, seed=g.randint(0, 9999))
    a = math.radians(yaw)
    for s in (-1, 1):   # the tied ears
        ex, ey = x + math.cos(a) * s * length * 0.5, y + math.sin(a) * s * length * 0.5
        k.cyl(mat, 0.09, 0.2, M((ex, ey, z), (0, 90, yaw)), seg=6, r2=0.03)
    if torn:
        s = g.choice((-1, 1))
        ex, ey = x + math.cos(a) * s * length * 0.45, y + math.sin(a) * s * length * 0.45
        k.ball("SandbagDark", 0.5, M((ex + g.uniform(-0.3, 0.3), ey - 0.5, 0.1), (0, 0, g.uniform(0, 90)), (0.9, 0.7, 0.18)), subd=1, lump=0.05, seed=g.randint(0, 9999))


def wall(k, length, rows, torn=False):
    g = k.rng
    n = max(2, round(length / 1.25))
    bl = length / n
    for row in range(rows):
        off = bl / 2 if row % 2 else 0
        for i in range(n + (1 if row % 2 else 0)):
            x = -length / 2 + off + i * bl
            if x - bl / 2 < -length / 2 - 0.01 or x + bl / 2 > length / 2 + 0.01:
                continue
            top = row == rows - 1
            if torn and top and g.random() < 0.4:
                continue
            mat = "SandbagDark" if g.random() < 0.3 else "Sandbag"
            bag(k, mat, x + g.uniform(-0.05, 0.05), g.uniform(-0.06, 0.06) + row * 0.04, 0.31 + row * 0.6, bl,
                g.uniform(-4, 4), slump=g.uniform(0, 0.25) if torn else 0.0, torn=torn and g.random() < 0.25)


def nest(name, seed, torn):
    """Three rows of sacks, a firing gap, a timber stake at each end; B is torn, slumped, sacks fallen in front."""
    k = Kit(f"Front_{name}", seed)
    g = k.rng
    wall(k, 6.0, 3, torn)
    for s in (-1, 1):
        k.box("OldWood", (0.16, 0.16, 2.1), M((s * 2.9, 0.75, 0.9), (g.uniform(-6, 6), 0, 0)), dent=0.02)
    k.box("OldWood", (5.6, 0.06, 0.22), M((0, 0.72, 1.5), (0, 0, g.uniform(-1, 1))), dent=0.02)
    if torn:
        for i in range(3):
            bag(k, "SandbagDark", g.uniform(-2.2, 2.2), -0.95 + g.uniform(-0.1, 0.1), 0.25, 1.15, g.uniform(-30, 30), slump=0.3, torn=True)
        k.box("Rust", (0.5, 0.06, 0.4), M((1.6, -0.95, 0.05), (80, 0, 25)))   # a dropped helmet plate / tin
    else:
        k.box("Rust", (0.22, 0.22, 0.16), M((-1.4, -0.8, 0.08)))           # a ration tin
    centred(k)
    return k


def low():
    """What a soldier stacks with V: two short rows, new sacks."""
    k = Kit("Front_LowSandbags", 3)
    wall(k, 5.0, 2)
    centred(k)
    return k


def wheel(k, x, y, r, rim_only=False, burnt=False):
    """A truck wheel: tyre with tread blocks, steel disc, hub and nuts (or just the scorched rim)."""
    if not rim_only:
        k.ring("Tyre", r - 0.22, 0.26, M((x, y, r), (0, 90, 0)), seg=18, tseg=8)
        for i in range(14):
            a = i / 14 * math.tau
            k.box("Tyre", (0.62, 0.12, 0.14), M((x, y + math.cos(a) * r, r + math.sin(a) * r), (math.degrees(a), 0, 0)))
    disc = "Burnt" if burnt else "Steel"
    k.cyl(disc, r * 0.62, 0.5, M((x, y, r if not rim_only else r * 0.62), (0, 90, 0)), seg=16)
    k.cyl("DarkMetal", r * 0.22, 0.62, M((x, y, r if not rim_only else r * 0.62), (0, 90, 0)), seg=10)


def truck(name, seed, gutted):
    """A 6x6 army lorry, cab at +Y. A: rusted wreck with torn canvas over the bed ribs. B: burnt hulk on its rims."""
    k = Kit(f"Front_{name}", seed)
    g = k.rng
    body = "Burnt" if gutted else "Olive"
    hz = 0.55 if gutted else 0.0       # B sits low on its rims
    z0 = 1.4 - hz
    # chassis rails, cross members
    for s in (-1, 1):
        k.box("DarkMetal" if not gutted else "Burnt", (0.3, 13.2, 0.55), M((s * 1.6, 0, z0)))
    for y in (-5.5, -2.5, 0.5, 3.5):
        k.box("DarkMetal" if not gutted else "Burnt", (3.4, 0.3, 0.4), M((0, y, z0)))
    # cab: lower body, bonnet, cab box with window holes, roof
    cy = 4.6
    k.box(body, (5.4, 3.0, 1.4), M((0, 5.4, z0 + 1.0)), bevel=0.08, dent=0.03)           # bonnet
    k.box(body, (6.2, 0.5, 0.35), M((0, 6.85, z0 + 0.25)), bevel=0.04)                  # bumper
    k.box("DarkMetal", (3.0, 0.15, 1.1), M((0, 6.95, z0 + 1.05)))                       # grille
    for i in range(7):
        k.box("Steel" if not gutted else "Burnt", (0.08, 0.1, 1.0), M((-1.2 + i * 0.4, 7.03, z0 + 1.05)))
    for s in (-1, 1):
        k.cyl("LensDead", 0.28, 0.2, M((s * 2.1, 6.95, z0 + 1.5), (90, 0, 0)), seg=10)
        k.cyl(body, 0.36, 0.26, M((s * 2.1, 6.88, z0 + 1.5), (90, 0, 0)), seg=10)
        # mudguards over the front wheels
        k.loft(body, [[(s * 2.6, 6.2 - 1.6 * math.cos(t), z0 - 0.1 + 1.6 * math.sin(t) * 0.75 + 0.6) for t in (0.2, 0.9, 1.6, 2.3, 2.9)],
                      [(s * 3.3, 6.2 - 1.6 * math.cos(t), z0 - 0.1 + 1.6 * math.sin(t) * 0.75 + 0.6) for t in (0.2, 0.9, 1.6, 2.3, 2.9)]], cap=False)
    k.box(body, (6.0, 2.6, 0.9), M((0, cy - 0.6, z0 + 0.95)), dent=0.03)                # cab sides below the windows
    for s in (-1, 1):
        k.box(body, (0.12, 2.6, 1.4), M((s * 2.94, cy - 0.6, z0 + 2.1)))                # doors' upper frame
        k.box(body, (0.25, 0.25, 1.5), M((s * 2.9, cy + 0.65, z0 + 2.1)))               # A pillars
        k.box(body, (0.25, 0.25, 1.5), M((s * 2.9, cy - 1.85, z0 + 2.1)))
        k.box("Steel" if not gutted else "Burnt", (0.08, 0.5, 0.7), M((s * 3.2, cy + 0.7, z0 + 2.3)))   # mirror arm and glass
    k.box(body, (6.0, 2.9, 0.18), M((0, cy - 0.6, z0 + 2.9), (2, 0, 0)), dent=0.04)      # roof
    k.box(body, (6.0, 0.14, 0.35), M((0, cy + 0.65, z0 + 1.6)))                         # windscreen sill
    if not gutted:
        k.box("GlassDark", (2.6, 0.06, 1.1), M((-1.4, cy + 0.66, z0 + 2.25), (-8, 0, 0)))  # one pane left, cracked
        k.box("Canvas", (0.04, 1.0, 0.6), M((2.95, cy - 0.9, z0 + 1.9), (0, 15, 0)))     # rag in the window
    k.box(body, (6.0, 0.14, 2.0), M((0, cy - 1.95, z0 + 1.85)))                        # cab back
    # the bed
    bz = z0 + 0.6
    k.box(body if not gutted else "Burnt", (6.4, 8.0, 0.25), M((0, -2.6, bz), (0, 0, 0)), dent=0.04)
    for s in (-1, 1):
        k.box(body, (0.12, 8.0, 0.9), M((s * 3.15, -2.6, bz + 0.55)), dent=0.04)   # drop sides
    k.box(body, (6.4, 0.12, 0.9), M((0, -6.6, bz + 0.55), (18 if gutted else 0, 0, 0)))   # tailgate
    ribs = [-6.2, -4.3, -2.4, -0.5, 1.2]
    for i, y in enumerate(ribs):
        if gutted and i % 2:
            continue
        pts = [(-3.1, y, bz + 0.9), (-3.1, y, bz + 2.6), (-2.2, y, bz + 3.3), (0, y, bz + 3.55), (2.2, y, bz + 3.3), (3.1, y, bz + 2.6), (3.1, y, bz + 0.9)]
        if gutted:
            pts = pts[:4] + [(1.4, y + 0.3, bz + 2.8), (2.4, y + 0.5, bz + 1.6)]     # bent by the fire
        k.tube("DarkMetal" if not gutted else "Burnt", pts, 0.07, seg=6)
    if not gutted:
        # the canvas cover over the front three ribs: one sheet sagging between the hoops, its back edge torn and hanging
        def arch(y, sag, tear=0.0):
            ring = []
            for j in range(13):
                t = j / 12
                a = math.pi * t
                x = -3.2 * math.cos(a)
                z = bz + 0.9 + 2.65 * min(1.0, math.sin(a) * 1.7) - sag * math.sin(a)
                if tear:
                    z += tear * g.uniform(0.2, 1.0) if 0.1 < t < 0.9 else 0
                ring.append((x * (1 + 0.02 * math.sin(a)), y, z))
            return ring
        rings = []
        y = 1.25
        while y > -2.7:
            ph = (y - 1.2) / 1.9
            rings.append(arch(y, 0.22 * abs(math.sin(ph * math.pi))))
            y -= 0.32
        last = [(p[0], p[1] - 0.25, p[2] - g.uniform(0.3, 1.4) * (abs(p[0]) < 2.8)) for p in arch(y, 0.2)]
        rings.append(last)
        k.loft("Canvas", rings, cap=False)
        k.loft("Canvas", [arch(1.25, 0), [(p[0], 1.25, bz + 0.95) for p in arch(1.25, 0)]], cap=False)   # the front flap
        k.box("Olive", (0.9, 0.6, 0.6), M((1.8, -1.0, bz + 0.45)), bevel=0.04)          # a jerrycan and crates in the bed
        k.box("OldWood", (1.2, 0.9, 0.8), M((-1.6, -4.2, bz + 0.52), (0, 0, 12)), dent=0.03)
    else:
        for i in range(5):
            k.ball("Rubble", 0.5, M((g.uniform(-2.5, 2.5), g.uniform(-6, 1), bz + 0.2), (0, 0, g.uniform(0, 90)), (1.3, 1.0, 0.35)), subd=1, lump=0.15, seed=seed + i)
    # fuel tank, spare wheel, exhaust stack
    k.cyl(body, 0.45, 1.8, M((-2.4, 2.2, z0 - 0.2), (90, 0, 0)), seg=12)
    k.tube("DarkMetal" if not gutted else "Burnt", [(2.9, 3.0, z0 - 0.3), (2.95, 3.0, z0 + 3.0), (2.95, 3.2, z0 + 3.4)], 0.12, seg=8)
    if not gutted:
        k.ring("Tyre", 0.95, 0.24, M((-2.2, 2.7, z0 + 1.3), (0, 90, 0)), seg=16, tseg=6)
    # wheels: front axle and the two rear axles
    r = 1.3
    for y in (5.3, -1.4, -4.2):
        for s in (-1, 1):
            wheel(k, s * 2.95, y, r, rim_only=gutted, burnt=gutted)
        k.box("DarkMetal" if not gutted else "Burnt", (5.6, 0.25, 0.25), M((0, y, (r if not gutted else r * 0.62))))
    if gutted:
        k.warp(lambda c: c.__class__((c.x, c.y, c.z - 0.25 * max(0, c.y - 3) / 4 * (c.x > 0))))   # the cab sags on its burnt side
    # rust bleeding from the seams of the olive wreck
    if not gutted:
        for i in range(6):
            s = g.choice((-1, 1))
            k.box("Rust", (0.04, g.uniform(0.2, 0.5), g.uniform(0.3, 0.7)), M((s * 3.22, g.uniform(-6, 1), bz + 0.4)))
    centred(k)
    return k


def hedgehog():
    """Three rusted I-beams cut and welded into a cross, with gusset plates and weld beads; 4 x 4 x 4."""
    k = Kit("Front_Hedgehog", 9)
    g = k.rng
    from mathutils import Matrix
    base = Matrix.Translation((0, 0, 1.45)) @ Matrix.Rotation(math.radians(54.74), 4, "X") @ Matrix.Rotation(math.radians(45), 4, "Z")   # stands on three ends
    for rot in ((0, 0, 0), (0, 90, 0), (0, 0, 90)):
        r = M((0, 0, 0), rot)
        L = 4.6
        cut = g.uniform(-0.15, 0.15)
        for size, dz in (((L + cut, 0.5, 0.08), 0.33), ((L, 0.07, 0.6), 0.0), ((L - cut, 0.5, 0.08), -0.33)):
            k.box("Rust", size, base @ r @ M((0, 0, dz)), dent=0.01)
        for s in (-1, 1):   # cut ends, darker
            k.box("DarkMetal", (0.04, 0.5, 0.74), base @ r @ M((s * (L / 2 + 0.02), 0, 0)))
    for i in range(4):
        k.box("Steel", (0.5, 0.5, 0.05), base @ M((0, 0, 0), (g.uniform(0, 90), g.uniform(0, 90), 0)))   # gussets at the middle
    for i in range(12):
        a, b = g.uniform(-0.4, 0.4), g.uniform(-0.4, 0.4)
        k.ball("DarkMetal", 0.05, base @ M((a, b, g.uniform(-0.4, 0.4)), (0, 0, 0), (3, 1, 1)), subd=1)
    centred(k, floor=-0.2)
    return k


def crate():
    """An olive ammunition box with a hinged lid, rope handles, latches and a stencilled band (plain paint, no text)."""
    k = Kit("Front_AmmoCrate", 11)
    k.box("Olive", (2.0, 1.2, 1.05), M((0, 0, 0.53)), bevel=0.04, dent=0.01)
    k.box("Olive", (2.06, 1.26, 0.22), M((0, 0, 1.17)), bevel=0.04)                     # lid
    for x in (-0.95, 0.95):
        k.box("OldWood", (0.12, 1.28, 1.2), M((x, 0, 0.62)), bevel=0.02)                 # end battens
    for s in (-1, 1):
        k.box("OldWood", (2.12, 0.08, 0.14), M((0, s * 0.63, 0.25)))                     # skids
        k.tube("Strap", [(s * 1.07, -0.25, 0.75), (s * 1.16, -0.2, 0.55), (s * 1.16, 0.2, 0.55), (s * 1.07, 0.25, 0.75)], 0.04, seg=6)
    for x in (-0.55, 0.55):
        k.box("Steel", (0.22, 0.06, 0.32), M((x, -0.63, 1.0)))                           # latches
        k.box("Steel", (0.24, 1.3, 0.05), M((x, 0, 1.29)))                               # straps
        k.cyl("DarkMetal", 0.05, 0.3, M((x, 0.62, 1.07), (0, 90, 0)), seg=8)               # hinges
    k.box("SandbagDark", (1.2, 0.02, 0.18), M((0, -0.61, 0.6)))                          # the painted band
    centred(k)
    return k


BUILDS = {
    "Sandbags_A": lambda: nest("Sandbags_A", 1, False),
    "Sandbags_B": lambda: nest("Sandbags_B", 2, True),
    "LowSandbags": low,
    "Truck_A": lambda: truck("Truck_A", 5, False),
    "Truck_B": lambda: truck("Truck_B", 7, True),
    "Hedgehog": hedgehog,
    "AmmoCrate": crate,
}

for name, fn in BUILDS.items():
    if WANT and name not in WANT:
        continue
    reset()
    k = fn()
    objs = k.export()
    print("BUILT", k.name, len(objs), "parts", sum(len(o.data.polygons) for o in objs), "faces")
print("FRONT DONE")
