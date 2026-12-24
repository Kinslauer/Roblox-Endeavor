# The Line 9 car around the seat bay, the tunnel and the platform, as GLBs for the prototype. Built with the game car's
# own shape tools (tools/models/train.py). Blender: X across (+X the window side), Y = minus the page's z, Z up; studs.
#   blender -b --python car.py
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../models"))
import bpy, bmesh
import train as R
from train import G, T, RX, RY, RZ, S, rrect, window_tile
from mathutils import Matrix, Vector
from lib import reset
OUT = os.environ.get("RIDER_OUT", "/tmp/rider")
for n in ("Rubber", "Laminate", "LaminateDark", "Cushion", "Steel", "Trim", "Floor", "Vent", "Tube", "Housing", "Concrete", "ConcreteDark", "Iron", "Tile", "TileBand", "Edge", "Lamp", "Ballast", "Plaster", "Red", "Plate", "Rust"):
    R.PAL.setdefault(n, (0.3, 0.3, 0.3))
reset()
WI, L, H = 6.3, 28.0, 10.9

class Kit(dict):
    def __missing__(s, k):
        s[k] = G()
        return s[k]
    def make(s, prefix, smooth=("Steel", "Rubber", "Cushion", "Shell", "Iron")):
        obs = []
        for m, g in s.items():
            R.PAL.setdefault(m, (0.3, 0.3, 0.3))
            o = g.make(f"{prefix}_{m}", m, smooth=False)
            bpy.context.view_layer.objects.active = o
            for x in bpy.context.selected_objects:
                x.select_set(False)
            o.select_set(True)
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
            for md in list(o.modifiers):
                bpy.ops.object.modifier_apply(modifier=md.name)
            w = o.modifiers.new("WN", "WEIGHTED_NORMAL"); w.keep_sharp = True
            bpy.ops.object.modifier_apply(modifier="WN")
            obs.append(o)
        return obs

def bead(g, loop, r, seg=8, closed=True, flat=1.0):
    """a round bead along points"""
    n = len(loop)
    P = [Vector(p) for p in loop]
    rows = []
    for i in range(n if closed else n):
        a, b = P[(i - 1) % n] if closed or i else P[0], P[(i + 1) % n] if closed or i < n - 1 else P[-1]
        t = (b - a).normalized()
        u = t.cross(Vector((1, 0, 0)))
        u = u.normalized() if u.length > 0.05 else t.cross(Vector((0, 0, 1))).normalized()
        v = t.cross(u)
        rows.append([P[i] + u * math.cos(2 * math.pi * k / seg) * r + v * math.sin(2 * math.pi * k / seg) * r * flat for k in range(seg + 1)])
    if closed:
        rows.append(rows[0])
    g.strip(rows)

def pipe(g, pts, r, seg=12, fillet=0.35):
    """a bent tube: corners rounded"""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d1, d2 = (a - b).normalized(), (c - b).normalized()
        f = min(fillet, (a - b).length * 0.45, (c - b).length * 0.45)
        s, e = b + d1 * f, b + d2 * f
        for k in range(7):
            u = k / 6
            out.append(s * (1 - u) ** 2 + b * 2 * u * (1 - u) + e * u ** 2)
    out.append(P[-1])
    bead(g, out, r, seg, closed=False)

def screw(k, x, y, z, sx):
    k["Steel"].cyl(0.045, 0.03, 0.03, T(x, y, z) @ RY(90 * sx), seg=8)

# --------------------------------------------------------------------------------------------- the car
WINS = {1: [(-20.0, 5.2), (0.4, 4.6), (20.0, 5.2)], -1: [(-20.0, 5.2), (0.4, 4.6), (20.0, 5.2)]}
WZ = (3.6, 7.5)
DOORS = (-12.0, 12.0)
DW, DH = 2.2, 8.2

