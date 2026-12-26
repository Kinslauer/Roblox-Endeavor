# Photo-scanned material overrides for Roblox's built-in materials (Endeavor's city, street and terrain).
#
# Every Part and Terrain cell that uses a built-in material (Concrete, Metal, Asphalt ...) picks up the MaterialVariant
# that MaterialService names for it, so one set of scanned PBR maps lifts the whole world at once. Scripts cannot
# create MaterialVariant maps, so the variants live in default.project.json (Rojo writes them into the place file).
#
# Source: Poly Haven (polyhaven.com), CC0. The 2k maps are fetched, AO is multiplied into the colour, the colour is
# made mostly neutral and brought to a set brightness (Roblox multiplies the colour map by the part's Color, the
# same as the built-in materials, so the game's existing colours keep reading), then everything is cut to 1024
# (Roblox's largest texture). Normal maps are the OpenGL ones (+Y up), which Roblox reads.
#
# Run:  python3 tools/textures/scans.py fetch      -> /home/user/scratch-scans/<source>/  (not in the repo)
#       python3 tools/textures/scans.py build      -> tools/textures/out/scan/<Name>_{col,nrm,rgh,mtl}.png
#       ROBLOX_API_KEY=proxy-injected python3 tools/textures/scans.py upload   -> tools/textures/scans.json (ids)
#       python3 tools/textures/scans.py project    -> writes the MaterialService block into default.project.json
#       python3 tools/textures/scans.py sheet out.png
#       python3 tools/textures/scans.py wet        -> Wet_<x>_{col,rgh}.png from the built maps (needs build first);
#                                                     upload sends them too, project writes them as extra variants
import json, os, sys, time, uuid, urllib.request
try:  # Blender's Python (scan_preview.py) only needs SCANS and OUT
	import numpy as np
	from PIL import Image
except ImportError:
	np = Image = None

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DL = os.environ.get("SCANS_DL", "/home/user/scratch-scans")
OUT = os.path.join(HERE, "out", "scan")
IDS = os.path.join(HERE, "scans.json")
N = 1024

# Variant name -> built-in material it replaces, Poly Haven source, studs per repeat, colour saturation kept,
# target mean brightness of the colour map (sRGB 0..1), how much AO darkens the colour, tiling pattern, metal.
# Metal: None = no metalness, "map" = the source's metal map, a number = flat value, "rust" = bare where the
# colour is grey and dull where it is rusty.
SCANS = {
	"Ruin_Concrete": dict(Base="Concrete", Src="concrete_wall_008", Studs=12, Sat=0.25, Bright=0.72, AO=0.8, Pattern="Organic"),
	"Ruin_Metal": dict(Base="Metal", Src="metal_plate_02", Studs=8, Sat=0.2, Bright=0.7, AO=0.7, Pattern="Regular", Metal="map"),
	"Ruin_Corroded": dict(Base="CorrodedMetal", Src="rusty_metal_02", Studs=8, Sat=0.55, Bright=0.66, AO=0.7, Pattern="Organic", Metal="rust"),
	"Ruin_Plate": dict(Base="DiamondPlate", Src="metal_plate", Studs=5, Sat=0.1, Bright=0.7, AO=0.8, Pattern="Regular", Metal="map"),
	"Ruin_Asphalt": dict(Base="Asphalt", Src="asphalt_02", Studs=16, Sat=0.2, Bright=0.62, AO=0.7, Pattern="Organic"),
	"Ruin_Slate": dict(Base="Slate", Src="slate_floor", Studs=10, Sat=0.2, Bright=0.6, AO=0.8, Pattern="Organic"),
	"Ruin_Brick": dict(Base="Brick", Src="brick_4", Studs=10, Sat=0.35, Bright=0.7, AO=0.9, Pattern="Regular"),
	"Ruin_Planks": dict(Base="WoodPlanks", Src="dark_wooden_planks", Studs=10, Sat=0.5, Bright=0.66, AO=0.8, Pattern="Regular"),
	"Ruin_Fabric": dict(Base="Fabric", Src="hessian_230", Studs=3, Sat=0.2, Bright=0.75, AO=0.6, Pattern="Regular"),
	"Ruin_Ground": dict(Base="Ground", Src="burned_ground_01", Studs=16, Sat=0.35, Bright=0.62, AO=0.8, Pattern="Organic"),
	"Ruin_Rock": dict(Base="Rock", Src="dark_rock", Studs=20, Sat=0.25, Bright=0.6, AO=0.8, Pattern="Organic"),
	"Ruin_Pavement": dict(Base="Pavement", Src="concrete_pavement", Studs=12, Sat=0.2, Bright=0.7, AO=0.9, Pattern="Regular"),
	"Ruin_Cobble": dict(Base="Cobblestone", Src="cobblestone_floor_08", Studs=10, Sat=0.25, Bright=0.66, AO=0.9, Pattern="Regular"),
	"Ruin_Mud": dict(Base="Mud", Src="brown_mud_02", Studs=14, Sat=0.5, Bright=0.6, AO=0.8, Pattern="Organic"),
}

