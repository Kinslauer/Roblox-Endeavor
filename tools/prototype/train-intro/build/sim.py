# Stage 1: seats the rider and drops the coat and the hood on them. Saves what the cloth came to in OUT/cloth.npz.
#   blender -b --python sim.py -- coat | stand | up | down
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import human as H, coat as C
from look import tex_mat, shoot
OUT = os.environ.get("RIDER_OUT", "/tmp/rider")
os.makedirs(OUT, exist_ok=True)
what = sys.argv[sys.argv.index("--") + 1]
t0 = time.time()
arm = H.armature()
fine = {"hand", "index", "middle", "ring", "pinky", "thumb", "foot", "ball", "calf"}
def solid(name, skip, ratio):
    ob = H.body_part(name, lambda f, g: g == "body" and not any(C.DOM[i].split("_")[0] in skip for i in f))
    H.bind(ob, arm)
    d = ob.modifiers.new("D", "DECIMATE")
    d.ratio = ratio
    C.activate(ob)
    bpy.ops.object.modifier_move_to_index(modifier="D", index=0)
    bpy.ops.object.modifier_apply(modifier="D")
    return C.collider(ob)
skin = tex_mat("skin", color=(.5, .3, .2))
def show(ob, cloth_co, faces):
    pass
if what in ("coat", "stand"):       # the same cut twice: how it lies seated, and how it hangs standing
    H.pose(arm, {}, 1)
    H.pose(arm, H.seated() if what == "coat" else H.standing(), C.SIT_AT)
    solid("Col", fine | {"head"}, 0.3)
    co = C.cut_coat()
    C.raise_collar(co)
    C.subdivide(co)
    v = C.coords(co)
    W = C.body_weights(v)
    nz = C.NECK[:, 2].mean()
    col = np.clip((v[:, 2] - (nz - 0.035)) / 0.02, 0, 1) * (np.abs(v[:, 0]) < 0.12)
    for b in W:                                    # the collar rides on the chest, not on the turning neck
        if b in ("neck_01", "head"):
            W["spine_03"] = W["spine_03"] + W[b]; W[b] = W[b] * 0
    C.give_weights(co, W)
    co.data.shade_smooth()
    if what == "coat": bpy.data.libraries.write(os.path.join(OUT, "coat.blend"), {co.data}, fake_user=True)
    C.cloth(co, arm, col, selfc=False, quality=5, shrink=-0.055, bend=0.7, mass=0.3)
    out = C.run([co])[0]
    np.savez(os.path.join(OUT, what + ".npz"), rest=v, sim=out)
    keep = co
else:
    H.pose(arm, H.seated())
    d = np.load(os.path.join(OUT, "coat.npz"))
    with bpy.data.libraries.load(os.path.join(OUT, "coat.blend")) as (src, dst):
        dst.meshes = src.meshes[:1]
    co = bpy.data.objects.new("Coat_Cloth", dst.meshes[0])
    bpy.context.collection.objects.link(co)
    C.set_coords(co, d["sim"])
    C.collider(co, 0.003, 25)
    ho = C.cut_hood()
    rest = C.coords(ho)
    row = np.arange(len(rest)) // C.HOOD_COLS
    i = np.arange(len(rest)) % C.HOOD_COLS
    side = np.minimum(i, C.HOOD_COLS - 1 - i)
    up = what == "up"
    s3 = np.clip(1 - (rest[:, 2] - 1.45) / 0.10, 0, 1)
    W = {"spine_03": s3, "head": 1 - s3} if up else {"spine_03": np.ones(len(rest))}
    if up:
        solid("Head", fine | {"thigh", "pelvis", "spine", "upperarm", "lowerarm"}, 0.5)
    C.set_coords(ho, C.posed(arm, W, rest))
    pin = np.where(side <= 1, 1.0, 0.0)
    pin[row >= C.HOOD_ROWS - 2] = 1
    if not up:
        # thrown back: every arch swung over the nape, the more the higher it stood, and left to fall there
        v = C.coords(ho)
        base = v[row * C.HOOD_COLS] * (1 - i / (C.HOOD_COLS - 1))[:, None] + v[row * C.HOOD_COLS + C.HOOD_COLS - 1] * (i / (C.HOOD_COLS - 1))[:, None]
        up_ = np.linalg.norm(v - base, axis=1)
        v = base + (v - base) * (0.72 + 0.28 * row / C.HOOD_ROWS)[:, None]      # a soft hood sinks into itself
        k = np.clip(up_ / 0.055, 0, 1)
        k = k * k * (3 - 2 * k)
        a = np.radians(84 + 30 * row / C.HOOD_ROWS) * k
        y, z = v[:, 1] - base[:, 1], v[:, 2] - base[:, 2]       # each about its own seam
        v2 = v.copy()
        v2[:, 1] = base[:, 1] + 0.01 * k + y * np.cos(a) + z * np.sin(a)
        v2[:, 2] = base[:, 2] + 0.03 * k - y * np.sin(a) + z * np.cos(a)
        C.set_coords(ho, v2)
    C.cloth(ho, None, pin, selfc=not up, quality=6, shrink=-0.03, bend=0.12 if not up else 1.0, mass=0.45 if not up else 0.25, tension=8 if not up else 14)
    out = C.run([ho], 34 if up else 62)[0]
    np.savez(os.path.join(OUT, what + ".npz"), rest=rest, sim=out)
    keep = ho
print("SIM", what, round(time.time() - t0, 1), "s", flush=True)
if "--look" in sys.argv:
    v = C.evaluated(keep)
    keep.modifiers.clear(); C.set_coords(keep, v)
    if keep.parent: keep.parent = None
    for o in list(bpy.data.objects):
        if o.name.startswith(("Col", "Head")): bpy.data.objects.remove(o)
    b = H.body_part("Body", lambda f, g: g == "body"); H.bind(b, arm); b.data.materials.append(skin)
    co.data.materials.append(tex_mat("ct", color=(.09, .095, .11), rough=.8))
    if keep is not co: keep.data.materials.append(tex_mat("hd", color=(.11, .115, .13), rough=.8))
    co.modifiers.clear()
    for k, (a, l) in enumerate((((0.4, -1.75, 1.45), (0, -.12, 1.2)), ((-1.45, -.7, 1.5), (0, -.1, 1.2)), ((-.9, 1.3, 1.7), (0, -.05, 1.3)))):
        shoot(f"/tmp/shots/{what}{k}.png", a, l, lens=50, size=(560, 620), power=70, samples=10)
