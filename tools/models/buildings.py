# District building kits. Each building is built straight into bmesh buffers, one per material,
# so a whole facade with 100+ windows exports as 4-6 MeshParts. Styles match City.Districts.
# Run: blender -b --python buildings.py  -> out/Bld_<Style>_<Size>_<A|C>.fbx
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import bmesh
from mathutils import Matrix, Vector

STYLES = {
    # footprint (w,d), heights per size class, palette
    "Transit":   dict(w=50, d=50, heights=(16, 28, 40), body="Concrete", trim="Steel", neon="Neon", glass="GlassDark", win=(3.2, 4.2), floor=6.0, rows_skip=0),
    "Corp":      dict(w=68, d=68, heights=(44, 76, 108), body="Panel", trim="DarkMetal", neon="NeonPink", glass="GlassCorp", win=(5.4, 5.6), floor=7.0, rows_skip=0),
    "Sprawl":    dict(w=34, d=34, heights=(9, 15, 22), body="Brick", trim="Rust", neon="NeonAmber", glass="GlassDark", win=(2.4, 3.4), floor=5.0, rows_skip=0),
    "Blackout":  dict(w=50, d=50, heights=(22, 46, 70), body="DarkConcrete", trim="Rust", neon="NeonRed", glass="GlassDark", win=(3.0, 4.0), floor=6.0, rows_skip=0),
    "Outskirts": dict(w=20, d=20, heights=(7, 11, 16), body="Concrete", trim="Rust", neon=None, glass="GlassDark", win=(2.2, 2.6), floor=4.5, rows_skip=0),
}

class Builder:
    """Accumulates boxes into one bmesh per material."""
    LIMIT = 16000   # triangles per MeshPart (Roblox refuses meshes past 20,000)
    def __init__(self):
        self.bms = {}
    def _bm(self, mat, tris):
        lst = self.bms.setdefault(mat, [[bmesh.new(), 0]])
        if lst[-1][1] + tris > self.LIMIT:
            lst.append([bmesh.new(), 0])
        lst[-1][1] += tris
        return lst[-1][0]
    def box(self, mat, size, center, rot_z=0.0):
        bm = self._bm(mat, 12)
        m = Matrix.Translation(Vector(center)) @ Matrix.Rotation(rot_z, 4, "Z") @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    def cyl(self, mat, radius, depth, center, segments=8, rot=None):
        bm = self._bm(mat, segments * 4)
        m = Matrix.Translation(Vector(center))
        if rot: m = m @ Matrix.Rotation(rot[1], 4, rot[0])
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=depth, matrix=m)
    def tbox(self, mat, size, center, rot=(0, 0, 0)):
        """A box turned by an XYZ Euler (radians): fallen slabs, tilted facade chunks."""
        from mathutils import Euler
        bm = self._bm(mat, 12)
        m = Matrix.Translation(Vector(center)) @ Euler(rot, "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((size[0], size[1], size[2], 1))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    def rod(self, mat, a, b, radius, segments=5):
        """A thin cylinder from a to b (rebar, pipes)."""
        a, b = Vector(a), Vector(b)
        dv = b - a
        if dv.length < 1e-3:
            return
        bm = self._bm(mat, segments * 4)
        q = Vector((0, 0, 1)).rotation_difference(dv.normalized())
        m = Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=dv.length, matrix=m)
    def lump(self, mat, center, r, squash=0.6, rng=None, subd=1):
        """A lumpy heap (icosphere pushed in and out): rubble mounds."""
        g = rng or random.Random(0)
        t = bmesh.new()
        bmesh.ops.create_icosphere(t, subdivisions=subd, radius=r)
        for v in t.verts:
            v.co.z *= squash
            v.co += v.co.normalized() * g.uniform(-0.18, 0.18) * r
            v.co.z = max(v.co.z, -r * 0.05)
        bmesh.ops.translate(t, vec=Vector(center), verts=t.verts)
        me = bpy.data.meshes.new("tmp")
        t.to_mesh(me)
        t.free()
        self._bm(mat, 20 * 4 ** subd).from_mesh(me)
        bpy.data.meshes.remove(me)
    def objects(self, prefix):
        out = []
        for mat, lst in self.bms.items():
            for i, (bm, _) in enumerate(lst):
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
                ob = obj_from_bmesh(f"{prefix}{mat}", bm, material(mat, PALETTE[mat]))
                ob["chunk"] = i
                out.append(ob)
        self.bms = {}
        return out