def car():
    k = Kit()
    for sx in (-1, 1):
        x = sx * WI
        spans = [(-L, DOORS[0] - DW), (DOORS[0] + DW, DOORS[1] - DW), (DOORS[1] + DW, L)]
        for y0, y1 in spans:
            low = [(sx * (WI - 0.30), 0.0), (sx * (WI - 0.12), 0.10), (sx * (WI - 0.03), 0.30), (x, 0.6), (x, 3.0)]
            up = [(x, 8.1), (sx * (WI - 0.06), 8.7), (sx * (WI - 0.30), 9.4), (sx * (WI - 0.80), 9.95)]
            k["Laminate"].sweep(low if sx < 0 else low[::-1], y0, y1)
            k["Laminate"].sweep(up if sx < 0 else up[::-1], y0, y1)
            # the band of the windows
            cuts = [y0]
            for yc, w in WINS[sx]:
                if y0 < yc < y1:
                    a, b = yc - w / 2 - 0.35, yc + w / 2 + 0.35
                    k["Laminate"].strip([[(x, p, 3.0), (x, q, 3.0)][::1] if z == 3.0 else [(x, p, z), (x, q, z)] for p, q in ((cuts[-1], a),) for z in (3.0, 8.1)])
                    hole = (sum(WZ) / 2, w, WZ[1] - WZ[0], 0.55)
                    window_tile(k["Laminate"], x, yc, 3.0, 8.1, b - a, hole, -sx, depth=0.0)
                    lo = rrect(yc, hole[0], w, hole[2], 0.55, 10)
                    # reveal, an aluminium frame proud of the wall, and the rubber the pane sits in
                    def ring(d, xx):
                        return [(xx, p, z) for p, z in rrect(yc, hole[0], w + 2 * d, hole[2] + 2 * d, 0.55 + d, 10)]
                    prof = [(0.17, 0.0), (0.17, -0.05), (0.14, -0.09), (0.04, -0.10), (0.0, -0.06), (-0.02, 0.06)]
                    rows = [ring(d, x + sx * dx) for d, dx in prof]
                    k["Steel"].strip([r + [r[0]] for r in rows])
                    bead(k["Rubber"], ring(-0.03, x + sx * 0.06), 0.055)
                    for p in (-1, 1):
                        for zz in (WZ[0] - 0.09, WZ[1] + 0.09):
                            screw(k, x - sx * 0.10, yc + p * w * 0.3, zz, sx)
                    cuts.append(b)
            k["Laminate"].strip([[(x, cuts[-1], z), (x, y1, z)] for z in (3.0, 8.1)])
            # panel joints: rubber fillets with a lip, and the rail that hides the joint under the glass
            n = max(1, round((y1 - y0) / 4.4))
            for i in range(1, n):
                y = y0 + (y1 - y0) * i / n
                if all(abs(y - yc) > w / 2 + 0.3 for yc, w in WINS[sx]):
                    k["Trim"].box((0.05, 0.09, 7.4), T(x - sx * 0.01, y, 4.4), bev=0.02)
                else:
                    k["Trim"].box((0.05, 0.09, 2.3), T(x - sx * 0.01, y, 1.85), bev=0.02)
            k["Steel"].box((0.10, y1 - y0, 0.16), T(x - sx * 0.04, (y0 + y1) / 2, 3.0), bev=0.035, seg=3)
            k["Steel"].box((0.07, y1 - y0, 0.10), T(x - sx * 0.03, (y0 + y1) / 2, 8.12), bev=0.03, seg=3)
            # kick plate and heater grille along the floor
            k["Steel"].box((0.05, y1 - y0 - 0.1, 0.55), T(x - sx * 0.07, (y0 + y1) / 2, 0.75), bev=0.02)
            y = y0 + 0.4
            while y < y1 - 0.4:
                k["Vent"].box((0.05, 0.07, 0.34), T(x - sx * 0.095, y, 0.75), bev=0.015)
                y += 0.17
        for yc in DOORS:
            # door bay: posts, header with its cover, sill
            for s in (-1, 1):
                k["Steel"].box((0.34, 0.24, DH + 0.1), T(x - sx * 0.02, yc + s * (DW + 0.04), DH / 2), bev=0.07, seg=3)
                k["Rubber"].box((0.10, 0.10, DH), T(x - sx * 0.02, yc + s * (DW - 0.09), DH / 2), bev=0.03)
            hd = [(x, DH), (sx * (WI - 0.20), DH + 0.02), (sx * (WI - 0.55), DH + 0.35), (sx * (WI - 0.80), 9.95)]
            k["Laminate"].sweep(hd if sx < 0 else hd[::-1], yc - DW - 0.15, yc + DW + 0.15)
            k["Steel"].box((0.30, 2 * DW + 0.3, 0.14), T(x - sx * 0.08, yc, DH + 0.02), bev=0.04)
            k["Steel"].box((0.7, 2 * DW, 0.06), T(x - sx * 0.05, yc, 0.03), bev=0.02)
            for q in range(5):
                k["Trim"].box((0.05, 2 * DW - 0.2, 0.03), T(x - sx * (0.02 + q * 0.07), yc, 0.065))
            for s in (-1, 1):       # grab pole beside the door
                yy = yc + s * (DW + 0.55)
                pipe(k["Steel"], [(x - sx * 0.05, yy, 3.2), (x - sx * 0.45, yy, 3.2), (x - sx * 0.45, yy, 7.6), (x - sx * 0.05, yy, 7.6)], 0.065)
                for z in (3.2, 7.6):
                    k["Steel"].cyl(0.14, 0.14, 0.05, T(x - sx * 0.05, yy, z) @ RY(90), seg=16)
            k["Red"].box((0.08, 0.34, 0.5), T(x - sx * 0.05, yc + DW + 1.15, 5.3), bev=0.03)      # the handle nobody pulls
            k["Steel"].box((0.09, 0.07, 0.3), T(x - sx * 0.12, yc + DW + 1.15, 5.28), bev=0.03)
    # ceiling: a vault, the lit channels, a middle duct with grilles
    vault = [(WI - 0.80, 9.95), (4.9, 10.28), (4.25, 10.48)]
    k["Laminate"].sweep([(-a, z) for a, z in vault], -L, L)
    k["Laminate"].sweep(vault[::-1], -L, L)
    inner = [(2.55, 10.72), (1.6, 10.84), (1.05, 10.87)]
    k["Laminate"].sweep([(-a, z) for a, z in inner], -L, L)
    k["Laminate"].sweep(inner[::-1], -L, L)
    for s in (-1, 1):
        # light trough: aluminium lips either side of a frosted lens
        for a, z in ((4.25, 10.46), (2.55, 10.70)):
            k["Steel"].box((0.14, 2 * L, 0.12), T(s * a, 0, z), bev=0.04, seg=3)
        for i in range(8):
            y = -24.5 + i * 7
            pr = [(2.62, 10.72), (2.9, 10.60), (3.4, 10.50), (3.9, 10.45), (4.18, 10.50)]
            k["Tube" if True else ""].sweep([(s * a, z) for a, z in (pr[::-1] if s > 0 else pr)], y - 3.35, y + 3.35)
            k["Steel"].box((1.72, 0.16, 0.10), T(s * 3.4, y + 3.5, 10.55) @ RY(s * 8.5), bev=0.03)
        k["Trim"].sweep([(s * 2.6, 10.86), (s * 4.2, 10.7)] if s < 0 else [(s * 4.2, 10.7), (s * 2.6, 10.86)], -L, L)
    k["Steel"].box((2.1, 2 * L, 0.10), T(0, 0, 10.86), bev=0.03)
    for i in range(14):
        y = -26 + i * 4
        k["Vent"].box((1.5, 2.6, 0.04), T(0, y, 10.79))
        for q in range(15):
            k["Steel"].box((1.5, 0.05, 0.09), T(0, y - 1.22 + q * 0.175, 10.75) @ RX(28), bev=0.012)
        for a in (-0.92, 0.92):
            for b in (-1.75, 1.75):
                k["Steel"].cyl(0.04, 0.05, 0.04, T(a, y + b, 10.80), seg=8)
    # floor
    k["Floor"].box((2 * WI - 0.5, 2 * L, 0.3), T(0, 0, -0.15))
    for s in (-1, 1):
        k["Trim"].box((0.05, 2 * L, 0.02), T(s * 2.0, 0, 0.005))
    # ends
    for sy in (-1, 1):
        y = sy * L
        for a, b in ((-WI, -1.5), (1.5, WI)):
            k["Laminate"].box((b - a, 0.2, H), T((a + b) / 2, y, H / 2))
        k["Laminate"].box((3.0, 0.2, H - 7.8), T(0, y, (H + 7.8) / 2))
        k["Steel"].box((3.3, 0.35, 0.2), T(0, y - sy * 0.05, 7.8), bev=0.05)
        for a in (-1.55, 1.55):
            k["Steel"].box((0.2, 0.35, 7.8), T(a, y - sy * 0.05, 3.9), bev=0.05)
        k["LaminateDark"].box((2.9, 0.1, 7.7), T(0, y + sy * 0.05, 3.85), bev=0.03)
        k["Lens"].box((1.5, 0.06, 2.6), T(0, y - sy * 0.03, 5.6))
        bead(k["Rubber"], [(a, y - sy * 0.03, z) for a, z in rrect(0, 5.6, 1.5, 2.6, 0.3)], 0.07)
        pipe(k["Steel"], [(1.0, y, 3.0), (1.0, y - sy * 0.25, 3.0), (1.0, y - sy * 0.25, 4.2), (1.0, y, 4.2)], 0.05, fillet=0.15)
        k["Trim"].box((4.6, 0.3, 0.95), T(0, y - sy * 0.15, 8.7), bev=0.06, seg=3)
    # seats
    for sg, y in ((1, -1.15), (-1, 3.3)):        # the bay: yours looks along +Y (the page's -z), the empty one back at you
        bay_seat(k, y, sg)
    for sx, y0, y1 in ((-1, -9.2, 9.2), (-1, -26, -14.8), (-1, 14.8, 26), (1, 14.8, 26), (1, -26, -14.8), (1, -9.4, -4.0)):
        bench(k, sx, y0, y1)
    # poles, rails, straps
    for y in (-17, -7, 7, 17):
        k["Steel"].cyl(0.085, 0.085, H, T(0, y, H / 2), seg=20)
        for z in (0.05, H - 0.12):
            k["Steel"].cyl(0.24, 0.20, 0.1, T(0, y, z) if z < 1 else T(0, y, z) @ RX(180), seg=24)
            for a in range(4):
                k["Steel"].cyl(0.03, 0.03, 0.04, T(0.165 * math.cos(a * math.pi / 2 + 0.78), y + 0.165 * math.sin(a * math.pi / 2 + 0.78), z + (0.06 if z < 1 else -0.06)), seg=6)
    for s in (-1, 1):
        rx, rz = s * 2.35, 8.7
        k["Steel"].cyl(0.07, 0.07, 2 * L - 1, T(rx, 0, rz) @ RX(90), seg=16)
        for i in range(12):
            y = -25.3 + i * 4.6
            k["Steel"].cyl(0.05, 0.05, 10.72 - rz, T(rx, y, (10.72 + rz) / 2), seg=12)
            k["Steel"].cyl(0.12, 0.12, 0.26, T(rx, y, rz) @ RX(90), seg=16)
            k["Steel"].cyl(0.14, 0.10, 0.08, T(rx, y, 10.68), seg=16)
        for i in range(23):
            y = -24 + i * 2.1
            if min(abs(((y + 25.3) / 4.6) % 1), 1 - abs(((y + 25.3) / 4.6) % 1)) < 0.06:
                continue
            tilt = 3 * math.sin(i * 2.3 + s)
            M = T(rx, y, rz) @ RX(tilt)
            k["Rubber"].cyl(0.095, 0.095, 0.16, M @ RX(90), seg=14)
            k["Rubber"].box((0.03, 0.13, 0.62), M @ T(0, 0, -0.38), bev=0.012)
            k["Shell"].torus(0.235, 0.042, M @ T(0, 0, -0.92) @ RY(90), seg=28, rseg=10)
            k["Shell"].cyl(0.055, 0.055, 0.2, M @ T(0, 0, -0.69) @ RX(90), seg=12)
    return k.make("Car")

