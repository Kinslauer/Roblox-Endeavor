# The Whisper (tools/models/gunparts.py -- hammer Whisper --export leaves its scene) as a GLB in its own frame.
import bpy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("RIDER_OUT", "/tmp/rider")
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "../../../models/out/Gun_Whisper_scene.blend"))
for o in bpy.data.objects:
    o.select_set(o.type == "MESH")
    if o.type == "MESH":
        b = [o.matrix_world @ __import__("mathutils").Vector(c) for c in o.bound_box]
        print("GUN", o.name, [round(min(p[i] for p in b), 2) for i in range(3)], [round(max(p[i] for p in b), 2) for i in range(3)])
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "gun.glb"), export_format="GLB", use_selection=True, export_apply=True, export_animations=False)
