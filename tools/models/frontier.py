# The frontier kit (server/Frontier.lua chunk builders), v2 for the detail pass (2026-12-10, "a pass like this over
# everything"): pines, broadleaf trees, a dead tree, rocks, a tent, a greenhouse dome and a solar tower, built on
# kitlib. Origin at the bottom centre, 1 unit = 1 stud; trees ~12-16 tall and rocks ~6 (the game scales them with
# Model:ScaleTo and turns them at random). Same names, sizes and origins as v1, except the dome: v1 was a whole
# glass ball (its bottom half stood above the ground once the pivot went to the box's bottom); v2 is a real half dome.
# Run: blender -b --python tools/models/frontier.py [-- Name ...] -> out/Frontier_<Name>.fbx
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M, sag
from mathutils import Vector

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def centred(k):
    """Four specks so the bounding box stays centred on the origin (ModelAssets.Spawn pivots at its bottom centre)."""
    ax = max(abs(v.co.x) for lst in k.parts.values() for bm, _ in lst for v in bm.verts)
    ay = max(abs(v.co.y) for lst in k.parts.values() for bm, _ in lst for v in bm.verts)
    for x, y in ((ax - 0.03, 0), (-ax + 0.03, 0), (0, ay - 0.03), (0, -ay + 0.03)):
        k.box("DarkMetal", (0.05, 0.05, 0.05), M((x, y, 0.025)))


