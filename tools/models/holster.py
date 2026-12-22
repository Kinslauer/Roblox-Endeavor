# The arrival's hip holster (2026-12-10, intro round 4; Andy: the draw from the holster is the beat that needs the most
# work). Before this the "holstered" pistol was a second, unscaled copy of the Whisper on the thigh that popped out of
# existence when the hand came up. Now the real pistol (a copy of the HeldWeapon at its true size) waits in this
# holster, and the hand takes it out of it (client/Intro.lua, anims.py INTRO_DRAW, tools/anims/pistol_ik/holster.py).
#
# The holster is built in the HELD Whisper's own frame (Roblox axes: X the gun's right, Y the bore, Z the top of the
# gun; studs, at the hand's 0.45 scale, measured from the model's own origin). The compact Whisper of 2026-12-22:
#   Slide y -0.09..0.33 z 0.10..0.19 | Frame y -0.12..0.32 | Grips y -0.12..0.06 z -0.20..0.04 | guard down to z -0.045
#   Light y 0.26..0.39 z -0.02..0.06 (0.08 wide) | Suppressor y 0.36..0.76 (out of the open bottom)
# A speck "Ref_Gunmetal" sits on the gun's origin: client/Intro puts it on the pistol's origin.
# The holster hangs muzzle down outside the coat on the right hip, on a drop strap from the belt; the strap's top end
# is placed from the body (pistol origin at root (0.900, -0.594, -0.020), turned half round about X).
# FBX import: Roblox (x, y, z) = Blender (-x, z, y) (measured on this model), so the mesh is made in Roblox axes and
# turned at the end. Run: blender -b --python tools/models/holster.py [-- --still]  -> out/Intro_Holster.fbx
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import bpy, bmesh
from mathutils import Matrix, Vector

PAL = {"HideLeather": (0.16, 0.1, 0.06), "Gunmetal": (0.05, 0.05, 0.055)}
def mat(n):
    return material(n, PAL[n], metallic=0.9 if n == "Gunmetal" else 0.0, roughness=0.45 if n == "Gunmetal" else 0.7)

# body -> gun frame (the pistol's origin in the holster, root frame: its grip where the hand closes; turned 180 about X, with the hand's 2 degree tilt)
P = Vector((0.900, -0.594, -0.020))
c, s = 0.9994, 0.0349
def to_gun(w):
    d = Vector(w) - P
    return Vector((d.x, -c * d.y - s * d.z, s * d.y - c * d.z))