PALETTE = {
    "Concrete": (0.40, 0.40, 0.42), "DarkConcrete": (0.17, 0.17, 0.20), "Panel": (0.26, 0.27, 0.33), "Brick": (0.38, 0.24, 0.17),
    "Steel": (0.30, 0.31, 0.34), "DarkMetal": (0.14, 0.14, 0.16), "Rust": (0.36, 0.20, 0.12),
    "GlassDark": (0.08, 0.10, 0.14), "GlassCorp": (0.10, 0.18, 0.26), "GlassLit": (0.85, 0.75, 0.45),
    "Neon": (0.05, 0.75, 0.95), "NeonPink": (0.95, 0.20, 0.60), "NeonAmber": (1.0, 0.62, 0.15), "NeonRed": (1.0, 0.12, 0.12),
    "Rubble": (0.33, 0.32, 0.31), "Burnt": (0.12, 0.10, 0.09), "Blind": (0.55, 0.52, 0.45), "Roof": (0.22, 0.22, 0.23),
}

# ---- v2 (round 11): real depth. The wall is a core box set back by DEPTH, and the outer skin is built from piers
# and spandrels around the window openings, so every window is a recess that holds a shadow under Future lighting.
DEPTH = 0.7          # how far the glass sits behind the wall face
SHOP = 1.5           # how far the shop's glass sits back on the street face
FACES = [  # outward normal, the along-face axis (u), as (x, y) vectors
    ((0, -1), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)),
]

def fbox(b, mat, face, w, d, u, n, v, su, sn, sv):
    """A box in a face's frame: u along the face, n outward from the core face (0 = core), v up."""
    (nx, ny), (ux, uy) = FACES[face]
    half = (d / 2 - DEPTH) if face in (0, 2) else (w / 2 - DEPTH)
    cx, cy = u * ux + (half + n) * nx, u * uy + (half + n) * ny
    size = (su, sn, sv) if face in (0, 2) else (sn, su, sv)
    b.box(mat, size, (cx, cy, v))

