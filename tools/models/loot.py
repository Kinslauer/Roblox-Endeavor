# Loot containers (server/Loot.lua), v2 for the detail pass (2026-12-10): a supply crate (A olive, B dark vault with a
# glowing lock) and a stash duffel for remains, spoils and salvage, plus the Neural Net terminal shell. Same footprints
# as v1, origin at the bottom centre, front toward -Y. Run: blender -b --python tools/models/loot.py [-- Name ...]
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def crate_a():
    """3 x 3 x 2.8: a battered olive military crate, steel corners, rope handles, stencil, a hazard band, latches."""
    k = Kit("Loot_Crate_A", 91)
    k.box("Olive", (2.9, 2.9, 2.2), M((0, 0, 1.15)), bevel=0.06, dent=0.03)
    k.box("Olive", (3.0, 3.0, 0.5), M((0, 0, 2.5), (0, 0.8, 0)), bevel=0.08, dent=0.02)   # the lid, a little askew
    for z in (0.12, 2.27, 2.72):
        for sy in (-1, 1):
            k.box("Steel", (3.02, 0.08, 0.14), M((0, sy * 1.47, z)), bevel=0.02)
            k.box("Steel", (0.08, 3.02, 0.14), M((sy * 1.47, 0, z)), bevel=0.02)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("DarkMetal", (0.3, 0.3, 2.8), M((sx * 1.38, sy * 1.38, 1.4)), bevel=0.04)
        k.ring("Rubber", 0.22, 0.05, M((sx * 1.5, 0, 1.5), (0, 90, 0), (1, 0.6, 1)), seg=12, tseg=4)
    k.box("Hazard", (3.02, 0.04, 0.36), M((0, -1.47, 1.5)), dent=0.01)
    for x in (-0.8, 0.8):
        k.box("DarkMetal", (0.35, 0.12, 0.45), M((x, -1.53, 2.15)), bevel=0.03)
        k.cyl("Chrome", 0.05, 0.1, M((x, -1.6, 2.2), (90, 0, 0)), seg=8)
    k.bill("S%d" % 3, 1.6, 0.6, M((0, -1.5, 0.75)), nx=2, ny=1)
    k.box("Rust", (0.6, 0.02, 0.3), M((1.0, -1.49, 0.4)), dent=0.01)
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((-1.475, -1.475, 0.025)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((1.475, 1.475, 0.025)))
    return k