def trunk(k, mat, pts, r0, r1, seg=10, flare=0.0):
    """A tapering trunk or limb through points, as a loft of rings; flare widens the foot into roots."""
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        p = Vector(p)
        d = (Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        side = d.cross(Vector((0, 0, 1)))
        if side.length < 1e-3:
            side = Vector((1, 0, 0))
        side.normalize()
        nrm = side.cross(d).normalized()
        t = i / (n - 1)
        r = r0 + (r1 - r0) * t
        if i == 0 and flare:
            r *= 1 + flare
        ring = []
        for j in range(seg):
            a = j / seg * math.tau
            w = 1 + 0.08 * math.sin(a * 3 + i)   # a little fluting
            ring.append(tuple(p + (side * math.cos(a) + nrm * math.sin(a)) * r * w))
        rings.append(ring)
    k.loft(mat, rings, closed=True, cap=True)


def roots(k, mat, n, r, g, h=0.6):
    for i in range(n):
        a = i / n * math.tau + g.uniform(-0.3, 0.3)
        out = r * g.uniform(2.2, 3.2)
        trunk(k, mat, [(math.cos(a) * r * 0.5, math.sin(a) * r * 0.5, h), (math.cos(a) * out * 0.6, math.sin(a) * out * 0.6, h * 0.35),
                       (math.cos(a) * out, math.sin(a) * out, -0.1)], r * 0.38, r * 0.08, seg=6)


# ============================================================================ trees
def pine(name, h, lean, seed):
    k = Kit(f"Frontier_{name}", seed)
    g = k.rng
    lx = math.sin(math.radians(lean)) * h
    path = [(lx * t * t, 0, h * t) for t in (0, 0.25, 0.5, 0.75, 0.92)]
    trunk(k, "Bark", path, 0.7, 0.12, seg=10, flare=0.25)
    roots(k, "Bark", 5, 0.7, g)
    # whorls of drooping needle skirts: a star of ragged branch tips hanging down from the trunk, uneven per tier
    tiers = 11
    for i in range(tiers):
        t = i / (tiers - 1)
        z = h * (0.26 + 0.68 * t)
        r = 4.4 * (1 - t) ** 0.9 + 0.5
        x = lx * (z / h) ** 2
        seg = 16
        rot = g.uniform(0, math.tau)
        top, rim, under = [], [], []
        for j in range(seg):
            a = rot + j / seg * math.tau
            tip = r * (g.uniform(0.95, 1.15) if j % 2 == 0 else g.uniform(0.6, 0.78))
            droop = r * g.uniform(0.32, 0.48)
            ca, sa = math.cos(a), math.sin(a)
            top.append((x + ca * 0.25, sa * 0.25, z + 0.15))
            rim.append((x + ca * tip, sa * tip, z - droop))
            under.append((x + ca * tip * 0.55, sa * tip * 0.55, z - droop * 0.75 - 0.25))
        k.loft("Needle" if i % 3 else "LeafDark", [top, rim, under, [(x + math.cos(rot + j / seg * math.tau) * 0.2, math.sin(rot + j / seg * math.tau) * 0.2, z - 0.3) for j in range(seg)]], closed=True, cap=False)
    k.cyl("Needle", 0.5, h * 0.12, M((lx * 0.96, 0, h * 0.98)), seg=7, r2=0.02)
    for i in range(4):   # dead lower stubs
        a = g.uniform(0, 360)
        z = g.uniform(h * 0.1, h * 0.25)
        a_r = math.radians(a)
        trunk(k, "DeadBark", [(0, 0, z), (math.cos(a_r) * 1.4, math.sin(a_r) * 1.4, z - 0.3)], 0.1, 0.03, seg=5)
    centred(k)
    return k


def broad(name, h, seed):
    k = Kit(f"Frontier_{name}", seed)
    g = k.rng
    trunk(k, "Bark", [(0, 0, 0), (0.2, 0.1, h * 0.2), (0.1, -0.1, h * 0.42)], 0.9, 0.55, seg=12, flare=0.3)
    roots(k, "Bark", 6, 0.9, g)
    tips = []
    for i in range(4):   # main limbs fork out of the trunk
        a = i / 4 * math.tau + g.uniform(-0.3, 0.3)
        mid = (math.cos(a) * h * 0.12, math.sin(a) * h * 0.12, h * 0.55)
        tip = (math.cos(a) * h * 0.24, math.sin(a) * h * 0.24, h * g.uniform(0.66, 0.74))
        trunk(k, "Bark", [(0.1, -0.1, h * 0.4), mid, tip], 0.42, 0.12, seg=7)
        tips.append(tip)
    # the crown: many lumpy clumps over a dome, lighter on top and darker underneath, twigs out to each clump
    mat = "Leaf" if seed % 2 else "LeafDark"
    other = "LeafDark" if mat == "Leaf" else "Leaf"
    k.ball("LeafDark", h * 0.2, M((0, 0, h * 0.72), (0, 0, 0), (1.1, 1.1, 0.6)), subd=2, lump=h * 0.03, seed=seed)
    for i in range(16):
        a = g.uniform(0, math.tau)
        up = g.uniform(0.15, 1.0)
        rad = h * 0.3 * math.sqrt(1 - up * up * 0.6)
        c = (math.cos(a) * rad, math.sin(a) * rad, h * (0.68 + 0.2 * up))
        size = h * g.uniform(0.09, 0.14)
        k.ball(mat if up > 0.4 else other, size, M(c, (0, 0, g.uniform(0, 90)), (1, 1, 0.7)), subd=2, lump=size * 0.3, seed=seed + 20 + i)
        tp = tips[i % len(tips)]
        trunk(k, "Bark", [tp, ((tp[0] + c[0]) / 2, (tp[1] + c[1]) / 2, (tp[2] + c[2]) / 2 - 0.2), c], 0.12, 0.04, seg=5)
    centred(k)
    return k


def dead(seed):
    """A bare, split trunk with forking limbs, some snapped off, a shelf fungus."""
    k = Kit("Frontier_Dead", seed)
    g = k.rng
    trunk(k, "DeadBark", [(0, 0, 0), (0.3, 0, 4), (0.1, 0.3, 8), (0.5, 0.2, 11)], 0.7, 0.2, seg=10, flare=0.3)
    roots(k, "DeadBark", 4, 0.7, g)

    def limb(p, d, length, r, depth):
        end = (p[0] + d[0] * length, p[1] + d[1] * length, p[2] + d[2] * length)
        trunk(k, "DeadBark", [p, ((p[0] + end[0]) / 2, (p[1] + end[1]) / 2, (p[2] + end[2]) / 2 + 0.2), end], r, r * 0.4, seg=6)
        if depth and g.random() < 0.85:
            for s in (-1, 1):
                a = math.atan2(d[1], d[0]) + s * g.uniform(0.4, 0.8)
                nd = (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.7)
                limb(end, nd, length * 0.6, r * 0.45, depth - 1)

    for i in range(4):
        a = i / 4 * math.tau + g.uniform(-0.4, 0.4)
        z = g.uniform(5, 9.5)
        limb((0.2, 0.1, z), (math.cos(a) * 0.8, math.sin(a) * 0.8, 0.6), g.uniform(2.5, 3.8), 0.28, 2)
    k.cyl("DeadBark", 0.35, 0.3, M((0.4, 0.2, 11.1), (8, 0, 0)), seg=7, dent=0.1)   # the snapped top
    for z, a in ((2.6, 30), (3.1, 80)):
        r = math.radians(a)
        k.cyl("Moss", 0.55, 0.1, M((math.cos(r) * 0.72, math.sin(r) * 0.72, z), (0, 0, 0), (1, 0.6, 1)), seg=10)
    centred(k)
    return k


# ============================================================================ rocks
def rock(name, seed, sx, sy, sz):
    """A broken boulder (lumpy, with flat cleaved faces), a mossy cap, chips and a smaller stone beside it."""
    k = Kit(f"Frontier_{name}", seed)
    g = k.rng
    k.ball("Stone", 3.0, M((0, 0, 3.0 * sz * 0.7), (0, 0, g.uniform(0, 90)), (sx, sy, sz)), subd=3, lump=0.35, seed=seed)
    # cleave two faces flat by squashing vertices past a plane
    nx, ny = g.uniform(-1, 1), g.uniform(-1, 1)
    ln = math.hypot(nx, ny)
    nx, ny = nx / ln, ny / ln
    lim = 2.2 * min(sx, sy)

    def cleave(c):
        d = c.x * nx + c.y * ny
        if d > lim:
            c.x -= (d - lim) * nx
            c.y -= (d - lim) * ny
        return c
    k.warp(cleave)
    k.ball("StoneDark", 2.7, M((0, 0, 0.45), (0, 0, 0), (sx * 1.08, sy * 1.08, 0.3)), subd=2, lump=0.2, seed=seed + 1)
    k.ball("Moss", 2.2, M((-0.3, 0.2, 3.0 * sz * 1.25), (0, 0, 0), (sx * 0.9, sy * 0.8, 0.18)), subd=2, lump=0.12, seed=seed + 2)
    for i in range(5):
        a = g.uniform(0, math.tau)
        rr = 3.0 * max(sx, sy) * g.uniform(1.0, 1.25)
        s = g.uniform(0.2, 0.5)
        k.ball("Stone" if i % 2 else "StoneDark", s, M((math.cos(a) * rr, math.sin(a) * rr, s * 0.4)), subd=1, lump=s * 0.25, seed=seed + 5 + i)
    a = g.uniform(0, math.tau)
    k.ball("Stone", 1.1, M((math.cos(a) * 3.4 * sx, math.sin(a) * 3.4 * sy, 0.6), (0, 0, 30), (1.2, 0.9, 0.6)), subd=2, lump=0.15, seed=seed + 3)
    k.warp(lambda c: c * 0.72)  # the old rocks' footprint: Frontier.lua scales by size / 6
    centred(k)
    return k


# ============================================================================ camp and works
def tent():
    """7 x 6, 4.4 high: a patched ridge tent with a sagging roof, guy ropes and pegs, a bedroll, a pack, a fire ring."""
    k = Kit("Frontier_Tent", 101)
    g = k.rng
    L, W, H = 6.0, 5.6, 4.2
    rings = []
    for i in range(9):
        y = -L / 2 + i * L / 8
        sagz = -0.25 * math.sin(i / 8 * math.pi)
        rings.append([(-W / 2, y, 0.05), (-W / 4, y, H * 0.52 + sagz * 0.5), (0, y, H + sagz), (W / 4, y, H * 0.52 + sagz * 0.5), (W / 2, y, 0.05)])
    k.loft(lambda c: "Canvas" if (abs(c.x) < 1.0 or c.y > -1.5 or (c.y * 3 + c.x) % 2.2 > 0.5) else "Waxcloth", rings, closed=False, cap=False)
    # back wall and an open front flap tied back
    k.prism("Canvas", [(-W / 2, 0.05), (W / 2, 0.05), (0, H)], 0.06, M((0, L / 2, 0)))
    k.prism("Canvas", [(-W / 2, 0.05), (-0.4, 0.05), (0, H - 0.1)], 0.06, M((0, -L / 2, 0)))
    k.ring("Strap", 0.35, 0.05, M((-W / 4, -L / 2 - 0.05, H * 0.45), (90, 0, 0)), seg=10, tseg=4)
    for y in (-L / 2 - 0.05, L / 2 + 0.05):   # poles and ridge
        k.cyl("OldWood", 0.08, H + 0.4, M((0, y, (H + 0.4) / 2)), seg=8)
    k.cyl("OldWood", 0.06, L + 0.2, M((0, 0, H + 0.02), (90, 0, 0)), seg=8)
    for sx in (-1, 1):   # guy ropes to pegs
        for y in (-L / 2 + 0.3, 0, L / 2 - 0.3):
            a = (sx * W / 4, y, H * 0.52)
            b = (sx * (W / 2 + 0.6), y * 1.05, 0.05)
            k.tube("Strap", [a, b], 0.02, seg=4)
            k.box("OldWood", (0.08, 0.08, 0.5), M((b[0], b[1], 0.15), (0, sx * 20, 0)))
    k.cyl("Canvas", 0.35, 2.0, M((0.9, 1.0, 0.35), (90, 0, 8)), seg=12, dent=0.03)   # bedroll
    k.box("Olive", (0.8, 0.5, 1.0), M((-1.2, 1.8, 0.5), (8, 0, 20)), bevel=0.12, segs=2)   # pack
    for i in range(8):   # fire ring outside the flap
        a = i / 8 * math.tau
        k.ball("StoneDark", 0.25, M((math.cos(a) * 0.7, -L / 2 - 1.0 + math.sin(a) * 0.35, 0.12)), subd=1, lump=0.06, seed=i)
    k.box("Char", (0.9, 0.5, 0.08), M((0, -L / 2 - 1.0, 0.05)))
    for a in (20, 100):
        k.cyl("Char", 0.08, 0.9, M((0, -L / 2 - 1.0, 0.15), (85, 0, a)), seg=6)
    centred(k)
    return k


def dome():
    """A greenhouse half dome r 10 on a concrete ring: ribs and hoops, glass with a few panes out and patched, a door
    frame toward -Y, planting beds and a water tank inside."""
    k = Kit("Frontier_Dome", 111)
    g = k.rng
    R = 10.0
    k.cyl("Concrete", R + 0.6, 0.8, M((0, 0, 0.4)), seg=48, dent=0.03)
    base = 0.8
    rows, cols = 7, 24
    for i in range(rows):
        for j in range(cols):
            a0, a1 = j / cols * math.tau, (j + 1) / cols * math.tau
            e0, e1 = i / rows * math.pi / 2, (i + 1) / rows * math.pi / 2
            if i == 0 and (j in (17, 18)):   # the door gap (toward -Y)
                continue
            pts = []
            for e, a in ((e0, a0), (e0, a1), (e1, a1), (e1, a0)):
                pts.append((math.cos(e) * math.cos(a) * R, math.cos(e) * math.sin(a) * R, base + math.sin(e) * R))
            roll = g.random()
            mat = None if roll < 0.05 else ("Waxcloth" if roll < 0.12 else "DomeGlass")
            if mat:
                k.loft(mat, [[pts[0], pts[1]], [pts[3], pts[2]]], closed=False, cap=False)
    for j in range(cols // 2):   # ribs
        a = j / (cols // 2) * math.pi
        pts = [(math.cos(e) * math.cos(a) * R, math.cos(e) * math.sin(a) * R, base + math.sin(e) * R) for e in (x / 12 * math.pi for x in range(13))]
        k.tube("Frame", pts, 0.14, seg=6)
    for i in range(1, rows):   # hoops
        e = i / rows * math.pi / 2
        k.ring("Frame", math.cos(e) * R, 0.1, M((0, 0, base + math.sin(e) * R)), seg=48, tseg=4)
    # door frame toward -Y
    dy = -R * math.cos(0.15) - 0.1
    for x in (-1.4, 1.4):
        k.box("Frame", (0.25, 0.25, 4.2), M((x, dy, base + 2.1)))
    k.box("Frame", (3.05, 0.25, 0.25), M((0, dy, base + 4.2)))
    k.box("DomeGlass", (1.3, 0.06, 4.0), M((-0.75, dy - 0.15, base + 2.0), (0, 0, -25)))   # a door leaf left open
    # beds of soil with green rows, a water tank
    for x in (-4.5, 0, 4.5):
        k.box("OldWood", (2.4, 9.0, 0.7), M((x, 1.0, base + 0.35)), bevel=0.04)
        k.box("StoneDark", (2.2, 8.8, 0.1), M((x, 1.0, base + 0.7)))
        for r in range(6):
            k.ball("Leaf" if r % 2 else "LeafDark", 0.55, M((x + g.uniform(-0.3, 0.3), -2.5 + r * 1.4, base + 0.95), (0, 0, g.uniform(0, 90)), (1, 1, 0.6)), subd=1, lump=0.12, seed=r)
    k.cyl("Housing", 1.1, 2.6, M((6.5, 5.5, base + 1.3)), seg=16)
    k.tube("Rubber", [(6.0, 4.6, base + 0.3), (4.5, 4.0, base + 0.75)], 0.06, seg=5)
    centred(k)
    return k


def tower():
    """A lattice solar mast on a footing, a tilted panel of cells with frame and a few cracked cells, a junction box
    and cable down the mast, a guy wire on each side."""
    k = Kit("Frontier_Tower", 121)
    g = k.rng
    k.box("Concrete", (3.0, 3.0, 0.8), M((0, 0, 0.4)), bevel=0.06, dent=0.03)
    for x in (-0.6, 0.6):   # the lattice mast
        for y in (-0.6, 0.6):
            k.tube("Frame", [(x, y, 0.8), (x * 0.5, y * 0.5, 24.5)], 0.1, seg=6)
    for i in range(12):
        z0 = 0.8 + i * 2.0
        s0 = 1 - 0.5 * (z0 - 0.8) / 23.7
        s1 = 1 - 0.5 * (z0 + 2.0 - 0.8) / 23.7
        for (ax, ay), (bx, by) in (((-0.6, -0.6), (0.6, -0.6)), ((0.6, -0.6), (0.6, 0.6)), ((0.6, 0.6), (-0.6, 0.6)), ((-0.6, 0.6), (-0.6, -0.6))):
            k.tube("Frame", [(ax * s0, ay * s0, z0), (bx * s1, by * s1, z0 + 2.0)], 0.05, seg=4)
    k.cyl("Frame", 0.5, 2.0, M((0, 0, 25.4)), seg=10)
    # the panel, tilted 28 degrees, with a frame and a grid of cells
    tilt = M((0, 0, 26.6), (-28, 0, 0))
    k.box("Frame", (12.8, 8.8, 0.25), tilt @ M((0, 0, -0.05)), bevel=0.05)
    for cx in range(8):
        for cy in range(5):
            cracked = g.random() < 0.1
            k.box("SolarGlass" if not cracked else "GlassDark", (1.48, 1.62, 0.06), tilt @ M((-5.6 + cx * 1.6, -3.4 + cy * 1.7, 0.12)))
    k.box("Frame", (12.4, 0.3, 0.6), tilt @ M((0, 0, -0.45)))
    k.box("Frame", (0.3, 8.0, 0.6), tilt @ M((0, 0, -0.45)))
    # junction box and cable down the mast
    k.box("Housing", (0.8, 0.5, 1.0), M((0, -0.75, 3.0)), bevel=0.05)
    k.box("NeonAmber", (0.12, 0.04, 0.12), M((0.2, -1.01, 3.3)))
    k.tube("Rubber", [(0.1, -0.5, 25.0), (0.25, -0.45, 14.0), (0.2, -0.55, 3.5)], 0.05, seg=5)
    k.tube("Rubber", [(0, -0.75, 2.5), (0.3, -1.2, 0.85), (0.8, -1.4, 0.82)], 0.05, seg=5)
    for a in (45, 225):   # guy wires
        r = math.radians(a)
        k.tube("Steel", [(0, 0, 18), (math.cos(r) * 6, math.sin(r) * 6, 0.2)], 0.025, seg=4)
        k.box("Concrete", (0.6, 0.6, 0.4), M((math.cos(r) * 6, math.sin(r) * 6, 0.2)), bevel=0.04)
    centred(k)
    return k


BUILDS = [("PineA", lambda: pine("PineA", 15, 2, 11)), ("PineB", lambda: pine("PineB", 12, -3, 23)),
          ("BroadA", lambda: broad("BroadA", 13, 31)), ("BroadB", lambda: broad("BroadB", 11, 42)), ("Dead", lambda: dead(7)),
          ("RockA", lambda: rock("RockA", 3, 1.0, 0.8, 0.7)), ("RockB", lambda: rock("RockB", 5, 1.3, 0.9, 0.5)),
          ("RockC", lambda: rock("RockC", 9, 0.8, 1.2, 0.9)), ("Tent", tent), ("Dome", dome), ("Tower", tower)]
for name, fn in BUILDS:
    if WANT and name not in WANT:
        continue
    reset()
    fn().export()
print("FRONTIER DONE")