# Rain (2026-12-25, Andy: "Wet only while it rains"): a wet twin of each ground and wall scan, darker and smoother.
# Scripts cannot make MaterialVariant maps but can swap which variant a built-in material uses
# (MaterialService:SetBaseMaterialOverride; verified on a real server), so client/Weather points the built-in
# material at its "Wet_" twin while the hour rains and puts the dry one back after. The twin keeps the dry normal
# and metal maps. Dark: how much of the colour is left; Gloss: the roughness becomes Floor + Keep * dry roughness
# (crevices stay rougher than the tops; no low-frequency pattern is added: the no-blotch rule).
WET = {
	"Ruin_Asphalt": dict(Dark=0.55, Floor=0.08, Keep=0.2),
	"Ruin_Concrete": dict(Dark=0.62, Floor=0.12, Keep=0.25),
	"Ruin_Pavement": dict(Dark=0.6, Floor=0.1, Keep=0.22),
	"Ruin_Cobble": dict(Dark=0.58, Floor=0.08, Keep=0.25),
	"Ruin_Slate": dict(Dark=0.6, Floor=0.08, Keep=0.25),
	"Ruin_Brick": dict(Dark=0.66, Floor=0.18, Keep=0.32),
	"Ruin_Ground": dict(Dark=0.6, Floor=0.14, Keep=0.28),
	"Ruin_Mud": dict(Dark=0.62, Floor=0.06, Keep=0.2),
	"Ruin_Rock": dict(Dark=0.62, Floor=0.12, Keep=0.3),
}

def wet_name(name):
	return "Wet_" + name.split("_", 1)[1]

