# The train station's dressing (2026-12-22; Andy's cards: "The train station level", "Dark, with lit pools", "Old
# transit, worn and wet"). The station's walls, floors and collision stay the box parts of src/server/Subway.lua; these
# pieces are what you see on and around them. Placed by Subway.lua (`dress`), assets in Assets.Station.
#   ceiling pieces: Trough (the lamp housing round a 4 x 1.2 lamp tube, rods to the ceiling), Cage (the red emergency
#     lamps' wire guard); the lamp part itself stays the light, so a shot still puts it out.
#   ground pieces (bottom centre = pivot): Bench, Bin, Turnstile, Track (16 long), ThirdRail (16 long), Booth.
#   wall pieces, back on y 0, front toward -Y (the model's LookVector in Roblox): Pipes (16 long), Tray (16 long),
#     Notice (a timetable frame), Stain_1..3 (grime and water runs on a wall, flat).
# Long pieces run along Blender X (Roblox -X: the model's RightVector axis, so a run is turned to its wall).
# Run: blender -b --python tools/models/station_kit.py [-- Name ...]  -> out/Station_<Name>.fbx
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import reset
from kitlib import Kit, M, sag

WANT = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def speck(k, z=0.025):
    k.box("DarkConcrete", (0.04, 0.04, 0.04), M((0, -0.02, z)))


# ============================================================================ ceiling
def trough():
    """A sheet-steel trough round the lamp tube: open below, end caps, a few guard bars, two rods to the ceiling.
    The lamp part is 4 x 0.5 x 1.2 and hangs 0.25-0.75 under the ceiling; the trough's top is the ceiling (z 1.2)."""
    reset()
    k = Kit("Station_Trough", 3)
    L, W, top = 4.6, 1.7, 1.2
    k.box("Housing", (L, W, 0.08), M((0, 0, 0.58)), bevel=0.02)                      # the back plate over the tube
    for s in (-1, 1):
        k.box("Housing", (L, 0.07, 0.42), M((0, s * (W / 2 - 0.035), 0.37)), bevel=0.015)   # side skirts
        k.box("Housing", (0.07, W, 0.42), M((s * (L / 2 - 0.035), 0, 0.37)), bevel=0.015)   # end caps
        k.box("Steel", (L + 0.04, 0.05, 0.05), M((0, s * (W / 2 - 0.02), 0.17)))           # rolled lip
    for i in range(5):                                                                  # guard bars under the tube
        k.box("Steel", (0.035, W - 0.12, 0.035), M((-L / 2 + 0.5 + i * (L - 1.0) / 4, 0, 0.2)))
    for s in (-1, 1):                                                                   # rods and ceiling roses
        k.cyl("Steel", 0.035, top - 0.62, M((s * 1.6, 0, (top + 0.62) / 2)), seg=6)
        k.cyl("Housing", 0.14, 0.06, M((s * 1.6, 0, top - 0.03)), seg=10)
    k.box("Housing", (0.3, 0.2, 0.18), M((1.9, 0, 0.71)), bevel=0.02)                   # ballast box
    k.tube("Rubber", [(1.9, 0.08, 0.8), (2.1, 0.1, 0.95), (2.05, 0.12, 1.15), (1.95, 0.12, top)], 0.03, seg=5)
    k.export()


