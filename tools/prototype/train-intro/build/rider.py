# Stage 2: the whole rider as one GLB: head and hands, eyes, hair, clothes with their seams and hardware, face gear.
#   blender -b --python rider.py -- [--look]      (after sim.py coat, up, down)
import sys, os, math, glob, time, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True)
import human as H, coat as C
from look import tex_mat, shoot
OUT = os.environ.get("RIDER_OUT", "/tmp/rider")
rng = np.random.default_rng(9)
arm = H.armature()
H.pose(arm, H.seated())
MATS = {}
LOOK = dict(Skin=((.5, .3, .2), .5), Eye=((.5, .5, .5), .1), Brow=((.05, .04, .03), .9), Lash=((.02, .02, .02), .9), Coat=((.09, .095, .11), .8), Trim=((.5, .28, .09), .6),
            Webbing=((.05, .05, .05), .85), Rubber=((.03, .03, .032), .55), Metal=((.35, .35, .36), .35), Lens=((.01, .012, .016), .08), Glow=((1, .5, .2), .5),
            Wrap=((.24, .21, .17), .95), Trousers=((.06, .062, .07), .85), Boots=((.04, .037, .035), .6), Scar=((.6, .35, .3), .5), Lining=((.03, .03, .035), .9))
def mat(name):
    if name not in MATS:
        c, r = LOOK.get(name, ((.1, .08, .06), .6))
        MATS[name] = tex_mat(name, color=c, rough=r, metal=1.0 if name == "Metal" else 0)
        MATS[name].name = name
    return MATS[name]

def finish(ob, m, bone=None):
    ob.data.materials.clear()
    ob.data.materials.append(mat(m))
    if bone:
        ob.vertex_groups.clear()
        ob.vertex_groups.new(name=bone).add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    if not any(x.type == "ARMATURE" for x in ob.modifiers):
        H.bind(ob, arm)
    return ob

def keys(ob, per_face):
    """per_face: vertex arrays in metres, one per face"""
    ob.shape_key_add(name="Basis", from_mix=False)
    for (nm, _), v in zip(H.FACES[1:], per_face[1:]):
        k = ob.shape_key_add(name=nm, from_mix=False)
        k.data.foreach_set("co", np.asarray(v, np.float32).ravel())

def box_uv(ob, tile=0.25, at=None):
    v = C.coords(ob) if at is None else at
    me = ob.data
    lay = me.uv_layers.active or me.uv_layers.new(name="UVMap")
    uv = np.zeros((len(me.loops), 2), np.float32)
    for p in me.polygons:
        q = v[list(p.vertices)]
        n = np.abs(np.cross(q[1] - q[0], q[2] - q[0]) + (np.cross(q[2] - q[0], q[3] - q[0]) if len(q) > 3 else 0))
        a = int(np.argmax(n))
        i, j = ((1, 2), (0, 2), (0, 1))[a]
        for li, vi in zip(p.loop_indices, p.vertices):
            uv[li] = (v[vi][i] / tile, v[vi][j] / tile)
    lay.data.foreach_set("uv", uv.ravel())

def grid(nu, nv, closed=False):
    f = []
    for j in range(nv - 1):
        for i in range(nu if closed else nu - 1):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            f.append(([a, b, b + nu, a + nu], None))
    return f

SM = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
SH = [H.to_m(s) for s in H.SHAPES]
ISB = np.arange(H.N) < 13380

# ------------------------------------------------------------------------------------------------ head, hands, eyes
def skin():
    head = H.body_part("Head", lambda f, g: g == "body" and (max(H.W_HEAD[f] + H.W_NECK[f]) > 0.02 or (abs(C.B[f][:, 0]).max() < 0.13 and C.B[f][:, 2].min() > 1.37)), H.SHAPES[0])
    src = np.array(head["src"])
    keys(head, [s[src] for s in SH])
    # where hair would grow: a mask in the vertex colours, for the shaved head
    clo = H.Clo("hair/short02")
    hv = H.to_m(clo.fit(H.SHAPES[0]))
    bvh = BVHTree.FromPolygons([tuple(p) for p in hv], [f[0] for f in clo.f])
    d = np.array([bvh.find_nearest(Vector(p))[3] for p in SH[0][src]])
    m = 1 - SM((d - 0.007) / 0.012)
    p = SH[0][src]
    m *= SM((p[:, 2] - 1.515) / 0.03) * np.where((p[:, 1] < -0.10) & (p[:, 2] < 1.655), 0, 1)
    m = C.smooth(head, np.repeat(m[:, None], 3, 1), 2)[:, 0]
    lay = head.data.uv_layers.new(name="Mask")
    lay.data.foreach_set("uv", np.array([(m[l.vertex_index], 0) for l in head.data.loops], np.float32).ravel())
    finish(head, "Skin")
    fing = {"hand", "index", "middle", "ring", "pinky", "thumb"}
    low = H.weight("lowerarm_l") + H.weight("lowerarm_r")
    hw = sum(H.weight(b) for b in H.WEIGHTS if b.split("_")[0] in fing)
    hands = H.body_part("Hands", lambda f, g: g == "body" and hw[f].max() > 0.02)
    C.subdivide(hands)
    hands.data.shade_smooth()
    finish(hands, "Skin")
    for nm, path, m in (("Eyes", "eyes/high-poly", "Eye"), ("Brows", "eyebrows/eyebrow001", "Brow"), ("Lashes", "eyelashes/" + sorted(os.listdir(H.ASSETS + "/eyelashes"))[0], "Lash")):
        c = H.Clo(path)
        fits = [H.to_m(c.fit(s)) for s in H.SHAPES]
        o = H.mesh(nm, fits[0], c.f, c.uv)
        keys(o, fits)
        finish(o, m, "head")
        print(nm, glob.glob(c.dir + "/*.png"))

HAIR = [("Crop", "short02"), ("Swept", "short04"), ("Tied", "ponytail01"), ("Bob", "bob01"), ("Braid", "braid01")]
def hair():
    for nm, f in HAIR:
        c = H.Clo("hair/" + f)
        fits = [H.to_m(c.fit(s)) for s in H.SHAPES]
        o = H.mesh("Hair_" + nm, fits[0], c.f, c.uv)
        keys(o, fits)
        finish(o, "Hair_" + nm, "head")
        if nm in ("Braid", "Bob", "Tied"):       # below the jaw it lies on the back
            z = fits[0][:, 2]
            s = 1 - SM((z - 1.36) / 0.12)
            g = o.vertex_groups.new(name="spine_03")
            hg = o.vertex_groups["head"]
            for i in np.nonzero(s > 0.01)[0]:
                g.add([int(i)], float(s[i]), "REPLACE"); hg.add([int(i)], float(1 - s[i]), "REPLACE")

