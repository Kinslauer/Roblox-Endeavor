# Draws the measurement sheet over a gun_compare.py render: a ruler in inches under the gun, dimension lines for the
# overall length, the barrel and the sight radius, and a table of the real numbers against the model's.
# Run (plain python, after gun_compare.py): python3 tools/models/gun_compare_sheet.py [gun ...] [--out DIR]
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
S = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(S, "out")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()

ROWS = [("overall", "Overall length"), ("barrel", "Barrel (bolt face to muzzle)"), ("sight_radius", "Sight radius"),
        ("sight_height", "Front sight over the bore"), ("lop", "Length of pull (trigger to butt)"), ("height", "Height with magazine")]

def sheet(gun, out_dir):
    d = json.load(open(os.path.join(OUT, f"compare_{gun}.json")))
    im = Image.open(os.path.join(OUT, f"compare_{gun}_raw.png")).convert("RGB")
    W, H = im.size
    pad = 520
    can = Image.new("RGB", (W, H + pad), (236, 236, 232))
    can.paste(im, (0, 0))
    dr = ImageDraw.Draw(can)
    span, cy, cz = d["span"] / 0.19, d["cy"], d["cz"]                # the camera's width is in studs
    ppi = W / span                                                    # pixels per inch (orthographic)
    px = lambda y: W / 2 + (y - cy) * ppi
    pz = lambda z: H / 2 - (z - cz) * ppi
    f, fb, fs = font(FONT, 24), font(BOLD, 34), font(FONT, 19)
    ink, red, blue = (25, 25, 28), (170, 40, 30), (30, 70, 150)
    real, model, marks = d["real"], d["model"], d["marks"]
    lo, hi = d["lo"], d["hi"]
    # ruler: every inch, a number every 5, from the butt
    y0 = H - 70
    dr.line([(px(lo[0]), y0), (px(hi[0]), y0)], fill=ink, width=2)
    n = int(hi[0] - lo[0]) + 1
    for k in range(n + 1):
        x = px(lo[0] + k)
        if x > px(hi[0]) + 1:
            break
        tall = 22 if k % 5 == 0 else 10
        dr.line([(x, y0), (x, y0 - tall)], fill=ink, width=2 if k % 5 == 0 else 1)
        if k % 5 == 0:
            dr.text((x - 8, y0 + 4), str(k), fill=ink, font=fs)
    dr.text((px(hi[0]) - 70, y0 + 26), "inches", fill=ink, font=fs)

    def dim(a, b, z, label, color):
        xa, xb = px(a), px(b)
        dr.line([(xa, z), (xb, z)], fill=color, width=3)
        for x in (xa, xb):
            dr.line([(x, z - 12), (x, z + 12)], fill=color, width=3)
        dr.text(((xa + xb) / 2 - 140, z - 34), label, fill=color, font=f)
    r, b = marks["r"], marks["b"]
    top = 70
    dim(lo[0], hi[0], top, f"overall {model['overall']:.1f} in  (real {real['overall']})", ink)
    dim(r["bolt_face"], b["muzzle"], top + 64, f"barrel {model['barrel']:.1f} in  (real {real['barrel']})", red)
    if real.get("sight_radius"):
        rsy, fsy = r["rear_sight"][0], b["front_sight"][0]
        zs = pz(r["rear_sight"][1])
        for x in (px(rsy), px(fsy)):
            dr.line([(x, zs), (x, top + 128)], fill=blue, width=1)
        dim(rsy, fsy, top + 128, f"sight radius {model['sight_radius']:.2f} in  (real {real['sight_radius']})", blue)
        dr.line([(px(rsy), zs), (px(fsy), zs)], fill=blue, width=1)
    # the table
    ty = H + 20
    dr.text((40, ty), real["name"], fill=ink, font=fb)
    dr.text((40, ty + 50), "Measure", fill=ink, font=font(BOLD, 24))
    dr.text((700, ty + 50), "Real", fill=ink, font=font(BOLD, 24))
    dr.text((900, ty + 50), "Model", fill=ink, font=font(BOLD, 24))
    dr.text((1100, ty + 50), "Difference", fill=ink, font=font(BOLD, 24))
    yy = ty + 92
    for key, name in ROWS:
        rv, mv = real.get(key), model.get(key)
        if mv is None:
            continue
        dr.text((40, yy), name, fill=ink, font=f)
        dr.text((700, yy), f"{rv}" if rv is not None else "none found", fill=ink, font=f)
        dr.text((900, yy), f"{mv:.2f}", fill=ink, font=f)
        if rv is not None:
            dd = mv - rv
            dd = 0.0 if abs(dd) < 0.005 else dd
            dr.text((1100, yy), f"{dd:+.2f} in  ({100 * dd / rv:+.1f}%)", fill=(30, 120, 50) if abs(dd) <= 0.03 * rv else red, font=f)
        yy += 40
    dr.text((40, yy + 14), "Sources: " + real["src"], fill=(80, 80, 80), font=fs)
    dr.text((40, yy + 44), "Model numbers are inches, measured from the game meshes (1 inch = 0.19 studs before the in-hand scale).",
            fill=(80, 80, 80), font=fs)
    path = os.path.join(out_dir, f"{gun}_side.png")
    can.save(path)
    print("SHEET", path)

if __name__ == "__main__":
    args = sys.argv[1:]
    out_dir = OUT
    if "--out" in args:
        i = args.index("--out")
        out_dir = args[i + 1]
        del args[i:i + 2]
    os.makedirs(out_dir, exist_ok=True)
    for g in args or [f[8:-5] for f in sorted(os.listdir(OUT)) if f.startswith("compare_") and f.endswith(".json")]:
        sheet(g, out_dir)
