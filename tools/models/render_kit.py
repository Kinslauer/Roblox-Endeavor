# Cycles stills of exported kit FBXs with the game's look, for Andy's before/after sheets. Each "<Part>_<Mat>" takes
# its colour and Roblox material from src/shared/Assets.lua (Materials / Surfaces, read here so the two never drift),
# the scanned MaterialVariant maps for that material by box projection (Roblox projects variants the same way on
# MeshParts), and Surfaces with maps in tools/textures/out (Streetbill etc.) through the mesh's own UVs.
# Run: blender -b --python tools/models/render_kit.py -- out.png [--az 0.6] [--el 0.3] [--day] [--w 1600 --h 900]
#        [--gap 2] [--rows N] [--exp 0] a.fbx b.fbx ...      (several files are laid out in a row, or in N rows)
#        A file written "a.fbx@x,y,z,yaw" is placed instead: its bottom centre at (x, y, z) after a turn of yaw degrees;
#        "a.fbx@x,y,z,yaw,w" puts its back (largest y) at y, for wall pieces. Then the camera looks at --look x,y,z.
import bpy, sys, os, math, re
from mathutils import Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCAN = os.path.join(ROOT, "tools", "textures", "out", "scan")
TEX = os.path.join(ROOT, "tools", "textures", "out")
argv = sys.argv[sys.argv.index("--") + 1:]
opts = {"exp": 0.0, "lx": None, "ly": None, "lz": None, "dist": 0.0, "az": 0.6, "el": 0.28, "w": 1600, "h": 900, "gap": 2.0, "rows": 1, "samples": 48, "lens": 40}
files, out, day = [], None, False
i = 0
while i < len(argv):
    a = argv[i]
    if a == "--day":
        day = True
    elif a.startswith("--"):
        opts[a[2:]] = float(argv[i + 1]); i += 1
    elif out is None:
        out = a
    else:
        files.append(a)
    i += 1

src = open(os.path.join(ROOT, "src", "shared", "Assets.lua")).read()
SPEC = {}
for m in re.finditer(r"^\s*(\w+)\s*=\s*\{([^\n]*?Color3\.fromRGB\((\d+),\s*(\d+),\s*(\d+)\)[^\n]*)\}", src, re.M):
    name, body = m.group(1), m.group(2)
    mat = re.search(r"Enum\.Material\.(\w+)", body)
    tr = re.search(r"Transparency\s*=\s*([\d.]+)", body)
    SPEC[name] = dict(rgb=tuple(int(m.group(k)) / 255 for k in (3, 4, 5)), mat=mat.group(1) if mat else "Plastic",
                      tr=float(tr.group(1)) if tr else 0.0, light="Light" in body)
VARIANT = {"Concrete": "Ruin_Concrete", "Metal": "Ruin_Metal", "CorrodedMetal": "Ruin_Corroded", "DiamondPlate": "Ruin_Plate",
           "Asphalt": "Ruin_Asphalt", "Slate": "Ruin_Slate", "Brick": "Ruin_Brick", "WoodPlanks": "Ruin_Planks",
           "Fabric": "Ruin_Fabric", "Ground": "Ruin_Ground", "Rock": "Ruin_Rock", "Pavement": "Ruin_Pavement",
           "Cobblestone": "Ruin_Cobble", "Mud": "Ruin_Mud", "Wood": "Ruin_Planks"}
TILE = {"Ruin_Fabric": 3, "Ruin_Planks": 6, "Ruin_Metal": 8, "Ruin_Plate": 4}
ROUGH = {"SmoothPlastic": 0.3, "Plastic": 0.5, "Rubber": 0.85, "Glass": 0.05, "Neon": 0.5, "Cardboard": 0.9, "Leather": 0.6}


def lin(x):
    return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4


bpy.ops.wm.read_factory_settings(use_empty=True)
groups = []
for f in files:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f.split("@")[0], global_scale=100.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True) if bpy.context.selected_objects else None
    groups.append([o for o in bpy.data.objects if o not in before and o.type == "MESH"])

cache = {}