# ------------------------------------------------------------------------------------------------ the coat
class Cloth:
    """A garment twice: as cut (rest) and as it fell (sim). Things are sewn on where they lie on the cut."""
    def __init__(s, rest, sim, faces, W, soft=None):
        s.soft = sim if soft is None else soft         # the fall without its small folds: stiff things lie on this
        s.rest, s.sim, s.faces, s.W = rest, sim, faces, W
        s.bvh = BVHTree.FromPolygons([tuple(v) for v in rest], faces)
        sleeve = sum(W[b] for b in W if b.startswith(("upperarm", "lowerarm")))
        s.body_faces = [f for f in faces if sleeve[f].max() < 0.55]
        s.body = BVHTree.FromPolygons([tuple(v) for v in rest], s.body_faces)
        n = np.zeros_like(sim)
        for f in faces:
            q = s.soft[f]
            k = np.cross(q[2] - q[0], q[-1] - q[1])
            n[f] += k
        s.n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    def at(s, p, ray=None, torso=False):
        bvh, faces = (s.body, s.body_faces) if torso else (s.bvh, s.faces)
        if ray is not None:
            co, n, fi, d = bvh.ray_cast(Vector(p), Vector(ray))
            if co is None:
                co, n, fi, d = bvh.find_nearest(Vector(p))
        else:
            co, n, fi, d = bvh.find_nearest(Vector(p))
        f = faces[fi]
        q = s.rest[f]
        # inverse distance squared to the corners would be lumpy: split the quad and use areas
        best = None
        for t in ((0, 1, 2), (0, 2, 3)) if len(f) == 4 else ((0, 1, 2),):
            a, b, c = q[t[0]], q[t[1]], q[t[2]]
            v0, v1, v2 = b - a, c - a, np.array(co) - a
            d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
            den = d00 * d11 - d01 * d01
            if abs(den) < 1e-16:
                continue
            v, w = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
            bad = -min(v, w, 1 - v - w)
            if best is None or bad < best[0]:
                best = (bad, [f[t[0]], f[t[1]], f[t[2]]], np.clip([1 - v - w, v, w], 0, 1))
        return best[1], best[2] / best[2].sum()
    def fix(s, name, centre, x, y, h, faces, m, turn=0.0, lift=0.0):
        """a stiff little part: flat on the cloth at one point instead of following every fold"""
        def point(p):
            i, w = s.at(p, (0, 1, 0))
            return (s.soft[i] * w[:, None]).sum(0), (s.n[i] * w[:, None]).sum(0), {b: float((v[i] * w).sum()) for b, v in s.W.items()}
        c, n, W = point(centre)
        r = point((centre[0] + 0.02, centre[1], centre[2]))[0] - point((centre[0] - 0.02, centre[1], centre[2]))[0]
        n /= np.linalg.norm(n)
        r = r - n * (r @ n); r /= np.linalg.norm(r)
        u = np.cross(n, r)
        if u[2] < 0:
            u = -u
        ca, sa = math.cos(turn), math.sin(turn)
        v = np.array([c + r * (a * ca - b * sa) + u * (a * sa + b * ca) + n * (q + lift) for a, b, q in zip(x, y, h)])
        W = {b: np.full(len(v), w) for b, w in W.items() if w > 0.01}
        ob = H.mesh(name, C.unpose(arm, W, v), faces)
        C.give_weights(ob, W)
        box_uv(ob, 0.06, v)
        return finish(ob, m)
    def sew(s, name, pts, h, faces, m, ray=None, uv=None, tile=0.12, torso=False):
        """pts (n,3) on or near the cut; h: how far each stands off the cloth"""
        idx, wt = zip(*[s.at(p, ray, torso) for p in pts])
        idx, wt = np.array(idx), np.array(wt)
        nn = (s.n[idx] * wt[:, :, None]).sum(1)
        nn /= np.linalg.norm(nn, axis=1)[:, None]
        v = (s.soft[idx] * wt[:, :, None]).sum(1) + nn * np.asarray(h)[:, None]
        W = {b: (w[idx] * wt).sum(1) for b, w in s.W.items()}
        W = {b: w for b, w in W.items() if w.max() > 0.01}
        ob = H.mesh(name, C.unpose(arm, W, v), faces)
        C.give_weights(ob, W)
        if uv is None:
            box_uv(ob, tile, np.asarray(pts))
        else:
            lay = ob.data.uv_layers.new(name="UVMap")
            lay.data.foreach_set("uv", np.asarray(uv, np.float32)[[l.vertex_index for l in ob.data.loops]].ravel())
        return finish(ob, m)

def patch(w, h, nx, ny, t, edge=0.004, round_=0.0):
    """a flat piece w x h: x, y, height; a stitched edge that rolls down to the cloth"""
    xs, ys = np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny)
    X, Y = np.meshgrid(xs, ys)
    if round_:
        k = np.maximum(0, np.abs(X) - (w / 2 - round_)) / round_
        l = np.maximum(0, np.abs(Y) - (h / 2 - round_)) / round_
        r = np.maximum(1, np.hypot(k, l))
        X = np.sign(X) * np.where(k * l > 0, (w / 2 - round_) + k / r * round_, np.abs(X))
        Y = np.sign(Y) * np.where(k * l > 0, (h / 2 - round_) + l / r * round_, np.abs(Y))
    d = np.minimum(w / 2 - np.abs(X), h / 2 - np.abs(Y))
    H_ = t * np.sqrt(np.clip(d / edge, 0, 1)) - 0.0012 * np.exp(-((d - edge * 1.7) / 0.0012) ** 2)
    H_ = np.where(d < 1e-6, -0.002, H_)
    return X.ravel(), Y.ravel(), H_.ravel(), grid(nx, ny)

def tube_faces(nr, nl):
    return grid(nr, nl, closed=True)

def cord(cl, name, path, r, m, off=None, n=60, nr=8):
    """a round cord lying on the cloth along path (cut coordinates)"""
    P = np.array([C.spline([(i / (len(path) - 1), *p) for i, p in enumerate(path)], u) for u in np.linspace(0, 1, n)])
    T = np.gradient(P, axis=0)
    pts, h, uv = [], [], []
    for k in range(n):
        co, nrm, _, _ = cl.bvh.find_nearest(Vector(P[k]))
        nrm = np.array(nrm)
        sd = np.cross(T[k], nrm); sd /= np.linalg.norm(sd)
        for i in range(nr):
            a = 2 * math.pi * i / nr
            pts.append(np.array(co) + sd * math.cos(a) * r)
            h.append(r * 0.7 + math.sin(a) * r)
            uv.append((i / nr, k / n * 20))
    return cl.sew(name, pts, h, tube_faces(nr, n), m, uv=uv)

def strap(cl, name, path, w, t, m, n=80, nx=7, lift=0.0, wob=0.0):
    P = np.array([C.spline([(i / (len(path) - 1), *p) for i, p in enumerate(path)], u) for u in np.linspace(0, 1, n)])
    T = np.gradient(P, axis=0)
    pts, h, uv = [], [], []
    for k in range(n):
        co, nrm, _, _ = cl.body.find_nearest(Vector(P[k]))
        nrm = np.array(nrm)
        sd = np.cross(T[k], nrm); sd /= np.linalg.norm(sd)
        for i in range(nx):
            x = (i / (nx - 1) - 0.5) * 2
            edge = i in (0, nx - 1)
            pts.append(np.array(co) + sd * x * w / 2)
            h.append((-0.001 if edge else t) + lift)
            uv.append((i / (nx - 1), k / n * np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / w))
    return cl.sew(name, pts, h, grid(nx, n), m, uv=uv, torso=True)

def lathe(name, prof, seg, M, m, bone="head", caps=True):
    v, f = [], []
    for r, z in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v.append(M @ Vector((r * math.cos(a), r * math.sin(a), z)))
    f = grid(seg, len(prof), closed=True)
    if caps:
        f.append((list(range(seg * (len(prof) - 1), seg * len(prof))), None))
    return np.array(v), f

SKIRT = {}
def stand_key(ob):
    """the shape "Stand": below the belt the cloth goes to where it hangs when the rider is on their feet"""
    from mathutils.kdtree import KDTree
    a, d = SKIRT["sit"], SKIRT["stand"] - SKIRT["sit"]
    d = d * (np.clip((1.14 - a[:, 2]) / 0.10, 0, 1) * (SKIRT["arm"] < 0.05))[:, None]
    kd = KDTree(len(a))
    for i, p in enumerate(a):
        kd.insert(p, i)
    kd.balance()
    ob.shape_key_add(name="Basis", from_mix=False)
    k = ob.shape_key_add(name="Stand", from_mix=False)
    for i, v in enumerate(ob.data.vertices):
        if i < len(a) and ob.name == "Coat__Coat":       # the cloth itself: the same vertex in both drapes
            k.data[i].co = v.co + Vector(d[i])
            continue
        near = kd.find_n(v.co, 4)
        w = np.array([1 / (1e-4 + n[2]) for n in near])
        k.data[i].co = v.co + Vector((d[[n[1] for n in near]] * (w / w.sum())[:, None]).sum(0))

