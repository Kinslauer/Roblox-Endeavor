"""The Front's two wood-stocked, fixed-magazine rifles. These remain whole
assets in the original +Y grip convention. Carrier and Trigger move in ViewGun.
"""
from gunparts import Part, platform, rounded


def wood(part, sections):
    part.loft([[(x, y, z+(top+bottom)/2) for x, z in rounded(w, top-bottom, w*0.375, 5)]
               for y, w, top, bottom in sections])


def hoop(part, y, z, w, height, length):
    part.front([(x, z+dz) for x, dz in rounded(w, height, 0.4, 4)], length, y=y, bev=0.035)


def tang_sight(part, y, z):
    part.side([(y-0.25, 0.18), (y+2.96, 0.23), (y+2.94, z-0.26),
               (y+2.56, z-0.15), (y+1.55, z-0.47), (y-0.15, z-0.43)], 0.89, bev=0.055)
    part.box((0.56, 2.78, 0.14), (0, y+1.21, z-0.211), bev=0.024)
    part.box((0.89, 0.36, 0.26), (0, y+1.39, z-0.2), bev=0.043)
    for sx in (-1, 1):
        part.box((0.207, 0.33, 0.26), (sx*0.196, y, z-0.09), bev=0.024)


@platform("classic", "Rifle", {"SKS": {}, "Mosin": {"bolt": True}}, origin=(0, -4.2, -1.52))
def build(o):
    bolt = o.get("bolt", False)
    butt, nose, end = (-16.1, 26.7, 32.2) if bolt else (-15.3, 15.45, 24.7)
    line = 0.98 if bolt else 1.29
    stock = Part(1, "Stock", "OldWood" if bolt else "Wood", "Stock")
    trim = Part(2, "Bands and furniture", "Gunmetal", "Stock")
    body = Part(3, "Receiver", "Gunmetal", "Body")
    action = Part(4, "Bolt", "Stainless", "Carrier")
    barrel = Part(5, "Barrel and sights", "Gunmetal", "Barrel")
    guard = Part(6, "Guard and fixed magazine", "Gunmetal", "Body")
    trigger = Part(7, "Trigger", "Gunmetal", "Trigger")
    # The Mosin's wrist runs straight into the belly. The carbine has a
    # steeper comb, a half grip and a shorter fore-end with a finger groove.
    toe = -5.33 if bolt else -4.41
    wrist = [(-8.29, 1.42, -0.72, -3.22), (-7.26, 1.28, -1.01, -2.93),
             (-5.34, 1.23, -0.68, -2.38)] if bolt else [
             (-8.1, 1.56, -0.32, -2.97), (-7.25, 1.41, -0.78, -2.82),
             (-6.11, 1.49, -0.59, -3.38), (-5.54, 1.41, -0.47, -3.17)]
    wood(stock, [(butt+0.18, 1.62, toe+4, toe), (butt+1, 1.68, toe+4.12, toe+0.16)]
         + wrist + [(-3.9, 1.41, -0.27, -1.79), (-2.33, 1.57, -0.19, -1.66),
                    (2.88, 1.64, -0.14, -1.62), (6.85, 1.55, -0.14, -1.45),
                    (nose-2, 1.37, -0.12, -1.19), (nose, 1.25, -0.15, -1.08)])
    hoop(trim, butt+0.12, toe+2, 1.65, 4.08, 0.24)
    for sx in (-1, 1):
        stock.side([(y+8.75, z-0.65) for y, z in rounded(8.95 if bolt else 7.33, 0.39, 0.18)],
                   0.46, x=sx*0.839, cut=True)
    trim.cyl(0.186, 1.78, (0, 3.53, -0.71), axis="X", seg=18)
    if bolt:
        for y, z in ((butt+3.05, -3.08), (19.1, -0.72)):
            trim.side([(y+u,z+v) for u,v in rounded(1.39,0.42,0.17)], 1.72, bev=0.032)
            for item in (trim, stock):
                item.side([(y+u,z+v) for u,v in rounded(1.11,0.245,0.11)], 2, cut=True)
    else:
        trim.box((0.44, 0.65, 0.32), (0, butt+2.52, -3.94), bev=0.035)
        trim.tube(0.28, 0.214, 0.14, (0, butt+2.52, -4.22), axis="X", seg=16)
    body.side([(-3.54, -0.43), (5.62, -0.43), (5.62, 0.42), (-2.93, 0.42),
               (-3.54, 0.14)], 1.29, bev=0.072)
    body.box((1.14, 3.67, 0.97), (0.2, 1.31, 0.38), cut=True)
    body.cyl(0.624, 1.72, (0, 4.1, 0), seg=24)
    action.cyl(0.422, 6.77, (0, 0, 0.087), seg=22)
    if bolt:
        action.cyl(0.497, 0.74, (0, -3.65, 0.09), seg=22)
        action.box((0.78, 0.87, 0.34), (0, -3.92, 0.38), bev=0.079)
        action.rod(0.124, (0.34, -0.54, 0.14), (2.03, -0.83, -0.23), seg=16)
        action.ball(0.344, (2.05, -0.83, -0.23), seg=16)
        body.cyl(0.57, 1.65, (0, -1.85, 0.045), seg=20)
    else:
        body.side([(-3.54, 0.12), (-3.21, 0.64), (-2.59, 0.81), (-0.39, 0.82),
                   (-0.21, 0.15)], 1.23, bev=0.13)
        body.cyl(0.113, 1.49, (0, -2.94, 0.13), axis="X", seg=14)
        action.box((0.98, 2.26, 0.57), (0, 0.81, 0.42), bev=0.116)
        action.cyl(0.151, 0.89, (0.81, 0.55, 0.41), axis="X", seg=16)
        action.cyl(0.268, 0.28, (1.32, 0.55, 0.41), axis="X", seg=18)
    guard.side([(-3.79, -1.51), (-3.31, -2.58), (-2.91, -2.83), (-1.33, -2.83),
                (-0.89, -2.53), (-0.71, -1.55), (-0.99, -1.55), (-1.13, -2.39),
                (-1.43, -2.64), (-2.86, -2.64), (-3.16, -2.39), (-3.51, -1.51)], 0.48, bev=0.033)
    trigger.side([(-2.76, -1.53), (-2.21, -1.53), (-2.44, -2.13),
                  (-2.19, -2.5), (-2.37, -2.46), (-2.65, -2.21)], 0.23, bev=0.028)
    mag = [(-0.94, -1.54), (3.33, -1.44), (3.12, -1.96), (0.14, -2.87),
           (-0.87, -2.73)] if bolt else [(-0.46, -1.49), (3.38, -1.41), (3.16, -2.12),
           (2.64, -2.64), (1.86, -3.08), (0.21, -3.48), (-0.34, -3.16)]
    guard.side(mag, 0.94, bev=0.095)
    guard.side(mag[2:] + [(y, z+0.14) for y, z in reversed(mag[2:])], 1.02, bev=0.025)
    guard.cyl(0.103, 1.082, (0, 2.75, -1.89), axis="X", seg=14)
    barrel.tube(0.349, 0.14, end-4.74, (0, (end+4.74)/2, 0), seg=24)
    tang_sight(barrel, 5.22 if bolt else 4.13, line)
    if bolt:
        wood(stock, [(8.16, 1.28, 0.54, -0.18), (12.31, 1.38, 0.58, -0.18),
                     (nose-0.16, 1.17, 0.45, -0.19)])
        for y in (8.23, 14.34, nose-2.15, nose-0.2):
            hoop(trim, y, -0.422, 1.56, 2.09 if y<16 else 1.86, 0.38)
        barrel.tube(0.459, 0.37, 0.48, (0, end-0.63, line), seg=24)
    else:
        barrel.cyl(0.304, 10.98, (0, 12.21, 0.65), seg=22)
        wood(stock, [(7, 1.23, 0.98, 0.16), (7.62, 1.37, 1.07, 0.14),
                     (14.97, 1.28, 0.94, 0.15), (15.3, 1.19, 0.91, 0.15)])
        for y in (7.04, 15.31):
            hoop(trim, y, 0.54, 1.38, 1.02, 0.29)
        hoop(trim, nose-0.04, -0.57, 1.37, 1.21, 0.33)
        barrel.side([(17.14, 0), (18.91, 0), (17.96, 0.91), (17.14, 0.91)], 0.69, bev=0.046)
        barrel.tube(0.55, 0.443, 0.47, (0, end-0.63, line), seg=24)
        # Folded blade under the carbine fore-end.
        trim.side([(9.4, -1.33), (21.7, -0.57), (21.68, -1.09), (12.24, -1.58)], 0.285, bev=0.047)
        trim.cyl(0.236, 0.68, (0, 21.68, -0.77), axis="X", seg=16)
        trim.box((0.45, 0.92, 0.59), (0, 21.7, -0.46), bev=0.051)
    barrel.rod(0.079, (0, nose-0.14, -0.56), (0, end-1.47, -0.56))
    barrel.box((0.35, 0.55, 0.45), (0, end-1.61, -0.435), bev=0.043)
    barrel.cyl(0.46, 1.64, (0, end-1.06, 0), seg=20)
    barrel.box((0.44, 0.68, line-0.39), (0, end-0.63, line/2), bev=0.041)
    barrel.box((0.078, 0.22, 0.43), (0, end-0.63, line-0.215))
    return [stock, trim, body, action, barrel, guard, trigger]
