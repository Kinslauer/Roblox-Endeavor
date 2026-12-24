# The rider's body for the train prototype: the public-domain (CC0) MakeHuman base mesh, morph targets, weights, eyes and
# hair, read as plain data and fitted here. MH points at a folder that holds the two downloads unzipped (see README.md).
import os, glob, json, gzip, math
import numpy as np
import bpy
from mathutils import Matrix, Vector

MH = os.environ.get("MH_DIR", "/home/user/scratch-mh")
DATA, ASSETS = os.path.join(MH, "mpfb/data"), os.path.join(MH, "assets")

def read_obj(path):
    """verts, uvs, faces [(verts, uvs)], group per face"""
    v, t, f, g, cur = [], [], [], [], ""
    for line in open(path):
        p = line.split()
        if not p:
            continue
        if p[0] == "v":
            v.append([float(x) for x in p[1:4]])
        elif p[0] == "vt":
            t.append([float(x) for x in p[1:3]])
        elif p[0] == "g":
            cur = p[1]
        elif p[0] == "f":
            c = [q.split("/") for q in p[1:]]
            vi = [int(q[0]) - 1 for q in c]
            ti = [int(q[1]) - 1 for q in c] if len(c[0]) > 1 and c[0][1] else None
            if len(vi) == 4 and vi[3] == vi[0]:
                vi, ti = vi[:3], ti and ti[:3]
            f.append((vi, ti))
            g.append(cur)
    return np.array(v), np.array(t) if t else None, f, g

BASE, BASE_UV, BASE_F, BASE_G = read_obj(os.path.join(DATA, "3dobjs/base.obj"))
N = len(BASE)

def target(name, w=1.0):
    d = np.zeros((N, 3))
    with gzip.open(os.path.join(DATA, "targets", name + ".target.gz"), "rt") as fh:
        for line in fh:
            p = line.split()
            if len(p) == 4 and p[0] != "#":
                d[int(p[0])] = [float(x) for x in p[1:]]
    return d * w

WEIGHTS = json.load(open(os.path.join(DATA, "rigs/standard/weights.game_engine.json")))["weights"]
RIG = json.load(open(os.path.join(DATA, "rigs/standard/rig.game_engine.json")))
RIG = RIG.get("bones", RIG)

def weight(bone):
    w = np.zeros(N)
    for i, x in WEIGHTS[bone]:
        w[i] = x
    return w

def macro(eth, gender="male", age="young", muscle="average", weight_="average"):
    """eth: {african|asian|caucasian: share}; the base mesh with the big shapes on."""
    d = np.zeros((N, 3))
    genders = {gender: 1.0} if isinstance(gender, str) else gender
    ages = {age: 1.0} if isinstance(age, str) else age
    for g, gw in genders.items():
        for a, aw in ages.items():
            for e, ew in eth.items():
                d += target(f"macrodetails/{e}-{g}-{a}", ew * gw * aw)
            d += target(f"macrodetails/universal-{g}-{a}-{muscle}muscle-{weight_}weight", gw * aw)
    return d

def both(name, w):
    return target(name.replace("*", "l"), w) + target(name.replace("*", "r"), w)

# the body everyone shares (clothes are cut for it); the faces only change the head
BODY = BASE + macro({"caucasian": 0.6, "asian": 0.2, "african": 0.2}, {"male": 0.95, "female": 0.05})

def face(m, details):
    d = m.copy()
    for name, w in details:
        d += both(name, w) if "*" in name else target(name, w)
    return BASE + d