def coat():
    with bpy.data.libraries.load(os.path.join(OUT, "coat.blend")) as (src, dst):
        dst.meshes = src.meshes[:1]
    ob = bpy.data.objects.new("Coat", dst.meshes[0])
    bpy.context.collection.objects.link(ob)
    d = np.load(os.path.join(OUT, "coat.npz"))
    rest = C.coords(ob)
    W = {k: w for k, w in C.weights_of_mesh(ob, d["groups"]).items()} if "groups" in d else None
    W = C.body_weights(rest)
    for b in ("neck_01", "head"):
        W["spine_03"] = W["spine_03"] + W[b]; W[b] = W[b] * 0
    nz = C.NECK[:, 2].mean()
    k = np.clip((rest[:, 2] - (nz - 0.05)) / 0.03, 0, 1) * (np.abs(rest[:, 0]) < 0.13)     # collar: chest only
    tot = sum(W.values())
    for b in W:
        W[b] = W[b] / tot * (1 - k)
    W["spine_03"] = W["spine_03"] + k
    # weights of a skirt follow both the hip and the thigh, softly
    ws = np.stack(list(W.values()), 1)
    ws = C.smooth(ob, ws, 6)
    W = {b: ws[:, i] for i, b in enumerate(W) if ws[:, i].max() > 0.01}
    low = (rest[:, 2] < 1.10) & (np.abs(rest[:, 0]) < 0.34)      # the skirt never follows the hand that lies on it
    for b in W:
        if b.startswith(("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")):
            W[b][low] = 0
    W["pelvis"][low & (sum(W.values()) < 0.05)] = 1
    sim = C.smooth(ob, d["sim"], 2, 0.4)
    faces = [list(p.vertices) for p in ob.data.polygons]
    soft = C.smooth(ob, sim, 14, 0.5)
    soft = soft + (C.smooth(ob, sim - soft, 14, 0.5))          # give back what smoothing shrank
    cl = Cloth(rest, sim, faces, W, soft)
    SKIRT["arm"] = sum(W[b] for b in W if b.startswith(("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb")))
    SKIRT["sit"] = C.unpose(arm, W, sim)
    H.pose(arm, H.standing())
    SKIRT["stand"] = C.unpose(arm, W, C.smooth(ob, np.load(os.path.join(OUT, "stand.npz"))["sim"], 2, 0.4))
    H.pose(arm, H.seated())
    C.set_coords(ob, SKIRT["sit"])
    C.give_weights(ob, W)
    box_uv(ob, 0.20, rest)
    s = ob.modifiers.new("Rim", "SOLIDIFY")
    s.thickness, s.offset, s.use_rim_only = 0.005, -1, True
    C.activate(ob)
    bpy.ops.object.modifier_apply(modifier="Rim")
    finish(ob, "Coat")
    ob.data.shade_smooth()
    zc, front = 1.2, lambda x, z: (x, -0.6, z)
    # storm flap down the front, over a zip that shows at the collar
    x, y, h, f = patch(0.052, 0.66, 9, 90, 0.004)
    pts = [front(a + 0.012, 1.085 + b) for a, b in zip(x, y)]
    cl.sew("Coat_Flap", pts, h, f, "Coat", ray=(0, 1, 0), tile=0.2)
    for i, z in enumerate((1.355, 1.255, 1.155, 1.055, 0.955)):       # press studs
        a = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        rr = [r for r in (0.0085, 0.0075, 0.005, 0.0002) for t in a]
        tt = np.tile(a, 4)
        hh = [q for q in (0.003, 0.0062, 0.0068, 0.0058) for _ in a]
        cl.fix(f"Coat_Stud{i}", front(0.014, z), rr * np.cos(tt), rr * np.sin(tt), hh, grid(14, 4, True), "Metal")
    # chest and waist pockets: a bellows bag under a flap
    for sg in (-1, 1):
        for zc, w, ht, xc, nm in ((1.225, 0.115, 0.125, 0.112, "A"),):     # no hip pockets: seated, the sleeves lie on them
            x, y, h, f = patch(w, ht, 24, 24, 0.012, 0.007, 0.012)
            sag = 0.006 * np.exp(-((y / ht + 0.18) / 0.25) ** 2) * (1 - (2 * x / w) ** 2)
            cl.sew(f"Coat_Pocket{nm}{sg}", [front(sg * xc + a, zc + b) for a, b in zip(x, y)], h + sag, f, "Coat", ray=(0, 1, 0), tile=0.2)
            x, y, h, f = patch(w + 0.012, 0.05, 24, 12, 0.005, 0.004, 0.008)
            y2 = y - 0.012 * (1 - np.abs(2 * x / w)) * (y < 0) * (-y / 0.025)
            cl.sew(f"Coat_PocketFlap{nm}{sg}", [front(sg * xc + a, zc + ht / 2 - 0.012 + b) for a, b in zip(x, y2)], h + 0.0135, f, "Coat", ray=(0, 1, 0), tile=0.2)
            x, y, h, f = patch(0.022, 0.034, 7, 9, 0.003, 0.003)
            cl.fix(f"Coat_Tab{nm}{sg}", front(sg * xc, zc + ht / 2 - 0.047), x, y, h, f, "Trim", lift=0.021)
        # raglan seam from the collar to the armpit, side seam, sleeve seam
        cord(cl, f"Coat_SeamF{sg}", [(sg * 0.085, -0.10, 1.425), (sg * 0.125, -0.115, 1.36), (sg * 0.155, -0.10, 1.29), (sg * 0.165, -0.06, 1.235)], 0.0018, "Coat")
        cord(cl, f"Coat_SeamB{sg}", [(sg * 0.075, 0.07, 1.44), (sg * 0.13, 0.09, 1.38), (sg * 0.165, 0.08, 1.31), (sg * 0.17, 0.04, 1.24)], 0.0018, "Coat")
        # sleeve: elbow panel, an arm band in the life's colour, a cuff band with a strap
        S, E, Wr = (np.array(arm.data.bones[f"{b}_{'l' if sg > 0 else 'r'}"].head_local) for b in ("upperarm", "lowerarm", "hand"))
        def ring(A, B_, u0, u1, nl, na, prof, nm, m, tile=0.2):
            ax = (B_ - A) / np.linalg.norm(B_ - A)
            e1 = np.cross(ax, [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
            pts, h = [], []
            for j in range(nl):
                u = u0 + (u1 - u0) * j / (nl - 1)
                for i in range(na):
                    t = 2 * math.pi * i / na
                    c = A + (B_ - A) * u
                    pts.append(c + (e1 * math.cos(t) + e2 * math.sin(t)) * 0.075)
                    h.append(prof(j / (nl - 1)))
            return cl.sew(nm, pts, h, grid(na, nl, True), m, tile=tile)
        roll = lambda t: (lambda q: t * math.sqrt(max(0, min(1, q * 5, (1 - q) * 5))) - (0.002 if q in (0, 1) else 0))
        ring(S, E, 0.50, 0.63, 31, 72, lambda q: 0.0055 if 0 < q < 1 else -0.004, f"Coat_ArmBand{sg}", "Trim")
        ring(E, Wr, 0.80, 0.985, 11, 48, roll(0.005), f"Coat_Cuff{sg}", "Coat")
        ring(E, Wr, 0.86, 0.93, 6, 48, roll(0.009), f"Coat_CuffStrap{sg}", "Webbing", 0.05)
        # shoulder patch: a harder panel over the point of the shoulder
        x, y, h, f = patch(0.13, 0.15, 24, 24, 0.0055, 0.004, 0.03)
        c = np.array((sg * 0.175, 0.0, 1.60))
        cl.sew(f"Coat_Yoke{sg}", [c + np.array((sg * b * 0.9, a, -abs(b) * 0)) for a, b in zip(x, y)], h, f, "Lining", ray=(-sg * 0.12, 0, -1), tile=0.1)
    cord(cl, "Coat_Hem", [(0.21 * math.sin(t), -0.045 - 0.165 * math.cos(t), rest[:, 2].min() + 0.012) for t in np.linspace(0, 2 * math.pi, 24)], 0.0035, "Coat", n=160)
    # one sling across the chest, over the left shoulder: webbing, a buckle, a slider
    sling = [(-0.21, 0.02, 1.05), (-0.17, -0.13, 1.12), (-0.05, -0.16, 1.24), (0.055, -0.14, 1.34), (0.115, -0.075, 1.43), (0.125, 0.0, 1.455), (0.10, 0.08, 1.42), (-0.03, 0.12, 1.28), (-0.17, 0.09, 1.10), (-0.21, 0.02, 1.05)]
    strap(cl, "Sling", sling, 0.036, 0.004, "Webbing", n=170, lift=0.016)
    x, y, h, f = patch(0.052, 0.040, 12, 10, 0.008, 0.003, 0.006)
    a = math.radians(-42)
    cl.fix("Sling_Buckle", front(0.018, 1.30), x, y, h, f, "Metal", turn=a, lift=0.021)
    return cl

def hoods(cl):
    for nm in ("up", "down"):
        d = np.load(os.path.join(OUT, nm + ".npz"))
        ob = C.cut_hood()
        ob.name = "Hood_" + nm.capitalize()
        rest = C.coords(ob)
        s3 = np.clip(1 - (rest[:, 2] - 1.45) / 0.10, 0, 1)
        W = {"spine_03": s3, "head": 1 - s3} if nm == "up" else {"spine_03": np.ones(len(rest))}
        sim = C.smooth(ob, d["sim"], 2 if nm == "up" else 3, 0.45)
        cols = C.HOOD_COLS
        ed = sim[:cols]                                       # the drawn hem round the face
        r, nr = 0.0065, 8
        T = np.gradient(ed, axis=0)
        inw = sim[cols * 2:cols * 3] - ed
        pts = []
        for k in range(cols):
            t = T[k] / np.linalg.norm(T[k])
            a = inw[k] - t * (inw[k] @ t); a /= max(np.linalg.norm(a), 1e-6)
            b = np.cross(t, a)
            for i in range(nr):
                q = 2 * math.pi * i / nr
                pts.append(ed[k] + a * (math.cos(q) * r + r * 0.5) + b * math.sin(q) * r * 0.75)
        hem = H.mesh(ob.name + "_Hem", C.unpose(arm, {b: np.repeat(w[:cols], nr) for b, w in W.items()}, np.array(pts)), tube_faces(nr, cols))
        C.give_weights(hem, {b: np.repeat(w[:cols], nr) for b, w in W.items()})
        box_uv(hem, 0.2)
        finish(hem, "Coat")
        C.set_coords(ob, C.unpose(arm, W, sim))
        C.give_weights(ob, W)
        box_uv(ob, 0.20, rest)
        C.subdivide(ob)
        s = ob.modifiers.new("Thick", "SOLIDIFY")
        s.thickness, s.offset = 0.004, 0
        C.activate(ob)
        bpy.ops.object.modifier_apply(modifier="Thick")
        finish(ob, "Coat")
        ob.data.shade_smooth()
    for sg in (-1, 1):
        L = 0.15 if sg > 0 else 0.12
        cord(cl, f"Cord{sg}", [(sg * 0.055, -0.13, 1.415), (sg * 0.062, -0.15, 1.37), (sg * 0.057, -0.16, 1.415 - L)], 0.0027, "Trim", n=30)
        cord(cl, f"CordEnd{sg}", [(sg * 0.057, -0.16, 1.415 - L), (sg * 0.057, -0.16, 1.405 - L), (sg * 0.057, -0.16, 1.392 - L)], 0.0048, "Metal", n=8)

def trousers():
    c = H.Clo("clothes/male_casualsuit01")
    v = H.to_m(c.fit(H.BODY))
    # shirt and trousers are one mesh: the shirt above the belt stays out
    fs = [f for f in c.f if max(v[i][2] for i in f[0]) < 1.02 and max(abs(v[i][0]) for i in f[0]) < 0.27]
    use = sorted({i for f in fs for i in f[0]})
    at = {i: k for k, i in enumerate(use)}
    W = {b: w[use] for b, w in c.weights().items()}
    o = H.mesh("Trousers", v[use], [([at[i] for i in f[0]], f[1]) for f in fs], c.uv)
    C.give_weights(o, {b: w for b, w in W.items() if w.max() > 0.01})
    finish(o, "Trousers")
    s = H.Clo("clothes/shoes03")
    o = H.mesh("Boots", H.to_m(s.fit(H.BODY)), s.f, s.uv)
    C.give_weights(o, s.weights())
    finish(o, "Boots")

# ------------------------------------------------------------------------------------------------ face gear
class Skull:
    """distance from an upright axis through the head to the skin, smoothed so that gear bridges the hollows"""
    AY = -0.055
    def __init__(s, shape):
        fs = [f[0] for f, g in zip(H.BASE_F, H.BASE_G) if g == "body" and max(H.W_HEAD[f[0]] + H.W_NECK[f[0]]) > 0.3]
        s.bvh = BVHTree.FromPolygons([tuple(p) for p in shape], fs)
        s.v = shape
        s.eye = shape[[f[0][0] for f, g in zip(H.BASE_F, H.BASE_G) if g == "helper-l-eye"]].mean(0)
        s.nose = shape[ISB & (H.W_HEAD > 0.9)]
        s.nose = s.nose[np.argmin(s.nose[:, 1])]
        lip = [i for f, g in zip(H.BASE_F, H.BASE_G) if g == "helper-upper-teeth" for i in f[0]]
        s.mouth = shape[lip].mean(0)
    def r(s, az, z):
        """az 0 = straight ahead (-Y), positive toward +X; the outermost skin along the ray"""
        d = Vector((math.sin(az), -math.cos(az), 0))
        o = Vector((0, s.AY, z)) + d * 0.4
        co, *_ = s.bvh.ray_cast(o, -d)
        return 0.4 - (co - o).length if co else 0.06
    def sheet(s, AZ, Z, blur=(3, 3), n=2):
        R = np.array([[s.r(a, z) for a, z in zip(ra, rz)] for ra, rz in zip(AZ, Z)])
        def blur1(M, k, ax):
            P = np.pad(M, [(k, k) if i == ax else (0, 0) for i in range(2)], mode="edge")
            return np.stack([np.take(P, range(i, i + M.shape[ax]), ax) for i in range(2 * k + 1)]).mean(0)
        S = R
        for _ in range(n):
            S = np.maximum(R, blur1(blur1(S, blur[0], 0), blur[1], 1))
        return blur1(blur1(S, 1, 0), 1, 1)
    def pt(s, az, z, r):
        return np.stack([np.sin(az) * r, s.AY - np.cos(az) * r, z], -1)

SK = [Skull(s) for s in SH]

def gear(name, m, build, bone="head", uvs=None, tile=0.1):
    """build(skull) -> (verts, faces); the same topology on every face"""
    res = [build(k) for k in SK]
    v0, f = res[0]
    o = H.mesh(name, v0, f)
    box_uv(o, tile, v0)
    keys(o, [r[0] for r in res])
    if callable(bone):
        C.give_weights(o, bone(v0))
        finish(o, m)
    else:
        finish(o, m, bone)
    return o

def band(k, z0, z1, off, t, a0, a1, na, zf=lambda a: 0.0):
    """a flat strap round the head: from azimuth a0 to a1 at height zf(a) + z0..z1"""
    az = np.linspace(a0, a1, na)
    prof = [(0, -0.001), (0.08, t), (0.5, t), (0.92, t), (1, -0.001)]
    AZ = np.repeat(az[None], len(prof), 0)
    Z = np.array([[z0 + (z1 - z0) * p + zf(a) for a in az] for p, _ in prof])
    R = k.sheet(AZ, Z, (0, 2)) + off + np.array([[h] for _, h in prof])
    return k.pt(AZ, Z, R).reshape(-1, 3), grid(na, len(prof))

def respirator():
    nu, nv = 41, 27
    def shell(k, off, inset=0.0):
        top, bot = k.nose[2] + 0.024, k.mouth[2] - 0.062
        s, t = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
        # outline: narrow over the nose, wide at the cheeks, round under the chin
        wide = np.interp(t, [0, 0.12, 0.35, 0.62, 0.85, 1], [0.25, 0.44, 0.74, 0.88, 0.76, 0.50]) * (1 - inset)
        AZ = s * wide
        Z = top + (bot - top) * t + 0.012 * (np.abs(s) ** 2) * np.interp(t, [0, 0.4, 1], [-1.0, 0, 1.0])
        R = k.sheet(AZ, Z, (4, 5), 3)
        e = np.minimum(np.minimum(1 - np.abs(s), t * 1.3), (1 - t) * 1.3)
        dome = SM(e / 0.42) * 0.017
        lip = 0.0055 * np.exp(-((e - 0.075) / 0.045) ** 2)
        R = R + off + np.where(e < 1e-6, -0.004, 0.0035) + dome + lip
        ridge = 0.004 * np.exp(-(s / 0.10) ** 2) * SM(e / 0.3)          # a keel down the middle
        groove = -0.0022 * np.exp(-((np.abs(s) - 0.42) / 0.035) ** 2) * SM(e / 0.3)
        R = R + ridge + groove
        # under the chin it turns in
        P = k.pt(AZ, Z, R)
        P[..., 1] += 0.030 * SM((t - 0.72) / 0.28)
        return P.reshape(-1, 3), grid(nu, nv)
    gear("Mask_Resp_Shell", "Rubber", lambda k: shell(k, 0))
    def frame_at(k, a, z, out):
        r = float(k.sheet(np.full((9, 9), a) + np.linspace(-.25, .25, 9)[None], np.full((9, 9), z) + np.linspace(-.02, .02, 9)[:, None], (3, 3), 2)[4, 4]) + out
        n = Vector((math.sin(a), -math.cos(a), 0))
        return Vector((math.sin(a) * r, Skull.AY - math.cos(a) * r, z)), n
    def can(sg, prof, seg=40, turn=0.28):
        def b(k):
            p, n = frame_at(k, sg * 0.62, k.mouth[2] - 0.012, 0.010)
            n = (n + Vector((sg * turn, 0, -0.22))).normalized()
            return lathe("", prof, seg, Matrix.Translation(p) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4(), "")
        return b
    ribs = [(0.018, -0.006), (0.021, 0.004), (0.029, 0.006)]
    z = 0.006
    for i in range(5):
        ribs += [(0.0315, z + 0.001), (0.0315, z + 0.0034), (0.0296, z + 0.0040), (0.0296, z + 0.0054)]
        z += 0.0056
    ribs += [(0.0315, z), (0.0315, z + 0.004), (0.0300, z + 0.0056), (0.0265, z + 0.0056), (0.0260, z + 0.0038), (0.010, z + 0.0036), (0.0095, z + 0.0052), (0.0003, z + 0.0052)]
    for sg in (-1, 1):
        gear(f"Mask_Resp_Can{sg}", "Metal" if False else "Coat", can(sg, ribs))
        gear(f"Mask_Resp_Ring{sg}", "Metal", can(sg, [(0.0245, 0.002), (0.0262, 0.0025), (0.0262, 0.0055), (0.0245, 0.006)], turn=0.28))
        gear(f"Mask_Resp_Label{sg}", "Trim", can(sg, [(0.0319, z + 0.0008), (0.0321, z + 0.0012), (0.0321, z + 0.0030), (0.0319, z + 0.0034)]))
    def valve(prof):
        def b(k):
            p, n = frame_at(k, 0.0, k.mouth[2] - 0.010, 0.017)
            n = (n + Vector((0, 0, -0.18))).normalized()
            return lathe("", prof, 36, Matrix.Translation(p) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4(), "")
        return b
    gear("Mask_Resp_Valve", "Rubber", valve([(0.021, -0.004), (0.021, 0.006), (0.0195, 0.0085), (0.017, 0.0085), (0.0165, 0.0065), (0.0135, 0.0065), (0.013, 0.0085), (0.0105, 0.0085), (0.010, 0.0065), (0.007, 0.0065), (0.0065, 0.0095), (0.0003, 0.0100)]))
    for nm, z0, zf in (("A", 0.0, lambda a: 0.050 * SM((abs(a) - 0.6) / 1.6)), ("B", -0.034, lambda a: -0.012 * SM((abs(a) - 0.6) / 1.6))):
        gear("Mask_Resp_Strap" + nm, "Webbing", lambda k: band(k, k.mouth[2] + z0 - 0.007, k.mouth[2] + z0 + 0.007, 0.0015, 0.0022, 0.70, 2 * math.pi - 0.70, 90, lambda a: zf(a if a < math.pi else 2 * math.pi - a)), tile=0.03)

def wrap():
    na, nz = 120, 70
    tz = np.linspace(0, 1, nz)
    az = np.linspace(0, 2 * math.pi, na, endpoint=False)
    AZ, T = np.meshgrid(az, tz)
    # bands of cloth wound round: each laps over the one below, at its own slant
    slant = 0.06 * np.sin(AZ + 0.6) + 0.03 * np.sin(2 * AZ + 1.1)
    q = (T + slant) * 4.6
    lap = (q % 1.0)
    fold = 0.0052 * SM(lap / 0.12) * (1 - 0.75 * lap)
    ph = rng.uniform(0, 6.28, 12)
    for i in range(12):
        fold = fold + 0.0011 * np.sin((3 + i % 5) * AZ + ph[i] + q * (6 + 2.2 * i)) * (0.4 + 0.6 * np.sin(AZ * 1.5 + ph[-i]) ** 2)
    def b(k):
        front = 0.5 + 0.5 * np.cos(AZ)
        ztop = k.nose[2] + 0.016 * front ** 2 - 0.028 * (1 - front) + 0.004 * np.sin(3 * AZ)
        zbot = 1.425 + 0 * AZ
        Z = zbot + (ztop - zbot) * T
        R = k.sheet(AZ, Z, (5, 6), 3) + 0.0045 + fold
        R = np.where(T > 0.985, R - 0.007, R)
        # below the chin the cloth hangs straight from jaw to collar
        j = int(nz * 0.5)
        u = SM(tz[:j, None] / tz[j])
        R[:j] = (0.080 - 0.030 * np.cos(az))[None] * (1 - u) + R[j:j + 1] * u + fold[:j] - fold[j:j + 1] * u
        return k.pt(AZ, Z, R).reshape(-1, 3), grid(na, nz, True)
    def wt(v):
        h = SM((v[:, 2] - 1.42) / 0.10)
        return {"head": h, "spine_03": 1 - h}
    gear("Mask_Wrap", "Wrap", b, wt, tile=0.11)

def plate(name, m, a0, a1, zt, zb, th, nu=25, nv=13, off=0.0045, bev=0.0028, tuck=0.0, tile=0.1):
    def b(k):
        s, t = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
        s, t = s ** 2 * (3 - 2 * s), t ** 2 * (3 - 2 * t)          # rows gather at the edges, where the bevel is
        AZ = a0 + (a1 - a0) * s
        top, bot = zt(k, AZ), zb(k, AZ)
        Z = top + (bot - top) * t
        Rr = k.sheet(AZ, Z, (5, 5), 3)
        e = np.minimum(np.minimum(s, 1 - s) * abs(a1 - a0) * 0.085, np.minimum(t, 1 - t) * np.abs(top - bot))
        Rr = Rr + off + th * SM(e / bev) - np.where(e < 1e-7, off * 0.8, 0)
        P = k.pt(AZ, Z, Rr)
        P[..., 1] += tuck * SM((t - 0.55) / 0.45)
        return P.reshape(-1, 3), [(f[::-1], uv) for f, uv in grid(nu, nv)]      # faces look outward
    gear(name, m, b, tile=tile)

def jaw():
    """the lower face replaced: a sealed under-layer, a grille where the mouth was, plates along the jaw to a hinge at each ear"""
    A = lambda a: np.abs(a)
    line = lambda k, a: k.nose[2] - 0.010 + 0.020 * SM((A(a) - 0.25) / 0.5) + 0.012 * SM((A(a) - 0.9) / 0.6)       # the seam under nose and cheekbone
    foot = lambda k, a: k.mouth[2] - 0.070 + 0.058 * SM((A(a) - 0.45) / 1.2)                                   # under the chin, up to the ear
    # the respirator's shell stops at the chin: the same seal closes it below, so no skin shows from under
    plate("Mask_Resp_Seal", "Rubber", -1.15, 1.15, lambda k, a: k.mouth[2] - 0.012 + 0.020 * SM((A(a) - 0.3) / 0.8), foot, 0.0006, 65, 21, off=0.0050, bev=0.004, tuck=0.003)
    plate("Mask_Jaw_Seal", "Rubber", -1.62, 1.62, line, foot, 0.0006, 97, 33, off=0.0038, bev=0.004, tuck=0.003)
    seam = lambda k: min(k.mouth[2] + 0.006, float(line(k, 0.0)) - 0.011)                              # the lip plate always has room under the nose
    # the grille: seven uprights
    for i in range(7):
        c = (i - 3) * 0.088
        plate(f"Mask_Jaw_Slat{i}", "Metal", c - 0.030, c + 0.030, lambda k, a: seam(k) - 0.001 - 0.05 * a ** 2, lambda k, a: k.mouth[2] - 0.021 + 0.05 * a ** 2, 0.0048, 9, 13, bev=0.0016)
    plate("Mask_Jaw_Lip", "Metal", -0.36, 0.36, lambda k, a: line(k, a) - 0.003, lambda k, a: seam(k) + 0.001 - 0.05 * a ** 2, 0.0036, 41, 11)
    plate("Mask_Jaw_Chin", "Metal", -0.40, 0.40, lambda k, a: k.mouth[2] - 0.025 + 0.05 * a ** 2, lambda k, a: foot(k, a) + 0.004, 0.0056, 41, 15, tuck=0.010)
    for sg in (-1, 1):
        o = lambda q: (sg * q[0], sg * q[1]) if sg > 0 else (sg * q[1], sg * q[0])
        plate(f"Mask_Jaw_Cheek{sg}", "Metal", *o((0.44, 0.93)), lambda k, a: line(k, a) - 0.004, lambda k, a: line(k, a) * 0.52 + foot(k, a) * 0.48 + 0.0015, 0.0034, 31, 13)
        plate(f"Mask_Jaw_Side{sg}", "Metal", *o((0.44, 1.02)), lambda k, a: line(k, a) * 0.52 + foot(k, a) * 0.48 - 0.0015, lambda k, a: foot(k, a) + 0.003, 0.0050, 31, 13)
        plate(f"Mask_Jaw_Ramus{sg}", "Metal", *o((1.05, 1.56)), lambda k, a: line(k, a) - 0.004, lambda k, a: foot(k, a) + 0.003, 0.0042, 27, 17)
        def disc(prof, sg=sg):
            def b(k):
                a, z = sg * 1.33, float(k.nose[2] - 0.004)
                r = float(k.sheet(np.full((9, 9), a) + np.linspace(-.12, .12, 9)[None], np.full((9, 9), z) + np.linspace(-.01, .01, 9)[:, None], (3, 3), 2)[4, 4]) + 0.0075
                n = Vector((math.sin(a), -math.cos(a), 0))
                p = Vector((math.sin(a) * r, Skull.AY - math.cos(a) * r, z))
                return lathe("", prof, 36, Matrix.Translation(p) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4(), "")
            return b
        gear(f"Mask_Jaw_Hinge{sg}", "Metal", disc([(0.0135, -0.004), (0.0135, 0.0025), (0.0125, 0.0035), (0.0100, 0.0035), (0.0096, 0.0022), (0.0062, 0.0022), (0.0058, 0.0042), (0.0003, 0.0044)]))
        gear(f"Mask_Jaw_Lamp{sg}", "Glow", disc([(0.0092, 0.0018), (0.0092, 0.0026), (0.0072, 0.0026), (0.0070, 0.0018)]))
        # two lines from the jaw down into the collar
        for j, (a, dz) in enumerate(((0.98, 0.004), (1.16, 0.010))):
            def line_(k, a=sg * a, dz=dz, sg=sg):
                z0 = float(foot(k, np.array(a))) + dz
                r0 = float(k.sheet(np.full((9, 9), a), np.full((9, 9), z0) + np.linspace(-.012, .012, 9)[:, None], (3, 3), 2)[4, 4]) + 0.007
                pts = [(a, z0 + 0.012, r0 - 0.001), (a + sg * 0.05, z0 - 0.002, r0 + 0.003), (a + sg * 0.16, z0 - 0.028, r0 - 0.006), (a + sg * 0.30, z0 - 0.065, 0.074), (a + sg * 0.36, 1.415, 0.066)]
                q = np.array([C.spline([(i / 4, *p) for i, p in enumerate(pts)], u) for u in np.linspace(0, 1, 40)])
                P = np.stack([np.sin(q[:, 0]) * q[:, 2], Skull.AY - np.cos(q[:, 0]) * q[:, 2], q[:, 1]], 1)
                T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
                U = np.cross(T, [0, 1, 0.2]); U /= np.linalg.norm(U, axis=1)[:, None]
                V = np.cross(T, U)
                rad = 0.0034 + 0.0005 * (np.arange(40) % 2)
                th = np.linspace(0, 2 * math.pi, 10, endpoint=False)
                pts3 = (P[:, None] + rad[:, None, None] * (np.cos(th)[None, :, None] * U[:, None] + np.sin(th)[None, :, None] * V[:, None])).reshape(-1, 3)
                return pts3, grid(10, 40, closed=True)
            def wt(v):
                h = SM((v[:, 2] - 1.42) / 0.10)
                return {"head": h, "spine_03": 1 - h}
            gear(f"Mask_Jaw_Line{sg}{j}", "Rubber", line_, wt)

GUN_SCALE = 0.205
HIP = {}
def holster():
    """a drop-leg holster on the right thigh, cut to the pistol: where the pistol sits goes to holster.json"""
    B = arm.data.bones
    h, kn = B["thigh_r"].head_local, B["calf_r"].head_local
    d = np.array((kn - h).normalized())
    f = np.array((0.0, -1.0, 0.0)); f = f - d * f.dot(d); f /= np.linalg.norm(f)
    n = np.cross(d, f); n = n if n[0] < 0 else -n                          # outward, away from the leg
    w = np.cross(d, -f)
    tr = bpy.data.objects["Trousers"]
    bvh = BVHTree.FromPolygons([tuple(v.co) for v in tr.data.vertices], [tuple(p.vertices) for p in tr.data.polygons])
    h = np.array(h)
    def hit(p, dr):                                                        # the cloth seen from outside along -dr
        co, *_ = bvh.ray_cast(Vector(p + dr * 0.3), Vector(-dr))
        return np.array(co) if co else None
    top = h + d * ((h[2] - 0.80) / -d[2]) - f * 0.005                      # the grip, a little under the jacket
    far = max((hit(top + d * t + f * q, n) - top).dot(n) for t in np.linspace(0.02, 0.20, 10) for q in np.linspace(-0.03, 0.05, 5))
    O = top + n * (far + 0.006 + 0.150 * GUN_SCALE) - f * 0.02
    G = lambda x, y, z: O + GUN_SCALE * (x * w + y * d - z * f)            # the pistol's own axes: barrel y, top -z
    out = lambda v: [round(float(q), 5) for q in (v[0], v[2], -v[1])]
    HIP.update(O=O, d=d, f=f, w=w)
    json.dump({"at": out(O), "x": out(w), "y": out(d), "z": out(-f)}, open(os.path.join(OUT, "holster.json"), "w"))
    def leather(name, v, fc, m, bone="thigh_r", tile=0.1):
        ob = H.mesh(name, np.array(v), fc)
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()
        box_uv(ob, tile, np.array(v))
        return finish(ob, m, bone)
    # the shell: a rounded box drawn round slide, guard and light, wider at the mouth, out and back in again
    seg = 56
    def ring(y, x, z0, z1, r, g=0.0):
        c, hx, hz = (z0 + z1) / 2, x + g, (z1 - z0) / 2 + g
        pts = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            cx, cz = math.cos(a), math.sin(a)
            p = 5.0                                                        # a squared oval
            k = (abs(cx) ** p + abs(cz) ** p) ** (-1 / p)
            pts.append(G(cx * k * hx, y(cz * k) if callable(y) else y, c + cz * k * hz))
        return pts
    mouth = lambda q: 0.10 - 0.05 * q                                      # the mouth is cut lower behind the guard
    rows = [(lambda q: mouth(q), 0.137, -0.462, 0.085), (lambda q: mouth(q) + 0.03, 0.134, -0.458, 0.082), (0.30, 0.130, -0.455, 0.078), (0.42, 0.126, -0.452, 0.072), (0.56, 0.124, -0.450, 0.068),
            (0.72, 0.122, -0.448, 0.066), (0.86, 0.120, -0.446, 0.060), (0.93, 0.117, -0.444, 0.040)]
    T = 0.022
    v = []
    for y, x, a, b in rows: v += ring(y, x, a, b, 0, T)
    for y, x, a, b in reversed(rows): v += ring(y, x, a, b, 0)
    fc = grid(seg, 2 * len(rows), closed=True)
    n0 = (2 * len(rows) - 1) * seg
    fc += [([n0 + i, n0 + (i + 1) % seg, (i + 1) % seg, i], None) for i in range(seg)]
    leather("Holster_Shell", v, fc, "Lining")
    # stitched ribs round mouth and foot
    for nm, y in (("A", 0.20), ("B", 0.84)):
        prof = [(-0.030, T - 0.004), (-0.026, T + 0.010), (0.026, T + 0.010), (0.030, T - 0.004)]
        i0 = 0.132 if nm == "A" else 0.121
        v = []
        for dy, g in prof: v += ring(y + dy, i0, -0.457, 0.080 if nm == "A" else 0.062, 0, g)
        leather("Holster_Rib" + nm, v, grid(seg, 4, closed=True), "Webbing", tile=0.05)
    # the plate between holster and leg, and the drop strap that runs up under the jacket
    def slab(name, m, pts, th, bone="thigh_r"):
        """pts: rows of points; a skin of thickness th standing out along n"""
        P = np.array(pts); nv, nu = P.shape[:2]
        v = np.concatenate([(P + n * th).reshape(-1, 3), P.reshape(-1, 3)])
        fc = grid(nu, nv) + [(list(reversed([i + nu * nv for i in q[0]])), None) for q in grid(nu, nv)]
        rim = [i for i in range(nu)] + [j * nu + nu - 1 for j in range(1, nv)] + [(nv - 1) * nu + i for i in range(nu - 2, -1, -1)] + [j * nu for j in range(nv - 2, 0, -1)]
        fc += [([rim[i], rim[(i + 1) % len(rim)], rim[(i + 1) % len(rim)] + nu * nv, rim[i] + nu * nv], None) for i in range(len(rim))]
        return leather(name, v, fc, m, bone)
    base = O - n * (0.150 * GUN_SCALE + 0.0045)
    slab("Holster_Plate", "Lining", [[base + d * (0.004 + 0.185 * t) + f * ((0.040 + (0.055 + 0.010 * math.sin(math.pi * t)) * s)) for s in np.linspace(-1, 1, 11)] for t in np.linspace(0, 1, 15)], 0.0045)
    def up(t, s):
        p = base + d * (0.012 - 0.150 * t) + f * (0.035 + 0.021 * s)
        c = hit(p, n)
        return p if c is None or t < 0.12 else p + n * min(0.0, (c - p).dot(n) + 0.004) * SM((t - 0.1) / 0.3)
    slab("Holster_Drop", "Webbing", [[up(t, s) for s in np.linspace(-1, 1, 5)] for t in np.linspace(0, 1, 16)], 0.003)
    # two straps round the thigh
    for nm, t in (("A", 0.045), ("B", 0.150)):
        c0 = h + d * ((base + d * t - h).dot(d))
        v, na = [], 72
        for hh, th in ((-0.013, -0.002), (-0.012, 0.0035), (0.012, 0.0035), (0.013, -0.002)):
            for i in range(na):
                a = 2 * math.pi * i / na
                dr = n * math.cos(a) + f * math.sin(a)
                q = hit(c0 + d * hh, dr)
                v.append((q if q is not None else c0 + d * hh + dr * 0.08) + dr * (th + 0.0025))
        v = np.array(v).reshape(4, na, 3)
        for _ in range(3): v = (np.roll(v, 1, 1) + 2 * v + np.roll(v, -1, 1)) / 4
        leather("Holster_Strap" + nm, v.reshape(-1, 3), grid(na, 4, closed=True), "Webbing", tile=0.04)
        bx = c0 + f * 0.0
        q = hit(c0, (f * 0.75 + n * 0.66) / 1.0)
        if q is not None:
            m_ = Matrix((tuple(np.cross(d, (f * 0.75 + n * 0.66))), tuple(d), tuple(f * 0.75 + n * 0.66))).transposed().to_4x4()
            m_ = Matrix.Translation(Vector(q + (f * 0.75 + n * 0.66) * 0.007)) @ m_
            bv = [m_ @ Vector((x * 0.016, y * 0.018, z * 0.003)) for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)]
            leather("Holster_Buckle" + nm, [tuple(x) for x in bv], [([0, 2, 3, 1], None), ([4, 5, 7, 6], None), ([0, 1, 5, 4], None), ([2, 6, 7, 3], None), ([0, 4, 6, 2], None), ([1, 3, 7, 5], None)], "Metal")
    # the thumb strap over the back of the slide: open once the pistol is out
    path = [G(-0.160, 0.20, -0.20), G(-0.150, 0.02, -0.26), G(-0.125, -0.14, -0.33), G(-0.06, -0.255, -0.36), G(0.06, -0.255, -0.36), G(0.125, -0.14, -0.33), G(0.150, 0.02, -0.26), G(0.160, 0.20, -0.20)]
    q = np.array([C.spline([(i / 7, *p) for i, p in enumerate(path)], u) for u in np.linspace(0, 1, 36)])
    Tn = np.gradient(q, axis=0); Tn /= np.linalg.norm(Tn, axis=1)[:, None]
    side = np.cross(Tn, w); side = np.where(np.linalg.norm(side, axis=1)[:, None] < 0.3, f[None], side)
    side = np.array([f - t_ * f.dot(t_) for t_ in Tn]); side /= np.linalg.norm(side, axis=1)[:, None]
    nor = np.cross(Tn, side)
    v = []
    for a, b in ((-0.009, 0), (-0.009, 1), (0.009, 1), (0.009, 0)):
        v.append(q + side * a + nor * b * 0.0025)
    v = np.array(v).transpose(1, 0, 2).reshape(-1, 3)
    leather("HolsterStrap", v, grid(4, 36, closed=True), "Webbing", tile=0.04)

def visor():
    def lens(k, out, z0, z1, a, t0=0.0, n=(61, 9), bulge=0.004):
        s, t = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(0, 1, n[1]))
        cut = 0.007 * np.exp(-(s / 0.14) ** 2)                            # room for the bridge of the nose
        lo = k.eye[2] + z0 + cut + 0.004 * s ** 4
        hi = k.eye[2] + z1 - 0.003 * s ** 4
        Z = lo + (hi - lo) * t
        AZ = s * a
        r = np.max(k.sheet(np.linspace(-a, a, 41)[None].repeat(9, 0), k.eye[2] + np.linspace(z0, z1, 9)[:, None].repeat(41, 1), (4, 0), 2), 0)
        r = np.maximum.reduce([r, np.interp(np.linspace(-1, 1, 41), [-1, 0, 1], [r[0], r[20], r[-1]])])
        for _ in range(8):
            r = np.convolve(np.pad(r, 2, mode="edge"), np.ones(5) / 5, "valid")
        R = np.interp(s, np.linspace(-1, 1, 41), r) + out + bulge * (1 - (2 * t - 1) ** 2)
        e = np.minimum(1 - np.abs(s), 1.0)
        return s, t, AZ, Z, R
    def solid(o, z0, z1, a, th, m, nm, bulge=0.004):
        def b(k):
            s, t, AZ, Z, R = lens(k, o, z0, z1, a, bulge=bulge)
            n = s.shape
            edge = (np.abs(s) > 0.999) | (t < 1e-6) | (t > 1 - 1e-6)
            outer = k.pt(AZ, Z, np.where(edge, R - 0.0018, R)).reshape(-1, 3)
            inner = k.pt(AZ, Z, R - th).reshape(-1, 3)
            f = grid(n[1], n[0])
            m0 = len(outer)
            fs = f + [([q + m0 for q in reversed(g[0])], None) for g in f]
            ring = [i for i in range(n[1])] + [j * n[1] + n[1] - 1 for j in range(1, n[0])] + [(n[0] - 1) * n[1] + i for i in range(n[1] - 2, -1, -1)] + [j * n[1] for j in range(n[0] - 2, 0, -1)]
            fs += [([ring[(i + 1) % len(ring)], ring[i], ring[i] + m0, ring[(i + 1) % len(ring)] + m0], None) for i in range(len(ring))]
            return np.concatenate([outer, inner]), fs
        return gear(nm, m, b, tile=0.1)
    solid(0.0105, -0.0185, 0.0215, 1.16, 0.004, "Lens", "Visor_Lens")
    solid(0.0125, 0.0195, 0.0290, 1.22, 0.013, "Rubber", "Visor_Brow", 0.002)
    solid(0.0120, -0.0245, -0.0165, 1.18, 0.012, "Rubber", "Visor_Lower", 0.001)
    solid(0.0142, 0.0220, 0.0235, 0.80, 0.003, "Glow", "Visor_Glow", 0.000)
    for sg in (-1, 1):
        def b(k, sg=sg):
            a = np.linspace(1.10, 1.44, 12) * sg
            prof = [(-0.021, -0.012), (-0.021, 0.004), (-0.017, 0.0065), (0.0, 0.0075), (0.021, 0.0065), (0.026, 0.004), (0.026, -0.012)]
            AZ = np.repeat(a[None], len(prof), 0)
            Z = k.eye[2] + np.repeat(np.array([[z] for z, _ in prof]), 12, 1) * (1 - 0.35 * np.linspace(0, 1, 12)[None] ** 2)
            R = k.sheet(AZ, Z, (1, 2)) + 0.007 + np.array([[h] for _, h in prof])
            v = k.pt(AZ, Z, R).reshape(-1, 3)
            f = grid(12, len(prof))
            f = f if sg > 0 else [([*reversed(q[0])], None) for q in f]
            return v, f + [([j * 12 for j in range(len(prof))], None), ([j * 12 + 11 for j in reversed(range(len(prof)))], None)]
        gear(f"Visor_Hinge{sg}", "Metal", b)
    gear("Visor_Strap", "Webbing", lambda k: band(k, k.eye[2] - 0.010, k.eye[2] + 0.012, 0.0025, 0.0022, 1.36, 2 * math.pi - 1.36, 80, lambda a: 0.012 * math.sin((a - 1.36) / (2 * math.pi - 2.72) * math.pi)), tile=0.03)

