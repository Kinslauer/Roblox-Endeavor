# The intro's draw from the hip holster (2026-12-10, Andy: the draw is the beat that needs the most work).
# The pistol hangs muzzle down in a holster on the right hip, outside the coat (the coat's skirt reaches 0.80 out
# at the hip). The hand's frame at the grab is set here; the pistol's place in the holster is that frame times the
# real HeldWeapon's hand-to-pivot (read live in client/Intro), so the gun in the holster and the gun in the hand are
# the same place at the grab and the swap cannot be seen. Prints the arm angles for anims.py INTRO_DRAW.
import sys; sys.argv = ["x"]
import math, numpy as np
from ik import arm
from solve import fk, Rm, T

GRAB = (1.016, -0.681, 0.062)          # RightHand part centre at the grab, root frame (hand hanging, unturned)
LIFT = 0.80                              # straight up out of the holster before the muzzle comes round

def H(pos, rx=0.0, ry=0.0, rz=0.0):
    return T(pos) @ Rm(rx, ry, rz)

keys = {
    "grab": ({"UpperTorso": (-4, -8, -3), "Head": (-12, -14, 0)}, H(GRAB)),
    "clear": ({"UpperTorso": (-3, -4, -2), "Head": (-6, -8, 0)}, H((GRAB[0], GRAB[1] + LIFT, GRAB[2] + 0.05))),
    "turn": ({"UpperTorso": (-4, 2, -1), "Head": (-2, -2, 0)}, H((0.86, 0.42, -0.55), 62)),
}
for name, (base, h) in keys.items():
    w0 = fk(base)
    p = dict(base)
    p.update(arm(w0["UpperTorso"], "Right", h))
    w = fk(p)
    err = np.linalg.norm(w["RightHand"][:3, 3] - h[:3, 3])
    rot = np.degrees(np.arccos(np.clip((np.trace(w["RightHand"][:3, :3].T @ h[:3, :3]) - 1) / 2, -1, 1)))
    print(name, "pos err %.3f rot err %.1f" % (err, rot))
    print("   ", {k: tuple(round(float(a)) for a in v[:3]) for k, v in p.items()})

if __name__ == "__main__":
    import ik
    poses = []
    for name, (base, h) in keys.items():
        w0 = fk(base); p = dict(base); p.update(arm(w0["UpperTorso"], "Right", h)); poses.append((name, p))
    ik.sheet(poses, "/tmp/r4/holster_poses.png")
