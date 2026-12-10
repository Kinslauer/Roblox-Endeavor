# Accessories any long gun can take, each on its own origin so the game can put it on any gun (gunparts.py):
#   Suppressor, Compensator: the origin is the start of the muzzle threads, the bore runs +Y.
#   ScopePSO (side-rail 4x), ScopeColt (3x): the origin is under the mount, on the receiver's top.
#   Foregrip: the origin is its top, under the handguard.
#   HoloBox (a box holographic sight, 2026-12-10, after Andy's reference clip): the origin is under the mount.
import math
from gunparts import Part, platform, suppressor, rounded, T, RX, RY, RZ, I4

VARIANTS = {"Suppressor": dict(kind="can"), "Compensator": dict(kind="comp"), "ScopePSO": dict(kind="scope", length=6.2, bell=0.62),
            "ScopeColt": dict(kind="scope", length=5.4, bell=0.5, low=True), "Foregrip": dict(kind="grip"), "HoloBox": dict(kind="holo")}
COMPONENTS = {"Acc": "Acc", "AccLens": "Acc"}

def anchors(o):
    return {}

@platform("acc", "Rifle", VARIANTS, origin=(0, 0, 0))
def build(o):
    k = o["kind"]
    if k == "can":
        p = suppressor("A1", 0.0, 0.0, length=7.0, r=0.72, group="Acc")
        return [p]
    if k == "comp":
        p = Part("A2", "Compensator", "Gunmetal", "Acc", explode=(0, 0, 0))
        p.tube(0.44, 0.17, 2.4, (0, 1.2, 0), seg=20)
        for i in range(3):
            for sx in (-1, 1):
                p.box((0.5, 0.32, 0.5), (sx * 0.4, 0.75 + i * 0.6, 0.12), cut=True)       # side ports
        p.box((0.3, 1.6, 0.5), (0, 1.3, 0.42), cut=True)                                   # the top slot
        return [p]
    if k == "scope":
        L, bell = o["length"], o["bell"]
        up = 0.75 if o.get("low") else 1.0
        body = Part("A3", "Scope", "Gunmetal", "Acc", explode=(0, 0, 0))
        body.cyl(0.42, L - 2.2, (0, 0, up), seg=24)
        body.cyl(0.42, 1.1, (0, L / 2 - 0.55, up), seg=24, r2=bell)                        # objective bell
        body.cyl(bell * 0.92, 1.1, (0, -L / 2 + 0.55, up), seg=24, r2=0.42)                # eyepiece
        body.cyl(0.2, 0.3, (0, 0.2, up + 0.5), axis="Z", seg=14)                           # elevation drum
        body.cyl(0.2, 0.3, (0.5, 0.2, up), axis="X", seg=14)                               # windage drum
        for y in (-0.9, 0.9):                                                              # rings and legs
            body.tube(0.5, 0.4, 0.35, (0, y, up), seg=20)
            body.span((-0.22, y - 0.17, 0.0), (0.22, y + 0.17, up - 0.38), bev=0.03)
        body.span((-0.3, -1.3, 0.0), (0.3, 1.3, 0.14), bev=0.03)                           # the base
        lens = Part("A3a", "Lens", "GlassDark", "AccLens", explode=(0, 0, 0), label="")
        lens.cyl(bell * 0.9, 0.05, (0, L / 2 - 0.05, up), seg=24)
        lens.cyl(bell * 0.8, 0.05, (0, -L / 2 + 0.05, up), seg=24)
        return [body, lens]
    if k == "holo":
        # a box holographic sight, round 2 (2026-12-10, Andy picked "gun look and sound" for the street): a low clamp
        # on the rail with its bar and two thumb nuts, a rounded housing with the battery across the front, a metal
        # hood with a rounded window, the front pane leaning back, side adjusters and three buttons on the back. The
        # height (0 to 2.7) and the window's middle (1.8) stay where the view model's OpticEye expects them.
        def at_z(pts, zc):
            return [(x, z + zc) for x, z in pts]
        body = Part("A5", "Holo", "Polymer", "Acc", explode=(0, 0, 0))
        body.front(at_z(rounded(1.0, 0.34, 0.06), 0.17), 3.4, y=-0.1, bev=0.03)             # rail base
        body.span((0.5, -1.2, 0.03), (0.66, 0.9, 0.31), bev=0.03)                           # clamp bar
        for y in (-0.75, 0.45):
            body.cyl(0.2, 0.22, (0.77, y, 0.17), axis="X", seg=10)                          # thumb nuts
            body.cyl(0.09, 0.08, (0.92, y, 0.17), axis="X", seg=10)
        rings = []
        for y, w, h in ((-1.95, 1.48, 0.6), (-1.86, 1.64, 0.7), (1.64, 1.64, 0.7), (1.75, 1.5, 0.6)):
            rings.append([(x, y, z + 0.65) for x, z in rounded(w, h, 0.14)])
        body.loft(rings)                                                                     # housing
        body.span((-0.72, -2.06, 0.4), (0.72, -1.9, 0.92), bev=0.05)                        # control panel
        for x in (-0.42, 0.0, 0.42):
            body.span((x - 0.15, -2.15, 0.5), (x + 0.15, -2.03, 0.82), bev=0.04)            # buttons
        for y in (-0.35, -0.95):
            body.cyl(0.13, 0.14, (0.86, y, 0.66), axis="X", seg=12)                         # windage / elevation
            body.span((0.92, y - 0.02, 0.56), (0.95, y + 0.02, 0.76), cut=True)            # screwdriver slots
        hood = Part("A5b", "Hood", "Gunmetal", "Acc", explode=(0, 0, 0))
        hood.front(at_z(rounded(1.86, 1.62, 0.3), 1.78), 2.5, y=0.3, bev=0.05)               # the hood
        hood.front(at_z(rounded(1.46, 1.22, 0.22), 1.8), 2.9, y=0.3, cut=True)               # its window
        hood.front(at_z(rounded(0.5, 0.18, 0.07), 2.6), 1.3, y=0.45, bev=0.03)              # top ridge (to 2.7)
        for sx in (-1, 1):
            hood.span((sx * 0.93 - 0.04, 1.2, 1.1), (sx * 0.93 + 0.04, 1.5, 2.45), bev=0.02)  # front side ribs
        hood.cyl(0.31, 0.22, (0.9, 1.15, 0.66), axis="X", seg=18)                           # battery cap
        hood.cyl(0.34, 0.07, (0.83, 1.15, 0.66), axis="X", seg=18)                          # cap ring
        for i in range(6):
            a = math.pi * i / 3
            hood.span((1.0, 1.15 + 0.3 * math.cos(a) - 0.04, 0.66 + 0.3 * math.sin(a) - 0.04),
                      (1.06, 1.15 + 0.3 * math.cos(a) + 0.04, 0.66 + 0.3 * math.sin(a) + 0.04))  # grip ribs
        lens = Part("A5a", "Lens", "GlassDark", "AccLens", explode=(0, 0, 0), label="")
        lens.box((1.46, 0.04, 1.22), (0, 0, 0), M=T(0, 1.45, 1.8) @ RX(-10))                # front pane, leaning back
        lens.box((1.46, 0.04, 1.22), (0, 0, 0), M=T(0, -0.85, 1.8))                         # rear pane
        return [body, hood, lens]
    p = Part("A4", "Foregrip", "Polymer", "Acc", explode=(0, 0, 0))
    p.span((-0.35, -0.7, -0.3), (0.35, 0.7, 0.0), bev=0.05)
    p.side([(-0.45, -0.25), (0.45, -0.25), (0.4, -1.6), (0.48, -2.9), (0.38, -3.3), (-0.38, -3.3), (-0.5, -2.9), (-0.42, -1.6)], 0.85, bev=0.16)
    return [p]