def scars():
    def cut(path, w):
        P0 = np.array(path, float)
        def b(k):
            n, nx = 26, 5
            v = []
            for i in range(n):
                u = i / (n - 1)
                a, z = C.spline([(j / (len(P0) - 1), *p) for j, p in enumerate(P0)], u)
                a2, z2 = C.spline([(j / (len(P0) - 1), *p) for j, p in enumerate(P0)], min(1, u + 0.04)) if u < 0.96 else (a, z)
                a1, z1 = C.spline([(j / (len(P0) - 1), *p) for j, p in enumerate(P0)], max(0, u - 0.04))
                d = np.array([(a2 - a1) * 0.09, z2 - z1]); d /= np.linalg.norm(d)
                for x in range(nx):
                    o = (x / (nx - 1) - 0.5) * w * (0.35 + 0.65 * math.sin(math.pi * (0.08 + 0.84 * u)))
                    aa, zz = a - d[1] * o / 0.09, z + d[0] * o
                    r = k.r(aa, k.eye[2] + zz) + 0.0006
                    v.append(k.pt(aa, k.eye[2] + zz, r))
            return np.array(v), [([*reversed(q[0])], None) for q in grid(nx, n)]
        return b, 26, 5
    for nm, path, w in (("Brow", [(0.30, 0.040), (0.37, 0.022), (0.42, 0.010)], 0.010), ("Cheek", [(0.72, -0.012), (0.58, -0.030), (0.40, -0.046)], 0.012), ("Jaw", [(-0.20, -0.052), (-0.32, -0.072), (-0.42, -0.092)], 0.011)):
        b, n, nx = cut(path, w)
        o = gear("Scar_" + nm, "Scar", b)
        uv = np.array([(x / (nx - 1), i / (n - 1)) for i in range(n) for x in range(nx)], np.float32)
        o.data.uv_layers.active.data.foreach_set("uv", uv[[l.vertex_index for l in o.data.loops]].ravel())

