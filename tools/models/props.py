# The street props of the Conduit city (v2, 2026-12-10: the detail pass, "lean ruined"). Each prop comes in several
# conditions; rematerialization picks one at random (Assets.PickProp), so a corner never comes back quite the same.
# Even the best condition is old: dented, rusted, posted over. Cars are a mix: mostly everyday sedans, a van and a
# taxi, with one newer wedge-shaped coupe (no makers' marks anywhere).
# Run: blender -b --python tools/models/props.py [-- Name ...]  -> out/<Prop>_<Cond>.fbx
# The v1 file (simple boxes) is in git history before this date.
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from lib import reset, OUT
from kitlib import Kit, M, sag

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def noise3(p, seed=0, scale=1.0):
    """Cheap smooth value noise in [0, 1] (rust patches, soot)."""
    x, y, z = p.x * scale + seed * 17.1, p.y * scale + seed * 3.7, p.z * scale
    return 0.5 + 0.25 * (math.sin(x * 1.7 + math.sin(y * 2.3)) * math.cos(y * 1.3 + z * 0.9) + math.sin(z * 2.1 + x * 0.7) * math.cos(x * 1.1 - y * 0.5))


def smooth(xs, ys, t):
    """Piecewise smoothstep through (xs, ys)."""
    if t <= xs[0]:
        return ys[0]
    for i in range(len(xs) - 1):
        if t <= xs[i + 1]:
            u = (t - xs[i]) / (xs[i + 1] - xs[i])
            u = u * u * (3 - 2 * u)
            return ys[i] + (ys[i + 1] - ys[i]) * u
    return ys[-1]


# ============================================================================ cars
CARS = {
    # length stations (y), belt/hood line, roof line, body width, roof width
    "Sedan": dict(L=12.0, ys=[-6, -5.2, -3.8, -2.2, -0.7, 1.7, 3.4, 5.2, 6], zb=[1.9, 2.45, 2.65, 2.8, 2.85, 2.85, 2.85, 2.6, 2.25],
                  zr=[1.9, 2.45, 2.65, 2.8, 4.15, 4.2, 2.9, 2.6, 2.25], W=5.6, Wr=4.4, z0=0.95, wheels=(-3.9, 3.9), R=1.05),
    "Van": dict(L=13.0, ys=[-6.5, -6.0, -4.9, -3.6, -2.4, 5.8, 6.5], zb=[2.1, 2.9, 3.4, 3.6, 3.6, 3.6, 3.3],
                zr=[2.1, 2.9, 3.4, 5.6, 6.3, 6.3, 6.0], W=5.8, Wr=5.5, z0=1.0, wheels=(-4.2, 4.2), R=1.1),
    "Coupe": dict(L=12.4, ys=[-6.2, -5.4, -3.0, -1.6, 0.0, 1.8, 3.6, 6.2], zb=[1.5, 1.9, 2.3, 2.45, 2.5, 2.55, 2.6, 2.55],
                  zr=[1.5, 1.9, 2.3, 2.45, 3.6, 3.55, 2.65, 2.55], W=6.0, Wr=4.0, z0=0.75, wheels=(-3.8, 4.0), R=1.05),
}


CAR_SCALE = (1.08, 1.28, 1.28)   # x across, y along, z up (applied to the finished car in car())


def car_body(k, spec, paint, glass, rust_amt, seed, holes=0.0, boxy=False):
    ys, L, W, Wr, z0, R = spec["ys"], spec["L"], spec["W"], spec["Wr"], spec["z0"], spec["R"]
    zb = lambda y: smooth(ys, spec["zb"], y)
    zr = lambda y: smooth(ys, spec["zr"], y)
    sections = []
    n = 40
    for i in range(n + 1):
        y = -L / 2 + L * i / n
        end = min(1.0, (L / 2 - abs(y)) / 0.9)
        w = W * (0.9 + 0.1 * end) if not boxy else W * (0.97 + 0.03 * end)
        wr = min(Wr, w - 0.3)
        b, r = zb(y), max(zb(y), zr(y))
        arch = 0.0
        for yw in spec["wheels"]:
            d = abs(y - yw)
            if d < R * 1.3:
                arch = max(arch, math.sqrt((R * 1.3) ** 2 - d * d))
        side_low = max(z0 + 0.35, R + arch * 0.95) if arch else z0 + 0.35
        inset = 0.95 if arch else 0.3
        hw = w / 2
        sec = [(-hw + inset, z0), (-hw, side_low), (-hw - 0.05, (side_low + b) / 2), (-hw, b - 0.12), (-hw + 0.12, b),
               (-wr / 2, r), (wr / 2, r), (hw - 0.12, b), (hw, b - 0.12), (hw + 0.05, (side_low + b) / 2), (hw, side_low), (hw - inset, z0)]
        sections.append([(x, y, z) for x, z in sec])

    g = random.Random(seed)

    def mat_of(c):
        y, z = c.y, c.z
        b, r = zb(y), zr(y)
        if r > b + 0.3 and b + 0.12 < z < r - 0.08:
            pillar = abs(y - 0.45) < 0.25 if not boxy else False
            front_pillar = False
            if not pillar and not front_pillar:
                if holes and g.random() < holes:
                    return None
                return glass
        # rust creeps up from the sills and wheel arches, never as patches in the middle of a panel
        if z < spec["z0"] + 0.35 + rust_amt * 1.6 * noise3(c, seed, 0.6):
            return "Rust"
        return paint

    k.loft(mat_of, sections)
    return zb, zr


