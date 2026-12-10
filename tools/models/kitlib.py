# A small modelling kit for the street pass (2026-12-10, "a pass like this over everything"): every piece is built in
# its own bmesh, transformed, dented, and merged into one mesh per material, so a prop arrives in Roblox as a handful
# of MeshParts named "<Prop>_<Material>" (the game reads the suffix: shared/Assets.lua Dress). Printed matter (posters,
# signs, graffiti) is a quad on the "Streetbill" atlas (tools/textures/streetbill.py) with its UVs set to one cell.
import bpy, bmesh, math, os, random, json
from mathutils import Vector, Matrix, Euler
from lib import material, obj_from_bmesh, export_fbx, reset, OUT, TEX

HERE = os.path.dirname(os.path.abspath(__file__))
CELLS = json.load(open(os.path.join(os.path.dirname(HERE), "textures", "streetbill.json")))["Cells"]

# Blender preview colours only (the game colours come from Assets.Materials / Assets.Surfaces)
PALETTE = {
    "RoofTile": (0.47, 0.25, 0.19),
    "Steel": (0.30, 0.31, 0.34), "DarkMetal": (0.14, 0.14, 0.16), "Rust": (0.36, 0.20, 0.12), "Housing": (0.18, 0.18, 0.2),
    "Wood": (0.42, 0.30, 0.17), "OldWood": (0.30, 0.24, 0.16), "Paint": (0.55, 0.16, 0.14), "SignGreen": (0.1, 0.42, 0.22),
    "SignWhite": (0.85, 0.85, 0.8), "Glass": (0.45, 0.65, 0.8), "GlassDark": (0.08, 0.1, 0.14), "Neon": (0.05, 0.75, 0.95),
    "NeonPink": (0.95, 0.2, 0.6), "NeonAmber": (1.0, 0.62, 0.15), "NeonRed": (1, 0.12, 0.12), "Concrete": (0.4, 0.4, 0.42),
    "DarkConcrete": (0.17, 0.17, 0.2), "Tyre": (0.05, 0.05, 0.05), "Chainlink": (0.4, 0.42, 0.45), "Burnt": (0.12, 0.1, 0.09),
    "Screen": (0.05, 0.3, 0.45), "Lens": (0.95, 0.85, 0.55), "LensDead": (0.5, 0.45, 0.35), "Chrome": (0.55, 0.57, 0.62),
    "Yellow": (0.7, 0.6, 0.15), "Hazard": (0.85, 0.65, 0.1), "Rubber": (0.06, 0.06, 0.07), "Copper": (0.72, 0.42, 0.2),
    "Bag": (0.05, 0.05, 0.06), "Cardboard": (0.5, 0.38, 0.24), "CarBlue": (0.12, 0.2, 0.32), "CarCream": (0.62, 0.58, 0.48),
    "CarGrey": (0.3, 0.31, 0.32), "Primer": (0.36, 0.36, 0.34), "Streetbill": (0.6, 0.6, 0.6), "Plaster": (0.62, 0.58, 0.5),
    "Rubble": (0.33, 0.32, 0.31), "Canvas": (0.36, 0.38, 0.3), "White": (0.85, 0.87, 0.88), "Red": (0.7, 0.12, 0.12),
}
EMIT = {"Neon": (0.1, 0.9, 1.0), "NeonPink": (1.0, 0.2, 0.6), "NeonAmber": (1.0, 0.6, 0.15), "NeonRed": (1, 0.1, 0.1),
        "Screen": (0.1, 0.6, 0.9), "Lens": (1.0, 0.85, 0.5)}
METAL = {"Steel": 0.8, "DarkMetal": 0.6, "Rust": 0.3, "Housing": 0.6, "Chrome": 0.9, "Copper": 0.8, "Paint": 0.4,
         "CarBlue": 0.4, "CarCream": 0.4, "CarGrey": 0.4, "Yellow": 0.4, "Hazard": 0.3}


def M(loc=(0, 0, 0), rot=(0, 0, 0), scale=None):
    """Matrix from a location, an XYZ Euler in degrees and an optional (sx, sy, sz)."""
    m = Matrix.Translation(Vector(loc)) @ Euler([math.radians(a) for a in rot], "XYZ").to_matrix().to_4x4()
    if scale is not None:
        m = m @ Matrix.Diagonal((*scale, 1))
    return m


