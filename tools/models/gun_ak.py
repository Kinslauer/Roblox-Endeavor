# The Kalashnikov pattern rifle (AK-47 / AKM), from the parts library (gunparts.py). Inches; Y forward, Z up, X right;
# bore on Z 0; the receiver runs from Y -6.5 (rear trunnion) to Y 3.7 (the face of the front trunnion), where the
# barrel length is measured from.
# Components (see gunparts.COMPONENTS): Receiver = receiver, cover, stock, grip, magazine, carrier, rear sight;
# Barrel = barrel, handguards, gas tube and block, front sight, cleaning rod; Muzzle = the device on the threads.
# Options: barrel (inches), brake ("slant" AKM, "nut" AK-47), ribbed (AKM's stamped cover and magazine ribs).
import math
from gunparts import Part, platform, rounded, T, RX

OY, OZ = -4.1, -1.5                          # the top of the pistol grip: the model's origin
Y0, Y1 = -6.5, 3.7

# Real measurements (2026-12-19, "accurate rifle models"), inches. Published: AKM overall 880 mm (34.6), barrel 415 mm
# (16.3), sight radius 378 mm (14.9), sight line 48.5 mm (1.9) over the bore; AK-47 overall 870 mm (34.3); AK-74 943 mm
# (37.1). Derived: the bolt face 1.6 behind the front trunnion's face (the barrel's shank sits in it), the front sight
# post 1.2 behind the muzzle, the rear sight notch 14.9 behind that; the magazine well, trigger and grip 1.4 further back
# than before (the old layout gave a 15-inch pull), each stock as long as its overall length needs.
BF = Y1 - 1.6                                # the closed bolt's face: the barrel's length is measured from here
SIGHT = 1.9                                  # sight line over the bore
RSY = 3.4                                    # the rear sight's notch: the leaf's back end, over the front trunnion
# Photo check (2026-12-19, Wikimedia side views of an AK-47 type 2 and an AK-74, laid over the model at the same
# overall length): the rear sight block stands ahead of the receiver (its leaf reaches back to the notch at RSY), the
# upper handguard and gas block sit 1-1.5 further forward, the front sight post 0.85 behind the muzzle, the magazine
# hangs about 1.3 longer and the pistol grip is longer and more raked (the stocks matched once the photo was levelled on
# its receiver). The photos put
# the sight radius at about 14.2 (the published 378 mm cannot fit between those parts on any of the photos).
POST = 0.85                                  # the front sight post, behind the muzzle
# Second photo check (2026-12-19, a level museum side view of an AKM, and the AK-47 photo levelled on its receiver top
# and barrel, -0.5 degrees, not -2 as before): the receiver, trigger guard and everything under it sit 0.3 higher on
# the bore (receiver -1.4 to the cover's top), the cover stands 1.3 (AKM) / 1.5 (milled AK-47) over the bore, the gas
# tube is fatter and higher, the grip and trigger sit 0.6 / 0.4 further back, the magazine leaves the well 1 inch
# further forward and curves tighter (two circles fitted to both photos' edges), and the AKM's stock is straighter
# than the AK-47's (top on the bore line, 3.85 deep at the butt).
BUTT = {"AK": (-0.05, -3.85), "AK47": (-0.75, -5.0), "AK74": (-0.05, -3.85)}   # the butt's top and bottom, per receiver
COVER = {"AK": 1.3, "AK47": 1.5, "AK74": 1.3}                                  # the cover's top over the bore
TS = -0.4                                    # the trigger, further back than the guard's DT
LZ = 0.3                                     # the receiver's underside and what hangs from it, raised by this
GT = 0.93                                    # the gas tube's axis over the bore
DT = -1.4                                    # the magazine well, trigger group and grip moved back by this
STOCK = {"AK": 9.0, "AK47": 9.1, "AK74": 9.5}    # butt plate behind the receiver's rear, per receiver
TIP = {"slant": 0.7, "nut": 0.3, "74": 2.7}      # how far each muzzle device reaches past the muzzle

