# The rider's coat and hood: cut from the body's own surface, let out, then dropped on the seated rider as cloth.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import human as H

SIT_AT, SETTLE = 36, 74      # the rider sits down over these frames; the cloth settles until the second
B = H.to_m(H.BODY)
ALL = {b: H.weight(b) for b in H.WEIGHTS}
DOM = np.array(list(ALL))[np.argmax(np.stack(list(ALL.values())), 0)]
CROTCH = B[(np.abs(B[:, 0]) < 0.01) & np.isin(DOM, ["pelvis", "thigh_l", "thigh_r"]) & (np.arange(H.N) < 13380), 2].min()
NECK = H.to_m(H.BODY)[np.array([i for i in range(13380) if 0.4 < H.W_NECK[i] < 0.6 and H.W_HEAD[i] < 0.02])]

def activate(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob

def evaluated(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    v = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    e.to_mesh_clear()
    return v.reshape(-1, 3).astype(float)

def coords(ob):
    v = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", v)
    return v.reshape(-1, 3).astype(float)

def set_coords(ob, v):
    ob.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
    ob.data.update()

def weights_of(ob):
    out = {g.name: np.zeros(len(ob.data.vertices)) for g in ob.vertex_groups}
    names = [g.name for g in ob.vertex_groups]
    for v in ob.data.vertices:
        for g in v.groups:
            out[names[g.group]][v.index] = g.weight
    return out

def give_weights(ob, W):
    ob.vertex_groups.clear()
    tot = sum(W.values())
    tot[tot < 1e-6] = 1
    for b, w in W.items():
        w = w / tot
        idx = np.nonzero(w > 0.004)[0]
        if len(idx):
            g = ob.vertex_groups.new(name=b)
            for i in idx:
                g.add([int(i)], float(w[i]), "REPLACE")

def body_bvh():
    faces = [f[0] for f, g in zip(H.BASE_F, H.BASE_G) if g == "body"]
    return BVHTree.FromPolygons([tuple(v) for v in B], faces), faces

BVH, BODY_FACES = body_bvh()

def body_weights(pts, only=None):
    """bone weights of the nearest body surface for each point"""
    names = [b for b in ALL if ALL[b].max() > 0 and (only is None or b in only)]
    M = np.stack([ALL[b] for b in names])
    out = np.zeros((len(names), len(pts)))
    for k, p in enumerate(pts):
        co, n, fi, d = BVH.find_nearest(Vector(p))
        f = BODY_FACES[fi]
        w = np.array([1 / (1e-4 + (Vector(B[i]) - co).length) for i in f])
        out[:, k] = M[:, f] @ (w / w.sum())
    return dict(zip(names, out))

def smooth(me_ob, v, n, fac=0.5, lock=None):
    e = np.empty(len(me_ob.data.edges) * 2, np.int32)
    me_ob.data.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    deg = np.bincount(e.ravel(), minlength=len(v)).astype(float)[:, None]
    deg[deg == 0] = 1
    for _ in range(n):
        s = np.zeros_like(v)
        np.add.at(s, e[:, 0], v[e[:, 1]])
        np.add.at(s, e[:, 1], v[e[:, 0]])
        nv = v + (s / deg - v) * fac
        if lock is not None:
            nv[lock] = v[lock]
        v = nv
    return v

def normals(ob):
    n = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("normal", n)
    return n.reshape(-1, 3).astype(float)

def push_out(ob, gap):
    """no vertex nearer to the skin than gap (an array)"""
    v = coords(ob)
    for k in range(len(v)):
        co, n, _, d = BVH.find_nearest(Vector(v[k]))
        s = (Vector(v[k]) - co).dot(n)
        if s < gap[k]:
            v[k] += np.array(n) * (gap[k] - s)
    set_coords(ob, v)

def cut_coat():
    torso = {"pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "thigh_l", "thigh_r", "neck_01"}
    arms = {"upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r"}
    neckz = NECK[:, 2].mean()
    hip = CROTCH + 0.045
    def keep(f, g):
        if g != "body":
            return False
        d = [DOM[i] for i in f]
        if any(x not in torso for x in d):
            return False
        c = B[f].mean(0)
        if all(x in arms for x in d):
            return True
        return c[2] > hip and not (c[2] > neckz - 0.012 - 0.30 * max(0, -(c[1] + 0.02)) and abs(c[0]) < 0.09)
    ob = H.body_part("Coat_Cloth", keep)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    # only the biggest island
    seen, best = set(), []
    for v0 in bm.verts:
        if v0 in seen:
            continue
        st, isl = [v0], []
        seen.add(v0)
        while st:
            v = st.pop(); isl.append(v)
            for e in v.link_edges:
                o = e.other_vert(v)
                if o not in seen:
                    seen.add(o); st.append(o)
        if len(isl) > len(best):
            best = isl
    bs = set(best)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in bs], context="VERTS")
    # the skirt: rings pulled down from the hip edge
    edge = [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - hip) < 0.06 and abs(v.co.x) < 0.24 for v in e.verts)]
    cx = Vector((0, sum(v.co.y for e in edge for v in e.verts) / (2 * len(edge)), 0))
    for v in {v for e in edge for v in e.verts}:
        v.co.z = hip + (v.co.z - hip) * 0.15
    for k in range(2):          # a short jacket: a longer skirt was caught between the legs
        r = bmesh.ops.extrude_edge_only(bm, edges=edge)
        vs = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
        edge = [g for g in r["geom"] if isinstance(g, bmesh.types.BMEdge) and g.is_boundary]
        for v in vs:
            d = Vector((v.co.x, v.co.y - cx.y, 0)).normalized()
            v.co += d * 0.0045 + Vector((0, 0, -0.026))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    v = smooth(ob, coords(ob), 14)
    set_coords(ob, v)
    # let it out: room in the body, more in the sleeves
    w = body_weights(v)
    arm = sum(w[b] for b in arms)
    low = sum(w.get(b, 0) for b in ("lowerarm_l", "lowerarm_r"))
    gap = 0.024 + 0.005 * arm + 0.004 * low
    push_out(ob, gap)
    set_coords(ob, smooth(ob, coords(ob), 6))
    push_out(ob, gap * 0.8)
    set_coords(ob, smooth(ob, coords(ob), 2))
    return ob