def poses():
    ready = H.standing()
    ready["arm_r"] = dict(hand=(-0.045, -0.43, 1.475), elbow=(-0.8, 0.1, -1), dir=(0.10, -1, 0.02), side=(0.05, 0.05, 1), twist=0.7)
    ready.update(H.curl("r", {"index": (18, 30, 18), "middle": (58, 74, 40), "ring": (62, 76, 42), "pinky": (66, 76, 42)}, (10, 22, 20)))
    # the hand on the holstered pistol, as it will hold it: the palm's place on the pistol is read off the Ready pose
    H.pose(arm, ready)
    at = lambda b: np.array(arm.pose.bones[b].head)
    palm = at("hand_r") * 0.22 + (at("index_01_r") + at("pinky_01_r")) / 2 * 0.78 + np.array((0.030, 0.0, 0.012))
    o = palm - at("hand_r")                                               # x across, -y along the barrel, z up
    cx = np.cross((0, -1, 0), (0, 0, -1))
    grab = H.standing()
    wrist = HIP["O"] - (HIP["d"] * -o[1] + HIP["f"] * o[2] + HIP["w"] * o.dot(cx))
    grab["arm_r"] = dict(hand=tuple(wrist), elbow=(-0.6, 0.9, 0.1), dir=tuple(HIP["d"] + 0.10 * HIP["w"]), side=tuple(HIP["f"]), twist=0.5)
    grab.update({b: r for b, r in ready.items() if b[-2:] == "_r" and b != "arm_r" and b not in ("thigh_r", "calf_r", "foot_r")})
    # and the hand once the muzzle is clear of the leather
    clear = {**grab}
    clear["arm_r"] = {**grab["arm_r"], "hand": tuple(wrist - HIP["d"] * 0.30 - HIP["f"] * 0.03 - HIP["w"] * 0.03), "elbow": (-0.7, 1.0, 0.5)}
    acts = []
    for nm, p in (("Sit", H.seated()), ("Stand", H.standing()), ("Ready", ready), ("Grab", grab), ("Clear", clear)):
        arm.animation_data_create()
        a = bpy.data.actions.new(nm)
        arm.animation_data.action = a
        H.pose(arm, p, 1)
        t = arm.animation_data.nla_tracks.new()
        t.name = nm
        t.strips.new(nm, 1, a)
        t.mute = True
        arm.animation_data.action = None