def rounded_rect(hx, z0, z1, r, n=4):
    """an XZ outline (counter-clockwise seen from +Y): half width hx, from z0 to z1, corners of radius r"""
    pts = []
    for cx, cz, a0 in ((hx - r, z1 - r, 0), (-hx + r, z1 - r, 90), (-hx + r, z0 + r, 180), (hx - r, z0 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts

def prism(name, outline_at, ys, m):
    """a closed solid lofted through rings outline_at(y) at each y (same point count)"""
    bm = bmesh.new()
    rings = []
    for y in ys:
        rings.append([bm.verts.new((x, y, z)) for x, z in outline_at(y)])
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bmesh(name, bm, mat(m))

def boolean(ob, cutter, op="DIFFERENCE"):
    mod = ob.modifiers.new("b", "BOOLEAN")
    mod.object, mod.operation, mod.solver = cutter, op, "EXACT"
    apply_mods(ob)
    bpy.data.objects.remove(cutter)

def build():
    parts = []
    # the shell: moulded leather round the slide, frame front, trigger guard and light; the suppressor leaves through
    # the open bottom. It swells a little where the light sits.
    def outer(y):
        swell = 0.006 * max(0.0, 1 - abs(y - 0.32) / 0.14)
        return rounded_rect(0.084 + swell, -0.08 - swell, 0.24, 0.045)
    def inner(y):
        return rounded_rect(0.060, -0.057, 0.217, 0.03)
    shell = prism("Holster", outer, [-0.2, 0.0, 0.18, 0.32, 0.4, 0.46], "HideLeather")
    cav = prism("Cav", inner, [-0.3, 0.0, 0.3, 0.55], "HideLeather")
    boolean(shell, cav)
    # the mouth: cut on a slant so the grip and the back of the slide stand clear for the hand (higher at the top of
    # the gun, lower under the trigger guard)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    cut = obj_from_bmesh("Cut", bm, mat("HideLeather"))
    cut.scale = (0.6, 1.0, 1.4)
    ang = math.atan2(0.075, 0.31)              # from (y 0.00, z 0.24) down to (y 0.075, z -0.07): it covers the trigger
    cut.rotation_euler = (ang, 0, 0)
    n = Vector((0, math.cos(ang), math.sin(ang)))    # the plane's normal, pointing into the kept leather
    mid = Vector((0, 0.0375, 0.085))
    cut.location = mid - n * 0.5
    bpy.context.view_layer.update()
    boolean(shell, cut)
    parts.append(shell)
    # a welt along the front edge (the seam of a moulded holster), and the stitched belt flap on the inside face
    welt = prism("HolsterWelt", lambda y: rounded_rect(0.02, 0.23, 0.262, 0.008, 2), [0.02, 0.24, 0.45], "HideLeather")
    parts.append(welt)
    flap = prism("HolsterFlap", lambda y: [(-0.106, -0.045), (-0.082, -0.045), (-0.082, 0.2), (-0.106, 0.2)], [0.03, 0.45], "HideLeather")
    parts.append(flap)
    # the drop strap: from the inside face up over the coat to the belt, a flat band
    top = to_gun((0.765, 0.02, 0.10))   # just outside the coat at the belt
    low = Vector((-0.094, 0.13, 0.078))
    bm = bmesh.new()
    w, t = 0.075, 0.014
    axis = (top - low).normalized()
    side = Vector((0, 0, 1))
    side = (side - axis * side.dot(axis)).normalized()
    thick = axis.cross(side)
    vs = []
    for p in (low, top):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(bm.verts.new(p + side * (a * w) + thick * (b * t)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vs[i], vs[j], vs[4 + j], vs[4 + i]))
    bm.faces.new((vs[3], vs[2], vs[1], vs[0]))
    bm.faces.new((vs[4], vs[5], vs[6], vs[7]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    parts.append(obj_from_bmesh("HolsterStrap", bm, mat("HideLeather")))
    # the buckle where the strap meets the flap, and a snap on the strap
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.02, 0.05, 0.085), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(-0.116, 0.1, 0.078), verts=bm.verts)
    parts.append(obj_from_bmesh("Buckle", bm, mat("Gunmetal")))
    shell_parts = [p for p in parts if p.name.endswith("HideLeather")]
    leather = join(shell_parts, "Holster_HideLeather")
    metal = parts[-1]
    metal.name = "Buckle_Gunmetal"
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.02)
    ref = obj_from_bmesh("Ref", bm, mat("Gunmetal"))
    ref.name = "Ref_Gunmetal"
    return [leather, metal, ref]

def to_blender(objs):
    """Roblox axes -> Blender axes. Measured on a real server (2026-12-10, the buckle on this model): the import
    gives Roblox (x, y, z) = Blender (-x, z, y), a turn (not a mirror), so the faces keep their winding."""
    swap = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for o in objs:
        o.data.transform(swap)
        o.data.update()

if __name__ == "__main__":
    reset()
    objs = build()
    for o in objs:
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.set_sharp_from_angle(angle=math.radians(40))
    to_blender(objs)
    for o in objs[:2]:
        uv_box(o)
    export_fbx(os.path.join(OUT, "Intro_Holster.fbx"), objs)
    print("EXPORTED holster", [(o.name, len(o.data.polygons)) for o in objs])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Intro_Holster.blend"))
