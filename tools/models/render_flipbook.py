# A pre-rendered flipbook test (owner, 2026-12-23: after the backyard first-person film, "both actually" and, on the
# card, "No, use a free picture flipbook" instead of a 2,000 Robux video upload). Renders the Line 9 car's opening
# shot path traced in Cycles, one frame at a time: the camera drifts down the aisle as the tunnel's lamps sweep past
# the windows. The frames are uploaded as Image assets (tools/textures/bodycam.py's uploader) and played by
# src/client/Flipbook.lua at the start of the ride.
#   blender -b --python tools/models/render_flipbook.py -- [first last]   -> tools/models/out/flipbook/f_###.png
# Run after train.py (car, door) and tools/textures/gen.py. Env: FPS (12), SECONDS (4), W/H (960x540), SAMPLES (32).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_intro as R
from lib import *
import bpy
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
FPS = int(os.environ.get("FPS", 12))
SECONDS = float(os.environ.get("SECONDS", 4))
W, H = int(os.environ.get("W", 960)), int(os.environ.get("H", 540))
R.SAMPLES = int(os.environ.get("SAMPLES", 32))
FRAMES = int(FPS * SECONDS)
first = int(argv[0]) if argv else 0
last = int(argv[1]) if len(argv) > 1 else FRAMES - 1
DIR = os.path.join(OUT, "flipbook")
os.makedirs(DIR, exist_ok=True)

SPEED = 38.0  # studs a second the tunnel goes by (the ride's cruising speed in Subway.lua's look)
LAMP_STEP = 26.0  # tunnel lamps every this many studs
SPAN = 160.0  # the tunnel length drawn around the car

def scene():
    R.reset()
    R.append(os.path.join(OUT, "Subway_Car_scene.blend"))
    door = R.append(os.path.join(OUT, "Subway_Door_scene.blend"))
    leaves = []
    for i, (x, y, rz) in enumerate(((-6.15, 2.0, 180), (-6.15, -2.0, 0), (6.15, 2.0, 0), (6.15, -2.0, 180))):
        group = door if i == 0 else [o.copy() for o in door]
        for o in group:
            if i:
                bpy.context.collection.objects.link(o)
            o.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(180 if x > 0 else 0), 4, "Z")
        leaves += group
    pbr_swap([o for o in bpy.data.objects if o.type == "MESH"])
    R.glassify()
    for y in (-16, 0, 16):
        R.emissive("CarLight", (0.8, 6.0, 0.2), (0, y, 10.6))
        R.light("AREA", (0, y, 10.45), 260, (0.85, 0.93, 1.0), size=2.5)
    # tunnel walls with ribs, so their motion reads; lamps move each frame
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 7.6, 0, 3.5))
        w = bpy.context.active_object
        w.scale = (0.5, SPAN, 16)
        m = bpy.data.materials.new("Tunnel")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.035, 0.034, 0.032, 1)
        b.inputs["Roughness"].default_value = 0.85
        w.data.materials.append(m)
    ribs, lamps = [], []
    n = int(SPAN / LAMP_STEP) + 1
    for i in range(n):
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 7.25, 0, 4))
            rib = bpy.context.active_object
            rib.scale = (0.4, 0.8, 14)
            rib.data.materials.append(bpy.data.materials["Tunnel"])
            ribs.append((rib, i * LAMP_STEP + 9.0))
            lamp = R.emissive("TunnelLamp", (0.25, 0.7, 0.3), (sx * 7.1, 0, 7.6), (1.0, 0.68, 0.38), 40)
            pl = R.light("POINT", (sx * 6.7, 0, 7.5), 90, (1.0, 0.7, 0.42), 0.3)
            lamps.append(([lamp, pl], i * LAMP_STEP))
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -3.4))
    cam = R.camera((1.2, -20.0, 5.4), (0.2, 10.0, 4.6), lens=24)
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 9.0
    cam.data.dof.aperture_fstop = 4.0
    return cam, ribs, lamps

def place(cam, ribs, lamps, t):
    shift = (t * SPEED) % LAMP_STEP
    for (objs, base) in lamps:
        y = (base - shift) - SPAN / 2
        for o in objs:
            o.location.y = y
    for (rib, base) in ribs:
        rib.location.y = (base - shift) - SPAN / 2
    # the camera: a slow drift down the aisle with a breath and the car's sway (two small rolls a second)
    u = t / SECONDS
    at = Vector((1.2 - 0.6 * u, -20.0 + 7.0 * u, 5.4 + 0.04 * math.sin(t * 1.3)))
    look = Vector((0.2 + 0.3 * math.sin(t * 0.7), 10.0, 4.6 + 0.05 * math.sin(t * 1.1)))
    cam.location = at
    q = (look - at).to_track_quat("-Z", "Y")
    roll = Matrix.Rotation(math.radians(0.35 * math.sin(t * 2 * math.pi * 1.1)), 4, "Z")
    cam.matrix_world = Matrix.Translation(at) @ q.to_matrix().to_4x4() @ roll

if __name__ == "__main__":
    cam, ribs, lamps = scene()
    R.setup((W, H))
    s = bpy.context.scene
    s.render.use_motion_blur = False
    for f in range(first, last + 1):
        place(cam, ribs, lamps, f / FPS)
        s.render.filepath = os.path.join(DIR, "f_%03d.png" % f)
        bpy.ops.render.render(write_still=True)
        print("FRAME", f)
    print("FLIPBOOK DONE")
