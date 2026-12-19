# The Kalashnikov pattern rifle (AK-47 / AKM), from the parts library (gunparts.py). Inches; Y forward, Z up, X right;
# bore on Z 0; the receiver runs from Y -6.5 (rear trunnion) to Y 3.7 (the face of the front trunnion), where the
# barrel length is measured from.
# Components (see gunparts.COMPONENTS): Receiver = receiver, cover, stock, grip, magazine, carrier, rear sight;
# Barrel = barrel, handguards, gas tube and block, front sight, cleaning rod; Muzzle = the device on the threads.
# Options: barrel (inches), brake ("slant" AKM, "nut" AK-47), ribbed (AKM's stamped cover and magazine ribs).
import math
from gunparts import Part, platform, T, RX, RY, RZ, I4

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
    BL = o.get("barrel", 16.3)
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
    for sx in (-1, 1):                                                       # the dimple over the magazine well
        r.span((sx * 0.66 - 0.03, 0.4, -1.0), (sx * 0.66 + 0.03, 2.2, -0.55), cut=True)
    for y in (-0.9 + DT, -1.75 + DT, -0.2 + DT):                             # axis pins and rivets
        r.rod(0.07, (-0.67, y, -0.95), (0.67, y, -0.95), seg=8)
    part(3, "Gunmetal", "Body", (0, -2.5, 0)).span((-0.62, Y0 - 0.05, -1.65 + LZ), (0.62, Y0 + 1.1, 0.4), bev=0.04)
    c = part(2, "Gunmetal", "Body", (0, 0, 4.2))
    CL = Y1 - 0.45 - (Y0 + 0.1)                                              # the cover runs up to the rear sight block
    CT = COVER[RK]
    c.front([(-0.66, 0.3), (0.66, 0.3), (0.66, CT - 0.4), (0.45, CT), (-0.45, CT), (-0.66, CT - 0.4)], CL, y=Y0 + 0.1 + CL / 2, bev=0.05)
    if o.get("ribbed", True):                                                # the stamped cover's cross ribs
        for k in range(4):
            c.span((-0.5, -5.2 + k * 1.5, CT - 0.02), (0.5, -5.0 + k * 1.5, CT + 0.04), bev=0.02)
    c.span((0.6, -0.5, 0.3), (0.75, 1.6, 0.7), cut=True)                     # the charging handle's slot
    t = part(4, "Gunmetal", "Body", (0, 2.5, 2.2))                           # the rear sight block rises to carry the leaf
    t.side([(Y1 - 0.45, 0.2), (Y1 + 2.3, 0.2), (Y1 + 2.3, 0.75), (Y1 + 1.9, 1.05), (Y1 + 1.2, 1.3), (Y1 + 0.5, 1.5), (Y1 - 0.2, 1.5),
            (Y1 - 0.45, 1.2)], 1.1, bev=0.05)
    lf = part(5, "Gunmetal", "Body", (0, 2.5, 4.0))                          # the leaf: hinged at the block's front, its notch at the back
    lf.side([(RSY - 0.12, 1.45), (Y1 + 2.0, 1.35), (Y1 + 2.0, 1.55), (RSY + 0.3, 1.72), (RSY + 0.15, SIGHT + 0.12),
             (RSY - 0.12, SIGHT + 0.12)], 0.5, bev=0.02)
    lf.span((-0.06, RSY - 0.3, SIGHT), (0.06, RSY + 0.25, SIGHT + 0.4), cut=True)
    s = part(10, "Gunmetal", "Body", None)                                   # selector: the long stamped lever on the right
    s.side([(-4.3, -0.25), (-0.8, -0.55), (-0.75, -0.85), (-1.6, -0.9), (-4.3, -0.5)], 0.06, x=0.69, bev=0.015)
    s.span((0.66, -1.05, -0.95), (0.9, -0.75, -0.75), bev=0.03)

    # ---------------------------------------------------------------- carrier group
    bc = part(6, "Gunmetal", "Carrier", (0, 0, 7.0))
    bc.span((-0.42, -3.2, 0.22), (0.42, 1.5, 0.8), bev=0.06)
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
    g.span((-0.3, -1.95 + DT, -2.85 + LZ), (0.3, 0.3 + DT, -2.75 + LZ), bev=0.03)
    g.span((-0.3, 0.18 + DT, -2.85 + LZ), (0.3, 0.3 + DT, -1.7 + LZ), bev=0.03)
    part(13, "Gunmetal", "Body", None).side([(-0.5, -1.4), (-0.15, -1.4), (-0.2, -2.2), (-0.45, -2.45), (-0.55, -2.3), (-0.4, -2.1)],
                                            0.3, bev=0.03)                   # the magazine catch, right behind the magazine
    GM = T(0, OY, OZ) @ RX(-22)
    gr = part(14, "Polymer" if o.get("ribbed", True) else "Wood", "Body", (0, -1.5, -3.2))
    gr.side([(-0.6, 0.12), (0.62, 0.12), (0.7, -0.6), (0.62, -1.6), (0.72, -3.25), (0.55, -4.02), (-0.62, -4.07), (-0.8, -3.4),
             (-0.72, -0.4)], 0.95, bev=0.14, M=GM)
    part(15, "Gunmetal", "Body", None, hidden=True).rod(0.08, (0, OY, OZ - 0.3), (0, OY - 1.4, OZ - 3.8), seg=8)

    # ---------------------------------------------------------------- stock
    SL = STOCK[o.get("stock", "AK")]
    BT, BB = BUTT[RK]
    st = part(16, "Wood", "Stock", (0, -5.0, 0))
    st.side([(Y0 + 0.9, 0.2), (Y0 - 1.0, 0.25 + BT * 0.33), (Y0 - SL + 0.3, BT), (Y0 - SL + 0.2, BB), (Y0 - SL + 1.3, BB - 0.05),
             (Y0 - 2.4, -1.75 - (BB + 5.0) * 0.374), (Y0 + 0.9, -1.6)], 1.25, bev=0.2)
    part(17, "Gunmetal", "Stock", (0, -8.0, 0)).span((-0.66, Y0 - SL, BB - 0.08), (0.66, Y0 - SL + 0.25, BT + 0.05), bev=0.06)
    part(29, "Gunmetal", "Stock", None).tube(0.32, 0.26, 0.12, (-0.68, Y0 - 6.5, -2.6), axis="X", seg=14)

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
    mg.side(front + back[::-1], 0.9, bev=0.06)
    if o.get("ribbed", True) and not m74:
        for k in (3, 5, 7):
            (bx, bz), (fx, fz) = back[k], front[k]
            for sx in (-1, 1):
                mg.rod(0.05, (sx * 0.46, bx + 0.25, bz), (sx * 0.46, fx - 0.25, fz), seg=6)
    mg.side([(back[-1][0] - 0.1, back[-1][1] + 0.1), (front[-1][0] + 0.12, front[-1][1] + 0.12),
             (front[-1][0] + 0.1, front[-1][1] - 0.12), (back[-1][0] - 0.15, back[-1][1] - 0.14)], 1.0, bev=0.04)
    mg.span((-0.2, front[0][0] - 0.1, -1.35), (0.2, front[0][0] + 0.25, -1.1), bev=0.03)    # the front lug

    # ---------------------------------------------------------------- barrel group
    b = part(19, "Gunmetal", "Barrel", (0, 9, 2.0))
    b.tube(0.36, 0.15, 1.0, (0, Y1 + 0.5, 0), seg=24)
    MU = muzzle(o)
    b.tube(0.3, 0.15, MU - 0.6 - Y1 - 1.0, (0, (Y1 + 1.0 + MU - 0.6) / 2, 0), seg=24)
    b.cyl(0.27, 0.6, (0, MU - 0.3, 0), seg=18)                                # the threads under the device
    HG0, HG1 = Y1 + 0.3, Y1 + 6.5                                            # handguards
    lh = part(20, "Wood", "Barrel", (0, 6, -1.6))
    lh.front([(-0.72, 0.1), (-0.72, -0.5), (-0.5, -0.95), (0.5, -0.95), (0.72, -0.5), (0.72, 0.1)], HG1 - HG0, y=(HG0 + HG1) / 2, bev=0.1)
    for sx in (-1, 1):                                                       # the palm swell
        lh.span((sx * 0.7 - 0.12, HG0 + 1.2, -0.62), (sx * 0.7 + 0.12, HG1 - 0.9, -0.2), bev=0.1)
    uh = part(21, "Wood", "Barrel", (0, 6, 4.4))
    UH = Y1 + 2.35                                                           # the upper handguard starts at the rear sight block
    uh.front([(-0.55, 0.45), (0.55, 0.45), (0.62, 1.05), (0.4, COVER[RK] + 0.25), (-0.4, COVER[RK] + 0.25), (-0.62, 1.05)], HG1 - UH,
             y=(UH + HG1) / 2, bev=0.1)
    GB = min(Y1 + 8.8, MU - 4.2)                                             # gas block (a short barrel keeps room for the sight)
    gt = part(22, "Gunmetal", "Barrel", (0, 6, 3.2))
    gt.tube(0.35, 0.29, GB - UH - 0.1, (0, (UH + GB) / 2, GT), seg=18)
    gb = part(23, "Gunmetal", "Barrel", (0, 9, 3.4))
    gb.side([(GB - 0.2, 0.25), (GB + 1.3, 0.25), (GB + 1.3, 0.5), (GB + 0.5, GT + 0.33), (GB - 0.2, GT + 0.33)], 0.72, bev=0.05)
    gb.cyl(0.4, 1.3, (0, GB + 0.55, 0), seg=18)
    hr = part(24, "Gunmetal", "Barrel", (0, 9, -1.6))
    hr.span((-0.6, HG1 - 0.05, -0.85), (0.6, HG1 + 0.4, 0.6), bev=0.05)
    FS = MU - POST - 0.65                                                    # front sight block: its post POST behind the muzzle
    fs = part(25, "Gunmetal", "Barrel", (0, 12, 3.4))
    fs.cyl(0.4, 1.0, (0, FS + 0.55, 0), seg=18)                               # the ring stops short of the muzzle device
    fs.side([(FS + 0.1, 0.3), (FS + 1.05, 0.3), (FS + 0.95, 1.2), (FS + 0.35, 1.2)], 0.4, bev=0.04)
    for sx in (-1, 1):                                                       # the sight's protecting ears, round the post's tip
        fs.side([(FS + 0.3, 1.15), (FS + 1.0, 1.15), (FS + 0.85, SIGHT + 0.05), (FS + 0.45, SIGHT + 0.05)], 0.09, x=sx * 0.3, bev=0.02)
    part(26, "Gunmetal", "Barrel", None).cyl(0.05, SIGHT - 1.15, (0, FS + 0.65, (SIGHT + 1.15) / 2), axis="Z", seg=8)
    part(27, "Gunmetal", "Barrel", (0, 9, -2.6)).rod(0.09, (0, HG1 + 0.3, -0.52), (0, MU - 1.4, -0.52), seg=8)

    # ---------------------------------------------------------------- muzzle device (on the threads, Y1 + BL - 0.6)
    MZ = MU - 0.6
    md = part(28, "Gunmetal", "Muzzle", (0, 15, 2.0))
    if o.get("brake") == "74":                                               # the long two-chamber brake
        md.tube(0.34, 0.16, 0.9, (0, MZ + 0.45, 0), seg=18)
        md.tube(0.44, 0.17, 2.4, (0, MZ + 2.1, 0), seg=20)
        md.span((-0.6, MZ + 1.2, -0.13), (0.6, MZ + 2.0, 0.13), cut=True)     # the side ports
        md.span((-0.13, MZ + 2.3, 0.1), (0.13, MZ + 2.9, 0.6), cut=True)      # the top vents
    elif o.get("brake", "slant") == "slant":
        md.side([(MZ, -0.36), (MZ + 0.85, -0.36), (MZ + 1.3, 0.2), (MZ + 1.08, 0.36), (MZ, 0.36)], 0.72, bev=0.06, M=T(0, 0, 0))
        md.cyl(0.17, 3.0, (0, MZ + 0.8, 0), seg=12, cut=True)
    else:
        md.tube(0.36, 0.16, 0.9, (0, MZ + 0.45, 0), seg=18)
    return P