class Kit:
    LIMIT = 16000

    def __init__(self, name, seed=1):
        self.name = name
        self.parts = {}          # mat -> list of [bmesh, tris]
        self.rng = random.Random(seed)

    # ------------------------------------------------------------------ plumbing
    def _merge(self, mat, t, m=None, dent=0.0, uv=False):
        if m is not None:
            bmesh.ops.transform(t, matrix=m, verts=t.verts)
        if dent:
            for v in t.verts:
                v.co += Vector((self.rng.uniform(-dent, dent), self.rng.uniform(-dent, dent), self.rng.uniform(-dent, dent)))
        tris = sum(len(f.verts) - 2 for f in t.faces)
        lst = self.parts.setdefault(mat, [[bmesh.new(), 0]])
        if lst[-1][1] + tris > self.LIMIT:
            lst.append([bmesh.new(), 0])
        lst[-1][1] += tris
        me = bpy.data.meshes.new("tmp")
        if uv and not t.loops.layers.uv:
            t.loops.layers.uv.new("UVMap")
        t.to_mesh(me)
        t.free()
        lst[-1][0].from_mesh(me)
        bpy.data.meshes.remove(me)

    # ------------------------------------------------------------------ primitives
    def box(self, mat, size, m=None, bevel=0.0, dent=0.0, segs=1):
        t = bmesh.new()
        bmesh.ops.create_cube(t, size=1.0, matrix=Matrix.Diagonal((*size, 1)))
        if bevel:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=min(bevel, min(size) * 0.45), segments=segs, affect="EDGES", profile=0.5)
        self._merge(mat, t, m, dent)

    def cyl(self, mat, r, depth, m=None, seg=16, r2=None, cap=True, dent=0.0):
        """Along local Z, centred."""
        t = bmesh.new()
        bmesh.ops.create_cone(t, cap_ends=cap, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
        self._merge(mat, t, m, dent)

    def ring(self, mat, r, tube, m=None, seg=16, tseg=6):
        """A torus in the local XY plane (tyres, hoops, coils)."""
        t = bmesh.new()
        rings = []
        for i in range(seg):
            a = i / seg * math.tau
            c, s = math.cos(a), math.sin(a)
            ringv = []
            for j in range(tseg):
                b = j / tseg * math.tau
                rr = r + tube * math.cos(b)
                ringv.append(t.verts.new((c * rr, s * rr, tube * math.sin(b))))
            rings.append(ringv)
        for i in range(seg):
            a, b = rings[i], rings[(i + 1) % seg]
            for j in range(tseg):
                t.faces.new((a[j], a[(j + 1) % tseg], b[(j + 1) % tseg], b[j]))
        self._merge(mat, t, m)

    def ball(self, mat, r, m=None, subd=2, lump=0.0, squash=1.0, seed=0):
        t = bmesh.new()
        bmesh.ops.create_icosphere(t, subdivisions=subd, radius=r)
        g = random.Random(seed)
        for v in t.verts:
            v.co.z *= squash
            if lump:
                n = v.co.normalized()
                v.co += n * g.uniform(-lump, lump)
        self._merge(mat, t, m)

    def tube(self, mat, pts, r, seg=8, cap=True):
        """A round tube through world points (cables, hoses, rebar, pipes)."""
        pts = [Vector(p) for p in pts]
        t = bmesh.new()
        rings = []
        up = Vector((0, 0, 1))
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = d.cross(up)
            if side.length < 1e-4:
                side = d.cross(Vector((1, 0, 0)))
            side.normalize()
            nrm = side.cross(d).normalized()
            ringv = [t.verts.new(p + (side * math.cos(a) + nrm * math.sin(a)) * r) for a in (k / seg * math.tau for k in range(seg))]
            rings.append(ringv)
        for a, b in zip(rings, rings[1:]):
            for j in range(seg):
                t.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
        if cap:
            t.faces.new(list(reversed(rings[0])))
            t.faces.new(rings[-1])
        self._merge(mat, t)

    def prism(self, mat, outline, depth, m=None, bevel=0.0):
        """A flat polygon (x, z) extruded along local Y by depth (centred): plates, signs, brackets."""
        t = bmesh.new()
        f = [t.verts.new((x, -depth / 2, z)) for x, z in outline]
        b = [t.verts.new((x, depth / 2, z)) for x, z in outline]
        n = len(outline)
        t.faces.new(f)
        t.faces.new(list(reversed(b)))
        for i in range(n):
            t.faces.new((f[i], b[i], b[(i + 1) % n], f[(i + 1) % n]))
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        if bevel:
            bmesh.ops.bevel(t, geom=list(t.edges), offset=bevel, segments=1, affect="EDGES", profile=0.5)
        self._merge(mat, t, m)

    def loft(self, mat_of, sections, closed=False, cap=True, m=None):
        """Rings of equal point count -> one skin. mat_of(face_centre) picks each face's material, so rust patches and
        bare metal can be painted across one smooth shell."""
        t = bmesh.new()
        rings = [[t.verts.new(p) for p in sec] for sec in sections]
        n = len(sections[0])
        faces = []
        for a, b in zip(rings, rings[1:]):
            for j in range(n if closed else n - 1):
                faces.append(t.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])))
        if cap:
            faces.append(t.faces.new(list(reversed(rings[0]))))
            faces.append(t.faces.new(rings[-1]))
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        if m is not None:
            bmesh.ops.transform(t, matrix=m, verts=t.verts)
        # split by material
        groups = {}
        for f in t.faces:
            groups.setdefault(mat_of(f.calc_center_median()) if callable(mat_of) else mat_of, []).append(f)
        for mat, fs in groups.items():
            if mat is None:   # a hole (a smashed window)
                continue
            c = t.copy()
            keep = {f.index for f in fs}
            c.faces.ensure_lookup_table()
            bmesh.ops.delete(c, geom=[f for f in c.faces if f.index not in keep], context="FACES")
            self._merge(mat, c)
        t.free()

    # ------------------------------------------------------------------ printed matter
    def bill(self, cell, w, h, m=None, curl=0.0, wave=0.0, nx=4, ny=6, seed=0, mat="Streetbill"):
        """A sheet w x h in the local XZ plane, facing -Y (stick it on a wall whose face looks along -Y), UVs on one
        atlas cell. curl lifts the lower outer corner off the wall; wave ripples the paper."""
        u0, v0, u1, v1 = CELLS[cell]
        g = random.Random(seed)
        t = bmesh.new()
        uvl = t.loops.layers.uv.new("UVMap")
        grid = []
        for j in range(ny + 1):
            row = []
            for i in range(nx + 1):
                fx, fz = i / nx, j / ny
                y = -wave * math.sin(fx * 7 + seed) * math.sin(fz * 5) - curl * max(0, (fx - 0.55) / 0.45) ** 2 * max(0, (0.45 - fz) / 0.45) ** 2
                row.append(t.verts.new(((fx - 0.5) * w, y - g.uniform(0, wave * 0.3), (fz - 0.5) * h)))
            grid.append(row)
        for j in range(ny):
            for i in range(nx):
                f = t.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
                for l in f.loops:
                    co = l.vert.co
                    l[uvl].uv = (u0 + (co.x / w + 0.5) * (u1 - u0), v0 + (co.z / h + 0.5) * (v1 - v0))
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        # face toward -Y
        for f in t.faces:
            if f.normal.y > 0:
                f.normal_flip()
        self._merge(mat, t, m, uv=True)

    # ------------------------------------------------------------------ whole-prop moves
    def warp(self, fn):
        """Move every vertex of every material: crushes, sags, tilts that must keep the pieces together."""
        for lst in self.parts.values():
            for bm, _ in lst:
                for v in bm.verts:
                    v.co = fn(v.co.copy())

    def objects(self):
        out = []
        for mat, lst in self.parts.items():
            for i, (bm, _) in enumerate(lst):
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
                emit = EMIT.get(mat)
                ob = obj_from_bmesh(self.name + (f"x{i}" if i else ""), bm, material(mat, PALETTE.get(mat, (0.5, 0.5, 0.5)),
                                    metallic=METAL.get(mat, 0.0), roughness=0.6, emission=emit))
                me = ob.data
                for p in me.polygons:
                    p.use_smooth = True
                me.set_sharp_from_angle(angle=math.radians(38))
                wn = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
                wn.keep_sharp, wn.weight, wn.mode = True, 50, "FACE_AREA"
                out.append(ob)
        self.parts = {}
        return out

    def export(self, objs=None, path=None):
        objs = objs or self.objects()
        tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs)
        export_fbx(path or os.path.join(OUT, self.name + ".fbx"), objs)
        print("BUILT", self.name, len(objs), "parts", tris, "tris")
        return objs


def sag(a, b, droop, n=10):
    """Points of a hanging cable from a to b, the middle droop below the chord."""
    a, b = Vector(a), Vector(b)
    return [a.lerp(b, i / n) - Vector((0, 0, droop * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