NAMES = {1: "Receiver", 2: "Receiver cover", 3: "Rear trunnion", 4: "Front trunnion and rear sight block", 5: "Rear sight leaf",
         6: "Bolt carrier and piston", 7: "Charging handle", 8: "Bolt", 9: "Recoil spring and guide", 10: "Selector lever",
         11: "Trigger", 12: "Trigger guard", 13: "Magazine catch", 14: "Pistol grip", 15: "Grip screw", 16: "Buttstock",
         17: "Butt plate", 18: "Magazine", 19: "Barrel", 20: "Lower handguard", 21: "Upper handguard", 22: "Gas tube",
         23: "Gas block", 24: "Handguard retainer", 25: "Front sight block", 26: "Front sight post", 27: "Cleaning rod",
         28: "Muzzle device", 29: "Sling swivel", 30: "Hammer"}

VARIANTS = {
    "AK": dict(barrel=16.3, brake="slant", ribbed=True, chart=True, title="KALASHNIKOV PATTERN RIFLE  -  30 PARTS"),
    "AKShort": dict(barrel=12.4, brake="slant", ribbed=True),
    "AKLong": dict(barrel=23.2, brake="slant", ribbed=True),
    "AK47": dict(barrel=16.3, brake="nut", ribbed=False, stock="AK47"),
    "AK74": dict(chart=True, title="AK74", barrel=16.3, brake="74", ribbed=True, mag="74", stock="AK74"),      # 5.45: a straighter plastic magazine, a long brake
}
# which component each moving group belongs to (gunparts.export_components)
COMPONENTS = {"Body": "Receiver", "Carrier": "Receiver", "Trigger": "Receiver", "Magazine": "Receiver", "Stock": "Receiver",
              "Barrel": "Barrel", "Muzzle": "Muzzle"}

def muzzle(o):
    return BF + o.get("barrel", 16.3)

def anchors(o):
    MU = muzzle(o)
    return {"Muzzle": (0, MU - 0.6, 0), "Optic": (0, -2.6, 1.0), "Under": (0, Y1 + 3.4, -1.0),
            "MuzzleEnd": (0, MU + TIP[o.get("brake", "slant")], 0)}

def marks(o):
    MU = muzzle(o)
    return {"bolt_face": BF, "muzzle": MU, "rear_sight": (RSY, SIGHT), "front_sight": (MU - POST, SIGHT), "trigger": -0.45 + DT + TS,
            "device_tip": MU + TIP[o.get("brake", "slant")]}

