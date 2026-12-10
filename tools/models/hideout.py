# Hideout modules (src/server/Hideouts.lua), v2 for the detail pass (2026-12-10, "a pass like this over everything"):
# the three tiers of bench, the vault, bunks, generator, turret, forge and medbay, built on kitlib. Each fits the
# footprint of the collider box it dresses (x wide, y deep, z up), origin at the bottom centre, front toward -Y (the
# gate). Lived-in and patched together: scavenged parts, tape, scorch, posters from the street atlas.
# Run: blender -b --python tools/models/hideout.py [-- Name ...] -> out/Hide_<Name>.fbx
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M, sag

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def legs4(k, mat, w, d, h, r=0.09, inset=0.15):
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box(mat, (r * 2, r * 2, h), M((sx * (w / 2 - inset), sy * (d / 2 - inset), h / 2)), bevel=0.02)


def tools_on_board(k, x0, y, z0, n, g):
    """Wrenches, hammers, a saw and screwdrivers hung on pegs."""
    for i in range(n):
        x = x0 + i * 0.62
        kind = i % 4
        k.cyl("DarkMetal", 0.03, 0.18, M((x, y - 0.09, z0 + 0.5), (90, 0, 0)), seg=6)   # peg
        if kind == 0:   # wrench
            k.box("Chrome", (0.1, 0.05, 0.9), M((x, y - 0.12, z0 + 0.05), (0, g.uniform(-6, 6), 0)), bevel=0.02)
            k.ring("Chrome", 0.11, 0.035, M((x, y - 0.12, z0 + 0.52), (90, 0, 0)), seg=10, tseg=4)
        elif kind == 1:   # hammer
            k.box("OldWood", (0.08, 0.06, 0.8), M((x, y - 0.12, z0 + 0.1)), bevel=0.02)
            k.box("Steel", (0.36, 0.12, 0.12), M((x, y - 0.12, z0 + 0.52)), bevel=0.02)
        elif kind == 2:   # screwdrivers
            for j in (-0.12, 0, 0.12):
                k.cyl("Paint" if j else "Yellow", 0.045, 0.28, M((x + j, y - 0.12, z0 + 0.42)), seg=6)
                k.cyl("Chrome", 0.015, 0.42, M((x + j, y - 0.12, z0 + 0.07)), seg=5)
        else:   # a hand saw
            k.prism("Steel", [(-0.18, -0.4), (0.18, -0.4), (0.12, 0.35), (-0.18, 0.35)], 0.02, M((x, y - 0.12, z0 + 0.1)))
            k.box("OldWood", (0.3, 0.06, 0.25), M((x - 0.02, y - 0.12, z0 + 0.55)), bevel=0.03)