def cage():
    """A wire guard for the red emergency strips: a frame and bent bars round the tube, a junction can."""
    reset()
    k = Kit("Station_Cage", 4)
    L, W, top = 4.4, 1.5, 0.9
    k.box("Housing", (L, W, 0.12), M((0, 0, top - 0.06)), bevel=0.03)
    for s in (-1, 1):
        k.box("Housing", (0.1, W, 0.5), M((s * (L / 2 - 0.05), 0, top - 0.3)), bevel=0.02)
    for i in range(9):
        x = -L / 2 + 0.25 + i * (L - 0.5) / 8
        pts = [(x, -W / 2 + 0.05, top - 0.1), (x, -W / 2 + 0.1, 0.12), (x, W / 2 - 0.1, 0.12), (x, W / 2 - 0.05, top - 0.1)]
        k.tube("Steel", pts, 0.025, seg=5, cap=False)
    for y in (-W / 2 + 0.1, W / 2 - 0.1):
        k.cyl("Steel", 0.025, L - 0.2, M((0, y, 0.12), (0, 90, 0)), seg=5)
    k.cyl("Housing", 0.22, 0.2, M((L / 2 + 0.3, 0, top - 0.1)), seg=10)
    k.tube("Rubber", [(L / 2 + 0.3, 0, top - 0.2), (L / 2 + 0.5, 0, top - 0.25), (L / 2 + 0.9, 0, top)], 0.04, seg=5)
    k.export()


# ============================================================================ ground
def bench():
    """A transit bench: cast-iron ends, worn wooden slats, a backrest. Seat top 1.5, front toward -Y."""
    reset()
    k = Kit("Station_Bench", 5)
    g = k.rng
    L = 7.0
    for x in (-L / 2 + 0.4, 0, L / 2 - 0.4):
        k.prism("DarkMetal", [(-0.1, 0), (0.1, 0), (0.1, 1.3), (0.05, 3.1), (-0.05, 3.1), (-0.12, 1.3)], 0.1,
                M((x, 0, 0), (0, 0, 90)), bevel=0.01)   # an upright in the YZ plane (back post)
        k.box("DarkMetal", (0.1, 1.5, 0.12), M((x, -0.65, 1.32)), bevel=0.02)          # seat bearer
        k.box("DarkMetal", (0.1, 0.12, 1.3), M((x, -1.3, 0.65)), bevel=0.02)            # front leg
        k.box("DarkMetal", (0.12, 1.6, 0.08), M((x, -0.6, 0.04)))                       # foot
    for i in range(4):
        k.box("OldWood", (L, 0.32, 0.12), M((0, -1.35 + i * 0.36, 1.44 + g.uniform(-0.01, 0.01)), (g.uniform(-0.6, 0.6), 0, 0)), bevel=0.03, dent=0.012)
    for i in range(3):
        k.box("OldWood", (L, 0.1, 0.3), M((0, 0.05, 1.95 + i * 0.4), (-8, 0, 0)), bevel=0.03, dent=0.012)
    k.box("Wood", (0.9, 0.36, 0.13), M((1.6, -0.27, 1.445)), bevel=0.03)                # a replaced slat, paler
    k.bill("NEWS", 1.2, 0.85, M((-1.8, -0.7, 1.52), (-90, 0, 18)), wave=0.03, nx=3, ny=2, seed=3)
    k.export()


def bin_():
    """A litter bin on a post: dented drum, a liner bag over the rim, a lid ring, rubbish on the floor."""
    reset()
    k = Kit("Station_Bin", 6)
    g = k.rng
    k.cyl("SignGreen", 0.75, 2.2, M((0, 0, 1.25)), seg=18, dent=0.025)
    k.ring("Steel", 0.76, 0.06, M((0, 0, 2.35)), seg=20, tseg=5)
    k.ring("Steel", 0.76, 0.05, M((0, 0, 0.2)), seg=20, tseg=5)
    k.ball("Bag", 0.7, M((0, 0, 2.4)), subd=2, lump=0.1, squash=0.45, seed=4)
    k.cyl("DarkMetal", 0.6, 0.12, M((0, 0, 0.06)), seg=12)
    for i in range(4):
        lying = g.random() < 0.7
        k.cyl("Steel", 0.13, 0.42, M((g.uniform(-1.4, 1.4), g.uniform(-1.4, -0.8), 0.13 if lying else 0.21), (90 if lying else 0, 0, g.uniform(0, 180))), seg=10, dent=0.01)
    k.box("Cardboard", (1.0, 0.7, 0.04), M((0.9, -1.0, 0.03), (2, 0, 30)), dent=0.03)
    k.export()