def car_details(k, spec, paint, cond, seed, zb, wheels_off=(), flat=(), rims_only=False, interior=True):
    L, W, R, z0 = spec["L"], spec["W"], spec["R"], spec["z0"]
    g = random.Random(seed)
    hw = W / 2
    # wheels: tyre torus, steel rim, hub
    for idx, yw in enumerate(spec["wheels"]):
        for sx in (-1, 1):
            key = (idx, sx)
            if key in wheels_off:
                continue
            x = sx * (hw - 0.55)
            sink = 0.28 if key in flat else 0.0
            zc = R - sink
            rot = (0, 90, 0)
            if not rims_only:
                k.ring("Tyre", R - 0.3, 0.3, M((x, yw, zc), rot, (1, 1 if key not in flat else 0.82, 1.15)), seg=20, tseg=8)
            zr_ = zc if not rims_only else R - 0.32
            k.cyl("DarkMetal" if not rims_only else "Rust", 0.5 if not rims_only else R - 0.32, 0.46, M((x - sx * 0.04, yw, zr_), rot), seg=16)
            k.ring("Rust", 0.36, 0.05, M((x + sx * 0.2, yw, zr_), rot), seg=14, tseg=4)
            k.cyl("Steel", 0.14, 0.56, M((x - sx * 0.04, yw, zr_), rot), seg=8)
    # bumpers
    for sy in (-1, 1):
        y = sy * (L / 2 - 0.05)
        k.box("Rubber" if paint != "Burnt" else "Burnt", (W * 0.9, 0.45, 0.5), M((0, y, z0 + 0.55), (0, 0, 0)), bevel=0.12, segs=2)
        k.box("Plaster", (1.4, 0.06, 0.45), M((0, y + sy * 0.24, z0 + 0.6)), bevel=0.02)  # plate (blank: worn off)
        for sx in (-1, 1):
            if sy < 0:
                k.box("LensDead" if cond != "B" else "Burnt", (1.0, 0.12, 0.42), M((sx * (hw - 0.85), y + 0.02, zb(y) - 0.38)), bevel=0.05)
            else:
                k.box("Red" if cond != "B" else "Burnt", (1.1, 0.12, 0.38), M((sx * (hw - 0.8), y - 0.02, zb(y) - 0.4)), bevel=0.05)
    # grille
    k.box("DarkMetal", (W * 0.45, 0.1, 0.4), M((0, -L / 2 + 0.06, zb(-L / 2) - 0.42)), bevel=0.04)
    # door seams and handles (both sides)
    for sx in (-1, 1):
        x = sx * (hw + 0.035)
        for ys in (-2.0, 0.45, 2.6):
            k.box("DarkMetal", (0.04, 0.05, (zb(ys) - z0 - 0.9)), M((x, ys, z0 + 0.6 + (zb(ys) - z0 - 0.9) / 2)))
        for yh in (-0.4, 1.9):
            k.box("Chrome", (0.08, 0.5, 0.12), M((x + sx * 0.03, yh, zb(yh) - 0.45)), bevel=0.03)
        # mirror
        if g.random() < 0.7:
            k.box("DarkMetal", (0.5, 0.25, 0.32), M((sx * (hw + 0.25), -2.0, zb(-2.0) + 0.25), (0, 0, sx * 12)), bevel=0.06)
    if interior:
        k.box("DarkMetal", (W - 1.2, L * 0.45, 0.25), M((0, 0.3, z0 + 0.3)))
        for ys in (-0.9, 1.9):
            for sx in (-1, 1):
                k.box("Canvas", (1.5, 1.1, 0.5), M((sx * 1.05, ys, z0 + 0.8)), bevel=0.15, segs=2)
                k.box("Canvas", (1.5, 0.35, 1.5), M((sx * 1.05, ys + 0.6, z0 + 1.6), (-12, 0, 0)), bevel=0.15, segs=2)
        k.ring("Rubber", 0.42, 0.05, M((-1.05, -1.7, z0 + 1.75), (70, 0, 0)), seg=14, tseg=5)
        k.box("DarkMetal", (W - 1.0, 0.9, 0.6), M((0, -2.2, zb(-2.2) - 0.35)), bevel=0.1)


