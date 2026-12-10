# The megacity's industrial kit (server/Megacity.lua): smokestack, storage tank, cooling tower, power pylon,
# blast furnace, junk pile and the Rootwork's giant tree. Origin at the bottom centre; 1 unit = 1 stud.
# Reference sizes (the game scales with Model:ScaleTo): stack 120 tall, tank r 12, cooling tower 100 tall,
# pylon 60, furnace 70, junk pile 50 across, tree ~80.
# Materials whose Assets.Materials entry says NoCollide (Lattice, Insulator, Canopy, RootBark) do not collide in
# game, so a lattice or a canopy never becomes a solid hull you bump into.
# v2 (2026-12-10, the detail pass, round 14): built on kitlib, with soot and rust that run down from where water and
# smoke would carry them, hoops, cages, railed platforms, stairs, flanged pipes, valves, warning lamps and graffiti.
# The v1 file (plain primitives) is in git history before this date.
# Run: blender -b --python tools/models/industry.py [-- Name ...] -> out/Industry_<Name>.fbx
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from lib import reset
from kitlib import Kit, M, sag

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def wave(x, y, z, seed):
    """Smooth value noise from sines, about -1..1."""
    return (math.sin(x * 0.7 + seed) * math.sin(y * 0.9 + seed * 1.7) + math.sin(z * 0.45 + x * 0.3 + seed * 2.3)) * 0.5


def sweep(k, mat, pts, radii, seg=10, cap=True):
    """A round tube through points with a radius per point (roots, branches, tapered pipes)."""
    pts = [Vector(p) for p in pts]
    up = Vector((0, 0, 1))
    secs = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        side = d.cross(up)
        if side.length < 1e-4:
            side = d.cross(Vector((1, 0, 0)))
        side.normalize()
        nrm = side.cross(d).normalized()
        r = radii[i]
        secs.append([tuple(p + (side * math.cos(a) + nrm * math.sin(a)) * r) for a in (j / seg * math.tau for j in range(seg))])
    k.loft(mat, secs, closed=True, cap=cap)


def revolve(k, mat, profile, seg=32, m=None):
    """A shell spun round Z from (r, z) points, outside only (open at both ends unless r is 0 there)."""
    secs = []
    for r, z in profile:
        secs.append([(r * math.cos(j / seg * math.tau), r * math.sin(j / seg * math.tau), z) for j in range(seg)])
    k.loft(mat, secs, closed=True, cap=False, m=m)


def rail_ring(k, r, z, posts=16, h=1.1, mat="Steel"):
    for i in range(posts):
        a = i / posts * math.tau
        k.cyl(mat, 0.06, h, M((math.cos(a) * r, math.sin(a) * r, z + h / 2)), seg=5)
    k.ring(mat, r, 0.05, M((0, 0, z + h)), seg=posts * 2, tseg=4)
    k.ring(mat, r, 0.04, M((0, 0, z + h * 0.5)), seg=posts * 2, tseg=4)