def cushion(g, w, d, t, M, crown=0.08, nx=16, ny=16, r=0.22, channels=0):
    """an upholstered pad: w (x) by d (y), crowned, piped edges, sewn channels"""
    top = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = 2 * i / nx - 1, 2 * j / ny - 1
            u, v = math.copysign(1 - (1 - abs(u)) ** 1.6, u), math.copysign(1 - (1 - abs(v)) ** 1.6, v)
            # squircle corners
            a, b = u * w / 2, v * d / 2
            ku, kv = max(0, abs(a) - (w / 2 - r)) / r, max(0, abs(b) - (d / 2 - r)) / r
            if ku * kv > 0:
                q = max(1, math.hypot(ku, kv))
                a = math.copysign(w / 2 - r + ku / q * r, a); b = math.copysign(d / 2 - r + kv / q * r, b)
            e = min(1, min(1 - abs(u), 1 - abs(v)) * 5)
            h = t * math.sqrt(e * (2 - e)) + crown * (1 - u * u) * (1 - v * v)
            if channels:
                c = abs(((v * 0.5 + 0.5) * channels) % 1 - 0.5) * 2
                h -= 0.035 * max(0, (c - 0.8) / 0.2) ** 2 * min(1, e * 1.2)
            row.append(M @ Vector((a, b, h)))
        top.append(row)
    g.strip(top)

