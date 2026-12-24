# The page's pictures: skins, eyes, hair (CC0 sets), and the game's own cloth, metal and car surfaces, sized for the web.
import os, sys, glob
from PIL import Image, ImageFilter, ImageChops, ImageOps
import numpy as np
MH = os.environ.get("MH_DIR", "/home/user/scratch-mh") + "/assets"
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "../../../textures/out")
DST = os.path.join(HERE, "../assets/tex")
os.makedirs(DST, exist_ok=True)
def jpg(im, name, size, q=86):
    im.convert("RGB").resize((size, size), Image.LANCZOS).save(os.path.join(DST, name + ".jpg"), quality=q)
skins = dict(m1="young_caucasian_male", m2="young_asian_male", m3="young_african_male", f1="young_caucasian_female", f2="young_asian_female", f3="young_african_female", o1="old_caucasian_male", o2="old_asian_male", o3="old_african_male")
for k, d in skins.items():
    jpg(Image.open(glob.glob(f"{MH}/skins/{d}/*diffuse*.png")[0]), "skin_" + k, 2048, 84)
for f in ("brown_eye", "grey_eye", "ice_eye"):
    Image.open(f"{MH}/eyes/materials/{f}.png").convert("RGBA").resize((512, 512), Image.LANCZOS).save(f"{DST}/{f}.png")