def car(cond):
    reset()
    seed = {"A": 3, "B": 5, "C": 7, "D": 11, "E": 13, "F": 17}[cond]
    k = Kit(f"CarWreck_{cond}", seed)
    if cond == "A":       # an old sedan, rusting where it stopped, windows filthy, two flat tyres
        spec = CARS["Sedan"]; zb, zr = car_body(k, spec, "CarBlue", "GlassDark", 0.32, seed)
        car_details(k, spec, "CarBlue", cond, seed, zb, flat={(0, -1), (1, 1)})
    elif cond == "B":     # burnt out: no glass, no tyres, sat on its rims
        spec = dict(CARS["Sedan"]); zb, zr = car_body(k, spec, "Burnt", "GlassDark", 0.55, seed, holes=1.0)
        car_details(k, spec, "Burnt", cond, seed, zb, rims_only=True)
        k.warp(lambda v: Vector((v.x, v.y, v.z - 0.3 * min(1.0, v.z / 0.9))) if v.z > 0.0 else v)   # settled on the rims
    elif cond == "C":     # rolled onto its roof and crushed
        spec = CARS["Sedan"]; zb, zr = car_body(k, spec, "CarGrey", "GlassDark", 0.45, seed, holes=0.7)
        car_details(k, spec, "CarGrey", cond, seed, zb, wheels_off={(1, -1)})
        def crush(v):
            # roof pushed down toward the belt line, then the whole car turned over
            r = zr(v.y)
            b = zb(v.y)
            if v.z > b and r > b + 0.3:
                v.z = b + (v.z - b) * 0.45
            v.x += 0.15 * math.sin(v.y * 0.7)
            return Vector((-v.x, v.y, 4.3 - v.z))
        k.warp(crush)
    elif cond == "D":     # a panel van, side door gone, rust along the sills
        spec = CARS["Van"]; zb, zr = car_body(k, spec, "CarCream", "GlassDark", 0.4, seed, boxy=True)
        car_details(k, spec, "CarCream", cond, seed, zb, flat={(1, 1)})
        k.box("DarkMetal", (0.08, 3.2, 3.6), M((spec["W"] / 2 + 0.02, 0.6, 3.0)))   # the dark door opening
        k.box("Steel", (4.6, 8.4, 0.15), M((0, 1.3, 6.4)), bevel=0.05)              # roof rack
        for y in (-2.0, 0.6, 3.2, 5.4):
            k.box("Steel", (4.8, 0.12, 0.25), M((0, y, 6.55)))
    elif cond == "E":     # a taxi with the windscreen stoved in
        spec = CARS["Sedan"]; zb, zr = car_body(k, spec, "Yellow", "GlassDark", 0.28, seed, holes=0.25)
        car_details(k, spec, "Yellow", cond, seed, zb, flat={(0, 1)})
        k.box("Yellow", (1.8, 0.7, 0.55), M((0, 0.5, 4.5)), bevel=0.12, segs=2)
        k.box("SignWhite", (1.6, 0.74, 0.3), M((0, 0.5, 4.5)))
        for sx in (-1, 1):   # chequer band (dark squares along the doors)
            for i in range(10):
                if i % 2 == 0:
                    k.box("DarkMetal", (0.04, 0.45, 0.22), M((sx * (spec["W"] / 2 + 0.06), -2.6 + i * 0.5, 2.25)))
    elif cond == "F":     # a newer wedge coupe: covered wheels, a dead light bar, still a wreck
        spec = CARS["Coupe"]; zb, zr = car_body(k, spec, "CarGrey", "GlassDark", 0.22, seed, holes=0.15)
        car_details(k, spec, "CarGrey", cond, seed, zb, flat={(1, -1)})
        k.box("DarkMetal", (5.2, 0.12, 0.14), M((0, -6.15, 1.95)))                  # light bar (dead)
        k.box("DarkMetal", (5.0, 0.12, 0.14), M((0, 6.15, 2.25)))
        for sx in (-1, 1):
            for yw in spec["wheels"]:
                k.box("CarGrey", (0.12, 2.4, 1.0), M((sx * (spec["W"] / 2 - 0.02), yw, 1.15)), bevel=0.08)  # skirts
            k.box("DarkMetal", (0.06, 6.5, 0.1), M((sx * (spec["W"] / 2 + 0.05), 0.2, 2.0)))
    # glass bits on the road for the broken ones
    g = random.Random(seed)
    if cond in ("B", "C", "E"):
        for i in range(10):
            k.box("GlassDark", (g.uniform(0.15, 0.4), g.uniform(0.15, 0.4), 0.03), M((g.uniform(-4, 4), g.uniform(-7, 7), 0.02), (0, 0, g.uniform(0, 90))))
    # real size (Andy, 2026-12-11: "The cars are also way too small in proportion. You couldnt get inside those"): the
    # bodies were drawn about 3/4 size against the 5.9-stud Conduit. Length and height grow together (so the wheels stay
    # round), the width a little less: a sedan is now 15.4 x 6.0 x 5.4 studs, 4.7 x 1.8 x 1.6 m at 3.3 studs a metre.
    sx, sy, sz = CAR_SCALE
    k.warp(lambda v: Vector((v.x * sx, v.y * sy, v.z * sz)))
    k.export()