def turnstile():
    """A ticket gate cabinet: the part it dresses is 2 long (x) x 3.6 high x 0.6; three arms on a hub at waist
    height, a reader on top, a dead red lamp."""
    reset()
    k = Kit("Station_Turnstile", 7)
    k.box("Steel", (2.0, 0.6, 3.0), M((0, 0, 1.5)), bevel=0.06, segs=2)
    k.box("DarkMetal", (2.06, 0.66, 0.16), M((0, 0, 0.08)), bevel=0.02)                 # kick plate
    k.box("Housing", (2.1, 0.7, 0.2), M((0, 0, 3.1)), bevel=0.05)                        # cap
    k.box("Screen", (0.5, 0.06, 0.32), M((0.5, -0.33, 2.7)), bevel=0.01)                 # reader window
    k.box("LensDead", (0.18, 0.06, 0.18), M((-0.6, -0.33, 2.7)), bevel=0.02)
    hub = (0.2, -0.45, 2.3)
    k.cyl("Chrome", 0.16, 0.3, M(hub, (90, 0, 0)), seg=12)
    for a in (0, 120, 240):
        r = math.radians(a)
        d = (math.cos(r) * 0.4, -0.75, math.sin(r) * 0.4)
        k.tube("Chrome", [hub, (hub[0] + d[0] * 0.3, hub[1] - 0.15, hub[2] + d[2] * 0.3), (hub[0] + d[0] * 2.2, -1.6, hub[2] + d[2] * 2.2)], 0.06, seg=8)
    k.bill("R1", 1.1, 0.35, M((-0.3, -0.31, 1.6)), nx=2, ny=1)
    k.export()


def track():
    """16 studs of track on a 5-stud gauge (the rails in Subway are at x -12 / -7): concrete sleepers, rusted rails
    with chairs, ballast humps between, a puddle of black water, rubbish blown down from the platform."""
    reset()
    k = Kit("Station_Track", 8)
    g = k.rng
    L, G = 16.0, 5.0
    n = 7
    for i in range(n):
        x = -L / 2 + (i + 0.5) * L / n
        k.box("Concrete", (0.9, 8.0, 0.35), M((x + g.uniform(-0.08, 0.08), 0, 0.17), (0, 0, g.uniform(-2, 2))), bevel=0.05, dent=0.02)
        for s in (-1, 1):
            k.box("Rust", (0.6, 0.55, 0.12), M((x, s * G / 2, 0.41)), bevel=0.02)       # chairs
    for s in (-1, 1):
        k.box("Rust", (L, 0.14, 0.12), M((0, s * G / 2, 0.47)))                         # foot
        k.box("Rust", (L, 0.06, 0.3), M((0, s * G / 2, 0.68)))                          # web
        k.box("Steel", (L, 0.2, 0.12), M((0, s * G / 2, 0.88)), bevel=0.02)             # polished head
    for i in range(26):                                                                 # ballast heaps
        x, y = g.uniform(-L / 2, L / 2), g.uniform(-3.9, 3.9)
        k.ball("DarkConcrete", g.uniform(0.35, 0.7), M((x, y, 0.05), (0, 0, g.uniform(0, 180)), (1.6, 1.0, 0.45)), subd=1, lump=0.1, seed=i)
    for i in range(5):
        lying = True
        k.cyl("Steel", 0.13, 0.42, M((g.uniform(-7, 7), g.uniform(-3, 3), 0.4), (90, 0, g.uniform(0, 180))), seg=10, dent=0.01)
    k.bill("NEWS", 1.3, 0.9, M((g.uniform(-5, 5), g.uniform(-2, 2), 0.38), (-90, 0, g.uniform(-40, 40))), wave=0.05, nx=3, ny=2, seed=8)
    k.export()


