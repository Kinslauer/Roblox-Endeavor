# A street corner lit like Endeavor's night, to judge the scanned material overrides (tools/textures/scans.py).
# Run: blender -b --python tools/textures/scan_preview.py -- out.png [flat]
# "flat" draws the same corner the way the live place drew it before (plain colours, no shadows, no sky light).
# 1 Blender unit = 1 stud; every face is box-mapped at the variant's StudsPerTile, as Roblox tiles a MaterialVariant.
import bpy, bmesh, os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scans import SCANS, OUT

argv = sys.argv[sys.argv.index("--") + 1:]
out, flat = argv[0], "flat" in argv[1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
by_base = {s["Base"]: (n, s) for n, s in SCANS.items()}

mats = {}
def material(base, color):
	key = (base, color)
	if key in mats:
		return mats[key]
	m = bpy.data.materials.new(f"{base}_{len(mats)}")
	m.use_nodes = True
	nt = m.node_tree
	bsdf = nt.nodes["Principled BSDF"]
	tint = [c / 255 for c in color] + [1]
	if flat or base not in by_base:
		bsdf.inputs["Base Color"].default_value = tint
		bsdf.inputs["Roughness"].default_value = 0.7
		bsdf.inputs["Metallic"].default_value = 0.6 if base in ("Metal", "DiamondPlate", "CorrodedMetal") else 0
	else:
		name, s = by_base[base]
		def tex(suffix, colorspace):
			n = nt.nodes.new("ShaderNodeTexImage")
			n.image = bpy.data.images.load(os.path.join(OUT, f"{name}_{suffix}.png"))
			n.image.colorspace_settings.name = colorspace
			return n
		col = tex("col", "sRGB")
		mul = nt.nodes.new("ShaderNodeMix")
		mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
		mul.inputs[0].default_value = 1
		nt.links.new(col.outputs[0], mul.inputs[6])
		mul.inputs[7].default_value = tint
		nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
		nt.links.new(tex("rgh", "Non-Color").outputs[0], bsdf.inputs["Roughness"])
		nt.links.new(tex("mtl", "Non-Color").outputs[0], bsdf.inputs["Metallic"])
		nm = nt.nodes.new("ShaderNodeNormalMap")
		nt.links.new(tex("nrm", "Non-Color").outputs[0], nm.inputs["Color"])
		nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
	mats[key] = m
	return m

def box(name, size, pos, base, color, rot=0):
	bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=(0, 0, rot))
	ob = bpy.context.active_object
	ob.name = name
	ob.scale = size
	bpy.ops.object.transform_apply(scale=True, rotation=True)
	studs = by_base[base][1]["Studs"] if base in by_base else 8
	bm = bmesh.new()
	bm.from_mesh(ob.data)
	uv = bm.loops.layers.uv.verify()
	for f in bm.faces:
		n = f.normal
		ax = max(range(3), key=lambda i: abs(n[i]))
		a, b = [(1, 2), (0, 2), (0, 1)][ax]
		for l in f.loops:
			w = ob.matrix_world @ l.vert.co
			l[uv].uv = (w[a] / studs, w[b] / studs)
	bm.to_mesh(ob.data)
	bm.free()
	ob.data.materials.append(material(base, color))
	return ob

# the street: asphalt, a pavement kerb, a concrete block with a shutter, a brick wall, a rusted container, rubble
box("Road", (90, 70, 1), (0, 10, -0.5), "Asphalt", (70, 70, 74))
box("Kerb", (90, 14, 1.2), (0, -18, 0.1), "Pavement", (120, 118, 112))
box("Block", (34, 16, 40), (-22, -33, 20), "Concrete", (110, 108, 104))
box("Shutter", (14, 0.6, 11), (-16, -24.8, 6.2), "Metal", (95, 100, 108))
box("Step", (16, 3, 0.8), (-16, -23.5, 0.9), "DiamondPlate", (120, 120, 120))
box("BrickWall", (30, 16, 34), (16, -33, 17), "Brick", (150, 90, 75))
box("Container", (20, 8, 8.5), (26, -4, 4.25), "CorrodedMetal", (110, 112, 108), 0.25)
box("Crate", (4, 4, 4), (-2, -6, 2), "WoodPlanks", (130, 100, 80), 0.4)
box("Tarp", (5, 4.4, 2.2), (-2, -6, 5.1), "Fabric", (100, 105, 80), 0.4)
for i, (x, y, s) in enumerate([(-6, 4, 3.4), (-9, 7, 2.2), (-4, 8, 1.6), (4, -10, 2.4)]):
	box(f"Rubble{i}", (s, s * 0.8, s * 0.6), (x, y, s * 0.25), "Slate", (90, 88, 86), i * 0.7)

# night: a cold moon, a hazy purple sky, one warm street lamp and a cold neon strip over the shutter
world = bpy.data.worlds.new("Night")
sc.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.03, 0.028, 0.06, 1)
bg.inputs[1].default_value = 0.0 if flat else 1.0
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(52), 0, math.radians(-35)))
sun = bpy.context.active_object.data
sun.energy, sun.color, sun.angle = 0.35, (0.7, 0.75, 1.0), math.radians(3)
sun.use_shadow = not flat
bpy.ops.object.light_add(type="POINT", location=(2, -12, 16))
lamp = bpy.context.active_object.data
lamp.energy, lamp.color, lamp.shadow_soft_size = 9000, (1.0, 0.72, 0.45), 1.0
lamp.use_shadow = not flat
bpy.ops.object.light_add(type="AREA", location=(-16, -23.5, 13))
strip = bpy.context.active_object
strip.data.energy, strip.data.color, strip.data.size = 1800, (0.35, 0.8, 1.0), 12
strip.data.use_shadow = not flat
strip.rotation_euler = (math.radians(70), 0, 0)
if flat:
	# no shadows and no sky light: the ambient fill the live place used everywhere
	bg.inputs[1].default_value = 6.0

bpy.ops.object.camera_add(location=(-2, 26, 6.5), rotation=(math.radians(84), 0, math.radians(178)))
sc.camera = bpy.context.active_object
sc.camera.data.lens = 30
sc.render.engine = "CYCLES"
sc.cycles.samples = int(os.environ.get("SAMPLES", "48"))
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = int(os.environ.get("W", "1280")), int(os.environ.get("H", "720"))
sc.view_settings.view_transform = "AgX"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)
