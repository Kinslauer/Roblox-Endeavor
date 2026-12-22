"""Endeavor melee kit. Blender +Y is Roblox +Z. Local zero is the palm.
Run blender -b --python-exit-code 1 --python tools/models/weapons.py
Pass -- --sheet for a lineup render as well as the verified FBXs and scenes.
"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector
import gunparts as gp
from gunparts import Part, RX, RY, RZ, T
from lib import OUT, box, export_fbx, material, obj_from_bmesh, reset, uv_box

ROOT = Path(OUT)
# The suffix on each mesh selects the corresponding surface in Assets.Dress.
COLORS = {
    "Steel": (0.149, 0.16, 0.185), "Rust": (0.22, 0.071, 0.028),
    "Wood": (0.282, 0.133, 0.048), "Gauze": (0.42, 0.353, 0.257),
    "Hazard": (0.73, 0.373, 0.022), "Copper": (0.56, 0.201, 0.054),
    "WardenRed": (0.38, 0.017, 0.024), "Paint": (0.361, 0.052, 0.025),
    "PlateSteel": (0.249, 0.267, 0.28), **gp.PAL,
}
METALS = {"Steel", "PlateSteel", "Stainless", "Gunmetal", "Copper"}


class Model:
    def __init__(self):
        self.parts = {}

    def part(self, name, surface):
        key = (name, surface)
        if key not in self.parts:
            self.parts[key] = Part(name, name, surface, name)
        return self.parts[key]

    def meshes(self):
        objects = []
        for (name, surface), p in self.parts.items():
            # These parts are authored in studs, before Weapons.Defs applies its game scale.
            assert not p.cutters
            color = COLORS[surface]
            mat = material(surface, color, metallic=0.76 if surface in METALS else 0.12,
                           roughness=0.32 if surface in METALS else 0.63,
                           emission=color if surface == "ArcCoil" else None)
            ob = obj_from_bmesh(name, p.bm, mat)
            uv_box(ob)
            gp.soften(ob)
            objects.append(ob)
        return objects


def turned(part, profile, segments=24, transform=gp.I4):
    """Profile of a turned surface, as axial position and radius pairs."""
    part.loft([[(r*math.cos(i*math.tau/segments), y, r*math.sin(i*math.tau/segments))
                for i in range(segments)] for y, r in profile], M=transform)


def winding(part, start, end, radius, width, turns, phase=0):
    # Overlapping strips, with a raised selvage and a small wobble in the pitch.
    rings = []
    for i in range(turns*20+1):
        t = i/(turns*20)
        a = t*turns*math.tau+phase
        y = start+(end-start)*t+0.013*math.sin(a+0.9)+0.004*math.sin(3*a)
        rings.append([(r*math.cos(a), y+dy*width, r*math.sin(a)) for r, dy in
                      ((radius-0.016, -0.5), (radius-0.002, -0.5), (radius, -0.42),
                       (radius-0.005, 0.46), (radius-0.014, 0.5))])
    part.loft(rings)


def handle(m, r, half, rubber=False):
    grip = m.part("Grip", "Rubber" if rubber else "Gauze")
    turned(grip, [(-half, r-0.019), (-half+0.024, r-0.009), (half-0.024, r-0.009), (half, r-0.019)])
    if rubber:
        for i in range(13):
            y = -half+0.085+i*(2*half-0.17)/12
            turned(grip, [(y-0.035, r-0.012), (y-0.025, r), (y+0.022, r), (y+0.032, r-0.012)])
    else:
        winding(grip, -half+0.1, half-0.1, r, (2*half-0.2)/9.5, 10)
    ferrules = m.part("Ferrules", "Gunmetal")
    for sign in (-1, 1):
        turned(ferrules, [(half-0.06, r-0.009), (half-0.045, r+0.009),
                          (half+0.014, r+0.009), (half+0.03, r-0.01)], transform=RX(180 if sign < 0 else 0))


def bolt(part, y, z, outer, r=0.052):
    for side in (-1, 1):
        part.cyl(r, 0.039, (side*outer, y, z), axis="X", seg=6)
        part.cyl(r*0.63, 0.054, (side*outer, y, z), axis="X", seg=12)


def pipe_club(m):
    handle(m, 0.17, 0.65)
    pipe = m.part("Pipe", "Rust")
    turned(pipe, [(-0.708, 0.128), (0.8, 0.144), (2.62, 0.139), (3.61, 0.146)])
    bands = m.part("Unions", "Steel")
    for y in (0.72, 2.87, 3.28):
        turned(bands, [(y-0.058, 0.144), (y-0.032, 0.18), (y+0.044, 0.18), (y+0.067, 0.15)])
    # Old municipal pipe with a frozen hex union and open side outlet.
    turned(pipe, [(2.91, 0.167), (2.98, 0.217), (3.205, 0.217), (3.26, 0.164)], 6)
    paint = m.part("Markings", "Hazard")
    for y, length in ((0.94, 0.157), (1.099, 0.047), (2.687, 0.069)):
        paint.cyl(0.146, length, (0, y, 0))
    for i in range(5):
        bands.cyl(0.158, 0.025, (0, 3.374+0.05*i, 0))
    head = m.part("Head", "PlateSteel")
    turned(head, [(3.493, 0.162), (3.533, 0.238), (3.622, 0.248), (3.674, 0.209),
                  (4.079, 0.209), (4.143, 0.255), (4.215, 0.255), (4.243, 0.212)])
    head.tube(0.203, 0.146, 0.328, (0, 3.868, 0.232), axis="Z")
    bands.tube(0.248, 0.146, 0.105, (0, 3.868, 0.407), axis="Z")
    m.part("Socket", "Gunmetal").cyl(0.149, 0.053, (0, 3.868, 0.213), axis="Z")
    turned(pipe, [(4.215, 0.19), (4.243, 0.232), (4.327, 0.232), (4.35, 0.198)], 8)
    bands.cyl(0.11, 0.026, (0, 4.346, 0), seg=6)
    bolt(bands, 3.854, -0.036, 0.21, 0.073)


def rebar_blade(m):
    handle(m, 0.14, 0.6)
    spine = m.part("Rebar", "Rust")
    guard = m.part("Guard", "Gunmetal")
    guard.side([(0.555, -0.437), (0.697, -0.452), (0.808, -0.158), (0.792, 0.224),
                (0.923, 0.4), (0.778, 0.431), (0.64, 0.259), (0.627, -0.196)], 0.296, bev=0.031)
    spine.cyl(0.114, 0.198, (0, -0.678, 0), seg=8)
    # Broken-back machete. The grind follows the chips along the edge.
    blade, bevel = m.part("Blade", "PlateSteel"), m.part("Grind", "Stainless")
    stations = [(0.72, -0.138, 0.183), (1.084, -0.195, 0.214), (1.155, -0.281, 0.216),
                (2.067, -0.317, 0.237), (2.106, -0.273, 0.237), (2.15, -0.322, 0.238),
                (3.483, -0.363, 0.269), (3.532, -0.312, 0.269), (3.567, -0.36, 0.27),
                (3.896, -0.374, 0.284), (4.225, -0.329, 0.355), (4.758, -0.142, 0.353),
                (5.2, 0.157, 0.186)]
    rings, edges = [], []
    for y, bottom, top in stations:
        w = 0.064 if y < 5 else 0.009
        seam = bottom+min(0.103, (top-bottom)*0.48)
        rings.append([(-w, y, seam), (w, y, seam), (w, y, top-0.013), (0, y, top), (-w, y, top-0.013)])
        edges.append([(-w, y, seam), (0, y, bottom), (w, y, seam)])
    blade.loft(rings)
    bevel.loft(edges)
    spine.cyl(0.073, 3.42, (0, 2.496, 0.221), seg=12)
    for i in range(28):
        spine.cyl(0.084, 0.036, (0, 0, 0), M=T(0, 0.876+i*0.12, 0.221) @ RZ(23 if i%2 else -23), seg=12)
    for y in (0.961, 2.737, 3.962):
        guard.box((0.182, 0.149, 0.302), (0, y, 0.127), bev=0.017)
        bolt(bevel, y, 0.051, 0.096, 0.046)
    for side in (-1, 1):
        for y in (1.379, 1.507, 1.635):
            m.part("Paint", "Paint").box((0.009, 0.066, 0.249), (0, 0, 0),
                                         M=T(side*0.064, y, -0.019) @ RX(-24))


def shock_baton(m):
    handle(m, 0.16, 0.7, True)
    chassis = m.part("Shaft", "Gunmetal")
    turned(chassis, [(-0.784, 0.137), (-0.744, 0.184), (-0.697, 0.17), (-0.675, 0.136), (0.65, 0.136),
                     (0.74, 0.222), (0.81, 0.254), (1.319, 0.254), (1.433, 0.188),
                     (3.18, 0.186), (3.28, 0.152)], 12)
    conductor = m.part("Windings", "Copper")
    glow = m.part("Coil", "ArcCoil")
    cage = m.part("Cage", "Steel")
    for i in range(3):
        y = 1.514+i*0.531
        conductor.spring(0.198, 0.019, 0.273, 6, (0, y+0.15, 0), per_turn=18)
        glow.cyl(0.219, 0.103, (0, y+0.391, 0), seg=24)
        for off in (0, 0.319, 0.464):
            cage.cyl(0.232, 0.044, (0, y+off, 0), seg=16)
    for y in (1.459, 3.112):
        turned(cage, [(y-0.063, 0.21), (y-0.034, 0.267), (y+0.036, 0.267), (y+0.06, 0.224)], 12)
    for i in range(4):
        rot = RY(45+i*90)
        cage.box((0.107, 1.712, 0.078), (0, 2.288, 0.253), M=rot, bev=0.019)
        conductor.box((0.046, 1.445, 0.026), (0, 2.292, 0.289), M=rot, bev=0.008)
        chassis.box((0.131, 0.475, 0.11), (0, 3.3625, 0.161), M=rot, bev=0.036)
    glow.cyl(0.102, 0.277, (0, 3.382, 0))
    m.part("Caution", "Hazard").cyl(0.261, 0.131, (0, 0.889, 0), seg=12)
    for side in (-1, 1):
        chassis.box((0.083, 0.324, 0.201), (0.245*side, 1.158, 0), bev=0.038)
        for i in range(3):
            glow.box((0.013, 0.041, 0.096), (side*0.287, 1.073+i*0.082, 0), bev=0.005)


def scrap_spear(m):
    handle(m, 0.13, 0.8)
    shaft = m.part("Shaft", "Wood")
    turned(shaft, [(-0.91, 0.102), (0.81, 0.116), (1.362, 0.126), (3.46, 0.109),
                   (4.97, 0.119), (5.652, 0.102)], 12)
    socket = m.part("Socket", "Rust")
    turned(socket, [(-1.029, 0.074), (-0.92, 0.136), (-0.797, 0.129)], 8)
    turned(socket, [(5.14, 0.117), (5.249, 0.144), (5.751, 0.142), (5.968, 0.086)], 10)
    lashing = m.part("Bindings", "Gauze")
    for y in (1.995, 4.862):
        winding(lashing, y, y+0.251, 0.136, 0.067, 4)
    winding(m.part("Wire", "Copper"), 5.442, 5.715, 0.154, 0.038, 8)
    blade, edge = m.part("Head", "PlateSteel"), m.part("Edges", "Stainless")
    sections = [(5.627, 0.062, 0.066), (5.852, 0.081, 0.096), (5.978, 0.276, 0.103),
                (6.187, 0.253, 0.091), (6.512, 0.176, 0.06), (7.1, 0.005, 0.004)]
    blade.loft([[(w, y, 0), (w*0.215, y, h*0.8), (-w*0.215, y, h*0.8), (-w, y, 0),
                 (-w*0.215, y, -h*0.8), (w*0.215, y, -h*0.8)] for y, h, w in sections])
    for side in (-1, 1):
        edge.loft([[(w*0.215, y, side*h*0.8), (0, y, side*h), (-w*0.215, y, side*h*0.8)]
                   for y, h, w in sections])
    bolt(edge, 5.823, 0, 0.109, 0.051)
    flag = m.part("Pennant", "WardenRed")
    winding(flag, 5.287, 5.407, 0.177, 0.091, 2)
    for length, dz in ((0.881, 0.346), (0.55, 0.463)):
        flag.loft([[(x+0.079+0.064*math.sin(8*t), 5.38-length*t+z*0.39, z-0.108-dz*t-0.044*math.sin(t*6))
                    for x, z in gp.rounded(0.035, h, 0.008, 2)]
                   for t, h in ((0, 0.102), (0.231, 0.144), (0.61, 0.118), (0.86, 0.11), (1, 0.045))])


def sledge(m):
    handle(m, 0.17, 0.8)
    shaft = m.part("Shaft", "Wood")
    turned(shaft, [(-0.935, 0.162), (-0.874, 0.195), (-0.832, 0.18), (-0.797, 0.141), (0.822, 0.142),
                   (1.866, 0.128), (3.248, 0.15), (4.25, 0.197), (5.021, 0.171)], 12)
    shoe = m.part("Sleeve", "Gunmetal")
    turned(shoe, [(3.26, 0.152), (3.292, 0.184), (3.89, 0.209), (4.184, 0.236)], 12)
    paint = m.part("Markings", "Hazard")
    for i in range(3):
        paint.cyl(0.206+i*0.003, 0.082, (0, 3.406+i*0.154, 0), seg=12)
    m.part("Wire", "Copper").spring(0.224, 0.024, 0.201, 5, (0, 3.989, 0), per_turn=24)
    # Faceted forged cheeks swell around the eye and narrow toward the polished faces.
    def head(part, stations):
        part.loft([[(x, 4.56+y, z) for y, z in ((a-b, a), (a, a-b), (a, b-a), (a-b, -a),
                   (b-a, -a), (-a, b-a), (-a, a-b), (b-a, a))] for x, a, b in stations])
    body = m.part("Head", "Gunmetal")
    head(body, [(-0.926, 0.386, 0.139), (-0.873, 0.412, 0.137), (-0.534, 0.388, 0.124),
                (-0.278, 0.451, 0.081), (0.278, 0.451, 0.081), (0.534, 0.388, 0.124),
                (0.873, 0.412, 0.137), (0.926, 0.386, 0.139)])
    faces = m.part("Faces", "PlateSteel")
    for sign in (-1, 1):
        head(faces, [(sign*x, a, b) for x, a, b in ((0.903, 0.388, 0.139), (0.955, 0.41, 0.137),
                                                  (1.026, 0.41, 0.137), (1.063, 0.369, 0.122))])
        head(paint, [(sign*0.659, 0.408, 0.129), (sign*0.77, 0.414, 0.137)])
        body.box((0.491, 0.526, 0.047), (0, 4.56, sign*0.455), bev=0.022)
        for x in (-0.177, 0.177):
            for y in (4.365, 4.755):
                faces.cyl(0.034, 0.035, (x, y, sign*0.477), axis="Z", seg=8)
        for i in range(3):
            paint.box((0.054, 0.267, 0.015), (0, 0, 0), M=T((i-1)*0.11, 4.56, sign*0.481) @ RZ(-19))
    faces.box((0.061, 0.059, 0.296), (0, 5.02, 0), bev=0.015)



# Original palm radii and forward extents, in authored studs.
KIT = {
    "PipeClub": (pipe_club, "Pipe Club", 0.17, 4.35),
    "RebarBlade": (rebar_blade, "Rebar Blade", 0.14, 5.2),
    "ShockBaton": (shock_baton, "Shock Baton", 0.16, 3.6),
    "ScrapSpear": (scrap_spear, "Scrap Spear", 0.13, 7.1),
    "Sledge": (sledge, "Sledge", 0.17, 5.05),
}


def build(name):
    model = Model()
    KIT[name][0](model)
    return model.meshes()


def export(name):
    reset()
    parts = build(name)
    path = ROOT / f"Wpn_{name}.fbx"
    export_fbx(str(path), parts)
    expected = {o.name for o in parts}
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / f"Wpn_{name}_scene.blend"), compress=True)
    reset()
    bpy.ops.import_scene.fbx(filepath=str(path), global_scale=100)
    objs = list(bpy.context.scene.objects)
    assert expected == {o.name for o in objs}
    grip, = [o for o in objs if o.name.startswith("Grip_")]
    _, _, radius, end = KIT[name]
    lo, hi = gp._bounds([grip])
    assert (lo+hi).length < 0.005 and abs(hi.x-radius) < 0.003 and abs(hi.z-radius) < 0.003
    assert abs(gp._bounds(objs)[1].y-end) < 0.015
    for o in objs:
        assert 0 < gp.tris([o]) < 20000 and o.data.uv_layers, o.name
    print("PASS", name, len(objs), "parts", gp.tris(objs), "tris", flush=True)


def sheet():
    reset()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1800, 1680
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (0.47, 0.5, 0.56)
    paper = material("Paper", (0.52, 0.52, 0.49), roughness=1)
    ink = material("Ink", (0.017, 0.021, 0.026))
    oxide = material("Oxide", (0.49, 0.06, 0.018))
    box("Paper", (0.05, 14, 14), paper, (-0.59, 0, 0))

    def label(text, y, z, size, mat=ink, align="LEFT"):
        o = gp._label(text, (-0.548, y, z), size)
        o.data.align_x = align
        o.data.materials[0] = mat

    label("ENDEAVOR    /    MELEE", -5.06, 4.65, 0.286)
    label("FIELD EQUIPMENT     /     01 - 05", 5.06, 4.65, 0.171, align="RIGHT")
    box("Line", (0.01, 10.12, 0.022), ink, (-0.551, 0, 4.326))
    for i, (name, (_, title, _, _)) in enumerate(KIT.items()):
        objs = build(name)
        z = (3.48, 1.76, 0.04, -1.54, -3.53)[i]
        label("0%d   /   %s" % (i+1, ("BLUNT", "BLADE", "ARC", "SPEAR", "HEAVY")[i]), -5.05, z+0.176, 0.158, oxide)
        label(title, -5.05, z-0.129, 0.281)
        scale = (1.393, 1.231, 1.617, 0.951, 1.157)[i]
        orient = gp.S(scale, scale, scale) @ RY(13) @ RZ(-10) @ RY(62 if name == "Sledge" else 0)
        for ob in objs:
            ob.matrix_world = orient
        lo, hi = gp._bounds(objs)
        for ob in objs:
            ob.location += Vector((-0.31-lo.x, 1.108-(lo.y+hi.y)/2, z-(lo.z+hi.z)/2))
    gp._light((7, -4, 8), (0, 0, 0), 1190, 5, (1, 0.92, 0.82))
    gp._light((6, 6, -3), (0, 0, 0), 668, 4, (0.77, 0.87, 1))
    gp._light((4, -6, -4), (0, 0, -1), 360, 3)
    gp._cam((30, 0, 0), (0, 0, 0), ortho=11.1)
    scene.render.filepath = str(ROOT / "Melee.png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    for item in KIT:
        export(item)
    if "--sheet" in sys.argv:
        sheet()