t0 = time.time()
skin(); hair(); trousers()
cl = coat(); hoods(cl)
respirator(); wrap(); jaw(); visor(); scars(); holster()
print("BUILT", round(time.time() - t0, 1), "s", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "faces")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "rider.blend"))
# one mesh for each group and material: fewer things to draw
groups = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    n = o.name.split("_")[0].rstrip("-1")
    n = {"Cord": "Coat", "CordEnd": "Coat", "Sling": "Coat"}.get(n, n)
    if n == "Hood":
        n = "_".join(o.name.split("_")[:2])
    if n == "Mask":
        n = "_".join(o.name.split("_")[:2])
    if n in ("Hair", "Scar"):
        n = o.name
    groups.setdefault((n, o.data.materials[0].name), []).append(o)
for (n, m), obs in groups.items():
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    obs[0].name = f"{n}__{m}"
    obs[0].data.name = obs[0].name
    if n == "Coat":
        stand_key(obs[0])
print("MESHES", len(groups))
poses()
for m in MATS.values():      # the page has its own textures
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value *= 1
for o in bpy.data.objects:   # the page tells the parts by their names
    o.select_set(o.type in ("MESH", "ARMATURE"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "rider.glb"), export_format="GLB", export_animation_mode="NLA_TRACKS",
    export_morph_normal=True, export_apply=False, use_selection=True, export_optimize_animation_size=False, export_force_sampling=False)