def wet():
	for name, w in WET.items():
		col = load(os.path.join(OUT, f"{name}_col.png"), "RGB")
		rgh = load(os.path.join(OUT, f"{name}_rgh.png"), "L")
		lum = (col * np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
		col = np.clip(lum + (col - lum) * 1.25, 0, 1)  # water deepens colour
		col = np.clip(col ** 1.15 * w["Dark"], 0, 1)
		rgh = np.clip(w["Floor"] + w["Keep"] * rgh, 0, 1)
		wn = wet_name(name)
		Image.fromarray((col * 255 + 0.5).astype(np.uint8), "RGB").save(os.path.join(OUT, f"{wn}_col.png"))
		Image.fromarray((rgh * 255 + 0.5).astype(np.uint8), "L").save(os.path.join(OUT, f"{wn}_rgh.png"))
		print("WET", wn, "mean", round(col.mean(), 3), "rough", round(rgh.mean(), 3))

# Library surfaces (Assets.Surfaces, worn by the skinned bodies) rebuilt from scans. Each keeps its old mean colour
# (linear RGB, so Assets.Tint's Base sums still hold) and roughness; the scan gives only the detail: its luminance
# with the low frequencies taken out (no blotches, the round-7 rule) and its normal map. Written over
# tools/textures/out/<Name>_*.png, then: blender -b --python tools/textures/swatches.py -- <Name ...> and
# tools/models/upload.py, and the new swatch Ids go into Assets.Surfaces.
SURFACES = {
	"Techcloth": dict(Src="caban", Mean=(0.421, 0.421, 0.421), Rough=0.84, Detail=0.9),
	"Twill": dict(Src="denim_fabric_05", Mean=(0.36, 0.36, 0.37), Rough=0.88, Detail=0.9),
	"Gauze": dict(Src="rough_linen", Mean=(0.455, 0.416, 0.343), Rough=0.85, Detail=0.9),
	"HideLeather": dict(Src="brown_leather", Mean=(0.052, 0.031, 0.021), Rough=0.62, Detail=0.8),
	# Round 10, guns and plate, from ambientCG (CC0; 1K-JPG sets in <DL>/acg/<id>/). Metal = the old mean metalness,
	# the scan's metal map adds its detail around it.
	"Gunmetal": dict(Src="Metal046B", Acg=True, Mean=(0.04, 0.042, 0.045), Rough=0.545, Detail=0.7, Metal=0.75, MetalDetail=0.3),
	"Polymer": dict(Src="Plastic006", Acg=True, Mean=(0.021, 0.021, 0.023), Rough=0.697, Detail=0.5, Metal=0.0, KeepNormal=True),  # gen.py's stipple stays
	"PlateSteel": dict(Src="Metal038", Acg=True, Mean=(0.399, 0.399, 0.409), Rough=0.6, Detail=0.9, Metal=0.103, MetalDetail=0.4),
}

def surface_files(s):
	if s.get("Acg"):
		d = os.path.join(DL, "acg", s["Src"])
		f = lambda m: os.path.join(d, f"{s['Src']}_1K-JPG_{m}.jpg")
		return f("Color"), f("Roughness"), f("NormalGL"), f("Metalness")
	d = os.path.join(DL, s["Src"])
	return os.path.join(d, "diff.png"), os.path.join(d, "rough.png"), os.path.join(d, "nor.png"), None

def build_surfaces(only=None):
	lib = os.path.join(HERE, "out")
	for name, s in SURFACES.items():
		if only and name not in only:
			continue
		fcol, frgh, fnrm, fmtl = surface_files(s)
		raw = load(fcol, "RGB")
		lin = np.where(raw <= 0.04045, raw / 12.92, ((raw + 0.055) / 1.055) ** 2.4)
		lum = (lin * np.array([0.2126, 0.7152, 0.0722])).sum(-1)
		# high-pass: divide by a wide periodic blur, so only the weave / grain is left, evenly bright everywhere
		f = np.fft.fftfreq(N)
		fx, fy = np.meshgrid(f, f)
		g = np.exp(-(fx * fx + fy * fy) * (2 * np.pi * 24) ** 2 / 2)
		low = np.real(np.fft.ifft2(np.fft.fft2(lum) * g))
		detail = lum / np.maximum(low, 1e-4)
		detail = np.clip(1 + (np.clip(detail, 0, 3) - detail.mean()) * s["Detail"], 0.3, 2.2)
		col = np.clip(np.array(s["Mean"])[None, None, :] * detail[..., None], 0, 1)
		srgb = np.where(col <= 0.0031308, col * 12.92, 1.055 * np.power(col, 1 / 2.4) - 0.055)
		rgh = load(os.path.join(d, "rough.png"), "L")
		rlow = np.real(np.fft.ifft2(np.fft.fft2(rgh) * g))
		rgh = np.clip(s["Rough"] + (rgh - rlow) * 0.8, 0, 1)
		nrm = load(fnrm, "RGB")
		mtl = np.full((N, N), s.get("Metal", 0.0))
		if fmtl and os.path.exists(fmtl) and s.get("MetalDetail"):
			m = load(fmtl, "L")
			mtl = mtl + (m - np.real(np.fft.ifft2(np.fft.fft2(m) * g))) * s["MetalDetail"]
		out = lambda a, suffix, mode: Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), mode).save(os.path.join(lib, f"{name}_{suffix}.png"))
		out(srgb, "col", "RGB")
		if not s.get("KeepNormal"):  # else the normal map gen.py wrote stays
			out(nrm, "nrm", "RGB")
		out(rgh, "rgh", "L")
		out(mtl, "mtl", "L")
		print("SURFACE", name, "linear mean", col.reshape(-1, 3).mean(0).round(3), "rough", round(rgh.mean(), 2), "metal", round(float(np.clip(mtl, 0, 1).mean()), 2))