def bay_seat(k, y, f):
    """a double seat across the car from the aisle to the window; f = the way it looks along Y"""
    x0, x1 = 2.35, WI - 0.12
    M0 = T(0, y, 0) @ (Matrix.Identity(4) if f > 0 else S(1, -1, 1))
    # local: +Y the way the seat looks, back at -Y. One moulded shell: pan, turn, back, rolled head
    prof = [(0.98, 1.44), (1.03, 1.56), (0.98, 1.66), (0.80, 1.68), (0.2, 1.62), (-0.45, 1.58), (-0.72, 1.68), (-0.86, 1.95), (-0.98, 2.9), (-1.12, 4.1), (-1.17, 4.62), (-1.22, 4.74), (-1.31, 4.74), (-1.36, 4.62),
            (-1.31, 4.0), (-1.17, 2.7), (-1.06, 1.7), (-0.90, 1.44), (-0.4, 1.36), (0.6, 1.38)]
    n = 24
    rows = []
    for i in range(n + 1):
        u = i / n
        x = x0 + (x1 - x0) * u
        e = min(1, min(u, 1 - u) * 14)
        e = math.sqrt(e * (2 - e))
        row = []
        for a, b in prof:
            top = max(0, (b - 3.9) / 0.85)
            cy, cz = -0.15 if b < 1.8 else a, 1.53
            row.append(M0 @ Vector((x + (0.0), a, b - top * 0.16 * (1 - e) * 2)))
        rows.append(row + [row[0]])
    k["Shell"].strip(rows)
    for r in (rows[0], rows[-1]):
        k["Shell"].poly(r[:-1])
    w = (x1 - x0) / 2
    for i in (0, 1):
        xc = x0 + w * (i + 0.5)
        cushion(k["Cushion"], w - 0.20, 1.62, 0.13, M0 @ T(xc, 0.13, 1.62) @ RX(2.0), channels=4)
        cushion(k["Cushion"], w - 0.20, 2.35, 0.12, M0 @ T(xc, -0.925, 2.98) @ RX(-83.5) @ S(1, -1, 1) @ T(0, 0, 0), channels=5, crown=0.06)
    # grab handle on the aisle corner of the back, armrest, aisle panel, legs
    pipe(k["Steel"], [tuple(M0 @ Vector(p)) for p in ((x0 + 0.02, -1.22, 3.9), (x0 - 0.10, -1.22, 4.1), (x0 - 0.10, -1.26, 5.05), (x0 + 1.15, -1.26, 5.05), (x0 + 1.15, -1.24, 4.6))], 0.065, fillet=0.3)
    pipe(k["Steel"], [tuple(M0 @ Vector(p)) for p in ((x0 - 0.04, -1.0, 2.75), (x0 - 0.04, 0.45, 2.75), (x0 - 0.04, 0.55, 1.5))], 0.055, fillet=0.35)
    k["Rubber"].box((0.20, 1.05, 0.10), M0 @ T(x0 - 0.04, -0.33, 2.82), bev=0.045, seg=3)
    k["Steel"].box((x1 - x0 - 0.3, 0.14, 0.12), M0 @ T((x0 + x1) / 2, 0.55, 1.31), bev=0.03)
    k["Steel"].box((x1 - x0 - 0.3, 0.14, 0.12), M0 @ T((x0 + x1) / 2, -0.65, 1.31), bev=0.03)
    k["Steel"].box((0.16, 1.7, 0.10), M0 @ T(x0 + 0.75, -0.05, 1.22), bev=0.03)
    k["Steel"].cyl(0.13, 0.11, 1.2, M0 @ T(x0 + 0.75, -0.05, 0.6), seg=20)
    k["Steel"].cyl(0.36, 0.30, 0.08, M0 @ T(x0 + 0.75, -0.05, 0.04), seg=24)
    for a in range(4):
        k["Steel"].cyl(0.045, 0.045, 0.06, M0 @ T(x0 + 0.75 + 0.26 * math.cos(a * 1.571 + 0.78), -0.05 + 0.26 * math.sin(a * 1.571 + 0.78), 0.10), seg=6)
    k["LaminateDark"].box((x1 - x0, 0.08, 1.2), M0 @ T((x0 + x1) / 2, -0.95, 0.72), bev=0.03)

