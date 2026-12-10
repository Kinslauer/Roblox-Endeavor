# A ruined-city streetlight: leaning steel pole, bent arm, boxy sodium lamp head with a cracked
# lens, rust band at the base, a bolted footplate. Plus the chunks it breaks into.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

reset()
steel = material("Steel", (0.30, 0.31, 0.34), metallic=0.8, roughness=0.55)
rust = material("Rust", (0.36, 0.20, 0.12), metallic=0.3, roughness=0.9)
lens = material("Lens", (0.95, 0.85, 0.55), roughness=0.3, emission=(1.0, 0.85, 0.5))
housing = material("Housing", (0.18, 0.18, 0.2), metallic=0.6, roughness=0.5)

def build_intact():
    """v2 (2026-12-10, the street pass): a tapered octagonal pole on a bolted collar with an access hatch, posters and
    stickers pasted up the shaft, a district sign on a bracket, a cable looping down to a junction box, a curved
    arm and a cobra-head lamp with a lens that still glows."""
    from kitlib import Kit, M
    k = Kit("Streetlight", 91)
    k.cyl("Rust", 1.0, 0.22, M((0, 0, 0.11)), seg=8)                              # footplate
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        k.cyl("Steel", 0.09, 0.14, M((math.cos(a) * 0.75, math.sin(a) * 0.75, 0.28)), seg=6)
        k.cyl("Steel", 0.05, 0.3, M((math.cos(a) * 0.75, math.sin(a) * 0.75, 0.3)), seg=6)
    k.cyl("Rust", 0.48, 1.4, M((0, 0, 0.9)), seg=8, r2=0.38)                    # collar
    k.box("DarkMetal", (0.04, 0.42, 0.75), M((0.44, 0, 1.0), (0, -4, 0)), bevel=0.02)  # access hatch
    k.cyl("Steel", 0.33, 11.2, M((0, 0, 7.2)), seg=8, r2=0.22, dent=0.008)       # shaft
    for z in (1.65, 6.0):
        k.cyl("Rust", 0.36 - z * 0.008, 0.16, M((0, 0, z)), seg=8)
    # pasted posters and stickers (each a bill wrapped flat on one face of the shaft)
    for cell, z, yaw, w, h in (("P1", 3.4, 0, 0.5, 0.75), ("P9", 2.6, 0, 0.5, 0.72), ("P6", 3.0, 135, 0.48, 0.7), ("P2", 4.3, -90, 0.46, 0.66)):
        r = 0.33 - z * 0.005
        k.bill(cell, w, h, M((0, 0, z), (0, 0, yaw)) @ M((0, -r - 0.012, 0)), curl=0.06, nx=2, ny=3, seed=int(z * 10))
    # a district sign on a bracket
    k.box("Steel", (1.2, 0.12, 0.12), M((0.6, 0, 9.2)))
    k.box("SignGreen", (2.8, 0.08, 1.4), M((1.6, 0, 8.4)), bevel=0.03)
    k.bill("R2", 2.7, 1.35, M((1.6, -0.05, 8.4)), nx=1, ny=1)
    k.bill("R2", 2.7, 1.35, M((1.6, 0.05, 8.4), (0, 0, 180)), nx=1, ny=1)
    for x in (0.7, 2.5):
        k.box("Steel", (0.06, 0.06, 0.8), M((x, 0, 9.0)))
    # junction box and cable
    k.box("Housing", (0.5, 0.3, 0.7), M((0, -0.42, 5.2)), bevel=0.04)
    k.tube("Rubber", [(0.1, -0.5, 4.85), (0.25, -0.62, 4.0), (0.3, -0.55, 3.0), (0.22, -0.4, 2.2), (0.36, -0.1, 1.6)], 0.035, seg=5)
    k.tube("Rubber", [(-0.1, -0.5, 5.55), (-0.15, -0.36, 7.5), (-0.1, -0.3, 10.5), (0.0, -0.26, 12.6)], 0.03, seg=5)
    # the arm: a curved tube over to the lamp
    pts = []
    for i in range(13):
        t = i / 12
        a = t * math.pi / 2
        pts.append((1.3 * (1 - math.cos(a)) + t * 1.4, 0, 12.6 + 1.0 * math.sin(a) - t * 0.15))
    k.tube("Steel", pts, 0.16, seg=10)
    k.tube("Steel", [(0, 0, 11.6), (0.6, 0, 12.0), (1.2, 0, 12.9)], 0.06, seg=6)   # brace
    # cobra head: a lofted shell, a lens under it, a photocell on top
    rings = []
    for i in range(9):
        t = i / 8
        x = 2.5 + t * 2.4
        w = 0.55 + 0.25 * math.sin(math.pi * min(1, t * 1.2))
        hgt = 0.42 * math.sin(math.pi * (0.15 + 0.85 * t)) + 0.12
        ring = []
        for j in range(12):
            a = j / 12 * math.tau
            ring.append((x, w * math.cos(a), 13.4 + max(-0.08, hgt * math.sin(a))))
        rings.append(ring)
    k.loft("Housing", rings, closed=True)
    k.box("Lens", (1.7, 0.75, 0.08), M((3.8, 0, 13.33)), bevel=0.03)
    k.cyl("DarkMetal", 0.12, 0.16, M((3.3, 0, 13.92)), seg=8)
    k.bill("G0", 0.5, 0.3, M((0, 0, 1.0), (0, 0, 180)) @ M((0, -0.46, 0)), nx=1, ny=1)   # a tag on the collar
    objs = k.objects()
    return objs

intact = build_intact()
for o in intact:
    o.location.z -= 0  # footplate sits on z=0 (Roblox: on the ground)
export_fbx(os.path.join(OUT, "Streetlight.fbx"), intact)
render(os.path.join(OUT, "Streetlight_preview.png"), intact, elevation=0.25, azimuth=0.9)

# ---- chunks: two pole lengths and the lamp head, each its own file
reset()
steel = material("Steel", (0.30, 0.31, 0.34), metallic=0.8, roughness=0.55)
housing = material("Housing", (0.18, 0.18, 0.2), metallic=0.6, roughness=0.5)
lens = material("Lens", (0.95, 0.85, 0.55), roughness=0.3)
p1 = cylinder("PipeLong", 0.3, 6.0, steel, segments=12, location=(0, 0, 0), radius2=0.26)
jitter(p1, 0.03, seed=11)
p1.rotation_euler = (math.radians(90), 0, 0)
export_fbx(os.path.join(OUT, "Chunk_PipeLong.fbx"), [p1])
reset()
steel = material("Steel", (0.30, 0.31, 0.34), metallic=0.8, roughness=0.55)
p2 = cylinder("PipeShort", 0.3, 4.5, steel, segments=12, location=(0, 0, 0), radius2=0.24)
jitter(p2, 0.03, seed=12)
p2.rotation_euler = (math.radians(90), 0, 0)
export_fbx(os.path.join(OUT, "Chunk_PipeShort.fbx"), [p2])
reset()
housing = material("Housing", (0.18, 0.18, 0.2), metallic=0.6, roughness=0.5)
lens = material("Lens", (0.95, 0.85, 0.55), roughness=0.3)
h = box("HeadChunk", (2.4, 1.1, 0.7), housing)
bevel(h, 0.08, 3); jitter(h, 0.04, seed=13); apply_mods(h)
g = box("LensShard", (1.2, 0.7, 0.12), lens, location=(-0.3, 0, -0.38))
export_fbx(os.path.join(OUT, "Chunk_LampHead.fbx"), [h, g])
print("STREETLIGHT DONE")