# the implant: the iris of the grey eye alone, drawn as a ring of fine lines
e = np.asarray(Image.open(f"{MH}/eyes/materials/deepblue_eye.png").convert("RGB").resize((512, 512))).astype(float)
g = np.asarray(Image.open(f"{MH}/eyes/materials/grey_eye.png").convert("L").resize((512, 512))).astype(float)
sat = e.max(2) - e.min(2)
m = np.asarray(Image.fromarray(np.uint8(np.clip((sat - 45) * 6, 0, 255))).filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255
Image.fromarray(np.uint8(np.clip(m * (g / 140) ** 2 * 200, 0, 255))).convert("RGB").save(f"{DST}/implant.png")
for k, d in dict(crop="short02", swept="short04", tied="ponytail01", bob="bob01", braid="braid01").items():
    Image.open(sorted(glob.glob(f"{MH}/hair/{d}/*diffuse*.png"))[0]).convert("RGBA").resize((1024, 1024), Image.LANCZOS).save(f"{DST}/hair_{k}.png")
Image.open(f"{MH}/eyebrows/eyebrow001/eyebrow001.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(f"{DST}/brow.png")
Image.open(f"{MH}/eyelashes/eyelashes01/eyelashes01.png").convert("RGBA").resize((256, 256), Image.LANCZOS).save(f"{DST}/lash.png")
jpg(Image.open(glob.glob(f"{MH}/clothes/male_casualsuit01/*normal*.png")[0]), "trousers_nrm", 1024)
jpg(Image.open(glob.glob(f"{MH}/clothes/shoes03/*diffuse*.png")[0]), "boots", 512)
for n, size in dict(CarPanel=512, CarFloor=512, CarTrim=512, Moquette=512, SeatShell=512, Stainless=512, Techcloth=512, Twill=512, HideLeather=512, Polymer=512, Gunmetal=512, Gauze=512).items():
    for c in ("nrm", "rgh"):
        jpg(Image.open(f"{SRC}/{n}_{c}.png"), f"{n}_{c}", size)
jpg(Image.open(f"{SRC}/CarFloor_col.png"), "CarFloor_col", 512)
# the seat cloth in this scene's own colours: the pattern kept, the blue taken out
mq = ImageOps.autocontrast(Image.open(f"{SRC}/Moquette_col.png").convert("L"))
ImageOps.colorize(mq, (34, 26, 24), (112, 58, 46), (62, 42, 37)).resize((512, 512), Image.LANCZOS).save(f"{DST}/Moquette_col.jpg", quality=88)
# scar: a pale raised line with a darker edge, broken along its length
h, w = 256, 64
y, x = np.mgrid[0:h, 0:w]
rng = np.random.default_rng(4)
wob = np.interp(np.arange(h), np.linspace(0, h, 14), rng.uniform(-5, 5, 14))[:, None]
d = np.abs(x - w / 2 - wob) / (w / 2)
ends = np.clip(np.minimum(y, h - y) / 40, 0, 1)
core = np.clip(1 - d / 0.22, 0, 1) * ends
halo = np.clip(1 - d / 0.75, 0, 1) ** 2 * ends
rgb = np.stack([190 * core + 128 * (1 - core), 140 * core + 62 * (1 - core), 126 * core + 54 * (1 - core)], -1)
a = np.clip(core * 0.75 + halo * 0.42, 0, 1) * 255
Image.fromarray(np.uint8(np.dstack([rgb, a]))).save(f"{DST}/scar.png")
Image.fromarray(np.uint8(core * 200)).save(f"{DST}/scar_bump.png")
# concrete and tiles for the tunnel and the platform
def noise(n, cells, seed):
    r = np.random.default_rng(seed).random((cells, cells))
    return np.asarray(Image.fromarray(np.uint8(np.tile(r, (3, 3)) * 255)).resize((n * 3, n * 3), Image.BICUBIC)).astype(float)[n:2 * n, n:2 * n] / 255 - 0.5
def nrm(hh, k):
    gx = (np.roll(hh, -1, 1) - np.roll(hh, 1, 1)) * k; gy = (np.roll(hh, 1, 0) - np.roll(hh, -1, 0)) * k
    z = np.ones_like(hh); l = np.sqrt(gx * gx + gy * gy + 1)
    return Image.fromarray(np.uint8((np.dstack([-gx / l, -gy / l, z / l]) * 0.5 + 0.5) * 255))
n = 512
c = sum(noise(n, q, i) * w for i, (q, w) in enumerate(((3, .30), (7, .25), (17, .22), (60, .18), (170, .16))))
streak = np.asarray(Image.fromarray(np.uint8(np.repeat(np.random.default_rng(5).random((1, 48)), 6, 0) * 255)).resize((n, n), Image.BICUBIC)).astype(float) / 255 - .5
v = np.clip(0.62 + c * 0.7 + streak * 0.16, 0, 1)
Image.fromarray(np.uint8(np.dstack([v * 232, v * 230, v * 222]))).save(f"{DST}/Concrete_col.jpg", quality=86)
nrm(c, 5).save(f"{DST}/Concrete_nrm.jpg", quality=88)
t = 8
yy, xx = np.mgrid[0:n, 0:n]
row = (yy * t // n)
u = ((xx * t / 2 / n + 0.5 * (row % 2)) % 1); q = (yy * t / n) % 1
e = np.minimum(np.minimum(u, 1 - u) * 2, np.minimum(q, 1 - q))
hh = np.clip((e - 0.03) / 0.05, 0, 1)
idc = (np.floor(xx * t / 2 / n + 0.5 * (row % 2)) % (t // 2)) + row * 11
tone = np.random.default_rng(8).random(200)[idc.astype(int)]
v = np.where(hh > 0.2, 0.80 + tone * 0.10 + c * 0.08, 0.30 + c * 0.2)
Image.fromarray(np.uint8(np.clip(np.dstack([v * 236, v * 236, v * 222]), 0, 255))).save(f"{DST}/Tile_col.jpg", quality=88)
nrm(hh * 1.0 + c * 0.05, 2.2).save(f"{DST}/Tile_nrm.jpg", quality=88)
Image.fromarray(np.uint8(np.clip(np.where(hh > 0.2, 0.22 + tone * 0.1 + (c + .2) * 0.3, 0.9), 0, 1) * 255)).save(f"{DST}/Tile_rgh.jpg", quality=86)
print(sum(os.path.getsize(f) for f in glob.glob(DST + "/*")) // 1024, "KB in", len(os.listdir(DST)), "files")
