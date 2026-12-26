# The ruined city's weather and grime pictures (2026-12-25, Andy: "Upgrade the ruined city"): stains on the walls and
# the ground, moss for the edges of the green pockets and the sludge banks, the soft streak a lit sign throws on wet
# ground, and the paper the wind carries. All drawn here from noise (nothing fetched), uploaded as Image assets.
#
# Run:  python3 tools/textures/weather.py               -> tools/textures/out/weather/<Name>.png
#       ROBLOX_API_KEY=proxy-injected python3 tools/textures/weather.py --upload [--only=Name]
#       ids are printed and kept in tools/textures/weather.json (copy them into Assets.Weather)
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "weather")
IDS = os.path.join(HERE, "weather.json")
sys.path.insert(0, HERE)


def noise(w, h, cell, rng, octaves=4):
	"""Value noise 0..1, `cell` pixels for the largest feature."""
	acc = np.zeros((h, w))
	amp, tot = 1.0, 0.0
	for _ in range(octaves):
		gw, gh = max(2, int(w / cell) + 2), max(2, int(h / cell) + 2)
		g = Image.fromarray((rng.random((gh, gw)) * 255).astype(np.uint8), "L").resize((w, h), Image.BICUBIC)
		acc += np.asarray(g, dtype=np.float64) / 255 * amp
		tot += amp
		amp *= 0.5
		cell = max(2, cell / 2)
	return acc / tot


def blur(a, r):
	im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(r))
	return np.asarray(im, dtype=np.float64) / 255