FACES = [
    ("Narrow", face(macro({"caucasian": 1}, "male"), [("cheek/*-cheek-bones-incr", 0.5), ("chin/chin-width-decr", 0.3), ("nose/nose-hump-incr", 0.35), ("head/head-oval", 0.4), ("eyes/*-eye-height2-decr", 0.35)])),
    ("Broad", face(macro({"african": 1}, "male"), [("chin/chin-width-incr", 0.35), ("chin/chin-prominent-incr", 0.3), ("head/head-square", 0.35)])),
    ("Fine", face(macro({"caucasian": 0.5, "asian": 0.5}, "female"), [("cheek/*-cheek-bones-incr", 0.4), ("head/head-oval", 0.3), ("chin/chin-prominent-incr", 0.15)])),
    ("Hard", face(macro({"asian": 1}, "male"), [("chin/chin-width-incr", 0.5), ("chin/chin-bones-incr", 0.4), ("cheek/*-cheek-volume-decr", 0.5), ("head/head-rectangular", 0.35)])),
    ("Keen", face(macro({"african": 0.8, "caucasian": 0.2}, "female"), [("cheek/*-cheek-bones-incr", 0.6), ("head/head-diamond", 0.3)])),
    ("Worn", face(macro({"caucasian": 0.8, "asian": 0.2}, "male", {"young": 0.35, "old": 0.65}), [("cheek/*-cheek-volume-decr", 0.8), ("cheek/*-cheek-bones-incr", 0.5), ("eyes/*-eye-bag-incr", 0.6), ("nose/nose-hump-incr", 0.4)])),
]
W_HEAD, W_NECK = weight("head"), weight("neck_01")

def onto_body(shape):
    """a face's head on the shared body: moved and sized so the neck meets, blended down the neck"""
    ring = (W_HEAD > 0.25) & (W_HEAD < 0.75) & (np.arange(N) < 13380)
    a, b = shape[ring], BODY[ring]
    ca, cb = a.mean(0), b.mean(0)
    s = 0.5 + 0.5 * np.linalg.norm(b - cb, axis=1).mean() / np.linalg.norm(a - ca, axis=1).mean()
    moved = (shape - ca) * s + cb
    m = np.clip((W_HEAD - 0.12) / 0.7, 0, 1)
    m = m * m * (3 - 2 * m)
    return BODY + (moved - BODY) * m[:, None]

SHAPES = [onto_body(s) for _, s in FACES]
GROUND = BODY[:13380, 1].min()

def to_m(v):
    """MakeHuman decimetres, Y up, facing +Z -> Blender metres, Z up, facing -Y"""
    return np.stack([v[:, 0], -v[:, 2], v[:, 1] - GROUND], 1) * 0.1

class Clo:
    """A fitted asset (.mhclo): every vertex hangs off three of the body's."""
    def __init__(s, folder, name=None):
        name = name or os.path.basename(folder)
        s.dir = os.path.join(ASSETS, folder)
        s.v, s.uv, s.f, _ = read_obj(os.path.join(s.dir, name + ".obj"))
        s.scale, rows, on = {}, [], False
        for line in open(os.path.join(s.dir, name + ".mhclo")):
            p = line.split()
            if not p:
                continue
            if p[0] in ("x_scale", "y_scale", "z_scale"):
                s.scale["xyz".index(p[0][0])] = (int(p[1]), int(p[2]), float(p[3]))
            elif p[0] == "verts":
                on = True
            elif on:
                if p[0].lstrip("-").isdigit() and len(p) in (1, 9):
                    rows.append([int(p[0])] * 3 + [1, 0, 0, 0, 0, 0] if len(p) == 1 else [int(x) for x in p[:3]] + [float(x) for x in p[3:]])
                elif rows:
                    on = False
        r = np.array(rows, float)[:len(s.v)]
        s.i, s.w, s.d = r[:, :3].astype(int), r[:, 3:6], r[:, 6:9]
        assert len(s.i) == len(s.v), (name, len(s.i), len(s.v))
    def fit(s, body):
        k = np.array([abs(body[a][ax] - body[b][ax]) / den for ax, (a, b, den) in sorted(s.scale.items())]) if len(s.scale) == 3 else np.ones(3)
        return (body[s.i] * s.w[:, :, None]).sum(1) + s.d * k
    def weights(s):
        out = {}
        for b in WEIGHTS:
            w = weight(b)
            x = (w[s.i] * s.w).sum(1)
            if x.max() > 0.01:
                out[b] = np.clip(x, 0, 1)
        return out