# ============================================================================ crate
def crate(cond):
    """A military-style supply crate: planked sides, corner irons, rope handles, a stencil. A: closed, old. B: lid
    prised half off, straw spilling. C: smashed open, planks on the ground."""
    reset()
    k = Kit(f"Crate_{cond}", {"A": 2, "B": 4, "C": 6}[cond])
    g = k.rng
    s = 3.0
    wood = "OldWood"
    for face in range(4):
        a = math.radians(face * 90)
        nx, ny = math.sin(a), -math.cos(a)
        for i in range(4):
            if cond == "C" and face == 1 and i > 0:
                continue
            z = 0.36 + i * 0.7
            k.box(wood, (s - 0.24, 0.12, 0.64), M((nx * (s / 2 - 0.06), ny * (s / 2 - 0.06), z), (0, 0, face * 90)), bevel=0.025, dent=0.012)
        # cross brace
        k.box("Wood", (0.25, 0.08, 3.4), M((nx * (s / 2 + 0.02), ny * (s / 2 + 0.02), 1.5), (0, -40 if face % 2 else 40, face * 90)), bevel=0.02)
    # corner posts and irons
    for cx in (-1, 1):
        for cy in (-1, 1):
            k.box("Wood", (0.3, 0.3, 2.95), M((cx * (s / 2 - 0.14), cy * (s / 2 - 0.14), 1.5)), bevel=0.03)
            for z in (0.15, 2.85):
                k.box("Rust", (0.42, 0.42, 0.22), M((cx * (s / 2 - 0.14), cy * (s / 2 - 0.14), z)), bevel=0.02)
    # bottom
    k.box("OldWood", (s - 0.1, s - 0.1, 0.12), M((0, 0, 0.06)))
    # rope handles
    for sx in (-1, 1):
        k.tube("Canvas", [(sx * (s / 2 + 0.05), -0.5, 2.1), (sx * (s / 2 + 0.25), -0.35, 1.85), (sx * (s / 2 + 0.25), 0.35, 1.85), (sx * (s / 2 + 0.05), 0.5, 2.1)], 0.05, seg=6)
    # stencil: LINE 9 freight banner cell on one face
    k.bill("S6", 2.2, 0.55, M((0, -(s / 2 + 0.01), 1.55)), wave=0.0, nx=2, ny=1)
    # lid
    if cond == "A":
        for i in range(4):
            k.box(wood, (s, 0.7, 0.12), M((0, -1.05 + i * 0.7, 3.02)), bevel=0.02, dent=0.01)
    elif cond == "B":
        for i in range(4):
            k.box(wood, (s, 0.7, 0.12), M((0.5, -1.05 + i * 0.7, 3.25 + i * 0.12), (12, -8, 6)), bevel=0.02, dent=0.012)
        k.ball("Canvas", 1.3, M((0, 0, 2.7), (0, 0, 0), (1, 1, 0.35)), subd=2, lump=0.15, seed=4)   # packing straw
    else:
        for i in range(7):
            k.box(wood, (g.uniform(1.4, 3.0), 0.66, 0.12), M((g.uniform(-3, 3), g.uniform(-3, 3), 0.07 + i * 0.02), (0, g.uniform(-5, 5), g.uniform(0, 180))), bevel=0.02, dent=0.015)
        k.ball("Canvas", 1.0, M((1.0, -2.2, 0.2), (0, 0, 0), (1.3, 1, 0.25)), subd=2, lump=0.2, seed=6)
    k.export()