def bench(tier):
    k = Kit(f"Hide_Bench_{tier}", 20 + tier)
    g = k.rng
    W, D = 6.0, 2.5
    if tier == 1:   # tinkerer: an old door on two crates, a vise, a clamp lamp, junk to strip
        k.box("OldWood", (W, 2.3, 0.18), M((0, 0, 2.4), (0, 0, 0.6)), bevel=0.04, dent=0.02)
        k.box("Paint", (0.4, 0.06, 0.4), M((2.2, -1.16, 2.4)), bevel=0.02)   # the door's old handle plate
        for x in (-2.0, 2.0):
            k.box("Wood", (1.6, 1.9, 2.3), M((x, 0, 1.15), (0, 0, g.uniform(-3, 3))), bevel=0.04, dent=0.02)
            for z in (0.4, 1.15, 1.9):
                k.box("OldWood", (1.64, 1.94, 0.12), M((x, 0, z)), bevel=0.02)
            k.bill("P%d" % g.randint(0, 9), 0.9, 1.2, M((x, -0.97, 1.15), (0, g.uniform(-4, 4), 0)), curl=0.15, seed=tier)
        # vise
        k.box("Rust", (0.7, 0.45, 0.4), M((1.6, -0.85, 2.7)), bevel=0.05)
        k.box("Rust", (0.2, 0.45, 0.55), M((1.25, -0.85, 2.8)), bevel=0.03)
        k.cyl("Chrome", 0.05, 1.0, M((1.6, -1.15, 2.75), (0, 90, 0)), seg=8)
        # clamp lamp on a bent stick
        k.tube("DarkMetal", [(-2.4, 0.9, 2.5), (-2.4, 0.9, 3.4), (-2.0, 0.6, 3.9)], 0.04, seg=6)
        k.cyl("DarkMetal", 0.28, 0.35, M((-1.9, 0.5, 3.8), (60, 0, 20)), seg=12, r2=0.12)
        k.cyl("NeonAmber", 0.22, 0.04, M((-1.8, 0.38, 3.66), (60, 0, 20)), seg=12)
        # stripped junk: a gutted radio, wire, bolts
        k.box("Housing", (0.9, 0.5, 0.5), M((-0.6, 0.1, 2.74), (0, 0, 12)), bevel=0.04)
        k.box("Copper", (0.5, 0.3, 0.06), M((-0.2, -0.5, 2.52), (0, 0, -20)))
        k.tube("Copper", [(-1.2, -0.6, 2.51), (-0.9, -0.8, 2.52), (-0.4, -0.7, 2.53), (0.2, -0.9, 2.52)], 0.025, seg=5)
        for i in range(6):
            k.cyl("Steel", 0.05, 0.12, M((0.3 + g.uniform(0, 0.6), g.uniform(-0.8, 0.3), 2.55)), seg=6)
    elif tier == 2:   # workshop: steel bench, drawers, pegboard with tools, two tube lamps, a grinder
        k.box("Steel", (W, D - 0.1, 0.14), M((0, 0, 2.55)), bevel=0.03)
        k.box("OldWood", (W - 0.3, D - 0.4, 0.12), M((0, 0, 2.66)), bevel=0.02)
        legs4(k, "DarkMetal", W - 0.2, D - 0.2, 2.5, r=0.1)
        k.box("DarkMetal", (W - 0.4, D - 0.5, 0.06), M((0, 0, 0.4)))   # lower shelf
        for x in (-1.9, 1.9):    # drawer stacks
            k.box("Housing", (1.5, 1.8, 1.9), M((x, 0.1, 1.45)), bevel=0.03)
            for j in range(3):
                z = 0.8 + j * 0.62
                k.box("Rust" if (j + (x > 0)) % 2 else "Paint", (1.36, 0.06, 0.52), M((x, -0.82, z)), bevel=0.02, dent=0.01)
                k.box("Chrome", (0.4, 0.08, 0.06), M((x, -0.88, z + 0.12)), bevel=0.01)
        # pegboard on two posts
        for x in (-2.9, 2.9):
            k.box("DarkMetal", (0.12, 0.12, 3.3), M((x, 1.15, 4.2)))
        k.box("Wood", (W - 0.2, 0.06, 2.0), M((0, 1.15, 4.4)), dent=0.01)
        for i in range(9):
            for j in range(4):
                k.cyl("DarkMetal", 0.03, 0.07, M((-2.6 + i * 0.65, 1.11, 3.7 + j * 0.5), (90, 0, 0)), seg=5)
        tools_on_board(k, -2.3, 1.15, 3.9, 8, g)
        # tube lamps under a hood
        k.box("DarkMetal", (W, 0.7, 0.12), M((0, 0.9, 5.6)), bevel=0.02)
        for x in (-1.6, 1.6):
            k.cyl("Neon", 0.06, 1.8, M((x, 0.75, 5.48), (0, 90, 0)), seg=8)
        # bench grinder and a vise
        k.box("Yellow", (0.7, 0.5, 0.45), M((1.8, -0.4, 2.95)), bevel=0.06)
        for x in (1.35, 2.25):
            k.cyl("Steel", 0.28, 0.12, M((x, -0.4, 2.98), (0, 90, 0)), seg=14)
        k.box("Steel", (0.6, 0.4, 0.35), M((-2.1, -0.85, 2.9)), bevel=0.04)
        k.cyl("Chrome", 0.04, 0.8, M((-2.1, -1.1, 2.85), (0, 90, 0)), seg=8)
        k.box("Cardboard", (0.8, 0.6, 0.4), M((-0.5, 0.3, 2.92), (0, 0, 8)), bevel=0.02, dent=0.03)
        k.bill("P%d" % g.randint(0, 9), 0.8, 1.1, M((2.4, 1.11, 4.2), (0, 0, 3)), curl=0.1, seed=7)
    else:   # foundry: heavy bench with screens, a coil press, cable runs
        k.box("Chrome", (W, D, 0.22), M((0, 0, 2.55)), bevel=0.05)
        k.box("Housing", (W - 0.2, D - 0.2, 2.2), M((0, 0, 1.25)), bevel=0.04)
        for x in (-2.0, 0, 2.0):
            k.box("DarkMetal", (1.8, 0.06, 1.9), M((x, -1.16, 1.3)), bevel=0.02)
            for z in (0.6, 1.0, 1.4):
                k.box("Steel", (1.5, 0.08, 0.05), M((x, -1.2, z)))
        k.cyl("Neon", 0.03, W, M((0, -1.26, 2.38), (0, 90, 0)), seg=6)
        # back frame and screens
        k.box("DarkMetal", (W, 0.35, 3.9), M((0, 1.05, 4.6)), bevel=0.05)
        for x, tilt in ((-1.7, 6), (0.4, -4)):
            k.box("Housing", (1.9, 0.2, 1.3), M((x, 0.82, 4.5), (8, 0, tilt)), bevel=0.05)
            k.box("Screen", (1.7, 0.05, 1.1), M((x, 0.7, 4.5), (8, 0, tilt)))
        k.bill("SCREEN", 1.6, 1.0, M((-1.7, 0.66, 4.5), (8, 0, 6)), nx=2, ny=2)
        # the coil press
        k.box("DarkMetal", (0.9, 0.9, 1.3), M((2.3, 0, 3.3)), bevel=0.06)
        for j in range(4):
            k.ring("ArcCoil", 0.42, 0.06, M((2.3, 0, 4.05 + j * 0.2)), seg=16, tseg=5)
        k.cyl("Chrome", 0.12, 1.2, M((2.3, 0, 4.4)), seg=10)
        # cable runs down the back into the floor
        for i, x in enumerate((-2.6, -2.3, 2.7)):
            k.tube("Rubber", [(x, 1.25, 6.4), (x + 0.1, 1.35, 4.0), (x, 1.3, 1.0), (x - 0.2, 1.1, 0.05)], 0.06, seg=6)
        k.box("Steel", (1.2, 0.5, 0.15), M((-0.9, -0.2, 2.74), (0, 0, 10)))   # an ingot
        k.box("Hazard", (W, 0.04, 0.16), M((0, -1.27, 2.55)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((-W / 2 + 0.03, -D / 2 + 0.03, 0.025)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((W / 2 - 0.03, D / 2 - 0.03, 0.025)))
    return k


def vault():
    """5 x 4 x 5: a scavenged bank safe bolted to a plinth, door with wheel and bolts, scuffed paint."""
    k = Kit("Hide_Vault", 31)
    k.box("Concrete", (5.0, 4.0, 0.35), M((0, 0, 0.175)), bevel=0.06, dent=0.03)
    k.box("DarkMetal", (4.6, 3.6, 4.5), M((0, 0.1, 2.6)), bevel=0.15, segs=2)
    for z in (0.65, 4.55):
        k.box("Steel", (4.7, 3.7, 0.2), M((0, 0.1, z)), bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl("Steel", 0.18, 4.4, M((sx * 2.25, 0.1 + sy * 1.75, 2.6)), seg=10)
    # door
    k.cyl("Steel", 1.75, 0.3, M((0, -1.8, 2.6), (90, 0, 0)), seg=40)
    k.ring("Chrome", 1.62, 0.07, M((0, -1.98, 2.6), (90, 0, 0)), seg=40, tseg=5)
    for i in range(12):
        a = i / 12 * math.tau
        k.cyl("Chrome", 0.08, 0.12, M((math.cos(a) * 1.4, -1.98, 2.6 + math.sin(a) * 1.4), (90, 0, 0)), seg=8)
    k.cyl("DarkMetal", 0.35, 0.3, M((0, -2.05, 2.6), (90, 0, 0)), seg=16)
    k.ring("Chrome", 0.8, 0.07, M((0, -2.25, 2.6), (90, 0, 0)), seg=24, tseg=6)
    for a in (0, 60, 120):
        k.box("Chrome", (1.6, 0.08, 0.08), M((0, -2.25, 2.6), (0, a, 0)))
    k.cyl("Housing", 0.25, 0.12, M((1.1, -2.0, 3.6), (90, 0, 0)), seg=16)   # the dial
    k.cyl("Chrome", 0.08, 0.1, M((1.1, -2.08, 3.6), (90, 0, 0)), seg=8)
    for z in (1.4, 3.8):   # hinges
        k.cyl("Rust", 0.2, 0.6, M((-1.75, -1.95, z)), seg=10)
    k.box("NeonRed", (0.22, 0.06, 0.22), M((1.7, -1.72, 4.25)))
    k.box("Paint", (2.2, 0.04, 0.4), M((0, -1.7, 4.3)), dent=0.02)
    k.bill("G%d" % 1, 1.6, 0.9, M((-1.5, -1.73, 1.2), (0, 3, 0)), nx=3, ny=2)
    return k


def bunks():
    """8 x 4 x 3: two double-tier pipe frames, sagging mattresses, rumpled blankets, a crate between."""
    k = Kit("Hide_Bunks", 41)
    g = k.rng
    for bx in (-2.0, 2.0):
        for cx in (-1.8, 1.8):
            for cy in (-1.75, 1.75):
                k.cyl("DarkMetal", 0.08, 3.0, M((bx + cx, cy, 1.5)), seg=8)
        for z in (0.7, 2.1):
            for cy in (-1.75, 1.75):
                k.cyl("DarkMetal", 0.06, 3.6, M((bx, cy, z), (0, 90, 0)), seg=8)
            for cx in (-1.8, 1.8):
                k.cyl("DarkMetal", 0.06, 3.5, M((bx + cx, 0, z), (90, 0, 0)), seg=8)
            k.box("Chainlink", (3.5, 3.4, 0.03), M((bx, 0, z + 0.02)))
            k.box("Mattress", (3.4, 3.2, 0.32), M((bx, 0, z + 0.2)), bevel=0.12, segs=2, dent=0.04)
            k.box("Canvas", (2.6, 3.0, 0.1), M((bx + 0.3 * g.uniform(-1, 1), 0.1, z + 0.4), (0, g.uniform(-3, 3), g.uniform(-6, 6))), bevel=0.04, dent=0.06)
            k.ball("Plaster", 0.38, M((bx + g.choice((-1.3, 1.3)), 0.9, z + 0.5), (0, 0, 0), (1.4, 1, 0.45)), subd=2, lump=0.04, seed=int(z * 10 + bx))
        for z in (0.95, 1.65, 2.35):   # ladder rungs at the foot
            k.cyl("Steel", 0.04, 0.8, M((bx + (1.8 if bx < 0 else -1.8), -1.75, z + 0.35), (0, 90, 0)), seg=6)
    k.box("Cardboard", (0.9, 0.9, 0.6), M((0, -1.2, 0.3), (0, 0, 10)), bevel=0.03, dent=0.03)
    k.cyl("Steel", 0.13, 0.3, M((0.1, -1.1, 0.75)), seg=10)   # a can on it
    k.bill("P%d" % g.randint(0, 9), 0.8, 1.1, M((-2.0, -1.84, 1.4)), curl=0.12, seed=4)
    return k


def generator():
    """4 x 3 x 3: a diesel set on a skid, fuel tank, exhaust with a rain cap, control box, cable reel."""
    k = Kit("Hide_Generator", 51)
    k.box("Steel", (4.0, 3.0, 0.25), M((0, 0, 0.125)), bevel=0.04)
    for sy in (-1.3, 1.3):
        k.box("DarkMetal", (4.0, 0.25, 0.35), M((0, sy, 0.2)))
    k.box("Yellow", (2.4, 2.2, 1.7), M((-0.6, 0, 1.15)), bevel=0.12, segs=2, dent=0.02)
    for i in range(7):   # louvres
        k.box("DarkMetal", (0.08, 0.04, 1.1), M((-1.6 + i * 0.25, -1.12, 1.2), (0, 0, 20)))
    k.box("Rust", (1.0, 0.05, 0.5), M((0.2, -1.11, 0.55)), dent=0.02)
    k.cyl("Yellow", 0.62, 2.6, M((1.25, 0, 0.95), (90, 0, 0)), seg=20)   # fuel tank
    for y in (-1.0, 1.0):
        k.ring("DarkMetal", 0.64, 0.05, M((1.25, y, 0.95), (90, 0, 0)), seg=20, tseg=4)
    k.cyl("Rust", 0.14, 0.2, M((1.25, 0.6, 1.62)), seg=10)   # filler cap
    k.tube("Rust", [(-1.2, 0.6, 2.0), (-1.2, 0.6, 2.8), (-1.3, 0.8, 3.05)], 0.13, seg=10)
    k.cyl("DarkMetal", 0.22, 0.05, M((-1.3, 0.8, 3.15), (20, 0, 0)), seg=12)   # rain cap
    k.box("Housing", (0.8, 0.35, 0.7), M((0.4, -1.2, 1.7)), bevel=0.04)
    k.box("Neon", (0.12, 0.04, 0.12), M((0.2, -1.39, 1.85)))
    k.box("NeonRed", (0.12, 0.04, 0.12), M((0.55, -1.39, 1.85)))
    k.cyl("Chrome", 0.06, 0.1, M((0.4, -1.39, 1.55), (90, 0, 0)), seg=8)
    k.tube("Rubber", [(0.7, -1.2, 1.5), (1.4, -1.35, 0.8), (1.7, -1.3, 0.3), (1.95, -1.0, 0.3)], 0.06, seg=6)
    k.cyl("OldWood", 0.45, 0.35, M((1.6, -1.1, 0.45), (0, 90, 0)), seg=16)
    k.cyl("Rubber", 0.32, 0.36, M((1.6, -1.1, 0.45), (0, 90, 0)), seg=16)
    k.bill("G0", 1.4, 0.8, M((-0.6, -1.13, 1.55), (0, 2, 0)), nx=3, ny=2)
    return k


def turret():
    """2 x 2 x 4: tripod on sandbags, slewing ring, armoured head with twin barrels and a sensor eye, ammo can."""
    k = Kit("Hide_Turret", 61)
    for a in (90, 210, 330):
        r = math.radians(a)
        k.tube("DarkMetal", [(0, 0, 1.6), (0.85 * math.cos(r), 0.85 * math.sin(r), 0.05)], 0.07, seg=8)
        k.cyl("Rubber", 0.14, 0.08, M((0.85 * math.cos(r), 0.85 * math.sin(r), 0.04)), seg=10)
    k.cyl("Steel", 0.32, 1.2, M((0, 0, 2.1)), seg=16)
    k.cyl("DarkMetal", 0.5, 0.2, M((0, 0, 2.75)), seg=20)
    k.box("DarkMetal", (1.1, 1.0, 0.7), M((0, 0.05, 3.2)), bevel=0.1, segs=2)
    k.prism("Steel", [(-0.6, -0.35), (0.6, -0.35), (0.45, 0.4), (-0.45, 0.4)], 0.08, M((0, -0.5, 3.2)))
    for x in (-0.28, 0.28):
        k.cyl("Steel", 0.09, 1.3, M((x, -0.95, 3.15), (90, 0, 0)), seg=10)
        k.cyl("DarkMetal", 0.12, 0.25, M((x, -1.5, 3.15), (90, 0, 0)), seg=10)
    k.box("Housing", (0.5, 0.3, 0.3), M((0, -0.25, 3.7)), bevel=0.05)
    k.cyl("Neon", 0.1, 0.06, M((0, -0.42, 3.72), (90, 0, 0)), seg=12)
    k.box("Olive", (0.5, 0.25, 0.35), M((0.62, 0.1, 3.0)), bevel=0.03)   # ammo can
    k.tube("Hazard", [(0.5, 0.0, 3.15), (0.35, -0.2, 3.3), (0.28, -0.35, 3.2)], 0.04, seg=5)
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((-0.975, -0.975, 0.025)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((0.975, 0.975, 0.025)))
    return k


def forge():
    """5 x 5 x 4: brick hearth with a firebox and coals, steel hood and flue, bellows, anvil on a stump, quench drum."""
    k = Kit("Hide_Forge", 71)
    g = k.rng
    for row in range(10):   # brick courses, staggered
        z = 0.11 + row * 0.22
        off = 0.25 if row % 2 else 0
        for i in range(8):
            x = -2.15 + off + i * 0.5
            if x > 1.3:
                continue
            k.box("Brick", (0.48, 3.0, 0.2), M((x, 0.8, z)), bevel=0.02, dent=0.012)
    k.box("SootBrick", (3.6, 3.04, 0.2), M((-0.5, 0.8, 2.3)), bevel=0.03)
    k.box("Char", (2.2, 1.6, 0.4), M((-0.5, 0.4, 2.25)))
    for i in range(18):
        k.ball("Ember", g.uniform(0.12, 0.22), M((-0.5 + g.uniform(-0.9, 0.9), 0.4 + g.uniform(-0.6, 0.6), 2.45)), subd=1, lump=0.03, seed=i)
    k.box("Ember", (1.0, 0.05, 0.35), M((-0.5, -0.72, 1.4)))   # firebox mouth glow
    k.box("DarkMetal", (1.2, 0.1, 0.6), M((-0.5, -0.72, 1.4), (0, 0, 0), (1, 1, 1)), bevel=0.02)
    # hood and flue
    k.loft("DarkMetal", [[(-2.3, -0.75, 2.9), (1.3, -0.75, 2.9), (1.3, 2.3, 2.9), (-2.3, 2.3, 2.9)],
                         [(-1.0, 0.9, 3.6), (0.0, 0.9, 3.6), (0.0, 1.9, 3.6), (-1.0, 1.9, 3.6)]], closed=True, cap=False)
    k.cyl("Rust", 0.45, 0.8, M((-0.5, 1.4, 3.95)), seg=14)
    k.cyl("DarkMetal", 0.52, 0.1, M((-0.5, 1.4, 4.0)), seg=14)
    for sx in (-2.2, 1.2):
        k.cyl("DarkMetal", 0.06, 0.7, M((sx, -0.65, 2.75)), seg=6)
    # bellows on the side
    k.prism("OldWood", [(-0.5, 0), (0.5, 0), (0.15, 1.1), (-0.15, 1.1)], 0.08, M((1.75, 1.6, 0.9), (90, 0, 90)))
    k.box("Bag", (0.9, 0.5, 0.3), M((1.75, 1.6, 1.05)), bevel=0.12, segs=2)
    k.tube("Rust", [(1.6, 1.0, 1.0), (1.35, 0.8, 1.1)], 0.07, seg=8)
    # anvil on a stump
    k.cyl("OldWood", 0.48, 0.95, M((1.6, -1.6, 0.475)), seg=14, dent=0.02)
    k.box("Steel", (0.5, 0.4, 0.4), M((1.6, -1.6, 1.15)), bevel=0.04)
    k.box("Steel", (1.2, 0.5, 0.3), M((1.6, -1.6, 1.5)), bevel=0.04)
    k.cyl("Steel", 0.18, 0.5, M((1.0, -1.6, 1.55), (0, 90, 0)), seg=10, r2=0.04)
    k.box("DarkMetal", (0.08, 0.5, 0.08), M((1.9, -1.9, 1.7), (0, 0, 30)))   # tongs
    # quench drum
    k.cyl("Rust", 0.5, 1.0, M((-2.0, -1.8, 0.5)), seg=16, dent=0.02)
    k.cyl("GlassDark", 0.46, 0.04, M((-2.0, -1.8, 0.92)), seg=16)
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((-2.475, -2.475, 0.025)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((2.475, 2.475, 0.025)))
    return k


def medbay():
    """5 x 3 x 3: a field cot with a mattress and stained sheet, a dented cabinet with a cross, IV stand, lamp."""
    k = Kit("Hide_Medbay", 81)
    k.box("Steel", (3.6, 1.6, 0.08), M((-0.5, 0.4, 0.95)), bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl("Steel", 0.05, 0.95, M((-0.5 + sx * 1.7, 0.4 + sy * 0.7, 0.475)), seg=8)
            k.cyl("Rubber", 0.08, 0.06, M((-0.5 + sx * 1.7, 0.4 + sy * 0.7, 0.03)), seg=8)
    k.box("Mattress", (3.4, 1.5, 0.2), M((-0.5, 0.4, 1.1)), bevel=0.07, segs=2)
    k.box("White", (2.6, 1.55, 0.05), M((0.0, 0.4, 1.22), (0, 0, 1)), dent=0.03)
    k.box("Paint", (0.6, 0.4, 0.01), M((-0.2, 0.3, 1.25)))   # a stain
    k.ball("White", 0.35, M((-1.9, 0.4, 1.32), (0, 0, 0), (1, 1.4, 0.45)), subd=2, lump=0.02)
    # cabinet
    k.box("White", (1.2, 0.8, 3.0), M((1.9, 0.6, 1.5)), bevel=0.04, dent=0.02)
    k.box("Steel", (0.03, 0.04, 2.6), M((1.9, 0.18, 1.6)))
    for x in (1.75, 2.05):
        k.box("Chrome", (0.05, 0.08, 0.3), M((x, 0.16, 1.7)))
    k.box("Red", (0.55, 0.04, 0.16), M((1.9, 0.17, 2.55)))
    k.box("Red", (0.16, 0.04, 0.55), M((1.9, 0.17, 2.55)))
    k.box("Rust", (1.2, 0.8, 0.1), M((1.9, 0.6, 0.05)))
    for i, x in enumerate((1.6, 1.85, 2.15)):   # bottles on top
        k.cyl("Glass" if i % 2 else "Lens", 0.09, 0.3, M((x, 0.7, 3.15)), seg=10)
    # IV stand with a bag and line
    k.cyl("Chrome", 0.035, 2.8, M((-2.2, -0.8, 1.45)), seg=8)
    for a in (0, 120, 240):
        r = math.radians(a)
        k.tube("Chrome", [(-2.2, -0.8, 0.1), (-2.2 + 0.4 * math.cos(r), -0.8 + 0.4 * math.sin(r), 0.04)], 0.03, seg=5)
    k.box("Chrome", (0.5, 0.04, 0.04), M((-2.2, -0.8, 2.82)))
    k.box("Glass", (0.25, 0.08, 0.4), M((-2.4, -0.8, 2.55)), bevel=0.04)
    k.tube("Glass", [(-2.4, -0.8, 2.33), (-2.3, -0.6, 1.8), (-1.9, -0.1, 1.35)], 0.015, seg=4)
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((-2.475, -1.475, 0.025)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((2.475, 1.475, 0.025)))
    return k


BUILDS = [("Bench_1", lambda: bench(1)), ("Bench_2", lambda: bench(2)), ("Bench_3", lambda: bench(3)), ("Vault", vault),
          ("Bunks", bunks), ("Generator", generator), ("Turret", turret), ("Forge", forge), ("Medbay", medbay)]
for name, fn in BUILDS:
    if WANT and name not in WANT:
        continue
    reset()
    fn().export()
print("HIDEOUT DONE")