def fetch():
	for name, s in list(SCANS.items()) + list(SURFACES.items()):
		if s.get("Acg"):  # ambientCG: https://ambientcg.com/get?file=<id>_1K-JPG.zip, unzipped into <DL>/acg/<id>/
			continue
		d = os.path.join(DL, s["Src"])
		os.makedirs(d, exist_ok=True)
		req = urllib.request.Request(f"https://api.polyhaven.com/files/{s['Src']}", headers={"User-Agent": "endeavor-texture-fetch"})
		files = json.load(urllib.request.urlopen(req))
		for key, short in {"Diffuse": "diff", "nor_gl": "nor", "Rough": "rough", "AO": "ao", "Metal": "metal"}.items():
			e = files.get(key, {}).get("2k", {}).get("png")
			out = os.path.join(d, short + ".png")
			if e and not os.path.exists(out):
				os.system(f"curl -s -m 180 -o '{out}' '{e['url']}'")
		print("FETCH", name, sorted(os.listdir(d)))

def load(path, mode):
	im = Image.open(path)
	if im.mode in ("I;16", "I;16B", "I"):
		a = np.asarray(im, dtype=np.float64) / 65535.0
		im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L")
	im = im.convert(mode).resize((N, N), Image.LANCZOS)
	return np.asarray(im, dtype=np.float64) / 255.0

def build(only=None):
	os.makedirs(OUT, exist_ok=True)
	for name, s in SCANS.items():
		if only and name not in only:
			continue
		d = os.path.join(DL, s["Src"])
		col = load(os.path.join(d, "diff.png"), "RGB")
		ao = load(os.path.join(d, "ao.png"), "L") if os.path.exists(os.path.join(d, "ao.png")) else np.ones((N, N))
		col = col * (1 - s["AO"] * (1 - ao))[..., None]
		# keep only some of the photo's colour, so the part's own Color decides the hue as it does today
		lum = (col * np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True)
		col = lum + (col - lum) * s["Sat"]
		# a calm, even brightness: the mean goes to Bright, the contrast is kept (no large blotches added)
		col = np.clip(col * (s["Bright"] / max(col.mean(), 1e-3)), 0, 1)
		nrm = load(os.path.join(d, "nor.png"), "RGB")
		rgh = load(os.path.join(d, "rough.png"), "L")
		m = s.get("Metal")
		if m == "map" and os.path.exists(os.path.join(d, "metal.png")):
			mtl = load(os.path.join(d, "metal.png"), "L") * 0.85  # painted and grimy: never a clean mirror
		elif m == "rust":
			raw = load(os.path.join(d, "diff.png"), "RGB")
			sat = raw.max(-1) - raw.min(-1)
			mtl = np.clip(1 - sat * 4, 0, 1) * 0.9
			rgh = np.clip(rgh + 0.35 * (1 - mtl), 0, 1)  # rust is dry and rough, the bare steel keeps its sheen
		elif isinstance(m, (int, float)):
			mtl = np.full((N, N), float(m))
		else:
			mtl = np.zeros((N, N))
		# Roblox has no reflection probes: a glossy surface mirrors the sky even in a closed room, so nothing is
		# allowed to be very smooth (stone and paint stay matte, bare metal keeps a little sheen)
		floor = 0.3 if mtl.mean() > 0.3 else 0.45
		rgh = floor + (1 - floor) * rgh
		def save(a, suffix, mode):
			Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), mode).save(os.path.join(OUT, f"{name}_{suffix}.png"))
		save(col, "col", "RGB")
		save(nrm, "nrm", "RGB")
		save(rgh, "rgh", "L")
		save(mtl, "mtl", "L")
		print("BUILD", name, "mean", round(col.mean(), 3), "rough", round(rgh.mean(), 3), "metal", round(mtl.mean(), 3))