# ============================================================================ barrel
def barrel(cond):
    """A 55-gallon drum: rolling hoops, chimes, a bung, a hazard label half peeled. A: dented and rusting. B: kicked
    over, leaking. C: burst open on its side, lid off."""
    reset()
    k = Kit(f"Barrel_{cond}", {"A": 21, "B": 22, "C": 23}[cond])
    paint = ["Paint", "CarBlue", "Hazard"][{"A": 0, "B": 1, "C": 0}[cond]]
    r, h = 1.15, 3.5
    def mat_of(c):
        # rust from the foot up and under the top chime, ragged at the edge
        edge = 0.45 + (0.5 if cond != "A" else 0.2) * noise3(c, 3, 1.4)
        return "Rust" if c.z < edge or c.z > h - 0.25 * noise3(c, 5, 2.0) else paint
    rings = []
    seg = 32
    for i in range(29):
        z = h * i / 28
        bulge = 1 + 0.03 * math.sin(math.pi * z / h)
        for hz in (0.33, 0.67):
            if abs(z / h - hz) < 0.04:
                bulge += 0.045   # rolling hoops pressed into the wall
        rr = r * bulge
        ring = []
        for j in range(seg):
            a = j / seg * math.tau
            dent = 0.0
            if cond != "A" or j in (3, 4, 5):
                dent = 0.12 * max(0, math.cos(a - 1.0)) * max(0, math.sin(math.pi * z / h)) * (1.6 if cond == "C" else 1)
            ring.append((math.cos(a) * (rr - dent), math.sin(a) * (rr - dent), z))
        rings.append(ring)
    k.loft(mat_of, rings, closed=True, cap=(cond != "C"))
    for z in (0.04, h - 0.04):
        k.ring("Rust" if cond != "A" else "Steel", r + 0.02, 0.06, M((0, 0, z)), seg=28, tseg=5)   # chimes
    k.cyl("DarkMetal", 0.16, 0.1, M((0.55, 0.2, h + 0.03)), seg=8)
    k.cyl("DarkMetal", 0.1, 0.1, M((-0.55, -0.3, h + 0.03)), seg=8)
    k.bill("P8", 0.9, 1.3, M((0, -r - 0.03, 1.8)), curl=0.25, nx=3, ny=4, seed=2)   # the Line 9 label, curling
    if cond in ("B", "C"):   # on its side
        k.warp(lambda v: Vector((v.x, v.z - h / 2, v.y + r)))
    if cond == "C":
        k.cyl("Rust", r, 0.08, M((2.1, 0.8, 0.04), (0, 0, 0)), seg=24)   # the lid
        for i in range(4):
            k.box("Rust", (0.9, 0.4, 0.05), M((k.rng.uniform(-2.5, 2.5), k.rng.uniform(-2.5, 2.5), 0.03), (0, 0, k.rng.uniform(0, 180))), dent=0.04)
    if cond == "B":
        k.cyl("Burnt", 1.3, 0.015, M((0.8, -2.4, 0.008)), seg=18)   # leak stain
    k.export()


# ============================================================================ street sign
def sign(cond):
    """A signpost: square steel post, two district plates (enamel, chipped), a stuck-on poster, a sticker crust.
    A: leaning a little. B: bent at knee height. C: folded over, a plate hanging by one bolt."""
    reset()
    k = Kit(f"StreetSign_{cond}", {"A": 31, "B": 32, "C": 33}[cond])
    cells = {"A": ("R0", "R2"), "B": ("R1", "R3"), "C": ("R3", "R0")}[cond]
    k.box("Steel", (0.22, 0.22, 8.4), M((0, 0, 4.2)), bevel=0.03)
    for z in (0.5, 2.0, 3.2):
        k.box("Rust", (0.24, 0.24, 0.5), M((0, 0, z)))
    k.box("Concrete", (0.9, 0.9, 0.25), M((0, 0, 0.12)), bevel=0.06, dent=0.02)
    for i, (cell, z, yaw) in enumerate([(cells[0], 7.6, 0), (cells[1], 6.3, 90 if cond != "A" else 180)]):
        m = M((0, 0, z), (0, 0, yaw))
        k.box("SignGreen", (3.3, 0.1, 1.7), m @ M((1.6, 0.08, 0)), bevel=0.03)
        k.bill(cell, 3.2, 1.6, m @ M((1.6, 0.02, 0)), nx=1, ny=1)
        k.bill(cell, 3.2, 1.6, m @ M((1.6, 0.14, 0), (0, 0, 180)), nx=1, ny=1)
        for zz in (-0.45, 0.45):
            k.box("Steel", (0.35, 0.3, 0.12), m @ M((0.05, 0.08, zz)))
    k.bill(["P0", "P5", "P9"][ord(cond) - 65], 0.9, 1.3, M((0, -0.12, 4.4)), curl=0.15, wave=0.02, nx=3, ny=4, seed=5)
    k.bill("P7", 0.6, 0.85, M((0.12, 0, 3.7), (0, 0, 90)), curl=0.1, nx=2, ny=3, seed=6)
    if cond == "A":
        k.warp(lambda v: Vector((v.x + v.z * 0.025, v.y, v.z)))
    elif cond == "B":
        def bend(v):
            if v.z > 2.4:
                a = math.radians(24)
                dz = v.z - 2.4
                return Vector((v.x, v.y + math.sin(a) * dz, 2.4 + math.cos(a) * dz))
            return v
        k.warp(bend)
    else:
        def fold(v):
            if v.z > 1.6:
                a = math.radians(105)
                dz = v.z - 1.6
                return Vector((v.x, v.y + math.sin(a) * dz + v.y * 0, 1.6 + math.cos(a) * dz + 0.25))
            return v
        k.warp(fold)
    k.export()