@platform("ak", "Rifle", VARIANTS, origin=(0, OY, OZ))
def build(o):
    P = []
    def part(n, mat, group, ex, hidden=False, label=None):
        p = Part(n, NAMES[n], mat, group, explode=ex, hidden=hidden, label=label)
        P.append(p)
        return p

    # ---------------------------------------------------------------- receiver
    r = part(1, "Gunmetal", "Body", (0, 0, 0))
    RK = o.get("stock", "AK")
    r.side([(Y0, -1.7 + LZ), (Y1, -1.7 + LZ), (Y1, 0.4), (Y0, 0.4)], 1.3, bev=0.05)
    r.span((-0.48, -0.05, -1.9 + LZ), (0.48, 2.75, -0.6), cut=True)         # magazine well
    # Stamped dimples versus the long lightening recess on the milled receiver.
    stamped = o.get("ribbed", True)
    for sx in (-1, 1):
        w, h = (1.52, 0.42) if stamped else (3.28, 0.62)
        center = 1.34 if stamped else 1.57
        r.side([(center + y, -0.63 + z) for y, z in rounded(w, h, 0.18, 4)],
               0.17, x=sx * 0.67, cut=True)
    pins = [(-3.31, -0.86), (-2.26, -0.8), (-1.32, -0.66)]
    if stamped:
        pins += [(Y0 + 0.32, 0.07), (Y0 + 1.06, -0.76), (Y1 - 0.32, 0.05),
                 (Y1 - 1.02, 0.05), (Y1 - 0.44, -1.02)]
    for y, z in pins:
        r.cyl(0.095, 1.4, (0, y, z), axis="X", seg=12)
    part(3, "Gunmetal", "Body", (0, -2.5, 0)).span((-0.62, Y0 - 0.05, -1.65 + LZ), (0.62, Y0 + 1.1, 0.4), bev=0.04)
    c = part(2, "Gunmetal", "Body", (0, 0, 4.2))
    # A rolled crown with a sloping rear, a folded lower lip and, on the
    # stamped variants, reinforcing ribs wrapping all the way down the sides.
    CT = COVER[RK]
    def cover_ring(y, scale, relief=0):
        section = [(-0.655, 0.29), (0.655, 0.29)]
        for i in range(13):
            a = math.pi * i / 12
            section.append(((0.655 + relief) * math.cos(a),
                            0.39 + scale * (CT - 0.39 + relief) * (0.36 + 0.64 * math.sin(a))))
        return [(x, y, z) for x, z in section]
    rings = [cover_ring(Y0 + 0.04, 0.35), cover_ring(Y0 + 0.38, 0.82), cover_ring(Y0 + 0.8, 1)]
    if stamped:
        for y in (-5.16, -3.64, -2.12):
            rings.extend(cover_ring(y + d, 1, relief) for d, relief in
                         ((-0.14, 0), (-0.075, 0.067), (0.075, 0.067), (0.14, 0)))
    rings.extend([cover_ring(Y1 - 0.65, 1), cover_ring(Y1 - 0.38, 0.95)])
    c.loft(rings)
    c.box((1.39, 9.58, 0.11), (0, -1.57, 0.34), bev=0.025)
    c.box((0.42, 0.52, 0.31), (0, Y0 + 0.09, 0.68), bev=0.055)
    c.side([(-1.16, 0.24), (2.95, 0.24), (2.95, 0.92), (1.3, 0.92), (0.93, 0.65),
            (-1.03, 0.65)], 0.62, x=0.62, cut=True)
    t = part(4, "Gunmetal", "Body", (0, 2.5, 2.2))                           # the rear sight block rises to carry the leaf
    t.side([(Y1 - 0.45, 0.2), (Y1 + 2.3, 0.2), (Y1 + 2.3, 0.75), (Y1 + 1.9, 1.05), (Y1 + 1.2, 1.3), (Y1 + 0.5, 1.5), (Y1 - 0.2, 1.5),
            (Y1 - 0.45, 1.2)], 1.1, bev=0.05)
    lf = part(5, "Gunmetal", "Body", (0, 2.5, 4.0))                          # the leaf: hinged at the block's front, its notch at the back
    lf.side([(RSY - 0.12, 1.45), (Y1 + 2.0, 1.35), (Y1 + 2.0, 1.55), (RSY + 0.3, 1.72), (RSY + 0.15, SIGHT + 0.12),
             (RSY - 0.12, SIGHT + 0.12)], 0.5, bev=0.02)
    lf.span((-0.06, RSY - 0.3, SIGHT), (0.06, RSY + 0.25, SIGHT + 0.4), cut=True)
    lf.box((0.82, 0.32, 0.26), (0, RSY + 1.02, 1.58), bev=0.04)
    t.side([(Y1 + 1.28, 0.89), (Y1 + 2.16, 0.7), (Y1 + 2.1, 1.4),
            (Y1 + 1.86, 1.58), (Y1 + 1.56, 1.5)], 0.84, bev=0.055)
    t.cyl(0.115, 0.94, (0, Y1 + 1.84, 1.35), axis="X", seg=12)
    s = part(10, "Gunmetal", "Body", None)                                   # selector: the long stamped lever on the right
    s.cyl(0.23, 0.14, (0.69, -4.26, -0.36), axis="X", seg=18)
    s.cyl(0.11, 0.17, (0.7, -4.26, -0.36), axis="X", seg=10)
    s.side([(-4.3, -0.25), (-0.8, -0.55), (-0.75, -0.85), (-1.6, -0.9), (-4.3, -0.5)], 0.06, x=0.69, bev=0.015)
    s.span((0.66, -1.05, -0.95), (0.9, -0.75, -0.75), bev=0.03)

    # ---------------------------------------------------------------- carrier group
    bc = part(6, "Gunmetal", "Carrier", (0, 0, 7.0))
    bc.span((-0.42, -3.2, 0.22), (0.54, 1.5, 0.8), bev=0.06)
    bc.cyl(0.24, 8.0, (0, 1.5 + 4.0, GT), seg=14)                          # the piston rod, inside the gas tube
    h = part(7, "Gunmetal", "Carrier", (2.0, 0, 7.0))
    h.span((0.4, 0.55, 0.3), (1.25, 1.0, 0.55), bev=0.06)
    h.cyl(0.2, 0.5, (1.3, 0.78, 0.42), axis="X", seg=14)
    part(8, "Gunmetal", "Carrier", (0, 3, 7.0), hidden=True).cyl(0.35, 2.6, (0, BF - 1.3, 0.0), seg=14)
    part(9, "Gunmetal", "Carrier", None, hidden=True).spring(0.2, 0.03, 6.0, 24, (0, -3.2, 0.5))
    part(30, "Gunmetal", "Body", None, hidden=True).side([(-1.6 + DT, -1.0), (-1.1 + DT, -1.0), (-1.0 + DT, -0.4), (-1.5 + DT, -0.3)], 0.4, bev=0.02)

    # ---------------------------------------------------------------- trigger, guard, grip
    part(11, "Gunmetal", "Trigger", None).side([(y + DT + TS, z + LZ) for y, z in
        ((-0.95, -1.7), (-0.55, -1.7), (-0.42, -1.95), (-0.5, -2.45), (-0.62, -2.5), (-0.72, -2.1), (-0.95, -1.9))], 0.24, bev=0.025)
    g = part(12, "Gunmetal", "Body", (0, 0, -2.2))
    g.side([(-3.89, -1.34), (-3.63, -2.25), (-3.29, -2.55), (-1.16, -2.55),
            (-0.86, -2.26), (-0.79, -1.47), (-1.01, -1.47), (-1.06, -2.18),
            (-1.24, -2.41), (-3.2, -2.41), (-3.48, -2.15), (-3.69, -1.34)], 0.49, bev=0.027)
    g.box((0.7, 0.87, 0.31), (0, -0.75, -1.49), bev=0.045)
    g.cyl(0.12, 0.78, (0, -0.59, -1.6), axis="X", seg=12)
    part(13, "Gunmetal", "Body", None).side([(-0.5, -1.4), (-0.15, -1.4), (-0.2, -2.2), (-0.45, -2.45), (-0.55, -2.3), (-0.4, -2.1)],
                                            0.3, bev=0.03)                   # the magazine catch, right behind the magazine
    GM = T(0, OY, OZ) @ RX(-22)
    gr = part(14, "Polymer" if stamped else "Wood", "Body", (0, -1.5, -3.2))
    gr.loft([[(x, y + offset, z) for x, y in rounded(w, length, 0.29, 4)]
             for z, w, length, offset in ((0.38, 1.04, 1.36, 0), (-0.36, 1.08, 1.46, 0),
                 (-1.12, 1.0, 1.34, -0.06), (-2.85, 1.12, 1.53, -0.05),
                 (-3.7, 1.13, 1.57, 0), (-4.05, 0.99, 1.35, 0))], M=GM)
    if stamped:
        for sx in (-1, 1):
            gr.side([(-0.53, -0.74), (0.42, -0.83), (0.48, -3.51), (-0.56, -3.38)],
                    0.095, x=sx * 0.519, M=GM, bev=0.035)
    part(15, "Gunmetal", "Body", None, hidden=True).rod(0.08, (0, OY, OZ - 0.3), (0, OY - 1.4, OZ - 3.8), seg=8)

    # ---------------------------------------------------------------- stock
    SL = STOCK[RK]
    BT, BB = BUTT[RK]
    st = part(16, "Wood", "Stock", (0, -5.0, 0))
    # The comb steps up from a narrow wrist. Keep the AK-47's deeper drop.
    drop = -BT
    sections = [(-0.25, 1.14, 0.14, -1.33), (0.25, 1.25, 0.14, -1.48),
                (1.25, 1.15, -0.13 - drop * 0.31, -1.45 - drop * 0.48),
                (1.94, 1.22, -0.14 - drop * 0.42, -1.67 - drop * 0.6),
                (2.56, 1.33, 0.14 - drop * 0.51, -1.98 - drop * 0.71),
                (SL - 1.1, 1.55, BT + 0.04, BB + 0.09), (SL - 0.18, 1.51, BT, BB)]
    st.loft([[(x, Y0 - d, (top + bottom) / 2 + z) for x, z in rounded(w, top - bottom, w * 0.42, 5)]
             for d, w, top, bottom in sections])
    if RK == "AK74":
        for sx in (-1, 1):
            st.side([(Y0 - d, z) for d, z in ((3.1, -0.68), (8.91, -0.87),
                     (8.91, -1.67), (3.1, -1.13))], 0.41, x=sx * 0.76, cut=True)
    plate = part(17, "Gunmetal", "Stock", (0, -8.0, 0))
    plate.front([(x, (BT + BB) / 2 + z) for x, z in rounded(1.56, BT - BB + 0.08, 0.62, 5)],
                0.26, y=Y0 - SL + 0.13, bev=0.035)
    swivel = part(29, "Gunmetal", "Stock", None)
    swivel.box((0.13, 0.62, 0.28), (-0.73, Y0 - 6.5, -2.14), bev=0.045)
    swivel.tube(0.31, 0.24, 0.115, (-0.83, Y0 - 6.5, -2.48), axis="X", seg=16)

    # ---------------------------------------------------------------- magazine: thirty rounds on a curve
    m74 = o.get("mag") == "74"
    mg = part(18, "Polymer" if m74 else "Gunmetal", "Magazine", (0, 1.0, -5.0))
    front, back = [], []
    if m74:                                                                  # the AK-74's straighter magazine on one curve
        R = 21.0
        for k in range(11):
            th = 0.355 * k / 10
            by, bz = R * (1 - math.cos(th)), -0.9 - R * math.sin(th)
            back.append((by, bz))
            front.append((by + 2.85 * math.cos(th), bz + 2.85 * math.sin(th)))
    else:                                                                    # 7.62x39: back and front edges, circles fitted to the photos
        for k in range(11):
            u = k / 10
            fb = math.radians(177.9 + (243.4 - 177.9) * u)
            ff = math.radians(166.3 + (253.5 - 166.3) * u)
            back.append((7.3 + 7.28 * math.cos(fb), -1.17 + 7.28 * math.sin(fb)))
            front.append((6.5 + 4.01 * math.cos(ff), -1.85 + 4.01 * math.sin(ff)))
    # Sweep the shell, reinforcement and floorplate along the same curve.
    # This also keeps the pressed ribs on the surface through the tight bend.
    def band(k, start, end, width):
        by, bz = back[k]
        fy, fz = front[k]
        return [(x, by + t * (fy - by), bz + t * (fz - bz))
                for x, t in ((-width, start), (width, start), (width, end), (-width, end))]
    mg.loft([band(k, 0, 1, 0.45) for k in range(11)])
    mg.loft([band(k, -0.02, 1.02, 0.485) for k in range(3)])
    ribs = (0.09, 0.26, 0.43, 0.6, 0.77, 0.92) if stamped and not m74 else (0.08, 0.92)
    for t in ribs:
        mg.loft([band(k, t - 0.025, t + 0.025, 0.49) for k in range(2, 11)])
    by, bz = back[-1]
    fy, fz = front[-1]
    angle = math.atan2(fz - bz, fy - by)
    mg.box((1.03, math.hypot(fy - by, fz - bz) + 0.17, 0.19), (0, 0, 0), bev=0.04,
           M=T(0, (fy + by) / 2, (fz + bz) / 2) @ RX(math.degrees(angle)))
    mg.span((-0.2, front[0][0] - 0.1, -1.35), (0.2, front[0][0] + 0.25, -1.1), bev=0.03)    # the front lug

    # ---------------------------------------------------------------- barrel group
    b = part(19, "Gunmetal", "Barrel", (0, 9, 2.0))
    b.tube(0.36, 0.15, 1.0, (0, Y1 + 0.5, 0), seg=24)
    MU = muzzle(o)
    b.tube(0.3, 0.15, MU - 0.6 - Y1 - 1.0, (0, (Y1 + 1.0 + MU - 0.6) / 2, 0), seg=24)
    b.tube(0.27, 0.15, 0.6, (0, MU - 0.3, 0), seg=18)                                # the threads under the device
    HG0, HG1 = Y1 + 0.3, Y1 + 6.5                                            # handguards
    lh = part(20, "Wood", "Barrel", (0, 6, -1.6))
    # Carve the palm swell into the lower piece. Rolled ends and a pair of
    # scallops break the seam between the upper and lower wood.
    UH = Y1 + 2.35
    lower = [(Y1 - 0.1, 1.22, 0.09, -0.93), (HG0 + 0.3, 1.38, 0.1, -0.98),
             (UH - 0.35, 1.48, 0.14, -1.02), (UH + 0.5, 1.65, 0.21, -1.08),
             (HG1 - 1.26, 1.71, 0.21, -1.03), (HG1 - 0.48, 1.43, 0.21, -0.91),
             (HG1, 1.28, 0.19, -0.84)]
    lh.loft([[(x, y, (top + bottom) / 2 + z) for x, z in rounded(w, top - bottom, 0.32, 4)]
             for y, w, top, bottom in lower])
    uh = part(21, "Wood", "Barrel", (0, 6, 4.4))
    upper = [(UH - 0.06, 1.03, 1.36), (UH + 0.39, 1.29, 1.51),
             (HG1 - 0.71, 1.33, 1.53), (HG1 - 0.21, 1.08, 1.4)]
    uh.loft([[(x, y, (top + 0.26) / 2 + z) for x, z in rounded(w, top - 0.26, 0.38, 4)]
             for y, w, top in upper])
    for y in (UH + 1.16, HG1 - 1.32):
        vent = [(y + dy, 0.24 + dz) for dy, dz in rounded(1.17, 0.46, 0.21, 4)]
        for wood in (uh, lh):
            wood.side(vent, 2, cut=True)
    GB = min(Y1 + 8.8, MU - 4.2)                                             # gas block (a short barrel keeps room for the sight)
    gt = part(22, "Gunmetal", "Barrel", (0, 6, 3.2))
    gt.tube(0.35, 0.29, GB - UH - 0.1, (0, (UH + GB) / 2, GT), seg=18)
    for y in (UH, HG1 - 0.23):
        gt.cyl(0.575, 0.18, (0, y, GT), seg=18)
    gb = part(23, "Gunmetal", "Barrel", (0, 9, 3.4))
    gb.side([(GB - 0.2, 0.25), (GB + 1.3, 0.25), (GB + 1.3, 0.5), (GB + 0.5, GT + 0.33), (GB - 0.2, GT + 0.33)], 0.72, bev=0.05)
    gb.cyl(0.4, 1.3, (0, GB + 0.55, 0), seg=18)
    hr = part(24, "Gunmetal", "Barrel", (0, 9, -1.6))
    hr.box((1.36, 0.27, 1.25), (0, HG1 + 0.06, -0.3), bev=0.09)
    hr.cyl(0.43, 0.38, (0, HG1 + 0.19, 0), seg=18)
    gb.box((0.37, 0.42, 0.38), (0, GB + 0.21, -0.48), bev=0.04)
    FS = MU - POST - 0.65                                                    # front sight block: its post POST behind the muzzle
    fs = part(25, "Gunmetal", "Barrel", (0, 12, 3.4))
    fs.cyl(0.4, 1.0, (0, FS + 0.55, 0), seg=18)                               # the ring stops short of the muzzle device
    fs.side([(FS + 0.1, 0.3), (FS + 1.05, 0.3), (FS + 0.95, 1.2), (FS + 0.35, 1.2)], 0.4, bev=0.04)
    fs.box((0.36, 0.48, 0.35), (0, FS + 0.3, -0.45), bev=0.045)
    fs.cyl(0.185, 0.77, (0, FS + 0.65, 1.12), axis="X", seg=14)
    for sx in (-1, 1):
        fs.side([(FS + 0.3, 1.15), (FS + 1.0, 1.15), (FS + 0.85, SIGHT + 0.05), (FS + 0.45, SIGHT + 0.05)], 0.09, x=sx * 0.3, bev=0.02)
    part(26, "Gunmetal", "Barrel", None).cyl(0.05, SIGHT - 1.15, (0, FS + 0.65, (SIGHT + 1.15) / 2), axis="Z", seg=8)
    part(27, "Gunmetal", "Barrel", (0, 9, -2.6)).rod(0.09, (0, HG1 + 0.3, -0.52), (0, MU - 1.4, -0.52), seg=8)

    # ---------------------------------------------------------------- muzzle device (on the threads)
    MZ = MU - 0.6
    md = part(28, "Gunmetal", "Muzzle", (0, 15, 2.0))
    if o.get("brake") == "74":                                               # the long two-chamber brake
        md.tube(0.34, 0.16, 0.9, (0, MZ + 0.45, 0), seg=18)
        md.tube(0.44, 0.17, 2.4, (0, MZ + 2.1, 0), seg=20)
        md.span((-0.6, MZ + 1.2, -0.13), (0.6, MZ + 2.0, 0.13), cut=True)     # the side ports
        md.span((-0.13, MZ + 2.3, 0.1), (0.13, MZ + 2.9, 0.6), cut=True)      # the top vents
    elif o.get("brake", "slant") == "slant":
        md.tube(0.37, 0.19, 1.3, (0, MZ + 0.65, 0), seg=20)
        md.side([(MZ + 0.59, 0.49), (MZ + 1.46, -0.49), (MZ + 1.5, 0.49)], 1.0, cut=True)
    else:
        md.tube(0.36, 0.16, 0.9, (0, MZ + 0.45, 0), seg=18)
    return P
