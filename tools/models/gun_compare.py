# Side views of the Front's rifles beside their real measurements (2026-12-19, "accurate rifle models": "include
# side-view stills of each rifle beside its real measurements"). Each gun is put together the way the game does it
# (gunparts_lua.GUNS: the receiver of one variant, the barrel and muzzle device of others), rendered from its right
# side with an orthographic camera (true proportions), then a ruler in inches and a table of real against model are
# drawn on it. Model numbers are measured from the built meshes where they can be (overall length, height, length of
# pull, the front sight's tip); the barrel and sight radius come from the landmarks the platform builds them from.
#
# Run: blender -b --python tools/models/gun_compare.py -- [gun ...]      (GUN_NOCUT=1 for a quick layout check)
# Writes tools/models/out/compare_<gun>.png and out/compare_<gun>.json.
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gunparts as gp
sys.modules["gunparts"] = gp
import bpy
from mathutils import Vector
import gun_rifle, gun_ak, gun_garand

# game gun -> (module, platform, receiver variant, barrel variant, muzzle variant), as gunparts_lua.GUNS
GUNS = {
    "M16A1": (gun_rifle, "rifle", "ARA1", "AR20", "AR20"),
    "M4A1": (gun_rifle, "rifle", "AR16", "AR14", "AR14"),
    "AKM": (gun_ak, "ak", "AK", "AK", "AK"),
    "AK47": (gun_ak, "ak", "AK47", "AK", "AK47"),
    "AK74": (gun_ak, "ak", "AK74", "AK", "AK74"),
    "M1Garand": (gun_garand, "garand", "Garand", "Garand", "Garand"),
    "M14": (gun_garand, "garand", "M14", "M14", "M14"),
    "M1A": (gun_garand, "garand", "M1A", "M14", "M14"),
}
# published numbers (inches) and where they come from
REAL = {
    "M16A1": dict(name="M16A1", overall=38.8, barrel=20.0, sight_radius=19.75, lop=12.875, sight_height=2.6,
                  src="overall 986 mm, barrel 20 in (Wikipedia); sight radius 19.75 in (US military summary); A1 stock pull 12.875 in (Gunmann); AR sights 2.6 in over the bore"),
    "M4A1": dict(name="M4A1", overall=33.0, barrel=14.5, sight_radius=14.5, sight_height=2.6,
                 src="overall 33.0 in stock out / 29.75 in, barrel 14.5 in (Wikipedia); AR sights 2.6 in over the bore"),
    "AKM": dict(name="AKM", overall=34.6, barrel=16.3, sight_radius=14.9, sight_height=1.9,
                src="overall 880 mm, barrel 415 mm, sight radius 378 mm, sight line 48.5 mm over the bore (Wikipedia)"),
    "AK47": dict(name="AK-47", overall=34.3, barrel=16.3, sight_radius=14.9, sight_height=1.9,
                 src="overall 870 mm (Wikipedia, AK-47 and M16 comparison); barrel 415 mm"),
    "AK74": dict(name="AK-74", overall=37.1, barrel=16.3, sight_radius=14.9, sight_height=1.9,
                 src="overall 943 mm, barrel 415 mm (Wikipedia)"),
    "M1Garand": dict(name="M1 Garand", overall=43.5, barrel=24.0, sight_radius=28.0,
                     src="overall 43.5 in, barrel 24 in (Wideners, Guns Magazine); sight radius 28 in (shooters' references)"),
    "M14": dict(name="M14", overall=44.3, barrel=22.0, sight_radius=26.7,
                src="overall 44.3 in, barrel 22 in, sight radius 678 mm (Wikipedia, weaponsystems.net)"),
    "M1A": dict(name="M1A", overall=44.33, barrel=22.0, sight_radius=26.7,
                src="overall 44.33 in (AllOutdoor review), barrel 22 in"),
}
W, H = 2000, 900
K = gp.K

def build(gun):
    mod, pl, recv, barrel, muz = GUNS[gun]
    P = gp.PLATFORMS[pl]
    comp = P["components"]
    gp.reset()
    parts = []
    for var, want in ((recv, "Receiver"), (barrel, "Barrel"), (muz, "Muzzle")):
        for p in P["build"](P["variants"][var]):
            if not p.hidden and comp.get(p.group, "Receiver") == want:
                parts.append((want, p))
    objs = []
    for want, p in parts:
        o = p.make()
        o["comp"] = want
        objs.append(o)
    return objs, mod, P["variants"][recv], P["variants"][barrel]

def measure(gun, objs, mod, ro, bo):
    lo, hi = gp._bounds(objs)
    mr, mb = mod.marks(ro), mod.marks(bo)
    fy = mb["front_sight"][0]
    top = None
    for o in objs:
        if o["comp"] == "Receiver":
            continue
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            if abs(w.y / K - fy) < 0.25 and abs(w.x / K) < 0.07:        # the post itself, not its ears
                top = w.z / K if top is None else max(top, w.z / K)
    m = dict(overall=(hi.y - lo.y) / K, height=(hi.z - lo.z) / K, barrel=mb["muzzle"] - mr["bolt_face"],
             sight_radius=fy - mr["rear_sight"][0], lop=mr["trigger"] - lo.y / K, sight_height=top)
    return m, (lo, hi), mr, mb

def render(gun, objs):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CPU", 24, True
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.film_transparent = False
    s.view_settings.view_transform, s.view_settings.look = "AgX", "AgX - Base Contrast"
    w = bpy.data.worlds.new("W")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.78, 0.79, 0.8, 1)
    s.world = w
    gp.pbr_swap(objs)
    lo, hi = gp._bounds(objs)
    c = (lo + hi) / 2
    span = (hi.y - lo.y) * 1.12
    cam = gp._cam((c.x + 30, c.y, c.z - (hi.z - lo.z) * 0.12), (c.x, c.y, c.z - (hi.z - lo.z) * 0.12), ortho=span)
    gp._light(c + Vector((6, -2, 6)), c, 900)
    gp._light(c + Vector((6, 4, -2)), c, 300, color=(0.85, 0.9, 1.0))
    gp._light(c + Vector((-3, 0, 6)), c, 300)
    s.render.filepath = os.path.join(gp.OUT, f"compare_{gun}_raw.png")
    bpy.ops.render.render(write_still=True)
    return cam, span

def run(names):
    for gun in names or list(GUNS):
        objs, mod, ro, bo = build(gun)
        m, (lo, hi), mr, mb = measure(gun, objs, mod, ro, bo)
        cam, span = render(gun, objs)
        cz = cam.location.z
        json.dump(dict(gun=gun, real=REAL[gun], model=m, span=span, cy=cam.location.y / K, cz=cz / K,
                       lo=[lo.y / K, lo.z / K], hi=[hi.y / K, hi.z / K], marks=dict(r=mr, b=mb)),
                  open(os.path.join(gp.OUT, f"compare_{gun}.json"), "w"), default=list)
        print("COMPARE", gun, json.dumps(m))
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o)

if __name__ == "__main__":
    gp.run([])          # imports the platforms into gp.PLATFORMS (no flags: builds nothing)
    run(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