def raise_collar(ob, height=0.055, rings=4):
    """a stand collar grown from the neck edge"""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    nz = NECK[:, 2].mean()
    edge = [e for e in bm.edges if e.is_boundary and all(v.co.z > nz - 0.09 and abs(v.co.x) < 0.15 for v in e.verts)]
    vs = list({v for e in edge for v in e.verts})
    c = sum((v.co for v in vs), Vector()) / len(vs)
    for v in vs:       # an even ring first: lower in front, higher behind
        d = Vector((v.co.x - c.x, v.co.y - c.y, 0))
        a = math.atan2(d.y, d.x)
        r = Vector((math.cos(a) * 0.094, -0.022 + math.sin(a) * 0.082, 0))
        v.co = v.co.lerp(Vector((r.x, r.y, nz - 0.022 + 0.020 * math.sin(a))), 0.85)
    for k in range(rings):
        r = bmesh.ops.extrude_edge_only(bm, edges=edge)
        nv = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
        edge = [g for g in r["geom"] if isinstance(g, bmesh.types.BMEdge) and g.is_boundary]
        for v in nv:
            d = Vector((v.co.x, v.co.y + 0.022, 0)).normalized()
            v.co += Vector((0, -0.004, height / rings)) + d * (-0.002 if k < 2 else 0.0015)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()

def subdivide(ob, n=1):
    activate(ob)
    m = ob.modifiers.new("Sub", "SUBSURF")
    m.levels = n
    bpy.ops.object.modifier_apply(modifier="Sub")

def spline(pts, u):
    """Catmull-Rom through pts [(u, x, y, ..)]"""
    k = max(i for i in range(len(pts)) if pts[i][0] <= u + 1e-9)
    k = min(k, len(pts) - 2)
    p1, p2 = np.array(pts[k]), np.array(pts[k + 1])
    p0 = np.array(pts[k - 1]) if k else 2 * p1 - p2
    p3 = np.array(pts[k + 2]) if k + 2 < len(pts) else 2 * p2 - p1
    t = (u - p1[0]) / (p2[0] - p1[0])
    return (0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))[1:]

