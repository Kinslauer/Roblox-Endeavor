# The Garand pattern rifle: the M1 (en-bloc clip, eight rounds) and its box-magazine descendant, the M14. From the
# parts library (gunparts.py). Inches; Y forward, Z up, X right; bore on Z 0; the trigger's face at Y -2.15 and the
# stock's wrist (the model's origin) at Y -4.4 stay where they were; everything else is laid out from the real
# measurements below (2026-12-19, "accurate rifle models").
# Components: Receiver = receiver, bolt, operating rod handle, trigger group, the stock, the magazine;
# Barrel = barrel, front handguard, gas cylinder, front sight (the M1's); Muzzle = gas cylinder lock / flash suppressor
# (the M14's carries its front sight).
# Options: barrel (inches), mag (True = the M14's 20-round box and receiver), hider (the M14's flash suppressor).
#
# Real measurements, inches. Published: M1 overall 43.5, barrel 24, sight radius 28; M14 overall 44.3, barrel 22, sight
# radius 678 mm (26.7); M1A overall 44.33. Derived from those: the M1's front sight 0.6 behind its muzzle, so the rear
# sight sits 4.6 behind the bolt face, on the receiver's bridge, with the heel 3 inches further back over the trigger
# guard (receiver 9.4 long), which leaves the M1 a 13.35-inch pull (the sights were moved later by the photo checks); the M14's
# front sight on its flash suppressor 0.6 ahead of the muzzle, the suppressor 2.6 past it, its bolt face 0.5 further
# back than the M1's (the .308 is half an inch shorter than the .30-06).
import math
from gunparts import Part, platform, rounded, T, RY

OY, OZ = -4.4, -1.55                         # the stock's wrist, where the hand closes: the model's origin
RS = -1.2                                    # the rear sight's aperture, 0.95 ahead of the trigger (the M1; photo)
RS14 = -1.4                                  # the M14's, 0.75 further back (photo check)
HIDE = 3.5                                   # how far the M14's flash suppressor reaches past the muzzle (photo check)
FS14 = -0.15                                 # the M14's front sight, on the suppressor's back end, from the muzzle
SIGHT = 1.3                                  # sight line over the bore
Y0 = -3.65                                   # the receiver's heel, over the trigger guard (receiver 9.4 long)
# Photo check (2026-12-19, Wikimedia side views of an M1 and an M14 laid over the model at the same overall length): the
# wrist drops into a half pistol grip behind the trigger guard (its belly 3.85 under the bore), the comb stays under the
# bore line, the M14's butt is taller.
# Second photo check (2026-12-19, a museum M14 and an M1A National Match, measured from the trigger with the sight
# radius as the scale; the M1 photo again): the trigger guard runs from 1.0 behind the trigger to 1.35 ahead of it
# (the safety at its front), the M14's magazine starts 3.0 ahead of the trigger and is 3.1 long with straight edges,
# the M14's stock ends and its gas cylinder starts 0.9 further back, the M1's front sight stands 1.45 behind the
# muzzle on the gas cylinder (sight radius 27.7 on the photo, against the published 28).
M1FS = -1.45                                 # the M1's front sight post, from the muzzle

def frame(o):
    """(receiver ring face, bolt face, butt) for the M1 or the M14 family."""
    if o.get("mag"):
        return 5.25, 3.45, -15.35            # M14: tip (25.45 + HIDE) - 44.3 (photo check: a 13.2 pull, not 14.1)
    return 5.75, 3.95, -15.5                 # M1: tip (27.95 + 0.05) - 43.5

def muzzle(o):
    return frame(o)[1] + o.get("barrel", 24.0)

def stock_front(o):
    """Where the stock ends: at the lower band (M1) or at the front band behind the gas cylinder (M14); from the
    standard barrel's muzzle, so the shorter and longer barrels share the one stock."""
    BF = frame(o)[1]
    return BF + 22.0 - 8.35 if o.get("mag") else BF + 24.0 - 13.0

NAMES = {1: "Receiver", 2: "Bolt", 3: "Operating rod", 4: "Rear sight", 5: "Trigger housing", 6: "Trigger guard",
         7: "Trigger", 8: "Safety", 9: "Stock", 10: "Butt plate", 11: "Rear handguard", 12: "Stock ferrule",
         13: "Clip latch", 14: "Magazine", 15: "Barrel", 16: "Front handguard", 17: "Lower band", 18: "Gas cylinder",
         19: "Front sight", 20: "Gas cylinder lock", 21: "Flash suppressor", 22: "Stacking swivel", 23: "Sling swivel",
         24: "Follower", 25: "Operating rod spring", 26: "Hammer"}