# ============================================================================ fence panel
def fence(cond):
    """A builder's chain-link panel in a pipe frame on concrete feet, barbed wire on top, posters zip-tied to the
    mesh. A: standing, sagging. B: torn, one foot gone. C: flattened."""
    reset()
    k = Kit(f"FencePanel_{cond}", {"A": 41, "B": 42, "C": 43}[cond])
    W, H = 6.4, 5.2
    for x in (-W / 2, W / 2):
        k.cyl("Steel", 0.11, H, M((x, 0, H / 2 + 0.25)), seg=10)
        if not (cond == "B" and x > 0):
            k.box("Concrete", (0.9, 1.6, 0.45), M((x, 0, 0.22)), bevel=0.08, dent=0.02)
    for z in (0.35, H + 0.2):
        k.cyl("Steel", 0.08, W, M((0, 0, z), (0, 90, 0)), seg=8)
    k.cyl("Steel", 0.06, W, M((0, 0, H * 0.55), (0, 90, 0)), seg=8)
    # the mesh: Chainlink material is see-through diamond plate in game
    sagd = 0.25 if cond == "A" else 0.5
    k.loft("Chainlink", [[(x, -0.0 + sagd * math.sin(math.pi * (z - 0.4) / (H - 0.2)) * (1 - abs(x) / (W / 2)), z) for x in (-W / 2 + 0.1, -W / 4, 0, W / 4, W / 2 - 0.1)] for z in (0.4, H * 0.3, H * 0.6, H + 0.15)], cap=False)
    # barbed wire on angled arms
    for x in (-W / 2, W / 2):
        k.cyl("Steel", 0.04, 1.0, M((x, -0.25, H + 0.6), (35, 0, 0)), seg=6)
    for dz, dy in ((0.45, -0.25), (0.75, -0.48)):
        pts = []
        for i in range(41):
            t = i / 40
            pts.append((-W / 2 + W * t, dy + 0.04 * math.sin(t * 90), H + 0.2 + dz + 0.04 * math.cos(t * 90)))
        k.tube("Steel", pts, 0.02, seg=4)
        for i in range(0, 40, 3):
            p = Vector(pts[i])
            k.box("Steel", (0.02, 0.16, 0.02), M(p, (0, 0, 45)))
    k.bill("P2", 1.2, 1.7, M((-1.2, -0.12, 2.6)), wave=0.04, nx=3, ny=4, seed=1)
    k.bill("P4", 1.2, 1.7, M((0.2, -0.12, 2.4), (0, 4, 0)), wave=0.05, curl=0.2, nx=3, ny=4, seed=2)
    if cond == "B":
        k.warp(lambda v: Vector((v.x, v.y + max(0, v.x) * max(0, v.z) * 0.08, v.z - max(0, v.x) * 0.12)))
    if cond == "C":
        k.warp(lambda v: Vector((v.x, v.z * math.cos(math.radians(78)) + 0.3, v.z * math.sin(math.radians(12)) + 0.35 + v.y * 0.1)))
    k.export()


# ============================================================================ vending machine
def vending(cond):
    """A street drinks machine: lit front of cans, coin plate, delivery flap, graffiti down the side.
    A: dark and filthy. B: front kicked in. C: on its face."""
    reset()
    k = Kit(f"VendingMachine_{cond}", {"A": 51, "B": 52, "C": 53}[cond])
    W, D, H = 3.4, 2.8, 6.8
    body = "Paint" if cond != "C" else "Rust"
    k.box(body, (W, D, H), M((0, 0, H / 2 + 0.15)), bevel=0.08, segs=2, dent=0.015)
    k.box("DarkMetal", (W + 0.1, D + 0.1, 0.3), M((0, 0, 0.15)))
    # the front: a recessed window with the can cell behind glass
    k.box("DarkMetal", (2.5, 0.2, 4.6), M((-0.3, -D / 2 - 0.02, 4.3)))
    k.bill("VEND", 2.3, 4.4, M((-0.3, -D / 2 - 0.14, 4.3)), nx=1, ny=1)
    if cond == "A":
        k.box("GlassDark", (2.3, 0.04, 4.4), M((-0.3, -D / 2 - 0.17, 4.3)))
    else:
        for i in range(5):
            k.box("GlassDark", (k.rng.uniform(0.3, 0.9), 0.04, k.rng.uniform(0.3, 1.0)), M((-0.3 + k.rng.uniform(-0.9, 0.9), -D / 2 - 0.17, 4.3 + k.rng.uniform(-2, 2)), (0, k.rng.uniform(-30, 30), 0)))
    # control strip
    k.box("Steel", (0.6, 0.12, 3.0), M((1.3, -D / 2 - 0.06, 4.6)), bevel=0.03)
    for i in range(6):
        k.box("DarkMetal", (0.32, 0.08, 0.18), M((1.3, -D / 2 - 0.12, 5.6 - i * 0.32)), bevel=0.02)
    k.box("DarkMetal", (2.6, 0.3, 0.8), M((-0.2, -D / 2 - 0.1, 1.2)), bevel=0.05)     # delivery flap
    k.box(body, (W + 0.12, D + 0.12, 0.35), M((0, 0, H + 0.1)), bevel=0.05)
    k.box("DarkMetal", (W - 0.2, 0.12, 0.6), M((0, -D / 2 - 0.06, H - 0.2)))           # header (dead)
    k.bill("G1" if cond != "B" else "G0", 2.6, 2.6, M((W / 2 + 0.02, 0, 3.2), (0, 0, 90)), nx=1, ny=1)
    k.bill("P3", 1.0, 1.4, M((-W / 2 - 0.02, 0.3, 3.6), (0, 0, -90)), curl=0.2, wave=0.03, nx=3, ny=4, seed=3)
    if cond == "C":   # on its face
        k.warp(lambda v: Vector((v.x, -(v.z - 0.15) + H / 2, v.y + D / 2 + 0.2)))
    for i in range(6):   # cans on the ground
        k.cyl(["Red", "CarBlue", "Yellow"][i % 3], 0.13, 0.42, M((k.rng.uniform(-2, 2), -D / 2 - k.rng.uniform(0.5, 2.0), 0.13), (90, 0, k.rng.uniform(0, 180))), seg=10)
    k.export()