def bench(k, sx, y0, y1):
    """moulded seats along the wall, the game car's profile"""
    DX = WI - 0.05 - 4.2
    n = max(1, round((y1 - y0) / 2.12))
    p = (y1 - y0) / n
    old = [(2.6, 1.22), (2.55, 1.36), (2.62, 1.42), (3.0, 1.40), (3.85, 1.36), (4.0, 1.46), (4.05, 1.62), (4.12, 2.4), (4.2, 3.3), (4.2, 3.5), (4.17, 3.62),
           (4.05, 3.56), (3.98, 3.2), (3.9, 2.4), (3.84, 1.7), (3.7, 1.58), (3.0, 1.6), (2.75, 1.58), (2.62, 1.5)]
    for i in range(n):
        yc = y0 + p * (i + 0.5)
        pr = [(sx * (x + DX), z * 0.97) for x, z in old]
        k["Shell"].sweep(pr if sx < 0 else pr[::-1], yc - p / 2 + 0.05, yc + p / 2 - 0.05, closed=True, caps=True)
        cushion(k["Cushion"], 1.28, p - 0.26, 0.10, T(sx * (3.27 + DX), yc, 1.53) @ RY(-sx * 1.5), channels=0, crown=0.05, nx=10, ny=10)
        cushion(k["Cushion"], 1.75, p - 0.26, 0.08, T(sx * (3.955 + DX), yc, 2.45) @ RY(-sx * 84) @ (S(1, 1, 1) if sx > 0 else S(1, 1, 1)), channels=0, crown=0.04, nx=10, ny=10)
    ym, ln = (y0 + y1) / 2, y1 - y0
    k["Steel"].box((0.14, ln, 0.14), T(sx * (2.95 + DX), ym, 1.25), bev=0.04)
    k["Steel"].box((0.14, ln, 0.14), T(sx * (3.9 + DX), ym, 1.25), bev=0.04)
    for i in range(max(2, round(ln / 4)) + 1):
        y = y0 + 0.5 + (ln - 1) * i / max(2, round(ln / 4))
        pipe(k["Steel"], [(sx * (2.9 + DX), y, 1.2), (sx * (3.1 + DX), y, 1.15), (sx * (4.15 + DX), y, 0.55)], 0.07, fillet=0.1)
    for y, s in ((y0, 1), (y1, -1)):          # draught screen: glass in a bent tube
        k["Glass"].box((1.45, 0.05, 2.5), T(sx * (3.4 + DX), y - s * 0.12, 3.1))
        pipe(k["Steel"], [(sx * (2.6 + DX), y - s * 0.12, 0.05), (sx * (2.6 + DX), y - s * 0.12, 4.45), (sx * (4.2 + DX), y - s * 0.12, 4.45)], 0.065, fillet=0.4)
        pipe(k["Steel"], [(sx * (2.6 + DX), y - s * 0.12, 1.8), (sx * (4.2 + DX), y - s * 0.12, 1.8)], 0.05)