HOOD_ROWS, HOOD_COLS = 30, 53
def cut_hood():
    """arches from one side of the neck over the head to the other, from the face opening (row 0) back to the nape"""
    nz = NECK[:, 2].mean()
    apex = [(0, -0.190, 1.722), (0.2, -0.125, 1.752), (0.45, -0.03, 1.745), (0.68, 0.062, 1.675), (0.86, 0.092, 1.57), (1, 0.092, 1.475)]
    v, uv = [], []
    for j in range(HOOD_ROWS):
        u = j / (HOOD_ROWS - 1) * 0.985
        psi = math.radians(-62 + 152 * u)          # round the neck: front corner to the back
        bx, by, bz = 0.112 * math.cos(psi), -0.02 + 0.095 * math.sin(psi), nz - 0.028 + 0.032 * (math.sin(psi) + 1) / 2
        ay, az = spline(apex, u)
        W = 0.122 * (1 - max(0, u - 0.55) ** 2 * 1.6)
        for i in range(HOOD_COLS):
            a = math.pi * i / (HOOD_COLS - 1)
            c, s = math.cos(a), max(0.0, math.sin(a))
            h = s ** 0.85
            x = math.copysign(abs(c) ** 0.75, c)
            wide = bx + (W - bx) * min(1, 2.2 * h) ** 0.8
            v.append((x * wide if h > 0 else math.copysign(bx, c), by + (ay - by) * h ** 1.1, bz + (az - bz) * h))
            uv.append((i / (HOOD_COLS - 1), u))
    f = []
    for j in range(HOOD_ROWS - 1):
        for i in range(HOOD_COLS - 1):
            a = j * HOOD_COLS + i
            q = [a, a + 1, a + HOOD_COLS + 1, a + HOOD_COLS]
            f.append((q, q))
    return H.mesh("Hood_Cloth", np.array(v), f, np.array(uv))

def posed(arm, W, rest):
    """rest positions carried by the pose now on the armature"""
    tot = sum(W.values())
    M = np.zeros((len(rest), 4, 4))
    for b, w in W.items():
        pb = arm.pose.bones.get(b)
        if pb is not None:
            M += (w / tot)[:, None, None] * np.array(pb.matrix @ pb.bone.matrix_local.inverted())
    return np.einsum("nij,nj->ni", M, np.concatenate([rest, np.ones((len(rest), 1))], 1))[:, :3]

def cloth(ob, arm, pin=None, pressure=0.0, shrink=-0.03, mass=0.35, bend=1.2, tension=18, selfc=True, quality=7, gravity=1.0, dist=0.006):
    if arm:
        H.bind(ob, arm)
    c = ob.modifiers.new("Cloth", "CLOTH")
    s = c.settings
    s.quality, s.mass, s.air_damping = quality, mass, 2.0
    s.tension_stiffness = s.compression_stiffness = tension
    s.shear_stiffness, s.bending_stiffness = tension * 0.4, bend
    s.tension_damping = s.compression_damping = 8
    s.bending_damping = 1.0
    s.shrink_min = shrink
    s.effector_weights.gravity = gravity
    if pin is not None:
        g = ob.vertex_groups.new(name="PIN")
        for i in np.nonzero(pin > 0.001)[0]:
            g.add([int(i)], float(pin[i]), "REPLACE")
        s.vertex_group_mass = "PIN"
        s.pin_stiffness = 1.0
    k = c.collision_settings
    k.collision_quality = 4
    k.distance_min = dist
    k.use_self_collision = selfc
    k.self_distance_min = 0.004
    c.point_cache.frame_start, c.point_cache.frame_end = 1, 250
    return c

def collider(ob, outer=0.004, friction=12):
    ob.modifiers.new("Collide", "COLLISION")
    ob.collision.thickness_outer = outer
    ob.collision.cloth_friction = friction
    return ob

def run(obs, last=SETTLE):
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, last
    for f in range(1, last + 1):
        sc.frame_set(f)
        if f % 10 == 0:
            print('frame', f, flush=True)
    return [evaluated(o) for o in obs]

def unpose(arm, W, posed):
    """rest positions that the pose now on the armature carries to `posed`"""
    tot = sum(W.values())
    M = np.zeros((len(posed), 4, 4))
    for b, w in W.items():
        pb = arm.pose.bones.get(b)
        if pb is None:
            continue
        m = np.array(pb.matrix @ pb.bone.matrix_local.inverted())
        M += (w / tot)[:, None, None] * m
    p = np.concatenate([posed, np.ones((len(posed), 1))], 1)
    return np.einsum("nij,nj->ni", np.linalg.inv(M), p)[:, :3]