def third_rail():
    """The live rail: a steel conductor on brown ceramic pots every 4 studs, a yellow guard board over it on brackets.
    16 long, the rail's top at 0.75."""
    reset()
    k = Kit("Station_ThirdRail", 9)
    L = 16.0
    for i in range(4):
        x = -L / 2 + 2 + i * 4
        k.cyl("Insulator", 0.22, 0.45, M((x, 0, 0.25)), seg=12, r2=0.16)
        for j in range(3):
            k.ring("Insulator", 0.2 - j * 0.015, 0.04, M((x, 0, 0.12 + j * 0.13)), seg=12, tseg=4)
        k.box("Rust", (0.5, 0.5, 0.1), M((x, 0, 0.05)))
        k.box("DarkMetal", (0.08, 0.7, 0.08), M((x, 0.1, 1.05)))                       # bracket over
        k.box("DarkMetal", (0.08, 0.08, 1.0), M((x, 0.42, 0.55)))
    k.box("Steel", (L, 0.3, 0.26), M((0, 0, 0.62)), bevel=0.02)
    k.box("Steel", (L, 0.36, 0.06), M((0, 0, 0.75)))
    k.box("Hazard", (L, 0.75, 0.06), M((0, 0.05, 1.12), (6, 0, 0)), bevel=0.01, dent=0.01)
    for i in range(8):                                                                  # worn stripes on the board
        k.box("DarkMetal", (0.5, 0.76, 0.02), M((-L / 2 + 1 + i * 2, 0.05, 1.16), (6, 0, 35)))
    k.export()


def booth():
    """The ticket booth over the 10 x 10 x 10 block in the hall: a window band on the front (-Y), a counter and a
    talk grille, a fascia for the TICKETS sign, a dead desk lamp and a stool inside, the back door."""
    reset()
    k = Kit("Station_Booth", 10)
    S, H = 10.0, 10.0
    k.box("Steel", (S, S, 0.4), M((0, 0, 0.2)))                                          # plinth
    k.box("Housing", (S + 0.3, S + 0.3, 0.6), M((0, 0, H - 0.3)), bevel=0.06)            # roof cap
    k.box("Paint", (S + 0.1, 0.2, 1.4), M((0, -S / 2 - 0.1, H - 1.3)), bevel=0.03)       # fascia (the sign sits on it)
    k.box("Steel", (S, S, 3.2), M((0, 0, 0.4 + 1.6)), bevel=0.05)                        # lower walls (front, sides, back)
    for s in (-1, 1):
        k.box("Steel", (0.5, S, 5.9), M((s * (S / 2 - 0.25), 0, 6.45)))  # side walls up to the cap
    k.box("Steel", (S, 0.5, 5.9), M((0, S / 2 - 0.25, 6.45)))  # back wall
    for i in range(5):                                                                    # window mullions
        x = -S / 2 + 0.15 + i * (S - 0.3) / 4
        k.box("DarkMetal", (0.25, 0.3, H - 4.6), M((x, -S / 2 + 0.15, 3.6 + (H - 4.6) / 2 - 0.4)), bevel=0.02)
    k.box("DarkMetal", (S, 0.3, 0.25), M((0, -S / 2 + 0.15, 3.65)), bevel=0.02)
    for i in range(4):
        x = -S / 2 + 0.15 + (i + 0.5) * (S - 0.3) / 4
        k.box("GlassDark", ((S - 0.3) / 4 - 0.25, 0.06, H - 4.9), M((x, -S / 2 + 0.2, 3.6 + (H - 4.6) / 2 - 0.4)))
    k.box("Steel", (S - 0.6, 1.2, 0.15), M((0, -S / 2 - 0.4, 3.45)), bevel=0.03)          # counter
    k.box("Chrome", (0.9, 0.08, 0.6), M((-2.0, -S / 2 + 0.05, 4.4)), bevel=0.02)          # talk grille
    k.box("DarkMetal", (S - 1.2, 2.0, 0.15), M((0, -S / 2 + 1.6, 3.4)))                   # inside desk
    k.box("Housing", (1.4, 0.9, 1.0), M((1.8, -S / 2 + 1.6, 4.0)), bevel=0.05)            # old terminal
    k.box("Screen", (1.1, 0.05, 0.7), M((1.8, -S / 2 + 1.12, 4.05)))
    k.cyl("DarkMetal", 0.5, 0.12, M((-1.2, -S / 2 + 3.0, 2.6)), seg=12)                   # stool
    k.cyl("Steel", 0.06, 2.2, M((-1.2, -S / 2 + 3.0, 1.5)), seg=6)
    k.box("DarkMetal", (2.0, 0.12, 6.2), M((2.5, S / 2 + 0.02, 3.5)), bevel=0.02)         # back door
    k.bill("P2", 1.0, 1.5, M((-2.8, -S / 2 - 0.02, 2.2), (0, 0, 0)), curl=0.15, wave=0.02, seed=2)
    k.bill("P5", 1.0, 1.5, M((-1.6, -S / 2 - 0.03, 2.0), (0, 4, 0)), curl=0.2, wave=0.02, seed=5)
    k.export()