def door():
    """one leaf, 2.2 along Y, the room side toward -X"""
    k = Kit()
    hole = (5.55, 1.25, 3.1, 0.32)
    window_tile(k["LaminateDark"], -0.10, 0, 0.04, DH, 2 * 1.08, hole, -1, depth=0.1)
    window_tile(k["LaminateDark"], 0.10, 0, 0.04, DH, 2 * 1.08, hole, 1, depth=0.1)
    k["Rubber"].box((0.24, 0.09, DH), T(0, 1.06, DH / 2), bev=0.03)
    k["Rubber"].box((0.24, 0.09, DH), T(0, -1.06, DH / 2), bev=0.03)
    loop = [(-0.11, y, z) for y, z in rrect(0, 5.55, 1.31, 3.16, 0.35, 8)]
    bead(k["Rubber"], loop, 0.055)
    k["Lens"].box((0.03, 1.3, 3.1), T(0, 0, 5.55))
    k["Steel"].box((0.03, 1.96, 0.9), T(-0.115, 0, 0.52), bev=0.012)
    for y in (-0.88, 0.88):
        for z in (0.16, 0.88):
            screw(k, -0.13, y, z, -1)
    k["Plate"].box((0.02, 0.62, 0.30), T(-0.115, 0, 3.45), bev=0.008)
    return k.make("Door")