VARIANTS = {
    "Garand": dict(barrel=24.0, chart=True, title="GARAND PATTERN RIFLE  -  26 PARTS"),
    "GarandShort": dict(barrel=18.0),
    "GarandLong": dict(barrel=27.0),
    "M14": dict(barrel=22.0, mag=True, hider=True),
    "M14Short": dict(barrel=18.0, mag=True, hider=True),
    "M14Long": dict(barrel=26.0, mag=True, hider=True),
    "M1A": dict(chart=True, title="M1A", barrel=22.0, mag=True, hider=True, synthetic=True),     # the same action in a black synthetic stock
}
COMPONENTS = {"Body": "Receiver", "Carrier": "Receiver", "Trigger": "Receiver", "Magazine": "Receiver", "Stock": "Receiver",
              "Barrel": "Barrel", "Muzzle": "Muzzle"}

def anchors(o):
    MU = muzzle(o)
    BF = frame(o)[1]
    return {"Muzzle": (0, MU - 0.7, 0), "Optic": (0, BF - 1.8, 0.95), "Under": (0, 9.0, -1.35),
            "MuzzleEnd": (0, MU + (HIDE if o.get("hider") else 0.05), 0)}

def marks(o):
    MU = muzzle(o)
    return {"bolt_face": frame(o)[1], "muzzle": MU, "rear_sight": (RS14 if o.get("mag") else RS, SIGHT),
            "front_sight": (MU + FS14 if o.get("hider") else MU + M1FS, SIGHT), "trigger": -2.15,
            "device_tip": MU + (HIDE if o.get("hider") else 0.05)}