# ============================================================================ wall
def pipes():
    """16 studs of services on a wall, back on y 0: a red fire main, a lagged steam pipe, a rusted drain, brackets
    every 4, flanges every 8, a valve wheel, a weeping joint."""
    reset()
    k = Kit("Station_Pipes", 11)
    L = 16.0
    rows = [("Paint", 0.42, 0.55, -0.55), ("Steel", 0.32, 1.55, -0.5), ("Rust", 0.26, 2.35, -0.38)]
    for mat, r, z, y in rows:
        k.cyl(mat, r, L, M((0, y, z), (0, 90, 0)), seg=16, dent=0.004)
        for x in (-L / 2 + 0.4, 0, L / 2 - 0.4):
            k.cyl("DarkMetal" if mat != "Paint" else "Paint", r + 0.08, 0.16, M((x, y, z), (0, 90, 0)), seg=16)
    for x in (-6, -2, 2, 6):                                                              # brackets
        k.box("DarkMetal", (0.18, 0.95, 0.1), M((x, -0.48, 0.0)), bevel=0.01)
        k.box("DarkMetal", (0.18, 0.08, 3.0), M((x, -0.04, 1.4)), bevel=0.01)
        for mat, r, z, y in rows:
            k.ring("DarkMetal", r + 0.03, 0.035, M((x, y, z), (0, 90, 0)), seg=16, tseg=4)
            k.box("DarkMetal", (0.08, -y, 0.07), M((x, y / 2, z + r)), bevel=0.01)
    k.cyl("Paint", 0.1, 0.6, M((3.4, -0.55 - 0.42 - 0.3, 0.55), (90, 0, 0)), seg=8)       # valve stem and wheel
    k.ring("Red", 0.4, 0.05, M((3.4, -1.3, 0.55), (90, 0, 0)), seg=18, tseg=5)
    for a in range(4):
        k.box("Red", (0.8, 0.05, 0.05), M((3.4, -1.3, 0.55), (0, a * 45, 0)))
    for i, x in enumerate((-4.4, 4.7)):                                                   # lagging bands on the steam pipe
        k.cyl("White", 0.36, 1.4, M((x, -0.5, 1.55), (0, 90, 0)), seg=16, dent=0.02)
    k.export()