def crate_b():
    """3.4 cube: a dark vault cache, ribbed panels, a glowing lock ring and seams, a keypad."""
    k = Kit("Loot_Crate_B", 92)
    k.box("DarkMetal", (3.2, 3.2, 3.1), M((0, 0, 1.6)), bevel=0.12, segs=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box("Steel", (0.32, 0.32, 3.3), M((sx * 1.55, sy * 1.55, 1.65)), bevel=0.06)
    for z in (0.15, 3.15):
        k.box("Steel", (3.4, 3.4, 0.25), M((0, 0, z)), bevel=0.06)
    for i in range(6):   # side ribs
        for sx in (-1, 1):
            k.box("Housing", (0.06, 2.6, 0.12), M((sx * 1.62, 0, 0.7 + i * 0.4)))
    k.ring("Neon", 0.42, 0.06, M((0, -1.66, 1.8), (90, 0, 0)), seg=24, tseg=5)
    k.cyl("Chrome", 0.32, 0.12, M((0, -1.66, 1.8), (90, 0, 0)), seg=20)
    k.box("DarkMetal", (0.5, 0.06, 0.08), M((0, -1.74, 1.8)))
    for z in (0.6, 2.9):
        k.box("Neon", (2.6, 0.04, 0.06), M((0, -1.62, z)))
    k.box("Housing", (0.5, 0.1, 0.7), M((1.0, -1.65, 1.8)), bevel=0.03)
    for r in range(3):
        for c in range(2):
            k.box("Chrome", (0.1, 0.04, 0.1), M((0.92 + c * 0.16, -1.71, 1.6 + r * 0.17)))
    k.box("NeonRed", (0.12, 0.04, 0.06), M((1.0, -1.71, 2.07)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((-1.675, -1.675, 0.025)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((1.675, 1.675, 0.025)))
    return k


def stash():
    """3 x 3 x 1.2: a sagging canvas duffel and a small bag, webbing straps, a buckle, scrap and a can beside it."""
    k = Kit("Loot_Stash", 93)
    k.cyl("Canvas", 0.55, 2.4, M((0, 0.1, 0.5), (0, 90, 8), (1, 1.35, 0.9)), seg=16, dent=0.05)
    for x in (-1.2, 1.2):
        k.ball("Canvas", 0.5, M((x * 0.99, 0.1 + x * 0.14, 0.5), (0, 0, 8), (0.35, 1.3, 0.9)), subd=2, lump=0.03, seed=int(x * 10))
    k.ball("Bag", 0.5, M((0.9, -0.8, 0.38), (0, 0, -20), (1.2, 0.9, 0.75)), subd=2, lump=0.05, seed=3)
    for x in (-0.6, 0.6):
        k.ring("Strap", 0.66, 0.04, M((x, 0.1 + x * 0.14, 0.48), (0, 90, 8), (1.0, 1.15, 1)), seg=20, tseg=4)
    k.tube("Strap", [(-0.6, 0.05, 1.0), (0, 0.15, 1.25), (0.6, 0.25, 1.0)], 0.05, seg=5)
    k.box("Chrome", (0.18, 0.05, 0.14), M((0.6, -0.65, 0.6)), bevel=0.02)
    k.box("Rust", (0.9, 0.3, 0.12), M((-1.1, -1.0, 0.06), (0, 0, 30)), bevel=0.02, dent=0.02)
    k.box("Steel", (0.5, 0.5, 0.15), M((1.2, 0.9, 0.08), (0, 0, 15)), bevel=0.02)
    k.cyl("Steel", 0.13, 0.42, M((-1.2, 0.9, 0.13), (90, 0, 40)), seg=10, dent=0.01)
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((-1.475, -1.475, 0.025)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((1.475, 1.475, 0.025)))
    return k


def terminal():
    """5 x 2.5 x 7: the Neural Net terminal's shell (the neon screen part with its text stays separate in game):
    a bevelled cabinet, screen bezel, side pulse strips, vents, a keyboard shelf, cables down the back, a poster. Built facing -Y, then turned to face +Y."""
    k = Kit("Loot_Terminal", 94)
    k.box("DarkMetal", (5.0, 2.3, 6.6), M((0, 0.1, 3.4)), bevel=0.15, segs=2)
    k.box("Housing", (5.1, 2.5, 0.35), M((0, 0, 0.175)), bevel=0.05)
    k.box("Housing", (4.6, 2.0, 0.4), M((0, 0.15, 6.85)), bevel=0.1)
    for z in (2.55, 5.85):   # bezel
        k.box("Steel", (4.4, 0.2, 0.25), M((0, -1.15, z)), bevel=0.04)
    for x in (-2.15, 2.15):
        k.box("Steel", (0.25, 0.2, 3.55), M((x, -1.15, 4.2)), bevel=0.04)
        k.box("Neon", (0.1, 0.06, 1.6), M((x * 1.07, -1.15, 4.2)))
    k.box("Steel", (3.6, 0.9, 0.12), M((0, -1.45, 2.25), (-8, 0, 0)), bevel=0.03)   # keyboard shelf
    for r in range(3):
        for c in range(10):
            k.box("Housing", (0.26, 0.22, 0.06), M((-1.5 + c * 0.33, -1.3 - r * 0.25, 2.33 + r * 0.035), (-8, 0, 0)), bevel=0.02)
    for z in (0.8, 1.05, 1.3, 1.55):
        k.box("Strap", (3.0, 0.06, 0.1), M((0, -1.06, z)))
    for i, x in enumerate((1.6, 1.9, 2.15)):
        k.tube("Rubber" if i != 1 else "Rust", [(x, 1.2, 5.5), (x + 0.1, 1.35, 3.0), (x - 0.1, 1.3, 0.6), (x - 0.4, 1.1, 0.05)], 0.07, seg=6)
    k.bill("P4", 0.9, 1.3, M((-2.5, 0.1, 3.4), (0, 0, -90)), curl=0.12, seed=2)
    k.bill("G1", 1.6, 0.8, M((-1.3, -1.06, 0.95), (0, 2, 0)), nx=3, ny=2)
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((-2.525, -1.225, 0.025)))
    k.box("DarkMetal", (0.05, 0.05, 0.05), M((2.525, 1.225, 0.025)))
    # the game puts the neon screen part on the shell's +Z side, which is Blender +Y: turn the face round to it
    # (a half turn about Z, never a mirror, so the poster text still reads)
    k.warp(lambda c: c.__class__((-c.x, -c.y, c.z)))
    return k


BUILDS = [("Crate_A", crate_a), ("Crate_B", crate_b), ("Stash", stash), ("Terminal", terminal)]
for name, fn in BUILDS:
    if WANT and name not in WANT:
        continue
    reset()
    fn().export()
print("LOOT DONE")