def mesh(name, verts, faces, uv=None, weights=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [f[0] for f in faces])
    if uv is not None:
        lay = me.uv_layers.new(name="UVMap")
        flat = [i for f in faces for i in f[1]]
        lay.data.foreach_set("uv", uv[flat].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if weights:
        for b, w in weights.items():
            g = ob.vertex_groups.new(name=b)
            for i in np.nonzero(w > 0.002)[0]:
                g.add([int(i)], float(w[i]), "REPLACE")
    return ob

def body_part(name, keep_face, shape=None):
    """faces of the base mesh for which keep_face(vertex indices, group) holds, as an object with weights and `src` = the
    base vertex behind each of its own"""
    shape = BODY if shape is None else shape
    faces = [f for f, g in zip(BASE_F, BASE_G) if keep_face(f[0], g)]
    used = sorted({i for f in faces for i in f[0]})
    at = {i: k for k, i in enumerate(used)}
    ob = mesh(name, to_m(shape)[used], [([at[i] for i in f[0]], f[1]) for f in faces], BASE_UV,
              {b: weight(b)[used] for b in WEIGHTS if weight(b)[used].max() > 0.002})
    ob["src"] = used
    return ob

def face_keys(ob, fitted):
    """fitted: one vertex array per face -> shape keys; the mesh itself is the first face"""
    ob.shape_key_add(name="Basis", from_mix=False)
    for (nm, _), v in zip(FACES[1:], fitted[1:]):
        k = ob.shape_key_add(name=nm, from_mix=False)
        k.data.foreach_set("co", to_m(v).astype(np.float32).ravel() if v.shape[0] == len(ob.data.vertices) else v)

def armature():
    P = to_m(BODY)
    joints = {}
    for f, g in zip(BASE_F, BASE_G):
        if g.startswith("joint-"):
            joints.setdefault(g, set()).update(f[0])
    def at(spec):
        if spec.get("strategy") == "CUBE":
            return Vector(P[list(joints[spec["cube_name"]])].mean(0))
        if spec.get("strategy") == "MEAN":
            return Vector(P[spec["vertex_indices"]].mean(0))
        if spec.get("strategy") == "VERTEX":
            return Vector(P[spec["vertex_index"]])
        return Vector(spec["default_position"])
    ad = bpy.data.armatures.new("Rider")
    arm = bpy.data.objects.new("Rider", ad)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n, b in RIG.items():
        e = ad.edit_bones.new(n)
        e.head, e.tail = at(b["head"]), at(b["tail"])
        if (e.head - e.tail).length < 0.005:
            e.tail = e.head + Vector((0, 0, 0.05))
        e.roll = b.get("roll", 0)
    for n, b in RIG.items():
        if b.get("parent"):
            ad.edit_bones[n].parent = ad.edit_bones[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm

def bind(ob, arm):
    ob.parent = arm
    m = ob.modifiers.new("Rig", "ARMATURE")
    m.object = arm
    return m

def basis(d, side):
    """a frame whose Y runs along d, with X toward side"""
    y = Vector(d).normalized()
    x = Vector(side)
    x = (x - y * x.dot(y)).normalized()
    return Matrix((x, y, x.cross(y))).transposed()

def pose(arm, spec, frame=None):
    """spec: bone -> list of (axis, degrees) in world axes about the bone's head, on top of its parent; or
    ("AIM", rest frame, wanted frame): the bone's turn in the world, whatever the parent does; or ("MOVE", offset).
    ARMS (spec["arm_l"], spec["arm_r"]) = dict(hand=point, elbow=pole, dir=, side=, twist=) places a hand by two-bone IK."""
    order = []
    def walk(b):
        order.append(b)
        for c in b.children:
            walk(c)
    for b in arm.data.bones:
        if not b.parent:
            walk(b)
    B = arm.data.bones
    world, aims = {}, {}
    for b in order:
        pm = world[b.parent.name] if b.parent else Matrix.Identity(4)
        h = b.head_local
        sd = b.name[-2:]
        want = spec.get("arm" + sd)
        if want and b.name == "upperarm" + sd:
            s, e, w = pm @ h, B["lowerarm" + sd].head_local, B["hand" + sd].head_local
            l1, l2 = (e - h).length, (w - e).length
            t = Vector(want["hand"]) - s
            dist = min(t.length, (l1 + l2) * 0.995)
            t.normalize()
            ca = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
            pole = Vector(want["elbow"])
            pole = (pole - t * pole.dot(t)).normalized()
            el = s + t * l1 * ca + pole * l1 * math.sqrt(max(0, 1 - ca * ca))
            wr = s + t * dist
            rs = B["index_01" + sd].head_local - B["pinky_01" + sd].head_local
            side = Vector(want["side"])
            bend0 = (e - (h + w) / 2)
            aims["upperarm" + sd] = basis(el - s, el - (s + wr) / 2) @ basis(e - h, bend0).transposed()
            nat = aims["upperarm" + sd] @ rs
            f = want.get("twist", 0.6)
            aims["lowerarm" + sd] = basis(wr - el, nat.normalized() * (1 - f) + side * f) @ basis(w - e, rs).transposed()
            hd = B["middle_01" + sd].head_local - w
            aims["hand" + sd] = basis(want["dir"], side) @ basis(hd, rs).transposed()
        r = Matrix.Identity(4)
        for ax, deg in spec.get(b.name, []):
            if ax == "CURL":   # about the line across the hand, so that the finger closes on the palm
                sd = b.name[-1]
                across = B["index_01_" + sd].head_local - B["pinky_01_" + sd].head_local
                if b.name.startswith("thumb"):
                    across = (b.tail_local - b.head_local).cross(across)
                    across = across.cross(b.tail_local - b.head_local)
                r = r @ Matrix.Rotation(math.radians(deg if sd == "r" else -deg), 4, across.normalized())
            elif ax == "MOVE":
                r = Matrix.Translation(Vector(deg)) @ r
            else:
                r = r @ Matrix.Rotation(math.radians(deg), 4, ax if isinstance(ax, str) else Vector(ax))
        if b.name in aims:
            world[b.name] = Matrix.Translation(pm @ h) @ aims[b.name].to_4x4() @ Matrix.Translation(-h)
        else:
            world[b.name] = pm @ Matrix.Translation(h) @ r @ Matrix.Translation(-h)
    for b in order:
        pb = arm.pose.bones[b.name]
        pb.rotation_mode = "QUATERNION"
        rest = b.matrix_local
        parent = (world[b.parent.name] @ b.parent.matrix_local) if b.parent else Matrix.Identity(4)
        prest = b.parent.matrix_local if b.parent else Matrix.Identity(4)
        pb.matrix_basis = (prest.inverted() @ rest).inverted() @ parent.inverted() @ world[b.name] @ rest
        if frame is not None:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            pb.keyframe_insert("location", frame=frame)
    bpy.context.view_layer.update()

def curl(sd, k=(16, 24, 14), thumb=(0, 0, 0)):
    """fingers closing by k degrees a joint, about each finger's own cross axis"""
    out = {}
    for f in ("index", "middle", "ring", "pinky"):
        for j, d in zip(("01", "02", "03"), k if not isinstance(k, dict) else k[f]):
            out[f"{f}_{j}_{sd}"] = [("CURL", d)]
    for j, d in zip(("01", "02", "03"), thumb):
        out[f"thumb_{j}_{sd}"] = [("CURL", d)]
    return out

def legs(sit):
    s = {}
    for sd, sg in (("l", 1), ("r", -1)):
        s["thigh_" + sd] = [("Z", sg * 5 * sit), ("X", -86 * sit)]
        s["calf_" + sd] = [("X", 84 * sit)]
        s["foot_" + sd] = [("X", 2 * sit)]
    return s

def seated():
    s = {"pelvis": [("X", 8)], "spine_01": [("X", -4)], "spine_02": [("X", 4)], "spine_03": [("X", 6)], "neck_01": [("X", 2)], "head": [("X", -9)]}
    s.update(legs(1))
    s["arm_l"] = dict(hand=(0.135, -0.235, 1.005), elbow=(0.75, 0.6, -0.3), dir=(-0.22, -1, -0.22), side=(-1, 0.1, 0.12))
    s["arm_r"] = dict(hand=(-0.15, -0.20, 1.008), elbow=(-0.75, 0.6, -0.3), dir=(0.15, -1, -0.24), side=(1, 0.1, 0.12))
    s.update(curl("l", (18, 26, 14), (0, 8, 10)))
    s.update(curl("r", (22, 30, 16), (0, 8, 12)))
    return s

def standing():
    s = {"spine_03": [("X", 3)], "neck_01": [("X", 3)], "head": [("X", -5)]}
    for sd, sg in (("l", 1), ("r", -1)):
        s["arm_" + sd] = dict(hand=(sg * 0.275, -0.07, 0.885), elbow=(sg * 0.3, 1, 0), dir=(-sg * 0.02, -0.15, -1), side=(-sg * 0.55, -1, 0), twist=0.4)
        s.update(curl(sd, (16, 28, 16), (0, 8, 10)))
    return s