def make(name):
    if name in cache:
        return cache[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    sp = SPEC.get(name, dict(rgb=(0.35, 0.35, 0.35), mat="Plastic", tr=0, light=False))
    col = (*[lin(x) for x in sp["rgb"]], 1)
    if os.path.exists(os.path.join(TEX, f"{name}_col.png")):
        def tex(kind, noncolor=True):
            n = nt.nodes.new("ShaderNodeTexImage")
            n.image = bpy.data.images.load(os.path.join(TEX, f"{name}_{kind}.png"), check_existing=True)
            if noncolor:
                n.image.colorspace_settings.name = "Non-Color"
            return n
        nt.links.new(tex("col", False).outputs["Color"], b.inputs["Base Color"])
        nt.links.new(tex("rgh").outputs["Color"], b.inputs["Roughness"])
        nt.links.new(tex("mtl").outputs["Color"], b.inputs["Metallic"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tex("nrm").outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    elif sp["mat"] == "Neon":
        b.inputs["Base Color"].default_value = col
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = 6
    elif sp["mat"] == "Glass":
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = 0.05
        b.inputs["Alpha"].default_value = 1 - sp["tr"] * 0.8
    elif sp["mat"] in VARIANT and os.path.exists(f"{SCAN}/{VARIANT[sp['mat']]}_col.png"):  # plain colour when the scans are not fetched
        scan = VARIANT[sp["mat"]]
        tile = TILE.get(scan, 10)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1 / tile)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        def tex(kind, noncolor=True):
            n = nt.nodes.new("ShaderNodeTexImage")
            n.image = bpy.data.images.load(f"{SCAN}/{scan}_{kind}.png", check_existing=True)
            n.projection = "BOX"
            n.projection_blend = 0.2
            if noncolor:
                n.image.colorspace_settings.name = "Non-Color"
            nt.links.new(mp.outputs["Vector"], n.inputs["Vector"])
            return n
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1
        mix.inputs[7].default_value = col
        nt.links.new(tex("col", False).outputs["Color"], mix.inputs[6])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        nt.links.new(tex("rgh").outputs["Color"], b.inputs["Roughness"])
        nt.links.new(tex("mtl").outputs["Color"], b.inputs["Metallic"])
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(tex("nrm").outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    else:
        b.inputs["Base Color"].default_value = col
        b.inputs["Roughness"].default_value = ROUGH.get(sp["mat"], 0.5)
    if sp["tr"] and sp["mat"] != "Glass":
        b.inputs["Alpha"].default_value = 1 - sp["tr"]
    cache[name] = m
    return m


for grp in groups:
    for o in grp:
        mat = o.name.split(".")[0].rsplit("_", 1)[-1]
        o.data.materials.clear()
        o.data.materials.append(make(mat))

PLACE = []
for f in files:
    if "@" in f:
        v = f.split("@", 1)[1].split(",")
        PLACE.append((float(v[0]), float(v[1]), float(v[2]), float(v[3]), len(v) > 4))
    else:
        PLACE.append(None)
for grp, pl in zip(groups, PLACE):
    if pl is None:
        continue
    for o in grp:
        o.rotation_euler.z += math.radians(pl[3])
        o.location.rotate(__import__("mathutils").Euler((0, 0, math.radians(pl[3]))))
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(v) for o in grp for v in o.bound_box]
    lo = Vector([min(p[k] for p in pts) for k in range(3)])
    hi = Vector([max(p[k] for p in pts) for k in range(3)])
    dy = (pl[1] - hi.y) if pl[4] else (pl[1] - (lo.y + hi.y) / 2)
    for o in grp:
        o.location += Vector((pl[0] - (lo.x + hi.x) / 2, dy, pl[2] - lo.z))
groups_auto = [g for g, pl in zip(groups, PLACE) if pl is None]

# lay the groups out in rows along X
rows = max(1, int(opts["rows"]))
per = math.ceil(max(1, len(groups_auto)) / rows)
x, row_y = 0.0, 0.0
for gi, grp in enumerate(groups_auto):
    if gi and gi % per == 0:
        x = 0.0
        row_y += 22
    pts = [o.matrix_world @ Vector(v) for o in grp for v in o.bound_box]
    lo = Vector([min(p[k] for p in pts) for k in range(3)])
    hi = Vector([max(p[k] for p in pts) for k in range(3)])
    dx = x - lo.x
    for o in grp:
        o.location.x += dx
        o.location.y += row_y - (lo.y + hi.y) / 2
        o.location.z -= lo.z
    x += (hi.x - lo.x) + opts["gap"]

objs = [o for g in groups for o in g]
bpy.context.view_layer.update()
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CPU", int(opts["samples"]), True
s.render.resolution_x, s.render.resolution_y = int(opts["w"]), int(opts["h"])
s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Medium High Contrast"
s.view_settings.exposure = opts["exp"]
w = bpy.data.worlds.new("W")
w.use_nodes = True
bg = w.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.35, 0.4, 0.5, 1) if day else (0.02, 0.025, 0.04, 1)
bg.inputs["Strength"].default_value = 1.0
s.world = w
pts = [o.matrix_world @ Vector(v) for o in objs for v in o.bound_box]
lo = Vector([min(p[k] for p in pts) for k in range(3)])
hi = Vector([max(p[k] for p in pts) for k in range(3)])
cen = (lo + hi) / 2
ext = hi - lo
if opts["lx"] is not None:
    cen = Vector((opts["lx"], opts["ly"], opts["lz"]))
bpy.ops.mesh.primitive_plane_add(size=max(ext.x, ext.y) * 6 + 40, location=(cen.x, cen.y, 0))
g = bpy.context.object
g.data.materials.append(make("Roof"))
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
s.collection.objects.link(cam)
s.camera = cam
cam.data.lens = opts["lens"]
az, el = opts["az"], opts["el"]
d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
aspect = opts["w"] / opts["h"]
fov = 2 * math.atan(18 / opts["lens"])
span = max(ext.x / aspect, ext.z, ext.y * 0.6)
dist = (span * 0.62) / math.tan(fov / 2) + max(ext.y, 4) * 0.5
if opts["dist"]:
    dist = opts["dist"]
print("EXT", tuple(round(v,2) for v in lo), tuple(round(v,2) for v in hi), "DIST", dist)
cam.location = cen + d * dist
cam.rotation_euler = (cen - cam.location).to_track_quat("-Z", "Y").to_euler()
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
s.collection.objects.link(sun)
sun.data.energy = 3.5 if day else 1.4
sun.data.color = (1.0, 0.95, 0.88) if day else (0.7, 0.8, 1.0)
sun.data.angle = 0.05
sun.rotation_euler = (math.radians(50), 0, az + math.radians(40))
if not day:
    for k, (dx, colr, e) in enumerate([(-0.5, (1.0, 0.72, 0.42), 3000), (0.6, (0.45, 0.7, 1.0), 2000)]):
        L = bpy.data.objects.new(f"L{k}", bpy.data.lights.new(f"L{k}", "AREA"))
        s.collection.objects.link(L)
        L.data.energy, L.data.color, L.data.size = e * max(1, ext.x / 30) ** 2, colr, 10
        L.location = cen + d * dist * 0.5 + Vector((dx * ext.x * 0.6, 0, 6 + ext.z * 0.4))
        L.rotation_euler = (cen - L.location).to_track_quat("-Z", "Y").to_euler()
s.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)
