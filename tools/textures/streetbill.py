# The street's printed matter in one atlas: torn posters, shop banners, district street signs, vertical blade signs,
# graffiti on concrete and on a roller shutter, a vending front, a dead terminal screen and a newspaper page.
# Text follows docs/LORE.md: places and trades only, never a corporation (open question 2).
# Run: python3 tools/textures/streetbill.py -> tools/textures/out/Streetbill_{col,nrm,rgh,mtl}.png
#      + tools/textures/streetbill.json (cell rects in UV space, read by tools/models/clutter.py and props.py)
# Then: blender -b --python tools/textures/swatches.py -- Streetbill, upload the .glb, set Assets.Surfaces.Streetbill.
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
S = 1024
rng = random.Random(9)

F_SANS = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
F_BLACK = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_JP = "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
if not os.path.exists(F_BLACK):
    F_BLACK = F_SANS


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- layout (pixels: x, y, w, h)
CELLS = {}
for i in range(6):
    CELLS[f"P{i}"] = (i * 170, 0, 170, 256)
for i in range(4):
    CELLS[f"P{6 + i}"] = (i * 170, 256, 170, 256)
CELLS["G0"] = (680, 256, 344, 256)
for i in range(8):
    CELLS[f"S{i}"] = ((i % 4) * 256, 512 + (i // 4) * 64, 256, 64)
for i in range(4):
    CELLS[f"R{i}"] = (i * 256, 640, 256, 128)
CELLS["G1"] = (0, 768, 256, 256)
CELLS["G2"] = (256, 768, 256, 256)
for i in range(4):
    CELLS[f"V{i}"] = (512 + i * 64, 768, 64, 256)
CELLS["VEND"] = (768, 768, 128, 256)
CELLS["SCREEN"] = (896, 768, 128, 128)
CELLS["NEWS"] = (896, 896, 128, 128)

# what each cell is made of: roughness and metalness (flat per cell: no low-frequency noise in these maps)
SURF = {"P": (0.86, 0.0), "S": (0.55, 0.15), "R": (0.5, 0.45), "G0": (0.9, 0.0), "G1": (0.6, 0.55), "G2": (0.9, 0.0),
        "V": (0.5, 0.2), "VEND": (0.35, 0.2), "SCREEN": (0.2, 0.0), "NEWS": (0.9, 0.0)}

col = Image.new("RGB", (S, S), (40, 40, 40))
rgh = np.zeros((S, S), np.float32)
mtl = np.zeros((S, S), np.float32)
hgt = np.zeros((S, S), np.float32)  # small-scale relief only (creases, tears, paint ridges)


def surf_of(name):
    for k in (name, name.rstrip("0123456789")):
        if k in SURF:
            return SURF[k]
    return (0.8, 0.0)


def cell_img(name, bg):
    x, y, w, h = CELLS[name]
    return Image.new("RGB", (w, h), bg)


def text_center(d, box, s, f, fill, stroke=0, stroke_fill=None):
    x0, y0, x1, y1 = box
    l, t, r, b = d.textbbox((0, 0), s, font=f, stroke_width=stroke)
    d.text((x0 + (x1 - x0 - (r - l)) / 2 - l, y0 + (y1 - y0 - (b - t)) / 2 - t), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)


def fit_font(d, s, path, w, h, start=80):
    size = start
    while size > 6:
        f = font(path, size)
        l, t, r, b = d.textbbox((0, 0), s, font=f)
        if r - l <= w and b - t <= h:
            return f
        size -= 2
    return font(path, 6)


def age(im, fade=0.25, dirt=0.25, streaks=True, tears=0, seed=0):
    """Sun fade toward pale paper, fine grime, rain streaks from the top, torn corners (returns the image and a tear
    mask; torn spots show the wall behind as dark backing)."""
    r = random.Random(seed)
    a = np.asarray(im).astype(np.float32) / 255
    h, w, _ = a.shape
    paper = np.array([0.78, 0.74, 0.64])
    a = a * (1 - fade) + paper * fade * a.mean(axis=2, keepdims=True) ** 0.2
    g = np.random.default_rng(seed)
    speck = g.random((h, w)) ** 6 * dirt
    a *= (1 - speck)[..., None]
    if streaks:
        for _ in range(int(w / 14)):
            x = r.randrange(w)
            length = r.randrange(h // 4, h)
            width = r.randrange(1, 4)
            k = np.linspace(0.18, 0, length)[:, None]
            a[:length, x:x + width] *= (1 - k)[..., None] if a[:length, x:x + width].ndim == 3 else 1
    mask = np.zeros((h, w), np.float32)
    for _ in range(tears):
        cx, cy = r.choice([(0, 0), (w, 0), (0, h), (w, h), (r.randrange(w), h)])
        pts = []
        n = 9
        rad = r.uniform(0.1, 0.2) * min(w, h)
        for i in range(n):
            ang = i / n * math.tau
            rr = rad * r.uniform(0.5, 1.2)
            pts.append((cx + math.cos(ang) * rr, cy + math.sin(ang) * rr))
        mi = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mi).polygon(pts, fill=255)
        mask = np.maximum(mask, np.asarray(mi).astype(np.float32) / 255)
    backing = np.array([0.16, 0.15, 0.14])
    a = a * (1 - mask[..., None]) + backing * mask[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), mask


def paste(name, im, relief=None, rough=None):
    x, y, w, h = CELLS[name]
    col.paste(im.resize((w, h)), (x, y))
    rr, mm = surf_of(name)
    rgh[y:y + h, x:x + w] = rr if rough is None else rough
    mtl[y:y + h, x:x + w] = mm
    if relief is not None:
        hgt[y:y + h, x:x + w] = relief


def crease(w, h, seed, n=3):
    r = random.Random(seed)
    m = Image.new("L", (w, h), 128)
    d = ImageDraw.Draw(m)
    for _ in range(n):
        if r.random() < 0.5:
            yy = r.randrange(h)
            d.line([(0, yy), (w, yy + r.randrange(-6, 6))], fill=150, width=1)
        else:
            xx = r.randrange(w)
            d.line([(xx, 0), (xx + r.randrange(-6, 6), h)], fill=150, width=1)
    return (np.asarray(m.filter(ImageFilter.GaussianBlur(0.8))).astype(np.float32) - 128) / 128


# ---------------------------------------------------------------- posters
def poster(name, seed, draw):
    x, y, w, h = CELLS[name]
    im = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(im)
    draw(im, d, w, h)
    im, tear = age(im, fade=rng.uniform(0.15, 0.4), dirt=0.3, tears=rng.choice([0, 1, 1, 2]), seed=seed)
    relief = crease(w, h, seed) * 0.6 - tear * 0.5
    paste(name, im, relief)


def p_missing(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(214, 206, 186))
    text_center(d, (0, 8, w, 48), "MISSING", font(F_BLACK, 34), (20, 18, 18))
    d.rectangle([30, 56, w - 30, 160], fill=(70, 66, 60))
    d.ellipse([w / 2 - 24, 72, w / 2 + 24, 120], fill=(150, 144, 132))
    d.rectangle([w / 2 - 38, 118, w / 2 + 38, 160], fill=(150, 144, 132))
    text_center(d, (0, 168, w, 190), "LAST SEEN", font(F_SANS, 14), (30, 28, 26))
    text_center(d, (0, 190, w, 214), "THE SPRAWL", font(F_SANS, 20), (140, 24, 20))
    for k in range(3):
        d.line([(20, 224 + k * 8), (w - 20 - k * 22, 224 + k * 8)], fill=(90, 86, 80), width=2)


def p_upload(im, d, w, h):
    for yy in range(h):
        t = yy / h
        d.line([(0, yy), (w, yy)], fill=(int(20 + 40 * t), int(40 + 80 * (1 - t)), int(90 + 100 * (1 - t))))
    for k in range(9):
        d.ellipse([w / 2 - 10 - k * 9, 70 - k * 6, w / 2 + 10 + k * 9, 110 + k * 6], outline=(150, 230, 255), width=1)
    d.ellipse([w / 2 - 14, 76, w / 2 + 14, 104], fill=(230, 250, 255))
    text_center(d, (6, 150, w - 6, 186), "UPLOAD", fit_font(d, "UPLOAD", F_BLACK, w - 20, 40), (240, 248, 255))
    text_center(d, (6, 188, w - 6, 206), "LEAVE IT ALL BEHIND", fit_font(d, "LEAVE IT ALL BEHIND", F_SANS, w - 24, 16), (180, 220, 240))
    text_center(d, (6, 220, w - 6, 240), "ONE STACK . ONE EXIT", font(F_MONO, 11), (150, 200, 230))


def p_noodle(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(196, 40, 32))
    d.ellipse([20, 60, w - 20, 170], fill=(240, 220, 170))
    d.ellipse([28, 66, w - 28, 120], fill=(250, 238, 200))
    for k in range(6):
        d.arc([30 + k * 6, 70, w - 30 - k * 6, 150], 200, 340, fill=(220, 180, 80), width=3)
    text_center(d, (0, 4, w, 58), "麺", font(F_JP, 52), (250, 240, 210))
    text_center(d, (0, 176, w, 214), "NOODLES", fit_font(d, "NOODLES", F_BLACK, w - 16, 38), (250, 240, 210))
    text_center(d, (0, 218, w, 246), "24H . HOT", font(F_SANS, 18), (30, 10, 8))


def p_clinic(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(220, 226, 222))
    d.rectangle([w / 2 - 14, 34, w / 2 + 14, 110], fill=(30, 150, 120))
    d.rectangle([w / 2 - 38, 58, w / 2 + 38, 86], fill=(30, 150, 120))
    text_center(d, (0, 120, w, 156), "CLINIC", fit_font(d, "CLINIC", F_BLACK, w - 20, 40), (20, 60, 56))
    text_center(d, (0, 158, w, 180), "診療所", font(F_JP, 20), (20, 60, 56))
    text_center(d, (0, 190, w, 208), "NO QUESTIONS", font(F_SANS, 15), (120, 30, 30))
    text_center(d, (0, 214, w, 230), "CASH . PARTS . LABOUR", font(F_MONO, 10), (40, 50, 50))


def p_gig(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(16, 14, 22))
    r = random.Random(4)
    for _ in range(22):
        cx, cy, rr = r.randrange(w), r.randrange(30, 170), r.randrange(6, 40)
        c = r.choice([(255, 60, 160), (0, 210, 255), (255, 200, 40)])
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=c, width=r.randrange(1, 4))
    text_center(d, (0, 176, w, 214), "STATIC", fit_font(d, "STATIC", F_BLACK, w - 14, 40), (255, 80, 170))
    text_center(d, (0, 214, w, 232), "LIVE . UNDER THE SPAN", font(F_SANS, 12), (0, 210, 255))
    text_center(d, (0, 234, w, 250), "ドア 22:00", font(F_JP, 13), (230, 230, 230))


def p_rooms(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(36, 60, 54))
    text_center(d, (0, 20, w, 80), "宿", font(F_JP, 56), (240, 200, 90))
    text_center(d, (0, 90, w, 130), "ROOMS", fit_font(d, "ROOMS", F_BLACK, w - 20, 42), (240, 200, 90))
    text_center(d, (0, 134, w, 156), "BY THE HOUR", font(F_SANS, 18), (220, 220, 200))
    d.line([(20, 170), (w - 20, 170)], fill=(240, 200, 90), width=2)
    text_center(d, (0, 180, w, 200), "WATER . LOCKS . QUIET", font(F_MONO, 10), (200, 210, 200))
    text_center(d, (0, 214, w, 244), "TRANSIT HUB", font(F_SANS, 16), (240, 200, 90))


def p_repair(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(232, 190, 40))
    d.rectangle([0, 0, w, 40], fill=(20, 20, 20))
    text_center(d, (0, 0, w, 40), "修理", font(F_JP, 30), (232, 190, 40))
    d.polygon([(w / 2 - 50, 70), (w / 2 + 40, 160), (w / 2 + 52, 148), (w / 2 - 38, 58)], fill=(30, 30, 30))
    d.ellipse([w / 2 - 66, 46, w / 2 - 26, 86], fill=(30, 30, 30))
    d.ellipse([w / 2 - 54, 58, w / 2 - 38, 74], fill=(232, 190, 40))
    text_center(d, (0, 170, w, 206), "REPAIR", fit_font(d, "REPAIR", F_BLACK, w - 18, 40), (20, 20, 20))
    text_center(d, (0, 208, w, 228), "IMPLANTS . CABLE . LIMBS", fit_font(d, "IMPLANTS . CABLE . LIMBS", F_SANS, w - 16, 14), (20, 20, 20))


def p_wanted(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(200, 192, 170))
    text_center(d, (0, 6, w, 40), "BOUNTY", font(F_SERIF, 28), (40, 30, 24))
    d.rectangle([28, 46, w - 28, 150], outline=(40, 30, 24), width=2)
    for k in range(5):
        d.rectangle([40, 58 + k * 18, w - 40, 66 + k * 18], fill=(40, 30, 24))
    text_center(d, (0, 160, w, 186), "████ ███", font(F_MONO, 18), (40, 30, 24))
    text_center(d, (0, 194, w, 214), "ASK THE BROKER", font(F_SANS, 14), (120, 30, 24))
    text_center(d, (0, 222, w, 240), "CREDITS ON PROOF", font(F_MONO, 11), (60, 50, 40))


def p_line9(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(26, 26, 28))
    d.rectangle([0, 0, w, 10], fill=(230, 170, 20))
    d.rectangle([0, h - 10, w, h], fill=(230, 170, 20))
    text_center(d, (0, 20, w, 110), "9", font(F_BLACK, 96), (230, 170, 20))
    text_center(d, (0, 116, w, 146), "LINE 9", font(F_BLACK, 28), (230, 230, 220))
    text_center(d, (0, 152, w, 170), "FREIGHT . UP ONLY", font(F_MONO, 12), (230, 230, 220))
    text_center(d, (0, 180, w, 198), "BAYS 01-12", font(F_MONO, 12), (230, 170, 20))
    text_center(d, (0, 210, w, 236), "STAND CLEAR", font(F_SANS, 16), (220, 60, 40))


def p_abstract(im, d, w, h):
    d.rectangle([0, 0, w, h], fill=(220, 214, 200))
    r = random.Random(11)
    for _ in range(9):
        c = r.choice([(30, 30, 30), (200, 40, 30), (30, 90, 170), (230, 180, 30)])
        x0, y0 = r.randrange(w), r.randrange(h - 60)
        d.rectangle([x0, y0, x0 + r.randrange(20, 90), y0 + r.randrange(10, 70)], fill=c)
    text_center(d, (0, 200, w, 240), "THE HOUR", fit_font(d, "THE HOUR", F_BLACK, w - 20, 34), (20, 20, 20))


for i, fn in enumerate([p_missing, p_upload, p_noodle, p_clinic, p_gig, p_rooms, p_repair, p_wanted, p_line9, p_abstract]):
    poster(f"P{i}", 100 + i, fn)


# ---------------------------------------------------------------- shop banners (lit or painted fascia boards)
BANNERS = [("NOODLES", "麺", (196, 40, 32), (250, 236, 200)), ("REPAIR", "修理", (232, 190, 40), (20, 20, 20)),
           ("CLINIC", "診療", (30, 120, 100), (236, 240, 236)), ("PAWN . CREDITS", "質", (40, 44, 60), (230, 200, 120)),
           ("ROOMS", "宿", (36, 60, 54), (240, 200, 90)), ("PARTS", "部品", (60, 60, 64), (0, 210, 255)),
           ("LINE 9 . FREIGHT", "9", (26, 26, 28), (230, 170, 20)), ("BAR", "酒", (90, 20, 50), (255, 120, 190))]
for i, (en, jp, bg, fg) in enumerate(BANNERS):
    name = f"S{i}"
    x, y, w, h = CELLS[name]
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([2, 2, w - 3, h - 3], outline=tuple(int(c * 0.6) for c in fg), width=2)
    d.rectangle([6, 8, 54, h - 8], fill=fg)
    text_center(d, (6, 8, 54, h - 8), jp, fit_font(d, jp, F_JP if jp != "9" else F_BLACK, 44, 44), bg)
    text_center(d, (60, 6, w - 8, h - 6), en, fit_font(d, en, F_BLACK, w - 74, 40), fg)
    im, _ = age(im, fade=0.12, dirt=0.2, seed=200 + i)
    paste(name, im)

# ---------------------------------------------------------------- district street signs (enamelled steel)
SIGNS = [("TRANSIT HUB", "→"), ("CORP PLAZA", "←"), ("THE SPRAWL", "↑"), ("BLACKOUT ZONE", "→")]
for i, (s, arrow) in enumerate(SIGNS):
    name = f"R{i}"
    x, y, w, h = CELLS[name]
    im = Image.new("RGB", (w, h), (24, 96, 54))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([5, 5, w - 6, h - 6], 10, outline=(225, 225, 214), width=4)
    text_center(d, (14, 16, w - 14, 78), s, fit_font(d, s, F_BLACK, w - 40, 50), (232, 232, 222))
    text_center(d, (14, 76, w - 14, 118), arrow, font("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40), (232, 232, 222))
    for cx in (14, w - 14):
        d.ellipse([cx - 4, h / 2 - 4, cx + 4, h / 2 + 4], fill=(120, 120, 110))
    im, _ = age(im, fade=0.1, dirt=0.35, seed=300 + i)
    # chipped enamel: small bare-steel spots
    a = np.asarray(im).astype(np.float32)
    g = np.random.default_rng(301 + i)
    chips = (g.random((h // 4, w // 4)) > 0.985).repeat(4, 0).repeat(4, 1)[:h, :w]
    a[chips] = [118, 116, 112]
    paste(name, Image.fromarray(a.astype(np.uint8)), relief=-chips.astype(np.float32) * 0.6)


# ---------------------------------------------------------------- graffiti
def tag(d, w, h, r, colour, outline, width):
    """A spray tag: a looping stroke through a few control points, smoothed (Catmull-Rom), outlined."""
    ctrl = []
    x = r.uniform(0.08, 0.2) * w
    for k in range(r.randrange(6, 10)):
        ctrl.append((x, h * r.uniform(0.25, 0.75)))
        x += w * r.uniform(0.04, 0.13) * (1 if r.random() < 0.8 else -0.6)
    pts = []
    for i in range(len(ctrl) - 1):
        p0, p1 = ctrl[max(i - 1, 0)], ctrl[i]
        p2, p3 = ctrl[i + 1], ctrl[min(i + 2, len(ctrl) - 1)]
        for k in range(12):
            t = k / 12
            t2, t3 = t * t, t * t * t
            pts.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                     + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    pts.append(ctrl[-1])
    d.line(pts, fill=outline, width=width + 6, joint="curve")
    d.line(pts, fill=colour, width=width, joint="curve")


def graffiti(name, base, words, seed, shutter=False):
    x, y, w, h = CELLS[name]
    r = random.Random(seed)
    a = np.ones((h, w, 3), np.float32) * np.array(base) / 255
    g = np.random.default_rng(seed)
    relief = np.zeros((h, w), np.float32)
    if shutter:
        ribs = (np.arange(h) % 16 < 3).astype(np.float32)
        a *= (1 - ribs[:, None, None] * 0.35)
        relief += ribs[:, None] * 0.8
    a *= (0.88 + 0.12 * g.random((h, w)))[..., None]
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(3):
        c = r.choice([(240, 60, 150), (30, 200, 240), (240, 220, 40), (240, 240, 240), (60, 220, 90)])
        tag(d, w, h, r, c, (12, 12, 14), r.randrange(4, 9))
    for k, word in enumerate(words):
        f = fit_font(d, word, F_BLACK, int(w * 0.85), int(h * 0.28))
        c = r.choice([(250, 250, 245), (240, 60, 150), (250, 210, 40), (30, 200, 240)])
        yy = h * (0.12 + 0.42 * k)
        text_center(d, (w * 0.06, yy, w * 0.94, yy + h * 0.3), word, f, c, stroke=4, stroke_fill=(14, 14, 16))
    # drips
    arr = np.asarray(im).astype(np.float32)
    for _ in range(40):
        xx, yy = r.randrange(w), r.randrange(h // 2)
        if arr[yy, xx].std() > 30:
            ln = r.randrange(6, 40)
            arr[yy:yy + ln, xx:xx + 2] = arr[yy, xx]
    im = Image.fromarray(arr.astype(np.uint8))
    im, _ = age(im, fade=0.08, dirt=0.3, streaks=True, seed=seed)
    paste(name, im, relief=relief)


graffiti("G0", (110, 108, 104), ["NO CARRIER"], 401)
graffiti("G1", (96, 98, 102), ["WHO", "SIGNS"], 402, shutter=True)
graffiti("G2", (104, 100, 96), ["STACKS", "ROT"], 403)

# ---------------------------------------------------------------- vertical blade signs
for i, (jp, bg, fg) in enumerate([("修理工場", (232, 190, 40), (20, 20, 20)), ("ラーメン", (196, 40, 32), (250, 236, 200)),
                                    ("診療所", (30, 120, 100), (236, 240, 236)), ("酒場", (90, 20, 50), (255, 120, 190))]):
    name = f"V{i}"
    x, y, w, h = CELLS[name]
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([2, 2, w - 3, h - 3], outline=fg, width=2)
    n = len(jp)
    step = (h - 16) / n
    for k, ch in enumerate(jp):
        text_center(d, (4, 8 + k * step, w - 4, 8 + (k + 1) * step), ch, font(F_JP, int(min(w - 12, step - 6))), fg)
    im, _ = age(im, fade=0.1, dirt=0.25, seed=500 + i)
    paste(name, im)

# ---------------------------------------------------------------- vending front: cans behind glass, a price strip
x, y, w, h = CELLS["VEND"]
im = Image.new("RGB", (w, h), (18, 20, 26))
d = ImageDraw.Draw(im)
r = random.Random(7)
for row in range(4):
    for k in range(4):
        c = r.choice([(200, 40, 40), (30, 130, 200), (230, 200, 40), (40, 160, 80), (220, 220, 220)])
        cx, cy = 14 + k * 30, 20 + row * 46
        d.rounded_rectangle([cx, cy, cx + 20, cy + 34], 5, fill=c)
        d.rectangle([cx + 3, cy + 10, cx + 17, cy + 18], fill=tuple(min(255, int(v * 1.3) + 30) for v in c))
        d.rectangle([cx - 4, cy + 36, cx + 24, cy + 40], fill=(70, 74, 80))
text_center(d, (0, 196, w, 222), "COLD", font(F_BLACK, 24), (60, 200, 255))
text_center(d, (0, 224, w, 246), "冷たい", font(F_JP, 18), (60, 200, 255))
im, _ = age(im, fade=0.05, dirt=0.25, streaks=False, seed=601)
paste("VEND", im)

# ---------------------------------------------------------------- terminal screen: dead machine text
x, y, w, h = CELLS["SCREEN"]
im = Image.new("RGB", (w, h), (4, 18, 26))
d = ImageDraw.Draw(im)
for yy in range(0, h, 3):
    d.line([(0, yy), (w, yy)], fill=(6, 26, 36))
for k, line in enumerate(["> NEURAL NET", "> NODE 0412", "> NO CARRIER", "> . . .", "> RETRY"]):
    d.text((8, 10 + k * 22), line, font=font(F_MONO, 13), fill=(40, 200, 240) if k != 2 else (240, 80, 60))
paste("SCREEN", im)

# ---------------------------------------------------------------- newspaper page (greeked columns)
x, y, w, h = CELLS["NEWS"]
im = Image.new("RGB", (w, h), (206, 200, 184))
d = ImageDraw.Draw(im)
text_center(d, (0, 2, w, 22), "THE DAILY", font(F_SERIF, 16), (30, 28, 26))
d.line([(4, 24), (w - 4, 24)], fill=(30, 28, 26), width=2)
text_center(d, (0, 26, w, 46), "BLACKOUT HOLDS", fit_font(d, "BLACKOUT HOLDS", F_BLACK, w - 10, 18), (30, 28, 26))
d.rectangle([6, 50, 62, 90], fill=(90, 88, 84))
r = random.Random(3)
for col_x in (66, 98):
    for k in range(14):
        d.line([(col_x, 52 + k * 5), (col_x + r.randrange(20, 28), 52 + k * 5)], fill=(70, 68, 64), width=1)
for k in range(5):
    d.line([(6, 96 + k * 5), (6 + r.randrange(40, 56), 96 + k * 5)], fill=(70, 68, 64), width=1)
im, _ = age(im, fade=0.2, dirt=0.3, seed=701)
paste("NEWS", im, relief=crease(w, h, 702, 5))

# ---------------------------------------------------------------- write maps
os.makedirs(OUT, exist_ok=True)
col.save(os.path.join(OUT, "Streetbill_col.png"))
Image.fromarray((np.clip(rgh, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "Streetbill_rgh.png"))
Image.fromarray((np.clip(mtl, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "Streetbill_mtl.png"))
# normal map (OpenGL, +Y up) from the small relief
hb = np.asarray(Image.fromarray(((hgt + 1) * 127.5).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
dx = np.roll(hb, -1, 1) - np.roll(hb, 1, 1)
dy = np.roll(hb, -1, 0) - np.roll(hb, 1, 0)
k = 2.0
n = np.dstack([-dx * k, dy * k, np.ones_like(hb)])
n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8)).save(os.path.join(OUT, "Streetbill_nrm.png"))
uv = {name: [x / S, 1 - (y + h) / S, (x + w) / S, 1 - y / S] for name, (x, y, w, h) in CELLS.items()}  # u0, v0, u1, v1 (v up)
with open(os.path.join(HERE, "streetbill.json"), "w") as f:
    json.dump({"Size": S, "Cells": uv, "Pixels": CELLS}, f, indent=1)
print("STREETBILL", len(CELLS), "cells")