@platform("garand", "Rifle", VARIANTS, origin=(0, OY, OZ))
def build(o):
    box = o.get("mag", False)
    Y1, BF, BUTT = frame(o)
    RS = RS14 if o.get("mag") else globals()["RS"]
    MU = muzzle(o)
    ST1 = stock_front(o)
    P = []
    def part(n, mat, group, ex, hidden=False, label=None):
        p = Part(n, NAMES[n], mat, group, explode=ex, hidden=hidden, label=label)
        P.append(p)
        return p

    # ---------------------------------------------------------------- receiver and what rides on it
    r = part(1, "Gunmetal", "Body", (0, 0, 2.5))
    r.side([(Y0, -0.75), (Y1, -0.75), (Y1, 0.55), (BF - 0.1, 0.6), (RS + 0.9, 0.5), (RS + 0.55, 0.85), (Y0, 0.85)], 1.25, bev=0.06)
    r.span((-0.42, RS + 1.1, 0.1), (0.42, BF - 0.2, 0.9), cut=True)           # the open top the clip or the bolt shows through
    r.cyl(0.62, 0.7, (0, Y1 - 0.1, 0), seg=24)                               # the receiver ring
    b = part(2, "Gunmetal", "Carrier", (0, 0, 5.5))
    b.cyl(0.4, 3.2, (0, BF - 1.6, 0.12), seg=18)
    b.span((0.3, BF - 1.3, 0.0), (0.75, BF - 0.85, 0.25), bev=0.04)          # the bolt's right lug, in the rod's cam
    op = part(3, "Gunmetal", "Carrier", (2.5, 2, 2.5))
    # The rod belongs to the receiver, so its length is independent of the
    # selected barrel. Keep the visible handle above the stock line.
    op.box((0.24, ST1-BF+1.72, 0.35), (0.72, (ST1+BF-1.72)/2, 0.02), bev=0.058)
    op.side([(BF-1.45, -0.09), (BF-0.45, 0), (BF-0.53, 0.58), (BF-0.93, 0.65),
             (BF-1.13, 0.32)], 0.57, x=0.94, bev=0.066)
    op.cyl(0.176, 0.64, (1, BF-0.82, 0.48), axis="X", seg=16)
    for sx in (-1, 1):
        r.box((0.124, BF-RS-0.5, 0.15), (sx*0.63, (BF+RS)/2+0.29, 0.32), bev=0.032)
    rs = part(4, "Gunmetal", "Body", (0, -2, 5.0))
    rs.box((0.99, 1.53, 0.23), (0, RS, 0.85), bev=0.052)
    rs.box((0.29, 0.29, 0.31), (0, RS, 1.055), bev=0.035)
    rs.tube(0.194, 0.083, 0.15, (0, RS, SIGHT), seg=20)
    for sx in (-1, 1):
        rs.side([(RS-0.76, 0.74), (RS+0.68, 0.74), (RS+0.41, 1.25), (RS+0.12, 1.41),
                 (RS-0.29, 1.41)], 0.17, x=sx*0.4, bev=0.05)
        rs.cyl(0.315, 0.29, (sx*0.55, RS+0.06, 1.04), axis="X", seg=22)
        rs.cyl(0.207, 0.125, (sx*0.68, RS+0.06, 1.04), axis="X", seg=12)
        rs.cyl(0.076, 0.156, (sx*0.7, RS+0.06, 1.04), axis="X", seg=12)
    part(26, "Gunmetal", "Body", None, hidden=True).side([(-3.6, -1.3), (-3.1, -1.3), (-3.0, -0.6), (-3.5, -0.5)], 0.4, bev=0.02)

    # ---------------------------------------------------------------- trigger group (under the heel, back to the wrist)
    MW = BF - (2.6 if box else 3.3)                                          # the back of the magazine / clip
    th = part(5, "Gunmetal", "Body", (0, 0, -3.0))
    th.side([(-4.3, -0.75), (MW, -0.75), (MW, -1.5), (-1.2, -1.95), (-4.3, -1.75)], 0.8, bev=0.04)
    tg = part(6, "Gunmetal", "Body", (0, 0, -4.2))
    tg.side([(-3.25, -1.64), (-3.17, -2.35), (-2.95, -2.67), (-2.61, -2.79), (-1.17, -2.79),
             (-0.87, -2.61), (-0.71, -2.23), (-0.75, -1.7), (-0.94, -1.74), (-0.97, -2.32),
             (-1.21, -2.61), (-2.65, -2.61), (-2.95, -2.39), (-3.08, -1.64)], 0.49, bev=0.034)
    th.box((0.88, 1.49, 0.28), (0, 0, -1.72), bev=0.046)
    part(7, "Gunmetal", "Trigger", None).side(
        [(-2.7, -1.75), (-2.3, -1.75), (-2.15, -2.0), (-2.25, -2.45), (-2.38, -2.5), (-2.48, -2.1), (-2.7, -1.95)], 0.24, bev=0.025)
    part(8, "Gunmetal", "Body", None).side([(-1.3, -1.95), (-1.05, -1.95), (-0.95, -2.55), (-1.15, -2.6)], 0.2, bev=0.03)

    # ---------------------------------------------------------------- stock and furniture
    FUR = "Polymer" if o.get("synthetic") else "Wood"
    st = part(9, FUR, "Stock", (0, -3.0, -1.5))
    toe = -5.45 if box else -4.9
    # Cheek, wrist, palm swell and fore-end are separate cross sections
    # of one continuous stock. The front end is shared by all three barrels.
    sections = [(BUTT+0.19, 1.71, -0.95, toe), (BUTT+0.81, 1.77, -0.86, toe+0.05),
                (-8.36, 1.6, -0.49, -3.22), (-7.69, 1.53, -0.52, -3.09),
                (-6.94, 1.41, -0.95, -3.22), (-6.12, 1.49, -0.79, -3.71),
                (-5.63, 1.49, -0.6, -3.65), (-5.12, 1.43, -0.48, -3.14),
                (-4.21, 1.47, -0.31, -1.98), (-3.67, 1.63, -0.22, -1.73),
                (MW, 1.75, -0.21, -1.73), (BF+1, 1.78, -0.18, -1.58),
                (9, 1.69, -0.15, -1.39), (ST1, 1.42, -0.14, -1.16)]
    st.loft([[(x, y, (top+base)/2+z) for x, z in rounded(width, top-base, 0.62 if y < Y0 else 0.29, 5)]
             for y, width, top, base in sections])
    st.span((-0.63, Y0 + 0.1, -0.8), (0.63, Y1 + 0.2, 1.0), cut=True)        # the receiver's bed
    st.span((-0.41, -4.4, -2.2), (0.41, MW, -0.5), cut=True)                 # the trigger housing's mortise
    st.cyl(0.5, ST1 - Y1 + 1, (0, (Y1 + ST1) / 2, 0.0), cut=True)            # the barrel channel
    plate = part(10, "Gunmetal", "Stock", (0, -6.0, -1.5))
    plate.front([(x, z+(toe-0.95)/2) for x, z in rounded(1.76, -toe-0.86, 0.63)],
                0.29, y=BUTT+0.145, bev=0.041)
    if box:
        plate.box((1.15, 1.64, 0.16), (0, BUTT+0.86, -0.88), bev=0.048)
        plate.cyl(0.14, 1.48, (0, BUTT+0.4, -1.1), axis="X", seg=14)
    swivel = part(23, "Gunmetal", "Stock", None)
    swivel.box((0.56, 0.76, 0.32), (0, BUTT+2, toe+0.34), bev=0.058)
    swivel.tube(0.29, 0.216, 0.14, (0, BUTT+2, toe+0.025), axis="X", seg=16)
    rh = part(11, FUR, "Stock", (0, 3.0, 3.6))                                # the handguard over the barrel, receiver to band
    rh.loft([[(w*math.cos(i*math.pi/14), y, -0.17+h*math.sin(i*math.pi/14)) for i in range(15)]
             for y, w, h in ((Y1+0.17, 0.69, 0.81), (Y1+0.64, 0.83, 0.94),
                             (ST1-0.55, 0.71, 0.78), (ST1, 0.66, 0.72))])
    if o.get("synthetic"):
        for k in range(8):
            rh.box((2, 0.49, 0.205), (0, Y1+1.47+k*1.18, 0.22), cut=True)
    band = part(12, "Gunmetal", "Stock", (0, 7.0, -1.5))
    band.front([(x, z-0.33) for x, z in rounded(1.52, 1.91, 0.54)], 0.37, y=ST1, bev=0.046)
    band.box((0.62, 0.45, 0.32), (0, ST1+0.19, -1.24), bev=0.045)
    part(22, "Gunmetal", "Stock", None).tube(0.28, 0.22, 0.1, (0, ST1 + 0.3, -1.4), axis="X", seg=12)

    # ---------------------------------------------------------------- feed: the M1's clip stays inside; the M14's box hangs below
    if box:
        d = BF + 0.5                                                         # its front edge, 6.1 ahead of the trigger (photos)
        mg = part(14, "Gunmetal", "Magazine", (0, 0.5, -5.5))
        mg.side([(-3.1 + d, -1.43), (d, -1.43), (d, -5.65), (-3.1 + d, -5.92)], 0.95, bev=0.07)
        mg.box((1.08, 3.18, 0.28), (0, d-1.55, -1.84), bev=0.045)
        for k in range(4):
            mg.box((1.029, 0.204, 3.28), (0, d-0.38-k*0.78, -3.75), bev=0.056)
        mg.side([(-3.12 + d, -5.87), (0.02 + d, -5.6), (0.02 + d, -5.8), (-3.14 + d, -6.1)], 1.05, bev=0.04)
    else:
        part(14, "Gunmetal", "Magazine", (0, 0.5, 4.0), hidden=False).span((-0.38, BF - 2.9, 0.0), (0.38, BF - 0.3, 0.5), bev=0.05)   # the clip's top
        part(24, "Gunmetal", "Body", None, hidden=True).span((-0.35, BF - 2.8, -0.6), (0.35, BF - 0.4, -0.45))
    part(13, "Gunmetal", "Body", None).span((-0.74, MW - 0.4, -0.35), (-0.62, MW + 0.4, 0.05), bev=0.03)

    # ---------------------------------------------------------------- barrel group
    br = part(15, "Gunmetal", "Barrel", (0, 10, 1.5))
    br.tube(0.45, 0.15, 3.0, (0, Y1 + 1.5, 0), seg=24)
    br.tube(0.33, 0.15, MU - Y1 - 3.0, (0, (Y1 + 3.0 + MU) / 2, 0), seg=24)
    GL = 3.5 if box else 5.5                                                 # gas cylinder: under the barrel at the front
    GC0 = max(ST1+0.21, MU-8.2) if box else MU-GL
    if box:
        # On the short option the cylinder must clear the receiver's fixed fore-end.
        GL = min(GL, MU-GC0-0.74)
    if not box:
        HG0, HG1 = ST1 + 0.45, GC0 - 0.2
        if HG1 > HG0:
            fh = part(16, "Wood", "Barrel", (0, 10, 3.6))
            fh.front([(-0.62, -0.75), (0.62, -0.75), (0.68, 0.2), (0.42, 0.66), (-0.42, 0.66), (-0.68, 0.2)], HG1 - HG0, y=(HG0 + HG1) / 2, bev=0.12)
            fh.cyl(0.36, 60, (0, 0, 0), cut=True)
        part(17, "Gunmetal", "Barrel", (0, 8, 1.5)).tube(0.78, 0.4, 0.4, (0, ST1 + 0.3, -0.05), seg=20)
    else:                                                                    # the M14's front band, ahead of the stock
        part(17, "Gunmetal", "Barrel", (0, 8, 1.5)).tube(0.62, 0.36, 0.35, (0, GC0 - 0.2, -0.3), seg=20)
    gc = part(18, "Gunmetal", "Barrel", (0, 13, -1.5))
    gc.cyl(0.36, GL, (0, GC0 + GL / 2, -0.78), seg=18)
    for y in (GC0+0.18, GC0+GL-0.26):
        gc.cyl(0.419, 0.24, (0, y, -0.78), seg=20)
    gc.cyl(0.303, 0.23, (0, GC0+GL-0.074, -0.78), seg=8)
    gc.span((-0.2, GC0, -0.6), (0.2, GC0 + GL, 0.0), bev=0.03)
    gc.tube(0.45, 0.3, 1.0, (0, GC0 + GL - 0.5, 0), seg=18)
    if not o.get("hider"):                                                   # the M1's front sight, on the gas cylinder
        fs = part(19, "Gunmetal", "Barrel", (0, 15, 3.4))
        FS = MU + M1FS
        fs.side([(FS - 0.45, 0.3), (FS + 0.45, 0.3), (FS + 0.35, 0.75), (FS - 0.35, 0.75)], 0.75, bev=0.04)
        fs.span((-0.04, FS - 0.2, 0.75), (0.04, FS + 0.2, SIGHT), bev=0.01)
        for sx in (-1, 1):
            fs.side([(FS - 0.4, 0.7), (FS + 0.4, 0.7), (FS + 0.3, SIGHT + 0.05), (FS + 0.15, SIGHT + 0.15), (FS - 0.3, SIGHT - 0.1)],
                    0.08, x=sx * 0.33, bev=0.02)
    part(25, "Gunmetal", "Barrel", None, hidden=True).spring(0.2, 0.03, 8.0, 30, (0, Y1 + 5.0, -0.75))

    # ---------------------------------------------------------------- muzzle device (from MU - 0.7)
    MZ = MU - 0.7
    if o.get("hider"):                                                       # HIDE past the muzzle, the front sight on its back end
        md = part(21, "Gunmetal", "Muzzle", (0, 18, 1.5))
        HL = HIDE + 0.7
        md.tube(0.42, 0.17, HL, (0, MZ + HL / 2, 0), seg=20)
        md.box((0.34, 0.49, 0.52), (0, MZ+0.25, -0.5), bev=0.03)
        md.cyl(0.36, 0.5, (0, MZ + 0.25, -0.78), seg=14)                     # the bayonet lug's ring
        for k in range(5):
            md.box((0.13, 2.0, 0.6), (0, 0, 0), M=T(0, MZ + HL - 1.1, 0) @ RY(36 + 72 * k) @ T(0, 0, 0.4), cut=True)
        FS = MU + FS14
        md.side([(FS - 0.5, 0.3), (FS + 0.45, 0.3), (FS + 0.35, 0.75), (FS - 0.4, 0.75)], 0.6, bev=0.04)
        md.span((-0.04, FS - 0.18, 0.75), (0.04, FS + 0.18, SIGHT), bev=0.01)
        for sx in (-1, 1):
            md.side([(FS - 0.35, 0.7), (FS + 0.35, 0.7), (FS + 0.25, SIGHT + 0.05), (FS - 0.25, SIGHT + 0.05)], 0.08, x=sx * 0.27, bev=0.02)
    else:
        md = part(20, "Gunmetal", "Muzzle", (0, 18, 1.5))
        md.tube(0.42, 0.17, 0.75, (0, MZ + 0.375, 0), seg=20)
        md.cyl(0.4, 0.6, (0, MZ + 0.3, -0.78), seg=16)
        md.span((-0.2, MZ, -0.7), (0.2, MZ + 0.6, -0.1), bev=0.03)
    return P