# ============================================================================ terminal (a Neural Net street kiosk)
def terminal(cond):
    reset()
    k = Kit(f"Terminal_{cond}", {"A": 61, "B": 62, "C": 63}[cond])
    k.box("Concrete", (2.6, 1.8, 0.35), M((0, 0, 0.17)), bevel=0.06, dent=0.02)
    k.box("Housing", (2.0, 1.2, 4.6), M((0, 0, 2.6)), bevel=0.1, segs=2, dent=0.01)
    k.box("Housing", (2.3, 1.5, 0.4), M((0, -0.05, 5.0)), bevel=0.08)                 # hood
    k.box("DarkMetal", (1.7, 0.1, 1.3), M((0, -0.62, 3.75)), bevel=0.04)
    k.bill("SCREEN", 1.5, 1.1, M((0, -0.69, 3.75)), nx=1, ny=1)
    if cond != "A":
        for i in range(3):
            k.box("GlassDark", (0.4, 0.03, 0.3), M((k.rng.uniform(-0.5, 0.5), -0.72, 3.75 + k.rng.uniform(-0.4, 0.4)), (0, k.rng.uniform(-40, 40), 0)))
    k.box("Steel", (1.3, 0.5, 0.12), M((0, -0.75, 2.6), (-30, 0, 0)), bevel=0.03)     # keypad shelf
    for i in range(3):
        for j in range(4):
            k.box("DarkMetal", (0.22, 0.12, 0.08), M((-0.4 + j * 0.27, -0.82 + i * 0.12, 2.66 + i * 0.06), (-30, 0, 0)))
    k.tube("Rubber", [(0.7, -0.65, 2.3), (0.9, -0.9, 1.7), (0.6, -1.0, 1.2), (0.5, -0.7, 0.9)], 0.05, seg=6)  # handset cord
    k.box("Rubber", (0.25, 0.25, 0.7), M((0.85, -0.66, 2.6)), bevel=0.06)
    k.bill("P1", 0.9, 1.3, M((1.01, 0, 2.6), (0, 0, 90)), curl=0.15, nx=3, ny=4, seed=4)
    k.bill("P6", 0.9, 1.3, M((-1.01, 0.1, 2.0), (0, 0, -90)), wave=0.03, nx=3, ny=4, seed=5)
    if cond == "C":
        k.box("Housing", (1.6, 0.08, 2.2), M((-1.4, -0.9, 1.4), (0, 0, 62)), dent=0.03)    # door ripped off
        for i in range(6):
            k.tube(["Red", "Yellow", "CarBlue", "Copper"][i % 4], [(k.rng.uniform(-0.4, 0.4), -0.6, k.rng.uniform(1.4, 2.4)), (k.rng.uniform(-0.6, 0.6), -1.0, 1.0), (k.rng.uniform(-1, 1), -1.4, 0.4)], 0.04, seg=5)
        k.box("DarkMetal", (1.4, 0.2, 2.0), M((0, -0.55, 1.4)))                          # dark open bay
    k.export()