def tray():
    """16 studs of cable tray on wall brackets, cables bundled in it, one loop hanging out between brackets."""
    reset()
    k = Kit("Station_Tray", 12)
    g = k.rng
    L, D = 16.0, 1.2
    k.box("Steel", (L, D, 0.05), M((0, -D / 2 - 0.1, 0.05)))
    for s in (0, 1):
        k.box("Steel", (L, 0.05, 0.3), M((0, -0.1 - s * D, 0.18)))
    for i in range(9):
        k.box("Steel", (0.06, D, 0.05), M((-L / 2 + 1 + i * 1.75, -D / 2 - 0.1, 0.1)))
    for x in (-6, 0, 6):
        k.prism("DarkMetal", [(0, 0), (0.0, -0.08), (-(D + 0.2), -0.08), (-(D + 0.2), 0), (-0.15, 0.8), (0, 0.8)], 0.12,
                M((x, 0, 0), (0, 0, -90)), bevel=0.01)
    for c in range(6):
        y = -0.3 - c * 0.17
        r = 0.06 + (c % 3) * 0.015
        pts = [(-L / 2, y, 0.16 + r), (L / 2, y + g.uniform(-0.05, 0.05), 0.16 + r)]
        k.tube("Rubber" if c != 2 else "Copper", pts, r, seg=6)
    k.tube("Rubber", [tuple(v) for v in sag((-3.2, -1.25, 0.25), (2.8, -1.25, 0.25), 1.6, 12)], 0.07, seg=6)
    k.export()


def notice():
    """A framed notice board: timetable sheets, a torn line map, a hazard plate under it."""
    reset()
    k = Kit("Station_Notice", 13)
    W, H, z0 = 4.4, 3.0, 3.2
    k.box("Housing", (W, 0.15, H), M((0, -0.075, z0 + H / 2)), bevel=0.04)
    k.box("DarkMetal", (W - 0.3, 0.05, H - 0.3), M((0, -0.16, z0 + H / 2)))
    k.bill("R2", W - 0.6, 0.6, M((0, -0.2, z0 + H - 0.55)), nx=3, ny=1)
    for i, cell in enumerate(("P1", "P7", "NEWS")):
        k.bill(cell, 1.0, 1.4, M((-1.3 + i * 1.3, -0.2 - i * 0.003, z0 + 1.0), (0, i * 3 - 3, 0)), curl=0.12, wave=0.02, seed=i)
    k.box("Glass", (W - 0.35, 0.03, H - 0.35), M((0, -0.26, z0 + H / 2)))
    k.box("Hazard", (1.4, 0.04, 0.5), M((0, -0.03, z0 - 0.6)), bevel=0.01)
    speck(k)
    k.export()


def stain(n):
    """Grime on a wall: dark runs down from a leaking joint, a tide line along the foot, mineral bloom. Flat sheets
    a hair off the wall (no collision)."""
    reset()
    k = Kit(f"Station_Stain_{n}", 20 + n)
    g = k.rng
    W = 6 + n * 2
    for i in range(4 + n * 2):                                                              # runs
        x = g.uniform(-W / 2, W / 2)
        top = g.uniform(5.5, 8.5)
        w = g.uniform(0.15, 0.6)
        k.box("Burnt", (w, 0.01, top - 0.3), M((x, -0.01 - i * 0.002, (top + 0.3) / 2)), dent=0.0)
        k.box("Burnt", (w * 2.2, 0.01, 0.5), M((x, -0.012 - i * 0.002, top), (0, g.uniform(-10, 10), 0)))
    k.box("DarkConcrete", (W, 0.01, 0.9), M((0, -0.008, 0.45)))                          # tide line
    for i in range(3 + n):
        k.box("Plaster", (g.uniform(0.6, 1.6), 0.01, g.uniform(0.3, 0.8)), M((g.uniform(-W / 2, W / 2), -0.02, g.uniform(1.0, 3.5)), (0, g.uniform(-20, 20), 0)))
    k.export()


BUILDS = {
    "Trough": trough, "Cage": cage, "Bench": bench, "Bin": bin_, "Turnstile": turnstile, "Track": track,
    "ThirdRail": third_rail, "Booth": booth, "Pipes": pipes, "Tray": tray, "Notice": notice,
    "Stain_1": lambda: stain(1), "Stain_2": lambda: stain(2), "Stain_3": lambda: stain(3),
}
for name, fn in BUILDS.items():
    if not WANT or name in WANT:
        fn()
