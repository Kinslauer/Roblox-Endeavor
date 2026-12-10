# Accessories any long gun can take, each on its own origin so the game can put it on any gun (gunparts.py):
#   Suppressor, Compensator: the origin is the start of the muzzle threads, the bore runs +Y.
#   ScopePSO (side-rail 4x), ScopeColt (3x): the origin is under the mount, on the receiver's top.
#   Foregrip: the origin is its top, under the handguard.
#   HoloBox (a box holographic sight, 2026-12-10, after Andy's reference clip): the origin is under the mount.
import math
from gunparts import Part, platform, suppressor, T, RX, RY, RZ, I4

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
        # a box holographic sight: clamp, battery body, a hooded window with two panes, buttons on the back
        body = Part("A5", "Holo", "Polymer", "Acc", explode=(0, 0, 0))
        body.span((-0.5, -1.8, 0.0), (0.5, 1.6, 0.3), bev=0.04)                            # rail clamp
        body.span((0.5, -0.6, 0.05), (0.72, 0.4, 0.28), bev=0.04)                          # throw lever
        body.span((-0.82, -1.9, 0.3), (0.82, 1.7, 0.95), bev=0.12)                         # battery body
        body.cyl(0.28, 0.5, (0.85, -0.3, 0.62), axis="X", seg=16)                          # battery cap
        hood = (0.0, 0.25, 0.95 + 0.8)
        body.box((1.86, 2.5, 1.6), hood, bev=0.14)                                          # the hood
        body.box((1.5, 2.9, 1.24), (0.0, 0.25, hood[2] + 0.02), cut=True)                   # its window
        body.span((-0.82, -1.9, 0.95), (0.82, -1.0, 1.3), bev=0.08)                         # rear deck
        for x in (-0.3, 0.3):
            body.span((x - 0.16, -1.98, 0.5), (x + 0.16, -1.88, 0.8), bev=0.03)              # buttons
        body.span((-0.12, 0.9, hood[2] + 0.8), (0.12, 1.4, hood[2] + 0.9), bev=0.02)        # top ridge
        lens = Part("A5a", "Lens", "GlassDark", "AccLens", explode=(0, 0, 0), label="")
        lens.box((1.5, 0.05, 1.24), (0.0, 1.35, hood[2] + 0.02))
        lens.box((1.5, 0.05, 1.24), (0.0, -0.85, hood[2] + 0.02))
        return [body, lens]
    p = Part("A4", "Foregrip", "Polymer", "Acc", explode=(0, 0, 0))
    p.span((-0.35, -0.7, -0.3), (0.35, 0.7, 0.0), bev=0.05)
    p.side([(-0.45, -0.25), (0.45, -0.25), (0.4, -1.6), (0.48, -2.9), (0.38, -3.3), (-0.38, -3.3), (-0.5, -2.9), (-0.42, -1.6)], 0.85, bev=0.16)
    return [p]