def rgba(rgb, alpha):
	h, w = alpha.shape
	out = np.zeros((h, w, 4), dtype=np.uint8)
	out[..., :3] = (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
	out[..., 3] = (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
	return Image.fromarray(out, "RGBA")


def edge_fade(w, h, side=0.08, top=0.0, bottom=0.0):
	x = np.linspace(0, 1, w)[None, :]
	y = np.linspace(0, 1, h)[:, None]
	fx = np.clip(np.minimum(x, 1 - x) / side, 0, 1)
	fy = np.ones_like(y)
	if top:
		fy = fy * np.clip(y / top, 0, 1)
	if bottom:
		fy = fy * np.clip((1 - y) / bottom, 0, 1)
	return fx * fy


def drips(w, h, rng, count, width=(3, 18), reach=(0.3, 1.0), source=0.12):
	"""Streaks run down from a wet line near the top: each a column whose strength fades with distance."""
	a = np.zeros((h, w))
	y = np.linspace(0, 1, h)[:, None]
	for _ in range(count):
		cx = rng.uniform(0.05, 0.95) * w
		sw = rng.uniform(*width)
		r = rng.uniform(*reach)
		x = np.arange(w)[None, :]
		col = np.exp(-((x - cx) / sw) ** 2)
		run = np.clip(1 - (y - source) / r, 0, 1) ** 1.6 * (y > source)
		a = np.maximum(a, col * run * rng.uniform(0.4, 1.0))
	head = np.exp(-((y - source) / 0.05) ** 2) * 0.8  # the wet line they run from (a sill, a cornice)
	a = np.maximum(a, head * noise(w, h, 40, rng))
	a = a * (0.6 + 0.4 * noise(w, h, 12, rng))
	return blur(a, 2)


def soot(rng):
	w, h = 512, 1024
	a = drips(w, h, rng, 26, (4, 26), (0.35, 0.95), 0.06) * edge_fade(w, h, 0.12)
	return rgba(np.full((h, w, 3), 0.05), a * 0.85)


def rust(rng):
	w, h = 256, 1024
	a = drips(w, h, rng, 9, (2, 9), (0.4, 1.0), 0.04) * edge_fade(w, h, 0.2)
	n = noise(w, h, 30, rng)[..., None]
	rgb = np.array([0.42, 0.2, 0.08]) * (0.7 + 0.5 * n)
	return rgba(rgb, np.clip(a * 1.3, 0, 1) * 0.85)


def water(rng):
	"""A tide mark: grey wash, a darker ragged line at its top, runs below."""
	w, h = 512, 1024
	y = np.linspace(0, 1, h)[:, None]
	n = noise(w, h, 60, rng)
	line = 0.18 + 0.04 * (noise(w, 1, 220, rng, 2)[0][None, :] - 0.5)
	wash = np.clip((y - line) * 6, 0, 1) * np.clip(1 - (y - line) / 0.9, 0, 1) * 0.45
	mark = np.exp(-((y - line) / 0.012) ** 2) * 0.7
	a = np.maximum(wash * (0.6 + 0.6 * n), mark) + drips(w, h, rng, 10, (3, 10), (0.3, 0.7), 0.19) * 0.4
	a = a * edge_fade(w, h, 0.15)
	return rgba(np.full((h, w, 3), 0.12), np.clip(a, 0, 1) * 0.7)


def damp(rng):
	"""Rising damp at the foot of a wall: dark from the ground up, a ragged top edge."""
	w, h = 1024, 512
	y = np.linspace(0, 1, h)[:, None]
	top = 0.35 + 0.35 * noise(w, 1, 120, rng)[0][None, :]
	a = np.clip((y - top) / 0.12, 0, 1) * 0.75
	a = a * (0.65 + 0.35 * noise(w, h, 20, rng)) * edge_fade(w, h, 0.1)
	return rgba(np.full((h, w, 3), 0.06), blur(a, 2))


def blotch(w, rng, cell=90, hard=6.0):
	"""An irregular patch: noise pushed through a falloff from the middle."""
	x = np.linspace(-1, 1, w)
	d = np.sqrt(x[None, :] ** 2 + x[:, None] ** 2)
	n = noise(w, w, cell, rng)
	ring = np.clip((1 - d) * 4, 0, 1)  # never reaches the picture's edge
	return np.clip((1 - d * 1.05 + (n - 0.5) * 0.9) * hard, 0, 1) * ring


def grime(rng):
	w = 512
	a = blotch(w, rng) * (0.5 + 0.5 * noise(w, w, 16, rng))
	return rgba(np.full((w, w, 3), 0.05), blur(a, 3) * 0.7)


def oil(rng):
	w = 512
	m = blotch(w, rng, 120, 4.0)
	x = np.linspace(-1, 1, w)
	d = np.sqrt(x[None, :] ** 2 + x[:, None] ** 2)
	rings = 0.9 + 0.1 * np.cos(d * 22 + noise(w, w, 80, rng) * 5)  # a faint sheen of rings, not a target
	rgb = np.stack([0.03 + 0.04 * rings, 0.035 + 0.03 * rings, 0.04 + 0.05 * rings], -1)
	return rgba(rgb, blur(m * rings, 2) * 0.85)


def moss_rgb(w, h, rng):
	n1 = noise(w, h, 10, rng)
	n2 = noise(w, h, 3, rng, 2)
	base = np.array([0.16, 0.24, 0.07])
	tip = np.array([0.34, 0.42, 0.12])
	t = np.clip(n1 * 0.7 + n2 * 0.5 - 0.2, 0, 1)[..., None]
	return base * (1 - t) + tip * t, n2


def moss_wall(rng):
	w, h = 1024, 512
	y = np.linspace(0, 1, h)[:, None]
	top = 0.25 + 0.5 * noise(w, 1, 70, rng)[0][None, :]
	cl = noise(w, h, 18, rng)
	a = np.clip((y - top) / 0.1 + (cl - 0.5) * 3, 0, 1)
	rgb, fine = moss_rgb(w, h, rng)
	a = a * (0.7 + 0.3 * fine) * edge_fade(w, h, 0.08)
	return rgba(rgb, blur(a, 1.2))


def moss_ground(rng):
	w = 512
	m = blotch(w, rng, 70, 3.0)
	cl = noise(w, w, 14, rng)
	x = np.linspace(-1, 1, w)
	ring = np.clip((1 - np.sqrt(x[None, :] ** 2 + x[:, None] ** 2)) * 3, 0, 1)
	a = np.clip(m * 1.4 + (cl - 0.5) * 1.6 - 0.2, 0, 1) * ring
	rgb, fine = moss_rgb(w, w, rng)
	return rgba(rgb, blur(a * (0.75 + 0.25 * fine), 1.2))


def streak(rng):
	"""A lit sign's reflection on wet ground: soft, long, broken into bands by the ripples (white; tinted in game)."""
	w, h = 128, 512
	x = np.linspace(-1, 1, w)[None, :]
	y = np.linspace(0, 1, h)[:, None]
	core = np.exp(-(x / 0.28) ** 2) * (0.55 + 0.45 * np.exp(-(x / 0.1) ** 2))
	along = np.exp(-((y - 0.5) / 0.28) ** 2)  # even both ways: the game lays it either way round
	bands = 0.55 + 0.45 * noise(1, h, 10, rng)[:, :1]  # ripples break it across
	wob = noise(w, h, 24, rng)
	a = core * along * bands * (0.75 + 0.25 * wob)
	return rgba(np.ones((h, w, 3)), blur(a, 1.5))


def litter(rng):
	"""Four scraps on a 2x2 sheet for a ParticleEmitter flipbook: newsprint, a wrapper, card, a receipt."""
	from PIL import ImageDraw
	S = 512
	img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
	q = S // 2
	specs = [((0.78, 0.76, 0.7), "print"), ((0.62, 0.18, 0.14), "wrap"), ((0.55, 0.43, 0.3), "card"), ((0.86, 0.85, 0.8), "slip")]
	for i, (col, kind) in enumerate(specs):
		tile = Image.new("RGBA", (q, q), (0, 0, 0, 0))
		d = ImageDraw.Draw(tile)
		cx, cy = q / 2, q / 2
		pts = []
		n = 9
		rx, ry = (q * 0.38, q * 0.28) if kind != "slip" else (q * 0.16, q * 0.42)
		for k in range(n):
			t = k / n * 2 * np.pi
			r = rng.uniform(0.75, 1.0)
			pts.append((cx + np.cos(t) * rx * r, cy + np.sin(t) * ry * r))
		c = tuple(int(v * 255) for v in col)
		d.polygon(pts, fill=c + (255,))
		if kind in ("print", "slip"):
			for row in range(10):
				yy = cy - ry * 0.7 + row * ry * 0.14
				d.line([(cx - rx * 0.6, yy), (cx + rx * rng.uniform(0.1, 0.6), yy)], fill=(60, 60, 60, 200), width=2)
		if kind == "wrap":
			d.line([(cx - rx * 0.8, cy), (cx + rx * 0.8, cy)], fill=(210, 200, 180, 255), width=6)
		img.paste(tile, ((i % 2) * q, (i // 2) * q))
	return img


ALL = {
	"Soot": soot, "Rust": rust, "Water": water, "Damp": damp, "Grime": grime, "Oil": oil,
	"MossWall": moss_wall, "MossGround": moss_ground, "Streak": streak, "Litter": litter,
}

if __name__ == "__main__":
	os.makedirs(OUT, exist_ok=True)
	only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
	ids = json.load(open(IDS)) if os.path.exists(IDS) else {}
	for i, (name, fn) in enumerate(ALL.items()):
		if only and name not in only:
			continue
		path = os.path.join(OUT, name + ".png")
		fn(np.random.default_rng(1000 + i)).save(path)
		if "--upload" in sys.argv:
			from bodycam import upload
			got = upload(name, path)
			print(name, got)
			if str(got).isdigit():
				ids[name] = int(got)
				json.dump(ids, open(IDS, "w"), indent=1, sort_keys=True)
		else:
			print(name, path)