def facade(b, st, w, d, h, rng, lit_chance=0.18, start_floor=1, style="", hollow=False):
    ww, wh = st["win"]
    floor = st["floor"]
    floors = int(h // floor)
    body, trim = st["body"], st["trim"]
    ground = floor * start_floor
    # core: the wall behind the glass; on the ground floor it steps back a further SHOP on the street face for the shop
    if not hollow:
        b.box(body, (w - 2 * DEPTH, d - 2 * DEPTH, h - ground), (0, 0, (ground + h) / 2))
        b.box(body, (w - 2 * DEPTH, d - 2 * DEPTH - SHOP, ground), (0, SHOP / 2, ground / 2))
    # corner pilasters, a little proud of the wall
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.box(body, (1.6, 1.6, h - ground), (sx * (w / 2 - 0.6), sy * (d / 2 - 0.6), (ground + h) / 2))
    for face in range(4):
        along = w if face in (0, 2) else d
        cols = max(1, int(along // (ww * 1.7)))
        pitch = along / cols
        corner = 1.2
        # ground floor: a solid plinth band, except the shopfront on the front face (built below)
        if face != 0:
            fbox(b, body, face, w, d, 0, DEPTH / 2, ground / 2, along, DEPTH, ground)
            fbox(b, trim, face, w, d, 0, DEPTH + 0.15, 0.4, along + 0.3, 0.3, 0.8)          # kerb plinth
        top = floors * floor
        # piers between the columns (full height above the ground floor); the end piers run out to the corner
        gap = pitch - ww
        for c in range(cols + 1):
            a = -along / 2 + pitch * c
            if c == 0:
                fbox(b, body, face, w, d, a + gap / 4, DEPTH / 2, (ground + h) / 2, gap / 2, DEPTH, h - ground)
            elif c == cols:
                fbox(b, body, face, w, d, a - gap / 4, DEPTH / 2, (ground + h) / 2, gap / 2, DEPTH, h - ground)
            else:
                fbox(b, body, face, w, d, a, DEPTH / 2, (ground + h) / 2, gap, DEPTH, h - ground)
        for c in range(cols):
            a = -along / 2 + pitch * (c + 0.5)
            for f in range(start_floor, floors + 1):
                # the spandrel under this opening (and the head over the top row)
                z0 = f * floor
                zwin = z0 + floor * 0.55
                lo, hi = zwin - wh / 2, zwin + wh / 2
                if f < floors:
                    fbox(b, body, face, w, d, a, DEPTH / 2, (z0 + lo) / 2, ww, DEPTH, lo - z0)
                    nxt = (f + 1) * floor
                    if f == floors - 1 or nxt > h:
                        fbox(b, body, face, w, d, a, DEPTH / 2, (hi + h) / 2, ww, DEPTH, h - hi)
                    else:
                        fbox(b, body, face, w, d, a, DEPTH / 2, (hi + nxt) / 2, ww, DEPTH, nxt - hi)
                    lit = rng.random() < lit_chance
                    fbox(b, "GlassLit" if lit else st["glass"], face, w, d, a, 0.05, zwin, ww, 0.1, wh)
                    # frame: mullion + transom in the trim, a sill that sticks out past the wall
                    fbox(b, trim, face, w, d, a, 0.14, zwin, 0.14, 0.12, wh)
                    fbox(b, trim, face, w, d, a, 0.14, hi - wh * 0.28, ww, 0.1, 0.1)
                    fbox(b, trim, face, w, d, a, DEPTH + 0.15, lo - 0.1, ww + 0.5, 0.55, 0.22)
                    # life on the facade: air conditioners, balconies, blinds
                    r = rng.random()
                    if style in ("Sprawl", "Blackout", "Transit") and r < 0.10:
                        fbox(b, "DarkMetal", face, w, d, a + ww * 0.15, DEPTH + 0.55, lo - 0.75, 1.6, 1.1, 1.1)
                        fbox(b, "Steel", face, w, d, a + ww * 0.15, DEPTH + 1.12, lo - 0.75, 1.1, 0.05, 0.8)
                    elif style == "Sprawl" and r < 0.22 and face == 0:
                        fbox(b, "Steel", face, w, d, a, DEPTH + 0.8, lo - 0.05, ww + 0.8, 1.6, 0.2)
                        fbox(b, "Steel", face, w, d, a, DEPTH + 1.55, lo + 0.5, ww + 0.8, 0.08, 1.0)
                        fbox(b, "Rust", face, w, d, a, DEPTH + 1.55, lo + 1.0, ww + 0.8, 0.14, 0.1)
                    elif r > 0.82 and not lit:
                        fbox(b, "Blind", face, w, d, a, 0.12, hi - wh * 0.22, ww - 0.1, 0.04, wh * 0.4)
            # floor band: a thin string course proud of the wall on every floor
        for f in range(start_floor, floors + 1):
            if f * floor < h - 0.5:
                fbox(b, trim, face, w, d, 0, DEPTH + 0.12, f * floor, along + 0.4, 0.24, 0.3)
        # a drainpipe down one corner of each face
        if style != "Corp":
            fbox(b, "Rust", face, w, d, along / 2 - corner - 0.45, DEPTH + 0.45, h / 2, 0.35, 0.35, h)
            for k in range(1, int(h // 8) + 1):
                fbox(b, "Rust", face, w, d, along / 2 - corner - 0.45, DEPTH + 0.3, k * 8, 0.55, 0.6, 0.18)
    # cornice in three steps, then the parapet and its coping
    b.box(trim, (w + 0.9, d + 0.9, 0.5), (0, 0, h + 0.25))
    b.box(body, (w + 1.5, d + 1.5, 0.6), (0, 0, h + 0.8))
    b.box(trim, (w + 1.9, d + 1.9, 0.25), (0, 0, h + 1.22))
    for face in range(4):
        along = w if face in (0, 2) else d
        (nx, ny), _ = FACES[face]
        off = (d if face in (0, 2) else w) / 2 + 0.55
        size = (along + 1.5, 0.6, 1.8) if face in (0, 2) else (0.6, along + 1.5, 1.8)
        b.box(body, size, (nx * off, ny * off, h + 2.2))
        size = (along + 1.8, 0.9, 0.2) if face in (0, 2) else (0.9, along + 1.8, 0.2)
        b.box(trim, size, (nx * off, ny * off, h + 3.2))
    b.box("Roof", (w - 0.2, d - 0.2, 0.3), (0, 0, h + 1.35))
    shopfront(b, st, w, d, h, floor, ground, rng)

def shopfront(b, st, w, d, h, floor, ground, rng):
    """The street face's ground floor: a recessed shop with mullions, a half-down shutter, a deep awning and a sign."""
    trim = st["trim"]
    along = w
    sf_w = min(w * 0.7, 26)
    side = (along - sf_w) / 2
    for s in (-1, 1):
        fbox(b, st["body"], 0, w, d, s * (sf_w / 2 + side / 2), (DEPTH + 0.3 - SHOP) / 2, ground / 2, side, DEPTH + 0.3 + SHOP, ground)
    fbox(b, st["body"], 0, w, d, 0, (DEPTH - SHOP) / 2, ground - 0.6, sf_w, DEPTH + SHOP, 1.2)  # fascia over the glass
    fbox(b, "GlassDark", 0, w, d, 0, -SHOP + 0.1, (ground - 1.2) / 2 + 0.6, sf_w, 0.1, ground - 1.8)
    fbox(b, trim, 0, w, d, 0, -SHOP + 0.35, 0.3, sf_w, 0.6, 0.6)                                # stall riser
    fbox(b, "Roof", 0, w, d, 0, (DEPTH - SHOP) / 2, 0.05, sf_w, DEPTH + SHOP, 0.1)              # the step in
    n = max(2, int(sf_w // 4))
    for k in range(n + 1):
        fbox(b, trim, 0, w, d, -sf_w / 2 + sf_w * k / n, -SHOP + 0.3, (ground - 1.2) / 2 + 0.3, 0.18, 0.3, ground - 1.2)
    # a roller shutter part way down over one bay, ribbed
    bay = sf_w / n
    k = rng.randrange(n)
    drop = rng.uniform(0.3, 0.9) * (ground - 1.8)
    x = -sf_w / 2 + bay * (k + 0.5)
    fbox(b, "Steel", 0, w, d, x, -SHOP + 0.6, ground - 1.2 - drop / 2, bay - 0.2, 0.08, drop)
    for r in range(int(drop // 0.5)):
        fbox(b, "Steel", 0, w, d, x, -SHOP + 0.68, ground - 1.2 - 0.25 - r * 0.5, bay - 0.2, 0.08, 0.08)
    fbox(b, "DarkMetal", 0, w, d, x, -SHOP + 0.75, ground - 1.4, bay, 0.5, 0.45)                         # shutter box
    # awning: a sloped canopy on two brackets
    fbox(b, trim, 0, w, d, 0, DEPTH + 1.3, ground - 0.25, sf_w + 1.5, 2.6, 0.25)
    fbox(b, trim, 0, w, d, 0, DEPTH + 2.55, ground - 0.5, sf_w + 1.5, 0.12, 0.5)
    for s in (-1, 1):
        fbox(b, "Steel", 0, w, d, s * (sf_w / 2 + 0.4), DEPTH + 1.2, ground - 0.9, 0.12, 2.4, 0.12)
    if st["neon"]:
        fbox(b, "DarkMetal", 0, w, d, 0, DEPTH + 0.25, ground + 0.75, sf_w * 0.8 + 0.5, 0.5, 1.2)
        fbox(b, st["neon"], 0, w, d, 0, DEPTH + 0.55, ground + 0.75, sf_w * 0.8, 0.12, 0.7)
        sh = min(h * 0.5, 22)
        b.box(st["neon"], (0.5, 1.6, sh), (w / 2 + 0.9, -d / 2 + 2.0, sh / 2 + floor * 2))
        b.box(st["trim"], (0.8, 2.0, sh + 0.6), (w / 2 + 0.9, -d / 2 + 2.0, sh / 2 + floor * 2))
        for k in range(3):
            b.box("Steel", (1.2, 0.15, 0.15), (w / 2 + 0.35, -d / 2 + 2.0, floor * 2 + sh * (k + 0.5) / 3))

def rooftop(b, st, w, d, h, rng):
    top = h + 1.5
    for _ in range(rng.randint(2, 4)):
        bw, bd, bh = rng.uniform(3, 7), rng.uniform(3, 7), rng.uniform(2, 4)
        x, y = rng.uniform(-w / 2 + 5, w / 2 - 5), rng.uniform(-d / 2 + 5, d / 2 - 5)
        b.box("DarkMetal", (bw, bd, bh), (x, y, top + bh / 2))
        b.box("Steel", (bw + 0.3, bd + 0.3, 0.2), (x, y, top + bh + 0.1))
        if rng.random() < 0.6:   # a fan on the lid
            b.cyl("Steel", min(bw, bd) * 0.3, 0.4, (x, y, top + bh + 0.35), 10)
        if rng.random() < 0.5:   # a duct back down to the roof
            b.box("Steel", (0.9, 0.9, bh * 0.6), (x + bw / 2 + 0.5, y, top + bh * 0.3))
    for _ in range(rng.randint(2, 5)):  # vent stacks and roof hatches
        x, y = rng.uniform(-w / 2 + 3, w / 2 - 3), rng.uniform(-d / 2 + 3, d / 2 - 3)
        if rng.random() < 0.6:
            b.cyl("Rust", 0.3, 1.6, (x, y, top + 0.8), 8)
            b.cyl("Rust", 0.45, 0.25, (x, y, top + 1.65), 8)
        else:
            b.box("DarkMetal", (2.2, 2.2, 0.7), (x, y, top + 0.35))
    if rng.random() < 0.5:
        x, y = rng.uniform(-w / 4, w / 4), rng.uniform(-d / 4, d / 4)
        b.cyl("Rust", 2.4, 4.5, (x, y, top + 2.6 + 2.25), 14)
        b.cyl("Rust", 2.6, 0.3, (x, y, top + 2.6 + 4.6), 14)
        for sx in (-1.6, 1.6):
            for sy in (-1.6, 1.6):
                b.box("Steel", (0.25, 0.25, 2.6), (x + sx, y + sy, top + 1.3))
    else:
        x, y = rng.uniform(-w / 4, w / 4), rng.uniform(-d / 4, d / 4)
        b.cyl("Steel", 0.25, 12, (x, y, top + 6), 6)
        b.box("Steel", (4, 0.2, 0.2), (x, y, top + 10))
        b.box("Steel", (2.5, 0.2, 0.2), (x, y, top + 8))

def fire_escape(b, w, d, h, floor, start_floor=1):
    floors = int(h // floor)
    x = w / 2 + 1.5
    for f in range(start_floor, floors):
        z = f * floor
        b.box("Steel", (3.0, 6.0, 0.18), (x, 0, z))                  # landing grate
        b.box("Steel", (0.1, 6.0, 0.1), (x + 1.45, 0, z + 1.1))     # top rail
        b.box("Steel", (0.1, 6.0, 0.1), (x + 1.45, 0, z + 0.55))    # mid rail
        for k in range(5):
            b.box("Steel", (0.1, 0.1, 1.1), (x + 1.45, -2.9 + k * 1.45, z + 0.55))
        for t in range(int(floor / 0.55)):                          # the stair: treads climbing to the next landing
            b.box("Steel", (1.2, 0.5, 0.08), (x - 0.7, -2.2 + t * (4.4 / max(1, floor / 0.55)), z + 0.2 + t * 0.55))
        b.box("Steel", (0.1, 0.1, floor * 0.9), (x + 1.45, 3.0, z + floor * 0.45))

class Ruin(Builder):
    """Round 13 (detail pass, 2026-12-10): a collapsed building is the standing one with its top torn off along a
    jagged break line. Every box is cut where the break passes over it (long bands are cut in short pieces first, so
    the break stays jagged along them); what was above the line is gone, glass is mostly smashed out."""
    GLASS = ("GlassDark", "GlassCorp", "GlassLit", "Blind")

    def __init__(self, brk, rng):
        super().__init__()
        self.brk, self.rng = brk, rng

    def box(self, mat, size, center, rot_z=0.0):
        if mat.startswith("Neon") and self.rng.random() < 0.75:
            mat = "DarkMetal"   # most of a ruin's tubes are dead
        if mat in self.GLASS:
            if self.rng.random() < 0.8:
                return
            mat = "GlassDark"
        sx, sy, sz = size
        cx, cy, cz = center
        # long horizontal pieces are cut along their length first
        if max(sx, sy) > 3.0 and rot_z == 0.0:
            n = int(max(sx, sy) // 2.5) + 1
            for k in range(n):
                if sx >= sy:
                    self._clip(mat, (sx / n, sy, sz), (cx - sx / 2 + sx * (k + 0.5) / n, cy, cz))
                else:
                    self._clip(mat, (sx, sy / n, sz), (cx, cy - sy / 2 + sy * (k + 0.5) / n, cz))
            return
        self._clip(mat, size, center, rot_z)

    def _clip(self, mat, size, center, rot_z=0.0):
        sx, sy, sz = size
        cx, cy, cz = center
        top = self.brk(cx, cy) + self.rng.uniform(-0.4, 0.4)
        lo, hi = cz - sz / 2, cz + sz / 2
        if lo >= top:
            return
        if hi > top:
            hi = top
        if hi - lo < 0.08:
            return
        Builder.box(self, mat, (sx, sy, hi - lo), (cx, cy, (lo + hi) / 2), rot_z)

    def cyl(self, mat, radius, depth, center, segments=8, rot=None):
        if center[2] - depth / 2 < self.brk(center[0], center[1]):
            Builder.cyl(self, mat, radius, depth, center, segments, rot)


def break_line(w, d, h, floor, rng):
    """The height the building stands to at each point: a base share of its height, a tilt toward the side it fell,
    rolling waves and a deep bite out of one face."""
    base = h * rng.uniform(0.32, 0.55)
    tilt = rng.uniform(0, math.tau)
    tx, ty = math.cos(tilt), math.sin(tilt)
    waves = [(rng.uniform(0.08, 0.3), rng.uniform(0.08, 0.3), rng.uniform(0, math.tau), rng.uniform(0.6, 2.2)) for _ in range(4)]
    bite_face = rng.randrange(4)
    (nx, ny), (ux, uy) = FACES[bite_face]
    along = rng.uniform(-0.3, 0.3) * (w if bite_face in (0, 2) else d)
    bx = nx * (w / 2) + ux * along
    by = ny * (d / 2) + uy * along
    bite_r = min(w, d) * rng.uniform(0.35, 0.55)
    bite_depth = base * rng.uniform(0.5, 0.8)
    def brk(x, y):
        z = base + (x * tx + y * ty) / max(w, d) * h * 0.18
        for fx, fy, ph, amp in waves:
            z += amp * math.sin(x * fx + y * fy + ph) * (floor / 3)
        dd = ((x - bx) ** 2 + (y - by) ** 2) / bite_r ** 2
        z -= bite_depth * math.exp(-dd)
        return max(floor * 1.15, z)
    return brk, (bx, by, nx, ny, bite_r)


def collapse(b, st, w, d, h, rng, style=""):
    """Round 13: the standing facade under a jagged break, floors that end in rebar and sag, burnt rooms, the bite
    where it fell spilling a slope of rubble, slabs and facade pieces into the street."""
    floor = st["floor"]
    brk, (bx, by, nx, ny, bite_r) = break_line(w, d, h, floor, rng)
    ruin = Ruin(brk, rng)
    ruin.bms = b.bms
    facade(ruin, st, w, d, h, rng, lit_chance=0.0, style=style, hollow=True)
    body = st["body"]
    # floors: tiles of slab inside the walls, holes punched through, the last one under the break hanging and broken
    tile = max(4.0, min(w, d) / 9)
    iw, idd = w - 2 * DEPTH - 0.2, d - 2 * DEPTH - 0.2
    nxi, nyi = max(2, int(iw // tile)), max(2, int(idd // tile))
    fire = (rng.uniform(-w / 3, w / 3), rng.uniform(-d / 3, d / 3), rng.uniform(0.25, 0.45) * min(w, d))
    floors = int(h // floor)
    for f in range(0, floors + 1):
        z = f * floor
        for i in range(nxi):
            for j in range(nyi):
                x = -iw / 2 + iw * (i + 0.5) / nxi
                y = -idd / 2 + idd * (j + 0.5) / nyi
                top = brk(x, y)
                if f > 0 and (z > top - 0.3 or rng.random() < 0.1):
                    if z <= top + floor * 0.6 and rng.random() < 0.12:   # a slab that dropped onto the floor below
                        ruin_box = (iw / nxi * 0.95, idd / nyi * 0.95, 0.5)
                        b.tbox("Rubble", ruin_box, (x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), z - floor * rng.uniform(0.55, 0.85)),
                               (rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), rng.uniform(0, 0.4)))
                    continue
                near_edge = z > top - floor
                burnt = (x - fire[0]) ** 2 + (y - fire[1]) ** 2 < fire[2] ** 2 and f > 0
                mat = "Burnt" if burnt and rng.random() < 0.7 else body if f > 0 else "Roof"
                if near_edge and f > 0:
                    # the top floor left standing: sagging tiles, rebar out of the broken edge
                    if rng.random() < 0.3:
                        b.tbox(mat, (iw / nxi, idd / nyi, 0.5), (x, y, z - rng.uniform(0, 0.3)), (rng.uniform(-0.06, 0.06), rng.uniform(-0.06, 0.06), 0))
                    else:
                        b.box(mat, (iw / nxi, idd / nyi, 0.5), (x, y, z))
                    for _ in range(rng.randint(0, 2)):
                        a = (x + rng.uniform(-tile / 2, tile / 2), y + rng.uniform(-tile / 2, tile / 2), z)
                        bend = (a[0] + rng.uniform(-1.6, 1.6), a[1] + rng.uniform(-1.6, 1.6), z + rng.uniform(-0.8, 1.4))
                        b.rod("Rust", a, bend, 0.05)
                else:
                    b.box(mat, (iw / nxi, idd / nyi, 0.5 if f > 0 else 0.1), (x, y, z if f > 0 else 0.05))
    # columns on a grid, broken off under the line with rebar out of the stump
    cols_x, cols_y = max(2, int(iw // 9)), max(2, int(idd // 9))
    for i in range(1, cols_x):
        for j in range(1, cols_y):
            x = -iw / 2 + iw * i / cols_x
            y = -idd / 2 + idd * j / cols_y
            top = brk(x, y) - rng.uniform(0, floor)
            if top < floor:
                continue
            b.box(body, (0.9, 0.9, top), (x, y, top / 2))
            for _ in range(3):
                b.rod("Rust", (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), top), (x + rng.uniform(-0.9, 0.9), y + rng.uniform(-0.9, 0.9), top + rng.uniform(0.6, 1.8)), 0.05)
    # the spill: a slope of rubble out of the bite, slabs and pieces of facade on it
    out = min(12.0, max(5.0, min(w, d) * 0.3))
    (fnx, fny) = (nx, ny)
    ux, uy = -fny, fnx
    for k in range(rng.randint(14, 22)):
        s = rng.uniform(-1, 1)
        t = rng.uniform(-0.3, 1.0)
        r = rng.uniform(1.6, 4.2) * (1.2 - max(0, t) * 0.5)
        cx = bx + ux * s * bite_r * 0.9 + fnx * t * out
        cy = by + uy * s * bite_r * 0.9 + fny * t * out
        b.lump("Rubble", (cx, cy, 0), r, squash=rng.uniform(0.45, 0.7), rng=rng, subd=1)
    for k in range(rng.randint(5, 9)):
        s = rng.uniform(-1, 1)
        t = rng.uniform(0, 0.9)
        cx = bx + ux * s * bite_r + fnx * t * out
        cy = by + uy * s * bite_r + fny * t * out
        sz = (rng.uniform(2.5, 6), rng.uniform(2.5, 5), 0.5)
        b.tbox(body if rng.random() < 0.5 else "Rubble", sz, (cx, cy, rng.uniform(0.8, 2.4)), (rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7), rng.uniform(0, 3)))
        for _ in range(2):
            b.rod("Rust", (cx, cy, 1.2), (cx + rng.uniform(-1.8, 1.8), cy + rng.uniform(-1.8, 1.8), rng.uniform(0.3, 2.6)), 0.05)
    # a piece of the fallen facade lying on its face in the spill: piers with the window holes between them
    cx, cy = bx + fnx * out * 0.7, by + fny * out * 0.7
    yaw = math.atan2(fny, fnx) + rng.uniform(-0.4, 0.4)
    for k in range(3):
        off = (k - 1) * 3.2
        px, py = cx + math.cos(yaw + math.pi / 2) * off, cy + math.sin(yaw + math.pi / 2) * off
        b.tbox(body, (5.5, 1.1, 0.7), (px, py, 0.55 + k * 0.15), (rng.uniform(-0.15, 0.15), rng.uniform(0.05, 0.3), yaw))
    # small rubble everywhere at the foot, and a few markers so the bounding box stays centred on the footprint
    for _ in range(rng.randint(16, 26)):
        a = rng.uniform(0, math.tau)
        rr = rng.uniform(0.5, 1.0)
        x = math.cos(a) * (w / 2 + rng.uniform(-1, 3)) * rr
        y = math.sin(a) * (d / 2 + rng.uniform(-1, 3)) * rr
        b.lump("Rubble", (x, y, 0), rng.uniform(0.4, 1.3), squash=0.6, rng=rng, subd=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.lump("Rubble", (sx * (w / 2 + out), sy * (d / 2 + out), 0), 0.3, squash=0.5, rng=rng, subd=1)

def build(style, size_idx, cond, seed):
    st = STYLES[style]
    rng = random.Random(seed)
    reset()
    b = Builder()
    w, d, h = st["w"], st["d"], st["heights"][size_idx]
    if cond == "A":
        facade(b, st, w, d, h, rng, style=style)
        rooftop(b, st, w, d, h, rng)
        if style in ("Sprawl", "Blackout") and rng.random() < 0.7:
            fire_escape(b, w, d, h, st["floor"])
    else:
        collapse(b, st, w, d, h, rng, style=style)
    name = f"Bld_{style}_{size_idx}_{cond}"
    objs = b.objects(name + "_")
    # the loader reads "<Part>_<Material>": name objects so the material is the suffix
    for o in objs:
        mat = o.name.split("_")[-1].split(".")[0]
        o.name = f"{name}_{mat}" if o["chunk"] == 0 else f"{name}x{o['chunk']}_{mat}"
    export_fbx(os.path.join(OUT, name + ".fbx"), objs)
    render(os.path.join(OUT, name + "_preview.png"), objs, azimuth=0.75, elevation=0.35)
    tris = sum(len(o.data.polygons) for o in objs)
    print("BUILT", name, "objects", len(objs), "faces", tris)

seed = 100
# round 11 rebuilt the standing (A) kits, round 13 the collapsed (C) ones; with no names both are built
WANT = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])]
for style in STYLES:
    for size_idx in range(3):
        for cond in ("A", "C"):
            if not WANT or f"{style}_{size_idx}_{cond}" in WANT or cond in WANT:
                build(style, size_idx, cond, seed)
            seed += 1
print("BUILDINGS DONE")
