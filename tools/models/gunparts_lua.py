# Writes src/shared/GunParts.lua from the component builds: tools/models/out/Gun_<variant>.json (anchors, written by
# gunparts.py --components) and out/gun_uploads.txt ("Gun_<variant>_<Component> <assetId>" lines from upload.py).
import json, os, sys
S = os.path.dirname(os.path.abspath(__file__))
# game gun id -> (receiver variant, muzzle variant, {barrel option: variant})
GUNS = {
    "AKM": ("AK", "AK", {"Standard": "AK", "Short": "AKShort", "Long": "AKLong"}),
    "AK47": ("AK47", "AK47", {"Standard": "AK", "Short": "AKShort", "Long": "AKLong"}),
    "M16A1": ("ARA1", "AR20", {"Standard": "AR20", "Short": "AR10", "Long": "AR20", "Carbine": "AR16"}),
    "M4A1": ("AR16", "AR14", {"Standard": "AR14", "Short": "AR10", "Long": "AR20"}),    # 14.5 inches, the real M4
    "AK74": ("AK74", "AK74", {"Standard": "AK", "Short": "AKShort", "Long": "AKLong"}),
    "M1A": ("M1A", "M14", {"Standard": "M14", "Short": "M14Short", "Long": "M14Long"}),
    "M14": ("M14", "M14", {"Standard": "M14", "Short": "M14Short", "Long": "M14Long"}),
    "M1Garand": ("Garand", "Garand", {"Standard": "Garand", "Short": "GarandShort", "Long": "GarandLong"}),
}


if __name__ == "__main__":
    ids = dict(l.split() for l in open(os.path.join(S, "out", "gun_uploads.txt")) if len(l.split()) == 2 and l.split()[1].isdigit())
    anc = lambda v: json.load(open(os.path.join(S, "out", f"Gun_{v}.json")))["anchors"]
    V = lambda p: "Vector3.new(%s, %s, %s)" % tuple(p)
    out = []
    for gun, (recv, muz, barrels) in GUNS.items():
        a0 = anc(recv)                      # the sight line belongs to the receiver (a carry handle sits higher)
        out.append(f'\t{gun} = {{ Grip = "Rifle", Receiver = {ids[f"Gun_{recv}_Receiver"]}, Muzzle = {ids[f"Gun_{muz}_Muzzle"]}, Optic = {V(a0["Optic"])},\n\t\tBarrels = {{')
        for opt, var in barrels.items():
            a = anc(var)
            out.append(f'\t\t\t{opt} = {{ Asset = {ids[f"Gun_{var}_Barrel"]}, Muzzle = {V(a["Muzzle"])}, Under = {V(a["Under"])}, End = {V(a["MuzzleEnd"])} }},')
        out.append("\t\t} },")
    acc = {"Suppressor": ("Suppressor", "Muzzle"), "Compensator": ("Compensator", "Muzzle"), "PSO": ("ScopePSO", "Optic"),
           "Colt3x": ("ScopeColt", "Optic"), "Foregrip": ("Foregrip", "Under"), "Holo": ("HoloBox", "Optic")}  # (GunParts.lua carries a comment on Holo; keep it when regenerating)
    al = [f'\t{k} = {{ Asset = {ids["Gun_" + v]}, At = "{at}" }},' + (" -- the box holographic sight (gun_acc.py HoloBox)" if k == "Holo" else "")
          for k, (v, at) in acc.items()]
    src = open(os.path.join(S, "gunparts_template.lua")).read().replace("--GUNS--", "\n".join(out)).replace("--ACCESSORIES--", "\n".join(al))
    open(os.path.join(S, "..", "..", "src", "shared", "GunParts.lua"), "w").write(src)
    print("wrote GunParts.lua", len(GUNS), "guns")
