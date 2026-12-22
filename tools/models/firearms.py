"""Build the firearm roster, then reassemble and check the exported component meshes.
Run in Blender with -- --assemble to reuse existing components and whole assets.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import gunparts as gp
import gun_compare as compare
from gunparts_lua import GUNS

OUT = Path(gp.OUT)
WHOLE = {
    "classic": ["SKS", "Mosin"],
    "makarov": ["Makarov"],
    "hammer": ["Hammer1911", "Hammer2011", "HammerM45A1", "Whisper", "WhisperMkIV"],
    "striker": ["Striker17", "DutyPistol"],
    "revolver": ["Revolver4"],
    "arc": ["ArcPistol"],
}
KIT = {
    "hammer": ["HammerCommander", "HammerRail"],
    "striker": ["Striker19", "StrikerWhisper"],
    "revolver": ["Revolver2", "Revolver6"],
    "rifle": ["Rifle10", "Rifle16", "Rifle20"],
}


def components():
    # Collect all uses first. Each variant's anchor file is written once, even
    # when the receiver and barrel are used by different builds.
    needed = {}
    for gun, (receiver, device, barrels) in GUNS.items():
        platform = compare.GUNS[gun][1]
        for name, piece in [(receiver, "Receiver"), (device, "Muzzle")] + [(b, "Barrel") for b in barrels.values()]:
            needed.setdefault((platform, name), set()).add(piece)
    for (platform, name), pieces in needed.items():
        gp.export_components(platform, name, gp.PLATFORMS[platform]["variants"][name], pieces)
    gp.run(["acc", "--components"])


def anchors(name):
    return json.loads((OUT / f"Gun_{name}.json").read_text())["anchors"]


def read_piece(name, at=(0, 0, 0)):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(OUT / f"Gun_{name}.fbx"), global_scale=100)
    parts = set(bpy.data.objects) - before
    ref, = [ob for ob in parts if ob.name.startswith("Ref_")]
    parts.remove(ref)
    # Roblox anchors are (right, up, forward). Bake the marker-relative
    # transforms into the vertices, just as HeldWeapons places the parts.
    x, z, y = at
    shift = gp.T(x, y, z) @ gp.T(*(-ref.matrix_world.translation))
    bpy.data.objects.remove(ref, do_unlink=True)
    for ob in parts:
        ob.data.transform(shift @ ob.matrix_world)
        ob.matrix_world.identity()
        suffix = ob.name.split(".")[0].rsplit("_", 1)[1]
        if ob.name.startswith("Acc_"):
            ob.name = f"{name}_{suffix}"
        ob.data.materials.clear()
        ob.data.materials.append(gp.mat(suffix))
    return sorted(parts, key=lambda ob: ob.name)


def check_whole(platform, variant):
    """Round-trip standalone FBXs and verify the groups used by hand and view animations."""
    gp.reset()
    bpy.ops.import_scene.fbx(filepath=str(OUT / f"Gun_{variant}.fbx"), global_scale=100)
    objs = list(bpy.context.scene.objects)
    groups = {o.name.split("_")[0] for o in objs}
    expected = {"Frame", "Grips", "Trigger", "Barrel"}
    if platform == "classic":
        expected = {"Stock", "Carrier", "Trigger", "Barrel"}
    elif platform == "rifle":
        expected = {"Stock", "Upper", "Lower", "Trigger", "Magazine", "Barrel"}
    elif platform == "arc":
        expected.add("Cell")
    elif platform == "revolver":
        expected.update(("Cylinder", "Hammer"))
    else:
        expected.update(("Magazine", "Slide"))
    if variant.startswith("Whisper"):
        expected.update(("Suppressor", "Light", "LightLens"))
    elif platform == "hammer":
        expected.add("Hammer")
    assert expected <= groups, (variant, expected - groups)
    lo, hi = gp._bounds(objs)
    forward = 2 if gp.PLATFORMS[platform]["kind"] == "Pistol" else 1
    assert hi[forward] > -lo[forward] and hi[forward]-lo[forward] > hi[3-forward]-lo[3-forward], variant
    for ob in objs:
        assert ob.name.rsplit("_", 1)[-1] in gp.PAL, ob.name
        assert 0 < gp.tris([ob]) < 20000, ob.name
    print("PASS", variant, gp.tris(objs), flush=True)


def check_sights(gun, barrel, objects, lo):
    mod, platform = compare.GUNS[gun][:2]
    y, z = mod.marks(mod.VARIANTS[barrel])["front_sight"]
    origin = gp.PLATFORMS[platform]["origin"]
    post, line = (y-origin.y)*gp.K, (z-origin.z)*gp.K
    graph = bpy.context.evaluated_depsgraph_get()
    hits = []
    for ob in objects:
        tree = BVHTree.FromObject(ob, graph)
        for offset in (0.004, -0.002):
            start = Vector((0, lo.y-0.1, line+offset))
            hit = tree.ray_cast(start, Vector((0, 1, 0)))[0]
            if hit is not None:
                assert offset < 0, (gun, barrel, "blocked sight", ob.name)
                hits.append(hit.y)
    # The Garand family's broad post presents its rear edge to the eye.
    assert any(abs(y-post) < 0.045 for y in hits), (gun, barrel, "missing front post")


def assemble(gun, option, street=False):
    gp.reset()
    for material in gp.PAL:
        gp.mat(material)
    receiver, device, barrels = GUNS[gun]
    barrel = barrels[option]
    rear = read_piece(receiver+"_Receiver")
    front = read_piece(barrel+"_Barrel")
    muzzle = anchors(barrel)["Muzzle"]
    tip = read_piece("Suppressor" if street else device+"_Muzzle", muzzle)
    objs = rear + front + tip
    if street:
        objs.extend(read_piece("HoloBox", anchors(receiver)["Optic"]))
    lo, hi = gp._bounds(objs)
    assert abs(gp._bounds(tip)[0].y - muzzle[2]) < 0.001, (gun, option, "muzzle gap")
    assert gp._bounds(front)[0].y < gp._bounds(rear)[1].y, (gun, option, "barrel gap")
    if not street:
        check_sights(gun, barrel, objs, lo)
        if option == "Standard":
            length = (hi.y-lo.y) / gp.K
            assert abs(length-compare.REAL[gun]["overall"]) < 0.05, (gun, length)
    if street or option == "Standard":
        name = "CarbineSD" if street else gun
        gp.export_game(name, objs)
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / f"Gun_{name}_scene.blend"), compress=True)
    print("PASS", gun, option, "street" if street else "irons", gp.tris(objs), flush=True)


if __name__ == "__main__":
    gp.run([])
    builds = list(WHOLE.items())
    if "--kit" in sys.argv:
        builds.extend(KIT.items())
    if "--assemble" not in sys.argv:
        for platform, variants in builds:
            gp.run([platform, *variants, "--export"])
        components()
    for platform, variants in builds:
        for variant in variants:
            check_whole(platform, variant)
    for gun, (_, _, barrels) in GUNS.items():
        for option in barrels:
            assemble(gun, option)
    assemble("M4A1", "Short", street=True)