def upload():
	key = os.environ["ROBLOX_API_KEY"]
	user = "3155619052"
	ids = json.load(open(IDS)) if os.path.exists(IDS) else {}
	def req(method, url, body=None, ctype=None):
		r = urllib.request.Request(url, data=body, method=method, headers={"x-api-key": key, **({"Content-Type": ctype} if ctype else {})})
		try:
			with urllib.request.urlopen(r, timeout=180) as resp:
				return resp.status, json.loads(resp.read().decode() or "{}")
		except urllib.error.HTTPError as e:
			return e.code, e.read().decode()
	todo = [(name, sfx) for name in SCANS for sfx in ("col", "nrm", "rgh", "mtl")]
	todo += [(wet_name(name), sfx) for name in WET for sfx in ("col", "rgh") if os.path.exists(os.path.join(OUT, f"{wet_name(name)}_{sfx}.png"))]
	for name, suffix in todo:
		if True:
			k = f"{name}_{suffix}"
			if ids.get(k):
				continue
			b = "----rbx" + uuid.uuid4().hex
			meta = json.dumps({"assetType": "Image", "displayName": f"Endeavor {k}", "description": "Endeavor material map (CC0 scan, Poly Haven)", "creationContext": {"creator": {"userId": user}}})
			body = f"--{b}\r\nContent-Disposition: form-data; name=\"request\"\r\n\r\n{meta}\r\n".encode()
			body += f"--{b}\r\nContent-Disposition: form-data; name=\"fileContent\"; filename=\"{k}.png\"\r\nContent-Type: image/png\r\n\r\n".encode()
			body += open(os.path.join(OUT, k + ".png"), "rb").read() + f"\r\n--{b}--\r\n".encode()
			code, op = req("POST", "https://apis.roblox.com/assets/v1/assets", body, f"multipart/form-data; boundary={b}")
			if code != 200:
				print(k, "FAILED", code, op)
				continue
			opid = op.get("operationId") or op.get("path", "").split("/")[-1]
			for _ in range(60):
				time.sleep(2)
				c, st = req("GET", f"https://apis.roblox.com/assets/v1/operations/{opid}")
				if isinstance(st, dict) and st.get("done"):
					ids[k] = int(st["response"]["assetId"])
					break
			print(k, ids.get(k))
			json.dump(ids, open(IDS, "w"), indent=1, sort_keys=True)

def project():
	ids = json.load(open(IDS))
	path = os.path.join(ROOT, "default.project.json")
	p = json.load(open(path))
	ms = {"$properties": {"Use2022Materials": True}}
	for name, s in SCANS.items():
		if not all(ids.get(f"{name}_{x}") for x in ("col", "nrm", "rgh", "mtl")):
			print("skip", name, "(not uploaded)")
			continue
		ms["$properties"][s["Base"] + "Name"] = name
		ms[name] = {"$className": "MaterialVariant", "$properties": {
			"BaseMaterial": s["Base"], "StudsPerTile": s["Studs"], "MaterialPattern": s["Pattern"],
			"ColorMap": f"rbxassetid://{ids[name + '_col']}", "NormalMap": f"rbxassetid://{ids[name + '_nrm']}",
			"RoughnessMap": f"rbxassetid://{ids[name + '_rgh']}", "MetalnessMap": f"rbxassetid://{ids[name + '_mtl']}"}}
	for name in WET:
		wn, s = wet_name(name), SCANS[name]
		if not (ids.get(f"{wn}_col") and ids.get(f"{wn}_rgh") and name in ms):
			continue
		ms[wn] = {"$className": "MaterialVariant", "$properties": {
			"BaseMaterial": s["Base"], "StudsPerTile": s["Studs"], "MaterialPattern": s["Pattern"],
			"ColorMap": f"rbxassetid://{ids[wn + '_col']}", "NormalMap": f"rbxassetid://{ids[name + '_nrm']}",
			"RoughnessMap": f"rbxassetid://{ids[wn + '_rgh']}", "MetalnessMap": f"rbxassetid://{ids[name + '_mtl']}"}}
	p["tree"]["MaterialService"] = ms
	json.dump(p, open(path, "w"), indent=2)
	open(path, "a").write("\n")
	print("project: MaterialService with", len(ms) - 1, "variants")

def sheet(out):
	from PIL import ImageDraw
	W = 200
	names = list(SCANS)
	img = Image.new("RGB", (W * 4, (W + 14) * len(names)), "black")
	dr = ImageDraw.Draw(img)
	for r, name in enumerate(names):
		for c, suffix in enumerate(("col", "nrm", "rgh", "mtl")):
			im = Image.open(os.path.join(OUT, f"{name}_{suffix}.png")).convert("RGB").resize((W, W))
			img.paste(im, (c * W, r * (W + 14) + 14))
		dr.text((2, r * (W + 14) + 1), f"{name} -> {SCANS[name]['Base']} ({SCANS[name]['Src']})", fill="white")
	img.save(out)

if __name__ == "__main__":
	cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
	if cmd == "fetch": fetch()
	elif cmd == "build": build(set(sys.argv[2:]) or None)
	elif cmd == "wet": wet()
	elif cmd == "surfaces": build_surfaces(set(sys.argv[2:]) or None)
	elif cmd == "upload": upload()
	elif cmd == "project": project()
	elif cmd == "sheet": sheet(sys.argv[2])
