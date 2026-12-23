# Uploads the flipbook frames rendered by tools/models/render_flipbook.py as Image assets and writes their ids into
# src/shared/Assets.lua (Assets.Flipbook[name]). Usage: python3 tools/textures/flipbook_upload.py [name]  (default
# Opening). Ids already uploaded are kept in tools/models/out/flipbook/ids.json, so a rerun only sends what is new.
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bodycam import upload

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "tools", "models", "out", "flipbook")
name = sys.argv[1] if len(sys.argv) > 1 else "Opening"
store = os.path.join(DIR, "ids.json")
ids = json.load(open(store)) if os.path.exists(store) else {}
frames = sorted(f for f in os.listdir(DIR) if re.match(r"f_\d+\.png$", f))
for f in frames:
	if f in ids:
		continue
	for attempt in range(4):
		got = upload(f"Flipbook{name}_{f[2:5]}", os.path.join(DIR, f))
		if not str(got).startswith("FAILED"):
			break
		print("retry", f, got)
	ids[f] = got
	json.dump(ids, open(store, "w"), indent=1)
	print(f, got)
bad = [f for f in frames if str(ids.get(f, "FAILED")).startswith("FAILED")]
if bad:
	sys.exit("not uploaded: " + ", ".join(bad))
line = "Assets.Flipbook = { %s = { %s } }" % (name, ", ".join(str(ids[f]) for f in frames))
p = os.path.join(ROOT, "src", "shared", "Assets.lua")
s = open(p).read()
if re.search(r"^Assets\.Flipbook = .*$", s, re.M):
	s = re.sub(r"^Assets\.Flipbook = .*$", line, s, flags=re.M)
else:
	s = s.replace("Assets.BodyCam = {", "-- pre-rendered shots played as pictures (tools/models/render_flipbook.py, tools/textures/flipbook_upload.py)\n" + line + "\nAssets.BodyCam = {", 1)
open(p, "w").write(s)
print("wrote", len(frames), "frames")