# ============================================================================ slab (a slab of road with rebar)
def slab(cond):
    reset()
    k = Kit(f"Slab_{cond}", {"A": 71, "B": 72, "C": 73}[cond])
    def piece(x0, x1, z, tilt, seed):
        m = M((0, 0, 0), (0, tilt, 0))
        k.box("Concrete", (x1 - x0, 4.0, 1.2), M(((x0 + x1) / 2, 0, z + 0.6), (0, tilt, 0)), bevel=0.06, dent=0.04)
        k.box("DarkConcrete", (x1 - x0 - 0.1, 3.9, 0.08), M(((x0 + x1) / 2, 0, z + 1.23), (0, tilt, 0)))   # asphalt skin
        for i in range(3):
            y = -1.2 + i * 1.2
            k.box("SignWhite" if i == 1 else "DarkConcrete", (x1 - x0 - 0.3, 0.18, 0.02), M(((x0 + x1) / 2, y, z + 1.28), (0, tilt, 0))) if i == 1 else None
    if cond == "A":
        piece(-3, 3, 0, 0, 1)
    elif cond == "B":
        piece(-3, 3, 0, 2, 1)
        for i in range(5):
            y = -1.6 + i * 0.8
            k.tube("Rust", [(3.0, y, 0.6), (3.6, y + 0.1, 0.9 + i * 0.05), (4.1, y - 0.1, 1.5 + (i % 2) * 0.4)], 0.05, seg=6)
        k.box("DarkConcrete", (0.05, 4.0, 0.6), M((1.0, 0, 1.25), (0, 0, 8)))   # crack line
    else:
        piece(-3.2, -0.1, 0, 7, 1)
        piece(0.2, 3.0, -0.25, -11, 2)
        for i in range(6):
            y = -1.8 + i * 0.7
            k.tube("Rust", [(-0.2, y, 0.55), (0.05, y + 0.05, 0.9), (0.3, y, 0.6)], 0.05, seg=6)
        for i in range(8):
            k.ball("Rubble", k.rng.uniform(0.15, 0.4), M((k.rng.uniform(-1, 1.2), k.rng.uniform(-2.2, 2.2), 0.1)), subd=1, lump=0.06, seed=i)
    k.bill("G2", 2.2, 1.1, M((0, -2.02, 0.6)), nx=1, ny=1) if cond != "C" else None
    k.export()


# ============================================================================ window pane
def window(cond):
    reset()
    k = Kit(f"WindowPane_{cond}", {"A": 81, "B": 82, "C": 83}[cond])
    W = H = 6.0
    for x in (-W / 2, W / 2):
        k.box("DarkMetal", (0.3, 0.3, H), M((x, 0, H / 2)), bevel=0.03)
    for z in (0.15, H - 0.15):
        k.box("DarkMetal", (W, 0.3, 0.3), M((0, 0, z)), bevel=0.03)
    k.box("DarkMetal", (0.16, 0.34, H), M((0, 0, H / 2)))
    k.box("DarkMetal", (W, 0.34, 0.16), M((0, 0, H * 0.62)))
    k.box("Concrete", (W + 0.5, 0.6, 0.18), M((0, -0.15, 0.0)), bevel=0.04)         # sill
    if cond == "A":
        k.box("Glass", (W - 0.3, 0.06, H - 0.3), M((0, 0, H / 2)))
        k.bill("P5", 1.1, 1.6, M((-1.4, -0.06, 2.0)), nx=2, ny=2)                     # a notice taped inside
    elif cond == "B":
        k.box("GlassDark", (W - 0.3, 0.06, H - 0.3), M((0, 0, H / 2)))
        k.box("OldWood", (W - 0.2, 0.08, 0.6), M((0, -0.2, 2.5), (0, 8, 0)), dent=0.02)   # a board nailed across
        k.box("OldWood", (W - 0.2, 0.08, 0.6), M((0, -0.2, 4.0), (0, -6, 0)), dent=0.02)
    else:
        for i in range(7):
            k.prism("Glass", [(0, 0), (k.rng.uniform(0.6, 1.5), 0), (k.rng.uniform(0.2, 1.0), k.rng.uniform(0.6, 1.8))], 0.05,
                    M((k.rng.uniform(-2.6, 1.4), 0, k.rng.uniform(0.3, 4.5)), (0, k.rng.uniform(-40, 40), 0)))
        for i in range(8):
            k.box("Glass", (k.rng.uniform(0.1, 0.4), k.rng.uniform(0.1, 0.4), 0.03), M((k.rng.uniform(-2.5, 2.5), k.rng.uniform(-2.0, -0.4), 0.02), (0, 0, k.rng.uniform(0, 90))))
    k.export()


BUILDS = [("CarWreck", car, "ABCDEF"), ("Crate", crate, "ABC"), ("Barrel", barrel, "ABC"), ("StreetSign", sign, "ABC"),
          ("FencePanel", fence, "ABC"), ("VendingMachine", vending, "ABC"), ("Terminal", terminal, "ABC"),
          ("Slab", slab, "ABC"), ("WindowPane", window, "ABC")]
for name, fn, conds in BUILDS:
    for cond in conds:
        if WANT and name not in WANT and f"{name}_{cond}" not in WANT:
            continue
        fn(cond)
print("PROPS DONE")