# --------------------------------------------------------------------------------------------- the tunnel, one 30-stud bay
def tunnel(side):
    """the wall on one side (side = +1 the window side), from the track bed up into the vault; y -15..15"""
    k = Kit()
    s = side
    prof = [(11.6, -1.3), (11.6, -0.2), (11.9, 0.0), (12.0, 5.5), (11.7, 8.4), (10.9, 10.9), (9.2, 13.0), (6.4, 14.5), (3.0, 15.2), (0, 15.4)]
    pr = [(s * a, z) for a, z in prof]
    k["Concrete"].sweep(pr if s < 0 else pr[::-1], -15, 15)
    for y in (-15, -10, -5, 0, 5, 10):                    # ribs
        rib = [(s * (a - 0.35 * (1 if z > 0 else 0)), z) for a, z in prof]
        rr = rib + [(s * (a + 0.1), z) for a, z in prof][::-1]
        k["ConcreteDark"].sweep(rr if s < 0 else rr[::-1], y - 0.28, y + 0.28, closed=True, caps=True)
    # walkway with a kerb and its handrail
    k["ConcreteDark"].box((1.6, 30, 1.4), T(s * 10.9, 0, -0.7), bev=0.06)
    k["Iron"].cyl(0.05, 0.05, 30, T(s * 11.35, 0, 3.0) @ RX(90), seg=8)
    # cable tray with a dozen cables, sagging between brackets
    for z0, n in ((4.6, 5), (5.5, 4), (9.4, 3)):
        for i in range(n):
            r = 0.05 + 0.028 * ((i * 7) % 3)
            pts = []
            for q in range(25):
                y = -15 + q * 1.25
                pts.append((s * (11.42 - 0.02 * i - (0.6 if z0 > 9 else 0)), y, z0 + i * 0.17 - 0.06 * abs(math.sin(math.pi * (y + 15) / 5)) * (0.5 + (i * 5 % 3) * 0.5)))
            bead(k["Rubber"], pts, r, 6, closed=False)
        for y in (-15, -10, -5, 0, 5, 10):
            k["Iron"].box((0.36, 0.12, n * 0.17 + 0.2), T(s * (11.5 - (0.6 if z0 > 9 else 0)), y + 0.4, z0 + n * 0.085 - 0.08), bev=0.03)
    k["Iron"].cyl(0.2, 0.2, 30, T(s * 11.2, 0, 1.3) @ RX(90), seg=14)
    for y in (-12, -3, 7):
        k["Iron"].cyl(0.28, 0.28, 0.16, T(s * 11.2, y, 1.3) @ RX(90), seg=14)
        k["Iron"].box((0.5, 0.12, 0.12), T(s * 11.5, y + 0.6, 1.3))
    for y, z, w, h in ((-7.5, 2.4, 1.1, 1.7), (7.4, 7.4, 0.8, 0.9)):
        k["Iron"].box((0.4, w, h), T(s * 11.4, y, z), bev=0.05)
        k["Iron"].cyl(0.06, 0.06, 2.2, T(s * 11.4, y, z + h / 2 + 1.0), seg=8)
    return k.make("TunnelR" if s > 0 else "TunnelL")

def lamp():
    k = Kit()                                             # a bulkhead lamp, looking toward -X
    k["Iron"].box((0.34, 1.7, 0.95), T(0.12, 0, 0), bev=0.12, seg=3)
    k["Lamp"].box((0.22, 1.35, 0.62), T(-0.12, 0, 0), bev=0.10, seg=3)
    for y in (-0.5, -0.17, 0.17, 0.5):
        pipe(k["Iron"], [(0.0, y, -0.42), (-0.30, y, -0.42), (-0.30, y, 0.42), (0.0, y, 0.42)], 0.025, 6, 0.12)
    for z in (-0.14, 0.14):
        k["Iron"].cyl(0.022, 0.022, 1.5, T(-0.31, 0, z) @ RX(90), seg=6)
    return k.make("Lamp")

def track():
    k = Kit()
    k["Ballast"].box((24, 30, 0.5), T(0, 0, -1.75))
    for i in range(14):
        k["ConcreteDark"].box((7.4, 0.8, 0.35), T(0, -14 + i * 2.14, -1.45), bev=0.06)
    for x in (-2.4, 2.4):
        k["Iron"].box((0.5, 30, 0.08), T(x, 0, -1.24))
        k["Iron"].box((0.10, 30, 0.32), T(x, 0, -1.08))
        k["Steel"].box((0.26, 30, 0.12), T(x, 0, -0.88), bev=0.03)
    return k.make("Track")