def rail_line(k, a, b, h=1.1, mat="Steel"):
    a, b = Vector(a), Vector(b)
    n = max(1, int((b - a).length // 2.5))
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        k.cyl(mat, 0.06, h, M((p.x, p.y, p.z + h / 2)), seg=5)
    up = Vector((0, 0, h))
    k.tube(mat, [a + up, b + up], 0.05, seg=5)
    k.tube(mat, [a + up * 0.5, b + up * 0.5], 0.04, seg=5)


def caged_ladder(k, x, y, z0, z1, out=(0, -1), mat="Steel"):
    """A ladder up a wall facing `out`, with safety hoops from 3 studs up."""
    ox, oy = out
    sx, sy = -oy, ox
    for s in (-1, 1):
        k.tube(mat, [(x + sx * 0.4 * s, y + sy * 0.4 * s, z0), (x + sx * 0.4 * s, y + sy * 0.4 * s, z1)], 0.06, seg=5)
    z = z0 + 0.4
    while z < z1:
        k.tube(mat, [(x - sx * 0.4, y - sy * 0.4, z), (x + sx * 0.4, y + sy * 0.4, z)], 0.04, seg=4, cap=False)
        z += 0.5
    z = z0 + 3
    while z < z1 - 0.5:
        pts = [(x + sx * 0.45 * math.cos(a) + ox * (0.75 + 0.7 * math.sin(a)), y + sy * 0.45 * math.cos(a) + oy * (0.75 + 0.7 * math.sin(a)), z)
               for a in (i / 8 * math.pi for i in range(9))]
        k.tube(mat, pts, 0.04, seg=4, cap=False)
        z += 1.5


def lamp(k, at, dead=False):
    """An aircraft warning lamp on a short bracket."""
    x, y, z = at
    k.cyl("DarkMetal", 0.18, 0.3, M((x, y, z - 0.25)), seg=8)
    k.ball("Housing" if dead else "NeonRed", 0.2, M((x, y, z)), subd=1)


def flange(k, a, b, r, mat="Rust", every=6.0):
    """A pipe from a to b with flange rings along it."""
    a, b = Vector(a), Vector(b)
    k.tube(mat, [a, b], r, seg=14)
    L = (b - a).length
    d = (b - a).normalized()
    n = max(1, int(L // every))
    up = d.to_track_quat("Z", "Y").to_euler()
    for i in range(1, n + 1):
        p = a.lerp(b, i / (n + 1))
        k.ring("DarkMetal", r + 0.05, 0.12, M(tuple(p), tuple(math.degrees(v) for v in up)), seg=16, tseg=4)


def valve(k, at, r=0.7):
    x, y, z = at
    k.cyl("DarkMetal", 0.12, 1.2, M((x, y, z + 0.6)), seg=6)
    k.ring("Red", r, 0.07, M((x, y, z + 1.25)), seg=14, tseg=4)
    for i in range(3):
        a = i / 3 * 180
        k.box("Red", (r * 2, 0.08, 0.08), M((x, y, z + 1.25), (0, 0, a)))


# ============================================================================ smokestack
def smokestack():
    k = Kit("Industry_Smokestack", 1)
    h, r0, r1 = 120, 7.5, 5.2
    R = lambda z: r0 + (r1 - r0) * z / h

    def mat(c):
        z = c.z
        a = math.atan2(c.y, c.x)
        if z > h - 26 and (h - z) < 6 or (h - 22 - 2 < z < h - 22 + 2):
            return "Red"
        if h - 16 < z < h - 12:
            return "White"
        if z > h - 30 + 8 * wave(a * 3, 0, z * 0.1, 2):
            return "Char"   # soot from the mouth down
        if z < 18 + 6 * wave(a * 4, 0, 0, 1):
            return "Char" if z < 3 else "SootBrick"
        return "SootBrick"
    secs = []
    for i in range(41):
        z = h * i / 40
        secs.append([(R(z) * math.cos(j / 32 * math.tau), R(z) * math.sin(j / 32 * math.tau), z) for j in range(32)])
    k.loft(mat, secs, closed=True, cap=False)
    k.cyl("Char", r1 - 0.6, 0.5, M((0, 0, h - 1.5)), seg=24)       # the throat, black
    k.ring("DarkMetal", r1 + 0.15, 0.55, M((0, 0, h)), seg=32, tseg=6)
    for z in range(8, h - 4, 10):                                   # iron hoops
        k.ring("Rust", R(z) + 0.05, 0.14, M((0, 0, z)), seg=32, tseg=4)
    # plinth, a door, the flue duct coming in from the side
    k.box("Concrete", (19, 19, 5), M((0, 0, 2.5)), bevel=0.3, dent=0.05)
    k.box("Char", (3.2, 0.4, 4.2), M((0, -r0 - 1.5, 6.6)))
    k.box("DarkMetal", (3.8, 0.6, 0.4), M((0, -r0 - 1.6, 8.9)))
    k.box("Rust", (7, 16, 7), M((r0 + 9, 0, 9)), bevel=0.2, dent=0.08)
    for y in (-8, 8):
        k.box("DarkMetal", (7.4, 0.4, 7.4), M((r0 + 9, y, 9)))
    for x in (r0 + 7, r0 + 11):
        k.box("Steel", (0.6, 0.6, 5.5), M((x, 0, 2.75)))
    # ladder with its cage and two railed platforms; warning lamps and a lightning rod
    caged_ladder(k, 0, -R(4) - 0.15, 5, h - 1, out=(0, -1))
    for zf in (h * 0.45, h * 0.85):
        k.ring("Steel", R(zf) + 1.6, 1.6, M((0, 0, zf), (0, 0, 0), (1, 1, 0.12)), seg=32, tseg=4)
        rail_ring(k, R(zf) + 3.1, zf + 0.2, posts=20)
        for i in range(6):
            a = i / 6 * math.tau
            k.tube("Steel", [(math.cos(a) * R(zf), math.sin(a) * R(zf), zf - 3), (math.cos(a) * (R(zf) + 3), math.sin(a) * (R(zf) + 3), zf)], 0.12, seg=5)
    for i, a in enumerate((0.4, 2.5, 4.6)):
        lamp(k, (math.cos(a) * (r1 + 0.5), math.sin(a) * (r1 + 0.5), h - 3), dead=i == 1)
        lamp(k, (math.cos(a + 1) * (R(h * 0.6) + 0.5), math.sin(a + 1) * (R(h * 0.6) + 0.5), h * 0.6), dead=i == 2)
    k.tube("Copper", [(r1 * 0.7, 0, h), (r1 * 0.7, 0, h + 5)], 0.08, seg=5)
    k.tube("Copper", [(r1 + 0.3, 0.3, h), (r0 + 0.3, 0.3, 4)], 0.05, seg=4)
    k.bill("G0", 9, 6.5, M((0, -r0 - 0.55, 11.5), (-1, 0, 0)), nx=3, ny=2)
    return k


# ============================================================================ tank
def tank():
    k = Kit("Industry_Tank", 2)
    r, h = 12.0, 18.0

    def mat(c):
        a = math.atan2(c.y, c.x)
        if c.z < 1.4 + 2.2 * max(0, wave(a * 5, 0, 0, 3)):
            return "Rust"
        for zb in (4, 13):    # rust bleeding down from the bands
            if zb - 3.0 * max(0, wave(a * 9, 0, 0, zb)) < c.z < zb:
                return "Rust"
        return "TankPaint"
    secs = []
    for i in range(19):
        z = h * i / 18
        secs.append([(r * math.cos(j / 48 * math.tau), r * math.sin(j / 48 * math.tau), z) for j in range(48)])
    k.loft(mat, secs, closed=True, cap=False)
    # shallow dome roof, a manway and vents
    prof = [(r + 0.25, h), (r * 0.8, h + 1.2), (r * 0.5, h + 2.2), (r * 0.2, h + 2.6), (0.01, h + 2.65)]
    revolve(k, lambda c: "Rust" if wave(c.x * 0.5, c.y * 0.5, 0, 4) > 0.55 else "TankPaint", prof, seg=48)
    for z in (4, 13):
        k.ring("Rust", r + 0.1, 0.35, M((0, 0, z), (0, 0, 0), (1, 1, 1.6)), seg=48, tseg=4)
    for z in (h * 0.25, h * 0.5, h * 0.75):     # weld seams
        k.ring("TankPaint", r + 0.02, 0.05, M((0, 0, z)), seg=48, tseg=3)
    k.cyl("Steel", 1.0, 1.0, M((4, 2, h + 2.0)), seg=12)
    k.cyl("Steel", 1.2, 0.2, M((4, 2, h + 2.6)), seg=12)
    k.cyl("DarkMetal", 0.5, 2.2, M((-3, -4, h + 2.6)), seg=10)
    k.cyl("DarkMetal", 0.9, 0.6, M((-3, -4, h + 3.8)), seg=10, r2=0.3)
    rail_ring(k, r - 0.4, h + 0.4, posts=24)
    # a stair winding up a quarter of the shell
    steps = 30
    for i in range(steps):
        t = i / steps
        a = -0.4 + t * 1.9
        z = 0.6 + t * (h - 0.6)
        k.box("Steel", (1.8, 0.7, 0.1), M((math.cos(a) * (r + 1.0), math.sin(a) * (r + 1.0), z), (0, 0, math.degrees(a))))
        if i % 3 == 0:
            k.cyl("Steel", 0.05, 1.1, M((math.cos(a) * (r + 1.9), math.sin(a) * (r + 1.9), z + 0.55)), seg=5)
    pts = [(math.cos(-0.4 + t * 1.9) * (r + 1.9), math.sin(-0.4 + t * 1.9) * (r + 1.9), 1.7 + t * (h - 0.6)) for t in (i / 12 for i in range(13))]
    k.tube("Steel", pts, 0.05, seg=5)
    # pipes out at the foot: a flanged line, a valve, a drain
    flange(k, (-r - 0.2, 3, 2.2), (-r - 9, 3, 2.2), 0.8)
    flange(k, (-r - 9, 3, 2.2), (-r - 9, 3, 0), 0.8, every=99)
    valve(k, (-r - 4, 3, 3.0))
    flange(k, (2, -r - 0.2, 1.2), (2, -r - 5, 1.2), 0.45)
    for x, y in ((-r - 6, 3), (-r - 9, 3)):
        k.box("Concrete", (1.6, 1.6, 1.2), M((x, y, 0.6)))
    k.cyl("Concrete", r + 0.8, 0.6, M((0, 0, 0.3)), seg=48)
    k.bill("G2", 10, 7, M((math.sin(math.radians(20)) * (r + 0.05), -math.cos(math.radians(20)) * (r + 0.05), 7.5), (0, 0, 20)), curl=0, wave=0, nx=6, ny=2)
    return k


# ============================================================================ cooling tower
def cooling():
    k = Kit("Industry_CoolingTower", 3)
    h, rb, rw, rt = 100, 34, 22, 25

    def r_at(z):
        t = z / h
        throat = 0.72
        if t < throat:
            return rw + (rb - rw) * ((throat - t) / throat) ** 1.7
        return rw + (rt - rw) * ((t - throat) / (1 - throat)) ** 1.6

    def mat(c):
        a = math.atan2(c.y, c.x)
        streak = 0.5 + 0.5 * math.sin(a * 23 + 1.3 * math.sin(a * 7))
        if c.z > h - 8 - 30 * streak * max(0, wave(a * 4, 0, 0, 5)):
            return "Char"     # soot and damp streaking down from the lip
        if c.z < 16 + 6 * wave(a * 6, 0, 0, 2):
            return "Rust" if streak > 0.85 else "Cooling"
        return "Cooling"
    zs = [10 + (h - 10) * i / 24 for i in range(25)]
    revolve(k, mat, [(r_at(z), z) for z in zs], seg=64)
    revolve(k, "Char", [(r_at(z) - 1.0, z) for z in reversed(zs)], seg=64)   # inside: black with damp
    k.ring("Concrete", rt - 0.5, 0.7, M((0, 0, h)), seg=64, tseg=4)
    for i in range(32):       # raking columns, round
        a = i / 32 * math.tau
        b = a + math.tau / 32
        top = (math.cos(a) * (r_at(10) - 0.5), math.sin(a) * (r_at(10) - 0.5), 10.2)
        for f in (b, a - math.tau / 32):
            k.tube("Cooling", [(math.cos(f) * (rb + 1.5), math.sin(f) * (rb + 1.5), 0), top], 0.55, seg=8)
    revolve(k, "Char", [(rb + 3, 0), (rb + 3, 1.5)], seg=64)
    revolve(k, "Char", [(rb + 2, 1.5), (rb + 2, 0.2)], seg=64)
    k.cyl("Char", rb + 2, 0.3, M((0, 0, 0.5)), seg=48)
    # a maintenance stair up the outside and a lamp on the lip
    for i in range(40):
        z = 1 + i * 0.6
        a = 1.2 + i * 0.012
        rr = rb + 1.8 - i * 0.05
        k.box("Steel", (0.8, 1.6, 0.1), M((math.cos(a) * rr, math.sin(a) * rr, z), (0, 0, math.degrees(a))))
    for a in (0.5, 2.6, 4.7):
        lamp(k, (math.cos(a) * (rt + 0.2), math.sin(a) * (rt + 0.2), h + 0.8), dead=a == 2.6)
    k.bill("G0", 16, 12, M((math.cos(-1.2) * (rb - 1.0), math.sin(-1.2) * (rb - 1.0), 22), (0, 0, math.degrees(-1.2) + 90)), nx=3, ny=2)
    return k


# ============================================================================ pylon
def pylon():
    k = Kit("Industry_Pylon", 4)
    h = 60

    def leg_at(sx, sy, z):
        w = 6.0 + (1.3 - 6.0) * (z / h)
        return (sx * w, sy * w, z)
    corners = [(1, 1), (1, -1), (-1, -1), (-1, 1)]

    def bar(a, b, w, mat="Lattice"):
        a, b = Vector(a), Vector(b)
        d = b - a
        q = d.to_track_quat("Z", "Y").to_euler()
        k.box(mat, (w, w, d.length), M(tuple((a + b) / 2), tuple(math.degrees(v) for v in q)))
    for sx, sy in corners:   # L-section legs: two flats
        bar(leg_at(sx, sy, 0), leg_at(sx, sy, h), 0.6)
    levels = [0, 6, 12, 18, 24, 30, 36, 42, 48, 54, h]
    for i in range(len(levels) - 1):
        z0, z1 = levels[i], levels[i + 1]
        for c in range(4):
            (ax, ay), (bx, by) = corners[c], corners[(c + 1) % 4]
            bar(leg_at(ax, ay, z0), leg_at(bx, by, z1), 0.22)
            bar(leg_at(bx, by, z0), leg_at(ax, ay, z1), 0.22)
            bar(leg_at(ax, ay, z1), leg_at(bx, by, z1), 0.28)
    for z, half in ((h * 0.7, 13), (h * 0.88, 10)):
        w = leg_at(1, 1, z)[0]
        for s in (-1, 1):
            bar((0, s * w, z), (0, s * half, z), 0.5)
            bar((0, s * w, z + 3), (0, s * half, z), 0.25)
            bar((w, s * w, z), (0, s * half, z), 0.25)
            bar((-w, s * w, z), (0, s * half, z), 0.25)
            # an insulator string of discs and a dead line hanging from it
            for d in range(8):
                k.cyl("Insulator", 0.45, 0.12, M((0, s * (half - 0.5), z - 0.5 - d * 0.42)), seg=10)
            k.cyl("Lattice", 0.06, 3.6, M((0, s * (half - 0.5), z - 1.8)), seg=4)
            end = (rnd := random.Random(int(z) + s)).uniform(-30, -18)
            k.tube("Rubber", [tuple(v) for v in sag((0, s * (half - 0.5), z - 3.8), (end, s * (half + 4), 0.2), 6, 10)], 0.09, seg=5)
    bar((0, 0, h), (0, 0, h + 6), 0.4)
    # climbing pegs, a danger plate, anti-climb spikes, concrete footings
    for z in range(3, int(h * 0.6), 1):
        k.cyl("Lattice", 0.05, 0.6, M(leg_at(1, -1, z), (0, 90, 45)), seg=4)
    k.box("SignWhite", (0.05, 0.9, 0.7), M((leg_at(1, -1, 4)[0] + 0.35, -0.0, 4), (0, 0, 0)))
    k.box("Red", (0.06, 0.6, 0.12), M((leg_at(1, -1, 4)[0] + 0.37, 0, 4.1)))
    for c in range(4):
        (ax, ay), (bx, by) = corners[c], corners[(c + 1) % 4]
        for t in range(7):
            p = Vector(leg_at(ax, ay, 9)).lerp(Vector(leg_at(bx, by, 9)), t / 6)
            k.cyl("Rust", 0.04, 1.2, M(tuple(p), (40 if c % 2 else -40, 0, 0)), seg=4)
    for sx, sy in corners:
        k.box("Concrete", (2.6, 2.6, 1.2), M((sx * 6, sy * 6, 0.6)), bevel=0.1, dent=0.04)
        k.box("Rust", (1.0, 1.0, 0.2), M((sx * 6, sy * 6, 1.25)))
    return k


# ============================================================================ blast furnace
def furnace():
    k = Kit("Industry_BlastFurnace", 5)
    h = 70
    soot = lambda base: (lambda c: "Char" if wave(c.x * 0.3, c.y * 0.3, c.z * 0.2, 6) > 0.5 else base)
    revolve(k, soot("SootBrick"), [(14, 0), (14, 6), (13.5, 11), (13, 12)], seg=32)
    k.cyl("Char", 13, 0.4, M((0, 0, 12)), seg=32)
    revolve(k, soot("Rust"), [(12, 12), (12.5, 22), (12.2, 30), (10.5, 46), (8.5, 51), (7, 54)], seg=32)
    for z in range(14, 52, 4):    # cooling staves and hoops
        rr = 12.6 if z < 30 else 12.2 - (z - 30) * 0.1
        k.ring("DarkMetal", rr, 0.18, M((0, 0, z)), seg=32, tseg=4)
    k.cyl("DarkMetal", 7, 1.0, M((0, 0, 54.5)), seg=24)
    revolve(k, "DarkMetal", [(6.5, 55), (5.5, 60), (4.5, 63)], seg=20)
    k.cyl("DarkMetal", 3.4, 6, M((0, 0, 66)), seg=16)
    k.cyl("Char", 2.6, 0.4, M((0, 0, 69)), seg=16)
    # bustle main and tuyeres
    pts = [(math.cos(i / 24 * math.tau) * 15.5, math.sin(i / 24 * math.tau) * 15.5, 20) for i in range(25)]
    k.tube("Rust", pts, 1.3, seg=12, cap=False)
    for i in range(12):
        a = i / 12 * math.tau
        k.tube("Rust", [(math.cos(a) * 15.5, math.sin(a) * 15.5, 19), (math.cos(a) * 14.6, math.sin(a) * 14.6, 15), (math.cos(a) * 13.2, math.sin(a) * 13.2, 13)], 0.45, seg=8)
        k.ball("Ember", 0.35, M((math.cos(a) * 13.15, math.sin(a) * 13.15, 13)), subd=1)
    # uptakes and downcomers to the dust catcher
    for j in range(3):
        a = j / 3 * math.tau + 0.4
        flange(k, (math.cos(a) * 3, math.sin(a) * 3, 64), (math.cos(a) * 9, math.sin(a) * 9, 73), 1.5, every=4)
        flange(k, (math.cos(a) * 9, math.sin(a) * 9, 73), (math.cos(a) * 26, math.sin(a) * 26, 30), 1.7, every=8)
    k.cyl("Rust", 5, 16, M((-30, 8, 22)), seg=20)
    k.cyl("Rust", 5, 4, M((-30, 8, 12)), seg=20, r2=1.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("DarkMetal", (0.7, 0.7, 14), M((-30 + sx * 3.8, 8 + sy * 3.8, 7)))
    flange(k, (-25, 8, 28), (-13, 4, 28), 1.6)
    # three hot-blast stoves with domes, the hot main to the bustle
    for j in range(3):
        x = 30 + j * 11
        k.cyl("SootBrick", 5, 36, M((x, -18, 18)), seg=24, dent=0.03)
        k.ball("DarkMetal", 5, M((x, -18, 36), (0, 0, 0), (1, 1, 0.7)), subd=3)
        for z in range(4, 36, 6):
            k.ring("DarkMetal", 5.08, 0.15, M((x, -18, z)), seg=24, tseg=4)
        flange(k, (x, -12.8, 14), (x, -9, 14), 1.0, every=99)
    flange(k, (30, -9, 14), (52, -9, 14), 1.1)
    flange(k, (30, -9, 14), (15, -9, 20), 1.1)
    # cast house with a sawtooth roof, the taphole glow, runners in the floor
    k.box("DarkMetal", (26, 18, 10), M((0, -24, 5)), bevel=0.1)
    for i in range(5):
        k.prism("Steel", [(-2.6, 0), (2.6, 0), (2.6, 0.3), (-2.6, 2.4)], 18.4, M((-10.4 + i * 5.2, -24, 10)))
    k.box("Char", (6, 0.4, 5), M((0, -15, 2.5)))
    k.box("Ember", (4, 1, 3), M((0, -13.6, 3)))
    k.box("Ember", (1.2, 10, 0.3), M((0, -19, 0.25)))
    # walkways round the shaft with railings and a stair tower
    for z in (24, 40):
        rr = 13.8 if z == 24 else 12.6
        k.ring("Steel", rr + 1.2, 1.2, M((0, 0, z), (0, 0, 0), (1, 1, 0.12)), seg=32, tseg=4)
        rail_ring(k, rr + 2.4, z + 0.15, posts=24)
    for i in range(48):
        z = i * 0.83
        a = i / 12 * math.tau
        k.box("Steel", (1.8, 0.8, 0.1), M((22 + math.cos(a) * 1.6, 14 + math.sin(a) * 1.6, z), (0, 0, math.degrees(a))))
    k.cyl("Steel", 0.4, 40, M((22, 14, 20)), seg=8)
    k.bill("G2", 12, 6, M((0, -33.05, 4.5)), nx=3, ny=2)
    return k


# ============================================================================ junk pile
def junk(seed):
    k = Kit("Industry_JunkPile", seed)
    g = random.Random(seed)
    # the mound: a lumpy loft of rings, rust with darker patches
    secs = []
    for i in range(14):
        t = i / 13
        rr = 25 * (1 - t ** 1.6) + 0.01
        z = 9.5 * math.sin(t * math.pi / 2) ** 0.8
        ring = []
        for j in range(40):
            a = j / 40 * math.tau
            bump = 1 + 0.18 * wave(math.cos(a) * 4, math.sin(a) * 4, t * 6, seed) if i < 13 else 1
            ring.append((rr * math.cos(a) * bump, rr * 0.9 * math.sin(a) * bump, z + (g.uniform(-0.5, 0.5) if 0 < i < 13 else 0)))
        secs.append(ring)
    k.loft(lambda c: "Char" if wave(c.x * 0.4, c.y * 0.4, c.z, seed + 1) > 0.45 else "Rust", secs, closed=True, cap=True)

    def on(r):
        a = g.uniform(0, math.tau)
        rr = g.uniform(0, r)
        z = 9.5 * (1 - (rr / 25) ** 2) ** 0.8
        return a, rr, math.cos(a) * rr, math.sin(a) * rr * 0.9, z
    for i in range(7):    # car shells: lofted bodies, crushed flat or on their sides
        a, rr, x, y, z = on(21)
        L, W = g.uniform(8.5, 10), g.uniform(3.8, 4.4)
        prof = [(-L / 2, 0.3), (-L / 2, 1.4), (-L * 0.3, 1.6), (-L * 0.15, 2.6), (L * 0.2, 2.7), (L * 0.35, 1.7), (L / 2, 1.4), (L / 2, 0.3)]
        mats = ["Paint", "CarBlue", "CarGrey", "CarCream", "Primer"]
        crush = g.uniform(0.45, 1.0)
        k.prism(g.choice(mats), [(px, pz * crush) for px, pz in prof], W,
                M((x, y, z - 0.6), (g.uniform(-30, 30), g.uniform(-25, 25), g.uniform(0, 360))))
    for i in range(10):   # beams
        a, rr, x, y, z = on(22)
        k.box("Rust", (0.7, 0.7, g.uniform(8, 16)), M((x, y, z), (g.uniform(40, 80), 0, g.uniform(0, 360))), bevel=0.05)
    for i in range(14):   # drums
        a, rr, x, y, z = on(23)
        k.cyl(g.choice(["Steel", "Paint", "CarBlue", "Rust"]), 1.3, 3.2, M((x, y, z), (g.uniform(-80, 80), g.uniform(-40, 40), 0)), seg=14, dent=0.04)
    for i in range(18):   # tyres
        a, rr, x, y, z = on(24)
        k.ring("Tyre", 0.95, 0.35, M((x, y, z + 0.2), (g.uniform(-60, 60), g.uniform(-60, 60), 0)), seg=18, tseg=6)
    for i in range(6):    # dead appliances
        a, rr, x, y, z = on(20)
        k.box("White", (2.2, 2.0, g.uniform(2.5, 5)), M((x, y, z), (g.uniform(-40, 40), g.uniform(-40, 40), g.uniform(0, 360))), bevel=0.15, dent=0.08)
    for i in range(12):   # sheet metal and pipe ends
        a, rr, x, y, z = on(23)
        k.box("Steel", (g.uniform(3, 6), g.uniform(2, 4), 0.1), M((x, y, z + 0.3), (g.uniform(-50, 50), g.uniform(-50, 50), g.uniform(0, 360))), dent=0.15)
        a, rr, x, y, z = on(23)
        k.cyl("Rust", 0.5, g.uniform(4, 9), M((x, y, z), (g.uniform(30, 80), 0, g.uniform(0, 360))), seg=10, cap=False)
    return k


# ============================================================================ the giant tree
def giant(seed):
    """Older than the city. Trunk with buttress roots (collides), roots and branches (pass through), canopy, moss."""
    k = Kit("Industry_GiantTree", seed)
    g = random.Random(seed)
    # trunk: rings with buttress lobes at the foot fading up, a lean and a twist
    secs = []
    for i in range(30):
        t = i / 29
        z = t * 80
        r = 10 * (1 - t) ** 0.55 + 2.6 * t
        lean = (math.sin(t * 2.2) * 3, math.sin(t * 1.4 + 1) * 2)
        ring = []
        for j in range(36):
            a = j / 36 * math.tau
            lobe = 1 + (0.45 * max(0, 1 - t * 4)) * max(0, math.cos(a * 5 + t * 3)) ** 2
            bark = 1 + 0.06 * math.sin(a * 17 + z * 0.4)
            ring.append((lean[0] + math.cos(a) * r * lobe * bark, lean[1] + math.sin(a) * r * lobe * bark, z))
        secs.append(ring)
    k.loft(lambda c: "Moss" if c.z < 6 and wave(c.x, c.y, 0, seed) > 0.1 else "Bark", secs, closed=True, cap=True)
    # roots snaking out over the ground
    for j in range(9):
        a = j / 9 * math.tau + g.uniform(-0.2, 0.2)
        L = g.uniform(24, 36)
        pts, radii = [], []
        for s in range(9):
            t = s / 8
            rr = 6 + t * L
            aa = a + math.sin(t * 3 + j) * 0.12
            pts.append((math.cos(aa) * rr, math.sin(aa) * rr, 6 * (1 - t) ** 2 - 0.4 * t))
            radii.append(3.0 * (1 - t) + 0.4)
        sweep(k, "RootBark", pts, radii, seg=9)
    # limbs with forks, each ending in a crown lump
    for j in range(7):
        a = j / 7 * math.tau + g.uniform(-0.3, 0.3)
        z = g.uniform(42, 70)
        L = g.uniform(22, 32)
        mid = (math.cos(a) * L * 0.5, math.sin(a) * L * 0.5, z + g.uniform(4, 8))
        end = (math.cos(a) * L, math.sin(a) * L, z + g.uniform(8, 16))
        sweep(k, "RootBark", [(1.5, 0, z), mid, end], [2.4, 1.6, 0.6], seg=8)
        fa = a + g.uniform(0.4, 0.8)
        fend = (mid[0] + math.cos(fa) * 10, mid[1] + math.sin(fa) * 10, mid[2] + 6)
        sweep(k, "RootBark", [mid, fend], [1.2, 0.4], seg=6)
        k.ball("Canopy", g.uniform(13, 18), M(end, (0, 0, 0), (1, 1, 0.65)), subd=3, lump=1.6, seed=j)
        k.ball("Canopy", g.uniform(7, 10), M(fend, (0, 0, 0), (1, 1, 0.65)), subd=2, lump=1.0, seed=j + 20)
        for m in range(3):    # moss hanging from the limb
            p = Vector((1.5, 0, z)).lerp(Vector(end), 0.3 + m * 0.2)
            k.cyl("Moss", 0.35, g.uniform(3, 7), M((p.x, p.y, p.z - 3)), seg=6, r2=0.05)
    k.ball("Canopy", 24, M((3, 0, 86), (0, 0, 0), (1, 1, 0.6)), subd=3, lump=2.0, seed=40)
    k.ball("Canopy", 18, M((-8, 6, 78), (0, 0, 0), (1, 1, 0.6)), subd=3, lump=1.6, seed=41)
    k.ball("Moss", 13, M((0, 0, 0.6), (0, 0, 0), (1.4, 1.4, 0.15)), subd=3, lump=0.6, seed=42)
    return k


BUILDS = [("Smokestack", smokestack), ("Tank", tank), ("CoolingTower", cooling), ("Pylon", pylon),
          ("BlastFurnace", furnace), ("JunkPile", lambda: junk(5)), ("GiantTree", lambda: giant(12))]
for name, fn in BUILDS:
    if WANT and name not in WANT:
        continue
    reset()
    k = fn()
    # four specks so the bounding box stays centred on the origin (ModelAssets.Spawn pivots at its bottom centre)
    ax = max(abs(v.co.x) for lst in k.parts.values() for bm, _ in lst for v in bm.verts)
    ay = max(abs(v.co.y) for lst in k.parts.values() for bm, _ in lst for v in bm.verts)
    for x, y in ((ax, 0), (-ax, 0), (0, ay), (0, -ay)):
        k.box("DarkMetal", (0.05, 0.05, 0.05), M((x - 0.025 * (1 if x > 0 else -1 if x < 0 else 0), y - 0.025 * (1 if y > 0 else -1 if y < 0 else 0), 0.025)))
    k.export()
print("INDUSTRY DONE")
