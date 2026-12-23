# The bodycam overlays (owner, 2026-12-22): a tileable film grain and a lens vignette, as Image assets.
# Usage: python3 tools/textures/bodycam.py [--upload]   (writes tools/textures/out/bodycam_*.png, prints ids)
# The ids go into src/shared/Assets.lua (Assets.BodyCam). Needs ROBLOX_API_KEY (proxy-injected on the environment).
import json, os, sys, time, urllib.request, uuid
import numpy as np
from PIL import Image, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

def grain(n=256, seed=7):
	rng = np.random.default_rng(seed)
	v = rng.normal(0, 1, (n, n)).astype(np.float32)
	# soften a touch (sensor grain is a little over a pixel), keep it tileable by wrapping
	v = (v + np.roll(v, 1, 0) * 0.5 + np.roll(v, 1, 1) * 0.5) / 2.0
	v /= np.abs(v).max()
	img = np.zeros((n, n, 4), np.uint8)
	img[..., 0:3] = np.where(v[..., None] > 0, 255, 0).astype(np.uint8)  # light specks white, dark specks black
	img[..., 3] = (np.clip(np.abs(v) * 1.6, 0, 1) * 255).astype(np.uint8)
	return Image.fromarray(img, "RGBA")

def vignette(n=512):
	y, x = np.mgrid[0:n, 0:n].astype(np.float32)
	r = np.hypot((x - n / 2) / (n / 2), (y - n / 2) / (n / 2))  # 1 at the edge middles, 1.41 in the corners
	t = np.clip((r - 0.62) / (1.38 - 0.62), 0, 1)
	a = (t * t * (3 - 2 * t)) ** 1.35
	img = np.zeros((n, n, 4), np.uint8)
	img[..., 3] = (a * 255).astype(np.uint8)
	return Image.fromarray(img, "RGBA").filter(ImageFilter.GaussianBlur(2))

def glare(n=512, seed=11):
	# glare round a bright light seen by an eye: a soft core, a wide veil, and faint fine rays (the lashes and the
	# eye's own lens), white with a warm edge; drawn additive-looking on black-free alpha
	rng = np.random.default_rng(seed)
	y, x = np.mgrid[0:n, 0:n].astype(np.float32)
	dx, dy = (x - n / 2) / (n / 2), (y - n / 2) / (n / 2)
	r = np.hypot(dx, dy)
	ang = np.arctan2(dy, dx)
	core = np.exp(-(r / 0.06) ** 2)
	veil = np.exp(-(r / 0.42) ** 2) * 0.35 + np.exp(-r / 0.25) * 0.25
	rays = np.zeros_like(r)
	for _ in range(90):
		a0 = rng.uniform(-np.pi, np.pi)
		w = rng.uniform(0.004, 0.012)
		d = np.angle(np.exp(1j * (ang - a0)))
		rays += np.exp(-(d / w) ** 2) * rng.uniform(0.3, 1.0)
	rays = rays / rays.max() * np.exp(-r / 0.32) * 0.18
	a = np.clip(core + veil + rays, 0, 1) * np.clip((1 - r) / 0.25, 0, 1)
	img = np.zeros((n, n, 4), np.uint8)
	warm = np.clip(r / 0.6, 0, 1)
	img[..., 0] = 255
	img[..., 1] = (250 - 22 * warm).astype(np.uint8)
	img[..., 2] = (240 - 60 * warm).astype(np.uint8)
	img[..., 3] = (a * 255).astype(np.uint8)
	return Image.fromarray(img, "RGBA").filter(ImageFilter.GaussianBlur(1))

def upload(name, path):
	key = os.environ["ROBLOX_API_KEY"]
	def req(method, url, body=None, ctype=None):
		r = urllib.request.Request(url, data=body, method=method, headers={"x-api-key": key, **({"Content-Type": ctype} if ctype else {})})
		try:
			with urllib.request.urlopen(r, timeout=180) as resp:
				return resp.status, json.loads(resp.read().decode() or "{}")
		except urllib.error.HTTPError as e:
			return e.code, e.read().decode()
	b = "----rbx" + uuid.uuid4().hex
	meta = json.dumps({"assetType": "Image", "displayName": f"Endeavor {name}", "description": "Endeavor camera overlay (generated)", "creationContext": {"creator": {"userId": "3155619052"}}})
	body = f"--{b}\r\nContent-Disposition: form-data; name=\"request\"\r\n\r\n{meta}\r\n".encode()
	body += f"--{b}\r\nContent-Disposition: form-data; name=\"fileContent\"; filename=\"{name}.png\"\r\nContent-Type: image/png\r\n\r\n".encode()
	body += open(path, "rb").read() + f"\r\n--{b}--\r\n".encode()
	code, op = req("POST", "https://apis.roblox.com/assets/v1/assets", body, f"multipart/form-data; boundary={b}")
	if code != 200:
		return f"FAILED {code} {op}"
	opid = op.get("operationId") or op.get("path", "").split("/")[-1]
	for _ in range(60):
		time.sleep(2)
		c, st = req("GET", f"https://apis.roblox.com/assets/v1/operations/{opid}")
		if isinstance(st, dict) and st.get("done"):
			return st["response"]["assetId"]
	return "FAILED timeout"

if __name__ == "__main__":
	files = {"BodycamGrain": grain(), "BodycamVignette": vignette(), "BodycamGlare": glare()}
	only = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--only=")]
	for name, img in files.items():
		if only and name not in only:
			continue
		path = os.path.join(OUT, name + ".png")
		img.save(path)
		print(name, upload(name, path) if "--upload" in sys.argv else path)