# --------------------------------------------------------------------------------------------- the platform, one 20-stud bay
def platform():
    k = Kit()
    k["Concrete"].box((13.6, 20, 1.6), T(13.75, 0, -0.95))
    k["Tile"].box((13.0, 20, 0.12), T(14.05, 0, -0.06))
    k["Edge"].box((0.9, 20, 0.14), T(7.25, 0, -0.05), bev=0.03)
    for i in range(33):                                   # studs a foot can read
        for a in (0, 1):
            k["Edge"].cyl(0.11, 0.075, 0.05, T(7.95 + a * 0.42, -9.7 + i * 0.6, 0.02), seg=10)
    # tiled wall: dado, band, field, a coved top; recessed panels
    k["TileBand"].box((0.3, 20, 0.55), T(20.75, 0, 0.27), bev=0.04)
    k["Tile"].box((0.2, 20, 3.4), T(20.85, 0, 2.1))
    k["TileBand"].box((0.26, 20, 0.5), T(20.82, 0, 4.0), bev=0.05)
    k["Tile"].box((0.2, 20, 5.6), T(20.85, 0, 7.05))
    cove = [(20.75, 9.8), (20.4, 11.2), (19.4, 12.4), (17.8, 13.1), (6.6, 13.2), (6.4, 14.5)]
    k["Plaster"].sweep(cove[::-1], -10, 10)
    k["Steel"].box((0.16, 20, 0.12), T(20.72, 0, 9.85), bev=0.03)
    # columns near the edge: riveted steel, a chamfered concrete foot, a collar
    for y in (0,):
        k["Iron"].box((0.22, 1.5, 12.6), T(11.4, y - 0.0, 6.3), bev=0.03)
        for s in (-1, 1):
            k["Iron"].box((1.3, 0.16, 12.6), T(11.4, y + s * 0.72, 6.3), bev=0.03)
            for z in range(24):
                for a in (-0.42, 0.42):
                    k["Iron"].cyl(0.055, 0.03, 0.05, T(11.4 + a, y + s * 0.82, 0.9 + z * 0.5) @ RX(-90 * s), seg=8)
        k["Concrete"].box((1.8, 2.1, 0.7), T(11.4, y, 0.35), bev=0.12, seg=3)
        k["Iron"].box((1.6, 2.0, 0.3), T(11.4, y, 12.4), bev=0.06)
    # a beam across, a conduit, the light trough
    k["Iron"].box((14, 0.24, 0.9), T(13.7, 0, 12.75), bev=0.03)
    k["Iron"].box((14, 0.9, 0.12), T(13.7, 0, 12.3), bev=0.03)
    k["Iron"].box((0.9, 16, 0.24), T(14.6, 0, 12.0), bev=0.06)
    k["Tube"].box((0.55, 15.4, 0.10), T(14.6, 0, 11.86), bev=0.04, seg=3)
    for y in (-6, 6):
        k["Iron"].cyl(0.04, 0.04, 1.0, T(14.6, y, 12.6), seg=8)
    for z in (10.6, 10.95):
        k["Iron"].cyl(0.10, 0.10, 20, T(20.3, 0, z) @ RX(90), seg=10)
    # bench: slats on cast legs
    for i in range(5):
        k["Rust"].box((0.24, 6.4, 0.12), T(18.6 + i * 0.30, 5.0, 1.72), bev=0.03)
    for i in range(3):
        k["Rust"].box((0.12, 6.4, 0.24), T(20.05 + i * 0.06, 5.0, 2.15 + i * 0.34), bev=0.03)
    for y in (2.4, 5.0, 7.6):
        pipe(k["Iron"], [(18.7, y, 0.0), (18.7, y, 1.6), (20.05, y, 1.6), (20.3, y, 3.1)], 0.07, 10, 0.15)
        pipe(k["Iron"], [(19.8, y, 0.0), (19.8, y, 1.6)], 0.07, 10)
    # an empty frame for a sheet, a bin
    k["Steel"].box((0.10, 3.4, 4.5), T(20.70, -5.2, 6.2), bev=0.04)
    k["Plate"].box((0.05, 3.1, 4.2), T(20.62, -5.2, 6.2))
    k["Iron"].cyl(0.62, 0.55, 2.3, T(18.9, -8.4, 1.15) @ RX(180), seg=24)
    k["Steel"].torus(0.62, 0.06, T(18.9, -8.4, 2.3), seg=28)
    return k.make("Platform")

def export(name, obs):
    for o in bpy.data.objects:
        o.select_set(o in obs)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_apply=True, export_animations=False)
    print("OUT", name, sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons), "tris", os.path.getsize(os.path.join(OUT, name + ".glb")) // 1024, "KB")

if __name__ == "__main__":
    export("car", car() + door())
    export("tunnel", tunnel(1) + tunnel(-1) + lamp() + track() + platform())
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "car.blend"))
